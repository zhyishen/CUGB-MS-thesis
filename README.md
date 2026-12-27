# CUGB-MS-thesis 工作仓库

中国地质大学（武汉）硕士专业学位论文（cugthesis 模板）工作目录。当前章节按“**章节优先、内容分箱**”管理：每个章节独立成目录，论文稿、数据、代码、图件、说明不再混放；唯一原始数据集中在 `原始数据/`。

> **现行样本口径（2026-12-27 起）**：统一采用 **75 个湖泊、155 个监测点位**。第二章已按导师 2026-12-23 认可的提纲重排为 2.1–2.5 及附录 A–D，最终论证以导师概括的三项问题（指标与区域差异、趋势识别可靠性、地理邻近信息的增量建模价值）为主线；正文数值仍为旧方法基线，待重算内容已明确标示。

## 目录总览

```text
原始数据/
  Lakedata.csv                 只读原始根数据（GB18030；26,490 行×50 列，2016-01—2023-12）
  README.md                    来源、校验和、口径、谁读取它

第一章/
  01_论文稿/chap01.tex          第一章《绪论》LaTeX 正文（占位稿）
  02_数据/ 03_代码/ 04_图件/ 05_说明与校验/   当前各自占位 README

第二章/
  01_论文稿/                    chap02.tex、第二章.docx（45页，2026-12-27三问主线稿）、第二章.pdf（33页正文含附录A–D）
  02_数据/
    分析结果/                   155 个监测点位（75 个湖泊）×4 指标×96 月现有分析数据、质控/模型/聚类结果
    制图输入/                   R绘图用的小型派生表（站点坐标、缺失覆盖）
    历史旧版_20261213/          早期基线表（旧口径，仅对照）
  03_代码/
    01_分析建模/                当前Python分析链（20/21/22/23/24/25/26）
    02_绘图_R/                  当前14张正式图的R/ggplot2脚本（99_render_all.R）
    03_绘图_Python回退/         旧matplotlib脚本（只写analysis_output/，不覆盖正式图）
    04_辅助与历史脚本/          探索/审计/旧预览辅助脚本
    05_Word构建/                TeX→Word→PDF 与页码回填脚本
    06_历史绘图脚本与底图/      旧绘图脚本及R底图 china.json
    07_历史R脚本/               第一轮R脚本（历史）
  04_图件/
    正式PNG/                    论文引用的14张正式PNG（220dpi，R/ggplot2）
    可编辑SVG/                  同14张图的SVG底稿、对应表、重绘说明
  05_说明与校验/                当前方法复核与修订说明；历史版本/与本地Word模板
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
5. **当前正式图全部来自 R/ggplot2**：第二章 14 张、第三章前期预研 9 张。SVG 底稿与当前 PNG 同目录下的 `可编辑SVG/`。
6. **不提交中间过程**：旧 R/Matplotlib 预览、审阅/修订记录、旧底稿和未引用中间图已于 2026-12-20 清理 177 个文件；旧材料可在 Git 历史 `25e9bcc` 或本地 `analysis_output/` 备份追溯。现在的过程日志只写 `analysis_output/`。

## 当前状态

- **第二章结构重构稿（2026-12-27）**：已按导师认可提纲重排为 2.1 前言、2.2 研究数据与方法（8 小节）、2.3 结果（7 小节）、2.4 讨论（5 小节）、2.5 本章小结和附录 A–D；最终以导师概括的三项研究问题为主线。OLS/GWR/MGWR 移入附录 C，K-Means 移入附录 D。`第二章/01_论文稿/第二章.docx`（45 页，含模板前置页、目录、图清单、表清单）、`第二章.pdf`（33 页正文含附录）、`chap02.tex`；图仍在 `第二章/04_图件/正式PNG/`。`通用/论文模板/main.pdf` 已重编译（50 页，无未定义引用/overfull 警告）。Word/PDF 与 LaTeX 内容一致，分页不同。
- **现有旧方法基线**：2026-12-20 稿采用原 AR(1) 预白化 Mann-Kendall＋Sen、官方 MGWR/GWR、STAR(1)/AR(1) 月份与站点固定效应＋站点聚类标准误、8 维探索性低/高波动分组。该版是导师 2026-12-23 复核前的基线，方法调整待重算；详见 `第二章/05_说明与校验/第二章方法复核与修订说明_20261220.md`。
- **第三章前期预研**：报告在 `第三章前期预研/01_论文稿/第三章前期预研报告_20261216.md`，9 张图已于 2026-12-20 全部改为 R/ggplot2；正式第三章正文尚未形成。图 8(a) 全国湖泊分布图含中国底图、经纬度标注、指北针、0–1000 km 比例尺和南海插图。
- **第一章**：目前只有占位 `chap01.tex`，没有数据/代码/图件。

## 常用操作

### 1. 编译整本 LaTeX 论文

在仓库根目录（本机有 TeX Live 2023；`openout_any=a` 允许各章 `.aux` 写回各自章节目录，BibTeX 在 ASCII 暂存区运行）：

```powershell
& '通用\代码\build_thesis.ps1'
```

输出 `通用/论文模板/main.pdf`；日志在本地的 `analysis_output/revision_20261220/build_logs/`。`main.tex` 的 `\include` 已改为 `../../第一章/01_论文稿/chap01` 和 `../../第二章/01_论文稿/chap02`。

### 2. 重绘当前 R 正式图

**第二章（14张）**：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\02_绘图_R\99_render_all.R'
```

**第三章前期预研（9张）**：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第三章前期预研\03_代码\02_绘图_R\99_render_all.R'
```

R 4.6.2 已安装；ggplot2 4.0.5、sf、patchwork、ragg、svglite、ggtext、ggspatial、ggridges 等包版本见 `第二章/03_代码/02_绘图_R/requirements_R.txt`。要从新环境重绘，先按该文件安装依赖。正式图分别写到第二章 `04_图件/正式PNG/`、第三章前期预研 `04_图件/正式PNG/`；SVG 写到各自 `04_图件/可编辑SVG/svg/`。

**不要运行** `03_绘图_Python回退/`（第二章）或 `03_代码/03_绘图_Python回退/`（第三章）的旧绘图脚本去覆盖正式图；它们已改为输出到被忽略的 `analysis_output/legacy_...`，仅用于历史回退。

### 3. 第二章当前 Python 分析链

在仓库根目录使用本机环境（版本见 `第二章/03_代码/01_分析建模/requirements.txt`）：

```powershell
$py = 'C:\ProgramData\anaconda3\envs\benchmark\python.exe'
& $py '第二章\03_代码\01_分析建模\22_trend.py'
& $py '第二章\03_代码\01_分析建模\23_starima.py'
& $py '第二章\03_代码\01_分析建模\25_mgwr_gwr.py'
& $py '第二章\03_代码\01_分析建模\26_spatial_validation.py'
& $py '第二章\03_代码\01_分析建模\24_cluster.py'
```

`20_preprocess.py` 默认直接读 `原始数据/Lakedata.csv`，写出到 `第二章/02_数据/分析结果/`；本轮目录重构/编译没有重跑它，以免无谓改变定稿数据。聚类随机种子与模型细节见脚本头注及 `第二章/02_数据/分析结果/README.md`。

### 4. 第二章 Word 重建（可选，普通阅读直接用定稿 Word/PDF）

最终 Word/PDF在 `第二章/01_论文稿/`。需要重生成时，先由 `第二章/03_代码/05_Word构建/build_docx.py` 输出到本地 `analysis_output/`，人工校验后再替换定稿文件；不应直接覆盖：

```powershell
$env:CH2_TEMPLATE='analysis_output\revision_20261220\word_template_final.docx'
$env:CH2_TEX='第二章\01_论文稿\chap02.tex'
$env:CH2_OUT='analysis_output\revision_20261220\ch2_rebuild.docx'
$env:CH2_USE_TEX_WIDTH='1'
$py='C:\Users\zhyis\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
& $py '第二章\03_代码\05_Word构建\build_docx.py'
```

真正的 Word→PDF、页码映射与回填分别由同目录 `export_word_pdf.ps1`、`page_map.py`、`update_pages.py` 完成；本地模板 `word_template_final.docx` 不入库。2026-12-23 迁移后已用新 `CH2_TEX` 在本地生成校验副本，输出 14 图、8 表、7 公式，证明路径链通。

### 5. 第三章前期预研重算（仅数值重算，按需）

见 `第三章前期预研/03_代码/README.md`。顺序为 `01_build_rates.py` → `02_rate_features_cluster.py` → `03_models.py`，然后按上面 R 命令重绘 9 图。旧 Matplotlib `04a/04b` 只保留在 `03_绘图_Python回退/`，不参与正式出图。

## 备注

- 第二章数据、数值和正式图内容在本次目录重构中未改；仅移动文件并修复路径。`通用/论文模板/main.pdf` 因重建更新，章内正文、图表与页码未变。
- 历史过程材料和旧目录（如 `通用/数据/`、`通用/代码/analysis/`、`第二章/图件/`、`第二章/历史版本/` 等）已不存在或已迁至章内；历史提交 `25e9bcc` 之前可追溯更早版本，提交 `f9f321b` 为清理后、目录迁移前的结构。
- 新章节请沿用本 README 的“管理约定”，先建 `01_论文稿/02_数据/03_代码/04_图件/05_说明与校验/` 骨架。
