# SoilSense — Verification, Pre-ERC & Engineering Audit Report

## 1. Honest Verification Status Summary

| Verification Gate | Status | Details & Honest Limitations |
| :--- | :---: | :--- |
| **Datasheet Pinout & Rating Audit** | **PASS (Verified)** | All active ICs, ESP32-DevKitC-32E (38-pin J2/J3), Adafruit AS7341 PID 4698, BPW34, MCP6002, MCP1700-3302E, AO3400A, and all 5 LEDs verified against manufacturer docs. Obsolete parts (`MTE2081-OH5`, `SFH 485`, `TSHA5200`) replaced with active in-stock parts. |
| **Analog TIA Analytical Checks** | **PASS (Analytical)** | Replaced unsuitable `OPA380` with `MCP6002-I/P`. $V_{\text{REF}} = 0.254\text{ V}$ buffered by `U2B`; $C_f = 100\text{ pF}$ C0G gives $>75^\circ$ phase margin; output strictly $\le 3.3\text{ V}$ (safe for `GPIO34`). $R_f = 100\text{ k}\Omega$ marked **PROVISIONAL** for bench tuning. |
| **SPICE Simulation** | **NOT RUN (No Tool)** | `ngspice` / `LTspice` not installed in workspace; analytical verification used instead. |
| **Python Pre-ERC Schematic Check** | **PASS (0 Err, 0 Warn)** | `scripts/validate_kicad.py` verified balanced KiCad 8 S-expressions across all 7 `.kicad_sch` files, exact pin-to-wire snapping, zero floating pins, 100% hierarchical port match, zero duplicate designators, and 100% footprint assignments. |
| **Native KiCad `kicad-cli` ERC** | **PENDING (KiCad Not Installed)** | KiCad is not installed on this machine. **You MUST open `SoilSense_Hardware.kicad_pro` in KiCad 8/9 and run native ERC before fabrication.** |
| **Native KiCad `kicad-cli` DRC** | **PENDING (KiCad Not Installed)** | `SoilSense_Hardware.kicad_pcb` is a 2-layer **layout proposal** with key critical traces routed (`TIA_SUM` < 6 mm, I2C, power trunk, `B.Cu` GND pour). Complete remaining LED driver routing and run native KiCad DRC before generating Gerbers. |

> **Rule #6 Reminder**: Passing ERC (whether Python pre-ERC or native KiCad ERC) checks only netlist connectivity and pin-type compatibility — it does **not** prove analog stability, optical signal-to-noise ratio, or field calibration accuracy.

## 2. Unresolved Engineering Decisions & Open Risks
1. **Bench Tuning of `R_F1` (`100 kΩ` Provisional)**: Exact photocurrent depends on the 3D-printed chamber's internal surface finish and LED alignment. Measure `TP10` on the white PTFE reference first and adjust `R_F1` ($47\text{ k}\Omega$ to $470\text{ k}\Omega$) so white-reference output sits at $2.0\text{–}2.3\text{ V}$.
2. **ESP32 Internal ADC1 Noise & Dark-Soil Resolution**: Option 3 saves \$14.95 by omitting `ADS1115`, at the cost of lower SNR on very dark/wet soils. Keep Wi-Fi OFF during scans, use 64× oversampling, and use ESP-IDF `esp_adc_cal` eFuse calibration. Upgrade to `ADS1115` on the existing I²C bus (`0x48`) if dark-soil precision proves insufficient.
3. **PCB Completion Before Fabrication**: `SoilSense_Hardware.kicad_pcb` places all major blocks and routes critical analog/I²C/power paths; finish routing the 5 LED driver passives (`R_LED1–5`, `R_G1–5`, `R_PD1–5`) and run native KiCad DRC before ordering from JLCPCB.
4. **45° SMD White LED Mounting**: `Würth 158563450` is a 5630 SMD package (tier-1 high-CRI white LEDs are not stocked in 5 mm THT). Solder onto a small 10×10 mm protoboard/carrier angled at 45° inside the optical chamber.
5. **Local PDF Page/Table Archive**: Download official manufacturer PDFs listed in `datasheet_sources.md` if formal archival page/table citations are required for academic submission.
