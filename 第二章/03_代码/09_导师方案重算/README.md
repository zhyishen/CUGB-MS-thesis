# 第二章导师方案湖泊口径重算脚本（2026-12-29，单一数据口径）

本目录实现导师 2026-12-23 复核后、2026-12-29 完成的第二章全湖泊口径重算。样本为 155 个监测站点、75 个湖泊；站点只用于构造湖泊月值，趋势、空间、STAR、聚类和 OLS/GWR/MGWR 的观测单位均为湖泊。按作者 2026-12-29 要求，当前流程只保留一套数据处理口径，不再计算 B/C 对照，STAR(1) 也只使用观测完整转移行。所有脚本默认从仓库根目录运行，Python 环境为 `C:\ProgramData\anaconda3\envs\benchmark\python.exe`（Python 3.10，numpy 1.26.4、pandas 2.3.3、scipy 1.15.2、scikit-learn 1.7.2、mgwr 2.2.1），输出全部写入 `第二章/02_数据/导师方案重算/`，不修改原始数据。

## 脚本顺序

| 顺序 | 脚本 | 输入 | 主要输出 |
|---|---|---|---|
| 1 | `01_build_schemes.py` | `原始数据/Lakedata.csv`、站点→候选水体归属表 | 155 站样本、站点层质控与异常标记、75 湖泊面板、湖泊质量标记、样本湖泊表（保留历史上游列） |
| 2 | `02_trend_analysis.py` | `quality_flags_lake_A_B_C.csv`、`sample_lakes_A.csv` | 75 湖泊季节 Sen、逐年剔除稳定性、整年置换、q75/q300/BY75、M1–M5、HS1984、simple-PW 残差诊断；仅当前观测口径 |
| 3 | `03_spatial_analysis.py` | `trend_seasonal_sen_A.csv`、`sample_lakes_A.csv` | 湖泊质心 K3/K5/K8/K10/同流域 K5 的 Global Moran、K5 LISA（BH75）、权重与流域比较 |
| 4 | `04_star_analysis.py` | `quality_flags_lake_A_B_C.csv`、`sample_lakes_A.csv` | 湖泊层 FE1/FE2/AR(1)/STAR(1) 嵌套拟合、Θ/Φ 系数与三类稳健标准误；关联模型只使用观测完整转移行，另做固定 75 湖泊的 2023 年一步/12 步条件验证 |
| 5 | `05_descriptive_seasonal.py` | `quality_flags_lake_A_B_C.csv`（读取湖泊 A 列） | 湖泊月均序列、10%/90% 湖泊间分位带、季节气候态、年度均值和季节描述统计 |
| 6 | `06_export_supplementary_tables.py` | `trend_all_methods.csv`、`trend_seasonal_sen_A.csv` | 电子附表 B 湖泊长表（1,500 行与 300 行） |
| 7 | `07_lake_level_clustering.py` | 湖泊/站点质量标记、`trend_seasonal_sen_A.csv`、`155站_候选水体归属.csv` | 75 湖泊月序列、8 维特征、K-Means（k=2..8）、湖泊级 Bootstrap 与汇总口径敏感性 |
| 8 | `08_lake_mgwr.py` | `sample_lakes_A.csv`、`quality_flags_lake_A_B_C.csv`、`trend_seasonal_sen_A.csv` | 75 湖泊 OLS/GWR/MGWR、局部 t 值与 FDR，8 空间块 × 3 套种子的空间分块验证 |

`02_trend_analysis.py` 只运行当前观测口径，`06_export_supplementary_tables.py` 必须在 02 之后运行；`04_star_analysis.py` 仅使用当前数据中的观测完整湖泊—月转移行；`08_lake_mgwr.py` 依赖 01 的湖泊面板和 02 的季节 Sen/湖泊均值。当前 01–08 均不读取旧 `第二章/02_数据/分析结果/`。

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

- 统一数据处理：理化越界值置缺；统计异常保留原实测值并增加质量标记，不因统计异常删除；原始缺失和统计异常均不插值。首末月统计异常只列候选，不直接剔除。
- 湖泊层在每个湖泊×指标×月仅当至少半数成员站点有效时取站内中位数，不追加插值。28,800 个湖泊单元缺测 545 个（全湖站点无有效观测 538 个、有效站点不足半数 7 个），有效 28,255 个。
- 趋势主估计为同月跨年季节 Sen（换算为 /年）；推断为 8 个年度向量的全排列（8!=40,320），同时给出逐指标 BH q75、四指标合并 BH q300、逐指标 BY75。逐年剔除只用于方向稳定性，不等同于显著性检验。BH 按完整 75/300 检验族计算。
- 方法敏感性包含 M1 原始 MK、M2 简单 AR(1) PW-MK、M3 TFPW-MK、M4 季节 MK、M5 Hamed-Rao；Hirsch-Slack（1984）跨月协方差单列为方差设定敏感性。HS 校正前显著湖泊数为 WT 12、DO 16、TN 18、TP 32，q75/q300 均为 0。简单 PW 残差仍保留 12 阶自相关（WT/DO/TN/TP 超过阈值的湖泊数为 75/58/26/14）。
- Global Moran 用 1,999 次置换；LISA 用 K5、9,999 次条件置换并逐指标 BH-FDR（75 个局部检验）。局部结果只作探索性分析。
- STAR/FE/AR 嵌套只使用观测完整转移行（当前月、本湖上月及非零邻湖上月均有效，不插值）；同一指标内各模型共用同一组行。K5 下 WT/DO/TN/TP 的可用转移数为 6,161/6,702/6,710/6,636。标准误含湖泊聚类、湖泊×时间双向聚类和 HAC12。
- 固定 75 湖泊的 2023 年条件时间验证使用可见历史训练、实测目标；为构造递推输入，缺失输入按截至当时前向填补；该处理只属于预测验证，不改变关联模型的观测完整行样本。验证是条件于固定样本的回顾性检验，不是独立前瞻测试。
- 湖泊聚类以 75 个湖泊为样本；k=2 轮廓系数 0.215，低/高波动组 44/31 个湖泊（104/51 个站点）。湖泊 Bootstrap ARI 中位数 0.493、5% 分位 0.024，替代汇总口径 ARI 0.795。
- 附录 C 的湖泊 MGWR 使用湖泊质心、Albers 投影、自适应双平方核、AICc 带宽和逐指标 BH-FDR；OLS/GWR/MGWR 空间分块验证使用 8 块、3 个种子 [42,43,44]。三套分区完全一致（ARI=1.0），块大小 18、14、3、9、5、7、1、18，故 CV 标准差在浮点精度内为 0，且有一个单湖块；该零离散度不能解释为分区稳定性，5 块方案因训练折低于带宽搜索下界而失败。

## 依赖与相关目录

- 当前结果说明：[第二章湖泊口径重算说明_20261229.md](../../05_说明与校验/第二章湖泊口径重算说明_20261229.md)
- 当前数据：[导师方案重算数据说明](../../02_数据/导师方案重算/README.md)
- 图件脚本：[10_导师方案图件_R](../10_导师方案图件_R/README.md)
- 旧站点层级分析链仅保留在 `第二章/03_代码/01_分析建模/` 作历史追溯；当前 01–08 流程不读取该目录。
