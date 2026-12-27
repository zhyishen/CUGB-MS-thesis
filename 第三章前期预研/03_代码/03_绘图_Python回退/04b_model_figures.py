# -*- coding: utf-8 -*-
"""Module-two figures: model comparison, example forecasts, horizon error, abrupt response."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "01_分析预测"))
from common import (OUT_DIR, INDS, IND_CN, IND_COLOR, MODEL_COLOR, MODEL_ORDER,
                    MODEL_LABEL, set_style, save_fig)


def load_preds(rt, ind):
    parts = []
    for m in MODEL_ORDER:
        d = pd.read_csv(OUT_DIR / f"pred_{rt}_{m}_{ind}.csv", parse_dates=["date"])
        parts.append(d)
    return pd.concat(parts, ignore_index=True)


def per_lake_rmse(rt, ind):
    df = load_preds(rt, ind)
    df["sq"] = (df.observed - df.predicted) ** 2
    g = df.groupby(["model", "Site"], as_index=False)["sq"].mean()
    g["RMSE"] = np.sqrt(g["sq"])
    return g.groupby("model")["RMSE"].agg(["mean", "std", "count"]).reset_index()


def fig_model_rmse():
    set_style()
    fig, axes = plt.subplots(1, 2, figsize=(14.2, 5.6))
    panels = [("monthly", "(a) 月际速率：一步预测", "RMSE（月际速率）"),
              ("annual", "(b) 年际速率：24 步预测", "RMSE（年际速率）")]
    offsets = np.linspace(-0.24, 0.24, len(MODEL_ORDER))
    for ax, (rt, title, ylab) in zip(axes, panels):
        for j, m in enumerate(MODEL_ORDER):
            means, errs = [], []
            for ind in INDS:
                st = per_lake_rmse(rt, ind).set_index("model").loc[m]
                means.append(st["mean"])
                errs.append(1.96 * st["std"] / np.sqrt(st["count"]))
            ax.errorbar(np.arange(4) + offsets[j], means, yerr=errs, fmt="o",
                        color=MODEL_COLOR[m], ms=5.8, capsize=2.2, lw=1.1,
                        elinewidth=0.9, label=MODEL_LABEL[m], zorder=3)
        ax.set_xticks(range(4))
        ax.set_xticklabels([f"{IND_CN[i]}\n{i}" for i in INDS])
        ax.set_ylabel(ylab)
        ax.set_title(title, loc="left")
        ax.set_xlim(-0.55, 3.55)
        for j in range(4):
            ax.axvline(j + 0.5 - 0.02, color="#E5E7EB", linewidth=0.6, zorder=0)
    axes[0].legend(loc="upper center", bbox_to_anchor=(1.08, -0.14), ncol=5,
                   frameon=False, fontsize=9.2, handletextpad=0.35, columnspacing=1.3)
    fig.suptitle("ETS、Kalman、TCN、PatchTST 的速率预测误差（155 个监测点位，75 个湖泊；误差线为 95% CI）",
                 x=0.016, ha="left", fontsize=16, fontweight="bold", y=1.02)
    fig.subplots_adjust(top=0.86, bottom=0.24, wspace=0.20, left=0.065, right=0.99)
    save_fig(fig, "fig04_model_rmse.png")


def fig_examples():
    set_style()
    lake = "富水水库"
    # fallback if not present
    dfprobe = pd.read_csv(OUT_DIR / "pred_monthly_Persistence_WT.csv")
    if lake not in set(dfprobe.Site):
        lake = dfprobe.Site.iloc[0]
    fig, axes = plt.subplots(2, 1, figsize=(12.2, 7.3),
                             gridspec_kw={"hspace": 0.35})
    panels = [("monthly", "(a) 月际速率：一步预测（2022—2023 测试期）"),
              ("annual", "(b) 年际速率：24 步预测（2022—2023 测试期）")]
    for ax, (rt, title) in zip(axes, panels):
        obs = None
        for m in MODEL_ORDER:
            d = pd.read_csv(OUT_DIR / f"pred_{rt}_{m}_WT.csv", parse_dates=["date"])
            d = d[d.Site == lake].sort_values("date")
            obs = d.observed.to_numpy()
            dates = d.date.to_numpy()
            if m == "Persistence":
                ax.plot(dates, d.predicted, color=MODEL_COLOR[m], linewidth=1.1,
                        linestyle=":", label=MODEL_LABEL[m], zorder=1)
            else:
                ax.plot(dates, d.predicted, color=MODEL_COLOR[m], linewidth=1.25,
                        label=MODEL_LABEL[m], zorder=2)
        ax.plot(dates, obs, color="#111827", linewidth=1.9, label="观测", zorder=4)
        ax.axhline(0, color="#6B7280", linewidth=0.7)
        ax.set_title(title, loc="left")
        ax.set_ylabel("标准化值变化率")
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
        ax.tick_params(axis="x", rotation=30)
    axes[0].legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=6,
                   frameon=False, fontsize=9.2, handlelength=1.8, columnspacing=1.2)
    fig.suptitle(f"{lake}水温：四类模型对月际/年际变化速率的预测", x=0.016, ha="left",
                 fontsize=16, fontweight="bold", y=1.02)
    fig.subplots_adjust(top=0.86, bottom=0.10, left=0.07, right=0.99)
    save_fig(fig, "fig05_forecast_examples.png")


def fig_horizon():
    set_style()
    h = pd.read_csv(OUT_DIR / "model_rmse_by_horizon.csv", encoding="utf-8-sig")
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 7.6), sharex=True)
    for ax, ind in zip(axes.ravel(), INDS):
        gg = h[h.indicator == ind]
        for m in MODEL_ORDER:
            q = gg[gg.model == m].sort_values("horizon")
            ls = ":" if m == "Persistence" else "-"
            ax.plot(q.horizon, q.RMSE, color=MODEL_COLOR[m], lw=1.25,
                    linestyle=ls, label=MODEL_LABEL[m])
        ax.set_title(f"{IND_CN[ind]}（{ind}）", loc="left", fontsize=12.5)
        ax.set_xlim(1, 24)
        ax.set_xticks([1, 6, 12, 18, 24])
        if ind in ("WT", "TN"):
            ax.set_ylabel("RMSE")
        if ind in ("TN", "TP"):
            ax.set_xlabel("预测步长（月）")
    axes[0, 0].legend(loc="upper left", frameon=False, fontsize=8.6, ncol=2)
    fig.suptitle("年际速率的 24 步预测误差随预测步长的变化", x=0.017, ha="left",
                 fontsize=16, fontweight="bold", y=1.01)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    save_fig(fig, "fig06_annual_horizon_error.png")


def fig_abrupt():
    set_style()
    a = pd.read_csv(OUT_DIR / "abrupt_event_metrics.csv", encoding="utf-8-sig")
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.9),
                             gridspec_kw={"width_ratios": [1.05, 1]})
    ax = axes[0]
    mat = a.pivot(index="model", columns="indicator", values="auroc").reindex(MODEL_ORDER)[INDS]
    im = ax.imshow(mat.to_numpy(), cmap="YlGnBu", vmin=0.35, vmax=1.0, aspect="auto")
    ax.set_yticks(range(len(MODEL_ORDER)))
    ax.set_yticklabels(["持续性基准" if m == "Persistence" else m for m in MODEL_ORDER])
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"{IND_CN[i]}\n{i}" for i in INDS])
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat.iloc[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=10,
                    color="white" if v > 0.83 else "#111827")
    ax.grid(False)
    ax.set_title("(a) 极端月事件的 AUROC", loc="left", fontsize=12.5)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.ax.tick_params(labelsize=8)
    cb.outline.set_visible(False)

    ax = axes[1]
    vals = a.pivot(index="indicator", columns="model", values="recall_at_fpr10").reindex(INDS)[MODEL_ORDER]
    x = np.arange(4)
    w = 0.15
    for k, m in enumerate(MODEL_ORDER):
        ax.bar(x + (k - 2) * w, vals[m], width=w, color=MODEL_COLOR[m],
               label=MODEL_LABEL[m], alpha=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{IND_CN[i]}\n{i}" for i in INDS])
    ax.set_ylim(0, 1)
    ax.set_ylabel("召回率（FPR ≤ 10%）")
    ax.set_title("(b) 极端月事件的召回率", loc="left", fontsize=12.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=5, frameon=False,
              fontsize=8.4, handlelength=1.0, columnspacing=1.0)
    fig.suptitle("月际速率的突变响应代理评估（以训练期 P95|Δ| 为极端事件阈值）",
                 x=0.016, ha="left", fontsize=15.5, fontweight="bold", y=1.02)
    fig.subplots_adjust(top=0.84, bottom=0.29, wspace=0.20, left=0.07, right=0.985)
    save_fig(fig, "fig07_abrupt_response.png")


if __name__ == "__main__":
    fig_model_rmse()
    fig_examples()
    fig_horizon()
    fig_abrupt()
