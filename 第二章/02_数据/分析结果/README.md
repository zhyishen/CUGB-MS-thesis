# 第二章 2026-12-20 旧 B 方案站点层级基线分析输出（历史，仅供追溯）

> **时效说明（2026-12-29 更新）：** 第二章所有当前分析均已统一为 75 个湖泊口径，当前趋势、稳定性、空间自相关、FE/AR/STAR、时间验证、聚类和 OLS/GWR/MGWR 的正式结果在 [导师方案重算/](../导师方案重算/README.md)，当前方法说明见 [第二章湖泊口径重算说明_20261229.md](../../05_说明与校验/第二章湖泊口径重算说明_20261229.md)。本目录只保留 2026-12-20 旧 B 方案站点层级基线，用于历史追溯与旧站点级聚类底稿；当前 01–08 流程不读取本目录，**也不再用于附录 C 的 MGWR/GWR 或第二章当前主推断**，尤其不能用本目录旧 AR(1)-MK 趋势、旧 STAR 留出验证、旧站点 MGWR/GWR 或旧站点级聚类替代新结果。

本目录由 `第二章/03_代码/01_分析建模/` 中的脚本重新计算。**2026-12-20 旧口径：应作者要求，趋势检验恢复原 AR(1) 预白化 Mann-Kendall＋Sen；MGWR/GWR、STAR(1)、聚类的修订保留。** 更早的旧基线（2026-12-14 版、随机留出）保存在 `analysis_output/revision_20261220/baseline/data_revised/`（本地备份，不入库）和 Git 历史提交 `21b06f5`。本轮中途曾试算的 HAC/FDR 趋势结果没有进入旧定稿，也不得与当前 `trend_matrix.csv` 混用。

运行环境：`C:\ProgramData\anaconda3\envs\benchmark\python.exe`（Python 3.10，numpy 1.26.4、pandas 2.3.3、scipy 1.15.2、statsmodels 0.14.6、scikit-learn 1.7.2、mgwr 2.2.1、matplotlib 3.10.9、pyproj 3.7.1）。在仓库根目录运行。

## 数据与样本（未变）

- 原始数据：根目录 `原始数据/Lakedata.csv`（GB18030，26,490 条记录、372 个站点、2016-01—2023-12），原始文件只读；`20_preprocess.py` 通过仓库相对路径读取它。
- 去重：按（Site, Year, Month）取四项指标算术平均，得 25,882 条（净减少 608 条）。
- 分析样本：2016-01 与 2023-12 四项指标均有实测，且四项指标各自缺失均不超过 12 个月，最终 155 个长序列监测点位，分属 75 个湖泊。
- 不进行端点外推或跨站空间插补；原始缺失与判为离群而置缺的观测均在序列内部线性插值。异常判据为去趋势后的日历月残差超过 max(4×MAD, 绝对阈值) 或超出物理范围。
- 原始缺失 928（1.56%），异常标记 1,063（1.81%），填补 1,991，残余缺失 0。

## 类别、文件与最终口径

| 文件 | 内容 |
|---|---|
| `standardized_long_dataset.csv`、`sample_sites.csv`、`minmax_scalers.csv` | 155 个监测点位（75 个湖泊）× 96 月面板、原始量纲与 Min-Max 归一化、样本与缩放参数 |
| `qc_report_by_series.csv`、`outliers_log.csv`、`preprocess_summary.json`、`fft_features.csv` | 质控、FFT 特征（样本口径未变） |
| `trend_matrix.csv` | **恢复为原 AR(1) 预白化 MK＋Sen 口径**：620 个检验的 `MK_Z/MK_P/significant/trend` 与 `sen_slope`（原始量纲/月）；未做多重比较校正。WT 0、DO 8、TN 26、TP 52 个显著（原始 P<0.05） |
| `spatial_W_knn5.csv` | 155 个监测点位 K=5 最近邻反距离行归一化权重 |
| `starima_coefficients.csv`、`starima_r2_by_lake.csv`、`starima_fitted.csv`、`model_compare_temporal.csv` | 本轮新 STAR(1)/AR(1) 口径保留：二者均含日历月与站点固定效应，系数标准误按站点聚类；R² 为组内口径；2023 一步留出重估全部系数（含固定效应） |
| `gwr_summary.csv`、`mgwr_summary.csv`、`mgwr_tvalues.csv` | 官方 `mgwr` 2.2.1 的 GWR/MGWR，使用原始量纲 Sen 斜率/月（未季节调整）作因变量；Albers 等面积投影（km），自适应双平方核，AICc；局部斜率作逐指标 BH-FDR |
| `model_compare_spatial.csv` | OLS/GWR/MGWR 全样本 R²、调整 R²、AICc、ENP、RMSE；`test_R2`/`test_RMSE` 为 K-Means 空间分块交叉验证（8 块 × 3 套种子 42/43/44）的均值及标准差。MGWR 测试预测由训练折拟合系数曲面近似得到 |
| `cluster_features.csv`、`cluster_results.csv`、`cluster_feature_means.csv`、`cluster_k_selection.csv`、`cluster_summary.json`、`cluster_stability.csv`、`cluster_seed_stability.csv` | 2026-12-20 旧站点层级聚类（历史底稿）：四项原 Sen 斜率/年＋四项归一化序列月际差分标准差；100 次站点层级 Bootstrap 与 6 个种子 ARI；现附录 D 已改为 75 个湖泊的统一观测口径聚类，当前文件在 `../导师方案重算/cluster_lake_*` |

## 复现命令

```powershell
$py = 'C:\ProgramData\anaconda3\envs\benchmark\python.exe'
& $py '第二章\03_代码\01_分析建模\22_trend.py'
& $py '第二章\03_代码\01_分析建模\23_starima.py'
& $py '第二章\03_代码\01_分析建模\25_mgwr_gwr.py'
& $py '第二章\03_代码\01_分析建模\26_spatial_validation.py'
& $py '第二章\03_代码\01_分析建模\24_cluster.py'
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\02_绘图_R\99_render_all.R'
```

`21_trend_lib.py`、`22_trend.py` 已按作者要求恢复原趋势实现；`20_preprocess.py` 与质控数据本轮未重跑。`24_cluster.py` 的斜率特征改用原 `trend_matrix.sen_slope×12`，`25/26` 直接用原 `sen_slope` 重算；因此最终数值与 2026-12-20 中途 HAC 试算版不同。

**正式图件由 R 生成。** 上面的旧 R 脚本将 14 张历史图写入 `第二章/04_图件/正式PNG/`，SVG 写入 `第二章/04_图件/可编辑SVG/svg/`；当前正文只引用其中的站点图 `fig_sites.png`（现为图 2.1），其余 12 张当前图由 `10_导师方案图件_R/` 生成。依赖版本见 `第二章/03_代码/02_绘图_R/requirements_R.txt`。`第二章/03_代码/03_绘图_Python回退/` 的旧 matplotlib 绘图实现仅保留作数据核对与预览回退，输出改写到被忽略的 `analysis_output/legacy_python_png/`，不覆盖正式 R 图、不应在定稿流程中执行。

## 2026-12-20 旧基线关键数值（历史；均以本目录 CSV 为准）

- **趋势（原口径）**：WT 0/155；DO 8（5.2%，全部上升）；TN 26（16.8%，11 升/15 降）；TP 52（33.5%，48 降/4 升）。全 620 次检验原始 P<0.05 共 86 个，未进行多重比较校正。
- **STAR(1) 固定效应**：Φ₁ WT 0.3602、DO 0.4522、TN 0.5734、TP 0.4960；Θ₁ 0.1668、0.1526、0.1582、0.1166，均 P<0.001；组内 R² 0.898/0.559/0.460/0.307。AR(1) 的组内 R² 0.897/0.554/0.451/0.301。2023 测试 R² STAR 0.936/0.632/0.789/0.705，AR(1) 0.936/0.640/0.794/0.699。
- **官方 MGWR（原 Sen 斜率）**：WT 带宽(64,58)、R² 0.270、调整 R² 0.194、AICc −873.49、ENP 14.54、FDR 显著 0；DO (20,45)、0.609、0.523、−1005.52、27.79、132（75 负/57 正）；TN (47,56)、0.560、0.505、−1184.79、17.08、66（28 负/38 正）；TP (153,82)、0.273、0.239、−2069.00、6.78、85（85 负/0 正）。GWR 全样本 R² 0.179/0.496/0.547/0.249；MGWR 四项的 R²、调整 R²、AICc 均优于对应 GWR/OLS。
- **空间分块 CV R²**：WT OLS −0.106/GWR −0.519/MGWR −1.037；DO −0.295/−0.372/−0.390；TN −0.183/−0.946/−0.542；TP 0.054/0.088/0.041。仅 TP 三模型为正且 GWR 最高；WT/DO/TN 均为负且 OLS 最高；MGWR 未在任何指标取得最优折外表现。
- **探索性聚类（原 Sen 斜率）**：k=2..8 轮廓系数 0.191、0.204、0.207、0.210、0.220、0.231、0.210；最高 k=7。k=2 低波动组 71、高波动组 84，轮廓系数 0.191；月际差分标准差组间绝对 Cohen d 1.08～1.40，Sen 斜率仅 0.12～0.33；Bootstrap ARI 中位数 0.886、5% 分位 0.104、ARI≥0.75 的比例 0.80。仅作探索性描述，不作正式类型学。
- 2026-12-20 中途 HAC/FDR 试算输出只在 `analysis_output/revision_20261220/` 的构建日志/临时文件中，已被最终数据覆盖，不作为论文依据。
