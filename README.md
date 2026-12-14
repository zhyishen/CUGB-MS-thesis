# CUGB-MS-thesis（硕士学位论文 · 第二章）

中国地质大学（武汉）硕士专业学位论文（cugthesis 模板）工作目录。当前内容为第二章《湖泊水质演变趋势的时空特征分析》及相关材料。

> **2026-12-14 修订**：已从原始 `chinalake/Lakedata.csv` 重建分析面板，修复了常数端点外推与季节极值误判问题。`chapters/chap02.tex`、`figs/chapter2/_trim/` 中 14 张图（技术流程图也已按新流程重绘）与 `data_revised/` 为当前版本；旧 `data/`、旧图与旧稿备份在 `archive/before_rerun_20261214/`。**`第二章.docx` 与 `第二章.pdf` 已按原 Word 版式重生成；`main.pdf` 仍是旧版整本 LaTeX 稿，尚未重编译。** 详见 `deliverables/第二章修订说明_20261214.md`，复现说明见 `data_revised/README.md`、`code/analysis/`。开题报告"372 湖 × 8 年"等与真实数据的差异记录见 `deliverables/开题报告与第二章修订对照_20261214.md`；作者已确认按实际数据与方法执行、开题报告只保留中心精髓，不再要求字面一致。章内结构已按 `参考资料/毕业论文初稿260407（Revised by MZ）.docx` 的模板重排为 **2.1 前言—2.2 研究数据与方法—2.3 结果—2.4 讨论—2.5 本章小结**，见 `deliverables/第二章结构对照_20261214.md`。

## 目录结构

```
data/                修订前分析数据（2026-12-13 版本，保留对照）
data_revised/        修订后分析输出（155 个长序列湖泊；当前 chap02.tex 使用）
code/analysis/       修订版分析、绘图与质控脚本（含更新后的 49_plot_flow.py）
code/docx_build/     用旧 Word 版式重建第二章、更新目录页码并导出 PDF 的脚本
archive/before_rerun_20261214/  修订前的 chap02.tex、data/ 与图件备份
chapters/            论文章节 LaTeX 源文件（chap01/chap02/ack/appendix01）
figs/                论文插图（PNG，共 84 张）
figures/             校徽矢量图
code/plotting/       论文插图生成代码（出图脚本，保留）
ref/                 参考文献 BibTeX（refs.bib）
deliverables/        与 AI 协作产出的成果（审阅意见、修复记录、格式核对、讲稿、开题报告等）
参考资料/、引用文献/  写作参考与引用的文献 PDF/Word
inputs/              开题报告素材与文献 PDF（原 PPT 处理脚本已清理）
存档/                旧版备份
working files/       开题报告配图与 Pages 工作稿

main.tex             论文主文件（LaTeX）
main.pdf             论文 LaTeX 版 PDF
main_第二章返修稿.pdf  第二章返修稿 PDF
第二章.docx         第二章 Word 版（2026-12-14 重生成，按地大格式规范与原版式模板）
第二章.pdf          从重生成的 Word 版导出的第二章 PDF（41 页，2026-12-14）
cugthesis*.cls/.sty/.cfg/.bst  论文模板文件（编译 main.tex 所需）
```

## 编译 LaTeX 版

```bash
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
```

## 说明（2026-12 清理）

按作者要求，已删除所有**流程性文件**：Word 转换流水线（原 `code/pipeline/`，含 preprocess/postprocess/cug_format/word_finalize 等脚本及虚拟环境）、生成讲稿/PPT 的脚本（原 `scripts/`）、构建中间产物（原 `build/`、`tmp/`、`work/`）以及 LaTeX 编译中间文件。**论文插图生成代码（`code/plotting/`）保留**。

数据、论文章节、图片、文献、AI 协作成果（`deliverables/`）及最终文档（`main.pdf`、`第二章.docx`）均保留。若需重新生成 Word 版，可从 git 历史恢复原流水线脚本。
