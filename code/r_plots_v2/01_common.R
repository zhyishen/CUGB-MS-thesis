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
  library(ggtext)
  library(ggridges)
  library(grid)
})
suppressMessages(sf::sf_use_s2(FALSE))

ROOT <- normalizePath(".")
FIG_DIR <- file.path(ROOT, "figs", "chapter2", "_trim_R2")
if (!dir.exists(FIG_DIR)) dir.create(FIG_DIR, recursive = TRUE)
R_IN <- file.path(ROOT, "analysis_output", "r_inputs")

FONT <- "Microsoft YaHei"
if (!any(grepl("Microsoft YaHei", systemfonts::system_fonts()$family, ignore.case = TRUE))) {
  FONT <- "SimHei"
}

# Colour-blind-friendly, journal-ready palette (Okabe-Ito for indicators).
IND_COL <- c(WT = "#E69F00", DO = "#0072B2", TN = "#009E73", TP = "#CC79A7")
IND_CN <- c(WT = "水温", DO = "溶解氧", TN = "总氮", TP = "总磷")
IND_EN <- c(WT = "Water temperature", DO = "Dissolved oxygen",
            TN = "Total nitrogen", TP = "Total phosphorus")
IND_UNIT <- c(WT = "°C", DO = "mg/L", TN = "mg/L", TP = "mg/L")
INDS <- c("WT", "DO", "TN", "TP")
CL_COL <- c("平稳型" = "#2A9D8F", "高波动型" = "#E76F51")
CL_NAME <- c("1" = "平稳型", "0" = "高波动型")
TREND_COL <- c(increasing = "#D55E00", decreasing = "#0072B2", none = "#BFC8D4")

theme_set(
  theme_minimal(base_size = 12.5, base_family = FONT) +
    theme(
      text = element_text(colour = "#1F2937"),
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(colour = "#E6EBF1", linewidth = 0.22),
      panel.grid.major.x = element_line(colour = "#F0F3F6", linewidth = 0.18),
      axis.line = element_line(colour = "#9AA6B5", linewidth = 0.3),
      axis.ticks = element_line(colour = "#9AA6B5", linewidth = 0.25),
      axis.ticks.length = unit(1.5, "mm"),
      axis.title = element_text(size = 10.5, colour = "#374151"),
      axis.text = element_text(size = 9.5, colour = "#4B5563"),
      plot.title = ggtext::element_markdown(face = "bold", size = 15,
                                            colour = "#111827", lineheight = 1.15,
                                            margin = margin(b = 4)),
      plot.subtitle = element_text(size = 10, colour = "#6B7280", lineheight = 1.15,
                                   margin = margin(b = 6)),
      plot.caption = element_text(size = 9, colour = "#6B7280", hjust = 0),
      plot.title.position = "plot", plot.caption.position = "plot",
      legend.position = "bottom",
      legend.title = element_text(face = "bold", size = 10),
      legend.text = element_text(size = 9.5),
      legend.key.height = unit(0.36, "cm"), legend.key.width = unit(0.45, "cm"),
      strip.text = element_text(face = "bold", size = 10.5, colour = "#1F2937",
                                margin = margin(4, 4, 4, 4)),
      strip.background = element_rect(fill = "#F3F6FA", colour = NA),
      plot.margin = margin(8, 10, 6, 8)
    )
)

save_png <- function(plot, rel_path, width, height, dpi = 200) {
  out <- file.path(FIG_DIR, rel_path)
  dir.create(dirname(out), recursive = TRUE, showWarnings = FALSE)
  ggsave(out, plot = plot, width = width, height = height, units = "in",
         dpi = dpi, bg = "white", device = ragg::agg_png, limitsize = FALSE)
  message("saved ", out)
  invisible(out)
}

read_revised <- function(name, ...) {
  readr::read_csv(file.path(ROOT, "data_revised", name),
                  show_col_types = FALSE, ...)
}

ind_title <- function(ind, letter = NULL, prefix = "") {
  lab <- sprintf("<span style='color:%s'>●</span> %s（%s）",
                 IND_COL[[ind]], IND_CN[[ind]], ind)
  if (!is.null(letter)) lab <- paste0("(", letter, ") ", lab)
  paste0(prefix, lab)
}

# ---- China map helpers ------------------------------------------------------
AEA <- "+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"

china_ll <- sf::st_read(file.path(ROOT, "code", "plotting", "china.json"), quiet = TRUE)
if (is.na(sf::st_crs(china_ll))) sf::st_crs(china_ll) <- 4326
china_sf <- sf::st_transform(china_ll, AEA)

# Main map extent: mainland + Hainan/Taiwan; South China Sea islands in the inset.
map_window <- function(xmin, xmax, ymin, ymax) {
  pts <- rbind(c(xmin, ymin), c(xmax, ymin), c(xmin, ymax), c(xmax, ymax)) |>
    as.data.frame() |> setNames(c("lon", "lat")) |>
    sf::st_as_sf(coords = c("lon", "lat"), crs = 4326) |>
    sf::st_transform(sf::st_crs(AEA))
  xy <- sf::st_coordinates(pts)
  list(x = range(xy[, 1]), y = range(xy[, 2]))
}
main_lim <- map_window(73.2, 135.5, 15.5, 54.0)
inset_lim <- map_window(105, 125, 2, 26)
MAP_X <- main_lim$x
MAP_Y <- main_lim$y

china_parts <- suppressWarnings(sf::st_cast(china_ll, "POLYGON"))
cent_xy <- suppressWarnings(sf::st_coordinates(sf::st_centroid(china_parts)))
china_main <- sf::st_transform(china_parts[cent_xy[, 2] > 17.3, ], AEA)
china_inset <- china_sf

# Light graticule lines give spatial orientation without heavy axes.
graticule <- suppressWarnings(suppressMessages(
  sf::st_graticule(china_ll, lon = seq(80, 130, 10), lat = seq(20, 50, 10),
                   ndiscr = 120)
))
graticule <- sf::st_transform(graticule, sf::st_crs(AEA))

theme_map <- theme_void(base_family = FONT) +
  theme(
    panel.background = element_rect(fill = "white", colour = NA),
    plot.background = element_rect(fill = "white", colour = NA),
    panel.border = element_rect(colour = "#D5DCE6", fill = NA, linewidth = 0.35),
    plot.title = ggtext::element_markdown(face = "bold", size = 13,
                                          colour = "#111827", lineheight = 1.15,
                                          margin = margin(b = 2)),
    plot.subtitle = element_text(size = 9.2, colour = "#6B7280", lineheight = 1.1,
                                 margin = margin(b = 3)),
    legend.position = "bottom",
    legend.title = element_text(size = 9, face = "bold"),
    legend.text = element_text(size = 8.6),
    legend.key.height = unit(0.34, "cm"), legend.key.width = unit(0.42, "cm"),
    plot.margin = margin(5, 5, 2, 5)
  )

base_china <- function() {
  ggplot() +
    geom_sf(data = graticule, colour = "#DDE4EC", linewidth = 0.16,
            inherit.aes = FALSE) +
    geom_sf(data = china_main, fill = "white", colour = "#9BA8B8",
            linewidth = 0.16, inherit.aes = FALSE) +
    coord_sf(crs = sf::st_crs(AEA), xlim = MAP_X, ylim = MAP_Y,
             expand = FALSE, datum = NA) +
    theme_map
}

pts_sf <- function(df, crs_in = 4326) {
  sf::st_as_sf(df, coords = c("Longitude", "Latitude"), crs = crs_in,
               remove = FALSE) |>
    sf::st_transform(sf::st_crs(AEA))
}

add_scalebar <- function(p, text_size = 2.4) {
  p + ggspatial::annotation_scale(
    location = "bl", width_hint = 0.22, height = unit(0.10, "cm"),
    pad_x = unit(0.18, "cm"), pad_y = unit(0.18, "cm"),
    text_cex = text_size / 5, text_family = FONT, text_col = "#333333",
    line_col = "#333333", line_width = 0.4
  )
}

add_north_arrow <- function(p) {
  p + ggspatial::annotation_north_arrow(
    location = "tl", which_north = "true",
    pad_x = unit(0.25, "cm"), pad_y = unit(0.25, "cm"),
    style = ggspatial::north_arrow_minimal(
      fill = "#334155", line_col = "#334155",
      text_family = FONT, text_size = 7
    ),
    height = unit(0.75, "cm"), width = unit(0.75, "cm")
  )
}

inset_plot <- function() {
  ggplot() +
    geom_sf(data = china_inset, fill = "white", colour = "#9BA8B8",
            linewidth = 0.14, inherit.aes = FALSE) +
    coord_sf(crs = sf::st_crs(AEA),
             xlim = inset_lim$x, ylim = inset_lim$y,
             expand = FALSE, datum = NA) +
    theme_void() +
    theme(
      panel.background = element_rect(fill = "white", colour = NA),
      panel.border = element_rect(colour = "#C9D3DF", fill = NA, linewidth = 0.3),
      plot.margin = margin(0, 0, 0, 0)
    )
}

.inset_grob <- NULL
get_inset_grob <- function() {
  if (is.null(.inset_grob)) {
    f <- tempfile(fileext = ".png")
    ggsave(f, inset_plot(), width = 1.8, height = 1.75, dpi = 220,
           bg = "white", device = ragg::agg_png)
    .inset_grob <<- grid::rasterGrob(png::readPNG(f), interpolate = TRUE)
  }
  .inset_grob
}

add_inset <- function(p) {
  w <- diff(MAP_X)
  h <- diff(MAP_Y)
  p + annotation_custom(
    get_inset_grob(),
    xmin = MAP_X[2] - 0.255 * w, xmax = MAP_X[2] - 0.010 * w,
    ymin = MAP_Y[1] + 0.030 * h, ymax = MAP_Y[1] + 0.270 * h
  )
}

# --- small helpers ----------------------------------------------------------
scale_ind_fill <- function(...) {
  scale_fill_manual(values = IND_COL, ...)
}
