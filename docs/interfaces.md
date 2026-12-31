# 介面規格草案

狀態：草案／尚未定案。

目前只有規格格式，沒有已生效的硬體或軟體介面。每項確認後透過 PR 更新，並由受影響模組的負責人確認。本文件是介面的唯一來源；天線位置與 CAD 尺寸只連結，不重抄。修改時依 [連動修改規則](README.md#連動修改規則) 檢查相關文件。

| 介面 ID | 提供方 → 使用方 | 定義／單位／時序／無效值 | 版本與狀態 | 負責人 |
| --- | --- | --- | --- | --- |
| MECH-001 | 機構 → 硬體 | PCB 外形：直徑 120 mm 的馬蹄形板、板厚 1.6 mm；開槽寬 51 mm（Y 方向 ±25.5 mm），自 x = −25 mm 開到 +X 板邊，槽底兩角 R6、兩個尖端 R3；4 個 M3 螺桿孔（孔徑 3.2 mm）位於節圓 108 mm，角度 45°、135°、225°、315°；層距 13.41 mm（11.81 mm 間隔柱加板厚）；11.81 mm 是層間接頭 Samtec SFM／TFM 的標稱插合高度，間隔柱依樣品實測值訂做。座標原點為板圓心，+X 為開口側。板對板接頭佔位中心在 (13, ±36) mm，長邊沿 X：+Y 臂 2×20（主系統）、−Y 臂 2×10（備援），位置與本體尺寸未定案。來源：mechanical/cad 的 avbay v1.2（PCB 外形自 v1.1 起至 v1.9 不變；片數定為 4 片，CAD 仍為 5 片；4 顆 18650 以 2 × 2 放在開槽內同一層，開槽由 30 mm 加寬為 51 mm（電池槽加大以容納熱縮套與公差），板徑由 110 mm 加大為 120 mm 以維持面積；開槽後保留約 64%，約 7270 mm²，v0.12 約 7130 mm²） | v1.1 起草案，未經確認 | 待指定 |
| RF-001 | 主系統 → 地面站 | 主遙測：923 MHz LoRa，由主系統持有，無線電位於通訊層、由主電源供電；天線位置見 rf_antenna_layout.md 的 C1 配置（③ 主遙測、⑥ 落海）；兩支天線如何分配給同一顆無線電（射頻開關或功率分配器）**待決**（rf_antenna_layout.md 待決 2）；發射端加低通濾波器，飛行中功率建議 14–17 dBm。頻道須避開公版追蹤器（Meshtastic TW，頻率槽 1，推算約 920.125 MHz），主遙測頻率定為 923 MHz；若公版追蹤器實際使用 923.875 MHz，兩者只差約 0.875 MHz，要確認頻寬與相互干擾。頻寬、擴頻因子、同步字、封包格式未定。| 草案，未經確認 | 待指定 |
| RF-002 | 備援系統 → 地面站 | 備援遙測：433 MHz 頻段 LoRa，由備援系統持有，無線電位於備援層、由備援電池供電；天線位置見 rf_antenna_layout.md 的 C1 配置（①），同軸線自備援層拉到設備艙；發射端加低通濾波器。頻率、功率與法規條件未確認。| 草案，未經確認 | 待指定 |
| COMM-001 | 主系統 ↔ 備援系統 | 互報序列線：雙方定時互送心跳與摘要（高度、飛行狀態、電壓），各自的遙測封包附上對方最後一筆摘要。須有隔離或限流，一方短路、當機或斷電不得影響另一方。實體層、速率、欄位、逾時未定。| 草案，未經確認 | 待指定 |

## 感測器與周邊連線

型號與選型理由見 [architecture.md](architecture.md)，此處只記連到 MCU 的連線。

### 主系統（STM32F405）

| 元件 | 匯流排 | MCU 腳位（SCK/MOSI/MISO/CS、SDA/SCL、TX/RX 或 GPIO） | 中斷／DRDY／BUSY 腳 | 供電電壓 | I/O 電平 | I2C 位址／SPI 模式 | 速率 | 備註 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 氣壓計 BMP390 | SPI1 | SPI1_SCK/MISO/MOSI、CS_BARO | BARO_INT（PE6） | 3.3 V | 3.3 V | SPI 4 線，模式 0 或 3 | 待定 | 草案；腳位見 [腳位表](../pin-budget/f405vg_main_pins.md) |
| IMU BMI088（加速度） | SPI1 | SPI1_SCK/MISO/MOSI、CS_ACC | IMU_ACC_INT（INT1） | 3.3 V | 3.3 V | SPI 模式 0 或 3（PS 接 GND） | 待定 | 草案 |
| IMU BMI088（陀螺） | SPI1 | SPI1_SCK/MISO/MOSI、CS_GYRO | IMU_GYR_INT（INT3） | 3.3 V | 3.3 V | SPI 模式 0 或 3 | 待定 | 草案；INT2、INT4 未接 |
| 高 g 加速度計 ADXL375 | SPI1 | SPI1_SCK/MISO/MOSI、CS_HIGHG | HIGHG_INT（INT1） | 3.3 V | 3.3 V | SPI 模式 3，4 線 | 待定 | 草案 |
| 磁力計 MMC5983MA | I2C1 | I2C1_SCL、I2C1_SDA（4.7 kΩ 上拉） | MAG_INT | 3.3 V | 3.3 V | I2C 7-bit 位址 0x30（規格書 0110000） | 400 kHz | 草案；SPI_CS 接 VDDIO 選 I2C |
| GNSS u-blox M10 | USART3 | GNSS_RXD、GNSS_TXD、GNSS_RESET_N、GNSS_EXTINT | GNSS_PPS（TIM4_CH1） | 3.3 V | 3.3 V | — | 待定 | 草案；MAX-M10S |
| LoRa E22-900M22S（SX1262） | SPI2 | SPI2_SCK/MISO/MOSI、LORA_NSS、LORA_NRST、LORA_TXEN、LORA_RXEN | LORA_BUSY、LORA_DIO1、LORA_DIO2 | 3.3 V | 3.3 V | SPI 模式 0 | 待定 | 草案；暫放主系統板（見該板 README 待決） |
| microSD | SDIO 4-bit | SDIO_D0–D3、SDIO_CK、SDIO_CMD | SD_DET | 3.3 V | 3.3 V | — | 待定 | 草案；資料記錄方式仍是候選 |
| 點火驅動（減速傘） | GPIO＋ADC | PYRO_EN（共用高側）、PYRO1_FIRE | PYRO1_CONT（ADC） | VBAT_RAW 經 ARM 開關 | 3.3 V 閘極 | — | — | 草案；ARM_SENSE（ADC）共用 |
| 點火驅動（主傘） | GPIO＋ADC | PYRO_EN（共用高側）、PYRO2_FIRE | PYRO2_CONT（ADC） | VBAT_RAW 經 ARM 開關 | 3.3 V 閘極 | — | — | 草案 |
| 主備互報（COMM-001） | USART6 | COMM_TX、COMM_RX（各串 1 kΩ） | 無 | — | 3.3 V | — | 待定 | 草案；隔離方式待決 |

### 備援系統（STM32L476）

| 元件 | 匯流排 | MCU 腳位（SCK/MOSI/MISO/CS、SDA/SCL、TX/RX 或 GPIO） | 中斷／DRDY／BUSY 腳 | 供電電壓 | I/O 電平 | I2C 位址／SPI 模式 | 速率 | 備註 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 氣壓計 BMP390 |  |  |  |  |  |  |  |  |
| IMU BMI088（加速度） |  |  |  |  |  |  |  |  |
| IMU BMI088（陀螺） |  |  |  |  |  |  |  |  |
| GNSS u-blox M10 |  |  |  |  |  |  |  |  |
| LoRa E22-400M22S（SX1268） |  |  |  |  |  |  |  |  |
| microSD |  |  |  |  |  |  |  |  |
| 點火驅動（減速傘） |  |  |  |  |  |  |  |  |
| 點火驅動（主傘） |  |  |  |  |  |  |  |  |
| 主備互報（COMM-001） |  |  |  |  |  |  |  |  |

建立介面時按用途選填：

- 電氣：供電、電平、接頭、腳位與限制。
- 通訊：傳輸方式、欄位、位元組順序、版本、校驗與逾時。
- 資料：單位、座標軸、時間基準、更新率與無效值。
- 機構：尺寸、孔位、接頭空間、裝配與維修空間。
- 驗證：如何確認雙方實作符合介面。

介面變更時列出受影響模組、相容性、遷移方式與驗證需求。
