options(repos = c(CRAN = "https://cloud.r-project.org"), Ncpus = 4)
pkgs <- c(
  "tidyverse", "sf", "patchwork", "cowplot", "gridExtra", "scales",
  "ggrepel", "ggtext", "ggforce", "ggsci", "ggnewscale", "ggpubr",
  "viridis", "RColorBrewer", "scico", "colorspace",
  "ragg", "svglite", "showtext", "systemfonts", "Cairo",
  "ggspatial", "rnaturalearth", "rnaturalearthdata",
  "plotly", "ggh4x"
)
install.packages(
  pkgs, lib = .libPaths()[1],
  dependencies = c("Depends", "Imports", "LinkingTo")
)
cat("\n=== installation check ===\n")
ip <- rownames(installed.packages())
for (p in pkgs) cat(p, p %in% ip, "\n")
