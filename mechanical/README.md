# 機構

狀態：概念模型 avbay v1.8（天線為 C1 配置，見 docs/rf_antenna_layout.md：頂蓋中央主 GNSS 四臂螺旋天線與追蹤器 LoRa 天線，−X 面垂掛 433 MHz 加載天線，−Y 面垂掛 923 MHz 主遙測天線，+Y 面備援 GNSS 板與落海螺旋天線；v1.1 起為全新配置：航電艙移到錐體擴張處、肩部留給回收系統；4 顆 18650 以 2 × 2 放在 PCB 開槽內同一層，上端出線；PCB 加大為直徑 120；433 MHz 天線改回 1/4 波長。v1.2 刪除商用高度計，改為 3D 列印底板以徑向螺絲鎖在鼻錐、上方疊承力板、M8 吊環螺栓穿過兩板），使用加長 60 mm 的假設鼻錐，尚未審查，尺寸未定案。v1.4、v1.2 與 v0.12 的檔案仍保留。

商用高度計已依 [DEC-004](../docs/decisions.md) 取消（CAD 自 avbay v1.2 起移除）；PCB 改為四層（DEC-006），CAD 仍為 5 片，待更新，見 [cad/README.md](cad/README.md)。

放航電艙、固定件、CAD、裝配與接口尺寸。

- CAD 工具：SOLIDWORKS 2018 SP3。
- 結構修改提案 avbay v1.9（2026-12-12 審查後的結構決定：鋁艙壁板、M10 吊環、6 × M4 徑向螺絲、O 形環、靜壓孔、堆疊框架、電池墊塊、追蹤器卡槽、定心環）：見 [cad/README.md](cad/README.md#avbay-v19結構修改2026-12-12)，尚未審查。
- 現行來源檔與組立入口：[cad/](cad/README.md#avbay-v18現行) 的 `avbay_v1_8_assembly.SLDASM`；假設鼻錐由 `build_nose_assumed.py` 產生；全箭組合件 `rocket_溯芎v1_avbay_v1_8_nose_lvhaack_480.SLDASM` 由 `build_rocket.py` 產生，鼻錐換成航電組提案的 LV-Haack 鼻錐（錐長 480，`build_nose_assumed.py` 產生，待結構組確認）。
- 箭體（航電以外）：結構組的 溯芎 v1，放在 [cad/airframe/](cad/README.md#箭體溯芎-v1)；唯一的修改是依團隊討論刪除鼻錐的 `NOSE_v2_base`。
- 對應板版號：尚未建立；PCB 外形為直徑 120 的馬蹄形板（v1.1 起），開槽與孔位見 [cad/README.md](cad/README.md) 與 interfaces.md 的 MECH-001。
- 來源 CAD 與輸出 STEP／STL 的對應關係：尚未輸出。
- 外部引用與模型來源：鼻錐 `cad/NOSE_v1.SLDPRT` 與 `cad/airframe/` 由團隊提供；`cad/airframe/` 內的發動機模型由 STEP 匯入，發動機由大會提供，全箭組合件不放入。
- 裝配檢查與驗證狀態：僅完成 CAD 干涉檢查，沒有任何射頻量測。v1.8：航電艙內部 0 處；放進全箭（提案 LV-Haack 鼻錐、不含發動機）時只有徑向螺絲頭與鼻錐外表面接觸（各 0.1 mm³），箭體本身尾翼與下定心環 4 處待結構組確認，見 [cad/README.md](cad/README.md#avbay-v18現行)。

採用明確版號，避免 final、new、latest 等難以追溯的檔名。尺寸變更通知硬體負責人。
