# data_revised：第二章修订版分析输出

本目录由 `code/analysis/20_preprocess.py` 起的一组脚本从原始 `Lakedata.csv`
重新计算得到，不是对原 `data/` 的后处理。原 `data/` 保留为修订前版本，便于对照。

## 数据与样本

- 原始数据：`C:\Users\Administrator\Nutstore\1\我的坚果云\科研相关\湖泊论文\chinalake\Lakedata.csv`
  （GB18030 编码，26,490 条记录、372 个站点、2016-01—2023-12）。
- 去重：按（Site, Year, Month）取四项指标算术平均，得 25,882 条（净减少 608 条）。
- 分析样本：2016-01 与 2023-12 四项指标均有实测，且四项指标各自缺失均不超过 12 个月
  的 155 个长序列湖泊（覆盖率≥87.5%；最长连续缺失≤5 个月）。
- 不进行任何端点外推或跨站空间插补；所有缺失与异常置缺均在序列内部线性插值。
- 异常识别：对每站—指标先以 Sen 斜率去趋势，再按日历月取中位数；残差超过
  max(4×MAD, 指标绝对阈值) 判为统计异常，超出物理范围判为物理异常。
  绝对阈值：WT 1.5℃、DO 1.0 mg/L、TN 0.2 mg/L、TP 0.02 mg/L。

## 主要输出

| 文件 | 内容 |
|---|---|
| `standardized_long_dataset.csv` | 155 湖 × 96 月长面板（原始量纲与 Min-Max 归一化） |
| `sample_sites.csv` | 155 个样本站点的坐标与元数据 |
| `qc_report_by_series.csv` | 每站—指标原始缺失、异常标记、插值数量 |
| `outliers_log.csv` | 1,063 个被标记观测的明细 |
| `preprocess_summary.json` | 预处理汇总数字 |
| `fft_features.csv` | FFT 主导周期与年周期振幅 |
| `trend_matrix.csv` | AR(1) 预白化 MK 检验 + Sen 斜率（155×4） |
| `spatial_W_knn5.csv` | 155 湖 K=5 最近邻反距离行归一化权重矩阵 |
| `starima_coefficients.csv` | STAR(1) 系数、标准误、t 值、p 值 |
| `starima_r2_by_lake.csv`、`starima_fitted.csv` | 逐湖一步拟合 R² 与拟合序列 |
| `mgwr_tvalues.csv`、`mgwr_summary.csv` | MGWR 局部系数、t 值、带宽与拟合指标 |
| `model_compare_spatial.csv` | OLS/GWR/MGWR 同标尺对比（80/20 湖泊留出，seed=42） |
| `model_compare_temporal.csv` | AR(1)/STAR(1) 同标尺对比（2023 年留出） |
| `cluster_features.csv`、`cluster_results.csv`、`cluster_k_selection.csv` | K-Means 特征、结果与轮廓系数 |

## 复现

使用带 numpy/pandas/matplotlib 的 Python（本机为
`D:\ai\JingshenAgent\resources\jingshen-runtime\python\python.exe`），在仓库根目录依次运行：

```
python code/analysis/20_preprocess.py
python code/analysis/22_trend.py
python code/analysis/23_starima.py
python code/analysis/25_mgwr_gwr.py
python code/analysis/24_cluster.py
```

作图脚本为 `code/analysis/40_plot_*.py` 至 `48_plot_sites.py`，输出到
`figs/chapter2/_trim/` 中被 `chapters/chap02.tex` 引用的 14 张图。其中 `fig_flow.png`
也已按 155 湖样本与新的质控/建模流程重绘（`49_plot_flow.py`），14 张图均为当前版本。

## 注意事项

- GWR/MGWR 由 `code/analysis/11_gwr_test.py` 与 `25_mgwr_gwr.py` 用 numpy 实现，
  自适应双平方核、AICc 网格选带宽；GWR 公式与存档结果逐值对齐验证过，
  MGWR 在存档带宽下的 R² 与局部系数与存档一致（四指标 R² 误差<0.001），
  AICc 相差约 5 以内；但不等同于 mgwr 官方包的输出，局部 t 检验为局部加权最小二乘近似。
- 注意：原 `data/mgwr_tvalues.csv` 的 `t_baseline_mean` 与系数列错位（该列实际对应
  `local_intercept`），旧稿的 MGWR 显著湖泊数是按截距 t 得到的；本目录的
  `mgwr_tvalues.csv` 已按多年均值斜率的 t 正确保存。
- 155 湖样本以长江流域为主（101 个），不可外推到全部 372 个站点。
