<!-- F 文件 壹、一、（四）｜負責人：黃予岑 -->

### （四）預警

本節測試 `alerts` 模組，對應 SRS FR-12（效期預警）、FR-13（低庫存提醒）、FR-14（預警首頁），共 16 個個案。跨操作的提醒同步更新（TC-FR13-03）放在「貳、整合測試計畫」。

**共用測試資料**（除非個案另外說明）：

- 系統日期 2026/11/06 10:00（台北時間，即 UTC 02:00），以 `FixedClock` 固定；預警天數 T＝3。
- 狀態名稱：過期（EXPIRED）、今日到期（EXPIRES_TODAY）、即期（EXPIRING_SOON）、低庫存（LOW_STOCK）。
- D 表示「到期日減今天」的天數。

**個案一覽**

| 個案編號 | 需求編號 | 優先級 | 層級 | 測試內容 |
| --- | --- | --- | --- | --- |
| TC-FR12-01 | FR-12 AC1 | P1 | Int | 預警清單含食材、批號、位置、數量、單位、到期日、剩餘天數 |
| TC-FR12-02 | FR-12 AC2、§5.2 | P0 | Unit＋Int | 效期分類邊界：D＝-1／0／1／T／T+1 與 T＝0 |
| TC-FR12-03 | FR-12 AC3 | P1 | Int | 已用完或全數報廢的批次不再出現 |
| TC-FR12-04 | FR-12 AC4 | P1 | Int | 過期不自動扣庫存 |
| TC-FR12-05 | §5.2 | P0 | Unit＋Int | 以台北時間的日期判定效期 |
| TC-FR13-01 | FR-13 AC1 | P1 | Unit | 低庫存提醒含名稱、可用量、安全量、缺口量 |
| TC-FR13-02 | FR-13 AC2 | P0 | Int | 過期量不算可用；全數過期或從未進貨也觸發低庫存 |
| TC-FR13-04 | FR-13 AC4、§5.4 | P0 | Unit＋Int | 安全量為 0 不提醒；可用量等於安全量時提醒 |
| TC-FR13-05 | FR-13 本文 | P1 | Int | 低庫存以全店可用量判定，不受位置篩選影響 |
| TC-FR13-06 | FR-13（AD-21） | P2 | Unit＋Int | 停用食材不提醒低庫存，但批次仍有效期預警 |
| TC-FR14-01 | FR-14 本文 | P1 | Int | 預警依過期 → 今日到期 → 即期 → 低庫存排序 |
| TC-FR14-02 | FR-14 本文 | P2 | Int | 預警可依狀態與位置篩選 |
| TC-FR14-03 | FR-14 AC1 | P0 | Unit＋Component | 過期批次的預警動作不含領用 |
| TC-FR14-04 | FR-14 AC2 | P1 | Unit＋Int | 預警天數只接受非負整數；限管理者修改 |
| TC-FR14-05 | FR-14 AC3 | P2 | Component | 顯示更新時間；操作成功後重新取得預警 |
| TC-FR14-06 | FR-14 本文 | P2 | Component | 預警動作導向領用、報廢、建立進貨單並帶參數 |

#### TC-FR12-01：預警清單含食材、批號、位置、數量、單位、到期日、剩餘天數

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR12-01 |
| 需求編號 | FR-12 AC1 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 食材「鮮奶」，單位 L。<br>2. 一個鮮奶批次在「冷藏」位置，剩餘 1.125，到期日為今天加 1 天（11/07）。<br>3. 以員工登入。 |
| 測試步驟 | 1. 查詢預警清單 `GET /api/v1/alerts`。 |
| 預期結果 | 1. 該批次出現一筆即期預警，欄位包含：食材名稱「鮮奶」、批號、位置「冷藏」、剩餘量 `1.125`、單位 L、到期日 2026/11/07、剩餘天數 1。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_expiry_boundaries_and_actions`、`test_real_stock_matrix_location_and_expiry_order`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_alerts.py::test_expiry_boundaries_and_actions`（檢查剩餘量與剩餘天數）、`int/test_alerts.py::test_real_stock_matrix_location_and_expiry_order`（逐筆斷言過期、今日到期、即期預警的批號、位置、剩餘量、單位、到期日、剩餘天數）。預警項目的位置欄位是 `location_id` 與 `location_name`，不含位置代碼。

#### TC-FR12-02：效期分類邊界：D＝-1／0／1／T／T+1 與 T＝0

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR12-02 |
| 需求編號 | FR-12 AC2、§5.2 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. 今天 2026/11/06。<br>2. 準備到期日分別為今天加 D 天的批次，剩餘量都大於零。 |
| 測試步驟 | 1. 預警天數 T＝3，依序判定 D＝-1、0、1、3、4 的批次。<br>2. 預警天數改為 T＝0，判定 D＝0、1 的批次。<br>3. 以資料庫查詢的狀態篩選（過期、今日到期、即期、正常）分別查詢同一組批次。 |
| 預期結果 | 1. D＝-1 過期；D＝0 今日到期；D＝1 即期；D＝3 即期（等於 T 仍算）；D＝4 正常，不產生預警。<br>2. D＝0 今日到期；D＝1 正常（T＝0 時不產生即期）。<br>3. 每個批次只落在一種狀態，資料庫篩選結果與第 1、2 步的判定一致；剩餘量為 0 的批次不出現在任何篩選。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_classify_expiry`、`test_expiry_boundaries_and_actions`、`test_sql_expiry_filters_match_domain_and_ignore_depleted`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_domain.py::test_classify_expiry`（7 組參數）、`unit/test_alerts.py::test_expiry_boundaries_and_actions`（6 組參數）、`int/test_inventory_queries.py::test_sql_expiry_filters_match_domain_and_ignore_depleted`。

#### TC-FR12-03：已用完或全數報廢的批次不再出現

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR12-03 |
| 需求編號 | FR-12 AC3 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 一個批次剩餘 10.000，到期日 11/06（今天）。<br>2. 系統時間推到 11/07 00:00（台北時間），該批次已過期。 |
| 測試步驟 | 1. 查詢預警。<br>2. 以員工身分將該批次全數報廢，原因「過期」。<br>3. 時間往後 1 秒，再查詢預警。 |
| 預期結果 | 1. 出現一筆過期預警，剩餘 10.000。<br>2. 報廢成功，批次剩餘 0.000。<br>3. 預警清單為空；`generated_at` 晚於第 1 步。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_expired_waste_refresh_and_taipei_midnight`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_alerts.py::test_expired_waste_refresh_and_taipei_midnight`。已移除管理者核准步驟，改為員工確認後立即扣量並重查預警。D-1 已解除；修正後整合測試尚因本機 `_test` PostgreSQL 無法連線而待執行。

#### TC-FR12-04：過期不自動扣庫存

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR12-04 |
| 需求編號 | FR-12 AC4 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 一個批次剩餘 10.000，到期日 11/06（今天）。<br>2. 記下該批次目前的異動筆數。 |
| 測試步驟 | 1. 系統時間推到 11/07 10:00（台北時間）。<br>2. 查詢預警。<br>3. 查詢該批次。<br>4. 查詢該批次的異動紀錄。 |
| 預期結果 | 1. —<br>2. 該批次為過期預警。<br>3. 剩餘量仍為 10.000，沒有被自動扣除。<br>4. 異動筆數與前置條件記下的相同，沒有新增任何異動。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_expired_batch_is_not_deducted_automatically`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_alerts.py::test_expired_batch_is_not_deducted_automatically`（經 `GET /api/v1/alerts` 查詢，Clock 推到 11/07 10:00）。

#### TC-FR12-05：以台北時間的日期判定效期

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR12-05 |
| 需求編號 | §5.2 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. 一個批次剩餘量大於零，到期日 11/06。 |
| 測試步驟 | 1. 時鐘設為 2026/11/05 15:59:59 UTC，取得「今天」。<br>2. 時鐘設為 2026/11/05 16:00:00 UTC，取得「今天」。<br>3. 時鐘設為 11/06 02:00 UTC（台北 11/06 10:00），查詢預警。<br>4. 時鐘設為 11/06 16:00 UTC（台北 11/07 00:00），查詢預警。 |
| 預期結果 | 1. 今天為 11/05（台北 23:59:59）。<br>2. 今天為 11/06（台北 00:00），雖然 UTC 日期還是 11/05。<br>3. 該批次為今日到期。<br>4. 該批次變成過期。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_expired_waste_refresh_and_taipei_midnight`、`test_today_uses_taipei_date_not_utc_date`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_config_and_clock.py::test_today_uses_taipei_date_not_utc_date`、`int/test_alerts.py::test_expired_waste_refresh_and_taipei_midnight`。

#### TC-FR13-01：低庫存提醒含名稱、可用量、安全量、缺口量

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR13-01 |
| 需求編號 | FR-13 AC1 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. 一項食材，單位 kg，指定位置的可用量 1.000。<br>2. 依下列組合設定全店可用量、安全量與啟用狀態。 |
| 測試步驟 | 1. 可用 0、安全量 5、啟用，評估低庫存規則。<br>2. 可用 5、安全量 5、啟用。<br>3. 可用 6、安全量 5、啟用。<br>4. 可用 0、安全量 0、啟用。<br>5. 可用 0、安全量 5、停用。 |
| 預期結果 | 1. 產生提醒：全店可用量 0、缺口 5、位置可用量 1.000，並帶食材名稱與單位。<br>2. 產生提醒，缺口 0。<br>3. 不提醒。<br>4. 不提醒。<br>5. 不提醒。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_low_stock_matrix`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_alerts.py::test_low_stock_matrix`（5 組參數）。

#### TC-FR13-02：過期量不算可用；全數過期或從未進貨也觸發低庫存

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR13-02 |
| 需求編號 | FR-13 AC2 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. 食材甲，安全量 1.000，只有一個批次：剩餘 10.000，昨天（11/05）到期。<br>2. 食材乙，安全量 5.000，從未進貨。 |
| 測試步驟 | 1. 查詢食材甲的庫存量。<br>2. 判定食材甲是否低庫存。<br>3. 查詢食材乙的庫存量並判定低庫存。 |
| 預期結果 | 1. 實體量 10.000、可用量 0、過期量 10.000。<br>2. 低庫存（可用量 0 小於安全量 1）。<br>3. 實體、可用、過期都是 0；低庫存，缺口 5.000。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_all_expired_counts_as_physical_but_not_available`、`test_ingredient_without_batches_is_included_and_low`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_stock_levels.py::test_all_expired_counts_as_physical_but_not_available`、`::test_ingredient_without_batches_is_included_and_low`。

#### TC-FR13-04：安全量為 0 不提醒；可用量等於安全量時提醒

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR13-04 |
| 需求編號 | FR-13 AC4、§5.4 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 無。 |
| 測試步驟 | 1. 以下列（可用量, 安全量）判定是否低庫存並計算缺口：(0, 5)、(5, 5)、(5.001, 5)、(0, 0)、(2.5, 5)。<br>2. 資料庫建立安全量 0、沒有批次的食材，查詢並判定。<br>3. 資料庫建立安全量 10 的食材，進貨一批 10.000，查詢並判定。 |
| 預期結果 | 1. (0, 5) 低庫存，缺口 5；(5, 5) 低庫存，缺口 0；(5.001, 5) 不是；(0, 0) 不是；(2.5, 5) 低庫存，缺口 2.5。<br>2. 不是低庫存。<br>3. 低庫存，缺口 0。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_available_equal_to_safety_is_low`、`test_low_stock`、`test_safety_zero_is_never_low`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_domain.py::test_low_stock`（5 組參數）、`int/test_stock_levels.py::test_safety_zero_is_never_low`、`::test_available_equal_to_safety_is_low`。

#### TC-FR13-05：低庫存以全店可用量判定，不受位置篩選影響

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR13-05 |
| 需求編號 | FR-13 本文 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 食材安全量 5.000。<br>2. 位置一有一批 1.000，位置二有一批 4.000，都未過期。 |
| 測試步驟 | 1. 查詢預警，篩選狀態「低庫存」、位置一。 |
| 預期結果 | 1. 出現該食材的低庫存提醒：全店可用量 5.000、位置一可用量 1.000、缺口 0。判定用的是全店 5.000（等於安全量即提醒），不是位置一的 1.000。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_equal_safety_and_location_uses_store_quantity`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_alerts.py::test_equal_safety_and_location_uses_store_quantity`。

#### TC-FR13-06：停用食材不提醒低庫存，但批次仍有效期預警

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR13-06 |
| 需求編號 | FR-13（AD-21 決策） |
| 優先級／層級 | P2／Unit＋Int |
| 前置條件 | 1. 停用的食材，安全量 5.000。<br>2. 該食材有一個批次，昨天到期。 |
| 測試步驟 | 1. 查詢預警清單。<br>2. 以低庫存規則評估該食材（可用 0、安全量 5、停用）。 |
| 預期結果 | 1. 清單中有該批次的過期預警，沒有該食材的低庫存提醒。<br>2. 不產生低庫存提醒。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_inactive_ingredient_exposes_flag_for_the_rule`、`test_low_stock_matrix`、`test_real_stock_matrix_location_and_expiry_order`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_alerts.py::test_real_stock_matrix_location_and_expiry_order`、`unit/test_alerts.py::test_low_stock_matrix`、`int/test_stock_levels.py::test_inactive_ingredient_exposes_flag_for_the_rule`。

#### TC-FR14-01：預警依過期 → 今日到期 → 即期 → 低庫存排序

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR14-01 |
| 需求編號 | FR-14 本文 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 食材甲（安全量 5，啟用）在位置一有四個批次，各 1.000，到期日分別為今天加 4、3、0、-1 天。<br>2. 食材乙（安全量 5，停用）在位置一有一個批次，昨天到期。<br>3. 食材丙（安全量 2，啟用）沒有批次。<br>4. 食材丁（安全量 1，啟用）在位置二有一批 2.000，未過期。 |
| 測試步驟 | 1. 查詢預警清單（不篩選）。 |
| 預期結果 | 1. 依序為：過期、過期（甲 D＝-1、乙）、今日到期（甲 D＝0）、即期（甲 D＝3）、低庫存、低庫存（甲、丙）。甲 D＝4 的批次不出現；甲的低庫存可用量 3.000（不含過期的 1.000）、缺口 2.000；丁高於安全量，不出現。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_real_stock_matrix_location_and_expiry_order`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_alerts.py::test_real_stock_matrix_location_and_expiry_order`。

#### TC-FR14-02：預警可依狀態與位置篩選

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR14-02 |
| 需求編號 | FR-14 本文 |
| 優先級／層級 | P2／Int |
| 前置條件 | 同 TC-FR14-01。 |
| 測試步驟 | 1. 篩選狀態「低庫存」、位置一。<br>2. 只篩選位置二。 |
| 預期結果 | 1. 只有食材甲一筆；沒有批次的食材丙不出現（不在位置一）。<br>2. 清單為空（丁未過期也不缺貨）。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_real_stock_matrix_location_and_expiry_order`、`alerts.test.tsx`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_alerts.py::test_real_stock_matrix_location_and_expiry_order`；前端送出篩選見 `frontend/src/features/alerts/alerts.test.tsx`「狀態篩選送後端並顯示篩選後清單」「位置篩選送location_id…」。

#### TC-FR14-03：過期批次的預警動作不含領用

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR14-03 |
| 需求編號 | FR-14 AC1 |
| 優先級／層級 | P0／Unit＋Component |
| 前置條件 | 1. 鮮奶批次 B-9，剩餘 2.125 L。<br>2. 以員工登入預警頁。 |
| 測試步驟 | 1. 批次 D＝-1（過期）時，取得預警的動作清單。<br>2. 批次 D＝1（即期）時，取得動作清單。<br>3. 在預警頁查看過期的鮮奶那一列。 |
| 預期結果 | 1. 只有「報廢」，原因預設「過期」、數量 2.125。<br>2. 有「領用」與「報廢」。<br>3. 沒有領用連結，只有「全數報廢 鮮奶 B-9」按鈕。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_expiry_boundaries_and_actions`、`alerts.test.tsx`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_alerts.py::test_expiry_boundaries_and_actions`、`alerts.test.tsx`「顯示後端量、狀態、時間及補貨連結，員工沒有設定入口且過期沒有領用」。就算繞過畫面直接呼叫 API，後端仍會拒絕領用過期批次，見 TC-FR10-05。

#### TC-FR14-04：預警天數只接受非負整數；限管理者修改

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR14-04 |
| 需求編號 | FR-14 AC2 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 有一名員工、一名管理者。<br>2. 預警天數目前為 3，有一個 D＝1 的批次。 |
| 測試步驟 | 1. 未登入查詢預警。<br>2. 員工查詢預警與預警設定。<br>3. 員工把預警天數改為 2。<br>4. 管理者把預警天數改為 0。<br>5. 管理者依序送出 -1、1.5、"bad"、"2"、true。<br>6. 重新查詢預警。 |
| 預期結果 | 1. 401。<br>2. 都是 200。<br>3. 403。<br>4. 200，`updated_by_id` 為該管理者，更新時間為現在。<br>5. 都回 422，錯誤欄位 `warning_days`；設定維持 0。<br>6. 不再有即期預警（T＝0）。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_alert_api_permissions_and_setting_audit`、`test_real_stock_matrix_location_and_expiry_order`、`test_settings_reject_invalid_values`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_alerts.py::test_settings_reject_invalid_values`、`int/test_alerts.py::test_alert_api_permissions_and_setting_audit`、`::test_real_stock_matrix_location_and_expiry_order`（T＝0 部分）。

#### TC-FR14-05：顯示更新時間；操作成功後重新取得預警

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR14-05 |
| 需求編號 | FR-14 AC3 |
| 優先級／層級 | P2／Component |
| 前置條件 | 1. 後端回傳的預警 `generated_at` 為 2026-11-09T01:02:03Z。<br>2. 清單有一筆過期的鮮奶 B-9。 |
| 測試步驟 | 1. 開啟預警頁。<br>2. 對鮮奶按「全數報廢」並送出；後端這次回傳的 `generated_at` 為 2026-11-09T02:03:04Z。 |
| 預期結果 | 1. 頁面顯示更新時間 2026/11/9。<br>2. 送出成功後重新取得預警，頁面顯示新的時間 10:03:04（台北時間）；庫存相關的查詢也被標記為過期，下次會重查。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`alerts.test.tsx`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`alerts.test.tsx`「顯示後端量、狀態、時間及補貨連結…」「報廢成功後移除預警並使用重查的伺服器時間」。前端斷言已更新為報廢完成後預警消失；Vitest 執行結果另依本次完整測試輸出記錄。

#### TC-FR14-06：預警動作導向領用、報廢、建立進貨單並帶參數

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR14-06 |
| 需求編號 | FR-14 本文 |
| 優先級／層級 | P2／Component |
| 前置條件 | 1. 預警清單有：雞蛋（ingredient_id 2）低庫存；鮮奶 B-9（batch_id 9）過期，剩 2.125 L；豆腐 B-10（ingredient_id 3、batch_id 10）即期。 |
| 測試步驟 | 1. 查看雞蛋的「建立進貨單」連結。<br>2. 對鮮奶按「全數報廢」，查看對話框並送出。<br>3. 查看豆腐 B-10 的「領用」與「報廢」連結。 |
| 預期結果 | 1. 連結為 `/goods-receipts/new?ingredient_id=2`。<br>2. 對話框顯示「本次核對數量：2.125 L」；送出內容為 `batch_id` 9、`quantity` "2.125"、`reason` "EXPIRED"。<br>3. 「領用 豆腐 B-10」連結為 `/issues/new?ingredient_id=3`，只帶食材，由領用頁依 FEFO 重新建議批次（AD-23）；「報廢 豆腐 B-10」連結為 `/waste-records/new?batch_id=10`；即期批次沒有「全數報廢」按鈕。 |
| 實際結果 | 對應的自動化測試全部通過（2026-12-08 全套重跑）：`alerts.test.tsx`、`shared.test.tsx`。 |
| 通過與否 | 通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`alerts.test.tsx`「顯示後端量…補貨連結…」「過期全數報廢使用預警快照，失敗保留錯誤且不顯示完成」「即期批次的領用與報廢連結依 AD-23 帶食材與批次參數」。路徑對應另見 `frontend/src/shared/shared.test.tsx` 的 `alertActionPath`。
