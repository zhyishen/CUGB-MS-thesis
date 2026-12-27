# -*- coding: utf-8 -*-
"""Module 2 pre-study, step 1: build monthly and year-over-year rate series.

Rates are derived from the chapter-2 normalized panel (155 long-record lakes):
  monthly:  d1_t  = x_t - x_{t-1}   (95 values per series)
  annual:   d12_t = x_t - x_{t-12}  (84 values per series)
"""
import numpy as np
import pandas as pd
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from common import (ROOT, OUT_DIR, FIG_DIR, INDS, IND_CN, IND_COLOR,
                    load_panel, load_rates, set_style, save_fig)


def build():
    p = load_panel()
    rows_m, rows_a = [], []
    for site, g in p.groupby("Site", sort=False):
        g = g.sort_values("date").reset_index(drop=True)
        for ind in INDS:
            x = g[ind + "_norm"].to_numpy(float)
            m = np.full(len(x), np.nan)
            a = np.full(len(x), np.nan)
            m[1:] = x[1:] - x[:-1]
            a[12:] = x[12:] - x[:-12]
            rows_m.append(pd.DataFrame({"Site": site, "indicator": ind,
                                        "date": g["date"], "rate": m}))
            rows_a.append(pd.DataFrame({"Site": site, "indicator": ind,
                                        "date": g["date"], "rate": a}))
    rm = pd.concat(rows_m, ignore_index=True).dropna(subset=["rate"])
    ra = pd.concat(rows_a, ignore_index=True).dropna(subset=["rate"])
    rm.to_csv(OUT_DIR / "rates_monthly.csv", index=False, encoding="utf-8-sig")
    ra.to_csv(OUT_DIR / "rates_annual.csv", index=False, encoding="utf-8-sig")
    meta = p.groupby("Site")[["Longitude", "Latitude", "Province", "Basin", "Type"]].first().reset_index()
    meta.to_csv(OUT_DIR / "rate_meta.csv", index=False, encoding="utf-8-sig")

    # descriptive moments by indicator and rate type
    recs = []
    for rt, d in [("monthly", rm), ("annual", ra)]:
        for ind in INDS:
            v = d.loc[d.indicator == ind, "rate"].to_numpy(float)
            recs.append({
                "rate_type": rt, "indicator": ind, "n": len(v),
                "mean": v.mean(), "sd": v.std(ddof=1),
                "median": np.median(v),
                "q05": np.quantile(v, 0.05), "q95": np.quantile(v, 0.95),
                "skew": pd.Series(v).skew(), "excess_kurtosis": pd.Series(v).kurt(),
                "mean_abs": np.abs(v).mean(), "p95_abs": np.quantile(np.abs(v), 0.95),
            })
    moments = pd.DataFrame(recs)
    moments.to_csv(OUT_DIR / "rate_moments.csv", index=False, encoding="utf-8-sig")
    print("monthly", rm.shape, "annual", ra.shape)
    print(moments.round(4).to_string(index=False))
    print("sites", p.Site.nunique(), "dates", p.date.min().date(), p.date.max().date())
    return rm, ra, meta, moments, p


def fig_rate_derivation(rm, ra, p):
    set_style()
    site = "富水水库" if "富水水库" in set(p.Site) else p.Site.iloc[0]
    g = p[p.Site == site].sort_values("date").reset_index(drop=True)
    x = g["WT_norm"].to_numpy()
    dates = g["date"]
    r1 = rm[(rm.Site == site) & (rm.indicator == "WT")].set_index("date")["rate"].reindex(dates)
    r12 = ra[(ra.Site == site) & (ra.indicator == "WT")].set_index("date")["rate"].reindex(dates)

    fig, axes = plt.subplots(3, 1, figsize=(11.5, 8.0), sharex=True,
                             gridspec_kw={"height_ratios": [1.25, 1, 1], "hspace": 0.18})
    ax = axes[0]
    ax.plot(dates, x, color=IND_COLOR["WT"], linewidth=1.2)
    ax.fill_between(dates, x, color=IND_COLOR["WT"], alpha=0.16)
    ax.set_ylabel("标准化水温")
    ax.set_title("以富水水库水温为例：从标准化序列到两类变化速率", loc="left", pad=12)
    ax.text(0.005, 0.94, "原始序列 x（0–1 归一化）", transform=ax.transAxes,
            fontsize=9.5, color="#6B7280", va="top")

    ax = axes[1]
    ax.axhline(0, color="#374151", linewidth=0.8)
    ax.vlines(dates, 0, r1, color="#2B8CBE", linewidth=1.0)
    ax.set_ylabel("月际速率 Δ1")
    ax.text(0.005, 0.93, r"月际变化速率  $\Delta_1 x_t = x_t - x_{t-1}$（相邻月）",
            transform=ax.transAxes, fontsize=10, color="#1F2937", va="top")

    ax = axes[2]
    ax.axhline(0, color="#374151", linewidth=0.8)
    ax.plot(dates, r12, color="#D55E00", linewidth=1.1)
    ax.fill_between(dates, 0, r12, where=r12.fillna(0) >= 0, color="#D55E00", alpha=0.22)
    ax.fill_between(dates, 0, r12, where=r12.fillna(0) < 0, color="#2166AC", alpha=0.20)
    ax.set_ylabel("年际速率 Δ12")
    ax.text(0.005, 0.93, r"年际变化速率  $\Delta_{12} x_t = x_t - x_{t-12}$（同比）",
            transform=ax.transAxes, fontsize=10, color="#1F2937", va="top")
    ax.set_xlabel("年份")
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_xlim(dates.min(), dates.max())

    for a_ in axes:
        a_.tick_params(length=2.5)
    fig.align_ylabels(axes)
    save_fig(fig, "fig01_rate_derivation.png")


def fig_rate_distributions(rm, ra):
    set_style()
    fig, axes = plt.subplots(2, 4, figsize=(15.5, 6.4), sharey=False)
    for i, (rt, d, ylab) in enumerate([
        ("monthly", rm, "月际速率 Δ1"),
        ("annual", ra, "年际速率 Δ12"),
    ]):
        for j, ind in enumerate(INDS):
            ax = axes[i, j]
            v = d.loc[d.indicator == ind, "rate"].to_numpy(float)
            vp = ax.violinplot([v], positions=[0], widths=0.72,
                               showmeans=False, showmedians=False, showextrema=False)
            for body in vp["bodies"]:
                body.set_facecolor(IND_COLOR[ind])
                body.set_edgecolor("none")
                body.set_alpha(0.72)
            bp = ax.boxplot([v], positions=[0], widths=0.12, patch_artist=True,
                            showfliers=False, whis=(5, 95),
                            boxprops=dict(facecolor="white", edgecolor="#1F2937", linewidth=1.1),
                            medianprops=dict(color="#1F2937", linewidth=1.4),
                            whiskerprops=dict(color="#1F2937", linewidth=0.9),
                            capprops=dict(color="#1F2937", linewidth=0.9))
            ax.axhline(0, color="#6B7280", linewidth=0.7)
            ax.set_xticks([])
            ax.grid(axis="x", visible=False)
            ax.set_title(f"{IND_CN[ind]}（{ind}）", fontsize=12.5)
            if j == 0:
                ax.set_ylabel(ylab)
            else:
                ax.set_ylabel("")
            ax.text(0.03, 0.96, f"SD = {v.std(ddof=1):.3f}\nP95|Δ| = {np.quantile(np.abs(v), 0.95):.3f}",
                    transform=ax.transAxes, va="top", fontsize=8.4, color="#4B5563")
    fig.suptitle("月际与年际变化速率分布（155 个监测点位 × 4 指标，75 个湖泊）", x=0.016, ha="left",
                 fontsize=16, fontweight="bold", y=1.015)
    fig.subplots_adjust(left=0.055, right=0.985, top=0.86, bottom=0.08, wspace=0.25, hspace=0.30)
    save_fig(fig, "fig02_rate_distributions.png")


if __name__ == "__main__":
    rm, ra, meta, moments, panel = build()
    fig_rate_derivation(rm, ra, panel)
    fig_rate_distributions(rm, ra)
