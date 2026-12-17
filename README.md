# CUGB-MS-thesis（硕士学位论文工作目录）

中国地质大学（武汉）硕士专业学位论文（cugthesis 模板）工作目录。当前以第二章《湖泊水质演变趋势的时空特征分析》为主，同时保留第二模块前期预研、开题材料和通用资料。

## 目录总览

```
第一章/                      第一章（绪论）LaTeX 源
  chap01.tex

第二章/                      第二章的正文、成品、图件与过程文档
  chap02.tex                 第二章 LaTeX 源（当前正式版本）
  第二章.docx / 第二章.pdf   第二章 Word/PDF 成品（2026-12-14 重生成）
  图件/
    _trim/                   当前正式版（chap02.tex 引用）
    _trim_R/                 第一轮 R 复刻图（历史）
    _trim_R2/                第二轮 R 精修图（审阅用，尚未替换正式版）
 交付文档/
    R精修预览_20261216/       R 精修版预览 PDF/Word、章节源与旧图对照
    R重绘预览_20261215/       第一轮 R 复刻预览（历史）
    第二章R图_可编辑底稿_20261216/   14 张 R 图的 SVG 底稿、脚本与说明
    第二章修订说明、内容复核、结构对照等过程文档
  历史版本/                   第二章返修稿、旧存档、Word 重建模板备份
  README.md                   第二章目录内的文件说明

第二模块前期预研/             “湖泊水质演变速率的时空特征分析”预研
  第二模块前期预研报告_20261216.md
  图件/                       figs（9 张预研图）
  图件可编辑底稿_20261216/     SVG 底稿、代码快照与说明
  代码/                       模块二 Python 代码（原 code/module2）
  数据/                       模块二结果表（原 data_module2）

通用/                        跨章节、模板及支撑资料
  数据/
    data_revised/             当前第二章分析输出（155 个长序列湖泊）
    data/                     2026-12-13 前旧版分析数据（仅对照）
    r_inputs/                 制图用的小型派生输入表
  代码/
    r_plots_v2/               当前 R 精修绘图脚本（14 张图 + 预览重建）
    r_plots/                  第一轮 R 复刻脚本（历史）
    analysis/                 第二章旧版 Python 分析脚本
    plotting/                 旧版 Python 绘图脚本与省界底图 china.json
    docx_build/               第二章 Word 重建、页码更新脚本
  论文模板/                   main.tex、main.pdf、cugthesis 模板文件
  论文章节/                   cover.tex、ack.tex、appendix01.tex
  参考文献/                   文献库 ref/refs.bib、参考资料、引用文献
  通用图件/                   校徽等模板 PDF 图件
  图件总览/                   23 张图的逐图查看 PDF 与缩略总览 PNG
  开题材料/                   最终开题 PPT v9、最终讲稿 v5、研究背景讲稿、原始素材与历史工作稿

analysis_output/              本地构建/模型缓存（git 忽略，不属正式内容）
```

## 当前内容状态

- 第二章 **正式版** 仍是 `第二章/chap02.tex`、`第二章/第二章.docx`、`第二章/第二章.pdf`；图件引用 `第二章/图件/_trim/`。
- **R 精修版**（`第二章/图件/_trim_R2/`，14 张图）为待审阅版本；预览在 `第二章/交付文档/R精修预览_20261216/`，尚未替换正式 Word/PDF/LaTeX 源。修图说明见 `R精修重绘说明_20261216.md`。
- 当前数据口径：155 个长序列湖泊 × 4 指标 × 96 个月（2016-01—2023-12）；数据来源与质控说明见 `通用/数据/data_revised/README.md`。
- 第二模块前期预研报告、9 张图、数据与可编辑底稿在 `第二模块前期预研/`。
- 开题材料只保留最终版：`通用/开题材料/开题报告_谌昌毅_v9.pptx`、`通用/开题材料/开题报告_12分钟讲稿_v5.docx`。

## 常用操作

### 编译整本 LaTeX 论文

`main.tex` 已相应改到新目录下的相对路径，需从模板目录编译（需安装含 ctex 的 TeX 环境）：

```powershell
cd 通用\论文模板
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
```

### 重绘第二章 R 精修图

在项目根目录运行（系统 R 已装 ggplot2/sf/svglite/ragg/patchwork 等）；结束后会同时更新 `第二章/图件/_trim_R2/` 的 PNG 和 `第二章/交付文档/第二章R图_可编辑底稿_20261216/svg/` 的 SVG 底稿：

```powershell
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '通用\代码\r_plots_v2\99_render_all.R'
```

只刷新 SVG 底稿、不动成品 PNG 时先设 `$env:R_FIG_DRAFT_ONLY='1'`，跑完删除该环境变量。SVG 底稿的逐图对应表见 `第二章/交付文档/第二章R图_可编辑底稿_20261216/README.md`。

### 重建 R 精修版 Word/PDF 预览

在项目根目录用系统 bundled Python 运行 `通用/代码/r_plots_v2/97_make_preview_tex.py`，生成 `analysis_output/chap02_R2preview.tex`；然后设置：

```powershell
$env:CH2_TEX='analysis_output\chap02_R2preview.tex'
$env:CH2_OUT='analysis_output\ch2_R2preview.docx'
$env:CH2_USE_TEX_WIDTH='1'
& 'D:\ai\JingshenAgent\resources\jingshen-runtime\python\python.exe' '通用\代码\docx_build\build_docx.py'
```

导出的 Word 经 LibreOffice/Word 转 PDF 后，用 `通用/代码/docx_build/page_map.py` 与 `update_pages.py` 更新目录和图表页码。Word 重建使用 `第二章/历史版本/archive/before_rerun_20261214/第二章.docx` 作为版式模板；该备份目录被 `.gitignore` 忽略但在本机保留。

### 重绘第二模块预研图

虚拟环境仍在 `analysis_output/module2_venv/`；代码在 `第二模块前期预研/代码/`。常用：

```powershell
$env:PYTHONIOENCODING='utf-8'
& analysis_output\module2_venv\Scripts\python.exe '第二模块前期预研\代码\04a_cluster_figures.py'
& analysis_output\module2_venv\Scripts\python.exe '第二模块前期预研\代码\04b_model_figures.py'
```

图件输出到 `第二模块前期预研/图件/`，同时写 `第二模块前期预研/图件可编辑底稿_20261216/svg/`。

## 说明

- 本次目录整理只移动文件、调整路径与索引，没有改动论文正文数据、图件内容或结果。
- 旧版 R 图与旧版 Python 绘图脚本保留用于追溯；当前 R 图以 `r_plots_v2` 为准，第二模块以 `第二模块前期预研/代码` 为准。
- 历史文档中如仍出现旧路径名（`code/`、`figs/`、`deliverables/`、`chapters/`），属于当时的记录；实际路径以本 README 的目录总览为准。
