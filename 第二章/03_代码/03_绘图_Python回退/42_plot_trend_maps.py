# -*- coding: utf-8 -*-
"""Figures 2.5 (MK trend maps) and 2.6 (Sen slope maps) for the 155-lake sample."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import TwoSlopeNorm
import plot_utils as pu

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis_output", "legacy_python_png", "step2_trend")
os.makedirs(OUT, exist_ok=True)
INDS = ["WT", "DO", "TN", "TP"]
CN = {"WT": ("水温", "Water temperature"), "DO": ("溶解氧", "Dissolved oxygen"),
      "TN": ("总氮", "Total nitrogen"), "TP": ("总磷", "Total phosphorus")}
tr = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "trend_matrix.csv"))


def map_axes(figsize=(13.2, 12.8)):
    fig, ax = pu.base_map(figsize=figsize, lon_label=False)
    return fig, ax


def panel_title(ax, letter, ind, subtitle):
    cn, en = CN[ind]
    ax.text(0.0, 1.085, f"({letter}) {cn}（{ind}）", transform=ax.transAxes, fontsize=15, fontweight="bold")
    ax.text(0.0, 1.025, subtitle, transform=ax.transAxes, fontsize=10.5, fontweight="bold")


# ---------------- MK maps ----------------
fig, axes = plt.subplots(2, 2, figsize=(14.2, 15.6))
for j, (ax, ind) in enumerate(zip(axes.ravel(), INDS)):
    pu.draw_china(ax, lw=0.4)
    pu.set_map_axes(ax)
    pu.geo_labels(ax, fontsize=7, axis_label=False)
    pu.draw_scalebar(ax, label_fs=6.5)
    pu.draw_inset(ax)
    g = tr[tr.indicator == ind]
    x, y = pu.albers(g.Longitude.values, g.Latitude.values)
    sig = g.significant.values
    up = sig & (g.trend.values == "increasing")
    down = sig & (g.trend.values == "decreasing")
    nt = ~sig
    az = np.abs(g.MK_Z.values)
    # no trend
    ax.scatter(x[nt], y[nt], s=7, c="#cfcfcf", edgecolors="none", zorder=4)
    # significant: size by |Z| band
    for mask, marker, color in [(up, "^", "#d7301f"), (down, "v", "#2166ac")]:
        for lo, hi, size in [(1.96, 2.58, 22), (2.58, 3.29, 40), (3.29, 99, 62)]:
            m = mask & (az >= lo) & (az < hi)
            if m.any():
                ax.scatter(x[m], y[m], s=size, marker=marker, c=color, edgecolors=color, linewidths=0.4, zorder=5)
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#7f7f7f", markeredgecolor="#7f7f7f", markersize=5, label=f"no trend (n={int(nt.sum())})"),
        Line2D([0], [0], marker="^", color="none", markerfacecolor="#d7301f", markeredgecolor="#d7301f", markersize=6, label=f"increasing (sig.) (n={int(up.sum())})"),
        Line2D([0], [0], marker="v", color="none", markerfacecolor="#2166ac", markeredgecolor="#2166ac", markersize=6, label=f"decreasing (sig.) (n={int(down.sum())})"),
        Line2D([0], [0], marker="^", color="none", markerfacecolor="#9e9e9e", markeredgecolor="#9e9e9e", markersize=4.5, label="|Z| = 1.96–2.58 (P<0.05)"),
        Line2D([0], [0], marker="^", color="none", markerfacecolor="#9e9e9e", markeredgecolor="#9e9e9e", markersize=6.5, label="|Z| = 2.58–3.29 (P<0.01)"),
        Line2D([0], [0], marker="^", color="none", markerfacecolor="#9e9e9e", markeredgecolor="#9e9e9e", markersize=8.5, label="|Z| ≥ 3.29 (P<0.001)"),
    ]
    leg = ax.legend(handles=handles, loc="lower left", fontsize=7.6, framealpha=0.9, borderpad=0.5, labelspacing=0.28, handlelength=1.2, bbox_to_anchor=(0.005, 0.005))
    panel_title(ax, "abcd"[j], ind, f"Mann-Kendall trend of {CN[ind][1]} (size = significance)")
fig.subplots_adjust(left=0.03, right=0.985, top=0.93, bottom=0.015, hspace=0.19, wspace=0.06)
fig.savefig(os.path.join(OUT, "fig_mk_4in1.png"), dpi=220)
plt.close(fig)
print("saved MK")

# ---------------- Sen maps ----------------
fig, axes = plt.subplots(2, 2, figsize=(14.2, 15.6))
for j, (ax, ind) in enumerate(zip(axes.ravel(), INDS)):
    pu.draw_china(ax, lw=0.4)
    pu.set_map_axes(ax)
    pu.geo_labels(ax, fontsize=7, axis_label=False)
    pu.draw_scalebar(ax, label_fs=6.5)
    pu.draw_inset(ax)
    g = tr[tr.indicator == ind]
    x, y = pu.albers(g.Longitude.values, g.Latitude.values)
    v = g.sen_slope.values
    sig = g.significant.values
    m = np.nanmax(np.abs(v))
    cmap = plt.get_cmap("RdBu_r")
    norm = TwoSlopeNorm(vmin=-m, vcenter=0, vmax=m)
    # draw non-significant first, significant last
    order = np.argsort(sig.astype(int))
    sc = ax.scatter(x[order], y[order], c=v[order], s=24, cmap=cmap, norm=norm,
                    edgecolors=np.where(sig[order], "black", "#bbbbbb"),
                    linewidths=np.where(sig[order], 0.9, 0.35), zorder=5)
    cax = ax.inset_axes([0.035, 0.095, 0.22, 0.018])
    cb = fig.colorbar(sc, cax=cax, orientation="horizontal")
    cb.ax.tick_params(labelsize=7.5, length=2, pad=1)
    cb.set_label(f"Sen slope ({ind}/month)", fontsize=7.5, labelpad=2)
    ax.text(0.035, 0.135, "black edge = significant (P<0.05)", transform=ax.transAxes, fontsize=7.5, color="#222222")
    panel_title(ax, "abcd"[j], ind, f"Sen's slope with MK significance of {CN[ind][1]} (α = 0.05)")
fig.subplots_adjust(left=0.03, right=0.985, top=0.93, bottom=0.015, hspace=0.19, wspace=0.06)
fig.savefig(os.path.join(OUT, "fig_sen_4in1.png"), dpi=220)
plt.close(fig)
print("saved Sen")
