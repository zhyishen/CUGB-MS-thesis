# 第三章前期预研

本目录为“湖泊水质演变速率的时空特征分析”（开题报告第二研究内容，2.2.2 / 3.2）的前期预研材料，拟作为学位论文第三章；这里保存的是预研草稿与试验记录，尚未形成正式第三章正文。

- [第三章前期预研报告_20261216.md](第三章前期预研报告_20261216.md)：预研报告（结果日期 2026-12-16；图件于 2026-12-20 改为 R 版，数值未改）。
- `图件/`：**9 张当前正式预研图，全部为 R 4.6.2 / ggplot2 4.0.5 重绘的 220 dpi PNG**；报告中的图片链接保持原名并直接引用这里。
- [图件可编辑底稿_20261220/](图件可编辑底稿_20261220/)：当前 9 张 R 图的 SVG 底稿与说明。
- [代码/r_plots/](代码/r_plots/)：当前 R 绘图脚本（`00_common.R`、`01_rates_figures.R`、`02_model_figures.R`、`03_cluster_figures.R`、`99_render_all.R`）和逐图说明。
- `代码/`：方法 2 的 Python 分析、预测与旧 Matplotlib 绘图代码（原 `code/module2/`）。旧绘图脚本 01/04a/04b 仍可运行但会覆盖 R 图，仅作回退，不应在定稿流程中调用。
- `数据/`：模型指标、预测结果、聚类结果等（原 `data_module2/`），本轮 R 重绘未改任何数值。
- 旧 `图件可编辑底稿_20261216/`（Matplotlib SVG 与代码快照）已作为旧过程材料从当前仓库移除；如需追溯，见 Git 历史 `25e9bcc` 或本地 `analysis_output/revision_20261220/third_prestudy_figures_before_R/`。

## R 重绘（2026-12-20）

在仓库根目录：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第三章前期预研\代码\r_plots\99_render_all.R'
```

R 4.6.2 已安装在 `C:\Program Files\R\R-4.6.2`，其 bin 已加入用户 PATH；ggplot2、sf、patchwork、ragg、svglite、ggtext、ggspatial、ggridges 等包已安装到用户库（版本见 `通用/代码/r_plots_v2/requirements_R.txt`）。`代码/r_plots/00_common.R` 复用第二章正式 R 图的配色、中文字体和 ggplot 主题，并沿用地块底图、经纬网、比例尺、指北针和南海插图等制图要素。**全国数据的图 8(a) 已配中国底图、经纬度标注、指北针与 0–1000 km 比例尺。**

## 旧 Python 环境（仅数值分析/回退用）

`analysis_output/module2_venv/` 为原 Python 分析环境（Python 3.12）。完整重算顺序见 `代码/README.md`；重算数值后，重新出正式图应运行上面的 R 脚本，而不是旧 Matplotlib 的 `01_build_rates.py` 或 `04a/04b` 绘图入口。
