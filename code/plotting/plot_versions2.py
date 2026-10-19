# -*- coding: utf-8 -*-
"""图件多版本·第二批：
MK v5_siglevel   显著性等级分色（p<0.01 深色 / p<0.05 浅色 / 不显著灰，三角表方向）
                 —— 仿 Ren et al. 2023 RS 的 significance-level map 思路
MK v6_bubble     气泡版：大小 ∝ |Sen 斜率|，方向/颜色表趋势，空心=不显著
cluster_v4_box   地图 + 分簇特征箱线图（仿 Lee 2020 Water Fig.6/7 箱线版）
输出：figs/versions/
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box, LineString, Point
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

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


def proj_points(lon, lat):
    return gpd.GeoSeries([Point(x, y) for x, y in zip(lon, lat)],
                         crs='EPSG:4326').to_crs(ALBERS)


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


def finish_map(fig, ax, title, outname):
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    ax.set_title(title, loc='left', fontsize=13, fontweight='bold', pad=46)
    fig.subplots_adjust(top=0.88)
    os.makedirs(os.path.dirname(f'{OUT}/{outname}'), exist_ok=True)
    fig.savefig(f'{OUT}/{outname}', dpi=300)
    plt.close(fig)
    print(outname)


tm = pd.read_csv(f'{DATA}/trend_matrix.csv')
p_all = proj_points(tm['Longitude'], tm['Latitude'])
tm = tm.assign(px=p_all.x.values, py=p_all.y.values)

# ============ MK v5：显著性等级分色 ============
# 方向用三角形状，显著性等级用深浅：p<0.01 深色、0.01–0.05 浅色、不显著灰点
LV = {'up01': ('#a50f15', 'sig. increasing, p<0.01'),
      'up05': ('#fb6a4a', 'sig. increasing, p<0.05'),
      'no': ('#c7c7c7', 'no trend'),
      'dn05': ('#6baed6', 'sig. decreasing, p<0.05'),
      'dn01': ('#08519c', 'sig. decreasing, p<0.01')}


def lv_cat(r):
    if not r['significant']:
        return 'no'
    if r['trend'] == 'increasing':
        return 'up01' if r['MK_P'] < 0.01 else 'up05'
    return 'dn01' if r['MK_P'] < 0.01 else 'dn05'


for ind in INDS:
    sub = tm[tm['indicator'] == ind].copy()
    sub['lv'] = sub.apply(lv_cat, axis=1)
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    for key in ['no', 'dn05', 'up05', 'dn01', 'up01']:   # 灰色垫底
        s = sub[sub['lv'] == key]
        if len(s) == 0:
            continue
        color, name = LV[key]
        marker = 'o' if key == 'no' else ('^' if key.startswith('up') else 'v')
        size = 15 if key == 'no' else (72 if key.endswith('01') else 52)
        lw = 0.9 if key.endswith('01') else 0.5
        ax.scatter(s['px'], s['py'], s=size, c=color, marker=marker,
                   edgecolors='black' if key != 'no' else 'none',
                   linewidths=lw, zorder=4 if key != 'no' else 2,
                   label=f'{name} (n={len(s)})')
    ax.legend(loc='upper left', fontsize=8.5, framealpha=0.95)
    finish_map(fig, ax,
               f'MK significance levels of {CNAMES[ind]} trend '
               f'(AR(1) pre-whitened)',
               f'mk_v5_siglevel/fig_mk_{ind}.png')

# ============ MK v6：气泡版（大小∝|Sen 斜率|） ============
for ind in INDS:
    sub = tm[tm['indicator'] == ind].copy()
    amax = np.abs(sub['sen_slope']).max()
    sub['bs'] = 14 + 260 * np.abs(sub['sen_slope']) / amax
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    no = sub[~sub['significant']]
    ax.scatter(no['px'], no['py'], s=no['bs'], facecolors='none',
               edgecolors='#969696', linewidths=0.6, zorder=2,
               label=f'no trend (n={len(no)})')
    for tr, color, marker, name in (('increasing', '#d7301f', '^',
                                     'increasing (sig.)'),
                                    ('decreasing', '#225ea8', 'v',
                                     'decreasing (sig.)')):
        s = sub[sub['trend'] == tr]
        ax.scatter(s['px'], s['py'], s=s['bs'], c=color, marker=marker,
                   edgecolors='black', linewidths=0.5, zorder=4,
                   label=f'{name} (n={len(s)})')
    ax.legend(loc='lower left', fontsize=9, framealpha=0.95)
    ax.text(0.05, 0.135, 'bubble size ∝ |Sen slope|',
            transform=ax.transAxes, fontsize=9)
    finish_map(fig, ax,
               f"Sen's slope magnitude and MK significance: {CNAMES[ind]}",
               f'mk_v6_bubble/fig_mk_{ind}.png')

# ============ cluster v4：地图 + 分簇特征箱线图 ============
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'DejaVu Sans']
cl = pd.read_csv(f'{DATA}/cluster_results.csv')
feats = pd.read_csv(f'{DATA}/cluster_features.csv')
fm = feats.merge(cl[['Site', 'cluster']], on='Site')
n0 = int((cl['cluster'] == 0).sum())
n1 = int((cl['cluster'] == 1).sum())
C = {0: '#1b9e77', 1: '#d95f02'}
CN_CLS = {0: f'平稳型（{n0} 湖）', 1: f'高波动型（{n1} 湖）'}
FEATS4 = [('WT_annual_amp', '水温年振幅'), ('DO_diff_std', 'DO 月际波动'),
          ('TN_diff_std', 'TN 月际波动'), ('TP_resid_std', 'TP 波动强度')]

fig = plt.figure(figsize=(16.5, 8.8))
gs = fig.add_gridspec(2, 3, width_ratios=[1.5, 0.75, 0.75],
                      wspace=0.18, hspace=0.4)

axm = fig.add_subplot(gs[:, 0])
pts = proj_points(cl['Longitude'], cl['Latitude'])
clp = cl.assign(px=pts.x.values, py=pts.y.values)
for k in (0, 1):
    sub = clp[clp['cluster'] == k]
    axm.scatter(sub['px'], sub['py'], s=58, c=C[k], edgecolors='white',
                linewidths=0.7, zorder=3, label=CN_CLS[k])
china_raw.boundary.plot(ax=axm, color='#333333', linewidth=0.5, zorder=2)
frame_with_geo_labels(axm)
draw_scalebar(axm)
draw_inset(axm)
axm.legend(loc='lower left', fontsize=11, framealpha=0.95)
axm.set_title('两类湖泊的空间分布', loc='left', fontsize=14,
              fontweight='bold', pad=46)

for i, (col, cname) in enumerate(FEATS4):
    ax = fig.add_subplot(gs[i // 2, 1 + i % 2])
    data = [fm.loc[fm['cluster'] == k, col] for k in (0, 1)]
    bp = ax.boxplot(data, patch_artist=True, widths=0.55,
                    medianprops=dict(color='black', lw=1.6),
                    showfliers=False)
    for patch, k in zip(bp['boxes'], (0, 1)):
        patch.set_facecolor(C[k])
        patch.set_alpha(0.75)
    ax.set_xticks([1, 2])
    ax.set_xticklabels(['平稳型', '高波动型'], fontsize=10.5)
    ax.set_title(cname, fontsize=12)
    ax.grid(axis='y', alpha=0.3)
fig.suptitle('两类湖泊的特征对比（箱线图，剔除离群点显示）', x=0.62,
             fontsize=13.5, fontweight='bold')
fig.savefig(f'{OUT}/cluster_v4_box.png', dpi=300, bbox_inches='tight')
plt.close(fig)
print('cluster_v4_box.png')
print('done')
