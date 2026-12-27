# -*- coding: utf-8 -*-
"""Figure 2.4: monthly national-mean series with inter-lake 10-90% band (155 monitoring sites across 75 lakes)."""
import os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis_output", "legacy_python_png", "step2_trend")
os.makedirs(OUT, exist_ok=True)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

panel = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "standardized_long_dataset.csv"), parse_dates=["date"])
CN = {"WT": ("水温", "Water temperature", "°C"), "DO": ("溶解氧", "Dissolved oxygen", "mg L$^{-1}$"),
      "TN": ("总氮", "Total nitrogen", "mg L$^{-1}$"), "TP": ("总磷", "Total phosphorus", "mg L$^{-1}$")}
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
for ax, ind in zip(axes.ravel(), ["WT", "DO", "TN", "TP"]):
    g = panel.groupby("date")[ind]
    mean = g.mean(); q10 = g.quantile(0.10); q90 = g.quantile(0.90)
    x = np.arange(len(mean))
    ax.fill_between(mean.index, q10.values, q90.values, color="#9ecae1", alpha=0.55, label="Inter-lake 10–90% range")
    ax.plot(mean.index, q10.values, color="#6baed6", lw=0.6)
    ax.plot(mean.index, q90.values, color="#6baed6", lw=0.6)
    ax.plot(mean.index, mean.values, color="#08519c", lw=1.8, label="National mean")
    slope, intercept = np.polyfit(x, mean.values, 1)
    ax.plot(mean.index, intercept + slope * x, color="#cb181d", lw=1.5, ls="--",
            label=f"Trend {slope*12:+.4f} {CN[ind][2]}/yr")
    cn, en, unit = CN[ind]
    ax.text(0.0, 1.125, f"({chr(97 + ['WT','DO','TN','TP'].index(ind))}) {cn}（{ind}）", transform=ax.transAxes, fontsize=15.5, fontweight="bold")
    ax.text(0.0, 1.045, f"Monthly series of {en}, 2016–2023 (155 monitoring sites across 75 lakes)", transform=ax.transAxes, fontsize=10.5, fontweight="bold")
    ax.set_ylabel(f"{en} ({unit})", fontsize=10)
    ax.set_xlabel("Month", fontsize=10)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid(alpha=0.25)
    ax.legend(loc="lower left", fontsize=8.2, framealpha=0.9)
    ax.tick_params(labelsize=9)
fig.subplots_adjust(left=0.07, right=0.985, top=0.905, bottom=0.075, hspace=0.52, wspace=0.17)
fig.savefig(os.path.join(OUT, "fig_ts_4in1.png"), dpi=220, bbox_inches="tight")
plt.close(fig)
print("saved")
