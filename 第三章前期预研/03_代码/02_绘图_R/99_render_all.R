# Run from project root with:
#   Rscript 第三章前期预研/03_代码/02_绘图_R/99_render_all.R
# Outputs: final PNGs in 第三章前期预研/04_图件/正式PNG/ and editable SVGs under
#          第三章前期预研/04_图件/可编辑SVG/svg/.
script_dir <- "第三章前期预研/03_代码/02_绘图_R"
for (f in c("01_rates_figures.R", "02_model_figures.R", "03_cluster_figures.R")) {
  message("=== ", f, " ===")
  source(file.path(script_dir, f), encoding = "UTF-8")
}
message("All Method 2 pre-study R figures rendered.")
