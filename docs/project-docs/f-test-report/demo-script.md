# FoodFlow Demo 初始化與主持人講稿

本流程使用 `seed-demo` 的既有跨模組資料，固定日期為 2026/10/31 10:00（Asia/Taipei）。範例雞胸肉安全量為 10 公斤，兩批分別為 5 公斤／120 元／11/01 到期、8 公斤／115 元／11/07 到期，位置皆為冷藏庫 A。其他食材同時提供過期、今日到期、即期、正常與低庫存畫面。

## 前置準備

1. 安裝 Docker Desktop、Python 3.13、uv、Node.js 24、npm 與 Playwright Chromium。
2. 複製專案根目錄 `.env.example` 為 `.env`，啟動專用 PostgreSQL；建立或指定名稱以 `_test` 結尾的資料庫。
3. 在 `.env` 設定 `TEST_DATABASE_URL` 指向該隔離資料庫。初始化腳本會以它覆寫 `DATABASE_URL`，並在任何遷移或重設前檢查資料庫名稱；名稱不是 `_test` 時立即停止。
4. 若尚未有可登入的管理者，在 `backend/` 執行 `uv run python -m app.cli create-admin`，依提示建立管理者帳號與密碼。此帳號及預警設定會被 `seed-demo --reset` 保留。
5. 對需要員工權限的示範，先以管理者進入「員工帳號」建立一個一般員工帳號。`seed-demo` 產生的 `demo-seed` 是停用的稽核操作者，不可登入。

## 初始化命令

在專案根目錄執行：

```powershell
./scripts/demo/seed-demo.ps1
```

首次初始化會執行 Alembic 並呼叫 `seed-demo`。若資料庫已有營運資料，CLI 會保留資料並提示使用 `--reset`。要清除目前 `_test` 資料並重建示範資料時，明確執行：

```powershell
./scripts/demo/seed-demo.ps1 -Reset
```

若需同一個腳本重現其他時點，可傳入 `-FixedNow "2026-11-02T10:00:00+08:00"`。此命令會重建日期相對的示範批次；它不會切換已啟動後端的時鐘，服務需在環境變數設定完成後重新啟動。

## 主持人逐步講稿

1. **登入與角色**：「管理者維護主檔與權限；員工負責日常進貨、領用及報廢。先確認本次使用的帳號角色。」
2. **預警首頁**：「首頁依過期、今日到期、即期、低庫存排序。先看雞胸肉批次 A：10/31 距到期日一天，屬即期。」
3. **庫存總覽與批次**：「雞胸肉有 13 公斤實體量與可用量；安全量 10 公斤，因此目前不觸發低庫存。展開批次可追查進貨來源、單價、位置及效期。」
4. **FEFO 領用**：「需求 3 公斤時，系統建議先領批次 A。改領 B 要填原因，異動會標成非 FEFO；超過 A 剩餘量的操作會被拒絕。」
5. **盤點與報表**：「管理者可預覽批次帳面量與實際量的差額，確認後新增調整異動；異動與期初期末統計可追溯前後量及操作者。」
6. **報廢示範**：「報廢確認後會立即扣除核對數量，建立報廢紀錄與 WASTE 異動，並更新過期及低庫存預警。請以 11/02 時點示範過期批次的一鍵報廢；本次修正後示範尚待 E2E 環境恢復後錄影驗收。」

## Playwright 執行

先在隔離測試資料庫建立一名管理者與一名一般員工，再設定 `FOODFLOW_E2E_ADMIN_USERNAME`、`FOODFLOW_E2E_ADMIN_PASSWORD`、`FOODFLOW_E2E_STAFF_USERNAME`、`FOODFLOW_E2E_STAFF_PASSWORD` 環境變數。在 `frontend/` 執行 `npm run test:e2e:install`（首次）與 `npm run test:e2e`。E2E 命令會再次檢查 `TEST_DATABASE_URL` 的 `_test` 後綴、套用 Alembic、以固定日期重建示範資料，依序重啟 API 並設定 10/31、11/01、11/02 系統日期，最後再重設資料執行 TC-SM-02。影片分階段保存在 `frontend/test-results/<phase>/`；HTML 報告位於 `frontend/playwright-report/<phase>/`。不得對開發或正式資料庫執行帶 `--reset` 的命令。
