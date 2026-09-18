# CUG-MS-thesis

中国地质大学（武汉）硕士学位论文 LaTeX 项目。

模板采用 [cugthesis](https://github.com/zguoch/cugthesis)（郭志馗博士，基于 ThuThesis 修改），
学位选项 `degree=master`（工程硕士）。原北京校区模板（tex4cugb）已弃用。

## 编译

```bash
xelatex main.tex
bibtex main        # 参考文献
xelatex main.tex
xelatex main.tex
```

参考文献库为 `ref/refs.bib`（正文用 `\cite{key}` 引用，数字上标样式由
`cugthesis-numeric.bst` 与 `\setcitestyle{numbers,square,super}` 控制）。
后续可用 Zotero 导出覆盖 `ref/refs.bib`（保持 cite key 不变即可）。

## 结构

- `main.tex` — 主文档（文档类选项、额外宏包、字体冲突修复）
- `chapters/cover.tex` — `\cugsetup` 封面信息、作者简历（CV）、中英文摘要
- `chapters/chap01.tex` — 第 1 章 绪论（占位，暂缓撰写）
- `chapters/chap02.tex` — 第 2 章 多湖泊长时序水质数据预处理与趋势时空特征分析（开题 3.1，结果来自 `E:\mycode\firstparagraf\outputs\ch3_1_Lakedata`）
- `chapters/ack.tex`、`chapters/appendix01.tex` — 致谢、附录（占位）
- `figs/chapter2/` — 第 2 章插图：流程图（diagram-design 绘制，源文件 `build/fig_flow.html`）、MK/Sen/MGWR 结果地图（matplotlib）、聚类图（重绘脚本 `build/replot_cluster.py`）
- `figures/` — 模板校徽图片

## 注意事项（本机环境踩过的坑）

- **字体冲突**：`newtxtext` 会把 fontspec 默认特性设为 `Extension=.otf`，导致
  xeCJK 按名字查找系统中文字体（FangSong/SimHei）失败。`main.tex` 已按文件名
  重定义 `zhfs`/`zhhei` 两个字体族修复，不要删除那几行。
- **不要加载 `amssymb`**：与模板自带的 `newtxmath` 冲突（`\Bbbk already defined`）。
- `fontset=windows` 已在 `\documentclass` 前显式指定，模板自身的 Windows 判断不可靠。

## 导出 Word（导师评审用）

流水线脚本在 `build/`，按顺序执行（仓库根目录下）：

```bash
sed -e 's|^[\]input{chapters/cover}|%|' -e 's|^[\]makecover|%|' -e 's|^[\]tableofcontents|%|' main.tex > main_conv.tex
latexpand main_conv.tex > build/flat.tex
build/venv/Scripts/python build/preprocess.py
pandoc build/flat_pandoc.tex -f latex -t docx --reference-doc=build/ref.docx --toc --toc-depth=3 --number-sections --citeproc --csl=build/gbt7714.csl -o build/ms_draft.docx
build/venv/Scripts/python build/postprocess.py    # 章节标题、图表编号、摘要前移、文献移位
build/venv/Scripts/python build/postprocess2.py   # 公式编号右对齐、表格重建、图片行距
cp build/ms_final.docx build/ms_finalB.docx       # 副本防 Word 恢复缓存污染
pwsh -NoProfile -File build/word_finalize2.ps1    # 分节/页眉页码/图表清单/目录，输出 第二章.docx
rm main_conv.tex
```

产物为根目录 `第二章.docx`。格式按《研究生学位论文写作规范》（2025 修改版）表 3.1/3.6/3.7/3.8/3.9 实现：
分节（前置部分罗马页码无页眉、正文阿拉伯页码从 1 起）、奇偶页眉（奇=校名、偶=作者：题目，外侧页码）、
摘要黑体小二标题、图表清单页、公式编号右对齐、三线表、目录三级缩进。
注意：sed 的 `[\]` 写法是为绕过 Git Bash 下 `\\` 不匹配反斜杠的坑，不要改回 `\\`。
样式依据《中国地质大学（武汉）研究生学位论文写作规范》表 3.8 配置（`build/make_ref.py` 生成 `build/ref.docx`）。
