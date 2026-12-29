source("第二章/03_代码/02_绘图_R/01_common.R")

# Lake-level MGWR local coefficient maps (75 candidate waterbodies).
SCI <- file.path(ROOT, "第二章", "02_数据", "导师方案重算")
out_dir <- "导师方案_20261227"
mt <- readr::read_csv(file.path(SCI, "mgwr_lake_tvalues.csv"), show_col_types = FALSE) |>
  mutate(significant = as.logical(sig_mean_mgwr),
         indicator = factor(indicator, levels = INDS)) |>
  pts_sf()

letters4 <- letters[1:4]
plots <- vector("list", 4)
lake_n <- 75L

for (j in seq_along(INDS)) {
  ind <- INDS[j]
  g <- mt |> filter(indicator == ind)
  nsig <- sum(g$significant, na.rm = TRUE)

  p <- base_china(label_size = 4.0) +
    geom_sf(
      data = g |> filter(!significant), colour = "#C3CCD8",
      size = 1.35, stroke = 0, show.legend = FALSE
    )

  if (nsig > 0) {
    sg <- g |> filter(significant)
    lim <- max(abs(sg$local_mean_coef_mgwr), na.rm = TRUE)
    rg <- range(sg$local_mean_coef_mgwr, na.rm = TRUE)
    p <- p +
      geom_sf(
        data = sg, aes(fill = local_mean_coef_mgwr),
        shape = 21, size = 3.0, colour = "#334155", stroke = 0.32
      ) +
      scale_fill_gradient2(
        low = "#0072B2", mid = "#F7F9FC", high = "#D55E00",
        midpoint = 0, limits = c(-lim, lim),
        breaks = c(-lim, 0, lim),
        labels = c(sprintf("%.2g", -lim), "0", sprintf("%.2g", lim)),
        name = paste0(ind, " 局部系数"),
        guide = guide_colourbar(
          barwidth = unit(4.0, "cm"), barheight = unit(0.32, "cm"),
          title.position = "top", title.hjust = 0.5,
          title.theme = element_text(size = 13),
          label.theme = element_text(size = 11.5)
        )
      ) +
      labs(subtitle = sprintf(
        "显著 %d 个 · 不显著 %d 个湖泊 · 局部系数范围 %.2g ～ %.2g",
        nsig, lake_n - nsig, rg[1], rg[2]
      ))
  } else {
    p <- p +
      labs(subtitle = "无 FDR 显著局部系数（q ≥ 0.05）") +
      annotate(
        "text", x = mean(MAP_X), y = mean(MAP_Y) - 0.10 * diff(MAP_Y),
        label = "未检测到 FDR 显著的局部关系", family = FONT,
        size = 4.4, colour = "#556273"
      )
  }

  p <- p + labs(title = ind_title(ind, letters4[j]))
  p <- finalize_map(p)
  p <- add_scalebar(p) |> add_inset()
  plots[[j]] <- p
}

p <- wrap_plots(plots, ncol = 2) + plot_layout(guides = "keep")
save_png(
  p, file.path(out_dir, "fig_lake_mgwr_4in1.png"),
  width = 14.2, height = 10.6, dpi = 220
)
