# -*- coding: utf-8 -*-
"""Seasonal Sen, direction stability, conditional inference, and sensitivity.

Main estimate: A-scheme seasonal Sen slope (same calendar month across years).
Inference: exact permutation of the eight annual 12-month vectors, followed by
within-indicator BH-FDR, as a *conditional* supplement (only 8 years).
Sensitivity: M1 raw MK, M2 simple pre-whitened MK (old baseline), M3 TFPW-MK,
M4 Seasonal MK, M5 Hamed-Rao variance correction; B/C quality schemes; BY and
whole-family BH adjustments.
"""
from pathlib import Path
import itertools
import math

import numpy as np
import pandas as pd
from scipy.special import erfc

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]
SCHEMES = ["A", "B", "C"]


def p_from_z(z):
    if not np.isfinite(z):
        return np.nan
    return float(erfc(abs(z) / np.sqrt(2.0)))


def mk_sv(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    i, j = np.triu_indices(n, 1)
    s = float(np.sign(x[j] - x[i]).sum())
    _, counts = np.unique(x, return_counts=True)
    v = (n * (n - 1) * (2 * n + 5) - np.sum(counts * (counts - 1) * (2 * counts + 5))) / 18.0
    return s, float(v), n


def mk_p(s, v):
    if not np.isfinite(s) or not np.isfinite(v) or v <= 0:
        return np.nan, np.nan
    z = (s - np.sign(s)) / np.sqrt(v)
    return float(z), p_from_z(z)


def ordinary_sen_month(x):
    x = np.asarray(x, dtype=float)
    t = np.arange(len(x), dtype=float)
    ok = np.isfinite(x)
    if ok.sum() < 2:
        return np.nan
    xx, tt = x[ok], t[ok]
    i, j = np.triu_indices(len(xx), 1)
    return float(np.median((xx[j] - xx[i]) / (tt[j] - tt[i])))


def seasonal_sen_from_matrix(mat):
    i, j = np.triu_indices(mat.shape[0], 1)
    slopes = (mat[j] - mat[i]) / (j - i)[:, None]
    return float(np.nanmedian(slopes))


def seasonal_sen_year(x):
    mat = np.asarray(x, dtype=float).reshape(8, 12)
    return seasonal_sen_from_matrix(mat)


def seasonal_mk(x):
    x = np.asarray(x, dtype=float).reshape(8, 12)
    s = 0.0
    v = 0.0
    for m in range(12):
        ss, vv, _ = mk_sv(x[:, m])
        s += ss
        v += vv
    return s, v


def corr_lag(x, lag=1):
    x = np.asarray(x, dtype=float)
    a, b = x[:-lag], x[lag:]
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() <= 3 or np.std(a[ok]) * np.std(b[ok]) == 0:
        return 0.0
    return float(np.corrcoef(a[ok], b[ok])[0, 1])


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


def hamed_rao_factor(x, detrended, slope):
    """Variance-inflation factor following the audit implementation."""
    nvalid = int(np.isfinite(x).sum())
    ranks = pd.Series(detrended).rank().to_numpy()
    ranks = ranks - np.nanmean(ranks)
    den = np.nansum(ranks**2)
    ac = []
    for k in range(1, 96):
        a, b = ranks[:-k], ranks[k:]
        ok = np.isfinite(a) & np.isfinite(b)
        rho = np.nansum(a * b) / den if den > 0 else 0.0
        if abs(rho) > 1.96 / np.sqrt(nvalid):
            ac.append((nvalid - k) * (nvalid - k - 1) * (nvalid - k - 2) * rho if k < nvalid else 0.0)
    if nvalid < 3:
        return np.nan
    return 1.0 + 2.0 * sum(ac) / (nvalid * (nvalid - 1) * (nvalid - 2))


def main():
    q = pd.read_csv(OUT / "quality_flags_lake_A_B_C.csv", encoding="utf-8-sig")
    meta = pd.read_csv(OUT / "sample_lakes_A.csv", encoding="utf-8-sig")
    waterbodies = sorted(q["waterbody_id"].unique())
    wb_names = meta.set_index("waterbody_id")["waterbody_name"].to_dict()

    rows = []
    serial = []
    sens = []
    for scheme in SCHEMES:
        for site, site_group in q.groupby("waterbody_id", sort=False):
            for ind in INDS:
                z = site_group[site_group["indicator"] == ind].sort_values("t")
                x = z[scheme].to_numpy(dtype=float)
                t = np.arange(96, dtype=float)

                sl = ordinary_sen_month(x)  # per month
                mat = x.reshape(8, 12)
                ssl = seasonal_sen_from_matrix(mat)  # per year
                r1 = corr_lag(x)
                detrended = x - sl * t
                rdet = corr_lag(detrended)
                monthly_med = pd.Series(detrended).groupby(np.arange(96) % 12).transform("median").to_numpy()
                deseason = detrended - monthly_med

                s_raw, v_raw, n_raw = mk_sv(x)
                xp = x[1:] - r1 * x[:-1]
                s_pw, v_pw, n_pw = mk_sv(xp)
                x_tf = detrended[1:] - rdet * detrended[:-1] + sl * t[1:]
                s_tf, v_tf, n_tf = mk_sv(x_tf)
                s_sm, v_sm = seasonal_mk(x)
                factor = hamed_rao_factor(x, detrended, sl)
                v_hr = v_raw * factor if np.isfinite(factor) else np.nan

                for method, s, v, n, slope_year in [
                    ("M1_raw_MK", s_raw, v_raw, n_raw, sl * 12),
                    ("M2_simple_PW", s_pw, v_pw, n_pw, sl * 12),
                    ("M3_TFPW", s_tf, v_tf, n_tf, sl * 12),
                    ("M4_seasonal_MK", s_sm, v_sm, n_raw, ssl),
                    ("M5_Hamed_Rao", s_raw, v_hr, n_raw, sl * 12),
                ]:
                    zval, pval = mk_p(s, v)
                    rows.append(
                        {
                            "scheme": scheme,
                            "waterbody_id": site,
                            "waterbody_name": wb_names[site],
                            "indicator": ind,
                            "method": method,
                            "n": n,
                            "S": s,
                            "variance": v,
                            "Z": zval,
                            "P": pval,
                            "slope_year": slope_year,
                            "direction_conflict": bool(
                                np.isfinite(zval)
                                and np.sign(s) != np.sign(slope_year)
                                and s != 0
                                and slope_year != 0
                            ),
                        }
                    )

                if scheme == "B":
                    serial.append(
                        {
                            "waterbody_id": site,
                            "waterbody_name": wb_names[site],
                            "indicator": ind,
                            "r1_raw": r1,
                            "r1_detrend": rdet,
                            "r1_deseason": corr_lag(deseason),
                            "r12_raw": corr_lag(x, 12),
                            "r1_PW": corr_lag(xp),
                            "r12_PW": corr_lag(xp, 12),
                            "PW_lag1_exceeds": abs(corr_lag(xp)) > 1.96 / np.sqrt(95),
                            "PW_lag12_exceeds": abs(corr_lag(xp, 12)) > 1.96 / np.sqrt(95),
                            "r12_annual_resid": corr_lag(deseason, 12),
                        }
                    )

                clim = pd.Series(x).groupby(np.arange(96) % 12).mean()
                sens.append(
                    {
                        "scheme": scheme,
                        "waterbody_id": site,
                        "waterbody_name": wb_names[site],
                        "indicator": ind,
                        "ordinary_sen_year": sl * 12,
                        "seasonal_sen_year": ssl,
                        "mean": float(np.nanmean(x)),
                        "seasonal_amplitude": float(clim.max() - clim.min()),
                        "diff_sd": float(np.nanstd(np.diff(x), ddof=1)),
                        "n_valid": int(np.isfinite(x).sum()),
                        "n_valid_diff_pairs": int((np.isfinite(x[:-1]) & np.isfinite(x[1:])).sum()),
                    }
                )

    tr = pd.DataFrame(rows)
    tr["q75"] = tr.groupby(["scheme", "method", "indicator"])["P"].transform(
        lambda x: bh(x.to_numpy(), 75)
    )
    tr["q300"] = tr.groupby(["scheme", "method"])["P"].transform(
        lambda x: bh(x.to_numpy(), 300)
    )
    tr["BY75"] = np.minimum(1.0, tr["q75"] * sum(1.0 / np.arange(1, 76)))
    tr = tr.merge(
        meta[["waterbody_id", "n_sites", "Longitude", "Latitude", "Province", "Basin"]],
        on="waterbody_id",
        how="left",
    )
    tr.to_csv(OUT / "trend_all_methods.csv", index=False, encoding="utf-8-sig")

    # Summary table for method sensitivity
    method_summary = []
    for (scheme, method, ind), z in tr.groupby(["scheme", "method", "indicator"], sort=False):
        for cutoff in ["P", "q75", "q300", "BY75"]:
            sig = z[cutoff] < 0.05
            method_summary.append(
                {
                    "scheme": scheme,
                    "method": method,
                    "indicator": ind,
                    "adjustment": cutoff,
                    "n_significant": int(sig.sum()),
                    "n_positive": int((sig & (z["Z"] > 0)).sum()),
                    "n_negative": int((sig & (z["Z"] < 0)).sum()),
                    "n_conflict": int(z["direction_conflict"].sum()),
                }
            )
    pd.DataFrame(method_summary).to_csv(
        OUT / "trend_method_summary.csv", index=False, encoding="utf-8-sig"
    )

    serial_df = pd.DataFrame(serial)
    serial_df.to_csv(OUT / "serial_diagnostics_B.csv", index=False, encoding="utf-8-sig")
    serial_summary = (
        serial_df.groupby("indicator")
        .agg(
            r1_raw_median=("r1_raw", "median"),
            r1_PW_median=("r1_PW", "median"),
            r12_PW_median=("r12_PW", "median"),
            PW_lag1_count=("PW_lag1_exceeds", "sum"),
            PW_lag12_count=("PW_lag12_exceeds", "sum"),
        )
        .reset_index()
    )
    serial_summary.to_csv(OUT / "serial_summary_B.csv", index=False, encoding="utf-8-sig")

    sens_df = pd.DataFrame(sens)
    sens_df.to_csv(OUT / "processing_sensitivity_by_series.csv", index=False, encoding="utf-8-sig")
    a_sens = sens_df[sens_df["scheme"] == "A"].set_index(["waterbody_id", "indicator"])
    ps_rows = []
    for (scheme, ind), z in sens_df.groupby(["scheme", "indicator"], sort=False):
        if scheme == "A":
            sign_diff = 0
            seasonal_sign_diff = 0
        else:
            idx = pd.MultiIndex.from_frame(z[["waterbody_id", "indicator"]])
            sign_diff = int(
                (
                    np.sign(z["ordinary_sen_year"].to_numpy())
                    != np.sign(a_sens.loc[idx, "ordinary_sen_year"].to_numpy())
                ).sum()
            )
            seasonal_sign_diff = int(
                (
                    np.sign(z["seasonal_sen_year"].to_numpy())
                    != np.sign(a_sens.loc[idx, "seasonal_sen_year"].to_numpy())
                ).sum()
            )
        ps_rows.append(
            {
                "indicator": ind,
                "scheme": scheme,
                "n": len(z),
                "median_ordinary_sen_year": z["ordinary_sen_year"].median(),
                "median_seasonal_sen_year": z["seasonal_sen_year"].median(),
                "sign_diff_vs_A": sign_diff,
                "seasonal_sign_diff_vs_A": seasonal_sign_diff,
                "median_seasonal_amplitude": z["seasonal_amplitude"].median(),
                "median_diff_sd": z["diff_sd"].median(),
                "diff_sd_ratio_vs_A": (
                    1.0
                    if scheme == "A"
                    else float(
                        np.nanmedian(
                            z.set_index(["waterbody_id", "indicator"])["diff_sd"].to_numpy()
                            / a_sens.loc[pd.MultiIndex.from_frame(z[["waterbody_id", "indicator"]]), "diff_sd"].to_numpy()
                        )
                    )
                ),
            }
        )
    ps = pd.DataFrame(ps_rows)
    ps.to_csv(OUT / "processing_sensitivity_summary.csv", index=False, encoding="utf-8-sig")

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
                cov[m, m] = mk_sv(mat[:, m])[1]
            st = float(diff.sum())
            vv = float(cov.sum())
            zval, pval = mk_p(st, vv)
            hs_rows.append(
                {
                    "scheme": scheme,
                    "waterbody_id": site,
                    "waterbody_name": wb_names[site],
                    "indicator": ind,
                    "method": "M4_HS1984",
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

    print("trend rows", len(tr), "main rows", len(main))
    print(pd.DataFrame(method_summary).query("scheme=='A' and adjustment=='q75'").to_string(index=False))
    print("\nExact-year summary:")
    print(pd.DataFrame(exact_summary).query("adjustment in ['exact_p','q75','q300','BY75']").to_string(index=False))
    print("\nSerial summary:")
    print(serial_summary.to_string(index=False))
    print("\nProcessing sensitivity:")
    print(ps.to_string(index=False))


if __name__ == "__main__":
    main()
