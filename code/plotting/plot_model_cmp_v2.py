# -*- coding: utf-8 -*-
"""图2.29 模型同标尺对比 v2：哑铃图（样本内 vs 样本外）。
(a) 空间趋势模型：OLS/GWR/MGWR，圆点=样本内 R2，三角=测试 R2
(b) 时序模型：AR(1)/STARIMA 逐湖 R2 中位数，标注差值
数据来源：chapters/chap02.tex 表2.6、表2.7
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

indicators = ["水温", "溶解氧", "总氮", "总磷"]

# (a) 空间模型：(in-sample R2, test R2)
spatial = {
    "OLS":   [(0.0066, -0.0202), (0.1005, 0.0819), (0.0131, -0.1925), (0.0049, -0.0036)],
    "GWR":   [(0.3757,  0.4123), (0.3684, 0.1117), (0.3434, -0.2848), (0.1249,  0.1405)],
    "MGWR":  [(0.3290,  0.3737), (0.3619, 0.1612), (0.3345, -0.2558), (0.1246,  0.0760)],
}
c_sp = {"OLS": "#9e9e9e", "GWR": "#4393c3", "MGWR": "#08306b"}

# (b) 时序模型：逐湖 R2 中位数 (AR1, STARIMA)
temporal_med = [(0.6756, 0.6748), (0.4886, 0.4939), (0.3170, 0.3581), (0.1987, 0.1815)]
c_ar, c_st = "#f4a582", "#b2182b"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.6), dpi=300,
                               gridspec_kw={"width_ratios": [1.35, 1]})

# ---------- (a) ----------
offsets = {"OLS": -0.26, "GWR": 0.0, "MGWR": 0.26}
for m, vals in spatial.items():
    for j, (rin, rout) in enumerate(vals):
        x = j + offsets[m]
        ax1.plot([x, x], [rin, rout], color=c_sp[m], lw=1.4, alpha=0.75, zorder=2)
        ax1.scatter(x, rin, marker="o", s=42, color=c_sp[m], zorder=3,
                    edgecolor="white", linewidth=0.6)
        ax1.scatter(x, rout, marker="^", s=52, color=c_sp[m], zorder=3,
                    edgecolor="white", linewidth=0.6)
        lab = f"{rout:.3f}" if abs(rout) < 0.01 else f"{rout:.2f}"
        ax1.annotate(lab, (x, rout), textcoords="offset points",
                     xytext=(0, 7), ha="center", fontsize=7.2, color=c_sp[m])
ax1.axhline(0, color="black", lw=0.8)
ax1.set_xticks(range(4)); ax1.set_xticklabels(indicators, fontsize=10.5)
ax1.set_ylabel("$R^2$", fontsize=10.5)
ax1.set_ylim(-0.42, 0.56)
ax1.set_title("(a) 空间趋势模型：样本内与样本外 $R^2$", fontsize=11.5)
ax1.grid(axis="y", alpha=0.3)
# 图例：模型颜色 + 口径标记
from matplotlib.lines import Line2D
handles = [Line2D([], [], marker="s", color="none", markerfacecolor=c_sp[m],
                  markersize=9, label=m) for m in spatial]
handles += [Line2D([], [], marker="o", color="gray", markersize=8, label="样本内"),
            Line2D([], [], marker="^", color="gray", markersize=8, label="样本外（留出 74 湖）")]
ax1.legend(handles=handles, fontsize=8.5, loc="upper left", ncol=2, framealpha=0.9)

# ---------- (b) ----------
for j, (r_ar, r_st) in enumerate(temporal_med):
    d = r_st - r_ar
    ax2.annotate("", xy=(j + 0.13, r_st), xytext=(j - 0.13, r_ar),
                 arrowprops=dict(arrowstyle="-|>", color="#555555", lw=1.6,
                                 shrinkA=6, shrinkB=6), zorder=2)
    ax2.scatter(j - 0.13, r_ar, marker="o", s=110, color=c_ar, zorder=3,
                edgecolor="white", linewidth=0.8)
    ax2.scatter(j + 0.13, r_st, marker="o", s=110, color=c_st, zorder=3,
                edgecolor="white", linewidth=0.8)
    ax2.annotate(f"{r_ar:.3f}", (j - 0.13, r_ar), textcoords="offset points",
                 xytext=(0, -15), ha="center", fontsize=8, color="#b5501f")
    ax2.annotate(f"{r_st:.3f}", (j + 0.13, r_st), textcoords="offset points",
                 xytext=(0, 8), ha="center", fontsize=8, color="#7f1113")
    dc = "#1a9850" if d > 0.002 else ("#b2182b" if d < -0.002 else "#666666")
    ax2.annotate(f"Δ={d:+.3f}", (j, max(r_ar, r_st) + 0.045), ha="center",
                 fontsize=9.5, color=dc, fontweight="bold")
ax2.set_xticks(range(4)); ax2.set_xticklabels(indicators, fontsize=10.5)
ax2.set_ylabel("逐湖 $R^2$ 中位数", fontsize=10.5)
ax2.set_ylim(0.08, 0.82)
ax2.set_title("(b) 时序模型：逐湖一步拟合 $R^2$ 中位数", fontsize=11.5)
ax2.grid(axis="y", alpha=0.3)
handles2 = [Line2D([], [], marker="o", color="none", markerfacecolor=c_ar,
                   markersize=10, label="AR(1)"),
            Line2D([], [], marker="o", color="none", markerfacecolor=c_st,
                   markersize=10, label="STARIMA")]
ax2.legend(handles=handles2, fontsize=9, loc="lower right", framealpha=0.9)

fig.tight_layout()
out = r"E:\mycode\CUGB-MS-thesis\figs\versions\model_cmp_v2.png"
fig.savefig(out, dpi=300, bbox_inches="tight")
print("saved", out)
