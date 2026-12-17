# SoilSense NIR — Optical Chamber Design & Sample Holders (Stage 9)

## 1. Geometry & Stray-Light Rejection (45° Illumination / 0° Detection)
- **Working Distance**: $25.0\text{ mm}$ normal from sample plane to `BPW34` / `AS7341` aperture plane.
- **Illumination Ring (45°)**: All 5 LEDs (740, 850, 890, 940 nm + 45° High-CRI White) sit in angled 45° bores on a $r = 25\text{ mm}$ pitch circle, aimed at the exact **$12\text{ mm}$ diameter sample aperture** ($25\text{ mm}$ slant distance).
- **Central Detector Baffle**: Matte-black cylindrical septum ($14\text{ mm}$ ID) extends down to $8\text{ mm}$ above the sample plane, physically blocking direct line-of-sight LED-to-detector leakage.
- **Internal Finish**: Print in matte-black PLA/PETG (0.2 mm layer height) and line/paint internal walls with ultra-matte black acrylic or black flocking paper (<3% diffuse reflectance).
- **Optional Dust Window**: A thin ($1.0\text{ mm}$) borosilicate glass coverslip can seal the detector well against soil dust; **mandatory rule**: if installed, it must remain installed during *every* dark, white-reference, and sample scan.

```text
          +--------------------------------------------------+
          |   OPTICAL HEAD BOARD (BPW34 <6mm U2 + AS7341)    |
          |         [AS7341]  [BPW34]    [TH1 NTC]           |
          +-----+        ||        ||                  +-----+
                |        || Baffle ||                  |
      45° LED   | \      ||  Well  ||                / |  45° LED
    (740/850nm) |  \     ||        ||               /  | (890/940/WHT)
                |   \    |+--------+|              /   |
                |    \   |  0° FOV  |             /    |  25 mm
                |     \  | (12mm Ø) |            /     | working
                +------\ |          | /----------+     | distance
                        \|          |/
           ==============[ Aperture ]==============
           |  [A] Soil Cup (20mm Ø x 10mm deep)   |
           |  [B] Hinged Leaf Clip (Black Backing)|
           |  [C] 10mm Cuvette Adapter (890nm P)  |
           |  [D] White PTFE Reference Cap (2-3mm)|
           +--------------------------------------+
```

## 2. Interchangeable Sample Holders (Included in `cad/soilsense_chamber.scad`)
1. **Soil Cup (`soil_cup`)**: 20 mm ID × 10 mm deep matte-black cup with bayonet/lip stop so the leveled soil surface sits repeatably at $z = 0$ (exact 25 mm working distance). Use a straight edge to strike off excess soil without compressing.
2. **Hinged Leaf Clip (`leaf_clip`)**: Spring/elastic-tensioned matte-black clamp with an **optically dead black foam/felt backing** directly behind the leaf. This absorbs transmitted NIR light (leaves transmit ~30–50% of 750–900 nm light!) so backing reflectance does not vary. Standardize on the **adaxial (upper) leaf surface**, avoiding the central midrib.
3. **10 mm Cuvette Slot (`cuvette_holder`)**: Side-entry matte-black block holding a standard 10×10 mm plastic/glass spectrophotometer cuvette directly between the **890 nm LED** and **BPW34** for optional liquid molybdenum-blue phosphorus colorimetric assays.
4. **White Reference Cap (`ptfe_ref_cap`)**: Holds a 2–3 mm thick **virgin white PTFE sheet** (flat >90% diffuse reflectance 400–1000 nm) at the exact sample plane.
