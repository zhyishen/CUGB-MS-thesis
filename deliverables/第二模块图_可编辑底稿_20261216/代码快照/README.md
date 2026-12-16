# 第二模块前期预研代码：湖泊水质演变速率的时空特征

口径：第二章的 155 个长序列湖泊 × 4 指标 × 96 个月（2016-01—2023-12），使用 `data_revised/standardized_long_dataset.csv` 的全局 Min-Max 归一化值。

## 环境

本机项目内虚拟环境：`analysis_output/module2_venv`（Python 3.12，`--system-site-packages`）。

```powershell
$vpy = "analysis_output/module2_venv/Scripts/python.exe"
& $vpy -m pip install -r code/module2/requirements.txt
```

如需重建虚拟环境：

```powershell
D:\ai\JingshenAgent\resources\jingshen-runtime\python\python.exe -m venv --system-site-packages analysis_output/module2_venv
analysis_output\module2_venv\Scripts\python.exe -m pip install -r code/module2/requirements.txt
```

## 运行顺序

所有命令在项目根目录运行，并建议设置 `$env:PYTHONIOENCODING='utf-8'`。

1. `code/module2/01_build_rates.py`
   - 构建 `data_module2/rates_monthly.csv`（d1）、`rates_annual.csv`（d12）、`rate_moments.csv`；
   - 生成 `figs/module2/fig01_rate_derivation.png`、`fig02_rate_distributions.png`。
2. `code/module2/02_rate_features_cluster.py`
   - 生成逐序列速率特征、FFT 频带占比、K-Means 动态类型、孤立森林异常评分；
   - 输出 `rate_features_by_series.csv`、`lake_dynamic_clusters.csv`、`cluster_k_selection.csv`、`cluster_profiles.csv`、`fft_band_summary.csv`。
3. `code/module2/03_models.py`
   - 训练/评估 ETS、Kalman、TCN、PatchTST 与持续性基准；
   - 输出 `pred_*`、`model_metrics.csv`、`model_rmse_by_horizon.csv`、`abrupt_event_metrics.csv`、`deep_validation.csv`。
   - 可用 `--force` 重算已有缓存。
4. `code/module2/04a_cluster_figures.py`、`code/module2/04b_model_figures.py`
   - 生成 `fig03` 及 `fig04`–`fig09`。

公共常量/色板/路径在 `common.py`。TCN 与 PatchTST 在 `deep_models.py`（小型 CPU 原型，非官方实现）。

## 图件底稿

`common.py` 的 `save_fig()` 会同时写出最终 PNG（`figs/module2/`）和可编辑 SVG 底稿（`deliverables/第二模块图_可编辑底稿_20261216/svg/`），文字保留为可编辑文本。仅刷新 SVG 时设置 `$env:M2_DRAFT_ONLY='1'` 后重跑对应绘图脚本；底稿目录另含脚本快照和对应关系说明。第二章 R 图的同类底稿在 `deliverables/第二章R图_可编辑底稿_20261216/`。

## 时间切分

- 训练期：月际速率 2016-02—2021-12；年际速率 2017-01—2021-12。
- 深度模型早停：用 2021 年作为内层验证（内层训练截至 2020-12），确定 epoch 数后用完整训练期重训。
- 测试期：2022-01—2023-12，共 24 个月，全部模型一致。
- Task A：月际速率一步预测（使用真实历史窗口/滤波更新）；Task B：年际速率 24 步预测。

## 结果

结果表和报告见 `deliverables/第二模块前期预研报告_20261216.md`；图见 `figs/module2/`，数值表见 `data_module2/`。
