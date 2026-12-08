<!-- F 文件 壹、一、（二）｜負責人：黃予岑｜這份是其他模組的填寫範例 -->

### （二）儲存位置與領用

本節測試 `storage_location` 與 `issue` 兩個模組，對應 SRS FR-05（儲存位置管理）、FR-10（FEFO 領用建議）、FR-11（登記領用與扣庫存），共 15 個個案。併發相關的 TC-FR05-06、TC-FR11-03、TC-FR11-04 放在「貳、整合測試計畫」。

**共用測試資料**（除非個案另外說明）：

- 系統日期 2026/10/31 10:00（台北時間，即測試裡的 `OCT_31`），以 `FixedClock` 或 `APP_FIXED_NOW` 固定；預警天數 3。
- 食材「雞胸肉」，單位公斤，啟用中。
- 批次 A：批號 B-00000001，剩餘 5.000，進貨日 10/25，到期日 11/01，位置冷藏庫 A。
- 批次 B：批號 B-00000002，剩餘 8.000，進貨日 10/26，到期日 11/07，位置冷藏庫 A。

**個案一覽**

| 個案編號 | 需求編號 | 優先級 | 層級 | 測試內容 |
| --- | --- | --- | --- | --- |
| TC-FR05-01 | FR-05 AC1 | P2 | Unit＋Int | 位置代碼唯一；名稱與儲存類型必填 |
| TC-FR05-02 | FR-05 AC2 | P1 | Int | 進貨時只能選有效位置 |
| TC-FR05-03 | FR-05 AC2 | P1 | Unit＋Int | 有剩餘庫存的位置不能停用；只剩耗盡批次可停用 |
| TC-FR05-04 | FR-05 A3 | P1 | Unit＋Int | 整批換位置須填原因，保留前後位置；數量、到期日不變 |
| TC-FR05-05 | §4.1 | P1 | Int | 一般員工只能查詢位置，不能新增、修改或換位置 |
| TC-FR10-01 | FR-10 AC1 | P0 | Unit | FEFO 排序：到期日 → 進貨日 → 批號 |
| TC-FR10-02 | FR-10 AC2 | P0 | Unit | 最早批次不足時往下一批建議 |
| TC-FR10-03 | FR-10 AC3 | P2 | Int | 建議回應含每個批次的位置與可用數量 |
| TC-FR10-04 | FR-10 AC4 | P0 | Unit＋Int | 偏離建議須填原因，並標記非 FEFO |
| TC-FR10-05 | FR-10 AC5 | P0 | Unit＋Int | 過期、零庫存批次不建議；超過可用量時拒絕 |
| TC-FR10-06 | §5.3 | P0 | Unit | 今日到期仍可領用，次日禁止 |
| TC-FR11-01 | FR-11 AC1 | P0 | Unit＋Int | 數量須大於零，不超過提交當下剩餘量 |
| TC-FR11-02 | FR-11 AC2、§5.5 | P0 | Unit＋Int | 多批次領用全成或全敗 |
| TC-FR11-05 | FR-11、§5.5 | P0 | Unit＋Int | 同一 key 重送回原結果；不同內容回 409 |
| TC-FR11-06 | FR-11、§5.5 | P1 | Int | 缺 Idempotency-Key 或格式錯誤回 422 |

#### TC-FR05-01：位置代碼唯一；名稱與儲存類型必填

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR05-01 |
| 需求編號 | FR-05 AC1 |
| 優先級／層級 | P2／Unit＋Int |
| 前置條件 | 1. 以管理者登入。<br>2. 已有位置「冷藏庫 A」（代碼 A1）與另一個位置（代碼 B1）。 |
| 測試步驟 | 1. 新增位置，代碼 `A1`、名稱「另一個」。<br>2. 把代碼 B1 的位置改成代碼 `A1`。<br>3. 新增位置，名稱只填空白。<br>4. 新增位置，不填儲存類型。<br>5. 新增位置，代碼空白、儲存類型填 `WARM`。 |
| 預期結果 | 1. 回 409 `DUPLICATE`，錯誤欄位為 `code`。<br>2. 回 409 `DUPLICATE`，錯誤欄位為 `code`；B1 的代碼維持 B1。<br>3. 回 422，錯誤欄位為 `name`。<br>4. 回 422，錯誤欄位為 `storage_type`。<br>5. 回 422，錯誤欄位為 `code` 與 `storage_type`。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_duplicate_code_on_create_and_update`、`test_missing_or_invalid_fields_are_reported`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_storage_locations.py::test_duplicate_code_on_create_and_update`、`::test_missing_or_invalid_fields_are_reported`。

#### TC-FR05-02：進貨時只能選有效位置

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR05-02 |
| 需求編號 | FR-05 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 以員工登入。<br>2. 位置「冷藏庫 A」啟用中，「冷藏庫 B」已停用。<br>3. 有一張進貨草稿，明細的位置是冷藏庫 B（停用前建立）。 |
| 測試步驟 | 1. 在進貨單的明細中開啟位置選單。<br>2. 確認這張進貨草稿。<br>3. 查詢該進貨草稿。 |
| 預期結果 | 1. 選單只列出冷藏庫 A，不列出冷藏庫 B。<br>2. 確認被拒絕，錯誤指出位置欄位；沒有建立批次，庫存不變。<br>3. 草稿仍可查詢，明細照樣顯示冷藏庫 B 的名稱。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_deactivated_references_display_but_reject_writes`、`test_reference_options_paginate_search_and_exclude_inactive`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_reference_options_paginate_search_and_exclude_inactive`、`::test_deactivated_references_display_but_reject_writes`。

#### TC-FR05-03：有剩餘庫存的位置不能停用；只剩耗盡批次可停用

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR05-03 |
| 需求編號 | FR-05 AC2 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 以管理者登入。<br>2. 位置甲有 1 個剩餘量大於零的批次。<br>3. 位置乙只有 1 個剩餘量為 0 的批次。 |
| 測試步驟 | 1. 停用位置甲。<br>2. 查詢位置甲。<br>3. 停用位置乙。<br>4. 查詢啟用中的位置。 |
| 預期結果 | 1. 回 409 `REFERENCED`，`details.batch_count` 為 1。<br>2. 位置甲仍為啟用。<br>3. 回 200，位置乙變成停用。<br>4. 清單不含位置乙。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_deactivate_location_with_stock_is_rejected_with_batch_count`、`test_deactivate_with_stocked_batches_is_referenced_with_count`、`test_location_with_only_exhausted_batches_can_be_deactivated`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_storage_locations.py::test_deactivate_location_with_stock_is_rejected_with_batch_count`、`::test_location_with_only_exhausted_batches_can_be_deactivated`；`unit/test_storage_location_service.py::test_deactivate_with_stocked_batches_is_referenced_with_count`。

#### TC-FR05-04：整批換位置須填原因，保留前後位置；數量、到期日不變

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR05-04 |
| 需求編號 | FR-05 A3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 以管理者登入。<br>2. 一個批次在冷藏庫 A，剩餘 5.000，到期日為今天加 30 天，只有一筆進貨異動。<br>3. 冷藏庫 B 啟用中。<br>4. 另一個批次在冷凍庫 C，剩餘 3.000（供步驟 6 使用）。 |
| 測試步驟 | 1. 把批次換到冷藏庫 B，原因填「 冷藏庫整理 」（前後有空白）。<br>2. 查詢該批次。<br>3. 查詢該批次的位置變更紀錄。<br>4. 查詢該批次的庫存異動。<br>5. 查詢冷藏庫 A、冷藏庫 B 的批次清單。<br>6. 把冷凍庫 C 的批次換到冷藏庫 B，原因不填或只填空白。 |
| 預期結果 | 1. 回 200，目前位置為冷藏庫 B，剩餘 5.000。<br>2. 位置為冷藏庫 B，剩餘量與到期日都沒變。<br>3. 一筆紀錄：從冷藏庫 A 到冷藏庫 B，記下操作者、時間，原因為「冷藏庫整理」（去掉前後空白）。<br>4. 仍然只有原本那筆進貨異動，換位置不產生數量異動。<br>5. 冷藏庫 B 列出該批次，冷藏庫 A 為 0 筆。<br>6. 回 422，錯誤欄位為 `reason`；該批次仍在冷凍庫 C。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_blank_reason_is_validation_error`、`test_move_records_change_and_keeps_quantity`、`test_move_updates_location_and_records_change_without_quantity_transaction`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_batch_relocation.py::test_move_updates_location_and_records_change_without_quantity_transaction`、`::test_blank_reason_is_validation_error`；`unit/test_batch_relocation_service.py::test_move_records_change_and_keeps_quantity`。

#### TC-FR05-05：一般員工只能查詢位置，不能新增、修改或換位置

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR05-05 |
| 需求編號 | §4.1 權限表 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 管理者已建立 2 個啟用中的位置（冷藏庫 A、冷藏庫 B），並有 1 個批次放在冷藏庫 A。<br>2. 以一般員工登入。 |
| 測試步驟 | 1. 查詢位置清單。<br>2. 新增位置。<br>3. 修改位置名稱。<br>4. 刪除位置。<br>5. 把批次換到冷藏庫 B。 |
| 預期結果 | 1. 回 200，清單有 2 筆。<br>2～4. 都回 403 `FORBIDDEN`，資料不變。<br>5. 回 403 `FORBIDDEN`，批次仍在冷藏庫 A。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_staff_can_list_but_not_write`、`test_staff_cannot_move`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_storage_locations.py::test_staff_can_list_but_not_write`、`int/test_batch_relocation.py::test_staff_cannot_move`。

#### TC-FR10-01：FEFO 排序：到期日 → 進貨日 → 批號

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR10-01 |
| 需求編號 | FR-10 AC1 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 1. 批次 A：B-00000001，到期 11/01，進貨 10/25，剩餘 5.000。<br>2. 批次 C：B-00000003，到期 11/01，進貨 10/28，剩餘 2.000。<br>3. 批次 D：B-00000009，到期 11/01，進貨 10/25，剩餘 2.000。<br>（三個批次同一天到期） |
| 測試步驟 | 1. 以 C、D、A 的順序交給 FEFO 策略排序。<br>2. 需求量 6.000，取得 FEFO 建議。 |
| 預期結果 | 1. 排序結果為 A、D、C：到期日相同先比進貨日（A、D 的 10/25 早於 C 的 10/28），進貨日也相同再比批號（B-00000001 早於 B-00000009）。<br>2. 建議為 A 領 5.000、D 領 1.000，不動到 C。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_same_expiry_orders_by_received_date_then_batch_number`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_fefo_strategy.py::test_same_expiry_orders_by_received_date_then_batch_number`。

#### TC-FR10-02：最早批次不足時往下一批建議

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR10-02 |
| 需求編號 | FR-10 AC2 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 共用測試資料（批次 A 5.000、到期 11/01；批次 B 8.000、到期 11/07）。 |
| 測試步驟 | 1. 需求量 3.000，取得建議。<br>2. 需求量 7.000，取得建議。<br>3. 需求量 13.000，取得建議。 |
| 預期結果 | 1. 只建議 A 領 3.000。<br>2. 建議 A 領 5.000、B 領 2.000，兩行都不是非 FEFO。<br>3. 建議 A 領 5.000、B 領 8.000，用完全部批次。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_exactly_the_available_quantity_uses_every_batch`、`test_spills_over_to_the_next_batch_in_expiry_order`、`test_suggestion_spills_over_to_the_next_batch`、`test_takes_everything_from_the_earliest_batch_when_it_is_enough`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_fefo_strategy.py::test_takes_everything_from_the_earliest_batch_when_it_is_enough`、`::test_spills_over_to_the_next_batch_in_expiry_order`、`::test_exactly_the_available_quantity_uses_every_batch`；`unit/test_issue_service.py::test_suggestion_spills_over_to_the_next_batch`。

#### TC-FR10-03：建議回應含每個批次的位置與可用數量

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR10-03 |
| 需求編號 | FR-10 AC3 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. 共用測試資料，批次 A、B 都在冷藏庫 A。<br>2. 以員工登入。 |
| 測試步驟 | 1. 呼叫 `POST /api/v1/issues/suggestions`，食材雞胸肉，需求量 7。 |
| 預期結果 | 1. 回 200，兩行建議。每一行都有：批號、位置代碼與名稱（冷藏庫 A）、到期日、效期狀態、批次剩餘量（A 5.000、B 8.000）、建議領用量（A 5.000、B 2.000）。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_suggestion_lines_carry_batch_location_expiry_and_quantities`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_issues.py::test_suggestion_lines_carry_batch_location_expiry_and_quantities`。

#### TC-FR10-04：偏離建議須填原因，並標記非 FEFO

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR10-04 |
| 需求編號 | FR-10 AC4 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 共用測試資料，以員工登入。 |
| 測試步驟 | 1. 跳過 A，直接從 B 領 1.000，不填原因。<br>2. 從 B 領 1.000，原因填「A 放在冷凍庫最裡面」。<br>3. 新增批次 C（到期 11/01，與 A 同天，但進貨日 10/27 較晚），從 C 領 1.000，不填原因。<br>4. 新增批次 E（到期 11/09），同一次領用 A 1.000、B 1.000、E 1.000，都不填原因。 |
| 預期結果 | 1. 回 `RULE_VIOLATION`，錯誤欄位 `lines.0.reason`；B 仍為 8.000，沒有任何異動。<br>2. 成功；異動標記為非 FEFO，原因保存為「A 放在冷凍庫最裡面」；B 剩 7.000。<br>3. 回 `RULE_VIOLATION`，錯誤欄位 `lines.0.reason`：到期日相同、但排序在後面，仍算非 FEFO。<br>4. 錯誤同時指出 `lines.1.reason` 與 `lines.2.reason`，每一行非 FEFO 都要填原因。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_non_fefo_line_with_reason_is_marked_and_keeps_the_reason`、`test_non_fefo_line_without_reason_is_rejected_and_nothing_is_deducted`、`test_reason_errors_point_at_every_non_fefo_line`、`test_same_expiry_but_later_in_order_is_still_non_fefo`、`test_suggestion_lines_are_classified_like_confirmation`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_issue_service.py::test_non_fefo_line_without_reason_is_rejected_and_nothing_is_deducted`、`::test_non_fefo_line_with_reason_is_marked_and_keeps_the_reason`、`::test_same_expiry_but_later_in_order_is_still_non_fefo`、`::test_reason_errors_point_at_every_non_fefo_line`；`int/test_issues.py::test_suggestion_lines_are_classified_like_confirmation`。

#### TC-FR10-05：過期、零庫存批次不建議；超過可用量時拒絕

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR10-05 |
| 需求編號 | FR-10 AC5 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. 共用測試資料。<br>2. 另外加三個雞胸肉批次：批次 3 剩 4.000、到期 10/30（已過期）；批次 4 剩 0.000、到期 10/31（已用完）；批次 5 剩 1.000、到期 10/31（今日到期）。 |
| 測試步驟 | 1. 需求量 2.000，取得建議。<br>2. 移除批次 3～5，只留 A、B，需求量 14.000，取得建議。 |
| 預期結果 | 1. 建議清單依序為批次 5、A、B，不含批次 3、4；批次 5 狀態為「今日到期」，建議領 1.000；可用量 14.000（1+5+8，不含過期的 4.000）。<br>2. 回 `INSUFFICIENT_STOCK`，`available_quantity` 為 13.000。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_excludes_expired_and_empty_batches_but_keeps_batches_expiring_today`、`test_expired_line_in_suggestion_is_rule_violation`、`test_suggestion_over_available_is_insufficient_stock`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_issue_service.py::test_excludes_expired_and_empty_batches_but_keeps_batches_expiring_today`、`::test_suggestion_over_available_is_insufficient_stock`；`int/test_issues.py::test_suggestion_over_available_is_insufficient_stock`、`::test_expired_line_in_suggestion_is_rule_violation`。

#### TC-FR10-06：今日到期仍可領用，次日禁止

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR10-06 |
| 需求編號 | §5.3（A7） |
| 優先級／層級 | P0／Unit |
| 前置條件 | 1. 共用測試資料，但系統日期改為 2026/11/02（批次 A 已在 11/01 到期）。 |
| 測試步驟 | 1. 同一次領用：A 1.000、B 1.000。 |
| 預期結果 | 1. 回 `RULE_VIOLATION`，錯誤欄位 `lines.0.batch_id`（批次 A 已過期）；整筆不生效，B 也不扣，沒有任何異動。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_expired_batch_is_rule_violation_on_a_later_day`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_issue_service.py::test_expired_batch_is_rule_violation_on_a_later_day`。「今日到期可領」由 TC-FR10-05 的批次 5 驗證。

#### TC-FR11-01：數量須大於零，不超過提交當下剩餘量

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR11-01 |
| 需求編號 | FR-11 AC1 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 共用測試資料，以員工登入。 |
| 測試步驟 | 1. 從 A 領 3.000。<br>2. 再從 A 領 3.000。<br>3. 重置資料後（A 回到 5.000），以 API 送出下列錯誤明細各一次：數量 0；數量 1.2345（超過三位小數）；數量用數字 1 而不是字串；同一批次出現兩行；明細為空；不存在的批次；別的食材的批次。 |
| 預期結果 | 1. 成功，A 剩 2.000。<br>2. 回 `INSUFFICIENT_STOCK`，`remaining_quantity` 為 2.000、`available_quantity` 為 10.000；A 仍為 2.000。<br>3. 前五種回 422，後兩種回 404；每一次 A 都維持 5.000，且沒有任何領用異動。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_invalid_lines`、`test_issue_more_than_remaining_is_rejected`、`test_unknown_or_foreign_batch_is_not_found`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_issue_service.py::test_issue_more_than_remaining_is_rejected`、`::test_unknown_or_foreign_batch_is_not_found`；`int/test_issues.py::test_invalid_lines`（7 組參數）。

#### TC-FR11-02：多批次領用全成或全敗

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR11-02 |
| 需求編號 | FR-11 AC2、§5.5 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 共用測試資料，以員工登入。 |
| 測試步驟 | 1. 同一次領用：A 5.000、B 1.000（照 FEFO 順序）。<br>2. 重置資料後，同一次領用：A 2.000、B 9.000（B 只有 8.000，原因填「原因」）。 |
| 預期結果 | 1. 成功，兩行都不是非 FEFO，不需原因；A 剩 0.000、B 剩 7.000；每個批次各一筆領用異動。<br>2. 回 `INSUFFICIENT_STOCK`，`batch_id` 指向 B；A 仍 5.000、B 仍 8.000，沒有任何異動（A 那行也不生效）。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_issue_across_batches_in_fefo_order_needs_no_reason`、`test_one_short_line_rejects_every_line`、`test_one_short_line_rejects_the_whole_issue`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_issue_service.py::test_issue_across_batches_in_fefo_order_needs_no_reason`、`::test_one_short_line_rejects_the_whole_issue`；`int/test_issues.py::test_one_short_line_rejects_every_line`。人工驗收版本見測試個案範本的填寫範例。

#### TC-FR11-05：同一 key 重送回原結果；不同內容回 409

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR11-05 |
| 需求編號 | FR-11、§5.5 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 共用測試資料，以員工登入，準備一個 Idempotency-Key K。 |
| 測試步驟 | 1. 用 K 從 A 領 3.000。<br>2. 用 K 再送一次 A 3.000（數量寫成 `3.000`）。<br>3. 用新的 key 從 A 領 1.000。<br>4. 用 K 再送一次 A 3.000。<br>5. 用 K 送 A 2.000。 |
| 預期結果 | 1. 成功，A 剩 2.000。<br>2. 回傳內容與第 1 步完全相同；只有 1 筆異動，A 仍 2.000。<br>3. 成功，A 剩 1.000。<br>4. 回傳的 `quantity_after` 仍是 2.000（從原本的異動重建，不是讀現在的庫存）。<br>5. 回 409 `DUPLICATE`；異動筆數不變。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_replay_rebuilds_from_transactions_not_from_current_stock`、`test_replay_returns_the_original_result_and_different_content_is_duplicate`、`test_replaying_the_same_key_and_content_returns_the_original_result`、`test_reusing_a_key_with_different_content_is_duplicate`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_issue_service.py::test_replaying_the_same_key_and_content_returns_the_original_result`、`::test_replay_rebuilds_from_transactions_not_from_current_stock`、`::test_reusing_a_key_with_different_content_is_duplicate`；`int/test_issues.py::test_replay_returns_the_original_result_and_different_content_is_duplicate`。

#### TC-FR11-06：缺 Idempotency-Key 或格式錯誤回 422

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR11-06 |
| 需求編號 | FR-11、§5.5 |
| 優先級／層級 | P1／Int |
| 前置條件 | 共用測試資料，以員工登入。 |
| 測試步驟 | 1. 呼叫 `POST /api/v1/issues` 領 A 1.000，不帶 `Idempotency-Key` 標頭。<br>2. 帶 `Idempotency-Key: not-a-uuid`。 |
| 預期結果 | 1. 回 422 `VALIDATION_ERROR`；A 仍 5.000。<br>2. 回 422；A 仍 5.000。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_malformed_key_returns_422`、`test_missing_idempotency_key_is_validation_error`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_issues.py::test_missing_idempotency_key_is_validation_error`、`int/test_idempotency.py::test_malformed_key_returns_422`。
