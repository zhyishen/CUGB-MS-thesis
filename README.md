# CUGB-MS-thesis（硕士学位论文 · 第二章）

中国地质大学（武汉）硕士专业学位论文（cugthesis 模板）工作目录。当前内容为第二章《湖泊水质演变趋势的时空特征分析》及相关材料。

## 目录结构

```
data/                分析用数据（湖泊水质面板、趋势/聚类/模型比较结果等）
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
第二章.docx         第二章 Word 版终稿（按地大格式规范排版）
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
