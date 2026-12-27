source("第二章/03_代码/02_绘图_R/01_common.R")

miss <- readr::read_csv(file.path(R_IN, "missing_by_lake.csv"), show_col_types = FALSE)
miss_long <- miss |>
  pivot_longer(-Site, names_to = "indicator", names_pattern = "(WT|DO|TN|TP)_missing",
               values_to = "missing") |>
  mutate(indicator = factor(indicator, levels = INDS))

# (a) Ridge plot: four indicators' missing-month distributions, no overplotting.
pa <- ggplot(miss_long, aes(missing, indicator, fill = indicator)) +
  geom_density_ridges(scale = 1.25, rel_min_height = 0.015, alpha = 0.88,
                      colour = "white", linewidth = 0.25,
                      quantile_lines = TRUE, quantiles = 2, show.legend = FALSE) +
  scale_fill_manual(values = IND_COL) +
  scale_x_continuous(limits = c(0, 96), breaks = seq(0, 96, 20)) +
  scale_y_discrete(expand = expansion(add = c(0.55, 1.05))) +
  labs(title = "(a) 修复前逐监测点位缺失月数", subtitle = "372 站；每座山脊为一个指标，竖线为中位数",
       x = "每监测点位缺失月数（共 96 月）", y = NULL) +
  theme(panel.grid.major.y = element_blank(),
        panel.grid.major.x = element_line(colour = "#EDF1F5", linewidth = 0.2),
        axis.text.y = element_text(size = 10.5, face = "bold"),
        plot.subtitle = element_text(size = 9.6))

# (b) Monthly outlier-detection rate (seasonal-residual criterion).
dates <- seq(as.Date("2016-01-01"), as.Date("2023-12-01"), by = "month")
denom <- readr::read_csv(file.path(R_IN, "observed_cells_by_date.csv"),
                         show_col_types = FALSE) |>
  mutate(date = as.Date(date))
ol <- read_revised("outliers_log.csv") |> mutate(date = as.Date(date))

grid <- expand_grid(date = dates, indicator = INDS)
line_ind <- grid |>
  left_join(ol |> count(date, indicator), by = c("date", "indicator")) |>
  mutate(n = replace_na(n, 0)) |>
  left_join(denom, by = "date") |>
  mutate(rate = 100 * n / n_obs, series = indicator)

pooled <- ol |> count(date) |>
  right_join(denom, by = "date") |>
  mutate(n = replace_na(n, 0), rate = 100 * n / n_obs) |>
  arrange(date) |>
  mutate(series = "全部指标合并")

plot_df <- bind_rows(line_ind |> select(date, rate, series),
                     pooled |> select(date, rate, series)) |>
  mutate(series = factor(series, levels = c(INDS, "全部指标合并")))

peak <- pooled[which.max(pooled$rate), ]

pb <- ggplot(plot_df, aes(date, rate, colour = series, linewidth = series)) +
  geom_line() +
  scale_colour_manual(values = c(IND_COL, "全部指标合并" = "#263238")) +
  scale_linewidth_manual(values = c(WT = 0.4, DO = 0.4, TN = 0.4, TP = 0.4,
                                    "全部指标合并" = 0.9), guide = "none") +
  geom_point(data = peak, aes(date, rate), inherit.aes = FALSE,
             colour = "#263238", size = 2.1) +
  annotate("text", x = peak$date, y = peak$rate + 0.65,
           label = sprintf("峰值 %.1f%%", peak$rate),
           hjust = 0.25, size = 3.1, family = FONT, colour = "#263238") +
  scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
  scale_y_continuous(limits = c(0, 7.4), breaks = seq(0, 6, 2),
                     expand = expansion(mult = c(0, 0.02))) +
  labs(title = "(b) 月异常检出率", subtitle = "155 个监测点位（75 个湖泊）；季节—趋势残差判据",
       x = "月份", y = "异常率（%）") +
  guides(colour = guide_legend(nrow = 1, byrow = TRUE,
                               override.aes = list(linewidth = c(0.4, 0.4, 0.4, 0.4, 0.9)))) +
  theme(legend.position = "bottom", legend.title = element_blank(),
        legend.text = element_text(size = 8.6),
        legend.key.width = unit(0.55, "cm"), legend.key.height = unit(0.26, "cm"))

p <- pa + pb + plot_layout(widths = c(0.92, 1.08))
save_png(p, "step1_preprocess/fig_preprocess.png", width = 15, height = 5.2, dpi = 220)
