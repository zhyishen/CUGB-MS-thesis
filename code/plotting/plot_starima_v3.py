# -*- coding: utf-8 -*-
"""STARIMA 逐湖一步拟合 R² 站点版 v3（SciData 风格）
- 地图：站点色点，RdYlGn（红=低 R² → 绿=高 R²），5 档；R²<0 灰点
- 右侧面板：各档湖泊数直方图（含灰色失效柱），兼作图例
模板：ALBERS、经纬刻度框、比例尺、南海 inset。
输入：outputs/ch3_1_Lakedata/starima_r2_by_lake.csv + trend_matrix.csv
输出：figs/versions/starima_v3_rdyign/fig_starima_{WT,DO,TN,TP}.png
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box, LineString, Point
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'E:/mycode/CUGB-MS-thesis/code/plotting/china.json'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/versions/starima_v3_rdyign'

ALBERS = ('+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 '
          '+datum=WGS84 +units=m +no_defs')
plt.rcParams['font.size'] = 11
plt.rcParams['axes.unicode_minus'] = False

china = gpd.read_file(CN)
china_raw = china[china['name'] != ''].to_crs(ALBERS)
china_nh = china[china['name'] == ''].to_crs(ALBERS)
XB0, YB0, XB1, YB1 = china_raw.total_bounds
FX0, FX1 = XB0 - 120_000, XB1 + 120_000
FY0, FY1 = YB0 - 150_000, YB1 + 150_000

INDS = ['WT', 'DO', 'TN', 'TP']
CNAMES = {'WT': 'Water temperature', 'DO': 'Dissolved oxygen',
          'TN': 'Total nitrogen', 'TP': 'Total phosphorus'}
EDGES = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
NB = len(EDGES) - 1
COLORS = list(plt.get_cmap('RdYlGn')(np.linspace(0.10, 0.92, NB)))
CMAP = ListedColormap(COLORS)
NORM = BoundaryNorm(EDGES, CMAP.N)
GRAY = '#bdbdbd'


def proj_points(lon, lat):
    return gpd.GeoSeries([Point(x, y) for x, y in zip(lon, lat)],
                         crs='EPSG:4326').to_crs(ALBERS)


def frame_with_geo_labels(ax, labsize=9):
    ax.set_xlim(FX0, FX1)
    ax.set_ylim(FY0, FY1)
    ax.set_aspect('equal')
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_color('#333333'); sp.set_linewidth(0.8)
    ax.set_xticks([]); ax.set_yticks([])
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
        ax.text(x, FY1 + 90_000, f'{lon}°E', ha='center', va='bottom',
                fontsize=labsize)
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
        ax.text(FX0 - 90_000, y, f'{lat}°N', ha='right', va='center',
                fontsize=labsize)


def draw_scalebar(ax, fs=8):
    sx = (FX0 + FX1) / 2 - 4e5
    sy = FY0 + (FY1 - FY0) * 0.055
    ax.plot([sx, sx + 4e5], [sy, sy], color='k', lw=2.5, zorder=4)
    ax.plot([sx + 4e5, sx + 8e5], [sy, sy], color='k', lw=2.5, zorder=4,
            alpha=0.35)
    ax.text(sx, sy + 6e4, '0', ha='center', va='bottom', fontsize=fs)
    ax.text(sx + 4e5, sy + 6e4, '400', ha='center', va='bottom', fontsize=fs)
    ax.text(sx + 8e5, sy + 6e4, '800 km', ha='center', va='bottom',
            fontsize=fs)


def draw_inset(ax):
    iax = ax.inset_axes([0.775, 0.05, 0.185, 0.24], transform=ax.transAxes)
    china_raw.boundary.plot(ax=iax, color='#333333', linewidth=0.3)
    china_nh.boundary.plot(ax=iax, color='#333333', linewidth=0.5)
    nh = gpd.GeoSeries([box(105, 2, 123, 25)], crs='EPSG:4326').to_crs(
        ALBERS).iloc[0]
    iax.set_xlim(nh.bounds[0], nh.bounds[2])
    iax.set_ylim(nh.bounds[1], nh.bounds[3])
    iax.set_aspect('equal')
    for sp in iax.spines.values():
        sp.set_visible(True); sp.set_color('#333333'); sp.set_linewidth(0.5)
    iax.set_xticks([]); iax.set_yticks([])


r2 = pd.read_csv(f'{DATA}/starima_r2_by_lake.csv')
tm = pd.read_csv(f'{DATA}/trend_matrix.csv')
coords = tm[tm['indicator'] == 'WT'][['Site', 'Longitude', 'Latitude']]
r2 = r2.merge(coords, on='Site', how='left')
p_all = proj_points(r2['Longitude'], r2['Latitude'])
r2 = r2.assign(px=p_all.x.values, py=p_all.y.values)
r2['R2_clip'] = r2['R2_one_step'].clip(lower=-1.0, upper=1.0)

os.makedirs(OUT, exist_ok=True)
BIN_LABELS = ['<0'] + [f'{EDGES[i]:.1f}–{EDGES[i + 1]:.1f}'
                       for i in range(NB)]
BAR_COLORS = [GRAY] + COLORS
for ind in INDS:
    sub = r2[r2['indicator'] == ind]
    neg = sub[sub['R2_one_step'] < 0]
    pos = sub[sub['R2_one_step'] >= 0]
    counts = [len(neg)] + [int(((pos['R2_one_step'] >= EDGES[i]) &
                                (pos['R2_one_step'] <= EDGES[i + 1])).sum())
                           for i in range(NB)]
    fig = plt.figure(figsize=(12.6, 8.5))
    gs = fig.add_gridspec(1, 2, width_ratios=[3.15, 1.0], wspace=0.03,
                          left=0.02, right=0.98, top=0.82, bottom=0.06)
    ax = fig.add_subplot(gs[0])
    hax = fig.add_subplot(gs[1])
    # ---- 地图 ----
    ax.scatter(neg['px'], neg['py'], s=20, c=GRAY, marker='o',
               edgecolors='#737373', linewidths=0.3, zorder=2)
    ax.scatter(pos['px'], pos['py'], s=64, c=pos['R2_clip'], cmap=CMAP,
               norm=NORM, marker='o', edgecolors='black', linewidths=0.7,
               zorder=4)
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    med = sub['R2_one_step'].median()
    ax.set_title(f'STARIMA one-step-ahead fit: {CNAMES[ind]}\n'
                 f'(per-lake $R^2$, median={med:.2f}; '
                 f'gray = $R^2$<0, no skill, n={len(neg)})',
                 loc='left', fontsize=12.5, fontweight='bold', pad=46)
    # ---- 直方图面板 ----
    ypos = np.arange(len(BIN_LABELS))
    hax.barh(ypos, counts, color=BAR_COLORS, edgecolor='black',
             linewidth=0.6, height=0.72)
    for y, c in zip(ypos, counts):
        hax.text(c + max(counts) * 0.02, y, str(c), va='center', fontsize=9)
    hax.set_yticks(ypos)
    hax.set_yticklabels(BIN_LABELS, fontsize=9.5)
    hax.set_ylim(-0.6, len(BIN_LABELS) - 0.4)
    hax.invert_yaxis()
    hax.set_xlim(0, max(counts) * 1.18)
    hax.set_xlabel('No. of lakes', fontsize=10)
    hax.set_title('per-lake $R^2$ bins', fontsize=10, pad=8)
    hax.grid(axis='x', alpha=0.3)
    hax.tick_params(labelsize=9)
    fig.savefig(f'{OUT}/fig_starima_{ind}.png', dpi=300)
    plt.close(fig)
    print(f'fig_starima_{ind}.png  neg={len(neg)}/{len(sub)}  '
          f'median={med:.3f}  counts={counts}')
print('done')
