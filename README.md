# 食序 FoodFlow

**系統 Demo 影片（YouTube）：<https://www.youtube.com/playlist?list=PLfCAtQE8cG1U>**

餐飲食材庫存與效期預警系統，國立中央大學軟體工程第 17 組期末專案。

餐廳的食材每批進貨日和到期日都不同，只記總量容易先用到新的、放到舊的過期。FoodFlow 以「批次」管理庫存：進貨時記下每批的到期日與位置，領用時建議先拿最早到期的（FEFO），快到期或庫存不足時在首頁提醒，每一筆增減都留下紀錄。

![預警首頁：過期、今日到期、即期與低庫存](docs/project-docs/images/home-alerts.png)

## 系統畫面

| FEFO 領用：依到期日建議先拿哪幾批 | 進貨審核：員工送審，管理者通過後入庫 |
| --- | --- |
| ![領用頁](docs/project-docs/images/issue-fefo.png) | ![進貨審核頁](docs/project-docs/images/receipt-approval.png) |

| 異動與統計：期間進貨、領用與報廢 |
| --- |
| ![異動與統計頁](docs/project-docs/images/reports.png) |

## 功能

| 模組 | 可以做什麼 |
| --- | --- |
| 帳號與權限 | 登入登出、員工帳號管理，分管理者與一般員工兩種角色 |
| 基本資料與儲存位置 | 食材、分類、供應商、儲存位置，整批移動位置 |
| 進貨與批次 | 進貨草稿、送審與審核、確認後建立批次、進貨沖銷 |
| 批次庫存查詢 | 全店庫存總覽、每批剩餘量與異動歷程 |
| 食材領用 | FEFO 建議、改拿其他批次須填原因、填錯可沖銷 |
| 效期與低庫存預警 | 過期、今日到期、即期、低庫存，從首頁直接處理 |
| 報廢與盤點 | 報廢登記、過期批次全數報廢、盤點差異調整 |
| 異動紀錄與統計 | 庫存異動查詢、期間進貨／領用／報廢統計 |

## 系統架構

- **前端：** React＋TypeScript＋Vite、Mantine、TanStack Query
- **後端：** Python 3.13＋FastAPI，分 Router／Service／Repository 三層，SQLAlchemy＋Alembic
- **資料庫：** PostgreSQL 17（Docker Compose）

庫存的增減都經過同一個 StockLedger，搭配交易與列鎖，避免多人同時領用時扣錯數量。

<details>
<summary>展開軟體架構圖</summary>

<img src="docs/project-docs/diagrams/d-software-architecture.png" alt="軟體架構圖：前端、API、Service、StockLedger、Repository 與 PostgreSQL" width="720">

</details>

## 專案文件

| 文件 | 內容 |
| --- | --- |
| [A 專案管理規劃](docs/A-軟體專案管理規劃文件-軟工期末.pdf) | 專案範疇、時程與分工 |
| [B 需求分析](docs/B-軟體需求分析文件-軟工期末.pdf) | 需求規格、使用案例、泳道圖、ER 圖、類別圖、循序圖 |
| [C 軟體設計](docs/C-軟體設計文件-軟工期末.pdf) | 子系統切割與系統架構 |
| [D 物件設計](docs/D-物件設計文件-軟工期末.pdf) | 各模組類別圖與循序圖 |
| [E 測試計畫](docs/E-測試計畫-軟工期末.pdf) | 測試範圍與策略 |
| [F 測試報告](docs/F-專案測試報告-軟工期末.pdf) | 單元、整合、端對端、壓力測試與備份還原結果 |
| [G AI 使用紀錄](docs/G-AI使用紀錄-軟工期末.xlsx) | 每次使用 AI 的內容與人工判斷，原始對話見 [ai-evidence](docs/ai-evidence/) |

開發過程採用 BMAD 流程，產出的需求、架構與故事放在 [docs/_bmad-output](docs/_bmad-output/)。[SRS](docs/project-docs/srs.md) 是需求的依據，協作規則見 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 組員

黃予岑（[@mintguesss](https://github.com/mintguesss)）、謝文佳（[@JOYJOY0122](https://github.com/JOYJOY0122)）、田珈榕（[@ChiaJungTien](https://github.com/ChiaJungTien)）、郭明儒（[@Westgwa](https://github.com/Westgwa)）｜指導教授：許智誠

## 資料夾

| 資料夾 | 內容 |
| --- | --- |
| `backend/` | 後端程式與測試 |
| `frontend/` | 前端程式與測試 |
| `scripts/` | 備份還原、壓力測試、文件與 AI 使用紀錄工具 |
| `docs/` | A～G 專案文件、BMAD 產出、AI 使用紀錄 |
| `_bmad/` | BMAD 設定 |

## 開發環境需求

| 工具 | 版本 | 用途 |
| --- | --- | --- |
| Python | 3.13 | 後端 |
| uv | 最新版 | 安裝 Python、管理後端套件 |
| Node.js | 24 LTS | 前端 |
| Docker（含 Docker Compose） | 最新版 | 執行 PostgreSQL 17 |

確認版本：

```bash
uv --version
node --version
docker --version
docker compose version
```

注意事項：

- **Node 版本：** 不可使用 Node 20。在 Node 20.17 上執行 `vite build` 會出現 `Cannot find native binding`，原因是 Node 版本，不要反覆重裝套件。Windows 可用 nvm-windows 或 fnm 切換版本。
- **Docker：** 啟動資料庫前，要先開啟 Docker Desktop。
- **Python：** 可用 `uv python install 3.13` 安裝。

## 從 clone 到跑起來

以下指令都從 repo 根目錄開始。

### 1. 設定

```bash
git config core.hooksPath .githooks
cp .env.example .env
```

產生 JWT 金鑰，把輸出貼到 `.env` 的 `JWT_SECRET=` 後面（至少 32 bytes，未設定時後端拒絕啟動）：

```bash
cd backend
uv sync --locked
uv run python -c "import secrets; print(secrets.token_urlsafe(48))"
cd ..
```

安裝 AI 使用紀錄自動化工具（文件 G 用，見 [scripts/ai-evidence/README.md](scripts/ai-evidence/README.md)）：

```powershell
cd scripts/ai-evidence
npm install
cd ../..
```

### 2. 資料庫

```bash
docker compose up -d --wait
```

會建立 `foodflow` 與測試用的 `foodflow_test`。測試資料庫的初始化腳本只在 volume 為空時執行；若你的 volume 比腳本舊，手動建立一次：

```bash
docker compose exec db psql -U foodflow -c "CREATE DATABASE foodflow_test"
```

### 3. 後端（http://localhost:8000）

```bash
cd backend
uv run alembic upgrade head
uv run python -m app.cli create-admin
uv run uvicorn app.main:create_app --factory --reload
```

`create-admin` 會互動詢問帳號、姓名與兩次密碼（密碼輸入不顯示）。帳號與姓名必填；密碼為 8～128 字元且不裁切空白。沒有預設帳密，也不提供公開註冊；後續員工由管理者在「員工帳號」頁新增。請勿將密碼放在命令列或版本控制中。

Schema 只由 Alembic 變更，應用程式啟動時不會自動執行 migration。確認：`curl http://localhost:8000/health` 回 `{"status":"ok","database":"ok"}`。

### 4. 前端（http://localhost:5173）

另開一個終端機：

```bash
cd frontend
npm ci
npm run dev
```

打開 http://localhost:5173 ，先以建立的管理者登入，首頁會顯示後端狀態。管理者可搜尋、新增、編輯、停用員工及重設密碼；帳號建立後固定。停用、降權、重設密碼及登出會使舊登入失效，最後一位有效管理者不能停用或降權。Vite 把 `/api` 與 `/health` 轉送到後端，所以維持同源、不開 CORS。

## 測試與檢查

CI（`.github/workflows/ci.yml`）跑的就是這些，開 PR 前先在本機跑過。

後端，在 `backend/` 內執行（整合測試需要資料庫正在執行，會清空 `foodflow_test`）：

```bash
uv run pytest
uv run ruff check .
uv run lint-imports
uv run alembic check
uv run alembic heads   # 只能有一個 head
```

前端，在 `frontend/` 內執行：

```bash
npm run lint
npx tsc --noEmit
npx vitest run
npm run build
npm run gen:api
git diff --exit-code -- src/shared/api/schema.d.ts
```

## 常用工作

| 工作 | 指令 | 位置 |
| --- | --- | --- |
| 新增 migration | `uv run alembic revision --autogenerate -m "說明"`，檢查產物後再 commit | `backend/` |
| 改 API 後更新前端型別 | `npm run gen:api`，並提交 `schema.d.ts`；衝突時不手動合併，rebase 後重新產生 | `frontend/` |
| 庫存核對 | `uv run python -m app.cli verify-stock`，有差異時以非零狀態結束 | `backend/` |
| 灌示範資料 | `uv run python -m app.cli seed-demo`，說明見下方 | `backend/` |
| Demo（單一 port） | 先在 `frontend/` 執行 `npm run build`，再於 `backend/` 執行 `uv run uvicorn app.main:create_app --factory --host 0.0.0.0`，打開 http://localhost:8000 （區網裝置改用本機 IP） | |
| 100 人容量測試 | `uv run uvicorn app.main:create_app --factory --host 0.0.0.0 --workers 4`，使用獨立壓測庫。[環境與重跑步驟](scripts/load-test/README.md#100-人容量目標) | `backend/` |
| 固定時間測跨日 | `.env` 設 `APP_FIXED_NOW=2026-11-18T09:00:00+08:00`（`APP_ENV=production` 時無效） | |
| 備份資料庫 | `scripts/backup.sh`，產物在 `backups/`，說明見下方 | repo 根目錄（Git Bash） |
| 還原資料庫 | 先停後端，`scripts/restore.sh backups/<檔名>.dump`，說明見下方 | repo 根目錄（Git Bash） |

### 示範資料

資料庫要已啟動並跑過 `uv run alembic upgrade head`。在 `backend/` 內執行（`APP_ENV=production` 時拒絕執行）：

```bash
uv run python -m app.cli seed-demo          # 資料庫已有資料時只提示，不做任何變更
uv run python -m app.cli seed-demo --reset  # 清空後重灌
uv run python -m app.cli verify-stock       # 灌完後應顯示「庫存核對通過」
```

內容是 5 個儲存位置、3 個供應商、5 個分類、13 種食材與 2 張已確認進貨單，涵蓋下列情境：

| 情境 | 食材或位置 |
| --- | --- |
| 已過期 | 鮮奶、冷凍蝦仁（各一批，另有正常批次） |
| 今日到期 | 鮮奶油 |
| 即期 | 雞胸肉（其中一批）、鮭魚片、冷凍水餃（其中一批）、醬油（其中一批） |
| 正常 | 雞胸肉（其中一批）、豬里肌、高麗菜、白米、醬油等 |
| 低於安全庫存量 | 雞蛋、沙拉油、起司片（完全沒有庫存） |
| 有兩個可用批次（可示範改選批次、非 FEFO） | 雞胸肉、豬里肌、高麗菜、白米、雞蛋 |
| 三種保存方式都有位置，且各有要注意的批次 | 冷藏 COLD-A、冷凍 FRZ-1、常溫 DRY-1 |
| 啟用但沒有庫存的位置 | COLD-B 備料冷藏櫃 |
| 已停用的位置 | DRY-2 舊儲藏室 |

- **日期：** 以 Clock 的當天（Asia/Taipei）相對計算，並依目前的預警天數調整，所以 `APP_FIXED_NOW` 也有效。到期狀態會隨日期變化，隔天或改過預警天數後，要重現上表的情境請加 `--reset` 重灌。預警天數為 0 時依規則不會有即期批次，指令會提示。
- **`--reset` 的範圍：** 會刪除帳號與預警設定以外的**所有**資料，包含你手動建立的進貨單、異動與報廢紀錄，無法復原。帳號與預警設定會保留。
- **操作者：** 異動記在停用的 `demo-seed` 帳號（顯示為「示範資料」）名下，這個帳號是停用的，無法登入，`--reset` 也不會刪除它。

### 備份與還原

兩支腳本都是 bash，Windows 請在 **Git Bash** 執行（PowerShell、cmd 不行）；從任何目錄呼叫都可以。`db` 容器要在執行中，帳號與資料庫名稱取自容器設定。

```bash
scripts/backup.sh                                          # 備份
scripts/restore.sh backups/foodflow-20261109-142535.dump   # 還原，會要求輸入 yes 確認
scripts/restore.sh backups/foodflow-20261109-142535.dump --yes   # 略過確認
```

- **備份：** 在 `backups/` 產生 `foodflow-YYYYmmdd-HHMMSS.dump`（`pg_dump` 自訂格式）與同名 `.counts`（當下的批次、異動筆數與 schema 版本），兩個檔案要放在一起，還原時都會用到。備份期間若有人寫入資料，腳本會刪除本次產物並失敗，稍後重試或先停後端即可。`backups/` 已列入 `.gitignore`，備份含帳號的密碼雜湊，**不要 commit 或外傳**。
- **還原步驟：**
  1. 先執行 `scripts/backup.sh` 保留目前資料，選錯檔時才救得回來。
  2. 停止後端（uvicorn）。腳本不會自己停後端；資料庫還有其他連線（後端、開著的 psql）時會拒絕還原，資料庫不會變更。
  3. 執行 `scripts/restore.sh <檔案>`，輸入 `yes` 確認。資料庫會換成備份的內容，之後自動執行 `verify-stock` 並比對批次與異動筆數是否與 `.counts` 相同，全部通過才以 0 結束。
  4. 重新啟動後端。
- **schema 版本不同會被拒絕：** 備份與目前資料庫的 migration 版本不同時，直接還原會留下備份之後才新增的表，所以腳本在動資料庫前就拒絕，並列出兩個版本。處理方式：在 `backend/` 內執行 `uv run alembic downgrade <備份的版本>`，再還原，完成後執行 `uv run alembic upgrade head`。全新、還沒跑過 migration 的資料庫不受此限制。
- **失敗時的資料狀態：** `pg_restore` 本身失敗時交易會回復，資料庫維持原狀。若是還原完成後的驗證（`verify-stock` 或筆數比對）失敗，資料庫**已經換成備份的內容**，不是還原前的狀態；要回到還原前，請用第 1 步做的備份再還原一次。
- 資料存在具名 volume `db-data`，`docker compose restart db` 或重開機後資料仍在；`docker compose down -v` 會刪除 volume，執行前先備份。

模組分層與規則見 [架構主幹](docs/_bmad-output/planning-artifacts/architecture/architecture-foodflow-2026-11-05/ARCHITECTURE-SPINE.md)。寫新模組時可參考 `backend/app/modules/health/`（router → service → repository 的完整範例）；前端參考 `frontend/src/features/health/`。

## 疑難排解

| 現象 | 原因與處理 |
| --- | --- |
| `Cannot find native binding` | Node 版本不對，改用 Node 24 後重新 `npm ci` |
| `JWT_SECRET 未設定或短於 32 bytes` | 依第 1 步設定 `.env` |
| 連資料庫卡住或逾時、`/health` 回 503 | `.env` 的連線字串要寫 `127.0.0.1`，不要寫 `localhost`（資料庫埠只綁 IPv4），請對照 `.env.example` |
| 整合測試連不上資料庫 | Docker Desktop 或容器沒有啟動，執行 `docker compose up -d --wait` |
| `database "foodflow_test" does not exist` | 舊 volume，依第 2 步手動建立 |
| Git Bash 內 `docker compose` 出現 `docker-credential-desktop` 找不到 | 只影響拉映像（例如第一次 `docker compose up`），改用 PowerShell 執行；`scripts/backup.sh`、`scripts/restore.sh` 用到的 `exec`、`cp` 不受影響 |
| Git Bash 內 `npm run`、`npx` 出現 `"node"` 不是內部或外部命令 | 改用 PowerShell 執行前端指令 |
| `npm audit` 回報 moderate | 來自開發工具；不要執行 `npm audit fix --force`，它會降級 ESLint 與 openapi-typescript |
