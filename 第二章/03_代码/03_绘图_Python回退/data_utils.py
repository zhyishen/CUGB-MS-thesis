# -*- coding: utf-8 -*-
"""Shared raw-data loaders for plotting scripts."""
import os
import numpy as np, pandas as pd

from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
RAW = str(ROOT / "原始数据" / "Lakedata.csv")
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
INDS = ["WT", "DO", "TN", "TP"]


def load_raw():
    df = pd.read_csv(RAW, encoding="gb18030")
    df["Month"] = df["Month"].astype(str).str.strip().map(MONTHS)
    df["date"] = pd.to_datetime(dict(year=df.Year, month=df.Month, day=1))
    return df


def dedup(df=None):
    if df is None:
        df = load_raw()
    g = df.groupby(["Site", "Year", "Month"], as_index=False)[INDS].mean()
    g["date"] = pd.to_datetime(dict(year=g.Year, month=g.Month, day=1))
    return g


def full_grid(g=None):
    if g is None:
        g = dedup()
    sites = sorted(g.Site.unique())
    idx = pd.MultiIndex.from_product([sites, range(2016, 2024), range(1, 13)], names=["Site", "Year", "Month"]).to_frame(index=False)
    out = idx.merge(g, on=["Site", "Year", "Month"], how="left")
    out["date"] = pd.to_datetime(dict(year=out.Year, month=out.Month, day=1))
    return out
