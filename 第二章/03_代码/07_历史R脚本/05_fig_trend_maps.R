source("第二章/03_代码/07_历史R脚本/01_common.R")

tr <- read_revised("trend_matrix.csv") |>
  mutate(significant = as.logical(significant),
         indicator = factor(indicator, levels = INDS),
         trend = tolower(trend)) |>
  pts_sf()

z_levels <- c("1.96–2.58", "2.58–3.29", "≥3.29")
z_values <- c("1.96–2.58" = 1.55, "2.58–3.29" = 2.3, "≥3.29" = 3.1)

mk_plots <- vector("list", 4)
sen_plots <- vector("list", 4)
letters4 <- letters[1:4]

for (j in seq_along(INDS)) {
  ind <- INDS[j]
  g <- tr |> filter(indicator == ind)
  nt <- sum(!g$significant)
  up <- sum(g$significant & g$trend == "increasing")
  down <- sum(g$significant & g$trend == "decreasing")

  sig <- g |>
    filter(significant) |>
    mutate(
      zbin = cut(abs(MK_Z), breaks = c(1.96, 2.58, 3.29, Inf),
                 right = FALSE, labels = z_levels),
      direction = factor(ifelse(trend == "increasing", "increasing", "decreasing"),
                         levels = c("increasing", "decreasing"))
    )

  p <- base_china() +
    geom_sf(data = g |> filter(!significant), colour = "#CFCFCF",
            size = 0.55, stroke = 0, show.legend = FALSE) +
    geom_sf(data = sig |> filter(direction == "increasing"),
            aes(size = zbin), shape = 24, fill = "#D7301F",
            colour = "#7A1A0F", stroke = 0.25) +
    geom_sf(data = sig |> filter(direction == "decreasing"),
            aes(size = zbin), shape = 25, fill = "#2166AC",
            colour = "#08306B", stroke = 0.25) +
    scale_size_manual(values = z_values, drop = FALSE,
                      name = "|Z| significance",
                      labels = c("1.96–2.58 (P<0.05)",
                                 "2.58–3.29 (P<0.01)",
                                 "≥3.29 (P<0.001)")) +
    guides(size = guide_legend(
      override.aes = list(shape = 17, fill = "#6F6F6F", colour = "#6F6F6F")
    )) +
    labs(
      title = paste0("(", letters4[j], ") ", IND_CN[ind], "（", ind, "）"),
      subtitle = paste0(
        "Mann-Kendall trend of ", IND_EN[ind],
        " | no trend: ", nt, "; up: ", up, "; down: ", down
      )
    )
  p <- add_scalebar(p) |> add_inset()
  mk_plots[[j]] <- p

  lim <- max(abs(g$sen_slope), na.rm = TRUE)
  ps <- base_china() +
    geom_sf(data = g, aes(fill = sen_slope, colour = significant),
            shape = 21, size = 0.95, stroke = 0.3) +
    scale_fill_gradient2(low = "#2166AC", mid = "#F7F7F7", high = "#B2182B",
                         midpoint = 0, limits = c(-lim, lim),
                         breaks = c(-lim, 0, lim),
                         labels = c(sprintf("%.2g", -lim), "0", sprintf("%.2g", lim)),
                         name = paste0("Sen slope (", ind, "/month)"),
                         guide = guide_colourbar(
                           barwidth = unit(3.0, "cm"), barheight = unit(0.22, "cm"),
                           title.position = "top", title.hjust = 0.5,
                           title.theme = element_text(size = 8),
                           label.theme = element_text(size = 7)
                         )) +
    scale_colour_manual(values = c("FALSE" = "#BBBBBB", "TRUE" = "#222222"),
                        guide = "none") +
    labs(
      title = paste0("(", letters4[j], ") ", IND_CN[ind], "（", ind, "）"),
      subtitle = paste0(
        "Sen's slope with MK significance of ", IND_EN[ind],
        " | significant: ", up + down, " (black outline; P<0.05)"
      )
    )
  ps <- add_scalebar(ps) |> add_inset()
  sen_plots[[j]] <- ps
}

p_mk <- wrap_plots(mk_plots, ncol = 2) + plot_layout(guides = "collect")
p_sen <- wrap_plots(sen_plots, ncol = 2) + plot_layout(guides = "collect")

save_png(p_mk, "step2_trend/fig_mk_4in1.png", width = 14.2, height = 15.6, dpi = 200)
save_png(p_sen, "step2_trend/fig_sen_4in1.png", width = 14.2, height = 15.6, dpi = 200)
