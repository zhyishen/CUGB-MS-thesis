# 第三章前期预研代码：湖泊水质演变速率的时空特征

口径：第二章的 155 个长序列监测点位（分属 75 个湖泊）× 4 指标 × 96 个月（2016-01—2023-12），使用 `第二章/02_数据/分析结果/standardized_long_dataset.csv` 的全局 Min-Max 归一化值。

## 环境

本机项目内虚拟环境：`analysis_output/module2_venv`（Python 3.12，`--system-site-packages`）。

```powershell
$vpy = "analysis_output/module2_venv/Scripts/python.exe"
& $vpy -m pip install -r 第三章前期预研/03_代码/01_分析预测/requirements.txt
```

如需重建虚拟环境：

```powershell
D:\ai\JingshenAgent\resources\jingshen-runtime\python\python.exe -m venv --system-site-packages analysis_output/module2_venv
analysis_output\module2_venv\Scripts\python.exe -m pip install -r 第三章前期预研/03_代码/01_分析预测/requirements.txt
```

## 运行顺序

所有命令在项目根目录运行，并建议设置 `$env:PYTHONIOENCODING='utf-8'`。

1. `第三章前期预研/03_代码/01_分析预测/01_build_rates.py`
   - 构建 `第三章前期预研/02_数据/rates_monthly.csv`（d1）、`rates_annual.csv`（d12）、`rate_moments.csv`；
   - 同时旧的 Python 绘图函数会把预览写到本地忽略目录 `analysis_output/legacy_matplotlib_png/`；正式 `fig01`、`fig02` 当前来自 R 绘图脚本。
2. `第三章前期预研/03_代码/01_分析预测/02_rate_features_cluster.py`
   - 生成逐序列速率特征、FFT 频带占比、K-Means 动态类型、孤立森林异常评分；
   - 输出 `rate_features_by_series.csv`、`lake_dynamic_clusters.csv`、`cluster_k_selection.csv`、`cluster_profiles.csv`、`fft_band_summary.csv`。
3. `第三章前期预研/03_代码/01_分析预测/03_models.py`
   - 训练/评估 ETS、Kalman、TCN、PatchTST 与持续性基准；
   - 输出 `pred_*`、`model_metrics.csv`、`model_rmse_by_horizon.csv`、`abrupt_event_metrics.csv`、`deep_validation.csv`。
   - 可用 `--force` 重算已有缓存。
4. `第三章前期预研/03_代码/03_绘图_Python回退/04a_cluster_figures.py`、`04b_model_figures.py`（旧 Matplotlib 版本）
   - 原先生成 `fig03` 及 `fig04`–`fig09`；2026-12-20 起正式图已改由 `第三章前期预研/03_代码/02_绘图_R/` 的 R/ggplot2 脚本生成。旧脚本输出只写本地忽略的 `analysis_output/legacy_matplotlib_png/` 与 `.../legacy_matplotlib_svg/`，不再写入正式图目录。

公共常量/色板/路径在 `01_分析预测/common.py`。TCN 与 PatchTST 在 `deep_models.py`（小型 CPU 原型，非官方实现）。旧绘图脚本运行时从 `01_分析预测/` 导入 `common`，它只把预览写到 `analysis_output/`，不改 `04_图件/`。

## 图件底稿

**当前正式图件为 R/ggplot2 版本。** 图 1–9 的 PNG 在 `第三章前期预研/04_图件/正式PNG/`，可编辑 SVG 在 `第三章前期预研/04_图件/可编辑SVG/svg/`。重绘命令：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第三章前期预研\03_代码\02_绘图_R\99_render_all.R'
```

脚本说明与逐图对应见 `第三章前期预研/03_代码/02_绘图_R/README.md`。旧 `common.py/save_fig()` 的输出已改到本地忽略的 `analysis_output/legacy_matplotlib_png/` 和 `legacy_matplotlib_svg/`，不能再覆盖正式图。第二章当前 R 底稿在 `第二章/04_图件/可编辑SVG/`。

## 时间切分

- 训练期：月际速率 2016-02—2021-12；年际速率 2017-01—2021-12。
- 深度模型早停：用 2021 年作为内层验证（内层训练截至 2020-12），确定 epoch 数后用完整训练期重训。
- 测试期：2022-01—2023-12，共 24 个月，全部模型一致。
- Task A：月际速率一步预测（使用真实历史窗口/滤波更新）；Task B：年际速率 24 步预测。

## 结果

结果表和报告见 `第三章前期预研/01_论文稿/第三章前期预研报告_20261216.md`；图见 `第三章前期预研/04_图件/正式PNG/`，数值表见 `第三章前期预研/02_数据/`。
