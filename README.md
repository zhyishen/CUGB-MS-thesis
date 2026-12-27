# CUGB-MS-thesis 工作仓库

中国地质大学（武汉）硕士专业学位论文（cugthesis 模板）工作目录。当前章节按“**章节优先、内容分箱**”管理：每个章节独立成目录，论文稿、数据、代码、图件、说明不再混放；唯一原始数据集中在 `原始数据/`。

> **现行样本口径（2026-12-27 起）**：统一采用 **75 个湖泊、155 个监测点位**（南四湖按 1 个湖泊计，正文不展开四湖拆分）。
>
> **当前状态（2026-12-27）**：第二章已按导师 2026-12-23 认可的三问口径完成统计重算。当前标题为《湖泊水质变化趋势的时空分异及滞后关联特征》，当前 Word/PDF/LaTeX 均已替换 A 方案季节 Sen、逐年稳定性、方法/质控敏感性、Global Moran/LISA、FE/AR/STAR 嵌套与固定 155 站条件时间验证；旧 B 方案的 MGWR/GWR 与 K-Means 只保留在附录 C、D 作方法审计。

## 目录总览

```text
原始数据/
  Lakedata.csv                 只读原始根数据（GB18030；26,490 行×50 列，2016-01—2023-12）
  README.md                    来源、校验和、口径、谁读取它

第一章/
  01_论文稿/chap01.tex          第一章《绪论》LaTeX 正文（占位稿）
  02_数据/ 03_代码/ 04_图件/ 05_说明与校验/   当前各自占位 README

第二章/
  01_论文稿/                    chap02.tex、第二章.docx（46页，2026-12-27导师方案重算稿）、第二章.pdf（34页正文含附录A–D）
  02_数据/
    导师方案重算/               当前主分析：A/B/C质控、季节Sen/稳定性/置换、方法/质控敏感性、Moran/LISA、STAR嵌套与时间验证
    分析结果/                   2026-12-20旧B方案基线（仅附录C/D方法审计与旧标准化面板核对）
    站点水体口径/               155个监测点位→候选水体归并；作者确认75个湖泊口径
    制图输入/                   保留旧图用的站点坐标、缺失覆盖等轻量派生表
    历史旧版_20261213/          早期基线表（旧口径，仅对照）
  03_代码/
    09_导师方案重算/            当前主分析脚本（01质控→02趋势→03空间→04 STAR/验证→05描述→06电子附表）
    10_导师方案图件_R/          当前8张新图的R/ggplot2脚本
    01_分析建模/                旧B方案Python分析链（仅供附录C/D审计）
    02_绘图_R/                  旧14张图的R脚本；当前正文保留其中6张（站点图与附录C/D）
    03_绘图_Python回退/         旧matplotlib脚本（只写analysis_output/，不覆盖正式图）
    04_辅助与历史脚本/          探索/审计/旧预览辅助脚本
    05_Word构建/                TeX→Word→PDF 与页码回填脚本
    06_历史绘图脚本与底图/      旧绘图脚本及R底图 china.json
    07_历史R脚本/               第一轮R脚本（历史）
    08_站点水体口径/            155监测点位→候选水体复核脚本
  04_图件/
    正式PNG/导师方案_20261227/  当前8张重算图（220dpi，R/ggplot2）
    正式PNG/                    保留的6张当前用图（站点图与附录C/D）；其余为旧图
    可编辑SVG/                  当前8张新图的SVG、保留图和旧底稿、对应表与重绘说明
  05_说明与校验/                当前导师方案重算说明；历史方法复核/结构重排记录；水体口径核实；历史版本/
  README.md                     本章口径、数据与复现入口

第三章前期预研/                 （拟作学位论文第三章；当前只有预研报告）
  01_论文稿/                    第三章前期预研报告_20261216.md
  02_数据/                      速率、FFT、聚类、预测等最终派生结果表
  03_代码/
    01_分析预测/                方法2 Python分析/预测（01/02/03、deep_models.py、common.py）
    02_绘图_R/                  当前9张正式图的R/ggplot2脚本（99_render_all.R）
    03_绘图_Python回退/         旧matplotlib绘图（只写analysis_output/）
  04_图件/
    正式PNG/                    9张当前正式PNG
    可编辑SVG/                  SVG底稿与对应说明
  05_说明与校验/                图件对标与R重绘说明
  README.md                     本章口径与复现入口

通用/
  论文模板/                     main.tex、main.pdf、cugthesis 模板文件
  论文章节/                     cover/ack/appendix
  参考文献/                     ref/refs.bib 与参考资料
  通用图件/                     校徽等PDF图件
  开题材料/                     开题PPT/讲稿及原始资料
  代码/build_thesis.ps1         整本论文LaTeX构建（唯一共享构建脚本）

analysis_output/                本地构建日志/模型缓存/旧版备份（git忽略，不入库）
```

## 管理约定（2026-12-23 起）

1. **原始数据只读**：所有分析从 `原始数据/Lakedata.csv` 追溯；每章经过筛选、清洗、标准化产生的数据放在该章 `02_数据/`，不回写原表。
2. **每章独立**：每章按 `01_论文稿/`、`02_数据/`、`03_代码/`、`04_图件/`、`05_说明与校验/` 分箱；下一章节照此建立目录，不再往全局“论文数据包”混放。
3. **代码按用途分开**：当前分析脚本在 `01_分析建模/` 或 `01_分析预测/`；R 正式绘图代码在 `02_绘图_R/`；旧 Python 回退代码单独在 `03_绘图_Python回退/`，只写本地忽略目录，不写正式图目录。
4. **Word 与图/数据/代码分开**：每章正文 Word/PDF/TeX 只在 `01_论文稿/`；正式图只在 `04_图件/`；当前方法说明在 `05_说明与校验/`。整本论文模板/构建入口是共享基础设施。
5. **当前正文图件全部来自 R/ggplot2**：第二章当前正文 14 图（8 张导师方案重算新图＋6 张站点与附录 C/D 保留图）、第三章前期预研 9 张。SVG 底稿按 PNG 对应目录保存在各章 `04_图件/可编辑SVG/svg/`。
6. **不提交中间过程**：旧 R/Matplotlib 预览、审阅/修订记录、旧底稿和未引用中间图已于 2026-12-20 清理 177 个文件；旧材料可在 Git 历史 `25e9bcc` 或本地 `analysis_output/` 备份追溯。现在的过程日志只写 `analysis_output/`。

## 当前状态

- **第二章导师方案重算稿（2026-12-27）**：按导师认可的三问和 A/B/C 三套质控完成重算；当前标题为《湖泊水质变化趋势的时空分异及滞后关联特征》。正文为 2.1 前言、2.2 研究数据与方法（8 小节）、2.3 结果（7 小节）、2.4 讨论（5 小节）、2.5 本章小结及附录 A–D。`第二章.docx` 46 页（含模板前置页、目录、图清单、表清单），`第二章.pdf` 为 34 页正文抽取，`main.pdf` 51 页；无未定义引用/overfull 警告。当前稿含 14 图、8 表、7 公式、24 条参考文献，公式编号 2.1–2.7 在 Word 与 LaTeX 中一致。详见 `第二章/05_说明与校验/第二章导师方案重算说明_20261227.md`。
- **旧 B 方案基线（保留作审计）**：2026-12-20 稿采用原 AR(1) 预白化 Mann-Kendall＋Sen、官方 MGWR/GWR、STAR(1)/AR(1) 月份与站点固定效应＋站点聚类标准误、8 维探索性低/高波动分组。趋势、空间自相关、STAR 嵌套和验证已由新方案替代；旧 MGWR/GWR 与 K-Means 仅保留在附录 C、D 作方法审计，旧 `分析结果/` 不再作为当前主推断数据源。
- **第三章前期预研**：报告在 `第三章前期预研/01_论文稿/第三章前期预研报告_20261216.md`，9 张图已于 2026-12-20 全部改为 R/ggplot2；正式第三章正文尚未形成。图 8(a) 全国湖泊分布图含中国底图、经纬度标注、指北针、0–1000 km 比例尺和南海插图。
- **第一章**：目前只有占位 `chap01.tex`，没有数据/代码/图件。

## 常用操作

### 1. 编译整本 LaTeX 论文

在仓库根目录（本机有 TeX Live 2023；`openout_any=a` 允许各章 `.aux` 写回各自章节目录，BibTeX 在 ASCII 暂存区运行）：

```powershell
& '通用\代码\build_thesis.ps1'
```

输出 `通用/论文模板/main.pdf`；日志在本地的 `analysis_output/revision_20261220/build_logs/`。`main.tex` 的 `\include` 已改为 `../../第一章/01_论文稿/chap01` 和 `../../第二章/01_论文稿/chap02`。

### 2. 重绘当前 R 正文图件

**第二章当前 8 张重算新图**：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\01_render_revision_figures.R'
```

**第二章保留的 6 张图（站点图与附录 C/D）**：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\02_绘图_R\99_render_all.R'
```

该旧入口会刷新旧目录中的 14 张图，其中当前正文只引用 `fig_sites.png` 与附录 C/D 的 5 张；新图目录不受影响。

**第三章前期预研（9张）**：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第三章前期预研\03_代码\02_绘图_R\99_render_all.R'
```

R 4.6.2 已安装；ggplot2 4.0.5、sf、patchwork、ragg、svglite、ggtext、ggspatial、ggridges 等包版本见 `第二章/03_代码/02_绘图_R/requirements_R.txt`。要从新环境重绘，先按该文件安装依赖。第二章新图分别写到 `第二章/04_图件/正式PNG/导师方案_20261227/` 与 `可编辑SVG/svg/导师方案_20261227/`；保留旧图仍在 `第二章/04_图件/正式PNG/` 的旧路径，第三章写到其 `04_图件/` 对应目录。

**不要运行** `03_绘图_Python回退/`（第二章）或 `03_代码/03_绘图_Python回退/`（第三章）的旧绘图脚本去覆盖正式图；它们已改为输出到被忽略的 `analysis_output/legacy_...`，仅用于历史回退。

### 3. 第二章当前 Python 分析链

在仓库根目录使用本机环境（版本见 `第二章/03_代码/01_分析建模/requirements.txt`）：

```powershell
$py = 'C:\ProgramData\anaconda3\envs\benchmark\python.exe'
& $py '第二章\03_代码\09_导师方案重算\01_build_schemes.py'
& $py '第二章\03_代码\09_导师方案重算\02_trend_analysis.py'
& $py '第二章\03_代码\09_导师方案重算\03_spatial_analysis.py'
& $py '第二章\03_代码\09_导师方案重算\04_star_analysis.py'
& $py '第二章\03_代码\09_导师方案重算\05_descriptive_seasonal.py'
& $py '第二章\03_代码\09_导师方案重算\06_export_supplementary_tables.py'
```

`01_build_schemes.py` 直接读取只读原始表并重建 A/B/C 三套质控；02 的趋势推断和 06 的电子附表有严格先后依赖。当前结果写 `第二章/02_数据/导师方案重算/`，详细口径见 [第二章导师方案重算说明_20261227.md](第二章/05_说明与校验/第二章导师方案重算说明_20261227.md)。旧 B 方案的 `01_分析建模/`（含 `20_preprocess.py`、`22_trend.py`、`23_starima.py`、`24_cluster.py`、`25_mgwr_gwr.py`、`26_spatial_validation.py`）仍可复现附录 C/D 的审计基线，但不再作为当前主推断，命令与数值见 [旧 B 方案数据说明](第二章/02_数据/分析结果/README.md)。

### 4. 第二章 Word 重建（可选，普通阅读直接用定稿 Word/PDF）

最终 Word/PDF在 `第二章/01_论文稿/`。需要重生成时，先由 `第二章/03_代码/05_Word构建/build_docx.py` 输出到本地 `analysis_output/`，人工校验后再替换定稿文件；不应直接覆盖：

```powershell
$env:CH2_TEMPLATE='analysis_output\revision_20261220\word_template_final.docx'
$env:CH2_TEX='第二章\01_论文稿\chap02.tex'
$env:CH2_OUT='analysis_output\mentor_outline_20261227\ch2_rebuild.docx'
$env:CH2_USE_TEX_WIDTH='1'
$py='C:\Users\zhyis\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
& $py '第二章\03_代码\05_Word构建\build_docx.py'
```

真正的 Word→PDF、页码映射与回填分别由同目录 `export_word_pdf.ps1`、`page_map.py`、`update_pages.py` 完成；本地模板 `word_template_final.docx` 不入库。2026-12-27 已用该链生成最终 Word 校验副本（46 页、14 图、8 表、7 公式、24 条参考文献），回填目录与题注页码后再导出最终 PDF；另抽取 34 页正文 PDF。`build_docx.py` 会按当前 `chap02.tex` 的实际引用顺序重排文献并动态编号，因此不要手工沿用旧模板的 15 条顺序。

### 5. 第三章前期预研重算（仅数值重算，按需）

见 `第三章前期预研/03_代码/README.md`。顺序为 `01_build_rates.py` → `02_rate_features_cluster.py` → `03_models.py`，然后按上面 R 命令重绘 9 图。旧 Matplotlib `04a/04b` 只保留在 `03_绘图_Python回退/`，不参与正式出图。

## 备注

- 2026-12-27 的第二章重算已完成：趋势、空间自相关、FE/AR/STAR 嵌套与时间验证改用新结果，旧 MGWR/GWR 与 K-Means 仅作为附录 C、D 的方法审计保留；当前 Word 46 页、正文 PDF 34 页、整本 LaTeX 51 页。重算前版本和构建过程保留在 Git 历史与本地 `analysis_output/` 忽略目录。
- 历史过程材料和旧目录（如 `通用/数据/`、`通用/代码/analysis/`、`第二章/图件/`、`第二章/历史版本/` 等）已不存在或已迁至章内；历史提交 `25e9bcc` 之前可追溯更早版本，提交 `f9f321b` 为清理后、目录迁移前的结构。
- `导师意见/` 为导师原始意见资料，保持本地、未跟踪、不纳入 Git；本章的规范与方法取舍按其内容执行，但不改动原始意见文件。
- 新章节请沿用本 README 的“管理约定”，先建 `01_论文稿/02_数据/03_代码/04_图件/05_说明与校验/` 骨架。
