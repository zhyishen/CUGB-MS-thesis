source("第二章/03_代码/07_历史R脚本/01_common.R")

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

  p <- base_china() +
    geom_sf(data = g |> filter(!significant), colour = "#C8C8C8",
            size = 0.62, stroke = 0, show.legend = FALSE)

  if (nsig > 0) {
    sg <- g |> filter(significant)
    lim <- max(abs(sg$local_baseline_mean_mgwr), na.rm = TRUE)
    p <- p +
      geom_sf(data = sg,
              aes(fill = local_baseline_mean_mgwr),
              shape = 21, size = 1.05, colour = "#333333", stroke = 0.3) +
      scale_fill_gradient2(
        low = "#2166AC", mid = "#F7F7F7", high = "#B2182B",
        midpoint = 0, limits = c(-lim, lim), name = "Local coefficient",
        breaks = c(-lim, 0, lim),
        labels = c(sprintf("%.2g", -lim), "0", sprintf("%.2g", lim)),
        guide = guide_colourbar(
          barwidth = unit(3.0, "cm"), barheight = unit(0.22, "cm"),
          title.position = "top", title.hjust = 0.5,
          label.theme = element_text(size = 7),
          title.theme = element_text(size = 8)
        )
      ) +
      labs(subtitle = sprintf(
        "MGWR baseline-mean coefficient — %s (sig. n=%d; gray n=%d); range %.2e to %.2e",
        IND_EN[ind], nsig, 155 - nsig,
        min(sg$local_baseline_mean_mgwr), max(sg$local_baseline_mean_mgwr)
      ))
  } else {
    p <- p +
      labs(subtitle = sprintf(
        "MGWR baseline-mean coefficient — %s (sig. n=0; gray n=155); no significant local coefficient",
        IND_EN[ind]
      )) +
      annotate("text", x = mean(MAP_X), y = mean(MAP_Y) - 0.10 * diff(MAP_Y),
               label = "No locally significant coefficient (all |t| ≤ 1.96)",
               family = FONT, size = 2.8, colour = "#333333")
  }

  p <- p +
    labs(title = paste0("(", letters4[j], ") ", IND_CN[ind], "（", ind, "）"))
  p <- add_scalebar(p) |> add_inset()
  plots[[j]] <- p
}

p <- wrap_plots(plots, ncol = 2)
save_png(p, "step3_mgwr/fig_mgwr_4in1.png", width = 14.2, height = 15.6, dpi = 200)
