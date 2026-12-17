# -*- coding: utf-8 -*-
"""Spatial-pattern facts for rewriting the results sections."""
import pandas as pd, numpy as np
tr = pd.read_csv("通用/数据/data_revised/trend_matrix.csv")
mt = pd.read_csv("通用/数据/data_revised/mgwr_tvalues.csv")
r2 = pd.read_csv("通用/数据/data_revised/starima_r2_by_lake.csv")
cr = pd.read_csv("通用/数据/data_revised/cluster_results.csv")
cf = pd.read_csv("通用/数据/data_revised/cluster_features.csv")
INDS = ["WT", "DO", "TN", "TP"]
for ind in INDS:
    g = tr[tr.indicator == ind]
    s = g[g.significant]
    print("\n===", ind, "significant trends by basin (up/down), total")
    t = s.groupby(["Basin", "trend"]).size().unstack(fill_value=0)
    tot = g.groupby("Basin").size()
    out = t.copy(); out["n"] = tot; out["share"] = (t.sum(axis=1) / tot).round(2)
    print(out.sort_values("n", ascending=False).to_string())
    print("top provinces sig:")
    print(s.groupby(["Province", "trend"]).size().unstack(fill_value=0).assign(n=s.Province.value_counts()).sort_values("n", ascending=False).head(10).to_string())
    print("basin mean sen:", g.groupby("Basin").sen_slope.mean().round(5).sort_values().to_dict())
print("\n=== MGWR sig by basin / coefficient sign ===")
for ind in INDS:
    g = mt[mt.indicator == ind].merge(tr[tr.indicator == ind][["Site", "Basin", "Province"]], on="Site")
    s = g[g.sig_baseline_mgwr]
    print("\n", ind, "sig n", len(s), "mean coef", round(g.local_baseline_mean_mgwr.mean(), 6),
          "corr coef vs baseline", round(g.local_baseline_mean_mgwr.corr(g.sen_slope), 3))
    if len(s):
        print(s.groupby("Basin").agg(n=("Site", "size"), neg=("local_baseline_mean_mgwr", lambda x: (x < 0).sum()),
                                     pos=("local_baseline_mean_mgwr", lambda x: (x > 0).sum()),
                                     mean=("local_baseline_mean_mgwr", "mean")).round(5).to_string())
print("\n=== STARIMA R2 by basin and corr with lon/lat ===")
for ind in INDS:
    g = r2[r2.indicator == ind].merge(tr[tr.indicator == "WT"][["Site", "Longitude", "Latitude", "Basin"]], on="Site")
    print(ind, "corr lon", round(g.R2_one_step.corr(g.Longitude), 2), "lat", round(g.R2_one_step.corr(g.Latitude), 2))
    print(g.groupby("Basin").R2_one_step.agg(["median", "mean", "count"]).round(3).sort_values("median", ascending=False).head(6).to_string())
print("\n=== cluster normalized Sen slopes ===")
m = cf.merge(cr[["Site", "cluster"]], on="Site")
cols = ["WT_sen_norm", "DO_sen_norm", "TN_sen_norm", "TP_sen_norm", "WT_annual_amp", "DO_annual_amp", "TN_annual_amp", "TP_annual_amp"]
print(m.groupby("cluster")[cols].mean().round(4).to_string())
print("\ncluster province counts")
print(pd.crosstab(cr.Province, cr.cluster).assign(n=cr.Province.value_counts()).sort_values("n", ascending=False).head(15).to_string())
