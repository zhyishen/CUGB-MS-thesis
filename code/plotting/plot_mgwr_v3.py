# -*- coding: utf-8 -*-
"""MGWR v3：显著遮蔽版
- 显著湖（|t|>1.96）：系数分位数分档色点（RdBu_r）
- 不显著湖：灰点
模板与 mk_v3_slope_sig（Sen 图）一致：ALBERS 投影、经纬刻度框、
比例尺、南海诸岛 inset。
输入：outputs/ch3_1_Lakedata/mgwr_tvalues.csv（mgwr_rerun_t.py 生成）
输出：figs/versions/mgwr_v3_sigmask/fig_mgwr_{WT,DO,TN,TP}.png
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
OUT = r'E:/mycode/CUGB-MS-thesis/figs/versions/mgwr_v3_sigmask'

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
PCTS = [0, 25, 50, 75, 100]     # |coef| 分位数，零点镜像 → 8 档（每侧 4 档）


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


tv = pd.read_csv(f'{DATA}/mgwr_tvalues.csv')
p_all = proj_points(tv['Longitude'], tv['Latitude'])
tv = tv.assign(px=p_all.x.values, py=p_all.y.values)

os.makedirs(OUT, exist_ok=True)
for ind in INDS:
    sub = tv[tv['indicator'] == ind]
    sig = sub[sub['sig_baseline']]
    nos = sub[~sub['sig_baseline']]
    # 分档边界：|系数| 分位数关于零点镜像 → 零锚定发散色标，
    # 单符号数据（TN/TP 全负）只用到蓝侧，近零为浅色，不会误导成"正值红"
    pa = np.percentile(np.abs(sig['local_baseline_mean']), PCTS)
    edges = np.unique(np.concatenate([-pa[::-1], [0.0], pa]))
    cmap = ListedColormap(
        plt.get_cmap('RdBu_r')(np.linspace(0.05, 0.95, len(edges) - 1)))
    norm = BoundaryNorm(edges, cmap.N)
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    ax.scatter(nos['px'], nos['py'], s=16, c='#c7c7c7', marker='o',
               edgecolors='none', zorder=2)
    ax.scatter(sig['px'], sig['py'], s=64, c=sig['local_baseline_mean'],
               cmap=cmap, norm=norm, marker='o', edgecolors='black',
               linewidths=0.7, zorder=4)
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    # 左下分档图例（只画有数据的档） + 灰点说明
    codes = np.digitize(sig['local_baseline_mean'], edges[1:-1])
    used = sorted(set(codes))
    lax = ax.inset_axes([0.045, 0.075, 0.21, 0.24], transform=ax.transAxes)
    m = len(used)
    for r, i in enumerate(reversed(used)):
        c = cmap(norm((edges[i] + edges[i + 1]) / 2))
        lax.add_patch(plt.Rectangle((0, (m - 1 - r) / m), 0.20, 1 / m,
                                    facecolor=c, transform=lax.transAxes))
        lax.text(0.24, (m - 1 - r + 0.5) / m,
                 f'({edges[i]:.3g}, {edges[i + 1]:.3g}]',
                 transform=lax.transAxes, va='center', fontsize=8)
    lax.set_xlim(0, 1); lax.set_ylim(0, 1)
    lax.axis('off')
    lax.set_title('local coefficient', fontsize=9, pad=3)
    ax.scatter([], [], s=40, c='#c7c7c7', marker='o', edgecolors='none',
               label=f'not significant ($|t|$<1.96, n={len(nos)})')
    ax.legend(loc='lower left', bbox_to_anchor=(0.035, 0.005), fontsize=8.5,
              frameon=False)
    ax.set_title(f'MGWR local coefficients of baseline mean: {CNAMES[ind]}\n'
                 f'(colored = significant, $|t|$>1.96, n={len(sig)}; '
                 f'gray = not significant, n={len(nos)})',
                 loc='left', fontsize=12.5, fontweight='bold', pad=46)
    fig.subplots_adjust(top=0.87)
    fig.savefig(f'{OUT}/fig_mgwr_{ind}.png', dpi=300)
    plt.close(fig)
    print(f'fig_mgwr_{ind}.png  sig={len(sig)}/{len(sub)}')
print('done')
