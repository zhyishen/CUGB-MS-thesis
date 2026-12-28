# 第二章导师方案重算数据（2026-12-27，当前主分析）

本目录是导师 2026-12-23 复核后，按 2026-12-27 认可口径重算的第二章当前分析输出。样本固定为 **155 个监测点位、75 个湖泊**；南四湖按 1 个湖泊计，正文不展开四湖拆分。原始输入仍是根目录只读的 `原始数据/Lakedata.csv`，本目录不修改原始数据。

## 口径

- **A（趋势与空间分析主数据）**：只把物理越界值置为缺失；统计异常保留实测值并加标记，不对趋势序列插值。A 方案分析前缺失 929 个。
- **B（原基线清洗口径/敏感性对照）**：物理越界和统计异常置为缺失，并在实测起止范围内线性插值；共插补 1,991 个单元格。STAR/AR/FE 的完整月度转移面板使用 B 方案，原因是 STAR 需要完整的逐月转移对，其定位是组内条件关联分析。
- **C（仅缺失修复口径）**：只对原始缺失和物理越界值插值，统计异常保留；共插补 929 个单元格。

原始缺失 928 个；物理越界仅 WT 1 个；统计异常 1,062 个（WT 147、DO 200、TN 340、TP 375）；端点统计异常候选 23 个均保留。详细重算方法、关键结果和校验见 [第二章导师方案重算说明_20261227.md](../../05_说明与校验/第二章导师方案重算说明_20261227.md)。

## 文件

### 质控与样本

| 文件 | 内容 |
|---|---|
| `quality_summary.csv` | 四项指标的原始缺失、物理越界、统计异常、A 方案缺失、B/C 插补数和端点候选数 |
| `quality_flags_A_B_C.csv` | 155 站×96 月×4 指标的逐单元格原始值、异常标记、A/B/C 三套序列和质量标记（长表） |
| `sample_sites_A.csv` | A 方案保留的 155 个监测点位及经纬度、省份、流域等元数据 |
| `sample_selection_372.csv` | 372 个原始站点是否入选及筛选诊断 |

### 趋势、稳定性与方法/质控敏感性

| 文件 | 内容 |
|---|---|
| `trend_seasonal_sen_A.csv` | A 方案逐站逐指标季节 Sen、逐年剔除范围、8 次方向稳定性及整年置换推断（exact_p、q155、q620、BY155） |
| `trend_exact_summary.csv` | 整年置换、q155、q620、BY155 的逐指标显著数与方向汇总 |
| `trend_all_methods.csv` | A/B/C 三方案下 M1–M5 五种 MK 类检验的逐站长表（含 S、方差、Z、P、q 值、斜率和方向冲突标记） |
| `trend_method_summary.csv` | 各方案、各方法、各指标、各多重校正口径的显著站数汇总 |
| `seasonal_HS1984.csv` | A/B/C 下跨月协方差修正的季节 MK/Hirsch-Slack 逐站结果 |
| `seasonal_HS1984_summary.csv` | 跨月协方差检验的显著站数汇总（含未校正和 q155/q620） |
| `serial_diagnostics_B.csv` | B 方案下 AR(1) 预白化残差的 lag-1、lag-12 自相关诊断 |
| `serial_summary_B.csv` | B 方案下各指标残差自相关与超阈值站点数的中位汇总 |
| `processing_sensitivity_by_series.csv` | A/B/C 三方案的普通 Sen/季节 Sen、季节振幅、月际差分标准差逐站对照 |
| `processing_sensitivity_summary.csv` | 三方案中位斜率、相对 A 的方向翻转站数和月际差分标准差比值 |

### 空间分析

| 文件 | 内容 |
|---|---|
| `spatial_moran_global.csv` | 四项指标在 K3/K5/K8/K10/同流域 K5 下的 Global Moran's I 与 1,999 次置换 P 值 |
| `spatial_lisa_K5.csv` | K5 权重下逐站 LISA 的局部 I、象限、条件置换 P 与逐指标 BH q 值 |
| `spatial_lisa_summary.csv` | 未校正与 FDR 校正后的 LISA 象限/显著站点计数 |
| `spatial_weight_summary.csv` | 各空间权重的有向边数、最近邻距离分位数及跨流域边占比 |
| `spatial_basin_contrast.csv` | 长江与其余站点的趋势方向构成对照 |
| `spatial_basin_tests.csv` | 长江—其余负向率的 Fisher 精确检验结果 |
| `spatial_basin_detail.csv` | 流域汇总明细 |

### STAR/FE/AR 嵌套与时间验证

| 文件 | 内容 |
|---|---|
| `star_nested_fit.csv` | FE1、FE2、AR(1)、STAR(1) 的组内/总体拟合与增量；完整嵌套链仅在 K5 下拟合，K3/K8/K10/同流域权重下只拟合 STAR(1) 作稳健性 |
| `star_coefficients.csv` | 常数项、Φ、Θ 等系数及其站点聚类、双向聚类、HAC12 标准误和 P 值 |
| `star_residual_diagnostics.csv` | STAR/AR 残差的 lag-1、lag-12 诊断和 Nickell 近似偏误提示 |
| `star_build_checks.csv` | 新建 B 方案归一化面板与旧标准化面板的最大数值差、K5 权重行和偏差与对角元核查 |
| `star_strict_validation_155.csv` | 固定 155 站的 2023 年一步滚动与 12 步递推时间验证汇总 |
| `star_strict_predictions_155.csv` | 上述验证的逐站逐月预测长表 |

### 湖泊层级探索性聚类（Appendix D）

本组文件以 **75 个候选水体**为观测单位，基于 A 方案实际观测构造湖泊月序列和 8 维特征；与站点层级的趋势、Moran/LISA 和 STAR 推断区分。聚类仅作探索性描述。

| 文件 | 内容 |
|---|---|
| `cluster_lake_results.csv` | 75 个湖泊的聚类归属、标签、湖内站点数和按站内坐标中位数定位的质心 |
| `cluster_lake_features.csv` | 75 个湖泊的 8 维特征：4 项 A 方案季节 Sen 斜率和 4 项湖泊归一化月序列月际差分标准差 |
| `cluster_lake_monthly.csv` | 75×96×4 湖泊—指标—月长表，含原始湖泊月中位值、归一化值、参与站点数和所属聚类 |
| `cluster_lake_k_selection.csv` | k=2..8 的轮廓系数与簇内平方和；k=2 最高（0.215） |
| `cluster_lake_feature_means.csv`、`cluster_lake_cohen_d.csv` | 低/高波动组的 8 维均值和组间标准化均值差 |
| `cluster_lake_stability.csv`、`cluster_lake_seed_stability.csv`、`cluster_lake_bootstrap.csv` | 固定种子、6 个随机种子与 100 次湖泊层级 Bootstrap 的稳定性结果 |
| `cluster_lake_sensitivity.csv`、`cluster_lake_feature_sensitivity_site_median.csv` | 以“湖内站点特征中位数”替代“湖泊月序列”汇总后的敏感性对照 |
| `cluster_lake_summary.json` | 样本、覆盖规则、k 选择、稳定性与敏感性摘要 |

主规则在每个水体×指标×月至少有一半站点有效时，以站内中位数定义湖泊月值。75×96×4=28,800 个单元中最终 28,255 个有效；A 方案不插值。聚类结果为低波动组 44 个湖泊（104 站）和高波动组 31 个湖泊（51 站）；轮廓系数 0.215，湖泊 Bootstrap ARI 中位数为 0.493、5% 分位为 0.024，仅 27% 重采样 ARI≥0.75。替代汇总口径下为 40/35 个湖泊，与主解 ARI=0.795。分组不稳定，只作探索性描述。

### 月度和年度描述

- `monthly_series_A.csv`：155 站×96 月的 A 方案逐月序列（长表）。
- `monthly_climatology_A.csv`：逐指标、按日历月的季节气候态。
- `annual_mean_A.csv`：逐指标年度均值。
- `descriptive_seasonal_A.csv`：四项指标的季节振幅、月际差分标准差等描述性摘要。

### 电子附表

- `电子附表B_逐站五法结果.csv`：A 方案 3,100 行（620 条站点—指标序列×5 种方法）；字段包括站点、指标、省、流域、方法、有效年数、S、方差、Z、P、q155、q620、年斜率和方向冲突标记。
- `电子附表B_季节Sen与稳定性.csv`：620 行逐站季节 Sen、逐年剔除范围、方向稳定性、整年置换 P 和 q 值。

## 复现

完整运行顺序和依赖见 [09_导师方案重算/README.md](../../03_代码/09_导师方案重算/README.md)。本目录由 `01_build_schemes.py` 直接读取原始数据后生成，其余脚本按依赖顺序读写；R 图件由 [10_导师方案图件_R/README.md](../../03_代码/10_导师方案图件_R/README.md) 的入口生成。旧 [分析结果/](../分析结果/README.md) 是 2026-12-20 的 B 方案基线，仅保留作附录 C 的 MGWR/GWR 方法审计及原站点层级聚类底稿，不再作为当前主结论。
