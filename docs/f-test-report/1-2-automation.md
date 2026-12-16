<!-- F 文件 壹、二｜負責人：黃予岑 -->

## 二、自動化測試

### （一）測試工具

| 範圍 | 工具 | 用途 |
| --- | --- | --- |
| 後端單元測試 | pytest 9.2 | 測試 Service 與 domain 規則，不連資料庫 |
| 後端整合測試 | pytest＋PostgreSQL 17 | 用真實資料庫測 API、交易、列鎖與 migration |
| 前端元件測試 | Vitest 5.1＋Testing Library | 測試畫面元件與表單行為 |
| 靜態檢查 | Ruff、import-linter、ESLint、tsc | 程式風格、模組邊界、型別 |
| 持續整合 | GitHub Actions（`.github/workflows/ci.yml`） | 每個 PR 自動執行以上全部 |

### （二）測試分層

**單元測試**（`backend/tests/unit/`，205 個測試函式）

- 不連資料庫，執行快，每次存檔都能跑。
- Repository 換成假物件（fake），庫存寫入換成 `FakeStockLedger`，交易換成 `FakeUnitOfWork`，可以檢查「有沒有 commit、有沒有 rollback、寫了哪些異動」。
- 時間用 `FixedClock` 固定（例如 2026/10/31 10:00 台北時間，即測試裡的 `datetime(2026, 10, 31, 2, 0, tzinfo=UTC)`），效期與跨日的結果不會因為執行日期不同而改變。
- 架構規則也寫成單元測試，例如 `test_architecture_rules.py` 檢查只有 StockLedger 能改批次數量，`test_api_conventions.py` 檢查每條路由都要登入。

**整合測試**（`backend/tests/integration/`，240 個測試函式）

- 連到獨立的 `foodflow_test` 資料庫，每個測試前清空資料，不影響開發資料庫。
- 經過 HTTP 呼叫真的 API，驗證權限、錯誤格式、交易是否全成或全敗。
- 併發測試開兩條資料庫連線同時操作，確認列鎖讓第二個請求等待，不會超領（見「貳、整合測試計畫」的「三、自動化測試」）。
- 併發、盤點、報廢與 demo 資料的測試（`test_concurrency.py`、`test_stocktake.py`、`test_waste_reports.py`、`test_seed_demo.py`）結尾會跑 `verify-stock`，確認批次剩餘量與異動紀錄一致；`test_verify_stock.py` 另外驗證這個檢查本身能抓到不一致。其他整合測試直接斷言數量與異動，不另跑 `verify-stock`。

**前端元件測試**（`frontend/src/**/*.test.{ts,tsx}` 21 個檔案，加上 `frontend/tests/eslint-rules.test.ts`，共 22 個檔案、342 個測試；2026-11-29 `npx vitest run` 結果）

- 用 Testing Library 依角色與 label 找元素，模擬使用者操作，不依賴 CSS class。
- API 回應用假資料替代，檢查畫面依後端回傳顯示狀態，前端不自己計算。

### （三）測試驅動程式與執行方式

**1. 驅動程式與替身**

每一層測試都由一個驅動程式（driver）呼叫被測程式、比對結果；被測程式依賴的元件，依層級換成替身（stub／fake）或用真實元件：

| 層級 | 驅動程式（driver） | 被測對象 | 替身或真實元件 |
| --- | --- | --- | --- |
| 後端單元測試 | pytest 測試函式：直接建立 Service 物件、呼叫方法，再用 `assert` 檢查回傳值與替身裡的紀錄 | Service 與 domain 規則（FEFO 排序、效期分類、數量檢查等） | Repository 換成假儲存庫；庫存寫入換成 `FakeStockLedger`；交易換成 `FakeUnitOfWork`；時間換成 `FixedClock`（共用替身放在 `backend/tests/fakes/`，各模組的假儲存庫寫在各自的測試檔裡） |
| 後端整合測試 | pytest 測試函式透過 FastAPI `TestClient` 送出 HTTP 請求（例如 `POST /api/v1/issues`）；併發個案用 Python `threading` 開兩個執行緒、兩條資料庫連線同時送出 | API → Service → Repository → PostgreSQL 整條路徑 | 全部用真實元件，資料庫為專用的 `foodflow_test`；只有時間固定 |
| 前端元件測試 | Vitest 執行測試，Testing Library 的 `render` 畫出元件，再模擬點擊與輸入 | React 頁面與元件 | 後端 API 以 `vi.stubGlobal("fetch", …)` 換成假回應 |
| 整合流程 IT-01～04、端對端 | Playwright 腳本（`frontend/e2e/*.spec.ts`）控制 Chromium 瀏覽器，依畫面上的欄位名稱與按鈕操作 | 整個系統：前端＋後端＋資料庫 | 全部用真實元件；系統日期以 `APP_FIXED_NOW` 固定 |
| 備份還原演練 | `pytest -m ops` 依序執行備份、還原腳本，並比對還原前後的資料 | 備份與還原腳本、資料庫 | 獨立的 Docker Compose 演練資料庫（見伍、備份還原演練） |

例如 TC-FR02-02「最後一名管理者不可停用或降權」：驅動程式是 `unit/test_auth_service.py::test_last_admin_cannot_be_disabled_or_demoted`。它建立 `AuthService`，給一個只有一名管理者的假員工儲存庫，再呼叫停用與降權，斷言兩次都丟出 `DomainError(STATE_CONFLICT)`，且這名管理者仍為啟用的 `ADMIN`。

**2. 執行步驟**

1. 準備環境：Docker Desktop（執行 PostgreSQL 17 容器）、Python 3.13 與 uv、Node.js 24 與 npm。
2. 啟動資料庫：在專案根目錄執行 `docker compose up -d db`。根目錄 `.env` 的 `TEST_DATABASE_URL` 指向名稱以 `_test` 結尾的資料庫（`foodflow_test`），整合測試只會連這個資料庫，不會動到開發資料。
3. 依下列指令執行要跑的範圍：

```bash
# 後端
cd backend
uv sync                       # 第一次執行先安裝套件
uv run pytest                 # 單元＋整合全部
uv run pytest tests/unit      # 只跑單元測試
uv run pytest -k issue        # 只跑名稱含 issue 的測試
uv run pytest tests/unit/test_auth_service.py::test_last_admin_cannot_be_disabled_or_demoted -v   # 只跑一個個案
uv run pytest --cov=app --cov-branch   # 加上敘述與分支覆蓋率
uv run pytest -m ops          # 備份還原演練，只能在獨立 compose 環境執行（見伍、備份還原演練）

# 前端
cd frontend
npm ci                        # 第一次執行先安裝套件
npm test                      # Vitest 元件測試
npm run test:coverage         # 加上覆蓋率
npm run test:e2e              # 端對端（步驟見參、END-TO-END 測試計畫）
```

4. 判讀結果：pytest 最後一行顯示通過與未執行的數量，例如 `N passed, 11 deselected`（11 為預設不跑的 ops 演練）；有失敗時會列出檔案、函式名稱與斷言前後的值。Vitest、Playwright 同樣在結尾列出通過與失敗數。

`backend/tests/ops/` 的備份還原測試會覆蓋資料庫，預設不執行（`pyproject.toml` 的 `addopts` 有 `-m "not ops"`，pytest 會把它們列為 deselected），CI 與一般的 `uv run pytest` 都不會執行。命令列自己加 `-m` 時會蓋掉這個設定，要排除 ops 請寫成 `-m "not ops and ..."`。

### （四）持續整合流程

每個 PR 與每次合併到 `main`，GitHub Actions 依序執行下列步驟，任何一步失敗 PR 就不能合併。

| 工作 | 步驟 |
| --- | --- |
| backend | 安裝相依套件 → Ruff → import-linter（模組邊界）→ 建立測試資料庫 → 檢查 Alembic 只有一個 head → `alembic upgrade head` 與 `alembic check` → pytest |
| frontend | `npm ci` → ESLint（含寫死色碼檢查）→ tsc → Vitest → build → 檢查 API 型別檔與後端一致 |

### （五）測試個案與自動化測試的對應

各章備註裡的測試路徑是縮寫：`unit/` 指 `backend/tests/unit/`，`int/` 指 `backend/tests/integration/`；`::函式名稱` 沒寫檔名時，沿用同一格前面的檔案。

壹之一的每個個案，備註欄都列出對應的自動化測試函式，格式為 `檔案::函式名稱`。執行結果以 CI 最後一次通過的紀錄為準；標「新增」的個案要先寫好測試程式，標「待核對」的要確認測試裡真的有該項斷言。

### （六）覆蓋率

後端用 pytest-cov（coverage.py）量測 `app/`，前端用 @vitest/coverage-v8 量測 `src/`（不含測試檔與 `*.d.ts`）。CI 目前不檢查覆蓋率門檻。

```bash
cd backend && uv run pytest --cov=app --cov-branch   # 不含 ops（備份還原演練）
cd frontend && npm run test:coverage
```

2026-11-29 量測結果（後端 800 個測試通過、11 個 ops 未執行（deselected）；前端 22 個檔案、342 個測試通過）：

| 範圍 | 敘述覆蓋率 | 分支覆蓋率 |
| --- | --- | --- |
| 後端 | 98.4%（4,072／4,139） | 93.7%（538／574） |
| 前端 | 92.4%（1,956／2,117） | 88.4%（1,885／2,133） |
