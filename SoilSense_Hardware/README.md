# SoilSense Hardware — Editable KiCad 8 Project (Option 3)

**SoilSense** is an ultra-low-cost, student-assemblable handheld agricultural optical reflectance diagnostic prototype for soil and leaf measurements.

> **Scientific Scope**: SoilSense is a multispectral reflectance instrument — **not** an elemental N-P-K analyzer (LIBS/XRF). Normalized reflectance proxies require separate empirical calibration models for soil and leaves against laboratory ground-truth assays.

## Locked Architecture (Option 3 — ~\$68–\$75 Est. Excl. Shipping)
- **Controller**: Official Espressif `ESP32-DEVKITC-32E` (38-pin V4, internal `ADC1_CH6` on `GPIO34`)
- **Visible/NIR Sensor**: Adafruit `AS7341` Breakout (`PID 4698`, onboard 1.8 V LDO + BSS138 I²C level shifter + 10 kΩ pull-ups)
- **Broadband NIR Detector**: Vishay `BPW34` silicon PIN photodiode
- **Analog Front End**: Microchip `MCP6002-I/P` dual rail-to-rail CMOS op-amp (replaces unsuitable `OPA380`), Half A TIA ($R_f = 100\text{ k}\Omega$ provisional, $C_f = 100\text{ pF}$ C0G), Half B $0.254\text{ V}$ buffered reference, powered by dedicated `MCP1700-3302E/TO` 3.3 V analog LDO
- **Illumination (5 Switched `AO3400A` Low-Side Channels)**:
  - 4 NIR bands: **740 nm** (`MTE1074N1-R`), **850 nm** (`TSHG6400`), **890 nm** (`TSHF5410`), **940 nm** (`TSAL6200`)
  - 1 Visible band: **45° High-CRI White** (`Würth 158563450`, 5630 SMD)

## Project Directory Contents
- **KiCad 8 Project**: `SoilSense_Hardware.kicad_pro`, `SoilSense_Hardware.kicad_sch` + 6 hierarchical sub-sheets (`power`, `esp32_controller`, `as7341_sensor`, `analog_afe`, `led_drivers`, `connectors_tp`), `SoilSense_Hardware.kicad_pcb` (85×65 mm 2-layer proposal)
- **Vector Schematic PDF**: `SoilSense_Hardware_Schematics.pdf` (7 pages, rendered directly from `.kicad_sch`)
- **Engineering Docs**: `design_decisions.md`, `calculations.md`, `datasheet_sources.md`, `component_verification.csv`, `pin_mapping.csv`, `bom.csv`, `wiring_guide.md`, `optical_chamber.md`, `firmware_pseudocode.md`, `validation_report.md`
- **Generator & Validator Scripts**: `scripts/generate_kicad_project.py`, `scripts/generate_kicad_pcb.py`, `scripts/validate_kicad.py`, `scripts/render_schematic_pdf.py`

## Build & Verification Instructions
1. Open `SoilSense_Hardware.kicad_pro` in **KiCad 8 or KiCad 9**.
2. Run **Schematic ERC** (`Inspect → Electrical Rules Checker`) and inspect any warnings honestly.
3. Complete final LED passive routing on `SoilSense_Hardware.kicad_pcb` and run **PCB DRC** before exporting Gerbers.
4. Follow the step-by-step power-up and `R_F1` white-reference bench tuning procedure in `wiring_guide.md` and `calculations.md`.
