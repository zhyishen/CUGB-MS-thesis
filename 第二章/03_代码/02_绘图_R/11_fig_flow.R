source("第二章/03_代码/02_绘图_R/01_common.R")

# ---- compact card geometry -------------------------------------------------
# The canvas is printed at 12 cm in the chapter.  Keep the type large and the
# copy short so it stays readable at that size; each card has two body lines.
top <- tibble::tribble(
  ~id, ~xmin, ~xmax, ~ymin, ~ymax, ~title, ~accent, ~fill, ~border,
  "01", 2.0, 24.0, 80.0, 98.0, "数据基础", "#2166AC", "#F4F8FC", "#D6E2EF",
  "02", 26.5, 48.5, 80.0, 98.0, "长序列样本", "#1B7F5A", "#F2FAF6", "#D0E7DB",
  "03", 51.0, 73.0, 80.0, 98.0, "质量控制", "#A56716", "#FFF9EE", "#EEDDBB",
  "04", 75.5, 97.5, 80.0, 98.0, "趋势量化", "#7A4C8A", "#FAF5FB", "#E3D4EA"
)

methods <- tibble::tribble(
  ~id, ~xmin, ~xmax, ~ymin, ~ymax, ~title, ~accent, ~fill, ~border,
  "A", 2.0, 32.0, 47.0, 65.0, "MGWR 空间异质性", "#2166AC", "#F4F8FC", "#D6E2EF",
  "B", 35.0, 65.0, 47.0, 65.0, "STAR(1) 时空联动", "#7A4C8A", "#FAF5FB", "#E3D4EA",
  "C", 68.0, 98.0, 47.0, 65.0, "探索性波动分组", "#1B7F5A", "#F2FAF6", "#D0E7DB"
)

body_lines <- tibble::tribble(
  ~id, ~line,
  "01", "372 个监测站点",
  "01", "2016—2023 · 96 个月",
  "02", "155 个监测点位（75 个湖泊）",
  "02", "首末实测 · 缺失 ≤ 12 个月",
  "03", "重复值合并 · 线性插值",
  "03", "季节—趋势残差 + MAD",
  "04", "AR(1) 预白化 MK 检验",
  "04", "Sen 斜率 · FFT 周期特征",
  "A", "Sen 斜率 ~ 多年均值",
  "A", "官方 mgwr · AICc 带宽优选",
  "B", "月份/站点固定效应 · K=5 邻域",
  "B", "AR(1) 对比 · 站点聚类标准误",
  "C", "Sen 斜率 · 月际差分 SD（8 维）",
  "C", "k=2～8 轮廓系数 · Bootstrap 稳定性"
)

boxes <- bind_rows(top, methods)

body <- body_lines |>
  left_join(boxes |> select(id, xmin, xmax, ymin, ymax), by = "id") |>
  group_by(id) |>
  mutate(y = seq(ymax[1] - 8.6, ymin[1] + 3.8, length.out = n())) |>
  ungroup()

p <- ggplot() +
  coord_cartesian(xlim = c(0, 100), ylim = c(9.5, 100), expand = FALSE) +
  theme_void(base_family = FONT) +
  theme(plot.margin = margin(5, 6, 5, 6))

# rounded cards + coloured top accent line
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
  geom_text(data = boxes, aes(x = xmin + 3.0, y = ymax - 3.2, label = id),
            hjust = 0, size = 5.8, family = FONT, fontface = "bold",
            colour = "#8FA5BE") +
  geom_text(data = boxes, aes(x = (xmin + xmax) / 2, y = ymax - 3.2, label = title),
            size = 4.75, family = FONT, fontface = "bold", colour = "#172033") +
  geom_text(data = body, aes(x = (xmin + xmax) / 2, y = y, label = line),
            size = 4.0, family = FONT, colour = "#3E4C5E") +
  # output band
  annotation_custom(
    grid::roundrectGrob(r = unit(2.3, "mm"),
                        gp = grid::gpar(fill = "#173A5E", col = "#173A5E", lwd = 0.65)),
    xmin = 8, xmax = 92, ymin = 12.5, ymax = 30
  ) +
  annotate("text", x = 50, y = 24.0, label = "综合认识",
           family = FONT, fontface = "bold", size = 5.2, colour = "white") +
  annotate("text", x = 50, y = 17.6,
           label = "75 个湖泊 155 个监测点位的水质时空格局与模型适用性",
           family = FONT, size = 4.05, colour = "#EAF1F8") +
  # top row arrows
  annotate("segment", x = 24.25, xend = 26.25, y = 89.0, yend = 89.0,
           colour = "#7A8DA3", linewidth = 0.55,
           arrow = grid::arrow(length = unit(0.09, "in"), type = "closed")) +
  annotate("segment", x = 48.75, xend = 50.75, y = 89.0, yend = 89.0,
           colour = "#7A8DA3", linewidth = 0.55,
           arrow = grid::arrow(length = unit(0.09, "in"), type = "closed")) +
  annotate("segment", x = 73.25, xend = 75.25, y = 89.0, yend = 89.0,
           colour = "#7A8DA3", linewidth = 0.55,
           arrow = grid::arrow(length = unit(0.09, "in"), type = "closed")) +
  # card 04 -> three methods
  annotate("segment", x = 86.5, xend = 86.5, y = 80.0, yend = 73.2,
           colour = "#7A8DA3", linewidth = 0.55) +
  annotate("segment", x = 17, xend = 86.5, y = 73.2, yend = 73.2,
           colour = "#7A8DA3", linewidth = 0.55) +
  annotate("segment", x = 17, xend = 17, y = 73.2, yend = 65.2,
           colour = "#7A8DA3", linewidth = 0.55,
           arrow = grid::arrow(length = unit(0.09, "in"), type = "closed")) +
  annotate("segment", x = 50, xend = 50, y = 73.2, yend = 65.2,
           colour = "#7A8DA3", linewidth = 0.55,
           arrow = grid::arrow(length = unit(0.09, "in"), type = "closed")) +
  annotate("segment", x = 83, xend = 83, y = 73.2, yend = 65.2,
           colour = "#7A8DA3", linewidth = 0.55,
           arrow = grid::arrow(length = unit(0.09, "in"), type = "closed")) +
  # methods -> synthesis
  annotate("segment", x = 17, xend = 17, y = 47.0, yend = 39.2,
           colour = "#7A8DA3", linewidth = 0.55) +
  annotate("segment", x = 83, xend = 83, y = 47.0, yend = 39.2,
           colour = "#7A8DA3", linewidth = 0.55) +
  annotate("segment", x = 50, xend = 50, y = 47.0, yend = 39.2,
           colour = "#7A8DA3", linewidth = 0.55) +
  annotate("segment", x = 17, xend = 83, y = 39.2, yend = 39.2,
           colour = "#7A8DA3", linewidth = 0.55) +
  annotate("segment", x = 50, xend = 50, y = 39.2, yend = 30.2,
           colour = "#7A8DA3", linewidth = 0.55,
           arrow = grid::arrow(length = unit(0.09, "in"), type = "closed"))

save_png(p, "fig_flow.png", width = 10, height = 6.0, dpi = 200)
