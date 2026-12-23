options(stringsAsFactors = FALSE)
suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
  library(tidyr)
  library(readr)
  library(patchwork)
  library(sf)
  library(scales)
  library(ggrepel)
  library(systemfonts)
  library(ragg)
  library(ggspatial)
})
suppressMessages(sf::sf_use_s2(FALSE))

ROOT <- normalizePath(".")
FIG_DIR <- file.path(ROOT, "第二章", "图件", "_trim_R")
if (!dir.exists(FIG_DIR)) dir.create(FIG_DIR, recursive = TRUE)
R_IN <- file.path(ROOT, "第二章", "02_数据", "制图输入")

FONT <- "Microsoft YaHei"
if (!any(grepl("Microsoft YaHei", systemfonts::system_fonts()$family, ignore.case = TRUE))) {
  FONT <- "SimHei"
}

theme_set(
  theme_bw(base_size = 12, base_family = FONT) +
    theme(
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(colour = "#E6E6E6", linewidth = 0.25),
      panel.border = element_rect(colour = "#777777", linewidth = 0.3),
      strip.background = element_rect(fill = "#F2F2F2", colour = "#888888", linewidth = 0.3),
      strip.text = element_text(face = "bold", size = 10.5),
      legend.position = "bottom",
      legend.key.height = unit(0.42, "cm"),
      legend.key.width = unit(0.55, "cm"),
      legend.text = element_text(size = 9),
      plot.title = element_text(face = "bold", size = 14, hjust = 0),
      plot.subtitle = element_text(size = 10, hjust = 0),
      axis.title = element_text(size = 10.5),
      axis.text = element_text(size = 9.5)
    )
)

IND_COL <- c(WT = "#D95F02", DO = "#1F78B4", TN = "#33A02C", TP = "#7B3294")
IND_CN <- c(WT = "水温", DO = "溶解氧", TN = "总氮", TP = "总磷")
IND_EN <- c(WT = "Water temperature", DO = "Dissolved oxygen",
            TN = "Total nitrogen", TP = "Total phosphorus")
IND_UNIT <- c(WT = "°C", DO = "mg/L", TN = "mg/L", TP = "mg/L")
INDS <- c("WT", "DO", "TN", "TP")
CL_COL <- c("平稳型" = "#2CA25F", "高波动型" = "#E66101")
CL_NAME <- c("1" = "平稳型", "0" = "高波动型")

save_png <- function(plot, rel_path, width, height, dpi = 200) {
  out <- file.path(FIG_DIR, rel_path)
  dir.create(dirname(out), recursive = TRUE, showWarnings = FALSE)
  ggsave(out, plot = plot, width = width, height = height, units = "in",
         dpi = dpi, bg = "white", device = ragg::agg_png, limitsize = FALSE)
  message("saved ", out)
  invisible(out)
}

read_revised <- function(name, ...) {
  readr::read_csv(file.path(ROOT, "第二章", "02_数据", "分析结果", name),
                  show_col_types = FALSE, ...)
}

# ---- China map helpers ------------------------------------------------------
AEA <- "+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"

china_ll <- sf::st_read(file.path(ROOT, "第二章", "03_代码", "06_历史绘图脚本与底图", "china.json"), quiet = TRUE)
if (is.na(sf::st_crs(china_ll))) sf::st_crs(china_ll) <- 4326
china_sf <- sf::st_transform(china_ll, AEA)

# The source GeoJSON has a few invalid rings, so avoid st_crop/intersection;
# draw the full province set and clip to the desired lon/lat window with
# coord_sf.  Limits are obtained by projecting the window corners.
map_window <- function(xmin, xmax, ymin, ymax) {
  p <- rbind(c(xmin, ymin), c(xmax, ymin), c(xmin, ymax), c(xmax, ymax)) |>
    as.data.frame() |> setNames(c("lon", "lat")) |>
    sf::st_as_sf(coords = c("lon", "lat"), crs = 4326) |>
    sf::st_transform(sf::st_crs(AEA))
  xy <- sf::st_coordinates(p)
  list(x = range(xy[, 1]), y = range(xy[, 2]))
}
china_inset <- china_sf
# Keep mainland/Hainan/Taiwan in the main panel; small South China Sea
# islands (which belong in the inset) are filtered out by polygon centroid.
china_parts <- suppressWarnings(sf::st_cast(china_ll, "POLYGON"))
cent_xy <- suppressWarnings(sf::st_coordinates(sf::st_centroid(china_parts)))
china_main <- sf::st_transform(china_parts[cent_xy[, 2] > 17.3, ], AEA)
main_lim <- map_window(73.2, 135.5, 15.5, 54.0)
inset_lim <- map_window(105, 125, 2, 26)
MAP_X <- main_lim$x
MAP_Y <- main_lim$y

theme_map <- theme_void(base_family = FONT) +
  theme(
    panel.background = element_rect(fill = "white", colour = NA),
    panel.border = element_rect(colour = "#444444", fill = NA, linewidth = 0.35),
    plot.title = element_text(face = "bold", size = 14, hjust = 0),
    plot.subtitle = element_text(size = 9.5, hjust = 0),
    legend.position = "bottom",
    legend.title = element_blank(),
    legend.text = element_text(size = 8.5),
    legend.key.height = unit(0.35, "cm"),
    legend.key.width = unit(0.45, "cm"),
    plot.margin = margin(4, 4, 2, 4)
  )

base_china <- function() {
  ggplot() +
    geom_sf(data = china_main, fill = "white", colour = "#8A8F99",
            linewidth = 0.18, inherit.aes = FALSE) +
    coord_sf(crs = sf::st_crs(AEA), xlim = MAP_X, ylim = MAP_Y,
             expand = FALSE, datum = NA) +
    theme_map
}

pts_sf <- function(df, crs_in = 4326) {
  sf::st_as_sf(df, coords = c("Longitude", "Latitude"), crs = crs_in,
               remove = FALSE) |>
    sf::st_transform(sf::st_crs(AEA))
}

add_scalebar <- function(p, text_size = 2.3) {
  p + ggspatial::annotation_scale(
    location = "bl", width_hint = 0.22, height = unit(0.10, "cm"),
    pad_x = unit(0.18, "cm"), pad_y = unit(0.18, "cm"),
    text_cex = text_size / 5, text_family = FONT, text_col = "#222222",
    line_col = "#333333", line_width = 0.4
  )
}

inset_plot <- function() {
  ggplot() +
    geom_sf(data = china_inset, fill = "white", colour = "#8A8F99",
            linewidth = 0.15, inherit.aes = FALSE) +
    coord_sf(crs = sf::st_crs(AEA),
             xlim = inset_lim$x,
             ylim = inset_lim$y,
             expand = FALSE, datum = NA) +
    theme_void() +
    theme(
      panel.background = element_rect(fill = "white", colour = NA),
      panel.border = element_rect(colour = "#444444", fill = NA, linewidth = 0.3),
      plot.margin = margin(0, 0, 0, 0)
    )
}

add_inset <- function(p, left = 0.79, bottom = 0.035, right = 0.975, top = 0.27) {
  cowplot::ggdraw(p) +
    cowplot::draw_plot(inset_plot(), x = left, y = bottom,
                       width = right - left, height = top - bottom)
}

wrap_legend_bottom <- function(p) {
  p + theme(legend.position = "bottom")
}

date_breaks_year <- function() {
  scale_x_date(date_breaks = "1 year", date_labels = "%Y",
               expand = expansion(mult = c(0.01, 0.01)))
}
