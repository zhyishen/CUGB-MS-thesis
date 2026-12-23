source("第二章/03_代码/07_历史R脚本/01_common.R")

boxes <- tibble::tribble(
  ~id, ~xmin, ~xmax, ~ymin, ~ymax, ~title, ~nlines, ~fill,
  1, 20, 80, 86.0, 99.0, "湖泊水质监测数据", 2, "#FFFFFF",
  2, 18, 82, 65.5, 81.0, "数据预处理", 3, "#FFFFFF",
  3, 18, 82, 45.0, 60.5, "非参数趋势检验与强度量化", 2, "#FFFFFF",
  4,  2, 49, 22.0, 38.0, "MGWR 空间异质性分析", 2, "#FFFFFF",
  5, 51, 98, 22.0, 38.0, "STAR(1) 时空联动分析", 2, "#FFFFFF",
  6, 18, 82,  5.0, 18.5, "K-Means 演变模式聚类", 2, "#FFFFFF"
)

lines <- tibble::tribble(
  ~id, ~line,
  1, "372 个站点 × 96 月（2016—2023）· WT / DO / TN / TP",
  1, "筛选 155 个长序列湖泊（首末月实测、指标缺失 ≤ 12 个月）",
  2, "重复观测合并 · 序列内线性插值",
  2, "季节—趋势残差 + MAD 异常识别 · 物理范围校验",
  2, "Min-Max 归一化 · FFT 周期特征提取",
  3, "AR(1) 预白化 → Mann-Kendall 检验（P < 0.05）",
  3, "Sen 斜率 → 155 湖 × 4 指标趋势量化矩阵",
  4, "Sen 斜率为因变量 · 多年均值为协变量",
  4, "回拟合 + AICc 带宽优选 → 局部系数",
  5, "K = 5 最近邻空间权重 · 时间自回归",
  5, "堆叠 OLS → 时空联动与逐湖一步拟合",
  6, "趋势斜率 + 周期振幅 + 变化速率 + 波动强度",
  6, "k-means++ · 轮廓系数 → 平稳型 / 高波动型"
)

# title sits near the top; body lines are spread in the middle of each box
boxes <- boxes |>
  mutate(title_y = ymax - 1.75,
         body_top = ymax - 4.3,
         body_bottom = ymin + 2.4)
body <- lines |>
  left_join(boxes |> select(id, xmin, xmax, ymin, ymax, body_top, body_bottom),
            by = "id") |>
  group_by(id) |>
  mutate(line_y = if (n() == 2) {
    mean(c(body_top[1], body_bottom[1])) + c(1.7, -1.7)
  } else {
    seq(body_top[1], body_bottom[1], length.out = n())
  }) |>
  ungroup()

num_df <- boxes |> mutate(num_y = ymax - 1.45)

p <- ggplot() +
  geom_rect(data = boxes,
            aes(xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax),
            inherit.aes = FALSE, fill = boxes$fill, colour = "#B8C4D6",
            linewidth = 0.35) +
  geom_rect(aes(xmin = 22, xmax = 78, ymin = -5.5, ymax = -0.8),
            fill = "#E9EEF5", colour = "#B8C4D6", linewidth = 0.35) +
  geom_point(data = num_df, aes(x = xmin + 1.3, y = num_y),
             inherit.aes = FALSE, shape = 21, fill = "#2E5B9A",
             colour = "white", size = 3.8, stroke = 0.5) +
  geom_text(data = num_df, aes(x = xmin + 1.3, y = num_y, label = id),
            inherit.aes = FALSE, colour = "white", size = 2.4,
            family = FONT, fontface = "bold") +
  geom_text(data = boxes, aes(x = (xmin + xmax) / 2, y = title_y, label = title),
            inherit.aes = FALSE, size = 3.65, family = FONT,
            fontface = "bold", colour = "#1F3B63") +
  geom_text(data = body, aes(x = (xmin + xmax) / 2 + 1.0, y = line_y, label = line),
            inherit.aes = FALSE, size = 2.8, family = FONT,
            colour = "#233246") +
  geom_text(aes(x = 50, y = -3.2,
                label = "155 个长序列湖泊水质演变时空格局与模式分区"),
            inherit.aes = FALSE, size = 3.15, family = FONT,
            fontface = "bold", colour = "#1F3B63") +
  # arrows / connector lines
  annotate("segment", x = 50, xend = 50, y = 86.0, yend = 81.25,
           colour = "#8D9BB0", linewidth = 0.4,
           arrow = grid::arrow(length = unit(0.10, "in"))) +
  annotate("segment", x = 50, xend = 50, y = 65.5, yend = 60.75,
           colour = "#8D9BB0", linewidth = 0.4,
           arrow = grid::arrow(length = unit(0.10, "in"))) +
  annotate("segment", x = 50, xend = 50, y = 45.0, yend = 41.4,
           colour = "#8D9BB0", linewidth = 0.4) +
  annotate("segment", x = 25.5, xend = 74.5, y = 41.4, yend = 41.4,
           colour = "#8D9BB0", linewidth = 0.4) +
  annotate("segment", x = 25.5, xend = 25.5, y = 41.4, yend = 38.25,
           colour = "#8D9BB0", linewidth = 0.4,
           arrow = grid::arrow(length = unit(0.10, "in"))) +
  annotate("segment", x = 74.5, xend = 74.5, y = 41.4, yend = 38.25,
           colour = "#8D9BB0", linewidth = 0.4,
           arrow = grid::arrow(length = unit(0.10, "in"))) +
  annotate("segment", x = 25.5, xend = 25.5, y = 22.0, yend = 19.5,
           colour = "#8D9BB0", linewidth = 0.4) +
  annotate("segment", x = 74.5, xend = 74.5, y = 22.0, yend = 19.5,
           colour = "#8D9BB0", linewidth = 0.4) +
  annotate("segment", x = 25.5, xend = 74.5, y = 19.5, yend = 19.5,
           colour = "#8D9BB0", linewidth = 0.4) +
  annotate("segment", x = 50, xend = 50, y = 19.5, yend = 18.75,
           colour = "#8D9BB0", linewidth = 0.4,
           arrow = grid::arrow(length = unit(0.10, "in"))) +
  annotate("segment", x = 50, xend = 50, y = 5.0, yend = -0.65,
           colour = "#8D9BB0", linewidth = 0.4,
           arrow = grid::arrow(length = unit(0.10, "in"))) +
  coord_cartesian(xlim = c(0, 100), ylim = c(-6.5, 100.5), expand = FALSE) +
  theme_void(base_family = FONT) +
  theme(plot.margin = margin(6, 6, 6, 6))

save_png(p, "fig_flow.png", width = 10, height = 6.46, dpi = 200)
