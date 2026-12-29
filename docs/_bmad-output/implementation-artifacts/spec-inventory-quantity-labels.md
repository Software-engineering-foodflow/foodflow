---
title: '簡化庫存數量欄位並釐清盤點差異'
type: 'chore'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="使用者指定的修改範圍">

## Intent

庫存功能的數量欄位過多，使用者要求將原數量欄位改名為「庫存量」，移除「可用量」與「缺口量」，並在完成後說明變動及庫存頁與盤點頁數量不同的原因。

將庫存總覽原「實體量」（使用者稱實際量）改為「庫存量」，移除位置可用量、全店可用量與缺口量的顯示，保留過期量、安全量與低庫存狀態；補充數量範圍、包含過期數量及低庫存判定的說明。依現有資料來源解釋食材合計與單批帳面量的差異。

</frozen-after-approval>

## Implementation Notes

- 意圖無待釐清事項；無不可逆動作；僅修改庫存總覽、既有測試與本紀錄，不新增公用介面。
- `frontend/src/features/inventory/pages/InventoryPage.tsx`：沿用後端 `physical_quantity`、位置篩選與低庫存判定；將卡片六項數量簡化為三項。
- `frontend/src/features/inventory/pages/InventoryPage.test.tsx`：更新既有畫面斷言，核對新標籤、已移除欄位與範圍說明。
- `backend/app/db/queries/stock_levels.py`：食材的批次剩餘量加總，過期批次仍計入庫存量；位置篩選會限定數量範圍。
- `frontend/src/features/stocktake/pages/StocktakesPage.tsx`：盤點逐批顯示 `remaining_quantity`，輸入的「實際量」為人工盤點值，與總覽標籤用途不同。
- 既有規格保留為歷史，本紀錄承接本次使用者的介面變更；後端欄位與預警計算仍供其他功能使用。
- 工作樹起始乾淨；依專案 AGENTS.md 僅本機改檔，由組員 commit/push。
- 已確認兩頁同一批次使用相同的 `remaining_quantity`；盤點清單排除已沖銷來源且包含零量批次，沒有總覽的位置篩選。人工輸入的實際量要確認盤點後才寫回庫存。
- 首輪驗證：庫存與盤點 30 項測試、typecheck、lint、build 皆通過；建置僅提示主 bundle 超過 500 kB。
- 獨立檢查後修正位置說明與錯誤情境測試的舊文字，重新驗證修改後結果。
- 最終驗證：相關測試 30/30 通過；lint、build（含型別檢查）、git diff --check 通過。未執行瀏覽器尺寸驗收，未連線比對線上特定批次。沒有待延後的審查問題。

## Review Triage Log

- medium／已修正：查詢失敗測試仍查舊「實體量」，改為「庫存量」，避免失去舊結果隱藏檢查。
- low／已修正：位置說明未區分安全量的範圍，明確標示庫存量與過期量依位置、安全量為全店設定。
- false／不需新增前端數量判定測試：前端只顯示後端 `is_low_stock`，不計算位置或全店的低庫存狀態；既有 `backend/tests/integration/test_inventory_queries.py::test_filters_and_count_location_scope_and_low_stock` 已涵蓋位置不足但全店充足不觸發低庫存。此次未修改後端計算。
