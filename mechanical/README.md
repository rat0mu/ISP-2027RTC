# 機構

狀態：概念模型 avbay v1.8（現行；天線為 C1 配置，位置見 [鼻錐天線佈局](../docs/rf_antenna_layout.md)）。avbay v1.9 是 2026-12-12 的結構修改提案，尚未審查。檢查用鼻錐為航電組提案的 LV-Haack 鼻錐（錐長 480），待結構組確認。尺寸未定案；機構摘要見 [系統架構](../docs/architecture.md#機構配置)，尺寸細節見 [cad/README.md](cad/README.md)。

商用高度計已依 [DEC-004](../docs/decisions.md) 取消（CAD 自 avbay v1.2 起移除）；PCB 改為四層（DEC-006），CAD 仍為 5 片，待更新，見 [cad/README.md](cad/README.md)。

放航電艙、固定件、CAD、裝配與接口尺寸。

- CAD 工具：SOLIDWORKS 2018 SP3。**待決**：avbay v1.9 的檔案是用 SOLIDWORKS 2026 產生的，2018 版可能打不開；是否升級或改回 2018 產生，待團隊討論。
- 結構修改提案 avbay v1.9（2026-12-12 審查後的結構決定：鋁艙壁板、M10 吊環、6 × M4 徑向螺絲、O 形環、靜壓孔、堆疊框架、電池墊塊、追蹤器卡槽、定心環）：見 [cad/README.md](cad/README.md#avbay-v19結構修改2026-12-12)，尚未審查。
- 現行來源檔與組立入口：[cad/](cad/README.md#avbay-v18現行) 的 `avbay_v1_8_assembly.SLDASM`；假設鼻錐由 `build_nose_assumed.py` 產生；全箭組合件 `rocket_溯芎v1_avbay_v1_8_nose_lvhaack_480.SLDASM` 由 `build_rocket.py` 產生，鼻錐換成航電組提案的 LV-Haack 鼻錐（錐長 480，`build_nose_assumed.py` 產生，待結構組確認）。
- 箭體（航電以外）：結構組的 溯芎 v1，放在 [cad/airframe/](cad/README.md#箭體溯芎-v1)；唯一的修改是依團隊討論刪除鼻錐的 `NOSE_v2_base`。
- 對應板版號：尚未建立；PCB 外形為直徑 120 的馬蹄形板（v1.1 起），開槽與孔位見 [cad/README.md](cad/README.md) 與 interfaces.md 的 MECH-001。
- 來源 CAD 與輸出 STEP／STL 的對應關係：尚未輸出。
- 外部引用與模型來源：鼻錐 `cad/NOSE_v1.SLDPRT` 與 `cad/airframe/` 由團隊提供；`cad/airframe/` 內的發動機模型由 STEP 匯入，發動機由大會提供，全箭組合件不放入。
- 裝配檢查與驗證狀態：僅完成 CAD 干涉檢查，沒有任何射頻量測。v1.8：航電艙內部 0 處；放進全箭（提案 LV-Haack 鼻錐、不含發動機）時只有徑向螺絲頭與鼻錐外表面接觸（各 0.1 mm³），箭體本身尾翼與下定心環 4 處待結構組確認，見 [cad/README.md](cad/README.md#avbay-v18現行)。

採用明確版號，避免 final、new、latest 等難以追溯的檔名。尺寸變更通知硬體負責人。
