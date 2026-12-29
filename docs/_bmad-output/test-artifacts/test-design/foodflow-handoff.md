---
title: 'TEA 測試設計 → BMAD 交接文件'
version: '1.0'
workflowType: 'testarch-test-design-handoff'
inputDocuments:
  - _bmad-output/test-artifacts/test-design-architecture.md
  - _bmad-output/test-artifacts/test-design-qa.md
sourceWorkflow: 'testarch-test-design'
generatedBy: 'TEA Master Test Architect'
generatedAt: '2026-11-23'
projectName: 'foodflow'
---

# TEA → BMAD 交接

## 用途

把測試設計的風險與關鍵個案交給後續的 story 與實作流程。FoodFlow 的 epic 與 story 已存在（[epics.md](../../planning-artifacts/epics.md)、[sprint-status.yaml](../../implementation-artifacts/sprint-status.yaml)），所以這份文件用來補驗收條件與新增工作，不重新拆 epic。

## TEA 產出清單

| 產出 | 路徑 | 用在哪裡 |
| --- | --- | --- |
| 架構面測試設計 | `_bmad-output/test-artifacts/test-design-architecture.md` | 已決定事項 D-1～D-3、高風險處理計畫 |
| QA 面測試設計 | `_bmad-output/test-artifacts/test-design-qa.md` | 120 個個案（TC-<需求編號>-<序號>）、執行策略、與 E 測試計畫（`docs/project-docs/e-test-plan.md`）、F 專案測試報告（`docs/project-docs/f-test-report/`）的對應 |
| 風險評估 | 內嵌於上兩份 | story 優先順序 |

## Epic 層級

### 風險對應

| Epic | 相關風險 | 品質門檻 |
| --- | --- | --- |
| Epic 6（報廢） | R-01（6） | 待審核流程已移除（D-1，另開分支）；TC-FR15-08 通過 |
| Epic 9（備份還原） | R-02（6） | TC-NFR06-01～08 執行並存證據 |
| NFR-07（尚無 epic） | R-03（6）、R-09 | 建立 story：`seed-load-test`＋k6 壓測報告；查詢 P95 ≤ 3s |
| Epic 5（領用）、Epic 3（進貨） | R-04、R-10 | 既有併發與重送測試在 CI 持續通過 |
| Epic 1、身分模組 | R-06、R-12 | TC-FR01-06、TC-FR02-06 通過 |
| 跨 epic | R-08、R-05、R-07 | TC-SM-01（SRS §9）、TC-SM-02（管理者後台流程）通過 |

### 品質門檻

- P0 個案 100% 通過；P1 ≥ 95%。
- 三個高風險都有處理結果，或經小組同意寫入測試報告的已知限制。

## Story 層級

### 必須加入驗收條件的 P0／P1 個案

| Story | 個案 | 驗收條件 |
| --- | --- | --- |
| 6-1 登記報廢 | TC-FR15-08 | 員工確認後立即扣庫存，不經審核（SRS 原文，D-1） |
| 9-1 備份還原 | TC-NFR06-03 | 還原後批次與異動筆數等於 `.counts`，`verify-stock` exit 0 |
| 新 story：NFR-07 負載測試 | TC-NFR07-01～07 | 依 A8 規模，庫存與預警查詢 P95 ≤ 3s；報告記載環境、資料量、併發方式、失敗率 |
| 新 story：SRS §9 端到端情境 | TC-SM-01 | 第 9 節 11 列預期結果全部成立 |
| 新 story：管理者後台流程 | TC-SM-02 | 建立主檔 → 確認進貨 → 查庫存與批次 → 盤點 → 統計，每步資料一致，最後 verify-stock 通過 |
| 身分與權限 | TC-FR01-06 | 每條路由的權限與 SRS §4.1 一致 |

### data-testid

E2E 用 Playwright：優先沿用 Testing Library 慣例，以 role 與 label 定位元素；只有無法唯一定位的元素才加 `data-testid`。

## 風險 → Story 對照

| 風險 ID | 類別 | P×I | 建議 Story／Epic | 測試層級 |
| --- | --- | --- | --- | --- |
| R-01 | BUS | 3×2 | 6-1 登記報廢 | Int |
| R-02 | OPS | 2×3 | 9-1 備份還原 | Ops |
| R-03 | PERF | 3×2 | 新 story：NFR-07 | Perf、Int |
| R-04 | DATA | 1×3 | 5-2、3-2、6-1、7（盤點） | Int |
| R-05 | BUS | 1×3 | 7（預警）、新 story：§9 情境 | Unit、Int |
| R-06 | SEC | 1×3 | 身分與權限 | Unit |
| R-07 | DATA | 2×2 | 8（統計） | Unit、Int |
| R-08 | BUS | 2×2 | 新 story：§9 情境（TC-SM-01）、管理者後台流程（TC-SM-02） | E2E |
| R-09 | PERF | 2×1 | 新 story：NFR-07 | Perf |
| R-10 | DATA | 1×3 | 3-2、5-2、6-1 | Unit、Int |
| R-11 | SEC | 1×2 | 9-1 備份還原 | Shell |
| R-12 | DATA | 2×1 | 身分與權限 | Int |

## 建議的後續流程

1. **TEA ATDD**（`/bmad-testarch-atdd`）：替 TC-SM-01、TC-SM-02、TC-FR15-08、TC-NFR06-03 產生驗收測試骨架
2. **實作**：依 QA 文件「實作排程」
3. **TEA Automate**（`/bmad-testarch-automate`）：補 P1、P2 新增個案
4. **TEA Trace**（`/bmad-testarch-trace`）：核對 95 個「既有」個案的斷言，產生追溯矩陣
5. **TEA NFR**（`/bmad-testarch-nfr`）：依 NFR-06、NFR-07 證據判定

## 階段門檻

| 從 | 到 | 門檻 |
| --- | --- | --- |
| 測試設計 | 實作 | D-1 修正分支合併（FR-15）；獨立 compose 環境可用；seed-load-test 可用 |
| 實作 | 測試報告 | P0 100%、P1 ≥ 95% 通過 |
| 測試報告 | 結案（12/16） | 追溯矩陣顯示每個 FR 至少一個 P0／P1 個案通過；NFR-06、NFR-07 證據存檔 |
