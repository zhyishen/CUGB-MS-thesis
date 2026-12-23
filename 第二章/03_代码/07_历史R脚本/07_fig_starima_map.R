source("第二章/03_代码/07_历史R脚本/01_common.R")

r2 <- read_revised("starima_r2_by_lake.csv") |>
  mutate(indicator = factor(indicator, levels = INDS))
coord <- read_revised("sample_sites.csv") |> select(Site, Longitude, Latitude)
r2 <- r2 |> left_join(coord, by = "Site") |> pts_sf()

bin_levels <- c("<0", "0.0–0.2", "0.2–0.4", "0.4–0.6", "0.6–0.8", "0.8–1.0")
bin_cols <- c("<0" = "#BDBDBD", "0.0–0.2" = "#CB181D",
              "0.2–0.4" = "#FD8D3C", "0.4–0.6" = "#FEE08B",
              "0.6–0.8" = "#A6D96A", "0.8–1.0" = "#2CA25F")
r2 <- r2 |>
  mutate(r2bin = cut(R2_one_step, breaks = c(-Inf, 0, 0.2, 0.4, 0.6, 0.8, 1.0001),
                     labels = bin_levels, right = FALSE))

letters4 <- letters[1:4]
pairs <- vector("list", 4)

for (j in seq_along(INDS)) {
  ind <- INDS[j]
  g <- r2 |> filter(indicator == ind)
  med <- median(g$R2_one_step)
  neg <- sum(g$R2_one_step < 0)

  pmap <- base_china() +
    geom_sf(data = g, aes(fill = r2bin), shape = 21, size = 0.95,
            colour = "#444444", stroke = 0.25, show.legend = FALSE) +
    scale_fill_manual(values = bin_cols, drop = FALSE) +
    labs(
      title = paste0("(", letters4[j], ") ", IND_CN[ind], "（", ind, "）"),
      subtitle = sprintf("STAR(1) one-step fit: %s\nper-lake R², median=%.2f; gray = R²<0, n=%d",
                         IND_EN[ind], med, neg)
    )
  pmap <- add_scalebar(pmap) |> add_inset()

  cnt <- sf::st_drop_geometry(g) |> count(r2bin, .drop = FALSE)
  cnt$r2bin <- factor(cnt$r2bin, levels = bin_levels)
  pbar <- ggplot(cnt, aes(x = n, y = r2bin, fill = r2bin)) +
    geom_col(width = 0.76, colour = "#555555", linewidth = 0.25, show.legend = FALSE) +
    geom_text(aes(label = n), hjust = -0.18, size = 2.7, family = FONT) +
    scale_fill_manual(values = bin_cols, drop = FALSE) +
    scale_x_continuous(expand = expansion(mult = c(0, 0.18))) +
    scale_y_discrete(limits = rev(bin_levels)) +
    labs(title = "per-lake R² bins", x = "No. of lakes", y = NULL) +
    theme(
      axis.text.y = element_text(size = 8.2),
      axis.text.x = element_text(size = 7.5),
      plot.title = element_text(size = 10, face = "bold"),
      plot.margin = margin(6, 3, 4, 2)
    )

  pairs[[j]] <- pmap + pbar + plot_layout(widths = c(1, 0.42))
}

p <- wrap_plots(pairs, ncol = 2)
save_png(p, "step4_starima/fig_starima_4in1.png", width = 18.5, height = 15.2, dpi = 180)
