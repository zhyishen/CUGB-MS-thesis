# CUGB-MS-thesis 工作仓库

中国地质大学（武汉）硕士专业学位论文（cugthesis 模板）工作目录。当前章节按“**章节优先、内容分箱**”管理：每个章节独立成目录，论文稿、数据、代码、图件、说明不再混放；唯一原始数据集中在 `原始数据/`。

> **现行样本口径（2027-01-01 最终确定）**：所有当前分析统一采用 **75 个湖泊为观测单位、155 个监测站点为上游样本**（站点仅用于构造湖泊月值；湖泊按站名、坐标与公开资料中的湖泊名称自然语言归并；南四湖按 1 个湖泊计）。
>
> **当前状态（2027-01-01）**：第二章在 2026-12-29 单一数据处理口径版基础上，按导师意见及作者要求取消 PW-MK 作为主趋势检验方法的定位，删除五种 MK 方法敏感性、方法比较图/表及原附录 B；保留季节性 Sen、方向稳定性、整年置换及 BH/BY/Hirsch-Slack 推断敏感性，附录重排为 A–C。其余全湖泊口径分析（空间、STAR、时间验证、聚类与 OLS/GWR/MGWR）均以 75 个湖泊为观测单位，155 个站点只作上游构造信息。

## 目录总览

```text
原始数据/
  Lakedata.csv                 只读原始根数据（GB18030；26,490 行×50 列，2016-01—2023-12）
  README.md                    来源、校验和、口径、谁读取它

第一章/
  01_论文稿/chap01.tex          第一章《绪论》LaTeX 正文（占位稿）
  02_数据/ 03_代码/ 04_图件/ 05_说明与校验/   当前各自占位 README

第二章/
  01_论文稿/                    chap02.tex、第二章.docx（42页，2027-01-01删除MK后定稿）、第二章.pdf（30页正文含附录A–C）
  02_数据/
    导师方案重算/               当前主分析：站点QC→75湖泊观测面板、季节Sen/稳定性/置换、推断敏感性、Moran/LISA、STAR、时间验证、聚类与湖泊MGWR
    分析结果/                   2026-12-20旧B方案基线（仅历史追溯与旧站点聚类底稿）
    站点水体口径/               155个监测点位→按自然语言站名与坐标归并为75个湖泊；最终口径
    制图输入/                   保留旧图用的站点坐标、缺失覆盖等轻量派生表
    历史旧版_20261213/          早期基线表（旧口径，仅对照）
  03_代码/
    09_导师方案重算/            当前主分析脚本（01质控→02趋势→03空间→04 STAR/验证→05描述→06电子附表→07湖泊聚类→08湖泊MGWR）
    10_导师方案图件_R/          当前11张新图的R/ggplot2脚本
    01_分析建模/                旧B方案Python分析链（仅历史审计与旧站点聚类底稿）
    02_绘图_R/                  旧14张图的R脚本；当前正文只保留其中1张站点图
    03_绘图_Python回退/         旧matplotlib脚本（只写analysis_output/，不覆盖正式图）
    04_辅助与历史脚本/          探索/审计/旧预览辅助脚本
    05_Word构建/                TeX→Word→PDF 与页码回填脚本
    06_历史绘图脚本与底图/      旧绘图脚本及R底图 china.json
    07_历史R脚本/               第一轮R脚本（历史）
    08_站点水体口径/            155监测点位→湖泊归并复核脚本
  04_图件/
    正式PNG/导师方案_20261227/  当前11张重算图（6张主图+1张湖泊MGWR+4张湖泊聚类图；R/ggplot2）
    正式PNG/                    保留的1张当前用图（站点图）；其余为旧图
    可编辑SVG/                  当前11张新图的SVG、保留图和旧底稿、对应表与重绘说明
  05_说明与校验/                当前湖泊口径重算说明；历史方法复核/结构重排记录；水体口径核实；历史版本/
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
5. **当前正文图件全部来自 R/ggplot2**：第二章当前正文 12 图（11 张湖泊口径新图＋1 张保留站点图）、第三章前期预研 9 张。SVG 底稿按 PNG 对应目录保存在各章 `04_图件/可编辑SVG/svg/`。
6. **不提交中间过程**：旧 R/Matplotlib 预览、审阅/修订记录、旧底稿和未引用中间图已于 2026-12-20 清理 177 个文件；旧材料可在 Git 历史 `25e9bcc` 或本地 `analysis_output/` 备份追溯。现在的过程日志只写 `analysis_output/`。

## 当前状态

- **第二章定稿（2027-01-01，删除 MK 后版）**：在 2026-12-29 单一数据口径版基础上，按导师意见及作者要求，取消 PW-MK 作为第二章主趋势检验方法的定位，删除五种 MK 方法敏感性、方法比较图表及原附录 B；保留季节性 Sen、逐年剔除稳定性和整年置换/BH/BY/Hirsch-Slack 推断敏感性。当前标题为《湖泊水质变化趋势的时空分异及滞后关联特征》。正文为 2.1 前言、2.2 研究数据与方法（8 小节）、2.3 结果（7 小节）、2.4 讨论（5 小节）、2.5 本章小结及附录 A–C。`第二章.docx` 42 页（含模板前置页、目录、图清单、表清单），`第二章.pdf` 为 30 页正文抽取，`main.pdf` 48 页；无未定义引用/overfull 警告。当前稿含 12 图、7 表、3 个编号公式、20 条参考文献。趋势、空间、STAR、时间验证、聚类和 MGWR/GWR 均以 75 个湖泊为单位；STAR 仅使用观测完整转移行，不插值。详见 `第二章/05_说明与校验/第二章MK检验删除与重建说明_20270101.md`。
- **旧 B 方案基线（保留作审计）**：2026-12-20 稿采用原 AR(1) 预白化 Mann-Kendall＋Sen、站点固定效应 STAR、官方站点层级 MGWR/GWR 和旧站点聚类。当前趋势、空间、STAR、时间验证、聚类与 MGWR 均由湖泊口径结果替代；旧 `分析结果/` 仅历史保留，不再用于附录 B/C 或任何当前主推断。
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

**第二章当前 11 张新图**：主分析 6 图＋湖泊 MGWR 1 图＋湖泊层级聚类 4 图：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\01_render_revision_figures.R'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\02_render_lake_cluster_figures.R'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\10_导师方案图件_R\03_render_lake_mgwr.R'
```

**第二章保留的 1 张图（站点分布图）**：

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\02_绘图_R\99_render_all.R'
```

该旧入口会刷新旧目录中的 14 张图，其中当前正文只引用 `fig_sites.png`；新图目录不受影响。旧 MGWR 图和旧站点级 K-Means 图均不再引用。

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
& $py '第二章\03_代码\09_导师方案重算\07_lake_level_clustering.py'
& $py '第二章\03_代码\09_导师方案重算\08_lake_mgwr.py'
```

`01_build_schemes.py` 直接读取只读原始表并重建单一口径的上游质控与 75 湖泊面板；02 的趋势推断和 06 的电子附表有严格先后依赖；04 仅使用观测完整的湖泊转移行；07 构造湖泊月序列与 8 维特征并重跑聚类；08 读取季节 Sen 与湖泊均值，拟合湖泊层级 OLS/GWR/MGWR 并作空间分块验证。当前结果写 `第二章/02_数据/导师方案重算/`，详细口径、关键数值与校验见 [第二章MK检验删除与重建说明_20270101.md](第二章/05_说明与校验/第二章MK检验删除与重建说明_20270101.md)，2026-12-29 基线说明保留历史记录。旧 B 方案的 `01_分析建模/` 仅保留为历史基线，不再作为当前主推断。

### 4. 第二章 Word 重建（可选，普通阅读直接用定稿 Word/PDF）

最终 Word/PDF在 `第二章/01_论文稿/`。需要重生成时，先由 `第二章/03_代码/05_Word构建/build_docx.py` 输出到本地 `analysis_output/`，人工校验后再替换定稿文件；不应直接覆盖：

```powershell
$env:CH2_TEMPLATE='analysis_output\mk_removal\word_template_20261229.docx'
$env:CH2_TEX='第二章\01_论文稿\chap02.tex'
$env:CH2_OUT='analysis_output\mk_removal\ch2_rebuild.docx'
$env:CH2_USE_TEX_WIDTH='1'
$env:CH2_TEMPLATE_LAYOUT='final20261229'
$env:CH2_OLD_TEX='analysis_output\mk_removal\chap02_before.tex'
$py='C:\Users\zhyis\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
& $py '第二章\03_代码\05_Word构建\build_docx.py'
```

真正的 Word→PDF、页码映射与回填分别由同目录 `export_word_pdf.ps1`、`page_map.py`、`update_pages.py` 完成；本地模板 `word_template_20261229.docx` 与旧 TeX 备份不入库，保存在本地 `analysis_output/mk_removal/`。2027-01-01 已用该链生成最终 Word 校验副本（42 页、12 图、7 表、3 公式、20 条参考文献），回填目录与题注页码后再导出最终 PDF；另抽取 30 页正文 PDF。`build_docx.py` 会按当前 `chap02.tex` 的实际引用顺序重排文献并动态编号，因此不要手工沿用模板旧稿的引用顺序。

### 5. 第三章前期预研重算（仅数值重算，按需）

见 `第三章前期预研/03_代码/README.md`。顺序为 `01_build_rates.py` → `02_rate_features_cluster.py` → `03_models.py`，然后按上面 R 命令重绘 9 图。旧 Matplotlib `04a/04b` 只保留在 `03_绘图_Python回退/`，不参与正式出图。

## 备注

- 2027-01-01 的第二章 MK 删除已完成：五种 MK 方法敏感性、方法比较图/表及原附录 B 已删除，附录重排为 A–C；保留季节 Sen、稳定性与整年置换/BH/BY/Hirsch-Slack 推断。趋势、空间自相关、FE/AR/STAR、时间验证、聚类和 OLS/GWR/MGWR 仍全部以 75 个湖泊为单位。当前 Word 42 页、正文 PDF 30 页、整本 LaTeX 48 页。
- 历史过程材料和旧目录（如 `通用/数据/`、`通用/代码/analysis/`、`第二章/图件/`、`第二章/历史版本/` 等）已不存在或已迁至章内；历史提交 `25e9bcc` 之前可追溯更早版本，提交 `f9f321b` 为清理后、目录迁移前的结构。
- `导师意见/` 为导师原始意见资料，保持本地、未跟踪、不纳入 Git；本章的规范与方法取舍按其内容执行，但不改动原始意见文件。
- 新章节请沿用本 README 的“管理约定”，先建 `01_论文稿/02_数据/03_代码/04_图件/05_说明与校验/` 骨架。
