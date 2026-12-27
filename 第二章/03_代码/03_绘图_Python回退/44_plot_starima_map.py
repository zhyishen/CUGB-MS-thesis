# -*- coding: utf-8 -*-
"""Figure 2.8: STAR(1) per-lake one-step R2 maps + histograms (155 monitoring sites across 75 lakes)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import plot_utils as pu

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis_output", "legacy_python_png", "step4_starima")
os.makedirs(OUT, exist_ok=True)
INDS = ["WT", "DO", "TN", "TP"]
CN = {"WT": ("水温", "Water temperature"), "DO": ("溶解氧", "Dissolved oxygen"),
      "TN": ("总氮", "Total nitrogen"), "TP": ("总磷", "Total phosphorus")}
r2 = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "starima_r2_by_lake.csv"))
tr = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "trend_matrix.csv"))
coords = tr[tr.indicator == "WT"][["Site", "Longitude", "Latitude"]]

bins = [-np.inf, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0001]
labels = ["<0", "0.0–0.2", "0.2–0.4", "0.4–0.6", "0.6–0.8", "0.8–1.0"]
colors = ["#bdbdbd", "#cb181d", "#fd8d3c", "#fee08b", "#a6d96a", "#2ca25f"]

fig = plt.figure(figsize=(18.5, 15.2))
gs = fig.add_gridspec(2, 4, width_ratios=[1, 0.52, 1, 0.52], wspace=0.16, hspace=0.27)
for j, ind in enumerate(INDS):
    row, col = j // 2, (j % 2) * 2
    ax = fig.add_subplot(gs[row, col])
    hax = fig.add_subplot(gs[row, col + 1])
    pu.draw_china(ax, lw=0.4); pu.set_map_axes(ax); pu.geo_labels(ax, fontsize=6.5, axis_label=False)
    pu.draw_scalebar(ax, label_fs=6); pu.draw_inset(ax)
    g = r2[r2.indicator == ind].merge(coords, on="Site")
    v = g.R2_one_step.values
    x, y = pu.albers(g.Longitude.values, g.Latitude.values)
    idx = np.digitize(v, bins) - 1
    idx = np.clip(idx, 0, len(labels) - 1)
    for k in range(len(labels)):
        m = idx == k
        if m.any():
            ax.scatter(x[m], y[m], s=23, c=colors[k], edgecolors="#444444", linewidths=0.35, zorder=5)
    med = float(np.median(v)); neg = int((v < 0).sum())
    ax.text(0.0, 1.087, f"({'abcd'[j]}) {CN[ind][0]}（{ind}）", transform=ax.transAxes, fontsize=15, fontweight="bold")
    ax.text(0.0, 1.028, f"STAR(1) with month+lake FE: {CN[ind][1]}\n(per-lake one-step R², median={med:.2f}; gray = R²<0, n={neg})", transform=ax.transAxes, fontsize=9.5, fontweight="bold", va="bottom")
    counts = [int((idx == k).sum()) for k in range(len(labels))]
    ypos = np.arange(len(labels))
    hax.barh(ypos, counts, color=colors, edgecolor="#555555", linewidth=0.4, height=0.78)
    for k, c in enumerate(counts):
        hax.text(c + max(counts) * 0.015, k, str(c), va="center", fontsize=8.5)
    hax.set_yticks(ypos); hax.set_yticklabels(labels, fontsize=8.5)
    hax.set_xlim(0, max(counts) * 1.18 if max(counts) > 0 else 1)
    hax.set_title("per-lake R² bins", fontsize=10)
    hax.set_xlabel("No. of lakes", fontsize=8.5)
    hax.tick_params(axis="x", labelsize=8)
    hax.grid(axis="x", alpha=0.25)
    for sp in ["top", "right"]:
        hax.spines[sp].set_visible(False)
fig.subplots_adjust(left=0.03, right=0.985, top=0.92, bottom=0.04)
fig.savefig(os.path.join(OUT, "fig_starima_4in1.png"), dpi=200)
plt.close(fig)
print("saved STARIMA map")
