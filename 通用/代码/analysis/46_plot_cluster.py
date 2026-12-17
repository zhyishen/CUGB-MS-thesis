# -*- coding: utf-8 -*-
"""Figures 2.10-2.13: cluster map + boxplots, series, seasonal cycles and scatter."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.lines import Line2D
import plot_utils as pu

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "第二章", "图件", "_trim", "step5_cluster")
os.makedirs(OUT, exist_ok=True)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
INDS = ["WT", "DO", "TN", "TP"]
CN = {"WT": ("水温", "WT"), "DO": ("溶解氧", "DO"), "TN": ("总氮", "TN"), "TP": ("总磷", "TP")}
cr = pd.read_csv(os.path.join(ROOT, "通用", "数据", "data_revised", "cluster_results.csv"))
cf = pd.read_csv(os.path.join(ROOT, "通用", "数据", "data_revised", "cluster_features.csv"))
panel = pd.read_csv(os.path.join(ROOT, "通用", "数据", "data_revised", "standardized_long_dataset.csv"), parse_dates=["date"])
ks = pd.read_csv(os.path.join(ROOT, "通用", "数据", "data_revised", "cluster_k_selection.csv"))
sil = float(ks.loc[ks.k == 2, "silhouette_score"].iloc[0])
# cluster 0 = high volatility (94), cluster 1 = low (61)
COL = {1: "#2ca25f", 0: "#e66101"}
NAME = {1: "平稳型", 0: "高波动型"}

# ---------- Fig 2.10 map + boxplots ----------
fig = plt.figure(figsize=(18.5, 11.5))
gs = fig.add_gridspec(2, 3, width_ratios=[1.65, 0.72, 0.72], wspace=0.22, hspace=0.30, left=0.035, right=0.985, top=0.89, bottom=0.07)
ax = fig.add_subplot(gs[:, 0])
pu.draw_china(ax, lw=0.45); pu.set_map_axes(ax); pu.geo_labels(ax, fontsize=8, axis_label=True)
pu.draw_scalebar(ax, label_fs=7.5); pu.draw_inset(ax)
x, y = pu.albers(cr.Longitude.values, cr.Latitude.values)
for c in [1, 0]:
    m = cr.cluster.values == c
    ax.scatter(x[m], y[m], s=20, c=COL[c], edgecolors="white", linewidths=0.35, zorder=5)
handles = [Line2D([0], [0], marker="o", color="none", markerfacecolor=COL[c], markeredgecolor="white", markersize=7, label=f"{NAME[c]}（{(cr.cluster == c).sum()} 湖）") for c in [1, 0]]
ax.legend(handles=handles, loc="lower left", fontsize=10, framealpha=0.9, borderpad=0.6, bbox_to_anchor=(0.01, 0.01))
ax.set_title("两类湖泊的空间分布", loc="left", fontsize=15, fontweight="bold", pad=52)

fig.text(0.70, 0.95, "两类湖泊的特征对比（箱线图，剔除离群点显示）", ha="center", fontsize=14, fontweight="bold")
features = [("WT_annual_amp", "水温年振幅"), ("DO_diff_std", "DO 月际波动"), ("TN_diff_std", "TN 月际波动"), ("TP_resid_std", "TP 波动强度")]
m = cf.merge(cr[["Site", "cluster"]], on="Site")
for k, (col, title) in enumerate(features):
    hax = fig.add_subplot(gs[k // 2, 1 + k % 2])
    data = [m[m.cluster == c][col].values for c in [1, 0]]
    bp = hax.boxplot(data, patch_artist=True, widths=0.55, showfliers=False,
                     medianprops=dict(color="black", lw=1.2), whiskerprops=dict(color="#444444"), capprops=dict(color="#444444"),
                     boxprops=dict(linewidth=0.8))
    for patch, c in zip(bp["boxes"], [1, 0]):
        patch.set_facecolor(COL[c]); patch.set_alpha(0.92); patch.set_edgecolor("#333333")
    hax.set_xticklabels([f"{NAME[1]}", f"{NAME[0]}"], fontsize=10)
    hax.set_title(title, fontsize=11)
    hax.grid(axis="y", alpha=0.25)
    hax.tick_params(labelsize=8.5)
    for sp in ["top", "right"]:
        hax.spines[sp].set_visible(False)
fig.savefig(os.path.join(OUT, "fig_cluster_mapbox.png"), dpi=220)
plt.close(fig)
print("saved cluster mapbox")

# ---------- Fig 2.11 series ----------
fig, axes = plt.subplots(4, 2, figsize=(11.5, 13.5), sharex=True, sharey="row")
for i, ind in enumerate(INDS):
    for j, c in enumerate([1, 0]):
        a = axes[i, j]
        sites = cr[cr.cluster == c].Site.tolist()
        g = panel[panel.Site.isin(sites)]
        for site, q in g.groupby("Site"):
            q = q.sort_values("date")
            a.plot(q.date, q[ind + "_norm"], color=COL[c], lw=0.35, alpha=0.16)
        mean = g.groupby("date")[ind + "_norm"].mean()
        a.plot(mean.index, mean.values, color="black", lw=1.8)
        if i == 0:
            a.set_title(f"{NAME[c]}（n={len(sites)}）", fontsize=13)
        if j == 0:
            a.set_ylabel(f"{CN[ind][1]}（归一化）", fontsize=10)
        a.grid(alpha=0.2)
        a.xaxis.set_major_locator(mdates.YearLocator())
        a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        a.tick_params(labelsize=8)
        a.set_ylim(-0.05, 1.05)
fig.suptitle("两类演变模式湖泊的逐月水质序列（细线：各湖；粗黑线：组内均值）", fontsize=14, fontweight="bold", y=0.995)
fig.tight_layout(rect=[0, 0, 1, 0.985])
fig.savefig(os.path.join(OUT, "fig_cluster_series.png"), dpi=180)
plt.close(fig)
print("saved cluster series")

# ---------- Fig 2.12 seasonal ----------
fig, axes = plt.subplots(4, 2, figsize=(11.5, 13.5), sharey="row")
months = np.arange(1, 13)
for i, ind in enumerate(INDS):
    for j, c in enumerate([1, 0]):
        a = axes[i, j]
        sites = cr[cr.cluster == c].Site.tolist()
        g = panel[panel.Site.isin(sites)]
        mm = g.groupby(["Site", "Month"])[ind + "_norm"].mean().reset_index()
        stats = mm.groupby("Month")[ind + "_norm"].agg(["mean", "std"]).reindex(months)
        a.fill_between(months, stats["mean"] - stats["std"], stats["mean"] + stats["std"], color=COL[c], alpha=0.22)
        a.plot(months, stats["mean"], color=COL[c], lw=1.6, marker="o", ms=3)
        if i == 0:
            a.set_title(f"{NAME[c]}（n={len(sites)}）", fontsize=13)
        if j == 0:
            a.set_ylabel(f"{CN[ind][1]}（归一化）", fontsize=10)
        if i == 3:
            a.set_xlabel("月份", fontsize=9)
        a.set_xticks(range(1, 13)); a.grid(alpha=0.2); a.tick_params(labelsize=8)
fig.suptitle("两类演变模式湖泊的季节气候态（组内均值 ± 标准差）", fontsize=14, fontweight="bold", y=0.995)
fig.tight_layout(rect=[0, 0, 1, 0.985])
fig.savefig(os.path.join(OUT, "fig_cluster_seasonal.png"), dpi=180)
plt.close(fig)
print("saved cluster seasonal")

# ---------- Fig 2.13 scatter ----------
fig, ax = plt.subplots(figsize=(8.2, 6.6))
xx = "WT_annual_amp"; yy = "TP_resid_std"
for c in [1, 0]:
    q = m[m.cluster == c]
    ax.scatter(q[xx], q[yy], s=34, color=COL[c], alpha=0.8, edgecolors="white", linewidths=0.4, label=f"{NAME[c]}（n={len(q)}）")
    ax.scatter([q[xx].mean()], [q[yy].mean()], s=130, marker="*", color="black", edgecolors="white", linewidths=0.8, zorder=6)
ax.set_xlabel("水温年周期振幅（归一化）", fontsize=11)
ax.set_ylabel("TP 波动强度（去趋势残差标准差，归一化）", fontsize=11)
ax.set_title("聚类特征空间中的两类湖泊", fontsize=13)
ax.grid(alpha=0.25)
ax.legend(fontsize=10, framealpha=0.9)
ax.text(0.98, 0.04, f"k=2，轮廓系数={sil:.3f}\n黑色星号：簇均值", transform=ax.transAxes, ha="right", fontsize=9.5, color="#333333")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_cluster_scatter.png"), dpi=220)
plt.close(fig)
print("saved cluster scatter")
