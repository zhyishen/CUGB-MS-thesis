# -*- coding: utf-8 -*-
"""Build the A/B/C quality-control schemes for the mentor-approved revision.

A (main trend/spatial analysis): only physical-range violations are set to
missing; statistical anomaly flags are retained, not removed or imputed.
B (old baseline sensitivity): physical and statistical anomalies are set to
missing and linearly interpolated inside the observed span.
C (missing-only sensitivity): only physical violations and missing values are
imputed inside the observed span.

All three schemes use the same 155 monitoring sites (75 lakes) selected by the
pre-specified long-series rule. No raw records are overwritten.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "原始数据" / "Lakedata.csv"
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
OUT.mkdir(parents=True, exist_ok=True)

INDS = ["WT", "DO", "TN", "TP"]
MONTHS = {
    m: i + 1
    for i, m in enumerate(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    )
}
PHYS = {"WT": (-2.0, 45.0), "DO": (0.0, 30.0), "TN": (0.0, 100.0), "TP": (0.0, 10.0)}
FLOOR = {"WT": 1.5, "DO": 1.0, "TN": 0.2, "TP": 0.02}


def sen_slope(x):
    """Ordinary Sen slope (per month) with missing values omitted."""
    x = np.asarray(x, dtype=float)
    t = np.arange(len(x), dtype=float)
    ok = np.isfinite(x)
    if ok.sum() < 2:
        return np.nan
    x = x[ok]
    t = t[ok]
    i, j = np.triu_indices(len(x), 1)
    return float(np.median((x[j] - x[i]) / (t[j] - t[i])))


def qc_flags(x, indicator):
    """Return physical/statistical flags and diagnostics for one site-indicator."""
    x = np.asarray(x, dtype=float)
    t = np.arange(len(x), dtype=float)
    ok = np.isfinite(x)
    physical = ok & ((x < PHYS[indicator][0]) | (x > PHYS[indicator][1]))
    slope = sen_slope(x)
    intercept = float(np.nanmedian(x[ok] - slope * t[ok])) if ok.any() else np.nan
    detrended = x - (intercept + slope * t)
    month = np.arange(len(x)) % 12
    baseline = pd.Series(detrended).groupby(month).transform("median").to_numpy()
    residual = detrended - baseline
    valid_resid = residual[ok]
    mad = (
        float(np.nanmedian(np.abs(valid_resid - np.nanmedian(valid_resid)))) * 1.4826
        if ok.any()
        else np.nan
    )
    if not np.isfinite(mad) or mad == 0:
        mad = float(np.nanstd(valid_resid, ddof=1)) if ok.sum() > 1 else 0.0
    if not np.isfinite(mad):
        mad = 0.0
    threshold = max(4.0 * mad, FLOOR[indicator])
    statistical_raw = (
        ok
        & (~physical)
        & (np.abs(residual) > threshold)
        if mad > 0
        else np.zeros(len(x), dtype=bool)
    )
    endpoint_candidate = statistical_raw.copy()
    statistical = statistical_raw.copy()
    statistical[[0, -1]] = False
    return {
        "physical": physical,
        "statistical": statistical,
        "endpoint_candidate": endpoint_candidate,
        "residual": residual,
        "mad": mad,
        "threshold": threshold,
        "detrend_slope": slope,
    }


def fill_inside(x):
    """Linear interpolation only inside observed endpoints; never extrapolate."""
    return pd.Series(x, dtype=float).interpolate(method="linear", limit_area="inside").to_numpy()


def main():
    raw = pd.read_csv(RAW, encoding="gb18030")
    raw["Month"] = raw["Month"].astype(str).str.strip().map(MONTHS)
    if raw["Month"].isna().any():
        raise ValueError("unrecognised month labels")
    raw["t"] = (raw["Year"] - 2016) * 12 + (raw["Month"] - 1)
    meta_cols = ["Longitude", "Latitude", "Province", "Basin", "Classification", "BC", "Type"]
    g = raw.groupby(["Site", "Year", "Month"], as_index=False).agg(
        {**{c: "first" for c in meta_cols}, **{c: "mean" for c in INDS}}
    )
    g["t"] = (g["Year"] - 2016) * 12 + (g["Month"] - 1)

    sites = sorted(raw["Site"].dropna().unique())
    full_idx = pd.MultiIndex.from_product([sites, range(96)], names=["Site", "t"])
    values = g.set_index(["Site", "t"])[INDS].reindex(full_idx)
    site_meta = raw.groupby("Site")[meta_cols].first().reindex(sites)

    selection = []
    for site in sites:
        z = values.loc[site]
        miss = z.isna().sum()
        first_ok = bool(z.iloc[0].notna().all())
        last_ok = bool(z.iloc[-1].notna().all())
        reasons = []
        if not first_ok:
            reasons.append("2016-01至少一指标缺失")
        if not last_ok:
            reasons.append("2023-12至少一指标缺失")
        if (miss > 12).any():
            reasons.append("缺失超过12月:" + ",".join(miss.index[miss > 12]))
        selection.append(
            {
                "Site": site,
                "retained": first_ok and last_ok and bool((miss <= 12).all()),
                "exclusion_reason": "；".join(reasons),
                "first_month_complete": first_ok,
                "last_month_complete": last_ok,
                "WT_missing": int(miss["WT"]),
                "DO_missing": int(miss["DO"]),
                "TN_missing": int(miss["TN"]),
                "TP_missing": int(miss["TP"]),
            }
        )
    sel = pd.DataFrame(selection)
    selected_sites = sorted(sel.loc[sel["retained"], "Site"].tolist())
    if len(selected_sites) != 155:
        raise AssertionError(f"expected 155 retained sites, got {len(selected_sites)}")
    sel.to_csv(OUT / "sample_selection_372.csv", index=False, encoding="utf-8-sig")
    site_meta.loc[selected_sites].reset_index().to_csv(
        OUT / "sample_sites_A.csv", index=False, encoding="utf-8-sig"
    )

    flags = []
    for site in selected_sites:
        for ind in INDS:
            x = values.loc[site, ind].to_numpy(dtype=float)
            f = qc_flags(x, ind)
            raw_missing = ~np.isfinite(x)

            a = x.copy()
            a[f["physical"]] = np.nan
            b_base = x.copy()
            b_base[f["physical"] | f["statistical"]] = np.nan
            b = fill_inside(b_base)
            c_base = x.copy()
            c_base[f["physical"]] = np.nan
            c = fill_inside(c_base)

            for t in range(96):
                flags.append(
                    {
                        "Site": site,
                        "indicator": ind,
                        "t": t,
                        "date": str(pd.Timestamp("2016-01-01") + pd.DateOffset(months=t))[:10],
                        "raw": x[t],
                        "raw_missing": bool(raw_missing[t]),
                        "physical_anomaly": bool(f["physical"][t]),
                        "statistical_anomaly": bool(f["statistical"][t]),
                        "endpoint_candidate": bool(f["endpoint_candidate"][t] and t in (0, 95)),
                        "residual": f["residual"][t],
                        "mad": f["mad"],
                        "threshold": f["threshold"],
                        "A": a[t],
                        "B": b[t],
                        "C": c[t],
                        "B_imputed": bool(raw_missing[t] or f["physical"][t] or f["statistical"][t]),
                        "C_imputed": bool(raw_missing[t] or f["physical"][t]),
                    }
                )
    q = pd.DataFrame(flags)
    q.to_csv(OUT / "quality_flags_A_B_C.csv", index=False, encoding="utf-8-sig")

    summary = []
    for ind, z in q.groupby("indicator", sort=False):
        summary.append(
            {
                "indicator": ind,
                "raw_missing": int(z["raw_missing"].sum()),
                "physical_anomaly": int(z["physical_anomaly"].sum()),
                "statistical_anomaly": int(z["statistical_anomaly"].sum()),
                "A_missing_after_qc": int(z["A"].isna().sum()),
                "B_imputed_cells": int(z["B_imputed"].sum()),
                "C_imputed_cells": int(z["C_imputed"].sum()),
                "endpoint_candidates": int(z["endpoint_candidate"].sum()),
            }
        )
    pd.DataFrame(summary).to_csv(OUT / "quality_summary.csv", index=False, encoding="utf-8-sig")
    print("raw", raw.shape, "deduplicated", len(g), "sites", len(sites))
    print("sample_sites", len(selected_sites))
    print(pd.DataFrame(summary).to_string(index=False))
    print("A missing", int(q["A"].isna().sum()), "B missing", int(q["B"].isna().sum()),
          "C missing", int(q["C"].isna().sum()))
    print("quality rows", len(q))


if __name__ == "__main__":
    main()
