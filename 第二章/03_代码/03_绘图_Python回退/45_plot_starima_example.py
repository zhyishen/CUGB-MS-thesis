# -*- coding: utf-8 -*-
"""Figure 2.9: STAR(1) one-step fit examples (WT, normalized)."""
import os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis_output", "legacy_python_png", "step4_starima")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fit = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "starima_fitted.csv"), parse_dates=["date"])
w = fit[fit.indicator == "WT"]
r2 = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "starima_r2_by_lake.csv"))
r2 = r2[r2.indicator == "WT"].set_index("Site").R2_one_step
examples = [("富水水库", 8, "高拟合示例"), ("里石门水库", 6, "相对较低拟合示例")]

fig = plt.figure(figsize=(15, 6.6))
gs = fig.add_gridspec(2, 2, height_ratios=[2.6, 1], hspace=0.12, wspace=0.12)
for j, (site, miss, tag) in enumerate(examples):
    g = w[w.Site == site].sort_values("date")
    ax = fig.add_subplot(gs[0, j])
    axr = fig.add_subplot(gs[1, j], sharex=ax)
    ax.plot(g.date, g.observed, color="#2c7fb8", lw=1.8, label="观测值")
    ax.plot(g.date, g.fitted, color="#cb181d", lw=1.5, ls="--", label="一步拟合值")
    ax.fill_between(g.date, g.observed, g.fitted, color="#9ecae1", alpha=0.22)
    ax.set_title(f"{tag}：{site}（$R^2$={r2[site]:.2f}，修复前缺失 {miss} 个月）", fontsize=12.5)
    ax.set_ylabel("水温（归一化）", fontsize=10)
    ax.legend(loc="upper right", fontsize=9, ncol=2, framealpha=0.9)
    ax.tick_params(labelbottom=False, labelsize=9)
    ax.grid(alpha=0.25)
    axr.fill_between(g.date, 0, g.residual, color="#a6a6a6", alpha=0.9)
    axr.plot(g.date, np.zeros(len(g)), color="black", lw=0.8)
    axr.set_ylabel("残差", fontsize=10)
    axr.set_xlabel("年份", fontsize=10)
    axr.xaxis.set_major_locator(mdates.YearLocator())
    axr.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axr.tick_params(labelsize=9)
    axr.grid(alpha=0.25)
fig.suptitle("STAR(1)（含月份与站点固定效应）逐点位一步拟合示例（水温，归一化）", fontsize=14, fontweight="bold", y=0.98)
fig.subplots_adjust(left=0.06, right=0.985, top=0.90, bottom=0.09)
fig.savefig(os.path.join(OUT, "fig_starima_example.png"), dpi=220)
plt.close(fig)
print("saved STARIMA example")
