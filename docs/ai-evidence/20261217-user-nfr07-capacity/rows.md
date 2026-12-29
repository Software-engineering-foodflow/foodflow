# NFR-07 並行控制與壓力測試

## 1

- 日期：2026-12-16
- 成員：謝文佳
- 軟工活動：除錯
- 具體工作：診斷同步工作與連線池互相等待，改善預警查詢。
- AI 工具／BMad 技能：Codex
- Prompt 重點：查明非線性延遲原因，讓 100 人混合負載達標。
- AI 產出摘要：在 API 入口限制並行請求，減少預警查詢載入的欄位，新增名額釋放測試。100 人升載場查詢 P95 為 0.211 秒。
- 人工判斷與修正：提出 100 人達標目標，採用並行限制與預警查詢改善。
- 採用程度：直接採用
- 截圖／檔案：backend/app/core/admission.py、backend/tests/unit/test_api_concurrency.py、docs/project-docs/f-test-report/4-stress-evidence.md
- 對應文件章節：F 肆、壓力測試（NFR-07）
- 狀態：已確認

## 2

- 日期：2026-12-17
- 成員：謝文佳
- 軟工活動：測試
- 具體工作：整合階梯式負載測試及查詢 P95 趨勢。
- AI 工具／BMad 技能：Codex
- Prompt 重點：記錄測試環境，確認承載上限，依範例逐級列出圖表及總表。
- AI 產出摘要：整理 13 個級距、27 場量測。400 人三場皆通過，425 人僅一場通過，450 與 475 人均未達標。
- 人工判斷與修正：要求前段單場、後段三場、續測至 475 人並補齊各級圖表及總表。
- 採用程度：大幅修改
- 截圖／檔案：docs/project-docs/f-test-report/4-stress.md、docs/project-docs/f-test-report/figures/FoodFlow-P95.png、docs/project-docs/f-test-report/evidence/nfr07-20261217-limit/run-status.tsv
- 對應文件章節：F 肆、壓力測試（NFR-07）
- 狀態：已確認
