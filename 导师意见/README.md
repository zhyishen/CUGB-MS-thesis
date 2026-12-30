# 导师意见与第二章审计材料

本目录保存导师对第二章的修改意见、AI 审计过程和对应原始材料。2026-12-30 起纳入 Git 跟踪。

## 文件说明

- `第二章修改方案.docx`：导师审阅后形成的第二章修改方案。
- `Chapter2_Methodological_Audit/Chapter2_Methodological_Audit/`：审计包的解压版本。根目录为 11 份报告/工作簿和过程材料；`results/`、`figures/`、`scripts/`、`missing_materials/` 及 `logs/` 保留用于核对。
- `导师通话记录_20261225_文字版.md`、`导师通话记录_20261225_文字版.docx`：根据 2026-12-25 发送的三张腾讯会议转写截图整理的完整通话文字版。

## 版本控制说明

- 审计压缩包不纳入 Git；Git 直接保存解压后的报告、工作簿、结果、脚本、图表和过程日志。
- `logs/workbooks/03_Trend_Sensitivity_Analysis.xlsx.inspect.ndjson` 是小于 GitHub 100MiB 限制的原始工作簿检查日志，直接保存在 Git 中。
- 解压目录中的 `logs/model_env/` 是审计过程附带的 Python 运行依赖环境（约 483MB），不是导师意见、报告或分析结果，因此不纳入 Git 跟踪。解压目录中的其余报告、结果、脚本、日志和图表均直接跟踪。
