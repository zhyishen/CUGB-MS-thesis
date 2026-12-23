source("第二章/03_代码/07_历史R脚本/01_common.R")

panel <- read_revised("standardized_long_dataset.csv",
                      col_types = cols(date = col_date())) |>
  mutate(date = as.Date(date))

letters4 <- letters[1:4]
plots <- vector("list", 4)

for (j in seq_along(INDS)) {
  ind <- INDS[j]
  q <- panel |>
    group_by(date) |>
    summarise(
      mean = mean(.data[[ind]], na.rm = TRUE),
      q10 = quantile(.data[[ind]], 0.10, na.rm = TRUE),
      q90 = quantile(.data[[ind]], 0.90, na.rm = TRUE),
      .groups = "drop"
    ) |>
    arrange(date) |>
    mutate(t_idx = row_number())

  fit <- lm(mean ~ t_idx, data = q)
  slope_yr <- unname(coef(fit)[2] * 12)
  q$trend <- predict(fit)

  p <- ggplot(q, aes(date, mean)) +
    geom_ribbon(aes(ymin = q10, ymax = q90, fill = "Inter-lake 10–90% range"),
                alpha = 0.55, colour = NA) +
    geom_line(aes(y = q10), colour = "#6BAED6", linewidth = 0.2) +
    geom_line(aes(y = q90), colour = "#6BAED6", linewidth = 0.2) +
    geom_line(aes(colour = "National mean"), linewidth = 0.65) +
    geom_line(aes(y = trend, colour = "Trend"),
              linetype = "dashed", linewidth = 0.55) +
    scale_fill_manual(values = c("Inter-lake 10–90% range" = "#9ECAE1")) +
    scale_colour_manual(values = c("National mean" = "#08519C", "Trend" = "#CB181D")) +
    scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
    labs(
      title = paste0("(", letters4[j], ") ", IND_CN[ind], "（", ind, "）"),
      subtitle = paste0("Monthly series of ", IND_EN[ind], ", 2016–2023 (155 lakes)"),
      x = "Month",
      y = paste0(IND_EN[ind], " (", IND_UNIT[ind], ")")
    ) +
    theme(
      plot.subtitle = element_text(face = "bold", size = 9.8),
      legend.position = c(0.012, 0.02),
      legend.justification = c(0, 0),
      legend.background = element_rect(fill = alpha("white", 0.82), colour = NA),
      legend.title = element_blank(),
      legend.text = element_text(size = 7.6),
      legend.key.size = unit(0.35, "cm"),
      legend.margin = margin(1, 2, 1, 2)
    )

  # Rebuild the legend labels so the trend slope is shown in the legend.
  p <- p +
    scale_colour_manual(
      values = c("National mean" = "#08519C", "Trend" = "#CB181D"),
      labels = c("National mean",
                 sprintf("Trend %+.4f %s/yr", slope_yr, IND_UNIT[ind]))
    )

  plots[[j]] <- p
}

p <- wrap_plots(plots, ncol = 2) +
  plot_layout(guides = "keep")

save_png(p, "step2_trend/fig_ts_4in1.png", width = 15, height = 10, dpi = 220)
