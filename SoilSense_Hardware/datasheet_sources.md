# SoilSense — Official Datasheet & Documentation Sources

> **Verification Note**: Parameters were verified from manufacturer documentation and authorized distributor listings (DigiKey, Mouser, Adafruit) retrieved on 2026-12-17. Exact internal PDF page/table numbers marked `TBD (verify in local PDF)` should be cross-checked if downloading archival PDFs for formal certification.

| Component | Manufacturer & MPN | Document ID / Revision | Official Source URL | Key Verified Specifications |
| :--- | :--- | :--- | :--- | :--- |
| **Multispectral IC** | ams-OSRAM `AS7341-DLGM` | `DS000504` | https://ams-osram.com/products/sensor-solutions/ambient-light-color-spectral-proximity-sensors/ams-as7341-11-channel-spectral-sensor | $V_{DD}$ 1.7–2.0 V (abs max 2.2 V); I²C `0x39`; 8 VIS + Clear + NIR + Flicker |
| **AS7341 Breakout** | Adafruit `PID 4698` | Adafruit AS7341 Guide & Eagle Files | https://learn.adafruit.com/adafruit-as7341-10-channel-light-color-sensor-breakout | 3–5 V VIN, onboard 1.8 V LDO, BSS138 level shifter, 10 kΩ pull-ups, onboard white LED on LDR |
| **Photodiode** | Vishay `BPW34` | Doc `81521`, Rev. 2.1 (23-Aug-2011) | https://www.vishay.com/en/product/81521/ | $V_R$ max 60 V, $I_{ro}$ 2 nA typ / 30 nA max, $C_D$ 70 pF (0 V), $\lambda_p = 900\text{ nm}$, $7.5\text{ mm}^2$ |
| **Rejected Op-Amp** | Texas Instruments `OPA380AID` | `SBOS291`, Rev. G | https://www.ti.com/product/OPA380 | $V_{CM}$ max $(V^+)-1.8\text{ V}$ (=1.5 V @ 3.3 V) — **Rejected for 3.3 V single-supply** |
| **Selected Op-Amp** | Microchip `MCP6002-I/P` | `DS21733` | https://www.microchip.com/en-us/product/mcp6002 | $V_{DD}$ 1.8–6.0 V, RRIO, $I_B = 1\text{ pA}$ typ, $V_{OS} \pm 4.5\text{ mV}$ max, GBW 1 MHz, PDIP-8 |
| **Analog 3.3 V LDO** | Microchip `MCP1700-3302E/TO` | `DS20001826` | https://www.microchip.com/en-us/product/mcp1700 | $V_{IN}$ 2.3–6.0 V, $V_{OUT}$ 3.3 V $\pm 2\%$, 250 mA, dropout 178 mV typ, TO-92 (1=GND, 2=VIN, 3=VOUT) |
| **Controller Board** | Espressif `ESP32-DEVKITC-32E` | ESP32-DevKitC V4 Getting Started & ESP32-WROOM-32E DS | https://docs.espressif.com/projects/esp-idf/en/latest/esp32/hw-reference/esp32/get-started-devkitc.html | 38-pin J2/J3 pinout, GPIO34 input-only ADC1_CH6, ADC1 11 dB linear window 150–2450 mV |
| **Low-Side MOSFET** | Alpha & Omega `AO3400A` | AOS `AO3400A` Datasheet | https://www.aosmd.com/res/datasheets/AO3400A.pdf | SOT-23 (1=G, 2=S, 3=D), $V_{DS}$ 30 V, $I_D$ 5.7 A, $V_{GS(th)}$ 0.65–1.45 V, $R_{DS(on)} \le 52\text{ m}\Omega$ @ 2.5 V |
| **740 nm LED** | Marktech `MTE1074N1-R` | Marktech `MTE1074N1-R` DS | https://marktechopto.com/products/mte1074n1-r/ | $\lambda_p = 740\text{ nm}$, FWHM 30 nm, $V_F$ 1.8 V typ @ 20 mA, max DC 50 mA, 5 mm THT |
| **850 nm LED** | Vishay `TSHG6400` | Doc `84636` | https://www.vishay.com/en/product/84636/ | $\lambda_p = 850\text{ nm}$, $V_F$ 1.35 V typ @ 100 mA, max DC 100 mA, $\varphi = \pm 27^\circ$, 5 mm THT |
| **890 nm LED** | Vishay `TSHF5410` | Doc `81303`, Rev. 1.8 (17-Mar-2025) | https://www.vishay.com/en/product/81303/ | $\lambda_p = 890\text{ nm}$, $V_F$ 1.40 V typ @ 100 mA, max DC 100 mA, $\varphi = \pm 27^\circ$, 5 mm THT |
| **940 nm LED** | Vishay `TSAL6200` | Doc `81010`, Rev. 2.4 | https://www.vishay.com/en/product/81010/ | $\lambda_p = 940\text{ nm}$, $V_F$ 1.35 V typ @ 100 mA, max DC 100 mA, $\varphi = \pm 17^\circ$, 5 mm THT |
| **45° White LED** | Würth Elektronik `158563450` | WL-SWTP 5630 DS | https://www.we-online.com/en/components/products/WL-SWTP | CRI 85 typ, $V_F \approx 3.0\text{ V}$ typ, 5630 SMD package |
