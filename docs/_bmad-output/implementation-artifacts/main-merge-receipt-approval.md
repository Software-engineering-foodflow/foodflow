# 進貨審核與遠端 main 整合紀錄

- 日期：2026-11-30
- 分支：`feat/goods-receipt-approval`
- 本機原始基準：`63438cf73399dbac77219fd43dc8d814e1f06317`
- 取得並整合的遠端 main：`d42566d`
- 使用者授權：保留全部本機修改、建立團隊命名分支、合併最新 main、處理可判斷衝突、測試後 commit 與 push；禁止直接推 main、force push、覆蓋功能與提交機密。

## 保存與衝突處理

35 個原本機修改／未追蹤路徑先以原始檔案、SHA256 清單與二進位 patch 備份至 Git 忽略的 `backups/main-integration-20261130-135343/`，另保留本次具名 Git stash。主分支原有本機指標沒有移動，新分支先快轉至遠端 main，再套回本機修改。

- 唯一 Git 文字衝突為 `backend/tests/integration/test_migrations.py` 的 import 區塊：同時保留遠端 pytest 與本機 Decimal／uuid4 匯入。保留遠端禁止刪除報廢審核稽核表的測試，及本機舊資料回填與庫存歷史保留測試。
- 雙方新增 migration 都使用 `0002`：完整保留遠端 `20261113_0002_waste_request.py`，本機尚未推送的進貨 migration 改為 `20261130_0003_receipt_approval.py`，形成 `0001 → 0002 → 0003` 單一路徑。進貨升級測試由 0002 開始，避免對遠端報廢稽核表執行刪表降版。
- 雙方各新增一個 ORM 模型：匯入及匯出保留 `WasteRequest` 與 `ReceiptApproval`，同步模型說明與架構測試為 14 表。
- 路由契約保留報廢與進貨新增端點；前端 schema 由整合後 OpenAPI 重新產生，保留雙方型別。
- 其餘原本機檔案經換行正規化比對，內容與備份一致；沒有遺失路徑，進貨 migration 僅改名與版本順序。遠端報廢審核、盤點、異動總覽與文件均保留。
- 無需使用者判斷的功能衝突；沒有採用整檔 ours／theirs，也沒有 rebase、force push 或改寫已公開歷史。

## 驗證

- 後端依遠端鎖定檔執行 `uv sync --locked`。
- 使用獨立的 `foodflow_main_merge_20261130_test`，未覆寫原測試或營運資料庫。
- migration、架構與 API 契約定向測試：**34 passed**。
- 後端完整測試：**817 passed, 11 deselected**；11 項為專案預設排除、需獨立覆寫環境的 ops 備份還原演練。
- Ruff：通過；Import Linter：**4 contracts kept, 0 broken**。
- 前端按 `package-lock.json` 安裝相依套件；未更動任一鎖定檔。
- OpenAPI 型別產生、ESLint、TypeScript 與正式建置：通過。
- 前端完整測試：**23 files, 360 passed**。
- `git diff --check`：通過；無未解決衝突標記。
- `npm audit` 回報與遠端 main 同一鎖定版本下 **9 項 moderate**，全屬開發相依套件（ESLint／typescript-eslint 等），**0 high、0 critical**。本次不擅自升級團隊套件。Vite 仍有既有大 bundle 提示，建置成功。

## 本機服務與資料

目前本機在合併前已套用進貨版 `0002`，與遠端報廢版 `0002` 名稱相同、內容不同。先保存完整資料庫備份，再於同一交易新增遠端的報廢審核表，將已具備進貨審核結構的本機版本對齊 `0003`，沒有重跑進貨建表、刪表或覆寫資料。

更新前後逐表筆數與內容摘要完全相同，保留目前的 4 張進貨單、4 筆明細、4 個批次、7 筆庫存異動、4 筆進貨審核與所有基本資料。新 `waste_request` 為空表。`alembic check` 無模型差異，`alembic heads` 為唯一 `0003`。本機前後端已恢復，服務與資料庫健康檢查及前端代理檢查正常。

## 提交前檢查

執行團隊規定的 `node scripts/ai-evidence/capture.mjs --all`。目前對話紀錄的 cwd 在專案上層，該命令未選到新的專案逐字稿；依團隊既有摘要紀錄方式補上本次實際指示、人工決策與測試證據，不提交含登入資訊的原始對話、密碼、環境檔或資料庫備份。

Commit 使用本機既有組員 Git 身分與團隊訊息格式，不加入 AI 作者或共同作者署名。僅推送新功能分支，由後續 PR 依團隊審查及 squash merge 規範併入 main。
