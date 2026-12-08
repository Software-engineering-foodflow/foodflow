from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.core.clock import FixedClock
from app.core.config import get_settings
from app.core.dependencies import get_clock
from app.core.enums import EmployeeRole, WasteReason
from app.core.uow import SqlAlchemyUnitOfWork
from app.db.models import InventoryBatch, InventoryTransaction
from app.main import create_app
from app.modules.alerts.notifier import InAppNotifier
from app.modules.alerts.repository_sqlalchemy import SqlAlchemyAlertRepository
from app.modules.alerts.rules import AlertRuleFactory
from app.modules.alerts.service import AlertService
from app.modules.waste.dependencies import build_waste_service
from tests.integration.factories import (
    NOW,
    TODAY,
    add_employee,
    add_ingredient,
    add_location,
    make_token,
    receive_batch,
)


def service(session, now=NOW):
    return AlertService(
        SqlAlchemyAlertRepository(session),
        SqlAlchemyUnitOfWork(session),
        FixedClock(now),
        AlertRuleFactory(),
        InAppNotifier(),
    )


def test_real_stock_matrix_location_and_expiry_order(session):
    employee, location, other = add_employee(session), add_location(session), add_location(session)
    ingredient = add_ingredient(session, safety="5")
    inactive = add_ingredient(session, safety="5", is_active=False)
    no_batches = add_ingredient(session, safety="2")
    stocked = add_ingredient(session, safety="1")
    ids = []
    for days in [4, 3, 0, -1]:
        ids.append(
            receive_batch(
                session,
                ingredient_id=ingredient.id,
                location_id=location.id,
                operator_id=employee.id,
                quantity="1",
                expiry_date=TODAY + timedelta(days=days),
            ).id
        )
    receive_batch(
        session,
        ingredient_id=inactive.id,
        location_id=location.id,
        operator_id=employee.id,
        expiry_date=TODAY - timedelta(days=1),
    )
    receive_batch(
        session,
        ingredient_id=stocked.id,
        location_id=other.id,
        operator_id=employee.id,
        quantity="2",
    )
    session.commit()
    result = service(session).evaluate()
    assert [item.status for item in result.items] == [
        "EXPIRED",
        "EXPIRED",
        "EXPIRES_TODAY",
        "EXPIRING_SOON",
        "LOW_STOCK",
        "LOW_STOCK",
    ]
    # TC-FR12-01：效期預警逐筆帶批號、位置、剩餘量、單位、到期日與剩餘天數（FR-12 AC1）。
    batches = {batch_id: session.get_one(InventoryBatch, batch_id) for batch_id in ids}
    own = [item for item in result.items if item.ingredient_id == ingredient.id]
    assert [
        (
            item.status,
            item.batch_id,
            item.batch_number,
            item.location_id,
            item.location_name,
            item.remaining_quantity,
            item.unit,
            item.expiry_date,
            item.days_until_expiry,
        )
        for item in own
        if item.status != "LOW_STOCK"
    ] == [
        (
            status,
            ids[index],
            batches[ids[index]].batch_number,
            location.id,
            location.name,
            Decimal("1"),
            "kg",
            TODAY + timedelta(days=days),
            days,
        )
        for status, index, days in [
            ("EXPIRED", 3, -1),
            ("EXPIRES_TODAY", 2, 0),
            ("EXPIRING_SOON", 1, 3),
        ]
    ]
    assert all(batch.batch_number for batch in batches.values())
    assert all(item.ingredient_name == ingredient.name for item in own)
    low = next(
        item
        for item in result.items
        if item.status == "LOW_STOCK" and item.ingredient_id == ingredient.id
    )
    assert low.store_available_quantity == Decimal("3") and low.shortfall == Decimal("2")
    assert any(item.ingredient_id == inactive.id for item in result.items)
    filtered = service(session).evaluate("LOW_STOCK", location.id)
    assert [item.ingredient_id for item in filtered.items] == [ingredient.id]
    assert no_batches.id not in [item.ingredient_id for item in filtered.items]
    assert service(session).evaluate(location_id=other.id).items == ()
    # T=0 removes only soon, updates the existing singleton and audit fields.
    setting_id = service(session).setting().id
    setting = service(session).update_setting(0, employee.id)
    assert (setting.id, setting.warning_days, setting.updated_by_id) == (setting_id, 0, employee.id)
    assert setting.updated_at == NOW
    assert "EXPIRING_SOON" not in [item.status for item in service(session).evaluate().items]


def test_expired_waste_refresh_and_taipei_midnight(session):
    employee, location, ingredient = (
        add_employee(session),
        add_location(session),
        add_ingredient(session),
    )
    batch = receive_batch(
        session,
        ingredient_id=ingredient.id,
        location_id=location.id,
        operator_id=employee.id,
        expiry_date=TODAY,
    )
    session.commit()
    assert service(session).evaluate().items[0].status == "EXPIRES_TODAY"
    after_midnight = NOW.replace(hour=16)
    before = service(session, after_midnight).evaluate()
    assert before.items[0].status == "EXPIRED"
    waste = build_waste_service(session, SqlAlchemyUnitOfWork(session), FixedClock(after_midnight))
    record = waste.create(
        batch.id,
        before.items[0].remaining_quantity,
        WasteReason.EXPIRED,
        None,
        employee.id,
        uuid4(),
    )
    assert record.transaction.quantity_after == 0
    refreshed = service(session, after_midnight + timedelta(seconds=1)).list_alerts()
    assert refreshed.items == () and refreshed.generated_at > before.generated_at


def test_expired_batch_is_not_deducted_automatically(session):
    """TC-FR12-04：過期只改預警狀態，不自動扣庫存、不寫異動（FR-12 AC4）。"""
    employee, location, ingredient = (
        add_employee(session),
        add_location(session),
        add_ingredient(session),
    )
    batch = receive_batch(
        session,
        ingredient_id=ingredient.id,
        location_id=location.id,
        operator_id=employee.id,
        quantity="10",
        expiry_date=TODAY,
    )
    session.commit()
    batch_id = batch.id

    def transaction_count() -> int:
        return session.scalar(
            select(func.count())
            .select_from(InventoryTransaction)
            .where(InventoryTransaction.batch_id == batch_id)
        )

    before = transaction_count()
    next_day = NOW + timedelta(days=1)  # 台北 11/07 10:00
    app = create_app()
    app.dependency_overrides[get_clock] = lambda: FixedClock(next_day)
    client = TestClient(app)
    token = make_token(employee.id, expires_at=next_day + timedelta(hours=12))
    cookie = f"{get_settings().auth_cookie_name}={token}"

    response = client.get("/api/v1/alerts", headers={"Cookie": cookie})

    assert response.status_code == 200
    [item] = [entry for entry in response.json()["items"] if entry["batch_id"] == batch_id]
    assert (item["status"], item["remaining_quantity"], item["days_until_expiry"]) == (
        "EXPIRED",
        "10.000",
        -1,
    )
    session.expire_all()
    assert session.get_one(InventoryBatch, batch_id).remaining_quantity == Decimal("10")
    assert transaction_count() == before


def test_alert_api_permissions_and_setting_audit(session):
    staff = add_employee(session)
    admin = add_employee(session, role=EmployeeRole.ADMIN)
    session.commit()
    app = create_app()
    app.dependency_overrides[get_clock] = lambda: FixedClock(NOW)
    client = TestClient(app)
    assert client.get("/api/v1/alerts").status_code == 401
    cookie_name = get_settings().auth_cookie_name
    staff_headers = {"Cookie": f"{cookie_name}={make_token(staff.id)}"}
    admin_headers = {"Cookie": f"{cookie_name}={make_token(admin.id)}"}
    assert client.get("/api/v1/alerts", headers=staff_headers).status_code == 200
    assert client.get("/api/v1/alert-settings", headers=staff_headers).status_code == 200
    assert (
        client.patch(
            "/api/v1/alert-settings", headers=staff_headers, json={"warning_days": 2}
        ).status_code
        == 403
    )
    response = client.patch(
        "/api/v1/alert-settings", headers=admin_headers, json={"warning_days": 0}
    )
    assert response.status_code == 200
    assert response.json()["updated_by_id"] == admin.id
    for value in [-1, 1.5, "bad", "2", True]:
        response = client.patch(
            "/api/v1/alert-settings", headers=admin_headers, json={"warning_days": value}
        )
        assert response.status_code == 422
        assert response.json()["error"]["fields"][0]["field"] == "warning_days"


def test_equal_safety_and_location_uses_store_quantity(session):
    employee, location, other = add_employee(session), add_location(session), add_location(session)
    ingredient = add_ingredient(session, safety="5")
    for place, quantity in [(location, "1"), (other, "4")]:
        receive_batch(
            session,
            ingredient_id=ingredient.id,
            location_id=place.id,
            operator_id=employee.id,
            quantity=quantity,
        )
    session.commit()
    result = service(session).evaluate("LOW_STOCK", location.id).items[0]
    assert result.store_available_quantity == Decimal("5")
    assert result.location_available_quantity == Decimal("1")
    assert result.shortfall == 0


def test_tc_fr13_03_alerts_refresh_after_receipt_issue_and_stocktake(session):
    """FR-13 AC3：進貨、領用、盤點後即時讀取 /alerts 驗證低庫存狀態。"""
    admin = add_employee(session, role=EmployeeRole.ADMIN)
    ingredient = add_ingredient(session, safety="10")
    location = add_location(session)
    batch = receive_batch(
        session,
        ingredient_id=ingredient.id,
        location_id=location.id,
        operator_id=admin.id,
        quantity="13",
    )
    session.commit()

    app = create_app()
    app.dependency_overrides[get_clock] = lambda: FixedClock(NOW)
    client = TestClient(app)
    client.cookies.set(get_settings().auth_cookie_name, make_token(admin.id))

    def low_stock_alert() -> dict | None:
        response = client.get("/api/v1/alerts")
        assert response.status_code == 200
        return next(
            (
                item
                for item in response.json()["items"]
                if item["status"] == "LOW_STOCK" and item["ingredient_id"] == ingredient.id
            ),
            None,
        )

    # 進貨 13 > 安全量 10：不提醒。
    assert low_stock_alert() is None

    issued = client.post(
        "/api/v1/issues",
        headers={"Idempotency-Key": str(uuid4())},
        json={"ingredient_id": ingredient.id, "lines": [{"batch_id": batch.id, "quantity": "3"}]},
    )
    assert issued.status_code == 200, issued.text
    issued_alert = low_stock_alert()
    assert issued_alert is not None
    assert Decimal(issued_alert["store_available_quantity"]) == Decimal("10.000")
    assert Decimal(issued_alert["safety_stock_quantity"]) == Decimal("10.000")
    assert Decimal(issued_alert["shortfall"]) == Decimal("0.000")

    # 盤點從 10 調到 9：提醒仍在；後續補貨至 11 後解除。
    preview = client.post(
        "/api/v1/stocktakes/preview",
        json={"lines": [{"batch_id": batch.id, "actual_quantity": "9", "reason": "盤點測試"}]},
    )
    assert preview.status_code == 200, preview.text
    [line] = preview.json()["lines"]
    assert line["quantity_delta"] == "-1.000"
    confirmed = client.post(
        "/api/v1/stocktakes",
        json={
            "lines": [
                {
                    "batch_id": batch.id,
                    "actual_quantity": "9",
                    "reason": "盤點測試",
                    "expected_quantity": line["expected_quantity"],
                    "expected_transaction_id": line["expected_transaction_id"],
                }
            ]
        },
    )
    assert confirmed.status_code == 200, confirmed.text
    stocktake_alert = low_stock_alert()
    assert stocktake_alert is not None
    assert Decimal(stocktake_alert["store_available_quantity"]) == Decimal("9.000")
    assert Decimal(stocktake_alert["safety_stock_quantity"]) == Decimal("10.000")
    assert Decimal(stocktake_alert["shortfall"]) == Decimal("1.000")

    refilled = receive_batch(
        session,
        ingredient_id=ingredient.id,
        location_id=location.id,
        operator_id=admin.id,
        quantity="2",
    )
    assert refilled.id != batch.id
    session.commit()
    assert low_stock_alert() is None


def test_waste_refreshes_low_stock_alert(session):
    employee = add_employee(session)
    location = add_location(session)
    ingredient = add_ingredient(session)
    ingredient.safety_stock_quantity = Decimal("5")
    batch = receive_batch(session, ingredient_id=ingredient.id, location_id=location.id,
                          operator_id=employee.id, quantity="6")
    session.commit()
    app = create_app()
    app.dependency_overrides[get_clock] = lambda: FixedClock(NOW)
    client = TestClient(app)
    client.cookies.set(get_settings().auth_cookie_name, make_token(employee.id))
    assert client.get("/api/v1/alerts").json()["items"] == []

    response = client.post(
        "/api/v1/waste-records",
        headers={"Idempotency-Key": str(uuid4())},
        json={"batch_id": batch.id, "quantity": "1.000", "reason": "DAMAGED"},
    )
    assert response.status_code == 200, response.text
    assert response.json()["quantity_after"] == "5.000"
    alerts = client.get("/api/v1/alerts")
    assert alerts.status_code == 200, alerts.text
    assert [item["status"] for item in alerts.json()["items"]] == ["LOW_STOCK"]
    assert alerts.json()["items"][0]["store_available_quantity"] == "5.000"
