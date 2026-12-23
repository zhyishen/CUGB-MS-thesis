# -*- coding: utf-8 -*-
"""Figure 2.3: missing-value distribution and revised monthly anomaly rate."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import data_utils as du

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis_output", "legacy_python_png", "step1_preprocess")
os.makedirs(OUT, exist_ok=True)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

g = du.full_grid()
missing_by_lake = g.groupby("Site")[du.INDS].apply(lambda x: x.isna().sum())
ol = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "outliers_log.csv"), parse_dates=["date"])
sites = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "sample_sites.csv")).Site.tolist()
g2 = g[g.Site.isin(sites)].copy()
obs = g2.melt(id_vars=["date"], value_vars=du.INDS, var_name="indicator", value_name="v").dropna(subset=["v"])
denom = obs.groupby("date").size()
flags = ol[ol.kind != "physical"].groupby(["date", "indicator"]).size().unstack(fill_value=0)
rate_all = ol.groupby("date").size() / denom.reindex(flags.index)

fig, axes = plt.subplots(1, 2, figsize=(15, 4.8), gridspec_kw={"width_ratios": [1, 1.05]})
ax = axes[0]
colors = {"WT": "#f4a582", "DO": "#92c5de", "TN": "#a6dba0", "TP": "#cab2d6"}
bins = np.arange(0, 100, 4)
for ind in du.INDS:
    ax.hist(missing_by_lake[ind], bins=bins, alpha=0.55, label={"WT": "Water temperature", "DO": "Dissolved oxygen", "TN": "Total nitrogen", "TP": "Total phosphorus"}[ind], color=colors[ind], edgecolor="none")
ax.set_xlabel("Missing months per lake (of 96)")
ax.set_ylabel("Number of lakes")
ax.set_title("(a) Missing values before repair (372 lakes)")
ax.legend(loc="upper right", fontsize=9, framealpha=0.9)
ax.grid(alpha=0.25)

ax = axes[1]
months = pd.date_range("2016-01-01", "2023-12-01", freq="MS")
for ind in du.INDS:
    v = flags[ind].reindex(months).fillna(0) / denom.reindex(months)
    ax.plot(months, v * 100, lw=0.9, alpha=0.75, label={"WT": "WT", "DO": "DO", "TN": "TN", "TP": "TP"}[ind])
ax.plot(months, rate_all.reindex(months) * 100, color="black", lw=2.2, label="All indicators (pooled)")
ax.set_ylabel("Outlier rate (%)")
ax.set_xlabel("Month")
ax.set_title("(b) Monthly outlier detection rate (155-lake sample, seasonal-residual criterion)")
ax.legend(loc="upper right", fontsize=9, ncol=2, framealpha=0.9)
ax.grid(alpha=0.25)
ax.set_ylim(bottom=0)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_preprocess.png"), dpi=220, bbox_inches="tight")
plt.close(fig)
print("saved", os.path.join(OUT, "fig_preprocess.png"))
print("mean pooled anomaly rate %.2f%%" % (ol.shape[0] / (155 * 96 * 4 - 928) * 100))
