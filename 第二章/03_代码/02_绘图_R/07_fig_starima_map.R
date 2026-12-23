source("第二章/03_代码/02_绘图_R/01_common.R")

r2 <- read_revised("starima_r2_by_lake.csv") |>
  mutate(indicator = factor(indicator, levels = INDS))
coord <- read_revised("sample_sites.csv") |> select(Site, Longitude, Latitude)
r2 <- r2 |> left_join(coord, by = "Site") |> pts_sf()

bin_levels <- c("<0", "0.0–0.2", "0.2–0.4", "0.4–0.6", "0.6–0.8", "0.8–1.0")
bin_cols <- c("<0" = "#AEB6C1", "0.0–0.2" = "#B2182B",
              "0.2–0.4" = "#EF8A62", "0.4–0.6" = "#E8F1F5",
              "0.6–0.8" = "#92C5DE", "0.8–1.0" = "#1B7837")
r2 <- r2 |>
  mutate(r2bin = cut(R2_one_step, breaks = c(-Inf, 0, 0.2, 0.4, 0.6, 0.8, 1.0001),
                     labels = bin_levels, right = FALSE))

letters4 <- letters[1:4]
plots <- vector("list", 4)

for (j in seq_along(INDS)) {
  ind <- INDS[j]
  g <- r2 |> filter(indicator == ind)
  med <- median(g$R2_one_step)
  neg <- sum(g$R2_one_step < 0)

  p <- base_china(label_size = 4.2) +
    geom_sf(data = g, aes(fill = r2bin), shape = 21, size = 2.9,
            colour = "#455364", stroke = 0.26, show.legend = (j == 1)) +
    scale_fill_manual(values = bin_cols, drop = FALSE, name = "逐湖 R²") +
    guides(fill = guide_legend(
      nrow = 1, byrow = TRUE,
      override.aes = list(shape = 21, size = 4.3, colour = "#455364", stroke = 0.26)
    )) +
    labs(title = ind_title(ind, letters4[j]),
         subtitle = sprintf("含固定效应组内 R² · 中位数 %.2f · R²<0 的湖泊 %d 个", med, neg))
  p <- finalize_map(p)
  p <- add_scalebar(p) |> add_inset()
  plots[[j]] <- p
}

p <- wrap_plots(plots, ncol = 2) + plot_layout(guides = "collect") &
  theme(legend.position = "bottom")
save_png(p, "step4_starima/fig_starima_4in1.png",
         width = 14.2, height = 9.8, dpi = 220)
