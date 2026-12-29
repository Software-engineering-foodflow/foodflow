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
./scripts/load-test/run.ps1 -OutputDirectory docs/project-docs/f-test-report/evidence/nfr07-your-run
```

執行器先跑 2 VU、15 秒 smoke，再依序執行 10 VU 驗收、50／100／200 VU 階梯測試和帳號修改觀察。各正式情境 3 分鐘，每個 VU 一次送出一筆請求，回應後等 1 秒。若只跑 smoke，加 `-SmokeOnly` 並指定獨立輸出目錄。若只補做帳號修改觀察，加 `-ObservationOnly`。一輪連續共約 28 分鐘，另有容器啟動和帳號準備時間。

Smoke 在 setup 分別檢查食材批次清單與批次異動歷程的回應，並在量測階段要求查詢與成功領用各至少一筆、零失敗。

D-1 修正後，混合情境與階梯維持 80% 查詢、20% 寫入，每個寫入 VU 交替送領用與報廢，每筆用獨立 `Idempotency-Key`。帳號修改觀察先只執行 1 個員工領用 VU，下一個情境用同樣的員工領用流量並加 1 個管理者 VU 更新觀察帳號。

- 各 JSON 的 `load_*` 是量測期間的請求結果，登入、測資識別與建立測試帳號屬於 setup。總請求數用 `load_requests.values.count`，RPS 用同一計數器的 `rate`，失敗筆數與比例用 `load_failed.values.passes` 與 `rate`（在 Rate 中，`true` 代表該筆失敗），查詢 P95 用 `query_duration.values["p(95)"]`。各 API 有各自的計數、失敗率、5xx 與回應時間。
- 10 VU 驗收至少需要一筆已量測查詢，查詢 P95 ≤ 3 秒且整體失敗率 < 1%。混合情境另要求至少一筆領用收到 HTTP 200、`issue_5xx` 為 0 及 `verify-stock` exit 0。遇到驗收門檻失敗，執行器保存摘要並繼續，整輪收集後回傳 exit 99。階梯與觀察只記測值。
- `run-status.tsv` 保存每個 k6 exit code。混合、階梯和觀察各有一份庫存核對紀錄，依序存於 `verify-stock-after-mixed.txt`、`verify-stock-after-staircase.txt`、`verify-stock-final.txt`。每份包含標準輸出、錯誤輸出與退出碼。另記主機和 Docker VM 的 CPU 與記憶體、主機 OS、Docker／Compose／PostgreSQL／k6 版本，填入 F 報告。

## 100 人容量目標

重跑 12/16 改善後的容量測試時，使用新演練庫，將上方 API 啟動指令換成下列四程序版本。等四個程序都完成啟動，依上方步驟設定管理者密碼，再執行第二行。

```powershell
docker run -d --name foodflow-load-api @loadContainerArgs $loadImage /venv/bin/uvicorn app.main:create_app --factory --host 0.0.0.0 --workers 4
./scripts/load-test/run.ps1 -CapacityOnly -OutputDirectory docs/project-docs/f-test-report/evidence/nfr07-your-capacity-run
```

每個程序在 ASGI 入口允許 5 個 API 請求同時處理，其他請求先排隊。四個程序各自建立連線池，常駐容量合計 20，需保留健康檢查與其他服務的連線餘裕。請一併記錄 CPU、記憶體、程序數及資料庫版本。

先跑 smoke，再依序跑 100、75、50 VU（各 3 分鐘），逐場核對庫存。每級查詢 P95 ≤ 3 秒、失敗率 < 1%、領用及報廢各至少成功一次且寫入 5xx 為零才通過。容量門檻由 PowerShell 讀取 JSON 判定，未達標會在三場結束後回傳 99。原有 10 VU 的 NFR-07 驗收獨立執行。

### 階梯式加壓

使用相同的四程序設定，從新的演練庫啟動，改用下列指令。先跑 smoke，再依序執行 50、75、100、150、200 VU，每級 3 分鐘。每級獨立啟動 k6，沿用 API 與資料庫，場間核對庫存。150、200 VU 用來觀察超過目標後的表現。執行器會對所有級距套用同一門檻，若回傳 99，請查看哪個級距未達標。

```powershell
./scripts/load-test/run.ps1 -AscendingOnly -OutputDirectory docs/project-docs/f-test-report/evidence/nfr07-your-ascending-run
```

以 `load_requests.values.rate` 和 `query_duration.values["p(95)"]` 分別檢查吞吐量及查詢延遲。相鄰級距的人數差不同，計算每增加 25 VU 的變化量時，將兩級測值之差乘以 25 再除以人數差。若變化量接近固定，才支持線性關係。

### 逐級獨立圖表

正式報告沿用 10、50、100、150、200、250 VU 的 3 分鐘首場。300 VU 以上採下節的獨立起點複測。下方完整序列僅供重現 12/16 歷史圖表。

將每個目標人數分開執行，使用四程序演練環境、全新的演練庫及上方的演練帳號。先跑 smoke，再於同一個 PowerShell 工作階段執行以下指令。`LOAD_PROFILE=1` 指定每場前 30 秒升至目標，維持 150 秒。此模式只適用於混合情境，目標人數須為 5 的倍數。請勿同時設定 `LOAD_RAMP=1` 或 `LOAD_ACCEPTANCE=1`。

```powershell
$results = (New-Item -ItemType Directory -Path ./tmp/load-levels -ErrorAction Stop).FullName
foreach ($level in '10','50','75','100','150','200','250','300','325','350','400','200-repeat','300-repeat','325-repeat','350-repeat') {
    $vus = [int]($level.Split('-')[0])
    docker run --rm --network foodflow-load_default `
        --mount "type=bind,source=$((Resolve-Path scripts/load-test).Path),target=/scripts,readonly" `
        --mount "type=bind,source=$results,target=/results" `
        -e LOAD_ADMIN_USER -e LOAD_ADMIN_PASSWORD -e LOAD_STAFF_PASSWORD `
        -e LOAD_MODE=mixed -e LOAD_PROFILE=1 -e "LOAD_VUS=$vus" `
        -e "LOAD_SUMMARY=/results/mixed-${level}vu.json" grafana/k6:1.6.1 run `
        --quiet "--out=csv=/results/$level.csv.gz" /scripts/nfr07.js
    if ($LASTEXITCODE) { throw "k6 failed at $level" }
    docker exec foodflow-load-api /venv/bin/python -m app.cli verify-stock
    if ($LASTEXITCODE) { throw "Stock check failed at $level" }
}
```

各場獨立彙整，以 `vus` 首次達到目標人數的秒數回推 30 秒為時間原點。取 180 秒，每 3 秒分組；統計方法同下方連續升載圖。沒有完成請求的區間不計回應時間百分位。用全場的 `load_requests`、`load_failed`、`load_duration` 及 `query_duration` 核對 k6 摘要，摘要亦包含收尾請求。各場的時間序列與摘要見[逐場證據](../../docs/project-docs/f-test-report/evidence/nfr07-20261216-levels)。

### 高負載三次複測

使用已完成遷移、`seed-load-test`、庫存核對與建立管理者的專用演練庫作為母本。停止使用母本的 API，確保母本沒有其他連線。每次從同一母本用 PostgreSQL `createdb -T` 複製新資料庫，以不同資料庫名稱設定 API 的 `DATABASE_URL`，重新啟動四個 Uvicorn worker。先從單獨複本跑 smoke，正式場不繼承 smoke 的異動。

1. 按 300、325、350、400 VU 的順序各執行三次。使用上節的 k6 指令，另傳 `-e LOAD_DURATION=5m`，保留 `LOAD_PROFILE=1`、`LOAD_MODE=mixed` 與 1 秒操作間隔。每場前 30 秒升至目標，維持 270 秒。
2. 各場分檔，例如 `mixed-300-r1vu.json` 及 `300-r1.csv.gz`。場後對本場的資料庫執行 `verify-stock` 並記錄退出碼，停止本場 API。每場的執行時間、查詢 P95、總請求數與失敗數須和原始時間序列一致。連續性異常時排除中斷場並記錄原因。
3. 每場查詢 P95 ≤ 3 秒、整體失敗率 < 1%、領用及報廢各有成功紀錄且皆無 5xx、庫存核對一致才達標。三場達標為通過，部分達標為臨界，零場達標為不通過。僅在 350 人三場全通過且 400 人三場全未通過時加測 375 人三場。
4. 每級的 P95、RPS 和平均回應時間以各場數值取算術平均，另外保留個別結果和範圍。取查詢 P95 居中的一場繪圖，每 3 秒一點，共 100 點。各場原始摘要、三秒彙整及庫存核對見[後段證據](../../docs/project-docs/f-test-report/evidence/nfr07-20261216-high)。

### 連續升載圖表

如需繪製同一場內的時間序列，在四程序演練環境完成 smoke 後，從儲存庫根目錄另跑以下情境。請沿用同一組演練帳密。此情境每 30 秒增加 50 VU，10 秒升載、20 秒保持，4 分鐘共八級，最高 400 VU。固定負載的驗收結果仍取自各自的 3 分鐘情境。

```powershell
$charts = (New-Item -ItemType Directory -Path ./tmp/load-ramp -ErrorAction Stop).FullName
docker run --rm --network foodflow-load_default `
    --mount "type=bind,source=$((Resolve-Path scripts/load-test).Path),target=/scripts,readonly" `
    --mount "type=bind,source=$charts,target=/results" `
    -e LOAD_ADMIN_USER -e LOAD_ADMIN_PASSWORD -e LOAD_STAFF_PASSWORD `
    -e LOAD_MODE=mixed -e LOAD_RAMP=1 -e LOAD_SUMMARY=/results/mixed-400vu.json `
    grafana/k6:1.6.1 run --quiet --out=csv=/results/ramp.csv.gz /scripts/nfr07.js
docker exec foodflow-load-api /venv/bin/python -m app.cli verify-stock
```

從第一筆 `load_requests` 所在秒起算 240 秒，每 3 秒一組。將 `load_requests`、`load_failed` 分別加總除以 3 得到每秒請求數與失敗數，對 `load_duration` 取中位數與第 95 百分位，各組最後一筆 `vus` 為圖上人數。整場摘要包含收尾請求。

## 異常恢復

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
./scripts/load-test/run.ps1 -OutputDirectory docs/project-docs/f-test-report/evidence/nfr07-your-run/observation -ObservationOnly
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
