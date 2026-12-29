# 郭明儒 單元與併發測試結果

負責人　郭明儒（westgwa）

11 月 29 日執行基準為 `main` 的 `da012d3`。環境為 Windows、後端鎖定依賴及 Docker 的 PostgreSQL 17 測試資料庫。

| 執行範圍 | 結果 | 證據 |
| --- | --- | --- |
| 後端單元測試全套（11/29，da012d3） | 352 通過 | `uv run --locked pytest tests/unit -q` |
| 後端單元（12/07，093c5a1） | 352 通過 | pytest 最新快照，詳見 evidence/westgwa-20261207/pytest-output.txt |
| 後端 PostgreSQL 整合（12/07，093c5a1） | 474 通過，1 跳過 | PostgreSQL 17.11；跳過項目見執行輸出 |
| 郭明儒分工相關整合（12/07） | 36 通過，已算入整套整合 | 共用列鎖 15、盤點 7、報廢與報表 14；現行核准流程與 SRS 直接報廢分別判讀 |
| 前端報廢、盤點及報表（12/07，093c5a1） | 51 通過，6 個檔案 | 既有 50 項與 TC-FR17-01 元件補測 1 項 |
| 庫存列鎖與盤點整合（11/29 歷史選測） | 22 通過 | `tests/integration/test_concurrency.py`、`tests/integration/test_stocktake.py` |
| 異動與統計相關整合（11/29 歷史選測） | 7 通過 | 領用沖銷 1、儲位變更 1、日期邊界 1、報廢分布資料 1、篩選與分頁 3 |
| FR-15 直接報廢驗收 | 阻擋 | D-1 待審核流程仍在，現行單元測試結果僅證明現有行為 |
| TC-FR17-01 | 通過 | 12/07 PostgreSQL API 補測 1 項，前端顯示補測 1 項。涵蓋五種篩選、分頁、時間、操作者、來源、增減／前後量、原因及非 FEFO。 |

11 月 29 日的 29 項為歷史選測。12 月 7 日在兩個臨時 PostgreSQL 測試庫分別複驗完整套件與 TC-FR17-01 API。後端單元 352 項通過，PostgreSQL 17 整合 474 項通過、1 項跳過。報廢分布整合測試讀取既有報廢事件，用於驗證 FR-18 的統計結果。

## TC-FR16-02 盤點併發及過期預覽

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR16-02 |
| 需求編號 | FR-16 AC2、NFR-02 |
| 優先級／層級 | P0／Int |
| 前置條件 | 1. 批次帳面量 10.000，預覽盤點實際量 7.000。<br>2. 使用獨立 PostgreSQL 連線。 |
| 測試步驟 | 1. 兩條連線先讀取 10.000，經同步閘門同時確認原預覽。<br>2. 另以新資料使庫存由 10.000 改為 9.000 再改回 10.000，提交改量前的預覽。<br>3. 另預覽兩批各 10.000，改第二批至 9.000，確認整組。 |
| 預期結果 | 1. 一次成功、一次 `STALE_QUANTITY`，最終 7.000，僅一筆盤點異動。<br>2. 舊預覽回 `STALE_QUANTITY`，仍為 10.000，僅保留外部的兩筆調整。<br>3. 確認回 `STALE_QUANTITY`，第一批保持 10.000、第二批 9.000，僅有外部一筆調整。 |
| 實際結果 | 三個整合測試於 11/29 及 12/07 均通過，盤點併發與同量改回案例的 `verify-stock` 回傳 0。 |
| 通過與否 | 通過，2026-12-07 於最新快照重跑。 |

證據為 `test_stocktake.py::test_concurrent_same_preview_only_one_confirmation`、`::test_aba_rejected_even_with_preloaded_quantity`、`::test_second_stale_line_does_not_apply_first`。

## TC-FR15-09 同批次併發報廢

| 欄位 | 內容 |
| --- | --- |
| 個案編號 | TC-FR15-09 |
| 需求編號 | FR-15、NFR-02 |
| 優先級／層級 | P0／Int |
| 前置條件 | D-1 修正已合併。批次剩餘 2.000，兩條獨立連線均預讀 2.000。 |
| 測試步驟 | 1. 以不同冪等鍵同時確認同一批次的 2.000 報廢。<br>2. 以新批次重測，改用相同鍵及相同請求內容。 |
| 預期結果 | 1. 一筆成功，另一筆 `INSUFFICIENT_STOCK` 且回最新量 0.000。<br>2. 同鍵回傳同一筆紀錄。兩次情境各只寫一筆，剩餘 0.000，庫存校驗通過。 |
| 實際結果 | 093c5a1 仍有待審核流程，兩種直接報廢確認情境維持 D-1 阻擋。 |
| 通過與否 | 阻擋，未執行 FR-15 驗收。 |

既有測試入口為 `test_waste_reports.py::test_concurrent_waste_with_preloaded_stale_batch`。D-1 合併後應以確認端點驗證。

## 共用庫存列鎖結果

`test_concurrency.py` 的四種列鎖情境共 15 項參數化測試，於 2026-12-07 在 PostgreSQL 17.11 全數通過。競爭領用各 7.000 時，庫存 10.000 只允許一筆扣減，敗方收到庫存不足，剩餘 3.000。等待列鎖期間被扣至零的批次不再出現在可扣減結果。四案的 `verify-stock` 均回傳 0。


## 基準與限制

- 最新單元測試快照為 093c5a11d2e8a37ed2ab1b34460ee337d17258bf，使用 Windows 與 Python 3.13。
- 12 月 7 日於最新快照執行報廢、盤點與報表共六個測試檔。報廢元件測試涵蓋現行待審流程的斷言。
- TC-FR17-01 補測使用兩筆可區分的領用紀錄。API 明細回傳非 FEFO、原因及 8.000 → 7.000（-1.000），前端確認台北時間、操作者、來源連結、數量、原因與非 FEFO 標記皆可見。
- FR-15 正式驗收仍依 D-1 阻擋。依 12 月 6 日壓測報告，當次未送出直接報廢請求。

## 2026-12-07 交付複驗

| 層級 | 結果 | 證據 |
| --- | --- | --- |
| 後端單元 | 352 項通過 | [pytest JUnit](evidence/westgwa-20261207/pytest-closeout-junit.xml) |
| PostgreSQL 17.11 整合 | 475 項通過，1 項因 D-1 跳過 | [pytest 輸出](evidence/westgwa-20261207/pytest-closeout-output.txt) |
| 郭明儒分工相關整合 | 37 項通過，已計入 475；原 36 項加正式納入套件的 TC-FR17-01 | [FR-17 API 測試](../../../backend/tests/integration/test_fr17_acceptance.py) |
| 前端 Vitest 全套 | 321 項通過，含報表欄位與非 FEFO 標記 | [Vitest 結果](evidence/westgwa-20261207/vitest-closeout.json) |

FR-17 查詢驗證了來源單號、來源明細及操作者等欄位與資料庫中對應紀錄相符。前端元件測試另核對台北時間、來源連結、操作者、增減量、前後量、原因與非 FEFO 標記。API 和元件各自執行，跨瀏覽器串接驗證沿用參章的實際範圍。

重跑 API 時，在 backend 目錄使用 uv run pytest tests/integration/test_fr17_acceptance.py 並設定獨立的 TEST_DATABASE_URL，資料庫名稱須以 _test 結尾。重跑元件時，在 frontend 目錄使用 npm test -- --run src/features/reports/transaction-table.test.tsx。
