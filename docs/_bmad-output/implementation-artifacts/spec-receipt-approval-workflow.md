---
title: '員工進貨與沖銷申請審核'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context: []
baseline_commit: 63438cf73399dbac77219fd43dc8d814e1f06317
---

<frozen-after-approval reason="使用者要求的進貨權限流程">

## Intent

一般員工填寫進貨草稿後須由管理者審核通過；管理者自行填單免審。一般員工沖銷須先申請並經管理者審核，不得直接扣回庫存。

使用者已確認：管理者通過時立即入庫／沖銷；駁回原因必填，員工可修改或重新申請；維持所有員工可處理全店單據，完整記錄申請與操作人。

## Boundaries & Constraints

- 申請與審核記錄申請人、審核人、時間與原因。後端驗證身分與狀態，不能僅隱藏按鈕。
- 保留既有三種進貨庫存狀態、原始明細、StockLedger、Decimal 與 Clock。申請狀態另外保存；尚未通過不入庫、不沖銷。
- 保留草稿卡片、唯讀明細表格、紅色已沖銷與僅顯示來源批號的既有介面。
- 待入庫審核期間禁止所有人修改或刪除內容。駁回後可編輯重送；有審核歷史的單據不得硬刪，以保留稽核軌跡。管理者仍可直接沖銷沒有待審申請的已確認單。
- 不做信件／外部通知，不變更領用、報廢與盤點規則；不清除既有營運資料，不提交或推送。

## I/O & Edge-Case Matrix

| 情境 | 預期 |
|---|---|
| 員工送審 | 記錄待審，凍結該草稿內容，不產生批次 |
| 管理者自填 | 可依原流程直接確認入庫 |
| 審核通過 | 審核決定與入庫／沖銷同一交易；失敗不標記已通過 |
| 駁回 | 原因必填；進貨回可編輯草稿、沖銷維持已確認，均不改庫存 |
| 員工申請沖銷 | 理由必填，待審期間不扣庫存 |
| 越權、重送、並行審核 | 後端拒絕越權；不重複入庫或沖銷 |
| 審核前過期、停用或有後續異動 | 執行時重驗既有規則，失敗全回滾 |

</frozen-after-approval>

## Code Map

- `backend/app/modules/goods_receipt/{service,repository,repository_sqlalchemy,router,schemas}.py`：交易、列鎖、權限與既有確認／沖銷。
- `backend/app/db/models/{goods_receipt,__init__}.py`、`app/core/enums.py`：新增審核實體與列舉；原三態保留。
- `backend/alembic/versions/`：新增審核資料 migration，不改初始 migration。
- `frontend/src/features/goods_receipt/{api,hooks}.ts`、`pages/{GoodsReceiptsPage,ReceiptList,ReceiptReversal}.tsx`：角色動作、待審入口、審核歷程。
- `frontend/src/shared/api/schema.d.ts`：由 OpenAPI 重新產生。
- `backend/tests/{unit/test_goods_receipt_service,integration/test_goods_receipts,integration/test_migrations}.py`、`frontend/src/features/goods_receipt/pages/GoodsReceiptsPage.test.tsx`：既有測試與回歸。

## Tasks & Acceptance

- [x] 模型與新 migration：獨立審核紀錄，保留歷史與每單最多一筆待審限制。
- [x] 後端上述 service／repository／router／schemas：申請、審核、鎖定草稿、更新結果；抽出可在同一交易內共用的入庫／沖銷邏輯。
- [x] 前端上述頁面／hooks／api／schema：員工送審／沖銷申請、管理者審核、狀態篩選與操作結果。
- [x] 上述測試檔：雙角色、舊端點不能繞過審核、失敗回滾、兩人審核、重送與庫存後續異動。
- [x] `docs/project-docs/srs.md`：同步 FR-06／FR-07 權限與流程。

**Acceptance Criteria:**

- Given 員工草稿，when 尚未通過，then 無批次與入庫異動。
- Given 已確認單，when 員工申請但未通過，then 庫存不變。
- Given 同一申請，when 兩位管理者重複處理，then 至多一組庫存異動。
- Given 既有單據及本次對話修改，when 完成回歸，then 資料保留且原查詢／草稿編輯可用。

## Implementation Notes

調查已完成，使用者已回答全部三項規則並授權繼續。保留所有既有修改，包括 GoodsReceiptsPage.tsx 中使用者註解的唯讀提示。遵循根目錄 AGENTS.md；只在本機修改，由使用者 commit/push。

專案在 C:/Users/foodflow-sideproject/foodflow。保留 PostgreSQL foodflow 的現有資料，整合測試依 conftest 僅連 foodflow_test；不得 seed/reset。Python 使用 backend/.venv/Scripts/python.exe，既有 launcher 路徑可能失效；lint-imports 可用 importlinter.cli.lint_imports_command。PowerShell 中文管線會遺失編碼，優先用 UTF-8 檔案或 python -X utf8。不要輸出 .env 或密碼。Git 使用命令範圍 safe.directory，不更改全域設定。

## Design Notes

審核表由 goods_receipt 模組管理，保存每輪類型、申請／審核人與時間、結果、原因與送審快照。沿用單頭→申請→批次鎖序；申請 ID 防止舊輪次操作新申請，核准與庫存異動同一 UoW。不可在審核交易中呼叫會另開 UoW 的公開 confirm／reverse。

待沖銷不凍結營運庫存；執行時重驗既有沖銷限制。帳本記實際執行人，審核表保留申請人。管理者原直接沖銷功能保留。

管理者免送審限定自行建立、且未經員工修改的草稿。新增 requires_approval 旗標，由後端根據建立／修改操作者設定；STAFF 修改管理者草稿後也須送審，不能利用既有單號繞過。舊員工草稿在 migration 依建立者角色納入審核；既有已確認／已沖銷資料不補造歷史。管理者可審核全店申請，無額外雙人覆核限制。

建議在既有 /goods-receipts 詳細頁處理送審、沖銷申請、管理者通過／駁回，並在清單加入待入庫／待沖銷審核篩選。審核 API 必帶明確申請 ID，回傳各輪申請與審核資訊。任何使用者直接呼叫舊 confirm/reverse 也必須符合角色、送審與待審限制。後端自行驗證有效操作者，不接受客戶端角色。送審先檢核完整入庫欄位，通過時重驗；申請沖銷先檢核現有沖銷條件，通過時再次重驗。

實作時可依既有模組慣例補齊必要的端點、元件、測試、文件與產生型別，不需為例行程式設計選擇再詢問；不得新增套件或改寫其他功能。完成後回報實際測試輸出與未完成事項。

## Verification

- 後端：`pytest`（整合測試限 `_test`）、`ruff check .`、`lint-imports`、`alembic check`。
- 前端：`npm run gen:api`、`npm test -- --maxWorkers=1 --no-file-parallelism`、`npm run lint`、`npm run build`。
- 瀏覽器：STAFF／ADMIN 完整流程，1024×768、1366×768。

## Review Triage Log

三個獨立、無對話上下文的審查已完成；每項結果個別核對如下。既有修改與使用者內容均保留，不執行整批回復。

| 編號 | 來源／發現 | 判定 | 證據與處理 |
|---|---|---|---|
| B1 | 審核錯誤忽略 fields | medium／patch | `_validate_confirmation` 回傳明細欄位錯誤，但審核對話框僅顯示通用訊息；補明細序號與錯誤原因，增加回歸。 |
| B2 | 未提供每輪快照查看介面 | low／reject | 快照與每輪決定均已保存；目前操作以當前單據與駁回原因處理。舊輪次逐欄比較屬偶發稽核需求，增加檢視入口與資料解析超過直接修正，本次不擴充畫面。 |
| B3 | 快照沒有歷史主檔名稱 | low／reject | 數量、日期、備註與主檔 ID 已保存，可辨識送審內容；主檔改名不改寫快照。若要求重現所有歷史顯示名稱，需新增快照格式與呈現分支，非日常審核必要，暫不擴充。 |
| B4 | BIGINT 審核 ID 的 JS 精度 | low／reject | 與既有單據、食材及員工 ID 同為 number；需累積超過 9 千兆筆才會進入此範圍。實際日常使用不可達，全面字串化會增加 API 分支與相容性成本。 |
| B5 | 失去回應或 409 後單據快取過時 | medium／patch | mutation 只有 onSuccess 更新；伺服器已提交而客戶端失敗可重現。錯誤結果不確定或衝突時重新取得單據及庫存查詢，補回歸。 |
| B6 | 清單載入完整審核快照 | low／reject | 清單每頁有限筆，確實載入完整歷史；一般每單少量申請，尚無可觀察的效能問題。拆分摘要回應與查詢會新增介面和分支，本次保留既有完整回應。 |
| B7 | 缺既有資料 migration 回填測試 | medium／patch | 既有 migration 測試只從空庫升級；補 0001 有資料升級，核對角色旗標及營運資料保留。 |
| B8 | 缺送審與修改／刪除／再次送審並行測試 | medium／patch | 實作已有單頭鎖，但現有測試未證明此交界；補確定先後順序的真實資料庫回歸與快照斷言。 |
| B9 | 缺沖銷審核中途失敗回滾測試 | medium／patch | 直接沖銷和入庫審核已有回滾測試，不能取代沖銷審核決定；補第二筆失敗後申請與帳本一起回滾。 |
| B10 | 手機唯讀明細缺自動化驗證 | low／patch | 既有瀏覽器輔助腳本驗證手機列表與切換寬度，但未逐欄斷言；補實際手機畫面全欄位與空值驗證。 |
| E1 | BIGINT 審核 ID 精度 | low／reject | 同 B4，單獨核對新增 schema 仍為 number；未達日常可遇到的資料量，不新增字串相容分支。 |
| E2 | 中文組字期間同 search 的網址切換 | medium／patch | effect 只依 search，其他 URL 條件變更可留下組字狀態；改依完整查詢條件重設並補導覽回歸，延續先前中文輸入修正。 |
| V1 | migration 舊資料回填驗證缺口 | medium／patch | 審查已查閱全庫測試，證據成立；與 B7 同根因，補同一測試。 |
| V2 | 審核清單篩選到 API 參數未測 | medium／patch | 現有前端清單測試未操作 approval_type；補兩種選項、URL、頁碼及 HTTP 參數驗證。 |

分組後均為可直接修補的程式或驗證缺口；沒有需要重新決定使用者流程的項目，沒有延後處理的中／高風險問題。

## Completion Evidence

- 2026-11-30 最後完整回歸：後端 **795 passed**；前端 **21 files／330 passed**。
- `ruff check .` 全部通過；Import Linter **4 contracts kept、0 broken**。
- OpenAPI 型別重新產生成功；ESLint 與正式建置通過。Vite 既有單一 bundle 大於 500 kB 提示仍在，未影響建置。
- 獨立審查後，B1／B5 的錯誤原因與失去回應回復已修正；B7／V1、B8、B9、B10、E2、V2 的回歸均納入最後完整測試。
- 真實 Edge 瀏覽器以攔截資料操作：員工儲存與送審、待審鎖定、管理者原因必填駁回、員工重送、管理者通過入庫、員工沖銷申請與駁回重送及通過、管理者自建草稿免審。1024×768 與 1366×768 均無整頁橫向溢出。
- 手機唯讀卡片與桌面表格切換測試通過，涵蓋所有明細、零單價、空值、換行備註與批號；中文輸入同 search 切換其他 URL 條件的回歸通過。
- 本機 foodflow 更新前備份：`backups/foodflow-pre-approval-20261130.dump`（42,080 bytes，Git 忽略目錄）；未提交備份或憑證。
- 本機 migration **0001 → 0002** 成功；`alembic check` 無差異。所有原資料表逐表筆數與內容摘要完全相同（核對時忽略新增 requires_approval 欄位）。保留原 2 張進貨單、2 筆明細、2 批庫存與 3 筆異動，以及全部基本資料。
- 後端重啟完成；`/health` 回報服務與資料庫正常，三個審核端點已載入。以原本機管理者實際登入，清單、兩張明細、兩種待審篩選均回應 200，實際清單頁正常呈現。此驗證不建立或修改單據與庫存。
- 依專案 AGENTS.md，由使用者自行 commit／push；本次未提交、推送或覆蓋既有修改。無未完成必要工作，無延後的中／高風險項目。
