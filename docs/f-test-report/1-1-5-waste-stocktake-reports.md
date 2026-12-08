<!-- F 文件 壹、一、（五）報廢、盤點與統計｜負責人：郭明儒｜截止：12/5 -->
<!-- 寫法照 docs/f-test-report/README.md；完整範例見 1-1-2-storage-issue.md -->

### （五）報廢、盤點與統計

本節測試 `waste、stocktake、reports` 模組，對應 SRS FR-15～FR-18，共 22 個個案。

> **D-1 已解除（2026-12-08）。** 報廢確認已改為直接扣庫存；TC-FR15-01～09 可依 SRS 預期執行。修正後的 PostgreSQL 整合測試目前因本機測試資料庫無法連線而待執行，請以實際結果更新個案狀態。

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
| 前置條件 | 1. 一般員工登入；來源有效且剩餘量 2.000 的確認批次。<br>2. 批次目前只有 RECEIPT 帳本異動，沒有報廢紀錄。 |
| 測試步驟 | 1. 以同一 Idempotency-Key 建立 2.000 報廢紀錄。<br>2. 以相同鍵和內容重送，查詢批次庫存、報廢紀錄與庫存異動。 |
| 預期結果 | 1. 首次確認成功，剩餘量變為 0.000，新增一筆帶員工操作人的 WasteRecord 與 WASTE 異動。<br>2. 重送回傳原紀錄；不新增第二筆紀錄或異動，庫存仍為 0.000。 |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_waste.py::test_other_requires_non_blank_note`、`::test_api_rejects_bad_fields`

#### TC-FR15-02：報廢量須大於零且不超過剩餘量；超量時回最新量

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-02 |
| 需求編號 | FR-15 AC2 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_waste.py::test_invalid_quantity_does_not_deduct`、`::test_excess_returns_latest_quantity`

#### TC-FR15-03：報廢紀錄與異動同交易；損失＝量×單價（ROUND_HALF_UP）；無單價記未知，不記 0

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-03 |
| 需求編號 | FR-15 AC3 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_waste.py::test_unknown_zero_and_half_up`、`int/test_waste_reports.py::test_failure_after_record_flush_rolls_back_everything`、`int/test_verify_stock.py::test_waste_transaction_without_record_fails`

#### TC-FR15-04：一鍵全數報廢：原因預設過期、只送明確數量、每次開啟用新 key

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-04 |
| 需求編號 | FR-15 AC4 |
| 優先級／層級 | P1／Component |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`frontend/src/features/waste/waste.test.tsx`（待核對：確認測試裡真的有這項斷言，沒有就補上）

#### TC-FR15-05：全數報廢後剩餘量為零，歷史仍可查詢，並移出預警

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-05 |
| 需求編號 | FR-15 AC5 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_waste_reports.py::test_persistence_replay_and_read_models`、`int/test_alerts.py::test_expired_waste_refresh_and_taipei_midnight`

#### TC-FR15-06：報廢重送只生效一次；同 key 不同內容回 409

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-06 |
| 需求編號 | FR-15、§5.5 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_waste.py::test_header_required_and_replay_200`、`::test_replay_changed_content_or_actor_is_duplicate`、`int/test_waste_reports.py::test_same_key_different_batches_race_rejects_changed_content`

#### TC-FR15-07：一般員工的報廢回應不含損失金額

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-07 |
| 需求編號 | §4.1、FR-18 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_waste.py::test_api_staff_create_list_detail_never_include_cost`

#### TC-FR15-08：員工登記報廢並確認後，批次剩餘量立即扣除，並建立報廢紀錄與 WASTE 異動（不經審核）

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-08 |
| 需求編號 | FR-15 本文 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 待執行（本機 `_test` PostgreSQL 無法連線）；執行者：；日期： |

備註：對應自動化測試 `test_persistence_replay_and_read_models`（`backend/tests/integration/test_waste_reports.py`）、`test_api_staff_create_list_detail_never_include_cost` 與 `test_header_required_and_replay_200`（`backend/tests/unit/test_waste.py`）。D-1 已解除；實際 PostgreSQL 驗收尚待測試資料庫可用後執行。

#### TC-FR16-01：實際量不能小於零；無差額時不新增異動

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-01 |
| 需求編號 | FR-16 AC1 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_stocktake.py::test_no_difference_does_not_create_transaction_and_can_replay`、`int/test_stocktake.py::test_zero_actual_noop_and_zero_quantity_candidate`

#### TC-FR16-03：確認後可追查調整前後數量、原因與操作者

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-03 |
| 需求編號 | FR-16 AC3 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_stocktake.py::test_preview_confirm_multiple_batches_and_replay`

#### TC-FR16-04：一般員工不能預覽或確認盤點

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-04 |
| 需求編號 | §4.1 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_stocktake.py::test_all_routes_enforce_admin`

#### TC-FR16-05：多批次盤點中任一筆失敗，全部回滾

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-05 |
| 需求編號 | FR-16、§5.5 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_stocktake.py::test_failure_after_second_flush_rolls_back_all`

#### TC-FR16-06：來源進貨已沖銷的批次不可盤點

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-06 |
| 需求編號 | FR-16（AD-8） |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_stocktake.py::test_reversed_source_excluded_and_confirmation_rejected`

#### TC-FR17-01：依日期、食材、批次、類型、操作者篩選；顯示時間、操作者、來源、增減、前後量、原因、非 FEFO

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR17-01 |
| 需求編號 | FR-17 AC1 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_waste_reports.py::test_each_report_filter_excludes_other_records_and_counts_before_pagination`

#### TC-FR17-02：沖銷可追查原紀錄；位置變更與數量異動分開呈現

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR17-02 |
| 需求編號 | FR-17 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_issues.py::test_reversal_restores_stock_links_records_and_shows_in_history`、`int/test_batch_relocation.py::test_move_updates_location_and_records_change_without_quantity_transaction`

#### TC-FR17-03：庫存異動沒有修改或刪除的路由；只有 StockLedger 能改批次數量欄位

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR17-03 |
| 需求編號 | FR-17 AC3 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_api_conventions.py::test_production_app_has_exact_declared_routes`、`unit/test_architecture_rules.py::test_only_stock_ledger_assigns_protected_batch_fields`

#### TC-FR18-01：期初＋淨進貨－淨領用－淨報廢＋調整＝期末

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-01 |
| 需求編號 | FR-18 AC1 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_reports.py::test_nonzero_mixed_movements_and_cross_period_reversals`

#### TC-FR18-02：沖銷於確認當日反映，歸入原類型，不重複計數

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-02 |
| 需求編號 | FR-18 AC2 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_reports.py::test_opening_only_and_cross_period_reversal_balance`、`::test_all_original_categories_with_reversal`

#### TC-FR18-03：起日 00:00 含、迄日次日 00:00 不含（台北時間）

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-03 |
| 需求編號 | §5.7 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_reports.py::test_taipei_half_open_range`、`int/test_waste_reports.py::test_reports_boundaries_filters_locations_and_cross_period_reversal`

#### TC-FR18-04：報廢分布不同單位分列；只加總有單價的金額並標示未知筆數；可展開明細

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-04 |
| 需求編號 | FR-18 AC3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_reports.py::test_units_known_total_unknown_event_count_and_details`、`int/test_waste_reports.py::test_real_distribution_unknown_reversal_and_units`

#### TC-FR18-05：報廢分布與損失金額限管理者；期初期末統計全員可看

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-05 |
| 需求編號 | §4.1 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_waste.py::test_staff_cannot_read_waste_distribution`、`unit/test_reports.py::test_api_invalid_dates_422_and_staff_stock_allowed`

#### TC-FR18-06：期間內無異動但期初不為零的食材仍列出

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR18-06 |
| 需求編號 | FR-18（AD-22） |
| 優先級／層級 | P2／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_reports.py::test_opening_only_and_cross_period_reversal_balance`

