# -*- coding: utf-8 -*-
"""图件多版本对比（供挑选）：
MK 趋势图：
  v2_triangle     经典站点符号版（▲显著升 ▼显著降 ·不显著）
  v3_slope_sig    斜率连续色点 + 显著性黑边
  v4_grid_sig     斜率网格填色 + 显著性三角叠加（MK 与 Sen 合一）
聚类图：
  cluster_v2_spaghetti  分簇×分指标 spaghetti 形态网格（仿 Lee 2020 Water）
  cluster_v3_radar      地图 + 特征雷达图 + 簇规模条形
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
from matplotlib.colors import ListedColormap, BoundaryNorm, TwoSlopeNorm

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'E:/mycode/CUGB-MS-thesis/code/plotting/china.json'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/versions'

ALBERS = ('+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 '
          '+datum=WGS84 +units=m +no_defs')
CELL = 200_000.0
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


def new_map():
    return plt.subplots(figsize=(10.5, 8.5))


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


def nice(x):
    if x == 0:
        return 0.0
    import math
    exp = math.floor(math.log10(abs(x)))
    return round(x, -exp + 1)


JET6 = ['#0000c8', '#0064ff', '#00c8ff', '#00ff64', '#c8ff00', '#ff9600',
        '#ff0000']


def plot_grid_cells(ax, cell_vals, cmap, norm):
    for (cx, cy), v in cell_vals.items():
        v = min(max(v, norm.boundaries[0]), norm.boundaries[-1])
        ax.add_patch(plt.Rectangle((cx * CELL, cy * CELL), CELL, CELL,
                                   facecolor=cmap(norm(v)), edgecolor='none',
                                   zorder=2))


def legend_bars_bl(ax, edges, cmap, norm, label):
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


tm = pd.read_csv(f'{DATA}/trend_matrix.csv')
p_all = proj_points(tm['Longitude'], tm['Latitude'])
tm = tm.assign(px=p_all.x.values, py=p_all.y.values)
tm['cx'] = np.floor(tm['px'] / CELL).astype(int)
tm['cy'] = np.floor(tm['py'] / CELL).astype(int)

# ============ MK v2：经典站点符号版 ============
for ind in INDS:
    sub = tm[tm['indicator'] == ind]
    sig_up = sub[sub['trend'] == 'increasing']
    sig_dn = sub[sub['trend'] == 'decreasing']
    no = sub[sub['trend'] == 'no trend']
    fig, ax = new_map()
    ax.scatter(no['px'], no['py'], s=16, c='#c7c7c7', marker='o',
               edgecolors='none', zorder=2, label=f'no trend (n={len(no)})')
    ax.scatter(sig_up['px'], sig_up['py'], s=64, c='#d7301f', marker='^',
               edgecolors='white', linewidths=0.5, zorder=4,
               label=f'increasing (sig.) (n={len(sig_up)})')
    ax.scatter(sig_dn['px'], sig_dn['py'], s=64, c='#225ea8', marker='v',
               edgecolors='white', linewidths=0.5, zorder=4,
               label=f'decreasing (sig.) (n={len(sig_dn)})')
    ax.legend(loc='lower left', fontsize=9, framealpha=0.95)
    finish_map(fig, ax,
               f'Mann–Kendall trend test of {CNAMES[ind]} '
               f'(AR(1) pre-whitened, α=0.05)',
               f'mk_v2_triangle/fig_mk_{ind}.png')

# ============ MK v3：斜率连续色点 + 显著性黑边 ============
for ind in INDS:
    sub = tm[tm['indicator'] == ind]
    vmax = nice(np.abs(sub['sen_slope']).max())
    norm = TwoSlopeNorm(vmin=-vmax, vcenter=0, vmax=vmax)
    cmap = plt.get_cmap('RdBu_r')
    fig, ax = new_map()
    no = sub[~sub['significant']]
    sig = sub[sub['significant']]
    ax.scatter(no['px'], no['py'], s=22, c=no['sen_slope'], cmap=cmap,
               norm=norm, marker='o', edgecolors='white', linewidths=0.3,
               alpha=0.75, zorder=2)
    sc = ax.scatter(sig['px'], sig['py'], s=64, c=sig['sen_slope'], cmap=cmap,
                    norm=norm, marker='o', edgecolors='black', linewidths=1.1,
                    zorder=4)
    # 图例：色条 + 显著性说明
    cax = ax.inset_axes([0.045, 0.06, 0.20, 0.035], transform=ax.transAxes)
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap),
                      cax=cax, orientation='horizontal')
    cb.ax.tick_params(labelsize=7.5)
    cb.set_label(f'Sen slope ({ind}/month)', fontsize=8.5)
    ax.text(0.05, 0.115, 'black edge = significant (p<0.05)',
            transform=ax.transAxes, fontsize=8.5)
    finish_map(fig, ax,
               f"Sen's slope with MK significance of {CNAMES[ind]} "
               f'(α=0.05)',
               f'mk_v3_slope_sig/fig_mk_{ind}.png')

# ============ MK v4：斜率网格填色 + 显著性三角叠加 ============
for ind in INDS:
    sub = tm[tm['indicator'] == ind]
    cell = sub.groupby(['cx', 'cy'])['sen_slope'].mean()
    vmax = nice(max(abs(cell.min()), abs(cell.max())))
    edges = np.linspace(-vmax, vmax, 7)
    edges = np.unique(np.round(edges, 4))
    cmap = ListedColormap(JET6[:len(edges) - 1])
    norm = BoundaryNorm(edges, cmap.N)
    fig, ax = new_map()
    plot_grid_cells(ax, cell.to_dict(), cmap, norm)
    legend_bars_bl(ax, edges, cmap, norm, f'{ind}/month')
    sig_up = sub[sub['trend'] == 'increasing']
    sig_dn = sub[sub['trend'] == 'decreasing']
    ax.scatter(sig_up['px'], sig_up['py'], s=58, c='none', marker='^',
               edgecolors='#252525', linewidths=0.9, zorder=4,
               label=f'increasing (sig.) (n={len(sig_up)})')
    ax.scatter(sig_dn['px'], sig_dn['py'], s=58, c='none', marker='v',
               edgecolors='#252525', linewidths=0.9, zorder=4,
               label=f'decreasing (sig.) (n={len(sig_dn)})')
    ax.legend(loc='upper left', fontsize=8.5, framealpha=0.95)
    finish_map(fig, ax,
               f"Sen's slope (grid) and MK significance (markers): "
               f'{CNAMES[ind]}',
               f'mk_v4_grid_sig/fig_mk_{ind}.png')

# ============ 聚类 v2：spaghetti 形态网格（仿 Lee 2020 Water Fig.8） ============
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'DejaVu Sans']
cl = pd.read_csv(f'{DATA}/cluster_results.csv')
long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv',
                   parse_dates=['date'])
merged = long.merge(cl[['Site', 'cluster']], on='Site', how='inner')
n0 = int((cl['cluster'] == 0).sum())
n1 = int((cl['cluster'] == 1).sum())
C = {0: '#1b9e77', 1: '#d95f02'}
CN_CLS = {0: f'平稳型（{n0} 湖）', 1: f'高波动型（{n1} 湖）'}
ROWS = [('WT_norm', '水温'), ('DO_norm', '溶解氧'),
        ('TN_norm', '总氮'), ('TP_norm', '总磷')]

fig, axes = plt.subplots(4, 2, figsize=(12, 12), sharex=True)
for i in range(4):                       # 同一指标两簇共用 y 轴，横向可比
    axes[i, 0].sharey(axes[i, 1])
    axes[i, 1].tick_params(labelleft=False)
for j, k in enumerate((0, 1)):
    sub_c = merged[merged['cluster'] == k]
    for i, (col, cname) in enumerate(ROWS):
        ax = axes[i, j]
        for site, g in sub_c.groupby('Site'):
            ax.plot(g['date'], g[col], color=C[k], lw=0.4, alpha=0.12)
        m = sub_c.groupby('date')[col].mean()
        ax.plot(m.index, m.values, color='black', lw=1.8)
        ax.grid(alpha=0.3)
        ax.tick_params(labelsize=9)
        # 按行（指标）裁掉极端离群尖峰，避免纵轴被拉空
        hi = merged[col].quantile(0.995)
        ax.set_ylim(bottom=0, top=hi * 1.05)
        if j == 0:
            ax.set_ylabel(f'{cname}（归一化）', fontsize=10.5)
        if i == 0:
            ax.set_title(f'{CN_CLS[k]}', fontsize=13, fontweight='bold',
                         color=C[k])
        if i == 3:
            ax.set_xlabel('月份', fontsize=10)
            for lb in ax.get_xticklabels():
                lb.set_rotation(30); lb.set_ha('right')
fig.suptitle('两类湖泊的逐湖水质序列（细线）与簇内均值（黑线）',
             fontsize=14, fontweight='bold')
fig.tight_layout(rect=[0, 0, 1, 0.965])
fig.savefig(f'{OUT}/cluster_v2_spaghetti.png', dpi=300)
plt.close(fig)
print('cluster_v2_spaghetti.png')

# ============ 聚类 v3：地图 + 特征雷达图 + 簇规模 ============
feats = pd.read_csv(f'{DATA}/cluster_features.csv')
fm = feats.merge(cl[['Site', 'cluster']], on='Site')
FEATS6 = [('WT_annual_amp', '水温年振幅'), ('WT_diff_std', '水温月际波动'),
          ('DO_diff_std', 'DO 月际波动'), ('TN_diff_std', 'TN 月际波动'),
          ('TP_resid_std', 'TP 波动强度'), ('DO_annual_amp', 'DO 年振幅')]
Z = fm[[f for f, _ in FEATS6]].copy()
Z = (Z - Z.mean()) / Z.std(ddof=1)
Z['cluster'] = fm['cluster'].values
zc = Z.groupby('cluster').mean()

fig = plt.figure(figsize=(16.5, 8.6))
gs = fig.add_gridspec(2, 2, width_ratios=[1.35, 1.0], height_ratios=[1, 1],
                      wspace=0.05, hspace=0.35)

# 左：地图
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

# 右上：雷达图（特征 z 分数簇均值）
axr = fig.add_subplot(gs[0, 1], projection='polar')
labels = [n for _, n in FEATS6]
ang = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
ang += ang[:1]
for k in (0, 1):
    vals = zc.loc[k].values.tolist()
    vals += vals[:1]
    axr.plot(ang, vals, color=C[k], lw=2, label=CN_CLS[k])
    axr.fill(ang, vals, color=C[k], alpha=0.15)
axr.set_xticks(ang[:-1])
axr.set_xticklabels(labels, fontsize=10)
axr.set_title('簇特征轮廓（z 分数均值）', fontsize=12.5, pad=18)
axr.legend(fontsize=9.5, loc='lower right', bbox_to_anchor=(1.25, -0.08))
axr.grid(alpha=0.4)

# 右下：簇规模条形
axb = fig.add_subplot(gs[1, 1])
sizes = [n0, n1]
bars = axb.barh([CN_CLS[0], CN_CLS[1]], sizes, color=[C[0], C[1]],
                height=0.5)
for b, v in zip(bars, sizes):
    axb.text(v + 4, b.get_y() + b.get_height() / 2, f'{v} 湖（{v/372:.0%}）',
             va='center', fontsize=11)
axb.set_xlim(0, 320)
axb.set_xlabel('湖泊数', fontsize=10.5)
axb.set_title('簇规模', fontsize=12.5)
axb.grid(axis='x', alpha=0.3)
fig.savefig(f'{OUT}/cluster_v3_radar.png', dpi=300,
            bbox_inches='tight')
plt.close(fig)
print('cluster_v3_radar.png')
print('done')
