source("code/r_plots_v2/01_common.R")

mt <- read_revised("mgwr_tvalues.csv") |>
  mutate(significant = as.logical(sig_baseline_mgwr),
         indicator = factor(indicator, levels = INDS)) |>
  pts_sf()

letters4 <- letters[1:4]
plots <- vector("list", 4)

for (j in seq_along(INDS)) {
  ind <- INDS[j]
  g <- mt |> filter(indicator == ind)
  nsig <- sum(g$significant, na.rm = TRUE)

  p <- base_china(label_size = 4.0) +
    geom_sf(data = g |> filter(!significant), colour = "#C3CCD8",
            size = 0.60, stroke = 0, show.legend = FALSE)

  if (nsig > 0) {
    sg <- g |> filter(significant)
    lim <- max(abs(sg$local_baseline_mean_mgwr), na.rm = TRUE)
    rg <- range(sg$local_baseline_mean_mgwr, na.rm = TRUE)
    p <- p +
      geom_sf(data = sg, aes(fill = local_baseline_mean_mgwr),
              shape = 21, size = 1.65, colour = "#334155", stroke = 0.28) +
      scale_fill_gradient2(
        low = "#0072B2", mid = "#F7F9FC", high = "#D55E00",
        midpoint = 0, limits = c(-lim, lim),
        breaks = c(-lim, 0, lim),
        labels = c(sprintf("%.2g", -lim), "0", sprintf("%.2g", lim)),
        name = "局部系数",
        guide = guide_colourbar(
          barwidth = unit(2.75, "cm"), barheight = unit(0.22, "cm"),
          title.position = "top", title.hjust = 0.5,
          title.theme = element_text(size = 8.2),
          label.theme = element_text(size = 7.3)
        )
      ) +
      labs(subtitle = sprintf("显著 %d 湖 · 不显著 %d 湖 · 局部系数范围 %.2g ～ %.2g",
                              nsig, 155 - nsig, rg[1], rg[2]))
  } else {
    p <- p +
      labs(subtitle = "无显著局部系数（全部 |t| ≤ 1.96）") +
      annotate("text", x = mean(MAP_X), y = mean(MAP_Y) - 0.10 * diff(MAP_Y),
               label = "未检测到显著局部关系", family = FONT,
               size = 3.0, colour = "#556273")
  }

  p <- p + labs(title = ind_title(ind, letters4[j]))
  p <- finalize_map(p)
  p <- add_scalebar(p) |> add_inset()
  plots[[j]] <- p
}

p <- wrap_plots(plots, ncol = 2) + plot_layout(guides = "keep")
save_png(p, "step3_mgwr/fig_mgwr_4in1.png", width = 14.2, height = 10.6, dpi = 200)
