# SoilSense NIR — Official Datasheet & Supplier Documentation Sources

> **Honesty Disclosure**: Parameters were verified from official manufacturer product pages and distributor listings retrieved on 2026-12-17. Internal PDF table/page citations marked `TBD — confirm in local PDF` should be checked against downloaded PDF archives prior to formal publication.

| Component | Manufacturer & MPN | Doc ID / Rev | Official URL | Key Verified Specifications |
| :--- | :--- | :--- | :--- | :--- |
| **Controller Board** | DOIT `ESP32 DevKit V1` (30-pin, `ESP32-WROOM-32`) | Espressif `ESP32-WROOM-32` DS | https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf | 30-pin 2×15 header, 3.3 V logic (not 5 V tolerant), GPIO34–39 input-only, power via USB ONLY |
| **Multispectral Sensor** | ams-OSRAM `AS7341` (breakout) | `DS000504` | https://ams-osram.com/products/sensor-solutions/ambient-light-color-spectral-proximity-sensors/ams-as7341-11-channel-spectral-sensor | Bare IC $V_{DD}$ 1.7–2.0 V (abs max 2.2 V); I²C `0x39`; 8 VIS + Clear + NIR (~910 nm); GAIN 0.5×–512× |
| **AS7341 Reference Breakout** | Adafruit `PID 4698` | Adafruit Learning Guide | https://learn.adafruit.com/adafruit-as7341-10-channel-light-color-sensor-breakout | 3–5 V VIN, onboard 1.8 V LDO, BSS138 level shifter, 10 kΩ pull-ups (local module: verify before use!) |
| **16-Bit I²C ADC** | Texas Instruments `ADS1115IDGS` (breakout) | `SBAS444` | https://www.ti.com/product/ADS1115 | 2.0–5.5 V, 16-bit $\Delta\Sigma$, 8–860 SPS, PGA ±0.256 V to ±6.144 V, I²C `0x48` (`ADDR`→GND), inputs ≤ $V_{DD}+0.3\text{ V}$ |
| **Photodiode** | Vishay `BPW34` | Doc `81521`, Rev 2.1 (2011-08-23) | https://www.vishay.com/en/product/81521/ | DIL-2 THT (1=A, 2=K), $V_R$ max 60 V, $I_{ro}$ 2 nA typ / 30 nA max, $C_D$ 70 pF @ 0 V, $7.5\text{ mm}^2$, peak 900 nm |
| **TIA & Ref Op-Amp** | Microchip `MCP6002-I/P` | `DS21733` | https://www.microchip.com/en-us/product/mcp6002 | PDIP-8, 1.8–6.0 V, RRIO, $I_B = 1\text{ pA}$ typ, $V_{OS} \pm 4.5\text{ mV}$, GBW 1 MHz, $e_{ni} = 28\text{ nV}/\sqrt{\text{Hz}}$ @ 1 kHz |
| **Analog 3.3 V LDO** | Microchip `MCP1700-3302E/TO` | `DS20001826` | https://www.microchip.com/en-us/product/mcp1700 | TO-92 (1=GND, 2=VIN, 3=VOUT), $V_{IN}$ 2.3–6.0 V, 3.3 V ±2%, 250 mA, dropout 178 mV typ, 1 µF ceramic caps |
| **Low-Side LED MOSFET** | Alpha & Omega `AO3400A` | AOS `AO3400A` DS | https://www.aosmd.com/res/datasheets/AO3400A.pdf | SOT-23 (1=G, 2=S, 3=D), 30 V / 5.7 A, $V_{GS(th)}$ 0.65–1.45 V, $R_{DS(on)} \le 52\text{ m}\Omega$ @ 2.5 V, $P_D$ 1.4 W |
| **740 nm LED** | Marktech `MTE1074N1-R` | Marktech DS | https://marktechopto.com/products/mte1074n1-r/ | 740 nm, FWHM 30 nm, $V_F$ 1.8 V typ @ 20 mA, max DC 50 mA, 5 mm THT |
| **850 nm LED** | Vishay `TSHG6400` | Doc `84636` | https://www.vishay.com/en/product/84636/ | 850 nm, $V_F$ 1.35 V typ @ 100 mA, max DC 100 mA, $\pm 27^\circ$, 5 mm THT |
| **890 nm LED** | Vishay `TSHF5410` | Doc `81303`, Rev 1.8 (2025-03-17) | https://www.vishay.com/en/product/81303/ | 890 nm, $V_F$ 1.40 V typ @ 100 mA, max DC 100 mA, $\pm 27^\circ$, 5 mm THT |
| **940 nm LED** | Vishay `TSAL6200` | Doc `81010`, Rev 2.4 | https://www.vishay.com/en/product/81010/ | 940 nm, $V_F$ 1.35 V typ @ 100 mA, max DC 100 mA, $\pm 17^\circ$, 5 mm THT |
| **45° White LED** | Würth Elektronik `158563450` | WL-SWTP 5630 DS | https://www.we-online.com/en/components/products/WL-SWTP | 5630 SMD, CRI ~85 typ, $V_F \approx 3.0\text{ V}$ typ (verify full SPD curve in PDF) |
| **Temperature NTC** | Vishay `NTCLE100E3103JB0` *(or local `MF5A-3 10K 3950`)* | Doc `29049` | https://www.vishay.com/en/product/29049/ | 10 kΩ @ 25 °C, $B_{25/85} = 3977\text{ K}$ (local `MF5A-3`: $B = 3950\text{ K}$, configurable in firmware) |
