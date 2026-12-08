from datetime import datetime

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.db import get_session_factory
from app.db.models import Employee, GoodsReceipt, GoodsReceiptItem, InventoryBatch
from tests.integration import test_issues as issue_cases
from tests.integration.factories import add_employee, make_token
from tests.integration.test_issues import NOV_02, OCT_31, _line, _post_issue

app = issue_cases.app
client = issue_cases.client
clock = issue_cases.clock
world = issue_cases.world


def test_tc_fr17_01_report_filters_pagination_and_non_fefo_detail(client, app, world, clock):
    reason = "先使用靠外側的批次"
    first = _post_issue(client, world["chicken"], [_line(world["b"], "1", reason)])
    assert first.status_code == 200
    target_id = first.json()["lines"][0]["transaction_id"]

    with get_session_factory()() as session:
        employee = add_employee(session)
        session.commit()
        token = make_token(employee.id)
    with TestClient(app) as other:
        other.cookies.set(get_settings().auth_cookie_name, token)
        clock.now = NOV_02
        second = _post_issue(other, world["pork"], [_line(world["p"], "1")])
        assert second.status_code == 200

    url = "/api/v1/inventory-transactions"
    range_params = {"start_date": "2026-10-31", "end_date": "2026-11-02"}

    for params in (
        {"end_date": "2026-10-31"},
        {"ingredient_id": world["chicken"]},
        {"batch_id": world["b"]},
        {"operator_id": world["staff"]},
    ):
        response = client.get(url, params=range_params | params)
        assert response.status_code == 200
        assert response.json()["total"] == 1
        assert [item["id"] for item in response.json()["items"]] == [target_id]

    typed = client.get(url, params={"batch_id": world["b"], "type": "ISSUE"})
    assert typed.status_code == 200
    assert [item["id"] for item in typed.json()["items"]] == [target_id]
    other_type = client.get(url, params={"batch_id": world["b"], "type": "RECEIPT"})
    assert other_type.status_code == 200
    assert [item["type"] for item in other_type.json()["items"]] == ["RECEIPT"]

    ids = set()
    for page in (1, 2):
        response = client.get(url, params=range_params | {"page_size": 1, "page": page})
        assert response.status_code == 200
        payload = response.json()
        assert (payload["total"], payload["page"], payload["page_size"]) == (2, page, 1)
        [item] = payload["items"]
        ids.add(item["id"])
    assert ids == {target_id, second.json()["lines"][0]["transaction_id"]}

    detail = client.get(f"{url}/{target_id}")
    assert detail.status_code == 200
    entry = detail.json()
    assert datetime.fromisoformat(entry["occurred_at"]) == OCT_31
    with get_session_factory()() as session:
        employee = session.get_one(Employee, world["staff"])
        batch = session.get_one(InventoryBatch, world["b"])
        source = session.get_one(GoodsReceiptItem, batch.source_item_id)
        receipt = session.get_one(GoodsReceipt, source.receipt_id)
        assert (entry["operator_id"], entry["operator_name"]) == (employee.id, employee.name)
        assert (
            entry["source_item_id"],
            entry["source_receipt_id"],
            entry["source_receipt_number"],
        ) == (
            source.id,
            source.receipt_id,
            receipt.receipt_number,
        )
    assert (entry["quantity_delta"], entry["quantity_before"], entry["quantity_after"]) == (
        "-1.000",
        "8.000",
        "7.000",
    )
    assert entry["reason"] == reason and entry["is_non_fefo"] is True
