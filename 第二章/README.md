# 第二章（湖泊水质演变趋势的时空特征分析）

本目录集中了第二章的正文、定稿成品、图件与过程文档。

## 当前定稿（2026-12-20）

- [chap02.tex](chap02.tex)：第二章 LaTeX 源，当前正式版本。**最终按作者要求，趋势检验恢复原 AR(1) 预白化 Mann-Kendall＋Sen（未做多重比较校正）**；保留官方 MGWR/GWR 与空间分块验证、STAR(1)/AR(1) 的月份与湖泊固定效应＋湖泊聚类标准误、8 维去冗余探索性聚类。
- [第二章.docx](第二章.docx)：**Word 定稿（R 图件版）**，2026-12-20 由最终 TeX 重生成并经本机 Microsoft Word 打开校验。41 页，含模板前置页、目录、图清单、表清单、正文、参考文献与致谢占位；14 图、8 表、7 个公式、16 条参考文献均已核对，目录和清单页码已按 Word 导出版回填复核。
- [第二章.pdf](第二章.pdf)：**PDF 定稿**，由同一 Word 定稿导出并提取正文页（Word 打印页码 2–29），共 28 页；文字、表、图、页码与 Word 一致。
- `图件/_trim/`：当前正式图件，**14 张正式图全部由 R 4.6.2 / ggplot2 / sf 重绘**（含 220 dpi PNG，按原趋势与最终官方 MGWR、含固定效应 STAR、最终 8 维探索性聚类、空间分块结果绘制）。可编辑 SVG 底稿在 `交付文档/第二章R图_可编辑底稿_20261220/`，逐图对应和重绘命令见其 README。
- `交付文档/第二章方法复核与修订说明_20261220.md`：最终取舍、方法口径、关键结果、Word/PDF 生成与校验记录。
- 整本论文 LaTeX 编译版本 `通用/论文模板/main.pdf` 47 页；其第二章与 Word 定稿内容一致，排版分页不同。

## 最终数据与复现

- 趋势：`通用/数据/data_revised/trend_matrix.csv`，原 AR(1)-MK＋Sen 口径。
- MGWR/GWR：官方 `mgwr` 2.2.1，`gwr_summary.csv`、`mgwr_summary.csv`、`mgwr_tvalues.csv`、`model_compare_spatial.csv`；这些结果和聚类已用恢复后的原 Sen 斜率重跑。
- STAR(1)/AR(1)：`starima_coefficients.csv`、`starima_r2_by_lake.csv`、`model_compare_temporal.csv`（月份/湖泊固定效应，湖泊聚类 SE）。
- 聚类：`cluster_features.csv`、`cluster_results.csv`、`cluster_k_selection.csv`、`cluster_summary.json`、`cluster_stability.csv`；仅探索性低/高波动分组。
- 分析脚本：`通用/代码/analysis/`（依赖见 `requirements.txt`）；**正式绘图脚本**：`通用/代码/r_plots_v2/`（包版本见 `requirements_R.txt`，入口 `99_render_all.R`）；数据口径与复现命令见 `通用/数据/data_revised/README.md`；Word 重建链在 `通用/代码/docx_build/`，整本 LaTeX 构建在 `通用/代码/build_thesis.ps1`。旧 Python 绘图脚本保留作回退预览，运行会覆盖 R 图，不应在本流程中调用。

## 历史材料

- `图件/_trim_R2/`、`交付文档/R精修预览_20261216/`、`R重绘预览_20261215/` 和 `第二章R图_可编辑底稿_20261216/` 是 2026-12-15/16 的修订前历史材料，不是本轮定稿图或 Word 来源。当前 `r_plots_v2/` 已升级为最终口径绘图脚本，SVG 输出到新的 `..._20261220/` 目录。
- `交付文档/` 下 2026-12-13～16 的审阅、复核、偏差审计、结构对照、修订说明等记录的是当时版本，保留追溯。
- `历史版本/` 存放更早返修稿、存档与 Word 重建模板备份（本地忽略目录）。本轮 Word 由该模板+最终 TeX 重建，旧定稿文件另备份于本地 `analysis_output/revision_20261220/baseline/`。

> 中途试算的 HAC/FDR 趋势结果已撤回，不属定稿；若在日志或旧会话中看到那些数字，请以当前 `trend_matrix.csv` 和正文表 2.2 为准。
