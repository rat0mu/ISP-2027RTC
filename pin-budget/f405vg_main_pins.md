# 主系統 MCU 腳位表（STM32F405VGT6，LQFP100）

狀態：草案，待 P2（主系統韌體）與 P5（主系統板）審查。最後更新：2026-12-17。

本表是主系統板 AB_L3_MAIN 的 MCU 腳位分配唯一來源，與 [hardware/boards/AB_L3_MAIN](../hardware/boards/AB_L3_MAIN/README.md) 的原理圖一致；兩邊不同時以原理圖為準，並回頭修正本表。連到各元件的匯流排、電壓與位址見 [介面規格](../docs/interfaces.md#主系統stm32f405)。

依據：ST DS8626 Rev 12（STM32F405xx/F407xx 資料手冊，含 LQFP100 腳位與 AF 表），本機檔案 `hardware/datasheets/STM32F405RG_DS8626_rev12.pdf`。AF 編號是依該表排定、尚未用 STM32CubeMX 交叉核對（見待決）。

## 周邊分配摘要

| 功能 | 周邊 | 腳位 |
| --- | --- | --- |
| 感測器 SPI（BMP390、BMI088、ADXL375） | SPI1 | PA5 SCK、PA6 MISO、PA7 MOSI；CS：PC4 氣壓、PC5 BMI088 加速度、PB0 BMI088 陀螺、PB1 ADXL375 |
| 感測器中斷 | EXTI | PE6 BMP390 INT、PE7 BMI088 INT1、PE8 BMI088 INT3、PE9 ADXL375 INT1、PE10 MMC5983MA INT |
| 磁力計 I2C | I2C1 | PB6 SCL、PB7 SDA |
| LoRa（E22-900M22S） | SPI2 | PB13 SCK、PB14 MISO、PB15 MOSI、PB12 NSS；PE11 BUSY、PE12 DIO1、PE13 DIO2、PE14 NRST、PE15 TXEN、PD0 RXEN |
| GNSS（MAX-M10S） | USART3 + TIM4 | PD8 TX→GNSS RXD、PD9 RX←GNSS TXD、PD12 PPS（TIM4_CH1）、PD10 RESET_N、PD11 EXTINT |
| 主備互報 COMM-001 | USART6 | PC6 TX、PC7 RX |
| microSD | SDIO 4-bit | PC8–PC11 D0–D3、PC12 CK、PD2 CMD、PD3 卡偵測 |
| 類比量測 | ADC1/2/3 | PC0 電池電壓、PC1 ARM 偵測、PC2 減速傘導通、PC3 主傘導通 |
| 點火 | GPIO | PD13 高側致能、PD14 減速傘、PD15 主傘 |
| 蜂鳴器 | TIM1_CH1 | PA8 |
| 狀態 LED | GPIO | PE3、PE4 |
| USB 除錯 | OTG_FS | PA11 DM、PA12 DP（未接 VBUS 偵測，韌體需關閉 VBUS sensing） |
| SWD | — | PA13 SWDIO、PA14 SWCLK、PB3 SWO、NRST |
| 時脈 | HSE | PH0/PH1，8 MHz 石英（LSE 未使用） |

## 全部腳位

「網路」欄是原理圖上的網路名稱；未用腳在原理圖標 NC，韌體應設為類比輸入或輸出低。

| 腳 | 名稱 | 網路 | 功能／AF | 備註 |
| --- | --- | --- | --- | --- |
| 1 | PE2 | —（未用） |  |  |
| 2 | PE3 | LED_STAT1 | GPIO |  |
| 3 | PE4 | LED_STAT2 | GPIO |  |
| 4 | PE5 | —（未用） |  |  |
| 5 | PE6 | BARO_INT | GPIO（EXTI6） | BMP390 INT；2026-12-17 由未用改為使用 |
| 6 | VBAT | +3V3 |  | 接 +3V3（無備用電池） |
| 7 | PC13 | —（未用） |  |  |
| 8 | PC14 | —（未用） |  |  |
| 9 | PC15 | —（未用） |  |  |
| 10 | VSS | GND |  |  |
| 11 | VDD | +3V3 |  |  |
| 12 | PH0 | OSC_IN | OSC_IN (HSE) |  |
| 13 | PH1 | OSC_OUT | OSC_OUT (HSE) |  |
| 14 | NRST | NRST | GPIO | 100 nF 至 GND；SWD 連接器 RESET |
| 15 | PC0 | VBAT_SENSE | ADC123_IN10 |  |
| 16 | PC1 | ARM_SENSE | ADC123_IN11 |  |
| 17 | PC2 | PYRO1_CONT | ADC123_IN12 |  |
| 18 | PC3 | PYRO2_CONT | ADC123_IN13 |  |
| 19 | VDD | +3V3 |  |  |
| 20 | VSSA | GND |  |  |
| 21 | VREF+ | +3.3VA |  | 經磁珠由 +3V3 濾波 |
| 22 | VDDA | +3.3VA |  | 經磁珠由 +3V3 濾波 |
| 23 | PA0 | —（未用） |  |  |
| 24 | PA1 | —（未用） |  |  |
| 25 | PA2 | —（未用） |  |  |
| 26 | PA3 | —（未用） |  |  |
| 27 | VSS | GND |  |  |
| 28 | VDD | +3V3 |  |  |
| 29 | PA4 | —（未用） |  |  |
| 30 | PA5 | SPI1_SCK | SPI1_SCK (AF5) |  |
| 31 | PA6 | SPI1_MISO | SPI1_MISO (AF5) |  |
| 32 | PA7 | SPI1_MOSI | SPI1_MOSI (AF5) |  |
| 33 | PC4 | CS_BARO | GPIO | 外部 10 kΩ 上拉 |
| 34 | PC5 | CS_ACC | GPIO | 外部 10 kΩ 上拉 |
| 35 | PB0 | CS_GYRO | GPIO | 外部 10 kΩ 上拉 |
| 36 | PB1 | CS_HIGHG | GPIO | 外部 10 kΩ 上拉 |
| 37 | PB2 | BOOT1 | GPIO | BOOT1，10 kΩ 下拉 |
| 38 | PE7 | IMU_ACC_INT | GPIO |  |
| 39 | PE8 | IMU_GYR_INT | GPIO |  |
| 40 | PE9 | HIGHG_INT | GPIO |  |
| 41 | PE10 | MAG_INT | GPIO |  |
| 42 | PE11 | LORA_BUSY | GPIO |  |
| 43 | PE12 | LORA_DIO1 | GPIO |  |
| 44 | PE13 | LORA_DIO2 | GPIO |  |
| 45 | PE14 | LORA_NRST | GPIO |  |
| 46 | PE15 | LORA_TXEN | GPIO |  |
| 47 | PB10 | —（未用） |  |  |
| 48 | PB11 | —（未用） |  |  |
| 49 | VCAP_1 | VCAP1 | GPIO | 2.2 µF 至 GND |
| 50 | VDD | +3V3 |  |  |
| 51 | PB12 | LORA_NSS | GPIO |  |
| 52 | PB13 | SPI2_SCK | SPI2_SCK (AF5) |  |
| 53 | PB14 | SPI2_MISO | SPI2_MISO (AF5) |  |
| 54 | PB15 | SPI2_MOSI | SPI2_MOSI (AF5) |  |
| 55 | PD8 | GNSS_RXD | USART3_TX (AF7) |  |
| 56 | PD9 | GNSS_TXD | USART3_RX (AF7) |  |
| 57 | PD10 | GNSS_RESET_N | GPIO | 輸出低使 GNSS 重置 |
| 58 | PD11 | GNSS_EXTINT | GPIO |  |
| 59 | PD12 | GNSS_PPS | TIM4_CH1 (AF2)，PPS 輸入捕捉 |  |
| 60 | PD13 | PYRO_EN | GPIO | 點火高側致能，外部 100 kΩ 下拉 |
| 61 | PD14 | PYRO1_FIRE | GPIO | 減速傘低側閘極，外部 100 kΩ 下拉 |
| 62 | PD15 | PYRO2_FIRE | GPIO | 主傘低側閘極，外部 100 kΩ 下拉 |
| 63 | PC6 | COMM_TX | USART6_TX (AF8) | 經 1 kΩ 限流至 COMM-001 |
| 64 | PC7 | COMM_RX | USART6_RX (AF8) | 經 1 kΩ 限流至 COMM-001 |
| 65 | PC8 | SDIO_D0 | SDIO_D0 (AF12) |  |
| 66 | PC9 | SDIO_D1 | SDIO_D1 (AF12) |  |
| 67 | PA8 | BUZZER | TIM1_CH1 (AF1)，PWM |  |
| 68 | PA9 | —（未用） |  |  |
| 69 | PA10 | —（未用） |  |  |
| 70 | PA11 | USB_DM | OTG_FS_DM (AF10) |  |
| 71 | PA12 | USB_DP | OTG_FS_DP (AF10) |  |
| 72 | PA13 | SWDIO | SWDIO |  |
| 73 | VCAP_2 | VCAP2 | GPIO | 2.2 µF 至 GND |
| 74 | VSS | GND |  |  |
| 75 | VDD | +3V3 |  |  |
| 76 | PA14 | SWCLK | SWCLK |  |
| 77 | PA15 | —（未用） |  |  |
| 78 | PC10 | SDIO_D2 | SDIO_D2 (AF12) |  |
| 79 | PC11 | SDIO_D3 | SDIO_D3 (AF12) |  |
| 80 | PC12 | SDIO_CK | SDIO_CK (AF12) |  |
| 81 | PD0 | LORA_RXEN | GPIO |  |
| 82 | PD1 | —（未用） |  |  |
| 83 | PD2 | SDIO_CMD | SDIO_CMD (AF12) |  |
| 84 | PD3 | SD_DET | GPIO | 外部 100 kΩ 上拉 |
| 85 | PD4 | —（未用） |  |  |
| 86 | PD5 | —（未用） |  |  |
| 87 | PD6 | —（未用） |  |  |
| 88 | PD7 | —（未用） |  |  |
| 89 | PB3 | SWO | SWO |  |
| 90 | PB4 | —（未用） |  |  |
| 91 | PB5 | —（未用） |  |  |
| 92 | PB6 | I2C1_SCL | I2C1_SCL (AF4) |  |
| 93 | PB7 | I2C1_SDA | I2C1_SDA (AF4) |  |
| 94 | BOOT0 | BOOT0 | GPIO | 10 kΩ 下拉，預設從 Flash 開機 |
| 95 | PB8 | —（未用） |  |  |
| 96 | PB9 | —（未用） |  |  |
| 97 | PE0 | —（未用） |  |  |
| 98 | PE1 | —（未用） |  |  |
| 99 | VSS | GND |  |  |
| 100 | VDD | +3V3 |  |  |
