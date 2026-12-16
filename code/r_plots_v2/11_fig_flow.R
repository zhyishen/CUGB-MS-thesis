source("code/r_plots_v2/01_common.R")

# ---- card geometry ---------------------------------------------------------
top <- tibble::tribble(
  ~id, ~xmin, ~xmax, ~ymin, ~ymax, ~title, ~accent, ~fill, ~border,
  "01", 2.0, 24.0, 73.0, 98.0, "数据基础", "#2166AC", "#F4F8FC", "#D6E2EF",
  "02", 26.5, 48.5, 73.0, 98.0, "长序列样本", "#1B7F5A", "#F2FAF6", "#D0E7DB",
  "03", 51.0, 73.0, 73.0, 98.0, "质量控制", "#A56716", "#FFF9EE", "#EEDDBB",
  "04", 75.5, 97.5, 73.0, 98.0, "趋势量化", "#7A4C8A", "#FAF5FB", "#E3D4EA"
)

methods <- tibble::tribble(
  ~id, ~xmin, ~xmax, ~ymin, ~ymax, ~title, ~accent, ~fill, ~border,
  "A", 2.0, 32.0, 42.0, 63.0, "MGWR 空间异质性", "#2166AC", "#F4F8FC", "#D6E2EF",
  "B", 35.0, 65.0, 42.0, 63.0, "STAR(1) 时空联动", "#7A4C8A", "#FAF5FB", "#E3D4EA",
  "C", 68.0, 98.0, 42.0, 63.0, "K-Means 演变模式", "#1B7F5A", "#F2FAF6", "#D0E7DB"
)

body_lines <- tibble::tribble(
  ~id, ~line,
  "01", "372 个监测站点",
  "01", "2016—2023 年 × 96 个月",
  "01", "水温 · 溶解氧 · 总氮 · 总磷",
  "02", "155 个湖泊进入分析",
  "02", "首末月实测",
  "02", "缺失 ≤ 12 个月",
  "03", "重复值合并 · 线性插值",
  "03", "季节—趋势残差 + MAD",
  "03", "Min–Max · FFT 周期特征",
  "04", "AR(1) 预白化 MK 检验",
  "04", "Sen 斜率",
  "04", "155 湖 × 4 指标",
  "A", "Sen 斜率为因变量",
  "A", "多年均值为协变量",
  "A", "回拟合 · AICc 带宽优选",
  "B", "K = 5 最近邻空间权重",
  "B", "时间自回归项",
  "B", "堆叠 OLS · 逐湖一步拟合",
  "C", "趋势斜率 · 周期振幅",
  "C", "变化速率 · 波动强度",
  "C", "k-means++ · 轮廓系数"
)

boxes <- bind_rows(top, methods)

# Lines for each card are spaced evenly in the lower part of the card.
body <- body_lines |>
  left_join(boxes |> select(id, xmin, xmax, ymin, ymax), by = "id") |>
  group_by(id) |>
  mutate(y = seq(ymax[1] - 6.0, ymin[1] + 2.7, length.out = n())) |>
  ungroup()

p <- ggplot() +
  coord_cartesian(xlim = c(0, 100), ylim = c(5, 100), expand = FALSE) +
  theme_void(base_family = FONT) +
  theme(plot.margin = margin(6, 8, 6, 8))

# rounded cards + a coloured top accent line
for (i in seq_len(nrow(boxes))) {
  b <- boxes[i, ]
  p <- p + annotation_custom(
    grid::roundrectGrob(r = unit(2.3, "mm"),
                        gp = grid::gpar(fill = b$fill, col = b$border, lwd = 0.65)),
    xmin = b$xmin, xmax = b$xmax, ymin = b$ymin, ymax = b$ymax
  )
  p <- p + annotation_custom(
    grid::rectGrob(gp = grid::gpar(fill = b$accent, col = NA)),
    xmin = b$xmin + 1.8, xmax = b$xmin + 9.0,
    ymin = b$ymax - 0.8, ymax = b$ymax - 0.25
  )
}

p <- p +
  geom_text(data = boxes, aes(x = xmin + 3.0, y = ymax - 2.6, label = id),
            hjust = 0, size = 5.0, family = FONT, fontface = "bold",
            colour = "#9FB1C6") +
  geom_text(data = boxes, aes(x = (xmin + xmax) / 2, y = ymax - 2.6, label = title),
            size = 3.25, family = FONT, fontface = "bold", colour = "#172033") +
  geom_text(data = body, aes(x = (xmin + xmax) / 2, y = y, label = line),
            size = 2.62, family = FONT, colour = "#3E4C5E") +
  # output band
  annotation_custom(
    grid::roundrectGrob(r = unit(2.3, "mm"),
                        gp = grid::gpar(fill = "#173A5E", col = "#173A5E", lwd = 0.65)),
    xmin = 8, xmax = 92, ymin = 10, ymax = 26
  ) +
  annotate("text", x = 50, y = 21.0, label = "综合认识",
           family = FONT, fontface = "bold", size = 3.7, colour = "white") +
  annotate("text", x = 50, y = 15.6,
           label = "155 个湖泊水质演变的时空格局、模式分区与方法适用性",
           family = FONT, size = 2.85, colour = "#EAF1F8") +
  # top row arrows
  annotate("segment", x = 24.25, xend = 26.25, y = 85.5, yend = 85.5,
           colour = "#7A8DA3", linewidth = 0.45,
           arrow = grid::arrow(length = unit(0.08, "in"), type = "closed")) +
  annotate("segment", x = 48.75, xend = 50.75, y = 85.5, yend = 85.5,
           colour = "#7A8DA3", linewidth = 0.45,
           arrow = grid::arrow(length = unit(0.08, "in"), type = "closed")) +
  annotate("segment", x = 73.25, xend = 75.25, y = 85.5, yend = 85.5,
           colour = "#7A8DA3", linewidth = 0.45,
           arrow = grid::arrow(length = unit(0.08, "in"), type = "closed")) +
  # card 04 -> three methods
  annotate("segment", x = 86.5, xend = 86.5, y = 73.0, yend = 67.5,
           colour = "#7A8DA3", linewidth = 0.42) +
  annotate("segment", x = 17, xend = 86.5, y = 67.5, yend = 67.5,
           colour = "#7A8DA3", linewidth = 0.42) +
  annotate("segment", x = 17, xend = 17, y = 67.5, yend = 63.25,
           colour = "#7A8DA3", linewidth = 0.42,
           arrow = grid::arrow(length = unit(0.08, "in"), type = "closed")) +
  annotate("segment", x = 50, xend = 50, y = 67.5, yend = 63.25,
           colour = "#7A8DA3", linewidth = 0.42,
           arrow = grid::arrow(length = unit(0.08, "in"), type = "closed")) +
  annotate("segment", x = 83, xend = 86.5, y = 67.5, yend = 67.5,
           colour = "#7A8DA3", linewidth = 0.42) +
  annotate("segment", x = 83, xend = 83, y = 67.5, yend = 63.25,
           colour = "#7A8DA3", linewidth = 0.42,
           arrow = grid::arrow(length = unit(0.08, "in"), type = "closed")) +
  # methods -> synthesis
  annotate("segment", x = 17, xend = 17, y = 42.0, yend = 36.5,
           colour = "#7A8DA3", linewidth = 0.42) +
  annotate("segment", x = 83, xend = 83, y = 42.0, yend = 36.5,
           colour = "#7A8DA3", linewidth = 0.42) +
  annotate("segment", x = 50, xend = 50, y = 42.0, yend = 36.5,
           colour = "#7A8DA3", linewidth = 0.42) +
  annotate("segment", x = 17, xend = 83, y = 36.5, yend = 36.5,
           colour = "#7A8DA3", linewidth = 0.42) +
  annotate("segment", x = 50, xend = 50, y = 36.5, yend = 26.25,
           colour = "#7A8DA3", linewidth = 0.42,
           arrow = grid::arrow(length = unit(0.08, "in"), type = "closed"))

save_png(p, "fig_flow.png", width = 10, height = 6.6, dpi = 200)
