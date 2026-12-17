# SoilSense NIR (Rev 2.0 DIY) — Verification & Engineering Audit Report

## 1. Honest Verification Status Matrix

| Check | Status | Details & Honest Boundaries |
| :--- | :---: | :--- |
| **Stage 1 Audit Fixes (D1–D13)** | **VERIFIED FIXED** | USB-only power fixes D1; hierarchical `J_HEAD`/`J_LEDS` harness fixes D2; 100% synchronized PCB fixes D3; `PWR_FLAG`s on all power rails fix D4; `/<root>/<subsheet>` instance paths + `sheet_instances` fix D5; verified KiCad + local `.pretty` footprints fix D7. |
| **Datasheet & Pinout Verification** | **VERIFIED** | 30-pin DOIT DevKit V1, BPW34 (Doc 81521), MCP6002 (DS21733), MCP1700 (DS20001826), AO3400A, ADS1115 (SBAS444), AS7341 (DS000504), MTE1074N1-R, TSHG6400, TSHF5410, TSAL6200, Würth 158563450, NTCLE100E3103JB0. **Exception:** Local AS7341 module pinout/LDO marked `VERIFY_ON_ARRIVAL`. |
| **Python Strict Pre-ERC & PCB Audit** | **PASS (0 Err, 0 Warn)** | `scripts/validate_soilsense_nir.py` verified balanced S-expressions, pin-to-wire snapping, 100% hierarchical port match, `PWR_FLAG` reachability, valid instance paths, local `.pretty` footprint presence, and PCB netlist checks (`R_LED1–5`, `Q1–Q5`, `R_SENSE`, all 85 BOM/TP refs). |
| **Python ML Pipeline (`--selftest`)** | **PASS (Code Only)** | `ml/soilsense_calibration.py --selftest` executed end-to-end on synthetic dummy data confirming NumPy/Pandas/SciPy/Scikit-learn `GroupKFold` + MSC + SNV + Hotelling $T^2$ run without error or data leakage. |
| **Native KiCad ERC & DRC** | **PENDING (KiCad Not Installed)** | KiCad is not installed on this machine. Install KiCad 8/9, open `SoilSense_NIR.kicad_pro`, run native **ERC** and complete remaining copper trace routing on `SoilSense_NIR.kicad_pcb`, then run native **DRC** before ordering PCBs. |
| **SPICE Simulation** | **NOT RUN (No Tool)** | Neither `ngspice` nor `LTspice` is installed; TIA stability ($>75^\circ$ PM), bandwidth, and noise analyzed analytically. |
| **Physical Prototype Testing** | **NOT TESTED** | No hardware has been assembled or bench-measured. `R_F1A/B` photocurrent predictions carry $\pm 5\times$ geometric uncertainty until measured with the physical chamber and white PTFE reference. |

> **Engineering Rule Reminder**: Passing static ERC/pre-ERC checks does **not** prove optical throughput, absence of ambient light leaks, or agricultural calibration accuracy. Physical bench validation and independent laboratory reference testing are mandatory.

## 2. Open Risks & Items Requiring User Verification
1. **Local AS7341 Module Verification**: Confirm 1.8 V LDO, I²C level shifting, and exact pin order on your local module before applying 3.3 V.
2. **Counterfeit ADS1115 Risk**: Local budget modules occasionally ship 12-bit `ADS1015` ICs; firmware `verifyGenuine16Bit()` tests for this automatically on boot.
3. **Physical 30-Pin DevKit V1 Header Width**: Measure your physical DevKit V1 pin-row spacing (usually 25.4 mm / 1.0 in, occasionally 27.94 mm / 1.1 in on wide clones!) before soldering headers on perfboard or ordering a PCB.
4. **740/850/890/940 nm LED Procurement**: Only commodity 850 nm is widely stocked locally (without datasheets); named Vishay/Marktech LEDs require DigiKey/Mouser import.
