# SoilSense NIR — Scientific Scope, Calibration & Validation Plan

## 1. Scientific Honesty: Four Distinct Concepts

| Concept | Definition | Applies to SoilSense NIR? |
| :--- | :--- | :--- |
| **Direct Measurement** | Physical quantity directly determined by the sensor physics (e.g., photocurrent, normalized reflectance $R_i$ at 740/850/890/940 nm) | **YES** — this is what SoilSense directly measures |
| **Indirect Spectral Estimation** | Empirical index derived from physical absorption features (e.g., red-edge slope 680→740→850 nm for leaf chlorophyll; 940 nm depression for moisture; 890 nm absorbance for molybdenum-blue P reagent) | **YES** — after reference calibration |
| **Machine-Learning Prediction** | Multivariate regression (PLSR, RF, GBR) mapping spectral vector $\mathbf{R}$ + temperature/moisture to a target property trained on local lab ground truth | **YES** — valid only inside the calibration domain |
| **Laboratory Reference Measurement** | Wet-chemistry or elemental standard assay (Kjeldahl/Dumas N, Olsen/Bray P, NH₄OAc K, Walkley-Black OC, oven-dry gravimetric moisture) | **REQUIRED** as ground truth — SoilSense does not replace lab assays for elemental P/K |

### Critical Limitations of the 415–940 nm Silicon Region
1. **No Direct Elemental P or K Detection**: Phosphorus and potassium ions do not have diagnostic electronic or overtone absorption bands in 415–940 nm reflectance. Any soil P/K correlation from reflectance alone is purely indirect (via organic matter, clay, or iron oxides) and frequently fails across different fields. *(Note: The 890 nm channel **can** measure soluble P directly only if paired with a separate wet-chemistry molybdenum-blue colorimetric reagent in a cuvette!)*
2. **Silicon 1100 nm Bandgap Cutoff**: Neither `AS7341` nor `BPW34` can detect the strong SWIR overtones at **1400 nm** (water), **1900 nm** (water), or **2200 nm** (clay minerals / Al-OH / organic C-H/N-H). Future expansion into SWIR requires an InGaAs photodiode + 1450/1550 nm (or extended-InGaAs) emitters.
3. **Mandatory Separate Models**: **Never mix soil and leaf spectra in a single model.** Soil reflectance is governed by mineral scattering, organic darkening, iron oxides, and moisture; leaf reflectance is governed by chlorophyll absorption (400–700 nm), mesophyll cellular scattering (750–900 nm), and leaf water content.

---

## 2. Soil Calibration & Validation Protocol

- **Target Properties (Scientifically Defensible in 415–940 nm)**:
  1. Soil moisture status (gravimetric %, oven-dried at 105 °C for 24 h).
  2. Soil organic carbon / organic matter proxy (Walkley-Black or loss-on-ignition).
  3. Soil color / iron-oxide / texture grouping.
  4. Exploratory total N correlation (strictly validated on held-out soils).
- **Sample Preparation**: Collect $\ge 40\text{–}60$ diverse local soil samples spanning target soil series. Air-dry, crush gently, sieve through **2 mm mesh**, homogenize, record gravimetric moisture, pack level into the SoilSense soil cup, and acquire **5 replicate scans per sample**.
- **Reference Laboratories (Sri Lanka Options to Contact)**:
  - Department of Agriculture (DOA) — Horticultural Crops Research & Development Institute (HORDI, Gannoruwa, Peradeniya) Soil Testing Laboratory.
  - University of Peradeniya — Department of Soil Science (Faculty of Agriculture).
  - Tea Research Institute (TRI) / Rubber Research Institute (RRI) / Coconut Research Institute (CRI) regional soil & foliar labs.

---

## 3. Leaf Calibration & Validation Protocol

- **Target Properties**:
  1. Chlorophyll index / SPAD proxy (using AS7341 555/630/680 nm + 740 nm red-edge + 850 nm NIR plateau: e.g., $\text{NDVI}_{\text{inst}} = (R_{850} - R_{680})/(R_{850} + R_{680})$ and $\text{NDRE}_{\text{inst}} = (R_{850} - R_{740})/(R_{850} + R_{740})$).
  2. Indirect leaf Nitrogen status (calibrated per crop species against Kjeldahl foliar N).
  3. Relative leaf water status (940 nm vs 850 nm ratio, validated against fresh-vs-dry leaf weight).
- **Mandatory Metadata**: Crop species & cultivar, leaf maturity/node position (e.g., youngest fully expanded leaf), adaxial (upper) vs abaxial (lower) surface (**standardize on upper/adaxial surface first**, avoiding central midrib), time of day, and fresh turgid state. Acquire **5 replicate spots per leaf**.

---

## 4. Python Chemometrics & Machine-Learning Pipeline (`ml/soilsense_calibration.py`)

A complete, executable Python pipeline (using installed `numpy`, `pandas`, `scipy`, `scikit-learn`) is included in [soilsense_calibration.py](file:///c:/Users/MSI/Downloads/soilsense%20hardware/SoilSense_NIR/ml/soilsense_calibration.py):
1. **Quality Filtering**: Drop rows with non-zero `quality_flags`; average replicates **per physical sample ID** before splitting.
2. **Preventing Data Leakage**: Use **`GroupKFold` / `GroupShuffleSplit` grouped by `sample_id` (and field/site ID)** so replicate scans of the same soil/leaf NEVER appear in both train and test sets! Fit all scalers/SNV/MSC/PCA inside a scikit-learn `Pipeline` on training folds only.
3. **Spectral Preprocessing**:
   - Raw normalized reflectance $R_i$ and pseudo-absorbance $A_i = -\log_{10}(R_i)$
   - Standard Normal Variate (**SNV**) and Multiplicative Scatter Correction (**MSC**, fit on train mean spectrum only!)
   - Physically motivated vegetation/soil ratios (`NDRE`, `NDVI`, `R940/R850`, `R890/R850`)
4. **Models Compared (Simple to Complex — do not assume complex is better)**:
   - Partial Least Squares Regression (**PLSR**, 1–5 components — baseline gold standard in spectroscopy)
   - Ridge Regression (on PCA / spectral indices)
   - Random Forest Regressor (**RF**, shallow depth to avoid overfitting small $N$)
   - Gradient Boosting Regressor (**GBR**)
5. **Mandatory Reported Metrics**: $R^2$, RMSE, MAE, Bias ($\text{mean}(\hat{y}-y)$), residual uncertainty, training calibration range $[y_{\min}, y_{\max}]$, and **Mahalanobis / PCA Hotelling $T^2$ out-of-range detection** to warn users when a new field sample lies outside the training distribution. **Zero fabricated accuracy figures are reported.**
