<!-- F 文件 伍｜負責人：黃予岑｜截止：12/9 -->

# 伍、備份與還原演練

## 一、演練目標

驗證 SRS NFR-06：資料庫重啟後紀錄仍在；備份後可以還原，還原後批次與異動筆數一致，`verify-stock` 通過。

## 二、演練環境

`restore.sh` 會用 `pg_restore --clean` 覆蓋目標資料庫，所以演練一律在獨立的 compose 環境執行，不碰開發資料庫：

- `COMPOSE_PROJECT_NAME=foodflow-opstest`
- `POSTGRES_PORT=55432`
- `DATABASE_URL=postgresql+psycopg://foodflow:<密碼>@127.0.0.1:55432/foodflow`
- `TEST_DATABASE_URL=postgresql+psycopg://foodflow:<密碼>@127.0.0.1:55432/foodflow`（與 `DATABASE_URL` 相同）

後兩個變數不能省略：`alembic`、`seed-demo`，以及 `restore.sh` 內建的 `verify-stock` 都在 `backend/` 執行，預設會讀 `.env` 的 `DATABASE_URL`（5432 的開發資料庫）。跑 pytest 時，`backend/tests/conftest.py` 還會把 `DATABASE_URL` 換成 `TEST_DATABASE_URL`，所以兩個都要指向 55432。環境變數會蓋過 `.env`，要先在同一個 shell 設好。

`ops` 測試平常不跑：`backend/pyproject.toml` 要註冊 `ops` marker，並在 `addopts` 加 `-m "not ops"`，和 `ops/test_backup_restore.py` 放在同一個 PR。否則 CI 的 `uv run pytest` 會收進這些測試，加上 `filterwarnings = ["error"]`，未註冊的 marker 會直接報錯。

## 三、演練步驟

| 步驟 | 動作 | 通過條件 |
| --- | --- | --- |
| 0 | 檢查四個環境變數：`COMPOSE_PROJECT_NAME` 為 `foodflow-opstest`、`POSTGRES_PORT` 為 `55432`、`DATABASE_URL` 與 `TEST_DATABASE_URL` 都含 `:55432/` | 四個值都正確；任一不符立即停止 |
| 1 | `docker compose up -d db` | 容器名稱含 `foodflow-opstest` |
| 2 | 在同一個 shell、`backend/` 目錄執行 `uv run alembic upgrade head`、`uv run python -m app.cli seed-demo` | exit 0；用 `docker compose exec db psql` 確認演練資料庫有資料 |
| 3 | 執行下表個案（`uv run pytest -m ops`） | 全部通過 |
| 4 | 保存 pytest 輸出、`.counts`、`verify-stock` 輸出 | 放進本章附錄 |
| 5 | `docker compose down -v` | 只移除演練環境的 volume |

## 四、測試個案

| 個案編號 | 需求編號 | 優先級 | 層級 | 測試內容 | 對應自動化測試 |
| --- | --- | --- | --- | --- | --- |
| TC-NFR06-01 | NFR-06 | P1 | Ops | 重啟資料庫與後端後，先前成功的進貨與領用仍存在 | **新增**：`docker compose restart db`，重新連線後查詢筆數不變 |
| TC-NFR06-02 | NFR-06 | P1 | Ops | `backup.sh` 產生 `.dump` 與 `.counts`（`batches=`、`transactions=`、`alembic=`），exit 0 | **新增**：斷言 `.counts` 的筆數等於資料庫實際筆數 |
| TC-NFR06-03 | NFR-06 | P0 | Ops | 還原往返：備份 → 再新增一筆領用 → 還原 → 批次與異動筆數等於 `.counts`，`verify-stock` exit 0，新增的領用消失 | **新增**：新檔 `ops/test_backup_restore.py`，在獨立 compose 環境（D-2）執行。呼叫 `restore.sh` 前要關閉測試自己的資料庫連線（`engine.dispose()`），否則腳本的連線檢查會拒絕還原；還原後再重新連線查筆數 |
| TC-NFR06-04 | NFR-06 | P1 | Ops | `.counts` 的 alembic 版本與資料庫不同時拒絕，exit 1，資料庫未變 | **新增**：複製 `.counts` 改成 `alembic=deadbeef` |
| TC-NFR06-05 | NFR-06 | P1 | Ops | 資料庫有其他連線（後端未停）時拒絕，exit 1 | **新增**：測試內保持一條 psycopg 連線 |
| TC-NFR06-06 | NFR-06 | P1 | Ops | `.dump` 損壞時 `pg_restore --single-transaction` 失敗，資料庫維持原狀 | **新增**：截斷 `.dump` 後半段；還原後筆數不變 |
| TC-NFR06-07 | NFR-06 | P2 | Ops | 參數錯誤（副檔名不是 `.dump`、檔案不存在、缺 `.counts`）時 exit 1，且不碰資料庫 | **新增**：三個參數化案例 |
| TC-NFR06-08 | NFR-06 | P2 | Ops | 全新 volume（沒有 `alembic_version`）可以還原；還原後 `alembic upgrade head` 正常 | **新增**：災難復原情境 |
| TC-NFR06-10 | NFR-06 | P3 | Shell | `backups/` 被 git 忽略，備份檔不會被 commit | **新增**：`git check-ignore backups/x.dump` exit 0 |

## 五、演練結果

<!-- TODO 黃予岑：12/9 前演練，填入結果與截圖 -->

（待填）
