# Run from the project root:  Rscript 第二章/03_代码/07_历史R脚本/99_render_all.R
# All figures are written to 第二章/04_图件/正式PNG_R/.
script_dir <- "第二章/03_代码/07_历史R脚本"
for (f in c(
  "02_fig_sites.R",
  "03_fig_preprocess.R",
  "04_fig_ts.R",
  "05_fig_trend_maps.R",
  "06_fig_mgwr.R",
  "07_fig_starima_map.R",
  "08_fig_starima_example.R",
  "09_fig_cluster.R",
  "10_fig_model_cmp.R",
  "11_fig_flow.R"
)) {
  message("=== ", f, " ===")
  source(file.path(script_dir, f))
}
message("All R figures rendered.")
