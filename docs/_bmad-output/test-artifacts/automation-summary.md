---
stepsCompleted: ['step-01-preflight-and-context', 'step-02-identify-targets', 'step-03c-aggregate', 'step-04-validate-and-summarize']
lastStep: 'step-04-validate-and-summarize'
lastSaved: '2026-11-29'
workflowType: 'testarch-automate'
inputDocuments:
  - _bmad-output/test-artifacts/test-design-qa.md
  - _bmad-output/test-artifacts/test-design/foodflow-handoff.md
  - docs/project-docs/f-test-report/
---

# 自動化擴充摘要：黃予岑負責的個案（2026-11-29）

**執行方式：** 依 [test-design-qa.md](test-design-qa.md) 與 [foodflow-handoff.md](test-design/foodflow-handoff.md)，只做黃予岑負責的個案（`issue`、`alerts` 模組與 NFR-06 備份還原）。
**技術堆疊：** fullstack（pytest＋PostgreSQL 17、Vitest＋Testing Library）。沒有用到 Playwright 或 Pact：這次的範圍沒有 E2E 或契約個案。
**新增與補強的測試：** 4 個個案的程式（3 個新函式、1 個補斷言）＋ 11 個 ops 測試（TC-NFR06-01～08、10）。

## 個案與層級

| 個案 | 優先級 | 層級 | 變更 | 測試 |
| --- | --- | --- | --- | --- |
| TC-FR10-03 | P2 | Int | 新增 | `int/test_issues.py::test_suggestion_lines_carry_batch_location_expiry_and_quantities` |
| TC-FR12-01 | P1 | Int | 補斷言 | `int/test_alerts.py::test_real_stock_matrix_location_and_expiry_order` |
| TC-FR12-04 | P1 | Int | 新增 | `int/test_alerts.py::test_expired_batch_is_not_deducted_automatically` |
| TC-FR14-06 | P2 | Component | 新增 1 個 it | `alerts.test.tsx`「即期批次的領用與報廢連結依 AD-23 帶食材與批次參數」 |
| TC-NFR06-01～08、10 | P0～P3 | Ops | 新增，**未執行** | `backend/tests/ops/test_backup_restore.py`（11 個，含 TC-NFR06-07 的 3 組參數） |

四個 FR 個案在 `test-design-qa.md` 與 F 文件中改為「既有」。TC-NFR06 系列寫好了，但還沒有在演練環境執行，所以狀態維持「新增」。

## 修改的檔案

### 新增

- `backend/tests/ops/__init__.py`
- `backend/tests/ops/test_backup_restore.py`
- `_bmad-output/test-artifacts/automation-summary.md`（本檔）

### 修改

- `backend/tests/integration/test_issues.py`：`world` fixture 多回傳 `location_name`；新增 TC-FR10-03。
- `backend/tests/integration/test_alerts.py`：TC-FR12-01 逐筆欄位斷言；新增 TC-FR12-04。
- `frontend/src/features/alerts/alerts.test.tsx`：TC-FR14-06。
- `backend/pyproject.toml`、`backend/uv.lock`：dev 加 `pytest-cov==7.1.0`；註冊 `ops` marker，`addopts` 加 `-m 'not ops'`。
- `frontend/package.json`、`frontend/package-lock.json`：dev 加 `@vitest/coverage-v8@5.1.0`（版本與 vitest 一致）；新增 `test:coverage`。
- `frontend/vite.config.ts`：`test.coverage` 設定（v8，只量 `src/`，排除測試檔與 `*.d.ts`，沒有門檻）。
- `.gitignore`：忽略 `.coverage`、`.coverage.*`、`htmlcov/`。
- `docs/project-docs/f-test-report/1-1-4-alerts.md`：TC-FR12-01、TC-FR12-04、TC-FR14-06 的備註；TC-FR14-06 的前置條件與第 3 步預期結果依 AD-23 改寫。
- `docs/project-docs/f-test-report/1-1-2-storage-issue.md`：TC-FR10-03 的備註。
- `docs/project-docs/f-test-report/1-2-automation.md`：（三）加覆蓋率與 ops 指令；（六）填入覆蓋率、刪掉 TODO；前端測試數 341 改 342。
- `_bmad-output/test-artifacts/test-design-qa.md`：四個個案狀態、摘要表與 P1／P2 合計、待核對清單。

CI（`.github/workflows/ci.yml`）沒有修改，沒有加覆蓋率門檻。

## 覆蓋率（2026-11-29）

| 範圍 | 敘述 | 分支 | 指令 |
| --- | --- | --- | --- |
| 後端 `app/` | 98.4%（4,072／4,139） | 93.7%（538／574） | `uv run pytest --cov=app --cov-branch` |
| 前端 `src/` | 92.4%（1,956／2,117） | 88.4%（1,885／2,133） | `npm run test:coverage` |

## 驗證結果

| 檢查 | 結果 |
| --- | --- |
| 後端 `uv run pytest`（含覆蓋率） | 800 passed、11 deselected（ops） |
| `uv run ruff check .`、`ruff format --check .` | 通過 |
| `uv run lint-imports` | 4 kept、0 broken |
| 前端 `npm test` | 22 個檔案、342 passed |
| `npm run lint`、`npm run typecheck` | 通過 |
| `uv run pytest tests/ops -m ops --collect-only` | 收到 11 個 |
| 在開發環境用 `-m ops` 只跑 TC-NFR06-10 | 在 fixture setup 被環境檢查擋下，列出四個變數的錯誤，沒有呼叫任何腳本 |

## 設計決定與風險

- **TC-FR14-06 與 AD-23：** F 文件原本寫「領用連結帶食材與批次參數」，但 AD-23 規定領用路由只有 `/issues/new?ingredient_id=`，批次由領用頁依 FEFO 重新建議。測試照 AD-23 斷言：領用只帶 `ingredient_id`；批次參數由同一列的報廢連結（`batch_id`）帶。F 文件的預期結果已經照這樣改寫。如果小組想讓領用頁預先選好預警那一批，要先改 AD-23 和 `alertActionPath`，再改這個測試。
- **TC-FR12-01 的「位置」：** 預警項目只有 `location_id` 與 `location_name`，沒有位置代碼；測試斷言這兩個欄位。
- **ops 環境檢查比附錄 C 骨架嚴格：** 骨架把 `COMPOSE_PROJECT_NAME`、`POSTGRES_PORT` 直接寫進 `ENV` 再斷言，這樣永遠成立。實作改成檢查 `os.environ` 的實際值，URL 用 `make_url` 比對 port 55432 和 loopback 主機，並要求 `TEST_DATABASE_URL` 一定要設在環境變數（只寫在 `.env` 時，`tests/conftest.py` 會把 `DATABASE_URL` 換成開發用的測試資料庫）。另外在 `seeded` fixture 確認 `DATABASE_URL` 的資料庫名稱等於容器的 `POSTGRES_DB`，避免備份的資料庫和測試查詢的資料庫不是同一個。
- **ops 連線：** 測試一律用 `NullPool`，查完就關，所以 restore.sh 的連線檢查不會被測試自己的連線擋住；TC-NFR06-05 則是刻意留一條連線。
- **Windows 的 bash：** PATH 上的 `bash` 可能是 WSL 的 `System32\bash.exe`，所以測試從 `git` 的位置找 Git Bash，也可以用 `OPS_BASH` 指定。
- **TC-NFR06-08 會執行 `docker compose down -v`：** 只會刪掉演練專案（`foodflow-opstest`）的 volume；環境檢查沒通過就不會執行到這一步。
- **TC-NFR06-01 的「後端重啟」：** 用重新建立的資料庫連線模擬，沒有真的啟動 uvicorn。
- **備份檔：** 拒絕情境用的 `baseline` 和 TC-NFR06-01 的暫存備份用完就刪（含密碼雜湊，R-11）；TC-NFR06-02、03 的備份留在 `backups/`（已被 git 忽略）當證據，演練結束後手動清掉。
- **TC-NFR06-01 不留痕跡：** 開始前先備份，結束時還原，演練資料不會因為反覆執行而越領越少。
- **等資料庫就緒：** `up -d --wait` 之後再輪詢 TCP 連線，因為全新 volume 初始化時 healthcheck 會提早通過。

## 下一步

1. 12/9 前依「備份還原演練步驟」在 `foodflow-opstest` 執行 `uv run pytest -m ops`，保存輸出，填進 `docs/project-docs/f-test-report/5-backup-restore.md`，通過後把 TC-NFR06 系列改成「既有」。
2. 黃予岑還沒做的新增個案：TC-FR13-03（12/5）。
3. 執行 `/bmad-testarch-trace` 核對其餘「既有」個案的斷言。
