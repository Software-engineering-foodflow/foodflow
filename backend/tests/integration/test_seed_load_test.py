from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from time import monotonic, sleep

import pytest
from sqlalchemy import func, select, text, update
from sqlalchemy.orm import Session

from app import cli
from app.core.clock import FixedClock
from app.core.config import get_settings
from app.core.enums import ExpiryStatus, TransactionType
from app.db.base import Base
from app.db.models import AlertSetting, Employee, Ingredient, InventoryBatch, InventoryTransaction
from app.db.queries.stock_levels import stock_level_stmt
from app.domain.expiry import classify_expiry
from app.domain.stock import is_low_stock
from app.modules.inventory.ledger_sqlalchemy import SqlAlchemyStockLedger
from tests.integration.factories import add_ingredient

NOW = datetime(2026, 12, 6, 1, tzinfo=UTC)
TODAY = FixedClock(NOW).today()


@pytest.fixture(autouse=True)
def fixed_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    settings = get_settings().model_copy(update={"app_fixed_now": NOW})
    monkeypatch.setattr(cli, "get_settings", lambda: settings)


def _counts(session: Session) -> dict[str, int]:
    return {
        table.name: session.execute(select(func.count()).select_from(table)).scalar_one()
        for table in Base.metadata.sorted_tables
    }


def test_seeds_expected_scale_and_consistent_history(session: Session) -> None:
    assert cli.main(["seed-load-test"]) == 0

    counts = _counts(session)
    assert counts[Ingredient.__tablename__] == 500
    assert counts[InventoryBatch.__tablename__] == 5_000
    assert counts[InventoryTransaction.__tablename__] == 20_000
    history = session.execute(
        select(InventoryTransaction.type, func.count()).group_by(InventoryTransaction.type)
    ).all()
    assert dict(history) == {
        TransactionType.RECEIPT: 5_000,
        TransactionType.ISSUE: 10_000,
        TransactionType.ADJUSTMENT: 5_000,
    }
    expiries = session.scalars(select(InventoryBatch.expiry_date))
    assert Counter(classify_expiry(expiry, TODAY, 3) for expiry in expiries) == {
        ExpiryStatus.EXPIRED: 1_000,
        ExpiryStatus.EXPIRES_TODAY: 1_500,
        ExpiryStatus.EXPIRING_SOON: 1_000,
        ExpiryStatus.NORMAL: 1_500,
    }
    levels = session.execute(stock_level_stmt(TODAY))
    assert (
        sum(is_low_stock(row.store_available_quantity, row.safety_stock_quantity) for row in levels)
        == 50
    )
    operator = session.scalars(select(Employee)).one()
    assert operator.is_active is False
    assert cli.find_stock_discrepancies(session) == []
    assert cli.main(["verify-stock"]) == 0
    assert cli.main(["seed-load-test"]) == 1
    assert _counts(session) == counts


def test_refuses_existing_business_data(session: Session) -> None:
    ingredient = add_ingredient(session)
    session.commit()
    before = _counts(session)

    assert cli.main(["seed-load-test"]) == 1
    assert session.get(Ingredient, ingredient.id) is not None
    assert _counts(session) == before


def test_refuses_production_before_connecting(monkeypatch: pytest.MonkeyPatch) -> None:
    settings = get_settings().model_copy(update={"app_env": "production"})
    monkeypatch.setattr(cli, "get_settings", lambda: settings)

    def unexpected_session() -> None:
        pytest.fail("production 拒絕執行前不能開啟資料庫連線")

    monkeypatch.setattr(cli, "get_session_factory", unexpected_session)
    assert cli.main(["seed-load-test"]) == 1


def test_refuses_when_soon_status_is_disabled(session: Session) -> None:
    session.execute(update(AlertSetting).values(warning_days=0))
    session.commit()
    before = _counts(session)

    assert cli.main(["seed-load-test"]) == 1
    assert _counts(session) == before


def test_refuses_warning_days_that_exceed_max_date(
    session: Session, capsys: pytest.CaptureFixture[str]
) -> None:
    session.execute(update(AlertSetting).values(warning_days=2_147_483_647))
    session.commit()
    before = _counts(session)

    assert cli.main(["seed-load-test"]) == 1
    assert "到期日超出 9999-12-31" in capsys.readouterr().err
    assert _counts(session) == before
    assert session.scalar(select(AlertSetting.warning_days)) == 2_147_483_647


def test_refuses_when_business_write_holds_table_lock(
    session: Session, capsys: pytest.CaptureFixture[str]
) -> None:
    # 第二個連線的空庫檢查看不到這筆未提交的食材，但它持有寫入鎖。
    ingredient = add_ingredient(session)
    before = _counts(session)

    assert cli.main(["seed-load-test"]) == 1
    assert "無法鎖定業務資料表" in capsys.readouterr().err
    assert _counts(session) == before
    session.commit()
    assert session.scalar(select(Ingredient.name)) == ingredient.name
    assert _counts(session) == before


def test_waits_for_transient_table_maintenance_lock(
    session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    # PostgreSQL 的 VACUUM 類維護使用這種表鎖。測試主動控制何時釋放。
    session.execute(text("LOCK TABLE supplier IN SHARE UPDATE EXCLUSIVE MODE"))
    inserted = []
    monkeypatch.setattr(cli, "insert_load_test_data", lambda *_args: inserted.append(True))
    waiting_for_supplier = text(
        """
        SELECT EXISTS (
            SELECT 1 FROM pg_locks
            WHERE relation = 'supplier'::regclass
              AND mode = 'ShareRowExclusiveLock'
              AND NOT granted
        )
        """
    )
    with ThreadPoolExecutor(max_workers=1) as executor:
        result = executor.submit(cli.main, ["seed-load-test"])
        try:
            deadline = monotonic() + 2
            while not session.scalar(waiting_for_supplier):
                assert not result.done(), "造資料不應立即因短暫鎖定而退出"
                assert monotonic() < deadline, "未觀察到對供應商資料表的鎖等待"
                sleep(0.02)
            assert not inserted
        finally:
            session.rollback()
        assert result.result(timeout=5) == 0
    assert inserted == [True]


def test_rolls_back_on_ledger_failure(session: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    before = _counts(session)

    def fail(*_args: object) -> None:
        raise RuntimeError("盤點寫入失敗")

    monkeypatch.setattr(SqlAlchemyStockLedger, "adjust", fail)
    with pytest.raises(RuntimeError, match="盤點寫入失敗"):
        cli.main(["seed-load-test"])

    assert _counts(session) == before
