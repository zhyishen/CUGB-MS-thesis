# Run from the project root:  Rscript code/r_plots_v2/99_render_all.R
# All figures are written to figs/chapter2/_trim_R2/.
script_dir <- "code/r_plots_v2"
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
