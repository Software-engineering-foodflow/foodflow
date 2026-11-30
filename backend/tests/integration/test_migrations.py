from decimal import Decimal
from uuid import uuid4

import pytest
from alembic import command
from alembic.script import ScriptDirectory
from sqlalchemy import CheckConstraint, MetaData, inspect, select

from app.core.db import get_engine, get_session_factory
from app.core.enums import EmployeeRole
from app.db.base import Base
from app.db.models import AlertSetting
from tests.integration.conftest import alembic_config
from tests.integration.factories import NOW, TODAY, add_employee, add_ingredient, add_location

EXPECTED_TABLES = {
    "alert_setting",
    "batch_location_change",
    "employee",
    "goods_receipt",
    "goods_receipt_item",
    "receipt_approval",
    "ingredient",
    "ingredient_category",
    "inventory_batch",
    "inventory_transaction",
    "storage_location",
    "supplier",
    "waste_record",
    "waste_request",
}


def _tables() -> set[str]:
    return set(inspect(get_engine()).get_table_names()) - {"alembic_version"}


def test_upgrade_matches_metadata_and_downgrade_preserves_audit_tables() -> None:
    config = alembic_config()

    with pytest.raises(RuntimeError, match="downgrade"):
        ScriptDirectory.from_config(config).get_revision("0002").module.downgrade()
    assert _tables() == EXPECTED_TABLES

    command.upgrade(config, "head")
    assert _tables() == EXPECTED_TABLES
    command.check(config)  # 模型與 migration 有差異時丟例外

    with get_session_factory()() as session:
        settings = session.scalars(select(AlertSetting)).all()
    assert [setting.warning_days for setting in settings] == [3]
    assert settings[0].created_at.tzinfo is not None


def test_migrated_check_constraints_match_metadata() -> None:
    """alembic check 不比對 CHECK，所以另外比對名稱。"""
    inspector = inspect(get_engine())

    for table in Base.metadata.sorted_tables:
        expected = {
            str(constraint.name)
            for constraint in table.constraints
            if isinstance(constraint, CheckConstraint)
        }
        actual = {item["name"] for item in inspector.get_check_constraints(table.name)}
        assert actual == expected, table.name


def test_single_migration_head() -> None:
    assert len(ScriptDirectory.from_config(alembic_config()).get_heads()) == 1


def test_0002_data_upgrade_backfills_drafts_and_preserves_stock_history() -> None:
    config = alembic_config()
    engine = get_engine()
    with get_session_factory()() as session:
        staff = add_employee(session)
        admin = add_employee(session, role=EmployeeRole.ADMIN)
        ingredient = add_ingredient(session)
        location = add_location(session)
        staff_id, admin_id = staff.id, admin.id
        ingredient_id, location_id = ingredient.id, location.id
        session.commit()

    command.downgrade(config, "0002")
    try:
        # Preserve the upstream waste audit schema while testing the receipt upgrade.
        legacy = MetaData()
        legacy.reflect(bind=engine)
        receipt = legacy.tables["goods_receipt"]
        item = legacy.tables["goods_receipt_item"]
        batch = legacy.tables["inventory_batch"]
        transaction = legacy.tables["inventory_transaction"]
        with engine.begin() as connection:
            supplier_id = connection.scalar(
                legacy.tables["supplier"]
                .insert()
                .values(name="升級前供應商", is_active=True)
                .returning(legacy.tables["supplier"].c.id)
            )
            receipt_ids = []
            for status, creator in [
                ("DRAFT", staff_id),
                ("DRAFT", admin_id),
                ("CONFIRMED", staff_id),
                ("REVERSED", staff_id),
            ]:
                receipt_id = connection.scalar(
                    receipt.insert()
                    .values(
                        supplier_id=supplier_id,
                        receipt_date=TODAY,
                        status=status,
                        created_by_id=creator,
                        created_at=NOW,
                        confirmed_at=None if status == "DRAFT" else NOW,
                    )
                    .returning(receipt.c.id)
                )
                receipt_ids.append(receipt_id)
                item_id = connection.scalar(
                    item.insert()
                    .values(
                        receipt_id=receipt_id,
                        ingredient_id=ingredient_id,
                        quantity=Decimal("4.125"),
                        unit_price=Decimal("12.50"),
                        expiry_date=TODAY,
                        location_id=location_id,
                        note="原始明細保留",
                    )
                    .returning(item.c.id)
                )
                if status == "DRAFT":
                    continue
                batch_id = connection.scalar(
                    batch.insert()
                    .values(
                        batch_number=f"B-{item_id:08d}",
                        source_item_id=item_id,
                        ingredient_id=ingredient_id,
                        expiry_date=TODAY,
                        received_date=TODAY,
                        current_location_id=location_id,
                        unit_price=Decimal("12.50"),
                        initial_quantity=Decimal("4.125"),
                        remaining_quantity=Decimal("0")
                        if status == "REVERSED"
                        else Decimal("4.125"),
                    )
                    .returning(batch.c.id)
                )
                original_id = connection.scalar(
                    transaction.insert()
                    .values(
                        operation_group_id=uuid4(),
                        batch_id=batch_id,
                        type="RECEIPT",
                        quantity_delta=Decimal("4.125"),
                        quantity_before=Decimal("0"),
                        quantity_after=Decimal("4.125"),
                        operator_id=creator,
                        occurred_at=NOW,
                        reason="舊入庫",
                        is_non_fefo=False,
                    )
                    .returning(transaction.c.id)
                )
                if status == "REVERSED":
                    connection.execute(
                        transaction.insert().values(
                            operation_group_id=uuid4(),
                            batch_id=batch_id,
                            type="REVERSAL",
                            quantity_delta=Decimal("-4.125"),
                            quantity_before=Decimal("4.125"),
                            quantity_after=Decimal("0"),
                            operator_id=admin_id,
                            occurred_at=NOW,
                            reason="舊沖銷",
                            is_non_fefo=False,
                            reverses_transaction_id=original_id,
                        )
                    )
            tables = [receipt, item, batch, transaction]
            before = {
                table.name: [
                    dict(row)
                    for row in connection.execute(select(table).order_by(table.c.id)).mappings()
                ]
                for table in tables
            }

        command.upgrade(config, "head")
        upgraded = MetaData()
        upgraded.reflect(bind=engine)
        with engine.connect() as connection:
            for name, rows in before.items():
                table = upgraded.tables[name]
                preserved_columns = [table.c[column] for column in rows[0]]
                after = [
                    dict(row)
                    for row in connection.execute(
                        select(*preserved_columns).order_by(table.c.id)
                    ).mappings()
                ]
                assert after == rows, name
            flags = dict(
                connection.execute(
                    select(
                        upgraded.tables["goods_receipt"].c.id,
                        upgraded.tables["goods_receipt"].c.requires_approval,
                    )
                ).all()
            )
            assert [flags[value] for value in receipt_ids] == [True, False, False, False]
            assert connection.execute(select(upgraded.tables["receipt_approval"])).first() is None
    finally:
        # Keep the shared test schema usable even when a preservation assertion fails.
        command.upgrade(config, "head")
