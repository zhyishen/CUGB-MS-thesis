# -*- coding: utf-8 -*-
"""Coverage candidates for a defensible long-record sample."""
import numpy as np, pandas as pd
RAW = r"C:\Users\Administrator\Nutstore\1\我的坚果云\科研相关\湖泊论文\chinalake\Lakedata.csv"
MONTHS = {m: i + 1 for i, m in enumerate(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])}
INDS = ["WT","DO","TN","TP"]
df = pd.read_csv(RAW, encoding="gb18030")
df["Month"] = df["Month"].astype(str).str.strip().map(MONTHS)
g = df.groupby(["Site","Year","Month"])[INDS].mean().reset_index()
first = g.dropna(how="all", subset=INDS).groupby("Site").Year.min()
last = g.dropna(how="all", subset=INDS).groupby("Site").Year.max()
obs = g.dropna(how="all", subset=INDS).groupby("Site").size()
allmonths = g.groupby("Site").size()
# missing per indicator = months in 2016..2023 where that indicator is NaN (g has all site-month rows present? build full grid)
sites = g.Site.unique()
idx = pd.MultiIndex.from_product([sites, range(2016, 2024), range(1, 13)], names=["Site","Year","Month"])
full = g.set_index(["Site","Year","Month"]).reindex(idx).reset_index()
print("rows", len(full), "sites", full.Site.nunique(), "missing cells", int(full[INDS].isna().sum().sum()))
miss = full.groupby("Site")[INDS].apply(lambda x: x.isna().sum())
print("per-indicator missing stats:")
print(miss.describe().round(1).to_string())
for cond_name, mask in [
    ("first2016_last2023", (first == 2016) & (last == 2023)),
    ("first2016", first == 2016),
]:
    s = mask[mask].index
    m = miss.loc[s]
    print("\n", cond_name, "lakes", len(s))
    for th in [0, 3, 6, 12, 18, 24, 36]:
        ok = (m <= th).all(axis=1)
        print(f"   all four missing <= {th}: {ok.sum()} lakes")
    print("   mean missing per lake quantiles", m.mean(axis=1).quantile([0,.25,.5,.75,1]).round(1).to_dict())
# Which lakes are in the 161 from previous analysis and how do they compare?
mr = pd.read_csv("data/missing_report.csv"); per = mr.groupby("Site").missing_before.mean()
print("\nold missing_report per-lake <=6:", int((per<=6).sum()), "<=12:", int((per<=12).sum()))
# print candidate names not leaked; save table
out = miss.copy(); out["first_year"]=first; out["last_year"]=last
out.to_csv("analysis_output/coverage_by_lake.csv", encoding="utf-8-sig")
