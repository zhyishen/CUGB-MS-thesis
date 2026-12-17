# -*- coding: utf-8 -*-
"""Independent audit: split the archived 372-lake trend results by raw first-observation year.

This script does not use the revised panel or the revised QC. It only uses:
  - raw Lakedata.csv (to determine each site's first year)
  - the archived data/standardized_long_dataset.csv and data/trend_matrix.csv
  - raw observed values for a few example sites
"""
import os
import numpy as np
import pandas as pd

RAW = r"C:\Users\Administrator\Nutstore\1\我的坚果云\科研相关\湖泊论文\chinalake\Lakedata.csv"
OUT = "analysis_output/audit_old_vs_new.txt"
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
INDS = ["WT", "DO", "TN", "TP"]

raw = pd.read_csv(RAW, encoding="gb18030")
raw["Month"] = raw["Month"].astype(str).str.strip().map(MONTHS)
g = raw.groupby(["Site", "Year", "Month"], as_index=False)[INDS].mean()

first_year = g.dropna(how="all", subset=INDS).groupby("Site").Year.min()
last_year = g.dropna(how="all", subset=INDS).groupby("Site").Year.max()
n_obs = g.dropna(how="all", subset=INDS).groupby("Site").size()

tm = pd.read_csv("data/trend_matrix.csv")
tm["first_year"] = tm.Site.map(first_year)
tm["last_year"] = tm.Site.map(last_year)
tm["n_obs_any"] = tm.Site.map(n_obs)
tm["group"] = np.where(tm.first_year == 2021, "first_2021",
                np.where(tm.first_year == 2016, "first_2016", "other"))

lines = []
def p(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    lines.append(s)

p("=== 1. raw time coverage ===")
p("raw records", len(raw), "dedup", len(g), "sites", g.Site.nunique())
p("first year counts", first_year.value_counts().sort_index().to_dict())
p("last year counts", last_year.value_counts().sort_index().to_dict())

p("\n=== 2. archived 372-lake MK results, split by raw first year ===")
for ind in INDS:
    p("\n", ind)
    for grp in ["first_2016", "first_2021", "other"]:
        d = tm[(tm.indicator == ind) & (tm.group == grp)]
        s = d[d.significant]
        p(f"  {grp}: n={len(d)}, significant={len(s)}, up={(s.trend=='increasing').sum()}, down={(s.trend=='decreasing').sum()}, "
          f"mean|Z|={d.MK_Z.abs().mean():.2f}, median Sen={d.sen_slope.median():.5f}")

p("\n=== 3. totals: archived 372 = first_2016 + first_2021 + other ===")
for ind in INDS:
    d = tm[tm.indicator == ind]
    p(ind, "total_sig", int(d.significant.sum()),
      "first_2016_sig", int(d[(d.group == "first_2016")].significant.sum()),
      "first_2021_sig", int(d[(d.group == "first_2021")].significant.sum()),
      "other_sig", int(d[(d.group == "other")].significant.sum()))

p("\n=== 4. example: archived panel values for late-start lakes ===")
old = pd.read_csv("data/standardized_long_dataset.csv", parse_dates=["date"])
late_sites = list(first_year[first_year == 2021].index[:3])
for site in late_sites:
    q = old[old.Site == site].sort_values("date")
    p("\n", site, "raw first year", int(first_year[site]), "raw n_obs", int(n_obs[site]))
    p("  archived panel WT 2016-01..2021-03:",
      q[(q.date >= "2016-01-01") & (q.date <= "2021-03-01")].WT.round(3).tolist()[:15], "...")
    p("  archived panel WT nunique 2016-2020:", int(q[q.Year <= 2020].WT.nunique()),
      "mean 2016-2020:", round(q[q.Year <= 2020].WT.mean(), 2),
      "mean 2021-2023:", round(q[q.Year >= 2021].WT.mean(), 2))
    p("  archived trend WT: sig", bool(tm[(tm.Site == site) & (tm.indicator == "WT")].significant.iloc[0]),
      "Z", round(float(tm[(tm.Site == site) & (tm.indicator == "WT")].MK_Z.iloc[0]), 2),
      "Sen", round(float(tm[(tm.Site == site) & (tm.indicator == "WT")].sen_slope.iloc[0]), 4))

p("\n=== 5. archived panel: early-only (first_2016) results ===")
early = tm[tm.group == "first_2016"]
for ind in INDS:
    d = early[early.indicator == ind]; s = d[d.significant]
    p(ind, "n", len(d), "sig", len(s), "up", int((s.trend == "increasing").sum()), "down", int((s.trend == "decreasing").sum()))

p("\n=== 6. strict near-complete old-panel subset (all four missing<=6, old QC) ===")
mr = pd.read_csv("data/missing_report.csv")
w = mr.pivot(index="Site", columns="indicator", values="missing_before")
strict = set(w[(w <= 6).all(axis=1)].index)
for ind in INDS:
    d = tm[(tm.indicator == ind) & (tm.Site.isin(strict))]; s = d[d.significant]
    p(ind, "n", len(d), "sig", len(s), "up", int((s.trend == "increasing").sum()), "down", int((s.trend == "decreasing").sum()))

p("\n=== 7. revised 155-lake results for comparison ===")
ntr = pd.read_csv("通用/数据/data_revised/trend_matrix.csv")
for ind in INDS:
    d = ntr[ntr.indicator == ind]; s = d[d.significant]
    p(ind, "n", len(d), "sig", len(s), "up", int((s.trend == "increasing").sum()), "down", int((s.trend == "decreasing").sum()))

open(OUT, "w", encoding="utf-8").write("\n".join(lines))
print("\nwrote", OUT)
