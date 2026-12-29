# 2026-12-16 階梯補測紀錄

## 執行環境

| 項目 | 本輪設定 |
| --- | --- |
| 主機 | Windows 11 家用版 10.0.26300，Intel Core Ultra 5 228V（8 核心），系統可見記憶體 31.64 GiB |
| Docker | Engine 29.9.2，Compose v5.6.1，VM 8 CPU、15.44 GiB。直接用 Docker CLI 建立內部網路 `ff75`，未發布主機埠。主機另有開發用資料庫容器運行 |
| 服務 | 後端 `1599536`，Python 3.13.18，沿用本機 `foodflow-load_venv`，單一 Uvicorn 程序，PostgreSQL 17.11（`postgres:17-alpine`） |
| 負載 | `grafana/k6:1.6.1`，v1.6.1+dirty（2ac2bb560e-dirty，linux/amd64），與服務同一 Docker VM |
| 資料 | 空庫遷移至 0003，`APP_FIXED_NOW=2026-12-16T12:00:00+08:00`，`seed-load-test` 回報 500 項食材、5,000 批次、20,000 筆異動，初始庫存核對通過 |

## 重現方式

依[演練步驟](../../../../../scripts/load-test/README.md)建立獨立的資料庫、API 與帳號。為對齊 12/06 階梯，使用 `git show c49956d:scripts/load-test/nfr07.js` 取得腳本，保留 API 網路別名 `foodflow-load-api`。各場設 `LOAD_ACCEPTANCE=0`、`LOAD_THINK_SECONDS=1`，摘要分檔保存。

1. 第一次 smoke 在 API 就緒前登入遭拒（exit 107，未量測）。服務啟動後重設演練管理者密碼，重跑 `smoke`，2 VU、15 秒，[29 筆零失敗](smoke-2vu.json)。
2. 台北時間 15:06:44 啟動 `mixed`，75 VU、3 分鐘。60 VU 查詢、15 VU 領用，每筆 0.001 公斤。延續 smoke 資料。與 12/06 的差異包括起始異動累積量、測資日期與後端版本。
3. [資料庫採樣](activity.txt)約每 10 秒讀取一次 `pg_stat_activity`，排除採樣連線，按狀態與等待事件分組。欄位依序為 UTC、狀態、等待事件、連線數、最後 SQL 含 employee 的連線數、最長交易秒數、有阻擋者的連線數。採樣涵蓋準備期，判讀主場從 07:06:44 UTC 起算。SQL 字串比對僅供定位，無法單獨識別呼叫端。
4. 主場結束後以 `verify-stock` 核對庫存。從 API 日誌擷取 HTTP 500、`get_current_employee` 和 QueuePool 逾時行。相同例外可能重複輸出，失敗筆數採 k6 計數並以 HTTP 存取日誌交叉核對。

## 執行緒對照

主場後沿用資料庫，重設兩個壓測帳號密碼。將 [probe.py](probe.py) 放入 API 容器的 `/tmp`，在後端目錄依次執行以下命令。每次確認 `/health` 回 200，再把歷史腳本的 8000 改為該場埠號，跑 75 VU mixed 45 秒。每個埠由獨立的單一程序服務，兩場沒有同時施壓。

```sh
PYTHONPATH=/workspace/backend /venv/bin/python /tmp/probe.py 40 8040
PYTHONPATH=/workspace/backend /venv/bin/python /tmp/probe.py 80 8080
```

TSV 每輪採樣後等 2 秒。欄位依序為 UTC、AnyIO 同步工作上限、已借出名額、排隊工作數、借出的 SQLAlchemy 連線數、堆疊含 SQLAlchemy 連線池 `_do_get` 的執行緒數。最後一欄可能包含短暫取得連線的工作，需連續觀察。採樣本身有成本，兩場各跑一次，資料與快取延續，僅用來診斷。
