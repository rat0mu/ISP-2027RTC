# 輔助工具

目前提供：

- check_docs.py：檢查 Markdown 的本地連結與標題錨點，不存取外部網站。
- check_sync.py：依 [docs/README.md 的連動修改規則](../docs/README.md#連動修改規則) 檢查相關文件是否一起修改，見下方 [連動檢查](#連動檢查)。
- build_dashboard.py：由 repo 文件與 git 紀錄產生專案儀表板網頁，見下方 [專案儀表板](#專案儀表板)。

## 本機執行

Python 3.10 以上，不需第三方套件。在 repo 根目錄執行：

~~~bash
python tools/check_docs.py
~~~

電腦使用 python3 命令時，改用 `python3 tools/check_docs.py`。成功時退出碼為 0；找到缺少的目標或錯誤錨點時為 1，輸出會指出來源文件與問題連結。

## GitHub 執行

.github/workflows/docs-check.yml 會在 push、pull_request 或手動觸發時執行同一支腳本，工作流程名稱為 Documentation，job 名稱為 docs-links。要把它設為 main 的必要檢查，需在 GitHub 的分支保護中另外設定。

## 範圍與限制

- 支援行內連結與圖片、參考式連結、# 開頭的標題，以及明確的 HTML id／name。
- 跳過程式碼區塊與外部網址；不檢查 setext 標題與複雜的 HTML 連結。
- 這項檢查不驗證程式功能、電路正確性或系統適用性。

## 連動檢查

check_sync.py 讀取 docs/README.md「連動修改規則」表：PR 中改了左欄的檔案、但沒有改右欄的某個檔案時，列出缺少的檔案並以退出碼 1 結束。若該檔案確定不需修改，在 PR 說明寫出它的路徑與理由，檢查就會通過。

~~~bash
python3 tools/check_sync.py                         # 與 origin/main 比較
python3 tools/check_sync.py --body-file pr_body.txt # 一併讀取 PR 說明草稿
~~~

.github/workflows/docs-check.yml 的 docs-sync job 在每個 PR 執行，PR 說明修改後也會重跑。要設為必要檢查，需在分支保護中另外設定。

限制：只比對檔案層級，不檢查內容是否真的一致；PR 說明只要出現檔案路徑就視為已說明，審查人仍要確認理由。規則表要隨文件結構維護。

## 專案儀表板

build_dashboard.py 讀取以下來源，產生深色風格的單頁網站（index.html 與 data.json）：

| 儀表板內容 | 來源 |
| --- | --- |
| 設計決策與狀態 | docs/decisions.md 各 `## DEC-` 段落的「狀態」行 |
| 元件選型、系統架構圖 | docs/architecture.md「元件選型」下各 `###` 小節表格的「項目」「選擇」「狀態」「依據」欄 |
| 介面規格 | docs/interfaces.md 表格中編號為 `XXX-000` 格式的列 |
| 待確認事項 | docs/architecture.md 的「待確認」清單 |
| 分工 | CONTRIBUTING.md 的分工表 |
| 目錄實作狀態、開發階段 | 各目錄 README 的「狀態：」行，以及上述資料的統計 |
| 最近活動 | git 紀錄（main 的 first-parent 歷史；PR 顯示標題，不顯示作者） |

本機產生並預覽：

~~~bash
python3 tools/build_dashboard.py
~~~

輸出預設在 tools/output/dashboard/（已被 Git 忽略），用瀏覽器開啟其中的 index.html。可用 `--out` 指定輸出目錄、`--activity` 指定最近活動筆數。沒有解析到決策、元件或介面時，退出碼為 1。

網頁模板在 dashboard/index.html；腳本把資料嵌入模板後輸出。要改版面改模板，要改內容改來源文件，不要直接修改輸出檔。

.github/workflows/dashboard.yml 在 PR 時只建置，main 更新時建置並發布到 GitHub Pages。第一次使用前，需由有權限的成員在 repo 的 Settings → Pages 把 Source 設為 GitHub Actions。

限制：

- 來源文件的標題、欄位名稱或狀態用詞改變時，解析可能失準；改格式時同步修改腳本，並重新產生確認。
- 開發階段的狀態由規則推算（例如目錄 README 寫「尚未」即視為未開始），只反映文件內容。
- 儀表板顯示的是文件狀態，不代表硬體、韌體、整機或飛行驗證完成。

## 其他工具

未來增加建置、解碼或分析工具時，補充輸入、輸出、相依與執行方式，使用可設定路徑；臨時產物放 output/。
