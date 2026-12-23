# 共享构建代码

这里只保留跨章节共用的 `build_thesis.ps1`（整本论文 LaTeX 构建）。章专属的分析、绘图、Word 生成代码均已移到 `第二章/03_代码/` 对应子目录，第三章前期预研代码在 `第三章前期预研/03_代码/`。

在仓库根目录运行：

```powershell
& '通用\代码\build_thesis.ps1'
```

脚本把论文模板目录作为工作目录，按新路径复制 `第一章/01_论文稿/chap01.aux` 与 `第二章/01_论文稿/chap02.aux` 等辅助文件到 ASCII 暂存区运行 BibTeX，再写回 `通用/论文模板/main.pdf`。日志在本地 `analysis_output/revision_20261220/build_logs/`，不入库。
