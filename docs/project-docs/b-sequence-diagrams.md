# FoodFlow 兩個 Use Case 的實作循序圖

依 docs/project-docs/team-tasks.md 指定的「確認入庫」與「FEFO 領用」編製，對應既有使用案例 UC-06、UC-11。UC-06 依期末進貨審核實作更新。

| Use Case | 功能 | 預覽與原始檔 |
| --- | --- | --- |
| UC-06 | 送審、審核與入庫（FR-06） | [PNG](diagrams/b-sequence-receipt-confirmation.png)／[SVG](diagrams/b-sequence-receipt-confirmation.svg)／[PlantUML](diagrams/b-sequence-receipt-confirmation.puml) |
| UC-11 | FEFO 建議及確認領用（FR-10、FR-11） | [PNG](diagrams/b-sequence-fefo-issue.png)／[SVG](diagrams/b-sequence-fefo-issue.svg)／[PlantUML](diagrams/b-sequence-fefo-issue.puml) |

## UC-06 員工送審、管理者審核與入庫

前端有未儲存的編輯時，先 PATCH 草稿，再 POST `/submit`。送審交易鎖定草稿、驗證資料並保存待審申請及快照。管理者透過 `/approvals/{approval_id}/review` 審核，Service 鎖定單據及申請後確認仍待審。通過時重驗規則，逐筆呼叫 StockLedger.receive，將批次、進貨異動、單據狀態及審核決定一起提交。失敗時交易回滾並維持待審。駁回須填原因，草稿可修正後再送審。

管理者本人建立且未經一般員工修改的草稿，無待審申請時可經 `/confirm` 直接入庫。直接確認的重送可回傳既有確認結果；重複審核已結案申請會回傳狀態衝突。

## UC-11：FEFO 領用

分成「建議」與「確認」兩個階段，放在同一張循序圖。建議只讀、不鎖批次、不扣庫存；需求量不足即拒絕。FEFO 依到期日、進貨日、批號及批次 id 排序。員工改選可用批次時，重新送 suggestions 的 lines 取得非 FEFO 標記。

確認先依 id 遞增鎖定該食材所有正餘量批次，再檢查 Idempotency-Key。新操作在鎖內依序檢查單位與批次，先以 ManualStrategy 驗證實際配量，再用 FefoStrategy 重算同總量基準，偏離建議且缺原因時拒絕。每批扣量及異動寫入置於同一交易，不會部分成功。

- 同 key 同批次配量，依既有異動重建原結果，不讀目前餘量當作原結果，不再次扣量。check_replay 只比較批次及數量，不比較 reason、operator_id 或 ingredient_id。
- 同 key 不同配量回 409 DUPLICATE。首次與成功重放都回 HTTP 200。
- 錯誤分類：不存在／跨食材批次 404；過期 422；超量 409；非 FEFO 缺原因 422。其他 Schema／單位驗證依既有 422 處理。
- 今日到期仍可用，過期不可領用。候選批次不是只鎖畫面中被選取的批次。
- 前端同內容重試保留 key；內容改變或成功後換 key；成功才失效庫存、領用與預警相關快取。

## 畫法與範圍

1. 前端生命線合併 page、hook 與 api；Controller 生命線包含統一錯誤 handler，細節見原始檔。
2. Repository 生命線表示注入的 SQLAlchemy 實作；StockLedger 是共用庫存寫入介面與實作，不能誤畫成 Controller 直接寫入資料庫。
3. 策略生命線合併兩個獨立的策略實例，訊息以 FefoStrategy／ManualStrategy 方法名稱區分，沒有新增 Strategy 實體或服務。
4. Clock 與純 helper 的細部互動以訊息文字或註解摘要，未另加生命線；圖不是逐行執行記錄。
5. 各 alt 分支表示成功、重放與失敗情境；失敗在實際拋出例外處立即中止，不先完成成功分支再 rollback。
6. UnitOfWork.transaction() 不自行呼叫 begin()；圖以交易區塊進出及實際 Session.commit()／rollback() 說明交易邊界。

## 程式對照

| 流程 | 來源 |
| --- | --- |
| 前端儲存／確認入庫 | [GoodsReceiptsPage](../../frontend/src/features/goods_receipt/pages/GoodsReceiptsPage.tsx)、[hooks](../../frontend/src/features/goods_receipt/hooks.ts)、[api](../../frontend/src/features/goods_receipt/api.ts) |
| 進貨 API 與確認規則 | [router](../../backend/app/modules/goods_receipt/router.py)、[Service](../../backend/app/modules/goods_receipt/service.py)、[SQLAlchemy Repository](../../backend/app/modules/goods_receipt/repository_sqlalchemy.py) |
| 領用前端與 key 生命週期 | [IssuesPage](../../frontend/src/features/issue/pages/IssuesPage.tsx)、[hooks](../../frontend/src/features/issue/hooks.ts)、[useIdempotencyKey](../../frontend/src/shared/hooks/useIdempotencyKey.ts) |
| 領用 API 與規則 | [router](../../backend/app/modules/issue/router.py)、[Service](../../backend/app/modules/issue/service.py)、[Repository](../../backend/app/modules/issue/repository_sqlalchemy.py)、[schemas](../../backend/app/modules/issue/schemas.py) |
| 批次策略 | [FEFO](../../backend/app/modules/issue/strategies/fefo_strategy.py)、[Manual](../../backend/app/modules/issue/strategies/manual_strategy.py)、[組裝點](../../backend/app/modules/issue/dependencies.py) |
| 共用庫存及交易 | [StockLedger](../../backend/app/modules/inventory/ledger_sqlalchemy.py)、[UnitOfWork](../../backend/app/core/uow.py)、[for_update](../../backend/app/core/db.py) |
| 驗證、防重送與錯誤 | [身分驗證](../../backend/app/modules/auth/dependencies.py)、[check_replay](../../backend/app/core/idempotency.py)、[錯誤型別](../../backend/app/core/errors.py) |

程式與測試交叉核對以現有 integration/test_goods_receipts.py、integration/test_issues.py 為輔；本次未執行資料庫或程式測試，不宣稱重新通過整合測試。
