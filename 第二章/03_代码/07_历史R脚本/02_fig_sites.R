source("第二章/03_代码/07_历史R脚本/01_common.R")

sites <- readr::read_csv(file.path(R_IN, "all_sites_coords.csv"), show_col_types = FALSE) |>
  mutate(group = factor(
    ifelse(Site %in% read_revised("sample_sites.csv")$Site,
           "Long-record analysis lakes (n=155)",
           "Excluded monitoring sites (n=217)"),
    levels = c("Excluded monitoring sites (n=217)",
               "Long-record analysis lakes (n=155)")
  ))
s_sf <- pts_sf(sites)

p <- base_china() +
  geom_sf(data = s_sf, aes(colour = group), size = 0.78, stroke = 0) +
  scale_colour_manual(values = c("Excluded monitoring sites (n=217)" = "#BDBDBD",
                                 "Long-record analysis lakes (n=155)" = "#1F78B4")) +
  guides(colour = guide_legend(override.aes = list(size = 3))) +
  labs(title = "Spatial distribution of the 372 monitoring sites, China")

p <- add_scalebar(p)
p <- add_inset(p)

save_png(p, "fig_sites.png", width = 10.5, height = 9.2, dpi = 220)
