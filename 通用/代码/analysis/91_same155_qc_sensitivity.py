# -*- coding: utf-8 -*-
"""Same-155-lake sensitivity: archived QC, new QC, and raw-observed-only (no anomaly removal)."""
import os, sys
import numpy as np
import pandas as pd
from importlib import util
sys.path.insert(0, "通用/代码/analysis")
spec = util.spec_from_file_location("tl", "通用/代码/analysis/21_trend_lib.py")
tl = util.module_from_spec(spec); spec.loader.exec_module(tl)

RAW = r"C:\Users\Administrator\Nutstore\1\我的坚果云\科研相关\湖泊论文\chinalake\Lakedata.csv"
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
INDS = ["WT", "DO", "TN", "TP"]
sample = pd.read_csv("通用/数据/data_revised/sample_sites.csv")
sites = set(sample.Site)

raw = pd.read_csv(RAW, encoding="gb18030")
raw["Month"] = raw["Month"].astype(str).str.strip().map(MONTHS)
g = raw.groupby(["Site", "Year", "Month"], as_index=False)[INDS].mean()
g = g[g.Site.isin(sites)].copy()
# full monthly grid
g["date"] = pd.to_datetime(dict(year=g.Year, month=g.Month, day=1))
idx = pd.MultiIndex.from_product([sorted(sites), pd.date_range("2016-01-01", "2023-12-01", freq="MS")],
                                 names=["Site", "date"])
panel = g.set_index(["Site", "date"])[INDS].reindex(idx).reset_index()
# interpolate only interior points; sample endpoints are observed
panel[INDS] = panel.groupby("Site")[INDS].transform(lambda x: x.interpolate(method="linear", limit_area="inside"))

rows = []
for ind in INDS:
    for site, q in panel.groupby("Site", sort=False):
        q = q.sort_values("date")
        r = tl.trend_for_series(q[ind].to_numpy(float))
        rows.append(dict(Site=site, indicator=ind, **{k: r[k] for k in ("ar1_r1", "MK_Z", "MK_P", "sen_slope")}))
rawpan = pd.DataFrame(rows)
rawpan["significant"] = rawpan.MK_P < 0.05
rawpan["trend"] = np.where(~rawpan.significant, "no trend",
                           np.where(rawpan.MK_Z > 0, "increasing", "decreasing"))

old = pd.read_csv("data/trend_matrix.csv"); old = old[old.Site.isin(sites)]
new = pd.read_csv("通用/数据/data_revised/trend_matrix.csv")

lines = ["=== Same 155-lake sample: three panels ==="]
for name, d in [("archived QC (old data/)", old), ("new QC (通用/数据/data_revised/)", new), ("raw-observed-only + linear interpolation, no anomaly removal", rawpan)]:
    lines.append("\n" + name)
    for ind in INDS:
        x = d[d.indicator == ind]; s = x[x.significant]
        lines.append(f"  {ind}: n={len(x)} sig={len(s)} up={(s.trend=='increasing').sum()} down={(s.trend=='decreasing').sum()} medianSen={x.sen_slope.median():.5f}")
open("analysis_output/qc_sensitivity_155.txt", "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
