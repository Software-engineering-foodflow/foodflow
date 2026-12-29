---
runScope: 'system-level'
runKey: 'system'
workflowStatus: 'completed'
totalSteps: 5
stepsCompleted: ['step-01-detect-mode', 'step-02-load-context', 'step-03-risk-and-testability', 'step-04-coverage-plan', 'step-05-generate-output']
lastStep: 'step-05-generate-output'
nextStep: ''
lastSaved: '2026-11-23'
inputDocuments:
  - docs/project-docs/srs.md
  - _bmad-output/planning-artifacts/architecture/architecture-foodflow-2026-11-05/ARCHITECTURE-SPINE.md
  - _bmad-output/implementation-artifacts/spec-9-1-backup-restore.md
  - _bmad-output/implementation-artifacts/sprint-status.yaml
  - _bmad-output/specs/spec-westgvva-inventory-management/
  - backend/tests/** (52 檔)、frontend/src/**/*.test.{ts,tsx} (21 檔)
  - knowledge: adr-quality-readiness-checklist, nfr-criteria, test-levels-framework, risk-governance, test-quality, playwright-cli
---

# 測試設計進度（系統層級）

## Step 1：模式判定

- 模式：System-Level（使用者指定範圍為全部 FR + NFR-06 + NFR-07）
- 前置文件：`docs/project-docs/srs.md`（需求編號基準）、`_bmad-output/planning-artifacts/prd.md`、`ARCHITECTURE-SPINE.md`（含 AD 決策）、`docs/project-docs/c-software-design.md`
- 既有測試：`backend/tests/integration/test_concurrency.py`（併發正確性），列為既有測試，不重新設計
- 輸出路徑：`_bmad-output/test-artifacts/`（config 的 `繁體中文/` 為安裝誤植，改用此處）

## Step 2：載入脈絡

- 技術棧：fullstack。後端 FastAPI＋SQLAlchemy 同步＋PostgreSQL 17（pytest，unit 用 fake，integration 連 `foodflow_test`）；前端 React 19＋Mantine＋TanStack Query（Vitest）。無 Playwright／E2E。CI：GitHub Actions 跑 ruff、import-linter、alembic、pytest、tsc、eslint、vitest。
- 既有測試：backend 52 檔（unit 25、integration 27）、frontend 21 檔。`test_concurrency.py` 4 案覆蓋 AD-7 列鎖、鎖前先讀、等待中被清空、自由競賽，結尾跑 verify-stock。
- NFR-06：`scripts/backup.sh`、`restore.sh` 已實作（spec 9.1），**沒有自動化測試**，僅有人工抽測紀錄。
- NFR-07：A8 規模 500 食材／5,000 批次／20,000 異動／10 併發／P95 ≤ 3s；**無 seed-load-test、無工具、無負責人**。
- **需求與實作差異**：FR-15 SRS 寫「確認後扣除庫存」、§10.1#2 與泳道圖明說不做簽核；實作卻是員工送 `WasteRequest(PENDING)`，管理者 approve 才扣庫存。須由小組決定以何者為準。

## Step 3：可測性與風險

- 可測性關切：(1) 備份還原腳本只能在 docker compose＋Git Bash 執行，CI 只有 postgres service；還原會覆蓋 compose 的 `foodflow` 資料庫，測試須以 `COMPOSE_PROJECT_NAME`＋`POSTGRES_PORT` 隔離。(2) 無負載資料產生器 `seed-load-test`。(3) 無 UI E2E 框架（接受，以 API 層 §9 情境補）。(4) FR-15 報廢審核流程與 SRS 衝突，須先決策。
- 優勢：Clock／FixedClock／APP_FIXED_NOW、`build_<name>_service`、FakeStockLedger、verify-stock 判準、統一錯誤格式、CI 真實 PostgreSQL、路由列舉測試、import-linter。
- ASR：AD-13 即時計算預警（ACTIONABLE，NFR-07）、restore 單一交易與版本檢查（ACTIONABLE，NFR-06）；AD-5/7/8、AD-10、AD-15、AD-7 lock_all（FYI）。
- 風險 12 項：高 3（R-01 報廢流程與 SRS 不符 6、R-02 還原未自動驗證 6、R-03 NFR-07 無工具無負責人 6），中 6，低 3。詳見 test-design-architecture.md。
- NFR 門檻：NFR-07 有規模與 P95 ≤ 3s；失敗率門檻、壓測時長、寫入延遲為 UNKNOWN。NFR-06 RTO／RPO 為 UNKNOWN（課程情境不要求，列為澄清項）。

## Step 4：覆蓋計畫

- 120 個個案：P0 40、P1 58、P2 19、P3 3；既有 95、新增 25（TC-FR15-08 已完成撰寫；D-1 已解除，資料庫驗證待執行）。11/29 新增 TC-SM-02。個案 ID 為 `TC-<SRS 需求編號>-<序號>`，每列標需求條次。
- 執行：PR 跑既有 CI；Ops（`pytest -m ops`）與 k6 期末前手動執行並存證據。
- 新增工作量約 40～72 小時。門檻：P0 100%、P1 ≥ 95%、三個高風險有處理結果。

## Step 5：產出

- `_bmad-output/test-artifacts/test-design-architecture.md`
- `_bmad-output/test-artifacts/test-design-qa.md`
- `_bmad-output/test-artifacts/test-design/foodflow-handoff.md`
- 執行模式：sequential（使用者未要求 subagent）。未開啟瀏覽器 session。
