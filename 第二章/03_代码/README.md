# 第二章代码一览

| 子目录 | 用途 | 当前状态 |
|---|---|---|
| `01_分析建模/` | 预处理、趋势、STAR(1)、聚类、MGWR/GWR、空间验证 | 当前 Python 分析链；运行：`python 第二章/03_代码/01_分析建模/<脚本>.py` |
| `02_绘图_R/` | 14 张正式图与 SVG 底稿 | **当前正式绘图**，入口 `99_render_all.R`（在仓库根目录运行） |
| `03_绘图_Python回退/` | 旧 matplotlib 图 | 仅回退，输出写到 `analysis_output/legacy_python_png/`，不覆盖正式 R 图 |
| `04_辅助与历史脚本/` | 探索/审计事实核对、旧预览生成脚本 | 历史参考，不是定稿流程步骤 |
| `05_Word构建/` | TeX → Word → PDF 与页码回填 | 当前 Word 重建工具链 |
| `06_历史绘图脚本与底图/` | 旧绘图尝试与 `china.json` | `china.json` 为当前 R 图依赖底图，其余为历史参考 |
| `07_历史R脚本/` | 第一轮 R 复刻 | 历史，不用于当前正式图 |
| `08_站点水体口径/` | 155个监测点位的候选水体归并、证据和口径敏感性 | **2026-12-25 新做，待原始水体ID终审**；不改选样、不重算模型 |

## 当前复现命令

在仓库根目录：

```powershell
$py = 'C:\ProgramData\anaconda3\envs\benchmark\python.exe'
& $py '第二章\03_代码\01_分析建模\22_trend.py'
& $py '第二章\03_代码\01_分析建模\23_starima.py'
& $py '第二章\03_代码\01_分析建模\25_mgwr_gwr.py'
& $py '第二章\03_代码\01_分析建模\26_spatial_validation.py'
& $py '第二章\03_代码\01_分析建模\24_cluster.py'
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第二章\03_代码\02_绘图_R\99_render_all.R'
```

`20_preprocess.py` 是上游全量预处理，默认读取 `原始数据/Lakedata.csv` 并写 `第二章/02_数据/分析结果/`；本轮未重跑（避免无谓改变定稿数据）。随机种子、参数与精确口径见各脚本头注及 `02_数据/分析结果/README.md`。

站点水体口径核对：`& $py '第二章\03_代码\08_站点水体口径\01_build_waterbody_mapping.py'`。只读取选样表，写 `02_数据/站点水体口径/`；不覆盖原分析数据。
