# -*- coding: utf-8 -*-
"""Figure 2.2: all 372 monitoring sites, highlighting the 155-lake analysis sample."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import plot_utils as pu
import data_utils as du

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "analysis_output", "legacy_python_png")
raw = du.load_raw()
allmeta = raw.groupby("Site")[["Longitude", "Latitude"]].first().reset_index()
sample = pd.read_csv(os.path.join(ROOT, "第二章", "02_数据", "分析结果", "sample_sites.csv"))
allmeta["sample"] = allmeta.Site.isin(sample.Site)
print("all", len(allmeta), "sample", allmeta["sample"].sum())
fig, ax = pu.base_map(figsize=(10.5, 9.2), lon_label=True, scalebar=False)
pu.draw_scalebar(ax, label_fs=8.5, y_frac=0.165)
x, y = pu.albers(allmeta.Longitude.values, allmeta.Latitude.values)
ax.scatter(x[~allmeta["sample"]], y[~allmeta["sample"]], s=11, c="#bdbdbd", edgecolors="none", zorder=4, label="Excluded monitoring sites (n=217)")
ax.scatter(x[allmeta["sample"]], y[allmeta["sample"]], s=14, c="#1f78b4", edgecolors="none", zorder=5, label="Long-record analysis lakes (n=155)")
ax.legend(loc="lower left", fontsize=9.5, framealpha=0.95, markerscale=1.6)
ax.set_title("Spatial distribution of the 372 monitoring sites, China", loc="left", fontsize=15, fontweight="bold", pad=46)
fig.subplots_adjust(top=0.88)
fig.savefig(os.path.join(OUT, "fig_sites.png"), dpi=220)
plt.close(fig)
print("saved sites")
