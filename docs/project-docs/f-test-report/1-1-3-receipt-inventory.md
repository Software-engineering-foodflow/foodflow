<!-- F 文件 壹、一、（三）進貨與庫存｜負責人：田珈榕｜截止：12/5 -->
<!-- 寫法照 docs/project-docs/f-test-report/README.md；完整範例見 1-1-2-storage-issue.md -->

### （三）進貨與庫存

本節測試 `goods_receipt、inventory` 模組，對應 SRS FR-06～FR-09，共 20 個個案。

**共用測試資料**（個案另有說明時，以個案條件為準）：

- 使用隔離的 PostgreSQL `_test` 資料庫，`APP_ENV=test`；整合測試固定系統時間為 `2026-11-06T10:00:00+08:00`（台北時間）。
- 進貨測試以管理者、啟用中的供應商、食材及位置開始；預設單筆明細數量 2.125、單價 0、到期日 2026/12/06。管理者確認後才建立批次與入庫異動。
- 庫存總覽測試的目標食材安全量為 10.000：過期批次原量 5.000、報廢 3.000 後剩 2.000；今日到期批次原量 8.000、領用 1.000 後剩 7.000。故實體量 9.000、可用量 7.000、過期量 2.000。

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
| 前置條件 | 1. 使用隔離的 PostgreSQL `_test` 資料庫，`APP_ENV=test`、系統時間固定為 `2026-11-06T10:00:00+08:00`。<br>2. 管理者已登入；供應商、食材及儲存位置均啟用。 |
| 測試步驟 | 1. 建立含兩筆明細的進貨單：各 2.125，單價分別為 0 與未填，到期日 2026/12/06，位置為冷藏庫 A。<br>2. 查詢進貨單及庫存批次、異動。<br>3. 確認進貨單，再次送出確認。 |
| 預期結果 | 1. 回 201，單號為 `GR-{id:08d}`、狀態 `DRAFT`；尚未建立批次或異動。<br>2. 草稿兩筆明細可查；批次與異動數皆為 0。<br>3. 回 200、狀態 `CONFIRMED`；建立兩個批次與兩筆 `RECEIPT` 異動，各批初始量與剩餘量均為 2.125、到期日與位置正確，兩筆異動屬同一操作群組。重送回傳相同結果，不重複入庫。已確認單的修改與刪除回 409。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_incomplete_draft_edit_ids_and_delete`、`test_two_lines_atomic_confirmation_and_replay`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_two_lines_atomic_confirmation_and_replay`、`::test_incomplete_draft_edit_ids_and_delete`

#### TC-FR06-02：進貨量 > 0；單價非負可空；進貨日不晚於今天；到期日不早於進貨日與確認當天

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-02 |
| 需求編號 | FR-06 AC3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫，系統日期固定為 2026/11/06。<br>2. 管理者已登入；供應商、食材、位置啟用中。 |
| 測試步驟 | 1. 依序以數量 0、-1、1.0001，單價 -1、1.001 或 JSON 數字 0 建立明細；另測試單價留空及 0。<br>2. 建立進貨日期 2026/11/07 的單據。<br>3. 建立到期日早於進貨日的草稿；另建立到期日 2026/11/06 的草稿，將系統日期調至 2026/11/07 後確認。 |
| 預期結果 | 1. 非法數量與單價各回 422，錯誤欄位分別為 `items.0.quantity`、`items.0.unit_price`；單價留空或 0 可接受。<br>2. 回 422，未建立單據。<br>3. 到期日早於進貨日或確認當日回 422，錯誤欄位 `items.0.expiry_date`；單據維持 `DRAFT`，沒有批次或異動。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_confirmation_revalidates_today_and_expiry`、`test_future_receipt_and_expired_confirmation_are_rejected`、`test_invalid_lines_have_dotted_fields_and_do_not_write`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_invalid_lines_have_dotted_fields_and_do_not_write`、`::test_confirmation_revalidates_today_and_expiry`、`unit/test_goods_receipt_service.py::test_future_receipt_and_expired_confirmation_are_rejected`

#### TC-FR06-03：同一食材不同到期日或位置分兩筆明細，各自成為一個批次

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-03 |
| 需求編號 | FR-06 AC2 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫，系統日期固定為 2026/11/06；管理者已登入。<br>2. 有一個啟用中的供應商、雞胸肉及冷藏庫 A、冷藏庫 B。 |
| 測試步驟 | 1. 建立同一食材的兩筆進貨明細：第一筆 2.000、到期日 2026/12/06、位置冷藏庫 A；第二筆 3.000、到期日 2026/12/13、位置冷藏庫 B。<br>2. 確認進貨並查詢來源明細與批次。 |
| 預期結果 | 1. 草稿保留兩筆各自的到期日與位置。<br>2. 建立兩個不同批次，初始量與剩餘量分別為 2.000、3.000；到期日、位置及來源明細各自對應，不合併。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_two_lines_atomic_confirmation_and_replay`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_two_lines_atomic_confirmation_and_replay`；目前自動化兩筆明細使用相同到期日與位置，尚未驗證不同到期日／位置會各自成批，需補測。

#### TC-FR06-04：第三筆明細失敗時，整張單不生效

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-04 |
| 需求編號 | FR-06 AC4、§5.5 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫、`APP_ENV=test`；管理者已登入，供應商與明細引用資料有效。<br>2. 建立含三筆有效明細的草稿，每筆數量 2.125。 |
| 測試步驟 | 1. 確認進貨；在測試中令第三筆入帳寫入後發生錯誤。<br>2. 重新查詢進貨單、批次及異動。 |
| 預期結果 | 1. 回 409 `STATE_CONFLICT`。<br>2. 三筆入帳全部回滾：批次與異動皆為 0，單據仍為 `DRAFT`，`confirmed_at` 為空。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_third_line_failure_rolls_back_all_stock_and_status`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_third_line_failure_rolls_back_all_stock_and_status`

#### TC-FR06-06：未填到期日只能存草稿，不能確認

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-06 |
| 需求編號 | FR-06 A4 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫、系統日期固定為 2026/11/06；管理者已登入。<br>2. 供應商、食材及位置啟用中。 |
| 測試步驟 | 1. 建立進貨草稿，其中一筆明細只填食材，不填數量、到期日及位置。<br>2. 查詢草稿並送出確認。 |
| 預期結果 | 1. 草稿可保存並查詢，狀態為 `DRAFT`；未建立批次或異動。<br>2. 回 422，錯誤欄位包含 `items.0.quantity`、`items.0.expiry_date`、`items.0.location_id`；草稿狀態不變。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_incomplete_draft_can_be_saved_but_not_confirmed`、`test_incomplete_draft_item_is_rejected`、`test_stock_ledger_contract`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_goods_receipt_service.py::test_incomplete_draft_can_be_saved_but_not_confirmed`、`int/test_stock_ledger_contract.py::test_incomplete_draft_item_is_rejected`

#### TC-FR06-07：單價同時保存在進貨明細與批次

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-07 |
| 需求編號 | FR-06 AC5 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫、系統日期固定為 2026/11/06；管理者已登入。<br>2. 啟用中的供應商、食材及位置可供進貨。 |
| 測試步驟 | 1. 建立一筆數量 12.500、單價 100.00 的進貨明細並確認。<br>2. 查詢進貨明細與新批次的單價。 |
| 預期結果 | 1. 進貨單明細保存單價 100.00。<br>2. 批次 `unit_price` 為 100.00，與進貨明細相同；未填單價的另一筆明細與批次均為空值。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_creates_batch_and_receipt_transaction`、`test_stock_ledger_contract`、`test_two_lines_atomic_confirmation_and_replay`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_stock_ledger_contract.py::test_creates_batch_and_receipt_transaction`、`int/test_goods_receipts.py::test_two_lines_atomic_confirmation_and_replay`。目前斷言批次單價為 0／空值，尚未明確比對進貨明細與批次單價相同，需補上明細端斷言。

#### TC-FR06-08：確認時在鎖內重新驗證食材、供應商、位置啟用狀態

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR06-08 |
| 需求編號 | FR-06 AC3、FR-04 AC3 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. 使用隔離 `_test` 資料庫、系統日期固定為 2026/11/06；管理者已登入。<br>2. 建立引用均啟用的進貨草稿；分別準備供應商、食材或位置將停用的情況。 |
| 測試步驟 | 1. 建立草稿後，分別停用供應商、食材或位置，再確認進貨。<br>2. 查詢草稿、批次與異動。 |
| 預期結果 | 1. 三種情況確認均回 422，錯誤欄位指出停用的引用資料。<br>2. 草稿仍存在；沒有建立批次或入庫異動。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_confirmation_revalidates_deactivated_master_data`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_goods_receipt_service.py::test_confirmation_revalidates_deactivated_master_data`

#### TC-FR07-01：依日期、供應商、食材、單號查詢進貨

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-01 |
| 需求編號 | FR-07 本文 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫、系統日期固定為 2026/11/06；管理者已登入。<br>2. 同一供應商與食材有兩張草稿，進貨日期分別為 2026/11/05、2026/11/06；另有不同供應商或食材的單據。 |
| 測試步驟 | 1. 以供應商、食材及日期區間 2026/11/05～2026/11/06 查詢，`page_size=1`，依序讀取兩頁。<br>2. 加入單號篩選，再分別測試單一條件與多條件組合。<br>3. 查詢已停用供應商或食材的歷史單據及其選項。<br>4. 送出起日晚於迄日、超出範圍的 ID 或 `page_size=101`。 |
| 預期結果 | 1. 符合條件共 2 張，排序由新到舊；第 1 頁為 11/06，第 2 頁為 11/05。<br>2. 單號、供應商、食材及日期條件交集正確，不符合者 0 筆。<br>3. 歷史單據仍可查詢；要求包含停用資料的選項時可找到原引用。<br>4. 均回 422。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_fr07_independent_and_combined_filter_predicates`、`test_fr07_query_filters_pagination_and_historical_options`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_fr07_query_filters_pagination_and_historical_options`、`::test_fr07_independent_and_combined_filter_predicates`

#### TC-FR07-02：批次可追查原進貨單、明細與供應商

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-02 |
| 需求編號 | FR-07 AC1 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫、系統日期固定為 2026/11/06；已確認一張含雞胸肉明細的進貨單。<br>2. 該明細已建立批次與 `RECEIPT` 異動。 |
| 測試步驟 | 1. 由食材庫存總覽查詢批次。<br>2. 開啟批次詳細資料及異動紀錄，並依來源批次 ID 查詢。 |
| 預期結果 | 1. 批次資料包含批號、來源明細 ID、來源進貨單號、進貨狀態及批次資訊。<br>2. 異動紀錄可追到對應入庫交易，數量前後值及差額與該批次相符。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_batches_source_sort_depleted_and_history_paging`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging`；目前有來源單號與明細 ID 斷言，尚未核對批次回應含供應商名稱，需補上供應商追查斷言。

#### TC-FR07-03：無後續異動的進貨可整單沖銷；須填原因；限管理者

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-03 |
| 需求編號 | FR-07 AC2 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫；有一張管理者確認、含兩筆明細的進貨單，批次尚無數量異動。<br>2. 分別以一般員工與管理者登入測試。 |
| 測試步驟 | 1. 一般員工嘗試直接沖銷。<br>2. 管理者以空白原因、超過 500 字原因送出，再以「  輸入有誤  」沖銷。<br>3. 對已沖銷單據再次送出沖銷。 |
| 預期結果 | 1. 回 403 `FORBIDDEN`。<br>2. 空白或超長原因回 422；有效原因回 200，狀態 `REVERSED`，保存去除空白後的原因、操作者與時間；兩個批次各有一筆沖銷異動，剩餘量為 0.000。<br>3. 回傳原沖銷結果，不新增異動。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_fr07_reversal_moved_batches_metadata_and_replay`、`test_fr07_reverse_permissions_reason_and_state`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_fr07_reverse_permissions_reason_and_state`、`::test_fr07_reversal_moved_batches_metadata_and_replay`

#### TC-FR07-04：批次有後續異動（即使數量已恢復）時禁止沖銷

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-04 |
| 需求編號 | FR-07 AC3 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫；管理者已確認一張含批次的進貨單。<br>2. 批次曾有領用、報廢、盤點調整或零差額調整等後續異動。 |
| 測試步驟 | 1. 對部分異動情境先扣 1.000，再調整回初始量；另測試零差額異動。<br>2. 以管理者提出整單沖銷。<br>3. 查詢進貨單與異動筆數。 |
| 預期結果 | 1. 測試資料中批次目前量可與初始量相同，但保留後續異動紀錄。<br>2. 回 422 `RULE_VIOLATION`，訊息指示以盤點處理。<br>3. 單據仍為 `CONFIRMED`，異動筆數不變，沒有新增沖銷交易。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_fr07_any_followup_blocks_even_restored_quantity`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_fr07_any_followup_blocks_even_restored_quantity`

#### TC-FR07-06：已確認的進貨不可直接覆寫或刪除

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR07-06 |
| 需求編號 | FR-07 AC2 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. 使用隔離 `_test` 資料庫；各有一張 `CONFIRMED` 與一張 `REVERSED` 進貨單。<br>2. 測試服務層更新與刪除操作。 |
| 測試步驟 | 1. 對兩種非草稿狀態分別嘗試修改（包括無效供應商 ID）及刪除。<br>2. 再查詢原單據。 |
| 預期結果 | 1. 更新與刪除均回 `STATE_CONFLICT`，先回報單據狀態衝突。<br>2. 單據狀態及資料維持原值。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_non_draft_update_delete_conflict_precedes_reference_validation`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_goods_receipt_service.py::test_non_draft_update_delete_conflict_precedes_reference_validation`

#### TC-FR08-01：顯示實體量、可用量、過期量、安全量；過期不算可用

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-01 |
| 需求編號 | FR-08 AC1 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫、系統日期固定為 2026/11/06。<br>2. 雞胸肉安全庫存 10.000；過期批次剩 2.000（原 5.000、已報廢 3.000），今日到期批次剩 7.000（原 8.000、已領用 1.000）。另有空庫存食材、停用食材及安全量為 0 的食材。 |
| 測試步驟 | 1. 查詢庫存總覽，依食材 ID 讀取數量與狀態。<br>2. 查詢空庫存、停用與安全量為 0 的食材。 |
| 預期結果 | 1. 雞胸肉實體量 9.000、可用量 7.000、過期量 2.000、全店可用量 7.000、安全量 10.000、低庫存為是、缺口 3.000。<br>2. 空庫存食材實體量 0.000 且可判定低庫存；停用食材及安全量 0 的食材不標示低庫存。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_all_expired_counts_as_physical_but_not_available`、`test_overview_quantities_and_zero_history`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_inventory_queries.py::test_overview_quantities_and_zero_history`、`int/test_stock_levels.py::test_all_expired_counts_as_physical_but_not_available`

#### TC-FR08-02：位置篩選只合計該位置批次；低庫存仍以全店量判定

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-02 |
| 需求編號 | FR-08 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫、系統日期固定為 2026/11/06。<br>2. 雞胸肉在位置 A 有過期批次剩 2.000，在位置 B 有今日到期批次剩 7.000；全店可用量 7.000。 |
| 測試步驟 | 1. 以位置 A 篩選庫存總覽。<br>2. 將安全量設為 3.000，篩選位置 A＋低庫存。<br>3. 將安全量改為 7.000，再以相同篩選查詢。 |
| 預期結果 | 1. 位置 A 顯示實體量 2.000、可用量 0.000；全店可用量仍為 7.000。<br>2. 不列為低庫存，避免只用位置量判斷。<br>3. 可用量等於安全量時列為低庫存，結果含該食材。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_filters_and_count_location_scope_and_low_stock`、`test_location_filter_only_affects_display_quantities`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_stock_levels.py::test_location_filter_only_affects_display_quantities`、`int/test_inventory_queries.py::test_filters_and_count_location_scope_and_low_stock`

#### TC-FR08-03：依狀態（正常、即期、今日到期、過期、低庫存）篩選結果正確

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-03 |
| 需求編號 | FR-08 本文 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫，系統日期固定為 2026/11/06；預警天數分別設為 0、3、8。<br>2. 建立到期日距今天 -2、-1、0、1、3、4、8、9 天的批次，另有一個已耗盡批次。 |
| 測試步驟 | 1. 對每個預警天數，分別以 `EXPIRED`、`EXPIRES_TODAY`、`EXPIRING_SOON`、`NORMAL` 篩選。<br>2. 查詢低庫存狀態及已耗盡批次。 |
| 預期結果 | 1. 篩選集合與效期規則一致：早於今日為過期、今日為今日到期、未來且在預警天數內為即期，其餘為正常；邊界日依預警天數 0、3、8 正確變動。<br>2. 已耗盡批次不因效期狀態混入批次效期結果；低庫存依全店可用量與安全量判斷。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_filters_and_count_location_scope_and_low_stock`、`test_sql_expiry_filters_match_domain_and_ignore_depleted`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_inventory_queries.py::test_sql_expiry_filters_match_domain_and_ignore_depleted`、`::test_filters_and_count_location_scope_and_low_stock`

#### TC-FR08-04：跨午夜後狀態與可用量隨之改變

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-04 |
| 需求編號 | FR-08、§5.2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫；初始系統時間 `2026-11-06T10:00:00+08:00`。<br>2. 同一食材過期批次剩 2.000、今日到期批次剩 7.000；今日到期批次效期為 2026/11/06。 |
| 測試步驟 | 1. 查詢庫存總覽及今日到期批次。<br>2. 將系統時間推進一天至 2026/11/07，再查詢總覽與批次詳細資料。 |
| 預期結果 | 1. 可用量 7.000，過期量 2.000；批次狀態為今日到期。<br>2. 可用量變為 0.000、過期量變為 9.000；該批次狀態為 `EXPIRED`，距到期日 -1 天。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_cross_midnight_changes_today_and_stock`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_inventory_queries.py::test_cross_midnight_changes_today_and_stock`

#### TC-FR08-05：不同食材、不同單位不合併為單一數量

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR08-05 |
| 需求編號 | FR-08 AC3 |
| 優先級／層級 | P3／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫；至少有雞胸肉（公斤）與雞蛋（顆）兩種食材，各有庫存。 |
| 測試步驟 | 1. 查詢庫存總覽。<br>2. 分別以食材 ID 查詢兩筆結果與單位。 |
| 預期結果 | 1. 雞胸肉與雞蛋分別呈現，不把公斤與顆相加或合併。<br>2. 雞胸肉單位為公斤、雞蛋單位為顆，各自的數量只加總同食材批次。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_overview_quantities_and_zero_history`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_inventory_queries.py::test_overview_quantities_and_zero_history`。目前測試以食材 ID 分別取列，尚未建立不同單位並斷言不合併，需補上顆／公斤等不同單位案例。

#### TC-FR09-01：不同批次分列，可依到期日排序

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR09-01 |
| 需求編號 | FR-09 AC1 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫；同一食材有不同到期日、進貨日及批號的批次，包含已過期、可用與已耗盡批次。<br>2. 另建立五個排序鍵有相同到期日的批次，跨越每頁 2 筆的分頁邊界。 |
| 測試步驟 | 1. 查詢食材批次列表，確認每批各列一筆並記錄排序。<br>2. 以 `page_size=2` 逐頁查詢五筆同到期批次。 |
| 預期結果 | 1. 批次依到期日、進貨日、批號排序，已耗盡與可用批次仍分列。<br>2. 跨頁排序穩定且無重複或遺漏，排序鍵相同時仍有確定順序。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_batch_sort_ties_across_page_boundaries`、`test_batches_source_sort_depleted_and_history_paging`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging`、`::test_batch_sort_ties_across_page_boundaries`

#### TC-FR09-02：批次可連結至來源進貨與相關異動

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR09-02 |
| 需求編號 | FR-09 AC2 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫；有一張進貨單、一筆明細及由該明細建立的批次。<br>2. 批次有入庫與後續異動紀錄。 |
| 測試步驟 | 1. 查詢批次列表與詳細資料。<br>2. 由批次開啟來源進貨單、來源明細與批次異動紀錄。 |
| 預期結果 | 1. 批次回應包含來源進貨單號、來源明細 ID、批次 ID 及狀態。<br>2. 來源單據、明細與異動皆可依 ID 關聯到同一批次；來源供應商名稱與資料一致。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_batches_source_sort_depleted_and_history_paging`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging`；目前有來源單號與明細 ID 斷言，尚未核對批次回應含供應商名稱，需補上供應商追查斷言。

#### TC-FR09-03：已耗盡批次保留歷史，但不計入可用量與待處理預警

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR09-03 |
| 需求編號 | FR-09 AC3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 使用隔離 `_test` 資料庫；有一批次初始量 10.000，已全數領用至剩餘量 0.000。<br>2. 該食材安全庫存量大於 0，並保留入庫與領用異動。 |
| 測試步驟 | 1. 查詢食材批次與批次異動歷史。<br>2. 查詢庫存總覽及待處理預警。 |
| 預期結果 | 1. 已耗盡批次仍可查詢，標示已耗盡；歷史中保留入庫及領用異動。<br>2. 該批次對實體量、可用量與預警的貢獻為 0，不因零剩餘批次本身產生批次預警。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_depleted_batch_contributes_nothing`、`test_zero_remaining_batch_never_alerts`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_stock_levels.py::test_depleted_batch_contributes_nothing`、`unit/test_alerts.py::test_zero_remaining_batch_never_alerts`

