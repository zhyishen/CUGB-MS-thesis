# 第三章前期预研图件底稿（R/ggplot2，2026-12-20）

本目录 `svg/` 是方法 2 预研的 9 张正式图的 R 4.6.2 / ggplot2 4.0.5 可编辑矢量底稿；同名的 220 dpi PNG 写入 `第三章前期预研/04_图件/正式PNG/`。报告中的图片相对链接已同步到 `../04_图件/正式PNG/`。旧 Matplotlib 底稿（原 `图件可编辑底稿_20261216/`）已从当前仓库移除，可在 Git 历史 `25e9bcc` 或本地备份中追溯。

## 重绘

```powershell
$env:R_LIBS_USER='C:\Users\zhyis\AppData\Local\R\win-library\4.6'
& 'C:\Program Files\R\R-4.6.2\bin\Rscript.exe' '第三章前期预研\03_代码\02_绘图_R\99_render_all.R'
```

脚本、逐图映射与统计/制图口径见 `第三章前期预研/03_代码/02_绘图_R/README.md`；R 包版本见 `第二章/03_代码/02_绘图_R/requirements_R.txt`。

## 9 张图

- `fig01_rate_derivation.svg`：月际/年际速率构造（富水水库水温示例）
- `fig02_rate_distributions.svg`：八面板速率小提琴/箱线分布
- `fig03_fft_structure.svg`：频段功率构成与平均功率谱（加 Q25–Q75 带）
- `fig04_model_rmse.svg`：五模型月际/年际预测 RMSE（监测点位级均值±95% CI）
- `fig05_forecast_examples.svg`：富水水温月际一步与年际 24 步示例
- `fig06_annual_horizon_error.svg`：四指标 RMSE 随预测步长变化
- `fig07_abrupt_response.svg`：极端月事件的 AUROC 热图与召回率
- `fig08_dynamic_type_map_pca.svg`：全国动态类型分图（中国底图、经纬度、指北针、0–1000 km比例尺、南海插图）与 PCA
- `fig09_dynamic_type_profiles_anomalies.svg`：标准化特征热图与孤立森林异常得分

所有数值结果文件保持 `第三章前期预研/02_数据/` 中原口径，本次 R 重绘未重算模型。
