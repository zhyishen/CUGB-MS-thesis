# -*- coding: utf-8 -*-
"""重跑 MGWR（与 chapter3_1_trend_analysis.py step3 完全同构），
额外保存逐湖 t 值，用于"系数色点 + 不显著置灰"图。

输入：outputs/ch3_1_Lakedata/{trend_matrix.csv, standardized_long_dataset.csv}
输出：outputs/ch3_1_Lakedata/mgwr_tvalues.csv
      列 = Site, indicator, Longitude, Latitude, sen_slope,
            local_baseline_mean, t_baseline_mean, sig_baseline (|t|>1.96),
            local_intercept, t_intercept

注意：gwr_helper.fit_mgwr 只重排了 params/bws，tvalues 仍是 mgwr 原生
顺序 [intercept, x...]，此处同步重排为 [x..., intercept]。
"""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r'E:/benchmark/scripts')
from gwr_helper import fit_mgwr

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
INDS = ['WT', 'DO', 'TN', 'TP']

tm = pd.read_csv(f'{DATA}/trend_matrix.csv')
long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv')
baseline = long.groupby('Site')[INDS].mean()
lake_type = long.groupby('Site')['Type'].first().map(
    {'Lake': 0, 'Reservoir': 1})

rows, summary = [], []
for ind in INDS:
    sub = tm[tm['indicator'] == ind].reset_index(drop=True)
    coords = sub[['Longitude', 'Latitude']].values
    y = sub['sen_slope'].values.reshape(-1, 1)
    xs, var_names = [], ['intercept']
    v = sub['Site'].map(baseline[ind]).values.astype(float)
    if v.std(ddof=1) > 0:
        xs.append((v - v.mean()) / v.std(ddof=1))
        var_names.append('baseline_mean')
    tv = sub['Site'].map(lake_type).values.astype(float)
    if tv.std(ddof=1) > 0:
        xs.append((tv - tv.mean()) / tv.std(ddof=1))
        var_names.append('type')
    X = np.column_stack(xs + [np.ones(len(sub))])
    results, model = fit_mgwr(coords, y, X)
    # 重排 tvalues：[intercept, x...] -> [x..., intercept]，与 params 对齐
    tvals = np.column_stack([results.tvalues[:, 1:],
                             results.tvalues[:, 0]])
    params = results.params
    bws = model.bws
    coef = {'intercept': params[:, -1]}
    tval = {'intercept': tvals[:, -1]}
    bw = {'intercept': bws[-1]}
    for j, name in enumerate(var_names[1:]):
        coef[name] = params[:, j]
        tval[name] = tvals[:, j]
        bw[name] = bws[j]
    print(f'{ind}: vars={var_names}, bw='
          + ', '.join(f'{k}={bw[k]:.0f}' for k in var_names)
          + f' | R2={results.R2:.3f} AICc={results.aicc:.2f}')
    if 'baseline_mean' in tval:
        sig = np.abs(tval['baseline_mean']) > 1.96
        print(f'   baseline_mean: |t|>1.96 的湖 {sig.sum()}/{len(sub)} '
              f'({sig.mean():.1%})')
    summary.append({'indicator': ind, 'var_names': '|'.join(var_names),
                    'R2': results.R2, 'AICc': results.aicc,
                    **{f'bw_{k}': bw[k] for k in var_names}})
    for i in range(len(sub)):
        rows.append({
            'Site': sub.loc[i, 'Site'], 'indicator': ind,
            'Longitude': sub.loc[i, 'Longitude'],
            'Latitude': sub.loc[i, 'Latitude'],
            'sen_slope': sub.loc[i, 'sen_slope'],
            'local_baseline_mean': (coef['baseline_mean'][i]
                                    if 'baseline_mean' in coef else np.nan),
            't_baseline_mean': (tval['baseline_mean'][i]
                                if 'baseline_mean' in tval else np.nan),
            'sig_baseline': (bool(np.abs(tval['baseline_mean'][i]) > 1.96)
                             if 'baseline_mean' in tval else False),
            'local_intercept': coef['intercept'][i],
            't_intercept': tval['intercept'][i]})

out = pd.DataFrame(rows)
out.to_csv(f'{DATA}/mgwr_tvalues.csv', index=False, encoding='utf-8-sig')
pd.DataFrame(summary).to_csv(f'{DATA}/mgwr_tvalues_summary.csv',
                             index=False, encoding='utf-8-sig')
print('saved mgwr_tvalues.csv, mgwr_tvalues_summary.csv')

# 与旧 mgwr_results.csv 对拍：local_baseline_mean 应一致
old = pd.read_csv(f'{DATA}/mgwr_results.csv')
m = out.merge(old, on=['Site', 'indicator'], suffixes=('', '_old'))
diff = np.abs(m['local_baseline_mean'] - m['local_baseline_mean_old']).max()
print(f'与旧结果对拍：local_baseline_mean 最大绝对差 = {diff:.3e}')
