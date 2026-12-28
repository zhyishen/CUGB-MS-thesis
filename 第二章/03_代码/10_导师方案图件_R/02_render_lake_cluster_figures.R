source("第二章/03_代码/02_绘图_R/01_common.R")

# Lake-level exploratory clustering (75 candidate waterbodies, A scheme).
# Each dot in the feature panels is one lake; station counts only size map
# symbols and do not change cluster weights.
SCI <- file.path(ROOT, "第二章", "02_数据", "导师方案重算")
out_dir <- "导师方案_20261227"

cr <- readr::read_csv(file.path(SCI, "cluster_lake_results.csv"), show_col_types = FALSE) |>
  mutate(cluster_name = factor(cluster_label, levels = c("低波动组", "高波动组")))
cf <- readr::read_csv(file.path(SCI, "cluster_lake_features.csv"), show_col_types = FALSE) |>
  mutate(cluster_name = factor(cluster_label, levels = c("低波动组", "高波动组")))
panel <- readr::read_csv(
  file.path(SCI, "cluster_lake_monthly.csv"),
  show_col_types = FALSE,
  col_types = readr::cols(date = readr::col_date())
)
ks <- readr::read_csv(file.path(SCI, "cluster_lake_k_selection.csv"), show_col_types = FALSE)
sil <- ks$silhouette_score[ks$k == 2][1]
n_low <- sum(cr$cluster_name == "低波动组")
n_high <- sum(cr$cluster_name == "高波动组")

# ---------------- Map + distribution comparison -----------------------------
map <- base_china(label_size = 4.6) +
  geom_sf(
    data = pts_sf(cr),
    aes(fill = cluster_name, size = n_sites),
    shape = 21, colour = "white", stroke = 0.34, alpha = 0.93
  ) +
  scale_fill_manual(values = CL_COL, name = "聚类") +
  scale_size_area(
    max_size = 6.2, breaks = c(1, 5, 10, 17),
    name = "湖内站点数"
  ) +
  guides(
    fill = guide_legend(
      override.aes = list(shape = 21, size = 4.4, colour = "white", stroke = 0.34)
    ),
    size = guide_legend(
      override.aes = list(fill = "#8A98AA", colour = "white", shape = 21)
    )
  ) +
  labs(
    title = "湖泊等权的探索性低/高波动分组",
    subtitle = sprintf(
      "75 个水体 · k = 2 · 轮廓系数 %.3f；点面积表示湖内站点数，不改变湖泊权重",
      sil
    )
  )
map <- finalize_map(map)
map <- add_scalebar(map) |> add_inset()

feature_cols <- c("WT_diff_std", "DO_diff_std", "TN_diff_std", "TP_diff_std")
feature_labels <- c(
  "WT 月际差分 SD", "DO 月际差分 SD",
  "TN 月际差分 SD", "TP 月际差分 SD"
)
fl <- cf |>
  select(waterbody_id, cluster_name, all_of(feature_cols)) |>
  pivot_longer(all_of(feature_cols), names_to = "feature", values_to = "value") |>
  mutate(feature = factor(feature, levels = feature_cols, labels = feature_labels))

bp <- ggplot(fl, aes(cluster_name, value, fill = cluster_name, colour = cluster_name)) +
  geom_jitter(width = 0.075, size = 0.52, alpha = 0.35, show.legend = FALSE) +
  geom_violin(width = 0.72, trim = TRUE, alpha = 0.35, colour = NA, show.legend = FALSE) +
  geom_boxplot(
    width = 0.17, outlier.shape = NA, fill = "white",
    colour = "#26313F", linewidth = 0.28, show.legend = FALSE
  ) +
  facet_wrap(~feature, ncol = 2, scales = "free_y") +
  scale_fill_manual(values = CL_COL) +
  scale_colour_manual(values = CL_COL) +
  labs(
    title = "湖泊层级月际波动特征",
    subtitle = "每个点 = 1 个湖泊；归一化湖泊月序列的一阶差分标准差",
    x = NULL, y = NULL
  ) +
  theme(
    panel.grid.major.x = element_blank(),
    axis.text.x = element_text(size = 8.8),
    plot.title = ggtext::element_markdown(size = 12.5),
    plot.subtitle = element_text(size = 9.0)
  )

p_mapbox <- map + bp + plot_layout(widths = c(1.55, 1))
save_png(
  p_mapbox, file.path(out_dir, "fig_lake_cluster_map.png"),
  width = 18.5, height = 11.5, dpi = 220
)

# ---------------- Lake monthly series ---------------------------------------
pd <- panel |>
  filter(!is.na(value_norm)) |>
  mutate(
    indicator = factor(indicator, levels = INDS),
    cluster_name = factor(cluster_label, levels = c("低波动组", "高波动组"))
  )
ind_lab <- setNames(paste0(IND_CN[INDS], "（", INDS, "）"), INDS)
cluster_lab <- setNames(c("低波动组", "高波动组"), c("低波动组", "高波动组"))

series <- pd |>
  group_by(indicator, cluster_name, date) |>
  summarise(mean = mean(value_norm), .groups = "drop")

p_series <- ggplot(pd, aes(date, value_norm, group = waterbody_id)) +
  geom_line(colour = "#9FB0C3", linewidth = 0.13, alpha = 0.27) +
  geom_line(
    data = series, aes(date, mean, group = 1), inherit.aes = FALSE,
    colour = "#111827", linewidth = 0.62
  ) +
  facet_grid(
    indicator ~ cluster_name, scales = "free_y",
    labeller = labeller(indicator = ind_lab, cluster_name = cluster_lab)
  ) +
  scale_x_date(date_breaks = "2 years", date_labels = "%Y") +
  labs(
    title = "湖泊层级探索性低/高波动组的逐月水质序列",
    subtitle = "细线：组内各湖泊归一化序列；黑线：组内湖泊等权均值；按指标分行",
    x = "年份", y = "归一化值"
  ) +
  theme(
    panel.grid.major.x = element_line(colour = "#F0F3F6", linewidth = 0.18),
    strip.text = element_text(hjust = 0, face = "bold", size = 9.5),
    legend.position = "none"
  )
save_png(
  p_series, file.path(out_dir, "fig_lake_cluster_series.png"),
  width = 11.5, height = 10.8, dpi = 220
)

# ---------------- Seasonal climatology --------------------------------------
seas <- pd |>
  group_by(waterbody_id, Month, indicator, cluster_name) |>
  summarise(value = mean(value_norm), .groups = "drop") |>
  group_by(Month, indicator, cluster_name) |>
  summarise(mean = mean(value), sd = sd(value), .groups = "drop")

p_seasonal <- ggplot(seas, aes(Month, mean, colour = cluster_name, fill = cluster_name)) +
  geom_ribbon(aes(ymin = mean - sd, ymax = mean + sd), alpha = 0.15, colour = NA) +
  geom_line(linewidth = 0.75) +
  geom_point(size = 0.85) +
  facet_grid(
    indicator ~ cluster_name, scales = "free_y",
    labeller = labeller(indicator = ind_lab, cluster_name = cluster_lab)
  ) +
  scale_colour_manual(values = CL_COL, name = NULL) +
  scale_fill_manual(values = CL_COL, name = NULL) +
  scale_x_continuous(breaks = seq(2, 12, 2)) +
  labs(
    title = "湖泊层级探索性低/高波动组的季节气候态",
    subtitle = "组内湖泊逐月均值 ± 1 SD；按指标分行",
    x = "月份", y = "归一化值"
  ) +
  theme(
    panel.grid.major.x = element_line(colour = "#F0F3F6", linewidth = 0.18),
    strip.text = element_text(hjust = 0, face = "bold", size = 9.5),
    legend.position = "none"
  )
save_png(
  p_seasonal, file.path(out_dir, "fig_lake_cluster_seasonal.png"),
  width = 11.5, height = 9.2, dpi = 220
)

# ---------------- Feature-space scatter -------------------------------------
means <- cf |>
  group_by(cluster_name) |>
  summarise(
    WT_diff_std = mean(WT_diff_std),
    TP_diff_std = mean(TP_diff_std), .groups = "drop"
  )

p_scatter <- ggplot(
  cf, aes(WT_diff_std, TP_diff_std, colour = cluster_name, fill = cluster_name)
) +
  geom_point(shape = 21, size = 2.15, colour = "white", stroke = 0.32, alpha = 0.88) +
  stat_ellipse(level = 0.80, linewidth = 0.45, linetype = "dashed", show.legend = FALSE) +
  geom_point(
    data = means, shape = 8, size = 4.6, colour = "#1F2937",
    inherit.aes = FALSE, aes(x = WT_diff_std, y = TP_diff_std)
  ) +
  scale_fill_manual(values = CL_COL, name = NULL) +
  scale_colour_manual(values = CL_COL, name = NULL) +
  guides(fill = guide_legend(override.aes = list(size = 3.0, alpha = 1))) +
  labs(
    title = "湖泊层级探索性二分组在波动特征空间中的位置",
    x = "水温月际差分标准差（归一化）",
    y = "总磷月际差分标准差（归一化）",
    caption = sprintf(
      "75 个湖泊 · k = 2 · 轮廓系数 %.3f · 黑色星号为组均值 · 虚线为 80%% 数据椭圆",
      sil
    )
  ) +
  theme(
    legend.position = "bottom",
    plot.caption = element_text(hjust = 1, size = 9.2, colour = "#6B7280")
  )
save_png(
  p_scatter, file.path(out_dir, "fig_lake_cluster_scatter.png"),
  width = 8.2, height = 6.6, dpi = 220
)

message("lake-level cluster figures rendered")
