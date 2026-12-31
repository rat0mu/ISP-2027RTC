# 機構

狀態：概念模型。航電艙有 avbay v1.9（2026-12-12 的結構修改提案；天線為 C1 配置，位置見 [鼻錐天線佈局](../docs/rf_antenna_layout.md)）與 avbay v2（2026-12-30 的 HAMSTER 式新佈局提案，配 NOSE_v3.2），都尚未審查，採用哪一版待團隊決定。v1.9 配結構組的 NOSE_v3，航電組在上面開了螺絲孔與氣壓孔，肩部與外徑待結構組確認。尺寸未定案；機構摘要見 [系統架構](../docs/architecture.md#機構配置)，尺寸細節見 [cad/README.md](cad/README.md)。

v1.8 以前的航電艙、NOSE_v1 與航電組提案的 LV-Haack 鼻錐已於 2026-12-16 刪除，留在 git 歷史。商用高度計已取消；PCB 改為四層（見 [系統架構](../docs/architecture.md#機構配置)），v2 已是 4 片，v1.9 的 CAD 仍為 5 片。

放航電艙、固定件、CAD、裝配與接口尺寸。

- CAD 工具：SOLIDWORKS 2018 SP3。目前所有零件與組合件都是 2018 格式（2026-12-31 讀取檔內的版本標記確認，見 [cad/README.md](cad/README.md)）。
- 航電艙 avbay v1.9（鋁艙壁板、M10 吊環、6 × M4 徑向螺絲、O 形環、堆疊框架、電池墊塊、追蹤器卡槽、定心環）：見 [cad/README.md](cad/README.md#avbay-v19結構修改2026-12-12)，尚未審查。組立入口是 `cad/avbay_v1_9_assembly.SLDASM`，由 `build_avbay.py` 產生。
- 航電艙 avbay v2（圓形中央柱、圓潤過渡、兩個分開的 2S 電池盒、4 片直徑 116 的 PCB 抬高到艙壁板上方 22 mm、M4 螺桿與鋁柱支撐；階梯形鋁艙壁板配 NOSE_v3.2 的 O 形環槽；吊環與 C1 天線沿用 v1.9 的做法，不放落海螺旋天線）：見 [cad/README.md](cad/README.md#avbay-v2hamster-式佈局2026-12-30)，尚未審查。組立入口是 `cad/avbay_v2_assembly.SLDASM`（另有 STEP），由 `build_avbay_v2.py` 產生；放進 NOSE_v3.2 的組合件由 `build_avbay_v2_nose.py` 產生。
- 鼻錐：結構組的 NOSE_v3，放在 [cad/nose_v3/](cad/README.md#鼻錐-nose_v3結構組)。`build_nose_v3.py` 在玻纖層與模具上開 6 個螺絲孔與 4 個氣壓孔。NOSE_v3 的 base 與電木板由鋁艙壁板取代；它沒有肩部，全箭組合件暫用 NOSE_v2 的肩部（2026-12-16 暫定）。另有結構組 2026-12-30 的 NOSE_v3.2（自帶玻纖肩部與 O 形環槽），放在 [cad/nose_v3_2/](cad/README.md#鼻錐-nose_v32結構組2026-12-30)，目前只有 avbay v2 配它；尚未開孔。
- 全箭組合件：`cad/rocket_溯芎v1_avbay_v1_9_NOSE_v3.SLDASM`，由 `build_rocket.py` 產生。
- 箭體（航電以外）：結構組的 溯芎 v1，放在 [cad/airframe/](cad/README.md#箭體溯芎-v1)；唯一的修改是依團隊討論刪除鼻錐的 `NOSE_v2_base`。
- 對應板版號：尚未建立。PCB 外形：v1.9 為直徑 120 的馬蹄形板（interfaces.md 的 MECH-001），v2 提案為直徑 116，開槽與孔位見 [cad/README.md](cad/README.md)。
- 來源 CAD 與輸出 STEP／STL 的對應關係：`cad/avbay_v2_assembly.STEP` 由 `build_avbay_v2.py` 從 `avbay_v2_assembly.SLDASM` 輸出；其他模型尚未輸出。
- 外部引用與模型來源：`cad/nose_v3/`、`cad/nose_v3_2/` 與 `cad/airframe/` 由結構組提供；`cad/airframe/` 內的發動機模型由 STEP 匯入，發動機由大會提供，全箭組合件不放入。
- 裝配檢查與驗證狀態：僅完成 CAD 干涉檢查與徑向間隙計算，沒有任何射頻量測。兩版航電艙內部都是 0 處。v2 放進 NOSE_v3.2 有 18 處，都是徑向螺絲和尚未開孔的鼻錐。v1.9 放進全箭時，NOSE_v2 肩部和 NOSE_v3 錐體干涉，肩部和徑向螺絲也干涉，這兩項待結構組決定接合方式；箭體本身尾翼與下定心環 4 處待結構組確認。見 [cad/README.md](cad/README.md#全箭組合件)。

採用明確版號，避免 final、new、latest 等難以追溯的檔名。尺寸變更通知硬體負責人。
