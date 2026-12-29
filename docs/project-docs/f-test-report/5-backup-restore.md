<!-- F 文件 伍｜負責人：黃予岑｜演練完成：2026-11-30 -->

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
| TC-NFR06-01 | NFR-06 | P1 | Ops | 重啟資料庫與後端後，先前成功的進貨與領用仍存在 | 既有（11/30 演練通過）：`docker compose restart db`，重新連線後查詢筆數不變 |
| TC-NFR06-02 | NFR-06 | P1 | Ops | `backup.sh` 產生 `.dump` 與 `.counts`（`batches=`、`transactions=`、`alembic=`），exit 0 | 既有（11/30 演練通過）：斷言 `.counts` 的筆數等於資料庫實際筆數 |
| TC-NFR06-03 | NFR-06 | P0 | Ops | 還原往返：備份 → 再新增一筆領用 → 還原 → 批次與異動筆數等於 `.counts`，`verify-stock` exit 0，新增的領用消失 | 既有（11/30 演練通過）：新檔 `ops/test_backup_restore.py`，在獨立 compose 環境（D-2）執行。呼叫 `restore.sh` 前要關閉測試自己的資料庫連線（`engine.dispose()`），否則腳本的連線檢查會拒絕還原；還原後再重新連線查筆數 |
| TC-NFR06-04 | NFR-06 | P1 | Ops | `.counts` 的 alembic 版本與資料庫不同時拒絕，exit 1，資料庫未變 | 既有（11/30 演練通過）：複製 `.counts` 改成 `alembic=deadbeef` |
| TC-NFR06-05 | NFR-06 | P1 | Ops | 資料庫有其他連線（後端未停）時拒絕，exit 1 | 既有（11/30 演練通過）：測試內保持一條 psycopg 連線 |
| TC-NFR06-06 | NFR-06 | P1 | Ops | `.dump` 損壞時 `pg_restore --single-transaction` 失敗，資料庫維持原狀 | 既有（11/30 演練通過）：截斷 `.dump` 後半段；還原後筆數不變 |
| TC-NFR06-07 | NFR-06 | P2 | Ops | 參數錯誤（副檔名不是 `.dump`、檔案不存在、缺 `.counts`）時 exit 1，且不碰資料庫 | 既有（11/30 演練通過）：三個參數化案例 |
| TC-NFR06-08 | NFR-06 | P2 | Ops | 全新 volume（沒有 `alembic_version`）可以還原；還原後 `alembic upgrade head` 正常 | 既有（11/30 演練通過）：災難復原情境 |
| TC-NFR06-10 | NFR-06 | P3 | Shell | `backups/` 被 git 忽略，備份檔不會被 commit | 既有（11/30 演練通過）：`git check-ignore backups/x.dump` exit 0 |

## 五、演練結果

### （一）執行環境

| 項目 | 內容 |
| --- | --- |
| 演練日期 | 2026 年 11 月 30 日 |
| CPU | Intel Core i7-12700（12 核 20 執行緒） |
| 記憶體 | 64 GB（Docker Desktop 分配 31.2 GiB、20 CPU） |
| 作業系統 | Windows 11 家用版 25H2 |
| Docker | Docker Desktop 4.93.0（Engine 29.8.1、Compose v5.5.1） |
| 資料庫 | PostgreSQL 17（postgres:17-alpine），獨立 compose 專案 `foodflow-opstest`，埠 55432 |
| 其他 | Python 3.13.18、uv 0.13.10 |
| 測試資料 | `seed-demo` 示範資料：批次 21 筆、異動 21 筆，資料庫版本（alembic）0002 |

### （二）演練過程

1. **步驟 0～2**：四個環境變數檢查通過；演練容器 `foodflow-opstest-db-1` 啟動並綁在 `127.0.0.1:55432`；`alembic upgrade head` 與 `seed-demo` 完成，確認演練資料庫有 21 筆批次與 21 筆異動。
2. **第一次執行步驟 3**：11 個測試中 9 個通過，TC-NFR06-01、TC-NFR06-03 失敗，訊息為「演練資料庫沒有啟用中的員工」。原因是測試為了製造一筆新的領用，會找一個啟用中的員工當操作者，但 `seed-demo` 只建立停用的示範帳號。領用功能本身不檢查操作者是否啟用，所以這個限制是測試寫錯，不是備份還原的問題。
3. **修正**：測試改成使用任一員工（PR「fix(test): 備份還原演練改用任一員工做領用」），合併後在同一個演練環境重跑。
4. **第二次執行步驟 3**：11 個測試全部通過（`11 passed, 800 deselected in 83.06s`）。
5. **步驟 4**：在演練資料庫另外執行 `verify-stock`，輸出「庫存核對通過」，結束碼 0。
6. **步驟 5**：確認 `docker compose ls` 只有 `foodflow-opstest` 後執行 `down -v`，只移除演練環境的容器、volume 與網路；備份產生的 `.dump`（含帳號密碼雜湊）演練後刪除。

### （三）測試結果

| 個案編號 | 測試內容 | 結果 |
| --- | --- | --- |
| TC-NFR06-01 | 資料庫重啟後，先前的紀錄仍在 | 通過 |
| TC-NFR06-02 | `backup.sh` 產生 `.dump` 與 `.counts`，筆數與資料庫一致 | 通過 |
| TC-NFR06-03 | 還原往返：備份後新增的領用在還原後消失，筆數等於 `.counts`，`verify-stock` 通過 | 通過 |
| TC-NFR06-04 | `.counts` 的資料庫版本不同時拒絕還原 | 通過 |
| TC-NFR06-05 | 資料庫仍有其他連線時拒絕還原 | 通過 |
| TC-NFR06-06 | `.dump` 損壞時還原失敗，資料庫維持原狀 | 通過 |
| TC-NFR06-07 | 副檔名錯誤時拒絕，不碰資料庫 | 通過 |
| TC-NFR06-07 | 備份檔不存在時拒絕，不碰資料庫 | 通過 |
| TC-NFR06-07 | 缺少 `.counts` 時拒絕，不碰資料庫 | 通過 |
| TC-NFR06-08 | 全新 volume 可以還原，之後 `alembic upgrade head` 正常 | 通過 |
| TC-NFR06-10 | `backups/` 被 git 忽略，備份檔不會被 commit | 通過 |

### （四）備份內容

每次備份產生的 `.counts`：

```
batches=21
transactions=21
alembic=0002
```

還原後的 `verify-stock`：

```
庫存核對通過
```

### （五）結論

備份與還原流程符合 NFR-06：資料庫重啟後紀錄保留；備份可完整還原，還原後批次與異動筆數一致，庫存核對通過。版本不符、仍有連線或參數錯誤時，腳本會在還原前拒絕執行。損壞的備份若造成 pg_restore 失敗，還原交易會回滾，資料庫維持原狀。若還原完成後的庫存核對或筆數比對失敗，資料庫已套用備份內容，需用演練前的備份復原。

### （六）執行證據

本章保留原始執行者提供的終端輸出、個案結果，以及庫存核對摘要。原始畫面未隨文件保存。
