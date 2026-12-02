# AI 使用紀錄草稿：E2E 整合測試與 F 文件

> AI 依對話紀錄整理。**請本人檢查每一列**，特別是「人工判斷與修正」與「採用程度」；確認後把「狀態」改成「已確認」。
> 「軟工活動」只能填：需求、設計、程式、測試、除錯、審查、文件、管理；「採用程度」只能填：直接採用、小幅修改、大幅修改、僅參考、不採用。不需要的列整段刪掉。

## 1

- 日期：2026-12-02
- 成員：ChiaJungTien（田珈榕）
- 軟工活動：測試
- 具體工作：建立 TC-SM-01、TC-SM-02 Playwright E2E 流程與隔離測試資料準備，執行 E2E 驗證。
- AI 工具／BMad 技能：Codex；bmad-review（文件審查）
- Prompt 重點：完成田珈榕分工的 E2E 整合測試與 Demo 資料；使用專用 `_test` PostgreSQL，固定日期並保留 D-1 報廢限制。
- AI 產出摘要：新增 Playwright 測試、執行 runner、設定檔、資料庫守門測試與 demo seed；補上 alerts integration 測試。E2E 執行結果為 6 個通過、1 個 D-1 個案跳過。
- 人工判斷與修正：使用者確認 Ken 是黃予岑，並指定執行田珈榕的任務；要求保存既有修改、基於最新 `main` 建分支並推送。使用者保留 D-1 阻擋狀態（待本人核對）。
- 採用程度：直接採用
- 截圖／檔案：`docs/ai-evidence/20261202-chiajungtien-01a23569/turn-04.png`、`turn-08.png`、`turn-15.png`、`transcript.md`
- 對應文件章節：F 文件參章 E2E 測試計畫；`frontend/e2e/`
- 狀態：已確認

## 2

- 日期：2026-12-02
- 成員：ChiaJungTien（田珈榕）
- 軟工活動：文件
- 具體工作：補寫 F 文件進貨與庫存、整合測試、E2E 測試章節及 Demo 腳本。
- AI 工具／BMad 技能：Codex；bmad-review
- Prompt 重點：參照既有測試個案格式完成進貨與庫存章節；檢查整合測試與 E2E 文件是否仍需修改，依實際執行結果更新。
- AI 產出摘要：更新 `1-1-3-receipt-inventory.md`、`2-integration.md`、`3-e2e.md`，新增 `demo-script.md` 與整合 E2E 規格文件。
- 人工判斷與修正：使用者要求更新文件，並指定將這次新增及修改的內容放到新分支推送至 GitHub；執行結果須區分已通過項目、D-1 跳過項目及尚未執行的 pytest 整合測試（待本人核對）。
- 採用程度：直接採用
- 截圖／檔案：`docs/ai-evidence/20261202-chiajungtien-01a23569/turn-09.png`、`turn-14.png`、`turn-15.png`、`transcript.md`
- 對應文件章節：F 文件壹（一）、貳、參；Demo 腳本
- 狀態：已確認

## 3

- 日期：2026-12-02
- 成員：ChiaJungTien（田珈榕）
- 軟工活動：除錯
- 具體工作：修正 PR #49 的 backend Ruff 與 frontend ESLint 失敗。
- AI 工具／BMad 技能：Codex
- Prompt 重點：依 GitHub Actions 的錯誤訊息修正兩個 CI lint 工作。
- AI 產出摘要：將 D-1 skip 標註拆成多行，避免 Ruff E501；在兩個 Node ESM 檔明確匯入 `process` 和 `URL`，解除 ESLint `no-undef`。本機 Ruff 與 ESLint 均通過。
- 人工判斷與修正：使用者提供 PR CI 失敗資訊並要求修正；修改範圍依錯誤訊息限於 Ruff 行長與 ESLint Node globals。
- 採用程度：直接採用
- 截圖／檔案：`docs/ai-evidence/20261202-chiajungtien-01a23569/transcript.md`
- 對應文件章節：PR #49 backend/frontend CI
- 狀態：已確認

## 4

- 日期：2026-12-02
- 成員：ChiaJungTien（田珈榕）
- 軟工活動：除錯
- 具體工作：修正 PR #49 backend integration test 因 HTTP cookie 傳遞方式而失敗。
- AI 工具／BMad 技能：Codex
- Prompt 重點：檢查剩餘 backend CI 失敗並修正。
- AI 產出摘要：將測試登入 cookie 移至 `TestClient` cookie jar，移除各請求上的 `cookies=` 參數，以避免新版 `httpx2` 的棄用警告。
- 人工判斷與修正：使用者提供 CI job 並要求延續修復。GitHub CI 記錄確認唯一失敗為 `DeprecationWarning`；本機 Ruff 與 Python 編譯檢查通過。因本機 `foodflow_test` 資料庫遷移狀態不一致，未能完成本機 pytest 驗證。
- 採用程度：直接採用
- 截圖／檔案：`backend/tests/integration/test_alerts.py`、`docs/ai-evidence/20261202-chiajungtien-01a23569/transcript.md`
- 對應文件章節：PR #49 backend CI
- 狀態：已確認
