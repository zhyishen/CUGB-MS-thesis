# -*- coding: utf-8 -*-
"""Figure: same-scale comparison under revised models and validation designs."""
import os, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis_output", "legacy_python_png")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
INDS = ["WT", "DO", "TN", "TP"]
CN = {"WT": "水温", "DO": "溶解氧", "TN": "总氮", "TP": "总磷"}
sp = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "model_compare_spatial.csv"))
tp = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "model_compare_temporal.csv"))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 6.5), gridspec_kw={"width_ratios": [1.25, 1]})
mods = ["OLS", "GWR", "MGWR"]
cols = {"OLS": "#9e9e9e", "GWR": "#4292c6", "MGWR": "#08306b"}
for i, ind in enumerate(INDS):
    for j, mname in enumerate(mods):
        r = sp[(sp.indicator == ind) & (sp.model == mname)].iloc[0]
        x = i + (j - 1) * 0.24
        a1.plot([x, x], [r.R2, r.test_R2], color=cols[mname], lw=0.8, alpha=0.6, zorder=1)
        a1.scatter([x], [r.R2], s=48, color=cols[mname], zorder=3, edgecolors="none")
        a1.scatter([x], [r.test_R2], s=48, marker="^", color=cols[mname], zorder=3, edgecolors="none")
        a1.text(x, r.R2 + 0.04, f"{r.R2:.2f}", ha="center", va="bottom", fontsize=7, color=cols[mname])
        yy = r.test_R2 - 0.055 if r.test_R2 >= 0 else r.test_R2 + 0.055
        va = "top" if r.test_R2 >= 0 else "bottom"
        a1.text(x, yy, f"{r.test_R2:.2f}", ha="center", va=va, fontsize=7, color=cols[mname])
a1.axhline(0, color="#333333", lw=0.8)
a1.set_xticks(range(4)); a1.set_xticklabels([CN[i] for i in INDS], fontsize=12)
a1.set_ylabel("$R^2$", fontsize=13)
a1.set_title("(a) 空间趋势模型：样本内拟合与空间分块交叉验证 $R^2$", fontsize=14)
a1.set_xlim(-0.55, 3.55); a1.set_ylim(-1.08, 1.05)
a1.grid(axis="y", alpha=0.25)
h = [Line2D([0], [0], marker="s", color="none", markerfacecolor=cols[m], markeredgecolor="none", markersize=10, label=m) for m in mods]
h += [Line2D([0], [0], marker="o", color="none", markerfacecolor="#777777", markeredgecolor="none", markersize=8, label="全样本拟合 $R^2$"),
      Line2D([0], [0], marker="^", color="none", markerfacecolor="#777777", markeredgecolor="none", markersize=8, label="空间分块验证（8块×3次）")]
a1.legend(handles=h, loc="lower left", fontsize=8.8, ncol=2, framealpha=0.92, columnspacing=0.8, handletextpad=0.4)

for i, ind in enumerate(INDS):
    ar = tp[(tp.indicator == ind) & (tp.model == "AR(1)")].iloc[0]
    st = tp[(tp.indicator == ind) & (tp.model == "STARIMA")].iloc[0]
    ya, ys = ar.median_lake_R2, st.median_lake_R2
    a2.annotate("", xy=(i + 0.12, ys), xytext=(i - 0.06, ya),
                arrowprops=dict(arrowstyle="->", color="#555555", lw=1.3))
    a2.scatter([i - 0.06], [ya], s=90, color="#fdae6b", edgecolors="#b35806", linewidths=0.6, zorder=4)
    a2.scatter([i + 0.12], [ys], s=90, color="#a50f15", edgecolors="#67000d", linewidths=0.6, zorder=4)
    a2.text(i - 0.06, ya - 0.055, f"{ya:.3f}", ha="center", va="top", fontsize=8.5, color="#8c510a")
    a2.text(i + 0.12, ys + 0.04, f"{ys:.3f}", ha="center", va="bottom", fontsize=8.5, color="#a50f15")
    delta = ys - ya
    dlabel = "Δ≈0.000" if abs(delta) < 0.0005 else f"Δ={delta:+.3f}"
    a2.text(i + 0.03, max(ya, ys) + 0.105, dlabel, ha="center", va="bottom", fontsize=8.5, color="#238b45" if delta >= 0 else "#b2182b")
a2.set_xticks(range(4)); a2.set_xticklabels([CN[i] for i in INDS], fontsize=12)
a2.set_ylabel("逐点位组内 $R^2$ 中位数", fontsize=13)
a2.set_title("(b) 时序模型：逐点位一步拟合 $R^2$ 中位数（含固定效应）", fontsize=14)
a2.set_ylim(-0.08, 1.08); a2.set_xlim(-0.45, 3.45)
a2.grid(axis="y", alpha=0.25)
h2 = [Line2D([0], [0], marker="o", color="none", markerfacecolor="#fdae6b", markeredgecolor="#b35806", markersize=10, label="AR(1)"),
      Line2D([0], [0], marker="o", color="none", markerfacecolor="#a50f15", markeredgecolor="#67000d", markersize=10, label="STAR(1)")]
a2.legend(handles=h2, loc="upper right", fontsize=10, framealpha=0.9)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig_model_cmp_v2.png"), dpi=220)
plt.close(fig)
print("saved model comparison")
