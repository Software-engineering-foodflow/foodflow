# AI 使用佐證（自動產生）

每次 Claude Code 對話結束時自動產生。每個資料夾有 `transcript.md`（完整文字稿）、`rows.md`（AI 起草的紀錄列，要本人確認）與 `turn-NN.png`（紀錄列引用到的對話卡片圖），G 文件直接引用。

彙整成 Excel：`node scripts/ai-evidence/build-log.mjs` → `docs/G-AI使用紀錄.xlsx`。

| 日期 | 成員 | 分支 | 主題（第一個指令） | 輪數 | 資料夾 |
| --- | --- | --- | --- | --- | --- |
| 2026-10-29 20:17 | 黃予岑 |  | 幫我寫覆寫設定，把 output_folder 改成 _bmad-output，… | 3 | [20261029-mintguesss-17268418](20261029-mintguesss-17268418/) |
| 2026-10-29 20:21 | 黃予岑 |  | PRD | 19 | [20261029-mintguesss-36a12b47](20261029-mintguesss-36a12b47/) |
| 2026-11-05 02:16 | 黃予岑 | docs/architecture | 依 README 的開發環境需求檢查並安裝：用 uv 安裝 Python 3.1… | 3 | [20261105-mintguesss-0b97d4d3](20261105-mintguesss-0b97d4d3/) |
| 2026-11-05 02:33 | 黃予岑 | chore/skeleton | <pasted_content id="dc2b"> | 13 | [20261105-mintguesss-502997a0](20261105-mintguesss-502997a0/) |
| 2026-11-05 14:30 | 黃予岑 | chore/ui-shell | <pasted_content id="e69a"> | 13 | [20261105-mintguesss-470d0799](20261105-mintguesss-470d0799/) |
| 2026-11-05 23:14 | 謝文佳 | main | <external_codex_apps_open_page>{"page_id… | 9 | [20261105-joyjoy0122-01a1ac43](20261105-joyjoy0122-01a1ac43/) |
| 2026-11-05 23:18 | user |  | <external_codex_apps_open_page>{"page_id… | 10 | [20261105-user-01a1ac49](20261105-user-01a1ac49/) |
| 2026-11-05 23:33 | 謝文佳 | main | <external_codex_apps_open_page>{"page_id… | 3 | [20261105-joyjoy0122-01a1ac57](20261105-joyjoy0122-01a1ac57/) |
| 2026-11-06 00:16 | user |  | The following is the Codex agent history… | 17 | [20261106-user-01a1ac49](20261106-user-01a1ac49/) |
| 2026-11-06 00:39 | 謝文佳 | main | <external_codex_apps_open_page>{"page_id… | 7 | [20261106-joyjoy0122-01a1ac75](20261106-joyjoy0122-01a1ac75/) |
| 2026-11-06 01:41 | user | main | The following is the Codex agent history… | 9 | [20261106-user-01a1accc](20261106-user-01a1accc/) |
| 2026-11-06 02:06 | 謝文佳 | main | <external_codex_apps_open_page>{"page_id… | 2 | [20261106-joyjoy0122-01a1ace4](20261106-joyjoy0122-01a1ace4/) |
| 2026-11-06 02:07 | user | feat/auth | The following is the Codex agent history… | 1 | [20261106-user-01a1ace2](20261106-user-01a1ace2/) |
| 2026-11-06 02:47 | 黃予岑 | chore/ui-shell | 開分支已在 chore/ui-shell。請延續 frontend/src/ap… | 5 | [20261106-mintguesss-9a09bb59](20261106-mintguesss-9a09bb59/) |
| 2026-11-06 16:46 | 黃予岑 | feat/storage-location | 做 Story 2.1\ | 20 | [20261106-mintguesss-c53e7785](20261106-mintguesss-c53e7785/) |
| 2026-11-07 02:40 | 黃予岑 | feat/storage-location | <task-notification> | 3 | [20261107-mintguesss-c200aef4](20261107-mintguesss-c200aef4/) |
| 2026-11-07～11-08 | 謝文佳 | docs/b-requirements-analysis | B 文件需求分析與使用案例製作（文件節錄） | 22 | [20261107-joyjoy0122-01a1b6ac](20261107-joyjoy0122-01a1b6ac/) |
| 2026-11-08 14:05 | 黃予岑 | feat/ops-backup-restore | 以 docs/design/storage-demo.html作為視覺基準，為食… | 37 | [20261108-mintguesss-097d9c94](20261108-mintguesss-097d9c94/) |
| 2026-11-08 14:05 | 黃予岑 | feat/storage-location | /bmad-agent-dev | 1 | [20261108-mintguesss-8cbcef45](20261108-mintguesss-8cbcef45/) |
| 2026-11-08 17:26 | 黃予岑 | feat/fefo-issue | <task-notification> | 11 | [20261108-mintguesss-35da92f7](20261108-mintguesss-35da92f7/) |
| 2026-11-08～11-09 | 謝文佳 | feat/master-data-fr03-fr04 | FR-03／04 食材分類、食材與供應商實作及驗收 | 15 | [20261108-user-01a1bb95](20261108-user-01a1bb95/) |
| 2026-11-09 13:08 | ChiaJungTien | feat/goods-receipt | B 圖表排版、內容核對與泳道圖（待確認） | 18 | [20261109-chiajungtien-b-diagrams-swimlanes-01a1ac49](20261109-chiajungtien-b-diagrams-swimlanes-01a1ac49/) |
| 2026-11-09 13:47 | 黃予岑 | main | <pasted_content id="be60"> | 8 | [20261109-mintguesss-511b588d](20261109-mintguesss-511b588d/) |
| 2026-11-09 14:12 | 黃予岑 | chore/merge-chiajungtien | 核准並繼續 | 10 | [20261109-mintguesss-98f47363](20261109-mintguesss-98f47363/) |
| 2026-11-09 21:01 | ChiaJungTien | feat/goods-receipt | 全系統泳道圖、B 文件第三至第五章與 main 同步（補充） | 4 | [20261109-chiajungtien-b-system-swimlane-report-01a1ac49](20261109-chiajungtien-b-system-swimlane-report-01a1ac49/) |
| 2026-11-09 21:01 | 謝文佳 | feat/alerts-expiry-low-stock | FR-12～14 效期與低庫存預警實作及驗收 | 9 | [20261109-user-01a1c066](20261109-user-01a1c066/) |
| 2026-11-12～11-13 | ChiaJungTien | docs/b-d-diagrams-20261113 | B／D 文件、整合類別圖、循序圖與八大模組局部圖（已確認） | 12 | [20261113-chiajungtien-b-d-diagrams-01a1ac49](20261113-chiajungtien-b-d-diagrams-01a1ac49/) |
| 2026-11-23 00:15 | 黃予岑 | docs/test-plan-e | 測試範圍要涵蓋所有 FR，以及 NFR-06 備份還原、NFR-07 負載測試。… | 13 | [20261123-mintguesss-7d7ecf31](20261123-mintguesss-7d7ecf31/) |
| 2026-11-29 20:11 | 黃予岑 | test/f-ken-cases | 依據 _bmad-output/test-artifacts/test-desi… | 3 | [20261129-mintguesss-ecdc4e25](20261129-mintguesss-ecdc4e25/) |
| 2026-11-30 10:32 | 黃予岑 | docs/test-report-backup-drill | <pasted_content id="ec0e"> | 2 | [20261130-mintguesss-295cf2d1](20261130-mintguesss-295cf2d1/) |
| 2026-11-30 10:45 | 黃予岑 | docs/test-report-backup-drill | /ship-pr | 1 | [20261130-mintguesss-7fd63878](20261130-mintguesss-7fd63878/) |
| 2026-11-30 | ChiaJungTien | feat/goods-receipt-approval | 庫存介面、進貨審核及最新 main 整合（依明確指示與驗證整理） | 摘要 | [20261130-chiajungtien-receipt-approval](20261130-chiajungtien-receipt-approval/) |
| 2026-12-02 14:24 | ChiaJungTien |  | Ken\ | 21 | [20261202-chiajungtien-01a23569](20261202-chiajungtien-01a23569/) |
| 2026-12-05 17:41 | 謝文佳 | docs/test-report-auth-master-data | 撰寫 F 文件 FR-01～FR-04 測試個案 | 7 | [20261205-user-01a24594](20261205-user-01a24594/) |
| 2026-12-06 00:34 | 謝文佳 | feat/ops-nfr07-load-test | NFR-07 測資、k6 壓測與 F 報告 | 3 | [20261206-user-nfr07](20261206-user-nfr07/) |
| 2026-12-08 | ChiaJungTien | fix/d1-waste-e2e-test-evidence | D-1 報廢修正、E2E／IT 錄影及 PR #53 CI 修正 | 摘要 | [20261208-chiajungtien-d1-waste-e2e](20261208-chiajungtien-d1-waste-e2e/) |
| 2026-12-17 | 謝文佳 | fix/nfr07-capacity-report | NFR-07 並行控制、全級距壓測與 F 報告 | 摘要 | [20261217-user-nfr07-capacity](20261217-user-nfr07-capacity/) |
| 2026-12-17 | 謝文佳 | docs/nfr07-recheck | NFR-07 高負載複測與報告更新 | 摘要 | [20261217-user-nfr07-recheck](20261217-user-nfr07-recheck/) |
