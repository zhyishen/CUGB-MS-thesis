# -*- coding: utf-8 -*-
"""论文第二章图件重制（导师意见：加时间维度、中国地图底图、渐变呈现、图放大）
输出到 E:/mycode/CUGB-MS-thesis/figs/chapter2/，文件名沿用 *_cn.png
"""
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
from matplotlib.path import Path

OUT = r'E:/mycode/CUGB-MS-thesis/figs/chapter2'
DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'E:/mycode/CUGB-MS-thesis/code/plotting/china.json'

plt.rcParams['font.size'] = 11
plt.rcParams['axes.unicode_minus'] = False

china = gpd.read_file(CN)
# 只保留省级多边形作底图（排除南海诸岛线段要素，纬度 <17.5 的部分裁掉）
china_raw = china[china['name'] != '']                    # 画省界用原始几何
china_main = china_raw.copy()
china_main['geometry'] = china_main.geometry.make_valid()  # 修复无效几何（仅供 dissolve/掩膜）
outline = china_main.dissolve()
CN_PATH = Path(np.vstack([np.array(g.exterior.coords)
                          for g in outline.geometry.iloc[0].geoms
                          if g.geom_type == 'Polygon']))

INDS = ['WT', 'DO', 'TN', 'TP']
CNAMES = {'WT': 'Water temperature (°C)', 'DO': 'Dissolved oxygen (mg/L)',
          'TN': 'Total nitrogen (mg/L)', 'TP': 'Total phosphorus (mg/L)'}
UNITS = {'WT': '°C', 'DO': 'mg/L', 'TN': 'mg/L', 'TP': 'mg/L'}

def draw_base(ax):
    china_raw.boundary.plot(ax=ax, color='#444444', linewidth=0.5, zorder=2)
    ax.set_xlim(76, 133)
    ax.set_ylim(17.5, 54)
    ax.set_xlabel('Longitude')
    ax.set_ylabel('Latitude')

def stations():
    d = pd.read_csv(f'{DATA}/trend_matrix.csv')
    return d

def interp_field(lon, lat, val, res=0.25, maxdist=1.5):
    """站点值插值到网格；凸包外自动 NaN；距最近站点 >maxdist(度) 掩膜"""
    gx = np.arange(76, 133, res)
    gy = np.arange(17.5, 54, res)
    GX, GY = np.meshgrid(gx, gy)
    Z = griddata((lon, lat), val, (GX, GY), method='linear')
    tree = cKDTree(np.c_[lon, lat])
    dist, _ = tree.query(np.c_[GX.ravel(), GY.ravel()])
    Z[dist.reshape(GX.shape) > maxdist] = np.nan
    # 国界外掩膜
    from shapely import points as shp_points
    inside = outline.geometry.iloc[0].covers(np.array(shp_points(GX.ravel(), GY.ravel())).tolist())
    Z[~np.asarray(inside).reshape(GX.shape)] = np.nan
    return gx, gy, Z

def field_plot(ax, lon, lat, val, cmap='RdBu_r'):
    gx, gy, Z = interp_field(lon, lat, val)
    vmax = np.nanpercentile(np.abs(val), 98)
    norm = TwoSlopeNorm(vmin=-vmax, vcenter=0, vmax=vmax)
    pc = ax.pcolormesh(gx, gy, Z, cmap=cmap, norm=norm, shading='auto',
                       zorder=1, alpha=0.85)
    draw_base(ax)
    ax.scatter(lon, lat, s=4, c='k', alpha=0.45, linewidths=0, zorder=3)
    return pc

# ============ 图 1：四指标全国逐月时间序列（时间维度，导师重点要求） ============
long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv', parse_dates=['date'])
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
for ax, ind in zip(axes.flat, INDS):
    g = long.groupby('date')[ind]
    mean = g.mean()
    q10 = g.quantile(0.10)
    q90 = g.quantile(0.90)
    x = np.arange(len(mean))
    ax.fill_between(mean.index, q10.values, q90.values, color='#9ecae1',
                    alpha=0.5, label='10–90% quantile')
    ax.plot(mean.index, mean.values, color='#08519c', lw=1.8, label='National mean')
    slope, intercept = np.polyfit(x, mean.values, 1)
    ax.plot(mean.index, intercept + slope * x, color='#cb181d', lw=1.6,
            ls='--', label=f'Trend {slope * 12:+.4f} {UNITS[ind]}/yr')
    ax.set_title(f'({chr(97 + INDS.index(ind))}) {CNAMES[ind]}', loc='left')
    ax.legend(fontsize=8, loc='best', framealpha=0.9)
    ax.grid(alpha=0.3)
axes.flat[0].figure.autofmt_xdate()
fig.suptitle('Monthly series of four water-quality indicators, 2016–2023 (372 lakes)')
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig(f'{OUT}/fig_time_series.png', dpi=200)
print('fig_time_series.png')

# ============ 图 2：MK 趋势检验结果（中国底图 + 分类散点） ============
tm = stations()
fig, axes = plt.subplots(2, 2, figsize=(13, 10))
for ax, ind in zip(axes.flat, INDS):
    sub = tm[tm['indicator'] == ind]
    up = sub[(sub['significant']) & (sub['trend'] == 'increasing')]
    dn = sub[(sub['significant']) & (sub['trend'] == 'decreasing')]
    no = sub[~sub['significant']]
    draw_base(ax)
    ax.scatter(no['Longitude'], no['Latitude'], s=26, c='#bbbbbb', marker='o',
               edgecolors='white', linewidths=0.3, label=f'no trend (n={len(no)})', zorder=3)
    ax.scatter(up['Longitude'], up['Latitude'], s=34, c='#cb181d', marker='^',
               edgecolors='white', linewidths=0.3, label=f'increasing (sig.) (n={len(up)})', zorder=4)
    ax.scatter(dn['Longitude'], dn['Latitude'], s=34, c='#08519c', marker='v',
               edgecolors='white', linewidths=0.3, label=f'decreasing (sig.) (n={len(dn)})', zorder=4)
    ax.set_title(f'({chr(97 + INDS.index(ind))}) {ind}', loc='left', fontweight='bold')
    ax.legend(fontsize=8, loc='lower left', framealpha=0.9)
fig.suptitle('Mann–Kendall trend test results (AR(1) pre-whitened, α=0.05)', fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.97])
fig.savefig(f'{OUT}/fig_trend_mk_cn.png', dpi=200)
print('fig_trend_mk_cn.png')

# ============ 图 3：Sen 斜率空间分布（底图 + 插值渐变 + 站点） ============
fig, axes = plt.subplots(2, 2, figsize=(13, 10))
for ax, ind in zip(axes.flat, INDS):
    sub = tm[tm['indicator'] == ind]
    pc = field_plot(ax, sub['Longitude'].values, sub['Latitude'].values,
                    sub['sen_slope'].values)
    fig.colorbar(pc, ax=ax, shrink=0.8, label=f'{UNITS[ind]}/month')
    ax.set_title(f'({chr(97 + INDS.index(ind))}) {ind}', loc='left', fontweight='bold')
fig.suptitle("Sen's slope of water-quality trends, 2016–2023", fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.97])
fig.savefig(f'{OUT}/fig_trend_sen_cn.png', dpi=200)
print('fig_trend_sen_cn.png')

# ============ 图 4：MGWR 局部系数（DO/TN，底图 + 插值渐变） ============
mg = pd.read_csv(f'{DATA}/mgwr_results.csv')
fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
for ax, ind in zip(axes, ['DO', 'TN']):
    sub = mg[mg['indicator'] == ind]
    pc = field_plot(ax, sub['Longitude'].values, sub['Latitude'].values,
                    sub['local_baseline_mean'].values)
    fig.colorbar(pc, ax=ax, shrink=0.85, label='local coefficient')
    ax.set_title(f'({chr(97 + ["DO","TN"].index(ind))}) {ind}', loc='left',
                 fontweight='bold')
fig.suptitle('MGWR local coefficients of baseline mean', fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(f'{OUT}/fig_mgwr_cn.png', dpi=200)
print('fig_mgwr_cn.png')

# ============ 图 5：聚类空间分布（中国底图） ============
cl = pd.read_csv(f'{DATA}/cluster_results.csv')
fig, ax = plt.subplots(figsize=(9, 7.5))
draw_base(ax)
c0 = cl[cl['cluster'] == 0]
c1 = cl[cl['cluster'] == 1]
ax.scatter(c0['Longitude'], c0['Latitude'], s=36, c='#1b9e77', edgecolors='white',
           linewidths=0.5, label=f'Cluster 0: stable (n={len(c0)})', zorder=3)
ax.scatter(c1['Longitude'], c1['Latitude'], s=36, c='#d95f02', edgecolors='white',
           linewidths=0.5, label=f'Cluster 1: high-variability (n={len(c1)})', zorder=4)
ax.legend(loc='lower left', framealpha=0.95)
ax.set_title('K-Means lake pattern clusters (k=2, silhouette=0.303)')
fig.tight_layout()
fig.savefig(f'{OUT}/fig_cluster_cn.png', dpi=200)
print('fig_cluster_cn.png')

# ============ 图 6：时空热图（纬度带 × 时间，2°纬度带逐月均值） ============
long['latband'] = (long['Latitude'] // 2) * 2
fig, axes = plt.subplots(2, 2, figsize=(13, 8))
for ax, ind in zip(axes.flat, INDS):
    pv = (long.groupby(['latband', 'date'])[ind].mean().reset_index()
          .pivot(index='latband', columns='date', values=ind))
    pc = ax.pcolormesh(pv.columns, pv.index + 1, pv.values, cmap='viridis',
                       shading='auto')
    fig.colorbar(pc, ax=ax, shrink=0.85, label=UNITS[ind])
    ax.set_title(f'({chr(97 + INDS.index(ind))}) {CNAMES[ind]}', loc='left')
    ax.set_ylabel('Latitude band (°N)')
    ax.set_xlabel('Date')
fig.suptitle('Space-time heatmap of water quality (monthly mean per 2° latitude band)')
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig(f'{OUT}/fig_spacetime.png', dpi=200)
print('fig_spacetime.png')

# ============ 图 7：首末年空间格局对比（DO/TN 2016 vs 2023 年均值渐变场） ============
long['year'] = long['date'].dt.year
fig, axes = plt.subplots(2, 2, figsize=(13, 10))
pairs = [('DO', 2016), ('DO', 2023), ('TN', 2016), ('TN', 2023)]
for ax, (ind, yr) in zip(axes.flat, pairs):
    sub = (long[long['year'] == yr]
           .groupby(['Longitude', 'Latitude'])[ind].mean().reset_index())
    # 同指标两年共享色标，保证可比
    both = long[long['year'].isin([2016, 2023])].groupby(
        ['Longitude', 'Latitude', 'year'])[ind].mean().reset_index()
    vmin = np.nanpercentile(both[ind], 2)
    vmax = np.nanpercentile(both[ind], 98)
    gx, gy, Z = interp_field(sub['Longitude'].values, sub['Latitude'].values,
                             sub[ind].values, maxdist=1.0)
    pc = ax.pcolormesh(gx, gy, Z, cmap='viridis', shading='auto', zorder=1,
                       alpha=0.9, vmin=vmin, vmax=vmax)
    fig.colorbar(pc, ax=ax, shrink=0.8, label=UNITS[ind])
    draw_base(ax)
    ax.scatter(sub['Longitude'], sub['Latitude'], s=4, c='k', alpha=0.4,
               linewidths=0, zorder=3)
    ax.set_title(f'({chr(97 + pairs.index((ind, yr)))}) {ind}, {yr}', loc='left',
                 fontweight='bold')
fig.suptitle('Spatial patterns in the first and last year (annual means)', fontsize=13)
fig.tight_layout(rect=[0, 0, 1, 0.97])
fig.savefig(f'{OUT}/fig_year_compare.png', dpi=200)
print('fig_year_compare.png')
print('all done')
