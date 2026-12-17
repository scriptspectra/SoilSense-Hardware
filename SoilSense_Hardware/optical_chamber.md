# SoilSense — Optical Chamber Design, Measurement Geometry & Calibration Plan

## 1. Optical Geometry (45° Illumination / 0° Detection)

To suppress direct specular reflection (gloss glare from waxy leaf cuticles and shiny quartz grains in soil) while maximizing diffuse subsurface reflectance:
- **Detection Axis (0° normal)**: `BPW34` photodiode and Adafruit `AS7341` optical aperture sit side-by-side in a recessed, baffled **detector well** at 0° normal to the sample plane, with a fixed **sample-to-detector distance of 25 mm** `[PROVISIONAL]`.
- **Illumination Ring (45° incidence)**: The 5 LEDs (740, 850, 890, 940 nm + 45° High-CRI White) are arranged symmetrically around a **45° tilted ring** at **25 mm slant distance** aimed at the exact same **12 mm diameter sample aperture**.
- **Optical Isolation Baffle**: A matte-black internal septum extends down to **8 mm above the sample plane** between the LED ring and the central detector well, blocking **100% of direct line-of-sight LED-to-detector optical leakage**.

### Optical Cross-Section (ASCII Schematic)
```text
           +-------------------------------------------+
           |   PCB / Mainboard (BPW34 + AS7341 @ 0°)   |
           |          [AS7341]   [BPW34]               |
           +-----+        ||         ||          +-----+
                 |        || Baffle  ||          |
       45° LED   | \      ||  Well   ||        / |  45° LED
     (740/850nm) |  \     ||         ||       /  | (890/940/WHT)
                 |   \    |+---------+|      /   |
                 |    \   |  0° FOV   |     /    |   25 mm
                 |     \  |  (Diffuse)|    /     |  working
                 |      \ |           |   /      |  distance
                 +-------\|           |/-- ------+
                          \   12 mm   /
            ===============[ Aperture ]===============
            |         Sample Plane (Soil / Leaf)      |
            |  [Removable Soil Cup OR Spring Leaf Clip]|
            +-----------------------------------------+
            (Matte-black 3D-printed PLA + light-seal gasket)
```

## 2. Mechanical Parts List (3D-Printed Matte-Black Enclosure)
1. **Main Optical Chamber Body**: Matte-black PLA/PETG (coated internally with ultra-matte black acrylic or black flocking paper to keep internal wall reflectance <3%). Includes 4× M3 heat-set inserts matching PCB holes `H1–H4` (85×65 mm footprint).
2. **Central Detector Baffle Tube**: Separates `BPW34` and `AS7341` from the 45° LED ring; prevents direct optical crosstalk.
3. **Soil Sample Cup**: Removable 20 mm diameter × 10 mm deep matte-black cup with a flat leveling scraper so the soil surface sits repeatably at the exact 25 mm focal plane.
4. **Leaf Measurement Clip**: Hinged matte-black foam-gasketed backing plate (with dull black background behind the leaf so transmitted NIR light is absorbed rather than reflected back!).
5. **White Reference Cap**: Snap-on matte-black holder containing a **2–3 mm virgin white PTFE (Teflon) sheet** (preferred low-cost diffuse reference, flat >90% reflectance across 400–1000 nm). *Provisional substitute*: uncoated matte white cardstock/paper — note that paper yellows over time, contains optical brighteners (fluorescing under blue/415 nm light), and varies across batches.

## 3. Calibration, Sample Preparation & Normalization Protocol

### Normalized Instrument Response
For every spectral channel $i$ (8 AS7341 visible channels under 45° White LED + 4 BPW34 NIR channels under 740/850/890/940 nm LEDs):
$$R_i = \frac{S_i - D_i}{W_i - D_i}$$
where $S_i$ is the raw sample reading, $D_i$ is the dark reading (all LEDs OFF), and $W_i$ is the white-reference reading.
> **Important Scientific Disclosure**: $R_i$ is a **normalized instrument reflectance proxy**, NOT certified absolute hemispherical reflectance (which requires a NIST-traceable Spectralon standard and integrating sphere).

### Mandatory Sample Preparation & Field Metadata
- **Soil**: Air-dry (or measure & log gravimetric/volumetric moisture), pass through a 2 mm sieve, homogenize, fill soil cup and level flat without over-compacting. Take **3–5 replicate scans** (rotating/remixing between scans) and log sample ID, GPS/field ID, moisture state, and ambient temperature.
- **Leaves**: Select consistent species, leaf age/node position, and fresh turgid condition; measure adaxial (top) surface avoiding the thick central midrib; apply consistent gentle clip pressure. Take **3–5 replicate scans** per leaf.
- **Model Development**: Build **completely separate regression/ML calibration models for soil vs. leaves** against certified laboratory ground-truth assays (e.g., Kjeldahl/Dumas N, Olsen/Bray P, ammonium-acetate K, SPAD/chlorophyll extraction). Do not extrapolate across soil types or plant species without local validation.
