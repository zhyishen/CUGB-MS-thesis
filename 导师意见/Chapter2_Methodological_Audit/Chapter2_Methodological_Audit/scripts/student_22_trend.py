# -*- coding: utf-8 -*-
"""Compute AR(1)-prewhitened Mann-Kendall + Sen slopes on the revised panel."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from importlib import util
spec = util.spec_from_file_location("tl", os.path.join(os.path.dirname(__file__), "21_trend_lib.py"))
tl = util.module_from_spec(spec); spec.loader.exec_module(tl)

OUT = 'C:\\Codex\\谌昌毅硕士论文\\Chapter2_Methodological_Audit\\results\\student_reproduction'
panel = pd.read_csv(os.path.join(OUT, "standardized_long_dataset.csv"), parse_dates=["date"])
INDS = ["WT", "DO", "TN", "TP"]
rows = []
for ind in INDS:
    for site, q in panel.groupby("Site", sort=False):
        q = q.sort_values("date")
        x = q[ind].to_numpy(float)
        r = tl.trend_for_series(x)
        p = r["MK_P"]
        sig = p < 0.05
        rows.append(dict(Site=site, Longitude=q.Longitude.iloc[0], Latitude=q.Latitude.iloc[0],
                         Province=q.Province.iloc[0], Basin=q.Basin.iloc[0], Type=q.Type.iloc[0],
                         indicator=ind, ar1_r1=r["ar1_r1"], MK_S=r["MK_S"], MK_Z=r["MK_Z"], MK_P=p,
                         significant=bool(sig),
                         trend=("increasing" if r["MK_Z"] > 0 else "decreasing") if sig else "no trend",
                         sen_slope=r["sen_slope"]))
tr = pd.DataFrame(rows)
tr.to_csv(os.path.join(OUT, "trend_matrix.csv"), index=False, encoding="utf-8-sig")
print("=== trend summary (n=%d lakes) ===" % panel.Site.nunique())
for ind in INDS:
    g = tr[tr.indicator == ind]; s = g[g.significant]
    print(ind, "sig", len(s), f"{len(s)/len(g):.1%}", "up", (s.trend == "increasing").sum(),
          "down", (s.trend == "decreasing").sum(),
          "p<.001", (s.MK_P < .001).sum(), "p .001-.01", ((s.MK_P >= .001) & (s.MK_P < .01)).sum(),
          "p .01-.05", ((s.MK_P >= .01) & (s.MK_P < .05)).sum(),
          "mean|Z|", round(g.MK_Z.abs().mean(), 2),
          "slope range", round(g.sen_slope.min(), 4), round(g.sen_slope.max(), 4))
print("\n=== national-mean series (155 lakes) ===")
for ind in INDS:
    m = panel.groupby("date")[ind].mean()
    x = (m.index.year + (m.index.month - 1) / 12).values
    slope = np.polyfit(x, m.values, 1)[0]
    clim = m.groupby(m.index.month).mean()
    q = panel.groupby("date")[ind].quantile([0.1, 0.9]).unstack()
    print(ind, "slope/yr", round(slope, 4), "mean", round(m.mean(), 3), "clim max", round(clim.max(), 3),
          "month", int(clim.idxmax()), "min", round(clim.min(), 3), "month", int(clim.idxmin()),
          "amp", round(clim.max() - clim.min(), 4), "band width", round((q[0.9] - q[0.1]).mean(), 4))
fft = pd.read_csv(os.path.join(OUT, "fft_features.csv"))
print("\nFFT 12m share", round((fft.dom_period_months == 12).mean() * 100, 1), "%", "96m share",
      round((fft.dom_period_months == 96).mean() * 100, 1), "%")
print("dominant periods", fft.dom_period_months.value_counts().head(6).to_dict())