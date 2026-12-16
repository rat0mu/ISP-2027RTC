# 硬體參考資料

狀態：已收齊 [系統架構](../../docs/architecture.md#元件選型) 中所有「採用」元件的規格書（2026-12-16 取得）。

本 repo 是公開的，原廠規格書有版權，**PDF 不提交到 GitHub**（`.gitignore` 已排除本目錄的 `*.pdf`），只提交這份索引。PDF 放在本機同目錄；要更新時依下表「官方來源」重新下載，並改表中的版本與日期。

加入資料時記錄完整料號、製造商、文件版本、官方來源與取得日期。相關設計筆記註明使用的文件版本或頁碼。

## 主系統

| 元件 | 製造商 | 文件與版本 | 本機檔名 | 官方來源 |
| --- | --- | --- | --- | --- |
| STM32F405RGT6（MCU） | ST | Datasheet DS8626 Rev 12 | `STM32F405RG_DS8626_rev12.pdf` | [產品頁](https://www.st.com/en/microcontrollers-microprocessors/stm32f405rg.html)（參考手冊 RM0090、勘誤 ES0182 在同頁 Documentation） |
| MS5611-01BA03（氣壓計） | TE | Datasheet B3，2017-06 | `MS5611-01BA03_TE_B3_2017-06.pdf` | [產品頁](https://www.te.com/en/product-MS561101BA03-50.html)（te.com 擋自動下載，本機檔取自經銷商鏡像，內容為 TE 原版） |
| BMI088（IMU） | Bosch | BST-BMI088-DS000-19 | `BMI088_BST-BMI088-DS000-19.pdf` | [規格書](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi088-ds001.pdf) |
| ADXL375（高 g） | Analog Devices | Rev. B | `ADXL375_ADI_revB.pdf` | [產品頁](https://www.analog.com/en/products/adxl375.html) |
| MMC5983MA（磁力計） | MEMSIC | Rev A | `MMC5983MA_MEMSIC_revA.pdf` | [規格書](https://www.memsic.com/Public/Uploads/uploadfile/files/20220119/MMC5983MADatasheetRevA.pdf) |
| E22-900M22S（923 MHz 無線電） | Ebyte | E22-M Series User Manual（EN，2026-09） | `E22-M_Series_UserManual_EN_Ebyte.pdf` | [產品頁](https://www.cdebyte.com/products/E22-900M22S)（Downloads） |
| SX1262（E22-900M22S 內部晶片） | Semtech | DS_SX1261-2 V2.2 | `SX1261-2_Semtech_DS_V2.2.pdf` | [產品頁](https://www.semtech.com/products/wireless-rf/lora-connect/sx1262) |

## 備援系統

| 元件 | 製造商 | 文件與版本 | 本機檔名 | 官方來源 |
| --- | --- | --- | --- | --- |
| STM32L476RGT6（MCU） | ST | Datasheet DS10198 Rev 11 | `STM32L476RG_DS10198_rev11.pdf` | [產品頁](https://www.st.com/en/microcontrollers-microprocessors/stm32l476rg.html)（參考手冊 RM0351、勘誤在同頁） |
| BMP390（氣壓計） | Bosch | BST-BMP390-DS002-07（Rev 1.7） | `BMP390_BST-BMP390-DS002-07.pdf` | [規格書](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf) |
| LSM6DSO32（IMU） | ST | DocID032891 Rev 1 | `LSM6DSO32_DocID032891_rev1.pdf` | [規格書](https://www.st.com/resource/en/datasheet/lsm6dso32.pdf) |
| E22-400M22S（433 MHz 無線電） | Ebyte | 同 E22-M Series User Manual | 同上 | [產品頁](https://www.cdebyte.com/products/E22-400M22S) |
| SX1268（E22-400M22S 內部晶片） | Semtech | DS_SX1268 V1.2 | `SX1268_Semtech_DS_V1.2.pdf` | [產品頁](https://www.semtech.com/products/wireless-rf/lora-connect/sx1268) |

## 主備共用

| 元件 | 製造商 | 文件與版本 | 本機檔名 | 官方來源 |
| --- | --- | --- | --- | --- |
| u-blox M10 GNSS（假設用 MAX-M10S） | u-blox | Data sheet UBX-20035208 R08 | `MAX-M10S_DataSheet_UBX-20035208_R08.pdf` | [規格書](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf) |
| 同上 | u-blox | Integration manual UBX-20053088 R05 | `MAX-M10S_IntegrationManual_UBX-20053088_R05.pdf` | [整合手冊](https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf)（主動天線供電、SAW／LNA 參考電路） |
| Samtec TFM（層間插針） | Samtec | TFM-1XX-X2-XXX-D-XX 建議焊墊圖 Rev Q | `Samtec_TFM-1xx-x2-xxx-D-xx_footprint_revQ.pdf` | [產品頁](https://www.samtec.com/products/tfm) |
| Samtec SFM（層間插座） | Samtec | SFM-1XX-XX-XXX-D-XX 外形圖 | `Samtec_SFM-1xx-xx-xxx-D-xx_drawing.pdf` | [產品頁](https://www.samtec.com/products/sfm)（SFM 焊墊圖未取得，需在產品頁下載） |

## 尚無規格書的項目

architecture.md 尚未選定型號，選定後再補：GNSS 四臂螺旋天線、1575 MHz SAW 濾波器、資料記錄（microSD 座或 SPI NOR Flash）、電池保護與升降壓、點火驅動 MOSFET、導通檢測、ARM 開關、433／923 MHz 低通濾波器、主備連接線的隔離或限流元件。
