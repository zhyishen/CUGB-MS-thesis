# -*- coding: utf-8 -*-
"""仿 Liu et al. (2024, Nat. Commun.) 图1 —— 单张精细版
- Albers 等积圆锥投影；网格在投影坐标下直接画成正方形（200 km）
- 外框式经纬度标注（无内部经纬线）；每张图单独一个大面板
输出：E:/mycode/CUGB-MS-thesis/figs/spacetime_maps/single/
"""
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box, LineString, Point
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
import os

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'E:/mycode/CUGB-MS-thesis/code/plotting/china.json'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/spacetime_maps/single'
os.makedirs(OUT, exist_ok=True)

ALBERS = ('+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 '
          '+datum=WGS84 +units=m +no_defs')
CELL = 200_000.0  # 200 km 网格（投影坐标下正方形）

plt.rcParams['font.size'] = 11
plt.rcParams['axes.unicode_minus'] = False

china = gpd.read_file(CN)
china_raw = china[china['name'] != ''].to_crs(ALBERS)
china_nh = china[china['name'] == ''].to_crs(ALBERS)  # 南海诸岛要素
XB0, YB0, XB1, YB1 = china_raw.total_bounds
PADX, PADY = 120_000, 150_000
FX0, FX1 = XB0 - PADX, XB1 + PADX
FY0, FY1 = YB0 - PADY, YB1 + PADY

long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv', parse_dates=['date'])
long['year'] = long['date'].dt.year
# 站点坐标 -> 投影坐标 -> 网格索引
pts = gpd.GeoSeries([Point(x, y) for x, y in zip(long['Longitude'], long['Latitude'])],
                    crs='EPSG:4326').to_crs(ALBERS)
long['px'] = pts.x.values
long['py'] = pts.y.values
long['cx'] = np.floor(long['px'] / CELL).astype(int)
long['cy'] = np.floor(long['py'] / CELL).astype(int)

INDS = ['WT', 'DO', 'TN', 'TP']
CNAMES = {'WT': 'Water temperature', 'DO': 'Dissolved oxygen',
          'TN': 'Total nitrogen', 'TP': 'Total phosphorus'}
UNITS = {'WT': '°C', 'DO': 'mg·L⁻¹', 'TN': 'mg·L⁻¹', 'TP': 'mg·L⁻¹'}
BINS_MEAN = {'WT': [5, 7, 9, 11, 13, 15, 22],
             'DO': [0, 2, 4, 6, 8, 10, 14],
             'TN': [0, 0.02, 0.05, 0.1, 0.2, 0.5, 3],
             'TP': [0, 2, 5, 10, 15, 20, 45]}
BINS_RATE = {'WT': [-0.4, -0.2, -0.1, 0, 0.1, 0.2, 0.4],
             'DO': [-0.15, -0.08, -0.03, 0, 0.03, 0.08, 0.15],
             'TN': [-0.008, -0.004, -0.001, 0, 0.001, 0.004, 0.008],
             'TP': [-2.5, -1, -0.4, 0, 0.4, 1, 2.5]}
JET6 = ['#0000c8', '#0064ff', '#00c8ff', '#00ff64', '#c8ff00', '#ff9600', '#ff0000']

def nice(x):
    """取整到 2 位有效数字"""
    if x == 0:
        return 0.0
    import math
    exp = math.floor(math.log10(abs(x)))
    return round(x, -exp + 1)

def balanced_edges(values, prefer=None, thresh=0.40):
    """若固定分档有任意一档占比超过 thresh，则改用分位数+取整的均衡分档"""
    v = np.asarray(values)[~np.isnan(values)]
    if prefer is not None and len(v) > 0:
        counts = np.histogram(v, bins=np.asarray(prefer))[0] / len(v)
        if counts.max() <= thresh:
            return np.asarray(prefer, dtype=float)
    qs = np.nanpercentile(v, [0, 20, 40, 60, 80, 100])
    edges = np.unique(np.array([nice(x) for x in qs], dtype=float))
    if len(edges) < 3:
        edges = np.unique(qs)
    return edges

def frame_with_geo_labels(ax):
    """外框 + 框边经纬度标注（无内部经纬线）"""
    ax.set_xlim(FX0, FX1)
    ax.set_ylim(FY0, FY1)
    ax.set_aspect('equal')
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_color('#333333')
        sp.set_linewidth(0.8)
    ax.set_xticks([]); ax.set_yticks([])
    # 经度标注：子午线与顶框交点
    top = LineString([(FX0, FY1), (FX1, FY1)])
    for lon in range(80, 131, 10):
        mer = LineString([(lon, -10), (lon, 60)])
        mer_p = gpd.GeoSeries([mer], crs='EPSG:4326').to_crs(ALBERS).iloc[0]
        xs = mer_p.intersection(top)
        if xs.is_empty:
            continue
        x = xs.x if isinstance(xs, Point) else xs.geoms[0].x
        ax.plot([x, x], [FY1 - 60_000, FY1], color='#333333', lw=0.8,
                clip_on=False, zorder=4)
        ax.text(x, FY1 + 90_000, f'{lon}°E', ha='center', va='bottom', fontsize=9)
    # 纬度标注：纬线与左框交点
    left = LineString([(FX0, FY0), (FX0, FY1)])
    for lat in range(20, 51, 10):
        par = LineString([(60, lat), (150, lat)])
        par_p = gpd.GeoSeries([par], crs='EPSG:4326').to_crs(ALBERS).iloc[0]
        ys = par_p.intersection(left)
        if ys.is_empty:
            continue
        y = ys.y if isinstance(ys, Point) else ys.geoms[0].y
        ax.plot([FX0, FX0 + 60_000], [y, y], color='#333333', lw=0.8,
                clip_on=False, zorder=4)
        ax.text(FX0 - 90_000, y, f'{lat}°N', ha='right', va='center', fontsize=9)

def panel_legend(fig, ax, edges, cmap, norm, label):
    lax = ax.inset_axes([0.045, 0.055, 0.19, 0.22], transform=ax.transAxes)
    n = len(edges) - 1
    for i in range(n):
        c = cmap(norm((edges[i] + edges[i + 1]) / 2))
        lax.add_patch(plt.Rectangle((0, i / n), 0.22, 1 / n, facecolor=c,
                                    transform=lax.transAxes))
        lax.text(0.26, (i + 0.5) / n, f'({edges[i]:g}, {edges[i+1]:g}]',
                 transform=lax.transAxes, va='center', fontsize=8)
    lax.set_xlim(0, 1); lax.set_ylim(0, 1)
    lax.axis('off')
    lax.set_title(label, fontsize=9, pad=3)

def draw_inset(ax):
    """右下角南海诸岛小图"""
    iax = ax.inset_axes([0.775, 0.05, 0.185, 0.24], transform=ax.transAxes)
    china_raw.boundary.plot(ax=iax, color='#333333', linewidth=0.3)
    china_nh.boundary.plot(ax=iax, color='#333333', linewidth=0.5)
    nh = gpd.GeoSeries([box(105, 2, 123, 25)], crs='EPSG:4326').to_crs(ALBERS).iloc[0]
    iax.set_xlim(nh.bounds[0], nh.bounds[2])
    iax.set_ylim(nh.bounds[1], nh.bounds[3])
    iax.set_aspect('equal')
    for sp in iax.spines.values():
        sp.set_visible(True); sp.set_color('#333333'); sp.set_linewidth(0.5)
    iax.set_xticks([]); iax.set_yticks([])

def draw_scalebar(ax):
    sx = (FX0 + FX1) / 2 - 4e5  # 下边框中部
    sy = FY0 + (FY1 - FY0) * 0.055
    ax.plot([sx, sx + 4e5], [sy, sy], color='k', lw=3, zorder=4)
    ax.plot([sx + 4e5, sx + 8e5], [sy, sy], color='k', lw=3, zorder=4, alpha=0.35)
    ax.text(sx, sy + 6e4, '0', ha='center', va='bottom', fontsize=9)
    ax.text(sx + 4e5, sy + 6e4, '400', ha='center', va='bottom', fontsize=9)
    ax.text(sx + 8e5, sy + 6e4, '800 km', ha='center', va='bottom', fontsize=9)

def plot_single(ind, cell_vals, prefer, title, legend_label, outname):
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    edges = balanced_edges(list(cell_vals.values()), prefer)
    cmap = ListedColormap(JET6[:len(edges) - 1])
    norm = BoundaryNorm(edges, cmap.N)
    for (cx, cy), v in cell_vals.items():
        v = min(max(v, edges[0]), edges[-1])
        ax.add_patch(plt.Rectangle((cx * CELL, cy * CELL), CELL, CELL,
                                   facecolor=cmap(norm(v)), edgecolor='none',
                                   zorder=2))
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    ax.set_title(title, loc='left', fontsize=13, fontweight='bold', pad=26)
    panel_legend(fig, ax, edges, cmap, norm, legend_label)
    fig.subplots_adjust(top=0.90)
    fig.savefig(f'{OUT}/{outname}', dpi=300)
    plt.close(fig)
    print(outname)

# ---------- 数据 ----------
lake_mean = long.groupby(['Site', 'cx', 'cy'])[INDS].mean().reset_index()
cell_mean = lake_mean.groupby(['cx', 'cy'])[INDS].mean()

def lake_slope(g, ind):
    ym = g.groupby('year')[ind].mean()
    if len(ym) < 4:
        return np.nan
    return np.polyfit(ym.index.values, ym.values, 1)[0]

slopes = {ind: long.groupby(['Site', 'cx', 'cy']).apply(
    lambda g: lake_slope(g, ind), include_groups=False).rename('slope').reset_index().dropna()
    for ind in INDS}
cell_rate = {ind: slopes[ind].groupby(['cx', 'cy'])['slope'].mean() for ind in INDS}

for ind in INDS:
    plot_single(ind, cell_mean[ind].to_dict(), BINS_MEAN[ind],
                f'mean {CNAMES[ind]} ({UNITS[ind]}), 2016–2023',
                f'mean {ind} ({UNITS[ind]})',
                f'mean_{ind}.png')
for ind in INDS:
    plot_single(ind, cell_rate[ind].to_dict(), BINS_RATE[ind],
                f'change rate of {CNAMES[ind]} ({UNITS[ind]}·yr⁻¹), 2016–2023',
                f'{ind} rate ({UNITS[ind]}·yr⁻¹)',
                f'rate_{ind}.png')
print('done ->', OUT)
