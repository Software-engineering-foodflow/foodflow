---
title: '進貨單明細表格與紅色沖銷狀態'
type: 'feature'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="使用者指定的進貨介面調整">

## Intent

使用者要求進貨的「已沖銷」改為紅色，並將進貨單明細頁面改為條列或表格，方便查看各筆資料。

清單與單據頁的已沖銷標籤統一使用 Mantine 紅色。明細採表格：草稿逐列編輯，保留原本新增、移除、錯誤提示與儲存流程；已確認／已沖銷單據以純文字表格呈現進貨明細及原始供應商／日期。明細保留數量與單位、單價（零值與未填區別）、效期、原入庫位置、備註及來源批號與 ID；確認、沖銷權限與庫存規則沿用既有行為。

</frozen-after-approval>

## Implementation Notes

- 無意圖缺口、資料異動或新增 API；修改前端頁面與測試，新增一個唯讀明細表格元件。工作樹既有變動為本次對話已授權內容，保留且不 commit/push。
- `frontend/src/features/goods_receipt/pages/ReceiptList.tsx`：已沖銷 Badge 設 red，其餘狀態維持現況。
- `frontend/src/features/goods_receipt/pages/GoodsReceiptsPage.tsx`：頁首已沖銷 Badge 設 red；草稿卡片改 DataTable，以 row 呈現各筆且沿用 form.getInputProps、欄位錯誤與提交邏輯。唯讀單據改使用獨立純文字明細元件。
- `frontend/src/features/goods_receipt/pages/ReceiptDetails.tsx`：沿用共用 DataTable，直接讀既有 ReceiptResponse 歷史名稱與 receipt.items；不以啟用選單取代歷史名稱，不自行計算金額或庫存。內容可換行、表格在容器內捲動，避免整頁水平溢位。
- `frontend/src/features/goods_receipt/pages/GoodsReceiptsPage.test.tsx`：草稿操作由 region 改為語意 row；驗證兩種唯讀狀態、原進貨數量／位置、null 與 0.00、確認與背景刷新後表格更新、已沖銷紅色、清單與單據的一致性。
- `shared/ui/DataTable.tsx` 與 `docs/project-docs/design/DESIGN.md` 沿用既有品牌／表格規範；不修改後端、Schema、主題或其他模組。
- 驗證相關測試、lint、build（含型別檢查），並以獨立瀏覽器驗證 1024×768／1366×768 的明細表格與草稿操作。
- 獨立檢查後補上手機條列分支，使用既有 Mantine useMediaQuery，切換版型時沿用相同表單狀態；桌機／平板表格可在外框內捲動。
- `frontend/src/shared/ui/DataTable.tsx`：既有捲動視窗增加 tabIndex=0、region 與可識別名稱，未新增元件公開參數，支援鍵盤進入唯讀表格。
- `ReceiptDetails.module.css`：唯讀表格固定欄寬，避免 500 字備註把食材／單價擠成逐字直排；套用 CodeTag、數量主次與日期置中，沿用主題色。
- 草稿新增三列後移除中間列的回歸案例，驗證原第三筆 ID／數量／修改後備註仍保留，伺服器錯誤顯示在重新編號後的正確列且聚焦正確欄位。
- 完整前端回歸 20 檔、319 項全部通過；最新 lint 與 build（含型別檢查）通過，仍有既有主 bundle 大於 500 kB 提醒。
- 最終獨立 Edge 驗證通過：清單／明細紅色沖銷標籤、兩種唯讀狀態表格、零價與來源批號；1024×768／1366×768 三種狀態頁面無水平溢位；375×812 為條列且不溢位，草稿切換版型保留輸入。可聚焦表格以實際 ArrowRight 鍵捲動成功；草稿新增、編輯、移除列成功。唯讀資料使用攔截測試回應，未寫入或更改既有單據；沒有客戶端執行例外。
- 最終 git diff --check 與前後端／資料庫健康檢查通過，Vite 已更新；無待延後項目，未 commit/push。
- 使用者後續以截圖確認唯讀表格符合需求，指定新增／編輯草稿恢復原畫面：已將草稿恢復每筆明細獨立卡片、欄位依寬度一／二／三欄排列，移除草稿表格與其橫向捲動；已確認／已沖銷的唯讀表格、紅色沖銷標籤維持。既有新增、編輯、刪列、儲存、確認與錯誤聚焦測試同步以卡片區域定位。
- 草稿卡片恢復後驗證：30 項進貨測試、lint、build（含型別檢查）通過；獨立 Edge 驗證草稿於 1024×768／1366×768 皆為卡片且無水平溢位，375×812 保留輸入，新增／編輯／移除明細正常；唯讀單據仍為原表格，未修改既有單據。
- 使用者再指定來源批次只顯示批號：桌機表格儲存格與手機條列均移除「來源批次：」前綴及括號內批次 ID，只呈現 CodeTag 批號（無批號仍顯示 —），保留桌機欄名作為識別。
- 本次發現工作樹已有將「此單為唯讀」提示註解的外部編輯，完整保留；相關測試改為等待實際明細表格，仍驗證無可編輯欄位及儲存／刪除操作。

## Review Triage Log

- false／不採用全面禁止表格內捲動的解讀：共用 DataTable 文件明確支援容器內水平捲動，專案驗收重點為頁面不水平溢位；實際 Edge 1024×768／1366×768 三種單據狀態均驗證頁面無水平溢位。手機另改條列，不要求使用者橫向捲動。
- medium／已修正：唯讀表格的捲動視窗缺少鍵盤焦點，補具名稱的可聚焦 region，並進行實際瀏覽器鍵盤檢查。
- medium／已修正：手機不應固定八欄表格，補唯讀與草稿條列版，保持欄位名稱與原草稿值。
- medium／已補測試：三列移除中間列後的 ID、數值、備註、欄位錯誤與焦點回歸測試通過。
- low／已修正：補食材／數量字重、較小次要單位、日期置中及來源批號 CodeTag，以利掃讀。
