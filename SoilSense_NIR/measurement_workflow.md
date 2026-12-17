# SoilSense NIR — Measurement Procedure, Signal Processing & Quality Control

## 1. Controlled Sequential Measurement Sequence

To eliminate wavelength crosstalk, ambient drift, and Wi-Fi ADC interference, every scan follows this exact state machine with **Wi-Fi / Bluetooth turned OFF during acquisition**:

1. **Pre-Scan Health Check**: Verify I²C ACK from `AS7341` (`0x39`) and `ADS1115` (`0x48`), read optical-head temperature $T_{\text{head}}$ (`AIN3`), and verify all 5 LEDs are OFF (`LED_ISENSE < 0.5 mA`).
2. **Dark Reading ($D_i$)**:
   - Wait `20 ms` with all LEDs OFF.
   - Read `BPW34` differential TIA voltage (`ADS1115 AIN0-AIN1`, average $N = 8$ samples at 128 SPS).
   - Read `AS7341` all channels (8 VIS + Clear + NIR) with configured `ATIME`, `ASTEP`, `AGAIN`.
   - *Ambient Leak Gate*: Flag `WARN_AMBIENT_LEAK` if $|D_{\text{BPW34}}| > 5.0\text{ mV}$ (after offset zeroing) or `AS7341 Clear > 500 counts`.
3. **Sequential NIR Scan (740, 850, 890, 940 nm — ONE LED ON AT A TIME)**:
   - Turn on LED $i$.
   - Wait stabilization delay `25 ms` (exceeds RC settling `0.92 ms` and initial LED turn-on transient).
   - Auto-range `ADS1115` PGA (`±4.096 V` → `±2.048 V` → `±1.024 V` → `±0.512 V` → `±0.256 V`) so the reading uses 25–85% of full scale without clipping.
   - Acquire $N = 8$ `BPW34` readings (`AIN0-AIN1`), $N = 4$ LED current readings (`AIN2` across 10 Ω `R_SENSE`), and 1 `AS7341` NIR+Clear reading (second independent detector!).
   - Compute trimmed mean (drop min & max of the 8 readings to reject EMI spikes) and standard deviation $\sigma$.
   - Turn LED $i$ OFF immediately; wait `15 ms` thermal cool-down gap before next wavelength.
4. **Visible Multispectral Scan (45° High-CRI White LED + AS7341)**:
   - Turn on White LED (CH5). Wait `25 ms`.
   - Read `AS7341` all 8 visible channels (F1–F8: 415–680 nm) + Clear + NIR, plus `LED_ISENSE` (`AIN2`).
   - Turn White LED OFF.
5. **Replicate & Reference Cycle**:
   - Acquire White Reference ($W_i$, using 2–3 mm virgin white PTFE cap) at session start and every 15 minutes (or if $\Delta T_{\text{head}} > 3^\circ\text{C}$).
   - Acquire 3–5 replicate scans per soil cup (rotate/remix) or leaf (3–5 spots avoiding midrib).

---

## 2. Normalization & LED-Current Drift Compensation

Because LED radiant output scales nearly linearly with forward current $I_{\text{LED}}$ over small variations ($\pm 10\%$), each dark-subtracted signal is first normalized to its channel's nominal reference current $I_{\text{nom},i}$ using the measured `R_SENSE` current:

$$S^{\text{corr}}_i = (S_i - D_i) \cdot \frac{I_{\text{nom},i}}{I_{\text{meas},S,i}}, \qquad W^{\text{corr}}_i = (W_i - D_{W,i}) \cdot \frac{I_{\text{nom},i}}{I_{\text{meas},W,i}}$$

Then the **instrument-normalized reflectance response** is:

$$R_i = \frac{S^{\text{corr}}_i}{W^{\text{corr}}_i}$$

> **Scientific Note**: $R_i$ is an **instrument-normalized response**, NOT certified absolute hemispherical reflectance. Absolute reflectance requires a calibrated Lambertian standard (e.g., NIST-traceable Spectralon) and an integrating sphere. Early experiments may use uncoated matte white paper as a provisional reference, noting that paper yellows over time, contains UV/blue optical brighteners (affecting 415–480 nm), and varies by batch.

For **liquid colorimetric cuvette mode** (e.g., 890 nm molybdenum-blue phosphorus check using a blank cuvette as $W_i$):
$$A_{890} = -\log_{10}\!\left(\frac{S^{\text{corr}}_{890}}{W^{\text{corr}}_{890}}\right)$$

---

## 3. Automated Quality Flags (Bitmask Stored in Every CSV Row)

| Bit | Flag Name | Trigger Condition | Action |
| :-: | :--- | :--- | :--- |
| 0 | `OK` (`0x00`) | All checks passed | Valid for calibration / prediction |
| 1 | `SATURATED` (`0x01`) | `V_TIA > 3.05 V` or `AS7341 >= 65000` | Switch `JP_GAIN` to 100 kΩ or lower `AS7341 AGAIN` |
| 2 | `LOW_SIGNAL` (`0x02`) | `S_i - D_i < 2.0 mV` (BPW34) or `< 100 cts` | Switch `JP_GAIN` to 470 kΩ or increase `AGAIN` |
| 3 | `AMBIENT_LEAK` (`0x04`) | Dark reading elevated above baseline threshold | Reseat light seal gasket / sample cup |
| 4 | `LED_CURRENT_ERR` (`0x08`) | `I_meas` deviates >20% from `I_nom` or `< 2 mA` | Check USB power bank voltage / LED wiring |
| 5 | `HIGH_NOISE` (`0x10`) | Replicate CV ($\sigma / \mu$) > 3% | Re-scan; check cable shielding / Wi-Fi OFF |
| 6 | `REF_STALE` (`0x20`) | White reference older than 15 min or $|\Delta T| > 3^\circ\text{C}$ | Re-measure white PTFE reference cap |

**Rule**: Never discard raw measurements (`dark_mv`, `white_mv`, `sample_mv`, `led_ma`). Always store both raw and normalized values.

---

## 4. Example CSV Data Record Format (Illustrative Schema Only — NOT Physical Test Data)

```csv
sample_id,sample_type,timestamp_iso,detector,wavelength_nm,dark_raw,white_raw,sample_raw,norm_response,sensor_gain,integ_ms,led_ma,temp_c,quality_flags
SOIL_001_R1,soil,2026-12-17T09:15:02Z,BPW34_ADS1115,740,0.42,412.50,86.10,0.2080,PGA_1.024V_100k,25,20.4,28.3,0x00
SOIL_001_R1,soil,2026-12-17T09:15:02Z,BPW34_ADS1115,850,0.41,985.20,241.30,0.2446,PGA_2.048V_100k,25,50.2,28.4,0x00
SOIL_001_R1,soil,2026-12-17T09:15:02Z,BPW34_ADS1115,890,0.42,910.10,218.70,0.2400,PGA_2.048V_100k,25,49.8,28.4,0x00
SOIL_001_R1,soil,2026-12-17T09:15:02Z,BPW34_ADS1115,940,0.41,945.80,220.40,0.2327,PGA_2.048V_100k,25,50.5,28.5,0x00
SOIL_001_R1,soil,2026-12-17T09:15:03Z,AS7341_F8,680,12,18420,2950,0.1596,AGAIN_16x,100,20.1,28.5,0x00
```
*(Values above are synthetic schema placeholders illustrating column units and formatting — not measured prototype data.)*
