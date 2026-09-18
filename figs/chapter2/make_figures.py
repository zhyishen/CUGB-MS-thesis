# -*- coding: utf-8 -*-
"""
硕士论文第二章插图生成脚本（共 5 张，矢量 PDF，另存 PNG 供检查）。
用法：python make_figures.py
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------- 路径 ----------------
RESULTS_DIR = 'C:/Users/zhyis/Documents/我的坚果云/科研相关/results'
DATA_DIR = 'E:/benchmark/data'
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- 字体：逐个试验证 ----------------
FONT_CANDIDATES = ['Microsoft YaHei', 'SimHei', 'Noto Sans SC']
available = {f.name for f in font_manager.fontManager.ttflist}
FONT_USED = None
for cand in FONT_CANDIDATES:
    if cand in available:
        FONT_USED = cand
        break
assert FONT_USED is not None, '未找到可用中文字体'
plt.rcParams['font.sans-serif'] = FONT_CANDIDATES  # 按优先级兜底
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10.5
print('使用字体:', FONT_USED)

# ---------------- 模型配色（Okabe-Ito，全篇章统一） ----------------
MODELS = ['OLS', 'GNNWR', 'CatGWR', 'MyModel']
MODEL_LABEL = {'OLS': 'OLS', 'GNNWR': 'GNNWR', 'CatGWR': 'CatGWR', 'MyModel': 'HyCatGWR'}
MODEL_COLOR = {
    'OLS': '#E69F00',      # 橙
    'GNNWR': '#56B4E9',    # 天蓝
    'CatGWR': '#009E73',   # 蓝绿
    'MyModel': '#D55E00',  # 朱红
}
DATASET_LABEL = {'lakedata': '全国湖泊数据集', 'ytbdata': '长江流域数据集'}
VARS = ['WT', 'TN', 'TP', 'Chl_a']


VAR_TEX = {'WT': 'WT', 'TN': 'TN', 'TP': 'TP', 'Chl_a': 'Chl-a'}


def beta_label(k, v):
    """子图标题，形如 (a) $\\beta_{\\mathrm{WT}}$"""
    return f'({"abcd"[k]}) $\\beta_{{\\mathrm{{{VAR_TEX[v]}}}}}$'


def clipped_norm(c):
    """按 2%~98% 分位数截断色标；跨 0 且两侧量级相当时以 0 居中。"""
    lo, hi = np.percentile(c, [2, 98])
    if lo < 0 < hi and min(-lo, hi) / max(-lo, hi) > 0.1:
        from matplotlib.colors import TwoSlopeNorm
        return TwoSlopeNorm(vcenter=0, vmin=lo, vmax=hi)
    from matplotlib.colors import Normalize
    return Normalize(vmin=lo, vmax=hi)


def save(fig, name):
    pdf = os.path.join(OUT_DIR, name + '.pdf')
    png = os.path.join(OUT_DIR, name + '.png')
    fig.savefig(pdf, bbox_inches='tight')
    fig.savefig(png, bbox_inches='tight', dpi=200)
    plt.close(fig)
    print('已生成:', pdf)


# ---------------- 数据加载 ----------------
summary = pd.read_csv(os.path.join(RESULTS_DIR, 'summary_all.csv'))
summary = summary[summary['model'].isin(MODELS)]  # 排除 GWR_fixed/GWR_adaptive/MGWR

split_lake = pd.read_csv(os.path.join(DATA_DIR, 'split_lakedata.csv'))
split_ytb = pd.read_csv(os.path.join(DATA_DIR, 'split_ytbdata.csv'))

betas_my = pd.read_csv(os.path.join(RESULTS_DIR, 'betas_MyModel_lakedata.csv'), encoding='utf-8-sig')
betas_cat = pd.read_csv(os.path.join(RESULTS_DIR, 'betas_CatGWR_lakedata.csv'), encoding='utf-8-sig')

# betas 第 i 行与 split_lakedata 第 i 行一一对应，按位置拼接坐标
assert len(betas_my) == len(split_lake) == 20060, f'行数不一致: {len(betas_my)} vs {len(split_lake)}'
assert len(betas_cat) == len(split_lake), f'行数不一致: {len(betas_cat)} vs {len(split_lake)}'
lon = split_lake['Longitude'].to_numpy()
lat = split_lake['Latitude'].to_numpy()


# ================= 图 1：站点空间分布 =================
def make_fig_sites():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.1), layout='constrained')
    sm = None
    for ax, (key, df), tag in zip(axes, [('lakedata', split_lake), ('ytbdata', split_ytb)], ['(a)', '(b)']):
        g = df.groupby('Site').agg(lon=('Longitude', 'mean'), lat=('Latitude', 'mean'), do=('DO', 'mean'))
        sm = ax.scatter(g['lon'], g['lat'], c=g['do'], cmap='viridis', s=14,
                        edgecolors='k', linewidths=0.3)
        ax.set_title(f'{tag} {DATASET_LABEL[key]}', fontsize=10.5)
        ax.set_xlabel('经度 (°)')
        ax.set_ylabel('纬度 (°)')
    cb = fig.colorbar(sm, ax=axes, shrink=0.85, pad=0.02, location='right')
    cb.set_label('溶解氧 (mg/L)')
    save(fig, 'fig_sites')


# ================= 图 2：测试集精度对比 =================
def make_fig_metrics():
    test = summary[(summary['split'] == 'test') & (summary['dataset'].isin(['lakedata', 'ytbdata']))]
    datasets = ['lakedata', 'ytbdata']
    metrics = [('R2', '(a) $R^2$'), ('RMSE', '(b) RMSE (mg/L)')]
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.0), layout='constrained')
    width = 0.19
    x = np.arange(len(datasets))
    handles = []
    for ax, (metric, title) in zip(axes, metrics):
        for i, m in enumerate(MODELS):
            vals = [test[(test['model'] == m) & (test['dataset'] == d)][metric].iloc[0] for d in datasets]
            bars = ax.bar(x + (i - 1.5) * width, vals, width,
                          label=MODEL_LABEL[m], color=MODEL_COLOR[m], edgecolor='k', linewidth=0.4)
            ax.bar_label(bars, fmt='%.3f', fontsize=7, padding=1.5)
            if len(handles) < len(MODELS):
                handles.append(bars)
        ax.set_xticks(x)
        ax.set_xticklabels([DATASET_LABEL[d] for d in datasets])
        ax.set_title(title, fontsize=10.5)
        ax.margins(y=0.18)
    fig.legend(handles, [MODEL_LABEL[m] for m in MODELS], ncols=4,
               loc='upper center', bbox_to_anchor=(0.5, 1.13), frameon=False, fontsize=9.5)
    save(fig, 'fig_metrics')


# ================= 图 3：本文模型局部回归系数空间分布 =================
def make_fig_beta_mymodel():
    fig, axes = plt.subplots(2, 2, figsize=(6.4, 5.6), layout='constrained')
    for k, (ax, v) in enumerate(zip(axes.flat, VARS)):
        c = betas_my[v].to_numpy()
        sc = ax.scatter(lon, lat, c=c, cmap='RdBu_r', s=2.5, norm=clipped_norm(c), linewidths=0)
        ax.set_title(beta_label(k, v), fontsize=10.5)
        ax.set_xlabel('经度 (°)')
        ax.set_ylabel('纬度 (°)')
        fig.colorbar(sc, ax=ax, shrink=0.85)
    save(fig, 'fig_beta_mymodel_lake')


# ================= 图 4：CatGWR 与本文模型系数面对比（TN） =================
def make_fig_beta_compare():
    v = 'TN'
    c_my = betas_my[v].to_numpy()
    c_cat = betas_cat[v].to_numpy()
    norm = clipped_norm(c_my)  # 共享色标：以本文模型的 2%~98% 分位数为准
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.0), layout='constrained')
    for ax, c, name, tag in zip(axes, [c_cat, c_my], ['CatGWR', 'HyCatGWR'], ['(a)', '(b)']):
        sc = ax.scatter(lon, lat, c=c, cmap='RdBu_r', s=3, norm=norm, linewidths=0)
        ax.set_title(f'{tag} {name}', fontsize=10.5)
        ax.set_xlabel('经度 (°)')
        ax.set_ylabel('纬度 (°)')
        ax.text(0.03, 0.97, f'均值 {c.mean():.3f}，标准差 {c.std():.2e}', transform=ax.transAxes,
                fontsize=9, va='top', ha='left',
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='0.5', alpha=0.85))
    cb = fig.colorbar(sc, ax=axes, shrink=0.9, pad=0.02, location='right')
    cb.set_label('$\\beta_{\\mathrm{TN}}$')
    save(fig, 'fig_beta_compare')


# ================= 图 5：局部系数分布直方图对比 =================
def make_fig_beta_hist():
    fig, axes = plt.subplots(2, 2, figsize=(6.4, 5.0), layout='constrained')
    for k, (ax, v) in enumerate(zip(axes.flat, VARS)):
        ax.hist(betas_cat[v].to_numpy(), bins=60, density=True, alpha=0.6,
                color=MODEL_COLOR['CatGWR'], label=MODEL_LABEL['CatGWR'], edgecolor='k', linewidth=0.3)
        ax.hist(betas_my[v].to_numpy(), bins=60, density=True, alpha=0.6,
                color=MODEL_COLOR['MyModel'], label=MODEL_LABEL['MyModel'], edgecolor='k', linewidth=0.3)
        # CatGWR 系数退化为尖峰（密度极高），用对数纵轴使两者分布同时可见
        ax.set_yscale('log')
        ax.set_title(beta_label(k, v), fontsize=10.5)
        ax.set_xlabel('系数值')
        ax.set_ylabel('密度 (log)')
        std_cat, std_my = betas_cat[v].std(), betas_my[v].std()
        fmt = lambda s: f'{s:.2f}' if s >= 0.01 else f'{s:.1e}'
        ax.text(0.03, 0.03,
                f'标准差: CatGWR {fmt(std_cat)}，HyCatGWR {fmt(std_my)}',
                transform=ax.transAxes, fontsize=8.5,
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='0.5', alpha=0.85))
        ax.legend(fontsize=9, frameon=False)
    save(fig, 'fig_beta_hist')


if __name__ == '__main__':
    make_fig_sites()
    make_fig_metrics()
    make_fig_beta_mymodel()
    make_fig_beta_compare()
    make_fig_beta_hist()
    print('全部完成。')
