source("第二章/03_代码/07_历史R脚本/01_common.R")

sp <- read_revised("model_compare_spatial.csv") |>
  mutate(indicator = factor(indicator, levels = INDS),
         model = factor(model, levels = c("OLS", "GWR", "MGWR"))) |>
  mutate(x = as.numeric(indicator) + (as.numeric(model) - 2) * 0.24)

sp_long <- sp |>
  select(indicator, model, x, R2, test_R2) |>
  pivot_longer(c(R2, test_R2), names_to = "metric", values_to = "value") |>
  mutate(metric = factor(ifelse(metric == "R2", "样本内", "样本外"),
                         levels = c("样本内", "样本外")))

sp_cols <- c(OLS = "#9E9E9E", GWR = "#4292C6", MGWR = "#08306B")

p_spatial <- ggplot(sp_long, aes(x, value, colour = model, shape = metric)) +
  geom_hline(yintercept = 0, linewidth = 0.3, colour = "#333333") +
  geom_segment(data = sp,
               aes(x = x, xend = x, y = R2, yend = test_R2, colour = model),
               inherit.aes = FALSE, linewidth = 0.4, alpha = 0.45) +
  geom_point(size = 2.2) +
  geom_text(aes(label = sprintf("%.2f", value),
                vjust = ifelse(value >= 0, -0.85, 1.65)),
            size = 2.2, family = FONT, show.legend = FALSE) +
  scale_colour_manual(values = sp_cols) +
  scale_shape_manual(values = c("样本内" = 16, "样本外" = 17)) +
  scale_x_continuous(breaks = 1:4, labels = unname(IND_CN[INDS]),
                     expand = expansion(add = 0.45)) +
  scale_y_continuous(limits = c(-0.25, 1.0), breaks = seq(0, 1, 0.2)) +
  labs(title = "(a) 空间趋势模型：样本内与样本外 R²",
       x = NULL, y = expression(R^2)) +
  theme(legend.position = "bottom", legend.box = "vertical",
        plot.title = element_text(size = 13.5),
        legend.title = element_blank())

# --- temporal median per-lake R2: AR(1) -> STAR(1) ---
tp <- read_revised("model_compare_temporal.csv") |>
  filter(model %in% c("AR(1)", "STARIMA")) |>
  mutate(model = factor(ifelse(model == "STARIMA", "STAR(1)", model),
                        levels = c("AR(1)", "STAR(1)")),
         indicator = factor(indicator, levels = INDS))

tp_w <- tp |>
  select(indicator, model, median_lake_R2) |>
  pivot_wider(names_from = model, values_from = median_lake_R2) |>
  rename(AR1 = `AR(1)`, STAR1 = `STAR(1)`) |>
  mutate(x = as.numeric(indicator))

tp_long <- tp |>
  mutate(x = as.numeric(indicator) +
           ifelse(model == "AR(1)", -0.07, 0.13))

p_temporal <- ggplot() +
  geom_segment(data = tp_w,
               aes(x = x - 0.07, xend = x + 0.13, y = AR1, yend = STAR1),
               arrow = grid::arrow(length = unit(0.10, "in")),
               colour = "#555555", linewidth = 0.42) +
  geom_point(data = tp_long,
             aes(x, median_lake_R2, colour = model, shape = model), size = 2.5) +
  geom_text(data = tp_long,
            aes(x, median_lake_R2,
                label = sprintf("%.3f", median_lake_R2),
                vjust = ifelse(model == "AR(1)", 1.8, -1.0)),
            size = 2.4, family = FONT, show.legend = FALSE) +
  geom_text(data = tp_w,
            aes(x = x + 0.02, y = pmax(AR1, STAR1) + 0.075,
                label = sprintf("Δ=%+.3f", STAR1 - AR1)),
            colour = ifelse(tp_w$STAR1 >= tp_w$AR1, "#238B45", "#B2182B"),
            size = 2.4, family = FONT, show.legend = FALSE) +
  scale_colour_manual(values = c("AR(1)" = "#FD8D3C", "STAR(1)" = "#A50F15")) +
  scale_shape_manual(values = c("AR(1)" = 16, "STAR(1)" = 17), guide = "none") +
  scale_x_continuous(breaks = 1:4, labels = unname(IND_CN[INDS]),
                     expand = expansion(add = 0.45)) +
  scale_y_continuous(limits = c(-0.18, 0.82), breaks = seq(0, 0.8, 0.2)) +
  labs(title = "(b) 时序模型：逐湖一步拟合 R² 中位数",
       x = NULL, y = "逐湖 R² 中位数") +
  guides(colour = guide_legend(override.aes = list(shape = c(16, 17)))) +
  theme(legend.position = "bottom", legend.box = "vertical",
        plot.title = element_text(size = 13.5),
        legend.title = element_blank())

p <- p_spatial + p_temporal + plot_layout(widths = c(1.25, 1))
save_png(p, "fig_model_cmp_v2.png", width = 16, height = 6.2, dpi = 220)
