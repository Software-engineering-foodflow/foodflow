# AI 使用紀錄：F 專案測試報告章節拆分（claude.ai 網頁對話）

> AI 依對話紀錄自動起草。**請本人檢查每一列**，特別是「人工判斷與修正」與「採用程度」；確認後把「狀態」改成「已確認」。
> 「軟工活動」只能填：需求、設計、程式、測試、除錯、審查、文件、管理；「採用程度」只能填：直接採用、小幅修改、大幅修改、僅參考、不採用。不需要的列整段刪掉。

## 1

- 日期：2026-11-29
- 成員：黃予岑
- 軟工活動：文件
- 具體工作：依老師的 F 範例目錄，把測試設計拆成 F 文件章節與分工檔案，並撰寫自己負責的章節
- AI 工具／BMad 技能：Claude（claude.ai 網頁對話，連結本機 repo）拆分 F 文件；Claude Code（session 20261123-mintguesss-7d7ecf31）同步測試計畫、改名與審查修正
- Prompt 重點：依範例目錄（單元、整合、END-TO-END、壓力測試）重新對應分工，讓組員可以直接開始寫自己的部分
- AI 產出摘要：`docs/f-test-report/`：README（分工、截止日、寫法、交件方式）、各模組個案檔（已列好編號、需求與對應測試函式）；完成儲存位置與領用 15 個、預警 16 個個案，以及自動化測試章節與單元測試開頭
- 人工判斷與修正：確定期末分工（黃予岑 E 主編與單元測試彙整、自動化測試、備份還原；田珈榕整合與 E2E；謝文佳壓力測試；郭明儒 F、G），預警模組改由黃予岑撰寫以平衡工作量；以 Claude Code 審查後修正 7 處（verify-stock 實際只有 4 個測試檔呼叫、TC-FR11-01 缺少重置資料、TC-FR05-04 與 TC-FR05-05 前置條件不完整、前端測試檔數、int/ 目錄縮寫說明、進度檔個案數）；第二輪審查再修 6 處（演練環境補 `DATABASE_URL`、`ops` marker 不進 CI、D-1 暫緩清單補 TC-FR12-03 等、前端測試數改為實測 22 檔 341 個、整合測試排程、Ken 統一為黃予岑）
- 採用程度：小幅修改
- 截圖／檔案：docs/project-docs/f-test-report/README.md、docs/project-docs/f-test-report/1-1-2-storage-issue.md、docs/project-docs/f-test-report/1-1-4-alerts.md、docs/ai-evidence/20261123-mintguesss-7d7ecf31/transcript.md（Claude Code 部分；session 以 /clear 結束後自動更新）
- 對應文件章節：E 測試計畫、F 專案測試報告
- 狀態：已確認
