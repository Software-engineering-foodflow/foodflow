---
title: '報廢確認即扣庫存'
type: 'feature'
created: '2026-12-08'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
baseline_commit: 093c5a11d2e8a37ed2ab1b34460ee337d17258bf
context:
  - '{project-root}/AGENTS.md'
  - '{project-root}/docs/srs.md'
  - '{project-root}/_bmad-output/test-artifacts/test-design-architecture.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** 報廢須管理者核准才扣庫存，違反 D-1 與 SRS FR-15。

**Approach:** 確認時以單一交易透過 StockLedger 扣量並建立 WasteRecord；移除報廢審核操作，保留舊資料、鎖定、來源檢核及防重送。

**Boundaries & Constraints**

**Always:** 不改 SRS；帳本與紀錄原子提交；記錄操作者、時間、原因、金額；鎖定後驗量；同鍵重送不重扣，不同內容回 409；庫存寫入只用 StockLedger。

**Never:** 不改進貨／沖銷審核；不自動執行或核准舊申請；不刪除 `waste_request` 表或資料；不對開發／正式資料庫 reset 或 seed。

**Legacy applications:** 保留舊申請清單與唯讀 API；標明 PENDING 是未扣庫存的舊申請且不可再核准／駁回。

## I/O & Edge-Case Matrix

| 情境 | 輸入／狀態 | 預期 | 錯誤處理 |
| --- | --- | --- | --- |
| 報廢 | 有效批次、數量、原因 | 立即扣量並記錄；Staff 隱藏成本 | 無 |
| 全數報廢 | 剩餘量快照 | 歸零，預警消失 | 過期快照不扣量，回最新量 |
| 重送 | 同鍵重送 | 同內容回原紀錄 | 不同內容回 409 |
| 來源失效／寫入失敗 | 沖銷來源或寫入中斷 | 全部回滾 | 不留部分資料 |

</frozen-after-approval>

## Code Map

- `backend/app/modules/waste/`：create 原子扣量；重用 StockLedger；route/schema 移除審核寫入。
- `backend/app/db/models/waste.py`、`backend/alembic/versions/20261113_0002_waste_request.py`：保留申請歷史；migration 禁止刪表。
- `backend/tests/{unit/test_waste.py,integration/test_waste_reports.py,integration/test_alerts.py}`：覆蓋即時扣量、回滾、冪等、競態與預警。
- `frontend/src/features/{waste,alerts}/`、`frontend/e2e/integration.spec.ts`、`frontend/src/shared/api/schema.d.ts`：移除審核動作、解除 E2E skip、重產 API 型別。
- `docs/project-docs/f-test-report/`、`docs/project-docs/b-data-model.md`、`_bmad-output/test-artifacts/`：更新 D-1 狀態與實際結果。

## Tasks & Acceptance

**Execution:**
- [x] `backend/app/modules/waste/` -- 移除審核寫入，直接扣量且保留舊資料。
- [x] `backend/tests/` -- 更新交易、防重送、併發、預警案例；單元測試已執行，整合測試待 PostgreSQL 可用後執行。
- [x] `frontend/src/features/{waste,alerts}/`, `frontend/e2e/`, `frontend/src/shared/api/schema.d.ts` -- 移除審核 UI、解除 E2E skip、更新型別。
- [x] `docs/project-docs/f-test-report/`, `docs/project-docs/b-data-model.md`, `_bmad-output/test-artifacts/` -- 更新規則及實際驗證狀態。

**Acceptance Criteria:**
- Given 有效批次，when 員工確認報廢，then 同交易扣量並建立帶操作人的 WASTE 異動與紀錄。
- Given 併發量超過庫存，when 兩筆報廢競爭，then 庫存不為負且失敗操作無部分資料。
- Given 同一冪等鍵重送，when 內容相同／不同，then 回原紀錄／409且不重扣。
- Given 過期批次全數報廢成功，when 重查預警，then 批次消失，E2E 報廢步驟通過。
- Given 舊申請資料，when 上新版，then 不自動執行、修改或刪除。

## Implementation Notes

已實作。舊申請清單與 GET API 僅作唯讀歷史；PENDING 明示不會扣庫存且不可處理。移除了 repository 的申請寫入方法，沒有新增或刪除資料表 migration。

## Verification

**Commands:**
- 後端（`backend/`）：全體 unit 測試 352 passed；`test_waste.py` 與 `test_api_conventions.py` 55 passed；Ruff 通過。`test_waste_reports.py`、`test_alerts.py` 共 19 案因連線 `127.0.0.1:5432/foodflow_test` 逾時，在 fixture 前未執行。
- 前端（`frontend/`）：Vitest 317 passed；lint、typecheck、build 通過。Build 有既存的 bundle size 提示。
- E2E（`frontend/`）：尚未執行。Docker Desktop Linux engine pipe 不存在，無法啟動隔離 PostgreSQL；修正後報廢步驟與影片仍待執行。

## Review Triage Log

- **medium / patch** — Blind Hunter 指出 E2E 步驟 7 對過期預警列找 link，但該操作是按鈕；已改為點擊「全數報廢」按鈕並直接操作快照對話框。
- **medium / patch** — Blind Hunter 指出期末庫存預期 6 與進貨 13、領用 8、報廢 2、盤虧 1 不符；已將 E2E 期末預期修正為 2。
- **medium / patch** — Blind Hunter 指出預警轉換測試只呼叫 service 而未走 GET API；已改以 POST 報廢後呼叫 `/api/v1/alerts` 並驗證低庫存量。
- **low / patch** — Blind Hunter 指出刪除舊報表測試後 PENDING／REJECTED 申請不入報廢報表未再覆蓋；已新增 legacy row 報表排除與庫存不變整合案例。
- **medium / patch** — Blind Hunter 指出 rejected 舊申請鍵的重送沒有測試；已新增回 409、保留拒絕資料且不建立異動的單元測試。
- **low / patch** — Blind Hunter 指出舊申請唯讀查詢沒有端到端測試；已新增整合案例檢查 GET 清單仍回傳 PENDING／REJECTED 與駁回原因。
- **medium / patch** — Blind Hunter 指出 E2E 只驗預警消失而未檢查帳本；已補報廢紀錄數量與 WASTE 異動斷言。
- **low / patch** — Blind Hunter 指出 F 文件第 10 步仍把報廢記為 D-1 阻擋；已明確標註為 12/2 歷史結果並記錄新版驗證待執行。
- **low / patch** — Blind Hunter 指出架構文件把已通過的單元／前端檢查寫成進行中；已更新 352 個後端及 317 個前端測試與品質檢查結果。
- **low / patch** — Blind Hunter 指出 TC-FR15-08 未列出可追溯案例；已補前置、步驟、預期結果及具名測試。
- **medium / patch** — Verification Gap Reviewer 指出管理者 POST 成本欄位缺少斷言；已新增管理者建立報廢後回傳 `loss_amount` 的 API 單元測試並通過。
- **medium / patch** — Verification Gap Reviewer 指出 APPROVED legacy key replay 缺少覆蓋；已新增重送回原紀錄且不再扣量的單元測試並通過。
