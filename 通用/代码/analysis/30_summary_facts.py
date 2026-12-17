# -*- coding: utf-8 -*-
"""Print all revised numbers needed for rewriting chapter 2."""
import numpy as np, pandas as pd
OUT = "通用/数据/data_revised"
INDS = ["WT", "DO", "TN", "TP"]
panel = pd.read_csv(f"{OUT}/standardized_long_dataset.csv", parse_dates=["date"])
tr = pd.read_csv(f"{OUT}/trend_matrix.csv")
qc = pd.read_csv(f"{OUT}/qc_report_by_series.csv")
fft = pd.read_csv(f"{OUT}/fft_features.csv")
print("=== sample ===")
print("lakes", panel.Site.nunique(), "provinces", panel.Province.nunique(), "basins", panel.Basin.nunique())
print("basin counts\n", panel.groupby("Site").Basin.first().value_counts().to_string())
print("province top\n", panel.groupby("Site").Province.first().value_counts().head(12).to_string())
print("\nQC by indicator:\n", qc.groupby("indicator")[["missing_before", "flagged_total", "filled_linear"]].sum().round(0).to_string())
print("total missing", qc.missing_before.sum(), "flagged", qc.flagged_total.sum(), "filled", qc.filled_linear.sum())
print("flag rate of observed", round(qc.flagged_total.sum() / (155 * 96 * 4 - qc.missing_before.sum()) * 100, 2), "%")
print("missing rate", round(qc.missing_before.sum() / (155 * 96 * 4) * 100, 2), "%")
print("\n=== trend ===")
for ind in INDS:
    g = tr[tr.indicator == ind]; s = g[g.significant]
    print(ind, "sig", len(s), f"({len(s)/len(g)*100:.1f}%)", "up", (s.trend == "increasing").sum(),
          "down", (s.trend == "decreasing").sum(), "p<.001", (s.MK_P < .001).sum(),
          "p .001-.01", ((s.MK_P >= .001) & (s.MK_P < .01)).sum(),
          "p .01-.05", ((s.MK_P >= .01) & (s.MK_P < .05)).sum(),
          "mean|Z|", round(g.MK_Z.abs().mean(), 2), "slope range", round(g.sen_slope.min(), 4), round(g.sen_slope.max(), 4))
    print("   mean sen", round(g.sen_slope.mean(), 5), "median sen", round(g.sen_slope.median(), 5))
print("\n=== national mean ===")
for ind in INDS:
    m = panel.groupby("date")[ind].mean()
    x = (m.index.year + (m.index.month - 1) / 12).values
    slope = np.polyfit(x, m.values, 1)[0]
    clim = m.groupby(m.index.month).mean()
    q = panel.groupby("date")[ind].quantile([0.1, 0.9]).unstack()
    ann = panel.groupby("Year")[ind].mean()
    anns = np.polyfit(ann.index.values, ann.values, 1)[0]
    print(ind, "monthly slope/yr", round(slope, 4), "annual slope/yr", round(anns, 4),
          "mean", round(m.mean(), 3), "clim max", round(clim.max(), 3), "month", int(clim.idxmax()),
          "min", round(clim.min(), 3), "month", int(clim.idxmin()), "amp", round(clim.max() - clim.min(), 3),
          "band", round((q[0.9] - q[0.1]).mean(), 3), "annual", ann.round(2).to_dict())
print("\nFFT 12m", round((fft.dom_period_months == 12).mean() * 100, 1), "96m", round((fft.dom_period_months == 96).mean() * 100, 1))
print(fft.dom_period_months.value_counts().head(8).to_dict())
print("\n=== STAR(1) coefficients ===")
co = pd.read_csv(f"{OUT}/starima_coefficients.csv")
print(co.to_string(index=False))
print("\n=== temporal comparison ===")
tc = pd.read_csv(f"{OUT}/model_compare_temporal.csv")
cols = ["indicator", "model", "R2", "RMSE", "MAE", "median_lake_R2", "test_R2", "test_RMSE", "test_median_lake_R2"]
print(tc[cols].round(4).to_string(index=False))
r2 = pd.read_csv(f"{OUT}/starima_r2_by_lake.csv")
for ind in INDS:
    v = r2[r2.indicator == ind].R2_one_step
    print(ind, "lake R2 q05/50/95", np.round(v.quantile([.05, .5, .95]).values, 3), "neg", int((v < 0).sum()),
          "0.6-0.8", int(((v >= .6) & (v < .8)).sum()), "min", round(v.min(), 2), "max", round(v.max(), 2))
print("\n=== MGWR ===")
ms = pd.read_csv(f"{OUT}/mgwr_summary.csv")
print(ms.round(4).to_string(index=False))
mt = pd.read_csv(f"{OUT}/mgwr_tvalues.csv")
for ind in INDS:
    g = mt[mt.indicator == ind]
    print(ind, "mgwr sig", int(g.sig_baseline_mgwr.sum()), "gwr sig", int(g.sig_baseline.sum()),
          "mgwr coef range", round(g.local_baseline_mean_mgwr.min(), 6), round(g.local_baseline_mean_mgwr.max(), 6),
          "gwr coef range", round(g.local_baseline_mean.min(), 6), round(g.local_baseline_mean.max(), 6),
          "mgwr |t|>2.576", int((g.t_baseline_mean_mgwr.abs() > 2.576).sum()))
print("\n=== spatial comparison ===")
sc = pd.read_csv(f"{OUT}/model_compare_spatial.csv")
print(sc.round(4).to_string(index=False))
print("\n=== clusters ===")
ks = pd.read_csv(f"{OUT}/cluster_k_selection.csv"); print(ks.round(4).to_string(index=False))
cr = pd.read_csv(f"{OUT}/cluster_results.csv"); print(cr.cluster.value_counts().sort_index().to_dict())
cf = pd.read_csv(f"{OUT}/cluster_features.csv")
m = cf.merge(cr[["Site", "cluster"]], on="Site")
sel = ["WT_annual_amp", "DO_diff_std", "TN_diff_std", "TP_resid_std", "WT_diff_std", "DO_resid_std", "TN_resid_std"]
print(m.groupby("cluster")[sel].mean().round(4).to_string())
print("ratios high(0)/low(1):", (m[m.cluster == 0][sel].mean() / m[m.cluster == 1][sel].mean()).round(2).to_dict())
print("\ncluster by basin:\n", pd.crosstab(cr.Basin, cr.cluster, normalize="index").round(2).to_string())
print("\ncluster mean coords/province:\n", cr.groupby("cluster")[["Longitude", "Latitude"]].mean().round(2).to_string())
print("\ncluster trend mean:\n", tr.merge(cr[["Site", "cluster"]], on="Site").groupby(["indicator", "cluster"]).sen_slope.mean().round(5).to_string())
