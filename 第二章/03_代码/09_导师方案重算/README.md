# 第二章导师方案湖泊口径重算脚本（2026-12-29）

本目录实现导师 2026-12-23 复核后、2026-12-29 完成的第二章全湖泊口径重算。样本为 155 个监测站点、75 个湖泊；站点只用于构造湖泊月值，趋势、空间、STAR、聚类和 OLS/GWR/MGWR 的观测单位均为湖泊。所有脚本默认从仓库根目录运行，Python 环境为 `C:\ProgramData\anaconda3\envs\benchmark\python.exe`（Python 3.10，numpy 1.26.4、pandas 2.3.3、scipy 1.15.2、scikit-learn 1.7.2、mgwr 2.2.1），输出全部写入 `第二章/02_数据/导师方案重算/`，不修改原始数据。

## 脚本顺序

| 顺序 | 脚本 | 输入 | 主要输出 |
|---|---|---|---|
| 1 | `01_build_schemes.py` | `原始数据/Lakedata.csv`、站点→候选水体归属表 | 155 站样本、站点层 A/B/C 质控与异常标记、75 湖泊面板、湖泊 A/B/C 质量标记、样本湖泊表 |
| 2 | `02_trend_analysis.py` | `quality_flags_lake_A_B_C.csv`、`sample_lakes_A.csv` | 75 湖泊 A 方案季节 Sen、逐年剔除稳定性、整年置换、q75/q300/BY75、M1–M5、HS1984、B/C 质控敏感性、预白化残差诊断 |
| 3 | `03_spatial_analysis.py` | `trend_seasonal_sen_A.csv`、`sample_lakes_A.csv` | 湖泊质心 K3/K5/K8/K10/同流域 K5 的 Global Moran、K5 LISA（BH75）、权重与流域比较 |
| 4 | `04_star_analysis.py` | `quality_flags_lake_A_B_C.csv`、`sample_lakes_A.csv` | 湖泊层 FE1/FE2/AR(1)/STAR(1) 嵌套拟合、Θ/Φ 系数与三类稳健标准误、固定 75 湖泊的 2023 年一步/12 步条件验证 |
| 5 | `05_descriptive_seasonal.py` | `quality_flags_lake_A_B_C.csv`（按湖泊面板） | 湖泊月均序列、10%/90% 湖泊间分位带、季节气候态、年度均值和季节描述统计 |
| 6 | `06_export_supplementary_tables.py` | `trend_all_methods.csv`、`trend_seasonal_sen_A.csv` | 电子附表 B 湖泊长表（1,500 行与 300 行） |
| 7 | `07_lake_level_clustering.py` | `quality_flags_lake_A_B_C.csv`、`trend_seasonal_sen_A.csv`、`155站_候选水体归属.csv` | 75 湖泊月序列、8 维特征、K-Means（k=2..8）、湖泊级 Bootstrap 与汇总口径敏感性 |
| 8 | `08_lake_mgwr.py` | `sample_lakes_A.csv`、`quality_flags_lake_A_B_C.csv`、`trend_seasonal_sen_A.csv` | 75 湖泊 OLS/GWR/MGWR、局部 t 值与 FDR，8 空间块 × 3 套种子的空间分块验证 |

`02_trend_analysis.py` 生成全部趋势结果，`06_export_supplementary_tables.py` 必须在 02 之后运行；`08_lake_mgwr.py` 依赖 01 的湖泊面板和 02 的季节 Sen/湖泊均值。当前 01–08 均不读取旧 `第二章/02_数据/分析结果/`，旧 B 方案只作历史追溯。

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
& $py '第二章\03_代码\09_导师方案重算\08_lake_mgwr.py'
```

## 关键实现口径

- 站点层先作三套质控：A 保留统计异常原值、仅物理越界置缺；B 将物理越界/统计异常置缺并插值；C 仅对原始缺失和物理越界插值；首末月统计异常只列候选，不直接剔除。
- 湖泊层在每个湖泊×指标×月仅当至少半数成员站点有效时取站内中位数，不追加插值。A 方案 28,800 个湖泊单元缺测 545 个（全湖无观测 538 个、有效站点不足半数 7 个），B/C 无缺测。`quality_summary.csv`、`quality_flags_A_B_C.csv` 是上游站点文件。
- 趋势主估计为同月跨年季节 Sen（换算为 /年）；推断为 8 个年度向量的全排列（8!=40,320），同时给出逐指标 BH q75、四指标合并 BH q300、逐指标 BY75。逐年剔除只用于方向稳定性，不等同于显著性检验。BH 按完整 75/300 检验族计算，M5 等无效 P 值不改变检验家族。
- 方法敏感性包含 M1 原始 MK、M2 简单 AR(1) PW-MK、M3 TFPW-MK、M4 季节 MK、M5 Hamed-Rao；Hirsch-Slack（1984）跨月协方差单列为方差设定敏感性。A 方案 HS 校正前显著湖泊数为 WT 12、DO 16、TN 18、TP 32，q75/q300 均为 0。
- Global Moran 用 1,999 次置换；LISA 用 K5、9,999 次条件置换并逐指标 BH-FDR（75 个局部检验）。局部结果只作探索性分析。
- STAR/FE/AR 嵌套在 B 方案湖泊完整面板上，固定 75 湖，每个指标 7,125 个湖泊—月转移；标准误含湖泊聚类、湖泊×时间双向聚类和 HAC12。固定 75 湖泊的 2023 年条件时间验证只用可见历史输入，且明确是条件于固定样本的回顾性检验，不是独立前瞻测试。
- 湖泊层级聚类以 75 个湖泊为样本；8 维特征为 4 项 A 方案季节 Sen 斜率和 4 项湖泊归一化月序列的月际差分标准差；k=2 轮廓系数 0.215，低/高波动组 44/31 个湖泊（104/51 个站点）。湖泊 Bootstrap ARI 中位数 0.493、5% 分位 0.024，替代汇总口径 ARI 0.795。
- 附录 C 的湖泊 MGWR 使用湖泊质心、Albers 投影、自适应双平方核、AICc 带宽和逐指标 BH-FDR；OLS/GWR/MGWR 空间分块验证使用 8 块、3 个种子 [42,43,44]。三套分区完全一致（ARI=1.0），块大小 18、14、3、9、5、7、1、18，故 CV 标准差在浮点精度内为 0，且有一个单湖块；该零离散度不能解释为分区稳定性，5 块方案因训练折低于带宽搜索下界而失败。

## 依赖与相关目录

- 当前结果说明：[第二章湖泊口径重算说明_20261229.md](../../05_说明与校验/第二章湖泊口径重算说明_20261229.md)
- 当前数据：[导师方案重算数据说明](../../02_数据/导师方案重算/README.md)
- 图件脚本：[10_导师方案图件_R](../10_导师方案图件_R/README.md)
- 旧站点层级 B 方案分析链保留在 `第二章/03_代码/01_分析建模/`，仅历史追溯；当前趋势、空间、STAR、聚类和附录 C 的湖泊 MGWR/GWR 均由本目录 01–08 生成。
