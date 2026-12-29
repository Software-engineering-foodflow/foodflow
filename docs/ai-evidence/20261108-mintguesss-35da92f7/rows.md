# AI 使用紀錄草稿：<task-notification>

> AI 依對話紀錄自動起草。**請本人檢查每一列**，特別是「人工判斷與修正」與「採用程度」；確認後把「狀態」改成「已確認」。
> 「軟工活動」只能填：需求、設計、程式、測試、除錯、審查、文件、管理；「採用程度」只能填：直接採用、小幅修改、大幅修改、僅參考、不採用。不需要的列整段刪掉。

## 1

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：管理
- 具體工作：決定將落後 main 的 feat/fefo-issue 分支重建，並將 Story 5.1、5.2、5.3 合併為一份 spec／一個 PR 開發。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：執行 /bmad-build 針對 Epic 5（FEFO 領用）啟動開發流程，請 AI 確認分支與開發範圍。
- AI 產出摘要：確認後端 schema 已就緒，以 git checkout -B 重建 feat/fefo-issue 分支，並派 subagent 編譯 Epic 5 context。
- 人工判斷與修正：使用者對「重建分支」與「三個 story 合併一份 spec」兩項皆選擇 AI 建議選項（Recommended）。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：A 專案管理
- 狀態：已確認

## 2

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：設計
- 具體工作：撰寫並核准 Story 5.1-5.3（FEFO 領用建議、確認扣庫存、非FEFO原因）技術規格。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：依 bmad-build step-02，調查既有後端/前端程式碼與架構文件，產出合併三個 story 的規格書。
- AI 產出摘要：產出 spec-5-1-5-3-fefo-issue.md（約4,500 token），核准後狀態改為 ready-for-dev，並同步 sprint-status.yaml。
- 人工判斷與修正：使用者在 spec 篇幅超出建議上限的情況下，選擇「批准並繼續」，採用 AI 建議。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：C（軟體設計）
- 狀態：已確認

## 3

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：程式
- 具體工作：實作後端 issue 模組：FefoStrategy／ManualStrategy、repository、service、schemas、router，並掛載進 main.py。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：依核准的 spec 實作 FEFO 建議、鎖批次扣庫存、非FEFO原因驗證等後端邏輯。
- AI 產出摘要：新增 app/modules/issue/ 下 strategies、repository、service、schemas、router 等檔案，並串接三條 API。
- 人工判斷與修正：先核准規格才開始實作；實作過程沒有介入，完成後開系統自己操作測試，再提出後面幾輪修改。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 4

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：修正架構測試 AD-5 把 BatchCandidate 具名參數誤判為寫入批次的問題。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：（為實作過程中自行跑測試時發現的錯誤，非使用者另外提出）
- AI 產出摘要：將 BatchCandidate(remaining_quantity=...) 改為位置參數建構，通過 AD-5 架構測試。
- 人工判斷與修正：這項誤判是 AI 自己發現並修正，本人沒有介入。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 5

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：撰寫並執行後端單元測試，涵蓋 FefoStrategy、ManualStrategy、IssueService 邏輯。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：為新增的排隊策略與服務邏輯補上單元測試。
- AI 產出摘要：新增 test_fefo_strategy.py、test_manual_strategy.py、test_issue_service.py，共169個單元測試全數通過。
- 人工判斷與修正：測試內容沒有提出修改。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：E（測試計畫）
- 狀態：已確認

## 6

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：撰寫後端整合測試（含併發扣庫存情境），並修正等待鎖偵測邏輯誤判。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：依 Story 2.2 既有併發測試寫法，補上 issue 模組的整合測試。
- AI 產出摘要：新增 test_issues.py，修正等待鎖偵測條件（改偵測「被任一連線擋住」），整合測試13個通過，後端共412個測試全過。
- 人工判斷與修正：等待鎖的誤判是 AI 自己發現並修正，本人沒有介入。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：E（測試計畫）
- 狀態：已確認

## 7

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：程式
- 具體工作：開發前端領用頁（IssuesPage），含 api.ts、hooks.ts、query keys 與路由串接，取代原「開發中」佔位頁。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：依 spec 與既有頁面樣式慣例（StorageLocationsPage）開發領用頁 UI 與資料串接。
- AI 產出摘要：新增 features/issue/api.ts、hooks.ts、pages/IssuesPage.tsx，修正表格巢狀 tbody 及重新取得建議未清除舊結果的問題。
- 人工判斷與修正：實際操作後認為領用結果只顯示在最上面不夠、食材選單太簡陋、單位不符合中小餐廳習慣，要求重新評估。
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 8

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：撰寫並修正前端領用頁測試（IssuesPage.test.tsx）。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：為新頁面補齊前端測試，涵蓋建議、確認領用、錯誤顯示等情境。
- AI 產出摘要：新增 IssuesPage.test.tsx，修正 Select 元件 role 應為 combobox 及表格存在的判斷依據，前端185個測試與lint/typecheck/build全過。
- 人工判斷與修正：測試內容沒有提出修改；後來手動操作發現選單問題，這份測試當時沒有測到。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：E（測試計畫）
- 狀態：已確認

## 9

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：審查
- 具體工作：派遣 Blind Hunter、Edge Case Hunter、Verification Gap 三個 subagent 審查約24個變更檔案，核實約30項發現並修正4個前端缺陷、補測試缺口。
- AI 工具／BMad 技能：Claude Code＋bmad-build（三個並行 review subagent）
- Prompt 重點：依 bmad-build step-04，對完整 diff 同時進行三種角度的程式碼審查。
- AI 產出摘要：修正「重按取得建議表格變空白」「送出後未取消重新檢查」「改回FEFO後隱藏原因仍送出」「錯誤未逐列清除」等4個前端bug，並補對應測試；後端422個、前端190個測試全過。
- 人工判斷與修正：審查發現的取捨由 AI 判定，本人沒有逐條介入，改以自己開系統操作來驗收。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/turn-02.png、docs/ai-evidence/20261108-mintguesss-35da92f7/turn-03.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 10

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：文件
- 具體工作：將三個審查的判定結果整理進 spec 的 Review Triage Log，並將 spec 狀態更新為 done。
- AI 工具／BMad 技能：Claude Code＋bmad-build
- Prompt 重點：依 step-05 彙整審查結果與最終驗證數據，完成 spec 文件收尾。
- AI 產出摘要：更新 spec-5-1-5-3-fefo-issue.md 的 Review Triage Log 與 status（in-review→done），列出1024×768/1366×768版面待人工確認事項。
- 人工判斷與修正：文件整理沒有提出修改。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-01.png、docs/ai-evidence/20261108-mintguesss-35da92f7/turn-03.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：C（軟體設計）
- 狀態：已確認

## 11

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：審查
- 具體工作：使用 bmad-walkthrough 向使用者講解 Epic 5（FEFO領用）的問題定義、方案與程式碼變更範圍。
- AI 工具／BMad 技能：Claude Code＋bmad-walkthrough
- Prompt 重點：執行 bmad-walkthrough，請 AI 整理並說明本次變更的意圖、位置與規模。
- AI 產出摘要：產出 walkthrough 說明（25個檔案變更、2個模組、約1,200行邏輯），列出已定案的分支與story合併決策供回顧。
- 人工判斷與修正：用來了解這次改了什麼，看完後沒有直接接受，要求開啟系統自己測試。
- 採用程度：僅參考
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-04.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：C（軟體設計）
- 狀態：已確認

## 12

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：啟動本機開發環境（後端 uvicorn、前端 vite），確認資料庫 migration 與示範資料，提供手動測試步驟。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：使用者要求「開啟系統讓我測試」，請 AI 啟動服務並說明操作方式。
- AI 產出摘要：執行 alembic upgrade head，以 PowerShell 啟動前後端服務，提供 /issues/new 測試流程及還原資料的方式（seed-demo --reset）。
- 人工判斷與修正：要求開啟系統讓自己測試，並依實際操作結果提出下一輪修改。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-05.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認

## 13

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：需求
- 具體工作：依使用者對「領用紀錄顯示程度」「單位處理」「食材選單分類」三項回饋做出決策。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：使用者回饋領用後應留紀錄、單位不合理（應以公斤/公升等實際計量）、食材應可依分類篩選。
- AI 產出摘要：AI 分析 SRS 假設 A2 與 Epic 8 範圍，提出三個決策選項並記錄使用者選擇結果。
- 人工判斷與修正：使用者對「領用紀錄顯示程度」「單位處理方式」「食材選單呈現方式」三項，皆選擇 AI 建議選項（Recommended）。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-06.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：B 需求分析
- 狀態：已確認

## 14

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：程式
- 具體工作：實作最近領用紀錄顯示、依分類分組的食材選單、單位小數提示（後端 issue 模組＋前端 IngredientPicker/RecentIssues）。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：依上述決策，於領用頁加入最近領用紀錄區塊與分類篩選選單。
- AI 產出摘要：後端新增食材分類/效期狀態/低庫存欄位與領用紀錄分組查詢；前端新增 IngredientPicker.tsx、RecentIssues.tsx 並串接頁面。
- 人工判斷與修正：這一輪的方向來自本人試用後的意見：要留領用紀錄、食材多要能分類選、單位要合理；做完再試，又指出雞蛋不該有小數、小數點容易誤看、欄位沒對齊。
- 採用程度：大幅修改
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-06.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 15

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：補充後端整合測試（分類、效期狀態、低庫存、紀錄分組排序）與前端對應測試。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：為新增的分類/紀錄功能補測試覆蓋率。
- AI 產出摘要：後端新增測試驗證選項帶分類/狀態/低庫存資訊，後端424個、前端194個測試全過，含lint/typecheck/build。
- 人工判斷與修正：測試內容沒有提出修改。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-06.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：E（測試計畫）
- 狀態：已確認

## 16

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：排查並修正後端熱重載未套用新路由，造成 /issues 回404（應為401）的問題。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：（AI自行發現API行為異常並排查，過程未見使用者介入）
- AI 產出摘要：確認 uvicorn --reload 只在首次修改 repository.py 時觸發，之後改 router 未重新載入；重啟後端服務解決。
- 人工判斷與修正：問題由 AI 自己發現並排除，本人沒有介入。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-06.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 17

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：需求
- 具體工作：依使用者對單位小數顯示、版面對齊、如何測試非FEFO、紀錄無法修改刪除等回饋做出決策（新增沖銷領用、雞蛋整數限制方式）。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：使用者指出雞蛋等計數單位不應有小數、小數顯示易誤看、需要對齊，且填錯領用無法更正。
- AI 產出摘要：AI 說明架構 AD-5「異動只能新增」限制，提出以「沖銷」反向紀錄更正，並就整數單位限制提出三個選項，記錄使用者選擇結果。
- 人工判斷與修正：指出紀錄填錯無法更正，並提出修改、刪除也應留下紀錄，因此決定做「沖銷領用」；雞蛋整數限制沒有採用 AI 建議的後端擋輸入，選擇只改顯示。
- 採用程度：大幅修改
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-07.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：B 需求分析
- 狀態：已確認

## 18

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：程式
- 具體工作：實作沖銷領用功能（StockLedger.reverse串接API與前端確認流程）與整數單位共用驗證規則 app/domain/units.py，並新增數量顯示元件 Quantity.tsx。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：依決策實作沖銷領用與單位限制，並改善小數顯示易誤看的問題。
- AI 產出摘要：新增 units.py 共用整數單位驗證規則、沖銷領用 API 與前端「沖銷」按鈕流程，新增 Quantity.tsx 統一數量顯示格式（去除多餘0、淡化小數部分）。
- 人工判斷與修正：沖銷功能是依本人提出的「填錯要能更正、而且要留紀錄」而做；做完再試，要求拿掉「不會有非 FEFO 情況」的文字。
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-07.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 19

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：補充沖銷領用與整數單位限制的後端單元/整合測試，以及前端數量顯示與沖銷流程測試。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：為新功能（沖銷、整數單位驗證、數量顯示）補測試。
- AI 產出摘要：後端新增沖銷與整數單位測試，445個測試通過；修正前端因顯示格式變動產生的測試失敗，並排查jsdom下Textarea autosize相容性問題，205個測試通過。
- 人工判斷與修正：測試內容沒有提出修改。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-07.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：E（測試計畫）
- 狀態：已確認

## 20

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：排查並修正後端熱重載卡在舊程式碼，造成沖銷路由回405的問題。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：（AI自行發現沖銷API異常並排查，過程未見使用者介入）
- AI 產出摘要：確認熱重載未生效，重新啟動後端服務後確認沖銷路由可正常回應。
- 人工判斷與修正：問題由 AI 自己發現並排除，本人沒有介入。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-07.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 21

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：需求
- 具體工作：依使用者對「示範資料無法測出非FEFO」「選單切換分類會關閉」「缺少進場/互動動畫」的回饋做出決策，同意重灌開發資料庫。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：使用者指出「不會有非FEFO情況」的說明文字可拿掉、示範資料無法重現該情境、選單互動與動畫需改善。
- AI 產出摘要：AI 說明需重灌資料庫才能產生多批次示範資料，列出影響範圍（會清除既有測試紀錄）供確認。
- 人工判斷與修正：使用者指出「不會有非FEFO情況」的提示文字不需要、示範資料無法重現非FEFO情境、選單切換分類會意外關閉、缺少進場與互動動畫，並同意重灌開發資料庫（會清除既有測試紀錄）。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-08.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：B 需求分析
- 狀態：已確認

## 22

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：程式
- 具體工作：修改示範資料種子（增加5種多批次食材）、新增食材選單分類保持開啟機制（第一版）、頁面進場與互動動畫（issue.module.css、motion.ts），並重灌開發資料庫。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：參考儲存位置頁的動畫寫法為領用頁加上動畫；調整示範資料使多種食材有兩個以上可用批次。
- AI 產出摘要：修改 app/cli.py 示範資料種子，新增 issue.module.css、motion.ts，調整 IngredientPicker 分類點擊邏輯（第一版嘗試以阻止失焦維持清單開啟），重灌後五種食材各有兩批次。
- 人工判斷與修正：要求補資料讓非 FEFO 情況測得到、切換分類時選單不要關閉、互動要有動畫；做完再試，指出選單還是會關閉，這部分沒有通過，要求重做。
- 採用程度：大幅修改
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-08.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 23

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：補充分類篩選、單批次情境與動畫相關的前端測試。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：為選單分類保持開啟與單批次時不顯示提示的行為補測試。
- AI 產出摘要：新增/修改22項測試全數通過，後端446個、前端207個測試與lint/typecheck/build全過。
- 人工判斷與修正：測試雖然通過，但實際操作選單仍會關閉，因此沒有以測試結果為準，要求再查原因。
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-08.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：E（測試計畫）
- 狀態：已確認

## 24

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：使用者回報選單切換分類仍會關閉（上一版未修正成功），排查根因為 Chip 元件點擊造成輸入框失焦，改以 Mantine Combobox 自組元件將分類按鈕併入下拉清單內解決。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：使用者回報「3.沒做到，選單還是會關閉」，要求重新排查並修正。
- AI 產出摘要：重寫 IngredientPicker.tsx，改用 Combobox 將分類按鈕放進下拉清單頂端，點分類不再觸發清單關閉；修正因文字查詢造成測試誤判的斷言方式（改用 aria-describedby）。
- 人工判斷與修正：使用者回報「3.沒做到，選單還是會關閉」，指出前次修正未成功，要求重新排查根因。
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-09.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 25

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：程式
- 具體工作：依使用者意見將白米、鮭魚片的計量單位改為「袋」「包」（原為公斤），並重灌開發資料庫。
- AI 工具／BMad 技能：Claude Code
- Prompt 重點：使用者指出以中小餐廳規模，白米、鮭魚片應以袋/包等實際進貨單位計量，而非直接用公斤量秤。
- AI 產出摘要：修改 app/cli.py 示範資料，白米改為每袋約20公斤（3袋+2袋）、鮭魚片改為每包約1公斤，重灌後庫存核對通過，後端446個、前端208個測試全過。
- 人工判斷與修正：使用者具體指出白米、鮭魚片單位不合理（中小餐廳規模應以袋/包計量），並同意 AI 建議重灌資料庫。
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-09.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 26

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：使用者再次回報選單仍會關閉且需與「需要數量」欄位對齊，以 Playwright 在本機 Chrome 實際操作排查根因並修正。
- AI 工具／BMad 技能：Claude Code（搭配本機 Playwright 除錯腳本）
- Prompt 重點：使用者回報「選單那個還是不行」並要求與數量欄對齊，要求 AI 不只靠單元測試驗證。
- AI 產出摘要：找出根因為 Chip（label+radio）點擊造成瀏覽器焦點轉移無法被阻止，改用一般按鈕；修正食材框高度與「取得建議」按鈕對齊問題；以 Playwright 實際於本機 Chrome 驗證換分類、選食材、捲動頁面皆正常。
- 人工判斷與修正：使用者再次回報選單仍會關閉，並要求與「需要數量」欄位對齊，促使 AI 以 Playwright 於真實瀏覽器重現並定位根因，而非僅依賴單元測試判斷。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-10.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 27

- 日期：2026-11-08
- 成員：黃予岑
- 軟工活動：管理
- 具體工作：執行 /ship 流程完成最終檢查、commit、push 並建立 PR #19。
- AI 工具／BMad 技能：Claude Code＋ship skill
- Prompt 重點：使用者輸入 /ship，請 AI 完成送出流程。
- AI 產出摘要：確認分支與未commit變更、執行全專案測試（後端446個、前端208個）後，以使用者帳號commit並push，開立PR #19，並產出AI使用紀錄草稿 docs/ai-evidence/20261108-mintguesss-35da92f7/rows.md 待使用者補充確認。
- 人工判斷與修正：自己測過、選單問題修好後，才下指令提交並開 PR。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261108-mintguesss-35da92f7/turn-11.png、docs/ai-evidence/20261108-mintguesss-35da92f7/transcript.md
- 對應文件章節：A 專案管理
- 狀態：已確認
