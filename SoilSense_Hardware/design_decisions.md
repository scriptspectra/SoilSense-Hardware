# SoilSense — Design Decisions & Architecture Review (Phase 2)

## 1. Locked Target Architecture (Option 3 — Ultra-Low-Cost Student 4-Band + 45° White)

| Subsystem | Original Proposal | Final Locked Design | Engineering Justification |
| :--- | :--- | :--- | :--- |
| **Controller** | ESP32 DevKit V1 | **Official Espressif `ESP32-DEVKITC-32E` (38-pin V4)** | Verified official J2/J3 2×19 header pinout, documented onboard AMS1117-3.3, active DigiKey stock (\$10.00). |
| **Visible/NIR Sensor** | AS7341 breakout | **Adafruit AS7341 Breakout (`PID 4698`)** | Bare AS7341 is 1.8 V only (abs max 2.2 V). Breakout adds 1.8 V LDO, BSS138 I²C level shifter, and 10 kΩ pull-ups. |
| **Broadband NIR Detector** | Vishay `BPW34` | **Vishay `BPW34` (Si PIN, $7.5\text{ mm}^2$)** | Retained; provides high sensitivity at 740–940 nm (peak 900 nm) when paired with sequential LED illumination in a light-tight chamber. |
| **TIA Op-Amp** | TI `OPA380` w/ 1.65 V ref | **Microchip `MCP6002-I/P` (Dual RRIO CMOS) w/ 0.25 V buffered ref** | **Critical Fix:** `OPA380` $V_{CM}$ ceiling is $(V^+)-1.8\text{ V}=1.5\text{ V}$ at 3.3 V supply (violated by 1.65 V ref), cannot swing to 0 V without a negative rail, and costs \$7.91. `MCP6002` (\$0.48, PDIP-8) is rail-to-rail I/O, 1 pA $I_B$, and its second half buffers $V_{\text{REF}}=0.250\text{ V}$. |
| **ADC** | Evaluate internal vs external | **ESP32 Internal `ADC1_CH6` (`GPIO34`)** *(with 64× oversampling & linear-window bias)* | Chosen for ultra-low student budget (saves \$11.73–\$14.95). `V_REF = 0.250 V` keeps dark baseline above ESP32 ADC1's ~150 mV dead zone; max output capped at ~2.25 V (<2.45 V upper nonlinearity). External `ADS1115` remains the recommended Phase-2 upgrade for dark soils. |
| **NIR LEDs** | 6 bands (730, 760, 810, 850, 880, 940 nm) | **4 Active In-Stock NIR Bands: 740, 850, 890, 940 nm** | Drops specialty 770 nm (\$5.23) and 810 nm (\$5.65) to save \$10.88. Replaces obsolete `SFH 485` / `TSHA5200` with active Vishay `TSHF5410` (890 nm, \$0.74). Uses `TSHG6400` (850 nm, $\pm 27^\circ$) instead of narrow $\pm 3^\circ$ `VSLY5850`. |
| **Visible Illuminator** | *(Omitted in original proposal)* | **Switched 45° High-CRI White LED (`Würth 158563450`, 5630 SMD, CRI 85)** | **Optical Fix:** Without a broadband visible light source, AS7341's 8 visible channels (415–680 nm) read zero in a dark chamber. Placing the white LED at 45° avoids specular glare from the breakout's 0° onboard white LED. |
| **LED Drivers** | 6× `AO3400A` low-side | **5× `AO3400A` low-side MOSFETs (SOT-23)** | Verified logic-level enhancement at $V_{GS}=2.5\text{ V}$ ($R_{DS(on)} \le 52\text{ m}\Omega$). Strictly 1 LED active at a time in firmware. |
| **Analog Power Rail** | Shared 3.3 V rail | **Dedicated `MCP1700-3302E/TO` 3.3 V LDO (`+3V3_ANA`)** | Isolates BPW34 TIA from ESP32 CPU/Wi-Fi switching noise on the DevKit's onboard AMS1117-3.3. |
| **Pin Assignment Revision** | `GPIO14` for 940 nm | **Moved off `GPIO14` (boot PWM glitch)** | LEDs assigned to clean, glitch-free GPIOs: `GPIO25, 26, 27, 32, 33`. `GPIO19` for optional `AS7341_INT`. `GPIO34` verified input-only ADC1. |

---

## 2. Scientific Scope, Sensor Distinction & Limitations

### What AS7341 + BPW34 Can and Cannot Measure
- **AS7341 (under 45° White LED)**: Measures 8 narrow-ish visible bands (415, 445, 480, 515, 555, 590, 630, 680 nm) plus Clear and a single broad NIR (~910 nm) channel. Useful for leaf chlorophyll/greenness indices (red-edge/green ratios) and soil color/organic-matter proxies.
- **BPW34 (under Sequential 740, 850, 890, 940 nm LEDs)**: The BPW34 is a **broadband silicon PIN photodiode (400–1100 nm)**, **NOT** a narrow-band spectrometer (do not equate it to an AS7263). Wavelength selectivity comes solely from turning on **one LED at a time inside a light-tight chamber**. Each channel measures the weighted spectral integral:
  $$I_{ph,i} \propto \int E_{\text{LED},i}(\lambda)\,R_{\text{sample}}(\lambda)\,S_{\text{BPW34}}(\lambda)\,d\lambda$$
- **Justification of BPW34**: Yes — in a dark chamber, BPW34 adds repeatable 740, 850, 890, and 940 nm reflectance proxies with a large $7.5\text{ mm}^2$ active area peaking at 900 nm, covering the red-edge (740 nm) and NIR plateau/water-shoulder (850–940 nm) that AS7341 cannot resolve separately.
- **Non-Elemental Limitation**: SoilSense is a **multispectral reflectance instrument**, NOT LIBS, XRF, or ICP-OES. It **cannot directly measure elemental N, P, or K**. Any agricultural estimate requires **separate empirical calibration models for soil vs. leaves** trained against laboratory ground-truth assays.
- **Major Confounding Factors**:
  1. **Soil Moisture**: Water strongly darkens soil across visible and NIR bands (internal reflection effect), shifting reflectance far more than nutrient differences.
  2. **Soil Texture & Particle Size**: Coarse aggregates cast micro-shadows; samples must be air-dried, sieved (e.g., 2 mm), and flattened uniformly.
  3. **Leaf Species, Age & Surface Gloss**: Waxy cuticles cause specular reflection (mitigated by 45°/0° geometry, not eliminated).
  4. **Ambient Light Leakage**: Any light entering the chamber contaminates the broadband BPW34 directly; dark subtraction $(S_i - D_i)$ only removes *constant* ambient leakage, not flickering or shifting sunlight.
  5. **LED Thermal Drift**: LED output and peak wavelength drift with junction temperature; short measurement pulses (10–20 ms) and frequent white-reference normalization are mandatory.
