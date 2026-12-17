# SoilSense — Engineering Calculations & Worst-Case Checks (Phase 3)

> **Classification Legend**: `[VERIFIED]` = directly from manufacturer datasheet; `[ASSUMPTION]` = stated engineering assumption; `[PROVISIONAL]` = bench-tunable value pending physical chamber characterization.

---

## 1. Power Input, Protection & Voltage Regulation

### 1.1 Input Protection (`F1` PTC + `D1` Schottky)
- **External Supply**: Regulated $+5.0\text{ V} \pm 5\%$ ($4.75\text{ V}$ to $5.25\text{ V}$), rated $\ge 1.0\text{ A}$ `[ASSUMPTION]`.
- **PTC Fuse `F1`**: $500\text{ mA}$ hold / $1.0\text{ A}$ trip resettable PTC.
- **Reverse-Polarity Protection `D1`**: `1N5819` / `SS14` Schottky diode ($V_F \approx 0.30\text{ V}$ typ at $150\text{ mA}$, $I_F(\text{max}) = 1.0\text{ A}$).
- **Protected 5 V Rail (`+5V_PROT`)**:
  - Nominal: $5.00\text{ V} - 0.30\text{ V} = \mathbf{4.70\text{ V}}$
  - Minimum (4.75 V supply, 0.35 V drop): $\mathbf{4.40\text{ V}}$
  - Maximum (5.25 V supply, 0.20 V light-load drop): $\mathbf{5.05\text{ V}}$

### 1.2 Dedicated Analog 3.3 V LDO (`U3`: Microchip `MCP1700-3302E/TO`)
- Datasheet (`DS20001826`) `[VERIFIED]`:
  - $V_{IN}$ operating range: $2.3\text{ V}$ to $6.0\text{ V}$ → $4.40\text{–}5.05\text{ V}$ is safely inside range.
  - $V_{OUT} = 3.30\text{ V} \pm 2\%$ ($3.234\text{ V}$ to $3.366\text{ V}$).
  - Dropout voltage: $178\text{ mV}$ typ, $350\text{ mV}$ max at $250\text{ mA}$. Headroom available: $4.40 - 3.37 = 1.03\text{ V} \gg 0.35\text{ V}$.
  - Stability capacitors: $C_{IN} = 1\ \mu\text{F}$ ceramic, $C_{OUT} = 1\ \mu\text{F}$ ceramic (plus $10\ \mu\text{F}$ bulk).
- **Analog Load Current (`+3V3_ANA`)**:
  - `MCP6002` (2 op-amps): $2 \times 100\ \mu\text{A}$ typ ($340\ \mu\text{A}$ max) `[VERIFIED]`
  - Bias divider (`R_REF1` = 120 kΩ, `R_REF2` = 10 kΩ): $3.3\text{ V} / 130\text{ k}\Omega = 25.4\ \mu\text{A}$
  - TIA feedback current (max): $\le 30\ \mu\text{A}$
  - **Total `+3V3_ANA` current**: **$\approx 0.26\text{ mA}$ typ ($< 0.5\text{ mA}$ max)**.
- **Thermal Check (`MCP1700-3302E/TO`, TO-92, $R_{\theta JA} \approx 160^\circ\text{C/W}$)**:
  $$P_D = (5.05 - 3.23)\text{ V} \times 0.5\text{ mA} = 0.91\text{ mW} \implies \Delta T < 0.2^\circ\text{C}$$

### 1.3 System Power Budget (Worst-Case Peak)
| Load | Rail | Typical Current | Peak Current | Notes |
| :--- | :--- | :---: | :---: | :--- |
| ESP32-DevKitC-32E (active, Wi-Fi OFF during scan) | `+5V_PROT` → onboard AMS1117-3.3 | 80 mA | 120 mA | Keep Wi-Fi/BLE OFF during optical measurements to prevent ADC noise! |
| ESP32-DevKitC-32E (Wi-Fi TX burst, LEDs OFF) | `+5V_PROT` | 150 mA | 350 mA | Transmit results *after* scan completes |
| Adafruit AS7341 Breakout (`PID 4698`, onboard LED OFF) | `+3V3_DIG` | 0.3 mA | 1.0 mA | Core IC ~210 µA active |
| Dedicated Analog Rail (`MCP6002` + BPW34) | `+3V3_ANA` | 0.3 mA | 0.5 mA | Via `MCP1700-3302E` |
| **Single Active LED Channel** (firmware enforces 1-at-a-time) | `+5V_PROT` | 20–50 mA | 56 mA | Max single channel = 850/890/940 nm |
| **Total During Optical Scan (Wi-Fi OFF, 1 LED ON)** | `+5V_PROT` | **~131 mA** | **~178 mA** | Well below 500 mA PTC hold rating |
| **Fault Condition (All 5 LEDs accidentally ON simultaneously)** | `+5V_PROT` | ~188 mA (LEDs only) | ~310 mA total | Still below 500 mA PTC; firmware interlock prevents this |

---

## 2. Analog Front End — BPW34 + MCP6002 TIA & Buffered Reference

### 2.1 Why OPA380 Was Rejected
Per TI `SBOS291` Rev. G `[VERIFIED]`:
- `OPA380` input common-mode range is $V^-$ to $(V^+) - 1.8\text{ V}$.
- At $V^+ = 3.3\text{ V}$, $V_{CM,\max} = 3.3 - 1.8 = \mathbf{1.50\text{ V}}$. The proposed $1.65\text{ V}$ virtual reference violates this limit.
- Furthermore, `OPA380` cannot swing linearly to $0\text{ V}$ without an external negative supply pull-down rail, has 90 MHz GBW (unnecessary and unstable on student layouts), and costs \$7.91.

### 2.2 Buffered Reference Voltage (`U2B` — MCP6002 Half B)
- ESP32 internal `ADC1` at `ADC_ATTEN_DB_11` has a documented nonlinear dead zone below **~150 mV** and compresses above **~2450 mV** `[VERIFIED]`.
- Setting $V_{\text{REF}} = \mathbf{0.254\text{ V}}$ places the dark output cleanly inside the linear ADC window while maximizing positive dynamic range ($2.45 - 0.25 = \mathbf{2.20\text{ V}}$ linear span).
- **Resistor Divider** from `+3V3_ANA` ($3.30\text{ V}$):
  - `R_REF1` = $120\text{ k}\Omega$ (1%), `R_REF2` = $10\text{ k}\Omega$ (1%), bypass cap `C_REF` = $100\text{ nF}$:
  $$V_{\text{REF}} = 3.30\text{ V} \times \frac{10\text{ k}\Omega}{120\text{ k}\Omega + 10\text{ k}\Omega} = \mathbf{0.2538\text{ V}}$$
- **Why Buffered?** `U2B` (unity-gain follower) provides $< 1\ \Omega$ AC output impedance to `U2A`'s non-inverting input, eliminating divider impedance drift and decoupling noise. Note: `V_REF` scales ratiometrically with `+3V3_ANA`, and any DC offset (including `MCP6002`'s $\pm 4.5\text{ mV}$ max $V_{OS}$) is removed by dark subtraction $(S_i - D_i)$.

### 2.3 Photodiode Polarity & Transimpedance Gain (`U2A` — MCP6002 Half A)
- **Connection**: BPW34 **Anode (Pin 1) → `GND`**; **Cathode (Pin 2) → `TIA_SUM` (`U2A IN-`, Pin 2)**.
- Because `U2A IN+` (Pin 3) is at $+0.254\text{ V}$, virtual short holds `TIA_SUM` at $+0.254\text{ V}$, applying a gentle **$0.254\text{ V}$ reverse bias** across BPW34 (dark current $I_{ro} < 0.5\text{ nA}$ vs $2\text{ nA}$ typ at $10\text{ V}$).
- Photocurrent $I_{ph}$ flows from Cathode (`TIA_SUM`) → Anode (`GND`). `U2A` sources $I_{ph}$ through $R_f$ to maintain `TIA_SUM` at $V_{\text{REF}}$:
  $$V_{\text{OUT}} = V_{\text{REF}} + I_{ph} \cdot R_f$$
- **Provisional Feedback Resistor $R_f$ `[PROVISIONAL]`**:
  - Estimated white-reference irradiance at 25 mm in a 45°/0° matte-black chamber from a 50 mA NIR LED: $E_e \approx 0.1\text{–}0.4\text{ mW/cm}^2$ `[ASSUMPTION]`.
  - With BPW34 area $A = 0.075\text{ cm}^2$ and responsivity $S_\lambda \approx 0.60\text{ A/W}$:
    $$I_{ph,\text{white}} \approx E_e \cdot A \cdot S_\lambda \approx (0.4\text{ mW/cm}^2)(0.075\text{ cm}^2)(0.60\text{ A/W}) = \mathbf{18\ \mu\text{A}}$$
  - Selecting **$R_f = 100\text{ k}\Omega$ (1% metal film)** `[PROVISIONAL]`:
    - **Dark condition ($I_{ph} \approx 0$, $I_{ro} < 30\text{ nA}$ max)**: $V_{\text{OUT,dark}} = 0.254\text{ V} + (<3\text{ mV}) \approx \mathbf{0.254\text{ V}}$ (ADC1 linear!)
    - **Typical soil/leaf sample ($R \approx 10\text{–}50\%$, $I_{ph} \approx 2\text{–}9\ \mu\text{A}$)**: $V_{\text{OUT}} \approx \mathbf{0.45\text{ V} \text{ to } 1.15\text{ V}}$
    - **White PTFE reference ($I_{ph} \approx 18\text{–}20\ \mu\text{A}$)**: $V_{\text{OUT,white}} \approx \mathbf{2.05\text{ V} \text{ to } 2.25\text{ V}}$ (safely below ESP32 ADC1's $2.45\text{ V}$ linear ceiling!)
    - **Hard saturation ceiling**: `MCP6002` output clips at $V_{DD} - 0.025\text{ V} \approx \mathbf{3.275\text{ V}}$ — **strictly below ESP32's $3.6\text{ V}$ abs max GPIO limit** under all optical overload conditions!
  - *Bench Tuning Rule*: If white-reference $V_{\text{OUT}} > 2.35\text{ V}$, decrease $R_f$ to $47\text{ k}\Omega$; if $< 1.0\text{ V}$, increase $R_f$ to $220\text{ k}\Omega$ or $470\text{ k}\Omega$.

### 2.4 TIA Stability, Phase Margin & Bandwidth (`C_f` Calculation)
- Total inverting-node capacitance:
  $$C_{\text{in}} = C_D(\text{BPW34 @ } 0.25\text{ V}) + C_{\text{cm}}(\text{MCP6002}) + C_{\text{stray}} \approx 65\text{ pF} + 6\text{ pF} + 5\text{ pF} = \mathbf{76\text{ pF}}$$
- `MCP6002` Gain-Bandwidth Product: $f_{\text{GBP}} = 1.0\text{ MHz}$ `[VERIFIED]`.
- Minimum feedback capacitor for $45^\circ$ phase margin:
  $$C_{f,\min} = \sqrt{\frac{C_{\text{in}}}{2\pi \cdot R_f \cdot f_{\text{GBP}}}} = \sqrt{\frac{76 \times 10^{-12}}{2\pi \cdot 10^5 \cdot 10^6}} = \mathbf{11.0\text{ pF}}$$
- **Selected Feedback Capacitor**: **$C_f = 100\text{ pF}$ (C0G/NP0, 50 V)** (nearly $10\times$ above $C_{f,\min}$):
  - Signal $-3\text{ dB}$ bandwidth: $f_{-3\text{dB}} = \frac{1}{2\pi R_f C_f} = \mathbf{15.9\text{ kHz}}$
  - Step settling to 0.01% ($9.2\tau$): $9.2 \times 10\ \mu\text{s} = \mathbf{92\ \mu\text{s}}$ ($\ll 10\text{ ms}$ LED dwell time)
  - Phase margin: **$> 75^\circ$** (unconditionally stable even with 30 pF extra harness capacitance).

### 2.5 Output Anti-Aliasing & ADC Protection Filter
- Series resistor `R_OUT` = $1.0\text{ k}\Omega$, shunt capacitor `C_OUT` = $100\text{ nF}$ (to `GND`) right at `ESP32 GPIO34`:
  - Cutoff frequency: $f_c = \frac{1}{2\pi (1000)(100\text{ nF})} = \mathbf{1.59\text{ kHz}}$
  - Settling time to 0.01% ($9.2\tau$): $\mathbf{0.92\text{ ms}}$ (firmware waits $\ge 10\text{ ms}$ after LED ON before sampling).
  - Provides low-impedance charge reservoir for ESP32 SAR ADC sample-and-hold cap and limits fault current into `GPIO34`.

---

## 3. Five Switched LED Driver Channels (`AO3400A` Low-Side MOSFETs)

### 3.1 MOSFET Gate Drive & Switching Check (`AO3400A`)
- ESP32 GPIO high output: $V_{OH} \approx 3.3\text{ V}$ (min $2.64\text{ V}$ at heavy load, $\approx 3.29\text{ V}$ into $100\text{ k}\Omega$).
- Gate network: Series $R_G = 100\ \Omega$, pulldown $R_{PD} = 100\text{ k}\Omega$ (keeps LED strictly OFF during ESP32 reset/boot high-Z state).
- Gate voltage when ON: $V_{GS} = 3.30\text{ V} \times \frac{100\text{ k}}{100.1\text{ k}} = \mathbf{3.297\text{ V}}$.
- `AO3400A` datasheet `[VERIFIED]`: $V_{GS(th)} = 0.65\text{–}1.45\text{ V}$; $R_{DS(on)} \le 52\text{ m}\Omega$ at $V_{GS} = 2.5\text{ V}$.
- At max channel current $I_D = 56\text{ mA}$:
  - Voltage drop $V_{DS} = 0.056\text{ A} \times 0.052\ \Omega = \mathbf{2.9\text{ mV}}$ (negligible)
  - Power dissipation $P_{\text{MOSFET}} = (0.056)^2 \times 0.052 = \mathbf{0.16\text{ mW}}$ (negligible).

### 3.2 Per-Channel Current-Limiting Resistor & Worst-Case Power Table
Nominal supply `+5V_PROT` = $4.70\text{ V}$ (worst-case max = $5.05\text{ V}$).

| Ch | Wavelength & MPN | Max DC $I_F$ | $V_F$ (Typ / Min Est.) | Target $I_F$ | Selected $R_{\text{LED}}$ (1%) | Nominal $I_F$ (@ 4.70 V) | Worst-Case $I_F$ (@ 5.05 V, min $V_F$) | Worst-Case $P_R$ | Rated $P_R$ (Margin) |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **740 nm** `MTE1074N1-R` | 50 mA | 1.80 V / 1.60 V | 20 mA | **150 Ω** | 19.3 mA | 23.0 mA (< 50 mA ✓) | 79 mW | 250 mW (3.2×) |
| **2** | **850 nm** `TSHG6400` | 100 mA | 1.35 V / 1.20 V | 50 mA | **68 Ω** | 49.3 mA | 56.6 mA (< 100 mA ✓) | 218 mW | **500 mW** (2.3×) |
| **3** | **890 nm** `TSHF5410` | 100 mA | 1.40 V / 1.25 V | 50 mA | **68 Ω** | 48.5 mA | 55.9 mA (< 100 mA ✓) | 212 mW | **500 mW** (2.4×) |
| **4** | **940 nm** `TSAL6200` | 100 mA | 1.35 V / 1.20 V | 50 mA | **68 Ω** | 49.3 mA | 56.6 mA (< 100 mA ✓) | 218 mW | **500 mW** (2.3×) |
| **5** | **White 45°** `158563450` | 100 mA | 3.00 V / 2.80 V | 20 mA | **82 Ω** | 20.7 mA | 27.4 mA (< 100 mA ✓) | 62 mW | 250 mW (4.0×) |

---

## 4. I²C Bus Voltage & Pull-Up Compatibility Check
- **ESP32-DevKitC-32E** (`GPIO21` SDA, `GPIO22` SCL): 3.3 V logic (`+3V3_DIG`).
- **Adafruit AS7341 Breakout (`PID 4698`)**: Powered from `+3V3_DIG` (`VIN` = 3.3 V). Includes onboard 1.8 V LDO, BSS138 bidirectional level shifters, and **10 kΩ pull-up resistors** to `VIN` (3.3 V) on SDA/SCL `[VERIFIED]`.
- **No Duplicate Pull-Ups**: Mainboard omits external I²C pull-up resistors to avoid parallel loading. At 100 kHz standard-mode I²C over short (<15 cm) wiring ($C_{\text{bus}} < 50\text{ pF}$), $R_p \cdot C_{\text{bus}} = 10\text{ k}\Omega \times 50\text{ pF} = 500\text{ ns}$ (rise time $t_r \approx 0.85 \times 500\text{ ns} \approx 425\text{ ns} < 1000\text{ ns}$ I²C 100 kHz max spec ✓). If wiring exceeds 20 cm, populate optional DNP footprints `R_PU1`/`R_PU2` (10 kΩ) to bring effective pull-up to 5 kΩ.
- **I²C Address**: `0x39` (unique on bus — no conflicts).

---

## 5. SPICE Simulation Status (Honest Engineering Disclosure)
- Neither `ngspice` nor `LTspice` is installed in the current workspace environment, and vendor SPICE macro-models were not downloaded locally.
- All analog stability, bandwidth, phase-margin, output-swing, and thermal checks above were verified **analytically** using manufacturer datasheet parameters. A ready-to-run SPICE netlist (`scripts/tia_ac_sim.cir`) can be added if the user installs `ngspice` or `LTspice`.
