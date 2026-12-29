# 2026-12-08 全套重跑

用來填寫壹章 1-1-1～1-1-5 各個案的「實際結果」「通過與否」。

| 項目 | 結果 |
| --- | --- |
| 程式版本 | main 87e25c8（含 D-1 修正）合併 `docs/westgwa-final-test-report` |
| 後端 | `uv run pytest`：828 passed、11 deselected（ops 備份還原測試預設排除，另見伍章） |
| 前端 | `npx vitest run`：318 passed |
| 環境 | Linux、Python 3.13、PostgreSQL 16、Node.js 24 |

個案與測試函式的對應寫在各個案的備註。CI（GitHub Actions，PostgreSQL 17）在 PR 上會再跑一次同一套測試。
