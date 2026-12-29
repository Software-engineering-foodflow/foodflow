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
  - backend/tests/**
  - frontend/src/**/*.test.{ts,tsx}
---

# 測試設計（QA 面）：食序 FoodFlow 系統層級

**用途：** 測試執行手冊。列出要測什麼、怎麼測、每個個案對應哪一條 SRS 需求，以及開始測試前需要其他人提供什麼。

**日期：** 2026-11-23
**作者：** 黃予岑（TEA 測試架構師協助）
**狀態：** 草稿
**專案：** foodflow

**相關文件：** 可測性關切與架構阻擋項見 [test-design-architecture.md](test-design-architecture.md)。

---

## 摘要

**範圍：** SRS v3.0 的 FR-01～FR-18 全部、NFR-06 資料保存（備份還原）、NFR-07 效能（負載測試）。NFR-02 併發正確性以既有 [test_concurrency.py](../../../backend/tests/integration/test_concurrency.py) 列為既有測試（TC-FR11-03）。

**風險摘要：**

- 風險總數 12（高 3、中 6、低 3）
- 高風險類別：BUS（R-01 報廢流程）、OPS（R-02 還原）、PERF（R-03 負載）

**覆蓋摘要：**

| 優先級 | 個案數 | 既有 | 新增 |
| --- | --- | --- | --- |
| P0 | 40 | 36 | 4 |
| P1 | 58 | 44 | 14 |
| P2 | 19 | 16 | 3 |
| P3 | 3 | 1 | 2 |
| **合計** | **120** | **97** | **23** |

原計畫新增 25 個個案，估計約需 1.5～3 週（四人兼任）；11/29 已完成 TC-FR10-03、TC-FR12-04，剩 23 個。

### 個案編號與欄位說明

- **個案 ID：** `TC-<需求編號>-<序號>`，例如 `TC-FR11-03` 對應 FR-11。跨多條需求的端到端情境用 `TC-SM-xx`（SRS 第 9 節成功標準）：TC-SM-01 是第 9 節完整流程，TC-SM-02 是管理者後台流程。
- **需求：** SRS 的需求編號，加上可驗收結果的條次（AC1 是該 FR「可驗收結果」第 1 點）或第 5 節規則編號（§5.2 是共用商業規則第 2 點）。
- **層級：** Unit（fake Repository＋FixedClock）、Int（真實 PostgreSQL 的整合或 API 測試）、Component（Vitest）、E2E（端到端情境，Playwright）、Ops（備份還原腳本）、Perf（k6）。
- **狀態：**
  - **既有**：已有測試，依函式名稱對應。執行 `/bmad-testarch-trace` 時要逐一核對斷言是否真的涵蓋該條需求。
  - **既有（待核對）**：函式名稱相符，但不確定是否有那一項斷言；沒有就補上。
  - **新增**：要新寫。
  - **已解除暫緩（2026-12-08）**：D-1 的報廢即時扣量已實作；FR-15 個案可依原 SRS 預期執行。整合測試與 E2E 的本次結果見 F 報告更新紀錄。
- 測試檔路徑是縮寫：`unit/` 指 `backend/tests/unit/`，`int/` 指 `backend/tests/integration/`；`::函式名稱` 沒寫檔名時，沿用同一格前面的檔案。

## 與 E、F 文件的對應

- **E 測試計畫**在 [docs/project-docs/e-test-plan.md](../../project-docs/e-test-plan.md)（壹、測試計畫簡介：目的、範圍、方法、環境），由黃予岑負責。本測試設計是它的依據。
- **F 專案測試報告**依老師範例拆成章節（壹 單元、貳 整合、參 END-TO-END、肆 壓力，加上伍 備份還原演練），放在 [docs/project-docs/f-test-report/](../../project-docs/f-test-report)，分工見該資料夾的 README；郭明儒主編定稿。本計畫的個案依下表放進 F 文件各章：

| F 文件章節 | 檔案 | 內容 | 本計畫個案 | 負責人 |
| --- | --- | --- | --- | --- |
| 壹、單元測試 | `1-1-0-intro.md`～`1-1-5-waste-stocktake-reports.md`、`1-2-automation.md` | 各模組個案＋自動化測試 | 各 FR 個案（扣除下列整合、E2E、壓力、演練個案） | 各模組負責人；開頭與自動化由黃予岑 |
| 貳、整合測試 | `2-integration.md` | 二、整合測試 IT-01～IT-04（依泳道圖：進貨入庫、FEFO 領用、預警到報廢、盤點調整，附說明影片）；三、自動化測試 10 案（併發與跨模組） | IT-01～IT-04 是流程演示，不另編 TC；自動化測試：TC-FR02-03、TC-FR05-06、TC-FR06-05、TC-FR07-05、TC-FR11-03、TC-FR11-04、TC-FR13-03、TC-FR15-09、TC-FR16-02、TC-NFR06-09 | 田珈榕 |
| 參、END-TO-END | `3-e2e.md` | 情境 A 管理者後台流程、情境 B SRS 第 9 節完整流程 | 情境 A：TC-SM-02；情境 B：TC-SM-01 | 田珈榕（Playwright，附結果影片） |
| 肆、壓力測試 | `4-stress.md` | NFR-07 負載測試：10 人為通過標準，另做 50、100、200 人階梯加壓找極限 | TC-NFR07-01～07 | 謝文佳 |
| 伍、備份還原演練 | `5-backup-restore.md` | NFR-06 演練 | TC-NFR06-01～08、TC-NFR06-10 | 黃予岑 |

TC-NFR06-09（`verify-stock`）列在貳、整合測試的三、自動化測試，伍、備份還原演練引用它的結果即可。

---

## 不在範圍內

| 項目 | 原因 | 風險處理 |
| --- | --- | --- |
| NFR-01 1024×768／1366×768 版面、觸控 44px | 使用者指定範圍不含；屬視覺驗收 | 依 CLAUDE.md「驗收尺寸」人工檢查進貨、領用、報廢、預警四頁 |
| NFR-03、NFR-04（HTTPS）、NFR-05、NFR-08 獨立驗證 | 不在指定範圍。與 FR 驗收條件重疊的部分（權限、錯誤欄位、verify-stock）已放進對應 FR 個案 | 既有 `test_api_conventions.py`、`test_architecture_rules.py`、import-linter 在 CI 執行 |
| SRS §7.2 期末延伸（交易更正、FEFO 遵循率、外部通知、CSV） | 非首版必做 | 實作時再補個案 |
| E2E 放進 CI | E2E 情境（TC-SM-01、TC-SM-02）在範圍內，工具定為 Playwright；但要不要加進 CI 尚未決定 | 本機執行並錄製結果影片，放進 F 文件參；要進 CI 時另加前端 E2E job |
| 對外部署與 HTTPS | Spine Deferred：期中只在本機與區網 demo | 列入測試報告的已知限制 |

---

## 已決定事項（小組 2026-11-23 確認）

1. **D-1 報廢流程：改程式，不改 SRS。** FR-15 維持「確認後扣除庫存、不簽核」，TC-FR15-08 照 SRS 寫，不修改。2026-12-08 已實作直接扣量，移除核准／駁回寫入操作；舊 `waste_request` 資料保留為唯讀歷史且不自動處理。FR-15-01～09、TC-FR12-03、TC-FR13-03 報廢步驟、TC-NFR07-05 報廢負載與 TC-SM-01 第 7 步已解除 D-1 阻擋。
2. **D-2 備份還原演練一律在獨立 compose 環境執行。** `COMPOSE_PROJECT_NAME=foodflow-opstest`、`POSTGRES_PORT=55432`，`DATABASE_URL` 與 `TEST_DATABASE_URL` 也指向 55432；演練開頭先檢查這四個變數（見下方「備份還原演練步驟」）。負責人：黃予岑。
3. **D-3 NFR-07 負責人與門檻。** 負責人謝文佳。門檻：
   - SRS 原文：庫存與預警查詢 95% 在 3 秒內完成。
   - 小組 11/23 確認的補充定義：失敗率 < 1%；每個情境跑 3 分鐘。SRS 原本只要求在報告中記載失敗率，沒有規定上限與時長。

---

## 測試環境

### 測試資料

沿用 [factories.py](../../../backend/tests/integration/factories.py) 的 `seed_batch` 與 `NOW`。TC-SM-01 依 SRS 第 9 節固定資料：雞胸肉、批次 A 5kg／120 元／11/01、批次 B 8kg／115 元／11/07、冷藏庫 A、安全量 10kg、預警 3 天。

### 環境

| 環境 | 用途 | 設定 |
| --- | --- | --- |
| 本機開發 | Unit、Int、Component | `docker compose up -d db`；`foodflow_test` 由 `docker/initdb/` 建立 |
| CI | 每個 PR 的全部 pytest 與 Vitest | 既有 [ci.yml](../../../.github/workflows/ci.yml)（PostgreSQL 17 service） |
| **備份還原演練** | TC-NFR06-01～08、TC-NFR06-10 | **獨立 compose 專案：`COMPOSE_PROJECT_NAME=foodflow-opstest`、`POSTGRES_PORT=55432`，並把 `DATABASE_URL`、`TEST_DATABASE_URL` 都指向 `127.0.0.1:55432`**，有自己的 volume，不會碰到開發資料庫；Git Bash 執行 |
| 負載測試 | TC-NFR07-02～06 | 本機獨立環境，`seed-load-test` 產生 A8 規模資料 |

### 備份還原演練步驟

`restore.sh` 會用 `pg_restore --clean` 覆蓋目標資料庫，所以**第 0 步沒通過就不能往下做**。

| 步驟 | 動作 | 通過條件 |
| --- | --- | --- |
| 0 | 檢查環境變數：`test "$COMPOSE_PROJECT_NAME" = foodflow-opstest && test "$POSTGRES_PORT" = 55432 && case "$DATABASE_URL" in *:55432/*) ;; *) false ;; esac && case "$TEST_DATABASE_URL" in *:55432/*) ;; *) false ;; esac \|\| { echo "環境變數錯誤，停止演練"; exit 1; }` | 四個值都正確；任一不符立即停止。`DATABASE_URL` 一定要設：`alembic`、`seed-demo` 與 `restore.sh` 內建的 `verify-stock` 都讀它，沒設就會用 `.env` 的開發資料庫。`TEST_DATABASE_URL` 也要設成同一個值：`backend/tests/conftest.py` 會用它蓋掉 `DATABASE_URL` |
| 1 | `docker compose up -d db`，確認 `docker compose ps` 顯示的專案名稱是 `foodflow-opstest` | 容器名稱含 `foodflow-opstest` |
| 2 | 在同一個 shell、`backend/` 目錄執行 `uv run alembic upgrade head`、`uv run python -m app.cli seed-demo` | exit 0 |
| 3 | 執行 TC-NFR06-01～08：`uv run pytest -m ops` | 全部通過 |
| 4 | 保存輸出：pytest 輸出、`.counts`、`verify-stock` 輸出 | 存入測試報告附錄 |
| 5 | `docker compose down -v` 移除演練環境 | 只移除 `foodflow-opstest` 的 volume |

自動化測試也要做同一個檢查：`ops/test_backup_restore.py` 的 fixture 在呼叫任何腳本前，先斷言這四個環境變數，不符時直接失敗（見附錄 C）。呼叫 `restore.sh` 前也要關閉測試自己的資料庫連線，否則腳本的連線檢查會拒絕還原。

**`ops` 測試不能進 CI**：`backend/pyproject.toml` 要註冊 `ops` marker，並在 `addopts` 加 `-m "not ops"`，和 `ops/test_backup_restore.py` 放在同一個 PR。否則 CI 的 `uv run pytest`（`testpaths = ["tests"]`）會收進這些測試，fixture 斷言失敗；`filterwarnings = ["error"]` 也會讓未註冊的 marker 直接報錯。演練時用 `uv run pytest -m ops`，命令列的 `-m` 會蓋過 `addopts`。

---

## 職責

| 成員 | 測試職責 |
| --- | --- |
| 黃予岑 | 測試計畫、測試個案範本（[test-case-template.md](test-case-template.md)）、備份還原演練（TC-NFR06-01～10）；`storage_location`、`issue`、`alerts` 模組測試個案 |
| 田珈榕 | 整合測試（F 文件貳：IT-01～IT-04 與自動化測試 10 案）、E2E 測試（F 文件參：TC-SM-01、TC-SM-02，Playwright）、Demo 腳本與測試資料；`goods_receipt`、`inventory` 模組測試個案 |
| 謝文佳 | `auth`、`master_data` 模組測試個案（FR-01～FR-04）、NFR-07 負載測試（TC-NFR07-01～07） |
| 郭明儒 | 單元與併發測試結果彙整（含 `test_concurrency.py`）；`waste`、`stocktake`、`reports` 模組測試個案 |
| 各模組負責人 | 撰寫自己模組的測試個案（見下表） |

各模組測試個案的撰寫負責人如下。大致沿用 [ARCHITECTURE-SPINE.md](../planning-artifacts/architecture/architecture-foodflow-2026-11-05/ARCHITECTURE-SPINE.md) 的 Capability → Architecture Map；只有 `alerts` 的測試個案改由黃予岑撰寫（小組 11/29 調整，程式負責人不變）。

| 模組 | 需求 | 測試個案負責人 |
| --- | --- | --- |
| `auth`、`master_data` | FR-01～FR-04 | 謝文佳 |
| `storage_location`、`issue` | FR-05、FR-10、FR-11 | 黃予岑 |
| `goods_receipt`、`inventory` | FR-06～FR-09 | 田珈榕 |
| `alerts` | FR-12～FR-14 | 黃予岑 |
| `waste`、`stocktake`、`reports` | FR-15～FR-18 | 郭明儒 |

---

## 風險評估

完整說明見架構文件。

### 高風險（分數 ≥ 6）

| 風險 ID | 類別 | 說明 | 分數 | 測試如何驗證 |
| --- | --- | --- | --- | --- |
| **R-01** | BUS | 報廢流程（PENDING → 核准）與 SRS FR-15「確認後扣除庫存」不符 | **6** | TC-FR15-08、TC-SM-01 第 7 步 |
| **R-02** | OPS | 備份還原沒有自動化驗證，還原出錯會遺失資料 | **6** | TC-NFR06-01～10 |
| **R-03** | PERF | NFR-07 無工具、無資料、無負責人；預警每次即時計算 | **6** | TC-NFR07-01～07 |

### 中、低風險

| 風險 ID | 類別 | 說明 | 分數 | 測試如何驗證 |
| --- | --- | --- | --- | --- |
| R-04 | DATA | 併發超領、重複入庫 | 3 | TC-FR11-03（test_concurrency.py）、TC-FR11-04、TC-FR06-05、TC-FR15-09、TC-FR16-02、TC-NFR07-05 |
| R-05 | BUS | 效期邊界與台北日界 | 3 | TC-FR12-02、TC-FR12-05、TC-FR10-06、TC-SM-01 |
| R-06 | SEC | §4.1 權限表與 `require_admin` 不一致 | 3 | TC-FR01-06 |
| R-07 | DATA | 統計公式跨期沖銷不平衡 | 4 | TC-FR18-01～04、TC-SM-01 結尾 |
| R-08 | BUS | UJ 流程沒有整體驗證 | 4 | TC-SM-01、TC-SM-02、TC-FR13-03 |
| R-10 | DATA | 重送造成重複異動 | 3 | TC-FR06-05、TC-FR11-05、TC-FR15-06 |
| R-09 | PERF | `lock_all()` 讓領用短暫等待 | 2 | TC-NFR07-06 |
| R-11 | SEC | 備份檔外洩 | 2 | TC-NFR06-10 |
| R-12 | DATA | 停用帳號後歷史操作員 | 2 | TC-FR02-06 |

---

## NFR 測試規劃

這裡只規劃要產生哪些證據，最終 PASS／CONCERNS／FAIL 由 `nfr-assess` 判定。

| NFR | 需求／門檻 | 驗證方式 | 工具／層級 | 證據 | 優先級 |
| --- | --- | --- | --- | --- | --- |
| NFR-06 可靠性 | 重啟後紀錄仍在；備份還原後批次與異動一致 | 重啟持久性、備份產出、還原往返、四種拒絕情境 | Ops（pytest＋subprocess＋Git Bash） | pytest 輸出、`.counts`、`verify-stock` 輸出，存入測試報告附錄 | P0～P2 |
| NFR-07 效能 | 500／5,000／20,000、10 人併發；庫存及預警查詢 P95 ≤ 3s；失敗率 < 1%、每情境 3 分鐘（11/23 補充定義）；記載環境、資料量、併發方式、失敗率 | 三個查詢情境＋混合負載 | Perf（k6） | `k6 --summary-export` JSON、測試報告 | P1 |
| NFR-02 一致性 | 不產生負庫存、重複異動、半套資料 | 既有併發、回滾、重送測試 | Int（CI） | CI pytest 結果 | P0 |

**仍未定義的門檻：** NFR-07 寫入操作的延遲。目前寫入只要求無 5xx、壓測後 verify-stock 通過。

---

## 開始條件

- [ ] `main` 上 CI 全綠（pytest、Vitest、lint、typecheck）
- [x] **FR-15 相關測試：** D-1 的即時扣量程式已完成；執行結果仍須依實際測試環境紀錄
- [ ] **備份還原演練：** 獨立 compose 環境可啟動，第 0 步環境變數檢查通過（D-2）
- [ ] **負載測試：** `seed-load-test` 可用、k6 已安裝（D-3）
- [ ] 本機 Docker 與 Git Bash 可用

## 結束條件

- [ ] P0 個案 100% 通過
- [ ] P1 個案 ≥ 95% 通過，未通過者有原因與處理方式
- [ ] R-01～R-03 都有處理結果（修正、或寫入已知限制並經小組同意）
- [ ] NFR-06、NFR-07 的證據已存入測試報告
- [ ] 每個 FR-01～FR-18 至少有一個 P0 或 P1 個案通過（見附錄 A）

---

## 測試覆蓋計畫

P0～P3 代表**優先順序**（時間不夠時先做哪些），不是執行時機。執行時機見「執行策略」。

### P0（關鍵）

**準則：** 影響資料完整性、權限或核心驗收，且沒有安全的替代做法。

| 個案 ID | 需求 | 測試內容 | 層級 | 風險 | 狀態 | 對應測試／備註 |
| --- | --- | --- | --- | --- | --- | --- |
| **TC-FR01-01** | FR-01 AC1 | 有效帳號可登入；帳號錯或密碼錯回相同訊息 | Unit＋Int | R-06 | 既有 | `unit/test_auth_service.py::test_login_unknown_disabled_and_corrupt_hash_fail_uniformly`、`int/test_auth_management.py::test_login_fixed_clock_cookie_lifecycle_and_persisted_creation` |
| **TC-FR01-02** | FR-01 AC2 | 登出後舊 cookie 回 401 | Unit＋Int | R-06 | 既有 | `unit/test_auth_service.py::test_password_reset_and_logout_revoke_sessions`、`int/test_auth_and_write.py::test_token_version_mismatch_returns_401` |
| **TC-FR01-03** | FR-01 本文 | 未登入呼叫任何營運端點回 401 | Unit＋Int | R-06 | 既有 | `unit/test_api_conventions.py::test_every_api_route_requires_login_unless_explicitly_public`、`int/test_goods_receipts.py::test_authentication_rejects_all_operational_endpoints`、`int/test_inventory_queries.py::test_invalid_credentials_rejected_on_every_endpoint` |
| **TC-FR01-04** | FR-01 AC3 | 員工直接呼叫管理者端點，伺服器回 403 | Int | R-06 | 既有 | `int/test_auth_and_write.py::test_require_admin`、`int/test_batch_relocation.py::test_staff_cannot_move` |
| **TC-FR01-06** | FR-01 AC3、§4.1 | 列舉 `app.routes`，每條路由是否掛 `require_admin` 與 §4.1 權限表 7 列一致 | Unit | R-06 | **新增** | 放在 `unit/test_api_conventions.py`；表格寫成測試內的對照常數，新路由沒列入就失敗 |
| **TC-FR02-02** | FR-02 AC1 | 最後一名有效管理者不能停用或降權 | Unit | R-06 | 既有 | `unit/test_auth_service.py::test_last_admin_cannot_be_disabled_or_demoted` |
| **TC-FR02-03** | FR-02 AC1 | 兩名管理者同時互相停用，至少留一名 | Int | R-04 | 既有 | `int/test_auth_management.py::test_concurrent_mutual_changes_keep_an_admin_and_rollback` |
| **TC-FR02-04** | FR-02 AC2 | 停用帳號無法登入；既有 cookie 的後續請求被拒 | Int | R-06 | 既有 | `int/test_auth_and_write.py::test_deactivated_employee_returns_401`、`int/test_auth_management.py::test_demotion_revokes_old_cookie_and_search_filters` |
| **TC-FR06-01** | FR-06 AC1 | 草稿不增加庫存；確認後每筆明細建立一個批次，數量一致 | Int | R-04 | 既有 | `int/test_goods_receipts.py::test_two_lines_atomic_confirmation_and_replay`、`::test_incomplete_draft_edit_ids_and_delete` |
| **TC-FR06-04** | FR-06 AC4、§5.5 | 第三筆明細失敗時，整張單不生效 | Int | R-04 | 既有 | `int/test_goods_receipts.py::test_third_line_failure_rolls_back_all_stock_and_status` |
| **TC-FR06-05** | FR-06 AC4、§5.5 | 重複按確認（含兩人同時確認）不重複入庫 | Int | R-10 | 既有 | `int/test_goods_receipts.py::test_simultaneous_confirmation_with_stale_prelock_reads`、`int/test_stock_ledger_contract.py::test_same_item_cannot_be_received_twice` |
| **TC-FR07-03** | FR-07 AC2 | 無後續異動的進貨可整單沖銷；須填原因；限管理者 | Int | R-06 | 既有 | `int/test_goods_receipts.py::test_fr07_reverse_permissions_reason_and_state`、`::test_fr07_reversal_moved_batches_metadata_and_replay` |
| **TC-FR07-04** | FR-07 AC3 | 批次有後續異動（即使數量已恢復）時禁止沖銷 | Int | R-04 | 既有 | `int/test_goods_receipts.py::test_fr07_any_followup_blocks_even_restored_quantity` |
| **TC-FR07-05** | FR-07 AC3、NFR-02 | 沖銷與領用同時發生時序列化，不產生負庫存 | Int | R-04 | 既有 | `int/test_goods_receipts.py::test_fr07_reverse_and_deduct_serialize_and_refresh_stale_batch`、`::test_fr07_simultaneous_reverse_with_stale_reads` |
| **TC-FR08-01** | FR-08 AC1 | 顯示實體量、可用量、過期量、安全量；過期不算可用 | Int | R-05 | 既有 | `int/test_inventory_queries.py::test_overview_quantities_and_zero_history`、`int/test_stock_levels.py::test_all_expired_counts_as_physical_but_not_available` |
| **TC-FR10-01** | FR-10 AC1 | FEFO 排序：到期日 → 進貨日 → 批號 | Unit | R-05 | 既有 | `unit/test_fefo_strategy.py::test_same_expiry_orders_by_received_date_then_batch_number` |
| **TC-FR10-02** | FR-10 AC2 | 最早批次不足時往下一批建議，直到滿足需求量 | Unit | — | 既有 | `unit/test_fefo_strategy.py::test_spills_over_to_the_next_batch_in_expiry_order`、`unit/test_issue_service.py::test_suggestion_spills_over_to_the_next_batch` |
| **TC-FR10-04** | FR-10 AC4 | 偏離建議（含同到期日但未選基準批次）須填原因，並標記非 FEFO | Unit＋Int | — | 既有 | `unit/test_issue_service.py::test_non_fefo_line_without_reason_is_rejected_and_nothing_is_deducted`、`::test_non_fefo_line_with_reason_is_marked_and_keeps_the_reason`、`::test_same_expiry_but_later_in_order_is_still_non_fefo`、`int/test_issues.py::test_suggestion_lines_are_classified_like_confirmation` |
| **TC-FR10-05** | FR-10 AC5 | 過期、零庫存批次不能領；需求量大於可用量時拒絕並回可用量 | Unit＋Int | R-05 | 既有 | `unit/test_issue_service.py::test_excludes_expired_and_empty_batches_but_keeps_batches_expiring_today`、`int/test_issues.py::test_suggestion_over_available_is_insufficient_stock`、`::test_expired_line_in_suggestion_is_rule_violation` |
| **TC-FR10-06** | §5.3（A7） | 今日到期仍可領用，次日禁止 | Unit | R-05 | 既有 | `unit/test_issue_service.py::test_expired_batch_is_rule_violation_on_a_later_day` |
| **TC-FR11-01** | FR-11 AC1 | 數量須大於零，不超過提交當下剩餘量 | Unit＋Int | R-04 | 既有 | `unit/test_issue_service.py::test_issue_more_than_remaining_is_rejected`、`int/test_issues.py::test_invalid_lines` |
| **TC-FR11-02** | FR-11 AC2、§5.5 | 多批次領用全成或全敗；每批各一筆異動 | Unit＋Int | R-04 | 既有 | `unit/test_issue_service.py::test_one_short_line_rejects_the_whole_issue`、`::test_issue_across_batches_in_fefo_order_needs_no_reason`、`int/test_issues.py::test_one_short_line_rejects_every_line` |
| **TC-FR11-03** | FR-11 AC3、NFR-02 | 兩個連線同時扣同一批次不超領（列鎖層） | Int | R-04 | **既有** | **`int/test_concurrency.py`** 4 案：`test_second_connection_is_blocked_and_cannot_over_deduct`、`test_read_before_lock_still_sees_the_value_after_the_lock`、`test_batch_emptied_while_waiting_is_not_in_the_lock_result`、`test_free_running_race_has_exactly_one_winner`；結尾都跑 verify-stock |
| **TC-FR11-04** | FR-11 AC3 | HTTP 層兩人各領 4、剩 6：一人成功，失敗者收到最新可用量 | Int | R-04 | 既有 | `int/test_issues.py::test_two_people_issuing_four_from_six_cannot_oversell` |
| **TC-FR11-05** | FR-11、§5.5 | 同一 key 重送回原結果；同 key 不同內容回 409 DUPLICATE | Unit＋Int | R-10 | 既有 | `unit/test_issue_service.py::test_replay_rebuilds_from_transactions_not_from_current_stock`、`int/test_issues.py::test_replay_returns_the_original_result_and_different_content_is_duplicate` |
| **TC-FR12-02** | FR-12 AC2、§5.2 | D＝-1／0／1／T／T+1 與 T＝0 的分類互斥；SQL 篩選與 domain 結果一致 | Unit＋Int | R-05 | 既有 | `unit/test_domain.py::test_classify_expiry`、`unit/test_alerts.py::test_expiry_boundaries_and_actions`、`int/test_inventory_queries.py::test_sql_expiry_filters_match_domain_and_ignore_depleted` |
| **TC-FR12-05** | §5.2 | 以 Asia/Taipei 日期判定，UTC 16:00 前後結果不同 | Unit＋Int | R-05 | 既有 | `unit/test_config_and_clock.py::test_today_uses_taipei_date_not_utc_date`、`int/test_alerts.py::test_expired_waste_refresh_and_taipei_midnight` |
| **TC-FR13-02** | FR-13 AC2 | 過期量不計入可用量；全數過期或從未進貨的食材仍觸發低庫存 | Int | R-05 | 既有 | `int/test_stock_levels.py::test_all_expired_counts_as_physical_but_not_available`、`::test_ingredient_without_batches_is_included_and_low` |
| **TC-FR13-04** | FR-13 AC4、§5.4 | 安全量為 0 不提醒；可用量等於安全量時觸發 | Unit＋Int | R-05 | 既有 | `unit/test_domain.py::test_low_stock`、`int/test_stock_levels.py::test_safety_zero_is_never_low`、`::test_available_equal_to_safety_is_low` |
| **TC-FR14-03** | FR-14 AC1 | 過期批次的預警動作不含領用 | Unit | R-05 | 既有 | `unit/test_alerts.py::test_expiry_boundaries_and_actions`；後端仍拒絕直接領用見 TC-FR10-05 |
| **TC-FR15-02** | FR-15 AC2 | 報廢量須大於零且不超過剩餘量；超量時回最新量 | Unit | R-04 | 既有 | `unit/test_waste.py::test_invalid_quantity_does_not_deduct`、`::test_excess_returns_latest_quantity` |
| **TC-FR15-03** | FR-15 AC3 | 報廢紀錄與異動同交易；損失＝量×單價（ROUND_HALF_UP）；無單價記未知，不記 0 | Unit＋Int | R-07 | 既有 | `unit/test_waste.py::test_unknown_zero_and_half_up`、`int/test_waste_reports.py::test_failure_after_record_flush_rolls_back_everything`、`int/test_verify_stock.py::test_waste_transaction_without_record_fails` |
| **TC-FR15-06** | FR-15、§5.5 | 報廢重送只生效一次；同 key 不同內容回 409 | Unit＋Int | R-10 | 既有 | `unit/test_waste.py::test_header_required_and_replay_200`、`::test_replay_changed_content_or_actor_is_duplicate`、`int/test_waste_reports.py::test_same_key_different_batches_race_rejects_changed_content` |
| **TC-FR15-08** | FR-15 本文 | 員工登記報廢並確認後，批次剩餘量立即扣除，並建立報廢紀錄與 WASTE 異動（不經審核） | Int | R-01 | **新增；D-1 已解除，待整合環境驗證** | 照 SRS 驗收。報廢即時扣量已實作；待隔離 `_test` PostgreSQL 可用後執行 |
| **TC-FR15-09** | FR-15、NFR-02 | 兩人同時報廢同一批次，不產生負庫存 | Int | R-04 | 既有 | `int/test_waste_reports.py::test_concurrent_waste_with_preloaded_stale_batch` |
| **TC-FR16-02** | FR-16 AC2 | 預覽後庫存被改（含改回同值），舊確認被拒並要求重新核對 | Int | R-04 | 既有 | `int/test_stocktake.py::test_aba_rejected_even_with_preloaded_quantity`、`::test_concurrent_same_preview_only_one_confirmation`、`::test_second_stale_line_does_not_apply_first` |
| **TC-FR16-04** | §4.1 | 一般員工不能預覽或確認盤點 | Unit | R-06 | 既有 | `unit/test_stocktake.py::test_all_routes_enforce_admin` |
| **TC-FR16-05** | FR-16、§5.5 | 多批次盤點中任一筆失敗，全部回滾 | Int | R-04 | 既有 | `int/test_stocktake.py::test_failure_after_second_flush_rolls_back_all` |
| **TC-SM-01** | SRS §9（SM-1～SM-3）；FR-06、10、11、12、13、15、16、§4.1 | 依 SRS 第 9 節端到端示例 11 個步驟，切換系統日期 10/31、11/01、11/02，依序操作並斷言每列預期結果（見附錄 B） | E2E | R-08、R-05、R-07、R-01 | **新增；D-1 已解除，修正後 E2E 待執行** | F 文件參、情境 B。Playwright，以 `APP_FIXED_NOW` 切換日期；第 7 步現在驗證報廢即時扣量及 WASTE 異動，待 Docker PostgreSQL 可用後錄影驗收 |
| **TC-NFR06-03** | NFR-06 | 還原往返：備份 → 再新增一筆領用 → 還原 → 批次與異動筆數等於 `.counts`，`verify-stock` exit 0，新增的領用消失 | Ops | R-02 | **新增** | 新檔 `ops/test_backup_restore.py`，在獨立 compose 環境（D-2）執行；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |

**P0 合計：** 40（既有 36、新增 4）

---

### P1（高）

**準則：** 核心或常用功能，使用者多，替代做法有限。

| 個案 ID | 需求 | 測試內容 | 層級 | 風險 | 狀態 | 對應測試／備註 |
| --- | --- | --- | --- | --- | --- | --- |
| **TC-FR01-05** | FR-01 AC2 | Token 是否過期依注入的 Clock 判斷（`APP_FIXED_NOW` 下可登入） | Int | R-05 | 既有 | `int/test_auth_and_write.py::test_expired_token_is_judged_by_the_injected_clock` |
| **TC-FR02-01** | FR-02 AC1 | 帳號不得重複 | Unit＋Int | — | 既有 | `unit/test_auth_service.py::test_duplicate_username_and_revalidation_of_actor`、`int/test_auth_management.py::test_access_validation_duplicate_and_reset` |
| **TC-FR02-05** | FR-02 本文 | 重設密碼後舊 session 失效 | Unit | R-06 | 既有 | `unit/test_auth_service.py::test_password_reset_and_logout_revoke_sessions` |
| **TC-FR02-06** | FR-02 AC3 | 員工停用後，其進貨與庫存異動仍可查到操作員姓名與時間 | Int | R-12 | **新增** | 建立異動 → 停用員工 → `GET /inventory-transactions` 與進貨查詢仍帶原操作員 |
| **TC-FR03-01** | FR-03 AC1 | 名稱、分類、單位、保存方式必填；安全量非負，未填為 0；重複名稱提示 | Unit＋Int | — | 既有 | `int/test_master_data.py::test_required_fields_reject_missing_and_blank`、`::test_duplicates_filters_and_pagination`、`unit/test_master_data_service.py::test_created_at_and_decimal_default` |
| **TC-FR03-02** | FR-03 AC2 | 已有庫存或交易的食材不能刪除或更換單位 | Int | — | 既有 | `int/test_master_data.py::test_draft_item_blocks_unit_change_and_delete`、`::test_foreign_key_maps_referenced_even_if_precheck_is_skipped` |
| **TC-FR03-03** | FR-03 AC3 | 停用食材不能新增進貨；既有庫存仍可領用、報廢、查詢 | Unit＋Int | — | 既有 | `int/test_goods_receipts.py::test_deactivated_references_display_but_reject_writes`、`unit/test_issue_service.py::test_inactive_ingredient_can_still_be_suggested_and_issued`、`unit/test_waste.py::test_all_waste_known_cost_and_inactive_ingredient_history` |
| **TC-FR03-05** | FR-03 A2、§5.1 | 數量超過三位小數時明確拒絕，不截斷 | Unit＋Int | — | 既有 | `unit/test_types.py::test_positive_quantity_rejects_non_canonical_input`、`int/test_master_data.py::test_invalid_quantities_are_not_truncated` |
| **TC-FR05-02** | FR-05 AC2 | 進貨時只能選有效位置 | Int | — | 既有 | `int/test_goods_receipts.py::test_reference_options_paginate_search_and_exclude_inactive`、`::test_deactivated_references_display_but_reject_writes` |
| **TC-FR05-03** | FR-05 AC2 | 有剩餘庫存的位置不能停用；只剩耗盡批次可停用 | Unit＋Int | — | 既有 | `int/test_storage_locations.py::test_deactivate_location_with_stock_is_rejected_with_batch_count`、`::test_location_with_only_exhausted_batches_can_be_deactivated` |
| **TC-FR05-04** | FR-05 A3 | 整批換位置須填原因，保留前後位置與時間；數量、到期日不變；不寫數量異動 | Unit＋Int | — | 既有 | `int/test_batch_relocation.py::test_move_updates_location_and_records_change_without_quantity_transaction`、`::test_blank_reason_is_validation_error` |
| **TC-FR05-05** | §4.1 | 一般員工只能查詢位置，不能新增、修改或換位置 | Int | R-06 | 既有 | `int/test_storage_locations.py::test_staff_can_list_but_not_write`、`int/test_batch_relocation.py::test_staff_cannot_move` |
| **TC-FR05-06** | FR-05 A3、NFR-02 | 對向換位置（A→B、B→A）不死結；同批次併發換位置以最後一次為準 | Int | R-04 | 既有 | `int/test_batch_relocation.py::test_concurrent_swap_between_two_locations_does_not_deadlock`、`::test_concurrent_move_of_same_batch_uses_latest_location` |
| **TC-FR06-02** | FR-06 AC3 | 進貨量 > 0；單價非負可空；進貨日不晚於今天；到期日不早於進貨日與確認當天 | Unit＋Int | R-05 | 既有 | `int/test_goods_receipts.py::test_invalid_lines_have_dotted_fields_and_do_not_write`、`::test_confirmation_revalidates_today_and_expiry`、`unit/test_goods_receipt_service.py::test_future_receipt_and_expired_confirmation_are_rejected` |
| **TC-FR06-06** | FR-06 A4 | 未填到期日只能存草稿，不能確認 | Unit＋Int | — | 既有 | `unit/test_goods_receipt_service.py::test_incomplete_draft_can_be_saved_but_not_confirmed`、`int/test_stock_ledger_contract.py::test_incomplete_draft_item_is_rejected` |
| **TC-FR06-07** | FR-06 AC5 | 單價同時保存在進貨明細與批次 | Int | R-07 | 既有（待核對） | `int/test_stock_ledger_contract.py::test_creates_batch_and_receipt_transaction`；沒有 `unit_price` 斷言就補上 |
| **TC-FR06-08** | FR-06 AC3、FR-04 AC3 | 確認時在鎖內重新驗證食材、供應商、位置啟用狀態 | Unit | — | 既有 | `unit/test_goods_receipt_service.py::test_confirmation_revalidates_deactivated_master_data` |
| **TC-FR07-02** | FR-07 AC1 | 批次可追查原進貨單、明細與供應商 | Int | — | 既有 | `int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging` |
| **TC-FR07-06** | FR-07 AC2 | 已確認的進貨不可直接覆寫或刪除 | Unit | — | 既有 | `unit/test_goods_receipt_service.py::test_non_draft_update_delete_conflict_precedes_reference_validation` |
| **TC-FR08-02** | FR-08 AC2 | 位置篩選只合計該位置批次；低庫存仍以全店量判定 | Int | — | 既有 | `int/test_stock_levels.py::test_location_filter_only_affects_display_quantities`、`int/test_inventory_queries.py::test_filters_and_count_location_scope_and_low_stock` |
| **TC-FR08-03** | FR-08 本文 | 依狀態（正常、即期、今日到期、過期、低庫存）篩選結果正確 | Int | R-05 | 既有 | `int/test_inventory_queries.py::test_sql_expiry_filters_match_domain_and_ignore_depleted` |
| **TC-FR08-04** | FR-08、§5.2 | 跨午夜後狀態與可用量隨之改變 | Int | R-05 | 既有 | `int/test_inventory_queries.py::test_cross_midnight_changes_today_and_stock` |
| **TC-FR09-03** | FR-09 AC3 | 已耗盡批次保留歷史，但不計入可用量與待處理預警 | Unit＋Int | — | 既有 | `int/test_stock_levels.py::test_depleted_batch_contributes_nothing`、`unit/test_alerts.py::test_zero_remaining_batch_never_alerts` |
| **TC-FR11-06** | FR-11、§5.5 | 領用缺 `Idempotency-Key` 或格式錯誤回 422 | Int | R-10 | 既有 | `int/test_issues.py::test_missing_idempotency_key_is_validation_error`、`int/test_idempotency.py::test_malformed_key_returns_422` |
| **TC-FR12-01** | FR-12 AC1 | 預警清單含食材、批號、位置、數量、單位、到期日、剩餘天數 | Int | — | 既有 | `int/test_alerts.py::test_real_stock_matrix_location_and_expiry_order`（11/29 補上逐筆欄位斷言） |
| **TC-FR12-03** | FR-12 AC3 | 已用完或全數報廢的批次不再出現 | Int | — | 既有 | `int/test_alerts.py::test_expired_waste_refresh_and_taipei_midnight` |
| **TC-FR12-04** | FR-12 AC4 | 過期不自動扣庫存：Clock 推到到期次日，剩餘量不變、沒有新異動 | Int | R-05 | 既有 | `int/test_alerts.py::test_expired_batch_is_not_deducted_automatically`（11/29 新增） |
| **TC-FR13-01** | FR-13 AC1 | 低庫存提醒含名稱、可用量、安全量、缺口量 | Unit | — | 既有 | `unit/test_alerts.py::test_low_stock_matrix` |
| **TC-FR13-03** | FR-13 AC3 | 進貨、領用、報廢、盤點後提醒同步更新；補貨後高於安全量即解除 | Int | R-08 | **新增** | 每次操作後呼叫 `GET /alerts` 檢查 `LOW_STOCK` 出現或消失；可與 TC-SM-01 共用資料 |
| **TC-FR13-05** | FR-13 本文 | 首頁與庫存總覽的低庫存判定一致 | Int | — | 既有 | `int/test_alerts.py::test_equal_safety_and_location_uses_store_quantity` |
| **TC-FR14-01** | FR-14 本文 | 預警依過期 → 今日到期 → 即期 → 低庫存排序 | Int | — | 既有 | `int/test_alerts.py::test_real_stock_matrix_location_and_expiry_order` |
| **TC-FR14-04** | FR-14 AC2 | 預警天數只接受非負整數；更新後新查詢套用；限管理者 | Unit＋Int | R-06 | 既有 | `unit/test_alerts.py::test_settings_reject_invalid_values`、`int/test_alerts.py::test_alert_api_permissions_and_setting_audit` |
| **TC-FR15-01** | FR-15 AC1 | 原因為過期、變質、損壞、其他；選其他須填說明 | Unit | — | 既有 | `unit/test_waste.py::test_other_requires_non_blank_note`、`::test_api_rejects_bad_fields` |
| **TC-FR15-04** | FR-15 AC4 | 一鍵全數報廢：原因預設過期、只送明確數量、每次開啟用新 key | Component | R-10 | 既有（待核對） | `frontend/src/features/waste/waste.test.tsx` |
| **TC-FR15-05** | FR-15 AC5 | 全數報廢後剩餘量為零，歷史仍可查詢，並移出預警 | Int | — | 既有 | `int/test_waste_reports.py::test_persistence_replay_and_read_models`、`int/test_alerts.py::test_expired_waste_refresh_and_taipei_midnight` |
| **TC-FR15-07** | §4.1、FR-18 | 一般員工的報廢回應不含損失金額 | Unit | R-06 | 既有 | `unit/test_waste.py::test_api_staff_create_list_detail_never_include_cost` |
| **TC-FR16-01** | FR-16 AC1 | 實際量不能小於零；無差額時不新增異動 | Unit＋Int | — | 既有 | `unit/test_stocktake.py::test_no_difference_does_not_create_transaction_and_can_replay`、`int/test_stocktake.py::test_zero_actual_noop_and_zero_quantity_candidate` |
| **TC-FR16-03** | FR-16 AC3 | 確認後可追查調整前後數量、原因與操作者 | Int | — | 既有 | `int/test_stocktake.py::test_preview_confirm_multiple_batches_and_replay` |
| **TC-FR17-02** | FR-17 AC2 | 沖銷可追查原紀錄；位置變更與數量異動分開呈現 | Int | — | 既有 | `int/test_issues.py::test_reversal_restores_stock_links_records_and_shows_in_history`、`int/test_batch_relocation.py::test_move_updates_location_and_records_change_without_quantity_transaction` |
| **TC-FR17-03** | FR-17 AC3 | 庫存異動沒有修改或刪除的路由；只有 StockLedger 能改批次數量欄位 | Unit | — | 既有 | `unit/test_api_conventions.py::test_production_app_has_exact_declared_routes`、`unit/test_architecture_rules.py::test_only_stock_ledger_assigns_protected_batch_fields` |
| **TC-FR18-01** | FR-18 AC1 | 期初＋淨進貨－淨領用－淨報廢＋調整＝期末 | Unit | R-07 | 既有 | `unit/test_reports.py::test_nonzero_mixed_movements_and_cross_period_reversals` |
| **TC-FR18-02** | FR-18 AC2 | 沖銷於確認當日反映，歸入原類型，不重複計數 | Unit | R-07 | 既有 | `unit/test_reports.py::test_opening_only_and_cross_period_reversal_balance`、`::test_all_original_categories_with_reversal` |
| **TC-FR18-03** | §5.7 | 起日 00:00 含、迄日次日 00:00 不含（台北時間） | Unit＋Int | R-05 | 既有 | `unit/test_reports.py::test_taipei_half_open_range`、`int/test_waste_reports.py::test_reports_boundaries_filters_locations_and_cross_period_reversal` |
| **TC-FR18-04** | FR-18 AC3 | 報廢分布不同單位分列；只加總有單價的金額並標示未知筆數；可展開明細 | Unit＋Int | R-07 | 既有 | `unit/test_reports.py::test_units_known_total_unknown_event_count_and_details`、`int/test_waste_reports.py::test_real_distribution_unknown_reversal_and_units` |
| **TC-FR18-05** | §4.1 | 報廢分布與損失金額限管理者；期初期末統計全員可看 | Unit | R-06 | 既有 | `unit/test_waste.py::test_staff_cannot_read_waste_distribution`、`unit/test_reports.py::test_api_invalid_dates_422_and_staff_stock_allowed` |
| **TC-SM-02** | §4.1；FR-03、04、05、06、08、09、16、18 | 管理者後台流程：管理者建立食材、供應商、儲存位置 → 建立並確認進貨單 → 查看庫存總覽與批次 → 盤點調整 → 查看期初期末統計與報廢分布；每步斷言資料與前一步一致，最後 `verify-stock` exit 0 | E2E | R-08、R-06 | **新增** | F 文件參、情境 A。Playwright |
| **TC-NFR06-01** | NFR-06 | 重啟資料庫與後端後，先前成功的進貨與領用仍存在 | Ops | R-02 | **新增** | `docker compose restart db`，重新連線後查詢筆數不變；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |
| **TC-NFR06-02** | NFR-06 | `backup.sh` 產生 `.dump` 與 `.counts`（`batches=`、`transactions=`、`alembic=`），exit 0 | Ops | R-02 | **新增** | 斷言 `.counts` 的筆數等於資料庫實際筆數；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |
| **TC-NFR06-04** | NFR-06 | `.counts` 的 alembic 版本與資料庫不同時拒絕，exit 1，資料庫未變 | Ops | R-02 | **新增** | 複製 `.counts` 改成 `alembic=deadbeef`；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |
| **TC-NFR06-05** | NFR-06 | 資料庫有其他連線（後端未停）時拒絕，exit 1 | Ops | R-02 | **新增** | 測試內保持一條 psycopg 連線；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |
| **TC-NFR06-06** | NFR-06 | `.dump` 損壞時 `pg_restore --single-transaction` 失敗，資料庫維持原狀 | Ops | R-02 | **新增** | 截斷 `.dump` 後半段；還原後筆數不變；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |
| **TC-NFR06-09** | NFR-06、NFR-03 | `verify-stock` 能偵測剩餘量不符、最後一筆 `quantity_after` 不符、報廢異動缺紀錄 | Int | R-02 | 既有 | `int/test_verify_stock.py` 6 案 |
| **TC-NFR07-01** | NFR-07（A8） | `seed-load-test` 建立 500 食材、5,000 批次（四種效期狀態、低庫存都有）、20,000 異動，`verify-stock` 通過；production 拒絕執行 | Int | R-03 | **新增** | 異動全部經 StockLedger 產生 |
| **TC-NFR07-02** | NFR-07 | 庫存總覽（無篩選、位置、狀態、名稱搜尋）10 VU 跑 3 分鐘，P95 ≤ 3s，失敗率 < 1% | Perf | R-03 | **新增** | k6 `group('query')` |
| **TC-NFR07-03** | NFR-07 | 食材批次清單與批次異動歷程 10 VU 跑 3 分鐘，P95 ≤ 3s，失敗率 < 1% | Perf | R-03 | **新增** | 同上 |
| **TC-NFR07-04** | NFR-07 | 預警首頁 `GET /alerts`（含狀態與位置篩選）10 VU 跑 3 分鐘，P95 ≤ 3s，失敗率 < 1% | Perf | R-03 | **新增** | 風險最高的情境（AD-13 即時計算） |
| **TC-NFR07-05** | NFR-07、NFR-02 | 混合負載 3 分鐘：8 VU 查詢＋2 VU 領用與報廢；查詢 P95 ≤ 3s；整體失敗率 < 1%；寫入無 5xx；結束後 `verify-stock` exit 0 | Perf | R-03、R-04 | **新增；D-1 已解除，待負載測試** | 寫入每次產生新 `Idempotency-Key`；報廢即時扣量已實作 |
| **TC-NFR07-07** | NFR-07 | 測試報告記載環境（CPU、記憶體、OS、Docker 版本）、資料量、併發方式、失敗率、P95 | 文件 | R-03 | **新增** | SRS NFR-07 明文要求 |

**P1 合計：** 58（既有 44、新增 14）

---

### P2（中）

**準則：** 次要功能，影響範圍較小，有可接受的替代做法。

| 個案 ID | 需求 | 測試內容 | 層級 | 風險 | 狀態 | 對應測試／備註 |
| --- | --- | --- | --- | --- | --- | --- |
| **TC-FR03-04** | FR-03 AC4 | 有啟用食材的分類不可停用 | Unit＋Int | — | 既有 | `unit/test_master_data_service.py::test_category_reference_protection`、`int/test_master_data.py::test_deactivation_waits_for_ingredient_assignment_then_rejects` |
| **TC-FR04-01** | FR-04 AC1 | 供應商名稱必填，至少一種聯絡方式 | Int | — | 既有 | `int/test_master_data.py::test_each_supplier_contact_method_is_sufficient_on_create_and_update`、`::test_supplier_update_cannot_clear_all_contact_methods` |
| **TC-FR04-02** | FR-04 AC2 | 已有進貨紀錄的供應商刪除時回 409 REFERENCED | Int | — | **新增** | 放在 `int/test_master_data.py` |
| **TC-FR04-03** | FR-04 AC3 | 停用供應商不能用於新進貨，歷史單據仍可查詢 | Int | — | 既有 | `int/test_goods_receipts.py::test_deactivated_references_display_but_reject_writes`、`::test_fr07_query_filters_pagination_and_historical_options` |
| **TC-FR05-01** | FR-05 AC1 | 位置代碼唯一；名稱與儲存類型必填 | Unit＋Int | — | 既有 | `int/test_storage_locations.py::test_duplicate_code_on_create_and_update`、`::test_missing_or_invalid_fields_are_reported` |
| **TC-FR06-03** | FR-06 AC2 | 同一食材不同到期日或位置分兩筆明細，各自成為一個批次 | Int | — | 既有 | `int/test_goods_receipts.py::test_two_lines_atomic_confirmation_and_replay`；明細只有單一到期日與位置欄位，結構上保證 |
| **TC-FR07-01** | FR-07 本文 | 依日期、供應商、食材、單號查詢進貨 | Int | — | 既有 | `int/test_goods_receipts.py::test_fr07_query_filters_pagination_and_historical_options`、`::test_fr07_independent_and_combined_filter_predicates` |
| **TC-FR09-01** | FR-09 AC1 | 不同批次分列，可依到期日排序 | Int | — | 既有 | `int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging`、`::test_batch_sort_ties_across_page_boundaries` |
| **TC-FR09-02** | FR-09 AC2 | 批次可連結至來源進貨與相關異動 | Int | — | 既有 | `int/test_inventory_queries.py::test_batches_source_sort_depleted_and_history_paging` |
| **TC-FR10-03** | FR-10 AC3 | 領用建議回應含每個批次的位置與可用數量 | Int | — | 既有 | `int/test_issues.py::test_suggestion_lines_carry_batch_location_expiry_and_quantities`（11/29 新增） |
| **TC-FR13-06** | FR-13（AD-21 決策） | 停用食材不產生低庫存提醒，但其批次仍有效期提醒 | Int | — | 既有 | `int/test_stock_levels.py::test_inactive_ingredient_exposes_flag_for_the_rule` |
| **TC-FR14-02** | FR-14 本文 | 預警可依狀態與位置篩選 | Int | — | 既有 | `int/test_alerts.py::test_real_stock_matrix_location_and_expiry_order` |
| **TC-FR14-05** | FR-14 AC3 | 頁面顯示 `generated_at` 更新時間；操作成功後重新取得預警 | Component | — | 既有 | `frontend/src/features/alerts/alerts.test.tsx`（已核對兩項斷言） |
| **TC-FR14-06** | FR-14 本文 | 預警動作導向領用、報廢、建立進貨單，並帶正確參數 | Component | — | 既有 | `frontend/src/features/alerts/alerts.test.tsx`（11/29 補上即期批次領用、報廢連結斷言）；依 AD-23，領用只帶 `ingredient_id`，報廢帶 `batch_id` |
| **TC-FR16-06** | FR-16（AD-8） | 來源進貨已沖銷的批次不可盤點 | Int | — | 既有 | `int/test_stocktake.py::test_reversed_source_excluded_and_confirmation_rejected` |
| **TC-FR17-01** | FR-17 AC1 | 依日期、食材、批次、類型、操作者篩選；顯示時間、操作者、來源、增減、前後量、原因、非 FEFO | Int | — | 既有 | `int/test_waste_reports.py::test_each_report_filter_excludes_other_records_and_counts_before_pagination` |
| **TC-FR18-06** | FR-18（AD-22） | 期間內無異動但期初不為零的食材仍列出 | Unit | R-07 | 既有 | `unit/test_reports.py::test_opening_only_and_cross_period_reversal_balance` |
| **TC-NFR06-07** | NFR-06 | 參數錯誤（副檔名不是 `.dump`、檔案不存在、缺 `.counts`）時 exit 1，且不碰資料庫 | Ops | R-02 | **新增** | 三個參數化案例；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |
| **TC-NFR06-08** | NFR-06 | 全新 volume（沒有 `alembic_version`）可以還原；還原後 `alembic upgrade head` 正常 | Ops | R-02 | **新增** | 災難復原情境；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |

**P2 合計：** 19（既有 16、新增 3）

---

### P3（低）

| 個案 ID | 需求 | 測試內容 | 層級 | 風險 | 狀態 | 對應測試／備註 |
| --- | --- | --- | --- | --- | --- | --- |
| **TC-FR08-05** | FR-08 AC3 | 不同食材、不同單位不合併為單一數量 | Int | — | 既有（待核對） | `int/test_inventory_queries.py::test_overview_quantities_and_zero_history`；總覽每列一種食材並帶 `unit` |
| **TC-NFR06-10** | NFR-06 | `backups/` 被 git 忽略，備份檔不會被 commit | Shell | R-11 | **新增** | `git check-ignore backups/x.dump` exit 0；`ops/test_backup_restore.py` 程式已寫（11/29），尚未在演練環境執行 |
| **TC-NFR07-06** | NFR-07（AD-7） | 管理者調整帳號期間，同時的領用延遲變化 | Perf | R-09 | **新增** | 只記錄觀察值，不設門檻；有明顯影響再改 `key_share=True` |

**P3 合計：** 3（既有 1、新增 2）

---

## 執行策略

### 每個 PR：既有 CI（pytest＋Vitest）

- 全部 Unit、Int、Component 個案（P0～P3），包含 `test_concurrency.py` 與新增的 TC-FR01-06、TC-FR02-06、TC-FR04-02、TC-FR10-03、TC-FR12-04、TC-FR13-03、TC-NFR07-01。
- TC-SM-01、TC-SM-02 用 Playwright，目前在本機執行並錄影；要進 CI 時另加前端 E2E job。
- 不需新增 CI 工作；新檔放進 `backend/tests/` 就會被 `uv run pytest` 執行。

### 期末前手動執行（12/9～12/12）

- **Ops：** TC-NFR06-01～08、TC-NFR06-10，依「備份還原演練步驟」執行（第 0 步先檢查環境變數）。以 `pytest -m ops` 執行，預設不執行（deselect；在 `pyproject.toml` 註冊 marker，`addopts = "-m 'not ops'"`），避免 CI 或開發時誤觸還原。
- **Perf：** TC-NFR07-02～06，k6 對本機獨立環境，每個情境 3 分鐘，五個情境加上資料準備約 20～30 分鐘。
- 兩者的輸出（pytest 輸出、k6 summary JSON、`verify-stock` 輸出）存入測試報告附錄。

### 人工

- NFR-01 四頁尺寸檢查（不在本計畫範圍，見 CLAUDE.md）。
- 標「既有（待核對）」的個案（原 5 個；TC-FR12-01、TC-FR14-06 已於 11/29 補完，剩 TC-FR06-07、TC-FR08-05、TC-FR15-04），由各模組負責人看過斷言後更新狀態。

---

## 工作量估計（新增個案）

| 優先級 | 新增數 | 工作量 | 說明 |
| --- | --- | --- | --- |
| P0 | 4 | 約 12～20 小時 | TC-SM-01 跨三天 11 步；Ops 測試骨架與隔離環境 |
| P1 | 15 | 約 24～40 小時 | `seed-load-test`、k6 腳本、壓測報告、Ops 情境 |
| P2 | 4 | 約 3～6 小時 | 單一斷言或參數化 |
| P3 | 2 | 約 1～3 小時 | |
| 既有個案核對 | 95 | 約 4～8 小時 | trace 時逐一核對斷言 |
| **合計** | **25** | **約 44～77 小時** | **四人兼任約 1.5～3 週** |

**前提：** 不含測試報告撰寫；D-1 程式修正另於 `fix/waste-immediate-deduction-d1` 分支完成，仍需在隔離 PostgreSQL 可用後執行整合驗證。

---

## 實作排程

| 工作 | 負責人 | 目標日期 | 備註 |
| --- | --- | --- | --- |
| 測試計畫定稿、測試個案範本 | 黃予岑 | 11/30 | 範本見 [test-case-template.md](test-case-template.md) |
| TC-FR15-08 撰寫與驗證 | 郭明儒 | 12/5 | 個案及即時扣量程式已完成；等待隔離 PostgreSQL 驗證 |
| TC-FR01-06 權限矩陣、TC-FR02-06、TC-FR04-02 | 謝文佳 | 12/5 | 模組負責人 |
| TC-FR12-04、TC-FR13-03 | 黃予岑 | 12/5 | 模組負責人（`alerts`） |
| TC-FR10-03 | 黃予岑 | 12/5 | 模組負責人 |
| Playwright 環境建置 | 田珈榕 | 12/2 | 寫進 F 文件參、一 |
| TC-SM-01 §9 端到端情境（情境 B）、Demo 腳本與測試資料 | 田珈榕 | 12/7 | 第 7 步已改為驗證即時扣量及 WASTE 異動；修正後 E2E 待 Docker PostgreSQL 可用後執行 |
| TC-SM-02 管理者後台流程（情境 A） | 田珈榕 | 12/7 | |
| F 文件貳 整合測試 IT-01～IT-04（含說明影片） | 田珈榕 | 12/7 | 依泳道圖流程，共用 SRS 第 9 節資料 |
| F 文件貳 自動化測試 10 案 | 田珈榕 | 12/7 | 9 案為既有測試，直接填個案表格；TC-FR13-03 的測試程式由黃予岑 12/5 補上後再填 |
| 備份還原演練與 TC-NFR06-01～10 | 黃予岑 | 12/9 | 第 0 步先檢查環境變數 |
| `seed-load-test`（TC-NFR07-01） | 謝文佳 | 12/5 | |
| k6 腳本與壓測報告（TC-NFR07-02～07） | 謝文佳 | 12/12 | 每情境 3 分鐘，失敗率 < 1% |
| 單元與併發測試結果彙整 | 郭明儒 | 12/12 | 含 `test_concurrency.py` |
| 「既有（待核對）」5 案 | 各模組負責人 | 12/5 | |

---

## 工具與存取

| 工具 | 用途 | 需要的權限 | 狀態 |
| --- | --- | --- | --- |
| k6 | NFR-07 負載測試 | 謝文佳本機安裝（`winget install k6`） | 待安裝 |
| Docker Desktop＋Git Bash | NFR-06 演練 | 黃予岑本機 | 待確認 |

---

## 相互影響與回歸

| 模組 | 影響 | 回歸範圍 | 驗證方式 |
| --- | --- | --- | --- |
| `waste` | D-1 已改為確認即扣量並寫入紀錄，改變報廢建立流程 | `unit/test_waste.py`、`int/test_waste_reports.py`、`frontend/.../waste.test.tsx`、`alerts.test.tsx`（一鍵報廢） | 單元與前端測試通過；整合 DB 與 TC-SM-01 待環境可用 |
| `inventory`、`alerts` | NFR-07 若需補索引 | `int/test_migrations.py`、`int/test_stock_levels.py`、`int/test_inventory_queries.py` | Alembic 單一 head＋CI 全綠 |
| `cli` | 新增 `seed-load-test` | `int/test_seed_demo.py` | CI 全綠 |

**回歸策略：** 每個 PR 由既有 CI 跑全部 pytest 與 Vitest；Ops 與 Perf 只在期末前跑一次並存證據。

---

## 附錄 A：需求 → 個案對照

| 需求 | P0 | P1 | P2／P3 |
| --- | --- | --- | --- |
| FR-01 | 01、02、03、04、06 | 05 | |
| FR-02 | 02、03、04 | 01、05、06 | |
| FR-03 | | 01、02、03、05 | 04 |
| FR-04 | | （TC-FR06-08） | 01、02、03 |
| FR-05 | | 02、03、04、05、06 | 01 |
| FR-06 | 01、04、05 | 02、06、07、08 | 03 |
| FR-07 | 03、04、05 | 02、06 | 01 |
| FR-08 | 01 | 02、03、04 | 05 |
| FR-09 | | 03 | 01、02 |
| FR-10 | 01、02、04、05、06 | | 03 |
| FR-11 | 01、02、03、04、05 | 06 | |
| FR-12 | 02、05 | 01、03、04 | |
| FR-13 | 02、04 | 01、03、05 | 06 |
| FR-14 | 03 | 01、04 | 02、05、06 |
| FR-15 | 02、03、06、08、09 | 01、04、05、07 | |
| FR-16 | 02、04、05 | 01、03 | 06 |
| FR-17 | | 02、03 | 01 |
| FR-18 | | 01、02、03、04、05 | 06 |
| NFR-06 | 03 | 01、02、04、05、06、09 | 07、08、10 |
| NFR-07 | | 01、02、03、04、05、07 | 06 |
| SRS §9 | TC-SM-01 | TC-SM-02 | |

FR-04 沒有 P0／P1 的專屬個案；它的停用規則由 TC-FR06-08（P1）在確認入庫時驗證。

## 附錄 B：TC-SM-01 步驟（SRS 第 9 節）

固定資料：雞胸肉，安全量 10 公斤；批次 A 5 公斤、120 元、11/01 到期；批次 B 8 公斤、115 元、11/07 到期；都在冷藏庫 A；預警 3 天。

| 步驟 | Clock | 操作 | 預期結果 | 需求 |
| --- | --- | --- | --- | --- |
| 1 | 10/31 | 確認兩批進貨 | 實體量與可用量 13；A 即期、B 正常；沒有低庫存 | FR-06、FR-08、FR-12、FR-13 |
| 2 | 10/31 | 依建議領用 3 | 建議 A；A 剩 2、B 剩 8；可用量 10，出現低庫存 | FR-10、FR-11、FR-13 |
| 3 | 10/31 | 改選 B 領用 1 並填原因 | 成功，B 剩 7，異動 `is_non_fefo = true` | FR-10 AC4 |
| 4 | 10/31 | 從 A 領用 3 | 409 INSUFFICIENT_STOCK，庫存不變 | FR-11 AC1 |
| 5 | 11/01 | 查詢預警 | A 今日到期 | FR-12、§5.2 |
| 6 | 11/02 | 查詢預警與總覽；嘗試領用 A | A 過期，領用回 422；實體量 9、可用量 7 | FR-08、FR-10 AC5、§5.3 |
| 7 | 11/02 | 員工一鍵報廢 A 的 2 公斤 | A 歸零、移出預警；損失 240 元；歷史仍在 | FR-15（**D-1 修正後才能通過**） |
| 8 | 11/02 | 管理者盤點 B 實際 6 | 調整 -1，可查原因與操作者 | FR-16 |
| 9 | 11/02 | 兩人同時各領 B 的 4 | 至多一人成功，不產生負庫存 | FR-11 AC3（列鎖細節見 TC-FR11-03） |
| 10 | 11/02 | 重送同一筆進貨確認與報廢請求 | 只生效一次 | §5.5 |
| 11 | 11/02 | 員工嘗試盤點；管理者盤點 | 員工 403；管理者成功 | §4.1 |
| 結尾 | — | 執行 `verify-stock`；查詢 10/31～11/02 統計 | exit 0；期初＋進－領－廢＋調＝期末 | NFR-03、FR-18 |

數量前後對得上：步驟 3 後 B 剩 7，所以步驟 6 實體量 9（A 2＋B 7）、可用量 7；步驟 8 盤點 B 由 7 調成 6，差額 -1；步驟 9 時 B 只剩 6，兩人各領 4 至多一人成功。

## 附錄 C：程式骨架

**NFR-06 Ops 測試（隔離環境）：**

```python
# backend/tests/ops/test_backup_restore.py
import os, subprocess
import pytest

pytestmark = pytest.mark.ops  # pyproject 要註冊 ops，addopts 加 -m "not ops"
ENV = {**os.environ, "COMPOSE_PROJECT_NAME": "foodflow-opstest", "POSTGRES_PORT": "55432"}

@pytest.fixture(autouse=True)
def isolated_compose_only():
    # 演練步驟第 0 步：環境不對就不准呼叫任何腳本
    assert ENV["COMPOSE_PROJECT_NAME"] == "foodflow-opstest"
    assert ENV["POSTGRES_PORT"] == "55432"
    assert ":55432/" in os.environ["DATABASE_URL"]  # verify-stock 也要連演練資料庫
    assert ":55432/" in os.environ["TEST_DATABASE_URL"]  # root conftest 會用它蓋掉 DATABASE_URL

def run(*args):
    return subprocess.run(["bash", *args], env=ENV, capture_output=True, text=True, cwd=REPO_ROOT)

def test_restore_round_trip_matches_counts_and_verify_stock(seeded_opstest_db):
    backup = run("scripts/backup.sh")
    assert backup.returncode == 0, backup.stderr
    dump = parse_dump_path(backup.stdout)
    add_one_issue(seeded_opstest_db)          # 製造差異
    get_engine().dispose()                    # 關閉連線，否則 restore.sh 的連線檢查會拒絕
    restored = run("scripts/restore.sh", dump, "--yes")
    assert restored.returncode == 0, restored.stderr
    assert db_counts() == read_counts(dump)   # batches、transactions
```

**NFR-07 k6 門檻：**

```javascript
export const options = {
  scenarios: {
    query: { executor: 'constant-vus', vus: 8, duration: '3m', exec: 'query' },
    write: { executor: 'constant-vus', vus: 2, duration: '3m', exec: 'write' },
  },
  thresholds: {
    'http_req_duration{group:::query}': ['p(95)<3000'],
    http_req_failed: ['rate<0.01'], // 小組 11/23 確認：失敗率 < 1%
  },
};
```

---

## 附錄 D：參考資料

- 風險評分：`risk-governance.md`
- 優先級準則：`test-priorities-matrix.md`
- 測試層級：`test-levels-framework.md`
- 測試品質：`test-quality.md`

---

**產生者：** BMad TEA Agent　**流程：** `bmad-testarch-test-design`　**版本：** 4.0（BMad v6）
