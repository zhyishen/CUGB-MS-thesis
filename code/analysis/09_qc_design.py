# -*- coding: utf-8 -*-
"""Explore a season-aware QC and gap structure on the long-record candidate sample."""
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

obs_any = full[INDS].notna().any(axis=1)
first = full[obs_any].groupby("Site").Year.min(); last = full[obs_any].groupby("Site").Year.max()
miss = full.groupby("Site")[INDS].apply(lambda x: x.isna().sum())
sel = ((first == 2016) & (last == 2023)).reindex(miss.index, fill_value=False)
for th in [0, 6, 12, 24]:
    sel2 = sel & (miss <= th).all(axis=1)
    print("first2016 last2023 missing<=%d: %d sites" % (th, sel2.sum()))

# use threshold 24 for exploration
mask = (sel & (miss <= 24).all(axis=1)).values
keep_sites = miss.index[mask]
sub = full[full.Site.isin(keep_sites)].copy()
print("sample", sub.Site.nunique())
# longest consecutive missing run per site-indicator
def maxgap(x):
    a = x.isna().values
    best = cur = 0
    for v in a:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best
for ind in INDS:
    mg = sub.groupby("Site")[ind].apply(maxgap)
    print(ind, "max gap quantiles", mg.quantile([0,.5,.9,.95,1]).to_dict(), "sites gap>6:", int((mg>6).sum()), ">12:", int((mg>12).sum()))

# physical range violations
bounds = {"WT": (-2, 45), "DO": (0, 30), "TN": (0, 100), "TP": (0, 10)}
for ind in INDS:
    v = sub[ind]; lo, hi = bounds[ind]
    bad = v.notna() & ((v < lo) | (v > hi))
    print(ind, "physical range violations", int(bad.sum()), "min", v.min(), "max", v.max())

# seasonal residual outlier rates (per site-indicator; month median/MAD over years)
for th in [3.0, 3.5, 4.0, 4.5]:
    tot = 0; flagged = 0; byind = {}
    for ind in INDS:
        cnt = 0
        for site, q in sub.groupby("Site"):
            v = q[ind]
            if v.notna().sum() < 12: continue
            med = q.groupby("Month")[ind].transform("median")
            r = v - med
            mad = (r - r.median()).abs().median() * 1.4826
            if mad == 0 or np.isnan(mad):
                mad = r.std(ddof=1)
            if mad == 0 or np.isnan(mad): continue
            ok = r.notna()
            tot += ok.sum()
            cnt += int((ok & (r.abs() > th * mad)).sum())
        byind[ind] = cnt
    print("seasonal threshold %.1f flags %d (of %d observed), by ind %s" % (th, sum(byind.values()), tot, byind))

# constant / zero-variance series in sample
for ind in INDS:
    nun = sub.groupby("Site")[ind].nunique()
    print(ind, "constant series sites", int((nun == 1).sum()), "zero variance names", list(nun[nun==1].index[:10]))
