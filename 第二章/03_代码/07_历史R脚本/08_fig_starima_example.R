source("第二章/03_代码/07_历史R脚本/01_common.R")

fit <- read_revised("starima_fitted.csv", col_types = cols(date = col_date())) |>
  mutate(date = as.Date(date))
r2 <- read_revised("starima_r2_by_lake.csv") |>
  filter(indicator == "WT") |>
  select(Site, R2_one_step)

examples <- data.frame(
  Site = c("富水水库", "里石门水库"),
  miss = c(8, 6),
  tag = c("高拟合示例", "中拟合示例"),
  stringsAsFactors = FALSE
) |>
  left_join(r2, by = "Site")

make_panel <- function(row) {
  g <- fit |> filter(indicator == "WT", Site == row$Site) |> arrange(date)
  title <- sprintf("%s：%s（R²=%.2f，修复前缺失 %d 个月）",
                   row$tag, row$Site, row$R2_one_step, row$miss)

  p <- ggplot(g, aes(date)) +
    geom_ribbon(aes(ymin = observed, ymax = fitted), fill = "#9ECAE1",
                alpha = 0.23, show.legend = FALSE) +
    geom_line(aes(y = observed, colour = "观测值"), linewidth = 0.65) +
    geom_line(aes(y = fitted, colour = "一步拟合值"), linetype = "dashed",
              linewidth = 0.55) +
    scale_colour_manual(values = c("观测值" = "#2C7FB8", "一步拟合值" = "#CB181D")) +
    scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
    labs(title = title, y = "水温（归一化）", x = NULL) +
    theme(
      plot.title = element_text(size = 11, face = "bold"),
      axis.text.x = element_blank(),
      legend.position = c(0.012, 0.98), legend.justification = c(0, 1),
      legend.background = element_rect(fill = alpha("white", 0.85), colour = NA),
      legend.title = element_blank(), legend.text = element_text(size = 8),
      legend.key.width = unit(0.45, "cm"), legend.key.height = unit(0.3, "cm")
    )

  r <- ggplot(g, aes(date)) +
    geom_ribbon(aes(ymin = 0, ymax = residual), fill = "#A6A6A6", alpha = 0.95) +
    geom_hline(yintercept = 0, linewidth = 0.25) +
    scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
    labs(y = "残差", x = "年份") +
    theme(
      legend.position = "none",
      axis.title = element_text(size = 9),
      axis.text = element_text(size = 8.5)
    )

  list(fit = p, res = r)
}

panels <- lapply(seq_len(nrow(examples)), function(i) make_panel(examples[i, ]))

p <- (panels[[1]]$fit | panels[[2]]$fit) /
  (panels[[1]]$res | panels[[2]]$res) +
  plot_layout(heights = c(2.6, 1)) +
  plot_annotation(title = "STAR(1) 模型逐湖一步拟合示例（水温，归一化）",
                  theme = theme(
                    plot.title = element_text(face = "bold", size = 15,
                                              family = FONT, hjust = 0.5)
                  ))

save_png(p, "step4_starima/fig_starima_example.png",
         width = 15, height = 6.6, dpi = 220)
