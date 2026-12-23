# -*- coding: utf-8 -*-
"""Explore the raw Lakedata.csv used by chapter 2.

Run with the bundled Python. The raw file is GB18030 and outside the repo; this
script only reads it and writes UTF-8 summaries under analysis_output/.
"""
import os
import sys
import numpy as np
import pandas as pd

RAW = r"C:\Users\Administrator\Nutstore\1\我的坚果云\科研相关\湖泊论文\chinalake\Lakedata.csv"
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "..", "analysis_output")
os.makedirs(OUT, exist_ok=True)

MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
INDS = ["WT", "DO", "TN", "TP"]

df = pd.read_csv(RAW, encoding="gb18030")
print("raw shape", df.shape)
df["Month"] = df["Month"].astype(str).str.strip().map(MONTHS)
df["date"] = pd.to_datetime(dict(year=df.Year, month=df.Month, day=1))
print("month map missing", int(df.Month.isna().sum()))

# deduplicate to (Site, Year, Month) arithmetic mean
g = df.groupby(["Site", "Year", "Month"])[INDS].mean()
print("dedup rows", len(g), "sites", df.Site.nunique())
print("dedup observed cells", g.notna().sum().to_dict(),
      "missing of 372x96x4", int(372 * 96 * 4 - g.notna().sum().sum()))

# per-indicator first/last observation years
for ind in INDS:
    sub = df.dropna(subset=[ind]).groupby("Site").date.agg(["count", "min", "max"])
    print("\n", ind, "sites observed", len(sub), "mean count", round(sub["count"].mean(), 1),
          "median", sub["count"].median())
    print("  first-year", sub["min"].dt.year.value_counts().sort_index().to_dict())
    print("  last-year", sub["max"].dt.year.value_counts().sort_index().to_dict())

# any-indicator observed status per site/month
g2 = g.reset_index()
g2["any"] = g2[INDS].notna().any(axis=1)
obs = g2[g2["any"]].groupby("Site").agg(first_year=("Year", "min"), last_year=("Year", "max"),
                                      n_months=("Year", "size"))
print("\nany-observed sites", len(obs))
print("first-year", obs.first_year.value_counts().sort_index().to_dict())
print("last-year", obs.last_year.value_counts().sort_index().to_dict())
print("sites with zero observed rows", int(df.Site.nunique() - len(obs)))
print("WT count quantiles", df.dropna(subset=["WT"]).groupby("Site").size()
      .quantile([0, .05, .1, .25, .5, .75, .9, .95, 1]).round(1).to_dict())

# duplicate counts
dups = df.groupby(["Site", "Year", "Month"]).size()
print("dup multiplicity", dups.value_counts().sort_index().to_dict())

# save site summary
obs.reset_index().to_csv(os.path.join(OUT, "raw_site_coverage.csv"), index=False, encoding="utf-8-sig")
print("\nwrote", os.path.join(OUT, "raw_site_coverage.csv"))
