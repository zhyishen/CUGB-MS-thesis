# CUGB-MS-thesis（硕士学位论文工作目录）

中国地质大学（武汉）硕士专业学位论文（cugthesis 模板）工作目录。当前以第二章《湖泊水质演变趋势的时空特征分析》为主，同时保留第三章前期预研（对应开题报告第二研究内容，拟作为论文第三章）、开题材料和通用资料。

## 目录总览

```
第一章/                      第一章（绪论）LaTeX 源（目前仍为占位稿）
  chap01.tex

第二章/                      第二章的正文、成品、图件与过程文档
  chap02.tex                 第二章 LaTeX 源（2026-12-20 定稿）
  第二章.pdf                 第二章正文 PDF 定稿（由定稿 Word 导出并抽取，28 页）
  第二章.docx                Word 定稿（2026-12-20 R 图件版重生成，41 页，含目录/图清单/表清单）
  图件/
    _trim/                   当前正式版图件（chap02.tex 引用；14 张正式图全部由 R 4.6.2 重绘）
    _trim_R/                 第一轮 R 复刻图（历史）
    _trim_R2/                第二轮 R 精修图（2026-12-16 修订前预览，历史）
  交付文档/
    第二章方法复核与修订说明_20261220.md  本轮方法与结果修订记录（当前）
    R精修预览_20261216/      修订前 R 精修预览 PDF/Word/源（历史，已被本轮结果取代）
    R重绘预览_20261215/      第一轮 R 复刻预览（历史）
    第二章R图_可编辑底稿_20261216/  修订前 R 底稿、脚本与图（历史）
    第二章R图_可编辑底稿_20261220/  当前 14 张 R 正式图的 SVG 底稿、逐图对应表与重绘说明
    第二章修订说明、内容复核、偏差审计、结构对照等  2026-12-13～16 过程文档（历史）
  历史版本/                   第二章返修稿、旧存档、Word 重建模板备份
  README.md                   第二章目录内的文件说明

第三章前期预研/             “湖泊水质演变速率的时空特征分析”前期预研
                           （对应开题报告第二研究内容，拟作为论文第三章）
  第三章前期预研报告_20261216.md
  图件/                      9 张当前正式预研图（2026-12-20 全部由 R/ggplot2 重绘）
  图件可编辑底稿_20261220/     当前 9 张 R 图的可编辑 SVG 与说明
  图件可编辑底稿_20261216/     旧 Matplotlib SVG、代码快照与说明（历史）
  图件对标与R重绘说明_20261220.md  同类论文图件对照、制图要素与 R 重绘记录
  代码/                       该研究内容的 Python 代码
  代码/r_plots/              当前方法 2 的 R/ggplot2 绘图脚本与说明
  数据/                       该研究内容的结果表

通用/                        跨章节、模板及支撑资料
  数据/
    data_revised/             第二章当前分析输出（155 个长序列湖泊，2026-12-20 定稿口径）
    data/                     2026-12-13 前旧版分析数据（仅对照）
    r_inputs/                 制图用的小型派生输入表
  代码/
    analysis/                 第二章当前 Python 分析、验证与备用绘图脚本（含 requirements.txt）
    build_thesis.ps1          本机整本论文构建脚本
    r_plots_v2/               当前 R 正式绘图脚本（R 4.6.2 + ggplot2/sf 等；requirements_R.txt）
    r_plots/                  第一轮 R 复刻脚本（历史）
    plotting/                 旧版 Python 绘图脚本与省界底图 china.json
    docx_build/               Word 重建、静态目录/表格适配、Word 导出与页码回填脚本
  论文模板/                   main.tex、main.pdf、cugthesis 模板文件
  论文章节/                   cover.tex、ack.tex、appendix01.tex
  参考文献/                   文献库 ref/refs.bib（新增 official mgwr 软件文献；另有未引用的方法备选条目）
  通用图件/                   校徽等模板 PDF 图件
  图件总览/                   修订前图件总览（历史）
  开题材料/                   最终开题 PPT v9、最终讲稿 v5、研究背景讲稿、原始素材与历史工作稿

analysis_output/              本地构建/模型缓存/修订前基线备份（git 忽略，不属正式内容）
```

## 当前内容状态（2026-12-20）

- 第二章 **定稿**：`第二章/chap02.tex`、`第二章/第二章.docx`、`第二章/第二章.pdf`、`第二章/图件/_trim/`；整本论文 LaTeX 编译版 `通用/论文模板/main.pdf` 已同步（47 页，无未定义引用、无 overfull hbox）。Word/PDF 是同一 Word 定稿的两种格式：Word 41 页含模板前置页，PDF 28 页为 Word 打印页码 2–29 的正文抽取。LaTeX main.pdf 与 Word 分页不同但第二章内容一致。
- **最终方法取舍：按作者要求，趋势检验恢复原 AR(1) 预白化 Mann-Kendall＋Sen，未做多重比较校正；本轮试算的月份固定效应 HAC、BH-FDR 和季节调整 Sen 全部撤回。** 保留的修订：官方 `mgwr` 2.2.1 + Albers 投影 + FDR 局部推断 + 8 块×3 套空间分块交叉验证；STAR(1)/AR(1) 的月份、湖泊固定效应与湖泊聚类标准误；8 维去冗余的探索性低/高波动分组。MGWR/GWR 与聚类已用恢复后的原 Sen 斜率重算。详见 `第二章/交付文档/第二章方法复核与修订说明_20261220.md`。
- **正式图件已由 R 4.6.2 重绘**：14 张 `第二章/图件/_trim/*.png` 均由 `通用/代码/r_plots_v2/99_render_all.R` 从最终分析结果生成，并同步输出可编辑 SVG 到 `第二章/交付文档/第二章R图_可编辑底稿_20261220/svg/`。R 已安装在 `C:\Program Files\R\R-4.6.2`，绘图包在用户库，版本与重绘命令见下方。
- `第二章/图件/_trim_R2/`、`第二章/交付文档/R精修预览_20261216/`、`R重绘预览_20261215/` 是 **2026-12-15/16 的修订前旧版**，旧数字、旧图与旧分类口径已被取代，不能作为本轮定稿依据。
- 数据口径未变：155 个长序列湖泊 × 4 指标 × 96 个月（2016-01—2023-12）；原始数据、样本、质控与归一化沿用 2026-12-14 版本。方法、输出与复现命令见 `通用/数据/data_revised/README.md`。
- 第三章前期预研报告、9 张图、数据与可编辑底稿在 `第三章前期预研/`；正式第三章正文尚未形成。
- 开题材料与历史文档中出现的 372 湖、KNN/3σ、GWR 多外生协变量等为开题时口径；当前正式第二章按 155 湖、官方 MGWR/GWR、STAR(1) 等实际实现表述，差异见历史对照文档。

## 常用操作

### 编译整本 LaTeX 论文

本机已安装 TeX Live 2023。章节 `\include` 的 `.aux` 写入上级中文目录，需要 `openout_any=a`；BibTeX 不能可靠打开本仓库中文路径，构建脚本会先在 ASCII 暂存目录运行 BibTeX，再复制 `.bbl` 并编译两遍：

```powershell
& '通用\代码\build_thesis.ps1'
```

构建日志在 `analysis_output/revision_20261220/build_logs/`。仅检查 LaTeX 源码时也可从 `通用\论文模板` 手动运行 `xelatex -cnf-line=openout_any=a -interaction=nonstopmode -halt-on-error main.tex`。

### 重建第二章 Word 定稿并导出 PDF

Word 以本地备份的修订前版式模板为骨架，由最终 TeX 重建正文、图片、表格和参考文献；脚本已支持静态目录、7 列 MGWR 表、3 列聚类表、8 列空间比较表与列宽调整。使用系统 bundled Python 和本机 Microsoft Word：

```powershell
$env:CH2_TEMPLATE='analysis_output\revision_20261220\word_template_final.docx'
$env:CH2_TEX='第二章\chap02.tex'
$env:CH2_OUT='analysis_output\revision_20261220\ch2_final_build.docx'
$env:CH2_USE_TEX_WIDTH='1'
& 'C:\Users\zhyis\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' '通用\代码\docx_build\build_docx.py'
& '通用\代码\docx_build\export_word_pdf.ps1' -InPath 'analysis_output\revision_20261220\ch2_final_build.docx' -OutPath 'analysis_output\revision_20261220\ch2_word_preview.pdf'
& 'C:\Users\zhyis\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' '通用\代码\docx_build\page_map.py' 'analysis_output\revision_20261220\ch2_word_preview.pdf' 'analysis_output\revision_20261220\ch2_final_build.docx' 'analysis_output\revision_20261220\ch2_page_map_final.json'
& 'C:\Users\zhyis\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' '通用\代码\docx_build\update_pages.py' 'analysis_output\revision_20261220\ch2_final_build.docx' 'analysis_output\revision_20261220\ch2_page_map_final.json' 'analysis_output\revision_20261220\ch2_final_numbered.docx'
& '通用\代码\docx_build\export_word_pdf.ps1' -InPath 'analysis_output\revision_20261220\ch2_final_numbered.docx' -OutPath 'analysis_output\revision_20261220\ch2_word_final.pdf'
```

`word_template_final.docx` 是本地忽略的中间模板（旧 Word 的 STAR 公式已替换为含固定效应的 OMML）；最终 Word 与 PDF 已保存在 `第二章/`，普通阅读和提交无须重建。

### 重跑第二章分析并用 R 重绘正式图

在仓库根目录使用已装好依赖的环境（本机为 `C:\ProgramData\anaconda3\envs\benchmark\python.exe`，版本见 `通用\代码\analysis\requirements.txt`）：

```powershell
$py = 'C:\ProgramData\anaconda3\envs\benchmark\python.exe'
& $py '通用\代码\analysis\22_trend.py'
& $py '通用\代码\analysis\23_starima.py'
& $py '通用\代码\analysis\25_mgwr_gwr.py'
& $py '通用\代码\analysis\26_spatial_validation.py'
& $py '通用\代码\analysis\24_cluster.py'
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '通用\代码\r_plots_v2\99_render_all.R'
& '通用\代码\build_thesis.ps1'
```

全量重算预处理需先修改 `20_preprocess.py` 顶部原始 `Lakedata.csv` 的本机路径；本轮未重跑原始质控。聚类种子/Bootstrap 的随机过程固定为 `random_state=42` 与 `numpy.random.default_rng(20261220)`，可复现。

**正式图现在全部来自 R。** 不要运行 `analysis/41_plot_ts.py` 至 `49_plot_flow.py` 的旧 Python 绘图命令后再编译，否则会用 Python 图覆盖正式 R 图；这些脚本仅保留作数据核对与回退预览。重绘 R 图前若新环境未装包，先按 `通用/代码/r_plots_v2/requirements_R.txt` 安装（`install.packages(c("ggplot2","dplyr","tidyr","readr","patchwork","sf","scales","ggrepel","systemfonts","ragg","ggspatial","ggtext","ggridges","svglite"))`）。本机 R bin 已加入用户 PATH，`Rscript` 可直接调用。逐图对应关系和 SVG 底稿见 `第二章/交付文档/第二章R图_可编辑底稿_20261220/README.md`。

### 重绘第三章前期预研（方法 2）R 图

9 张正式预研图现由 R 4.6.2 / ggplot2 4.0.5 重绘，使用第二章同一套 R 主题、配色、底图和字体。输入为 `第三章前期预研/数据/` 既有结果，未重算模型。运行：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第三章前期预研\代码\r_plots\99_render_all.R'
```

PNG 写回 `第三章前期预研/图件/`，SVG 写入 `第三章前期预研/图件可编辑底稿_20261220/svg/`。图 8(a) 全国点位图带中国底图、南海插图、经纬网与经纬度标注、指北针和 0–1000 km 比例尺。原 Python 绘图脚本 01、04a、04b 仅保留回退，运行会覆盖 R 图；详细说明见 `第三章前期预研/代码/r_plots/README.md` 与 `第三章前期预研/图件对标与R重绘说明_20261220.md`。

## 说明

- 2026-12-20 定稿中趋势检验恢复原 AR(1)-MK＋Sen，保留官方 MGWR/GWR+空间验证、STAR(1) 固定效应、8 维探索性聚类等修订；未改原始数据、155 湖样本与质控口径。
- 2026-12-20 后续重绘：R 4.6.2 与 14 个 CRAN 绘图包已装入用户库，14 张正式图统一改由 R 生成并替换到正文；Word/PDF 与 `main.pdf` 已随 R 图重新生成。Python 图备份保存在本地 `analysis_output/revision_20261220/python_figures_before_R/`。
- 2026-12-20 方法 2 预研图重绘：9 张预研图也全部改用 R/ggplot2；原报告、图件 PNG 与 SVG 底稿已同步，数值结果未改。旧 Matplotlib 版备份在 `analysis_output/revision_20261220/third_prestudy_figures_before_R/`。
- 本轮开始前的基线（旧 AR1-MK、自编 MGWR、随机留出、20 维聚类结果）保存在本地 `analysis_output/revision_20261220/baseline/` 与 Git 历史提交 `21b06f5`；中途 HAC/FDR 试算未进入定稿。
- 历史文档中仍出现旧路径名（`code/`、`figs/`、`deliverables/`、`chapters/`）或旧结果数字，属于当时的记录；当前正式内容以本 README、`第二章/chap02.tex` 与 `通用/数据/data_revised/` 为准。
- 第三章前期预研对应开题报告第二研究内容，正式第三章正文尚未形成；`analysis_output/module2_venv/` 和 `M2_DRAFT_ONLY` 等原有本机环境、变量标识未随目录重命名。
