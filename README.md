# 硕士学位论文（中国地质大学·武汉，cugthesis 模板）

基于多模型比较的湖泊水质时空演变分析与预测研究。

## 目录结构

```
├── main.tex / main_conv.tex   主文件（main_conv 为 Word 转换用副本）
├── main.pdf                   编译产物（xelatex 两遍）
├── 第二章.docx                Word 终稿（pandoc + 后处理流水线生成）
├── cugthesis.cls/.cfg/.sty/.bst、figures/   学校模板文件（编译必需，勿动）
├── chapters/                  章节源文件（chap01.tex、chap02.tex 等）
├── figs/                      定稿图片
│   └── chapter2/              第二章图件，按分析步骤分子文件夹
│       ├── step1_preprocess/  数据预处理
│       ├── step2_trend/       MK 显著趋势 + Sen 斜率
│       ├── step3_mgwr/        MGWR 局部系数
│       ├── step4_starima/     STARIMA 逐湖 R² + 拟合示例
│       └── step5_cluster/     聚类分区（4 张）
├── data/                      分析数据（372 湖 × 4 指标 × 96 月的全部结果表）
│                              规范来源：E:\mycode\firstparagraf\outputs\ch3_1_Lakedata\
├── code/
│   ├── plotting/              全部出图脚本（plot_*.py 等）+ china.json（地图底图）
│   ├── pipeline/              Word 转换流水线脚本 + gbt7714.csl + venv
│   └── tools/                 一次性工具脚本
├── ref/refs.bib               参考文献库
├── 参考资料/                  格式规范、开题报告、导师修订稿、参照论文等
└── 存档/                      历史版本压缩包
```

## 重新编译 PDF

```bash
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex
```

## 重新生成 Word（第二章.docx）

```bash
mkdir -p build
latexpand main_conv.tex > build/flat.tex
python code/pipeline/preprocess.py
pandoc build/flat_pandoc.tex -o build/ms_draft.docx --toc --toc-depth=3 \
  --number-sections --citeproc --csl=code/pipeline/gbt7714.csl --bibliography=ref/refs.bib
code/pipeline/venv/Scripts/python.exe code/pipeline/postprocess.py
code/pipeline/venv/Scripts/python.exe code/pipeline/postprocess2.py
cp build/ms_final.docx build/ms_finalB.docx
pwsh -NoProfile -File code/pipeline/word_finalize2.ps1
```

`build/` 为临时目录，可随时删除，流水线会自动重建其中的中间文件。
出图脚本运行环境：`C:\ProgramData\anaconda3\envs\benchmark\python.exe`。
