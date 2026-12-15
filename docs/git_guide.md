# Git 操作指南

本文件是操作說明：新成員初始化、每日指令、完整範例與常見問題。規則以 [協作規範](../CONTRIBUTING.md) 為準，這裡不重複規則。

## 新成員初始化

團隊 repo 已經建立，不需要自己 git init 或推送初始提交。

1. 把 GitHub 帳號告訴維護者，請他邀請你成為協作者，並到 GitHub 或 Email 接受邀請；接受前無法推送分支。
2. 安裝 Git（Windows 可用 Git Bash 或 VS Code 終端機），以 `git --version` 確認。
3. 取得專案。建議不要放在 OneDrive、Google Drive 等同步資料夾內，避免同步程式與 Git 同時改檔案。

   ~~~bash
   git clone https://github.com/rat0mu/ISP-2027RTC.git
   cd ISP-2027RTC
   ~~~

4. 設定提交身分（只套用於這個 repo，會出現在提交紀錄中；可用 GitHub 的 noreply 地址）：

   ~~~bash
   git config user.name "你的名字"
   git config user.email "你的 Email"
   ~~~

5. 確認 `git remote -v` 指向團隊 repo、`git status` 在 main 且工作區乾淨。
6. 選用：安裝 Python 3.10 以上，執行 `python tools/check_docs.py`，看到 0 errors 表示文件連結正常（見 [工具說明](../tools/README.md)）。
7. 依序閱讀根目錄 README、[協作規範](../CONTRIBUTING.md) 與自己負責模組的目錄 README，然後照下方範例走第一個任務。

偏好圖形介面時可用 GitHub Desktop 的 Clone repository，仍要確認提交使用的姓名與 Email。

## 每日指令

開始新任務（先確認工作區乾淨）：

```bash
git status
git switch main
git pull --ff-only origin main
git switch -c docs/rf-433-regulation
```

繼續昨天的任務，並帶入 main 的新內容：

```bash
git switch docs/rf-433-regulation
git pull --ff-only
git fetch origin
git merge origin/main
```

檢查、提交、推送：

```bash
python tools/check_docs.py
python tools/check_sync.py
git status
git diff
git add docs/architecture.md docs/interfaces.md
git diff --cached
git commit -m "docs: 補上 433 MHz 的使用條件與比賽規則"
git push -u origin docs/rf-433-regulation
```

- 只 `git add` 這次任務改到的檔案，不要用 `git add .`。新增檔案不會出現在一般 git diff，要一起看 git status。
- 第一次 push 用 -u 設定追蹤，之後用 git push 即可；PR 會隨同一分支更新，不用重開。
- `check_sync.py` 會列出依 [連動修改規則](README.md#連動修改規則) 應該一起檢查、但這次沒改的文件。

合併後同步並清理：

```bash
git switch main
git pull --ff-only origin main
```

## 完整範例：文件任務

情境：architecture.md 寫著「433 MHz 在台灣的使用條件尚未確認」，成員 A 要查清楚。編號 #12、成員 A、B 都是虛構的。

| 步驟 | 做什麼 | 產出 |
| --- | --- | --- |
| 1 | 用「任務」模板開 Issue：目的、範圍、交付物、驗收條件、執行者與審查人 | Issue #12 |
| 2 | 從最新 main 開分支 `docs/rf-433-regulation` | 分支 |
| 3 | 修改 architecture.md 與 RF-002，跑兩支檢查，提交推送 | commit |
| 4 | 開 PR，照模板填，寫 `Closes #12`，指定成員 B 審查 | PR |
| 5 | 成員 B 留意見，成員 A 在同一分支修正再推送 | 更新後的 PR |
| 6 | 維護者 squash merge，大家同步 main，刪除分支 | main 上的成果 |

Issue 的驗收條件寫成可檢查的句子，例如：

```markdown
- [ ] 寫出可用頻率範圍與功率上限，附來源連結或文件名稱與頁碼。
- [ ] 寫出比賽規則的相關條文編號；沒有規定就寫「未規定」。
- [ ] 查不到的項目寫「尚未確認」與原因。
```

PR 的驗證欄寫實際做過的事：

```markdown
- 驗證方式：python tools/check_docs.py、python tools/check_sync.py；逐一開啟來源連結。
- 結果：文件檢查 0 個錯誤；來源連結皆可開啟。
- 尚未完成：比賽規則第 ＿ 條的解讀尚未向主辦單位確認。
```

### 機構任務的不同之處

- 同一個 CAD 模型同一時間只由一人編輯；開工前在 Issue 留言。
- 模型由腳本產生，腳本、模型、預覽圖、mechanical/cad/README.md 與受影響的介面（例如 MECH-001）放在同一個 PR。
- CAD 在 GitHub 看不出差異，PR 一定附修改前後的圖與干涉檢查結果。

### 會改變設計選擇的任務

把「模擬或實驗」和「依結果做決定」分成兩個 PR，例如先 `experiment/max-accel-sim` 放輸入檔與結果，再 `docs/accel-range` 更新 architecture.md 的元件表與備註。要改成「採用」需經團隊確認，PR 裡寫明是誰、在哪次討論確認的。

## 常見問題

**commit 與 push 有什麼不同？** commit 是本機紀錄，push 才傳到遠端；仍要經 PR 合併才進 main。

**git pull origin main 會切到 main 嗎？** 不會，它把遠端 main 整合進目前分支。先用 `git branch --show-current` 確認位置。

**git push 失敗怎麼辦？** 先讀完整錯誤，確認是版本落後、權限、認證、分支名稱或保護規則。不要用 force push 覆蓋共同分支。

**merge 衝突怎麼辦？** 用 git status 找衝突檔，理解兩邊改動後解決；程式重新建置測試，硬體與機構重新開啟檢查。要取消未完成的 merge 用 `git merge --abort`。

**加錯檔案到暫存，還沒 commit？** `git restore --staged 路徑` 取消暫存，保留修改。

**check_sync.py 說某個文件要一起改，但這次真的不需要？** 在 PR 說明的「連動檢查」寫出該檔案路徑與不需修改的理由，CI 就會通過。

**目前沒有測試程式，PR 要怎麼填？** 寫實際做過的檢查（連結檢查、閱讀審查）；不適用要說明原因，需要但沒做就寫「尚未執行」。

## 官方參考

- [Clone 儲存庫](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository)
- [設定提交 Email](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address)
- [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
