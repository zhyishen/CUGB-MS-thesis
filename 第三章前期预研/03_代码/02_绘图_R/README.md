# 第三章前期预研（方法 2）的 R/ggplot2 图件

2026-12-20 起，`第三章前期预研/04_图件/正式PNG/` 的 9 张 PNG 全部由 R 4.6.2 的 **ggplot2 4.0.5** 重绘；不是重新做分析，数据与数值结果沿用 `第三章前期预研/02_数据/`，没有改动模型或聚类结果。

## 运行

在仓库根目录：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第三章前期预研\03_代码\02_绘图_R\99_render_all.R'
```

R/bin 已加入用户 PATH，新终端也可直接 `Rscript`。所需包与第二章 R 图相同，版本见 `第二章/03_代码/02_绘图_R/requirements_R.txt`；本目录 `00_common.R` 复用第二章 R 的 Okabe–Ito 配色、中文字体、`sf` 中国底图和 ggplot 主题。PNG 写回 `第三章前期预研/04_图件/正式PNG/`，SVG 底稿写入 `第三章前期预研/04_图件/可编辑SVG/svg/`。

## 图中文字/排版约定

- 模型颜色全篇统一：Persistence 灰、ETS 蓝、Kalman 绿、TCN 橙、PatchTST 玫红；持续性基准用点线。
- 月际/年际速率、双任务 RMSE、绝对预测误差等沿用原预研的统计口径；图中误差线仍是监测点位级 RMSE 均值的正态近似 95% CI，不是预报区间。
- 频域图加入 per-lake IQR 带（`geom_ribbon`），均值线算法与原 Hann 窗归一化功率谱一致：每条序列功率占比归一后跨湖取均值，仅展示 2–48 月周期。
- 异常监测点位条形图只列 `iso_flag=True` 的 10 个点位；报告中只有渐变稳定型/高频强波动型入列，低频缓变型没有异常，因此图例只出现两类。
- 图 8(a) 为 155 个监测点位（隶属 75 个湖泊）的全国点位图，使用中国底图（含南海插图）、经纬网及经纬度标注（50°N、40°N、30°N、20°N 与 80°E–130°E）、指北针和 0–1000 km 比例尺；图 8(b) 为同一批监测点位的 PCA 排序。

## 图-脚本-底稿对应

| 图 | PNG | R 脚本 | SVG |
|---|---|---|---|
| fig01 速率构造 | `fig01_rate_derivation.png` | `01_rates_figures.R` | `04_图件/可编辑SVG/svg/fig01_rate_derivation.svg` |
| fig02 速率分布 | `fig02_rate_distributions.png` | `01_rates_figures.R` | `04_图件/可编辑SVG/svg/fig02_rate_distributions.svg` |
| fig03 FFT | `fig03_fft_structure.png` | `03_cluster_figures.R` | `04_图件/可编辑SVG/svg/fig03_fft_structure.svg` |
| fig04 RMSE 比较 | `fig04_model_rmse.png` | `02_model_figures.R` | `04_图件/可编辑SVG/svg/fig04_model_rmse.svg` |
| fig05 预测示例 | `fig05_forecast_examples.png` | `02_model_figures.R` | `04_图件/可编辑SVG/svg/fig05_forecast_examples.svg` |
| fig06 步长误差 | `fig06_annual_horizon_error.png` | `02_model_figures.R` | `04_图件/可编辑SVG/svg/fig06_annual_horizon_error.svg` |
| fig07 极端事件代理 | `fig07_abrupt_response.png` | `02_model_figures.R` | `04_图件/可编辑SVG/svg/fig07_abrupt_response.svg` |
| fig08 类型地图+PCA | `fig08_dynamic_type_map_pca.png` | `03_cluster_figures.R` | `04_图件/可编辑SVG/svg/fig08_dynamic_type_map_pca.svg` |
| fig09 类型特征+异常 | `fig09_dynamic_type_profiles_anomalies.png` | `03_cluster_figures.R` | `04_图件/可编辑SVG/svg/fig09_dynamic_type_profiles_anomalies.svg` |

SVG 按 `ggsave(..., device=svglite::svglite)` 写出，文字保留为可编辑文本。旧 `matplotlib` 的 9 张 PNG 与 SVG 已备份到 `analysis_output/revision_20261220/third_prestudy_figures_before_R/`，Git 历史 `652e18c` 中也可回溯。

## 注意

`第三章前期预研/03_代码/01_分析预测/01_build_rates.py` 与 `03_代码/03_绘图_Python回退/` 中的 `04a_cluster_figures.py`、`04b_model_figures.py` 的 Matplotlib 绘图代码是旧图实现；`common.py` 已把它们的输出限定到被忽略的 `analysis_output/legacy_matplotlib_png/`、`legacy_matplotlib_svg/`，不会覆盖本 R 图。数值分析和预测特征不需要重跑即可复现本批图。
