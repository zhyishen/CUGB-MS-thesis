# 第三章前期预研数据

本目录只存本章最终派生数据（R 绘图与报告读取这里，不写回原始数据）：

- 速率系列：`rates_monthly.csv`、`rates_annual.csv`、`rate_meta.csv`、`rate_moments.csv`；
- 频域、逐序列特征与无监督结果：`fft_band_summary.csv`、`rate_features_by_series.csv`、`lake_dynamic_clusters.csv`、`cluster_k_selection.csv`、`cluster_profiles.csv`；
- 预测与指标：`pred_monthly_*.csv`、`pred_annual_*.csv`、`model_metrics.csv`、`model_rmse_by_horizon.csv`、`deep_validation.csv`、`model_protocol.json`；
- 极端月事件代理：`abrupt_event_metrics.csv`、`abrupt_event_thresholds.csv`。

上游输入是 `第二章/02_数据/分析结果/standardized_long_dataset.csv`（155 个监测点位（75 个湖泊）× 4 指标 × 96 月，全局 Min-Max 归一化）；方法 2 的速率、特征和预测结果由 `03_代码/01_分析预测/` 生成，R/ggplot2 只读取这些结果出图。当前数值为 2026-12-16 预研定稿口径，2026-12-20 R 重绘没有改动数据。

`cache_*.npy` 如需重新训练会出现在本目录但已被 `.gitignore` 排除，不属提交成果。
