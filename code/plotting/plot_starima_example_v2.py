# -*- coding: utf-8 -*-
"""图2.24 STARIMA 拟合示例 v2
改进点：
- 每湖主面板（观测 vs 一步拟合，浅灰填充误差带）+ 下方残差条带
- 图例移到面板上方，不再压数据线
- x 轴按各湖实际数据范围，不再留 2016-2017 空白
挑选规则不变：WT 指标、修复前缺失 ≤8 个月湖中，R² 最高者 + 中位者。
输出：figs/versions/starima_example_v2/fig_starima_example.png
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/versions/starima_example_v2'

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

r2 = pd.read_csv(f'{DATA}/starima_r2_by_lake.csv')
mr_wt = pd.read_csv(f'{DATA}/missing_report.csv')
miss_wt = mr_wt[mr_wt['indicator'] == 'WT'].set_index('Site')[
    'missing_before']
r2w = r2[(r2['indicator'] == 'WT') &
         (r2['R2_one_step'].between(-1, 1))].copy()
r2w['miss'] = r2w['Site'].map(miss_wt)
r2w = r2w[r2w['miss'] <= 8]
best = r2w.loc[r2w['R2_one_step'].idxmax()]
med_v = r2w['R2_one_step'].median()
med = r2w.loc[(r2w['R2_one_step'] - med_v).abs().idxmin()]

sf = pd.read_csv(f'{DATA}/starima_fitted.csv', parse_dates=['date'])
sfw = sf[sf['indicator'] == 'WT']

cases = [(best['Site'], best['R2_one_step'], int(best['miss']),
          '高拟合示例'),
         (med['Site'], med['R2_one_step'], int(med['miss']), '中等拟合示例')]

os.makedirs(OUT, exist_ok=True)
fig = plt.figure(figsize=(13, 5.6))
gs = fig.add_gridspec(2, 2, height_ratios=[3, 1], hspace=0.08,
                      wspace=0.08, left=0.06, right=0.98,
                      top=0.86, bottom=0.10)
for j, (site, rv, miss_n, tag) in enumerate(cases):
    s = sfw[sfw['Site'] == site].sort_values('date')
    ax = fig.add_subplot(gs[0, j])
    rx = fig.add_subplot(gs[1, j], sharex=ax)
    ax.plot(s['date'], s['observed'], color='#08519c', lw=1.8,
            label='观测值', zorder=3)
    ax.plot(s['date'], s['fitted_one_step'], color='#cb181d', lw=1.5,
            ls='--', label='一步拟合值', zorder=4)
    ax.fill_between(s['date'], s['observed'], s['fitted_one_step'],
                    color='#9ecae1', alpha=0.35, zorder=2)
    ax.set_title(f'{tag}：{site}（$R^2$={rv:.2f}，'
                 f'修复前缺失 {miss_n} 个月）', fontsize=12)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=9.5, loc='upper right', ncol=2, framealpha=0.9)
    ax.set_xlim(s['date'].min(), s['date'].max())
    plt.setp(ax.get_xticklabels(), visible=False)
    ax.tick_params(labelsize=9.5)
    if j == 0:
        ax.set_ylabel('水温（归一化）', fontsize=10.5)
    # 残差条带
    res = s['observed'].values - s['fitted_one_step'].values
    rx.fill_between(s['date'], 0, res, color='#636363', alpha=0.55)
    rx.axhline(0, color='k', lw=0.8)
    rx.set_ylim(-max(np.abs(res)) * 1.15, max(np.abs(res)) * 1.15)
    rx.grid(alpha=0.3)
    rx.tick_params(labelsize=9.5)
    rx.xaxis.set_major_locator(mdates.YearLocator())
    rx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    if j == 0:
        rx.set_ylabel('残差', fontsize=10.5)
    rx.set_xlabel('年份', fontsize=10.5)
fig.suptitle('STARIMA 模型逐湖一步拟合示例（水温，归一化）',
             fontsize=13.5, fontweight='bold')
fig.savefig(f'{OUT}/fig_starima_example.png', dpi=300)
plt.close(fig)
print('saved', f'{OUT}/fig_starima_example.png')
for site, rv, miss_n, tag in cases:
    print(f'  {tag}: {site} R2={rv:.3f} miss={miss_n}')
