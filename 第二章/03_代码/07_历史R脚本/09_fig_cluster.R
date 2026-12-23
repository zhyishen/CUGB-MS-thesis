source("第二章/03_代码/07_历史R脚本/01_common.R")

cr <- read_revised("cluster_results.csv")
cf <- read_revised("cluster_features.csv")
panel <- read_revised("standardized_long_dataset.csv",
                      col_types = cols(date = col_date())) |>
  mutate(date = as.Date(date))
ks <- read_revised("cluster_k_selection.csv")
sil <- ks$silhouette_score[ks$k == 2][1]

cr <- cr |>
  mutate(cluster_name = factor(CL_NAME[as.character(cluster)],
                               levels = c("平稳型", "高波动型")))
m <- cf |>
  inner_join(cr |> select(Site, cluster, cluster_name), by = "Site")

# ---------------- Fig 2.10: map + boxplots ---------------------------------
map <- base_china() +
  geom_sf(data = pts_sf(cr), aes(colour = cluster_name), size = 0.95, stroke = 0) +
  scale_colour_manual(values = CL_COL) +
  guides(colour = guide_legend(override.aes = list(size = 3))) +
  labs(title = "两类湖泊的空间分布")
map <- add_scalebar(map) |> add_inset()

feature_cols <- c("WT_annual_amp", "DO_diff_std", "TN_diff_std", "TP_resid_std")
feature_labels <- c("水温年振幅", "DO 月际波动", "TN 月际波动", "TP 波动强度")
fl <- m |>
  pivot_longer(all_of(feature_cols), names_to = "feature", values_to = "value") |>
  mutate(feature = factor(feature, levels = feature_cols, labels = feature_labels))

bp <- ggplot(fl, aes(cluster_name, value, fill = cluster_name)) +
  geom_boxplot(outlier.shape = NA, width = 0.55, linewidth = 0.28) +
  facet_wrap(~feature, ncol = 2, scales = "free_y") +
  scale_fill_manual(values = CL_COL) +
  labs(title = "两类湖泊的特征对比（箱线图，剔除离群点）", x = NULL, y = NULL) +
  theme(legend.position = "none",
        strip.text = element_text(size = 10),
        axis.text.x = element_text(size = 9),
        plot.title = element_text(size = 12))

p_mapbox <- map + bp + plot_layout(widths = c(1.65, 1))
save_png(p_mapbox, "step5_cluster/fig_cluster_mapbox.png",
         width = 18.5, height = 11.5, dpi = 220)

# ---------------- Shared cluster long data --------------------------------
pd <- panel |>
  inner_join(cr |> select(Site, cluster_name), by = "Site") |>
  pivot_longer(all_of(paste0(INDS, "_norm")), names_to = "indicator",
               names_pattern = "(WT|DO|TN|TP)_norm", values_to = "value") |>
  mutate(indicator = factor(indicator, levels = INDS),
         cluster_name = factor(cluster_name, levels = c("平稳型", "高波动型")))

# ---------------- Fig 2.11: monthly series by cluster ----------------------
mean_series <- pd |>
  group_by(indicator, cluster_name, date) |>
  summarise(mean = mean(value), .groups = "drop")

p_series <- ggplot(pd, aes(date, value, group = Site, colour = cluster_name)) +
  geom_line(linewidth = 0.13, alpha = 0.12) +
  geom_line(data = mean_series,
            aes(date, mean, group = cluster_name), inherit.aes = FALSE,
            colour = "black", linewidth = 0.8, alpha = 1) +
  facet_grid(indicator ~ cluster_name, scales = "fixed") +
  scale_colour_manual(values = CL_COL) +
  scale_x_date(date_breaks = "2 years", date_labels = "%Y") +
  labs(title = "两类演变模式湖泊的逐月水质序列（细线：各湖；粗黑线：组内均值）",
       x = "年份", y = "归一化值") +
  theme(legend.position = "none",
        axis.text.x = element_text(size = 7.5),
        plot.title = element_text(size = 13))
save_png(p_series, "step5_cluster/fig_cluster_series.png",
         width = 11.5, height = 13.5, dpi = 180)

# ---------------- Fig 2.12: seasonal climatology ---------------------------
seas <- pd |>
  group_by(Site, Month, indicator, cluster_name) |>
  summarise(value = mean(value), .groups = "drop") |>
  group_by(Month, indicator, cluster_name) |>
  summarise(mean = mean(value), sd = sd(value), .groups = "drop")

p_seasonal <- ggplot(seas, aes(Month, mean, colour = cluster_name, fill = cluster_name)) +
  geom_ribbon(aes(ymin = mean - sd, ymax = mean + sd), alpha = 0.18,
              colour = NA) +
  geom_line(linewidth = 0.75) +
  geom_point(size = 0.8) +
  facet_grid(indicator ~ cluster_name, scales = "fixed") +
  scale_colour_manual(values = CL_COL) +
  scale_fill_manual(values = CL_COL) +
  scale_x_continuous(breaks = 1:12) +
  labs(title = "两类演变模式湖泊的季节气候态（组内均值 ± 标准差）",
       x = "月份", y = "归一化值") +
  theme(legend.position = "none",
        axis.text.x = element_text(size = 7.5),
        plot.title = element_text(size = 13))
save_png(p_seasonal, "step5_cluster/fig_cluster_seasonal.png",
         width = 11.5, height = 13.5, dpi = 180)

# ---------------- Fig 2.13: feature-space scatter ---------------------------
means <- m |>
  group_by(cluster_name) |>
  summarise(WT_annual_amp = mean(WT_annual_amp),
            TP_resid_std = mean(TP_resid_std), .groups = "drop")

p_scatter <- ggplot(m, aes(WT_annual_amp, TP_resid_std,
                           colour = cluster_name)) +
  geom_point(size = 1.9, alpha = 0.78) +
  geom_point(data = means, shape = 8, size = 4.5, colour = "black",
             inherit.aes = FALSE,
             aes(x = WT_annual_amp, y = TP_resid_std)) +
  scale_colour_manual(values = CL_COL) +
  labs(title = "聚类特征空间中的两类湖泊",
       x = "水温年周期振幅（归一化）",
       y = "TP 波动强度（去趋势残差标准差，归一化）",
       caption = sprintf("k=2，轮廓系数=%.3f；黑色星号：簇均值", sil)) +
  theme(plot.title = element_text(size = 14),
        legend.title = element_blank(),
        plot.caption = element_text(hjust = 0.98, size = 9.5,
                                    family = FONT, colour = "#333333"))
save_png(p_scatter, "step5_cluster/fig_cluster_scatter.png",
         width = 8.2, height = 6.6, dpi = 220)
