# -*- coding: utf-8 -*-
"""Coverage / threshold sensitivity audit for the 155-lake selection (all 372 sites, raw grid)."""
import pandas as pd, numpy as np
RAW = r"C:\Users\Administrator\Nutstore\1\我的坚果云\科研相关\湖泊论文\chinalake\Lakedata.csv"
M = {m: i + 1 for i, m in enumerate(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])}
INDS = ["WT","DO","TN","TP"]
raw = pd.read_csv(RAW, encoding="gb18030")
raw["Month"] = raw.Month.astype(str).str.strip().map(M)
g = raw.groupby(["Site","Year","Month"], as_index=False)[INDS].mean()
# coverage per site/indicator on 96-month grid
sites = sorted(g.Site.unique())
dates = pd.date_range("2016-01-01","2023-12-01",freq="MS")
mi = pd.MultiIndex.from_product([sites, dates], names=["Site","date"])
gg = g.assign(date=pd.to_datetime(dict(year=g.Year, month=g.Month, day=1))).set_index(["Site","date"])[INDS].reindex(mi)
obs = gg.notna()
miss = (~obs).groupby(level=0).sum()
ep = obs.xs(pd.Timestamp("2016-01-01"), level="date") & obs.xs(pd.Timestamp("2023-12-01"), level="date")
first = g.dropna(subset=INDS, how="all").groupby("Site").Year.min()
last = g.dropna(subset=INDS, how="all").groupby("Site").Year.max()
old = pd.read_csv("data/trend_matrix.csv")
rows=[]
for th in [6,12,18,24,36,48,60]:
    keep = set(miss.index[((miss <= th).all(axis=1)) & (ep.all(axis=1))])
    rows.append((th, len(keep), {i:int(old[(old.Site.isin(keep))&(old.indicator==i)].significant.sum()) for i in INDS},
                 {i:(int(old[(old.Site.isin(keep))&(old.indicator==i)&old.significant].trend.eq("increasing").sum()),
                      int(old[(old.Site.isin(keep))&(old.indicator==i)&old.significant].trend.eq("decreasing").sum())) for i in INDS}))
out=["=== threshold sensitivity (endpoints 2016-01 and 2023-12 observed for all four; old data/trend_matrix used) ==="]
for th,n,counts,dirs in rows:
    out.append(f"max missing per indicator <= {th:2d}: n={n:3d}; WT={counts['WT']} {dirs['WT']}, DO={counts['DO']} {dirs['DO']}, TN={counts['TN']} {dirs['TN']}, TP={counts['TP']} {dirs['TP']}")
out.append("\n=== selected 155 criteria check ===")
sel = set(miss.index[((miss <= 12).all(axis=1)) & (ep.all(axis=1))])
out.append(f"selection n={len(sel)}")
# reasons for 235 early not selected
early=set(first[first==2016].index)
out.append(f"early (first 2016) n={len(early)}, selected among early={len(early & sel)}")
notsel=sorted(early-sel)
reason_ep=0; reason_miss=0; both=0; last_years=last.reindex(notsel).value_counts().to_dict()
for s in notsel:
    a=not ep.loc[s].all(); b=(miss.loc[s]>12).any()
    if a and b: both+=1
    elif a: reason_ep+=1
    elif b: reason_miss+=1
out.append(f"early excluded n={len(notsel)}: endpoint_missing_only={reason_ep}, missing>12_only={reason_miss}, both={both}; last_year={last_years}")
# how many of these have old significant trends
for ind in INDS:
    d=old[(old.Site.isin(notsel))&(old.indicator==ind)]
    out.append(f"excluded early old significant {ind}: {int(d.significant.sum())}")
out.append("\n=== late sites (first 2021) n=136 ===")
late=set(first[first==2021].index)
out.append(f"late sites n={len(late)}; their 2016-2020 existing observations? " + str(int(gg.loc[(list(late), slice(pd.Timestamp('2016-01-01'),pd.Timestamp('2020-12-01'))), :].notna().sum().sum())))
out.append(f"cells pre-2021 in late sites = {136*60*4} = {136*60*4/142848:.1%} of 372x96x4 grid")
open("analysis_output/coverage_threshold_audit.txt","w",encoding="utf-8").write("\n".join(out))
print("\n".join(out))
