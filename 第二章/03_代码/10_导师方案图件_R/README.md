# 第二章导师方案重算图件脚本

`01_render_revision_figures.R` 读取 `第二章/02_数据/导师方案重算/` 的当前结果，复用 `第二章/03_代码/02_绘图_R/01_common.R` 的地图底图、指标配色和中文字体设置，绘制当前第二章的 8 张新图，并同时写出 220 dpi PNG 与可编辑 SVG。当前正文另外保留的 6 张图仍由旧的 `02_绘图_R/` 脚本生成和保存。

## 运行

在仓库根目录：

```powershell
$env:R_LIBS_USER = 'C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\01_render_revision_figures.R'
```

## 当前主图映射

| 当前图号 | 输出 PNG（相对 `第二章/04_图件/正式PNG/`） | SVG（相对 `第二章/04_图件/可编辑SVG/svg/`） |
|---|---|---|
| 图 2.1 分析流程 | `导师方案_20261227/fig_flow_A.png` | `导师方案_20261227/fig_flow_A.svg` |
| 图 2.3 155 站质量控制标记 | `导师方案_20261227/fig_quality_A.png` | `导师方案_20261227/fig_quality_A.svg` |
| 图 2.4 四项指标季节变化 | `导师方案_20261227/fig_seasonal_A.png` | `导师方案_20261227/fig_seasonal_A.svg` |
| 图 2.5 季节 Sen 空间分布 | `导师方案_20261227/fig_sen_A.png` | `导师方案_20261227/fig_sen_A.svg` |
| 图 2.6 方向稳定性 | `导师方案_20261227/fig_stability_A.png` | `导师方案_20261227/fig_stability_A.svg` |
| 图 2.7 方法、推断与质控敏感性 | `导师方案_20261227/fig_sensitivity_A.png` | `导师方案_20261227/fig_sensitivity_A.svg` |
| 图 2.8 Global Moran 与探索性 LISA | `导师方案_20261227/fig_lisa_A.png` | `导师方案_20261227/fig_lisa_A.svg` |
| 图 2.9 嵌套增量与条件时间验证 | `导师方案_20261227/fig_star_increment_A.png` | `导师方案_20261227/fig_star_increment_A.svg` |

图 2.2 站点分布仍为 `fig_sites.png`；图 2.10–2.14 仍为附录 C/D 保留的旧 B 方案 MGWR 与 K-Means 图。旧 14 个 PNG/SVG 文件保留用于历史追溯，但当前正文只引用其中的这 6 个（含图 2.2），其余旧图不再作为当前图件。

## 检查

本脚本依赖结果目录中已生成的 `quality_summary.csv`、`monthly_climatology_A.csv`、`monthly_series_A.csv`、`trend_seasonal_sen_A.csv`、`trend_method_summary.csv`、`trend_exact_summary.csv`、`spatial_moran_global.csv`、`spatial_lisa_K5.csv`、`spatial_basin_tests.csv`、`star_nested_fit.csv`、`star_coefficients.csv` 与 `star_strict_validation_155.csv`。重绘前先完成 [09_导师方案重算](../09_导师方案重算/README.md) 的脚本顺序。

脚本中的 `save_png()` 同时写出 PNG 和 SVG；若仅刷新 SVG 而不改当前 PNG，可在运行前设置 `$env:R_FIG_DRAFT_ONLY='1'`。主图目录和旧图目录的完整对应见 [第二章图件](../../04_图件/README.md) 及 [可编辑SVG说明](../../04_图件/可编辑SVG/README.md)。
