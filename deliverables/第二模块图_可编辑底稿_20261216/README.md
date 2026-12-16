# 第二模块前期预研图可编辑底稿（2026-12-16）

这里保留“湖泊水质演变速率的时空特征分析”前期预研的 **9 张图的 SVG 可编辑底稿**。成品 PNG 仍在 `figs/module2/`，预研报告在 `deliverables/第二模块前期预研报告_20261216.md`。

## 目录

- `svg/`：9 个矢量底稿；文本使用 matplotlib 的 `svg.fonttype="none"`，保留为可编辑 `<text>`，不是轮廓路径。少量示意小图/图标为内嵌栅格图像。
- `代码快照/`：2026-12-16 当晚 `code/module2/` 的脚本、`requirements.txt` 和 README 快照，用于改图或重算。

## 图、脚本对应

| 图号（预研编号） | 内容 | 最终 PNG（`figs/module2/`） | 可编辑底稿（本目录 `svg/`） | 生成脚本（`代码快照/`） |
|---|---|---|---|---|
| fig01 | 变化速率构造示例 | `fig01_rate_derivation.png` | `fig01_rate_derivation.svg` | `01_build_rates.py` |
| fig02 | 月际/年际速率分布 | `fig02_rate_distributions.png` | `fig02_rate_distributions.svg` | `01_build_rates.py` |
| fig03 | FFT 频域结构 | `fig03_fft_structure.png` | `fig03_fft_structure.svg` | `04a_cluster_figures.py` |
| fig04 | 四类模型 RMSE 对比 | `fig04_model_rmse.png` | `fig04_model_rmse.svg` | `04b_model_figures.py` |
| fig05 | 预测示例 | `fig05_forecast_examples.png` | `fig05_forecast_examples.svg` | `04b_model_figures.py` |
| fig06 | 年际速率误差随步长 | `fig06_annual_horizon_error.png` | `fig06_annual_horizon_error.svg` | `04b_model_figures.py` |
| fig07 | 极端月事件响应代理 | `fig07_abrupt_response.png` | `fig07_abrupt_response.svg` | `04b_model_figures.py` |
| fig08 | 动态类型地图与 PCA | `fig08_dynamic_type_map_pca.png` | `fig08_dynamic_type_map_pca.svg` | `04a_cluster_figures.py` |
| fig09 | 聚类特征与异常湖泊 | `fig09_dynamic_type_profiles_anomalies.png` | `fig09_dynamic_type_profiles_anomalies.svg` | `04a_cluster_figures.py` |

## 如何更新底稿

从项目根目录使用预研虚拟环境 `analysis_output/module2_venv/Scripts/python.exe`；`code/module2/common.py` 的 `save_fig()` 现在会**同时写出最终 PNG 和本目录对应的 SVG**。只刷新 SVG、不动成品 PNG 时，设置环境变量 `M2_DRAFT_ONLY=1` 后重跑相应脚本，例如：

```powershell
$env:M2_DRAFT_ONLY = '1'
& analysis_output\module2_venv\Scripts\python.exe code\module2\04a_cluster_figures.py
Remove-Item Env:M2_DRAFT_ONLY
```

图的数据来源为 `data_revised/standardized_long_dataset.csv`（速率构造）及 `data_module2/` 中的预研结果（预测、模型指标、聚类特征）；完整复现步骤见 `code/module2/README.md`。SVG 使用 `Microsoft YaHei` 主字体，换机编辑时请保留该字体或统一替换。
