source("第二章/03_代码/02_绘图_R/01_common.R")

sites <- readr::read_csv(file.path(R_IN, "all_sites_coords.csv"), show_col_types = FALSE) |>
  mutate(in_sample = Site %in% read_revised("sample_sites.csv")$Site,
         group = factor(ifelse(in_sample,
                               "分析监测点位（155个，75个湖泊）",
                               "未纳入分析（217 站）"),
                        levels = c("未纳入分析（217 站）",
                                   "分析监测点位（155个，75个湖泊）")))
s_sf <- pts_sf(sites)

p <- base_china(label_size = 4.4) +
  geom_sf(data = s_sf, aes(colour = group, size = group), stroke = 0.18) +
  scale_colour_manual(values = c("未纳入分析（217 站）" = "#B8C0CC",
                                 "分析监测点位（155个，75个湖泊）" = "#005A9C")) +
  scale_size_manual(values = c("未纳入分析（217 站）" = 1.55,
                               "分析监测点位（155个，75个湖泊）" = 2.65), guide = "none") +
  guides(colour = guide_legend(override.aes = list(size = c(3.2, 4.8), stroke = 0.25))) +
  labs(
    title = "全国湖泊水质监测站点与本章分析样本",
    subtitle = "372 个监测站点中，155 个监测点位（隶属75个湖泊）纳入水质演变分析"
  ) +
  theme(
    plot.margin = margin(22, 12, 8, 12),
    plot.title = ggtext::element_markdown(size = 19, face = "bold",
                                          colour = "#111827", margin = margin(b = 3)),
    plot.subtitle = element_text(size = 11.5, colour = "#5F6B7A"),
    legend.position = c(0.015, 0.10), legend.justification = c(0, 0),
    legend.background = element_rect(fill = alpha("white", 0.90), colour = NA),
    legend.title = element_blank(), legend.text = element_text(size = 12.8),
    legend.key.height = unit(0.60, "cm"), legend.key.width = unit(0.75, "cm")
  )

p <- finalize_map(p)
p <- add_scalebar(p)
p <- add_inset(p)

save_png(p, "fig_sites.png", width = 10.5, height = 7.3, dpi = 220)
