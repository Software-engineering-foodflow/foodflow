"""建立 NFR-07 測資，交易由 CLI 管理。"""

import secrets
from datetime import date, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.core.enums import EmployeeRole, GoodsReceiptStatus, StorageType, TransactionType
from app.db.models import (
    Employee,
    GoodsReceipt,
    GoodsReceiptItem,
    Ingredient,
    IngredientCategory,
    StorageLocation,
    Supplier,
)
from app.modules.inventory.ledger import StockOp
from app.modules.inventory.ledger_sqlalchemy import SqlAlchemyStockLedger

INGREDIENT_COUNT = 500
BATCHES_PER_INGREDIENT = 10
BATCH_COUNT = INGREDIENT_COUNT * BATCHES_PER_INGREDIENT
TRANSACTION_COUNT = BATCH_COUNT * 4
NORMAL_EXPIRY_BUFFER_DAYS = 7


def insert_load_test_data(session: Session, now: datetime, today: date, warning_days: int) -> None:
    received_at = now - timedelta(days=14)
    received_on = today - timedelta(days=14)
    operator = Employee(
        username="load-seed",
        name="壓測資料",
        password_hash=PasswordHash.recommended().hash(secrets.token_urlsafe(32)),
        role=EmployeeRole.STAFF,
        is_active=False,
        created_at=received_at,
    )
    supplier = Supplier(name="壓測供應商")
    category = IngredientCategory(code="LOAD", name="壓測分類", created_at=received_at)
    locations = [
        [
            StorageLocation(
                code=f"LOAD-{storage.value}-{number}",
                name=f"壓測位置 {index + 1}-{number}",
                storage_type=storage,
            )
            for number in (1, 2)
        ]
        for index, storage in enumerate(StorageType)
    ]
    session.add_all([operator, supplier, category])
    session.add_all(location for pair in locations for location in pair)
    session.flush()

    normal = warning_days + NORMAL_EXPIRY_BUFFER_DAYS
    # 保持四種效期都有資料；每種保存方式的兩個位置也都有預警。
    expiry_offsets = (-2, 0, 1, normal, 0, -2, 1, 0, normal, normal)
    ledger = SqlAlchemyStockLedger(session)
    for index in range(INGREDIENT_COUNT):
        pair = locations[index % len(locations)]
        ingredient = Ingredient(
            name=f"load-ingredient-{index + 1:04d}",
            category_id=category.id,
            unit="公斤",
            storage_method=pair[0].storage_type,
            safety_stock_quantity=Decimal("10000" if index % 10 == 0 else "1000"),
            created_at=received_at,
        )
        receipt = GoodsReceipt(
            supplier_id=supplier.id,
            receipt_date=received_on,
            status=GoodsReceiptStatus.CONFIRMED,
            created_by_id=operator.id,
            created_at=received_at,
            confirmed_at=received_at,
        )
        session.add_all([ingredient, receipt])
        session.flush()
        items = [
            GoodsReceiptItem(
                receipt_id=receipt.id,
                ingredient_id=ingredient.id,
                quantity=Decimal("1000"),
                unit_price=Decimal("25"),
                expiry_date=today + timedelta(days=offset),
                location_id=pair[(index + position) % len(pair)].id,
            )
            for position, offset in enumerate(expiry_offsets)
        ]
        session.add_all(items)
        session.flush()

        # 歷史領用都在過期之前，每批留下入庫、領用、盤點、領用四筆異動。
        receipt_op = StockOp(uuid4(), operator.id, received_at)
        batch_ids = [ledger.receive(item, receipt_op).batch_id for item in items]
        for batch in ledger.lock_batches(batch_ids):
            ledger.deduct(
                batch,
                Decimal("2"),
                TransactionType.ISSUE,
                StockOp(uuid4(), operator.id, received_at + timedelta(days=2)),
            )
            ledger.adjust(
                batch,
                Decimal("999"),
                StockOp(uuid4(), operator.id, received_at + timedelta(days=4)),
            )
            ledger.deduct(
                batch,
                Decimal("1"),
                TransactionType.ISSUE,
                StockOp(uuid4(), operator.id, received_at + timedelta(days=5)),
            )
