---
title: '修正庫存中文輸入並移除指定選單的清除叉叉'
type: 'bugfix'
created: '2026-11-30'
status: 'done'
route: 'oneshot'
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="使用者指定的介面修正">

## Intent

使用者回報庫存分類與進貨明細入庫位置的清除叉叉點不到，要求直接移除；庫存食材名稱中文輸入也會出現異常。

移除上述兩處叉叉，保留選單選取與取消選取能力、庫存的「清除篩選」按鈕及進貨草稿暫缺位置功能。庫存搜尋在中文組字時僅更新輸入草稿，選字完成才同步網址與搜尋；網址導覽與清除篩選仍同步輸入欄位。修正庫存其餘清除按鈕的滑鼠事件設定，保留本次對話已完成的庫存量欄位調整。

</frozen-after-approval>

## Implementation Notes

- 無意圖缺口、不可逆動作或新增公開介面；僅修改兩個頁面及其測試，另記錄本規格。既有未提交變動均來自同一對話已授權工作，繼續保留；依 AGENTS.md 不提交或推送。
- `frontend/src/features/inventory/pages/InventoryPage.tsx`：搜尋目前直接使用 URL 作為受控值，每個 change 都導覽。新增本機輸入狀態與 composition 事件；分類移除 clearable，其他清除按鈕補 pointerEvents。
- `frontend/src/features/goods_receipt/pages/GoodsReceiptsPage.tsx`：入庫位置移除 clearable 與 clearButtonProps。Mantine Select 預設 allowDeselect，重選相同選項可取消，仍可儲存 null。
- Mantine 已安裝套件的 `InputClearButton.mjs` 將外部 style 覆蓋內建 pointerEvents，右側外框預設 pointerEvents 為 none，是叉叉不能點擊的根因；不修改 node_modules。
- `InventoryPage.test.tsx`：新增組字不觸發查詢、選字後提交、網址與清除同步的回歸測試；更新分類無叉叉與其餘清除控制的驗證。
- `GoodsReceiptsPage.test.tsx`：確認入庫位置無叉叉，透過重選取消並保存 null，保留既有草稿語意。
- 驗證相關測試、lint、型別檢查與建置，若可用則以獨立瀏覽器驗證滑鼠點擊與輸入事件。
- 已修正網址導覽中斷組字的旗標重設、取消組字不應重設頁碼，以及清除後延遲 compositionend 不應恢復搜尋；測試共四種組字與同步情境。
- `frontend/src/test/setup.ts`：在瀏覽器測試環境補 jsdom 缺少的 scrollIntoView，讓已有選取項目的選單操作能測試；放在 window 存在條件內，避免 Node ESLint 測試環境發生 Element 未定義。
- `frontend/src/app/router.test.tsx`：同步同一對話先前改成「低庫存依全店未過期數量判定」的提示文字。
- 相關兩檔測試 52/52 通過；lint 與 build（含型別檢查）通過，build 仍有既有主 bundle 超過 500 kB 提醒。
- 獨立 Edge 背景瀏覽器驗證通過：用實際滑鼠事件確認庫存其餘清除按鈕可命中；分類與入庫位置無叉叉且可重選取消。透過 CDP 的 IME 組字及提交事件確認組字期間不更新 URL/API、選字後搜尋與清除正確。兩頁在 1024×768、1366×768 無水平溢位，無客戶端執行例外；未建立或修改進貨資料。未人工操作作業系統注音候選視窗。
- 完整前端首輪發現舊提示斷言與 Node 環境 stub 問題，均已修正；另有併行負載下逾時，改以單一 worker 執行完整回歸確認。
- 最終完整回歸：`npm test -- --maxWorkers=1 --no-file-parallelism`，20 個檔案、316 項測試全部通過；最後 lint、build（含型別檢查）、git diff --check 通過。前後端與資料庫健康檢查正常，Vite 已熱更新。無待延後審查問題，未 commit/push。

## Review Triage Log

- medium／已修正：搜尋網址改變時未重設組字旗標，加入重設與「組字中導覽後繼續一般輸入」回歸測試。
- low／已修正：取消組字即使文字未變仍重設分頁；change 忽略相同值並加入保留頁碼的測試。
- medium／已修正：原測試只依清除按鈕 accessible name 驗證不存在；新增對應 Select 範圍內實際 button 不存在的斷言，包含隱藏元素。
- medium／已補驗證：DOM fireEvent 無法證明實際滑鼠命中；已以獨立 Edge 瀏覽器的實際滑鼠及 CDP IME 事件通過驗證。作業系統注音選字仍可由使用者於原瀏覽器確認。
