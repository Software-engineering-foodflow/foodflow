# AI 使用紀錄草稿：核准並繼續

> AI 依對話紀錄自動起草。**請本人檢查每一列**，特別是「人工判斷與修正」與「採用程度」；確認後把「狀態」改成「已確認」。
> 「軟工活動」只能填：需求、設計、程式、測試、除錯、審查、文件、管理；「採用程度」只能填：直接採用、小幅修改、大幅修改、僅參考、不採用。不需要的列整段刪掉。

## 1

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：設計
- 具體工作：撰寫 Story 9.1（資料庫備份與還原）的實作規格書
- AI 工具／BMad 技能：Claude Code + bmad-build（spec-template, step-02-plan）
- Prompt 重點：執行 /bmad-build，依 epics.md 中 Story 9.1 的需求，調查現有程式碼並產出可驗收的技術規格
- AI 產出摘要：產出 spec-9-1-backup-restore.md，定義 backup.sh/restore.sh 行為、.gitignore 調整與 8 種情境的驗證矩陣
- 人工判斷與修正：使用者選擇先 stash 未相關的修改再開新分支（而非直接 commit 或在原分支做）；選擇在開發資料庫實測備份還原（而非只測部分情境）；選擇保留完整 spec 不拆分（即使超過建議 token 上限）
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-01.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：C（架構）
- 狀態：已確認

## 2

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：程式
- 具體工作：由 subagent 依規格實作 scripts/backup.sh 與 scripts/restore.sh
- AI 工具／BMad 技能：Claude Code + bmad-build（step-03-implement subagent）
- Prompt 重點：核准 spec 後，指派 implementation subagent 依 spec 完成備份／還原腳本
- AI 產出摘要：新增 scripts/backup.sh、scripts/restore.sh，AI 自行核對 diff 與 spec 逐項比對
- 人工判斷與修正：使用者於上一輪 checkpoint 後下達「核准並繼續」，確認規格並授權進入實作階段
- 採用程度：大幅修改
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-02.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 3

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：在開發資料庫 foodflow 上實測備份／還原腳本的 8 種情境（正常還原、取消、筆數不符、db 未啟動、連線中、備份中異動等）
- AI 工具／BMad 技能：Claude Code（Bash 工具直接執行腳本與 docker 指令）
- Prompt 重點：要求 AI 自行停止衝突的 uvicorn 程序後立即執行完整測試矩陣
- AI 產出摘要：8 種情境全部實測通過，並將結果記入 spec 的 Implementation Notes
- 人工判斷與修正：使用者選擇「你去停後開始測」，授權 AI 直接停止另一個 session 意外重啟的 uvicorn 程序並重測，而非跳過還原測試
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-02.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認

## 4

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：審查
- 具體工作：對 Story 9.1 第一版實作進行三方並行審查（Blind Hunter、Edge Case Hunter、Verification Gap）並逐項核實分類
- AI 工具／BMad 技能：Claude Code + bmad-build（step-04-review，三個審查 subagent）
- Prompt 重點：依流程同時派出三個獨立審查 agent 檢查實作，再由主 agent 核實每項發現並分類為要修／駁回／延後
- AI 產出摘要：共 21 項發現，9 項列入需修正、1 項延後記入 deferred-work.md、11 項駁回，分類理由寫入 spec 的 Review Triage Log
- 人工判斷與修正：審查意見由 AI 逐項核實分類，本人沒有逐條介入。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-02.png、docs/ai-evidence/20261109-mintguesss-98f47363/turn-03.png、docs/ai-evidence/20261109-mintguesss-98f47363/turn-04.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認

## 5

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：依第一輪審查結果修訂 spec 並重新實作 backup.sh/restore.sh（含 schema 版本檢查、還原前備份、連線複查等 9 項修正）
- AI 工具／BMad 技能：Claude Code + bmad-build（重跑 step-03 re-implement subagent）
- Prompt 重點：將審查認定要修的項目回饋給實作 subagent 重做，並補測新增的版本檢查情境
- AI 產出摘要：第二版實作通過 AI 自行抽測的三個關鍵情境（schema 版本不符、正常還原、確認後連線複查）
- 人工判斷與修正：修正內容沒有提出修改。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-04.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 6

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：審查
- 具體工作：對第二版實作進行第二輪三方並行審查
- AI 工具／BMad 技能：Claude Code + bmad-build（step-04-review r2）
- Prompt 重點：比照第一輪流程，重新派出三個審查 agent 確認修正是否完整，並核對與第一輪重複的發現
- AI 產出摘要：新發現中僅 2 項需修正（alembic_version 空表誤擋還原、dump 檔權限未設 600），其餘與第一輪重複或駁回
- 人工判斷與修正：第二輪審查由 AI 執行並分類，本人沒有逐條介入。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-04.png、docs/ai-evidence/20261109-mintguesss-98f47363/turn-05.png、docs/ai-evidence/20261109-mintguesss-98f47363/turn-06.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認

## 7

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：修正第二輪審查發現的兩項小問題，並重跑 spec 驗證清單確認通過
- AI 工具／BMad 技能：Claude Code（SendMessage 回饋給實作 subagent 修正）
- Prompt 重點：將兩項一行即可修復的問題交回實作 subagent 處理，修好後依 spec 驗證清單重新驗證
- AI 產出摘要：修正後語法檢查與驗證清單皆通過，spec 狀態標記為 done，sprint 狀態改為 review
- 人工判斷與修正：修正內容沒有提出修改；要求六項收尾事項都處理完才能提交。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-06.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：D（物件設計）
- 狀態：已確認

## 8

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：管理
- 具體工作：完成 Story 9.1 收尾事項（刪舊備份、重啟後端、設腳本執行權限）並執行 ship 流程 commit/push
- AI 工具／BMad 技能：Claude Code + ship skill
- Prompt 重點：使用者指示「以上六項都處理完後 /ship」，要求 AI 先處理收尾事項再執行標準出貨流程
- AI 產出摘要：已 commit 並 push 到 feat/ops-backup-restore 分支（commit ba05e0a），並提供 PR 說明文字供使用者手動開 PR；完成 stash pop 恢復使用者原本分支的修改
- 人工判斷與修正：使用者下達 /ship 指令並確認前述六項已處理完畢；AI 說明因本機無 gh CLI，PR 需使用者自行手動開啟
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-07.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：A（專案管理）
- 狀態：已確認

## 9

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：調查並嘗試修正 PR #23 CI 中 backend 檢查失敗的問題
- AI 工具／BMad 技能：Claude Code（GitHub API 查詢 check-runs、worktree 修改 ci.yml）
- Prompt 重點：使用者回報 PR 有一項檢查沒過，兩輪追問後要求 AI 排查原因並修正
- AI 產出摘要：查出失敗原因是 GitHub Releases 下載 uv 逾時（504），與程式碼無關；在另開的 worktree 中將 ci.yml 的 setup-uv 改為 pipx 安裝固定版本 uv，但因 commit/push 權限限制未能推送到 PR 分支
- 人工判斷與修正：使用者兩次回報「一樣」要求繼續排查，而非接受 AI 最初建議的「直接 Re-run 即可」；AI 依專案規定（commit 由本人執行）未代為 push 修正，留待使用者自行 commit
- 採用程度：僅參考
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-08.png、docs/ai-evidence/20261109-mintguesss-98f47363/turn-09.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：A（專案管理）
- 狀態：已確認

## 10

- 日期：2026-11-09
- 成員：黃予岑
- 軟工活動：除錯
- 具體工作：調查背景重啟的 8000 埠後端出現 exit 127 通知及前端進貨頁 404 的原因
- AI 工具／BMad 技能：Claude Code（讀取背景任務 log、curl 健康檢查）
- Prompt 重點：系統通知 8000 後端背景程序失敗，需判斷服務是否真的中斷
- AI 產出摘要：確認 /health 仍正常，退出的只是外層 uv run 程序而非伺服器本身；404 是因為切回 feat/backup 分支後缺少進貨單相關 API 所致，與 Story 9.1 無關
- 人工判斷與修正：問題由 AI 查明原因，本人沒有介入，也沒有要求修改。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261109-mintguesss-98f47363/turn-10.png、docs/ai-evidence/20261109-mintguesss-98f47363/transcript.md
- 對應文件章節：A（專案管理）
- 狀態：已確認
