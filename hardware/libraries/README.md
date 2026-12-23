# 共用硬體資產

狀態：已建立 KiCad 10.0 元件庫對照與自製庫 RTC2027（2026-12-16）。**自製封裝依規格書產生，尚未經實板驗證**；第一次打樣前請對照規格書再檢查一次焊墊尺寸與 pin 1 方向。

工具：KiCad 10.0（以 10.0.9 的 kicad-cli 檢查可正常開啟）。規格書見 [datasheets/](../datasheets/README.md)。

## 元件與庫對照

「官方」是 KiCad 10 內建庫，裝好 KiCad 就有，不需另外下載；「RTC2027」是本目錄的自製庫。

| 元件 | Symbol | Footprint | 3D 模型 | 備註 |
| --- | --- | --- | --- | --- |
| STM32F405RGT6 | 官方 `MCU_ST_STM32F4:STM32F405RGTx` | 官方 `Package_QFP:LQFP-64_10x10mm_P0.5mm` | 官方 | |
| STM32F405VGT6 | 官方 `MCU_ST_STM32F4:STM32F405VGTx` | 官方 `Package_QFP:LQFP-100_14x14mm_P0.5mm` | 官方 | 主系統板 AB_L3_MAIN 採用（2026-12-16） |
| STM32L476RGT6 | 官方 `MCU_ST_STM32L4:STM32L476RGTx` | 同上 | 官方 | |
| STM32G474RET6（替代） | 官方 `MCU_ST_STM32G4:STM32G474RETx` | 同上 | 官方 | |
| MS5611-01BA03 | RTC2027 `MS5611-01BA03`（主系統板用）；官方 `Sensor_Pressure:MS5611-01BA` | 官方 `Package_LGA:LGA-8_3x5mm_P1.25mm` | 官方 | RTC2027 版是官方 symbol 的同腳位副本，只把 SDO 改為 tri_state（TE MS5611-01BA03 規格書 Rev B3，2017-06：CSB 為高時 SDO 高阻抗），讓共用 SPI MISO 通過 ERC；2026-12-16 以 Konnect 加入，**待人工核對** |
| BMI088 | RTC2027 `BMI088`（主系統板用）；官方 `Sensor_Motion:BMI088` | 官方 `Package_LGA:Bosch_LGA-16_4.5x3mm_P0.5mm_LayoutBorder7x1y_ClockwisePinNumbering` | 官方 | RTC2027 版同上，SDO1、SDO2 改為 tri_state（Bosch BMI088 規格書 BST-BMI088-DS000-19：CSB 為高時 SDO 高阻抗），2026-12-16 以 Konnect 加入，**待人工核對** |
| ADXL375 | RTC2027 `ADXL375` | RTC2027 `ADI_LGA-14_3x5mm_P0.8mm` | 借用官方 LGA-14 3x5 外形 | 焊墊依 ADXL375 Rev. B Fig. 38；官方庫的 LGA-14 3x5 焊墊較小，不採用 |
| MMC5983MA | RTC2027 `MMC5983MA` | 官方 `Package_LGA:LGA-16_3x3mm_P0.5mm` | 官方 | 焊墊與 MMC5983MA Rev A 建議圖一致；官方封裝的 pin 1 在左上，所以放置時元件相對規格書圖轉 90°，磁軸方向以規格書為準 |
| BMP390 | RTC2027 `BMP390`（主系統板用） | RTC2027 `Bosch_LGA-10_2x2mm_P0.5mm` | 無 | symbol 為使用者 2026-12-17 在 KiCad 畫的外形（兩側各 5 腳，右側由上而下 6、7、10、8、9），以 Konnect 修正腳型別（SDO 為 tri_state）並補規格書欄，**待人工核對**；庫內 symbol 的 Footprint 與 Description 欄是空的，新放置時要手動指定右欄封裝（主系統板 U301 已指定）；焊墊＝規格書底視圖外形（Bosch 建議）；pin 1 在頂視右上 |
| LSM6DSO32 | RTC2027 `LSM6DSO32` | 官方 `Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y` | 官方 | pin 排列已與 LSM6DSO32 Fig. 3 比對 |
| u-blox M10（MAX-M10S） | 官方 `RF_GPS:MAX-M10S` | 官方 `RF_GPS:ublox_MAX` | 官方 | 模組型號尚未定；若改 MIA-M10Q，官方也有 `RF_GPS:MIA-M10Q` |
| E22-900M22S | RTC2027 `E22-900M22S` | RTC2027 `Ebyte_E22-xxxM22S` | 無 | 位置依 E22-M 手冊 3.2，焊墊 0.8×1.8 依 Ebyte 官方 Altium 庫；pin 1 在頂視右下、ANT＝pin 21 |
| E22-400M22S | RTC2027 `E22-400M22S` | 同上 | 無 | 與 900 版同腳位 |
| Samtec SFM／TFM 層間連接器 | 官方 `Connector_Generic:Conn_02x20_Odd_Even`、`Conn_02x10_Odd_Even` | **未做**，見下方 | — | 完整料號未定 |
| 天線 U.FL 座（若用） | 官方 `Connector:Conn_Coaxial` | 官方 `Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical` | 官方 | |
| SPI NOR Flash（候選） | 官方 `Memory_Flash:W25Q128JVS` 等 | 官方 | 官方 | 型號未定 |
| microSD 座（候選） | 官方 `Connector:Micro_SD_Card_Det1` 等 | 官方 `Connector_Card:microSD_HC_*` | 官方 | 型號未定 |

### Samtec 層間連接器

KiCad 官方庫沒有 SFM／TFM。層間連接器做錯會讓整疊板子對不上，所以不手刻：等 architecture.md 的完整料號（引腳型式、鎖扣選項）確定後，到 Samtec 產品頁（[TFM](https://www.samtec.com/products/tfm)、[SFM](https://www.samtec.com/products/sfm)）輸入完整料號，下載官方 KiCad 封裝與 3D 模型，放進 RTC2027.pretty 並在上表記錄。已取得的 TFM 焊墊圖在 datasheets/。

## 使用方式

在板子專案中加入專案庫（Preferences 不用動）：

- Symbol Libraries → Project Specific → 名稱 `RTC2027`，路徑 `${KIPRJMOD}/../../libraries/RTC2027.kicad_sym`
- Footprint Libraries → Project Specific → 名稱 `RTC2027`，路徑 `${KIPRJMOD}/../../libraries/RTC2027.pretty`

（路徑以板子專案放在 `hardware/boards/<板名>/` 為準。）自製 symbol 內的 Footprint 欄位已填 `RTC2027:` 或官方庫名稱。

## 自製庫的產生與修改

`tools/gen_rtc2027_lib.py` 依規格書數字產生 RTC2027 的 symbol 與 footprint，再用 `kicad-cli sym upgrade`／`fp upgrade` 轉成 KiCad 10 格式。小修改可以直接在 KiCad 編輯器改；若改產生器，重新產生後覆蓋本目錄檔案。

`MS5611-01BA03`、`BMI088`（2026-12-16）與 `BMP390`（2026-12-17 改版）三個 symbol 不是由產生器產生，而是用 Konnect 直接寫入庫檔；`BMP390` 的 footprint 仍由產生器產生。重新產生庫檔前，要先把這三個加進產生器，否則會被覆蓋掉。2026-12-17 曾在 KiCad 符號編輯器存檔後，庫檔被覆蓋成只剩 `BMP390`（原因未確認），已從 git 還原；在 KiCad 編輯本庫後，請先用 `git diff --stat` 確認其他符號還在再提交。

每項資產記錄來源、元件型號、版本與授權。變更焊墊、腳位或尺寸時，確認所有引用者的影響。
