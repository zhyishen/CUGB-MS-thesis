# 第二章导师方案湖泊口径图件脚本

本目录有三个当前入口：

- `01_render_revision_figures.R`：绘制当前 7 张主图（质量、季节、趋势、稳定性、方法敏感性、LISA、STAR）；
- `03_render_lake_mgwr.R`：绘制湖泊层级 MGWR 4 联图；
- `02_render_lake_cluster_figures.R`：绘制附录 D 的 4 张湖泊聚类图。

三者均复用 `第二章/03_代码/02_绘图_R/01_common.R`，写出 PNG 与可编辑 SVG。原图 2.1 分析流程图已按作者要求删除，当前脚本不再生成该图。当前正文另外仅保留 1 张旧图：站点分布图 `fig_sites.png`，由 `02_绘图_R/02_fig_sites.R` 生成。

## 运行

在仓库根目录：

```powershell
$env:R_LIBS_USER = 'C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\01_render_revision_figures.R'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\02_render_lake_cluster_figures.R'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\03_render_lake_mgwr.R'
```

## 当前主图映射

| 当前图号 | 输出 PNG（相对 `第二章/04_图件/正式PNG/`） | SVG（相对 `第二章/04_图件/可编辑SVG/svg/`） |
|---|---|---|
| 图 2.1 155 个上游监测站点分布 | `fig_sites.png`（旧路径） | `fig_sites.svg`（旧路径） |
| 图 2.2 湖泊月值缺测构成 | `导师方案_20261227/fig_quality_A.png` | `导师方案_20261227/fig_quality_A.svg` |
| 图 2.3 湖泊季节变化 | `导师方案_20261227/fig_seasonal_A.png` | `导师方案_20261227/fig_seasonal_A.svg` |
| 图 2.4 75 湖泊季节 Sen 空间分布 | `导师方案_20261227/fig_sen_A.png` | `导师方案_20261227/fig_sen_A.svg` |
| 图 2.5 湖泊方向稳定性 | `导师方案_20261227/fig_stability_A.png` | `导师方案_20261227/fig_stability_A.svg` |
| 图 2.6 趋势方法、推断与多重校正敏感性 | `导师方案_20261227/fig_sensitivity_A.png` | `导师方案_20261227/fig_sensitivity_A.svg` |
| 图 2.7 Global Moran 与 LISA（75 湖泊） | `导师方案_20261227/fig_lisa_A.png` | `导师方案_20261227/fig_lisa_A.svg` |
| 图 2.8 STAR 嵌套增量与条件时间验证 | `导师方案_20261227/fig_star_increment_A.png` | `导师方案_20261227/fig_star_increment_A.svg` |
| 图 2.9 湖泊 MGWR 局部系数 | `导师方案_20261227/fig_lake_mgwr_4in1.png` | `导师方案_20261227/fig_lake_mgwr_4in1.svg` |
| 图 2.10 湖泊聚类空间分布与波动对比 | `导师方案_20261227/fig_lake_cluster_map.png` | `导师方案_20261227/fig_lake_cluster_map.svg` |
| 图 2.11 湖泊聚类逐月序列 | `导师方案_20261227/fig_lake_cluster_series.png` | `导师方案_20261227/fig_lake_cluster_series.svg` |
| 图 2.12 湖泊聚类季节气候态 | `导师方案_20261227/fig_lake_cluster_seasonal.png` | `导师方案_20261227/fig_lake_cluster_seasonal.svg` |
| 图 2.13 湖泊聚类波动特征散点 | `导师方案_20261227/fig_lake_cluster_scatter.png` | `导师方案_20261227/fig_lake_cluster_scatter.svg` |

当前共 12 张新图 + 1 张保留站点图 = 13 张。旧 14 个 PNG/SVG 中除站点图外仍可作历史底稿，但当前正文只引用 `fig_sites`。

## 检查

主图脚本读取 `lake_quality_summary.csv`、`monthly_series_A.csv`、`descriptive_seasonal_A.csv`、`trend_seasonal_sen_A.csv`、`trend_method_summary.csv`、`trend_exact_summary.csv`、`seasonal_HS1984_summary.csv`、`spatial_lisa_K5.csv`、`spatial_moran_global.csv`、`star_nested_fit.csv` 与 `star_strict_validation_75.csv`；聚类图脚本依赖 `cluster_lake_results.csv`、`cluster_lake_features.csv`、`cluster_lake_monthly.csv` 与 `cluster_lake_k_selection.csv`；MGWR 图脚本依赖 `mgwr_lake_tvalues.csv`。重绘前先完成 [09_导师方案重算](../09_导师方案重算/README.md) 的 01–08 顺序。

脚本中的 `save_png()` 同时写出 PNG 与 SVG；若仅刷新 SVG 而不改当前 PNG，可在运行前设置 `$env:R_FIG_DRAFT_ONLY='1'`。主图目录和旧图目录的完整对应见 [第二章图件](../../04_图件/README.md) 及 [可编辑SVG说明](../../04_图件/可编辑SVG/README.md)。
