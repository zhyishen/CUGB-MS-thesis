# -*- coding: utf-8 -*-
"""Figure 2.7: MGWR local baseline-mean coefficients (155-lake sample)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
import plot_utils as pu

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis_output", "legacy_python_png", "step3_mgwr")
os.makedirs(OUT, exist_ok=True)
INDS = ["WT", "DO", "TN", "TP"]
CN = {"WT": ("水温", "Water temperature"), "DO": ("溶解氧", "Dissolved oxygen"),
      "TN": ("总氮", "Total nitrogen"), "TP": ("总磷", "Total phosphorus")}
mt = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "mgwr_tvalues.csv"))

fig, axes = plt.subplots(2, 2, figsize=(14.2, 15.6))
for j, (ax, ind) in enumerate(zip(axes.ravel(), INDS)):
    pu.draw_china(ax, lw=0.4); pu.set_map_axes(ax); pu.geo_labels(ax, fontsize=7, axis_label=False)
    pu.draw_scalebar(ax, label_fs=6.5); pu.draw_inset(ax)
    g = mt[mt.indicator == ind]
    x, y = pu.albers(g.Longitude.values, g.Latitude.values)
    v = g.local_baseline_mean_mgwr.values
    sig = g.sig_baseline_mgwr.astype(bool).values
    ax.scatter(x[~sig], y[~sig], s=7, c="#c8c8c8", edgecolors="none", zorder=4)
    nsig = int(sig.sum())
    if nsig > 0:
        m = np.nanmax(np.abs(v[sig]))
        norm = TwoSlopeNorm(vmin=-m, vcenter=0, vmax=m)
        sc = ax.scatter(x[sig], y[sig], c=v[sig], s=23, cmap="RdBu_r", norm=norm,
                        edgecolors="#333333", linewidths=0.35, zorder=5)
        cax = ax.inset_axes([0.035, 0.10, 0.22, 0.018])
        cb = fig.colorbar(sc, cax=cax, orientation="horizontal")
        cb.ax.tick_params(labelsize=7, length=2, pad=1)
        fmt = "{:.4f}" if ind in ("TN",) else ("{:.4f}" if ind == "TP" else "{:.4f}")
        cb.set_label("local coefficient", fontsize=7.5, labelpad=2)
        # add min/max text near colorbar
        ax.text(0.035, 0.145, f"range: {v[sig].min():.2e} to {v[sig].max():.2e}", transform=ax.transAxes, fontsize=7, color="#333333")
    else:
        ax.text(0.035, 0.12, "no local coefficient survives FDR q<0.05", transform=ax.transAxes, fontsize=8.5, color="#333333")
    handles = [Line2D([0], [0], marker="o", color="none", markerfacecolor="#bdbdbd", markeredgecolor="none", markersize=4.5, label=f"not significant (FDR q≥0.05, n={155-nsig})")]
    if nsig > 0:
        handles.insert(0, Line2D([0], [0], marker="o", color="none", markerfacecolor="#6baed6", markeredgecolor="#333333", markeredgewidth=0.5, markersize=5.5, label=f"FDR significant (q<0.05, n={nsig})"))
    ax.legend(handles=handles, loc="lower left", fontsize=7.6, framealpha=0.9, bbox_to_anchor=(0.005, 0.005), borderpad=0.5)
    ax.text(0.0, 1.085, f"({'abcd'[j]}) {CN[ind][0]}（{ind}）", transform=ax.transAxes, fontsize=15, fontweight="bold")
    ax.text(0.0, 1.025, f"MGWR baseline-mean coefficient — {CN[ind][1]} (FDR sig. n={nsig}; gray n={155-nsig})", transform=ax.transAxes, fontsize=10.2, fontweight="bold")
fig.subplots_adjust(left=0.03, right=0.985, top=0.93, bottom=0.015, hspace=0.19, wspace=0.06)
fig.savefig(os.path.join(OUT, "fig_mgwr_4in1.png"), dpi=220)
plt.close(fig)
print("saved MGWR map")
