# AI 對話紀錄：依據 _bmad-output/test-artifacts/test-desi…

- 成員：黃予岑
- 時間：2026-11-29 20:11 ～ 2026-11-29 21:27
- 分支：test/f-ken-cases
- AI 工具：Claude Code
- Session：ecdc4e25-9a4a-4571-b969-084b0f66d6be

> 由 `scripts/ai-evidence/capture.mjs` 自動產生，工具呼叫只列摘要，密碼等機密已遮蔽。

## 第 1 輪（2026-11-29 20:11）

### 我們

/bmad-testarch-automate

### AI

- 🔧 `PowerShell`：uv run c:\Project\foodflow\_bmad\scripts\resolve_customization.py --skill c:\Project\foodflow\.claude\skills\bmad-testarch-automate --project-root c:\Project\fo…
Ken 你好！我是 Murat，主測試架構師，這次負責擴充測試自動化覆蓋率。

開始之前想先確認：`_bmad/tea/config.yaml` 裡的 `output_folder` 跟 `test_artifacts` 路徑看起來不對，值是「`{project-root}/繁體中文/...`」，應該是安裝時把語言設定誤填進路徑了。之後要寫產出檔時我會先跟你確認放哪裡，不會自己建一個叫「繁體中文」的資料夾。

這次要做什麼？

- **[C] Create**：從頭跑一次，盤點現有程式碼與測試，規劃並產生新測試
- **[R] Resume**：接續上次中斷的 Create 流程
- **[V] Validate**：拿檢查清單驗證已產出的測試
- **[E] Edit**：修改已產出的內容

目前分支是 `test/f-ken-cases`。如果你這次是要補 F 測試報告分到的案例，選 C 的時候順便告訴我要先做哪個模組或哪些需求編號，我就從那裡開始。


## 第 2 輪（2026-11-29 20:59）

### 我們

依據 _bmad-output/test-artifacts/test-design-qa.md 與 test-design/foodflow-handoff.md 擴充測試，產出放 _bmad-output/test-artifacts/。

<pasted_content id="bcad">
依 docs/f-test-report/ 與 _bmad-output/test-artifacts/test-design-qa.md，完成我（黃予岑）負責的測試程式。不要 commit。

1. 新增測試個案程式：
   - TC-FR10-03：在 backend/tests/integration/test_issues.py 新增測試。POST /api/v1/issues/suggestions（雞胸肉，需求量 7），斷言每一行建議都有批號、位置代碼與名稱、到期日、效期狀態、批次剩餘量、建議領用量。
   - TC-FR12-04：在 backend/tests/integration/test_alerts.py 新增測試。批次剩 10、今天到期，Clock 推到隔天：預警顯示過期，剩餘量仍 10，異動筆數不變。

2. 補「待核對」個案的斷言：
   - TC-FR12-01：在 int/test_alerts.py 斷言預警項目的批號、位置、剩餘量、單位、到期日、剩餘天數。
   - TC-FR14-06：在 frontend/src/features/alerts/alerts.test.tsx 斷言即期批次的「領用」連結帶正確的食材與批次參數。
   補完後，把 docs/f-test-report/1-1-4-alerts.md 和 test-design-qa.md 裡這幾個個案的狀態從「新增」或「待核對」改成「既有」。

3. 覆蓋率：
   - 後端加入 pytest-cov（dev 相依，更新 uv.lock），前端加入 @vitest/coverage-v8。
   - 新增量測指令：後端 `uv run pytest --cov=app --cov-branch`，前端 `npm run test:coverage`。
   - 不要改 CI 的門檻。
   - 跑一次，把後端、前端的敘述與分支覆蓋率填進 docs/f-test-report/1-2-automation.md 第（六）節的表格，並刪掉 TODO 註解。

4. 備份還原自動化測試（TC-NFR06-01～08、10）：
   - 照 test-design-qa.md 附錄 C 的骨架，建立 backend/tests/ops/test_backup_restore.py。
   - 在 pyproject.toml 註冊 ops marker，並讓預設不收集（addopts 加 -m "not ops"）。
   - fixture 一開始先斷言四個環境變數（COMPOSE_PROJECT_NAME、POSTGRES_PORT、DATABASE_URL、TEST_DATABASE_URL）都指向演練環境，不符就直接失敗。
   - 只寫好測試，不要執行還原。

完成後跑後端 pytest（不含 ops）、ruff、lint-imports，以及前端 npm test、lint、typecheck，全部通過再回報修改過的檔案。
</pasted_content id="bcad">

### AI

- 🔧 `PowerShell`：cd c:\Project\foodflow; Get-ChildItem .claude\skills\bmad-testarch-automate -Recurse -Name; Get-ChildItem _bmad-output\test-artifacts -Recurse -Name; Get-ChildI…
- 🔧 `Read`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `Read`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design\foodflow-handoff.md
- 🔧 `Read`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `PowerShell`：cd c:\Project\foodflow; Get-Content backend\pyproject.toml; Get-Content backend\tests\conftest.py; Get-Content backend\tests\integration\conftest.py; Get-Conten…
- 🔧 `Read`：c:\Project\foodflow\backend\tests\integration\test_issues.py
- 🔧 `Read`：c:\Project\foodflow\backend\tests\integration\test_alerts.py
我在讀現有測試與相關程式碼，接下來會開始寫各個測試。

- 🔧 `Grep`：c:\Project\foodflow\backend\app\modules\alerts\service.py
- 🔧 `Grep`：c:\Project\foodflow\backend\app\modules\issue\schemas.py
- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; Get-ChildItem app\modules\alerts -Name; Select-String -Path app\modules\alerts\*.py -Pattern "class |batch_number|location_code|…
- 🔧 `Read`：c:\Project\foodflow\backend\app\modules\alerts\rules.py
- 🔧 `Read`：c:\Project\foodflow\backend\app\modules\alerts\schemas.py
- 🔧 `Grep`：c:\Project\foodflow\docs\f-test-report
- 🔧 `Read`：c:\Project\foodflow\docs\f-test-report\1-1-4-alerts.md
- 🔧 `Read`：c:\Project\foodflow\docs\f-test-report\1-2-automation.md
- 🔧 `Read`：c:\Project\foodflow\docs\f-test-report\1-1-2-storage-issue.md
- 🔧 `PowerShell`：cd c:\Project\foodflow\frontend; Get-ChildItem src\features\alerts -Recurse -Name; Get-Content package.json -Encoding utf8; Get-Content vitest.config.* -Encodin…
正在看前端預警頁的測試與元件，準備補 TC-FR14-06 的斷言。

- 🔧 `Read`：c:\Project\foodflow\frontend\src\features\alerts\alerts.test.tsx
- 🔧 `Grep`：c:\Project\foodflow\frontend\src\features\alerts\components\AlertList.tsx
- 🔧 `Grep`：c:\Project\foodflow\frontend\src
- 🔧 `Grep`：c:\Project\foodflow\_bmad-output\planning-artifacts
- 🔧 `Grep`：c:\Project\foodflow\frontend\src\features\issue
- 🔧 `Read`：c:\Project\foodflow\_bmad-output\planning-artifacts\architecture\architecture-foodflow-2026-11-05\ARCHITECTURE-SPINE.md
- 🔧 `PowerShell`：cd c:\Project\foodflow; Get-ChildItem scripts -Name; Get-ChildItem docker -Recurse -Name; Select-String -Path .gitignore -Pattern backup
- 🔧 `Read`：c:\Project\foodflow\scripts\backup.sh
- 🔧 `Read`：c:\Project\foodflow\scripts\restore.sh
- 🔧 `Read`：c:\Project\foodflow\docker-compose.yml
- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; Get-ChildItem app\cli* -Name; Select-String -Path app\cli\*.py,app\cli.py -Pattern "def |seed|verify|exit|refus|already" -ErrorA…
- 🔧 `Grep`：c:\Project\foodflow\backend\app\cli.py
- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; Select-String -Path app\core\clock.py,app\core\dependencies.py -Pattern "class |def " | ForEach-Object { "$($_.Filename):$($_.Li…
- 🔧 `Grep`：c:\Project\foodflow\backend\app\modules\issue\service.py
我正在寫後端整合測試（TC-FR10-03、TC-FR12-01、TC-FR12-04）。

- 🔧 `Grep`：c:\Project\foodflow\backend\app\core\enums.py
Now add TC-FR10-03 to test_issues.py.

- 🔧 `Edit`：c:\Project\foodflow\backend\tests\integration\test_issues.py
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\integration\test_issues.py
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\integration\test_alerts.py
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\integration\test_alerts.py
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\integration\test_alerts.py
- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; docker compose ps 2>$null; uv run pytest tests/integration/test_alerts.py tests/integration/test_issues.py -q 2>&1 | Select-Obje…
- 🔧 `PowerShell`：cd c:\Project\foodflow; docker compose ps; docker ps -a --format "{{.Names}} {{.Status}}"
Docker Desktop 沒有在跑，所以整合測試連不到資料庫。我先啟動 Docker Desktop 和開發用的 db 容器。

- 🔧 `PowerShell`：Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"; $deadline=(Get-Date).AddMinutes(3); do { Start-Sleep 5; docker info *> $null } until ($LASTEX…
- 🔧 `PowerShell`：(Get-Command docker).Source; Get-ChildItem "C:\Program Files\Docker" -ErrorAction SilentlyContinue -Name; Get-ChildItem "$env:LOCALAPPDATA\Programs" -Name -Erro…
- 🔧 `PowerShell`：Start-Process "$env:LOCALAPPDATA\Programs\DockerDesktop\Docker Desktop.exe"; $deadline=(Get-Date).AddMinutes(3); do { Start-Sleep 5; docker info *> $null } unti…
- 🔧 `PowerShell`：cd c:\Project\foodflow; docker compose up -d --wait db 2>&1 | Select-Object -Last 3; cd backend; uv run pytest tests/integration/test_alerts.py tests/integratio…
Token 的有效期限是用 NOW 加 12 小時算的，Clock 推到隔天它就過期了。改成依隔天的時間簽 token。

- 🔧 `Edit`：c:\Project\foodflow\backend\tests\integration\test_alerts.py
- 🔧 `PowerShell`：uv run pytest tests/integration/test_alerts.py tests/integration/test_issues.py -q 2>&1 | Select-Object -Last 4
後端三個個案都通過了。接著補前端 TC-FR14-06。

- 🔧 `Edit`：c:\Project\foodflow\frontend\src\features\alerts\alerts.test.tsx
- 🔧 `PowerShell`：cd c:\Project\foodflow\frontend; npx vitest run src/features/alerts 2>&1 | Select-Object -Last 12
前端也通過了。接著加覆蓋率工具。

- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; uv add --dev --bounds exact pytest-cov 2>&1 | Select-Object -Last 5; Select-String -Path pyproject.toml -Pattern "pytest" ; cd .…
- 🔧 `PowerShell`：cd c:\Project\foodflow; git diff --stat; git diff frontend/package.json backend/pyproject.toml
- 🔧 `PowerShell`：cd c:\Project\foodflow; Select-String -Path .gitignore,frontend\.gitignore,backend\.gitignore -Pattern "coverage|htmlcov" -ErrorAction SilentlyContinue | ForEac…
- 🔧 `Read`：c:\Project\foodflow\.gitignore
- 🔧 `Edit`：c:\Project\foodflow\.gitignore
- 🔧 `Edit`：c:\Project\foodflow\frontend\package.json
- 🔧 `Edit`：c:\Project\foodflow\frontend\vite.config.ts
- 🔧 `Edit`：c:\Project\foodflow\backend\pyproject.toml
正在寫備份還原的 ops 測試，先確認領用 Service 的函式簽章。

- 🔧 `Grep`：c:\Project\foodflow\backend\app\modules\issue\service.py
- 🔧 `Write`：c:\Project\foodflow\backend\tests\ops\__init__.py
- 🔧 `Write`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
- 🔧 `Grep`：c:\Project\foodflow\backend\app\db\models.py
- 🔧 `Grep`：c:\Project\foodflow\backend\app\db
Ops 測試寫好了，現在只確認它能被收集、預設會被排除，不會實際執行。

- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; uv run pytest tests/ops --collect-only -q 2>&1 | Select-Object -Last 4; "--- with -m ops (collect only) ---"; uv run pytest test…
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; "COMPOSE_PROJECT_NAME=[$env:COMPOSE_PROJECT_NAME]"; uv run pytest "tests/ops/test_backup_restore.py::test_nfr06_10_backups_are_g…
環境檢查正確擋下了（只跑了不碰資料庫的 TC-NFR06-10 來驗證擋法，沒有執行任何腳本）。接著跑兩邊的覆蓋率。

- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; uv run pytest --cov=app --cov-branch --cov-report=term 2>&1 | Select-Object -Last 8
- 🔧 `PowerShell`：cd c:\Project\foodflow\frontend; npm run test:coverage 2>&1 | Select-Object -Last 14
- 🔧 `PowerShell`：cd c:\Project\foodflow\backend\tests; (Select-String -Path integration\*.py -Pattern "^def test_|^async def test_").Count; (Select-String -Path unit\*.py -Patte…
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-2-automation.md
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-2-automation.md
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-2-automation.md
接著更新 F 文件與測試設計裡這幾個個案的狀態。

- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-1-4-alerts.md
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-1-4-alerts.md
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-1-4-alerts.md
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-1-4-alerts.md
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-1-2-storage-issue.md
Now test-design-qa.md rows and counts.

- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
最後依 workflow 在 `_bmad-output/test-artifacts/` 產出自動化摘要，先看範本格式。

- 🔧 `Read`：c:\Project\foodflow\.claude\skills\bmad-testarch-automate\resources\automation-summary.example.md
Now run the remaining checks (ruff, lint-imports, frontend lint/typecheck/test) before writing the summary.

- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; uv run ruff check . 2>&1 | Select-Object -Last 3; uv run ruff format --check . 2>&1 | Select-Object -Last 3; uv run lint-imports…
- 🔧 `PowerShell`：cd c:\Project\foodflow\frontend; npm run lint 2>&1 | Select-Object -Last 5; npm run typecheck 2>&1 | Select-Object -Last 5; npm test 2>&1 | Select-Object -Last …
- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; uv run ruff check . --output-format concise 2>&1
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; uv run ruff check . 2>&1 | Select-Object -Last 2; uv run ruff format --check . 2>&1 | Select-Object -Last 2
全部檢查都通過了。最後寫自動化摘要。

- 🔧 `Write`：c:\Project\foodflow\_bmad-output\test-artifacts\automation-summary.md
- 🔧 `PowerShell`：cd c:\Project\foodflow; git status --short
四項都做完了，要求的檢查全部通過；沒有 commit，備份還原測試也沒有實際執行。

## 驗證結果

| 檢查 | 結果 |
| --- | --- |
| 後端 `uv run pytest`（不含 ops） | 800 passed，11 個 ops 被排除 |
| `ruff check`、`ruff format --check` | 通過 |
| `lint-imports` | 4 kept、0 broken |
| 前端 `npm test` | 22 個檔案、342 passed |
| `npm run lint`、`npm run typecheck` | 通過 |

開始時 Docker Desktop 沒有在跑，整合測試連不到資料庫，所以我啟動了它和開發用的 db 容器。

覆蓋率已填進 1-2-automation.md 第（六）節，TODO 已刪：

| 範圍 | 敘述 | 分支 |
| --- | --- | --- |
| 後端 | 98.4% | 93.7% |
| 前端 | 92.4% | 88.4% |

## 需要你確認的地方

1. **TC-FR14-06 跟架構規定不一致。** F 文件寫「領用連結帶食材與批次參數」，但 AD-23 規定領用連結只帶食材（`/issues/new?ingredient_id=`），批次由領用頁依 FEFO 重新建議。如果硬斷言領用連結帶批次，測試會失敗。我照 AD-23 寫：領用連結只帶 `ingredient_id`，批次參數另外斷言在同一列的報廢連結（`batch_id=10`）上，也照這樣改寫了 alerts.md 第 3 步的預期結果。如果小組其實想讓領用頁預先選好那一批，要先改 AD-23 和程式。
2. **ops 測試的環境檢查比附錄 C 的骨架嚴格。** 骨架先把兩個值寫死進 `ENV` 再斷言，這樣永遠會通過。我改成檢查實際的環境變數，並要求 `TEST_DATABASE_URL` 一定要設在環境變數裡：如果只寫在 `.env`，測試會被導到開發用的測試資料庫。另外會確認 `DATABASE_URL` 的資料庫名稱和容器的 `POSTGRES_DB` 相同。
3. **我只用 `-m ops` 跑了 TC-NFR06-10 一個，用來確認環境檢查真的會擋。** 它在呼叫任何腳本之前就失敗了，並列出四個變數的錯誤。其他 ops 測試只確認能被收集到（共 11 個）。

## 其他說明

- TC-FR12-01：預警資料只有位置 id 和名稱，沒有位置代碼，所以斷言這兩個。
- TC-FR10-03 的狀態也一併改了：除了你指定的兩份文件，1-1-2-storage-issue.md 原本寫「測試程式尚未撰寫」，我把它的備註也更新了。
- TC-NFR06 系列寫好了但還沒演練，狀態維持「新增」。
- TC-NFR06-08 會執行 `docker compose down -v`，只會刪掉 `foodflow-opstest` 演練環境的資料。
- 每次演練產生的備份檔會留在 `backups/`，已被 git 忽略。
- commit 前別忘了照 CLAUDE.md 跑 `node scripts/ai-evidence/capture.mjs --all`。

## 修改過的檔案

**新增**
- [backend/tests/ops/test_backup_restore.py](backend/tests/ops/test_backup_restore.py)、[backend/tests/ops/__init__.py](backend/tests/ops/__init__.py)
- [_bmad-output/test-artifacts/automation-summary.md](_bmad-output/test-artifacts/automation-summary.md)：這次的摘要，含上面幾點決定

**測試**
- [backend/tests/integration/test_issues.py](backend/tests/integration/test_issues.py)：TC-FR10-03
- [backend/tests/integration/test_alerts.py](backend/tests/integration/test_alerts.py)：TC-FR12-01 補斷言、TC-FR12-04 新增
- [frontend/src/features/alerts/alerts.test.tsx](frontend/src/features/alerts/alerts.test.tsx)：TC-FR14-06

**設定與相依**
- [backend/pyproject.toml](backend/pyproject.toml)、`backend/uv.lock`：加 `pytest-cov`、註冊 `ops` marker、預設排除 ops
- [frontend/package.json](frontend/package.json)、`frontend/package-lock.json`：加 `@vitest/coverage-v8`、新增 `test:coverage`
- [frontend/vite.config.ts](frontend/vite.config.ts)：覆蓋率設定，沒有門檻
- [.gitignore](.gitignore)：忽略 `.coverage`、`htmlcov/`

**文件**
- [docs/f-test-report/1-1-4-alerts.md](docs/f-test-report/1-1-4-alerts.md)
- [docs/f-test-report/1-1-2-storage-issue.md](docs/f-test-report/1-1-2-storage-issue.md)
- [docs/f-test-report/1-2-automation.md](docs/f-test-report/1-2-automation.md)：另外在（三）加上覆蓋率與 ops 指令
- [_bmad-output/test-artifacts/test-design-qa.md](_bmad-output/test-artifacts/test-design-qa.md)：個案狀態與摘要表的數字

CI 設定沒有動。


## 第 3 輪（2026-11-29 21:21）

### 我們

/ship

### AI

> I didn't look for a pull request or push anything: your PATH has a relative or empty entry, so Claude Code can't tell which gh and git would run. Once that's fixed, run /ship again. /ship runs in this session, on your plan's usage limits or your API or cloud bill. Reviewing at high effort. I fix the real problems in your working tree, and I don't commit, push or comment.

- 🔧 `PowerShell`：cd c:\Project\foodflow; git remote -v; git symbolic-ref refs/remotes/origin/HEAD 2>$null; git fetch origin main 2>&1 | Select-Object -Last 2
- 🔧 `Skill`：code-review
審查找到 8 項，我逐一對照程式碼查證。

- 🔧 `Read`：c:\Project\foodflow\backend\app\modules\alerts\rules.py
Confirmed. Fixing the frontend fixture:

- 🔧 `Edit`：c:\Project\foodflow\frontend\src\features\alerts\alerts.test.tsx
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
Now the TCP readiness wait, baseline cleanup, and TC-NFR06-01 restoring its own change.

- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
Now correcting the「不收集」wording everywhere it appears.

- 🔧 `Grep`：c:\Project\foodflow
- 🔧 `Edit`：c:\Project\foodflow\backend\pyproject.toml
- 🔧 `Edit`：c:\Project\foodflow\backend\tests\ops\test_backup_restore.py
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-2-automation.md
- 🔧 `Edit`：c:\Project\foodflow\docs\f-test-report\1-2-automation.md
- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
Now marking the TC-NFR06 rows in test-design-qa.md as「程式已寫，尚未執行」.

- 🔧 `Grep`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
- 🔧 `PowerShell`：cd c:\Project\foodflow; $p='_bmad-output/test-artifacts/test-design-qa.md'; $t=[IO.File]::ReadAllText($p); $lines=$t -split "`n"; $count=0; for($i=0;$i -lt $lin…
- 🔧 `Grep`：c:\Project\foodflow\_bmad-output\test-artifacts\test-design-qa.md
Now re-run the checks on the touched files.

- 🔧 `PowerShell`：cd c:\Project\foodflow\backend; uv run ruff check . 2>&1 | Select-Object -Last 2; uv run ruff format --check . 2>&1 | Select-Object -Last 2; uv run pytest tests…
The summary still says every backup is kept, so I'm updating that line.

- 🔧 `Edit`：c:\Project\foodflow\_bmad-output\test-artifacts\automation-summary.md
審查找到 8 項，修了其中 7 項，1 項先沒動。修完重跑 ruff、ESLint、tsc、前端預警測試，都通過；ops 測試仍是 11 個收集得到、預設不執行。我沒有 commit、push，也沒有留言。

- `backend/tests/ops/test_backup_restore.py:412`（TC-NFR06-08）：全新 volume 初始化時，postgres 會先起一個只聽 socket 的暫時伺服器，healthcheck 這時就回報 healthy，`up -d --wait` 會在 TCP 連得上之前返回，測試會時好時壞。**已修**：新增 `wait_for_db`，`up --wait` 之後再輪詢 TCP 連線，TC-NFR06-01 重啟後也改用它。
- `backend/tests/ops/test_backup_restore.py:268`（TC-NFR06-01）：每跑一次就真的領走 1 個單位，不會還原，演練資料會越跑越少。**已修**：開始前先備份，結束時還原並刪掉那份暫存備份。
- `backend/tests/ops/test_backup_restore.py:250`：拒絕情境每個測試都做一份備份，內含密碼雜湊（R-11），從來不清理。**已修**：`baseline` 改成用完就刪；TC-NFR06-02、03 的備份刻意保留當測試報告證據。
- `_bmad-output/test-artifacts/test-design-qa.md:49`：TC-NFR06 系列程式已經寫好，表格卻還寫「新增」，跟 1-2-automation.md 矛盾。**已修**：九列的備註加上「程式已寫（11/29），尚未在演練環境執行」。狀態維持「新增」，因為還沒實際演練。
- `frontend/src/features/alerts/alerts.test.tsx:50`：即期批次報廢動作的假資料帶了 `reason: "EXPIRED"`，後端 `rules.py:72` 只有過期批次才給這個值。**已修**：改成 `null`。
- `backend/pyproject.toml:34`：「預設不收集」寫錯，`-m 'not ops'` 其實是收集後再排除（deselect）；命令列另給 `-m` 時也會蓋掉這個設定。**已修**：pyproject 註解、ops 測試開頭說明、1-2-automation.md 和 test-design-qa.md 的說法都改了，並註明要排除 ops 時寫成 `-m "not ops and ..."`。萬一 ops 被選進來，環境檢查也會先擋下。
- `backend/tests/ops/test_backup_restore.py:55`：資料庫 URL 格式錯時，`make_url` 會直接丟出例外，第 0 步就沒辦法一次列出全部問題。**已修**：攔下 `ArgumentError`，改回報「不是合法的資料庫 URL」。
- `CLAUDE.md:1`：目前分支 `test/f-ken-cases` 不符合命名規則（只允許 `feat/`、`fix/`、`docs/`、`chore/` 加上 `<模組>-<簡述>`）。**沒有改**：改分支名稱屬於 git 操作，不在只修工作目錄的範圍內。開 PR 前可以自己改名，例如 `git branch -m docs/test-report-f-cases`。

automation-summary.md 裡跟備份檔、TC-NFR06-01、等資料庫就緒有關的說明也同步更新了。

