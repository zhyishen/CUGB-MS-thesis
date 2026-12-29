# 第二章代码一览

| 子目录 | 用途 | 当前状态 |
|---|---|---|
| `01_分析建模/` | 2026-12-20 旧 B 方案站点层级预处理、趋势、STAR(1)、站点聚类、MGWR/GWR、空间验证 | 历史基线；仅历史追溯与旧站点级聚类底稿 |
| `02_绘图_R/` | 旧 14 张 R/ggplot2 正式图 | 当前只保留站点图 2.2；其余旧图仅历史追溯 |
| `03_绘图_Python回退/` | 旧 matplotlib 图 | 仅回退，输出写到 `analysis_output/legacy_python_png/`，不覆盖正式 R 图 |
| `04_辅助与历史脚本/` | 探索/审计核对、旧预览生成脚本 | 历史参考，不是当前流程步骤 |
| `05_Word构建/` | TeX → Word → PDF 与页码回填 | 当前 Word 重建工具链 |
| `06_历史绘图脚本与底图/` | 旧绘图脚本与 `china.json` | `china.json` 为当前 R 图依赖底图，其余为历史参考 |
| `07_历史R脚本/` | 第一轮 R 复刻 | 历史，不用于当前正式图 |
| `08_站点水体口径/` | 155 个监测站点的候选水体归并、证据和口径敏感性 | 样本口径核实；作者确认 75 个湖泊、155 个监测站点，原始水体 ID 仍待补档 |
| `09_导师方案重算/` | 当前湖泊口径的上下游质控、趋势、空间、STAR、时间验证、聚类与 MGWR | **当前主分析链** |
| `10_导师方案图件_R/` | 当前 13 张新图（8 主图＋1 湖泊 MGWR＋4 湖泊聚类图）的 R 图件 | **当前新图入口**，共 3 个脚本 |

## 当前主分析复现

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

$env:R_LIBS_USER = 'C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\01_render_revision_figures.R'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\02_render_lake_cluster_figures.R'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\03_render_lake_mgwr.R'
```

当前主分析的结果、脚本依赖和字段说明分别见：

- [导师方案重算数据](../02_数据/导师方案重算/README.md)
- [09_导师方案重算](09_导师方案重算/README.md)
- [10_导师方案图件_R](10_导师方案图件_R/README.md)

## 旧基线与保留图

`01_分析建模/` 的 `20_preprocess.py` → `22_trend.py` → `23_starima.py` → `25_mgwr_gwr.py` → `26_spatial_validation.py` → `24_cluster.py` 链仍可复现 2026-12-20 站点层级 B 方案基线，但不再是第二章当前主推断，当前 01–08 流程也不读取该目录。当前附录 C 的湖泊 MGWR/GWR 由 `08_lake_mgwr.py` 生成，附录 D 的湖泊聚类由 `07_lake_level_clustering.py` 生成；旧站点 MGWR/GWR 与旧站点聚类仅作历史底稿。

当前正文只保留 1 张旧图（站点分布图 `fig_sites.png`），由 `02_绘图_R/99_render_all.R` 生成；它会刷新旧目录中的 14 张图，当前新图目录不受影响。站点水体口径核对仍可运行：

```powershell
& $py '第二章\03_代码\08_站点水体口径\01_build_waterbody_mapping.py'
```

旧基线脚本的参数与输出口径见 [旧 B 方案数据说明](../02_数据/分析结果/README.md)；当前方法与最终结果见 [第二章湖泊口径重算说明_20261229.md](../05_说明与校验/第二章湖泊口径重算说明_20261229.md)。
