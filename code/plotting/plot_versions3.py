# -*- coding: utf-8 -*-
"""图件多版本·第三批：
MK v7_quad      四指标 2×2 合版（三角符号，一张图讲完）
MK v8_binned    分档色点 + 显著黑边（v3 的改进：分档避免一片白）
MK v9_idw       IDW 插值连续面 + 显著站点叠加（点→面，看空间格局）
cluster_v5_seasonal  季节气候态曲线（簇均值 ± 簇内 std，4 指标 × 2 簇）
cluster_v6_scatter   特征空间散点（WT 年振幅 × TP 波动强度，看可分性）
ts_quad         四指标时序 2×2 合版
输出：figs/versions/
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm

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
UNITS = {'WT': '°C', 'DO': 'mg·L⁻¹', 'TN': 'mg·L⁻¹', 'TP': 'mg·L⁻¹'}
JET6 = ['#0000c8', '#0064ff', '#00c8ff', '#00ff64', '#c8ff00', '#ff9600',
        '#ff0000']


def proj_points(lon, lat):
    return gpd.GeoSeries([Point(x, y) for x, y in zip(lon, lat)],
                         crs='EPSG:4326').to_crs(ALBERS)


def nice(x):
    if x == 0:
        return 0.0
    import math
    exp = math.floor(math.log10(abs(x)))
    return round(x, -exp + 1)


def frame_with_geo_labels(ax, title=None, labsize=9, titsize=12):
    ax.set_xlim(FX0, FX1); ax.set_ylim(FY0, FY1)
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
    if title:
        ax.set_title(title, loc='left', fontsize=titsize, fontweight='bold',
                     pad=30)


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


tm = pd.read_csv(f'{DATA}/trend_matrix.csv')
p_all = proj_points(tm['Longitude'], tm['Latitude'])
tm = tm.assign(px=p_all.x.values, py=p_all.y.values)

# ============ MK v7：四指标 2×2 合版（三角符号） ============
fig, axes = plt.subplots(2, 2, figsize=(19, 15))
for ax, ind in zip(axes.flat, INDS):
    sub = tm[tm['indicator'] == ind]
    no = sub[sub['trend'] == 'no trend']
    up = sub[sub['trend'] == 'increasing']
    dn = sub[sub['trend'] == 'decreasing']
    ax.scatter(no['px'], no['py'], s=14, c='#c7c7c7', marker='o',
               edgecolors='none', zorder=2)
    ax.scatter(up['px'], up['py'], s=56, c='#d7301f', marker='^',
               edgecolors='white', linewidths=0.5, zorder=4)
    ax.scatter(dn['px'], dn['py'], s=56, c='#225ea8', marker='v',
               edgecolors='white', linewidths=0.5, zorder=4)
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.4, zorder=3)
    frame_with_geo_labels(ax, labsize=8)
    ax.set_title(f'{CNAMES[ind]} (sig. up {len(up)}, down {len(dn)}, '
                 f'none {len(no)})',
                 loc='left', fontsize=12, fontweight='bold', pad=30)
    draw_scalebar(ax)
    draw_inset(ax)
h_up = plt.Line2D([], [], marker='^', color='#d7301f', ls='', markersize=9,
                  label='increasing (sig.)')
h_dn = plt.Line2D([], [], marker='v', color='#225ea8', ls='', markersize=9,
                  label='decreasing (sig.)')
h_no = plt.Line2D([], [], marker='o', color='#c7c7c7', ls='', markersize=6,
                  label='no trend')
fig.legend(handles=[h_up, h_dn, h_no], loc='lower center', ncol=3,
           fontsize=11, frameon=False)
fig.suptitle('Mann–Kendall trend test of four water quality indicators '
             '(AR(1) pre-whitened, α=0.05)', fontsize=15, fontweight='bold',
             y=0.985)
fig.subplots_adjust(top=0.92, bottom=0.05, wspace=0.06, hspace=0.16)
os.makedirs(f'{OUT}/mk_v7_quad', exist_ok=True)
fig.savefig(f'{OUT}/mk_v7_quad/fig_mk_quad.png', dpi=300)
plt.close(fig)
print('mk_v7_quad/fig_mk_quad.png')

# ============ MK v8：分档色点 + 显著黑边 ============
for ind in INDS:
    sub = tm[tm['indicator'] == ind]
    vmax = nice(np.abs(sub['sen_slope']).max())
    edges = np.unique(np.round(np.linspace(-vmax, vmax, 7), 4))
    cmap = ListedColormap(JET6[:len(edges) - 1])
    norm = BoundaryNorm(edges, cmap.N)
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    no = sub[~sub['significant']]
    sig = sub[sub['significant']]
    ax.scatter(no['px'], no['py'], s=20,
               c=np.clip(no['sen_slope'], edges[0], edges[-1]), cmap=cmap,
               norm=norm, marker='o', edgecolors='none', alpha=0.55, zorder=2)
    ax.scatter(sig['px'], sig['py'], s=64,
               c=np.clip(sig['sen_slope'], edges[0], edges[-1]), cmap=cmap,
               norm=norm, marker='o', edgecolors='black', linewidths=1.0,
               zorder=4)
    # 左下分档图例
    lax = ax.inset_axes([0.045, 0.05, 0.19, 0.22], transform=ax.transAxes)
    n = len(edges) - 1
    for i in range(n):
        c = cmap(norm((edges[i] + edges[i + 1]) / 2))
        lax.add_patch(plt.Rectangle((0, i / n), 0.22, 1 / n, facecolor=c,
                                    transform=lax.transAxes))
        lax.text(0.26, (i + 0.5) / n, f'({edges[i]:g}, {edges[i+1]:g}]',
                 transform=lax.transAxes, va='center', fontsize=8)
    lax.set_xlim(0, 1); lax.set_ylim(0, 1)
    lax.axis('off')
    lax.set_title(f'{ind}/month', fontsize=9, pad=3)
    ax.text(0.05, 0.292, 'black edge = significant (p<0.05)',
            transform=ax.transAxes, fontsize=8.5)
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    ax.set_title(f"Binned Sen's slope with MK significance: {CNAMES[ind]}",
                 loc='left', fontsize=13, fontweight='bold', pad=46)
    fig.subplots_adjust(top=0.88)
    os.makedirs(f'{OUT}/mk_v8_binned', exist_ok=True)
    fig.savefig(f'{OUT}/mk_v8_binned/fig_mk_{ind}.png', dpi=300)
    plt.close(fig)
    print(f'mk_v8_binned/fig_mk_{ind}.png')

# ============ MK v9：IDW 插值面 + 显著站点叠加 ============
mask_poly = unary_union([g.buffer(0) for g in china_raw.geometry])
gx = np.arange(FX0, FX1, 50_000)
gy = np.arange(FY0, FY1, 50_000)
GX, GY = np.meshgrid(gx, gy)
gpts = np.column_stack([GX.ravel(), GY.ravel()])
inside = np.array([mask_poly.contains(Point(p)) for p in gpts])
for ind in INDS:
    sub = tm[tm['indicator'] == ind]
    xy = np.column_stack([sub['px'], sub['py']])
    tree = cKDTree(xy)
    d, idx = tree.query(gpts, k=8)
    w = 1.0 / np.maximum(d, 1.0) ** 2
    vals = sub['sen_slope'].values
    z = (w * vals[idx]).sum(axis=1) / w.sum(axis=1)
    z[~inside] = np.nan
    # 距最近站点超过 300 km 的格网不插值（数据稀疏区不外推）
    d1, _ = tree.query(gpts, k=1)
    z[d1 > 300_000] = np.nan
    Z = z.reshape(GX.shape)
    vmax = nice(np.nanmax(np.abs(Z)))
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    pc = ax.pcolormesh(GX, GY, Z, cmap='RdBu_r', vmin=-vmax, vmax=vmax,
                       zorder=1)
    up = sub[sub['trend'] == 'increasing']
    dn = sub[sub['trend'] == 'decreasing']
    ax.scatter(up['px'], up['py'], s=52, c='none', marker='^',
               edgecolors='#252525', linewidths=0.9, zorder=4,
               label=f'increasing (sig.) (n={len(up)})')
    ax.scatter(dn['px'], dn['py'], s=52, c='none', marker='v',
               edgecolors='#252525', linewidths=0.9, zorder=4,
               label=f'decreasing (sig.) (n={len(dn)})')
    ax.legend(loc='upper left', fontsize=8.5, framealpha=0.95)
    cax = ax.inset_axes([0.045, 0.055, 0.20, 0.035], transform=ax.transAxes)
    cb = fig.colorbar(pc, cax=cax, orientation='horizontal')
    cb.ax.tick_params(labelsize=7.5)
    cb.set_label(f'Sen slope ({ind}/month), IDW', fontsize=8.5)
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    ax.set_title(f"Interpolated Sen's slope with MK significance: "
                 f'{CNAMES[ind]}', loc='left', fontsize=13,
                 fontweight='bold', pad=46)
    fig.subplots_adjust(top=0.88)
    os.makedirs(f'{OUT}/mk_v9_idw', exist_ok=True)
    fig.savefig(f'{OUT}/mk_v9_idw/fig_mk_{ind}.png', dpi=300)
    plt.close(fig)
    print(f'mk_v9_idw/fig_mk_{ind}.png')

# ============ cluster v5：季节气候态 ============
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'DejaVu Sans']
cl = pd.read_csv(f'{DATA}/cluster_results.csv')
long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv',
                   parse_dates=['date'])
merged = long.merge(cl[['Site', 'cluster']], on='Site', how='inner')
merged['m'] = merged['date'].dt.month
n0 = int((cl['cluster'] == 0).sum()); n1 = int((cl['cluster'] == 1).sum())
C = {0: '#1b9e77', 1: '#d95f02'}
CN_CLS = {0: f'平稳型（{n0} 湖）', 1: f'高波动型（{n1} 湖）'}
ROWS = [('WT_norm', '水温'), ('DO_norm', '溶解氧'),
        ('TN_norm', '总氮'), ('TP_norm', '总磷')]
fig, axes = plt.subplots(4, 2, figsize=(11, 11), sharex=True)
for i in range(4):
    axes[i, 0].sharey(axes[i, 1])
    axes[i, 1].tick_params(labelleft=False)
for j, k in enumerate((0, 1)):
    sub_c = merged[merged['cluster'] == k]
    for i, (col, cname) in enumerate(ROWS):
        ax = axes[i, j]
        per_lake = sub_c.groupby(['Site', 'm'])[col].mean().reset_index()
        mm = per_lake.groupby('m')[col]
        mean = mm.mean(); sd = mm.std()
        ax.fill_between(mean.index, mean - sd, mean + sd, color=C[k],
                        alpha=0.25)
        ax.plot(mean.index, mean.values, color=C[k], lw=2.2)
        ax.set_xticks(range(1, 13))
        ax.grid(alpha=0.3)
        ax.tick_params(labelsize=9)
        if j == 0:
            ax.set_ylabel(f'{cname}（归一化）', fontsize=10.5)
        if i == 0:
            ax.set_title(CN_CLS[k], fontsize=13, fontweight='bold',
                         color=C[k])
        if i == 3:
            ax.set_xlabel('月份', fontsize=10.5)
fig.suptitle('两类湖泊的季节气候态（簇均值 ± 簇内标准差）',
             fontsize=14, fontweight='bold')
fig.tight_layout(rect=[0, 0, 1, 0.965])
fig.savefig(f'{OUT}/cluster_v5_seasonal.png', dpi=300)
plt.close(fig)
print('cluster_v5_seasonal.png')

# ============ cluster v6：特征空间散点 ============
feats = pd.read_csv(f'{DATA}/cluster_features.csv')
fm = feats.merge(cl[['Site', 'cluster']], on='Site')
fig, ax = plt.subplots(figsize=(8, 7))
for k in (0, 1):
    sub = fm[fm['cluster'] == k]
    ax.scatter(sub['WT_annual_amp'], sub['TP_resid_std'], s=40, c=C[k],
               alpha=0.75, edgecolors='white', linewidths=0.5,
               label=CN_CLS[k])
ax.set_xlabel('水温年周期振幅（归一化）', fontsize=11)
ax.set_ylabel('TP 波动强度（去趋势残差 std）', fontsize=11)
ax.set_title('聚类特征空间中的两类湖泊（k=2，轮廓系数 0.304）',
             fontsize=12.5)
ax.legend(fontsize=11)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(f'{OUT}/cluster_v6_scatter.png', dpi=300)
plt.close(fig)
print('cluster_v6_scatter.png')

# ============ ts 四合一版 ============
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
fig, axes = plt.subplots(2, 2, figsize=(15, 8.6), sharex=True)
for ax, ind in zip(axes.flat, INDS):
    g = long.groupby('date')[ind]
    mean = g.mean(); q10 = g.quantile(0.10); q90 = g.quantile(0.90)
    x = np.arange(len(mean))
    ax.fill_between(mean.index, q10.values, q90.values, color='#9ecae1',
                    alpha=0.5)
    ax.plot(mean.index, q10.values, color='#6baed6', lw=0.6)
    ax.plot(mean.index, q90.values, color='#6baed6', lw=0.6)
    ax.plot(mean.index, mean.values, color='#08519c', lw=1.6)
    slope, intercept = np.polyfit(x, mean.values, 1)
    ax.plot(mean.index, intercept + slope * x, color='#cb181d', lw=1.4,
            ls='--')
    lo, hi = q10.min(), q90.max()
    pad = (hi - lo) * 0.08
    ax.set_ylim(lo - pad, hi + pad)
    ax.set_title(f'{CNAMES[ind]}（trend {slope * 12:+.4f} {UNITS[ind]}/yr）',
                 loc='left', fontsize=11.5, fontweight='bold')
    ax.grid(alpha=0.3)
    ax.tick_params(labelsize=9)
axes[1, 0].set_xlabel('Month'); axes[1, 1].set_xlabel('Month')
axes[0, 0].set_ylabel('WT (°C)'); axes[1, 0].set_ylabel('TN (mg·L⁻¹)')
axes[0, 1].set_ylabel('DO (mg·L⁻¹)'); axes[1, 1].set_ylabel('TP (mg·L⁻¹)')
fig.suptitle('Monthly series of four indicators, 2016–2023 (372 lakes; '
             'band = inter-lake 10–90% range)', fontsize=13,
             fontweight='bold')
fig.autofmt_xdate()
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(f'{OUT}/ts_quad.png', dpi=300)
plt.close(fig)
print('ts_quad.png')
print('done')

