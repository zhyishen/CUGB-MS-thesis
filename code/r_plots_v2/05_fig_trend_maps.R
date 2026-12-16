source("code/r_plots_v2/01_common.R")

tr <- read_revised("trend_matrix.csv") |>
  mutate(significant = as.logical(significant),
         trend = tolower(trend),
         indicator = factor(indicator, levels = INDS)) |>
  pts_sf()

letters4 <- letters[1:4]
mk_plots <- vector("list", 4)
sen_plots <- vector("list", 4)

for (j in seq_along(INDS)) {
  ind <- INDS[j]
  g <- tr |> filter(indicator == ind)
  nt <- sum(!g$significant)
  up <- sum(g$significant & g$trend == "increasing")
  down <- sum(g$significant & g$trend == "decreasing")

  # ---- Mann-Kendall: direction by fill/shape, strength by symbol size ----
  gm <- g |>
    mutate(direction = factor(
      ifelse(!significant, "不显著",
             ifelse(trend == "increasing", "显著上升", "显著下降")),
      levels = c("不显著", "显著上升", "显著下降")
    ))

  pm <- base_china(label_size = 4.0) +
    geom_sf(data = gm,
            aes(colour = direction, size = direction), shape = 16, stroke = 0,
            show.legend = (j == 1)) +
    scale_colour_manual(values = c("不显著" = "#AEB9C8",
                                   "显著上升" = TREND_COL[["increasing"]],
                                   "显著下降" = TREND_COL[["decreasing"]]),
                        drop = FALSE, name = NULL) +
    scale_size_manual(values = c("不显著" = 0.75, "显著上升" = 2.6,
                                 "显著下降" = 2.6), guide = "none") +
    guides(
      colour = guide_legend(
        override.aes = list(size = c(2.0, 3.0, 3.0), shape = 16)
      )
    ) +
    labs(title = ind_title(ind, letters4[j]),
         subtitle = sprintf("显著上升 %d 湖 · 显著下降 %d 湖 · 不显著 %d 湖",
                            up, down, nt))

  pm <- finalize_map(pm)
  pm <- add_scalebar(pm) |> add_inset()
  mk_plots[[j]] <- pm

  # ---- Sen slope: same divergence colours as MK direction ----
  lim <- max(abs(g$sen_slope), na.rm = TRUE)
  ps <- base_china(label_size = 4.0) +
    geom_sf(data = g,
            aes(fill = sen_slope, colour = significant),
            shape = 21, size = 1.0, stroke = 0.28) +
    scale_fill_gradient2(low = "#0072B2", mid = "#F7F9FC", high = "#D55E00",
                         midpoint = 0, limits = c(-lim, lim),
                         breaks = c(-lim, 0, lim),
                         labels = c(sprintf("%.2g", -lim), "0", sprintf("%.2g", lim)),
                         name = paste0("Sen 斜率（", ind, "/月）"),
                         guide = guide_colourbar(
                           barwidth = unit(2.75, "cm"), barheight = unit(0.22, "cm"),
                           title.position = "top", title.hjust = 0.5,
                           title.theme = element_text(size = 8.2),
                           label.theme = element_text(size = 7.3)
                         )) +
    scale_colour_manual(values = c("FALSE" = "#A8B3C1", "TRUE" = "#25313F"),
                        guide = "none") +
    labs(title = ind_title(ind, letters4[j]),
         subtitle = sprintf("黑边 = MK 显著（%d 湖）；蓝 = 下降，橙 = 上升",
                            up + down))

  ps <- finalize_map(ps)
  ps <- add_scalebar(ps) |> add_inset()
  sen_plots[[j]] <- ps
}

p_mk <- wrap_plots(mk_plots, ncol = 2) + plot_layout(guides = "collect") &
  theme(legend.position = "bottom")
p_sen <- wrap_plots(sen_plots, ncol = 2)

save_png(p_mk, "step2_trend/fig_mk_4in1.png", width = 14.2, height = 9.8, dpi = 200)
save_png(p_sen, "step2_trend/fig_sen_4in1.png", width = 14.2, height = 10.6, dpi = 200)
