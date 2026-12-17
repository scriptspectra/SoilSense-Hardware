# SoilSense — Pin-to-Pin Wiring Guide & Connector Reference

## 1. Power Input (`J_PWR` — 5.08 mm 2-Pin Screw Terminal)
| Pin | Net | Connection | Warning |
| :-: | :--- | :--- | :--- |
| 1 | `+5V_IN` | External regulated **+5.0 V** (≥1 A) positive lead | Protected by `F1` (500 mA PTC) and `D1` (`1N5819`). |
| 2 | `GND` | External +5.0 V return (common star ground) | Tie LED return ground directly here. |

## 2. Official ESP32-DevKitC-32E (38-Pin V4 Headers `J2` & `J3`)
- **Board orientation**: USB port facing bottom; `J2` is the **left** 1×19 header, `J3` is the **right** 1×19 header (row spacing **25.4 mm / 1.0 in**).
- Only active pins are listed below (all other pins are left unconnected; see [pin_mapping.csv](file:///c:/Users/MSI/Downloads/soilsense%20hardware/SoilSense_Hardware/pin_mapping.csv) for full 38-pin audit).

| Header & Pin | ESP32 Label | Net Name | Destination |
| :---: | :---: | :--- | :--- |
| `J2-1` | `3V3` | `+3V3_DIG` | `J_AS7341` Pin 1 (`VIN`) **ONLY** — do NOT short to `+3V3_ANA` |
| `J2-5` | `IO34` | `TIA_ADC_IN` | `R_OUT1` (1.0 kΩ) / `C_OUT3` (100 nF) ← `MCP6002` Pin 1 (`OUTA`) |
| `J2-7` | `IO32` | `LED_940_CTRL` | `R_G4` (100 Ω) → `Q4` (`AO3400A`) Gate (940 nm `TSAL6200`) |
| `J2-8` | `IO33` | `LED_WHT_CTRL` | `R_G5` (100 Ω) → `Q5` (`AO3400A`) Gate (45° White `158563450`) |
| `J2-9` | `IO25` | `LED_740_CTRL` | `R_G1` (100 Ω) → `Q1` (`AO3400A`) Gate (740 nm `MTE1074N1-R`) |
| `J2-10` | `IO26` | `LED_850_CTRL` | `R_G2` (100 Ω) → `Q2` (`AO3400A`) Gate (850 nm `TSHG6400`) |
| `J2-11` | `IO27` | `LED_890_CTRL` | `R_G3` (100 Ω) → `Q3` (`AO3400A`) Gate (890 nm `TSHF5410`) |
| `J2-14` | `GND` | `GND` | Common star ground |
| `J2-19` | `5V` | `+5V_PROT` | `D1` Cathode (`+5V_PROT`, ~4.70 V) |
| `J3-1`, `J3-7` | `GND` | `GND` | Common star ground |
| `J3-3` | `IO22` | `I2C_SCL` | `J_AS7341` Pin 3 (`SCL`) |
| `J3-6` | `IO21` | `I2C_SDA` | `J_AS7341` Pin 4 (`SDA`) |
| `J3-8` | `IO19` | `AS7341_INT` | `J_AS7341` Pin 5 (`INT`, optional) |

## 3. Adafruit AS7341 Breakout (`J_AS7341` — 1×6 0.1" Header)
| Pin | Breakout Label | Net Name | Notes |
| :-: | :--- | :--- | :--- |
| 1 | `VIN` | `+3V3_DIG` | Onboard 1.8 V LDO regulates down for AS7341 IC |
| 2 | `GND` | `GND` | Common ground |
| 3 | `SCL` | `I2C_SCL` | Onboard 10 kΩ pull-up + BSS138 level shifter |
| 4 | `SDA` | `I2C_SDA` | Onboard 10 kΩ pull-up + BSS138 level shifter |
| 5 | `INT` | `AS7341_INT` | Optional active-low interrupt |
| 6 | `GPIO` | `NC` | Unconnected |

## 4. Optical Head LED Harness (`J_OPT_LED` — 2×5 0.1" Header)
| Pin Pair | Channel | Anode (from `R_LEDx`) | Cathode (to `Qx` Drain) | LED Part Number |
| :---: | :--- | :---: | :---: | :--- |
| 1 / 2 | CH1 (740 nm) | `LED1_A` (via 150 Ω) | `LED1_K` (`Q1` Pin 3) | `MTE1074N1-R` |
| 3 / 4 | CH2 (850 nm) | `LED2_A` (via 68 Ω 1/2W) | `LED2_K` (`Q2` Pin 3) | `TSHG6400` |
| 5 / 6 | CH3 (890 nm) | `LED3_A` (via 68 Ω 1/2W) | `LED3_K` (`Q3` Pin 3) | `TSHF5410` |
| 7 / 8 | CH4 (940 nm) | `LED4_A` (via 68 Ω 1/2W) | `LED4_K` (`Q4` Pin 3) | `TSAL6200` |
| 9 / 10 | CH5 (45° White) | `LED5_A` (via 82 Ω) | `LED5_K` (`Q5` Pin 3) | `158563450` (5630 SMD) |

## 5. Critical Polarity & Pinout Verification Checklist (Before Power-On!)
1. **`U3` (`MCP1700-3302E/TO`, TO-92 flat face toward you, legs down)**: Left = **Pin 1 `GND`**, Middle = **Pin 2 `VIN` (+5V_PROT)**, Right = **Pin 3 `VOUT` (+3V3_ANA)**. *(Do NOT swap with 78Lxx pinout!)*
2. **`D_PD1` (`BPW34`)**: **Pin 1 Anode → `GND`**, **Pin 2 Cathode → `U2` Pin 2 (`TIA_SUM`)**. Verify flat edge / notch on exact Vishay reel.
3. **`Q1–Q5` (`AO3400A`, SOT-23 top view)**: **Pin 1 = Gate**, **Pin 2 = Source (`GND`)**, **Pin 3 = Drain (LED Cathode)**.
4. **Power-Up Test Sequence (WITHOUT ESP32 or AS7341 plugged in)**:
   - Apply +5.0 V to `J_PWR`. Verify `TP2 (+5V_PROT)` ≈ `4.70 V`, `TP3 (+3V3_ANA)` = `3.30 V ± 0.07 V`, `TP9 (VREF_0V25)` = `0.254 V ± 0.015 V`, and `TP10 (TIA_OUT)` ≈ `0.254 V` in complete darkness.
   - Shine a flashlight/IR remote at `BPW34` and verify `TP10` rises smoothly toward `3.25 V` (never > `3.35 V`).
   - Only after verifying all rails, power down and insert ESP32-DevKitC and AS7341 breakout.
