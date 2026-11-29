# AI 使用紀錄草稿：/bmad-testarch-test-design

> AI 依對話紀錄自動起草。**請本人檢查每一列**，特別是「人工判斷與修正」與「採用程度」；確認後把「狀態」改成「已確認」。
> 「軟工活動」只能填：需求、設計、程式、測試、除錯、審查、文件、管理；「採用程度」只能填：直接採用、小幅修改、大幅修改、僅參考、不採用。不需要的列整段刪掉。

## 1

- 日期：2026-11-23
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：產出系統層級測試設計（測試計畫）：風險評估、119 個測試個案與 SRS 需求對照、開始與結束條件、執行排程
- AI 工具／BMad 技能：Claude Code＋bmad-testarch-test-design（TEA）
- Prompt 重點：系統層級；範圍涵蓋全部 FR 與 NFR-06 備份還原、NFR-07 負載測試；併發正確性以既有 test_concurrency.py 列為既有測試；每個個案對應 SRS 需求編號
- AI 產出摘要：`_bmad-output/test-artifacts/` 的 test-design-qa.md（12 項風險、119 個個案，既有 95、新增 24；11/29 補 TC-SM-02 後為 120 個、新增 25，見第 3 列）、test-design-architecture.md、foodflow-handoff.md、test-design-progress-system.md
- 人工判斷與修正：指定系統層級與測試範圍，輸出改放 `_bmad-output/test-artifacts/`。AI 發現報廢程式有待審核流程、與 SRS FR-15 不符，小組討論後決定改程式不改 SRS（D-1），TC-FR15-08 照 SRS 保留並暫緩執行；還原演練改在獨立 compose 環境，避免覆蓋開發資料庫（D-2）；NFR-07 原本無負責人，指派謝文佳，並由小組確認失敗率 < 1%、每情境 3 分鐘的補充門檻（D-3）；依小組分工補上職責章節
- 採用程度：小幅修改
- 截圖／檔案：docs/ai-evidence/20261123-mintguesss-7d7ecf31/turn-02.png、docs/ai-evidence/20261123-mintguesss-7d7ecf31/turn-03.png、docs/ai-evidence/20261123-mintguesss-7d7ecf31/transcript.md
- 對應文件章節：E 測試計畫
- 狀態：已確認

## 2

- 日期：2026-11-23
- 成員：黃予岑
- 軟工活動：測試
- 具體工作：建立全組共用的測試個案範本與填寫規則
- AI 工具／BMad 技能：Claude Code＋bmad-testarch-test-design（TEA）
- Prompt 重點：欄位為個案編號、需求編號、前置條件、測試步驟、預期結果、實際結果、通過與否，並附 UC-11 領用的填寫範例
- AI 產出摘要：`_bmad-output/test-artifacts/test-case-template.md`：欄位填寫規則、空白範本、TC-FR11-02 跨兩批次 FEFO 領用範例（資料取自 SRS 第 9 節）
- 人工判斷與修正：由我指定七個欄位與 UC-11 範例；確認範例的實際結果標明為示範寫法、不是實際執行紀錄；把測試計畫、E 文件、team-tasks、A／B 文件、epics、架構主幹與其審查紀錄、spec-chore-ui-shell 中的 Ken 統一為黃予岑、ChiaJungTien 統一為田珈榕（GitHub 帳號不變；ai-log.md 依規定不改，其他舊 spec 與 memlog 維持原樣）
- 採用程度：直接採用
- 截圖／檔案：docs/ai-evidence/20261123-mintguesss-7d7ecf31/turn-03.png、docs/ai-evidence/20261123-mintguesss-7d7ecf31/transcript.md
- 對應文件章節：E 測試計畫
- 狀態：已確認
