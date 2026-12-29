<!-- F 文件 壹、一、（一）帳號與基本資料｜負責人：謝文佳｜截止：12/5 -->
<!-- 寫法照 docs/project-docs/f-test-report/README.md；完整範例見 1-1-2-storage-issue.md -->

### （一）帳號與基本資料

本節測試 `auth、master_data` 模組，對應 SRS FR-01～FR-04，共 19 個個案。

**共用測試設定**（除非個案另有說明）：

- 單元測試以假物件隔離資料庫，API 整合測試使用獨立的 PostgreSQL 17 測試資料庫，各個案從指定的初始資料開始。
- 涉及日期的整合個案以 `FixedClock` 或非正式環境的 `APP_FIXED_NOW` 設為 2026/11/06 10:00（台北時間），依步驟切換時間。登入相關個案使用預設的 12 小時有效期。
- API 路徑省略 `/api/v1` 前綴，`{…ID}` 代入測試資料實際取得的 ID。數量欄位以十進位字串送出。

**實測紀錄（2026/12/08）**

以 FastAPI TestClient、Alembic 遷移後的獨立 PostgreSQL 17 資料庫及單元層檢查實測，19 個個案皆通過。各表附上的 PNG 是實際 API 回應值及程式檢查的畫面截圖。[實測輸出](evidence/fr01-fr04-20261208/run-results.json)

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
| 前置條件 | 1. 已有啟用的測試管理者 `admin`，密碼為 `password123`。<br>2. 測試帳號 `missing` 不存在，各次登入用獨立的用戶端。 |
| 測試步驟 | 1. 以 `admin`、`password123` 呼叫 `POST /auth/login`。<br>2. 以 `missing`、`wrong` 呼叫同一端點。<br>3. 以 `admin`、`wrong` 呼叫同一端點。 |
| 預期結果 | 1. 回 200，回傳帳號與角色 `ADMIN`，不含密碼，並設定具有 `HttpOnly`、`SameSite=lax`、`Max-Age=43200` 的登入 Cookie。<br>2. 回 401 `INVALID_CREDENTIALS`，訊息為「登入失敗，請確認帳號密碼」。<br>3. 回應的狀態碼、錯誤代碼、訊息皆與步驟 2 相同。 |
| 實際結果 | 有效管理者登入回 `200`，帳號為 `admin`、角色為 `ADMIN`，回應無密碼欄位。Cookie 含 `HttpOnly`、`SameSite=lax`、`Max-Age=43200`。不存在的帳號與錯誤密碼均回 `401 INVALID_CREDENTIALS`，顯示「登入失敗，請確認帳號密碼」。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR01-01.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_login_fixed_clock_cookie_lifecycle_and_persisted_creation`、`test_login_unknown_disabled_and_corrupt_hash_fail_uniformly`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_auth_service.py::test_login_unknown_disabled_and_corrupt_hash_fail_uniformly`、`int/test_auth_management.py::test_login_fixed_clock_cookie_lifecycle_and_persisted_creation`

#### TC-FR01-02：登出後舊 cookie 回 401

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-02 |
| 需求編號 | FR-01 AC2 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. 啟用帳號已登入並保存目前的登入 Cookie。 |
| 測試步驟 | 1. 帶 Cookie 呼叫 `GET /auth/me`。<br>2. 帶同一 Cookie 呼叫 `POST /auth/logout`。<br>3. 在獨立的用戶端只帶先前保存的 Cookie，再呼叫 `GET /auth/me`。 |
| 預期結果 | 1. 回 200，回傳該帳號的 ID。<br>2. 回 204，回應要求清除登入 Cookie。<br>3. 回 401 `UNAUTHENTICATED`。 |
| 實際結果 | 登出前用 Cookie 呼叫 `/auth/me` 回 `200`，取得原帳號 ID。登出回 `204` 並送出 `Max-Age=0`。用另一個用戶端送出原 Cookie 回 `401 UNAUTHENTICATED`。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR01-02.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_login_fixed_clock_cookie_lifecycle_and_persisted_creation`、`test_password_reset_and_logout_revoke_sessions`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_auth_service.py::test_password_reset_and_logout_revoke_sessions`、`int/test_auth_management.py::test_login_fixed_clock_cookie_lifecycle_and_persisted_creation`。

#### TC-FR01-03：未登入呼叫任何營運端點回 401

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-03 |
| 需求編號 | FR-01 本文 |
| 優先級／層級 | P0／Unit＋Int |
| 前置條件 | 1. 測試資料庫有一張進貨單、一筆食材及其庫存批次。<br>2. 使用全新用戶端，未登入且未設定 Cookie。 |
| 測試步驟 | 1. 列舉 `app.routes` 中 `/api/v1` 的端點，檢查各端點的 `get_current_employee` 依賴。<br>2. 呼叫 `GET /goods-receipts/{進貨單 ID}`。<br>3. 呼叫 `GET /inventory`。<br>4. 呼叫 `GET /inventory/batches/{批次 ID}/transactions`。 |
| 預期結果 | 1. 只有 `POST /auth/login` 可免登入，其餘 `/api/v1` 端點都要求登入。<br>2. 回 401 `UNAUTHENTICATED`，未回傳進貨內容。<br>3. 回 401 `UNAUTHENTICATED`，未回傳庫存清單。<br>4. 回 401 `UNAUTHENTICATED`，未回傳批次異動。 |
| 實際結果 | 檢查正式 `/api/v1` 路由的巢狀依賴，唯一免登入的是 `POST /auth/login`。無 Cookie 查詢進貨、庫存與批次異動，三次皆回 `401 UNAUTHENTICATED`，回應僅含錯誤物件。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR01-03.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_authentication_rejects_all_operational_endpoints`、`test_every_api_route_requires_login_unless_explicitly_public`、`test_invalid_credentials_rejected_on_every_endpoint`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_api_conventions.py::test_every_api_route_requires_login_unless_explicitly_public`、`int/test_goods_receipts.py::test_authentication_rejects_all_operational_endpoints`、`int/test_inventory_queries.py::test_invalid_credentials_rejected_on_every_endpoint`

#### TC-FR01-04：員工直接呼叫管理者端點，伺服器回 403

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-04 |
| 需求編號 | FR-01 AC3 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. 有啟用的員工 `STAFF` 與管理者 `ADMIN`，各以獨立用戶端登入。<br>2. 有一個在冷藏庫 A 的批次，冷藏庫 B 也是可用的位置。 |
| 測試步驟 | 1. 以員工身分呼叫 `GET /employees`。<br>2. 以管理者身分呼叫 `GET /employees`。<br>3. 以員工身分呼叫 `POST /inventory-batches/{批次 ID}/location`，帶入冷藏庫 B 的 `to_location_id` 與 `reason="整理"`。<br>4. 查詢該批次的位置。 |
| 預期結果 | 1. 回 403 `FORBIDDEN`。<br>2. 回 200，回傳員工清單。<br>3. 回 403 `FORBIDDEN`。<br>4. 批次仍位於冷藏庫 A。 |
| 實際結果 | 員工查員工清單及要求換位置均回 `403 FORBIDDEN`。管理者查詢清單回 `200` 並取得兩筆帳號。換位置遭拒後，批次仍位於冷藏庫 A。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR01-04.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_access_validation_duplicate_and_reset`、`test_require_admin`、`test_staff_cannot_move`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：員工清單權限見 `int/test_auth_management.py::test_access_validation_duplicate_and_reset`，批次換位置見 `int/test_batch_relocation.py::test_staff_cannot_move`。`int/test_auth_and_write.py::test_require_admin` 以專用路由驗證相同的權限依賴。

#### TC-FR01-05：Token 是否過期依注入的 Clock 判斷（`APP_FIXED_NOW` 下可登入）

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-05 |
| 需求編號 | FR-01 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 演練環境的應用程式可設定 `APP_FIXED_NOW`；帳號啟用且密碼正確。<br>2. 把應用程式時間固定在 `2020-11-06T10:00:00+08:00`，並保持帳號與登入設定跨重啟一致。 |
| 測試步驟 | 1. 呼叫 `POST /auth/login` 並保存取得的 Cookie。<br>2. 保持固定時間，帶該 Cookie 呼叫 `GET /auth/me`。<br>3. 將固定時間推進至 `2020-11-06T22:00:00+08:00`（登入後 12 小時）並重新啟動應用程式。<br>4. 帶同一 Cookie 呼叫 `GET /auth/me`。 |
| 預期結果 | 1. 回 200，Cookie 內的 Token 到期時間為 `2020-11-06T22:00:00+08:00`。<br>2. 回 200，回傳登入帳號 ID。<br>3. 應用程式採用新的固定時間，帳號狀態與 Token 版本維持原值。<br>4. 回 401 `UNAUTHENTICATED`，正好到期也視為失效。 |
| 實際結果 | 以 `APP_FIXED_NOW` 設在 2020/11/06 10:00（台北時間），登入與查詢身分皆回 `200`，Token 到期時間為當日 22:00。保留同一資料庫與登入設定，以 22:00 重建應用程式後，帳號仍啟用、Token 版本維持 `0`，原 Cookie 正好到期並回 `401 UNAUTHENTICATED`。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR01-05.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_expired_token_is_judged_by_the_injected_clock`、`test_login_fixed_clock_cookie_lifecycle_and_persisted_creation`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：`int/test_auth_and_write.py::test_expired_token_is_judged_by_the_injected_clock` 用注入的 `FixedClock` 驗證到期邊界，`int/test_auth_management.py::test_login_fixed_clock_cookie_lifecycle_and_persisted_creation` 驗證登入簽發的到期時間。上述步驟用 `APP_FIXED_NOW` 串接兩項行為。

#### TC-FR01-06：列舉 `app.routes`，每條路由是否掛 `require_admin` 與 §4.1 權限表 7 列一致

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR01-06 |
| 需求編號 | FR-01 AC3、§4.1 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 1. 載入實際應用程式的 `app.routes`，以 SRS §4.1 核對七類操作。<br>2. 對照表以 HTTP 方法與路徑為鍵，並檢查路由及其巢狀依賴。 |
| 測試步驟 | 1. 檢查庫存、批次與預警查詢。<br>2. 檢查進貨、領用及報廢登記。<br>3. 檢查食材、分類、供應商和位置的查詢與維護。<br>4. 檢查盤點調整及直接進貨沖銷。<br>5. 檢查帳號管理及預警設定更新。<br>6. 檢查異動查詢和期初期末統計。<br>7. 檢查報廢分布與損失金額統計。 |
| 預期結果 | 1. 查詢端點要求登入，無 `require_admin`。<br>2. 一般登記端點要求登入，無 `require_admin`。<br>3. 查詢端點無 `require_admin`，新增、修改、刪除與批次換位置均有 `require_admin`。<br>4. `/stocktakes` 的操作及 `POST /goods-receipts/{receipt_id}/reverse` 均有 `require_admin`。<br>5. `/employees` 的查詢與維護、`PATCH /alert-settings` 均有 `require_admin`。<br>6. `/inventory-transactions`、`/reports/stock` 要求登入，無 `require_admin`。<br>7. `GET /reports/waste` 有 `require_admin`。 |
| 實際結果 | 展開 FastAPI 路由的巢狀依賴後，SRS §4.1 七類操作的登入與 `require_admin` 檢查皆符合預期。截圖列出各類受檢路由數及差異數。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR01-06.png)<br>全套測試佐證：2026-12-08 新增測試並執行通過：65 條 API 路由逐一比對，限管理者的路由與 SRS §4.1 七類權限一致，無不符項目。另觀察到 `POST /issues/{operation_group_id}/reversal`（領用更正）未限管理者，SRS §4.1 未列此項，維持一般員工可用。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_api_conventions.py::test_admin_only_routes_match_srs_permission_table`。路由對照寫在測試常數 `ROUTE_PERMISSIONS`，新增或移除路由未同步更新時測試會失敗。

#### TC-FR02-01：帳號不得重複

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-01 |
| 需求編號 | FR-02 AC1 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 以管理者登入。<br>2. 已有一個啟用員工，帳號為 `staff01`。 |
| 測試步驟 | 1. 呼叫 `POST /employees`，帶 `username="staff01"`、`name="名字"`、`password="password123"`、`role="STAFF"`。<br>2. 查詢帳號 `staff01`。 |
| 預期結果 | 1. 回 409 `DUPLICATE`，訊息為「帳號已存在」。<br>2. 清單只有原本的 `staff01`，資料維持原值。 |
| 實際結果 | 新增相同帳號回 `409 DUPLICATE`，訊息為「帳號已存在」。以 `staff01` 搜尋仍只有一筆，前後欄位內容一致。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR02-01.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_access_validation_duplicate_and_reset`、`test_duplicate_username_and_revalidation_of_actor`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_auth_service.py::test_duplicate_username_and_revalidation_of_actor`、`int/test_auth_management.py::test_access_validation_duplicate_and_reset`

#### TC-FR02-02：最後一名有效管理者不能停用或降權

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-02 |
| 需求編號 | FR-02 AC1 |
| 優先級／層級 | P0／Unit |
| 前置條件 | 1. 帳號服務使用假的員工儲存庫。<br>2. ID `1` 是唯一啟用的管理者，由該管理者修改自己。 |
| 測試步驟 | 1. 呼叫 `AuthService.update`，帶 `name="管理者"`、`role="ADMIN"`、`is_active=false`。<br>2. 再呼叫 `AuthService.update`，帶 `name="管理者"`、`role="STAFF"`、`is_active=true`。 |
| 預期結果 | 1. 拋出 `DomainError(STATE_CONFLICT)`，帳號仍啟用。<br>2. 拋出 `DomainError(STATE_CONFLICT)`，角色仍為 `ADMIN`，帳號仍啟用。 |
| 實際結果 | 以假員工儲存庫執行停用與降權，兩次均收到 `DomainError(STATE_CONFLICT)`。每次檢查後唯一管理者角色皆為 `ADMIN`，帳號仍啟用。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR02-02.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_last_admin_cannot_be_disabled_or_demoted`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_auth_service.py::test_last_admin_cannot_be_disabled_or_demoted`

#### TC-FR02-04：停用帳號無法登入；既有 cookie 的後續請求被拒

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-04 |
| 需求編號 | FR-02 AC2 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. 管理者與員工 `staff01` 均啟用，並以獨立用戶端登入。<br>2. 已保存 `staff01` 停用前的 Cookie，測試密碼為 `password123`。 |
| 測試步驟 | 1. 以管理者呼叫 `PATCH /employees/{員工 ID}`，帶入原姓名、`role="STAFF"`、`is_active=false`。<br>2. 從新用戶端以 `staff01`、`password123` 呼叫 `POST /auth/login`。<br>3. 使用停用前保存的 Cookie 呼叫 `GET /auth/me`。 |
| 預期結果 | 1. 回 200，員工的 `is_active` 為 `false`。<br>2. 回 401 `INVALID_CREDENTIALS`，不建立登入狀態。<br>3. 回 401 `UNAUTHENTICATED`。 |
| 實際結果 | 管理者停用 `staff01` 回 `200` 且 `is_active=false`。新登入回 `401 INVALID_CREDENTIALS`，未設定 Cookie。停用前的 Cookie 呼叫 `/auth/me` 回 `401 UNAUTHENTICATED`。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR02-04.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_access_validation_duplicate_and_reset`、`test_deactivated_employee_returns_401`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：停用後登入被拒見 `int/test_auth_management.py::test_access_validation_duplicate_and_reset`，停用帳號帶 Cookie 被拒見 `int/test_auth_and_write.py::test_deactivated_employee_returns_401`。

#### TC-FR02-05：重設密碼後舊 session 失效

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-05 |
| 需求編號 | FR-02 本文 |
| 優先級／層級 | P1／Unit |
| 前置條件 | 1. 以管理者登入；另有一名啟用員工 `staff01`，舊密碼為 `password123`，已保存重設前的 Cookie。<br>2. 單元測試的帳號初始 `token_version` 為 `0`。 |
| 測試步驟 | 1. 以管理者呼叫 `POST /employees/{員工 ID}/password`，帶入 `password="new-password"`。<br>2. 帶舊 Cookie 呼叫 `GET /auth/me`。<br>3. 以 `staff01` 和舊密碼呼叫 `POST /auth/login`。<br>4. 以 `staff01` 和新密碼呼叫 `POST /auth/login`。 |
| 預期結果 | 1. 回 204。單元層可查得 `token_version` 從 `0` 變為 `1`，新密碼可通過雜湊驗證。<br>2. 回 401 `UNAUTHENTICATED`。<br>3. 回 401 `INVALID_CREDENTIALS`。<br>4. 回 200，取得新的登入 Cookie。 |
| 實際結果 | 重設密碼回 `204`，資料庫的 `token_version` 從 `0` 增至 `1`，新密碼雜湊驗證成功。舊 Cookie 回 `401 UNAUTHENTICATED`，舊密碼登入回 `401 INVALID_CREDENTIALS`，新密碼登入回 `200` 並取得新 Cookie。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR02-05.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_access_validation_duplicate_and_reset`、`test_password_reset_and_logout_revoke_sessions`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_auth_service.py::test_password_reset_and_logout_revoke_sessions` 驗證版本遞增與新密碼雜湊，`int/test_auth_management.py::test_access_validation_duplicate_and_reset` 驗證重設回 204、舊 Cookie 回 401。分別用舊密碼與新密碼登入為本個案的補充驗收步驟。

#### TC-FR02-06：員工停用後，其進貨與庫存異動仍可查到操作員姓名與時間

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR02-06 |
| 需求編號 | FR-02 AC3 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 員工甲於 2026/11/06 10:00 建立一張進貨單，確認入庫後建立雞胸肉批次，剩餘 `5.000` 公斤。逐案實測由員工送審、管理者核准；全套測試使用已確認的進貨資料。<br>2. 員工甲在 10:05 從該批次領用 `2.000` 公斤。 |
| 測試步驟 | 1. 以管理者呼叫 `PATCH /employees/{員工甲 ID}`，保留其姓名與 `STAFF` 角色，將 `is_active` 設為 `false`。<br>2. 呼叫 `GET /goods-receipts/{進貨單 ID}`。<br>3. 呼叫 `GET /inventory-transactions/{領用異動 ID}`。 |
| 預期結果 | 1. 回 200，員工甲的 `is_active` 為 `false`。<br>2. 回 200，`created_by_name` 仍為員工甲，`created_at` 仍為 2026/11/06 10:00（台北時間）。<br>3. 回 200，`operator_name` 仍為員工甲，`occurred_at` 仍為 2026/11/06 10:05（台北時間），`quantity_delta` 為 `-2.000`。 |
| 實際結果 | 員工甲建立進貨，送審後由管理者核准，再由員工甲領用 `2.000` 公斤。停用回 `200` 且 `is_active=false`。兩筆歷史查詢均回 `200`。進貨仍記載員工甲與 2026/11/06 10:00，領用異動仍記載員工甲、10:05 及 `-2.000` 公斤，時間換算為台北時間。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR02-06.png)<br>全套測試佐證：2026-12-08 新增測試並執行通過：停用後進貨單的 `created_by_name` 仍為員工甲、`created_at` 為 10:00；領用異動的 `operator_name` 仍為員工甲、`occurred_at` 為 10:05、`quantity_delta` 為 -2.000。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_employee_history_after_deactivation.py::test_deactivated_employee_still_named_on_receipt_and_transaction`。

#### TC-FR03-01：名稱、分類、單位、保存方式必填；安全量非負，未填為 0；重複名稱提示

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-01 |
| 需求編號 | FR-03 AC1 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 以管理者登入。分類「肉類」已啟用。<br>2. 基準食材資料為「雞胸肉」、肉類分類 ID、單位 `kg`、保存方式 `REFRIGERATED`。 |
| 測試步驟 | 1. 對基準資料分別省略 `name`、`category_id`、`unit`、`storage_method`，每次只省略一欄，呼叫 `POST /ingredients`。<br>2. 以基準資料加上 `safety_stock_quantity="-1.000"` 呼叫 `POST /ingredients`。<br>3. 以基準資料呼叫 `POST /ingredients`，省略 `safety_stock_quantity`。<br>4. 再次以同一基準資料呼叫 `POST /ingredients`。 |
| 預期結果 | 1. 各次回 422 `VALIDATION_ERROR`，錯誤欄位與省略欄位相同。<br>2. 回 422 `VALIDATION_ERROR`，錯誤欄位為 `safety_stock_quantity`。<br>3. 回 201，`safety_stock_quantity` 為 `"0.000"`。<br>4. 回 409 `DUPLICATE`，錯誤欄位為 `name`。 |
| 實際結果 | 逐一省略名稱、分類、單位、保存方式，及提交負安全量，均回 `422 VALIDATION_ERROR` 並指出對應欄位。省略安全量建立成功，回 `201` 與 `0.000`。同名再新增回 `409 DUPLICATE`，指出 `name`。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR03-01.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_created_at_and_decimal_default`、`test_duplicates_filters_and_pagination`、`test_invalid_quantities_are_not_truncated`、`test_required_fields_reject_missing_and_blank`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_master_data.py::test_required_fields_reject_missing_and_blank`、`::test_invalid_quantities_are_not_truncated`、`::test_duplicates_filters_and_pagination`、`unit/test_master_data_service.py::test_created_at_and_decimal_default`。現有重名測試以修改名稱觸發衝突，本個案步驟則從新增驗證。

#### TC-FR03-02：已有庫存或交易的食材不能刪除或更換單位

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-02 |
| 需求編號 | FR-03 AC2 |
| 優先級／層級 | P1／Int |
| 前置條件 | 1. 以管理者登入。雞胸肉的庫存單位為 `kg`，分別準備三種獨立資料：只有進貨草稿、已入庫且剩餘 `5.000` 公斤、已入庫且耗盡為 `0.000` 公斤。 |
| 測試步驟 | 1. 在每種資料下用 `PATCH /ingredients/{食材 ID}`，保留其餘欄位，將 `unit` 改為 `g`。<br>2. 在每種資料下用 `DELETE /ingredients/{食材 ID}` 刪除雞胸肉。<br>3. 查詢食材及引用它的進貨明細，已入庫情境再查對應批次。 |
| 預期結果 | 1. 三種情境皆回 409 `REFERENCED`。<br>2. 三種情境皆回 409 `REFERENCED`。<br>3. 食材仍存在，單位仍為 `kg`；進貨明細與既有批次仍保留對該食材的引用。 |
| 實際結果 | 有進貨草稿、有 `5.000` 公斤庫存、庫存已耗盡三種情境中，更換單位及刪除共六次均回 `409 REFERENCED`。食材仍為 `kg`，各進貨明細保留原食材 ID。兩筆已入庫批次仍保留原引用與 `5.000`／`0.000` 公斤餘量。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR03-02.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_batches_keep_references_after_deactivation`、`test_draft_item_blocks_unit_change_and_delete`、`test_foreign_key_maps_referenced_even_if_precheck_is_skipped`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_master_data.py::test_draft_item_blocks_unit_change_and_delete`、`::test_batches_keep_references_after_deactivation`、`::test_foreign_key_maps_referenced_even_if_precheck_is_skipped`。

#### TC-FR03-03：停用食材不能新增進貨；既有庫存仍可領用、報廢、查詢

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-03 |
| 需求編號 | FR-03 AC3 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 以管理者登入。雞胸肉在停用前已確認入庫，批次 A 到期日 2026/11/10、剩餘 `5.000` 公斤；批次 B 到期日 2026/11/05、剩餘 `2.000` 公斤。<br>2. 兩批的單價均為 `120.00`，測試日期為 2026/11/06；另有一張停用前建立、引用雞胸肉的進貨草稿。 |
| 測試步驟 | 1. 更新雞胸肉，將 `is_active` 設為 `false`，保留其他欄位。<br>2. 使用同一食材、原啟用供應商和位置建立新進貨草稿，數量 `1.000` 公斤，進貨日 2026/11/06、到期日 2026/11/10。<br>3. 查詢舊進貨草稿。<br>4. 在庫存總覽查詢雞胸肉，展開既有批次。<br>5. 依 FEFO 從批次 A 領用 `3.000` 公斤。<br>6. 對批次 B 登記報廢 `2.000` 公斤，原因為「過期」，確認報廢。 |
| 預期結果 | 1. 回 200，`is_active` 為 `false`。<br>2. 回 422 `VALIDATION_ERROR`，錯誤欄位為 `items.0.ingredient_id`，無新增草稿或批次。<br>3. 回 200，明細仍保留雞胸肉的 ID 與名稱。<br>4. 查得到停用的雞胸肉及兩個批次，批次剩餘量分別為 `5.000` 與 `2.000`。<br>5. 批次 A 的剩餘量為 `2.000`，新增一筆 `ISSUE` 異動，扣除 `3.000`。<br>6. 批次 B 的剩餘量為 `0.000`，新增一筆 `WASTE` 異動，原因為「過期」，損失金額 `240.00`。 |
| 實際結果 | 停用回 `200` 且 `is_active=false`。新進貨回 `422 VALIDATION_ERROR`，欄位為 `items.0.ingredient_id`，單據與批次筆數未增加。舊草稿與庫存仍查得到雞胸肉。批次 A 按 FEFO 領用 `3.000` 後剩 `2.000`，留下 `ISSUE -3.000`。批次 B 因過期報廢 `2.000` 後剩 `0.000`，留下 `WASTE -2.000`，損失金額為 `240.00`。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR03-03.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_all_waste_known_cost_and_inactive_ingredient_history`、`test_deactivated_references_display_but_reject_writes`、`test_inactive_ingredient_can_still_be_suggested_and_issued`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_deactivated_references_display_but_reject_writes`、`unit/test_issue_service.py::test_inactive_ingredient_can_still_be_suggested_and_issued`、`unit/test_waste.py::test_all_waste_known_cost_and_inactive_ingredient_history`。本次驗收已在獨立 PostgreSQL 17 資料庫執行停用、進貨、查詢、領用及報廢的 API 整合流程。

#### TC-FR03-04：有啟用食材的分類不可停用

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-04 |
| 需求編號 | FR-03 AC4 |
| 優先級／層級 | P2／Unit＋Int |
| 前置條件 | 1. 以管理者登入。有效分類「肉類」（代碼 `MEAT`）只有一項啟用食材「雞胸肉」。 |
| 測試步驟 | 1. 更新肉類分類，保留原代碼、名稱與說明，將 `is_active` 設為 `false`。<br>2. 查詢肉類分類。<br>3. 停用唯一引用該分類的雞胸肉。<br>4. 再次更新該分類，將 `is_active` 設為 `false`。 |
| 預期結果 | 1. 回 409 `REFERENCED`。<br>2. 仍顯示肉類分類為啟用。<br>3. 回 200，雞胸肉成為停用，仍保留原分類 ID。<br>4. 回 200，肉類分類成為停用。 |
| 實際結果 | 有啟用食材時，停用分類回 `409 REFERENCED`，重新查詢仍啟用。停用食材回 `200` 並保留原分類 ID；再次停用分類回 `200`，分類改為停用。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR03-04.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_category_and_ingredient_lifecycle`、`test_category_reference_protection`、`test_deactivation_waits_for_ingredient_assignment_then_rejects`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_master_data_service.py::test_category_reference_protection`、`int/test_master_data.py::test_category_and_ingredient_lifecycle`、`::test_deactivation_waits_for_ingredient_assignment_then_rejects`。

#### TC-FR03-05：數量超過三位小數時明確拒絕，不截斷

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR03-05 |
| 需求編號 | FR-03 A2、§5.1 |
| 優先級／層級 | P1／Unit＋Int |
| 前置條件 | 1. 以管理者登入，有效分類「肉類」已建立，尚未建立雞胸肉。 |
| 測試步驟 | 1. 呼叫 `POST /ingredients`，帶「雞胸肉」、肉類分類 ID、`unit="kg"`、`storage_method="REFRIGERATED"`、`safety_stock_quantity="1.0001"`。<br>2. 查詢是否已新增雞胸肉。<br>3. 以相同資料重新送出，安全庫存量改為 `"1.001"`。 |
| 預期結果 | 1. 回 422 `VALIDATION_ERROR`，錯誤欄位為 `safety_stock_quantity`。<br>2. 清單查無雞胸肉，沒有截成 `1.000` 的資料。<br>3. 回 201，回傳的安全庫存量為 `"1.001"`。 |
| 實際結果 | 安全量 `1.0001` 被拒，回 `422 VALIDATION_ERROR` 並指出 `safety_stock_quantity`，清單查無新食材。改送 `1.001` 後回 `201`，回傳 `1.001`。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR03-05.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_invalid_quantities_are_not_truncated`、`test_positive_quantity_rejects_non_canonical_input`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`unit/test_types.py::test_positive_quantity_rejects_non_canonical_input`、`int/test_master_data.py::test_invalid_quantities_are_not_truncated`

#### TC-FR04-01：供應商名稱必填，至少一種聯絡方式

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR04-01 |
| 需求編號 | FR-04 AC1 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. 以管理者登入。供應商清單初始為空。 |
| 測試步驟 | 1. 呼叫 `POST /suppliers`，只填電話 `02-12345678`，省略名稱。<br>2. 呼叫 `POST /suppliers`，名稱填「測試供應商」，省略三個聯絡欄位。<br>3. 分三次建立供應商，各有名稱，且分別只填 `contact_person="小王"`、`phone="02-12345678"` 或 `other_contact="分機 101"`。<br>4. 把只有電話的供應商改成三個聯絡欄位全為空白。<br>5. 重新查詢該供應商。 |
| 預期結果 | 1. 回 422 `VALIDATION_ERROR`，錯誤欄位為 `name`。<br>2. 回 422 `VALIDATION_ERROR`，錯誤欄位為 `contact_person`，提示至少填一種聯絡方式。<br>3. 三次皆回 201，保留輸入的聯絡資料，其餘聯絡欄位皆為 `null`。<br>4. 回 422 `VALIDATION_ERROR`，錯誤欄位為 `contact_person`。<br>5. 電話仍為 `02-12345678`。 |
| 實際結果 | 省略名稱回 `422` 並指出 `name`。未填聯絡資料或把三個聯絡欄位清空均回 `422 VALIDATION_ERROR`，指出 `contact_person`。只填聯絡人、電話或其他方式分別回 `201`，其餘欄位皆為 `null`。清空遭拒後原電話仍為 `02-12345678`。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR04-01.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_each_supplier_contact_method_is_sufficient_on_create_and_update`、`test_required_fields_reject_missing_and_blank`、`test_supplier_contacts_and_permissions`、`test_supplier_update_cannot_clear_all_contact_methods`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_master_data.py::test_required_fields_reject_missing_and_blank`、`::test_supplier_contacts_and_permissions`、`::test_each_supplier_contact_method_is_sufficient_on_create_and_update`、`::test_supplier_update_cannot_clear_all_contact_methods`。

#### TC-FR04-02：已有進貨紀錄的供應商刪除時回 409 REFERENCED

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR04-02 |
| 需求編號 | FR-04 AC2 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. 以管理者登入。供應商「鮮食供應商」存在，且有一張已確認、引用該供應商的進貨單。 |
| 測試步驟 | 1. 呼叫 `DELETE /suppliers/{供應商 ID}`。<br>2. 呼叫 `GET /suppliers`，以名稱查詢「鮮食供應商」。<br>3. 呼叫 `GET /goods-receipts/{進貨單 ID}`。 |
| 預期結果 | 1. 回 409 `REFERENCED`。<br>2. 仍可查到原供應商 ID 與名稱。<br>3. 回 200，進貨單仍有原供應商 ID 與 `supplier_name`。 |
| 實際結果 | 確認進貨後嘗試刪除供應商，回 `409 REFERENCED`。供應商清單仍可查到原 ID 與名稱，進貨明細也回 `200` 並保留相同供應商 ID 及名稱。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR04-02.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_draft_item_blocks_unit_change_and_delete`、`test_foreign_key_maps_referenced_even_if_precheck_is_skipped`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：**既有測試涵蓋部分情境。** `int/test_master_data.py::test_draft_item_blocks_unit_change_and_delete` 驗證有進貨草稿時刪除供應商回 409，`::test_foreign_key_maps_referenced_even_if_precheck_is_skipped` 驗證外鍵錯誤映射為 `REFERENCED`。已確認進貨單的 API 回應及刪除後查詢是本個案的補充驗收步驟。

#### TC-FR04-03：停用供應商不能用於新進貨，歷史單據仍可查詢

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR04-03 |
| 需求編號 | FR-04 AC3 |
| 優先級／層級 | P2／Int |
| 前置條件 | 1. 以管理者登入。供應商「鮮食供應商」停用前已有一張進貨草稿與一張已確認進貨單。<br>2. 兩張單均使用啟用食材「雞胸肉」及啟用位置「冷藏庫 A」，數量各 `1.000` 公斤。 |
| 測試步驟 | 1. 更新供應商，保留原名稱及聯絡資料，將 `is_active` 設為 `false`。<br>2. 呼叫 `GET /goods-receipts/options/suppliers`，使用預設篩選。<br>3. 用同一供應商、食材和位置建立一張新草稿，數量 `1.000` 公斤。<br>4. 呼叫 `POST /goods-receipts/{舊草稿 ID}/confirm`。<br>5. 呼叫 `GET /goods-receipts/{已確認單據 ID}`。 |
| 預期結果 | 1. 回 200，`is_active` 為 `false`。<br>2. 可選供應商清單排除該供應商。<br>3. 回 422 `VALIDATION_ERROR`，錯誤欄位為 `supplier_id`，無新增單據。<br>4. 回 422 `VALIDATION_ERROR`，錯誤欄位為 `supplier_id`，舊草稿未入庫。<br>5. 回 200，仍顯示原供應商 ID、名稱及數量 `1.000`。 |
| 實際結果 | 供應商停用回 `200` 且 `is_active=false`，進貨選項已排除該供應商。新增草稿及確認舊草稿均回 `422 VALIDATION_ERROR`，指出 `supplier_id`。單據及批次筆數未增加，舊草稿仍為 `DRAFT`；已確認單據回 `200`，保留原供應商資料及 `1.000` 公斤。 [實測截圖](evidence/fr01-fr04-20261208/TC-FR04-03.png)<br>全套測試佐證：對應的自動化測試全部通過（2026-12-08 全套重跑）：`test_deactivated_references_display_but_reject_writes`、`test_fr07_query_filters_pagination_and_historical_options`、`test_reference_options_paginate_search_and_exclude_inactive`。 |
| 通過與否 | 通過；執行者：Codex（代執行）；日期：2026/12/08<br>全套測試：通過；執行者：黃予岑；日期：2026-12-08 |

備註：對應自動化測試：`int/test_goods_receipts.py::test_reference_options_paginate_search_and_exclude_inactive`、`::test_deactivated_references_display_but_reject_writes`、`::test_fr07_query_filters_pagination_and_historical_options`。最後一步另外查核已確認單據的明細。

