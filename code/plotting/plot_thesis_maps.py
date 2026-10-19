# -*- coding: utf-8 -*-
"""论文第二章地图按定稿规范重做：
- fig_time_series.png：图例统一左下角
- fig_mk_{WT,DO,TN,TP}.png：MK 显著性单图（中国底图+分类三角）
- fig_sen_{WT,DO,TN,TP}.png：Sen 斜率 200km 网格填色单图（发散色）
- fig_mgwr_all.png：MGWR 多年均值局部系数 2×2（四指标齐全）
规范：Albers 等积圆锥、外框经纬度、无内部经纬线、图例左下、比例尺居中、南海 inset
输出：E:/mycode/CUGB-MS-thesis/figs/chapter2/
"""
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import box, LineString, Point
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap, TwoSlopeNorm
import os

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
CN = r'E:/mycode/CUGB-MS-thesis/code/plotting/china.json'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/chapter2'
os.makedirs(f'{OUT}/step2_trend', exist_ok=True)

ALBERS = ('+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 '
          '+datum=WGS84 +units=m +no_defs')
CELL = 200_000.0
plt.rcParams['font.size'] = 11
plt.rcParams['axes.unicode_minus'] = False

china = gpd.read_file(CN)
china_raw = china[china['name'] != ''].to_crs(ALBERS)
china_nh = china[china['name'] == ''].to_crs(ALBERS)
XB0, YB0, XB1, YB1 = china_raw.total_bounds
PADX, PADY = 120_000, 150_000
FX0, FX1 = XB0 - PADX, XB1 + PADX
FY0, FY1 = YB0 - PADY, YB1 + PADY

INDS = ['WT', 'DO', 'TN', 'TP']
CNAMES = {'WT': 'Water temperature', 'DO': 'Dissolved oxygen',
          'TN': 'Total nitrogen', 'TP': 'Total phosphorus'}
UNITS = {'WT': '°C', 'DO': 'mg·L⁻¹', 'TN': 'mg·L⁻¹', 'TP': 'mg·L⁻¹'}

def proj_points(lon, lat):
    return gpd.GeoSeries([Point(x, y) for x, y in zip(lon, lat)],
                         crs='EPSG:4326').to_crs(ALBERS)

def frame_with_geo_labels(ax):
    ax.set_xlim(FX0, FX1); ax.set_ylim(FY0, FY1)
    ax.set_aspect('equal')
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_color('#333333'); sp.set_linewidth(0.8)
    ax.set_xticks([]); ax.set_yticks([])
    # 坐标轴含义标注：顶框经度、左框纬度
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
        ax.text(x, FY1 + 90_000, f'{lon}°E', ha='center', va='bottom', fontsize=9)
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
        ax.text(FX0 - 90_000, y, f'{lat}°N', ha='right', va='center', fontsize=9)

def draw_scalebar(ax):
    sx = (FX0 + FX1) / 2 - 4e5
    sy = FY0 + (FY1 - FY0) * 0.055
    ax.plot([sx, sx + 4e5], [sy, sy], color='k', lw=3, zorder=4)
    ax.plot([sx + 4e5, sx + 8e5], [sy, sy], color='k', lw=3, zorder=4, alpha=0.35)
    ax.text(sx, sy + 6e4, '0', ha='center', va='bottom', fontsize=9)
    ax.text(sx + 4e5, sy + 6e4, '400', ha='center', va='bottom', fontsize=9)
    ax.text(sx + 8e5, sy + 6e4, '800 km', ha='center', va='bottom', fontsize=9)

def draw_inset(ax):
    iax = ax.inset_axes([0.775, 0.05, 0.185, 0.24], transform=ax.transAxes)
    china_raw.boundary.plot(ax=iax, color='#333333', linewidth=0.3)
    china_nh.boundary.plot(ax=iax, color='#333333', linewidth=0.5)
    nh = gpd.GeoSeries([box(105, 2, 123, 25)], crs='EPSG:4326').to_crs(ALBERS).iloc[0]
    iax.set_xlim(nh.bounds[0], nh.bounds[2])
    iax.set_ylim(nh.bounds[1], nh.bounds[3])
    iax.set_aspect('equal')
    for sp in iax.spines.values():
        sp.set_visible(True); sp.set_color('#333333'); sp.set_linewidth(0.5)
    iax.set_xticks([]); iax.set_yticks([])

def nice(x):
    if x == 0:
        return 0.0
    import math
    exp = math.floor(math.log10(abs(x)))
    return round(x, -exp + 1)

def balanced_edges(values, prefer=None, thresh=0.40):
    v = np.asarray(values)[~np.isnan(values)]
    if prefer is not None and len(v) > 0:
        counts = np.histogram(v, bins=np.asarray(prefer))[0] / len(v)
        if counts.max() <= thresh:
            return np.asarray(prefer, dtype=float)
    qs = np.nanpercentile(v, [0, 20, 40, 60, 80, 100])
    edges = np.unique(np.array([nice(x) for x in qs], dtype=float))
    if len(edges) < 3:
        edges = np.unique(qs)
    return edges

def panel_legend_bl(ax, artists_labels, title=None):
    leg = ax.legend(artists_labels, loc='lower left', fontsize=8,
                    framealpha=0.95, borderpad=0.8, labelspacing=0.4)
    if title:
        leg.set_title(title)

def new_map():
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    return fig, ax

def finish_map(fig, ax, title, outname):
    china_raw.boundary.plot(ax=ax, color='#333333', linewidth=0.5, zorder=3)
    frame_with_geo_labels(ax)
    draw_scalebar(ax)
    draw_inset(ax)
    ax.set_title(title, loc='left', fontsize=13, fontweight='bold', pad=46)
    fig.subplots_adjust(top=0.88)
    fig.savefig(f'{OUT}/{outname}', dpi=300)
    plt.close(fig)
    print(outname)

# ============ 1. 时间序列：拆成四张单图（step2_trend/fig_ts_*.png） ============
# 统一缩放规则：四图同尺寸，y 轴统一按"分位带全幅 + 上下各 8% 余量"，
# 保证浅蓝分位带（湖泊间 10–90% 分位范围）完整入框不被截断
long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv', parse_dates=['date'])
long['year'] = long['date'].dt.year
for ind in INDS:
    g = long.groupby('date')[ind]
    mean = g.mean(); q10 = g.quantile(0.10); q90 = g.quantile(0.90)
    x = np.arange(len(mean))
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.fill_between(mean.index, q10.values, q90.values, color='#9ecae1',
                    alpha=0.5, label='Inter-lake 10–90% range')
    ax.plot(mean.index, q10.values, color='#6baed6', lw=0.7)
    ax.plot(mean.index, q90.values, color='#6baed6', lw=0.7)
    ax.plot(mean.index, mean.values, color='#08519c', lw=1.8,
            label='National mean')
    slope, intercept = np.polyfit(x, mean.values, 1)
    ax.plot(mean.index, intercept + slope * x, color='#cb181d', lw=1.6,
            ls='--', label=f'Trend {slope * 12:+.4f} {UNITS[ind]}/yr')
    ax.set_title(f'Monthly series of {CNAMES[ind]}, 2016–2023 (372 lakes)',
                 loc='left', fontsize=12, fontweight='bold')
    ax.legend(fontsize=9, loc='lower left', framealpha=0.95)
    ax.grid(alpha=0.3)
    ax.set_xlim(mean.index[0], mean.index[-1])
    ax.set_xlabel('Month')
    ax.set_ylabel(f'{CNAMES[ind]} ({UNITS[ind]})')
    lo, hi = q10.min(), q90.max()
    pad = (hi - lo) * 0.08
    ax.set_ylim(lo - pad, hi + pad)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(f'{OUT}/step2_trend/fig_ts_{ind}.png', dpi=200)
    plt.close(fig)
    print(f'step2_trend/fig_ts_{ind}.png')

# ============ 2. MK 显著性地图：四张单图（200km 方块，格内多数类别填色） ============
tm = pd.read_csv(f'{DATA}/trend_matrix.csv')
p_all = proj_points(tm['Longitude'], tm['Latitude'])
tm = tm.assign(px=p_all.x.values, py=p_all.y.values)
tm['cx'] = np.floor(tm['px'] / CELL).astype(int)
tm['cy'] = np.floor(tm['py'] / CELL).astype(int)
CLS_COLORS = {1: '#cb181d', -1: '#08519c', 0: '#cccccc'}  # 升红/降蓝/无灰
CLS_NAMES = {1: 'increasing (sig.) dominant', -1: 'decreasing (sig.) dominant',
             0: 'no trend dominant'}
for ind in INDS:
    sub = tm[tm['indicator'] == ind].copy()
    sub['cls'] = np.where(~sub['significant'], 0,
                          np.where(sub['trend'] == 'increasing', 1, -1))
    cell_cls = sub.groupby(['cx', 'cy'])['cls'].agg(
        lambda x: x.value_counts().idxmax())
    n_up = int((sub['cls'] == 1).sum())
    n_dn = int((sub['cls'] == -1).sum())
    n_no = int((sub['cls'] == 0).sum())
    fig, ax = new_map()
    for (cx, cy), c in cell_cls.items():
        ax.add_patch(plt.Rectangle((cx * CELL, cy * CELL), CELL, CELL,
                                   facecolor=CLS_COLORS[c], edgecolor='none',
                                   zorder=2))
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=CLS_COLORS[1]),
               plt.Rectangle((0, 0), 1, 1, facecolor=CLS_COLORS[-1]),
               plt.Rectangle((0, 0), 1, 1, facecolor=CLS_COLORS[0])]
    labels = [f'{CLS_NAMES[1]} (n={n_up})', f'{CLS_NAMES[-1]} (n={n_dn})',
              f'{CLS_NAMES[0]} (n={n_no})']
    ax.legend(handles, labels, loc='lower left', fontsize=8, framealpha=0.95)
    finish_map(fig, ax,
               f'Mann–Kendall trend test of {CNAMES[ind]} (AR(1) pre-whitened, α=0.05)',
               f'step2_trend/fig_mk_{ind}.png')

# ============ 3. Sen 斜率网格图：四张单图（200km 网格填色） ============
JET6 = ['#0000c8', '#0064ff', '#00c8ff', '#00ff64', '#c8ff00', '#ff9600', '#ff0000']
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

p_all = proj_points(tm['Longitude'], tm['Latitude'])
tm = tm.assign(px=p_all.x.values, py=p_all.y.values)
tm['cx'] = np.floor(tm['px'] / CELL).astype(int)
tm['cy'] = np.floor(tm['py'] / CELL).astype(int)
for ind in INDS:
    sub = tm[tm['indicator'] == ind]
    cell = sub.groupby(['cx', 'cy'])['sen_slope'].mean()
    edges = balanced_edges(cell.values, None)
    # 强制 0 为中轴：以最大绝对值对称分档
    vmax = max(abs(edges[0]), abs(edges[-1]))
    vmax = nice(vmax) if vmax > 0 else 1
    edges = np.linspace(-vmax, vmax, 7)
    edges = np.unique(np.round(edges, 4))
    cmap = ListedColormap(JET6[:len(edges) - 1])
    norm = BoundaryNorm(edges, cmap.N)
    fig, ax = new_map()
    plot_grid_cells(ax, cell.to_dict(), cmap, norm)
    legend_bars_bl(ax, edges, cmap, norm, f'{UNITS[ind]}·month⁻¹')
    finish_map(fig, ax,
               f"Sen's slope of {CNAMES[ind]} trend, 2016–2023",
               f'step2_trend/fig_sen_{ind}.png')

# ============ 4. MGWR 多年均值局部系数：四张单图（step3_mgwr/） ============
mg = pd.read_csv(f'{DATA}/mgwr_results.csv')
p_mg = proj_points(mg['Longitude'], mg['Latitude'])
mg = mg.assign(px=p_mg.x.values, py=p_mg.y.values)
mg['cx'] = np.floor(mg['px'] / CELL).astype(int)
mg['cy'] = np.floor(mg['py'] / CELL).astype(int)
os.makedirs(f'{OUT}/step3_mgwr', exist_ok=True)
for ind in INDS:
    sub = mg[mg['indicator'] == ind]
    cell = sub.groupby(['cx', 'cy'])['local_baseline_mean'].mean()
    edges = balanced_edges(cell.values, None)
    # 跨 0 才插 0 作为分档边界；单边分布直接用均衡档，避免色块一边倒
    if edges[0] < 0 < edges[-1]:
        edges = np.unique(np.append(edges, 0.0))
        edges.sort()
    cmap = ListedColormap(JET6[:len(edges) - 1])
    norm = BoundaryNorm(edges, cmap.N)
    fig, ax = new_map()
    plot_grid_cells(ax, cell.to_dict(), cmap, norm)
    legend_bars_bl(ax, edges, cmap, norm, 'local coef.')
    finish_map(fig, ax,
               f'MGWR local coefficient of baseline mean: {CNAMES[ind]}',
               f'step3_mgwr/fig_mgwr_{ind}.png')

# ============ 5. STARIMA 逐湖拟合优度 R2：四张单图（step4_starima/） ============
r2 = pd.read_csv(f'{DATA}/starima_r2_by_lake.csv')
sites = pd.read_csv(f'{DATA}/cluster_results.csv')[['Site', 'Longitude', 'Latitude']]
r2 = r2.merge(sites, on='Site', how='left')
# 剔除退化序列产生的失效拟合（R2 超出 [-1,1] 物理无意义）
r2 = r2[(r2['R2_one_step'] >= -1) & (r2['R2_one_step'] <= 1)]
p_r2 = proj_points(r2['Longitude'], r2['Latitude'])
r2 = r2.assign(px=p_r2.x.values, py=p_r2.y.values)
r2['cx'] = np.floor(r2['px'] / CELL).astype(int)
r2['cy'] = np.floor(r2['py'] / CELL).astype(int)
os.makedirs(f'{OUT}/step4_starima', exist_ok=True)
for ind in INDS:
    sub = r2[r2['indicator'] == ind]
    cell = sub.groupby(['cx', 'cy'])['R2_one_step'].mean()
    edges = balanced_edges(cell.values, None)
    cmap = ListedColormap(JET6[:len(edges) - 1])
    norm = BoundaryNorm(edges, cmap.N)
    fig, ax = new_map()
    plot_grid_cells(ax, cell.to_dict(), cmap, norm)
    legend_bars_bl(ax, edges, cmap, norm, 'R²')
    finish_map(fig, ax,
               f'STARIMA per-lake one-step fit R²: {CNAMES[ind]}',
               f'step4_starima/fig_starima_{ind}.png')
print('done')
