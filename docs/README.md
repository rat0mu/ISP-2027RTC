# 文件索引

狀態：現行。本目錄是專案文件的入口。

## 文件

| 文件 | 內容 |
| --- | --- |
| [協作規範](../CONTRIBUTING.md) | 任務、分支、提交、PR、分工、工程規則、驗證與版本 |
| [Git 操作指南](git_guide.md) | 新成員初始化、每日指令、完整範例與常見問題 |
| [系統架構與元件選型](architecture.md) | 系統組成、元件選型、機構配置摘要、開發階段、待確認事項 |
| [設計決策](decisions.md) | DEC-001 起各項重大選擇的理由、代價與影響 |
| [介面規格](interfaces.md) | 機構、射頻與通訊介面（MECH、RF、COMM） |
| [鼻錐天線佈局](rf_antenna_layout.md) | C1 天線配置、待決事項、電氣要求與射頻驗證項目 |
| [CAD 說明](../mechanical/cad/README.md) | 航電艙模型各版本的尺寸、干涉檢查與限制 |
| [工具](../tools/README.md) | 文件連結檢查、連動檢查、專案儀表板 |

整體進度看根目錄 README 與 [專案儀表板](https://rat0mu.github.io/ISP-2027RTC/)；儀表板由上列文件自動產生。

## 唯一來源

每個主題只在下表的文件寫完整內容。其他文件需要提到時，只寫一句結論並連過去，不重抄數字或表格。這樣改一個地方就不會留下過時的副本。

| 主題 | 唯一來源 | 其他地方的寫法 |
| --- | --- | --- |
| 決策的理由、代價與狀態 | decisions.md | 寫「依 DEC-00X」並連結 |
| 元件選擇與選型狀態、PCB 各層用途、開發階段 | architecture.md | 根目錄 README 只放進度數字 |
| 介面（PCB 外形與孔位、遙測頻率、互報序列線） | interfaces.md | 寫介面編號並連結 |
| 天線位置、天線電氣要求、射頻驗證 | rf_antenna_layout.md | 寫「見 C1 配置」並連結 |
| CAD 版號、尺寸、間隙、干涉檢查 | mechanical/cad/README.md | 只寫現行版號並連結 |
| 團隊規則與分工 | CONTRIBUTING.md | 連結 |
| Git 指令與範例 | git_guide.md | 連結 |

## 連動修改規則

改了左欄的檔案，就要在同一個 PR 檢查右欄的檔案是否需要一起改。`tools/check_sync.py` 讀取這張表：PR 中左欄檔案有改、但右欄某個檔案沒改時，CI 的 docs-sync 會失敗，除非 PR 說明中寫出那個檔案路徑與不需修改的理由。以 `/` 結尾的路徑代表整個目錄。

新增、改名或刪除文件時，同時更新本表與上方兩張表。

| 改了 | 要一起檢查 | 原因 |
| --- | --- | --- |
| `docs/decisions.md` | `docs/architecture.md`、`README.md` | 決策的結論與元件狀態寫在 architecture.md；決策數量與狀態統計在根目錄 README |
| `docs/architecture.md` | `docs/decisions.md`、`README.md`、`website/avbay-site/js/data.js` | 選型改變要有對應決策；進度數字；展示網站的文字 |
| `docs/interfaces.md` | `docs/architecture.md`、`README.md` | 介面清單與待確認事項；介面數量 |
| `docs/rf_antenna_layout.md` | `docs/interfaces.md`、`mechanical/cad/README.md` | RF-001／RF-002 的天線引用；CAD 的天線佔位 |
| `mechanical/cad/` | `mechanical/cad/README.md`、`mechanical/README.md`、`docs/architecture.md` | CAD 版號、PCB 片數與機構摘要 |
| `mechanical/cad/README.md` | `mechanical/README.md`、`docs/architecture.md`、`docs/rf_antenna_layout.md` | 現行版號、鼻錐、天線座標 |
| `CONTRIBUTING.md` | `docs/git_guide.md`、`.github/pull_request_template.md` | 規則與操作說明、PR 模板 |
| `docs/git_guide.md` | `CONTRIBUTING.md` | 操作說明不得與規則矛盾 |
| `docs/README.md` | `tools/check_sync.py`、`AGENTS.md` | 文件結構改變時，連動檢查與給 AI 助手的說明要跟著改 |

## 文件維護

重要文件標示草案／現行／待驗證／歷史。歷史方案不留在文件內，靠 git 歷史追溯。文件移動時修正連結，並更新 tools/ 中讀取該文件的腳本。協作規則以 CONTRIBUTING.md 為準。
