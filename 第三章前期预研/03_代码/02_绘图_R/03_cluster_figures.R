# Figures 3, 8, 9: frequency structure, dynamic-type map/PCA, profiles/anomalies.
source("第三章前期预研/03_代码/02_绘图_R/00_common.R")

rm <- read_m2("rates_monthly.csv", col_types = cols(date = col_date())) |> mutate(date = as.Date(date))
lake <- read_m2("lake_dynamic_clusters.csv") |>
  mutate(cluster_name = factor(cluster_name, levels = CL3_ORDER))

# ---------------- Figure 3: FFT band shares and mean power spectra ----------------
bands <- read_m2("fft_band_summary.csv") |>
  mutate(indicator = factor(indicator, levels = INDS),
         band = factor(band, levels = c("lf_share", "mid_share", "hf_share"),
                       labels = c("低频 >18 月", "中频 6–18 月", "高频 2–6 月")))
band_order <- c("高频 2–6 月", "中频 6–18 月", "低频 >18 月")
band_cols <- c("高频 2–6 月" = "#0072B2", "中频 6–18 月" = "#56B4E9", "低频 >18 月" = "#B7D4EA")
bands <- bands |> mutate(band = factor(as.character(band), levels = band_order)) |>
  arrange(indicator, band) |>
  group_by(indicator) |>
  mutate(ymin = cumsum(mean) - mean, ymax = cumsum(mean),
         ypos = (ymin + ymax) / 2, lab = sprintf("%.0f%%", 100 * mean)) |>
  ungroup()

p_a <- ggplot(bands, aes(x = as.numeric(indicator))) +
  geom_rect(aes(xmin = as.numeric(indicator) - 0.31, xmax = as.numeric(indicator) + 0.31,
                ymin = ymin, ymax = ymax, fill = band), colour = "white", linewidth = 0.35) +
  geom_text(data = bands |> filter(mean >= 0.045),
            aes(x = as.numeric(indicator), y = ypos, label = lab,
                colour = band == "高频 2–6 月"), size = 3.0, family = FONT, show.legend = FALSE) +
  scale_fill_manual(values = band_cols, breaks = band_order) +
  scale_colour_manual(values = c("TRUE" = "white", "FALSE" = "#1F2937")) +
  scale_x_continuous(breaks = 1:4, labels = INDS, limits = c(0.5, 4.5), expand = c(0, 0)) +
  scale_y_continuous(labels = scales::percent_format(accuracy = 1), limits = c(0, 1.02),
                     breaks = seq(0, 1, 0.25), expand = expansion(mult = c(0, 0.015))) +
  labs(title = "(a) 频段功率构成", x = NULL, y = "平均功率占比") +
  theme(panel.grid.major.x = element_blank(),
        plot.title = ggtext::element_markdown(face = "bold", size = 13.5),
        legend.position = "bottom", legend.title = element_blank(),
        legend.text = element_text(size = 8.4), legend.key.size = unit(4, "mm")) +
  guides(fill = guide_legend(nrow = 1, byrow = TRUE))

# Per-lake normalized spectra, reproducing the pre-study Hann-windowed FFT.
mean_spectrum <- function(ind) {
  pieces <- list()
  for (site_name in unique(rm$Site)) {
    v <- rm |> filter(Site == site_name, indicator == ind) |> arrange(date) |> pull(rate)
    if (length(v) < 20) next
    vc <- v - mean(v)
    w <- 0.5 - 0.5 * cos(2 * pi * (0:(length(v) - 1)) / (length(v) - 1))
    n <- length(v)
    spec <- Mod(stats::fft(vc * w))[1:(floor(n / 2) + 1)]^2
    p <- spec[-1]
    pieces[[length(pieces) + 1]] <- data.frame(indicator = ind,
                                               period = n / (1:floor(n / 2)),
                                               share = p / sum(p))
  }
  bind_rows(pieces)
}

spec <- bind_rows(lapply(INDS, mean_spectrum))
spec_mean <- spec |>
  group_by(indicator, period) |>
  summarise(mean = mean(share), lo = quantile(share, .25), hi = quantile(share, .75),
            .groups = "drop") |>
  filter(period >= 2 & period <= 48) |>
  mutate(indicator = factor(indicator, levels = INDS))

p_b <- ggplot(spec_mean, aes(period, mean, colour = indicator, fill = indicator)) +
  annotate("rect", xmin = 2, xmax = 6, ymin = -Inf, ymax = Inf, fill = "#0072B2", alpha = 0.035) +
  annotate("rect", xmin = 6, xmax = 18, ymin = -Inf, ymax = Inf, fill = "#56B4E9", alpha = 0.055) +
  geom_ribbon(aes(ymin = lo, ymax = hi), alpha = 0.09, colour = NA, show.legend = FALSE) +
  geom_line(linewidth = 0.62) +
  scale_x_log10(breaks = c(2, 3, 6, 12, 24, 48), labels = c("2", "3", "6", "12", "24", "48")) +
  coord_cartesian(xlim = c(1.9, 50)) +
  scale_colour_manual(values = IND_COL, labels = IND_CN[INDS]) +
  scale_fill_manual(values = IND_COL, labels = IND_CN[INDS]) +
  labs(title = "(b) 平均功率谱：以多尺度周期成分为主",
       x = "周期（月）", y = "归一化功率（均值）") +
  theme(panel.grid.minor.x = element_blank(),
        plot.title = ggtext::element_markdown(face = "bold", size = 13.5),
        legend.position = "top", legend.title = element_blank(),
        legend.text = element_text(size = 8.4), legend.key.width = unit(9, "mm")) +
  guides(fill = "none")

p <- (p_a | p_b) + plot_layout(widths = c(0.85, 1.15)) +
  plot_annotation(
    title = "月际变化速率的频域结构",
    theme = theme(plot.title = ggtext::element_markdown(face = "bold", size = 15, colour = "#111827"))
  )
save_png(p, "fig03_fft_structure.png", width = 13.4, height = 5.4, dpi = 220)

# ---------------- Figure 8: national map with cartographic elements + PCA ----------------
lake <- lake |> mutate(cluster_name = factor(cluster_name, levels = CL3_ORDER))
cl_counts <- lake |> count(cluster_name)
cl_labels <- setNames(sprintf("%s（n=%d）", cl_counts$cluster_name, cl_counts$n), cl_counts$cluster_name)
iso_n <- sum(lake$iso_flag)

pmap <- base_china(label_size = 4.0) +
  geom_sf(data = pts_sf(lake), aes(fill = cluster_name), shape = 21,
          size = 2.7, colour = "white", stroke = 0.30) +
  geom_sf(data = pts_sf(lake |> filter(iso_flag)), shape = 21, fill = NA,
          colour = "#111827", size = 3.3, stroke = 0.8, show.legend = FALSE) +
  scale_fill_manual(values = CL3_COL, breaks = CL3_ORDER, labels = cl_labels[CL3_ORDER], name = NULL) +
  guides(fill = guide_legend(nrow = 2, byrow = TRUE,
                             override.aes = list(shape = 21, size = 4.3, colour = "white", stroke = 0.25))) +
  labs(title = "(a) 动态类型的空间分布",
       subtitle = sprintf("155 个监测点位（75 个湖泊）；黑圈为孤立森林异常监测点位（n=%d）", iso_n)) +
  theme_map +
  theme(legend.position = "bottom", legend.text = element_text(size = 8.2),
        legend.key.height = unit(0.34, "cm"), legend.key.width = unit(0.40, "cm"),
        plot.title = ggtext::element_markdown(face = "bold", size = 12.5, colour = "#111827"),
        plot.subtitle = element_text(size = 8.7, colour = "#6B7280"),
        plot.margin = margin(5, 5, 3, 5))
pmap <- finalize_map(pmap)
pmap <- pmap + ggspatial::annotation_north_arrow(
  location = "tr", which_north = "true",
  pad_x = unit(0.40, "cm"), pad_y = unit(0.45, "cm"),
  style = ggspatial::north_arrow_minimal(fill = "#334155", line_col = "#334155",
                                         text_family = FONT, text_size = 7),
  height = unit(0.95, "cm"), width = unit(0.95, "cm")
)
pmap <- add_scalebar(pmap, text_size = 6.5)
pmap <- add_inset(pmap)

centres <- lake |> group_by(cluster_name) |>
  summarise(PC1 = mean(PC1), PC2 = mean(PC2), .groups = "drop")

p_pca <- ggplot(lake, aes(PC1, PC2, colour = cluster_name)) +
  geom_hline(yintercept = 0, colour = "#9AA6B5", linewidth = 0.30, linetype = "dashed") +
  geom_vline(xintercept = 0, colour = "#9AA6B5", linewidth = 0.30, linetype = "dashed") +
  geom_point(size = 1.85, alpha = 0.82) +
  geom_point(data = centres, shape = 8, size = 4.4, show.legend = FALSE) +
  ggrepel::geom_text_repel(data = centres, aes(label = cluster_name), size = 3.05,
                           family = FONT, fontface = "bold", seed = 42,
                           box.padding = 0.28, point.padding = 0.25, min.segment.length = 0,
                           show.legend = FALSE) +
  scale_colour_manual(values = CL3_COL, breaks = CL3_ORDER, labels = cl_labels[CL3_ORDER], name = NULL) +
  labs(title = "(b) 动态特征空间的 PCA 排序", x = "PC1（57.9%）", y = "PC2（17.7%）") +
  theme(legend.position = c(0.985, 0.985), legend.justification = c(1, 1),
        legend.title = element_blank(), legend.text = element_text(size = 8.2),
        legend.background = element_rect(fill = alpha("white", 0.88), colour = NA),
        legend.key.height = unit(0.34, "cm"), legend.key.width = unit(0.40, "cm"),
        plot.title = ggtext::element_markdown(face = "bold", size = 12.5),
        panel.grid.major.x = element_line(colour = "#F0F3F6", linewidth = 0.18))

p <- (pmap | p_pca) + plot_layout(widths = c(1.12, 1)) +
  plot_annotation(
    title = "155 个监测点位（75 个湖泊）的动态变化类型：空间分布与特征空间",
    theme = theme(plot.title = ggtext::element_markdown(face = "bold", size = 15, colour = "#111827"))
  )
save_png(p, "fig08_dynamic_type_map_pca.png", width = 14.2, height = 8.8, dpi = 220)

# ---------------- Figure 9: standardized profile heatmap + anomaly scores ----------------
feat_order <- c("monthly_std", "monthly_kurtosis", "monthly_p95_abs",
                "annual_std", "annual_mean_abs", "hf_share", "spectral_entropy")
feat_label <- c(monthly_std = "月际波动 SD", monthly_kurtosis = "月际峰度",
                monthly_p95_abs = "月际极值 P95|Δ|", annual_std = "年际波动 SD",
                annual_mean_abs = "年际趋势强度 |均值|", hf_share = "高频功率占比",
                spectral_entropy = "谱熵")
cp <- read_m2("cluster_profiles.csv") |>
  mutate(cluster_name = factor(cluster_name, levels = CL3_ORDER)) |>
  arrange(cluster_name)
cp$cluster_axis <- factor(sprintf("%s\n(n=%d)", cp$cluster_name, cp$n),
                          levels = sprintf("%s\n(n=%d)", cp$cluster_name, cp$n))
prof <- cp |>
  pivot_longer(all_of(feat_order), names_to = "feature", values_to = "z") |>
  mutate(feature = factor(feat_label[feature], levels = rev(feat_label[feat_order])))

p_profile <- ggplot(prof, aes(cluster_axis, feature, fill = z)) +
  geom_tile(colour = "white", linewidth = 0.60) +
  geom_text(aes(label = sprintf("%+.2f", z), colour = abs(z) > 0.65),
            size = 3.05, family = FONT, show.legend = FALSE) +
  scale_fill_gradient2(low = "#2166AC", mid = "#F7FBFF", high = "#B2182B",
                       midpoint = 0, limits = c(-1, 1), name = "标准化均值（z）") +
  scale_colour_manual(values = c("FALSE" = "#111827", "TRUE" = "white")) +
  labs(title = "(a) 聚类中心的标准化特征均值", x = NULL, y = NULL) +
  theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank(),
        axis.text.x = element_text(size = 8.4),
        axis.text.y = element_text(size = 8.6),
        plot.title = ggtext::element_markdown(face = "bold", size = 12.5),
        legend.position = "right", legend.title = element_text(size = 8.4),
        legend.key.height = unit(0.35, "cm"))

iso <- lake |> filter(iso_flag) |>
  arrange(desc(iso_score)) |>
  mutate(Site = factor(Site, levels = rev(Site)),
         cluster_name = factor(cluster_name, levels = CL3_ORDER))
p_iso <- ggplot(iso, aes(iso_score, Site, fill = cluster_name)) +
  geom_col(width = 0.64, alpha = 0.90) +
  geom_text(aes(label = sprintf("%.3f", iso_score)), hjust = -0.08,
            size = 2.65, family = FONT, colour = "#374151") +
  scale_fill_manual(values = CL3_COL, breaks = CL3_ORDER, labels = CL3_ORDER, name = NULL) +
  scale_x_continuous(expand = expansion(mult = c(0, 0.16))) +
  labs(title = sprintf("(b) 孤立森林判定的异常监测点位（n=%d）", nrow(iso)),
       x = "孤立森林异常评分（越大越异常）", y = NULL) +
  theme(panel.grid.major.y = element_blank(),
        axis.text.y = element_text(size = 8.3),
        plot.title = ggtext::element_markdown(face = "bold", size = 12.5),
        legend.position = "bottom", legend.text = element_text(size = 8.0),
        legend.key.size = unit(4, "mm")) +
  guides(fill = guide_legend(nrow = 2, byrow = TRUE))

p <- (p_profile | p_iso) + plot_layout(widths = c(1.0, 1.1)) +
  plot_annotation(
    title = "动态类型的速率特征轮廓与异常变化筛查",
    theme = theme(plot.title = ggtext::element_markdown(face = "bold", size = 15, colour = "#111827"))
  )
save_png(p, "fig09_dynamic_type_profiles_anomalies.png", width = 13.4, height = 6.2, dpi = 220)
