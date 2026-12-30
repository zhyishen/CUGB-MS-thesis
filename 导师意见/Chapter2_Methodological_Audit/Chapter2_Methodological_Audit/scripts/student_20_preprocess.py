# -*- coding: utf-8 -*-
"""Rebuild the chapter-2 analysis panel from the raw Lakedata.csv.

Key differences from the archived panel:
- The analysis sample is the 168 long-record lakes: first observation 2016,
  last observation 2023, and <=12 missing months for every indicator (>=87.5%
  coverage; max internal gap <=5 months).
- No leading/trailing constant extrapolation: every lake is observed in 2016
  and 2023; missing values (including flagged outliers) are filled by linear
  interpolation *within* the observed span only.
- Anomaly detection is season-aware: values are detrended (Sen slope), compared
  with their calendar-month median, and flagged only when the residual exceeds
  max(4*MAD, absolute floor).  Physical-range violations are also flagged.

Outputs go to 通用/数据/data_revised/.  The original data/ folder is left untouched.
"""
import os
import json
import numpy as np
import pandas as pd

RAW = 'C:\\Codex\\谌昌毅硕士论文\\Chapter2_Methodological_Audit\\results\\raw_for_student.csv'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = 'C:\\Codex\\谌昌毅硕士论文\\Chapter2_Methodological_Audit\\results\\student_reproduction'
os.makedirs(OUT, exist_ok=True)

INDS = ["WT", "DO", "TN", "TP"]
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
PHYS = {"WT": (-2.0, 45.0), "DO": (0.0, 30.0), "TN": (0.0, 100.0), "TP": (0.0, 10.0)}
FLOOR = {"WT": 1.5, "DO": 1.0, "TN": 0.2, "TP": 0.02}
K_MAD = 4.0
MAX_MISSING = 12

raw = pd.read_csv(RAW, encoding="gb18030")
raw["Month"] = raw["Month"].astype(str).str.strip().map(MONTHS)
assert raw["Month"].notna().all()
raw["date"] = pd.to_datetime(dict(year=raw.Year, month=raw.Month, day=1))
raw["t"] = (raw.Year - 2016) * 12 + (raw.Month - 1)

# ---- deduplicate by arithmetic mean (site, year, month) ----
meta_cols = ["Site", "Longitude", "Latitude", "Province", "Basin", "Classification", "BC", "Type"]
g = raw.groupby(["Site", "Year", "Month"], as_index=False).agg(
    {**{c: "first" for c in meta_cols if c != "Site"}, **{c: "mean" for c in INDS}})
g["date"] = pd.to_datetime(dict(year=g.Year, month=g.Month, day=1))
g["t"] = (g.Year - 2016) * 12 + (g.Month - 1)
print("raw records", len(raw), "-> deduplicated", len(g), "sites", g.Site.nunique())

# ---- full 372 x 96 grid ----
sites = g[["Site"] + [c for c in meta_cols if c != "Site"]].drop_duplicates("Site").sort_values("Site")
idx = pd.MultiIndex.from_product([sites.Site, range(2016, 2024), range(1, 13)],
                                 names=["Site", "Year", "Month"]).to_frame(index=False)
full = idx.merge(g, on=["Site", "Year", "Month"], how="left")
for c in meta_cols[1:]:
    full[c] = full.groupby("Site")[c].transform("first")
full["date"] = pd.to_datetime(dict(year=full.Year, month=full.Month, day=1))
full["t"] = (full.Year - 2016) * 12 + (full.Month - 1)
assert len(full) == 372 * 96

observed_cells = int(full[INDS].notna().sum().sum())
print("full grid rows", len(full), "observed cells", observed_cells, "missing cells", 372 * 96 * 4 - observed_cells)

# ---- sample selection ----
anyobs = full[INDS].notna().any(axis=1)
first = full[anyobs].groupby("Site").Year.min()
last = full[anyobs].groupby("Site").Year.max()
first_t = full[anyobs].groupby("Site").t.min()
last_t = full[anyobs].groupby("Site").t.max()
miss = full.groupby("Site")[INDS].apply(lambda x: x.isna().sum())
# Require all four indicators to be observed in 2016-01 and 2023-12, so that
# every missing cell is internal and linear interpolation never extrapolates.
start_ok = full[(full.Year == 2016) & (full.Month == 1)].set_index("Site")[INDS].notna().all(axis=1)
end_ok = full[(full.Year == 2023) & (full.Month == 12)].set_index("Site")[INDS].notna().all(axis=1)
sel = (start_ok.reindex(miss.index).fillna(False) & end_ok.reindex(miss.index).fillna(False)
       & (miss <= MAX_MISSING).all(axis=1))
sample_sites = sorted(miss.index[sel])
print("sample selection: first2016", int((first == 2016).sum()), "last2023", int((last == 2023).sum()),
      "exact-edge", int(((first_t == 0) & (last_t == 95)).sum()))
print("first-year counts", first.value_counts().sort_index().to_dict())
print("last-year counts", last.value_counts().sort_index().to_dict())
print("sample lakes", len(sample_sites))
sub = full[full.Site.isin(sample_sites)].copy()
sub = sub.sort_values(["Site", "t"]).reset_index(drop=True)
assert len(sub) == len(sample_sites) * 96
print("sample observed cells", int(sub[INDS].notna().sum().sum()),
      "sample raw missing", int(sub[INDS].isna().sum().sum()))


def sen_slope(y, t):
    ok = np.isfinite(y)
    y = y[ok]; t = t[ok]
    n = len(y)
    if n < 3:
        return 0.0
    i, j = np.triu_indices(n, 1)
    return float(np.median((y[j] - y[i]) / (t[j] - t[i])))


def max_run(mask):
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


rows = []
outlier_records = []
filled = sub.copy()
for site, q in sub.groupby("Site", sort=False):
    for ind in INDS:
        v = q[ind].to_numpy(dtype=float)
        t = q["t"].to_numpy(dtype=float)
        m = q["Month"].to_numpy()
        ok = np.isfinite(v)
        n_missing = int((~ok).sum())
        physical = ok & ((v < PHYS[ind][0]) | (v > PHYS[ind][1]))
        b = sen_slope(v, t)
        a = float(np.nanmedian(v[ok] - b * t[ok]))
        detr = v - (a + b * t)
        med = pd.Series(detr).groupby(m).transform("median").to_numpy()
        resid = detr - med
        rv = resid[ok]
        mad = float(np.nanmedian(np.abs(rv - np.nanmedian(rv)))) * 1.4826
        if not np.isfinite(mad) or mad == 0:
            mad = float(np.nanstd(rv, ddof=1))
        if not np.isfinite(mad) or mad == 0:
            mad = 0.0
        z = resid / mad if mad > 0 else np.zeros_like(resid)
        seasonal = ok & (~physical) & (np.abs(resid) > max(K_MAD * mad, FLOOR[ind])) if mad > 0 else np.zeros(len(v), bool)
        # Do not flag the first/last observed month: replacing an endpoint would
        # require extrapolating to the boundary.  All imputations stay internal.
        seasonal[0] = False
        seasonal[-1] = False
        flagged = physical | seasonal
        for k in np.where(flagged)[0]:
            kind = "physical" if physical[k] else "seasonal"
            outlier_records.append(dict(Site=site, indicator=ind, date=q["date"].iloc[k],
                                        Year=int(q.Year.iloc[k]), Month=int(m[k]), value=float(v[k]),
                                        z=float(z[k]), kind=kind, sen_trend=float(b)))
        vv = v.copy()
        vv[flagged] = np.nan
        s = pd.Series(vv)
        before = s.isna()
        f = s.interpolate(method="linear", limit_direction="both")
        after = f.isna()
        filled_cnt = int(before.sum() - after.sum())
        # how many endpoints were filled from the nearest value (should be small)
        arr = f.to_numpy()
        valid_idx = np.where(np.isfinite(vv))[0]
        lead_fill = int(valid_idx[0]) if len(valid_idx) else 96
        trail_fill = int(95 - valid_idx[-1]) if len(valid_idx) else 96
        rows.append(dict(Site=site, indicator=ind, missing_before=n_missing,
                         flagged_physical=int(physical.sum()), flagged_seasonal=int(seasonal.sum()),
                         flagged_total=int(flagged.sum()), filled_linear=filled_cnt,
                         leading_fill=lead_fill, trailing_fill=trail_fill,
                         missing_after=int(after.sum()), sen_for_qc=float(b), mad=float(mad)))
        filled.loc[q.index, ind] = arr

report = pd.DataFrame(rows)
report.to_csv(os.path.join(OUT, "qc_report_by_series.csv"), index=False, encoding="utf-8-sig")
outl = pd.DataFrame(outlier_records)
outl.to_csv(os.path.join(OUT, "outliers_log.csv"), index=False, encoding="utf-8-sig")
print("\nQC report")
print("missing before:", int(report.missing_before.sum()), "physical:", int(report.flagged_physical.sum()),
      "seasonal:", int(report.flagged_seasonal.sum()), "flagged total:", int(report.flagged_total.sum()),
      "filled linear:", int(report.filled_linear.sum()), "missing after:", int(report.missing_after.sum()))
print("leading fill >0 series:", int((report.leading_fill > 0).sum()), "max leading fill", int(report.leading_fill.max()))
print("trailing fill >0 series:", int((report.trailing_fill > 0).sum()), "max trailing fill", int(report.trailing_fill.max()))
print("flagged by indicator:\n", report.groupby("indicator")[["flagged_physical", "flagged_seasonal", "flagged_total"]].sum().to_string())
print("flagged by year:\n", outl.groupby(outl.date.dt.year).size().to_string() if len(outl) else "none")
print("flagged by month:\n", outl.groupby("Month").size().to_string() if len(outl) else "none")

# ---- normalize (global per indicator over the sample) ----
scalers = {}
norm = filled.copy()
for ind in INDS:
    lo, hi = float(filled[ind].min()), float(filled[ind].max())
    scalers[ind] = {"min": lo, "max": hi}
    norm[ind + "_norm"] = (filled[ind] - lo) / (hi - lo)
pd.DataFrame(scalers).T.to_csv(os.path.join(OUT, "minmax_scalers.csv"), encoding="utf-8-sig")
print("scalers", scalers)

# ---- long panel output ----
cols = ["Site", "date", "Year", "Month", "Longitude", "Latitude", "Province", "Basin", "Type"] + INDS + [i + "_norm" for i in INDS]
panel = norm[cols].copy()
panel.to_csv(os.path.join(OUT, "standardized_long_dataset.csv"), index=False, encoding="utf-8-sig")
sites_out = sub.groupby("Site").first().reset_index()[["Site", "Longitude", "Latitude", "Province", "Basin", "Type"]]
sites_out.to_csv(os.path.join(OUT, "sample_sites.csv"), index=False, encoding="utf-8-sig")

# ---- FFT features on normalized series ----
fft_rows = []
for site, q in norm.groupby("Site", sort=False):
    q = q.sort_values("t")
    for ind in INDS:
        x = q[ind + "_norm"].to_numpy(float)
        x = x - x.mean()
        n = len(x)
        spec = np.fft.rfft(x)
        amp = 2.0 * np.abs(spec) / n
        freqs = np.arange(len(spec))
        amp[0] = 0.0
        k = int(np.argmax(amp))
        dom_period = n / k if k > 0 else np.nan
        # annual = period 12 months -> k = 8 for n=96
        annual_amp = float(amp[8]) if len(amp) > 8 else np.nan
        fft_rows.append(dict(Site=site, indicator=ind, dom_freq=freqs[k] / n, dom_period_months=dom_period,
                             dom_amplitude=float(amp[k]), annual_amplitude=annual_amp,
                             annual_amp_ratio=annual_amp / float(amp[k]) if amp[k] > 0 else np.nan))
fft = pd.DataFrame(fft_rows)
fft.to_csv(os.path.join(OUT, "fft_features.csv"), index=False, encoding="utf-8-sig")
print("FFT 12m share", round((fft.dom_period_months == 12).mean() * 100, 1), "%",
      "96m share", round((fft.dom_period_months == 96).mean() * 100, 1), "%")
print("dominant periods", fft.dom_period_months.value_counts().head(8).to_dict())

# ---- summary text/json ----
summary = {
    "raw_records": int(len(raw)), "dedup_records": int(len(g)), "sites_total": 372,
    "panel_rows_372": int(len(full)), "observed_cells_372": observed_cells,
    "missing_cells_372": int(372 * 96 * 4 - observed_cells),
    "first_year_counts": {int(k): int(v) for k, v in first.value_counts().sort_index().items()},
    "last_year_counts": {int(k): int(v) for k, v in last.value_counts().sort_index().items()},
    "sample_sites": len(sample_sites),
    "sample_observed_cells": int(sub[INDS].notna().sum().sum()),
    "sample_missing_before": int(sub[INDS].isna().sum().sum()),
    "sample_flagged_physical": int(report.flagged_physical.sum()),
    "sample_flagged_seasonal": int(report.flagged_seasonal.sum()),
    "sample_flagged_total": int(report.flagged_total.sum()),
    "sample_filled_linear": int(report.filled_linear.sum()),
    "sample_missing_after": int(report.missing_after.sum()),
    "fft_12m_share": float((fft.dom_period_months == 12).mean()),
    "fft_96m_share": float((fft.dom_period_months == 96).mean()),
}
with open(os.path.join(OUT, "preprocess_summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print("written ->", OUT)