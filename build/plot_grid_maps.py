# -*- coding: utf-8 -*-
"""仿 Liu et al. (2024, Nat. Commun.) 图1 的 1° 网格化中国地图：
(a) 各指标多年平均浓度网格图；(b) 各指标年变化速率网格图。
输出文件夹：E:/mycode/CUGB-MS-thesis/figs/spacetime_maps/
"""
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
import matplotlib.patches as mpatches

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'C:\Users\zhyis\AppData\Local\Temp\china.json'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/spacetime_maps'
import os
os.makedirs(OUT, exist_ok=True)

plt.rcParams['font.size'] = 9
plt.rcParams['axes.unicode_minus'] = False

china = gpd.read_file(CN)
china_raw = china[china['name'] != '']

long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv', parse_dates=['date'])
long['year'] = long['date'].dt.year
long['cx'] = np.floor(long['Longitude']).astype(int)
long['cy'] = np.floor(long['Latitude']).astype(int)

INDS = ['WT', 'DO', 'TN', 'TP']
CNAMES = {'WT': 'Water temperature', 'DO': 'Dissolved oxygen',
          'TN': 'Total nitrogen', 'TP': 'Total phosphorus'}
UNITS = {'WT': '°C', 'DO': 'mg·L⁻¹', 'TN': 'mg·L⁻¹', 'TP': 'mg·L⁻¹'}
TITLES = {'WT': '(a) WT', 'DO': '(b) DO', 'TN': '(c) TN', 'TP': '(d) TP'}

# jet 式离散色带（仿原文）
JET6 = ['#0000c8', '#0064ff', '#00c8ff', '#00ff64', '#c8ff00', '#ff9600', '#ff0000']
JET7 = ['#0000a0', '#0032ff', '#00a0ff', '#00ffc8', '#a0ff00', '#ffb400', '#ff3200']

def draw_cell(ax, cx, cy, val, cmap, norm):
    ax.add_patch(mpatches.Rectangle((cx, cy), 1, 1, facecolor=cmap(norm(val)),
                                    edgecolor='none', zorder=2))

def draw_base(ax):
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.4, zorder=3)
    ax.set_xlim(73.5, 135.5)
    ax.set_ylim(17.0, 53.7)
    xt = np.arange(80, 131, 10)
    yt = np.arange(20, 51, 10)
    ax.set_xticks(xt); ax.set_xticklabels([f'{v}°E' for v in xt], fontsize=8)
    ax.set_yticks(yt); ax.set_yticklabels([f'{v}°N' for v in yt], fontsize=8)
    ax.set_aspect('equal', adjustable='box')
    # 指北针
    ax.annotate('N', xy=(0.035, 0.955), xycoords='axes fraction', ha='center',
                fontsize=11, fontweight='bold')
    ax.annotate('', xy=(0.035, 0.925), xytext=(0.035, 0.86),
                xycoords='axes fraction',
                arrowprops=dict(arrowstyle='-|>', color='k', lw=1.2))
    # 比例尺
    ax.plot([0.30, 0.46], [0.045, 0.045], transform=ax.transAxes, color='k', lw=2)
    ax.plot([0.38, 0.38], [0.045, 0.045], transform=ax.transAxes, color='k', lw=2)
    ax.text(0.30, 0.055, '0', transform=ax.transAxes, ha='center', fontsize=7.5)
    ax.text(0.38, 0.055, '400', transform=ax.transAxes, ha='center', fontsize=7.5)
    ax.text(0.46, 0.055, '800 km', transform=ax.transAxes, ha='center', fontsize=7.5)

def class_bins(values, n=6, pct=None):
    pct = pct or [2, 18, 36, 55, 75, 98]
    edges = np.nanpercentile(values, [0] + pct + [100])
    edges = np.unique(np.round(edges, 3))
    return edges

def rate_bins(values, n=6):
    vmax = np.nanpercentile(np.abs(values), 95)
    vmax = max(vmax, 1e-9)
    edges = np.linspace(-vmax, vmax, n + 1)
    edges = np.round(edges, 4)
    edges = np.unique(np.insert(edges, np.searchsorted(edges, 0), 0.0))
    return edges

def panel_grid(ax, cell_vals, cmap_obj, norm):
    for (cx, cy), v in cell_vals.items():
        draw_cell(ax, cx, cy, v, cmap_obj, norm)
    draw_base(ax)

def panel_legend(ax, edges, cmap_obj, norm, label):
    """面板内右下角的分级图例（仿原文）"""
    lax = ax.inset_axes([0.745, 0.055, 0.245, 0.26], transform=ax.transAxes)
    n = len(edges) - 1
    for i in range(n):
        c = cmap_obj(norm((edges[i] + edges[i + 1]) / 2))
        lax.add_patch(mpatches.Rectangle((0, i / n), 0.22, 1 / n, facecolor=c,
                                         transform=lax.transAxes))
        lax.text(0.26, (i + 0.5) / n, f'{edges[i]:g}~{edges[i+1]:g}',
                 transform=lax.transAxes, va='center', fontsize=6.8)
    lax.set_xlim(0, 1); lax.set_ylim(0, 1)
    lax.axis('off')
    lax.set_title(label, fontsize=7.5, pad=1)

# ---------- 数据准备 ----------
# 每湖多年平均 -> 每格平均（多年平均浓度）
lake_mean = long.groupby(['Site', 'cx', 'cy'])[INDS].mean().reset_index()
cell_mean = lake_mean.groupby(['cx', 'cy'])[INDS].mean()
# 每湖年变化速率（年均值对年份 OLS 斜率）-> 每格平均
def lake_slope(g, ind):
    ym = g.groupby('year')[ind].mean()
    if len(ym) < 4:
        return np.nan
    return np.polyfit(ym.index.values, ym.values, 1)[0]
slopes = {}
for ind in INDS:
    slopes[ind] = long.groupby(['Site', 'cx', 'cy']).apply(
        lambda g: lake_slope(g, ind), include_groups=False).rename('slope').reset_index()
    slopes[ind] = slopes[ind].dropna()

# ---------- 图 A：多年平均浓度网格图 ----------
fig, axes = plt.subplots(2, 2, figsize=(15.5, 12))
for ax, ind in zip(axes.flat, INDS):
    vals = cell_mean[ind]
    edges = class_bins(vals.values, 6)
    cmap = ListedColormap(JET6[:len(edges) - 1] if len(edges) - 1 <= 7 else JET7)
    norm = BoundaryNorm(edges, cmap.N)
    panel_grid(ax, vals.to_dict(), cmap, norm)
    ax.set_title(TITLES[ind].split(' ')[0] + '  ' + CNAMES[ind], loc='left',
                 fontsize=12, fontweight='bold')
    panel_legend(ax, edges, cmap, norm, f'mean {ind} ({UNITS[ind]})')
fig.suptitle('Mean water-quality concentrations in 1.0° grids (2016–2023)', fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.97])
fig.savefig(f'{OUT}/grid_mean_concentration.png', dpi=200)
print('grid_mean_concentration.png')

# ---------- 图 B：年变化速率网格图 ----------
fig, axes = plt.subplots(2, 2, figsize=(15.5, 12))
for ax, ind in zip(axes.flat, INDS):
    s = slopes[ind]
    cell_rate = s.groupby(['cx', 'cy'])['slope'].mean()
    edges = rate_bins(cell_rate.values, 6)
    cmap = ListedColormap(JET6[:len(edges) - 1] if len(edges) - 1 <= 7 else JET7)
    norm = BoundaryNorm(edges, cmap.N)
    panel_grid(ax, cell_rate.to_dict(), cmap, norm)
    ax.set_title(TITLES[ind].split(' ')[0] + '  change rate of ' + CNAMES[ind],
                 loc='left', fontsize=12, fontweight='bold')
    panel_legend(ax, edges, cmap, norm, f'{ind} rate ({UNITS[ind]}·yr⁻¹)')
fig.suptitle('Annual change rate of water quality in 1.0° grids (2016–2023)',
             fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.97])
fig.savefig(f'{OUT}/grid_change_rate.png', dpi=200)
print('grid_change_rate.png')
print('done ->', OUT)
