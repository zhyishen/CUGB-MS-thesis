source("第二章/03_代码/07_历史R脚本/01_common.R")

miss <- readr::read_csv(file.path(R_IN, "missing_by_lake.csv"), show_col_types = FALSE)
miss_long <- miss |>
  pivot_longer(-Site, names_to = "indicator", names_pattern = "(WT|DO|TN|TP)_missing",
               values_to = "missing") |>
  mutate(indicator = factor(indicator, levels = INDS))

pa <- ggplot(miss_long, aes(missing, fill = indicator)) +
  geom_histogram(position = "identity", alpha = 0.52, boundary = 0, binwidth = 4,
                 colour = NA) +
  scale_fill_manual(values = IND_COL, labels = IND_EN[INDS]) +
  scale_x_continuous(limits = c(0, 96), breaks = seq(0, 96, 20)) +
  labs(title = "(a) Missing values before repair (372 lakes)",
       x = "Missing months per lake (of 96)", y = "Number of lakes") +
  theme(
    legend.position = c(0.985, 0.97), legend.justification = c(1, 1),
    legend.background = element_rect(fill = alpha("white", 0.85), colour = NA),
    legend.title = element_blank(), legend.text = element_text(size = 8.2),
    legend.key.height = unit(0.35, "cm"), legend.margin = margin(2, 3, 2, 3)
  )

dates <- seq(as.Date("2016-01-01"), as.Date("2023-12-01"), by = "month")
denom <- readr::read_csv(file.path(R_IN, "observed_cells_by_date.csv"),
                         show_col_types = FALSE) |>
  mutate(date = as.Date(date))
ol <- read_revised("outliers_log.csv") |>
  mutate(date = as.Date(date))

grid <- expand_grid(date = dates, indicator = INDS)
counts_ind <- ol |> count(date, indicator)
line_ind <- grid |>
  left_join(counts_ind, by = c("date", "indicator")) |>
  mutate(n = replace_na(n, 0)) |>
  left_join(denom, by = "date") |>
  mutate(rate = 100 * n / n_obs, series = indicator)

pooled <- ol |> count(date) |>
  right_join(denom, by = "date") |>
  mutate(n = replace_na(n, 0), rate = 100 * n / n_obs) |>
  arrange(date) |>
  mutate(series = "All indicators (pooled)")

plot_df <- bind_rows(
  line_ind |> select(date, rate, series),
  pooled |> select(date, rate, series)
) |>
  mutate(series = factor(series,
                         levels = c(INDS, "All indicators (pooled)")))

pb <- ggplot(plot_df, aes(date, rate, colour = series, linewidth = series)) +
  geom_line() +
  scale_colour_manual(values = c(IND_COL, "All indicators (pooled)" = "black")) +
  scale_linewidth_manual(values = c(WT = 0.35, DO = 0.35, TN = 0.35, TP = 0.35,
                                    "All indicators (pooled)" = 0.85),
                         guide = "none") +
  guides(colour = guide_legend(nrow = 2, byrow = TRUE,
                               override.aes = list(linewidth = c(0.35, 0.35, 0.35, 0.35, 0.85)))) +
  scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
  scale_y_continuous(limits = c(0, NA), expand = expansion(mult = c(0, 0.05))) +
  labs(title = "(b) Monthly outlier detection rate",
       subtitle = "155-lake sample; seasonal-residual criterion",
       x = "Month", y = "Outlier rate (%)") +
  theme(legend.position = c(0.99, 0.98), legend.justification = c(1, 1),
        legend.background = element_rect(fill = alpha("white", 0.88), colour = NA),
        legend.title = element_blank(), legend.text = element_text(size = 8.0),
        legend.key.width = unit(0.55, "cm"), legend.key.height = unit(0.3, "cm"),
        legend.margin = margin(2, 3, 2, 3))

p <- pa + pb + plot_layout(widths = c(1, 1.05))
save_png(p, "step1_preprocess/fig_preprocess.png", width = 15, height = 4.8, dpi = 220)
