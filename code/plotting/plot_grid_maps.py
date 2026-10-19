# -*- coding: utf-8 -*-
"""仿 Liu et al. (2024, Nat. Commun.) 图1 —— 定稿版
- Albers 等积圆锥投影（105°E 中央经线，25°N/47°N 标准纬线）
- 2° 网格（372 湖数据量适配）
- 人工取整的固定物理区间图例
输出：E:/mycode/CUGB-MS-thesis/figs/spacetime_maps/
"""
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'E:/mycode/CUGB-MS-thesis/code/plotting/china.json'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/spacetime_maps'
import os
os.makedirs(OUT, exist_ok=True)

ALBERS = ('+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 '
          '+datum=WGS84 +units=m +no_defs')
GRID = 2.0  # 网格边长（度）

plt.rcParams['font.size'] = 10
plt.rcParams['axes.unicode_minus'] = False

china = gpd.read_file(CN)
china_raw = china[china['name'] != ''].to_crs(ALBERS)

long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv', parse_dates=['date'])
long['year'] = long['date'].dt.year
long['cx'] = np.floor(long['Longitude'] / GRID).astype(int)
long['cy'] = np.floor(long['Latitude'] / GRID).astype(int)

INDS = ['WT', 'DO', 'TN', 'TP']
CNAMES = {'WT': 'Water temperature', 'DO': 'Dissolved oxygen',
          'TN': 'Total nitrogen', 'TP': 'Total phosphorus'}
UNITS = {'WT': '°C', 'DO': 'mg·L⁻¹', 'TN': 'mg·L⁻¹', 'TP': 'mg·L⁻¹'}

# 人工取整的固定物理区间（与原文 (1.12, 5.51] 同思路）
BINS_MEAN = {
    'WT': [5, 7, 9, 11, 13, 15, 22],
    'DO': [0, 2, 4, 6, 8, 10, 14],
    'TN': [0, 0.02, 0.05, 0.1, 0.2, 0.5, 3],
    'TP': [0, 2, 5, 10, 15, 20, 45],
}
BINS_RATE = {
    'WT': [-0.4, -0.2, -0.1, 0, 0.1, 0.2, 0.4],
    'DO': [-0.15, -0.08, -0.03, 0, 0.03, 0.08, 0.15],
    'TN': [-0.008, -0.004, -0.001, 0, 0.001, 0.004, 0.008],
    'TP': [-2.5, -1, -0.4, 0, 0.4, 1, 2.5],
}
JET6 = ['#0000c8', '#0064ff', '#00c8ff', '#00ff64', '#c8ff00', '#ff9600', '#ff0000']

def draw_cells(ax, cell_vals, cmap, norm):
    for (cx, cy), v in cell_vals.items():
        v = min(max(v, norm.boundaries[0]), norm.boundaries[-1])  # 端档截断
        ax.add_patch(plt.Rectangle((cx * GRID, cy * GRID), GRID, GRID,
                                   facecolor=cmap(norm(v)), edgecolor='none',
                                   zorder=2))

def draw_base(ax):
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.4, zorder=3)
    # 经纬网线（投影后画度标注）
    for lon in range(80, 131, 10):
        ax.axvline(lon * 1e5 if False else lon, color='#cccccc', lw=0.3, zorder=1)
    ax.set_xlim(73.5, 135.5)
    ax.set_ylim(17.0, 53.7)

def panel_legend(ax, edges, cmap, norm, label):
    lax = ax.inset_axes([0.70, 0.10, 0.29, 0.32], transform=ax.transAxes)
    n = len(edges) - 1
    for i in range(n):
        c = cmap(norm((edges[i] + edges[i + 1]) / 2))
        lax.add_patch(plt.Rectangle((0, i / n), 0.20, 1 / n, facecolor=c,
                                    transform=lax.transAxes))
        lax.text(0.24, (i + 0.5) / n, f'({edges[i]:g}, {edges[i+1]:g}]',
                 transform=lax.transAxes, va='center', fontsize=7.5)
    lax.set_xlim(0, 1); lax.set_ylim(0, 1)
    lax.axis('off')
    lax.set_title(label, fontsize=8, pad=3)

def make_panel(fig, gs_pos, ind, cell_vals, edges, cmap, norm, title, legend_label):
    # 用经纬度建轴、cell 用经纬度矩形、最后整体改投影的方式不行（mpl 不支持），
    # 改为：直接在投影坐标系中手动画投影后的多边形
    pass

# ===== 核心：在 Albers 坐标下绘制 =====
def plot_figure(cell_data, bin_dict, legend_tmpl, suptitle, outname, cnames_tmpl):
    fig = plt.figure(figsize=(15.5, 12))
    for k, ind in enumerate(INDS):
        ax = fig.add_subplot(2, 2, k + 1)
        edges = bin_dict[ind]
        cmap = ListedColormap(JET6[:len(edges) - 1])
        norm = BoundaryNorm(edges, cmap.N)
        cells = cell_data[ind]
        # 构建投影后的格子
        for (cx, cy), v in cells.items():
            v = min(max(v, edges[0]), edges[-1])
            rect = box(cx * GRID, cy * GRID, (cx + 1) * GRID, (cy + 1) * GRID)
            g = gpd.GeoSeries([rect], crs='EPSG:4326').to_crs(ALBERS)
            ax.add_patch(plt.Polygon(g.iloc[0].exterior.coords,
                                     facecolor=cmap(norm(v)), edgecolor='none',
                                     zorder=2))
        china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.4, zorder=3)
        # 经纬网与标注
        for lon in range(80, 131, 10):
            gl = gpd.GeoSeries([box(lon - 0.01, 17, lon + 0.01, 54)],
                               crs='EPSG:4326').to_crs(ALBERS)
            ax.plot(*gl.iloc[0].exterior.xy, color='#dddddd', lw=0.3, zorder=1)
            xt = gpd.GeoSeries([box(lon - 0.5, 16.8, lon + 0.5, 17.2)],
                               crs='EPSG:4326').to_crs(ALBERS).centroid.iloc[0]
            ax.text(xt.x, xt.y, f'{lon}°E', ha='center', va='top', fontsize=8)
        for lat in range(20, 51, 10):
            gl = gpd.GeoSeries([box(73.5, lat - 0.01, 135.5, lat + 0.01)],
                               crs='EPSG:4326').to_crs(ALBERS)
            ax.plot(*gl.iloc[0].exterior.xy, color='#dddddd', lw=0.3, zorder=1)
            yt = gpd.GeoSeries([box(73.3, lat - 0.5, 73.7, lat + 0.5)],
                               crs='EPSG:4326').to_crs(ALBERS).centroid.iloc[0]
            ax.text(yt.x, yt.y, f'{lat}°N', ha='right', va='center', fontsize=8)
        ax.set_aspect('equal')
        ax.axis('off')
        ax.set_title(f'({chr(97 + k)}) {cnames_tmpl[ind]}', loc='left',
                     fontsize=12, fontweight='bold')
        # 比例尺（投影坐标下：400 km = 4e5 m）
        x0, x1, y0 = ax.get_xlim()[0], ax.get_xlim()[1], ax.get_ylim()[0]
        sx = x0 + (x1 - x0) * 0.06
        sy = y0 + (ax.get_ylim()[1] - y0) * 0.06
        ax.plot([sx, sx + 4e5], [sy, sy], color='k', lw=3, zorder=4)
        ax.plot([sx + 4e5, sx + 8e5], [sy, sy], color='k', lw=3, zorder=4,
                alpha=0.35)
        ax.text(sx, sy + 6e4, '0', ha='center', va='bottom', fontsize=8)
        ax.text(sx + 4e5, sy + 6e4, '400', ha='center', va='bottom', fontsize=8)
        ax.text(sx + 8e5, sy + 6e4, '800 km', ha='center', va='bottom', fontsize=8)
        panel_legend(ax, edges, cmap, norm, legend_tmpl[ind])
    fig.suptitle(suptitle, fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(f'{OUT}/{outname}', dpi=200)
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

plot_figure(
    cell_data={ind: cell_mean[ind].to_dict() for ind in INDS},
    bin_dict=BINS_MEAN,
    legend_tmpl={ind: f'mean {ind} ({UNITS[ind]})' for ind in INDS},
    suptitle='Mean water-quality concentrations in 2.0° grids (2016–2023)',
    outname='grid_mean_concentration.png',
    cnames_tmpl={ind: f'mean {CNAMES[ind]} ({UNITS[ind]})' for ind in INDS})

plot_figure(
    cell_data={ind: cell_rate[ind].to_dict() for ind in INDS},
    bin_dict=BINS_RATE,
    legend_tmpl={ind: f'{ind} rate ({UNITS[ind]}·yr⁻¹)' for ind in INDS},
    suptitle='Annual change rate of water quality in 2.0° grids (2016–2023)',
    outname='grid_change_rate.png',
    cnames_tmpl={ind: f'change rate of {CNAMES[ind]}' for ind in INDS})
print('done ->', OUT)
