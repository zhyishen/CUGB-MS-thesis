# 第二章导师方案重算脚本（2026-12-27，2026-12-28 增补湖泊层级聚类）

本目录实现导师 2026-12-23 复核后的第二章重算，以及 2026-12-27 确认的 **155 个监测点位、75 个湖泊**口径。所有脚本默认从仓库根目录运行，Python 环境为 `C:\ProgramData\anaconda3\envs\benchmark\python.exe`（Python 3.10，numpy 1.26.4、pandas 2.3.3、scipy 1.15.2、scikit-learn 1.7.2），输出全部写入 `第二章/02_数据/导师方案重算/`，不修改原始数据。

## 脚本顺序

| 顺序 | 脚本 | 输入 | 主要输出 |
|---|---|---|---|
| 1 | `01_build_schemes.py` | `原始数据/Lakedata.csv` | 155 站样本、A/B/C 质控三方案、异常标记、端点候选 |
| 2 | `02_trend_analysis.py` | `quality_flags_A_B_C.csv` | A 方案季节 Sen、逐年剔除稳定性、整年置换、q155/q620/BY、M1–M5 方法比较、HS1984、B/C 质控敏感性、预白化残差诊断 |
| 3 | `03_spatial_analysis.py` | `trend_seasonal_sen_A.csv`、`sample_sites_A.csv` | K3/K5/K8/K10/同流域 K5 的 Global Moran、K5 LISA、权重与流域比较 |
| 4 | `04_star_analysis.py` | `quality_flags_A_B_C.csv`、`sample_sites_A.csv`，并核对旧 B 方案标准化面板 | FE1/FE2/AR(1)/STAR(1) 嵌套拟合、Θ/Φ 系数与三类稳健标准误、固定 155 站的 2023 年一步/12 步条件验证 |
| 5 | `05_descriptive_seasonal.py` | `quality_flags_A_B_C.csv` | A 方案月序列、季节气候态、年度均值和季节描述统计 |
| 6 | `06_export_supplementary_tables.py` | `trend_all_methods.csv`、`trend_seasonal_sen_A.csv` | 电子附表 B 透站长表（3,100 行与 620 行） |
| 7 | `07_lake_level_clustering.py` | `quality_flags_A_B_C.csv`、`trend_seasonal_sen_A.csv`、`155站_候选水体归属.csv` | 75 个候选水体的湖泊月序列、8 维特征、K-Means（k=2..8）、湖泊层级 Bootstrap 与汇总口径敏感性 |

必须在 `02_trend_analysis.py` 之后重新运行 `06_export_supplementary_tables.py`，否则电子附表的整年置换和 HS 修正值会停留在旧版本。`04_star_analysis.py` 中的一致性核对只用于确认旧 `第二章/02_数据/分析结果/standardized_long_dataset.csv` 与新 B 方案一致；实际拟合使用新建的 B 方案。

## 运行

在仓库根目录：

```powershell
$py = 'C:\ProgramData\anaconda3\envs\benchmark\python.exe'
& $py '第二章\03_代码\09_导师方案重算\01_build_schemes.py'
& $py '第二章\03_代码\09_导师方案重算\02_trend_analysis.py'
& $py '第二章\03_代码\09_导师方案重算\03_spatial_analysis.py'
& $py '第二章\03_代码\09_导师方案重算\04_star_analysis.py'
& $py '第二章\03_代码\09_导师方案重算\05_descriptive_seasonal.py'
& $py '第二章\03_代码\09_导师方案重算\06_export_supplementary_tables.py'
& $py '第二章\03_代码\09_导师方案重算\07_lake_level_clustering.py'
```

## 关键实现口径

- A 方案保留统计异常原值；B、C 方案在实测起止范围内作序列内线性插值；端点统计异常只列为候选，不直接剔除。
- 趋势主估计为同月跨年的季节 Sen（换算为 /年）；推断为 8 个年度向量的全排列（8!=40,320），同时给出逐指标 BH q155、四指标合并 BH q620、逐指标 BY155；逐年剔除用于方向稳定性，不等同于显著性检验。
- 方法敏感性包含 M1 原始 MK、M2 简单 AR(1) PW-MK、M3 TFPW-MK、M4 季节 MK、M5 Hamed-Rao；Hirsch-Slack（1984）跨月协方差单列为方差设定敏感性。
- Global Moran 用 1,999 次置换；LISA 用 K5、9,999 次条件置换并逐指标 BH；局部结果只作探索性分析。
- STAR/FE/AR 嵌套在 B 方案全期 Min-Max 归一化面板上，固定 155 站，每个指标 14,725 个站点—月转移；标准误含站点聚类、双向聚类和 HAC12。2023 时间验证只用可见历史输入，固定 155 站，且明确是条件于固定样本的回顾性检验，不是独立前瞻测试。
- `02_trend_analysis.py` 中的 MK 方差在有效样本过小时不再返回 NaN，已与审计脚本核对：A 方案 HS1984 校正前显著站数为 WT 16、DO 29、TN 29、TP 49，q155 均为 0。
- 湖泊层级聚类以 75 个候选水体为样本；每个湖泊—指标—月在该湖至少一半站点有有效 A 方案实测时取湖内中位数，不插值。8 维特征为 4 项 A 方案季节 Sen 斜率和 4 项湖泊归一化月序列的月际差分标准差；k=2 轮廓系数 0.215，组规模 44/31 个湖泊（104/51 个站点）。湖泊层级 Bootstrap ARI 中位数 0.493、5% 分位 0.024，替代汇总口径 ARI 0.795。

## 依赖与相关目录

- 当前结果说明： [第二章导师方案重算说明_20261227.md](../../05_说明与校验/第二章导师方案重算说明_20261227.md)
- 当前数据： [导师方案重算数据说明](../../02_数据/导师方案重算/README.md)
- 图件脚本： [10_导师方案图件_R](../10_导师方案图件_R/README.md)
- 2026-12-20 旧 B 方案分析链仍保留在 `第二章/03_代码/01_分析建模/`，仅用于复现附录 C 的 MGWR/GWR 方法审计及原站点层级聚类底稿；当前附录 D 的湖泊层级聚类由本目录 `07_lake_level_clustering.py` 生成，不是旧链。
