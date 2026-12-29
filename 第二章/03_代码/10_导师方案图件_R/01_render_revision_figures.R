source("第二章/03_代码/02_绘图_R/01_common.R")

SCI <- file.path(ROOT, "第二章", "02_数据", "导师方案重算")
read_sci <- function(name) readr::read_csv(file.path(SCI, name), show_col_types = FALSE)
out_dir <- "导师方案_20261227"

ind_cn_title <- function(ind) {
  paste0("<span style='color:", IND_COL[[ind]], "'>●</span> ",
         IND_CN[[ind]], "（", ind, "）")
}

# 1. Analysis-flow diagram removed from the current chapter (2026-12-29).

# ===========================================================================
# 2. Data-quality counts (single observed-data scheme)
# ===========================================================================
qs <- read_sci("lake_quality_summary.csv")
qs_long <- qs |>
  select(indicator, A_no_observation, A_below_half_coverage) |>
  pivot_longer(-indicator, names_to = "type", values_to = "n") |>
  mutate(
    indicator = factor(indicator, levels = INDS),
    type = factor(
      type,
      levels = c("A_no_observation", "A_below_half_coverage"),
      labels = c("湖内站点全缺测", "有效站点不足半数")
    )
  )
p_quality <- ggplot(qs_long, aes(indicator, n, fill = type)) +
  geom_col(position = position_dodge(width = 0.78), width = 0.70) +
  geom_text(aes(label = n), position = position_dodge(width = 0.78),
            vjust = -0.25, size = 3.4, colour = "#374151") +
  scale_fill_manual(values = c("湖内站点全缺测" = "#8793A3",
                               "有效站点不足半数" = "#D97706")) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.12))) +
  labs(
    title = "75 个湖泊月值的缺测构成",
    subtitle = "站点物理越界置缺、统计异常保留标记；湖泊月值在有效站点≥半数时取中位；缺测不作插补",
    x = NULL, y = "湖泊—指标—月单元数", fill = NULL
  )
save_png(p_quality, file.path(out_dir, "fig_quality_A.png"), width = 10, height = 5.5, dpi = 220)

# ===========================================================================
# 3. Seasonal and interannual series
# ===========================================================================
ms <- read_sci("monthly_series_A.csv") |>
  mutate(date = as.Date(date), indicator = factor(indicator, levels = INDS))
des <- read_sci("descriptive_seasonal_A.csv")
season_plots <- vector("list", 4)
for (j in seq_along(INDS)) {
  ind <- INDS[j]
  q <- ms |> filter(indicator == ind)
  lab <- des |> filter(indicator == ind)
  p <- ggplot(q, aes(date, mean_A)) +
    geom_ribbon(aes(ymin = p10_A, ymax = p90_A), fill = IND_COL[[ind]],
                alpha = 0.19, colour = NA) +
    geom_line(colour = IND_COL[[ind]], linewidth = 0.72) +
    scale_x_date(date_breaks = "1 year", date_labels = "%Y") +
    labs(
      title = ind_cn_title(ind),
    subtitle = sprintf("75 湖泊 · 季节振幅 %.3g %s · 峰值 %d 月 · 年均范围 %.3g～%.3g",
                         lab$seasonal_amplitude, IND_UNIT[[ind]], lab$peak_month,
                         lab$annual_min, lab$annual_max),
      x = if (j > 2) "月份" else NULL,
      y = paste0(IND_CN[[ind]], "（", IND_UNIT[[ind]], "）")
    ) +
    theme(plot.subtitle = element_text(size = 9.0, colour = "#5F6B7A"))
  season_plots[[j]] <- p
}
p_season <- wrap_plots(season_plots, ncol = 2)
save_png(p_season, file.path(out_dir, "fig_seasonal_A.png"), width = 15, height = 10, dpi = 220)

# ===========================================================================
# 4. Seasonal Sen effect map (A scheme)
# ===========================================================================
trend <- read_sci("trend_seasonal_sen_A.csv")
trend <- trend |>
  mutate(indicator = factor(indicator, levels = INDS),
         sig = factor(q75 < 0.05, levels = c(FALSE, TRUE)))
letters4 <- letters[1:4]
sen_plots <- vector("list", 4)
for (j in seq_along(INDS)) {
  ind <- INDS[j]
  g <- trend |> filter(indicator == ind)
  g_sf <- pts_sf(g)
  lim <- max(abs(g$seasonal_sen_year), na.rm = TRUE)
  if (lim == 0) lim <- 1
  ns <- sum(g$q75 < 0.05)
  pos <- sum(g$seasonal_sen_year > 0)
  neg <- sum(g$seasonal_sen_year < 0)
  zero <- sum(g$seasonal_sen_year == 0)
  ps <- base_china(label_size = 4.0) +
    geom_sf(data = g_sf, aes(fill = seasonal_sen_year, colour = sig, size = sig),
            shape = 21, stroke = 0.30) +
    scale_fill_gradient2(low = "#0072B2", mid = "#F7F9FC", high = "#D55E00",
                         midpoint = 0, limits = c(-lim, lim),
                         breaks = c(-lim, 0, lim),
                         labels = c(sprintf("%.3g", -lim), "0", sprintf("%.3g", lim)),
                         name = paste0("季节 Sen（", IND_UNIT[[ind]], "/年）"),
                         guide = guide_colourbar(
                           barwidth = unit(3.8, "cm"), barheight = unit(0.32, "cm"),
                           title.position = "top", title.hjust = 0.5
                         )) +
    scale_colour_manual(values = c("FALSE" = "#AAB4C2", "TRUE" = "#172B3A"),
                        drop = FALSE, guide = "none") +
    scale_size_manual(values = c("FALSE" = 1.75, "TRUE" = 3.15),
                      drop = FALSE, guide = "none") +
    labs(
      title = ind_title(ind, letters4[j]),
      subtitle = sprintf("中位 %+.3g/年 · 正/零/负 = %d/%d/%d · q75 显著 %d/75",
                         median(g$seasonal_sen_year), pos, zero, neg, ns)
    )
  ps <- finalize_map(ps) |> add_scalebar() |> add_inset()
  sen_plots[[j]] <- ps
}
p_sen <- wrap_plots(sen_plots, ncol = 2)
save_png(p_sen, file.path(out_dir, "fig_sen_A.png"), width = 14.2, height = 10.8, dpi = 220)

# ===========================================================================
# 5. Direction stability (leave-one-year-out)
# ===========================================================================
stab <- trend |>
  mutate(
    sign = case_when(
      seasonal_sen_year > 0 & all_positive_after_omitting_any_year ~ "稳定正",
      seasonal_sen_year > 0 ~ "正向但不稳定",
      seasonal_sen_year == 0 ~ "零斜率",
      seasonal_sen_year < 0 & !all_negative_after_omitting_any_year ~ "负向但不稳定",
      seasonal_sen_year < 0 ~ "稳定负",
      TRUE ~ "零斜率"
    ),
    sign = factor(sign, levels = c("稳定正", "正向但不稳定", "零斜率",
                                   "负向但不稳定", "稳定负"))
  ) |>
  count(indicator, sign) |>
  mutate(indicator = factor(indicator, levels = rev(INDS)))
p_stab <- ggplot(stab, aes(indicator, n, fill = sign)) +
  geom_col(width = 0.62, colour = "white", linewidth = 0.25) +
  geom_text(aes(label = ifelse(n >= 10, n, "")),
            position = position_stack(vjust = 0.5), size = 3.3,
            colour = "white", fontface = "bold") +
  scale_fill_manual(values = c("稳定正" = "#D55E00",
                               "正向但不稳定" = "#F2B27A",
                               "零斜率" = "#D7DCE3",
                               "负向但不稳定" = "#8FC3E8",
                               "稳定负" = "#0072B2")) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.05))) +
  labs(
    title = "季节 Sen 的方向及逐年剔除稳定性",
    subtitle = "稳定 = 任意删除一年后，全部剩余年份的斜率仍保持同一符号；共75个湖泊",
    x = NULL, y = "湖泊数", fill = NULL
  ) +
  theme(legend.position = "bottom")
save_png(p_stab, file.path(out_dir, "fig_stability_A.png"), width = 11.5, height = 6.2, dpi = 220)

# ===========================================================================
# 6. Trend-method and inference sensitivity
# ===========================================================================
method_map <- c(
  M1_raw_MK = "原始MK", M2_simple_PW = "简单PW", M3_TFPW = "TFPW",
  M4_seasonal_MK = "季节MK", M5_Hamed_Rao = "Hamed-Rao"
)
ms_s <- read_sci("trend_method_summary.csv") |>
  filter(scheme == "A", adjustment == "q75") |>
  transmute(indicator, method = unname(method_map[method]), n = n_significant)
ms_exact <- read_sci("trend_exact_summary.csv") |>
  filter(adjustment == "q75") |>
  transmute(indicator, method = "整年置换", n = n_significant)
ms_hs <- read_sci("seasonal_HS1984_summary.csv") |>
  filter(scheme == "A", adjustment == "q75") |>
  transmute(indicator, method = "跨月协方差", n = n_significant)
method_all <- bind_rows(ms_s, ms_exact, ms_hs) |>
  mutate(
    indicator = factor(indicator, levels = INDS),
    method = factor(method, levels = c("原始MK", "简单PW", "TFPW", "季节MK",
                                       "Hamed-Rao", "整年置换", "跨月协方差"))
  )
pa <- ggplot(method_all, aes(method, n, colour = indicator, group = indicator)) +
  geom_line(linewidth = 0.45, alpha = 0.55) +
  geom_point(size = 2.1) +
  geom_text(aes(label = n), vjust = -0.65, size = 2.75, show.legend = FALSE) +
  facet_wrap(~indicator, nrow = 1, labeller = as_labeller(c(
    WT = "水温 WT", DO = "溶解氧 DO", TN = "总氮 TN", TP = "总磷 TP"
  ))) +
  scale_colour_manual(values = IND_COL, guide = "none") +
  scale_y_continuous(limits = c(0, 80), breaks = seq(0, 75, 25),
                     expand = expansion(mult = c(0, 0.03))) +
  labs(
    title = "不同趋势检验与多重校正下 q75 < 0.05 的湖泊数",
    subtitle = "五种MK敏感性方法、整年置换及跨月协方差校正；每指标一个检验族（75个湖泊）",
    x = NULL, y = "显著湖泊数"
  ) +
  theme(axis.text.x = element_text(angle = 32, hjust = 1, size = 8.0),
        strip.text = element_text(size = 9.3))

save_png(pa, file.path(out_dir, "fig_sensitivity_A.png"), width = 14.5, height = 6.2, dpi = 220)

# ===========================================================================
# 7. Exploratory LISA maps and global Moran annotation
# ===========================================================================
lisa <- read_sci("spatial_lisa_K5.csv") |>
  mutate(indicator = factor(indicator, levels = INDS))
gm <- read_sci("spatial_moran_global.csv") |>
  filter(weight == "K5") |>
  select(indicator, moran_I, permutation_p)
lisa_plots <- vector("list", 4)
quad_levels <- c("HH", "LL", "HL", "LH", "FDR不显著")
quad_labels <- c(HH = "高—高（HH）", LL = "低—低（LL）",
                 HL = "高—低（HL）", LH = "低—高（LH）", "FDR不显著" = "FDR不显著")
for (j in seq_along(INDS)) {
  ind <- INDS[j]
  g <- lisa |> filter(indicator == ind)
  g$class <- ifelse(g$q_BH75 < 0.05, g$quadrant, "FDR不显著")
  g$class <- factor(g$class, levels = quad_levels)
  g$sig <- factor(g$q_BH75 < 0.05, levels = c(FALSE, TRUE))
  gs <- pts_sf(g)
  gm_i <- gm |> filter(indicator == ind)
  raw_n <- sum(g$p_conditional < 0.05)
  fdr_n <- sum(g$q_BH75 < 0.05)
  p_txt <- if (gm_i$permutation_p < 0.001) "P<0.001" else sprintf("P=%.3f", gm_i$permutation_p)
  base <- base_china(label_size = 4.0) +
    geom_sf(data = gs, aes(colour = class), shape = 16,
            size = 1.65, alpha = 0.85) +
    geom_sf(data = gs |> filter(q_BH75 < 0.05),
            aes(colour = class), shape = 16, size = 3.35) +
    scale_colour_manual(
      values = c("HH" = "#D55E00", "LL" = "#0072B2", "HL" = "#E69F00",
                 "LH" = "#56B4E9", "FDR不显著" = "#D9DEE5"),
      labels = quad_labels, drop = FALSE,
      guide = if (j == 1) "legend" else "none"
    ) +
    labs(
      title = ind_title(ind, letters4[j]),
      subtitle = sprintf("K5 Moran I = %.3f（%s）· 原P<0.05: %d个 · FDR q<0.05: %d个",
                         gm_i$moran_I, p_txt, raw_n, fdr_n)
    )
  if (j == 1) {
    base <- base + guides(
      colour = guide_legend(
        nrow = 2, title = "探索性LISA象限",
        override.aes = list(size = 3.0)
      )
    )
  }
  sig_g <- gs |> filter(q_BH75 < 0.05)
  if (nrow(sig_g) > 0) {
    xy_lab <- sf::st_coordinates(sig_g)
    lab_df <- data.frame(
      Site = sf::st_drop_geometry(sig_g)$waterbody_name,
      x = xy_lab[, 1], y = xy_lab[, 2]
    )
    base <- base + ggrepel::geom_text_repel(
      data = lab_df, aes(x = x, y = y, label = Site), inherit.aes = FALSE,
      size = 2.55, family = FONT,
      seed = 20261227, max.overlaps = 30, box.padding = 0.30,
      point.padding = 0.22, min.segment.length = 0, colour = "#111827"
    )
  }
  base <- finalize_map(base) |> add_scalebar() |> add_inset()
  lisa_plots[[j]] <- base
}
p_lisa <- wrap_plots(lisa_plots, ncol = 2) +
  plot_layout(guides = "collect") &
  theme(legend.position = "bottom")
save_png(p_lisa, file.path(out_dir, "fig_lisa_A.png"), width = 14.2, height = 11.0, dpi = 220)

# ===========================================================================
# 8. Nested STAR fit, incremental value, and strict validation
# ===========================================================================
fit <- read_sci("star_nested_fit.csv")
k5 <- fit |>
  filter(weight == "K5", model %in% c("FE1", "FE2", "AR", "STAR")) |>
  mutate(model = factor(model, levels = c("FE1", "FE2", "AR", "STAR")))

pa2 <- ggplot(k5, aes(model, R2_within, colour = indicator, group = indicator)) +
  geom_line(linewidth = 0.55, alpha = 0.8) +
  geom_point(size = 2.3) +
  scale_colour_manual(values = IND_COL, labels = IND_CN, name = NULL) +
  scale_x_discrete(labels = c(FE1 = "FE1\n湖泊", FE2 = "FE2\n湖泊+月",
                              AR = "AR(1)", STAR = "STAR(1)")) +
  scale_y_continuous(breaks = seq(0, 1, 0.2), limits = c(-0.02, 1.02)) +
  labs(
    title = "(a) 嵌套模型的组内 R²",
    subtitle = "75个湖泊的观测完整转移行；K5下各指标n=6,161/6,702/6,710/6,636",
    x = "逐步加入的结构", y = "组内 R²"
  )

delta <- fit |>
  filter(weight == "K5", model %in% c("AR", "STAR")) |>
  select(indicator, model, R2_within) |>
  pivot_wider(names_from = model, values_from = R2_within) |>
  mutate(delta = STAR - AR, indicator = factor(indicator, levels = INDS))
pb2 <- ggplot(delta, aes(indicator, delta, fill = indicator)) +
  geom_col(width = 0.58, show.legend = FALSE) +
  geom_text(aes(label = sprintf("%+.3f", delta)), vjust = -0.3, size = 3.2) +
  scale_fill_manual(values = IND_COL) +
  scale_y_continuous(limits = c(0, 0.0065), breaks = seq(0, 0.006, 0.002),
                     expand = expansion(mult = c(0, 0.04))) +
  labs(
    title = "(b) 加入邻站滞后后的组内 R² 增量",
    subtitle = "STAR(1) − AR(1)；同一观测完整转移集，K=5反距离权重",
    x = NULL, y = "Δ 组内 R²"
  )

strict <- read_sci("star_strict_validation_75.csv") |>
  filter(path == "one_step", model %in% c("AR", "STAR")) |>
  select(indicator, model, R2_overall, R2_within) |>
  pivot_longer(c(R2_overall, R2_within), names_to = "metric", values_to = "R2") |>
  mutate(indicator = factor(indicator, levels = INDS),
         metric = factor(metric, levels = c("R2_overall", "R2_within"),
                         labels = c("总体 R²", "组内 R²")))
pc2 <- ggplot(strict, aes(indicator, R2, fill = model)) +
  geom_hline(yintercept = 0, colour = "#6B7280", linewidth = 0.35) +
  geom_col(position = position_dodge(width = 0.74), width = 0.68) +
  geom_text(aes(label = sprintf("%.2f", R2)),
            position = position_dodge(width = 0.74), vjust = ifelse(strict$R2 >= 0, -0.25, 1.1),
            size = 2.7, show.legend = FALSE) +
  facet_wrap(~metric, nrow = 1) +
  scale_fill_manual(values = c(AR = "#7B8798", STAR = "#7A4C8A"), name = NULL) +
  scale_y_continuous(limits = c(-0.52, 1.04), breaks = seq(-0.4, 1, 0.2)) +
  labs(
    title = "(c) 2023年一步条件时间验证",
    subtitle = "训练期至上端2022年12月；目标用实测值，输入仅按历史信息前向填补；75湖泊固定样本",
    x = NULL, y = "R²"
  ) +
  theme(legend.position = "bottom")

p_star <- (pa2 | pb2) / pc2 + plot_layout(heights = c(1, 1.15))
save_png(p_star, file.path(out_dir, "fig_star_increment_A.png"), width = 14.8, height = 10.0, dpi = 220)

message("mentor-scheme figures rendered")
