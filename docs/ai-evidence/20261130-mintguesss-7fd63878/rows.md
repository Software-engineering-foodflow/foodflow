# AI 使用紀錄草稿：/ship-pr

> AI 依對話紀錄自動起草。**請本人檢查每一列**，特別是「人工判斷與修正」與「採用程度」；確認後把「狀態」改成「已確認」。
> 「軟工活動」只能填：需求、設計、程式、測試、除錯、審查、文件、管理；「採用程度」只能填：直接採用、小幅修改、大幅修改、僅參考、不採用。不需要的列整段刪掉。

## 1

- 日期：2026-11-30
- 成員：黃予岑
- 軟工活動：管理
- 具體工作：執行 /ship-pr 指令確認 PR #46 的 commit／push／PR 狀態，並檢查 AI 使用紀錄文件（rows.md、README.md 索引）是否齊備
- AI 工具／BMad 技能：Claude Code ＋ ship-pr skill
- Prompt 重點：使用者輸入 /ship-pr，要求 AI 確認目前分支是否已 commit、push，PR 是否已開，並檢查 AI 使用紀錄是否符合規定
- AI 產出摘要：確認 PR #46（OPEN，commit 93940cc 已推送、本機與遠端同步），同時發現兩項待修正問題：(1) docs/ai-evidence/20261130-mintguesss-295cf2d1/ 缺少規定必備的 rows.md；(2) docs/ai-evidence/README.md 索引摘要損壞
- 人工判斷與修正：只用來確認 PR 狀態與紀錄是否齊備；對話停在 AI 列出待辦事項，沒有後續修改。
- 採用程度：僅參考
- 截圖／檔案：docs/ai-evidence/20261130-mintguesss-7fd63878/turn-01.png、docs/ai-evidence/20261130-mintguesss-7fd63878/transcript.md
- 對應文件章節：G（AI使用紀錄）
- 狀態：已確認
