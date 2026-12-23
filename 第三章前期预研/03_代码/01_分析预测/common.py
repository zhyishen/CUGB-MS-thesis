# -*- coding: utf-8 -*-
"""Shared paths, palette and plotting style for the module-two pre-study."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[3]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "analysis_output" / "mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA_DIR = ROOT / "第二章" / "02_数据" / "分析结果"
OUT_DIR = ROOT / "第三章前期预研" / "02_数据"
FIG_DIR = ROOT / "analysis_output" / "legacy_matplotlib_png"
SVG_DRAFT_DIR = ROOT / "analysis_output" / "legacy_matplotlib_svg"
SVG_DRAFT_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

INDS = ["WT", "DO", "TN", "TP"]
IND_CN = {"WT": "水温", "DO": "溶解氧", "TN": "总氮", "TP": "总磷"}
IND_COLOR = {"WT": "#E69F00", "DO": "#0072B2", "TN": "#009E73", "TP": "#CC79A7"}
MODEL_COLOR = {
    "ETS": "#0072B2",
    "Kalman": "#009E73",
    "TCN": "#E69F00",
    "PatchTST": "#CC79A7",
    "Persistence": "#9AA5B1",
}
MODEL_ORDER = ["Persistence", "ETS", "Kalman", "TCN", "PatchTST"]
MODEL_LABEL = {
    "Persistence": "持续性基准",
    "ETS": "ETS",
    "Kalman": "Kalman",
    "TCN": "TCN",
    "PatchTST": "PatchTST",
}

# Chronological split: fit through 2021-12, test 2022-01 to 2023-12.
TRAIN_END = pd.Timestamp("2021-12-01")
VALID_START = pd.Timestamp("2021-01-01")
TEST_START = pd.Timestamp("2022-01-01")
TEST_END = pd.Timestamp("2023-12-01")


def load_panel():
    p = pd.read_csv(DATA_DIR / "standardized_long_dataset.csv", parse_dates=["date"])
    p = p.sort_values(["Site", "date"]).reset_index(drop=True)
    return p


def load_rates(rate_type="monthly"):
    if rate_type == "monthly":
        r = pd.read_csv(OUT_DIR / "rates_monthly.csv", parse_dates=["date"])
    elif rate_type == "annual":
        r = pd.read_csv(OUT_DIR / "rates_annual.csv", parse_dates=["date"])
    else:
        raise ValueError(rate_type)
    return r.sort_values(["Site", "indicator", "date"]).reset_index(drop=True)


def rate_matrix(rates, rate_type="monthly", value_col="rate"):
    """Return dates x (Site, indicator) wide matrix without all-NaN columns."""
    w = rates.pivot_table(index="date", columns=["Site", "indicator"],
                          values=value_col, aggfunc="first").sort_index()
    return w


def set_style():
    plt.rcParams.update({
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "figure.dpi": 140,
        "savefig.dpi": 220,
        "font.size": 10.5,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlecolor": "#111827",
        "axes.labelsize": 10.5,
        "axes.labelcolor": "#374151",
        "axes.edgecolor": "#9AA6B5",
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": "#E6EBF1",
        "grid.linewidth": 0.6,
        "xtick.color": "#4B5563",
        "ytick.color": "#4B5563",
        "xtick.labelsize": 9.2,
        "ytick.labelsize": 9.2,
        "legend.frameon": False,
        "legend.fontsize": 9.2,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def save_fig(fig, name, dpi=220, bbox_inches="tight"):
    path = FIG_DIR / name
    # Keep an editable SVG working copy for every generated figure.  Text stays
    # as <text> (not outlined) so it can be changed in Inkscape/Illustrator.
    svg_path = SVG_DRAFT_DIR / Path(name).with_suffix(".svg")
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    plt.rcParams["svg.fonttype"] = "none"
    fig.savefig(svg_path, format="svg", bbox_inches=bbox_inches, facecolor="white")
    print("saved editable draft", svg_path)
    # Draft-only mode refreshes SVG sources without touching the final PNG.
    if os.environ.get("M2_DRAFT_ONLY") != "1":
        fig.savefig(path, dpi=dpi, bbox_inches=bbox_inches, facecolor="white")
        print("saved", path)
    plt.close(fig)
    return path
