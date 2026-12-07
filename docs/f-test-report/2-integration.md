<!-- F 文件 貳｜負責人：田珈榕｜截止：12/7 -->

# 貳、整合測試計畫

## 一、整合測試計畫

<!-- 田珈榕：照下面的小標寫，每段幾句話即可 -->

### （一）測試目標

驗證進貨、庫存帳本、領用、預警、報廢、盤點與統計之間的資料傳遞與交易邊界。檢查草稿不改庫存、已確認交易更新正確批次、預警依可用量即時變化，並可由異動追查來源、操作者與前後量。介面與併發個案以真實 PostgreSQL 執行；E2E 畫面流程另見本 F 文件參章。

### （二）測試範圍

依 B 文件泳道圖（[b-analysis-sections-3-5.md](../b-analysis-sections-3-5.md) 第三章、[b-swimlane-diagrams.md](../b-swimlane-diagrams.md)）的四段主要流程，各寫一個整合測試：

| 編號 | 流程 | 串接的模組 | 對應需求 |
| --- | --- | --- | --- |
| IT-01 | 進貨入庫 | `goods_receipt` → `inventory`（StockLedger）→ `alerts` | FR-06、FR-08、FR-09、FR-12 |
| IT-02 | FEFO 領用 | `issue` → `inventory`（StockLedger）→ `alerts`、`reports` | FR-10、FR-11、FR-13、FR-17 |
| IT-03 | 預警到報廢 | `alerts` → `waste` → `inventory`（StockLedger）→ `reports` | FR-12、FR-14、FR-15、FR-18 |
| IT-04 | 盤點調整 | `stocktake` → `inventory`（StockLedger）→ `reports` | FR-16、FR-17、§4.1 |

模組之間的介面另有自動化測試（見「三、自動化測試」）。

### （三）測試環境

本機安裝 Docker Desktop、PostgreSQL 17（Compose）、Python 3.13、uv、Node.js 24、npm 與 Playwright Chromium。複製專案根目錄 `.env.example` 為 `.env`，將 `DATABASE_URL` 與 `TEST_DATABASE_URL` 設為專用且名稱以 `_test` 結尾的資料庫；先執行 `docker compose up -d db`。資料庫版本由 `uv run alembic upgrade head` 初始化，不能以 SQLite 或 `create_all` 取代。API 以 `APP_FIXED_NOW` 固定日期，前端由 Vite proxy 導向本機 API；Playwright 螢幕錄影存於 `frontend/test-results/`。原章於 12/02 使用 PostgreSQL 執行 E2E。12/07 改以最新快照在專用 PostgreSQL 17.11 測試庫重跑 pytest 整合，執行摘要見表後。

### （四）整合策略

採由下而上的核心整合策略：先以 PostgreSQL fixture 與 StockLedger 驗證批次數量、異動及回滾，再串接進貨、領用、報廢、盤點和查詢模組；API 個案再驗證路由、權限、錯誤回應與預警更新。Alembic 於每次 pytest 整合測試工作階段遷移一次。fixture 在每案前後清除測試資料（含帳號），保留預警設定的預設列並重設預警天數。依序操作的 IT-01～IT-04 是人工流程演示，共用一組連續資料，不可在每段間重設。報廢待審核流程尚未依 D-1 移除，IT-03 的報廢、報廢統計與其後依賴結果標為阻擋。

## 二、整合測試

四個測試共用 SRS 第 9 節的資料，依 IT-01 → IT-04 的順序接著做，不重置資料：

- 雞胸肉：單位公斤、冷藏、安全庫存量 10.000；預警天數 3。
- 位置：冷藏庫 A。
- 帳號：一名管理者、一名一般員工。

### IT-01：進貨入庫

| 欄位 | 內容 |
| --- | --- |
| 對應需求 | FR-06、FR-08、FR-09、FR-12 |
| 說明影片 | 尚未錄製；人工演示 IT-01 後補影片連結。 |
| 前置條件 | 1. `APP_FIXED_NOW=2026-10-31T10:00:00+08:00`。<br>2. 雞胸肉沒有任何批次。<br>3. 以一般員工登入。 |
| 測試步驟 | 1. 建立進貨草稿：供應商任選、進貨日期 10/31；明細 A：5.000 公斤、單價 120、到期 11/01、冷藏庫 A；明細 B：8.000 公斤、單價 115、到期 11/07、冷藏庫 A。<br>2. 儲存草稿後查看庫存總覽。<br>3. 確認入庫。<br>4. 查看庫存總覽與雞胸肉的批次清單。<br>5. 從批次 A 點進來源進貨單。<br>6. 查看預警首頁。 |
| 預期結果 | 1. 草稿建立成功。<br>2. 雞胸肉實體量與可用量仍為 0.000（草稿不加庫存）。<br>3. 確認成功，產生兩個批次。<br>4. 實體量與可用量 13.000；批次 A 5.000（即期）、批次 B 8.000（正常），各有一筆進貨異動。<br>5. 顯示原進貨單、明細與供應商。<br>6. 批次 A 列在即期，剩餘 1 天；沒有低庫存提醒。 |
| 測試結果 | 人工演示未取得逐步結果。12/02 TC-SM-02 有管理者進貨流程的自動化證據，實際範圍見參章。 |

### IT-02：FEFO 領用

| 欄位 | 內容 |
| --- | --- |
| 對應需求 | FR-10、FR-11、FR-13、FR-17 |
| 說明影片 | 尚未錄製；人工演示 IT-02 後補影片連結。 |
| 前置條件 | 1. 接續 IT-01，系統日期仍為 10/31。<br>2. 以一般員工登入。 |
| 測試步驟 | 1. 進入領用，選雞胸肉，需求量 3。<br>2. 依建議確認領用。<br>3. 再領用 1，改選批次 B，原因填「先用大包裝」。<br>4. 嘗試從批次 A 領用 3。<br>5. 查看預警首頁。<br>6. 查詢今天的庫存異動。 |
| 預期結果 | 1. 建議從批次 A 領 3.000。<br>2. 成功，A 剩 2.000、B 剩 8.000。<br>3. 成功，B 剩 7.000，該筆標記為非 FEFO 並保留原因。<br>4. 被拒，顯示 A 目前剩 2.000；庫存不變。<br>5. 雞胸肉出現低庫存：可用量 9.000、安全量 10.000、缺口 1.000。<br>6. 兩筆進貨、兩筆領用異動，含操作者、前後量與非 FEFO 標記。 |
| 測試結果 | 人工演示未取得逐步結果。12/02 TC-SM-01 已執行 FEFO 與改批次部分，實際範圍見參章。 |

### IT-03：預警到報廢

> 報廢步驟要等報廢待審核流程移除（[QA 測試設計 D-1](../../_bmad-output/test-artifacts/test-design-qa.md#已決定事項小組-2026-11-23-確認)）後才能通過；修正前執行，結果記為「阻擋」。

| 欄位 | 內容 |
| --- | --- |
| 對應需求 | FR-12、FR-14、FR-15、FR-18 |
| 說明影片 | D-1 阻擋：不可將報廢段錄影標為通過；解除後人工演示再補影片連結。 |
| 前置條件 | 1. 接續 IT-02，系統日期改為 `APP_FIXED_NOW=2026-11-02T10:00:00+08:00`。<br>2. 以一般員工登入。 |
| 測試步驟 | 1. 查看預警首頁。<br>2. 對批次 A 按「全數報廢」，原因保留預設「過期」，送出。<br>3. 再查看預警首頁。<br>4. 以管理者登入，查看 11/02 的報廢分布。<br>5. 查詢 10/31～11/02 的期間庫存統計。 |
| 預期結果 | 1. 批次 A 列在過期，剩餘 2.000，沒有領用連結；實體量 9.000、可用量 7.000。<br>2. 報廢成功，A 剩 0.000。<br>3. 批次 A 不再出現在預警。<br>4. 雞胸肉報廢 2.000 公斤，損失金額 240.00 元，可展開明細。<br>5. 期初 0 ＋ 進貨 13 － 領用 4 － 報廢 2 ＋ 調整 0 ＝ 期末 7。 |
| 測試結果 | **阻擋（D-1）**：待審核流程尚未移除；批次預警步驟可執行，報廢及其依賴的報表步驟未執行。 |

### IT-04：盤點調整

| 欄位 | 內容 |
| --- | --- |
| 對應需求 | FR-16、FR-17、§4.1 |
| 說明影片 | 尚未錄製；人工演示 IT-04 後補影片連結。 |
| 前置條件 | 1. 接續 IT-03，系統日期 11/02；批次 B 剩 7.000。<br>2. 準備一般員工與管理者兩個帳號。 |
| 測試步驟 | 1. 以一般員工嘗試進入盤點。<br>2. 以管理者預覽批次 B，實際量輸入 6，原因「月底盤點」。<br>3. 另開視窗以員工身分從 B 領用 1。<br>4. 回到第 2 步的預覽按確認。<br>5. 重新預覽 B，實際量輸入 5，確認。<br>6. 查詢批次 B 的異動。 |
| 預期結果 | 1. 被拒（沒有權限）。<br>2. 顯示帳面量 7.000、差額 -1.000。<br>3. 領用成功，B 剩 6.000。<br>4. 被拒，提示庫存已變更、要重新核對。<br>5. 成功，差額 -1.000，B 剩 5.000。<br>6. 有一筆調整異動：前量 6.000、後量 5.000，原因「月底盤點」，操作者為管理者。 |
| 測試結果 | 人工演示未取得逐步結果。連續流程的 IT-03 報廢仍阻擋。獨立盤點與過期預覽由 TC-FR16-02 的 PostgreSQL 測試驗證。 |

## 三、自動化測試

模組介面與併發情境由真實 PostgreSQL 自動化測試涵蓋。現有 pytest 整合測試由既有 CI 工作執行；TC-FR13-03 非報廢路徑已在 12/07 複驗通過，D-1 報廢路徑跳過。TC-FR15-09 與 TC-FR13-03 的報廢轉換等待 D-1 修正後執行；修正前狀態為「阻擋」，不記為失敗或通過。

| 個案編號 | 需求編號 | 優先級 | 層級 | 測試內容 | 對應自動化測試 |
| --- | --- | --- | --- | --- | --- |
| TC-FR02-03 | FR-02 AC1 | P0 | Int | 兩名管理者同時互相停用，至少留一名 | `int/test_auth_management.py::test_concurrent_mutual_changes_keep_an_admin_and_rollback` |
| TC-FR05-06 | FR-05 A3、NFR-02 | P1 | Int | 對向換位置（A→B、B→A）不死結；同批次併發換位置以最後一次為準 | `int/test_batch_relocation.py::test_concurrent_swap_between_two_locations_does_not_deadlock`、`::test_concurrent_move_of_same_batch_uses_latest_location` |
| TC-FR06-05 | FR-06 AC4、§5.5 | P0 | Int | 重複按確認（含兩人同時確認）不重複入庫 | `int/test_goods_receipts.py::test_simultaneous_confirmation_with_stale_prelock_reads`、`int/test_stock_ledger_contract.py::test_same_item_cannot_be_received_twice` |
| TC-NFR06-09 | NFR-06、NFR-03 | P1 | Int | `verify-stock` 能偵測剩餘量不符、最後一筆 `quantity_after` 不符、報廢異動缺紀錄 | `int/test_verify_stock.py` 6 案 |
| TC-FR07-05 | FR-07 AC3、NFR-02 | P0 | Int | 沖銷與領用同時發生時序列化，不產生負庫存 | `int/test_goods_receipts.py::test_fr07_reverse_and_deduct_serialize_and_refresh_stale_batch`、`::test_fr07_simultaneous_reverse_with_stale_reads` |
| TC-FR11-03 | FR-11 AC3、NFR-02 | P0 | Int | 兩個連線同時扣同一批次不超領（列鎖層） | **`int/test_concurrency.py`** 4 案：`test_second_connection_is_blocked_and_cannot_over_deduct`、`test_read_before_lock_still_sees_the_value_after_the_lock`、`test_batch_emptied_while_waiting_is_not_in_the_lock_result`、`test_free_running_race_has_exactly_one_winner`；結尾都跑 verify-stock |
| TC-FR11-04 | FR-11 AC3 | P0 | Int | HTTP 層兩人各領 4、剩 6：一人成功，失敗者收到最新可用量 | `int/test_issues.py::test_two_people_issuing_four_from_six_cannot_oversell` |
| TC-FR13-03 | FR-13 AC3 | P1 | Int | 進貨、領用、報廢、盤點後提醒同步更新；補貨後高於安全量即解除 | **新增**：每次操作後呼叫 `GET /alerts` 檢查 `LOW_STOCK` 出現或消失；可與 TC-SM-01 共用資料 |
| TC-FR15-09 | FR-15、NFR-02 | P0 | Int | 兩人同時報廢同一批次，不產生負庫存 | `int/test_waste_reports.py::test_concurrent_waste_with_preloaded_stale_batch` |
| TC-FR16-02 | FR-16 AC2 | P0 | Int | 預覽後庫存被改（含改回同值），舊確認被拒並要求重新核對 | `int/test_stocktake.py::test_aba_rejected_even_with_preloaded_quantity`、`::test_concurrent_same_preview_only_one_confirmation`、`::test_second_stale_line_does_not_apply_first` |

### 自動化個案執行表

| 個案 | 前置資料 | 操作與主要斷言 | 自動化測試 | 結果 |
| --- | --- | --- | --- | --- |
| **TC-FR02-03**（P0／Int） | 兩名有效管理者；真實 PostgreSQL | 兩個連線同時互相停用；交易鎖與回滾後至少保留一名有效管理者，資料庫一致。 | [`test_concurrent_mutual_changes_keep_an_admin_and_rollback`](../../backend/tests/integration/test_auth_management.py) | 12/07 PostgreSQL 自動化測試通過。 |
| **TC-FR05-06**（P1／Int） | 兩個有效儲存位置與批次 | 並行互換位置不死結；同一批次並行移位以最後完成的有效位置為準，數量不變且有位置變更歷程。 | [`test_concurrent_swap_between_two_locations_does_not_deadlock`](../../backend/tests/integration/test_batch_relocation.py)、[`test_concurrent_move_of_same_batch_uses_latest_location`](../../backend/tests/integration/test_batch_relocation.py) | 12/07 PostgreSQL 自動化測試通過。 |
| **TC-FR06-05**（P0／Int） | 已儲存進貨草稿，兩位員工及同一確認請求 | 同一請求重送及兩人同時確認；確認只建立一次批次及進貨異動，整張單全成或全不生效。 | [`test_simultaneous_confirmation_with_stale_prelock_reads`](../../backend/tests/integration/test_goods_receipts.py)、[`test_same_item_cannot_be_received_twice`](../../backend/tests/integration/test_stock_ledger_contract.py) | 12/07 PostgreSQL 自動化測試通過。 |
| **TC-NFR06-09**（P1／Int） | 正常批次帳本與可控異常資料 | `verify-stock` 分別發現剩餘量不符、末筆 `quantity_after` 不符及缺少報廢紀錄，合法資料 exit 0、異常 exit 非 0。 | [`test_verify_stock.py`](../../backend/tests/integration/test_verify_stock.py)（6 案） | 12/07 PostgreSQL 自動化測試通過。 |
| **TC-FR07-05**（P0／Int） | 已確認進貨與其批次；沖銷及領用並行 | 沖銷與扣庫存交易序列化；不產生負庫存，過期／已變更批次以最新狀態判斷。 | [`test_fr07_reverse_and_deduct_serialize_and_refresh_stale_batch`](../../backend/tests/integration/test_goods_receipts.py)、[`test_fr07_simultaneous_reverse_with_stale_reads`](../../backend/tests/integration/test_goods_receipts.py) | 12/07 PostgreSQL 自動化測試通過。 |
| **TC-FR11-03**（P0／Int） | 同一批次可用量 10，兩個獨立連線 | 並行各扣 7；通常僅一筆成功且剩 3，等待期間歸零情境則將該批次排除；每個情境後 `verify-stock` 通過。 | [`test_concurrency.py`](../../backend/tests/integration/test_concurrency.py)（四種情境共 15 項：鎖等待、鎖前讀值、等待期間批次耗盡、自由競速） | 12/07 PostgreSQL 自動化測試通過。 |
| **TC-FR11-04**（P0／Int） | HTTP API、兩位員工；一批剩餘 6 | 兩人各領 4；一人成功，另一人收到最新可用量，庫存不低於 0。 | [`test_two_people_issuing_four_from_six_cannot_oversell`](../../backend/tests/integration/test_issues.py) | 12/07 PostgreSQL 自動化測試通過。 |
| **TC-FR13-03**（P1／Int） | 食材安全量 10；批次可經進貨、領用與盤點調整 | 每次交易後呼叫 `GET /api/v1/alerts`：進貨 13 無低庫存；領用至 10 觸發；盤點至 9 保持；補貨至 11 解除。報廢後轉換另列 D-1 阻擋，不以現行待審核流程代替 SRS 驗收。 | [`test_tc_fr13_03_alerts_refresh_after_receipt_issue_and_stocktake`](../../backend/tests/integration/test_alerts.py)；[`test_tc_fr13_03_waste_alert_transition_blocked_by_d1`](../../backend/tests/integration/test_alerts.py) | 12/07：非報廢路徑通過，直接報廢步驟依 D-1 跳過。 |
| **TC-FR15-09**（P0／Int） | 同一有效批次剩餘量足夠，兩位員工並行報廢 | 同時報廢同一批次；只允許有效扣除，不得負庫存，報廢紀錄與帳本相符。 | [`test_concurrent_waste_with_preloaded_stale_batch`](../../backend/tests/integration/test_waste_reports.py) | **阻擋（D-1）**：報廢待審核流程尚未移除，依測試設計不得執行。 |
| **TC-FR16-02**（P0／Int） | 管理者建立盤點預覽；其他交易可變更同批次 | 預覽後庫存變更（含 ABA 回到原值）時拒絕舊確認並要求重核；多行操作不部分套用。 | [`test_aba_rejected_even_with_preloaded_quantity`](../../backend/tests/integration/test_stocktake.py)、[`test_concurrent_same_preview_only_one_confirmation`](../../backend/tests/integration/test_stocktake.py)、[`test_second_stale_line_does_not_apply_first`](../../backend/tests/integration/test_stocktake.py) | 12/07 PostgreSQL 自動化測試通過。 |

**12/07 執行環境紀錄：** 093c5a1，Windows／Python 3.13／隔離 PostgreSQL 17.11。後端單元 352 項通過，PostgreSQL 17 整合 474 項通過、1 項跳過。D-1 直接報廢維持阻擋。見 [執行輸出](evidence/westgwa-20261207/pytest-output.txt)與 [JUnit 報告](evidence/westgwa-20261207/pytest-junit.xml)。

**交付複驗（2026-12-07）：** 475 項 PostgreSQL 整合測試通過、1 項因 D-1 跳過。含正式納入套件的 TC-FR17-01。見 [JUnit](evidence/westgwa-20261207/pytest-closeout-junit.xml) 與 [測試輸出](evidence/westgwa-20261207/pytest-closeout-output.txt)。
