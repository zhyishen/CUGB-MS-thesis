# -*- coding: utf-8 -*-
"""Test detrended seasonal-residual outlier detection on the 183-lake sample."""
import numpy as np, pandas as pd
RAW = r"C:\Users\Administrator\Nutstore\1\我的坚果云\科研相关\湖泊论文\chinalake\Lakedata.csv"
MONTHS = {m: i + 1 for i, m in enumerate(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])}
INDS = ["WT","DO","TN","TP"]
df = pd.read_csv(RAW, encoding="gb18030")
df["Month"] = df["Month"].astype(str).str.strip().map(MONTHS)
g = df.groupby(["Site","Year","Month"])[INDS].mean().reset_index()
sites = g.Site.unique()
full = (g.set_index(["Site","Year","Month"]).reindex(
    pd.MultiIndex.from_product([sites, range(2016, 2024), range(1, 13)], names=["Site","Year","Month"]))
    .reset_index())
full["t"] = (full.Year - 2016) * 12 + (full.Month - 1)
obs_any = full[INDS].notna().any(axis=1)
first = full[obs_any].groupby("Site").Year.min(); last = full[obs_any].groupby("Site").Year.max()
miss = full.groupby("Site")[INDS].apply(lambda x: x.isna().sum())
sel = (first == 2016) & (last == 2023) & (miss <= 24).all(axis=1)
sub = full[full.Site.isin(miss.index[sel])].copy()

def sen_slope(y, t):
    ok = np.isfinite(y)
    y = y[ok]; t = t[ok]
    n = len(y)
    if n < 3: return 0.0
    slopes = []
    for i in range(n - 1):
        slopes.append((y[i+1:] - y[i]) / (t[i+1:] - t[i]))
    return float(np.median(np.concatenate(slopes))) if slopes else 0.0

def flags_for(ind, k):
    recs = []
    for site, q in sub.groupby("Site"):
        v = q[ind].values.astype(float); t = q.t.values.astype(float); m = q.Month.values
        ok = np.isfinite(v)
        b = sen_slope(v, t)
        a = np.nanmedian(v[ok] - b * t[ok])
        detr = v - (a + b * t)
        dfq = pd.DataFrame({"d": detr, "m": m, "ok": ok})
        med = dfq.groupby("m").d.transform("median")
        r = detr - med.values
        rv = r[ok]
        mad = np.nanmedian(np.abs(rv - np.nanmedian(rv))) * 1.4826
        if not np.isfinite(mad) or mad == 0:
            mad = np.nanstd(rv)
        if not np.isfinite(mad) or mad == 0: continue
        z = r / mad
        for i in range(len(v)):
            if ok[i] and abs(z[i]) > k:
                recs.append((site, int(q.Year.iloc[i]), int(m[i]), v[i], z[i]))
    return pd.DataFrame(recs, columns=["Site","Year","Month","value","z"])

for k in [3.5, 4.0, 4.5, 5.0]:
    fs = {ind: flags_for(ind, k) for ind in INDS}
    print("k=%.1f total flags %d (%.2f%% of observed)" % (k, sum(len(v) for v in fs.values()),
          sum(len(v) for v in fs.values()) / sub[INDS].notna().sum().sum() * 100))
    for ind in INDS: print("   ", ind, len(fs[ind]))
fs = {ind: flags_for(ind, 4.0) for ind in INDS}
for ind in INDS:
    print("\n", ind, "top |z| flagged examples")
    print(fs[ind].reindex(fs[ind].z.abs().sort_values(ascending=False).index).head(6).to_string(index=False))
    print("  month distribution:", fs[ind].Month.value_counts().sort_index().to_dict())
