<!-- F 文件 壹、一、（一）帳號與基本資料｜負責人：謝文佳｜截止：12/5 -->
<!-- 寫法照 docs/f-test-report/README.md；完整範例見 1-1-2-storage-issue.md -->

### （一）帳號與基本資料

本節測試 `auth、master_data` 模組，對應 SRS FR-01～FR-04，共 19 個個案。

**個案一覽**

| 個案編號 | 需求編號 | 優先級 | 層級 | 測試內容 |
| --- | --- | --- | --- | --- |
| TC-FR01-01 | FR-01 AC1 | P0 | Unit＋Int | 有效帳號可登入；帳號錯或密碼錯回相同訊息 |
| TC-FR01-02 | FR-01 AC2 | P0 | Unit＋Int | 登出後舊 cookie 回 401 |
| TC-FR01-03 | FR-01 本文 | P0 | Unit＋Int | 未登入呼叫任何營運端點回 401 |
| TC-FR01-04 | FR-01 AC3 | P0 | Int | 員工直接呼叫管理者端點，伺服器回 403 |
| TC-FR01-05 | FR-01 AC2 | P1 | Int | Token 是否過期依注入的 Clock 判斷（`APP_FIXED_NOW` 下可登入） |
| TC-FR01-06 | FR-01 AC3、§4.1 | P0 | Unit | 列舉 `app.routes`，每條路由是否掛 `require_admin` 與 §4.1 權限表 7 列一致 |
| TC-FR02-01 | FR-02 AC1 | P1 | Unit＋Int | 帳號不得重複 |
| TC-FR02-02 | FR-02 AC1 | P0 | Unit | 最後一名有效管理者不能停用或降權 |
| TC-FR02-04 | FR-02 AC2 | P0 | Int | 停用帳號無法登入；既有 cookie 的後續請求被拒 |
| TC-FR02-05 | FR-02 本文 | P1 | Unit | 重設密碼後舊 session 失效 |
| TC-FR02-06 | FR-02 AC3 | P1 | Int | 員工停用後，其進貨與庫存異動仍可查到操作員姓名與時間 |
| TC-FR03-01 | FR-03 AC1 | P1 | Unit＋Int | 名稱、分類、單位、保存方式必填；安全量非負，未填為 0；重複名稱提示 |
| TC-FR03-02 | FR-03 AC2 | P1 | Int | 已有庫存或交易的食材不能刪除或更換單位 |
| TC-FR03-03 | FR-03 AC3 | P1 | Unit＋Int | 停用食材不能新增進貨；既有庫存仍可領用、報廢、查詢 |
| TC-FR03-04 | FR-03 AC4 | P2 | Unit＋Int | 有啟用食材的分類不可停用 |
| TC-FR03-05 | FR-03 A2、§5.1 | P1 | Unit＋Int | 數量超過三位小數時明確拒絕，不截斷 |
| TC-FR04-01 | FR-04 AC1 | P2 | Int | 供應商名稱必填，至少一種聯絡方式 |
| TC-FR04-02 | FR-04 AC2 | P2 | Int | 已有進貨紀錄的供應商刪除時回 409 REFERENCED |
| TC-FR04-03 | FR-04 AC3 | P2 | Int | 停用供應商不能用於新進貨，歷史單據仍可查詢 |

#### TC-FR01-01：有效帳號可登入；帳號錯或密碼錯回相同訊息

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-01 |
| 需求編號 | FR-01 AC1 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_auth_service.py::test_login_unknown_disabled_and_corrupt_hash_fail_uniformly`、`int/test_auth_management.py::test_login_fixed_clock_cookie_lifecycle_and_persisted_creation`

#### TC-FR01-02：登出後舊 cookie 回 401

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-02 |
| 需求編號 | FR-01 AC2 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_auth_service.py::test_password_reset_and_logout_revoke_sessions`、`int/test_auth_and_write.py::test_token_version_mismatch_returns_401`

#### TC-FR01-03：未登入呼叫任何營運端點回 401

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-03 |
| 需求編號 | FR-01 本文 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_api_conventions.py::test_every_api_route_requires_login_unless_explicitly_public`、`int/test_goods_receipts.py::test_authentication_rejects_all_operational_endpoints`、`int/test_inventory_queries.py::test_invalid_credentials_rejected_on_every_endpoint`

#### TC-FR01-04：員工直接呼叫管理者端點，伺服器回 403

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-04 |
| 需求編號 | FR-01 AC3 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_auth_and_write.py::test_require_admin`、`int/test_batch_relocation.py::test_staff_cannot_move`

#### TC-FR01-05：Token 是否過期依注入的 Clock 判斷（`APP_FIXED_NOW` 下可登入）

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-05 |
| 需求編號 | FR-01 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_auth_and_write.py::test_expired_token_is_judged_by_the_injected_clock`

#### TC-FR01-06：列舉 `app.routes`，每條路由是否掛 `require_admin` 與 §4.1 權限表 7 列一致

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-06 |
| 需求編號 | FR-01 AC3、§4.1 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：**新增個案，測試程式尚未撰寫。** 放在 `unit/test_api_conventions.py`；表格寫成測試內的對照常數，新路由沒列入就失敗

#### TC-FR02-01：帳號不得重複

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-01 |
| 需求編號 | FR-02 AC1 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_auth_service.py::test_duplicate_username_and_revalidation_of_actor`、`int/test_auth_management.py::test_access_validation_duplicate_and_reset`

#### TC-FR02-02：最後一名有效管理者不能停用或降權

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-02 |
| 需求編號 | FR-02 AC1 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_auth_service.py::test_last_admin_cannot_be_disabled_or_demoted`

#### TC-FR02-04：停用帳號無法登入；既有 cookie 的後續請求被拒

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-04 |
| 需求編號 | FR-02 AC2 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_auth_and_write.py::test_deactivated_employee_returns_401`、`int/test_auth_management.py::test_demotion_revokes_old_cookie_and_search_filters`

#### TC-FR02-05：重設密碼後舊 session 失效

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-05 |
| 需求編號 | FR-02 本文 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_auth_service.py::test_password_reset_and_logout_revoke_sessions`

#### TC-FR02-06：員工停用後，其進貨與庫存異動仍可查到操作員姓名與時間

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-06 |
| 需求編號 | FR-02 AC3 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：**新增個案，測試程式尚未撰寫。** 建立異動 → 停用員工 → `GET /inventory-transactions` 與進貨查詢仍帶原操作員

#### TC-FR03-01：名稱、分類、單位、保存方式必填；安全量非負，未填為 0；重複名稱提示

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-01 |
| 需求編號 | FR-03 AC1 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_master_data.py::test_required_fields_reject_missing_and_blank`、`::test_duplicates_filters_and_pagination`、`unit/test_master_data_service.py::test_created_at_and_decimal_default`

#### TC-FR03-02：已有庫存或交易的食材不能刪除或更換單位

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-02 |
| 需求編號 | FR-03 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_master_data.py::test_draft_item_blocks_unit_change_and_delete`、`::test_foreign_key_maps_referenced_even_if_precheck_is_skipped`

#### TC-FR03-03：停用食材不能新增進貨；既有庫存仍可領用、報廢、查詢

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-03 |
| 需求編號 | FR-03 AC3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_deactivated_references_display_but_reject_writes`、`unit/test_issue_service.py::test_inactive_ingredient_can_still_be_suggested_and_issued`、`unit/test_waste.py::test_all_waste_known_cost_and_inactive_ingredient_history`

#### TC-FR03-04：有啟用食材的分類不可停用

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-04 |
| 需求編號 | FR-03 AC4 |
| 優先級／層級 | P2／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_master_data_service.py::test_category_reference_protection`、`int/test_master_data.py::test_deactivation_waits_for_ingredient_assignment_then_rejects`

#### TC-FR03-05：數量超過三位小數時明確拒絕，不截斷

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-05 |
| 需求編號 | FR-03 A2、§5.1 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`unit/test_types.py::test_positive_quantity_rejects_non_canonical_input`、`int/test_master_data.py::test_invalid_quantities_are_not_truncated`

#### TC-FR04-01：供應商名稱必填，至少一種聯絡方式

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR04-01 |
| 需求編號 | FR-04 AC1 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_master_data.py::test_each_supplier_contact_method_is_sufficient_on_create_and_update`、`::test_supplier_update_cannot_clear_all_contact_methods`

#### TC-FR04-02：已有進貨紀錄的供應商刪除時回 409 REFERENCED

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR04-02 |
| 需求編號 | FR-04 AC2 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：**新增個案，測試程式尚未撰寫。** 放在 `int/test_master_data.py`

#### TC-FR04-03：停用供應商不能用於新進貨，歷史單據仍可查詢

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR04-03 |
| 需求編號 | FR-04 AC3 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. （待填）<br>2. |
| 測試步驟 | 1. （待填）<br>2. |
| 預期結果 | 1. （待填）<br>2. |
| 實際結果 | （執行後填） |
| 通過與否 | 未執行；執行者：；日期： |

備註：對應自動化測試：`int/test_goods_receipts.py::test_deactivated_references_display_but_reject_writes`、`::test_fr07_query_filters_pagination_and_historical_options`

