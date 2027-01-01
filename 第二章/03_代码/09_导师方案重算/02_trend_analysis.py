# -*- coding: utf-8 -*-
"""Seasonal Sen, direction stability and conditional inference sensitivity.

Main estimate: seasonal Sen slope on the single observed-data scheme
(same calendar month across years).
Inference: exact permutation of the eight annual 12-month vectors, followed by
within-indicator BH-FDR, as a *conditional* supplement (only 8 years).
Sensitivity: inference-family and variance choices only (unadjusted permutation,
BH q75, whole-family BH q300, BY and cross-month covariance correction).
"""
from pathlib import Path
import itertools

import numpy as np
import pandas as pd
from scipy.special import erfc

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]
SCHEMES = ["A"]


def p_from_z(z):
    if not np.isfinite(z):
        return np.nan
    return float(erfc(abs(z) / np.sqrt(2.0)))


def trend_s_stat(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    i, j = np.triu_indices(n, 1)
    s = float(np.sign(x[j] - x[i]).sum())
    _, counts = np.unique(x, return_counts=True)
    v = (n * (n - 1) * (2 * n + 5) - np.sum(counts * (counts - 1) * (2 * counts + 5))) / 18.0
    return s, float(v), n


def normal_p_from_s(s, v):
    if not np.isfinite(s) or not np.isfinite(v) or v <= 0:
        return np.nan, np.nan
    z = (s - np.sign(s)) / np.sqrt(v)
    return float(z), p_from_z(z)


def seasonal_sen_from_matrix(mat):
    i, j = np.triu_indices(mat.shape[0], 1)
    slopes = (mat[j] - mat[i]) / (j - i)[:, None]
    return float(np.nanmedian(slopes))


def seasonal_sen_year(x):
    mat = np.asarray(x, dtype=float).reshape(8, 12)
    return seasonal_sen_from_matrix(mat)


def bh(p, family_size=None):
    p = np.asarray(p, dtype=float)
    q = np.full(len(p), np.nan)
    ok = np.isfinite(p)
    if not ok.any():
        return q
    vals = p[ok]
    m = len(vals) if family_size is None else int(family_size)
    if m < len(vals):
        raise ValueError("family_size cannot be smaller than the number of finite p-values")
    order = np.argsort(vals)
    ranked = np.empty(len(vals), dtype=float)
    ranked[order] = np.minimum.accumulate((vals[order] * m / np.arange(1, len(vals) + 1))[::-1])[::-1]
    ranked = np.clip(ranked, 0, 1)
    q[np.where(ok)[0]] = ranked
    return q


def make_permutation_signs():
    perms = np.asarray(list(itertools.permutations(range(8))), dtype=np.int16)
    i, j = np.triu_indices(8, 1)
    return np.sign(perms[:, j] - perms[:, i]).astype(np.float32)


def main():
    q = pd.read_csv(OUT / "quality_flags_lake_A_B_C.csv", encoding="utf-8-sig")
    meta = pd.read_csv(OUT / "sample_lakes_A.csv", encoding="utf-8-sig")
    waterbodies = sorted(q["waterbody_id"].unique())
    wb_names = meta.set_index("waterbody_id")["waterbody_name"].to_dict()

    # A-scheme main trend/stability/exact-permutation analysis
    main_rows = []
    for (site, ind), z in q.groupby(["waterbody_id", "indicator"], sort=False):
        z = z.sort_values("t")
        x = z["A"].to_numpy(dtype=float)
        mat = x.reshape(8, 12)
        sen = seasonal_sen_from_matrix(mat)
        i, j = np.triu_indices(8, 1)
        diffs = mat[j] - mat[i]
        S_pair = np.nansum(np.sign(diffs), axis=1)
        S_sum = float(S_pair.sum())
        omit = []
        for year in range(8):
            mm = mat.copy()
            mm[year] = np.nan
            omit.append(seasonal_sen_from_matrix(mm))
        omit = np.asarray(omit, dtype=float)
        main_rows.append(
            {
                "waterbody_id": site,
                "waterbody_name": wb_names[site],
                "indicator": ind,
                "seasonal_sen_year": sen,
                "S_pair": S_pair,
                "S_sum": S_sum,
                "n_year_pairs": int(len(i)),
                "n_valid_observations": int(np.isfinite(x).sum()),
                "omit_min": float(np.nanmin(omit)),
                "omit_max": float(np.nanmax(omit)),
                "all_positive_after_omitting_any_year": bool(np.nanmin(omit) > 0),
                "all_negative_after_omitting_any_year": bool(np.nanmax(omit) < 0),
                "crosses_zero_after_omitting_year": bool(np.nanmin(omit) < 0 < np.nanmax(omit)),
            }
        )
    main = pd.DataFrame(main_rows)

    perm_sign = make_permutation_signs()
    S_mat = np.vstack(main["S_pair"].to_list()).astype(np.float32)  # 300 x 28
    observed = S_mat.sum(axis=1)
    null = perm_sign @ S_mat.T  # 40320 x 300
    exact_p = (np.abs(null) >= np.abs(observed)[None, :]).mean(axis=0)
    main["exact_p"] = exact_p
    main["q75"] = main.groupby("indicator")["exact_p"].transform(
        lambda x: bh(x.to_numpy(), 75)
    )
    main["q300"] = bh(main["exact_p"].to_numpy(), 300)
    main["BY75"] = np.minimum(1.0, main["q75"] * sum(1.0 / np.arange(1, 76)))
    main = main.merge(
        meta[
            [
                "waterbody_id",
                "n_sites",
                "Longitude",
                "Latitude",
                "Province",
                "Basin",
            ]
        ],
        on="waterbody_id",
        how="left",
    )
    main.to_csv(OUT / "trend_seasonal_sen_A.csv", index=False, encoding="utf-8-sig")

    # Exact-year summary
    exact_summary = []
    for ind, z in main.groupby("indicator", sort=False):
        for cutoff in ["exact_p", "q75", "q300", "BY75"]:
            sig = z[cutoff] < 0.05
            exact_summary.append(
                {
                    "indicator": ind,
                    "adjustment": cutoff,
                    "n_significant": int(sig.sum()),
                    "n_positive": int((sig & (z["seasonal_sen_year"] > 0)).sum()),
                    "n_negative": int((sig & (z["seasonal_sen_year"] < 0)).sum()),
                    "n_positive_slope": int((z["seasonal_sen_year"] > 0).sum()),
                    "n_zero_slope": int((z["seasonal_sen_year"] == 0).sum()),
                    "n_negative_slope": int((z["seasonal_sen_year"] < 0).sum()),
                    "median_slope": float(z["seasonal_sen_year"].median()),
                    "iqr_low": float(z["seasonal_sen_year"].quantile(0.25)),
                    "iqr_high": float(z["seasonal_sen_year"].quantile(0.75)),
                    "all_positive_stable": int(z["all_positive_after_omitting_any_year"].sum()),
                    "all_negative_stable": int(z["all_negative_after_omitting_any_year"].sum()),
                    "crosses_zero": int(z["crosses_zero_after_omitting_year"].sum()),
                }
            )
    pd.DataFrame(exact_summary).to_csv(
        OUT / "trend_exact_summary.csv", index=False, encoding="utf-8-sig"
    )

    # Cross-month covariance correction (Hirsch-Slack 1984) as an additional
    # inference sensitivity, following the audit implementation.
    hs_rows = []
    for scheme in SCHEMES:
        for (site, ind), z in q.groupby(["waterbody_id", "indicator"], sort=False):
            mat = z.sort_values("t")[scheme].to_numpy(dtype=float).reshape(8, 12)
            rank_df = pd.DataFrame(mat)
            ranks = (rank_df.rank() - (rank_df.notna().sum() + 1) / 2).fillna(0).to_numpy()
            i, j = np.triu_indices(8, 1)
            diff = np.nan_to_num(np.sign(mat[j] - mat[i]), nan=0)
            K = diff.T @ diff
            C = ranks.T @ ranks
            cov = (K + 4 * C) / 3.0
            for m in range(12):
                cov[m, m] = trend_s_stat(mat[:, m])[1]
            st = float(diff.sum())
            vv = float(cov.sum())
            zval, pval = normal_p_from_s(st, vv)
            hs_rows.append(
                {
                    "scheme": scheme,
                    "waterbody_id": site,
                    "waterbody_name": wb_names[site],
                    "indicator": ind,
                    "method": "HS1984",
                    "S": st,
                    "variance": vv,
                    "Z": zval,
                    "P": pval,
                    "slope_year": seasonal_sen_from_matrix(mat),
                }
            )
    hs = pd.DataFrame(hs_rows)
    hs["q75"] = hs.groupby(["scheme", "indicator"])["P"].transform(
        lambda x: bh(x.to_numpy(), 75)
    )
    hs["q300"] = hs.groupby("scheme")["P"].transform(
        lambda x: bh(x.to_numpy(), 300)
    )
    hs.to_csv(OUT / "seasonal_HS1984.csv", index=False, encoding="utf-8-sig")
    hs_summary = []
    for (scheme, ind), z in hs.groupby(["scheme", "indicator"], sort=False):
        for cutoff in ["P", "q75", "q300"]:
            sig = z[cutoff] < 0.05
            hs_summary.append(
                {
                    "scheme": scheme,
                    "indicator": ind,
                    "adjustment": cutoff,
                    "n_significant": int(sig.sum()),
                    "n_positive": int((sig & (z["Z"] > 0)).sum()),
                    "n_negative": int((sig & (z["Z"] < 0)).sum()),
                }
            )
    pd.DataFrame(hs_summary).to_csv(
        OUT / "seasonal_HS1984_summary.csv", index=False, encoding="utf-8-sig"
    )


    print("main rows", len(main))
    print("\nExact-year summary:")
    print(pd.DataFrame(exact_summary).query("adjustment in ['exact_p','q75','q300','BY75']").to_string(index=False))


if __name__ == "__main__":
    main()
