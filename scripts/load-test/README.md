# NFR-07 負載測試

從儲存庫根目錄執行以下 PowerShell 指令。PostgreSQL 17 使用既有 Compose 的獨立專案 `foodflow-load`，API 與 k6 只在這個專案的私有 Docker 網路互通。Windows 主機執行 Docker 指令，Python、Ruff、pytest 與 k6 都在 Linux 容器中執行。

## 建立演練環境

首次使用空的 `foodflow-load_db-data` 資料卷，並保留同一個 PowerShell 工作階段的環境變數。重跑時維持既有資料庫帳密，用 `docker compose --env-file .env.example -p foodflow-load exec db createdb -U foodflow_load foodflow_load_next` 建立一個新的空資料庫，再把 `$loadDb` 的資料庫名稱改成 `foodflow_load_next`。

```powershell
$env:POSTGRES_USER = 'foodflow_load'
$env:POSTGRES_DB = 'foodflow_load'
$env:POSTGRES_PASSWORD = [guid]::NewGuid().ToString('N')
$env:POSTGRES_PORT = '55438'
$env:LOAD_ADMIN_USER = 'load-admin'
$env:LOAD_STAFF_PASSWORD = [guid]::NewGuid().ToString('N')

docker compose --env-file .env.example -p foodflow-load up -d --wait db
docker pull grafana/k6:1.6.1

$loadBackend = (Resolve-Path backend).Path
$loadDb = "postgresql+psycopg://${env:POSTGRES_USER}:${env:POSTGRES_PASSWORD}@db/${env:POSTGRES_DB}"
$loadClock = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
$loadSecret = [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')
$loadImage = 'ghcr.io/astral-sh/uv:python3.13-trixie-slim'
$loadContainerArgs = @(
    '--network', 'foodflow-load_default',
    '--mount', "type=bind,source=$loadBackend,target=/workspace/backend,readonly",
    '-v', 'foodflow-load_venv:/venv', '-w', '/workspace/backend',
    '-e', 'UV_PROJECT_ENVIRONMENT=/venv', '-e', "DATABASE_URL=$loadDb",
    '-e', 'APP_ENV=test', '-e', "APP_FIXED_NOW=$loadClock", '-e', "JWT_SECRET=$loadSecret",
    '-e', 'AUTH_COOKIE_NAME=foodflow_session', '-e', 'AUTH_COOKIE_SECURE=false'
)

docker run --rm @loadContainerArgs $loadImage sh -ec 'uv sync --locked && /venv/bin/alembic upgrade head && /venv/bin/python -m app.cli seed-load-test && /venv/bin/python -m app.cli verify-stock'
```

保存造資料指令與首次 `verify-stock` 的輸出。應看到 500 項食材、5,000 個批次、20,000 筆異動，並確認 exit 0。`APP_FIXED_NOW` 固定同一輪的日期，讓效期篩選跨午夜仍可重現。預設預警天數 3 天，食材名稱格式為 `load-ingredient-0001` 至 `load-ingredient-0500`。

預警天數為 0 或設定會使測資到期日超出 9999-12-31 時，`seed-load-test` 會回報原因並以 exit 1 停止。若有互斥的業務資料表鎖，每個鎖最多等待 3 秒。逾時即回報原因、回滾並以 exit 1 停止。

建立管理者時，帳號輸入 `load-admin`，並使用演練專用密碼。k6 在 setup 建立對應的員工測試帳號。

```powershell
docker run --rm -it @loadContainerArgs $loadImage /venv/bin/python -m app.cli create-admin
docker run -d --name foodflow-load-api @loadContainerArgs $loadImage /venv/bin/uvicorn app.main:create_app --factory --host 0.0.0.0
docker logs foodflow-load-api
```

用不回顯的提示設定 k6 的管理者密碼。

```powershell
$loadAdminSecret = Read-Host -AsSecureString '壓測管理者密碼'
$env:LOAD_ADMIN_PASSWORD = [System.Net.NetworkCredential]::new('', $loadAdminSecret).Password
```

## 執行並保存證據

```powershell
./scripts/load-test/run.ps1 -OutputDirectory docs/f-test-report/evidence/nfr07-your-run
```

執行器先跑 2 VU、15 秒 smoke，再依序執行 10 VU 驗收、50／100／200 VU 階梯測試和帳號修改觀察。各正式情境 3 分鐘，每個 VU 一次送出一筆請求，回應後等 1 秒。若只跑 smoke，加 `-SmokeOnly` 並指定獨立輸出目錄。若只補做帳號修改觀察，加 `-ObservationOnly`。一輪連續共約 28 分鐘，另有容器啟動和帳號準備時間。

Smoke 在 setup 分別檢查食材批次清單與批次異動歷程的回應，並在量測階段要求查詢與成功領用各至少一筆、零失敗。

報廢待審核流程依 D-1 標為阻擋。混合情境的兩個寫入 VU 都送領用，每筆用獨立 `Idempotency-Key`，階梯測試維持 80% 查詢、20% 領用。帳號修改觀察先只執行 1 個員工領用 VU，下一個情境用同樣的員工領用流量並加 1 個管理者 VU 更新觀察帳號。

- 各 JSON 的 `load_*` 是量測期間的請求結果，登入、測資識別與建立測試帳號屬於 setup。總請求數用 `load_requests.values.count`，RPS 用同一計數器的 `rate`，失敗筆數與比例用 `load_failed.values.passes` 與 `rate`（在 Rate 中，`true` 代表該筆失敗），查詢 P95 用 `query_duration.values["p(95)"]`。各 API 有各自的計數、失敗率、5xx 與回應時間。
- 10 VU 驗收至少需要一筆已量測查詢，查詢 P95 ≤ 3 秒且整體失敗率 < 1%。混合情境另要求至少一筆領用收到 HTTP 200、`issue_5xx` 為 0 及 `verify-stock` exit 0。遇到驗收門檻失敗，執行器保存摘要並繼續，整輪收集後回傳 exit 99。階梯與觀察只記測值。
- `run-status.tsv` 保存每個 k6 exit code。混合、階梯和觀察各有一份庫存核對紀錄，依序存於 `verify-stock-after-mixed.txt`、`verify-stock-after-staircase.txt`、`verify-stock-final.txt`。每份包含標準輸出、錯誤輸出與退出碼。另記主機和 Docker VM 的 CPU 與記憶體、主機 OS、Docker／Compose／PostgreSQL／k6 版本，填入 F 報告。

若階梯跑完後觀察情境卡在 setup，執行器會保留此前的摘要與階梯後庫存核對，記錄該場退出碼並回報失敗。記錄錯誤時間，先核對庫存，再手動重啟隔離 API，確認 `GET /health` 回 200 後用新輸出目錄補跑觀察。將重啟及健康檢查結果一併記錄在報告。

```powershell
docker exec foodflow-load-api /venv/bin/python -m app.cli verify-stock
if ($LASTEXITCODE -ne 0) { throw 'Stock check failed.' }
docker restart -t 5 foodflow-load-api
@'
import time
from urllib.request import urlopen

for attempt in range(15):
    try:
        with urlopen("http://127.0.0.1:8000/health", timeout=2) as response:
            print(response.status, response.read().decode())
            break
    except OSError:
        if attempt == 14:
            raise
        time.sleep(1)
'@ | docker exec -i foodflow-load-api /venv/bin/python -
if ($LASTEXITCODE -ne 0) { throw 'Health check failed.' }
./scripts/load-test/run.ps1 -OutputDirectory docs/f-test-report/evidence/nfr07-your-run/observation -ObservationOnly
```

## 重跑造資料整合測試

pytest 會在每個個案間清空測試庫。先在同一個隔離專案建立另一個名稱以 `_test` 結尾的資料庫，供整合測試使用。挑在 k6 前後執行，避免兩項測試爭用資源。

```powershell
docker compose --env-file .env.example -p foodflow-load exec db createdb -U foodflow_load foodflow_load_test
$loadTestDb = "postgresql+psycopg://${env:POSTGRES_USER}:${env:POSTGRES_PASSWORD}@db/foodflow_load_test"
docker run --rm @loadContainerArgs -e "TEST_DATABASE_URL=$loadTestDb" $loadImage sh -ec '/venv/bin/ruff check --no-cache app tests && /venv/bin/pytest -p no:cacheprovider tests/integration/test_seed_load_test.py tests/integration/test_seed_demo.py tests/integration/test_stock_ledger_contract.py'
```

## 停止演練服務

停止演練服務並保留資料卷供核對。再跑新一輪時先準備新的空壓測庫。

```powershell
docker stop foodflow-load-api
docker rm foodflow-load-api
docker compose --env-file .env.example -p foodflow-load stop db
Remove-Item Env:LOAD_ADMIN_PASSWORD
```
