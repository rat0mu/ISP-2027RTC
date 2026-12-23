# Design intake：AB_L3_MAIN（主系統板）

狀態：草案（2026-12-16）。這是原理圖的需求與計算紀錄。State 欄：given＝使用者或規範文件給定；decided＝設計時決定（附理由）；hypothesis＝暫定，要有確認方式才能當成通過；n/a＝不適用。

## scope
State: given — Source: 2026-12-16 使用者需求；[architecture.md](../../../docs/architecture.md)
- 功能區塊：2S 18650 輸入保護、5 V 與 3.3 V 降壓（3.3 V 以 1 A 設計）、STM32F405VGT6、BMP390＋BMI088＋ADXL375（SPI1）、MMC5983MA（I2C1）、E22-900M22S（SPI2，923 MHz）、MAX-M10S（USART3＋PPS）、COMM-001 互報 UART（USART6）、microSD（SDIO 4-bit）、兩路 MOSFET 點火＋獨立點火電源與 ARM 開關、導通檢測與電池電壓 ADC、蜂鳴器、狀態 LED、USB 除錯、SWD。
- 介面：電池接頭、ARM 開關接頭、兩個點火頭接頭、U.FL ×2（923 MHz、GNSS）、USB-C、SWD 10-pin、COMM-001（暫用 1×3 接頭，待層間接頭腳位）。
- 偏離 architecture.md 的地方：MCU 改 LQFP100 的 VGT6（使用者 2026-12-16 決定，architecture.md 已同步）；電源與 923 MHz 無線電依使用者指示畫在本板，與 architecture.md 的分層（第 2 層電源、第 4 層通訊）不同，見待決。

## rails
- VBAT_RAW：2S 鋰電 6.0–8.4 V；來源電池接頭 J101；限流 F101 2 A（邏輯）、F601 5 A（點火）。State: hypothesis — 保險絲額定待功耗預算與點火電流確認。
- VSYS：VBAT_FUSED 或 USB VBUS 經肖特基 OR，約 4.6–8.0 V。State: decided — 讓 USB 單獨供電也能除錯。
- +5V：AP63205WU，最大 2 A。負載：蜂鳴器與預留。State: hypothesis — 5 V 實際負載未定（見待決）。
- +3V3：AP63203WU，以 1 A 設計（IC 額定 2 A）。估計負載約 0.4 A（MCU ~0.1 A、E22 發射 ~0.12 A、microSD 寫入峰值 ~0.1 A、GNSS ~0.03 A、感測器 <0.02 A）。State: given（1 A）／hypothesis（負載估計，待實測）。
- +3.3VA：+3V3 經磁珠 FB201 給 VDDA／VREF+。State: decided。
- VPYRO_ARM／VPYRO_SW：VBAT_RAW 經 F601、ARM 開關、高側 P-MOS，峰值依點火頭規格。State: hypothesis。

## fab
State: n/a — 本次只畫原理圖，不做 PCB（使用者指示）。

## stackup
State: n/a — 同上。

## mechanical
State: given — [interfaces.md MECH-001](../../../docs/interfaces.md)；本次未佈局。

## environment
State: hypothesis — 火箭飛行：振動、衝擊（ADXL375 量程 ±200 g）、溫度範圍未定；待需求文件補上。

## compliance
State: hypothesis — 923 MHz 發射以 E22 模組整合，台灣法規與比賽規定待確認（architecture.md 待確認）。

## assembly
State: n/a — 不做 PCB。

## test
State: decided — SWD 10-pin（ARM Cortex 1.27 mm）燒錄除錯；USB-C 作韌體除錯與供電。

## departures
- 2026-12-16：官方 `Sensor_Pressure:MS5611-01BA` 與 `Sensor_Motion:BMI088` 的 SDO 腳型別為 Output，三顆感測器共用 SPI1_MISO 時 ERC 會報 Output 對 Output。改用 RTC2027 庫的同腳位副本，SDO／SDO1／SDO2 改為 tri_state（規格書：CS 為高時 SDO 高阻抗）。腳位座標、編號與官方相同。
- 2026-12-17：主系統氣壓計由 MS5611 改為 BMP390（使用者在 KiCad 繪製符號與接線）。RTC2027 `BMP390` 改為使用者畫的緊湊外形（兩側各 5 腳），以 Konnect 修正腳型別：VDD／VDDIO／VSS(3) 為 power_in、SDO 為 tri_state（與 BMI088、ADXL375 共用 SPI1_MISO）、SDI 雙向、INT 輸出。INT 新增網路 BARO_INT 接 PE6。感測器頁去耦電容移到各 IC 旁，上拉電阻集中在右側。主備因此同用 BMP390，與 architecture.md 的異構原則衝突，待團隊決定（見 [architecture.md 待確認](../../../docs/architecture.md#待確認)）。

## circuit departures
| Block | Baseline (document, revision, figure) | Departure | Reason and evidence |
|---|---|---|---|
| 5 V／3.3 V 降壓 | Diodes AP63200/01/03/05 DS41326 Rev. 3-2，Fig. 21 | L 取 4.7 µH；EN 直接接 VIN | 電感值依 §10 公式計算（下表）；§3「EN 可直接接 VIN」 |
| 電池輸入保護 | 無參考電路 | 保險絲＋雙向 TVS＋肖特基 OR | 反接由肖特基擋；過放保護未做（見待決） |
| STM32F405 電源與時脈 | ST DS8626 Rev 12，Fig. 21 Power supply scheme | VDDA 經磁珠 | 改善 ADC 雜訊；仍符合 VDDA＝VDD |
| BMP390 | Bosch BST-BMP390-DS002 rev 1.7，Fig. 24 與 Table 52，SPI 4 線接法 | 無 | VDD、VDDIO 各 100 nF（C309、C301）；與 Fig. 24 的 C1、C2 建議值相同；CSB 由 MCU 控制選 SPI。2026-12-23 以網表核對 10 支腳，與 Table 52 一致 |
| BMI088 | Bosch BMI088 規格書 | 無；INT2、INT4 不接 | PS 接 GND 選 SPI |
| ADXL375 | ADI ADXL375 Rev. B，Power supply decoupling | VS 1 µF 用陶瓷取代鉭電容 | 體積；需確認 DC bias 後容值 |
| MMC5983MA | MEMSIC MMC5983MA Rev A，I2C dual supply 接法 | 無 | SPI_CS 接 VDDIO 選 I2C |
| MAX-M10S | u-blox UBX-20053088 R05，§3 主動天線、Table 52–54 | 未做天線短路／開路監控電路；未加 SAW | 簡化；architecture 要求 LNA 前加 SAW，見待決 |
| E22-900M22S | Ebyte E22-M 手冊 | 去耦值自訂（22 µF＋100 nF） | 手冊只寫「建議外加陶瓷濾波電容」 |
| microSD | SD 規格（10–100 kΩ 上拉） | 47 kΩ 上拉 | 範圍內 |
| 點火 | 無參考電路 | 高側 P-MOS＋低側 N-MOS 雙開關 | 需 ARM 開關、PYRO_EN、PYROx_FIRE 三者都成立才點火 |
| USB | USB Type-C 規格 | CC 5.1 kΩ 下拉；未接 VBUS 偵測 | 裝置端；韌體關 VBUS sensing |

## calculations
| Ref | Quantity | Formula | Inputs and sources | Result | Chosen value | Margin |
|---|---|---|---|---|---|---|
| L102 | 3.3 V 電感 | ΔI＝Vout(Vin−Vout)/(Vin·L·fsw) | Vin 8.0 V（8.4 V−肖特基），fsw 1.1 MHz（DS41326） | L＝4.7 µH 時 ΔI＝0.38 A | 4.7 µH | ΔI 為 1 A 設計的 38%，在 30–50% 建議內；Isat 需 ≥1.35 A（hypothesis，待選料） |
| L101 | 5 V 電感 | 同上 | Vin 8.0 V | ΔI＝0.36 A | 4.7 µH | 同上 |
| R101/R102 | 電池電壓分壓 | Vadc＝V·33/133 | VBAT 最大 8.4 V | 2.08 V；滿量程 3.3 V 對應 13.3 V | 100 k／33 k 1% | 1% 誤差約 ±1.3% |
| R601/R602 | ARM 偵測分壓 | 同上 | 同上 | 2.08 V | 100 k／33 k 1% | — |
| R606、R613/R614 | 導通檢測 | Vadc＝VPYRO·133/(10k+133k)·33/133 | 點火頭 1–2 Ω（hypothesis） | 單路接上 1.94 V、斷路 0 V；檢測電流約 60 µA | 10 k／100 k／33 k | 檢測電流需遠小於點火頭不發火電流（待點火頭規格） |
| R603 | ARM LED | (8.4−2.0)/2.2k | 紅 LED Vf 2.0 V（hypothesis） | 2.9 mA，18 mW | 2.2 kΩ | — |
| R704–R706 | 狀態 LED | (3.3−Vf)/1k | Vf 依顏色 2.0–2.9 V（hypothesis） | 0.4–1.3 mA | 1 kΩ | 藍色可能偏暗，選料後重算 |
| R305/R306 | I2C 上拉 | Rmin＝(3.3−0.4)/3 mA；Rmax＝300 ns/(0.8473·Cb) | Fast-mode，Cb 50 pF（hypothesis） | 0.97 k–7.1 k | 4.7 kΩ | 在範圍內 |
| C216/C217 | HSE 負載電容 | C＝2(CL−Cstray) | CL 10 pF、Cstray 5 pF（皆 hypothesis，石英料號未定） | 10 pF | 10 pF | 選定石英後重算 |
| R502/R503 | COMM-001 限流 | I＝(3.3−0.3)/1k | 對方斷電時經保護二極體注入 | 最大約 3 mA | 1 kΩ | hypothesis：需對照 DS8626 與 L476 DS10198 的 FT 腳注入電流規格，並決定是否改用數位隔離器 |

## electrical checks
| Block | Check | Inputs and sources | Result |
|---|---|---|---|
| 電池輸入 | 絕對最大值 | SMBJ10CA 截止 10 V ≥ 8.4 V；AP6320x VIN 絕對最大 35 V | PASS（TVS 鉗位電壓待選料確認） |
| MCU | 開機腳 | BOOT0 10 k 下拉、PB2（BOOT1）10 k 下拉 | PASS：預設由 Flash 開機 |
| MCU | Reset | NRST 100 nF＋內建上拉，SWD 可拉低 | PASS |
| 全部 | 邏輯電平 | 所有 IC 皆 3.3 V I/O | PASS |
| 點火 | 上電安全狀態 | PYRO_EN、PYRO1_FIRE、PYRO2_FIRE 各有 100 kΩ 下拉；MCU 重置時 GPIO 為高阻抗 | PASS（設計上）；板級未驗證 |
| 點火 | MOSFET 閘極 | AO3401A Vgs＝−8.4 V（額定 ±12 V）；AO3400A 以 3.3 V 驅動 | PASS；峰值電流待點火頭規格 |
| USB | 介面保護 | USBLC6-2SC6 在連接器側 | PASS |
| +5V | USB 單獨供電 | VSYS 約 4.6 V 時 AP63205 進入 dropout，+5V 約 4.4 V | 已知限制，見待決 |
| 全部 | 去耦 | 依各規格書；E22、MAX-M10S 值為 hypothesis | INCOMPLETE（待模組手冊確認值） |

## sheet plans
| Sheet | Page size | Block | Members | Nets in | Nets out | Power | Flow position |
|---|---|---|---|---|---|---|---|
| 01_power | A3 | 輸入保護、兩路降壓、電池量測 | J101 F101 D101–D103 U101 U102 L101 L102 C101–C109 R101 R102 | VBAT_RAW、VBUS | VBAT_SENSE | +5V +3V3 GND | 左→右 |
| 02_mcu | A3 | MCU、去耦、時脈、開機 | U201 Y201 FB201 C201–C217 R201 R202 | 全部 MCU 訊號 | 同左 | +3V3 +3.3VA GND | 中央 |
| 03_sensors | A3 | 四顆感測器與上拉 | U301–U304 C301–C308 R301–R306 | SPI1、CS、I2C1 | 中斷 | +3V3 GND | — |
| 04_logging | A3 | microSD | J401 R401–R406 C401 C402 | SDIO | SD_DET | +3V3 GND | — |
| 05_comms | A3 | LoRa、GNSS、COMM-001 | U501 U502 J501–J503 R501–R503 L501 C501–C506 | SPI2、USART3、USART6 | PPS | +3V3 GND | — |
| 06_pyro | A3 | 點火電源、ARM、兩路點火、導通檢測 | F601 J601–J603 Q601 Q602 Q611 Q621 R601–R624 C601 C611 C621 D601 | VBAT_RAW、PYRO_EN、PYROx_FIRE | ARM_SENSE、PYROx_CONT | GND | — |
| 07_hmi | A3 | USB、SWD、蜂鳴器、LED | J701 J702 U701 BZ701 Q701 D701–D704 R701–R706 | BUZZER、LED_STATx、SWD | VBUS | +5V +3V3 GND | — |

網路命名：跨頁訊號用 global label，頁內網路用 local label，電源用電源符號；依使用者「網路全部命名」的要求，頁內被動元件也以標籤連接而非畫線，這是刻意偏離 kicad-schematic skill「區塊內畫線」的建議。

### 可讀性驗收（2026-12-16）
- 7 頁皆為 A3（420 × 297 mm），已 render 檢視，內容都在圖框內。
- 02_mcu：check_schematic_overlaps 0 個重疊。
- 已知外觀問題（豁免，不影響連線）：05_comms 的 U502 VCC／VCC_IO 兩個 +3V3 符號文字相疊；03_sensors 的 U304 MAG_CAP 網路名稱仍與 MAG_INT 標籤相疊（2026-12-23 render 確認）。03_sensors 的 U303 +3V3 相疊已在 2026-12-17 重排時消除。
- Verdict：ACCEPTED（附上述豁免）。

## board decisions
n/a — 不做 PCB。

## placement checkpoint
n/a — 不做 PCB。

## layout physics
n/a — 不做 PCB。
