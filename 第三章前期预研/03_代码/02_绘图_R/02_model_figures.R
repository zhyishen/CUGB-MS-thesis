# Figures 4-7: rate-forecast comparison, examples, horizon error, abrupt-event proxy.
source("第三章前期预研/03_代码/02_绘图_R/00_common.R")

load_preds <- function(rt, ind) {
  bind_rows(lapply(MODEL_ORDER, function(mm) {
    read_m2(sprintf("pred_%s_%s_%s.csv", rt, mm, ind),
            col_types = cols(date = col_date())) |>
      mutate(date = as.Date(date)) |>
      mutate(model = mm)
  })) |>
    mutate(model = factor(model, levels = MODEL_ORDER))
}

# ---------------- Figure 4: per-lake RMSE, mean and 95% CI ----------------
rmse_summary <- function(rt) {
  bind_rows(lapply(INDS, function(ind) {
    load_preds(rt, ind) |>
      mutate(sq = (observed - predicted)^2) |>
      group_by(model, indicator, Site) |>
      summarise(rmse = sqrt(mean(sq)), .groups = "drop") |>
      group_by(model, indicator) |>
      summarise(mean = mean(rmse), sd = sd(rmse), n = n(), .groups = "drop") |>
      mutate(ci = 1.96 * sd / sqrt(n))
  })) |>
    mutate(indicator = factor(indicator, levels = INDS))
}

rmse_panel <- function(d, title, ylab) {
  ggplot(d, aes(indicator, mean, colour = model)) +
    geom_errorbar(aes(ymin = mean - ci, ymax = mean + ci),
                  position = position_dodge(width = 0.68), width = 0.16,
                  linewidth = 0.35) +
    geom_point(position = position_dodge(width = 0.68), size = 2.3) +
    scale_colour_manual(values = MODEL_COL, breaks = MODEL_ORDER,
                        labels = MODEL_LABEL) +
    scale_x_discrete(labels = ind_lab) +
    labs(title = title, x = NULL, y = ylab) +
    theme(panel.grid.major.x = element_blank(),
          plot.title = ggtext::element_markdown(face = "bold", size = 13.5))
}

p_month <- rmse_panel(rmse_summary("monthly"),
                      "(a) 月际速率：一步预测", "RMSE（月际速率）")
p_annual <- rmse_panel(rmse_summary("annual"),
                       "(b) 年际速率：24 步预测", "RMSE（年际速率）")
p <- (p_month | p_annual) + plot_layout(guides = "collect") &
  theme(legend.position = "bottom", legend.title = element_blank())
p <- p + plot_annotation(
  title = "ETS、Kalman、TCN、PatchTST 的速率预测误差（155 个监测点位，75 个湖泊；误差线为 95% CI）",
  theme = theme(plot.title = ggtext::element_markdown(face = "bold", size = 15,
                                          colour = "#111827"))
)
save_png(p, "fig04_model_rmse.png", width = 14.2, height = 5.8, dpi = 220)

# ---------------- Figure 5: one lake's monthly and annual-rate forecasts ----------------
lake <- "富水水库"
probe <- read_m2("pred_monthly_Persistence_WT.csv")
if (!lake %in% probe$Site) lake <- probe$Site[1]

forecast_frame <- function(rt) {
  d <- bind_rows(lapply(MODEL_ORDER, function(mm) {
    read_m2(sprintf("pred_%s_%s_WT.csv", rt, mm), col_types = cols(date = col_date())) |>
      filter(Site == lake) |>
      mutate(date = as.Date(date), model = mm)
  }))
  obs <- d |> filter(model == MODEL_ORDER[1]) |>
    select(date, value = observed) |>
    distinct(date, .keep_all = TRUE) |>
    mutate(model = "观测值")
  pred <- d |> select(date, value = predicted, model)
  bind_rows(pred, obs) |>
    mutate(model = factor(model, levels = c(MODEL_ORDER, "观测值")))
}

model_cols <- c(MODEL_COL, "观测值" = "#111827")
model_labels <- c(MODEL_LABEL, "观测值" = "观测值")
model_lines <- c(Persistence = "dotted", ETS = "solid", Kalman = "solid",
                 TCN = "solid", PatchTST = "solid", "观测值" = "solid")
model_widths <- c(Persistence = 0.50, ETS = 0.60, Kalman = 0.60, TCN = 0.60,
                  PatchTST = 0.60, "观测值" = 1.25)

forecast_panel <- function(rt, title) {
  ggplot(forecast_frame(rt), aes(date, value, colour = model, linetype = model,
                                 linewidth = model)) +
    geom_hline(yintercept = 0, colour = "#6B7280", linewidth = 0.28) +
    geom_line() +
    scale_colour_manual(values = model_cols, labels = model_labels, breaks = names(model_cols)) +
    scale_linetype_manual(values = model_lines, breaks = names(model_cols),
                          labels = model_labels) +
    scale_linewidth_manual(values = model_widths, guide = "none") +
    scale_x_date(date_breaks = "3 months", date_labels = "%Y-%m",
                 expand = expansion(mult = c(0.01, 0.015))) +
    labs(title = title, x = NULL, y = "标准化值变化率") +
    theme(axis.text.x = element_text(angle = 30, hjust = 1, vjust = 1),
          plot.title = ggtext::element_markdown(face = "bold", size = 13.5))
}

p_m <- forecast_panel("monthly", "(a) 月际速率：一步预测（2022—2023 测试期）")
p_a <- forecast_panel("annual", "(b) 年际速率：24 步预测（2022—2023 测试期）")
p <- (p_m / p_a) + plot_layout(guides = "collect") +
  plot_annotation(
    title = sprintf("%s水温：四类模型对月际/年际变化速率的预测", lake),
    theme = theme(plot.title = ggtext::element_markdown(face = "bold", size = 15, colour = "#111827"))
  ) &
  theme(legend.position = "top", legend.title = element_blank(),
        legend.text = element_text(size = 8.4), legend.key.width = unit(26, "mm"))
save_png(p, "fig05_forecast_examples.png", width = 12.2, height = 7.4, dpi = 220)

# ---------------- Figure 6: RMSE by forecast horizon ----------------
h <- read_m2("model_rmse_by_horizon.csv") |>
  mutate(model = factor(model, levels = MODEL_ORDER),
         indicator = factor(indicator, levels = INDS))

p <- ggplot(h, aes(horizon, RMSE, colour = model, linetype = model)) +
  geom_line(linewidth = 0.58) +
  facet_wrap(~indicator, ncol = 2, scales = "free_y",
             labeller = labeller(indicator = ind_lab_one)) +
  scale_colour_manual(values = MODEL_COL, breaks = MODEL_ORDER, labels = MODEL_LABEL) +
  scale_linetype_manual(values = c(Persistence = "dotted", ETS = "solid", Kalman = "solid",
                                   TCN = "solid", PatchTST = "solid"),
                        breaks = MODEL_ORDER, labels = MODEL_LABEL) +
  scale_x_continuous(breaks = c(1, 6, 12, 18, 24), limits = c(1, 24)) +
  labs(title = "年际速率的 24 步预测误差随预测步长的变化",
       x = "预测步长（月）", y = "RMSE") +
  theme(legend.position = "top", legend.title = element_blank(),
        legend.key.width = unit(14, "mm"),
        plot.title = ggtext::element_markdown(face = "bold", size = 15),
        strip.text = element_text(face = "bold", hjust = 0))
save_png(p, "fig06_annual_horizon_error.png", width = 12.2, height = 7.6, dpi = 220)

# ---------------- Figure 7: abrupt-event proxy: AUROC and recall ----------------
a <- read_m2("abrupt_event_metrics.csv") |>
  mutate(indicator = factor(indicator, levels = INDS),
         model = factor(model, levels = MODEL_ORDER),
         model_axis = factor(MODEL_LABEL[as.character(model)],
                            levels = MODEL_LABEL[MODEL_ORDER]))

p_auc <- ggplot(a, aes(indicator, model_axis, fill = auroc)) +
  geom_tile(colour = "white", linewidth = 0.55) +
  geom_text(aes(label = sprintf("%.2f", auroc), colour = auroc > 0.94),
            size = 3.4, family = FONT, show.legend = FALSE) +
  scale_fill_distiller(palette = "YlGnBu", direction = 1,
                       limits = c(0.85, 1), name = "AUROC") +
  scale_colour_manual(values = c("FALSE" = "#111827", "TRUE" = "white")) +
  scale_x_discrete(labels = ind_lab) +
  scale_y_discrete(limits = rev(unname(MODEL_LABEL[MODEL_ORDER]))) +
  labs(title = "(a) 极端月事件的 AUROC", x = NULL, y = NULL) +
  theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank(),
        axis.text.x = element_text(size = 9),
        plot.title = ggtext::element_markdown(face = "bold", size = 13.5),
        legend.position = "right")

p_recall <- ggplot(a, aes(indicator, recall_at_fpr10, fill = model)) +
  geom_col(position = position_dodge(width = 0.80), width = 0.74, alpha = 0.90) +
  scale_fill_manual(values = MODEL_COL, breaks = MODEL_ORDER, labels = MODEL_LABEL) +
  scale_x_discrete(labels = ind_lab) +
  scale_y_continuous(limits = c(0, 1), breaks = seq(0, 1, 0.2), expand = expansion(mult = c(0, 0.02))) +
  labs(title = "(b) 极端月事件的召回率", x = NULL, y = "召回率（FPR ≤ 10%）") +
  theme(panel.grid.major.x = element_blank(),
        plot.title = ggtext::element_markdown(face = "bold", size = 13.5),
        legend.position = "bottom", legend.title = element_blank(),
        legend.text = element_text(size = 8.7), legend.key.size = unit(4, "mm")) +
  guides(fill = guide_legend(nrow = 1))

p <- (p_auc | p_recall) + plot_layout(widths = c(1.05, 1)) +
  plot_annotation(
    title = "月际速率的突变响应代理评估（以训练期 P95|Δ| 为极端事件阈值）",
    theme = theme(plot.title = ggtext::element_markdown(face = "bold", size = 15, colour = "#111827"))
  )
save_png(p, "fig07_abrupt_response.png", width = 13.8, height = 5.2, dpi = 220)
