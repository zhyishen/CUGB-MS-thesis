# -*- coding: utf-8 -*-
"""导师要求：各算法在同一标尺下对比（benchmark）。
空间：OLS / GWR / MGWR —— 同因变量(Sen斜率)、同协变量(z-score基线均值)、
      同自适应bisquare核；样本内比较 R²、调整R²、AICc、RMSE，
      样本外按湖泊 80/20 留出（四指标共用同一划分，seed=42）比较测试集 R²/RMSE。
时序：AR(1) / STARIMA —— 同归一化面板、同堆叠OLS结构（仅差空间滞后项）；
      样本内比较全局R²/RMSE/MAE/逐湖R²中位数，
      样本外以 2016–2022 训练、2023 年 12 个月一步预测，比较测试 RMSE/MAE/R²。
输出：build/model_compare_spatial.csv、build/model_compare_temporal.csv、
      figs/chapter2/fig_model_cmp.png，并打印 LaTeX 表格行。
运行：C:\\ProgramData\\anaconda3\\envs\\benchmark\\python.exe build/compare_models.py
"""
import os
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, r'E:/benchmark/scripts')
from gwr_helper import (fit_mgwr, select_bandwidth, fit_gwr,          # noqa: E402
                        local_wls_predict, mgwr_smooth_predict)
import statsmodels.api as sm                                          # noqa: E402

DATA = r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata'
OUTCSV = r'E:/mycode/CUGB-MS-thesis/build'
OUTFIG = r'E:/mycode/CUGB-MS-thesis/figs/chapter2'
INDS = ['WT', 'DO', 'TN', 'TP']

tm = pd.read_csv(f'{DATA}/trend_matrix.csv')
long = pd.read_csv(f'{DATA}/standardized_long_dataset.csv', parse_dates=['date'])
baseline = long.groupby('Site')[INDS].mean()


def test_metrics(y_true, y_pred):
    resid = y_true.ravel() - y_pred.ravel()
    rmse = float(np.sqrt(np.mean(resid ** 2)))
    ss_tot = float(((y_true.ravel() - y_true.mean()) ** 2).sum())
    r2 = 1 - float((resid ** 2).sum()) / ss_tot if ss_tot > 0 else np.nan
    return r2, rmse


# ============ A. 空间模型：OLS / GWR / MGWR ============
rows = []
for ind in INDS:
    sub = tm[tm['indicator'] == ind].reset_index(drop=True)
    coords = sub[['Longitude', 'Latitude']].values
    y = sub['sen_slope'].values.reshape(-1, 1)
    n = len(y)
    v = sub['Site'].map(baseline[ind]).values.astype(float)
    vz = (v - v.mean()) / v.std(ddof=1)
    X = np.column_stack([vz, np.ones(n)])          # 截距最后（gwr_helper 约定）

    # 统一样本外划分：同一批 80/20 湖泊（四指标共用）
    rng = np.random.RandomState(42)
    perm = rng.permutation(n)
    n_tr = int(n * 0.8)
    tr, te = perm[:n_tr], perm[n_tr:]

    # ---- OLS ----
    ols = sm.OLS(y.ravel(), sm.add_constant(vz)).fit()
    rss = float((ols.resid ** 2).sum())
    k = 2
    aicc_ols = n * np.log(rss / n) + 2 * k + 2 * k * (k + 1) / (n - k - 1)
    ols_tr = sm.OLS(y[tr].ravel(), sm.add_constant(vz[tr])).fit()
    pred = ols_tr.predict(sm.add_constant(vz[te]))
    r2_te, rmse_te = test_metrics(y[te], pred)
    rows.append({'indicator': ind, 'model': 'OLS', 'R2': ols.rsquared,
                 'adj_R2': ols.rsquared_adj, 'AICc': aicc_ols,
                 'RMSE': float(np.sqrt(rss / n)),
                 'test_R2': r2_te, 'test_RMSE': rmse_te})

    # ---- GWR（单一最优带宽）----
    bw = select_bandwidth(coords, y, X, fixed=False, kernel='bisquare')
    _, gwr = fit_gwr(coords, y, X, bw, fixed=False, kernel='bisquare')
    rmse = float(np.sqrt(np.mean(gwr.resid_response ** 2)))
    # 样本外：带宽与拟合仅用训练湖
    bw_tr = select_bandwidth(coords[tr], y[tr], X[tr], fixed=False,
                             kernel='bisquare')
    pred, _ = local_wls_predict(coords[tr], X[tr], y[tr],
                                coords[te], X[te], bw_tr, False, 'bisquare')
    r2_te, rmse_te = test_metrics(y[te], pred)
    rows.append({'indicator': ind, 'model': 'GWR', 'R2': float(gwr.R2),
                 'adj_R2': float(gwr.adj_R2), 'AICc': float(gwr.aicc),
                 'RMSE': rmse, 'test_R2': r2_te, 'test_RMSE': rmse_te})
    print(f'{ind} GWR: bw={bw}, R2={gwr.R2:.4f}, test_R2={r2_te:.4f}',
          flush=True)

    # ---- MGWR（逐变量带宽，与原分析完全相同的调用）----
    res, model = fit_mgwr(coords, y, X, kernel='bisquare')
    rmse = float(np.sqrt(np.mean(res.resid_response ** 2)))
    res_tr, model_tr = fit_mgwr(coords[tr], y[tr], X[tr], kernel='bisquare')
    pred, _ = mgwr_smooth_predict(coords[tr], res_tr.params, model_tr.bws,
                                  coords[te], X[te])
    r2_te, rmse_te = test_metrics(y[te], pred)
    rows.append({'indicator': ind, 'model': 'MGWR', 'R2': float(res.R2),
                 'adj_R2': float(res.adj_R2), 'AICc': float(res.aicc),
                 'RMSE': rmse, 'test_R2': r2_te, 'test_RMSE': rmse_te})
    print(f'{ind} MGWR: bws={model.bws}, R2={res.R2:.4f}, test_R2={r2_te:.4f}',
          flush=True)

sp = pd.DataFrame(rows)
sp.to_csv(f'{OUTCSV}/model_compare_spatial.csv', index=False,
          encoding='utf-8-sig')
print(sp.round(4).to_string())

# ============ B. 时序模型：AR(1) / STARIMA ============
def haversine_km(lon1, lat1, lon2, lat2):
    R = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = np.radians(lat2 - lat1)
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(a))

cl = pd.read_csv(f'{DATA}/cluster_results.csv')   # Site 顺序与 meta 一致
sites = cl['Site'].tolist()
coords_c = cl[['Longitude', 'Latitude']].values
N = len(sites)
D = haversine_km(coords_c[:, 0, None], coords_c[:, 1, None],
                 coords_c[:, 0][None, :], coords_c[:, 1][None, :])
W = np.zeros((N, N))
for i in range(N):
    idx = np.argsort(D[i])[1:6]
    inv = 1.0 / np.maximum(D[i, idx], 1e-6)
    W[i, idx] = inv / inv.sum()
W_saved = np.loadtxt(f'{DATA}/spatial_W_knn5.csv', delimiter=',')
assert np.allclose(W, W_saved), '重建的 W 与存档不一致，Site 顺序有误'

full_idx = pd.date_range(long['date'].min(), long['date'].max(), freq='MS')
N_TRAIN = 84                                     # 2016-01 ~ 2022-12

def design(y_lag, W=None):
    cols = [np.ones(y_lag.size), y_lag.ravel()]
    if W is not None:
        cols.append((y_lag @ W.T).ravel())
    return np.column_stack(cols)

def fit_variants(mat, W):
    """样本内 + 样本外（2023 年一步预测）两套口径。"""
    out = {}
    for name, use_w in (('AR(1)', None), ('STARIMA', W)):
        # 样本内（全期）
        X = design(mat[:-1, :], use_w)
        beta, *_ = np.linalg.lstsq(X, mat[1:, :].ravel(), rcond=None)
        yhat = (X @ beta).reshape(mat[1:, :].shape)
        resid = mat[1:, :] - yhat
        r2 = 1 - (resid ** 2).sum() / ((mat[1:, :] - mat[1:, :].mean()) ** 2).sum()
        rmse = float(np.sqrt((resid ** 2).mean()))
        mae = float(np.abs(resid).mean())
        r2lake = np.full(mat.shape[1], np.nan)
        for j in range(mat.shape[1]):
            ss_res = (resid[:, j] ** 2).sum()
            ss_tot = ((mat[1:, j] - mat[1:, j].mean()) ** 2).sum()
            if ss_tot > 0:
                r2lake[j] = 1 - ss_res / ss_tot
        # 样本外：2016–2022 估计，2023 年 12 个月一步预测
        Xtr = design(mat[:N_TRAIN - 1, :], use_w)
        btr, *_ = np.linalg.lstsq(Xtr, mat[1:N_TRAIN, :].ravel(), rcond=None)
        Xte = design(mat[N_TRAIN - 1:-1, :], use_w)
        yte = mat[N_TRAIN:, :]
        resid_te = yte - (Xte @ btr).reshape(yte.shape)
        rmse_te = float(np.sqrt((resid_te ** 2).mean()))
        mae_te = float(np.abs(resid_te).mean())
        ss_tot_te = ((yte - yte.mean()) ** 2).sum()
        r2_te = (1 - float((resid_te ** 2).sum() / ss_tot_te)
                 if ss_tot_te > 0 else np.nan)
        out[name] = {'R2': float(r2), 'RMSE': rmse, 'MAE': mae,
                     'median_lake_R2': float(np.nanmedian(r2lake)),
                     'test_R2': r2_te, 'test_RMSE': rmse_te,
                     'test_MAE': mae_te}
    return out

trows = []
for ind in INDS:
    mat = (long.pivot_table(index='date', columns='Site', values=ind + '_norm')
                 .reindex(full_idx)[sites].values)
    res = fit_variants(mat, W)
    for name, r in res.items():
        trows.append({'indicator': ind, 'model': name, **r})
    print(f'{ind}: AR(1) test_RMSE={res["AR(1)"]["test_RMSE"]:.4f} vs '
          f'STARIMA test_RMSE={res["STARIMA"]["test_RMSE"]:.4f}', flush=True)

tp = pd.DataFrame(trows)
tp.to_csv(f'{OUTCSV}/model_compare_temporal.csv', index=False,
          encoding='utf-8-sig')
print(tp.round(4).to_string())

# ============ C. 对比图（中文标注，样本外口径） ============
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 12

CN_IND = {'WT': '水温', 'DO': '溶解氧', 'TN': '总氮', 'TP': '总磷'}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.2))

width = 0.26
xp = np.arange(len(INDS))
colors = {'OLS': '#9ecae1', 'GWR': '#4292c6', 'MGWR': '#08306b'}
for i, m in enumerate(['OLS', 'GWR', 'MGWR']):
    vals = [sp[(sp.indicator == ind) & (sp.model == m)]['test_R2'].iloc[0]
            for ind in INDS]
    a1.bar(xp + (i - 1) * width, vals, width, label=m, color=colors[m])
    for x, v in zip(xp + (i - 1) * width, vals):
        a1.text(x, v + 0.008 if v >= 0 else v - 0.028, f'{v:.3f}',
                ha='center', va='bottom', fontsize=8.5)
a1.axhline(0, color='#333333', lw=0.8)
a1.set_xticks(xp)
a1.set_xticklabels([CN_IND[i] for i in INDS])
a1.set_ylabel('测试集 R²（越高越好）')
a1.set_ylim(-0.38, 0.52)
a1.set_title('(a) 空间趋势模型：留出 20% 湖泊的样本外表现', fontsize=12.5)
a1.legend(fontsize=10, loc='upper left')
a1.grid(axis='y', alpha=0.3)

width2 = 0.34
colors2 = {'AR(1)': '#fdae6b', 'STARIMA': '#a50f15'}
for i, m in enumerate(['AR(1)', 'STARIMA']):
    vals = [tp[(tp.indicator == ind) & (tp.model == m)]['test_RMSE'].iloc[0]
            for ind in INDS]
    a2.bar(xp + (i - 0.5) * width2, vals, width2, label=m, color=colors2[m])
    for x, v in zip(xp + (i - 0.5) * width2, vals):
        a2.text(x, v + 0.0012, f'{v:.4f}', ha='center', va='bottom',
                fontsize=8.5)
a2.set_xticks(xp)
a2.set_xticklabels([CN_IND[i] for i in INDS])
a2.set_ylabel('测试集 RMSE（越低越好，归一化单位）')
a2.set_title('(b) 时序模型：2023 年留出时段的一步预测', fontsize=12.5)
a2.legend(fontsize=10)
a2.grid(axis='y', alpha=0.3)

fig.tight_layout()
fig.savefig(f'{OUTFIG}/fig_model_cmp.png', dpi=300)
print('saved fig_model_cmp.png')

# ============ D. 打印 LaTeX 表格行 ============
print('\n% 空间模型对比表行')
for ind in INDS:
    for m in ['OLS', 'GWR', 'MGWR']:
        r = sp[(sp.indicator == ind) & (sp.model == m)].iloc[0]
        print(f"{ind} & {m} & {r['R2']:.4f} & {r['adj_R2']:.4f} & "
              f"{r['AICc']:.1f} & {r['RMSE']:.2e} & {r['test_R2']:.4f} & "
              f"{r['test_RMSE']:.2e} \\\\")
print('\n% 时序模型对比表行')
for ind in INDS:
    for m in ['AR(1)', 'STARIMA']:
        r = tp[(tp.indicator == ind) & (tp.model == m)].iloc[0]
        print(f"{ind} & {m} & {r['R2']:.4f} & {r['RMSE']:.4f} & "
              f"{r['MAE']:.4f} & {r['median_lake_R2']:.4f} & "
              f"{r['test_R2']:.4f} & {r['test_RMSE']:.4f} \\\\")
print('done')
