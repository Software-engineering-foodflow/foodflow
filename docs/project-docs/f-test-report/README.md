# F 專案測試報告：撰寫說明

F 文件照老師的範例分成四章（壹 單元、貳 整合、參 END-TO-END、肆 壓力），加上備份還原演練。每個人只改自己的檔案，避免衝突；最後由郭明儒主編定稿，合併成 Word／PDF。

**E 測試計畫**（壹、測試計畫簡介：目的、範圍、方法、環境）是另一份文件，在 [docs/project-docs/e-test-plan.md](../e-test-plan.md)，由黃予岑負責，不在這個資料夾。

## 分工與檔案

| 章節 | 檔案 | 負責人 | 截止 |
| --- | --- | --- | --- |
| F 全份主編定稿 | 全部 | 郭明儒 | |
| 壹、單元測試彙整 | `1-1-*.md`（合併各模組個案） | 黃予岑 | |
| 壹、一 開頭（範圍與方法） | `1-1-0-intro.md` | 黃予岑 | 11/30 |
| 壹、一（一）帳號與基本資料 | `1-1-1-auth-master-data.md` | 謝文佳 | 12/5 |
| 壹、一（二）儲存位置與領用 | `1-1-2-storage-issue.md` | 黃予岑 | 已完成，**當範例看** |
| 壹、一（三）進貨與庫存 | `1-1-3-receipt-inventory.md` | 田珈榕 | 12/5 |
| 壹、一（四）預警 | `1-1-4-alerts.md` | 黃予岑 | 12/5 |
| 壹、一（五）報廢、盤點與統計 | `1-1-5-waste-stocktake-reports.md` | 郭明儒 | 12/5 |
| 壹、二 自動化測試 | `1-2-automation.md` | 黃予岑 | 12/5 |
| 貳、整合測試計畫 | `2-integration.md` | 田珈榕 | 12/7 |
| 參、END-TO-END 測試計畫 | `3-e2e.md` | 田珈榕 | 12/7 |
| 肆、壓力測試 | `4-stress.md` | 謝文佳 | 12/12 |
| 伍、備份與還原演練 | `5-backup-restore.md` | 黃予岑 | 12/9 |

## 怎麼寫單元測試個案

你的檔案裡已經列好每個個案的編號、需求、測試內容，以及對應的自動化測試函式。你要做的是把「（待填）」換掉：

1. **打開備註列出的測試函式**，看它準備了什麼資料、做了什麼操作、斷言了什麼。
2. **前置條件**：寫測試準備的資料、登入角色、系統日期。數量寫到三位小數。
3. **測試步驟**：一步一個動作，寫出輸入值。
4. **預期結果**：編號對應步驟，寫可以核對的值（狀態碼、錯誤代碼、數量），不要寫「正常」「成功」。
5. **實際結果、通過與否**：先留著，12/9～12/12 跑完測試再填。

寫法直接參考 `1-1-2-storage-issue.md`。欄位規則的完整說明在 `docs/_bmad-output/test-artifacts/test-case-template.md`。

標「新增」的個案還沒有測試程式，由模組負責人 12/5 前補上；標「待核對」的要確認測試裡真的有那項斷言。

## 交件方式

```powershell
git checkout main; git pull
git checkout -b docs/test-report-<章節簡述>   # 例如 docs/test-report-alerts
# 只改自己的檔案
git add docs/project-docs/f-test-report/<你的檔案>.md
git commit -m "docs(test): 撰寫 F 文件<章節名稱>"
git push -u origin docs/test-report-<章節簡述>
```

開 PR，reviewer 指定黃予岑。用 AI 協助的話，記得照 CONTRIBUTING 跑 ai-evidence。

## 參考資料

- E 測試計畫：`docs/project-docs/e-test-plan.md`
- 完整測試設計（120 個個案、風險、時程）：`docs/_bmad-output/test-artifacts/test-design-qa.md`
- 測試個案範本：`docs/_bmad-output/test-artifacts/test-case-template.md`
- SRS：`docs/project-docs/srs.md`
