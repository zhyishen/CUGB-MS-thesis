# -*- coding: utf-8 -*-
"""第二章补充图件：
1. fig_sites.png           研究站点分布图（标准地图版式，2.2.1 用）
2. fig_preprocess.png      缺失分布 + 异常检出率逐月分布（2.3.1 用）
3. fig_starima_example.png STARIMA 典型湖泊观测-拟合对比（2.3.5 用）
输出：figs/chapter2/ 下对应子目录
"""
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box, LineString, Point
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'E:/mycode/CUGB-MS-thesis/code/plotting/china.json'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/chapter2'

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


# ============ 1. 站点分布图 ============
cl = pd.read_csv(f'{DATA}/cluster_results.csv')
pts = gpd.GeoSeries([Point(x, y) for x, y in zip(cl['Longitude'], cl['Latitude'])],
                    crs='EPSG:4326').to_crs(ALBERS)
fig, ax = plt.subplots(figsize=(10.5, 8.5))
ax.scatter(pts.x, pts.y, s=42, c='#08519c', edgecolors='white', linewidths=0.6,
           zorder=3, label=f'Monitoring lakes (n={len(cl)})')
china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=2)
frame_with_geo_labels(ax)
draw_scalebar(ax)
draw_inset(ax)
ax.legend(loc='lower left', fontsize=10, framealpha=0.95)
ax.set_title('Spatial distribution of the 372 studied lakes, China',
             loc='left', fontsize=13, fontweight='bold', pad=46)
fig.subplots_adjust(top=0.88)
fig.savefig(f'{OUT}/fig_sites.png', dpi=300)
plt.close(fig)
print('fig_sites.png')

# ============ 2. 预处理概览图 ============
mr = pd.read_csv(f'{DATA}/missing_report.csv')
ol = pd.read_csv(f'{DATA}/outliers_log.csv', parse_dates=['date'])
INDS = ['WT', 'DO', 'TN', 'TP']
CNAMES = {'WT': 'Water temperature', 'DO': 'Dissolved oxygen',
          'TN': 'Total nitrogen', 'TP': 'Total phosphorus'}
PAL = {'WT': '#e34a33', 'DO': '#2b8cbe', 'TN': '#31a354', 'TP': '#756bb1'}

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8))
bins = np.arange(0, 100, 4)
for ind in INDS:
    v = mr[mr['indicator'] == ind]['missing_before']
    a1.hist(v, bins=bins, histtype='stepfilled', alpha=0.45, color=PAL[ind],
            label=CNAMES[ind], edgecolor=PAL[ind])
a1.set_xlabel('Missing months per lake (of 96)')
a1.set_ylabel('Number of lakes')
a1.set_title('(a) Missing values before repair', fontsize=12.5)
a1.legend(fontsize=9)
a1.grid(alpha=0.3)

for ind in INDS:
    sub = ol[ol['indicator'] == ind]
    rate = sub.groupby(sub['date'].dt.to_period('M')).size() / 372 * 100
    idx = rate.index.to_timestamp()
    a2.plot(idx, rate.values, color=PAL[ind], lw=0.8, alpha=0.45)
# 四指标并集口径的整体检出率（孤立森林按行判异，四线几乎重合，主体画合并线）
allr = ol.groupby(ol['date'].dt.to_period('M')).size() / (372 * 4) * 100
a2.plot(allr.index.to_timestamp(), allr.values, color='#252525', lw=2.0,
        label='All indicators (pooled)')
a2.set_xlabel('Month')
a2.set_ylabel('Outlier rate (%)')
a2.set_title('(b) Monthly outlier detection rate', fontsize=12.5)
a2.legend(fontsize=9, loc='upper left')
a2.grid(alpha=0.3)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(f'{OUT}/step1_preprocess/fig_preprocess.png', dpi=300)
plt.close(fig)
print('step1_preprocess/fig_preprocess.png')

# ============ 3. STARIMA 典型湖泊拟合示例 ============
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'DejaVu Sans']
r2 = pd.read_csv(f'{DATA}/starima_r2_by_lake.csv')
mr_wt = pd.read_csv(f'{DATA}/missing_report.csv')
miss_wt = mr_wt[mr_wt['indicator'] == 'WT'].set_index('Site')['missing_before']
r2w = r2[(r2['indicator'] == 'WT') & (r2['R2_one_step'].between(-1, 1))].copy()
# 只从缺失少的湖泊里挑示例：缺失多→插补段呈台阶状，高 R² 是插补假象
r2w['miss'] = r2w['Site'].map(miss_wt)
r2w = r2w[r2w['miss'] <= 8]
best = r2w.loc[r2w['R2_one_step'].idxmax()]
med_v = r2w['R2_one_step'].median()
med = r2w.loc[(r2w['R2_one_step'] - med_v).abs().idxmin()]

sf = pd.read_csv(f'{DATA}/starima_fitted.csv', parse_dates=['date'])
sfw = sf[sf['indicator'] == 'WT']

fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
for ax, (site, rv), tag in zip(
        axes, [(best['Site'], best['R2_one_step']),
               (med['Site'], med['R2_one_step'])],
        ['高拟合示例', '中等拟合示例']):
    s = sfw[sfw['Site'] == site].sort_values('date')
    ax.plot(s['date'], s['observed'], color='#08519c', lw=1.7,
            label='观测值')
    ax.plot(s['date'], s['fitted_one_step'], color='#cb181d', lw=1.5,
            ls='--', label='一步拟合值')
    ax.set_title(f'{tag}：{site}（$R^2$={rv:.2f}）', fontsize=12)
    ax.grid(alpha=0.3)
    ax.set_xlabel('月份')
axes[0].set_ylabel('水温（归一化）')
axes[0].legend(fontsize=10, loc='lower left')
fig.suptitle('STARIMA 模型逐湖一步拟合示例（水温，归一化）',
             fontsize=13.5, fontweight='bold')
fig.autofmt_xdate()
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(f'{OUT}/step4_starima/fig_starima_example.png', dpi=300)
plt.close(fig)
print('step4_starima/fig_starima_example.png')
print('done')
