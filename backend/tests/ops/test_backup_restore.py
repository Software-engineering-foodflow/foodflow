"""備份還原演練（NFR-06）：TC-NFR06-01～08、TC-NFR06-10。

這些測試會重啟資料庫、用 restore.sh 覆蓋資料庫，甚至刪掉 volume，所以：

- 預設被 deselect（pyproject.toml 的 addopts 有 -m "not ops"），CI 與平常的 uv run pytest 都不會跑。
  命令列另給 -m 會蓋掉 addopts 的 -m；萬一被選進來，第 0 步的環境檢查也會先擋下。
- 只能在獨立 compose 環境執行（測試設計 D-2）。fixture 會先檢查四個環境變數，任一不符就失敗，
  不會呼叫任何腳本或 docker 指令。
- 執行前要先完成演練步驟 0～2（環境變數、docker compose up -d db、
  alembic upgrade head、seed-demo），然後在 backend/ 以 Git Bash 執行：uv run pytest -m ops

測試自己的資料庫連線一律用 NullPool，查完就關；否則 restore.sh 的連線檢查會拒絕還原。
"""

import os
import re
import shutil
import subprocess
import time
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from sqlalchemy import Engine, create_engine, func, make_url, select, text
from sqlalchemy.exc import ArgumentError, OperationalError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.core.clock import SystemClock
from app.core.enums import GoodsReceiptStatus, TransactionType
from app.core.uow import SqlAlchemyUnitOfWork
from app.db.models import Employee, GoodsReceipt, InventoryBatch, InventoryTransaction
from app.modules.inventory.ledger_sqlalchemy import SqlAlchemyStockLedger
from app.modules.issue.repository_sqlalchemy import SqlAlchemyIssueRepository
from app.modules.issue.service import IssueLineInput, IssueService
from app.modules.issue.strategies import FefoStrategy, ManualStrategy

pytestmark = pytest.mark.ops

REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND_ROOT = REPO_ROOT / "backend"
DRILL_PROJECT = "foodflow-opstest"
DRILL_PORT = 55432
COMMAND_TIMEOUT = 300
DUMP_LINE = re.compile(r"backups/foodflow-\d{8}-\d{6}\.dump")


# --- 第 0 步：環境檢查 -------------------------------------------------------


def _url_problem(name: str) -> str | None:
    value = os.environ.get(name)
    if not value:
        return f"{name} 沒有設定"
    try:
        url = make_url(value)
    except ArgumentError:
        return f"{name} 不是合法的資料庫 URL"
    if url.port != DRILL_PORT or url.host not in {"127.0.0.1", "localhost"}:
        return f"{name} 沒有指向 127.0.0.1:{DRILL_PORT}：{url.render_as_string()}"
    return None


@pytest.fixture(scope="session", autouse=True)
def drill_env() -> dict[str, str]:
    """演練步驟第 0 步：四個環境變數都指向演練環境，才准呼叫任何腳本或連資料庫。

    TEST_DATABASE_URL 要直接設在環境變數：tests/conftest.py 會用它蓋掉 DATABASE_URL，
    如果只寫在 .env，DATABASE_URL 會被換成開發用的測試資料庫。
    """
    problems = [
        problem
        for problem in (
            None
            if os.environ.get("COMPOSE_PROJECT_NAME") == DRILL_PROJECT
            else f"COMPOSE_PROJECT_NAME 不是 {DRILL_PROJECT}："
            f"{os.environ.get('COMPOSE_PROJECT_NAME')!r}",
            None
            if os.environ.get("POSTGRES_PORT") == str(DRILL_PORT)
            else f"POSTGRES_PORT 不是 {DRILL_PORT}：{os.environ.get('POSTGRES_PORT')!r}",
            _url_problem("DATABASE_URL"),
            _url_problem("TEST_DATABASE_URL"),
        )
        if problem
    ]
    if problems:
        pytest.fail("環境變數錯誤，停止演練：\n" + "\n".join(problems), pytrace=False)
    return {**os.environ, "PYTHONIOENCODING": "utf-8"}


# --- 指令 -------------------------------------------------------------------


def _bash() -> str:
    """Windows 要用 Git Bash；PATH 上的 bash 可能是 WSL 的 System32\\bash.exe。"""
    if override := os.environ.get("OPS_BASH"):
        return override
    if os.name == "nt" and (git := shutil.which("git")):
        candidate = Path(git).resolve().parents[1] / "bin" / "bash.exe"
        if candidate.exists():
            return str(candidate)
    bash = shutil.which("bash")
    assert bash, "找不到 bash，請安裝 Git Bash 或設定 OPS_BASH"
    return bash


def _run(env: dict[str, str], *args: str, cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(args),
        env=env,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=COMMAND_TIMEOUT,
    )


def run_script(env: dict[str, str], script: str, *args: str) -> subprocess.CompletedProcess:
    return _run(env, _bash(), f"scripts/{script}", *args)


def compose(env: dict[str, str], *args: str) -> subprocess.CompletedProcess:
    result = _run(env, "docker", "compose", *args)
    assert result.returncode == 0, result.stderr
    return result


def verify_stock(env: dict[str, str]) -> subprocess.CompletedProcess:
    return _run(env, "uv", "run", "python", "-m", "app.cli", "verify-stock", cwd=BACKEND_ROOT)


def restore(env: dict[str, str], dump: Path) -> subprocess.CompletedProcess:
    return run_script(env, "restore.sh", str(dump), "--yes")


def backup(env: dict[str, str]) -> tuple[Path, Path]:
    """跑 backup.sh，回傳 (.dump, .counts)。檔名精確到秒，同一秒內重跑會被拒絕，所以等一秒再試。"""
    for _ in range(3):
        result = run_script(env, "backup.sh")
        if result.returncode == 0:
            match = DUMP_LINE.search(result.stdout)
            assert match, result.stdout
            dump = REPO_ROOT / match.group(0)
            return dump, dump.with_suffix(".counts")
        assert "已存在" in result.stderr, result.stderr
        time.sleep(1)
    pytest.fail("backup.sh 連續三次撞到同名備份檔")


def read_counts(counts: Path) -> dict[str, str]:
    lines = counts.read_text(encoding="utf-8").splitlines()
    return dict(line.split("=", 1) for line in lines if "=" in line)


# --- 資料庫 -----------------------------------------------------------------


@pytest.fixture
def engine(drill_env) -> Iterator[Engine]:
    engine = create_engine(os.environ["DATABASE_URL"], poolclass=NullPool)
    yield engine
    engine.dispose()


def wait_for_db(env: dict[str, str], engine: Engine, timeout: float = 60) -> None:
    """等 db 真的能從 TCP 連上。

    healthcheck 的 pg_isready 走容器內 unix socket；全新 volume 初始化時，postgres 映像會先起一個
    只聽 socket 的暫時伺服器跑 initdb，這時 up --wait 就會返回，但 55432 還連不上。
    """
    compose(env, "up", "-d", "--wait", "db")
    deadline = time.monotonic() + timeout
    while True:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except OperationalError:
            assert time.monotonic() < deadline, f"{timeout} 秒內連不上演練資料庫"
            time.sleep(1)


def db_counts(engine: Engine) -> dict[str, str]:
    """與 backup.sh 寫進 .counts 的三個值同一格式。"""
    with engine.connect() as connection:
        return {
            "batches": str(connection.scalar(select(func.count()).select_from(InventoryBatch))),
            "transactions": str(
                connection.scalar(select(func.count()).select_from(InventoryTransaction))
            ),
            "alembic": connection.scalar(text("SELECT version_num FROM alembic_version")),
        }


def has_alembic_table(engine: Engine) -> bool:
    with engine.connect() as connection:
        return connection.scalar(text("SELECT to_regclass('public.alembic_version') IS NOT NULL"))


def issue_count(engine: Engine, operation_group_id: UUID) -> int:
    with engine.connect() as connection:
        return connection.scalar(
            select(func.count())
            .select_from(InventoryTransaction)
            .where(
                InventoryTransaction.type == TransactionType.ISSUE,
                InventoryTransaction.operation_group_id == operation_group_id,
            )
        )


def add_one_issue(engine: Engine) -> UUID:
    """經 IssueService 照 FEFO 領用 1 個單位，製造與備份不同的資料。"""
    with Session(engine) as session:
        # seed-demo 只建立停用的「示範資料」帳號；IssueService 不檢查操作者是否啟用，
        # 演練只需要一個合法的 operator_id，所以不限定啟用中的員工。
        operator = session.scalar(select(Employee).order_by(Employee.id))
        assert operator, "演練資料庫沒有任何員工，請先執行 seed-demo"
        service = IssueService(
            SqlAlchemyIssueRepository(session),
            SqlAlchemyStockLedger(session),
            SqlAlchemyUnitOfWork(session),
            SystemClock(),
            default_strategy=FefoStrategy(),
            manual_strategy=ManualStrategy(),
        )
        option = next(
            (
                item
                for item in service.list_ingredients()
                if item.ingredient.available_quantity >= Decimal("1")
            ),
            None,
        )
        assert option, "演練資料庫沒有可領用 1 個單位的食材，請執行 seed-demo --reset"
        ingredient_id = option.ingredient.id
        suggestion = service.suggest(ingredient_id, quantity=Decimal("1"))
        lines = [
            IssueLineInput(line.batch.id, line.quantity)
            for line in suggestion.lines
            if line.quantity > 0
        ]
        key = uuid4()
        service.issue(ingredient_id, lines, idempotency_key=key, operator_id=operator.id)
    return key


@pytest.fixture(scope="session")
def seeded(drill_env) -> None:
    """演練步驟 1～2 要先做完：容器屬於演練專案、資料庫名稱與容器一致、已有示範資料。"""
    services = compose(drill_env, "ps", "--status", "running", "--services").stdout.split()
    assert "db" in services, "演練環境的 db 沒有在執行，請先 docker compose up -d --wait db"
    container_db = compose(drill_env, "exec", "-T", "db", "printenv", "POSTGRES_DB").stdout.strip()
    url_db = make_url(os.environ["DATABASE_URL"]).database
    assert url_db == container_db, (
        f"DATABASE_URL 連的是 {url_db}，但 backup.sh 備份的是容器的 {container_db}"
    )
    engine = create_engine(os.environ["DATABASE_URL"], poolclass=NullPool)
    try:
        assert has_alembic_table(engine), "請先執行 uv run alembic upgrade head"
        assert int(db_counts(engine)["batches"]) > 0, "請先執行 uv run python -m app.cli seed-demo"
    finally:
        engine.dispose()


def remove_backup(dump: Path) -> None:
    """備份含帳號密碼雜湊（R-11），不當證據保存的備份用完就刪。"""
    dump.unlink(missing_ok=True)
    dump.with_suffix(".counts").unlink(missing_ok=True)


@pytest.fixture
def baseline(drill_env, seeded, engine) -> Iterator[tuple[Path, Path]]:
    """測試前先做一份有效備份，給拒絕情境複製或竄改；測試結束後刪除。"""
    dump, counts = backup(drill_env)
    assert read_counts(counts) == db_counts(engine)
    yield dump, counts
    remove_backup(dump)


def copy_backup(source: tuple[Path, Path], target_dir: Path, name: str = "copy") -> Path:
    dump, counts = source
    target = target_dir / f"{name}.dump"
    shutil.copyfile(dump, target)
    shutil.copyfile(counts, target.with_suffix(".counts"))
    return target


# --- 個案 -------------------------------------------------------------------


def test_nfr06_01_records_survive_database_restart(drill_env, seeded, engine) -> None:
    """TC-NFR06-01：重啟資料庫後，先前成功的進貨與領用仍在。

    為了有一筆「先前成功的領用」會真的扣庫存，所以先備份、結束時還原，不讓演練資料越用越少。
    """
    snapshot, _ = backup(drill_env)
    try:
        key = add_one_issue(engine)
        with engine.connect() as connection:
            confirmed = connection.scalar(
                select(func.count())
                .select_from(GoodsReceipt)
                .where(GoodsReceipt.status == GoodsReceiptStatus.CONFIRMED)
            )
        before = db_counts(engine)
        assert confirmed > 0

        compose(drill_env, "restart", "db")
        wait_for_db(drill_env, engine)

        # 新的 NullPool 連線，等同後端重啟後重新連線。
        assert db_counts(engine) == before
        assert issue_count(engine, key) >= 1
        with engine.connect() as connection:
            assert (
                connection.scalar(
                    select(func.count())
                    .select_from(GoodsReceipt)
                    .where(GoodsReceipt.status == GoodsReceiptStatus.CONFIRMED)
                )
                == confirmed
            )
    finally:
        wait_for_db(drill_env, engine)
        restored = restore(drill_env, snapshot)
        remove_backup(snapshot)
    assert restored.returncode == 0, restored.stderr


def test_nfr06_02_backup_writes_dump_and_matching_counts(drill_env, seeded, engine) -> None:
    """TC-NFR06-02：backup.sh 產生 .dump 與 .counts，筆數與 schema 版本等於資料庫實際值。"""
    expected = db_counts(engine)

    dump, counts = backup(drill_env)

    assert dump.is_file() and dump.stat().st_size > 0
    assert counts.is_file()
    values = read_counts(counts)
    assert set(values) == {"batches", "transactions", "alembic"}
    assert values == expected


def test_nfr06_03_restore_round_trip_matches_counts_and_verify_stock(
    drill_env, seeded, engine
) -> None:
    """TC-NFR06-03：備份 → 再領用一筆 → 還原：筆數回到 .counts，verify-stock 通過，新領用消失。"""
    dump, counts = backup(drill_env)
    key = add_one_issue(engine)
    assert issue_count(engine, key) >= 1
    assert db_counts(engine) != read_counts(counts)

    restored = restore(drill_env, dump)

    assert restored.returncode == 0, restored.stderr
    assert "還原驗證通過" in restored.stdout
    assert db_counts(engine) == read_counts(counts)
    assert issue_count(engine, key) == 0
    checked = verify_stock(drill_env)
    assert checked.returncode == 0, checked.stderr


def test_nfr06_04_alembic_mismatch_is_rejected(drill_env, baseline, engine, tmp_path) -> None:
    """TC-NFR06-04：.counts 的 alembic 版本與資料庫不同時拒絕，資料庫不變。"""
    dump = copy_backup(baseline, tmp_path)
    counts = dump.with_suffix(".counts")
    counts.write_text(
        re.sub(r"^alembic=.*$", "alembic=deadbeef", counts.read_text(encoding="utf-8"), flags=re.M),
        encoding="utf-8",
    )
    before = db_counts(engine)

    result = restore(drill_env, dump)

    assert result.returncode == 1
    assert "schema 版本不同" in result.stderr
    assert db_counts(engine) == before


def test_nfr06_05_open_connection_is_rejected(drill_env, baseline, engine) -> None:
    """TC-NFR06-05：資料庫還有其他連線（後端未停）時拒絕還原。"""
    dump, _ = baseline
    before = db_counts(engine)

    with engine.connect() as held:
        held.execute(text("SELECT 1"))
        result = restore(drill_env, dump)

    assert result.returncode == 1
    assert "其他連線" in result.stderr
    assert db_counts(engine) == before


def test_nfr06_06_corrupt_dump_leaves_database_unchanged(
    drill_env, baseline, engine, tmp_path
) -> None:
    """TC-NFR06-06：.dump 被截斷時 pg_restore --single-transaction 失敗，資料庫維持原狀。"""
    dump = copy_backup(baseline, tmp_path, "truncated")
    data = dump.read_bytes()
    dump.write_bytes(data[: len(data) // 2])
    before = db_counts(engine)

    result = restore(drill_env, dump)

    assert result.returncode == 1
    assert "pg_restore 失敗" in result.stderr
    assert db_counts(engine) == before
    checked = verify_stock(drill_env)
    assert checked.returncode == 0, checked.stderr


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("wrong-extension", "副檔名必須是 .dump"),
        ("missing-dump", "找不到備份檔"),
        ("missing-counts", "找不到對應的筆數檔"),
    ],
    ids=["wrong-extension", "missing-dump", "missing-counts"],
)
def test_nfr06_07_bad_arguments_exit_before_touching_database(
    drill_env, baseline, engine, tmp_path, case, message
) -> None:
    """TC-NFR06-07：參數錯誤在動資料庫前就 exit 1。"""
    dump = copy_backup(baseline, tmp_path)
    if case == "wrong-extension":
        target = dump.rename(dump.with_suffix(".sql"))
    elif case == "missing-dump":
        target = tmp_path / "does-not-exist.dump"
    else:
        dump.with_suffix(".counts").unlink()
        target = dump
    before = db_counts(engine)

    result = restore(drill_env, target)

    assert result.returncode == 1
    assert message in result.stderr
    assert "即將用" not in result.stdout  # 還沒走到確認與還原
    assert db_counts(engine) == before


def test_nfr06_08_restore_into_fresh_volume(drill_env, baseline, engine) -> None:
    """TC-NFR06-08：全新 volume（沒有 alembic_version）可以還原，之後 alembic upgrade head 正常。"""
    dump, counts = baseline

    compose(drill_env, "down", "-v")
    wait_for_db(drill_env, engine)
    assert not has_alembic_table(engine)

    restored = restore(drill_env, dump)

    assert restored.returncode == 0, restored.stderr
    assert db_counts(engine) == read_counts(counts)
    upgraded = _run(drill_env, "uv", "run", "alembic", "upgrade", "head", cwd=BACKEND_ROOT)
    assert upgraded.returncode == 0, upgraded.stderr


def test_nfr06_10_backups_are_git_ignored(drill_env) -> None:
    """TC-NFR06-10：backups/ 被 git 忽略，備份檔不會被 commit。"""
    for name in ("backups/x.dump", "backups/x.counts"):
        result = _run(drill_env, "git", "check-ignore", "-q", name)
        assert result.returncode == 0, f"{name} 沒有被 .gitignore 忽略"
