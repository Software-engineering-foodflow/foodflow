# AI 使用紀錄草稿：依據 _bmad-output/test-artifacts/test-desi…

> AI 依對話紀錄自動起草。**請本人檢查每一列**，特別是「人工判斷與修正」與「採用程度」；確認後把「狀態」改成「已確認」。
> 「軟工活動」只能填：需求、設計、程式、測試、除錯、審查、文件、管理；「採用程度」只能填：直接採用、小幅修改、大幅修改、僅參考、不採用。不需要的列整段刪掉。

## 1

- 日期：2026-11-29
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：依 test-design-qa.md 與 F 測試報告，補齊 TC-FR10-03、TC-FR12-04（後端整合測試）與 TC-FR12-01、TC-FR14-06（前端領用連結）四個測試個案的程式與斷言
- AI 工具／BMad 技能：Claude Code／bmad-testarch-automate（Murat persona）
- Prompt 重點：依據 test-design-qa.md 與 docs/f-test-report/ 新增 TC-FR10-03、TC-FR12-04，並補完 TC-FR12-01、TC-FR14-06 的斷言，完成後跑 pytest／ruff／lint-imports 與前端 test/lint/typecheck 全部通過
- AI 產出摘要：編輯 backend/tests/integration/test_issues.py、test_alerts.py 與 frontend/src/features/alerts/alerts.test.tsx 新增/補齊斷言，後端 3 案例與前端案例皆跑通過
- 人工判斷與修正：指定要補的四個個案與完成標準（全部檢查通過才回報）。AI 指出 TC-FR14-06 原本的預期（領用連結帶批次）與 AD-23 不一致；我確認依 AD-23：領用連結只帶食材，批次由領用頁依 FEFO 重新建議，前端不自行決定批次，並同意改寫 F 文件該步的預期結果。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261129-mintguesss-ecdc4e25/turn-01.png、docs/ai-evidence/20261129-mintguesss-ecdc4e25/turn-02.png、docs/ai-evidence/20261129-mintguesss-ecdc4e25/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認

## 2

- 日期：2026-11-29
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：為後端加入 pytest-cov、前端加入 @vitest/coverage-v8 並新增覆蓋率量測指令，實際執行量測取得敘述與分支覆蓋率
- AI 工具／BMad 技能：Claude Code／bmad-testarch-automate（Murat persona）
- Prompt 重點：後端加 pytest-cov（dev 相依）、前端加 @vitest/coverage-v8，新增 uv run pytest --cov 與 npm run test:coverage 指令，不改 CI 門檻，跑一次取得覆蓋率數字
- AI 產出摘要：更新 backend/pyproject.toml、frontend/package.json、vite.config.ts 與 .gitignore，執行覆蓋率量測得到後端敘述 98.4%／分支 93.7%，前端敘述 92.4%／分支 88.4%
- 人工判斷與修正：指定只加入量測工具、不改 CI 門檻，避免現有 PR 因門檻而失敗；確認量測結果（後端 98.4%／93.7%、前端 92.4%／88.4%）寫入 F 文件。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261129-mintguesss-ecdc4e25/turn-02.png、docs/ai-evidence/20261129-mintguesss-ecdc4e25/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認

## 3

- 日期：2026-11-29
- 成員：黃予岑
- 軟工活動：文件
- 具體工作：將覆蓋率數據填入 1-2-automation.md 第（六）節並刪除 TODO，同步更新 1-1-4-alerts.md、1-1-2-storage-issue.md 與 test-design-qa.md 內相關個案狀態為「既有」
- AI 工具／BMad 技能：Claude Code／bmad-testarch-automate（Murat persona）
- Prompt 重點：補完覆蓋率表格並刪掉 TODO 註解，把本次補完的個案狀態從「新增」／「待核對」改成「既有」
- AI 產出摘要：編輯 docs/f-test-report/1-2-automation.md、1-1-4-alerts.md、1-1-2-storage-issue.md 與 _bmad-output/test-artifacts/test-design-qa.md 的狀態欄位與覆蓋率表格
- 人工判斷與修正：要求只有真的補完斷言的個案才改成「既有」；TC-NFR06 系列尚未實際演練，維持「新增」。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261129-mintguesss-ecdc4e25/turn-02.png、docs/ai-evidence/20261129-mintguesss-ecdc4e25/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認

## 4

- 日期：2026-11-29
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：依 test-design-qa.md 附錄 C 骨架建立備份還原自動化測試 backend/tests/ops/test_backup_restore.py（TC-NFR06-01～08、10），並以 ops marker 設定預設不收集執行
- AI 工具／BMad 技能：Claude Code／bmad-testarch-automate（Murat persona）
- Prompt 重點：照附錄 C 骨架寫備份還原測試，註冊 ops marker 且 addopts 加 -m "not ops"，fixture 要先檢查四個環境變數指向演練環境否則直接失敗，只寫測試不要實際跑還原
- AI 產出摘要：新增 backend/tests/ops/__init__.py 與 test_backup_restore.py，於 pyproject.toml 註冊 ops marker，驗證 11 個案例可被收集但預設不執行、環境檢查能正確擋下
- 人工判斷與修正：要求 ops 測試預設排除、只寫不執行還原，避免誤觸覆蓋開發資料庫。AI 發現附錄 C 骨架的環境檢查先寫死變數再斷言，永遠會通過，改成檢查實際環境變數；我同意採用較嚴格的版本。
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261129-mintguesss-ecdc4e25/turn-02.png、docs/ai-evidence/20261129-mintguesss-ecdc4e25/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認

## 5

- 日期：2026-11-29
- 成員：黃予岑
- 軟工活動：審查
- 具體工作：執行 /ship 出貨前程式碼審查，針對前述測試改動找出 8 項問題（備份還原測試 healthcheck 誤判、資料未還原、備份未清理、文件狀態與措辭不一致等）並修正 7 項
- AI 工具／BMad 技能：Claude Code／ship（code-review skill）
- Prompt 重點：使用者執行 /ship，要求在出貨前審查工作樹中的改動，只修正問題，不 commit、不 push、不留言
- AI 產出摘要：修正 test_backup_restore.py 的 TCP 就緒等待、TC-NFR06-01 執行後還原資料、baseline 備份用後即刪，並統一「不收集」措辭、更新 pyproject.toml、1-2-automation.md、test-design-qa.md、automation-summary.md 的對應內容；重跑 ruff、ESLint、tsc、前端預警測試全部通過
- 人工判斷與修正：逐項確認 8 項審查結果，接受 7 項修正，其中 TC-NFR06-01 演練資料越跑越少、TC-NFR06-08 資料庫未就緒時結果不穩定，是實際缺陷。未處理的 1 項是分支名稱不符命名規則，由我手動改名為 chore/test-f-ken-cases；並修改 ship 規則：審查修正後檢查通過就直接推送。
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261129-mintguesss-ecdc4e25/turn-03.png、docs/ai-evidence/20261129-mintguesss-ecdc4e25/transcript.md
- 對應文件章節：F（測試報告）
- 狀態：已確認
