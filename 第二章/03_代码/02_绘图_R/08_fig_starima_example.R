source("第二章/03_代码/02_绘图_R/01_common.R")

fit <- read_revised("starima_fitted.csv", col_types = cols(date = col_date())) |>
  mutate(date = as.Date(date))
r2 <- read_revised("starima_r2_by_lake.csv") |>
  filter(indicator == "WT") |>
  select(Site, R2_one_step)

examples <- data.frame(
  Site = c("富水水库", "里石门水库"),
  miss = c(8, 6),
  tag = c("高拟合示例", "相对较低拟合示例"),
  stringsAsFactors = FALSE
) |>
  left_join(r2, by = "Site")

make_panel <- function(row) {
  g <- fit |> filter(indicator == "WT", Site == row$Site) |> arrange(date)

  top <- ggplot(g, aes(date)) +
    geom_ribbon(aes(ymin = observed, ymax = fitted), fill = "#9CC9D9",
                alpha = 0.20, show.legend = FALSE) +
    geom_line(aes(y = observed, colour = "观测值"), linewidth = 0.72) +
    geom_point(aes(y = observed, colour = "观测值"), size = 0.55, alpha = 0.75) +
    geom_line(aes(y = fitted, colour = "一步拟合值"), linetype = "dashed",
              linewidth = 0.55) +
    scale_colour_manual(values = c("观测值" = "#0072B2", "一步拟合值" = "#D55E00")) +
    scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
    labs(title = sprintf("%s · %s", row$tag, row$Site),
         subtitle = sprintf("R² = %.2f · 修复前缺失 %d 个月", row$R2_one_step, row$miss),
         y = "水温（归一化）", x = NULL) +
    theme(plot.title = ggtext::element_markdown(size = 11.5, face = "bold"),
          plot.subtitle = element_text(size = 9.2),
          axis.text.x = element_blank())

  res <- ggplot(g, aes(date)) +
    geom_ribbon(aes(ymin = 0, ymax = residual), fill = "#AEB8C4", alpha = 0.78) +
    geom_hline(yintercept = 0, colour = "#374151", linewidth = 0.26) +
    scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
    labs(y = "残差", x = "年份") +
    theme(plot.margin = margin(0, 10, 6, 8))

  list(top = top, res = res)
}

panels <- lapply(seq_len(nrow(examples)), function(i) make_panel(examples[i, ]))

p <- (panels[[1]]$top | panels[[2]]$top) /
  (panels[[1]]$res | panels[[2]]$res) +
  plot_layout(heights = c(2.6, 1), guides = "collect") +
  plot_annotation(
    title = "含月份与湖泊固定效应的 STAR(1) 逐湖一步拟合示例（水温，归一化）",
    theme = theme(plot.title = ggtext::element_markdown(family = FONT, face = "bold",
                                                         size = 15, hjust = 0.5))
  ) &
  theme(legend.position = "bottom", legend.title = element_blank())

save_png(p, "step4_starima/fig_starima_example.png",
         width = 15, height = 6.6, dpi = 220)
