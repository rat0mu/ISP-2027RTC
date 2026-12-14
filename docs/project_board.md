# 工作追蹤看板

狀態：草案。關卡 G0 至 G3 與欄位為提案，待團隊確認後再定為現行。

團隊用 GitHub Issues 記錄所有工作，用 GitHub Projects 看板統整進度與負責人。資料只有一份：大家照常開 Issue、發 PR，看板自動更新，不另外維護清單。

協作要求以 [CONTRIBUTING.md](../CONTRIBUTING.md) 為準；開 Issue 到合併的寫法見 [協作流程範例](workflow_examples.md)。

## 看板上的資訊從哪裡來

| 想知道 | 來源 | 誰負責填 |
| --- | --- | --- |
| 有哪些工作 | Issue，用「任務」模板建立 | 任何成員 |
| 誰在做 | Issue 的 Assignees | 執行者自己，或由整合負責人指派 |
| 屬於哪個關卡 | Issue 的 Milestone | 開 Issue 的人 |
| 屬於哪個部件 | 看板的「部件」欄位 | 開 Issue 的人 |
| 原型線還是 PCB 線 | 看板的「工作線」欄位 | 開 Issue 的人 |
| 進度 | 看板的 Status，加上 Issue 內的驗收條件勾選數、子 Issue 完成數 | 執行者 |
| 做完了沒 | PR 寫 `Closes #編號`，合併時 Issue 自動關閉，看板自動移到 Done | 執行者 |
| 卡住了 | `blocked` label，並在 Issue 留言寫明卡在哪個 Issue | 執行者 |

## 關卡（Milestone）

| Milestone | 完成條件 | 完成後放行 |
| --- | --- | --- |
| G0 腳位與電源前置 | 腳位表 v0、電池組態、點火方案、接頭料號與實測高度都有結論，並寫入文件或決策紀錄 | 開始畫原理圖 |
| G1 原理圖審查 | 各板 ERC 通過、另一位成員審查、韌體人員核對腳位、點火電路經第二人審查 | 開始佈線 |
| G2 原型結果 | 感測器讀值、匯流排速率、供電與電流、無線電鏈路、記錄方式、最大加速度模擬都有紀錄 | 釋出佈線結果 |
| G3 製板前 | DRC 通過、機構尺寸與干涉確認、BOM 與庫存核對 | 下單製板 |

原型線與 PCB 線同時進行；G2 完成前不下單製板。日期確認後填入各 Milestone 的 due date。

## Label

只用以下幾種，避免各自新增。需要新 label 時先在 Issue 提出。

| Label | 用途 |
| --- | --- |
| `area:hardware` | 原理圖、PCB、零件庫 |
| `area:firmware` | MCU 韌體 |
| `area:ground` | 地面站與接收端 |
| `area:mechanical` | CAD 與裝配 |
| `area:system` | 決策、介面、模擬、規則確認 |
| `area:test` | 測試與驗證 |
| `blocked` | 等待其他工作或外部資訊，留言寫明原因 |
| `safety-critical` | 點火、電源保護等，合併前需設計者以外的第二人審查 |

文件任務沿用 GitHub 預設的 `documentation`，問題回報沿用 `bug`。

## 看板設定

### 欄位

| 欄位 | 類型 | 選項 |
| --- | --- | --- |
| Status | 內建 | Todo、In Progress、In Review、Done |
| 部件 | Single select | 主系統、備援、電源、通訊、地面站、機構、整合 |
| 工作線 | Single select | 原型、PCB、整合 |
| 審查人 | Text | 填 GitHub 帳號 |
| 目標日期 | Date | 預計完成日 |

Assignees、Milestone、Labels、Linked pull requests、Sub-issues progress 為內建欄位，在檢視中開啟顯示即可。

### 檢視

| 檢視 | 版面 | 設定 | 用途 |
| --- | --- | --- | --- |
| 看板 | Board | 欄依 Status | 每週例會逐欄過 |
| 依人員 | Table | Group by Assignees | 看每個人手上的工作與負荷 |
| 依關卡 | Table | Group by Milestone | 看 G0 至 G3 還差什麼 |
| 依部件 | Table | Group by 部件 | 看各板與各子系統的狀態 |
| 卡住的 | Table | Filter `label:blocked` | 例會優先處理 |
| 時程 | Roadmap | 日期用目標日期，Group by 工作線 | 看原型與 PCB 兩條線是否對得上 |

### 自動化（Workflows）

在看板右上角選單的 Workflows 開啟：

- Auto-add to project：本 repo 的新 Issue 自動加入看板。
- Item added to project：Status 設為 Todo。
- Item closed、Pull request merged：Status 設為 Done。
- Item reopened：Status 設為 In Progress。

## 每個人要做的

1. 開工作一律用「任務」模板開 Issue，並設定 Assignees、Milestone、Labels，在看板填部件與工作線。
2. 開始做時把 Status 改為 In Progress；開 PR 等審查時改為 In Review。
3. PR 說明寫 `Closes #編號`。
4. 大任務拆成子 Issue（Issue 頁面的 Create sub-issue），看板會顯示完成比例。
5. 卡住時加 `blocked` label 並留言原因；解除後移除。

整合負責人每週例會前檢查：沒有 Assignee 或 Milestone 的 Issue、`blocked` 的 Issue、In Review 超過一週的 PR。

## 限制

- 看板只反映大家填的內容；欄位沒填，統計就不準。
- 看板的 Done 表示 Issue 已關閉，不代表硬體、整機或飛行驗證完成；驗證程度依 [測試與版本](testing.md) 的說法記錄在 PR。
- Label、Milestone 與看板要由有權限的成員在 GitHub 上實際建立；本文件只是規則。

返回 [文件索引](README.md)。
