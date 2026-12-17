# -*- coding: utf-8 -*-
"""Check the old QC flags (data/outliers_log.csv) against seasonality in raw data."""
import os
import numpy as np
import pandas as pd

RAW = r"C:\Users\Administrator\Nutstore\1\我的坚果云\科研相关\湖泊论文\chinalake\Lakedata.csv"
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "..", "analysis_output")
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
INDS = ["WT", "DO", "TN", "TP"]

df = pd.read_csv(RAW, encoding="gb18030")
df["Month"] = df["Month"].astype(str).str.strip().map(MONTHS)
df["date"] = pd.to_datetime(dict(year=df.Year, month=df.Month, day=1))
g = df.groupby(["Site", "Year", "Month"])[INDS].mean().reset_index()
g["date"] = pd.to_datetime(dict(year=g.Year, month=g.Month, day=1))

ol = pd.read_csv("data/outliers_log.csv", parse_dates=["date"])
print("outliers", len(ol), "by indicator", ol.indicator.value_counts().to_dict())
print("flag composition:", ol.groupby(["flag_3sigma", "flag_isoforest"]).size().to_dict())
ol["Year"] = ol.date.dt.year
ol["Month"] = ol.date.dt.month
# observed cells per calendar month (after dedup) for a proper rate
obs_by_month = g.melt(id_vars=["Site", "Year", "Month", "date"], value_vars=INDS,
                      var_name="indicator", value_name="value").dropna(subset=["value"]).groupby("Month").size()
rate = ol.groupby("Month").size() / obs_by_month
print("\nflag rate by calendar month (of observed cells):")
print(rate.round(3).to_string())
print("\nflag rate by year:")
obs_by_year = g.melt(id_vars=["Site", "Year", "Month", "date"], value_vars=INDS,
                     var_name="indicator", value_name="value").dropna(subset=["value"]).groupby("Year").size()
print((ol.groupby("Year").size() / obs_by_year).round(3).to_string())

# How extreme are the flagged values relative to their own calendar month?
long = g.melt(id_vars=["Site", "Year", "Month", "date"], value_vars=INDS, var_name="indicator", value_name="value")
long = long.dropna(subset=["value"])
olx = ol.merge(long, on=["Site", "Year", "Month", "date", "indicator"], how="left", suffixes=("_flag", "_dedup"))
print("\nmatched flagged values", olx.value.notna().sum(), "of", len(ol))
# per site-indicator-month z-score relative to that calendar month
stats = long.groupby(["Site", "indicator", "Month"]).value.agg(["mean", "std", "count"]).reset_index()
olx = olx.merge(stats, on=["Site", "indicator", "Month"], how="left")
olx["z_seasonal"] = (olx["value"] - olx["mean"]) / olx["std"]
print("\nSeasonal z of flagged 3sigma values:")
for ind in INDS:
    q = olx[olx.indicator == ind]
    print(ind, "n", len(q), "median |z_seasonal|", round(q.z_seasonal.abs().median(), 2),
          "share |z|<2", round((q.z_seasonal.abs() < 2).mean(), 3),
          "share |z|<1", round((q.z_seasonal.abs() < 1).mean(), 3))
print("\nFlagged values by indicator and month (counts):")
print(ol.pivot_table(index="indicator", columns="Month", values="value_raw", aggfunc="count", fill_value=0).to_string())
print("\nExample WT flagged in summer:")
q = ol[(ol.indicator == "WT") & (ol.date.dt.month.isin([7, 8]))].head(8)
print(q[["Site", "date", "value_raw", "z_score", "flag_3sigma", "flag_isoforest"]].to_string(index=False))
