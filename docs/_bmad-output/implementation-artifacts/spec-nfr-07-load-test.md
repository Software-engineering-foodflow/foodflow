---
title: 'NFR-07 負載測試與 F 報告'
type: 'feature'
created: '2026-12-06'
status: 'done'
route: 'dispatch'
baseline_commit: '2bbc2f78b181e075cdf395a51493d67e7b71c1ca'
review_loop_iteration: 0
context: ['{project-root}/docs/f-test-report/4-stress.md']
---

<frozen-after-approval reason="由使用者核准的範圍">

## Intent

依 E 計畫建立可重現的 FoodFlow 壓測，執行 NFR-07 並以 k6 實測結果完成 F「肆、壓力測試」。

## Boundaries & Constraints

使用獨立 Docker Compose 專案與 PostgreSQL 17。造資料從空資料庫開始，所有異動經 StockLedger。僅對本機演練服務加壓。依 D-1，待審報廢流程仍存在時，混合情境的報廢標為阻擋，另記可執行的領用結果。保留現行報廢流程、開發資料庫與 Windows 安全設定。

## I/O & Edge-Case Matrix

| 情境 | 輸入 | 預期 | 錯誤處理 |
| --- | --- | --- | --- |
| 造資料 | 空演練庫 | 500 食材、5,000 批次、20,000 異動，涵蓋四種效期及低庫存 | 正式環境或已有業務資料時拒絕，失敗回滾 |
| 驗收 | 10 VU，每情境 3 分鐘 | 查詢 P95 ≤ 3 秒，失敗率 < 1% | 按實測值判定並保留摘要 |
| 探索 | 50／100／200 VU，各級使用相同操作模型與間隔 | 回報第一個未達門檻的級距；全達標則寫最高已測級距 | 只記錄觀察值 |

</frozen-after-approval>

## Code Map

- `backend/app/cli.py` 提供 CLI、交易邊界與 `verify-stock`。重用 `SqlAlchemyStockLedger` 的入庫、扣減與盤點方法。
- `backend/app/modules/{auth,inventory,alerts,issue,waste}/router.py` 提供登入、查詢與寫入契約。領用需要每筆新 `Idempotency-Key`。
- `docker-compose.yml` 已以 Compose 專案隔離 volume，依 E 計畫另設專案名與連接埠。
- `docs/project-docs/f-test-report/4-stress.md` 列 TC-NFR07-01～07。D-1 以 `_bmad-output/test-artifacts/test-design-qa.md` 為準。

## Tasks & Acceptance

**Execution**

- [x] 在 `backend/app/cli.py` 註冊 `seed-load-test`，在 `backend/app/load_test_seed.py` 以單一交易建立測資與庫存歷史。
- [x] 在 `backend/tests/integration/test_seed_load_test.py` 驗證筆數、效期、資料一致與拒絕情境。
- [x] 在 `scripts/load-test/` 提供 k6 腳本及重跑步驟。庫存總覽輪替無篩選、位置、狀態、名稱；另測批次與歷程、及含狀態與位置篩選的預警。混合配置為 8 查詢與 2 寫入，查詢 P95 ≤ 3 秒、整體失敗率 < 1%、寫入 5xx 為 0 且測後 `verify-stock` exit 0。另做管理者改帳號對領用延遲的觀察。
- [x] 更新 `docs/project-docs/f-test-report/4-stress.md`，附 CPU、記憶體、OS、Docker 與 k6 版本、資料量及操作間隔。列情境與 API 方法、路徑、篩選、角色的對照；逐情境呈現總請求數、失敗數與失敗率、RPS、平均時間、查詢 P95、判定與關鍵 API 結果，保存 k6 JSON。結尾總結 10 VU 判定、首次越界級距及可觀察的 API 變化。

**Acceptance Criteria**

- Given 已遷移的獨立環境，when 造資料與測試完成，then 報告能由實際資料筆數、k6 摘要與 `verify-stock` 結果核對。
- Given 報廢仍待審，when 執行可用的 10 VU 混合測試，then 報告標記完整情境阻擋，領用測值可單獨查閱。
- Given 10 VU 驗收與階梯測試完成，when 判讀結果，then 依各自的測試目的呈現，並標記任何未執行項目。

## Implementation Notes

- 在 `foodflow-load` 完成造資料、smoke、正式量測及測後庫存核對。
- `docs/project-docs/f-test-report/evidence/nfr07-20261206/` 保存 11 份 k6 摘要、執行碼、庫存與 Python 驗證。
- 10 VU 查詢與領用達標；完整報廢情境仍按 D-1 標為阻擋。50 VU 在參考門檻內，100 VU 首次越界。
- 審查後重跑 Ruff 與相關整合測試，114 項通過。修正後的 k6 smoke 通過，並確認混合腳本沒有成功領用時會回傳門檻未通過。完整三分鐘正式測值沿用本輪原始摘要。

## Spec Change Log

## Review Triage Log

| 來源 | 發現 | 判定與依據 |
| --- | --- | --- |
| Blind | 只由庫存第一頁挑樣本 | low，已測查詢資料庫仍有 500 項食材。揭露實際樣本範圍，保留本輪測值。 |
| Blind | 取樣輪替的索引互相耦合 | low，實際跑到指定的篩選種類，但混合測試各位置變體為固定位置。揭露模型限制。 |
| Blind | 混合驗收沒有成功寫入樣本門檻 | medium，零個成功樣本時，`5xx=0` 無法代表領用被量到。補成功樣本門檻。 |
| Blind | PowerShell 未向呼叫者回傳驗收失敗 | medium，exit 99 寫入 TSV 後仍可正常結束。保留蒐證，結尾回傳失敗。 |
| Blind | 階梯後無自動庫存中間核對 | medium，原始執行在觀察 setup 中止，未到最後庫存核對。先保存中間結果並保留人工恢復步驟。 |
| Blind | 200 VU 與 100 VU 共用程序 | low，這是連續階梯測試。報告明示測值含連續執行的影響。 |
| Blind | 逾時類型未獨立保存 | low，JSON 支持失敗數與延遲，逾時類型取自執行時觀察。說明佐證範圍。 |
| Blind | 22 筆入帳差異無法逐筆歸類 | low，兩個總數具可核對的獨立來源。逐筆追查超出本輪效能觀察。 |
| Blind | 帳號並行量測無逐請求鎖等待資訊 | low，TC-NFR07-06 要求記錄並行延遲觀察，目前只陳述本輪觀察值。 |
| Blind | NOWAIT 缺少衝突診斷與測試 | medium，另一交易占有衝突鎖會直接丟例外。補明確拒絕和 PostgreSQL 實測。 |
| Edge | 選取 20 項可能集中領用競爭 | low，候選來自第一頁，這會限制階梯結果的外推。補報告說明。 |
| Edge | 混合位置輪替為固定配對 | low，讀取索引可推得固定位置。保留已量測資料並揭露樣本位置限制。 |
| Edge | gracefulStop 短於請求逾時 | low，高負載尾端可能中斷請求。報告以已記錄請求為範圍。 |
| Edge | 庫存失敗證據遺漏 stderr | medium，CLI 差異輸出在 stderr。合併保存兩個輸出流與退出碼。 |
| Edge | 高負載後觀察首次啟動中止 | medium，原始 TSV 有 setup 失敗。先存階梯後庫存證據並說明人工恢復。 |
| Edge | exit 99 未留在整輪退出碼 | medium，批次蒐證完成後要向呼叫者提示曾有驗收失敗。 |
| Edge | 高預警天數可超過日期上限 | medium，設定允許更大的整數，日期相加可能溢位。造資料前拒絕並提示。 |
| Verification | 無並行業務寫入鎖測試 | medium，原測試只涵蓋已提交資料。測試另一連線持鎖時安全退出。 |
| Verification | 歷程衡量缺少回應契約檢查 | medium，路由名稱與 URL 可以分別誤改。短測檢核兩個回應的欄位。 |
| Verification | 重播與新交易未以 smoke 增量區分 | low，寫入逐次產生 UUID，且本輪已對照成功回應與資料庫入帳總數。維持明確的證據限制。 |

## Verification

- 執行目標 pytest、Ruff、`verify-stock`，再從 smoke test 開始執行 k6 正式情境，核對摘要與報告數字。
