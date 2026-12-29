<!-- F 文件 壹、一、（五）報廢、盤點與統計｜負責人：郭明儒｜截止：12/5 -->
<!-- 寫法照 docs/project-docs/f-test-report/README.md；完整範例見 1-1-2-storage-issue.md -->

### （五）報廢、盤點與統計

本節測試 `waste、stocktake、reports` 模組，對應 SRS FR-15～FR-18，共 22 個個案。各案原執行日期保留。12 月 7 日已複驗本章對應自動化測試，結果與基準見貳章郭明儒補充。

> **D-1 已解除（2026-12-08）。** 報廢確認已改為直接扣庫存；TC-FR15-01～09 可依 SRS 預期執行。2026-12-08 全套重跑（後端 828 項、前端 318 項全部通過），TC-FR15-01～08 已依實際結果更新。

**個案一覽**

| 個案編號 | 需求編號 | 優先級 | 層級 | 測試內容 |
| --- | --- | --- | --- | --- |
| TC-FR15-01 | FR-15 AC1 | P1 | Unit | 原因為過期、變質、損壞、其他；選其他須填說明 |
| TC-FR15-02 | FR-15 AC2 | P0 | Unit | 報廢量須大於零且不超過剩餘量；超量時回最新量 |
| TC-FR15-03 | FR-15 AC3 | P0 | Unit＋Int | 報廢紀錄與異動同交易；損失＝量×單價（ROUND_HALF_UP）；無單價記未知，不記 0 |
| TC-FR15-04 | FR-15 AC4 | P1 | Component | 一鍵全數報廢：原因預設過期、只送明確數量、每次開啟用新 key |
| TC-FR15-05 | FR-15 AC5 | P1 | Int | 全數報廢後剩餘量為零，歷史仍可查詢，並移出預警 |
| TC-FR15-06 | FR-15、§5.5 | P0 | Unit＋Int | 報廢重送只生效一次；同 key 不同內容回 409 |
| TC-FR15-07 | §4.1、FR-18 | P1 | Unit | 一般員工的報廢回應不含損失金額 |
| TC-FR15-08 | FR-15 本文 | P0 | Int | 員工登記報廢並確認後，批次剩餘量立即扣除，並建立報廢紀錄與 WASTE 異動（不經審核） |
| TC-FR16-01 | FR-16 AC1 | P1 | Unit＋Int | 實際量不能小於零；無差額時不新增異動 |
| TC-FR16-03 | FR-16 AC3 | P1 | Int | 確認後可追查調整前後數量、原因與操作者 |
| TC-FR16-04 | §4.1 | P0 | Unit | 一般員工不能預覽或確認盤點 |
| TC-FR16-05 | FR-16、§5.5 | P0 | Int | 多批次盤點中任一筆失敗，全部回滾 |
| TC-FR16-06 | FR-16（AD-8） | P2 | Int | 來源進貨已沖銷的批次不可盤點 |
| TC-FR17-01 | FR-17 AC1 | P2 | Int | 依日期、食材、批次、類型、操作者篩選；顯示時間、操作者、來源、增減、前後量、原因、非 FEFO |
| TC-FR17-02 | FR-17 AC2 | P1 | Int | 沖銷可追查原紀錄；位置變更與數量異動分開呈現 |
| TC-FR17-03 | FR-17 AC3 | P1 | Unit | 庫存異動沒有修改或刪除的路由；只有 StockLedger 能改批次數量欄位 |
| TC-FR18-01 | FR-18 AC1 | P1 | Unit | 期初＋淨進貨－淨領用－淨報廢＋調整＝期末 |
| TC-FR18-02 | FR-18 AC2 | P1 | Unit | 沖銷於確認當日反映，歸入原類型，不重複計數 |
| TC-FR18-03 | §5.7 | P1 | Unit＋Int | 起日 00:00 含、迄日次日 00:00 不含（台北時間） |
| TC-FR18-04 | FR-18 AC3 | P1 | Unit＋Int | 報廢分布不同單位分列；只加總有單價的金額並標示未知筆數；可展開明細 |
| TC-FR18-05 | §4.1 | P1 | Unit | 報廢分布與損失金額限管理者；期初期末統計全員可看 |
| TC-FR18-06 | FR-18（AD-22） | P2 | Unit | 期間內無異動但期初不為零的食材仍列出 |

#### TC-FR15-01：原因為過期、變質、損壞、其他；選其他須填說明

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-01 |
| 需求編號 | FR-15 AC1 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 準備剩餘 2.000 的批次及四種報廢原因。 |
| 測試步驟 | 分別提交 1.000；選其他時分別送空白與「包裝污染」。 |
| 預期結果 | 四種原因均可使用；其他的空白說明被拒，有文字時可確認。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_api_rejects_bad_fields`、`test_other_requires_non_blank_note`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_waste.py::test_other_requires_non_blank_note`、`::test_api_rejects_bad_fields`

#### TC-FR15-02：報廢量須大於零且不超過剩餘量；超量時回最新量

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-02 |
| 需求編號 | FR-15 AC2 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 已登入，批次剩餘 2.000。 |
| 測試步驟 | 依序提交 0.000、-1.000、3.000。 |
| 預期結果 | 三筆均拒絕且庫存仍為 2.000；超量回傳最新量 2.000。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_excess_returns_latest_quantity`、`test_invalid_quantity_does_not_deduct`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_waste.py::test_invalid_quantity_does_not_deduct`、`::test_excess_returns_latest_quantity`

#### TC-FR15-03：報廢紀錄與異動同交易；損失＝量×單價（ROUND_HALF_UP）；無單價記未知，不記 0

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-03 |
| 需求編號 | FR-15 AC3 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 準備有單價 1.005、無單價及零單價的批次。 |
| 測試步驟 | 各報廢 1.000；另在寫入報廢紀錄後注入異常。 |
| 預期結果 | 損失分別為 1.01、未知、0.00；注入異常時紀錄、異動及庫存一併回滾。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_failure_after_record_flush_rolls_back_everything`、`test_unknown_zero_and_half_up`、`test_waste_transaction_without_record_fails`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_waste.py::test_unknown_zero_and_half_up`、`int/test_waste_reports.py::test_failure_after_record_flush_rolls_back_everything`、`int/test_verify_stock.py::test_waste_transaction_without_record_fails`

#### TC-FR15-04：一鍵全數報廢：原因預設過期、只送明確數量、每次開啟用新 key

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-04 |
| 需求編號 | FR-15 AC4 |
| 優先級／層級 | P1／Component |
| 前置條件 | 過期批次剩餘 2.000。 |
| 測試步驟 | 從預警開啟全數報廢、送出，關閉後重新開啟。 |
| 預期結果 | 預設過期，請求包含明確數量 2.000；重新開啟產生不同 key。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`waste.test.tsx`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`frontend/src/features/waste/waste.test.tsx`。全數報廢相關斷言應在 D-1 合併後核對。

#### TC-FR15-05：全數報廢後剩餘量為零，歷史仍可查詢，並移出預警

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-05 |
| 需求編號 | FR-15 AC5 |
| 優先級／層級 | P1／Int |
| 前置條件 | 預警中有剩餘 2.000 的過期批次。 |
| 測試步驟 | 確認全數報廢，再查歷史及預警。 |
| 預期結果 | 剩餘 0.000，歷史保留該批次及報廢異動，預警移除此批次。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_expired_waste_refresh_and_taipei_midnight`、`test_persistence_replay_and_read_models`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_waste_reports.py::test_persistence_replay_and_read_models`、`int/test_alerts.py::test_expired_waste_refresh_and_taipei_midnight`

#### TC-FR15-06：報廢重送只生效一次；同 key 不同內容回 409

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-06 |
| 需求編號 | FR-15、§5.5 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 兩個可報廢批次，第一個剩餘 2.000。 |
| 測試步驟 | 以同 key 重送相同內容，再用同 key 改批次或數量。 |
| 預期結果 | 相同內容回傳同一筆交易且只扣一次；內容不同回 HTTP 409 `DUPLICATE`。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_header_required_and_replay_200`、`test_replay_changed_content_or_actor_is_duplicate`、`test_same_key_different_batches_race_rejects_changed_content`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_waste.py::test_header_required_and_replay_200`、`::test_replay_changed_content_or_actor_is_duplicate`、`int/test_waste_reports.py::test_same_key_different_batches_race_rejects_changed_content`

#### TC-FR15-07：一般員工的報廢回應不含損失金額

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-07 |
| 需求編號 | §4.1、FR-18 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 以一般員工登入，批次有已知單價。 |
| 測試步驟 | 確認報廢，再讀取清單與明細。 |
| 預期結果 | 三種回應均無損失金額欄位。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_api_staff_create_list_detail_never_include_cost`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_waste.py::test_api_staff_create_list_detail_never_include_cost`

#### TC-FR15-08：員工登記報廢並確認後，批次剩餘量立即扣除，並建立報廢紀錄與 WASTE 異動（不經審核）

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-08 |
| 需求編號 | FR-15 本文 |
| 優先級／層級 | P0／Int |
| 前置條件 | 員工已登入，批次剩餘 2.000。 |
| 測試步驟 | 提交 1.000 的報廢並確認，立即查批次和異動。 |
| 預期結果 | 剩餘 1.000，新增一筆報廢紀錄及一筆 `WASTE` 異動，無待審核步驟。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_api_staff_create_list_detail_never_include_cost`、`test_header_required_and_replay_200`、`test_persistence_replay_and_read_models`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試 `test_persistence_replay_and_read_models`（`backend/tests/integration/test_waste_reports.py`）、`test_api_staff_create_list_detail_never_include_cost` 與 `test_header_required_and_replay_200`（`backend/tests/unit/test_waste.py`）。D-1 已解除，2026-12-08 PostgreSQL 重跑通過。

#### TC-FR16-01：實際量不能小於零；無差額時不新增異動

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-01 |
| 需求編號 | FR-16 AC1 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 管理者及一個剩餘 10.000 的批次。 |
| 測試步驟 | 預覽 -1.000；將批次盤至 0.000 後再以 0.000 預覽、確認及重送。 |
| 預期結果 | 負數被拒；盤至零只新增一筆異動；差額 0.000 的確認及重送均不新增異動。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_stocktake.py::test_invalid_decimal_rejected_without_writes`、`::test_no_difference_does_not_create_transaction_and_can_replay`、`int/test_stocktake.py::test_zero_actual_noop_and_zero_quantity_candidate`

#### TC-FR16-03：確認後可追查調整前後數量、原因與操作者

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-03 |
| 需求編號 | FR-16 AC3 |
| 優先級／層級 | P1／Int |
| 前置條件 | 兩批庫存為 10.000、2.000；固定系統時間。 |
| 測試步驟 | 用原因「實際清點」預覽 7.000、3.000，確認後以另一連線查異動。 |
| 預期結果 | 預覽差額 -3.000、+1.000；批次變為 7.000、3.000。兩筆異動共用操作群組及時間，附原操作者與原因。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`int/test_stocktake.py::test_preview_confirm_multiple_batches_and_replay`

#### TC-FR16-04：一般員工不能預覽或確認盤點

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-04 |
| 需求編號 | §4.1 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 準備一般員工登入上下文。 |
| 測試步驟 | 以員工請求盤點候選批次、預覽及確認。 |
| 預期結果 | 三條路由均回 HTTP 403。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_stocktake.py::test_all_routes_enforce_admin`

#### TC-FR16-05：多批次盤點中任一筆失敗，全部回滾

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-05 |
| 需求編號 | FR-16、§5.5 |
| 優先級／層級 | P0／Int |
| 前置條件 | 兩批各 10.000，預覽各 7.000。 |
| 測試步驟 | 在第二筆異動 flush 後注入例外，再以獨立連線查看。 |
| 預期結果 | 兩批均為 10.000，調整異動 0 筆；`verify-stock` 回傳 0。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`int/test_stocktake.py::test_failure_after_second_flush_rolls_back_all`

#### TC-FR16-06：來源進貨已沖銷的批次不可盤點

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-06 |
| 需求編號 | FR-16（AD-8） |
| 優先級／層級 | P2／Int |
| 前置條件 | 兩批各 10.000，已完成盤點預覽。 |
| 測試步驟 | 沖銷第二批的來源進貨，查候選清單並提交原預覽。 |
| 預期結果 | 第二批被排除；確認回 `RULE_VIOLATION`，第一批保留 10.000、第二批 0.000，無盤點異動。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`int/test_stocktake.py::test_reversed_source_excluded_and_confirmation_rejected`

#### TC-FR17-01：依日期、食材、批次、類型、操作者篩選；顯示時間、操作者、來源、增減、前後量、原因、非 FEFO

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR17-01 |
| 需求編號 | FR-17 AC1 |
| 優先級／層級 | P2／Int |
| 前置條件 | 建立可用日期、食材、批次、類型及操作者區分的兩筆資料。 |
| 測試步驟 | 逐一套用五種篩選；取消篩選，限制每頁一筆並檢查明細。 |
| 預期結果 | 各篩選只回目標批次；取消篩選時每頁 1 筆、總數 2。明細含時間、來源、操作者、增減量、前後量、原因及非 FEFO 標記。 |
| 實際結果 | 12/07 API 與前端元件補測均通過。五種篩選、分頁總數 2、完整明細欄位與非 FEFO 標記均與預期相符。 |
| 通過與否 | 通過；執行方式：PostgreSQL API 與前端元件測試；日期：2026-12-07 |

備註：篩選整合測試保留在 test_waste_reports.py。完整補測已納入 [PostgreSQL API 測試](../../../backend/tests/integration/test_fr17_acceptance.py)與[報表元件測試](../../../frontend/src/features/reports/transaction-table.test.tsx)。執行方式見[郭明儒測試結果](westgwa-test-results.md)。

#### TC-FR17-02：沖銷可追查原紀錄；位置變更與數量異動分開呈現

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR17-02 |
| 需求編號 | FR-17 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 準備已領用批次和另一個可換位置批次。 |
| 測試步驟 | 沖銷領用並查看異動；再把另一批次移至不同位置。 |
| 預期結果 | 沖銷紀錄連回原領用、回補原數量；位置變更只寫位置歷程，數量及數量異動不變。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`int/test_issues.py::test_reversal_restores_stock_links_records_and_shows_in_history`、`int/test_batch_relocation.py::test_move_updates_location_and_records_change_without_quantity_transaction`

#### TC-FR17-03：庫存異動沒有修改或刪除的路由；只有 StockLedger 能改批次數量欄位

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR17-03 |
| 需求編號 | FR-17 AC3 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 載入正式路由與後端程式碼。 |
| 測試步驟 | 核對允許路由；掃描受保護批次欄位的賦值位置。 |
| 預期結果 | 無異動更新或刪除路由；只允許 StockLedger 寫受保護欄位。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_api_conventions.py::test_production_app_has_exact_declared_routes`、`unit/test_architecture_rules.py::test_only_stock_ledger_assigns_protected_batch_fields`

#### TC-FR18-01：期初＋淨進貨－淨領用－淨報廢＋調整＝期末

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-01 |
| 需求編號 | FR-18 AC1 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 同一食材期初 14.000，期間含各類異動及跨期沖銷。 |
| 測試步驟 | 查詢 2026/11/06 的期間庫存。 |
| 預期結果 | 淨進貨 10.000、淨領用 2.000、淨報廢 2.000、淨調整 2.000，期末 22.000。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_reports.py::test_nonzero_mixed_movements_and_cross_period_reversals`

#### TC-FR18-02：沖銷於確認當日反映，歸入原類型，不重複計數

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-02 |
| 需求編號 | FR-18 AC2 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 前期進貨 10.000，於 11/06 沖銷；另備四類同日正反交易。 |
| 測試步驟 | 查詢 11/06 的期間庫存並核對各類淨額。 |
| 預期結果 | 跨期沖銷列為當日淨進貨 -10.000，期末 0.000；四類同日正反交易各抵銷為 0.000。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_reports.py::test_opening_only_and_cross_period_reversal_balance`、`::test_all_original_categories_with_reversal`

#### TC-FR18-03：起日 00:00 含、迄日次日 00:00 不含（台北時間）

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-03 |
| 需求編號 | §5.7 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 以台北日期查詢；準備 11/06 00:00 入庫及次日 00:00 沖銷。 |
| 測試步驟 | 分別查 11/06 與 11/07 單日報表。 |
| 預期結果 | 11/06 包含起日入庫 10.000；11/07 才納入沖銷 -10.000，期末為 0.000。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_reports.py::test_taipei_half_open_range`、`int/test_waste_reports.py::test_reports_boundaries_filters_locations_and_cross_period_reversal`

#### TC-FR18-04：報廢分布不同單位分列；只加總有單價的金額並標示未知筆數；可展開明細

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-04 |
| 需求編號 | FR-18 AC3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 備妥公斤、包、已知 240.00、已知零單價及未知單價含沖銷的資料。 |
| 測試步驟 | 查報廢分布並展開公斤組明細。 |
| 預期結果 | 兩組依單位分列；公斤淨量 2.000，已知損失 240.00、未知事件 2、明細 3 筆；包組損失 0.00。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_reports.py::test_units_known_total_unknown_event_count_and_details`、`int/test_waste_reports.py::test_real_distribution_unknown_reversal_and_units`

#### TC-FR18-05：報廢分布與損失金額限管理者；期初期末統計全員可看

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-05 |
| 需求編號 | §4.1 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 以一般員工登入。 |
| 測試步驟 | 分別查當日期間庫存及報廢分布。 |
| 預期結果 | 期間庫存可讀；報廢分布回 HTTP 403，未提供損失金額。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_waste.py::test_staff_cannot_read_waste_distribution`、`unit/test_reports.py::test_api_invalid_dates_422_and_staff_stock_allowed`

#### TC-FR18-06：期間內無異動但期初不為零的食材仍列出

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-06 |
| 需求編號 | FR-18（AD-22） |
| 優先級／層級 | P2／Unit |
| 前置條件 | 一項食材期初 7.000，查詢期間沒有異動。 |
| 測試步驟 | 查詢 11/06 期間庫存。 |
| 預期結果 | 該食材仍列出，期初、期末均為 7.000。 |
| 實際結果 | 對應自動化斷言通過。 |
| 通過與否 | 通過；執行方式：自動化測試；日期：2026-11-29 |

備註：對應自動化測試：`unit/test_reports.py::test_opening_only_and_cross_period_reversal_balance`
