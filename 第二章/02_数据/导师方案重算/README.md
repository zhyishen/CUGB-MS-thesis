# 第二章导师方案湖泊口径重算数据（2026-12-29，单一数据口径）

本目录是导师 2026-12-23 复核后，按“75 个湖泊/候选水体”口径重算的第二章当前分析输出。155 个监测站点仅作为上游观测样本，用于构造湖泊月值；所有当前统计以 75 个湖泊为观测单位。南四湖按 1 个湖泊计。原始输入仍是根目录只读的 `原始数据/Lakedata.csv`，本目录不修改原始数据。2026-12-29 按作者要求，正文只保留一套数据处理口径，不再设置 B/C 对照；STAR(1) 也只使用这套观测数据中的完整转移行。详细方法和结果见 [第二章湖泊口径重算说明_20261229.md](../../05_说明与校验/第二章湖泊口径重算说明_20261229.md)。

## 统一口径

- 对理化越界值置为缺失（仅 WT 1 个）；统计异常保留原实测值并增加质量标记，不因统计异常删除观测；原始缺失和统计异常均不作插值，也不为趋势分析补齐面板。
- **湖泊聚合**：对每个湖泊×指标×月，仅当该湖至少半数成员站点有有效观测时，取有效站点值的中位数作为湖泊月值；不追加插值或端点外推。75×96×4=28,800 个湖泊单元中，缺测 545 个（全湖站点均无有效观测 538 个、有效站点不足半数 7 个），有效 28,255 个。
- **STAR 转移样本**：仅使用当前月、本湖上月及权重非零邻湖上月均有效的观测转移行，缺失不插值；K5 下 WT/DO/TN/TP 可用行数分别为 6,161/6,702/6,710/6,636，同一指标内 FE1、FE2、AR(1)、STAR(1) 共用同一组行。
- 上游站点质量控制统计：原始缺失 928 个；物理越界 1 个；统计异常 1,062 个（WT 147、DO 200、TN 340、TP 375）；首末月统计异常候选 23 个均保留。`quality_summary.csv`、`quality_flags_A_B_C.csv`、`sample_sites_A.csv` 为上游站点文件；`quality_flags_lake_A_B_C.csv` 与 `sample_lakes_A.csv` 的文件名沿用历史流水线命名，当前分析统一使用其中的 A 列/样本。

## 文件

### 湖泊面板、样本与质控

| 文件 | 内容 |
|---|---|
| `sample_lakes_A.csv` | A 列口径的 75 个湖泊标识、成员站点数、质心、省、流域、水体口径置信度与依据 |
| `quality_flags_lake_A_B_C.csv` | 75 湖×96 月×4 指标长的湖泊面板：参与站点数、各口径有效站点数与湖泊月中位值（28,800 行；当前分析用 A 列） |
| `lake_quality_summary.csv` | 各指标湖泊层缺测、全湖无观测、有效站点不足半数、有效月份及不同口径缺测数 |
| `quality_summary.csv`、`quality_flags_A_B_C.csv`、`sample_sites_A.csv`、`sample_selection_372.csv` | 上游 155 个监测站点的质控、站点序列与样本筛选元数据 |

### 趋势、稳定性与方法/推断敏感性（均为湖泊层）

| 文件 | 内容 |
|---|---|
| `trend_seasonal_sen_A.csv` | 300 条湖泊—指标序列的季节 Sen、逐年剔除范围、8 次方向稳定性、整年置换 P、q75/q300/BY75 与湖泊元数据 |
| `trend_exact_summary.csv` | 按指标汇总整年置换未校正、q75、q300 的显著数、方向构成、中位斜率、IQR 与稳定性 |
| `trend_all_methods.csv` | 单一观测口径下 M1–M5 五种 MK 类检验的逐湖长表（1,500 行；含 S、方差、Z、P、q75/q300/BY75、斜率和方向冲突标记） |
| `trend_method_summary.csv` | 各方法、指标、多重校正口径的显著湖泊数与方向汇总 |
| `seasonal_HS1984.csv` | 跨月协方差修正的季节 MK/Hirsch-Slack 逐湖结果 |
| `seasonal_HS1984_summary.csv` | 跨月协方差检验的显著湖泊数汇总（未校正、q75、q300） |
| `serial_diagnostics.csv` | 简单 AR(1) 预白化残差的 lag-1、lag-12 逐湖诊断 |
| `serial_summary.csv` | 各指标残差自相关中位与超阈值湖泊数 |

### 空间分析（75 个湖泊质心）

| 文件 | 内容 |
|---|---|
| `spatial_moran_global.csv` | 四项指标在 K3/K5/K8/K10/同流域 K5 下的 Global Moran's I 与 1,999 次置换 P 值 |
| `spatial_lisa_K5.csv` | K5 权重下逐湖 LISA 的局部 I、象限、9999 次条件置换 P 与逐指标 BH-FDR `q_BH75` |
| `spatial_lisa_summary.csv` | 未校正与 FDR 校正后的 LISA 象限/显著湖泊计数 |
| `spatial_weight_summary.csv` | 湖泊空间权重的有向边数、最近邻距离分位数、跨流域边占比 |
| `spatial_basin_contrast.csv` | 长江与其余湖泊的趋势方向构成对照（含 q75 显著数） |
| `spatial_basin_tests.csv` | 长江—其余湖泊负向率的双侧 Fisher 精确检验结果 |
| `spatial_basin_detail.csv` | 流域汇总明细 |

### STAR/FE/AR 嵌套与条件时间验证（75 个湖泊）

| 文件 | 内容 |
|---|---|
| `star_nested_fit.csv` | FE1、FE2、AR(1)、STAR(1) 的湖泊组内/总体拟合与增量；各模型仅使用观测完整转移行，K5 下 WT/DO/TN/TP 的 n 为 6,161/6,702/6,710/6,636；其他权重只拟合 STAR(1) 作稳健性 |
| `star_coefficients.csv` | 常数项、Φ、Θ 等系数及湖泊聚类、双向聚类、HAC12 标准误和 P 值 |
| `star_residual_diagnostics.csv` | STAR/AR 残差的 lag-1、lag-12 诊断与 Nickell 近似偏误提示 |
| `star_build_checks.csv` | 75 湖/155 站、湖泊缺测数、K5 权重行和偏差与对角元、同流域孤立湖检查 |
| `star_strict_validation_75.csv` | 固定 75 个湖泊的 2023 年一步滚动与 12 步递推条件时间验证汇总 |
| `star_strict_predictions_75.csv` | 上述验证的逐湖逐月预测长表 |

### 湖泊层级探索性聚类（附录 D）

本组文件以 **75 个湖泊**为观测单位，基于统一观测数据的湖泊月序列和 8 维特征，与站点层无关。聚类仅作探索性描述。

| 文件 | 内容 |
|---|---|
| `cluster_lake_results.csv` | 75 个湖泊的聚类归属、标签、成员站点数和坐标中位质心 |
| `cluster_lake_features.csv` | 75 个湖泊的 8 维特征：4 项季节 Sen 斜率和 4 项湖泊归一化月序列的月际差分标准差 |
| `cluster_lake_monthly.csv` | 75×96×4 湖泊—指标—月长表，含湖内中位值、归一化值、参与站点数和所属聚类 |
| `cluster_lake_k_selection.csv` | k=2..8 的轮廓系数与簇内平方和；k=2 最高（0.215） |
| `cluster_lake_feature_means.csv`、`cluster_lake_cohen_d.csv` | 低/高波动组的 8 维均值和组间标准化均值差 |
| `cluster_lake_stability.csv`、`cluster_lake_seed_stability.csv`、`cluster_lake_bootstrap.csv` | 固定种子、6 个随机种子与 100 次湖泊层级 Bootstrap 的稳定性结果 |
| `cluster_lake_sensitivity.csv`、`cluster_lake_feature_sensitivity_site_median.csv` | 以“湖内站点特征中位数”替代“湖泊月序列”汇总后的敏感性对照 |
| `cluster_lake_summary.json` | 样本、覆盖规则、k 选择、稳定性与敏感性摘要 |

聚类主规则为每个湖泊×指标×月至少半数站点有效时取湖内中位数，不插值。75×96×4=28,800 个单元中最终 28,255 个有效。低波动组 44 个湖泊（104 站）、高波动组 31 个湖泊（51 站）；轮廓系数 0.215；湖泊 Bootstrap ARI 中位数 0.493、5% 分位 0.024，仅 27% 重采样 ARI≥0.75；替代汇总口径 40/35 个湖泊，与主解 ARI=0.795。结果弱稳定，只作探索性描述。

### 湖泊层级 OLS/GWR/MGWR（附录 C）

| 文件 | 内容 |
|---|---|
| `gwr_lake_summary.csv` | 75 个湖泊的 GWR 带宽、R²、调整 R²、AICc、ENP、RMSE |
| `mgwr_lake_summary.csv` | MGWR 截距/均值带宽、拟合优度、AICc、ENP、局部系数范围与 FDR 显著湖泊数 |
| `mgwr_lake_tvalues.csv` | 75 个湖泊的局部截距/均值系数、t 值、P 值与逐指标 BH-FDR 标记 |
| `model_compare_lake_spatial.csv` | OLS/GWR/MGWR 的样本内拟合与 8 空间块折外 R²、RMSE、MAE 对比 |

湖泊 MGWR 的 R² 为 WT 0.094、DO 0.378、TN 0.690、TP 0.492，FDR 显著湖泊数为 0/20/11/69（DO、TN 全正，TP 全负）。空间分块使用 8 块、3 套种子 [42,43,44]；三套分区完全相同（ARI=1.0），块大小为 18、14、3、9、5、7、1、18，故 CV 标准差在浮点精度内为 0，且含仅 1 个湖泊的分块。该零离散度不是分区稳定性证据；5 块方案训练折过小导致带宽搜索越界，未采用。

### 月度和年度描述

- `monthly_series_A.csv`：四项指标各 96 个月的湖泊均值与 10%/90% 分位带（384 行）。
- `monthly_climatology_A.csv`：逐指标、按日历月的湖泊多年季节气候态（48 行）。
- `annual_mean_A.csv`：逐指标年度湖泊均值（32 行）。
- `descriptive_seasonal_A.csv`：四项指标的季节振幅、峰值/谷值月份、湖泊间 10%–90% 分位带宽度和湖泊季节振幅中位数等描述性摘要。

### 电子附表

- `电子附表B_逐湖五法结果.csv`：单一观测口径 1,500 行（300 条湖泊—指标序列×5 种方法）；字段包括湖泊标识/名称/站点数、指标、省、流域、方法、有效年数、S、方差、Z、P、q75、q300、BY75、年斜率和方向冲突标记。
- `电子附表B_湖泊季节Sen与稳定性.csv`：300 行湖泊季节 Sen、逐年剔除范围、方向稳定性、整年置换 P 与 q75/q300/BY75。

## 复现

完整运行顺序和依赖见 [09_导师方案重算/README.md](../../03_代码/09_导师方案重算/README.md)。本目录由 `01_build_schemes.py` 直接读取原始数据后生成，其余脚本按依赖顺序读写；图件由 [10_导师方案图件_R/README.md](../../03_代码/10_导师方案图件_R/README.md) 的三个入口生成。旧 [分析结果/](../分析结果/README.md) 是 2026-12-20 的站点层级基线，仅历史保留，不再作为当前主结论或附录 C 数据源。
