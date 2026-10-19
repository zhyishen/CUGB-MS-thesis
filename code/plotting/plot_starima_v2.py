# -*- coding: utf-8 -*-
"""STARIMA 逐湖一步拟合 R² 站点版（替换 200km 网格填色版）
- R²>=0：YlGnBu 顺序色 5 档（0~0.2 ... 0.8~1.0）
- R²<0（一步预测不如用均值，拟合无 skill）：灰点
模板与 mgwr_v3 / mk_v3 一致：ALBERS、经纬刻度框、比例尺、南海 inset。
输入：outputs/ch3_1_Lakedata/starima_r2_by_lake.csv + trend_matrix.csv（坐标）
输出：figs/versions/starima_v2_points/fig_starima_{WT,DO,TN,TP}.png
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
OUT = r'E:/mycode/CUGB-MS-thesis/figs/versions/starima_v2_points'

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
# 极端负值（ss_tot≈0 导致）截断显示：归入 R²<0 类
r2['R2_clip'] = r2['R2_one_step'].clip(lower=-1.0, upper=1.0)

os.makedirs(OUT, exist_ok=True)
cmap = ListedColormap(
    plt.get_cmap('YlGnBu')(np.linspace(0.20, 0.82, len(EDGES) - 1)))
norm = BoundaryNorm(EDGES, cmap.N)
for ind in INDS:
    sub = r2[r2['indicator'] == ind]
    neg = sub[sub['R2_one_step'] < 0]
    pos = sub[sub['R2_one_step'] >= 0]
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    ax.scatter(neg['px'], neg['py'], s=16, c='#c7c7c7', marker='o',
               edgecolors='none', zorder=2)
    ax.scatter(pos['px'], pos['py'], s=64, c=pos['R2_clip'], cmap=cmap,
               norm=norm, marker='o', edgecolors='black', linewidths=0.7,
               zorder=4)
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    # 左下分档图例 + 灰点说明
    lax = ax.inset_axes([0.045, 0.075, 0.16, 0.22], transform=ax.transAxes)
    m = len(EDGES) - 1
    for i in range(m):                      # 高 R² 档排在图例上方
        c = cmap(norm((EDGES[i] + EDGES[i + 1]) / 2))
        lax.add_patch(plt.Rectangle((0, i / m), 0.22, 1 / m,
                                    facecolor=c, transform=lax.transAxes))
        lax.text(0.28, (i + 0.5) / m,
                 f'{EDGES[i]:.1f} – {EDGES[i + 1]:.1f}',
                 transform=lax.transAxes, va='center', fontsize=8.5)
    lax.set_xlim(0, 1); lax.set_ylim(0, 1)
    lax.axis('off')
    lax.set_title(r'one-step $R^2$', fontsize=9, pad=3)
    ax.scatter([], [], s=40, c='#c7c7c7', marker='o', edgecolors='none',
               label=r'$R^2$<0 (no skill, n=%d)' % len(neg))
    ax.legend(loc='lower left', bbox_to_anchor=(0.035, 0.005), fontsize=8.5,
              frameon=False)
    med = sub['R2_one_step'].median()
    ax.set_title(f'STARIMA one-step-ahead fit: {CNAMES[ind]}\n'
                 f'(per-lake $R^2$, median={med:.2f}; '
                 f'gray = $R^2$<0, n={len(neg)})',
                 loc='left', fontsize=12.5, fontweight='bold', pad=46)
    fig.subplots_adjust(top=0.87)
    fig.savefig(f'{OUT}/fig_starima_{ind}.png', dpi=300)
    plt.close(fig)
    print(f'fig_starima_{ind}.png  neg={len(neg)}/{len(sub)}  '
          f'median={med:.3f}')
print('done')
