#!/usr/bin/env python3
"""
SoilSense NIR — Chemometrics & Machine-Learning Calibration Pipeline
Uses NumPy, Pandas, SciPy, and Scikit-learn with strict leak-free validation:
  1. Filters out flagged rows (quality_flags != 0x00)
  2. Pivots & averages replicate scans per physical sample_id BEFORE splitting
  3. Separates soil and leaf datasets (never mixed!)
  4. Applies SNV and train-only MSC + PCA Hotelling T^2 out-of-range check
  5. Compares PLSR, Ridge, Random Forest, and Gradient Boosting via GroupKFold CV
  6. Reports R2, RMSE, MAE, Bias, calibration range, and out-of-range rate

Run `--selftest` to verify code execution on clearly labeled SYNTHETIC dummy data.
"""

import argparse
import sys
import numpy as np
import pandas as pd
from sklearn.cross_decomposition import PLSRegression
from sklearn.decomposition import PCA
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

SPECTRAL_COLS = [
    "wl_415", "wl_445", "wl_480", "wl_515", "wl_555", "wl_590", "wl_630", "wl_680",
    "wl_740", "wl_850", "wl_890", "wl_940",
]


def snv_transform(X: np.ndarray) -> np.ndarray:
    mu = X.mean(axis=1, keepdims=True)
    sd = np.maximum(X.std(axis=1, keepdims=True), 1e-8)
    return (X - mu) / sd


def fit_msc(X_train: np.ndarray) -> np.ndarray:
    return X_train.mean(axis=0)


def apply_msc(X: np.ndarray, ref_spec: np.ndarray) -> np.ndarray:
    out = np.empty_like(X)
    for i in range(X.shape[0]):
        slope, intercept = np.polyfit(ref_spec, X[i], 1)
        out[i] = (X[i] - intercept) / max(slope, 1e-8)
    return out


def add_indices(df: pd.DataFrame) -> np.ndarray:
    r850 = df["wl_850"].to_numpy()
    r740 = df["wl_740"].to_numpy()
    r680 = df["wl_680"].to_numpy()
    r940 = df["wl_940"].to_numpy()
    r890 = df["wl_890"].to_numpy()
    ndre = (r850 - r740) / np.maximum(r850 + r740, 1e-6)
    ndvi = (r850 - r680) / np.maximum(r850 + r680, 1e-6)
    water_idx = r940 / np.maximum(r850, 1e-6)
    fe_idx = r890 / np.maximum(r850, 1e-6)
    return np.column_stack([ndre, ndvi, water_idx, fe_idx])


def hotelling_t2_threshold(X_train_scaled: np.ndarray, n_comp: int = 3):
    pca = PCA(n_components=min(n_comp, X_train_scaled.shape[1], X_train_scaled.shape[0] - 1))
    scores = pca.fit_transform(X_train_scaled)
    var = np.maximum(pca.explained_variance_, 1e-8)
    t2_train = np.sum((scores ** 2) / var, axis=1)
    thresh = np.percentile(t2_train, 95) * 1.5
    return pca, var, thresh


def evaluate_models(df: pd.DataFrame, target_col: str, sample_type: str, group_col: str = "sample_id"):
    sub = df[df["sample_type"] == sample_type].copy()
    if "quality_flags" in sub.columns:
        sub = sub[sub["quality_flags"] == 0]
    if sub.empty:
        raise ValueError(f"No valid rows for sample_type={sample_type}")

    # Average replicates per physical sample_id first; preserve group_col for GroupKFold
    agg_cols = SPECTRAL_COLS + [target_col]
    grouped = sub.groupby(group_col, as_index=False)[agg_cols].mean()

    X_raw = grouped[SPECTRAL_COLS].to_numpy(dtype=float)
    X_idx = add_indices(grouped)
    y = grouped[target_col].to_numpy(dtype=float)
    groups = grouped[group_col].to_numpy()

    n_splits = min(5, len(np.unique(groups)))
    gkf = GroupKFold(n_splits=n_splits)

    models = {
        "PLSR_3": lambda: PLSRegression(n_components=3),
        "Ridge_1.0": lambda: Ridge(alpha=1.0),
        "RF_depth4": lambda: RandomForestRegressor(n_estimators=100, max_depth=4, random_state=42),
        "GBR_shallow": lambda: GradientBoostingRegressor(n_estimators=80, max_depth=2, learning_rate=0.05, random_state=42),
    }

    print(f"\n=== Calibration Evaluation: {sample_type.upper()} -> '{target_col}' (N={len(y)}, {n_splits}-fold GroupKFold) ===")
    print(f"Calibration range: [{y.min():.3f}, {y.max():.3f}]")

    for name, ctor in models.items():
        preds = np.zeros_like(y)
        oor_flags = np.zeros(len(y), dtype=bool)
        for tr, te in gkf.split(X_raw, y, groups):
            # Fit MSC & scaler strictly inside training fold (zero data leakage!)
            ref_spec = fit_msc(X_raw[tr])
            X_tr_msc = snv_transform(apply_msc(X_raw[tr], ref_spec))
            X_te_msc = snv_transform(apply_msc(X_raw[te], ref_spec))

            X_tr = np.hstack([X_tr_msc, X_idx[tr]])
            X_te = np.hstack([X_te_msc, X_idx[te]])

            scaler = StandardScaler().fit(X_tr)
            X_tr_s, X_te_s = scaler.transform(X_tr), scaler.transform(X_te)

            pca, var, t2_lim = hotelling_t2_threshold(X_tr_s)
            t2_te = np.sum((pca.transform(X_te_s) ** 2) / var, axis=1)
            oor_flags[te] = t2_te > t2_lim

            mdl = ctor()
            mdl.fit(X_tr_s, y[tr])
            preds[te] = np.ravel(mdl.predict(X_te_s))

        r2 = r2_score(y, preds)
        rmse = float(np.sqrt(mean_squared_error(y, preds)))
        mae = float(mean_absolute_error(y, preds))
        bias = float(np.mean(preds - y))
        oor_pct = 100.0 * oor_flags.mean()
        print(f"  {name:12s} | R2={r2:6.3f} | RMSE={rmse:6.3f} | MAE={mae:6.3f} | Bias={bias:+6.3f} | OOR={oor_pct:4.1f}%")


def run_selftest():
    print("RUNNING SYNTHETIC PIPELINE SELF-TEST (DUMMY DATA ONLY — NOT REAL SENSOR ACCURACY!)")
    rng = np.random.default_rng(42)
    rows = []
    for stype, tcol in [("soil", "ref_oc_pct"), ("leaf", "ref_chlorophyll_spad")]:
        for i in range(30):
            base = rng.uniform(0.15, 0.65, size=len(SPECTRAL_COLS))
            prop_val = 2.0 * base[8] - 1.5 * base[11] + (30.0 if stype == "leaf" else 2.5)
            for rep in range(3):
                noisy = np.clip(base + rng.normal(0, 0.008, size=len(SPECTRAL_COLS)), 0.01, 0.99)
                rec = {"sample_id": f"{stype}_{i:02d}", "sample_type": stype, "quality_flags": 0, tcol: prop_val}
                for c, v in zip(SPECTRAL_COLS, noisy):
                    rec[c] = v
                rows.append(rec)
    df = pd.DataFrame(rows)
    evaluate_models(df, "ref_oc_pct", "soil")
    evaluate_models(df, "ref_chlorophyll_spad", "leaf")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", help="Wide-format CSV containing SPECTRAL_COLS + sample_id + sample_type + target")
    ap.add_argument("--target", help="Laboratory ground-truth target column name")
    ap.add_argument("--type", choices=["soil", "leaf"], default="soil")
    ap.add_argument("--selftest", action="store_true", help="Verify pipeline execution on synthetic dummy data")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        sys.exit(0)
    if not args.csv or not args.target:
        ap.error("Provide --csv and --target, or run --selftest")
    evaluate_models(pd.read_csv(args.csv), args.target, args.type)
