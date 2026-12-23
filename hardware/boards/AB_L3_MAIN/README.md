# AB_L3_MAIN 主系統板

狀態：原理圖草稿 v0.1（2026-12-16），未經審查；沒有 PCB。

## 入口與工具

- 專案：`AB_L3_MAIN.kicad_pro`，根頁 `AB_L3_MAIN.kicad_sch`。工具為 KiCad 10.0（以 10.0.9 的 kicad-cli 跑 ERC）。
- 元件庫：KiCad 10 官方庫，加上專案庫 `RTC2027`（`sym-lib-table`、`fp-lib-table`，相對路徑 `${KIPRJMOD}/../../libraries/`）。各元件的來源見 [libraries/README.md](../../libraries/README.md)。
- 腳位：[pin-budget/f405vg_main_pins.md](../../../pin-budget/f405vg_main_pins.md)。需求、計算與電氣檢查紀錄：[design-intake.md](design-intake.md)。

## 原理圖分頁

| 頁 | 檔案 | 內容 |
| --- | --- | --- |
| 供電 | `01_power.kicad_sch` | 2S 電池輸入、2 A 保險絲、TVS、肖特基 OR（電池／USB）、AP63205 5 V、AP63203 3.3 V、電池電壓分壓 |
| MCU | `02_mcu.kicad_sch` | STM32F405VGT6、去耦、VCAP、8 MHz HSE、BOOT0／BOOT1 |
| 感測器 | `03_sensors.kicad_sch` | BMP390、BMI088、ADXL375（SPI1）、MMC5983MA（I2C1）、CS 與 I2C 上拉 |
| 記錄 | `04_logging.kicad_sch` | microSD（SDIO 4-bit）、上拉、卡偵測 |
| 通訊 | `05_comms.kicad_sch` | E22-900M22S（SPI2）、MAX-M10S（USART3、PPS、主動天線偏壓）、COMM-001 限流電阻與暫用接頭 |
| 點火 | `06_pyro.kicad_sch` | 獨立點火電源（5 A 保險絲）、ARM 開關接頭與偵測、ARM LED、高側 P-MOS 致能、兩路低側 N-MOS、導通檢測 |
| 人機介面 | `07_hmi.kicad_sch` | USB-C（ESD）、SWD、蜂鳴器、電源與狀態 LED |

點火要同時滿足三個條件才會導通：外部 ARM 開關閉合、MCU 輸出 PYRO_EN、對應通道的 PYROx_FIRE。三條控制線都有 100 kΩ 下拉，上電或 MCU 重置時一律關閉。

## 檢查狀態

| 檢查 | 結果 | 日期 |
| --- | --- | --- |
| ERC（kicad-cli 10.0.9，根頁） | 0 錯誤、0 警告 | 2026-12-23 |
| 網路命名 | 匯出網表 144 個網路，無自動命名網路；49 個未用腳皆標 NC | 2026-12-23 |
| 短路網路、單腳網路 | 0 | 2026-12-23 |
| 可讀性 | 7 頁已 render 檢視（2026-12-17 重看感測器與 MCU 頁）；豁免項見 design-intake.md | 2026-12-17 |
| 第二人審查、PCB、DRC、板級測試 | 尚未執行 | — |

ERC 通過只代表接線一致，不代表元件值、額定或電路正確，也不代表硬體或飛行就緒。

## 待決

以下是畫圖時暫定、需要團隊決定或確認的項目。

1. **板層分工**：電源與 923 MHz 無線電依使用者指示畫在本板，與 [architecture.md](../../../docs/architecture.md) 的分層（第 2 層電源、第 4 層通訊）不同。要改 architecture 的分層，還是把這兩塊搬到 AB_L2_PWR／AB_L4_COMM。
2. **電池保護範圍**：本板只做保險絲、TVS、反接（肖特基）。單節過充／過放與平衡保護要放在電池包、電源板，還是加到本板。降壓沒有做 UVLO 分壓，以免 USB 單獨供電時無法開機。
3. **5 V 用途與 USB 單獨供電**：目前只有蜂鳴器用 +5V；USB 單獨供電時 +5V 約 4.4 V。是否需要 5 V 軌、要給誰用。
4. **點火設計**：點火頭型號（全發火電流、不發火電流、電阻）、MOSFET 料號與峰值電流、F601 額定、是否在通道上加 TVS 或續流元件、主備對同一頂傘的時序。導通檢測只在 ARM 後才能量。
5. **ARM 開關**：外部開關型式（鑰匙、螺絲或拔銷）與接頭；是否要再加一顆不經 MCU 的硬體 ARM 指示。
6. **COMM-001 實體層**：目前是 1 kΩ 串聯限流，接到暫用的 1×3 接頭 J503。是否改用數位隔離器；實際走層間接頭的哪幾腳。
7. **層間接頭**：本板未放 Samtec SFM／TFM；電源、COMM-001 等跨板訊號待接頭腳位表確定後再加。
8. **GNSS 天線前端**：architecture 要求 LNA 前加 1575 MHz SAW；主動天線偏壓（10 Ω＋27 nH＋47 pF）沒有短路／開路監控。屬射頻設計，需另外審查。
9. **LoRa 射頻**：E22 輸出到 U.FL 之間的低通濾波、兩支 923 MHz 天線的分配（rf_antenna_layout.md 待決 2）、TXEN／RXEN 是否改用 DIO2 自動控制。
10. **選料**：石英（CL）、電感（Isat ≥ 1.35 A、DCR）、保險絲、TVS、LED、蜂鳴器、microSD 座、USB-C 座、SWD 接頭、電池與點火頭接頭的料號與封裝；多數 footprint 尚未指定。
11. **MCU AF 交叉核對**：腳位依 DS8626 排定，尚未用 STM32CubeMX 驗證；PA9 未接 VBUS 偵測。
12. **氣壓計異構**：本板改用 BMP390 後與備援同型號，與 architecture 的設計原則衝突，見 [architecture.md 待確認](../../../docs/architecture.md#待確認)。
13. **資料記錄方式**：architecture 中 microSD 仍是「候選」，有提議改 SPI NOR Flash。
