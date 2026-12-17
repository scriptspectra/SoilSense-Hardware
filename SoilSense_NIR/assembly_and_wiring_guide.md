# SoilSense NIR — DIY Assembly, Perfboard & Wiring Guide (Stage 7)

## 1. CRITICAL SAFETY & PRE-POWER RULES (READ FIRST!)
1. **USB-Only Power Rule**: Power the ESP32 DevKit V1 **ONLY via its micro-USB / USB-C port** (using a USB power bank in the field, or PC USB while logging/flashing). **NEVER attach an external 5 V power supply to the `VIN` pin** while USB is connected.
2. **Local AS7341 Module Inspection (Mandatory Before Wiring!)**:
   - Inspect your AS7341 breakout board under a magnifying glass before applying power.
   - Verify it actually has an **onboard 1.8 V regulator** (5-pin SOT-23 IC near `VIN`) and **I²C level-shifting FETs/resistors** (bare AS7341 max rating is $2.2\text{ V}$!).
   - Verify the exact **silkscreen pin order** (`VIN`, `GND`, `SCL`, `SDA`, `INT`, `GPIO`) — generic modules often swap `SDA`/`SCL` or `VIN`/`GND` relative to Adafruit PID 4698!
3. **Verify Genuine ADS1115**: Check `SELF_TEST` serial output on boot (`genuine_16bit=YES`). Many cheap local "ADS1115" modules are actually 12-bit ADS1015 chips.

---

## 2. Two-Board DIY Perfboard Construction

Build on two small 2.54 mm soldered perfboards (avoid solderless breadboards — breadboard capacitance and contact noise corrupt microamp TIA readings):

### Board A: Optical Head (`46 × 65 mm` perfboard, mounts onto top of 3D-printed chamber)
1. **Ultra-Short `TIA_SUM` Node (< 10 mm)**:
   - Mount `BPW34` (`D_PD1`) facing down through the chamber top aperture: **Pin 1 (Anode, round side / longer lead? VERIFY flat edge on your Vishay package!) → `GND`**; **Pin 2 (Cathode) → `U2` (`MCP6002-I/P`) Pin 2 (`INA-`)** directly across adjacent perfboard holes.
   - Wire `R_F1A` ($100\text{ k}\Omega$ 1%) in parallel with `C_F1A` ($100\text{ pF}$ C0G) from `U2` Pin 2 (`INA-`) to `JP_GAIN` Pin 1.
   - Wire `R_F1B` ($470\text{ k}\Omega$ 1%) in parallel with `C_F1B` ($47\text{ pF}$ C0G) from `U2` Pin 2 (`INA-`) to `JP_GAIN` Pin 3.
   - Wire `JP_GAIN` Pin 2 (center) to `U2` Pin 1 (`OUTA`), and place a 2-pin jumper shunt on `1–2` (100 kΩ, leaves/bright soil) or `2–3` (470 kΩ, dark soil/cuvette).
2. **`VREF` Buffer (`U2` Half B)**:
   - `R_REF1` ($120\text{ k}\Omega$ 1%) from `+3V3_ANA` to `U2` Pin 5 (`INB+`); `R_REF2` ($10\text{ k}\Omega$ 1%) + `C_REF` ($100\text{ nF}$) from Pin 5 to `GND`.
   - Jumper `U2` Pin 7 (`OUTB`) → Pin 6 (`INB-`) → Pin 3 (`INA+`) → `J_HEAD` Pin 8 (`VREF_BIAS`).
3. **Output Filter**: `R_OUT1` ($1.0\text{ k}\Omega$) from `U2` Pin 1 to `J_HEAD` Pin 7 (`TIA_OUT_FILT`), with `C_OUT3` ($100\text{ nF}$) to `GND`.
4. **AS7341 & NTC**: Mount `AS7341` facing down inside the detector baffle well (`VIN` → `+3V3_DIG`, `GND`, `SCL`, `SDA`, `INT`). Mount `TH1` (`10k NTC`) + `R_NTC_TOP` ($10\text{ k}\Omega$ 1%) + `C_NTC` ($100\text{ nF}$) near the LED ring (`NTC_TEMP` → `J_HEAD` Pin 9).
5. **5 LEDs (`D_LED1–5`)**: Mount the four 5 mm NIR LEDs (`MTE1074N1-R`, `TSHG6400`, `TSHF5410`, `TSAL6200`) in the five 45° chamber bores; solder thin 26 AWG wires to the `Würth 158563450` 5630 SMD white LED pads and epoxy it into the 5th 45° bore. Route twisted pairs to `J_LEDS` (2×5 header).

### Board B: Mainboard (`90 × 65 mm` perfboard)
1. **30-Pin DOIT ESP32 DevKit V1** (`J1_L` & `J1_R` 1×15 female headers, 25.4 mm row spacing — **verify spacing on your physical board before soldering!**).
2. **`MCP1700-3302E/TO` (`U3`)**: Verify flat face toward you, legs down: **Left Pin 1 = `GND`**, **Middle Pin 2 = `VIN` (`+5V_USB` from DevKit `VIN`)**, **Right Pin 3 = `VOUT` (`+3V3_ANA`)**. Solder `1 µF` ceramic caps directly across `VIN–GND` and `VOUT–GND`, plus `100 µF` bulk cap across `DevKit VIN–GND`.
3. **`ADS1115` Module (`0x48`)**: `VDD` → `+3V3_ANA`, `GND` → `GND`, `ADDR` → `GND`, `SCL` → `D22`, `SDA` → `D21`, `ALRT` → `D17`, `A0` → `TIA_OUT_FILT`, `A1` → `VREF_BIAS`, `A2` → `LED_ISENSE`, `A3` → `NTC_TEMP`.
4. **5 LED Drivers (`Q1–Q5`) + Shared `10 Ω` Sense Resistor**:
   - Solder `AO3400A` onto SOT-23-to-DIP adapters (1=Gate, 2=Source, 3=Drain) **OR** use through-hole **`2N2222A` (TO-92)** with **`1.0 kΩ` base resistors** instead of `100 Ω`.
   - Tie all 5 Sources (or `2N2222A` Emitters) together to **`LED_SRC_BUS`**, through **`R_SENSE` (`10.0 Ω 1% 0.5 W`)** to `GND`. Filter `LED_SRC_BUS` with `1.0 kΩ` + `100 nF` into `ADS1115 A2`.
   - Star-ground rule: tie `R_SENSE` ground end directly to the ESP32 `GND` pin closest to USB (`J1_L-14`), separate from the `+3V3_ANA` analog return wire.
5. **User Interface**: Tactile switch `SW1` from `D18` to `GND` (w/ `100 nF` debounce cap); `330 Ω` + green LED `D_STAT` from `D19` to `GND`.

---

## 3. Step-by-Step Safe Power-Up Test (DO NOT SKIP!)
1. **Unplug ESP32 DevKit V1, AS7341, and ADS1115** from their sockets. Power Mainboard `VIN` briefly at 5 V (bench supply current-limited to 100 mA) ONLY for this bare-board check, OR plug in ESP32 alone first:
   - Better USB-only check: Plug USB into ESP32 **alone** on the Mainboard (with Optical Head & ADS1115 unplugged). Verify `TP1 (+5V_USB)` = `4.5–5.0 V`, `TP4 (+3V3_DIG)` = `3.30 V ± 0.1 V`, `TP2 (+3V3_ANA)` = `3.30 V ± 0.07 V`. Unplug USB.
2. Plug in Optical Head `J_HEAD` (leave `J_LEDS` unplugged). Power via USB. Verify `TP7 (VREF)` = `0.254 V ± 0.015 V`. Cover `BPW34` completely: `TP8 (TIA_OUT)` should read `0.254 V ± 0.010 V`. Shine an IR TV remote or phone flashlight at `BPW34`: `TP8` should rise smoothly toward `3.25 V` (never > `3.35 V`). Unplug USB.
3. Insert `ADS1115` and `AS7341` (only after confirming AS7341 pinout!), plug `J_LEDS`, flash firmware via USB, and run `TEST` in Serial Monitor (`115200` baud).
