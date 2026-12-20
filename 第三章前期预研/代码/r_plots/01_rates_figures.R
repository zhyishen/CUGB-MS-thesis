# Figures 1-2: rate construction and monthly/annual rate distributions.
source("第三章前期预研/代码/r_plots/00_common.R")

rm <- read_m2("rates_monthly.csv", col_types = cols(date = col_date())) |> mutate(date = as.Date(date))
ra <- read_m2("rates_annual.csv", col_types = cols(date = col_date())) |> mutate(date = as.Date(date))
panel <- readr::read_csv(file.path(ROOT, "通用", "数据", "data_revised", "standardized_long_dataset.csv"),
                         show_col_types = FALSE) |> mutate(date = as.Date(date))

# ---------------- Figure 1: derivation from one normalized temperature series ----------------
lake <- "富水水库"
if (!lake %in% panel$Site) lake <- panel$Site[1]
g <- panel |> filter(Site == lake) |> arrange(date)
r1 <- rm |> filter(Site == lake, indicator == "WT") |> arrange(date)
r12 <- ra |> filter(Site == lake, indicator == "WT") |> arrange(date)

p1 <- ggplot(g, aes(date, WT_norm)) +
  geom_area(fill = IND_COL[["WT"]], alpha = 0.16, colour = NA) +
  geom_line(colour = IND_COL[["WT"]], linewidth = 0.8) +
  labs(title = sprintf("以%s水温为例：从标准化序列到两类变化速率", lake),
       subtitle = "原始序列 x（0–1 归一化）", y = "标准化水温", x = NULL) +
  theme(plot.title = ggtext::element_markdown(face = "bold", size = 15, colour = "#111827"),
        plot.subtitle = element_text(size = 9.6, colour = "#6B7280"),
        axis.text.x = element_blank(), axis.ticks.x = element_blank())

p2 <- ggplot(r1, aes(date, rate)) +
  geom_hline(yintercept = 0, colour = "#374151", linewidth = 0.32) +
  geom_segment(aes(x = date, xend = date, y = 0, yend = rate),
               colour = "#2B8CBE", linewidth = 0.46, lineend = "butt") +
  labs(subtitle = "月际变化速率  Δ₁xₜ = xₜ − xₜ₋₁（相邻月）", y = "月际速率 Δ1", x = NULL) +
  theme(plot.subtitle = element_text(size = 9.8, colour = "#1F2937"),
        axis.text.x = element_blank(), axis.ticks.x = element_blank())

r12 <- r12 |> mutate(pos = pmax(rate, 0), neg = pmin(rate, 0))
p3 <- ggplot(r12, aes(date)) +
  geom_hline(yintercept = 0, colour = "#374151", linewidth = 0.32) +
  geom_area(aes(y = pos), fill = "#D55E00", alpha = 0.22, colour = NA) +
  geom_area(aes(y = neg), fill = "#2166AC", alpha = 0.20, colour = NA) +
  geom_line(aes(y = rate), colour = "#D55E00", linewidth = 0.65) +
  labs(subtitle = "年际变化速率  Δ₁₂xₜ = xₜ − xₜ₋₁₂（同比）", y = "年际速率 Δ12", x = "年份") +
  theme(plot.subtitle = element_text(size = 9.8, colour = "#1F2937"))

date_limits <- range(panel$date)
date_scale <- scale_x_date(limits = date_limits, breaks = seq(as.Date("2016-01-01"),
                                                             as.Date("2023-01-01"), by = "1 year"),
                           date_labels = "%Y", expand = expansion(mult = c(0.006, 0.012)))
p1 <- p1 + date_scale; p2 <- p2 + date_scale; p3 <- p3 + date_scale
p <- p1 / p2 / p3 + plot_layout(ncol = 1, heights = c(1.25, 1, 1))
save_png(p, "fig01_rate_derivation.png", width = 11.5, height = 8.0, dpi = 220)

# ---------------- Figure 2: distributions of the two rate types ----------------
dist <- bind_rows(
  rm |> mutate(rate_type = "月际速率 Δ1"),
  ra |> mutate(rate_type = "年际速率 Δ12")
) |>
  mutate(rate_type = factor(rate_type, levels = c("月际速率 Δ1", "年际速率 Δ12")),
         indicator = factor(indicator, levels = INDS))
ind_names <- c(WT = "水温（WT）", DO = "溶解氧（DO）", TN = "总氮（TN）", TP = "总磷（TP）")
panel_levels <- c(paste("月际速率 Δ1 ·", ind_names), paste("年际速率 Δ12 ·", ind_names))
dist <- dist |>
  mutate(panel = factor(paste(rate_type, "·", ind_names[as.character(indicator)]),
                        levels = panel_levels))

box <- dist |>
  group_by(rate_type, indicator) |>
  summarise(q05 = quantile(rate, .05), q25 = quantile(rate, .25),
            med = median(rate), q75 = quantile(rate, .75),
            q95 = quantile(rate, .95), sd = sd(rate),
            p95 = quantile(abs(rate), .95), .groups = "drop") |>
  mutate(label = sprintf("SD = %.3f\nP95|Δ| = %.3f", sd, p95),
         panel = factor(paste(rate_type, "·", ind_names[as.character(indicator)]),
                        levels = panel_levels))

y_ranges <- dist |> group_by(rate_type, indicator) |>
  summarise(lo = min(rate), hi = max(rate), .groups = "drop") |>
  left_join(box |> select(rate_type, indicator, sd, p95),
            by = c("rate_type", "indicator")) |>
  mutate(label = sprintf("SD = %.3f\nP95|Δ| = %.3f", sd, p95),
         panel = factor(paste(rate_type, "·", ind_names[as.character(indicator)]),
                        levels = panel_levels))

p <- ggplot() +
  geom_violin(data = dist, aes(x = 0, y = rate, fill = indicator),
              width = 0.72, alpha = 0.74, colour = NA, trim = TRUE) +
  geom_errorbar(data = box, aes(x = 0, ymin = q05, ymax = q95),
                width = 0.045, linewidth = 0.32, colour = "#1F2937") +
  geom_crossbar(data = box, aes(x = 0, y = med, ymin = q25, ymax = q75),
                width = 0.12, fill = "white", colour = "#1F2937",
                linewidth = 0.32, lineend = "butt") +
  geom_hline(yintercept = 0, colour = "#6B7280", linewidth = 0.28) +
  geom_text(data = y_ranges, aes(x = -0.48, y = hi, label = label),
            hjust = 0, vjust = 1.1, size = 2.65, family = FONT, colour = "#4B5563",
            inherit.aes = FALSE) +
  facet_wrap(~panel, ncol = 4, scales = "free_y") +
  scale_fill_manual(values = IND_COL, guide = "none") +
  scale_x_continuous(limits = c(-0.50, 0.50), breaks = NULL, expand = c(0, 0)) +
  scale_y_continuous(expand = expansion(mult = c(0.06, 0.15))) +
  labs(title = sprintf("月际与年际变化速率分布（155 湖 × 4 指标）"),
       x = NULL, y = "速率（标准化值差分）") +
  theme(strip.text = element_text(face = "bold", size = 9.8),
        panel.grid.major.x = element_blank(),
        axis.text.x = element_blank(), axis.ticks.x = element_blank(),
        legend.position = "none",
        plot.title = ggtext::element_markdown(face = "bold", size = 15))

save_png(p, "fig02_rate_distributions.png", width = 15.5, height = 6.4, dpi = 220)
