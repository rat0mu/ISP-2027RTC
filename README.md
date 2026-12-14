# 2027RTC Avionics

2027 台灣盃火箭航電團隊的開發專案，集中管理電路、MCU 韌體、PC 地面站、機構與驗證資料，方便成員協作與交接。

> 目前為架構與選型階段：主備架構、MCU 與感測器已選定，硬體、韌體與地面站尚未開始實作。

## 目前進度

最後更新：2026-12-14。詳細圖表與清單見 [專案進度與狀態](docs/status.md)。

```mermaid
flowchart LR
  A["需求與規則"] --> B["架構與選型"] --> C["介面定義"]
  C --> D["原型與韌體"] --> F["板級驗證"]
  C --> E["硬體設計"] --> F
  F --> G["整機與飛行驗證"]
  classDef done fill:#2da44e,stroke:#1a7f37,color:#ffffff
  classDef doing fill:#d4a72c,stroke:#9a6700,color:#1f2328
  classDef todo fill:#afb8c1,stroke:#6e7781,color:#1f2328
  class B done
  class A,C doing
  class D,E,F,G todo
```

| 項目 | 狀態 | 說明 |
| --- | --- | --- |
| 設計決策 | 🟡 3／7 已由團隊確認 | DEC-004 至 DEC-007 待確認 |
| 元件選型 | 🟡 11／18 採用 | 無線電與資料記錄仍是候選 |
| 介面規格 | 🟡 4 筆草案 | 接頭腳位、電源、點火、遙測封包尚未建立 |
| 機構 | 🟡 概念模型 v0.12 | 下一版改為 4 片 PCB |
| 硬體、韌體、地面站 | ⚪ 未開始 | — |

🟢 完成　🟡 進行中或草案　⚪ 未開始。文件狀態不代表硬體或飛行驗證完成。

## 需求

- Git、GitHub 帳號與文字編輯器。
- 參與開發時所需的儲存庫權限與審查安排。

各子系統的開發工具將隨實作補充，記錄在各目錄的 README。

## 使用方式

新成員請先依照 [新成員初始化指南](docs/repo_setup.md) 準備本機環境，再依 [協作流程範例](docs/workflow_examples.md) 走第一個任務。

取得專案後，可先確認本機狀態與目前分支：

```bash
git status
git branch --show-current
```

開發流程：**Issue → 任務分支 → 修改與驗證 → PR 審查 → 合併至 main**。

## 相關文件

- [文件索引](docs/README.md)：架構、介面、設計決策與協作流程。
- [協作規範](CONTRIBUTING.md)：分支、提交、PR 與審查要求。
- [測試與版本](docs/testing.md) · [常見問題](docs/git_workflow.md#常見問題)。

## 授權

授權待團隊決定；第三方資產保留各自的來源與授權資訊。
