<!-- F 文件 壹、一、（三）進貨與庫存｜負責人：田珈榕｜截止：12/5 -->
<!-- 寫法照 docs/f-test-report/README.md；完整範例見 1-1-2-storage-issue.md -->

### （三）進貨與庫存

本節測試 `goods_receipt、inventory` 模組，對應 SRS FR-06～FR-09，共 20 個個案。

**個案一覽**

| 個案編號 | 需求編號 | 優先級 | 層級 | 測試內容 |
| --- | --- | --- | --- | --- |
| TC-FR06-01 | FR-06 AC1 | P0 | Int | 草稿不增加庫存；確認後每筆明細建立一個批次，數量一致 |
| TC-FR06-02 | FR-06 AC3 | P1 | Unit＋Int | 進貨量 > 0；單價非負可空；進貨日不晚於今天；到期日不早於進貨日與確認當天 |
| TC-FR06-03 | FR-06 AC2 | P2 | Int | 同一食材不同到期日或位置分兩筆明細，各自成為一個批次 |
| TC-FR06-04 | FR-06 AC4、§5.5 | P0 | Int | 第三筆明細失敗時，整張單不生效 |
| TC-FR06-06 | FR-06 A4 | P1 | Unit＋Int | 未填到期日只能存草稿，不能確認 |
| TC-FR06-07 | FR-06 AC5 | P1 | Int | 單價同時保存在進貨明細與批次 |
| TC-FR06-08 | FR-06 AC3、FR-04 AC3 | P1 | Unit | 確認時在鎖內重新驗證食材、供應商、位置啟用狀態 |
| TC-FR07-01 | FR-07 本文 | P2 | Int | 依日期、供應商、食材、單號查詢進貨 |
| TC-FR07-02 | FR-07 AC1 | P1 | Int | 批次可追查原進貨單、明細與供應商 |
| TC-FR07-03 | FR-07 AC2 | P0 | Int | 無後續異動的進貨可整單沖銷；須填原因；限管理者 |
| TC-FR07-04 | FR-07 AC3 | P0 | Int | 批次有後續異動（即使數量已恢復）時禁止沖銷 |
| TC-FR07-06 | FR-07 AC2 | P1 | Unit | 已確認的進貨不可直接覆寫或刪除 |
| TC-FR08-01 | FR-08 AC1 | P0 | Int | 顯示實體量、可用量、過期量、安全量；過期不算可用 |
| TC-FR08-02 | FR-08 AC2 | P1 | Int | 位置篩選只合計該位置批次；低庫存仍以全店量判定 |
| TC-FR08-03 | FR-08 本文 | P1 | Int | 依狀態（正常、即期、今日到期、過期、低庫存）篩選結果正確 |
| TC-FR08-04 | FR-08、§5.2 | P1 | Int | 跨午夜後狀態與可用量隨之改變 |
| TC-FR08-05 | FR-08 AC3 | P3 | Int | 不同食材、不同單位不合併為單一數量 |
| TC-FR09-01 | FR-09 AC1 | P2 | Int | 不同批次分列，可依到期日排序 |
| TC-FR09-02 | FR-09 AC2 | P2 | Int | 批次可連結至來源進貨與相關異動 |
| TC-FR09-03 | FR-09 AC3 | P1 | Unit＋Int | 已耗盡批次保留歷史，但不計入可用量與待處理預警 |

#### TC-FR06-01：草稿不增加庫存；確認後每筆明細建立一個批次，數量一致

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-01 |
| 需求編號 | FR-06 AC1 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_two_lines_atomic_confirmation_and_replay`、`::test_incomplete_draft_edit_ids_and_delete`

#### TC-FR06-02：進貨量 > 0；單價非負可空；進貨日不晚於今天；到期日不早於進貨日與確認當天

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-02 |
| 需求編號 | FR-06 AC3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_invalid_lines_have_dotted_fields_and_do_not_write`、`::test_confirmation_revalidates_today_and_expiry`、`unit/test_goods_receipt_service.py::test_future_receipt_and_expired_confirmation_are_rejected`

#### TC-FR06-03：同一食材不同到期日或位置分兩筆明細，各自成為一個批次

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-03 |
| 需求編號 | FR-06 AC2 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_two_lines_atomic_confirmation_and_replay`；明細只有單一到期日與位置欄位，結構上保證

#### TC-FR06-04：第三筆明細失敗時，整張單不生效

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-04 |
| 需求編號 | FR-06 AC4、§5.5 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_third_line_failure_rolls_back_all_stock_and_status`

#### TC-FR06-06：未填到期日只能存草稿，不能確認

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-06 |
| 需求編號 | FR-06 A4 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_goods_receipt_service.py::test_incomplete_draft_can_be_saved_but_not_confirmed`、`int/test_stock_ledger_contract.py::test_incomplete_draft_item_is_rejected`

#### TC-FR06-07：單價同時保存在進貨明細與批次

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-07 |
| 需求編號 | FR-06 AC5 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_stock_ledger_contract.py::test_creates_batch_and_receipt_transaction`；沒有 `unit_price` 斷言就補上（待核對：確認測試裡真的有這項斷言，沒有就補上）

#### TC-FR06-08：確認時在鎖內重新驗證食材、供應商、位置啟用狀態

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-08 |
| 需求編號 | FR-06 AC3、FR-04 AC3 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_goods_receipt_service.py::test_confirmation_revalidates_deactivated_master_data`

#### TC-FR07-01：依日期、供應商、食材、單號查詢進貨

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-01 |
| 需求編號 | FR-07 本文 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_fr07_query_filters_pagination_and_historical_options`、`::test_fr07_independent_and_combined_filter_predicates`

#### TC-FR07-02：批次可追查原進貨單、明細與供應商

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-02 |
| 需求編號 | FR-07 AC1 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging`

#### TC-FR07-03：無後續異動的進貨可整單沖銷；須填原因；限管理者

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-03 |
| 需求編號 | FR-07 AC2 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_fr07_reverse_permissions_reason_and_state`、`::test_fr07_reversal_moved_batches_metadata_and_replay`

#### TC-FR07-04：批次有後續異動（即使數量已恢復）時禁止沖銷

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-04 |
| 需求編號 | FR-07 AC3 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_fr07_any_followup_blocks_even_restored_quantity`

#### TC-FR07-06：已確認的進貨不可直接覆寫或刪除

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-06 |
| 需求編號 | FR-07 AC2 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_goods_receipt_service.py::test_non_draft_update_delete_conflict_precedes_reference_validation`

#### TC-FR08-01：顯示實體量、可用量、過期量、安全量；過期不算可用

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-01 |
| 需求編號 | FR-08 AC1 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_inventory_queries.py::test_overview_quantities_and_zero_history`、`int/test_stock_levels.py::test_all_expired_counts_as_physical_but_not_available`

#### TC-FR08-02：位置篩選只合計該位置批次；低庫存仍以全店量判定

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-02 |
| 需求編號 | FR-08 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_stock_levels.py::test_location_filter_only_affects_display_quantities`、`int/test_inventory_queries.py::test_filters_and_count_location_scope_and_low_stock`

#### TC-FR08-03：依狀態（正常、即期、今日到期、過期、低庫存）篩選結果正確

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-03 |
| 需求編號 | FR-08 本文 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_inventory_queries.py::test_sql_expiry_filters_match_domain_and_ignore_depleted`

#### TC-FR08-04：跨午夜後狀態與可用量隨之改變

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-04 |
| 需求編號 | FR-08、§5.2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_inventory_queries.py::test_cross_midnight_changes_today_and_stock`

#### TC-FR08-05：不同食材、不同單位不合併為單一數量

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-05 |
| 需求編號 | FR-08 AC3 |
| 優先級／層級 | P3／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_inventory_queries.py::test_overview_quantities_and_zero_history`；總覽每列一種食材並帶 `unit`（待核對：確認測試裡真的有這項斷言，沒有就補上）

#### TC-FR09-01：不同批次分列，可依到期日排序

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR09-01 |
| 需求編號 | FR-09 AC1 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging`、`::test_batch_sort_ties_across_page_boundaries`

#### TC-FR09-02：批次可連結至來源進貨與相關異動

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR09-02 |
| 需求編號 | FR-09 AC2 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging`

#### TC-FR09-03：已耗盡批次保留歷史，但不計入可用量與待處理預警

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR09-03 |
| 需求編號 | FR-09 AC3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_stock_levels.py::test_depleted_batch_contributes_nothing`、`unit/test_alerts.py::test_zero_remaining_batch_never_alerts`

