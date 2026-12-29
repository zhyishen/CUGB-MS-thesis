# 第二章图件 SVG 底稿与重绘说明

本目录同时保存当前湖泊口径图件和 2026-12-20 旧版底稿。当前正文共引用 14 张图：其中 13 张新图在 `svg/导师方案_20261227/`，由 `第二章/03_代码/10_导师方案图件_R/` 的三个脚本生成（8 张主图＋1 张湖泊 MGWR 图＋4 张湖泊聚类图）；另外 1 张保留图是站点图（图 2.2），仍使用旧路径。旧的 14 张图全部保留作历史追溯，但当前正文只引用其中这 1 张；旧站点级 MGWR 图与旧站点聚类图均不再引用。

当前 13 张新图的 PNG 写入 `第二章/04_图件/正式PNG/导师方案_20261227/`，SVG 写入 `第二章/04_图件/可编辑SVG/svg/导师方案_20261227/`。

## 当前正文图件对应

| 当前图号 | 当前 PNG/SVG 位置 | R 脚本 |
|---|---|---|
| 2.1 分析流程 | `导师方案_20261227/fig_flow_A` | `10_导师方案图件_R/01_render_revision_figures.R` |
| 2.2 站点与样本 | `正式PNG/fig_sites.png`；`svg/fig_sites.svg` | `02_绘图_R/02_fig_sites.R` |
| 2.3 质控标记 | `导师方案_20261227/fig_quality_A` | `10_导师方案图件_R/01_render_revision_figures.R` |
| 2.4 季节变化 | `导师方案_20261227/fig_seasonal_A` | 同上 |
| 2.5 季节 Sen 空间 | `导师方案_20261227/fig_sen_A` | 同上 |
| 2.6 方向稳定性 | `导师方案_20261227/fig_stability_A` | 同上 |
| 2.7 方法、推断与质控敏感性 | `导师方案_20261227/fig_sensitivity_A` | 同上 |
| 2.8 Global Moran 与 LISA | `导师方案_20261227/fig_lisa_A` | 同上 |
| 2.9 嵌套增量与条件验证 | `导师方案_20261227/fig_star_increment_A` | 同上 |
| 2.10 附录 C 湖泊 MGWR | `导师方案_20261227/fig_lake_mgwr_4in1` | `10_导师方案图件_R/03_render_lake_mgwr.R` |
| 2.11 湖泊层级聚类地图与波动 | `导师方案_20261227/fig_lake_cluster_map` | `10_导师方案图件_R/02_render_lake_cluster_figures.R` |
| 2.12 湖泊层级逐月序列 | `导师方案_20261227/fig_lake_cluster_series` | 同上 |
| 2.13 湖泊层级季节气候态 | `导师方案_20261227/fig_lake_cluster_seasonal` | 同上 |
| 2.14 湖泊层级波动特征散点 | `导师方案_20261227/fig_lake_cluster_scatter` | 同上 |

子图路径中的 `.png` 与 `.svg` 扩展名分别对应 `正式PNG/` 与 `可编辑SVG/svg/`；新图路径均在 `导师方案_20261227/` 子目录下。

## 生成

当前 8 张主分析图，在仓库根目录运行：

```powershell
$env:R_LIBS_USER = 'C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\01_render_revision_figures.R'
```

4 张湖泊聚类图运行：

```powershell
$env:R_LIBS_USER = 'C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\02_render_lake_cluster_figures.R'
```

湖泊 MGWR 图运行：

```powershell
$env:R_LIBS_USER = 'C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\03_render_lake_mgwr.R'
```

保留的站点图由旧 R 入口重新生成（该入口仍会生成全部 14 张旧图，但当前正文只引用图 2.2）：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\02_绘图_R\99_render_all.R'
```

若本会话已重新打开 PowerShell，R 的 bin 已加入用户 PATH，可直接 `Rscript`。脚本依赖和版本见 `第二章/03_代码/02_绘图_R/requirements_R.txt`。只刷新 SVG、不覆盖正式 PNG 时设 `$env:R_FIG_DRAFT_ONLY='1'`。

## 2026-12-20 旧版图号—脚本—SVG 对应（历史，仅供底稿追溯）

| 旧图号 | 正式图路径（相对 `第二章/04_图件/正式PNG/`） | R 脚本 | SVG 底稿（相对本目录 `svg/`） |
|---|---|---|---|
| 2.1 技术流程 | `fig_flow.png` | `11_fig_flow.R` | `fig_flow.svg` |
| 2.2 站点与样本 | `fig_sites.png` | `02_fig_sites.R` | `fig_sites.svg` |
| 2.3 质控概览 | `step1_preprocess/fig_preprocess.png` | `03_fig_preprocess.R` | `step1_preprocess/fig_preprocess.svg` |
| 2.4 月均值序列 | `step2_trend/fig_ts_4in1.png` | `04_fig_ts.R` | `step2_trend/fig_ts_4in1.svg` |
| 2.5 MK 趋势空间 | `step2_trend/fig_mk_4in1.png` | `05_fig_trend_maps.R` | `step2_trend/fig_mk_4in1.svg` |
| 2.6 Sen 斜率空间 | `step2_trend/fig_sen_4in1.png` | `05_fig_trend_maps.R` | `step2_trend/fig_sen_4in1.svg` |
| 2.7 MGWR 局部系数 | `step3_mgwr/fig_mgwr_4in1.png` | `06_fig_mgwr.R` | `step3_mgwr/fig_mgwr_4in1.svg` |
| 2.8 STAR(1) 逐点位 R² | `step4_starima/fig_starima_4in1.png` | `07_fig_starima_map.R` | `step4_starima/fig_starima_4in1.svg` |
| 2.9 STAR(1) 拟合示例 | `step4_starima/fig_starima_example.png` | `08_fig_starima_example.R` | `step4_starima/fig_starima_example.svg` |
| 2.10 分组地图/波动特征 | `step5_cluster/fig_cluster_mapbox.png` | `09_fig_cluster.R` | `step5_cluster/fig_cluster_mapbox.svg` |
| 2.11 分组逐月序列 | `step5_cluster/fig_cluster_series.png` | `09_fig_cluster.R` | `step5_cluster/fig_cluster_series.svg` |
| 2.12 分组季节气候态 | `step5_cluster/fig_cluster_seasonal.png` | `09_fig_cluster.R` | `step5_cluster/fig_cluster_seasonal.svg` |
| 2.13 波动特征散点 | `step5_cluster/fig_cluster_scatter.png` | `09_fig_cluster.R` | `step5_cluster/fig_cluster_scatter.svg` |
| 2.14 同标尺模型比较 | `fig_model_cmp_v2.png` | `10_fig_model_cmp.R` | `fig_model_cmp_v2.svg` |

## 2026-12-20 旧底稿的 R 实现说明（历史；不描述当前 13 张新图）

- 趋势图按恢复后的 AR(1)-MK＋Sen 结果绘制，不再展示季节 HAC/FDR。
- MGWR 图以官方 `mgwr 2.2.1` 最终 FDR 显著性和原 Sen 斜率局部系数为准（DO 132、TN 66、TP 85、WT 0 个显著）。
- STAR(1) 图是含月份与站点固定效应的组内逐点位 R²，不是旧稿整体 R²。
- 聚类仅称低/高波动组（71/84，轮廓系数 0.191），特征为 Sen 斜率与月际差分 SD 的 8 维方案；旧 `_trim_R2` 的 20 维“平稳型/高波动型”图已作废并从当前仓库清理。
- 模型比较图使用最终官方全样本 R² 与 8 块 × 3 套空间分块 CV；时间序列面板使用最终含固定效应的 AR(1)/STAR(1) 中位数。
- 2026-12-16 旧 R 预览与旧 SVG 已从当前仓库移除，历史追溯见 Git 提交 `25e9bcc` 及本地 `analysis_output/revision_20261220/` 备份。
