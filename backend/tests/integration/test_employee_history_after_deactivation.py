"""TC-FR02-06（FR-02 AC3）：員工停用後，歷史進貨與庫存異動仍顯示原操作員姓名與時間。"""

from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.clock import FixedClock
from app.core.config import get_settings
from app.core.dependencies import get_clock
from app.core.enums import EmployeeRole, TransactionType
from app.db.models import GoodsReceiptItem, InventoryTransaction
from app.main import create_app
from tests.integration.factories import (
    NOW,
    add_employee,
    add_ingredient,
    add_location,
    make_token,
    receive_batch,
)

ISSUED_AT = NOW + timedelta(minutes=5)  # 台北 2026/11/06 10:05


@pytest.fixture
def clock():
    return FixedClock(ISSUED_AT)


@pytest.fixture
def app(clock):
    app = create_app()
    app.dependency_overrides[get_clock] = lambda: clock
    return app


def _client(app, employee_id: int) -> TestClient:
    client = TestClient(app)
    client.cookies.set(get_settings().auth_cookie_name, make_token(employee_id))
    return client


def test_deactivated_employee_still_named_on_receipt_and_transaction(app, session) -> None:
    admin = add_employee(session, role=EmployeeRole.ADMIN)
    staff = add_employee(session, name="員工甲")
    ingredient = add_ingredient(session)
    batch = receive_batch(
        session,
        ingredient_id=ingredient.id,
        location_id=add_location(session).id,
        operator_id=staff.id,
        quantity="5",
    )
    receipt_id = session.get_one(GoodsReceiptItem, batch.source_item_id).receipt_id
    session.commit()

    issued = _client(app, staff.id).post(
        "/api/v1/issues",
        json={"ingredient_id": ingredient.id, "lines": [{"batch_id": batch.id, "quantity": "2"}]},
        headers={"Idempotency-Key": str(uuid4())},
    )
    assert issued.status_code in (200, 201)
    session.expire_all()
    issue_tx = session.scalars(
        select(InventoryTransaction).where(
            InventoryTransaction.batch_id == batch.id,
            InventoryTransaction.type == TransactionType.ISSUE,
        )
    ).one()

    admin_client = _client(app, admin.id)
    deactivated = admin_client.patch(
        f"/api/v1/employees/{staff.id}",
        json={"name": "員工甲", "role": "STAFF", "is_active": False},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    receipt = admin_client.get(f"/api/v1/goods-receipts/{receipt_id}")
    assert receipt.status_code == 200
    assert receipt.json()["created_by_name"] == "員工甲"
    assert receipt.json()["created_at"].startswith("2026-11-06T02:00:00")

    transaction = admin_client.get(f"/api/v1/inventory-transactions/{issue_tx.id}")
    assert transaction.status_code == 200
    body = transaction.json()
    assert body["operator_name"] == "員工甲"
    assert body["occurred_at"].startswith("2026-11-06T02:05:00")
    assert Decimal(body["quantity_delta"]) == Decimal("-2")
