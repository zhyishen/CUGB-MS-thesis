# -*- coding: utf-8 -*-
"""MK v10：仿 TGRA (MDPI Atmosphere 2018) —— 三角方向=趋势方向，
三角大小按 |MK_Z| 分三档（对应 p<0.05 / p<0.01 / p<0.001），
不显著为灰色小点。输出 figs/versions/mk_v10_zsize/
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'E:/mycode/CUGB-MS-thesis/code/plotting/china.json'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/versions'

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

from shapely.geometry import box, LineString

def frame_with_geo_labels(ax):
    ax.set_xlim(FX0, FX1); ax.set_ylim(FY0, FY1)
    ax.set_aspect('equal')
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_color('#333333'); sp.set_linewidth(0.8)
    ax.set_xticks([]); ax.set_yticks([])
    ax.text((FX0 + FX1) / 2, FY1 + 215_000, 'Longitude',
            ha='center', va='bottom', fontsize=10.5)
    ax.text(FX0 - 215_000, (FY0 + FY1) / 2, 'Latitude',
            ha='center', va='center', rotation=90, fontsize=10.5)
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
                fontsize=9)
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
                fontsize=9)


def draw_scalebar(ax):
    sx = (FX0 + FX1) / 2 - 4e5
    sy = FY0 + (FY1 - FY0) * 0.055
    ax.plot([sx, sx + 4e5], [sy, sy], color='k', lw=3, zorder=4)
    ax.plot([sx + 4e5, sx + 8e5], [sy, sy], color='k', lw=3, zorder=4,
            alpha=0.35)
    ax.text(sx, sy + 6e4, '0', ha='center', va='bottom', fontsize=9)
    ax.text(sx + 4e5, sy + 6e4, '400', ha='center', va='bottom', fontsize=9)
    ax.text(sx + 8e5, sy + 6e4, '800 km', ha='center', va='bottom', fontsize=9)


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


tm = pd.read_csv(f'{DATA}/trend_matrix.csv')
p_all = gpd.GeoSeries([Point(x, y) for x, y in zip(tm['Longitude'],
                                                   tm['Latitude'])],
                      crs='EPSG:4326').to_crs(ALBERS)
tm = tm.assign(px=p_all.x.values, py=p_all.y.values)

# |Z| 三档：1.96/2.58/3.29 ≈ p<0.05 / 0.01 / 0.001
BINS = [(1.96, 2.58, 70, '1.96–2.58 (p<0.05)'),
        (2.58, 3.29, 150, '2.58–3.29 (p<0.01)'),
        (3.29, np.inf, 260, '≥3.29 (p<0.001)')]

for ind in INDS:
    sub = tm[tm['indicator'] == ind]
    no = sub[~sub['significant']]
    sig = sub[sub['significant']].copy()
    sig['az'] = sig['MK_Z'].abs()

    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    ax.scatter(no['px'], no['py'], s=14, c='#c7c7c7', marker='o',
               edgecolors='none', zorder=2)
    handles = [Line2D([], [], marker='o', color='none', markerfacecolor='#c7c7c7',
                      markersize=5, label=f'no trend (n={len(no)})')]
    for trend, marker, color, name in (('increasing', '^', '#d7301f', 'increasing'),
                                       ('decreasing', 'v', '#225ea8', 'decreasing')):
        st = sig[sig['trend'] == trend]
        first = True
        for lo, hi, size, plab in BINS:
            ss = st[(st['az'] >= lo) & (st['az'] < hi)]
            if len(ss):
                ax.scatter(ss['px'], ss['py'], s=size, c=color, marker=marker,
                           edgecolors='white', linewidths=0.5, zorder=4)
            if first:
                handles.append(Line2D([], [], marker=marker, color='none',
                                      markerfacecolor=color,
                                      markeredgecolor='white', markersize=9,
                                      label=f'{name} (sig.) (n={len(st)})'))
                first = False
    # 大小图例（用中性灰色三角表示档位）
    for lo, hi, size, plab in BINS:
        handles.append(Line2D([], [], marker='^', color='none',
                              markerfacecolor='#969696',
                              markeredgecolor='white',
                              markersize=np.sqrt(size),
                              label=f'|Z| = {plab}'))
    ax.legend(handles=handles, loc='lower left', fontsize=9, framealpha=0.95,
              labelspacing=0.9)

    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    ax.set_title(f'Mann–Kendall trend of {CNAMES[ind]} (size = significance)',
                 loc='left', fontsize=12.5, fontweight='bold', pad=46)
    fig.subplots_adjust(top=0.88)
    os.makedirs(f'{OUT}/mk_v10_zsize', exist_ok=True)
    fig.savefig(f'{OUT}/mk_v10_zsize/fig_mk_{ind}.png', dpi=300)
    plt.close(fig)
    print(f'mk_v10_zsize/fig_mk_{ind}.png')
print('done')
