# AI 使用紀錄草稿：NFR-07 負載測試

## 1

- 日期：2026-12-06
- 成員：謝文佳
- 軟工活動：測試
- 具體工作：依 NFR-07 製作壓測造資料工具、k6 腳本及 F「肆、壓力測試」，並保存實測佐證。
- AI 工具／BMad 技能：Codex、bmad-build
- Prompt 重點：對照專案 SRS、E 計畫、QA 測試設計與老師的 F 範本，使用獨立演練環境執行 10 人驗收與 50／100／200 人階梯加壓，將結果寫入 F。
- AI 產出摘要：建立 500 項食材、5,000 個批次、20,000 筆種子異動。10 人查詢及查詢＋領用達門檻，完整混合個案的報廢步驟依 D-1 阻擋。100 人為首個越界的已測級距。完成 F 報告、11 份 k6 摘要、庫存核對及 114 項相關整合測試。
- 人工判斷與修正：要求先對照專案壓測規定與老師的 F 範本，確認應補的報告欄位、API 情境與判讀方式後，同意依修訂方向實作。
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261206-user-nfr07/transcript.md、docs/project-docs/f-test-report/4-stress.md、docs/project-docs/f-test-report/evidence/nfr07-20261206/python-post-review.txt
- 對應文件章節：F 肆、壓力測試（NFR-07）
- 狀態：已確認

## 2

- 日期：2026-12-06
- 成員：謝文佳
- 軟工活動：除錯
- 具體工作：修正 PR #52 的後端 CI 造資料測試遇到短暫表鎖即失敗。
- AI 工具／BMad 技能：Codex
- Prompt 重點：提供 GitHub Actions 失敗畫面及 pytest 日誌，確認採用修正並更新現有 PR。
- AI 產出摘要：將造資料表鎖改為有上限的等待，持續衝突時仍回滾並拒絕寫入。新增 PostgreSQL 整合測試，驗證短暫維護鎖釋放後可繼續造資料。
- 人工判斷與修正：提供 CI 失敗日誌，確認採用表鎖修正，並推到原功能分支更新 PR #52。
- 採用程度：直接採用
- 截圖／檔案：https://github.com/Software-engineering-foodflow/foodflow/pull/52/checks、backend/tests/integration/test_seed_load_test.py
- 對應文件章節：F 肆、壓力測試（TC-NFR07-01）
- 狀態：已確認
