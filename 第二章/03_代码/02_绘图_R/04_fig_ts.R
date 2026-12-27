source("第二章/03_代码/02_绘图_R/01_common.R")

panel <- read_revised("standardized_long_dataset.csv",
                      col_types = cols(date = col_date())) |>
  mutate(date = as.Date(date))

letters4 <- letters[1:4]
plots <- vector("list", 4)

for (j in seq_along(INDS)) {
  ind <- INDS[j]
  q <- panel |>
    group_by(date) |>
    summarise(mean = mean(.data[[ind]], na.rm = TRUE),
              q10 = quantile(.data[[ind]], 0.10, na.rm = TRUE),
              q90 = quantile(.data[[ind]], 0.90, na.rm = TRUE),
              .groups = "drop") |>
    arrange(date) |>
    mutate(t_idx = row_number())
  fit <- lm(mean ~ t_idx, data = q)
  slope_yr <- unname(coef(fit)[2] * 12)
  q$trend <- predict(fit)

  p <- ggplot(q, aes(date, mean)) +
    geom_ribbon(aes(ymin = q10, ymax = q90), fill = IND_COL[[ind]],
                alpha = 0.20, colour = NA) +
    geom_line(aes(y = q10), colour = IND_COL[[ind]], linewidth = 0.18, alpha = 0.55) +
    geom_line(aes(y = q90), colour = IND_COL[[ind]], linewidth = 0.18, alpha = 0.55) +
    geom_line(aes(y = trend), colour = "#CB181D", linetype = "dashed",
              linewidth = 0.55) +
    geom_line(colour = IND_COL[[ind]], linewidth = 0.85) +
    scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
    labs(
      title = ind_title(ind, letters4[j]),
      subtitle = sprintf("155 个监测点位均值 · 阴影为 10–90%% 区间 · 线性趋势 %+.4f %s/年",
                         slope_yr, IND_UNIT[[ind]]),
      x = if (j > 2) "月份" else NULL,
      y = paste0(IND_CN[[ind]], "（", IND_UNIT[[ind]], "）")
    ) +
    theme(plot.subtitle = element_text(size = 9.4, colour = "#5F6B7A"))
  plots[[j]] <- p
}

p <- wrap_plots(plots, ncol = 2) + plot_layout(guides = "keep")
save_png(p, "step2_trend/fig_ts_4in1.png", width = 15, height = 10, dpi = 220)
