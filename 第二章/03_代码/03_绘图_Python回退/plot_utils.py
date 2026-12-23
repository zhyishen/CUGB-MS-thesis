# -*- coding: utf-8 -*-
"""Pure-matplotlib China map helpers (no geopandas/pyproj needed).

Uses a spherical Albers equal-area conic projection with the same standard
parallels as the archived figures (25 N, 47 N; central meridian 105 E).
"""
import json, os, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHINA_JSON = os.path.join(ROOT, "第二章", "03_代码", "06_历史绘图脚本与底图", "china.json")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def albers(lon, lat, lat1=25.0, lat2=47.0, lat0=0.0, lon0=105.0, R=6371000.0):
    lon = np.radians(np.asarray(lon, dtype=float)); lat = np.radians(np.asarray(lat, dtype=float))
    p1, p2, p0, l0 = map(math.radians, (lat1, lat2, lat0, lon0))
    n = 0.5 * (math.sin(p1) + math.sin(p2))
    C = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
    rho = R * np.sqrt(C - 2 * n * np.sin(lat)) / n
    rho0 = R * math.sqrt(C - 2 * n * math.sin(p0)) / n
    theta = n * (lon - l0)
    return rho * np.sin(theta), rho0 - rho * np.cos(theta)


def _load():
    d = json.load(open(CHINA_JSON, encoding="utf-8"))
    feats = []
    for f in d["features"]:
        name = f.get("properties", {}).get("name", "") or ""
        geom = f.get("geometry") or {}
        if not geom:
            continue
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        else:
            continue
        feats.append((name, polys))
    return feats


_FEATS = None
BOUNDS = None


def feats():
    global _FEATS, BOUNDS
    if _FEATS is None:
        _FEATS = _load()
        xs, ys = [], []
        for _, polys in _FEATS:
            for poly in polys:
                for ring in poly:
                    arr = np.asarray(ring, dtype=float)
                    x, y = albers(arr[:, 0], arr[:, 1])
                    xs.append(x); ys.append(y)
        BOUNDS = (min(x.min() for x in xs), min(y.min() for y in ys), max(x.max() for x in xs), max(y.max() for y in ys))
    return _FEATS


def map_frame(padx=120000.0, pady=150000.0):
    feats()
    x0, y0, x1, y1 = BOUNDS
    return x0 - padx, y0 - pady, x1 + padx, y1 + pady


def draw_china(ax, lw=0.5, color="#8a8f99", only_main=True, inset=False):
    """Draw province boundaries on an Albers axis."""
    for name, polys in feats():
        if only_main and name == "":
            continue
        for poly in polys:
            for ring in poly:
                arr = np.asarray(ring, dtype=float)
                x, y = albers(arr[:, 0], arr[:, 1])
                ax.plot(x, y, color=color, lw=lw, zorder=3, solid_capstyle="round")


def set_map_axes(ax):
    x0, y0, x1, y1 = map_frame()
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_color("#333333"); sp.set_linewidth(0.7)


def geo_labels(ax, fontsize=8, axis_label=True):
    """Tick labels on the top and left frame (lon/lat degrees)."""
    x0, y0, x1, y1 = map_frame()
    # longitude labels: intersect each meridian with the top frame
    for lon in range(80, 131, 10):
        lats = np.linspace(25, 60, 400)
        x, y = albers(np.full_like(lats, lon), lats)
        # find where y crosses y1
        idx = np.where(np.diff(np.sign(y - y1)) != 0)[0]
        if len(idx):
            k = idx[0]
            f = (y1 - y[k]) / (y[k + 1] - y[k])
            xx = x[k] + f * (x[k + 1] - x[k])
            if x0 < xx < x1:
                ax.plot([xx, xx], [y1 - 45000, y1], color="#333333", lw=0.7, clip_on=False, zorder=4)
                ax.text(xx, y1 + 35000, f"{lon}°E", ha="center", va="bottom", fontsize=fontsize)
    for lat in range(20, 50, 10):
        lons = np.linspace(55, 145, 600)
        x, y = albers(lons, np.full_like(lons, lat))
        idx = np.where(np.diff(np.sign(x - x0)) != 0)[0]
        if len(idx):
            k = idx[0]
            f = (x0 - x[k]) / (x[k + 1] - x[k])
            yy = y[k] + f * (y[k + 1] - y[k])
            if y0 < yy < y1:
                ax.plot([x0, x0 + 45000], [yy, yy], color="#333333", lw=0.7, clip_on=False, zorder=4)
                ax.text(x0 - 30000, yy, f"{lat}°N", ha="right", va="center", fontsize=fontsize)
    if axis_label:
        ax.text((x0 + x1) / 2, y1 + 150000, "Longitude", ha="center", va="bottom", fontsize=fontsize + 1)
        ax.text(x0 - 185000, (y0 + y1) / 2, "Latitude", ha="center", va="center", rotation=90, fontsize=fontsize + 1)


def draw_scalebar(ax, length=400000.0, label_fs=8, y_frac=0.06):
    x0, y0, x1, y1 = map_frame()
    sx = (x0 + x1) / 2 - length
    sy = y0 + (y1 - y0) * y_frac
    ax.plot([sx, sx + length], [sy, sy], color="k", lw=2.5, zorder=5, solid_capstyle="butt")
    ax.plot([sx + length, sx + 2 * length], [sy, sy], color="k", lw=2.5, zorder=5, alpha=0.35, solid_capstyle="butt")
    ax.text(sx, sy + 42000, "0", ha="center", va="bottom", fontsize=label_fs)
    ax.text(sx + length, sy + 42000, "400", ha="center", va="bottom", fontsize=label_fs)
    ax.text(sx + 2 * length + 22000, sy + 42000, "800 km", ha="left", va="bottom", fontsize=label_fs)


def draw_inset(ax, rect=(0.775, 0.06, 0.185, 0.22)):
    iax = ax.inset_axes(rect)
    # South China Sea box
    x0, y0 = albers(105.0, 2.0); x1, y1 = albers(124.0, 25.0)
    # draw all mainland/island boundaries within the inset
    for name, polys in feats():
        for poly in polys:
            for ring in poly:
                arr = np.asarray(ring, dtype=float)
                # quick lon/lat filter
                if arr[:, 0].max() < 100 or arr[:, 0].min() > 128 or arr[:, 1].max() < 0 or arr[:, 1].min() > 28:
                    continue
                x, y = albers(arr[:, 0], arr[:, 1])
                iax.plot(x, y, color="#8a8f99", lw=0.3, zorder=2)
    iax.set_xlim(min(x0, x1), max(x0, x1)); iax.set_ylim(min(y0, y1), max(y0, y1))
    iax.set_aspect("equal"); iax.set_xticks([]); iax.set_yticks([])
    for sp in iax.spines.values():
        sp.set_visible(True); sp.set_color("#333333"); sp.set_linewidth(0.5)
    iax.patch.set_alpha(1.0)
    return iax


def base_map(figsize=(10.5, 8.5), lon_label=True, inset=True, scalebar=True):
    fig, ax = plt.subplots(figsize=figsize)
    draw_china(ax, lw=0.45)
    set_map_axes(ax)
    geo_labels(ax, axis_label=lon_label)
    if scalebar:
        draw_scalebar(ax)
    if inset:
        draw_inset(ax)
    return fig, ax
