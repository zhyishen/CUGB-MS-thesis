# 第二章 R 图可编辑底稿（2026-12-16）

这里保留第二章 R 精修版全部 **14 张图的可编辑工作稿**，用于以后改字、挪图例、调色、改尺寸后重新导出；论文运行版仍是 `figs/chapter2/_trim_R2/` 下的 PNG，本目录不替代成品 PNG。

## 目录

- `svg/`：14 个可编辑矢量底稿，相对路径和最终 PNG 一一对应（例如 `svg/step2_trend/fig_sen_4in1.svg` 对应 `figs/chapter2/_trim_R2/step2_trend/fig_sen_4in1.png`）。SVG 由 `svglite` 导出，文字保留为可编辑的 `<text>`，没有转成轮廓；可用 Inkscape、Adobe Illustrator 等打开修改，再导出 PNG/PDF。
- `R脚本/`：2026-12-16 当晚 `code/r_plots_v2/` 的完整快照（12 个 `.R` 文件），包含统一配色、经纬度标注、流程图层级和全部绘图逻辑。
- `data_r_inputs/`：`analysis_output/r_inputs/` 的 3 个小 CSV 快照（站点坐标、逐湖缺失、逐日有效观测数）；其余统计结果来自项目内受版本控制的 `data_revised/`，省界底图来自 `code/plotting/china.json`。

## 图、脚本对应关系

| 预览图号 | 内容 | 最终 PNG（相对 `figs/chapter2/_trim_R2/`） | 可编辑底稿（相对本目录 `svg/`） | 生成脚本（相对 `R脚本/`） |
|---|---|---|---|---|
| 图 2.1 | 技术流程 | `fig_flow.png` | `fig_flow.svg` | `11_fig_flow.R` |
| 图 2.2 | 监测站点与 155 湖样本 | `fig_sites.png` | `fig_sites.svg` | `02_fig_sites.R` |
| 图 2.3 | 数据质量控制概览 | `step1_preprocess/fig_preprocess.png` | `step1_preprocess/fig_preprocess.svg` | `03_fig_preprocess.R` |
| 图 2.4 | 四项指标月均值序列 | `step2_trend/fig_ts_4in1.png` | `step2_trend/fig_ts_4in1.svg` | `04_fig_ts.R` |
| 图 2.5 | Mann-Kendall 趋势地图 | `step2_trend/fig_mk_4in1.png` | `step2_trend/fig_mk_4in1.svg` | `05_fig_trend_maps.R` |
| 图 2.6 | Sen 斜率地图 | `step2_trend/fig_sen_4in1.png` | `step2_trend/fig_sen_4in1.svg` | `05_fig_trend_maps.R` |
| 图 2.7 | MGWR 局部系数地图 | `step3_mgwr/fig_mgwr_4in1.png` | `step3_mgwr/fig_mgwr_4in1.svg` | `06_fig_mgwr.R` |
| 图 2.8 | STAR(1) 逐湖 R² 地图 | `step4_starima/fig_starima_4in1.png` | `step4_starima/fig_starima_4in1.svg` | `07_fig_starima_map.R` |
| 图 2.9 | STAR(1) 逐湖拟合示例 | `step4_starima/fig_starima_example.png` | `step4_starima/fig_starima_example.svg` | `08_fig_starima_example.R` |
| 图 2.10 | 聚类模式地图与特征分布 | `step5_cluster/fig_cluster_mapbox.png` | `step5_cluster/fig_cluster_mapbox.svg` | `09_fig_cluster.R` |
| 图 2.11 | 两类湖泊逐月水质序列 | `step5_cluster/fig_cluster_series.png` | `step5_cluster/fig_cluster_series.svg` | `09_fig_cluster.R` |
| 图 2.12 | 两类湖泊季节气候态 | `step5_cluster/fig_cluster_seasonal.png` | `step5_cluster/fig_cluster_seasonal.svg` | `09_fig_cluster.R` |
| 图 2.13 | 聚类特征空间散点 | `step5_cluster/fig_cluster_scatter.png` | `step5_cluster/fig_cluster_scatter.svg` | `09_fig_cluster.R` |
| 图 2.14 | 建模方法同标尺对比 | `fig_model_cmp_v2.png` | `fig_model_cmp_v2.svg` | `10_fig_model_cmp.R` |

## 如何更新底稿

在项目根目录用已装好的系统 R（含 ggplot2、sf、svglite、ragg、patchwork、ggtext、ggridges）重跑：

```powershell
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' code\r_plots_v2\99_render_all.R
```

正常重跑会同时更新最终 PNG 和本底稿的 SVG。只刷新 SVG、不动成品 PNG 时：

```powershell
$env:R_FIG_DRAFT_ONLY = '1'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' code\r_plots_v2\99_render_all.R
Remove-Item Env:R_FIG_DRAFT_ONLY
```

`01_common.R` 里 `save_png()` 负责这一双写；以后逐张重跑任一 `02_…R` 至 `11_…R` 也会自动更新对应 SVG 底稿。

> 若要把改好的 SVG 重新放回 Word 预览，用其导出的新 PNG 覆盖 `figs/chapter2/_trim_R2/` 内同名文件，再按 `code/r_plots_v2/97_make_preview_tex.py` 与 `code/docx_build/build_docx.py` 的流程重建即可。SVG 文字使用 `Microsoft YaHei` 字体，换机器编辑时请保留该字体或统一替换字体。正式 `第二章.docx`、`第二章.pdf`、`chapters/chap02.tex` 仍未替换。
