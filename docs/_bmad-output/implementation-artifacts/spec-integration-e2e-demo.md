---
title: '完成整合與端到端測試交付'
type: 'feature'
created: '2026-12-02'
status: 'in-progress'
route: 'dispatch'
baseline_commit: 'f801bbe921d19c9c6ea096e6c76f18f6ed3e502f'
review_loop_iteration: 0
context:
  - '{project-root}/docs/f-test-report/2-integration.md'
  - '{project-root}/docs/f-test-report/3-e2e.md'
  - '{project-root}/_bmad-output/test-artifacts/test-design-qa.md'
  - '{project-root}/docs/srs.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** FoodFlow 的整合與 E2E 測試交付尚未收尾：F 文件留有多處待填，沒有 Playwright 執行架構，Demo 步驟與資料準備也未整理成可重複操作的方式。

**Approach:** 沿用 SRS 第 9 節案例、既有 PostgreSQL 整合測試與 `seed-demo`，完成可重跑的測試及 Demo 流程，並補齊 F 文件貳、參兩章的策略、個案、結果與執行指引。所有會清除資料的流程限定在隔離的 `_test` 資料庫。報廢待審核流程仍在程式中時，相關 SRS 個案記為阻擋，不宣稱通過。

## Boundaries & Constraints

**Always:** 使用繁體中文文件；遵循 `test-design-qa.md` 個案編號及驗收值；整合測試使用真實 PostgreSQL 與既有 fixtures；E2E 對實際瀏覽器畫面操作；Demo 重用 `seed-demo` 提供的資料；提供可供人工確認的測試輸出與結果紀錄。

**Never:** 不修改 SRS 業務規則或移除報廢審核流程；不對開發或正式資料庫執行重設；不將 E2E 自動化加入 CI，除非既有設計決策另行核准；不將憑證寫入 repo。

</frozen-after-approval>

## Code Map

- `docs/project-docs/f-test-report/2-integration.md` -- 已有 IT-01～IT-04 流程草稿和 10 個自動化個案清單；補環境、策略、逐案測試表、實際狀態及影片欄位。
- `docs/project-docs/f-test-report/3-e2e.md` -- TC-SM-01／02 的文件骨架；補目標、操作與預期值、環境、執行和錄影方式。
- `_bmad-output/test-artifacts/test-design-qa.md` -- SRS 對照、TC-SM-01 11 步流程及 D-1 報廢阻擋條件的來源。
- `backend/tests/integration/conftest.py` -- Alembic 真實 DB 初始化與每測試清空；要求資料庫名稱以 `_test` 結尾。不能拿來直接跑連續手動 Demo。
- `backend/tests/integration/factories.py`、`backend/tests/integration/test_*.py` -- 現有資料工廠及進貨、領用、預警、報廢、盤點、併發測試；沿用並核對已有斷言。
- `backend/app/cli.py`、`backend/tests/integration/test_seed_demo.py` -- `seed-demo [--reset]` 會按 `APP_FIXED_NOW` 產生跨模組示範資料；重設會清除資料，僅在隔離資料庫使用。
- `frontend/package.json`、`frontend/vite.config.ts` -- 目前只有 Vitest，無 Playwright 設定；Vite 將 `/api` 與 `/health` 代理至本機後端。

## Tasks & Acceptance

**Execution:**
- [x] `frontend/package.json`、`frontend/package-lock.json`、`frontend/playwright.config.ts` -- 加入本機 Playwright 指令與設定，不接 CI。
- [x] `frontend/e2e/` -- 實作 TC-SM-01 第 1–6、8–11 步與 TC-SM-02 瀏覽器流程、跨日時鐘階段、隔離資料前置步驟及錄影輸出；第 7 步報廢以明確 D-1 原因 skipped。
- [x] `scripts/demo/`、`docs/project-docs/f-test-report/demo-script.md` -- 提供資料庫名稱防呆的 Demo 初始化腳本與主持人逐步講稿，使用既有示範資料並說明必要帳號建立方式。
- [x] `docs/project-docs/f-test-report/2-integration.md` -- 完成 IT-01～04 執行指引及 10 個自動化個案表；逐案連結現有測試，未實作或受 D-1 阻擋者如實標記。
- [x] `docs/project-docs/f-test-report/3-e2e.md` -- 填妥兩個情境、Playwright 指令、資料重設限制及測試結果／影片輸出位置；本次執行狀態如實標為待驗證／D-1 阻擋。

**Acceptance Criteria:**
- Given 專用且名稱符合 `_test` 的資料庫與本機服務，when 執行 Playwright 指令，then TC-SM-02 通過並保存影片；TC-SM-01 執行 D-1 允許的步驟，報廢段以明確原因標示阻擋，不得宣稱整個情境通過。
- Given `seed-demo` 與固定系統日期，when 執行 Demo 初始化流程，then 可重現 SRS 第 9 節的雞胸肉、批次、預警及庫存數值，且腳本拒絕非 `_test` 目標資料庫。
- Given F 文件貳、參章，when 組員照文件操作，then 可知道環境需求、前置資料、步驟、預期結果、執行命令、結果與證據位置；不得把待審核流程下的報廢案例標為通過。
- Given 整合測試套件，when 執行新增或被修改的個案，then PostgreSQL 整合測試通過，且每個案例結束後 fixture 清理資料。

## Implementation Notes

- Playwright config/runner, guarded demo seeding, demo script, and F report chapters are implemented. TC-SM-01 runs allowed steps across three fixed-clock phases; only waste step 7 is skipped under D-1. TC-SM-02 has an independent clean seed run.
- Added FR-13 AC3 alert refresh coverage after receipt, issue, and stocktake, including returned available, safety, and shortfall quantities; the waste transition remains explicitly D-1 skipped.
- Verified: `npm test -- --maxWorkers=2` (22 files, 320 tests), `npm run test:guards` (2 guard tests), `npm run build`, Playwright discovery (7 cases), and Python `py_compile` for `test_alerts.py`.
- PostgreSQL-backed integration execution and actual Playwright browser/video execution remain unverified: Docker daemon is unavailable, the repository root `.env` is absent, and no isolated DB/accounts are configured. No Playwright video artifacts were generated. The front-end build reports only the existing large-chunk advisory.

## Spec Change Log

## Review Triage Log

- `frontend/e2e/integration.spec.ts:226` ? **medium (patch)**: TC-SM-02 used `/.*/` for a category option, matching multiple items and failing strict selection; changed to explicit `??`.
- `frontend/e2e/integration.spec.ts:29-36` ? **low (patch)**: TC-SM-01 did not check initial A/B expiry badges; added `??` and `??` checks on batch details.
- `frontend/e2e/integration.spec.ts:96-106` ? **medium (patch)**: the 11/02 E2E did not verify the visible low-stock alert; added chicken alert and 7/10/3 quantity assertions.
- `frontend/e2e/integration.spec.ts:148-178` ? **medium (patch)**: the concurrency conflict was checked without its latest remaining quantity; added the expected `2.000` alert check.
- `frontend/e2e/integration.spec.ts:184-201` ? **false**: concern that receipt replay could duplicate inventory is disproved by `backend/tests/integration/test_goods_receipts.py::test_two_lines_atomic_confirmation_and_replay`, which replays confirmation then asserts exactly two batches and transactions.
- `frontend/e2e/integration.spec.ts:148-201, 285-301` ? **medium (patch)**: period-summary checks could accept values in the wrong metric or omitted TC-SM-02 opening/receipt/loss metrics; now checks transaction metrics in their column and opening/closing in their own cell.
- `frontend/e2e/integration.spec.ts:148-201` ? **medium (patch)**: TC-SM-01 report values were checked row-wide; moved checks into the transaction and balance cells.
- `backend/tests/integration/test_alerts.py:293-363` ? **medium (patch)**: FR-13 transition checks only looked for a LOW_STOCK item; now verifies available quantity, safety quantity, and shortfall at both low-stock states.
- `frontend/e2e/integration.spec.ts:274` ? **false**: the locator uses a JavaScript template literal, so `${ingredientName}` is interpolated at runtime rather than searched as literal braces.
- `frontend/tests/db-guards.test.mjs` ? **medium (patch)**: neither destructive-path `_test` guard had automated regression coverage; added Node tests proving both the E2E and PowerShell demo entry points reject a regular DB URL before the mocked migration marker is created.

## Verification

**Commands:**
- `cd backend; uv run pytest tests/integration` -- expected: all integration cases pass against configured disposable test database.
- `cd frontend; npm test` -- expected: existing component tests pass.
- `cd frontend; npm run test:e2e` -- expected: eligible E2E cases pass and recording artifacts are produced; D-1 blocked case is reported as skipped with reason.

**Manual checks:** Review generated video paths and confirm the F report links resolve; verify the Demo reset script refuses any database without the `_test` suffix.
