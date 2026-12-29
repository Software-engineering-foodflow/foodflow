---
workflowStatus: 'completed'
totalSteps: 5
stepsCompleted: ['step-01-detect-mode', 'step-02-load-context', 'step-03-risk-and-testability', 'step-04-coverage-plan', 'step-05-generate-output']
lastStep: 'step-05-generate-output'
nextStep: ''
lastSaved: '2026-11-23'
workflowType: 'testarch-test-design'
inputDocuments:
  - docs/project-docs/srs.md
  - _bmad-output/planning-artifacts/architecture/architecture-foodflow-2026-11-05/ARCHITECTURE-SPINE.md
  - _bmad-output/implementation-artifacts/spec-9-1-backup-restore.md
  - _bmad-output/implementation-artifacts/sprint-status.yaml
  - _bmad-output/specs/spec-westgvva-inventory-management/SPEC.md
  - docs/project-docs/b-swimlane-diagrams.md
  - backend/tests/**
  - frontend/src/**/*.test.tsx
---

# 測試設計（架構面）：食序 FoodFlow 系統層級

**用途：** 列出架構面的可測性缺口、NFR 需要架構提供的東西，以及高風險項目的處理方式，供小組在寫測試前確認。測試個案清單在 [test-design-qa.md](test-design-qa.md)。

**日期：** 2026-11-23
**作者：** 黃予岑（TEA 測試架構師協助）
**狀態：** 待小組確認
**專案：** foodflow
**需求依據：** [docs/project-docs/srs.md](../../project-docs/srs.md)（SRS v3.0，需求編號基準）
**架構依據：** [ARCHITECTURE-SPINE.md](../planning-artifacts/architecture/architecture-foodflow-2026-11-05/ARCHITECTURE-SPINE.md)（AD-1～AD-23）

---

## 摘要

**範圍：** FR-01～FR-18 全部、NFR-06 資料保存（備份還原）、NFR-07 效能（負載測試）。NFR-02 併發正確性以既有 [test_concurrency.py](../../../backend/tests/integration/test_concurrency.py) 為準，不重新設計。

**業務背景（SRS 第 1、9 節）：**

- **問題：** 餐廳以紙本或試算表管理食材，效期與庫存靠記憶，造成過期報廢與缺料。
- **驗收方式：** SM-1 流程完整、SM-2 庫存正確、SM-3 預警正確；SRS 第 9 節端到端示例是驗收基準。
- **時程：** 期末結案 2026-12-16，需交 (e) 測試計畫、(f) 測試個案與報告、壓力測試。

**架構重點：**

- **庫存寫入單一入口：** 所有數量變動經 `StockLedger`，列鎖依 `id` 遞增，三種防重送機制（AD-5、AD-7、AD-8、AD-20）。
- **時間可注入：** `Clock`／`FixedClock`／`APP_FIXED_NOW`，跨日測試不需改程式（AD-10、C5）。
- **預警即時計算：** 不存表，每次 `GET /alerts` 重算（AD-13）。

**預期規模（SRS A8）：** 500 項食材、5,000 個批次、20,000 筆異動、10 人同時操作。

**風險摘要：**

- **風險總數：** 12
- **高風險（≥6）：** 3 項，須先處理
- **測試量：** 120 個測試個案，其中 95 個已有測試、25 個要新增（其中 TC-FR15-08 等報廢流程修正後才執行，見 QA 文件）

---

## 快速導覽

### ✅ 已決定事項（小組 2026-11-23 確認）

1. **D-1：報廢流程改程式，不改 SRS**：FR-15 維持「確認後扣除庫存、不簽核」（與 SRS 第 10.1 節第 2 點、[b-swimlane-diagrams.md](../../project-docs/b-swimlane-diagrams.md) 第 30 行一致）。修正前流程為員工送出後建立 `WasteRequest(status="PENDING")`、管理者核准才扣庫存；此流程已於 2026-12-08 的 `fix/waste-immediate-deduction-d1` 分支移除。舊申請僅唯讀保留。整合 PostgreSQL 測試與 E2E 錄影仍待環境恢復。
2. **D-2：備份還原演練一律在獨立 compose 環境執行**：`COMPOSE_PROJECT_NAME=foodflow-opstest`、`POSTGRES_PORT=55432`。`restore.sh` 會用 `pg_restore --clean` 覆蓋資料庫，這樣才不會清掉開發資料。`DATABASE_URL` 與 `TEST_DATABASE_URL` 也要指向 55432，否則 alembic、seed-demo、verify-stock 會連到開發資料庫。演練開頭先檢查這四個環境變數（步驟見 QA 文件「備份還原演練步驟」）。負責人：黃予岑。
3. **D-3：NFR-07 負責人與門檻**：負責人謝文佳。門檻為 SRS 原有的「庫存與預警查詢 95% 在 3 秒內完成」，加上小組 11/23 確認的兩項補充定義：**失敗率 < 1%**、**每個情境跑 3 分鐘**。工具用 k6，壓測前先新增 `python -m app.cli seed-load-test`。

---

### 📋 僅供參考：方案已提供

1. **測試層級：** 商業規則用 unit（fake Repository＋FixedClock）；列鎖、交易、重送、權限用 integration（真實 PostgreSQL）；E2E 兩個情境（TC-SM-01 SRS 第 9 節完整流程、TC-SM-02 管理者後台流程），用 Playwright；UI 元件用 Vitest。
2. **工具：** pytest、Vitest（既有）；k6（NFR-07）；bash＋pytest subprocess（NFR-06）。
3. **CI 分層：** PR 跑全部 pytest 與 Vitest（既有 CI）；NFR-06、NFR-07 在本機手動執行，結果寫入測試報告。
4. **覆蓋：** 120 個個案，依 P0～P3 排序，每個個案都標 SRS 需求編號。
5. **品質門檻：** P0 100% 通過；P1 ≥ 95%；三個高風險都有處理結果。

---

## 給架構與開發：待處理議題 👷

### 風險評估

**風險總數：** 12（高 3、中 6、低 3）

#### 高風險（分數 ≥ 6）：立即處理

| 風險 ID | 類別 | 說明 | 機率 | 影響 | 分數 | 處理方式 | 負責人 | 期限 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **R-01** | **BUS** | 修正前報廢流程與 SRS 不一致：SRS FR-15「確認後扣除庫存」、第 10.1 節「暫不做簽核」；原實作為 PENDING → 管理者核准才扣庫存 | 3 | 2 | **6** | D-1 已在修正分支移除待審核寫入，直接扣庫存；單元驗證通過，PostgreSQL 整合與 E2E 待執行 | 郭明儒 | 整合環境可用後 |
| **R-02** | **OPS** | 備份還原沒有自動化驗證。spec 9.1 只有人工抽測紀錄；`restore.sh` 會覆蓋資料庫，出錯就會遺失資料。NFR-06 要求「核對還原後批次與異動一致」 | 2 | 3 | **6** | 在獨立 compose 環境（D-2）新增往返測試（TC-NFR06-01～10），期末前演練並保存輸出 | 黃予岑 | 12/9 |
| **R-03** | **PERF** | NFR-07 原本無工具、無資料產生器、無負責人（Spine Deferred 表）。預警每次查詢即時計算（AD-13），`stock_level_stmt` 對全部食材 LEFT JOIN 批次；在 5,000 批次、10 人併發下是否達到 P95 ≤ 3s 沒有任何數據 | 3 | 2 | **6** | 新增 `seed-load-test`；k6 腳本＋報告（TC-NFR07-01～07）；不達標時依 Spine 調整索引 | 謝文佳 | 12/12 |

#### 中風險（分數 3～5）

| 風險 ID | 類別 | 說明 | 機率 | 影響 | 分數 | 處理方式 | 負責人 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R-04 | DATA | 併發超領、重複入庫造成負庫存（FR-11 AC3、NFR-02、AD-7）。已有 `test_concurrency.py` 4 案與各模組併發測試 | 1 | 3 | 3 | 維持既有測試在 PR 中執行；NFR-07 混合負載結尾跑 verify-stock | 黃予岑 |
| R-05 | BUS | 效期邊界與台北日界算錯（SRS §5.2、SM-3、AD-10、AD-11） | 1 | 3 | 3 | 既有 domain 與跨午夜測試；新增 §9 端到端情境跨三天 | 黃予岑 |
| R-06 | SEC | 權限漏掛：SRS §4.1 權限表有 7 列，`require_admin` 分散在各 router，沒有一支測試對照整張表（AD-15） | 1 | 3 | 3 | 新增權限矩陣測試 TC-FR01-06 | 謝文佳 |
| R-07 | DATA | 統計公式在跨期沖銷時不平衡（FR-18、AD-22） | 2 | 2 | 4 | 既有 reports 測試；§9 情境結尾核對公式 | 郭明儒 |
| R-08 | BUS | UJ-1～UJ-4 沒有整體驗證：API 測試各模組分開，前端測試用 mock API（SM-1） | 2 | 2 | 4 | 新增 E2E 情境 TC-SM-01、TC-SM-02；UI 以人工驗收清單補 | 田珈榕 |
| R-10 | DATA | 重送造成重複異動（SRS §5.5、AD-8）。三種機制都有測試 | 1 | 3 | 3 | 維持既有測試 | 黃予岑 |

#### 低風險（分數 1～2）

| 風險 ID | 類別 | 說明 | 機率 | 影響 | 分數 | 處理 |
| --- | --- | --- | --- | --- | --- | --- |
| R-09 | PERF | 管理者調整帳號時 `lock_all()` 鎖全部員工，會讓同時間的領用、報廢短暫等待（AD-7 已知取捨） | 2 | 1 | 2 | NFR-07 觀察；有影響時改 `key_share=True` |
| R-11 | SEC | 備份檔含密碼雜湊，誤 commit 會外洩（spec 9.1 第 28 行） | 1 | 2 | 2 | 記錄；TC-NFR06-10 檢查 `/backups/` 被忽略 |
| R-12 | DATA | 停用帳號後，歷史異動是否仍顯示原操作員沒有明確測試（FR-02 AC3） | 2 | 1 | 2 | 新增 TC-FR02-06 |

#### 風險類別說明

- **TECH**：架構與整合　**SEC**：權限與資料外洩　**PERF**：效能
- **DATA**：資料完整性　**BUS**：商業邏輯與驗收　**OPS**：維運（備份、部署）

---

### NFR 可測性需求

| NFR 類別 | 門檻／需求 | 目前設計支援 | 缺口／待決定 | 預計證據 |
| --- | --- | --- | --- | --- |
| 可靠性（NFR-06） | 重啟後成功紀錄仍在；備份還原後批次與異動一致 | 部分：具名 volume、`backup.sh`／`restore.sh`、`verify-stock`、`.counts` 筆數比對 | 沒有自動化測試；需隔離的 compose 專案；RTO／RPO 未定義 | `test_backup_restore.py` 輸出、還原紀錄截圖 |
| 效能（NFR-07） | 500／5,000／20,000、10 人併發；庫存及預警查詢 P95 ≤ 3s；失敗率 < 1%、每情境 3 分鐘（11/23 補充定義）；報告記載環境、資料量、併發方式、失敗率 | 未支援：無資料產生器、無腳本 | 寫入延遲沒有定義 | k6 summary JSON、測試報告 |
| 資料一致性（NFR-02） | 不產生負庫存、重複異動、半套資料 | 已支援：AD-5～AD-8、CHECK 約束、`verify-stock` | 無 | 既有 pytest（CI） |
| 安全（NFR-04，FR-01／02 相關部分） | 權限於伺服器驗證 | 已支援：主路由預設掛登入、`require_admin` | 缺一支權限矩陣測試 | pytest |

**小組 11/23 確認的補充定義（SRS 原文只要求記載）：**

1. NFR-07 失敗率 < 1%。
2. NFR-07 每個情境跑 3 分鐘。

**仍未定義（不自行假設）：**

1. NFR-07 寫入操作的延遲門檻：SRS 只寫「庫存及預警查詢」。目前寫入只要求無 5xx、verify-stock 通過。
2. NFR-06 RTO／RPO：課堂情境未要求，記為不適用。

**評估範圍：** 最終 PASS／CONCERNS／FAIL 由 `nfr-assess` 依實際證據判定，本文件只規劃。

---

### 可測性關切與架構缺口

#### 1. 阻礙快速回饋的項目

| 關切 | 對測試的影響 | 架構需要提供 | 負責人 | 期限 |
| --- | --- | --- | --- | --- |
| **備份還原只能在 compose 執行** | CI 的 postgres 是 service container，不是 compose，無法跑腳本；直接在開發環境跑會覆蓋資料 | 依 D-2，以 `COMPOSE_PROJECT_NAME=foodflow-opstest`、`POSTGRES_PORT=55432` 起獨立專案與 volume（腳本與 compose 檔不用改）；README 補一段演練用法 | 黃予岑 | 12/2 |
| **沒有負載資料產生器** | NFR-07 無法執行 | `python -m app.cli seed-load-test`：500 食材、5,000 批次（涵蓋四種效期狀態與低庫存）、20,000 異動；全部經 `StockLedger`，結束跑 verify-stock；`APP_ENV=production` 時拒絕 | 謝文佳 | 12/5 |

#### 2. 建議的架構調整

1. **報廢流程與 SRS 對齊**
   - **修正前現況（2026-12-08 已修正）：** 員工報廢需管理者核准，違反 SRS FR-15 與第 10.1 節。
   - **處理結果（2026-12-08）：** 員工確認後直接扣庫存並建立報廢紀錄與 WASTE 異動；審核寫入路由已移除，舊申請僅唯讀保留。後端 351 個 unit 測試與前端 317 個測試、lint、typecheck、build 通過；整合測試與 E2E 尚待執行。
   - **不處理的後果：** FR-15 驗收不通過；§9「一鍵報廢 A 的 2 公斤 → A 歸零」由員工操作時不成立。
   - **負責人：** 郭明儒　**期限：** 修正分支合併後才執行 FR-15 測試

---

### 可測性評估摘要

#### 已經做得好的地方

- ✅ `Clock` 介面＋`FixedClock`＋`APP_FIXED_NOW`：跨日、台北午夜都能在測試中控制，不需改程式（AD-10、C5）。
- ✅ `build_<name>_service` 純函式：整合測試與 CLI 用同一種組裝方式（AD-2）。
- ✅ `FakeStockLedger`、`FakeUnitOfWork`：Service 單元測試不連資料庫。
- ✅ `verify-stock` 是可重複使用的判準：併發測試、seed、還原、壓測結尾都能用同一把尺。
- ✅ 統一錯誤格式（AD-16）：測試可直接斷言 `error.code` 與 `fields[].field`。
- ✅ CI 連真實 PostgreSQL 17：列鎖、交易回滾、重送在每個 PR 都會驗證。
- ✅ 路由列舉測試：新路由漏掛登入會被擋下。

#### 接受的取捨

- **E2E 用 Playwright，先不進 CI**：較接近老師範例，錄下的結果影片可直接放進 F 文件與 demo；要多花時間裝設，所以先在本機執行。
- **NFR-06、NFR-07 不進 CI**：需要 compose 與大量資料，改在本機手動執行並把輸出存入測試報告。

---

### 高風險處理計畫

#### R-01：報廢流程與 SRS 不一致（分數 6）

**處理步驟：**

1. 小組已決定以 SRS 為準（D-1），SRS 不改。
2. 員工確認報廢後同一交易扣庫存並建立報廢紀錄與 WASTE 異動；舊 `waste_request` 僅供查詢，不自動處理或刪除。
3. 重跑 TC-FR15-08（照 SRS 寫，不改）及 `test_waste.py`、`test_waste_reports.py`、`waste.test.tsx`。

**負責人：** 郭明儒　**狀態（2026-12-08）：** 實作完成；pytest 整合測試因本機 `_test` PostgreSQL 不可連線而待執行，E2E 待執行。
**驗證方式：** 單元與前端檢查通過；仍須待 PostgreSQL 可用後執行 pytest 整合測試與 E2E，確認 TC-FR15-08 與 §9 情境中員工一鍵報廢後批次 A 歸零。

#### R-02：備份還原沒有自動化驗證（分數 6）

**處理步驟：**

1. 隔離環境已約定（D-2）；演練開頭先檢查四個環境變數。
2. 實作 TC-NFR06-01～10。
3. 期末前在 Git Bash 演練一次，輸出存入測試報告附錄。

**負責人：** 黃予岑　**期限：** 12/9　**狀態：** 規劃中
**驗證方式：** 往返後批次與異動筆數等於 `.counts`，`verify-stock` exit 0；故意破壞的情境全部 exit 1 且資料庫未變。

#### R-03：NFR-07 無法驗證（分數 6）

**處理步驟：**

1. 實作 `seed-load-test`（TC-NFR07-01）。
2. 撰寫 k6 腳本，每個情境 3 分鐘；`thresholds` 設查詢 `p(95)<3000`、`http_req_failed` `rate<0.01`。
3. 執行並撰寫報告：環境、資料量、併發方式、失敗率。
4. 不達標時用 `EXPLAIN ANALYZE` 找慢查詢，依 Spine「索引依 NFR-07 結果調整」補索引後重測。

**負責人：** 謝文佳　**期限：** 12/12　**狀態：** 未開始
**驗證方式：** k6 summary 中查詢 P95 < 3000ms、失敗率 < 1%；壓測後 verify-stock exit 0。

---

### 假設與相依

#### 假設

1. SRS v3.0 是需求基準；`prds/`、`use-cases/` 已作廢不參考。
2. 權限依 SRS §4.1（A1 兩角色）。
3. 效期政策依 A7：預設 3 天，今日到期可領用，次日禁止。

#### 相依

1. D-1 程式修正已在獨立分支完成；FR-15 整合測試及 E2E 驗證仍需測試環境可用
2. D-2 獨立 compose 環境可啟動：12/2 前
3. `seed-load-test`：12/5 前

#### 計畫本身的風險

- **風險：** 三週內同時要寫測試報告、壓測與 demo 影片。
  - **影響：** P2、P3 新增個案可能來不及。
  - **備案：** 先完成 P0 與三個高風險；P2、P3 新增個案寫進報告的「已知限制」。

---

**架構文件結束。**

**架構與開發的下一步：**

1. 審查並合併 D-1 修正分支；隔離 PostgreSQL 與 Docker engine 可用後，完成整合測試及 E2E 錄影驗收
2. 依高風險處理計畫的期限完成 R-02、R-03
3. 確認假設與相依

**測試的下一步：**

1. 依 [test-design-qa.md](test-design-qa.md) 實作新增個案
2. 實作前可用 `/bmad-testarch-atdd` 產生驗收測試骨架
