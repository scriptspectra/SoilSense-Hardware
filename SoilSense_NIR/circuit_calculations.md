# SoilSense NIR — Circuit Calculations & Worst-Case Verification (Stage 4)

> **Status Tags**: `[VERIFIED]` = manufacturer datasheet / verified listing; `[ASSUMPTION]` = explicit engineering assumption; `[UNVERIFIED — REQUIRES EXPERIMENTAL CONFIRMATION]` = requires physical bench test.

---

## 1. Power System & USB-Only Architecture

- **Source**: Single 5 V USB power bank (or PC USB during programming) plugged ONLY into the **DOIT ESP32 DevKit V1 (30-pin)** USB port. **Never connect any external supply to the `VIN` header pin** (eliminates back-feed hazard D1).
- **Available 5 V Rail on DevKit V1 `VIN` (`+5V_USB`)**: USB $5.00\text{ V} \pm 5\%$ ($4.75\text{–}5.25\text{ V}$) minus the DevKit's onboard USB Schottky protection diode ($\approx 0.30\text{ V}$ at 150 mA) $\implies$ **Nominal $+4.70\text{ V}$** (range **$4.40\text{ V}$ to $5.05\text{ V}$**).
- **Dedicated Quiet Analog 3.3 V LDO (`U3`: Microchip `MCP1700-3302E/TO`, DS20001826 `[VERIFIED]`)**:
  - Input: `+5V_USB` ($4.40\text{–}5.05\text{ V}$, well inside $2.3\text{–}6.0\text{ V}$ spec).
  - Output: **`+3V3_ANA`** = $3.30\text{ V} \pm 2\%$ ($3.234\text{–}3.366\text{ V}$). Dropout $\le 350\text{ mV}$ at 250 mA (headroom $> 1.0\text{ V}$).
  - Mandatory ceramics: $C_{\text{IN}} = 1\ \mu\text{F}$ X7R, $C_{\text{OUT}} = 1\ \mu\text{F}$ X7R + $10\ \mu\text{F}$ bulk.
  - Analog load current: `MCP6002` ($200\ \mu\text{A}$ typ / $340\ \mu\text{A}$ max) + `ADS1115` ($150\ \mu\text{A}$ typ / $300\ \mu\text{A}$ max) + `VREF` divider ($25.4\ \mu\text{A}$) + `NTC` divider ($165\ \mu\text{A}$ @ 25 °C) $\approx \mathbf{0.54\text{ mA}}$ typ ($< 1.2\text{ mA}$ max).
  - Thermal dissipation (`TO-92`, $R_{\theta JA} \approx 160^\circ\text{C/W}$): $P_D = (5.05 - 3.23)\text{ V} \times 1.2\text{ mA} = 2.2\text{ mW} \implies \Delta T < 0.4^\circ\text{C}$.

### System Current & USB Power Bank Runtime
| Operating State | Current Draw (Typ / Peak) | Notes |
| :--- | :---: | :--- |
| Idle / Ready (Wi-Fi OFF, LEDs OFF) | ~55 mA / 80 mA | ESP32 active + AS7341 + ADS1115 + MCP6002 |
| Active Optical Scan (Wi-Fi OFF, **1 LED ON**) | **~105 mA / 150 mA** | Strictly 1 LED active at a time in firmware |
| Wi-Fi / BLE Upload Burst (LEDs OFF) | ~180 mA / 350 mA | Transmit *after* scan finishes |
| Fault (All 5 LEDs accidentally ON) | ~260 mA / 320 mA | Safely below 500 mA USB port limit |

With a common **5,000 mAh USB power bank** (~3,200 mAh usable at 5 V after boost efficiency), continuous scanning/logging runtime exceeds **20 hours** (>1,000 field scans).

---

## 2. Five Switched LED Drivers + Shared 10 Ω Current-Sense Resistor

### 2.1 Topology & MOSFET Gate Enhancement Check (`AO3400A`)
- Topology: `+5V_USB` ($\approx 4.70\text{ V}$) $\to R_{\text{LED},i} \to \text{LED}_i \to \text{AO3400A Drain (Pin 3)}$; all five MOSFET Sources (Pin 2) tie to shared **`LED_SRC_BUS`** $\to R_{\text{SENSE}} = \mathbf{10.0\ \Omega\ (1\%,\ 1/2\text{ W})} \to \text{GND}$.
- Gate drive: ESP32 GPIO ($3.30\text{ V}$) $\to R_G = 100\ \Omega \to \text{Gate (Pin 1)}$; $R_{PD} = 100\text{ k}\Omega$ from Gate to `GND`.
- **Critical Source-Degeneration Check** at max single-LED current $I_{\text{LED}} = 50.8\text{ mA}$:
  - $V_{\text{SENSE}} = 0.0508\text{ A} \times 10.0\ \Omega = \mathbf{0.508\text{ V}}$
  - $V_{GS} = V_{\text{GPIO}} - V_{\text{SENSE}} = 3.297\text{ V} - 0.508\text{ V} = \mathbf{2.79\text{ V}}$
  - `AO3400A` datasheet `[VERIFIED]`: $V_{GS(th)} = 0.65\text{–}1.45\text{ V}$, $R_{DS(on)} \le 52\text{ m}\Omega$ at $V_{GS} = 2.5\text{ V}$. Because $2.79\text{ V} > 2.50\text{ V}$ (even with ESP32 $V_{OH}$ droop down to $3.05\text{ V}$, $V_{GS} = 2.54\text{ V} > 2.5\text{ V}$), the MOSFET stays fully enhanced!
  - MOSFET drop & power: $V_{DS} \le 0.056 \times 0.052 = 2.9\text{ mV}$; $P_{\text{FET}} \le 0.16\text{ mW}$ ($\ll 1.0\text{ W}$ SOT-23 limit).
  - Sense resistor power: $P_{\text{SENSE}} = 0.056^2 \times 10 = 31\text{ mW}$ nominal (324 mW under all-5-ON fault $\implies$ **1/2 W 1%** rating).
  - **Current Sensing Resolution on `ADS1115 AIN2`** (PGA = $\pm 1.024\text{ V}$, LSB = $31.25\ \mu\text{V}$):
    $$\Delta I_{\text{LSB}} = \frac{31.25\ \mu\text{V}}{10.0\ \Omega} = \mathbf{3.125\ \mu\text{A}}$$
  - **Why DC Pulse vs. PWM?** Constant-DC sequential pulses (15–50 ms ON) are strictly preferred over PWM because PWM beats/aliases against the `AS7341` integration window and the `ADS1115` $\Delta\Sigma$ modulator, causing severe repeatability errors.

### 2.2 Per-Channel Resistor Calculations
Using $R_{\text{LED}} = \frac{V_{\text{SUP}} - V_F - V_{DS} - I_F \cdot R_{\text{SENSE}}}{I_F}$ with $V_{\text{SUP}} = 4.70\text{ V}$ nom ($5.05\text{ V}$ max), $R_{\text{SENSE}} = 10.0\ \Omega$:

| Ch | Wavelength & MPN | Max DC $I_F$ | $V_F$ (Typ / Min) | Target $I_F$ | Selected $R_{\text{LED}}$ (1%) | Nom $I_F$ (@ 4.70 V) | Worst-Case $I_F$ (@ 5.05 V, min $V_F$) | Worst-Case $P_R$ | Resistor Rating |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **740 nm** `MTE1074N1-R` | 50 mA | 1.80 V / 1.60 V | 20 mA | **130 Ω** | 20.7 mA | 24.6 mA (< 50 mA ✓) | 79 mW | 1/4 W (250 mW) |
| **2** | **850 nm** `TSHG6400` | 100 mA | 1.35 V / 1.20 V | 50 mA | **56 Ω** | 50.8 mA | 58.3 mA (< 100 mA ✓) | 190 mW | **1/2 W (500 mW)** |
| **3** | **890 nm** `TSHF5410` | 100 mA | 1.40 V / 1.25 V | 50 mA | **56 Ω** | 50.0 mA | 57.6 mA (< 100 mA ✓) | 186 mW | **1/2 W (500 mW)** |
| **4** | **940 nm** `TSAL6200` | 100 mA | 1.35 V / 1.20 V | 50 mA | **56 Ω** | 50.8 mA | 58.3 mA (< 100 mA ✓) | 190 mW | **1/2 W (500 mW)** |
| **5** | **White 45°** `158563450` | 100 mA | 3.00 V / 2.80 V | 20 mA | **75 Ω** | 20.0 mA | 26.5 mA (< 100 mA ✓) | 53 mW | 1/4 W (250 mW) |

*(DIY Through-Hole Alternative: If substituting `2N2222A` TO-92 NPN BJTs for `AO3400A`, use $R_B = 1.0\text{ k}\Omega$ base resistor and subtract $V_{CE(\text{sat})} \approx 0.15\text{ V}$; currents stay within ~4% of table values.)*

---

## 3. Photometric Link Budget & Dual-Range BPW34 + MCP6002 TIA

### 3.1 First-Principles Photometric Estimate `[ASSUMPTION — UNVERIFIED ON BENCH]`
For a 45° illumination / 0° detection chamber with slant distance $d = 25\text{ mm}$ ($2.5\text{ cm}$), viewed aperture radius $r = 6\text{ mm}$ ($\sin^2\theta = 6^2/(6^2+25^2) = 0.0545$), Lambertian white PTFE reference ($\rho \approx 0.95$), and `BPW34` area $A = 0.075\text{ cm}^2$:
- **940 nm `TSAL6200` at 50 mA** ($I_e \approx 36\text{ mW/sr}$ est. from 72 mW/sr @ 100 mA, $S_{940} \approx 0.60\text{ A/W}$):
  $$E_{\text{sample}} = \frac{I_e \cos 45^\circ}{d^2} \approx \frac{36 \times 0.707}{6.25} = 4.07\text{ mW/cm}^2$$
  $$E_{\text{det}} = \rho\,E_{\text{sample}}\,\sin^2\theta \approx 0.95 \times 4.07 \times 0.0545 = 0.211\text{ mW/cm}^2$$
  $$I_{ph,\text{white,940}} \approx 0.211 \times 0.075 \times 0.60 \approx \mathbf{9.5\ \mu\text{A}} \quad (\text{uncertainty }\pm 5\times\text{ due to chamber geometry})$$
- **Dark Soil ($\rho \approx 0.05\text{–}0.15$) or 740 nm LED (20 mA, lower $S_{740} \approx 0.50\text{ A/W}$)**:
  $$I_{ph,\text{dark\_soil}} \approx \mathbf{0.15\text{ to }1.5\ \mu\text{A}}$$
- **Cuvette Transmittance Mode (890 nm, low-medium absorbance)**: $I_{ph} \approx \mathbf{1\text{ to }25\ \mu\text{A}}$ depending on aperture slit.

Because photocurrent spans more than **two decades** ($0.15\ \mu\text{A}$ to $25\ \mu\text{A}$) and geometric coupling has $\pm 5\times$ pre-build uncertainty, a **single fixed $R_f$ is suboptimal**. We therefore provide a **2-range jumper-selectable feedback network (`JP_GAIN`)** plus **ADS1115 programmable gain ($\pm 4.096\text{ V}$ down to $\pm 0.256\text{ V}$)**.

### 3.2 Buffered Reference (`U2B`) & Hardware Differential ADS1115 Readout
- `R_REF1` = $120\text{ k}\Omega$ (1%), `R_REF2` = $10\text{ k}\Omega$ (1%), `C_REF` = $100\text{ nF}$ on `+3V3_ANA` $\implies V_{\text{REF}} = \mathbf{0.2538\text{ V}}$, buffered by `U2B` (MCP6002 Half B).
- `BPW34` **Anode (Pin 1) $\to$ `GND`**, **Cathode (Pin 2) $\to$ `TIA_SUM` (`U2A IN-`, Pin 2)**: applies gentle $0.254\text{ V}$ reverse bias ($I_{ro} < 0.5\text{ nA}$ typ) and produces positive-going output:
  $$V_{\text{TIA}} = V_{\text{REF}} + I_{ph} \cdot R_f$$
- **`ADS1115` Differential Channel (`AIN0 - AIN1`)**: `AIN0` = `TIA_OUT_FILT`, `AIN1` = `VREF_BIAS`. The ADC directly digitizes:
  $$V_{\text{diff}} = V_{\text{TIA}} - V_{\text{REF}} = I_{ph} \cdot R_f + V_{OS,\text{U2A}}$$
  - Eliminates the $0.254\text{ V}$ baseline from the PGA range, allowing PGA = **$\pm 0.256\text{ V}$ ($7.81\ \mu\text{V}$/LSB!)** on very dark soils!
  - `MCP6002` output clips at $3.275\text{ V} < 3.3\text{ V}$ (`+3V3_ANA`), guaranteeing `AIN0` never exceeds `ADS1115` abs max ($V_{DD} + 0.3\text{ V}$).

### 3.3 Stability, Phase Margin & Noise Analysis (Both `JP_GAIN` Ranges)
Using `MCP6002` `[VERIFIED]` ($f_{\text{GBP}} = 1.0\text{ MHz}$, $e_{ni} = 28\text{ nV}/\sqrt{\text{Hz}}$ @ 1 kHz, $i_{ni} = 0.6\text{ fA}/\sqrt{\text{Hz}}$, $C_{\text{cm}} \approx 6\text{ pF}$) and `BPW34` ($C_D \approx 65\text{ pF}$ @ 0.25 V) + $5\text{ pF}$ PCB stray $\implies C_{\text{in}} \approx 76\text{ pF}$:

| `JP_GAIN` Position | Target Use | $R_f$ (1%) | $C_{f,\min}$ (45° PM) | Selected $C_f$ (C0G/NP0) | $f_{-3\text{dB}}$ | Phase Margin | Max Linear $I_{ph}$ ($V_{\text{diff}} = 2.9\text{ V}$) | Thermal Resistor Noise ($\sqrt{4kTR_f\Delta f}$, 1 kHz BW) |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pos A (1–2)** | Leaf / Bright Soil / White Ref | **100 kΩ** | 11.0 pF | **100 pF** | 15.9 kHz | $> 75^\circ$ | **29.0 µA** | $1.28\ \mu\text{V}_{\text{rms}}$ |
| **Pos B (2–3)** | Dark Soil / Weak 740 nm / Cuvette | **470 kΩ** | 5.07 pF | **47 pF** | 7.20 kHz | **$> 75^\circ$** | **6.17 µA** | $2.78\ \mu\text{V}_{\text{rms}}$ |

- Output RC anti-aliasing filter: $R_{\text{OUT}} = 1.0\text{ k}\Omega$, $C_{\text{OUT}} = 100\text{ nF}$ ($f_c = 1.59\text{ kHz}$, $9.2\tau = 0.92\text{ ms}$).
- **Noise vs. Signal Check (Worst Case — Dark Soil at $I_{ph} = 0.20\ \mu\text{A}$ on Pos A 100 kΩ)**:
  - Signal: $V_{\text{diff}} = 20.0\text{ mV}$.
  - Total RMS noise in 1 kHz BW (dominated by thermal + op-amp $1/f$ noise): $< 15\ \mu\text{V}_{\text{rms}}$ ($\approx 2$ LSB at PGA $\pm 0.256\text{ V}$).
  - Electrical SNR: **$> 60\text{ dB}$** (1,000:1) — vastly superior to ESP32's internal 12-bit ADC (~10–20 mV noise floor)!

---

## 4. Optical-Head Temperature Sensor (`NTC_TEMP` on `ADS1115 AIN3`)
- Divider on `+3V3_ANA`: `R_NTC_TOP` = $10.0\text{ k}\Omega$ (1%) to `+3V3_ANA`; `TH1` (10 kΩ NTC @ 25 °C, e.g., Vishay `NTCLE100E3103JB0` $B = 3977\text{ K}$ or local `MF5A-3` $B = 3950\text{ K}$) to `GND`, bypassed with `C_NTC` = $100\text{ nF}$.
- At $25^\circ\text{C}$: $V_{\text{NTC}} = 1.650\text{ V}$ (sensitivity $\approx -36\text{ mV}/^\circ\text{C}$).
- Beta equation in firmware:
  $$R_{\text{NTC}} = R_{\text{TOP}} \cdot \frac{V_{\text{NTC}}}{V_{\text{ANA}} - V_{\text{NTC}}}, \qquad T(\text{K}) = \left(\frac{1}{298.15} + \frac{1}{B}\ln\frac{R_{\text{NTC}}}{10000}\right)^{-1}$$
- Self-heating: $P_{\text{NTC}} = 1.65^2 / 10000 = 0.27\text{ mW}$ (negligible $< 0.05^\circ\text{C}$).

---

## 5. I²C Bus Compatibility & Pull-Up Loading
- Devices on `GPIO21` (`I2C_SDA`) / `GPIO22` (`I2C_SCL`):
  1. `AS7341` breakout (`0x39`), powered from `+3V3_DIG` (onboard 10 kΩ pull-ups + BSS138 level shifter).
  2. `ADS1115` breakout (`0x48`, `ADDR` $\to$ `GND`), powered from `+3V3_ANA` (typical module has 10 kΩ pull-ups to its `VDD`).
- Parallel pull-up resistance: $10\text{ k}\Omega \parallel 10\text{ k}\Omega = \mathbf{5.0\text{ k}\Omega}$ (sink current $3.3\text{ V}/5\text{ k}\Omega = 0.66\text{ mA} \ll 3\text{ mA}$ I²C spec).
- At 100 kHz over a 15–25 cm harness ($C_{\text{bus}} \le 100\text{ pF}$): $t_r \approx 0.85 \times 5\text{ k}\Omega \times 100\text{ pF} = 425\text{ ns} < 1000\text{ ns}$ ✓.
- **Pre-Power Caution**: Because `ADS1115` is on `+3V3_ANA` and `AS7341` is on `+3V3_DIG`, both rails come up simultaneously from `+5V_USB` within $< 1\text{ ms}$ (difference $< 0.1\text{ V}$, well below ESD clamp conduction of 0.3 V). Never power one rail while the other is unpowered.
