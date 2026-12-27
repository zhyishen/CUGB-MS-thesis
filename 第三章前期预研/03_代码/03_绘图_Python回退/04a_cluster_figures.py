# -*- coding: utf-8 -*-
"""Module-two figures: FFT structure, dynamic-type map/PCA, cluster profiles/anomalies."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import NullLocator, NullFormatter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "01_分析预测"))
from common import (ROOT, OUT_DIR, FIG_DIR, INDS, IND_CN, IND_COLOR, load_rates,
                    set_style, save_fig)
import plot_utils as pu

CL_ORDER = ["渐变稳定型", "高频强波动型", "低频缓变型"]
CL_COLOR = {"渐变稳定型": "#2A9D8F", "高频强波动型": "#E76F51", "低频缓变型": "#6C5B7B"}
FEAT_ORDER = ["monthly_std", "monthly_kurtosis", "monthly_p95_abs",
              "annual_std", "annual_mean_abs", "hf_share", "spectral_entropy"]
FEAT_LABEL = {
    "monthly_std": "月际波动 SD",
    "monthly_kurtosis": "月际峰度",
    "monthly_p95_abs": "月际极值 P95|Δ|",
    "annual_std": "年际波动 SD",
    "annual_mean_abs": "年际趋势强度 |均值|",
    "hf_share": "高频功率占比",
    "spectral_entropy": "谱熵",
}


def mean_spectrum(rm, ind):
    per, pow_share = None, []
    for site, g in rm[rm.indicator == ind].groupby("Site"):
        v = g.sort_values("date")["rate"].to_numpy(float)
        vc = v - v.mean()
        spec = np.abs(np.fft.rfft(vc * np.hanning(len(vc)))) ** 2
        freq = np.fft.rfftfreq(len(vc))
        f = freq[1:]
        p = spec[1:]
        total = p.sum()
        if total <= 0:
            continue
        per = 1 / f
        pow_share.append(p / total)
    mat = np.asarray(pow_share)
    return per, mat


def fig_fft(rm):
    set_style()
    bands = pd.read_csv(OUT_DIR / "fft_band_summary.csv", encoding="utf-8-sig")
    fig, axes = plt.subplots(1, 2, figsize=(13.4, 5.1), gridspec_kw={"width_ratios": [0.85, 1.15]})
    ax = axes[0]
    band_order = ["hf_share", "mid_share", "lf_share"]
    band_label = {"hf_share": "高频 2–6 月", "mid_share": "中频 6–18 月", "lf_share": "低频 >18 月"}
    band_color = {"hf_share": "#0072B2", "mid_share": "#56B4E9", "lf_share": "#B7D4EA"}
    bottom = np.zeros(len(INDS))
    for b in band_order:
        vals = bands[bands.band == b].set_index("indicator").loc[INDS, "mean"].to_numpy()
        ax.bar(INDS, vals, bottom=bottom, color=band_color[b], width=0.62, label=band_label[b])
        for j, val in enumerate(vals):
            if val >= 0.045:
                ax.text(j, bottom[j] + val / 2, f"{val*100:.0f}%", ha="center", va="center",
                        fontsize=9, color="white" if b == "hf_share" else "#1F2937")
        bottom += vals
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("平均功率占比")
    ax.set_title("(a) 频段功率构成", loc="left")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False,
              fontsize=8.8, handlelength=1.0, columnspacing=1.0)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0", "25%", "50%", "75%", "100%"])

    ax = axes[1]
    for ind in INDS:
        per, mat = mean_spectrum(rm, ind)
        mean = mat.mean(axis=0)
        m = (per >= 2) & (per <= 48)
        ax.plot(per[m], mean[m], color=IND_COLOR[ind], linewidth=1.4, label=IND_CN[ind])
    ax.set_xscale("log")
    ax.set_xticks([2, 3, 6, 12, 24, 48])
    ax.set_xticklabels(["2", "3", "6", "12", "24", "48"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.axvspan(2, 6, color="#0072B2", alpha=0.05)
    ax.axvspan(6, 18, color="#56B4E9", alpha=0.07)
    ax.set_xlabel("周期（月）")
    ax.set_ylabel("归一化功率（均值）")
    ax.set_title("(b) 平均功率谱：以多尺度周期成分为主", loc="left")
    ax.legend(ncol=4, loc="upper right", frameon=False, fontsize=9, handlelength=1.3)
    ax.set_xlim(1.9, 50)
    fig.suptitle("月际变化速率的频域结构", x=0.017, ha="left", fontsize=16, fontweight="bold")
    fig.subplots_adjust(top=0.86, bottom=0.22, left=0.07, right=0.985, wspace=0.22)
    save_fig(fig, "fig03_fft_structure.png")


def fig_cluster_map_pca():
    set_style()
    lake = pd.read_csv(OUT_DIR / "lake_dynamic_clusters.csv", encoding="utf-8-sig")
    fig = plt.figure(figsize=(14.2, 8.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.12, 1], wspace=0.13)
    ax = fig.add_subplot(gs[0, 0])
    pu.draw_china(ax, lw=0.42)
    pu.set_map_axes(ax)
    pu.geo_labels(ax, fontsize=6.5, axis_label=False)
    pu.draw_scalebar(ax, label_fs=7, y_frac=0.07)
    pu.draw_inset(ax)
    xs, ys = pu.albers(lake.Longitude.to_numpy(), lake.Latitude.to_numpy())
    for cl in CL_ORDER:
        q = lake[lake.cluster_name == cl]
        ax.scatter(pu.albers(q.Longitude.to_numpy(), q.Latitude.to_numpy())[0],
                   pu.albers(q.Longitude.to_numpy(), q.Latitude.to_numpy())[1],
                   s=18, color=CL_COLOR[cl], alpha=0.88, edgecolors="white", linewidths=0.3,
                   zorder=5, label=f"{cl}（n={len(q)}）")
    iso = lake[lake.iso_flag]
    ax.scatter(pu.albers(iso.Longitude.to_numpy(), iso.Latitude.to_numpy())[0],
               pu.albers(iso.Longitude.to_numpy(), iso.Latitude.to_numpy())[1],
               s=80, facecolors="none", edgecolors="#111827", linewidths=1.1, zorder=6)
    h, l = ax.get_legend_handles_labels()
    h.append(Line2D([0], [0], marker="o", color="none", markerfacecolor="none",
                    markeredgecolor="#111827", markersize=8, label="孤立森林异常监测点位"))
    ax.legend(handles=h, loc="lower left", fontsize=8.2, framealpha=0.94,
              borderpad=0.45, labelspacing=0.35, handletextpad=0.5)
    ax.set_title("(a) 动态类型的空间分布", loc="left", pad=20)

    ax = fig.add_subplot(gs[0, 1])
    for cl in CL_ORDER:
        q = lake[lake.cluster_name == cl]
        ax.scatter(q.PC1, q.PC2, s=30, color=CL_COLOR[cl], alpha=0.82,
                   edgecolors="white", linewidths=0.4, label=cl)
        c = q[["PC1", "PC2"]].mean()
        ax.scatter([c.PC1], [c.PC2], marker="*", s=190, color=CL_COLOR[cl],
                   edgecolors="white", linewidths=0.7, zorder=6)
        ax.text(c.PC1 + 0.20, c.PC2 + 0.10, cl, fontsize=9, color=CL_COLOR[cl],
                fontweight="bold")
    ax.axhline(0, color="#9AA6B5", linewidth=0.7, linestyle="--")
    ax.axvline(0, color="#9AA6B5", linewidth=0.7, linestyle="--")
    ax.set_xlabel("PC1（57.9%）")
    ax.set_ylabel("PC2（17.7%）")
    ax.set_title("(b) 动态特征空间的 PCA 排序", loc="left")
    ax.legend(loc="upper right", fontsize=8.4, handletextpad=0.4)
    fig.suptitle("155 个监测点位（75 个湖泊）的动态变化类型：空间分布与特征空间", x=0.016, ha="left",
                 fontsize=16.5, fontweight="bold", y=1.01)
    save_fig(fig, "fig08_dynamic_type_map_pca.png")


def fig_profiles_anomalies():
    set_style()
    lake = pd.read_csv(OUT_DIR / "lake_dynamic_clusters.csv", encoding="utf-8-sig")
    fig, axes = plt.subplots(1, 2, figsize=(13.4, 6.1), gridspec_kw={"width_ratios": [1.0, 1.1]})
    ax = axes[0]
    mat = lake.groupby("cluster_name")[FEAT_ORDER].mean().reindex(CL_ORDER).T
    im = ax.imshow(mat.to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    ax.set_yticks(range(len(FEAT_ORDER)))
    ax.set_yticklabels([FEAT_LABEL[f] for f in FEAT_ORDER], fontsize=9.6)
    sizes = lake.cluster_name.value_counts().reindex(CL_ORDER).to_numpy()
    ax.set_xticks(range(len(CL_ORDER)))
    ax.set_xticklabels([f"{cl}\n(n={n})" for cl, n in zip(CL_ORDER, sizes)], fontsize=9.5)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat.iloc[i, j]
            ax.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=9,
                    color="white" if abs(v) > 0.65 else "#111827")
    ax.grid(False)
    ax.set_title("(a) 聚类中心的标准化特征均值（z 分数）", loc="left", fontsize=12.5)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.025, shrink=0.82)
    cb.ax.tick_params(labelsize=8)
    cb.outline.set_visible(False)

    ax = axes[1]
    top = lake[lake.iso_flag].sort_values("iso_score", ascending=False).iloc[::-1]
    y = np.arange(len(top))
    ax.barh(y, top.iso_score, color=[CL_COLOR[c] for c in top.cluster_name],
            height=0.62, alpha=0.88)
    ax.set_yticks(y)
    ax.set_yticklabels(top.Site, fontsize=8.3)
    ax.set_xlabel("孤立森林异常评分（越大越异常）")
    ax.set_title(f"(b) 孤立森林判定的异常监测点位（n={len(top)}）", loc="left", fontsize=12.5)
    for yi, v in zip(y, top.iso_score):
        ax.text(v + 0.0015, yi, f"{v:.3f}", va="center", fontsize=7.7, color="#374151")
    ax.set_xlim(0, top.iso_score.max() * 1.25)
    ax.grid(axis="y", visible=False)
    fig.suptitle("动态类型的速率特征轮廓与异常变化筛查", x=0.016, ha="left",
                 fontsize=16, fontweight="bold", y=1.01)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    save_fig(fig, "fig09_dynamic_type_profiles_anomalies.png")


if __name__ == "__main__":
    rm = load_rates("monthly")
    fig_fft(rm)
    fig_cluster_map_pca()
    fig_profiles_anomalies()
