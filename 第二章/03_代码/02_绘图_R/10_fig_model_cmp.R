source("第二章/03_代码/02_绘图_R/01_common.R")

sp <- read_revised("model_compare_spatial.csv") |>
  mutate(indicator = factor(indicator, levels = INDS),
         model = factor(model, levels = c("OLS", "GWR", "MGWR")),
         y_ind = 5 - as.numeric(indicator),
         y = y_ind + (as.numeric(model) - 2) * 0.22)

sp_long <- sp |>
  select(indicator, model, y, R2, test_R2) |>
  pivot_longer(c(R2, test_R2), names_to = "metric", values_to = "value") |>
  mutate(metric = factor(ifelse(metric == "R2", "样本内", "样本外"),
                         levels = c("样本内", "样本外")))

sp_cols <- c(OLS = "#8D99A9", GWR = "#2B8CBE", MGWR = "#08519C")

p_spatial <- ggplot(sp_long, aes(value, y, colour = model, shape = metric)) +
  geom_vline(xintercept = 0, colour = "#4B5563", linewidth = 0.3) +
  geom_segment(data = sp,
               aes(x = R2, xend = test_R2, y = y, yend = y, colour = model),
               inherit.aes = FALSE, linewidth = 0.55, alpha = 0.38) +
  geom_point(size = 2.5) +
  scale_colour_manual(values = sp_cols) +
  scale_shape_manual(values = c("样本内" = 16, "样本外" = 17)) +
  scale_y_continuous(breaks = 4:1, labels = c("水温", "溶解氧", "总氮", "总磷"),
                     limits = c(0.45, 4.55), expand = c(0, 0)) +
  scale_x_continuous(limits = c(-1.12, 0.72), breaks = seq(-1, 0.5, 0.5)) +
  labs(title = "(a) 空间趋势模型",
       subtitle = "圆点：全样本 R²；三角：8 块 × 3 套空间分块 CV 平均 R²",
       x = expression(R^2), y = NULL) +
  theme(panel.grid.major.y = element_blank(),
        legend.position = "bottom", legend.box = "horizontal",
        legend.title = element_blank())

# --- temporal median per-lake R2: AR(1) -> STAR(1) ---
tp <- read_revised("model_compare_temporal.csv") |>
  filter(model %in% c("AR(1)", "STARIMA")) |>
  mutate(model = factor(ifelse(model == "STARIMA", "STAR(1)", model),
                        levels = c("AR(1)", "STAR(1)")),
         indicator = factor(indicator, levels = INDS),
         y_ind = 5 - as.numeric(indicator))

tp_w <- tp |>
  select(indicator, model, median_lake_R2, y_ind) |>
  pivot_wider(names_from = model, values_from = median_lake_R2) |>
  rename(AR1 = `AR(1)`, STAR1 = `STAR(1)`)

tp_long <- tp |>
  mutate(y = y_ind + ifelse(model == "AR(1)", 0.10, -0.10))

p_temporal <- ggplot() +
  geom_vline(xintercept = 0, colour = "#4B5563", linewidth = 0.3) +
  geom_segment(data = tp_w,
               aes(x = AR1, xend = STAR1, y = y_ind, yend = y_ind),
               arrow = grid::arrow(length = unit(0.095, "in")),
               colour = "#5F6B7A", linewidth = 0.45) +
  geom_point(data = tp_long, aes(median_lake_R2, y, colour = model, shape = model),
             size = 2.6) +
  geom_text(data = tp_w,
            aes(x = (AR1 + STAR1) / 2, y = y_ind + 0.27,
                 label = ifelse(abs(STAR1 - AR1) < 0.0005, "Δ≈0.000",
                                sprintf("Δ=%+.3f", STAR1 - AR1))),
            size = 2.45, family = FONT, colour = "#374151") +
  scale_colour_manual(values = c("AR(1)" = "#F4A261", "STAR(1)" = "#B2182B")) +
  scale_shape_manual(values = c("AR(1)" = 16, "STAR(1)" = 17), guide = "none") +
  guides(colour = guide_legend(override.aes = list(shape = c(16, 17)))) +
  scale_y_continuous(breaks = 4:1, labels = c("水温", "溶解氧", "总氮", "总磷"),
                     limits = c(0.45, 4.55), expand = c(0, 0)) +
  scale_x_continuous(limits = c(-0.02, 1.0), breaks = seq(0, 1, 0.2)) +
  labs(title = "(b) 时序模型",
       subtitle = "逐湖一步拟合 R² 中位数；箭头由 AR(1) 指向 STAR(1)",
       x = expression(R^2), y = NULL) +
  theme(panel.grid.major.y = element_blank(),
        legend.position = "bottom", legend.title = element_blank())

p <- p_spatial + p_temporal + plot_layout(widths = c(1.2, 1))
save_png(p, "fig_model_cmp_v2.png", width = 16, height = 6.4, dpi = 220)
