# -*- coding: utf-8 -*-
"""聚类图重做 v3：标准地图版式 + 右侧 2×2"两类湖泊长什么样"（四指标形态）
目标：让没看过方法的人也能一眼看懂——左边看"在哪里"，右边看"长什么样"。
输出：analysis_output/legacy_python_png/step5_cluster/fig_cluster_cn.png
"""
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box, LineString, Point
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import gridspec

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'.第二章/03_代码/06_历史绘图脚本与底图/china.json'
OUT = r'analysis_output/legacy_python_png/step5_cluster'

ALBERS = ('+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 '
          '+datum=WGS84 +units=m +no_defs')

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 12

china = gpd.read_file(CN)
china_raw = china[china['name'] != ''].to_crs(ALBERS)
china_nh = china[china['name'] == ''].to_crs(ALBERS)
XB0, YB0, XB1, YB1 = china_raw.total_bounds
FX0, FX1 = XB0 - 120_000, XB1 + 120_000
FY0, FY1 = YB0 - 150_000, YB1 + 150_000

cl = pd.read_csv(f'{DATA}/cluster_results.csv')
long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv', parse_dates=['date'])
feats = pd.read_csv(f'{DATA}/cluster_features.csv')
n0 = int((cl['cluster'] == 0).sum())
n1 = int((cl['cluster'] == 1).sum())

# 打印两类簇的特征均值，供正文文字描述引用
fm = feats.merge(cl[['Site', 'cluster']], on='Site').groupby('cluster').mean(
    numeric_only=True)
cols = ['WT_annual_amp', 'DO_resid_std', 'TN_resid_std', 'TP_resid_std']
print('簇特征均值（0=平稳型, 1=高波动型）:')
print(fm[cols].round(4).to_string())

C = {0: '#1b9e77', 1: '#d95f02'}
CNAMES_CLS = {0: f'平稳型（{n0} 个湖）', 1: f'高波动型（{n1} 个湖）'}

fig = plt.figure(figsize=(17, 9))
gs = gridspec.GridSpec(1, 2, width_ratios=[1.12, 1.0], wspace=0.06)

# ---------- 左：标准中国底图 + 聚类归属 ----------
ax = fig.add_subplot(gs[0])
pts = gpd.GeoSeries([Point(x, y) for x, y in zip(cl['Longitude'], cl['Latitude'])],
                    crs='EPSG:4326').to_crs(ALBERS)
cl = cl.assign(px=pts.x.values, py=pts.y.values)
for k in (0, 1):
    sub = cl[cl['cluster'] == k]
    ax.scatter(sub['px'], sub['py'], s=60, c=C[k], edgecolors='white',
               linewidths=0.7, zorder=3, label=CNAMES_CLS[k])
china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=2)
ax.set_xlim(FX0, FX1); ax.set_ylim(FY0, FY1)
ax.set_aspect('equal')
for sp in ax.spines.values():
    sp.set_visible(True); sp.set_color('#333333'); sp.set_linewidth(0.8)
ax.set_xticks([]); ax.set_yticks([])
# 坐标轴含义标注
ax.text((FX0 + FX1) / 2, FY1 + 215_000, 'Longitude',
        ha='center', va='bottom', fontsize=11)
ax.text(FX0 - 215_000, (FY0 + FY1) / 2, 'Latitude',
        ha='center', va='center', rotation=90, fontsize=11)
# 顶框经度 / 左框纬度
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
    ax.text(x, FY1 + 90_000, f'{lon}°E', ha='center', va='bottom', fontsize=10)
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
    ax.text(FX0 - 90_000, y, f'{lat}°N', ha='right', va='center', fontsize=10)
# 比例尺
sx = (FX0 + FX1) / 2 - 4e5
sy = FY0 + (FY1 - FY0) * 0.055
ax.plot([sx, sx + 4e5], [sy, sy], color='k', lw=3, zorder=4)
ax.plot([sx + 4e5, sx + 8e5], [sy, sy], color='k', lw=3, zorder=4, alpha=0.35)
ax.text(sx, sy + 6e4, '0', ha='center', va='bottom', fontsize=10)
ax.text(sx + 4e5, sy + 6e4, '400', ha='center', va='bottom', fontsize=10)
ax.text(sx + 8e5, sy + 6e4, '800 km', ha='center', va='bottom', fontsize=10)
# 南海 inset
iax = ax.inset_axes([0.775, 0.05, 0.185, 0.24], transform=ax.transAxes)
china_raw.boundary.plot(ax=iax, color='#333333', linewidth=0.3)
china_nh.boundary.plot(ax=iax, color='#333333', linewidth=0.5)
nh = gpd.GeoSeries([box(105, 2, 123, 25)], crs='EPSG:4326').to_crs(ALBERS).iloc[0]
iax.set_xlim(nh.bounds[0], nh.bounds[2]); iax.set_ylim(nh.bounds[1], nh.bounds[3])
iax.set_aspect('equal')
for sp in iax.spines.values():
    sp.set_visible(True); sp.set_color('#333333'); sp.set_linewidth(0.5)
iax.set_xticks([]); iax.set_yticks([])
ax.legend(loc='lower left', fontsize=11.5, framealpha=0.95)
ax.set_title('两类湖泊的空间分布', loc='left', fontsize=15,
             fontweight='bold', pad=46)

# ---------- 右：2×2 四指标逐月形态 ----------
gsr = gridspec.GridSpecFromSubplotSpec(2, 2, subplot_spec=gs[1],
                                       hspace=0.42, wspace=0.28)
merged = long.merge(cl[['Site', 'cluster']], on='Site', how='inner')
PANELS = [('WT_norm', '水温（归一化）'), ('DO_norm', '溶解氧（归一化）'),
          ('TN_norm', '总氮（归一化）'), ('TP_norm', '总磷（归一化）')]
for i, (col, cname) in enumerate(PANELS):
    axr = fig.add_subplot(gsr[i // 2, i % 2])
    for k in (0, 1):
        m = merged[merged['cluster'] == k].groupby('date')[col].mean()
        axr.plot(m.index, m.values, color=C[k], lw=1.8,
                 label=('平稳型：变化平缓' if k == 0 else '高波动型：起伏剧烈'))
    axr.set_title(cname, fontsize=12)
    axr.grid(alpha=0.3)
    axr.tick_params(labelsize=9.5)
    if i == 0:
        axr.legend(fontsize=10, loc='upper right', framealpha=0.95)
    if i >= 2:
        axr.set_xlabel('月份', fontsize=10.5)
        for lb in axr.get_xticklabels():
            lb.set_rotation(30)
            lb.set_ha('right')
fig.text(0.635, 0.955, '两类湖泊的四指标逐月形态（簇内归一化均值）',
         ha='center', va='top', fontsize=15, fontweight='bold')

fig.subplots_adjust(left=0.06, right=0.99, top=0.90, bottom=0.07)
fig.savefig(f'{OUT}/fig_cluster_cn.png', dpi=300)
print('saved fig_cluster_cn.png')
