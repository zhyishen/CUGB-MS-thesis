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
FIG_DIR <- file.path(ROOT, "第二章", "图件", "_trim_R2")
if (!dir.exists(FIG_DIR)) dir.create(FIG_DIR, recursive = TRUE)
# Editable vector source keeps a separate working copy of every figure.
SVG_DRAFT_DIR <- file.path(ROOT, "第二章", "交付文档",
                           "第二章R图_可编辑底稿_20261216", "svg")
R_IN <- file.path(ROOT, "通用", "数据", "r_inputs")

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
  # Keep an editable SVG working copy for every generated figure.
  draft <- file.path(SVG_DRAFT_DIR, sub("\\.png$", "\\.svg", rel_path))
  dir.create(dirname(draft), recursive = TRUE, showWarnings = FALSE)
  ggsave(draft, plot = plot, width = width, height = height, units = "in",
         bg = "white", device = svglite::svglite, limitsize = FALSE)
  message("saved editable draft ", draft)
  # Draft-only mode refreshes the SVG source without touching the final PNG.
  if (identical(Sys.getenv("R_FIG_DRAFT_ONLY"), "1")) {
    return(invisible(out))
  }
  ggsave(out, plot = plot, width = width, height = height, units = "in",
         dpi = dpi, bg = "white", device = ragg::agg_png, limitsize = FALSE)
  message("saved ", out)
  invisible(out)
}

read_revised <- function(name, ...) {
  readr::read_csv(file.path(ROOT, "通用", "数据", "data_revised", name),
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

china_ll <- sf::st_read(file.path(ROOT, "通用", "代码", "plotting", "china.json"), quiet = TRUE)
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

# Light graticule lines give spatial orientation.  Draw them across the whole
# lon/lat window (st_graticule alone stops at the China bbox and cannot reach
# the frame edge), then put degree labels at the top/left frame.
make_graticule <- function(lons = seq(80, 130, 10), lats = seq(20, 50, 10)) {
  lines <- list(); attrs <- list(); k <- 0
  for (lon in lons) {
    pts <- sf::st_as_sf(
      data.frame(lon = rep(lon, 260), lat = seq(0, 68, length.out = 260)),
      coords = c("lon", "lat"), crs = 4326
    )
    xy <- sf::st_coordinates(sf::st_transform(pts, sf::st_crs(AEA)))
    k <- k + 1
    lines[[k]] <- sf::st_linestring(xy)
    attrs[[k]] <- data.frame(type = "E", degree = lon)
  }
  for (lat in lats) {
    pts <- sf::st_as_sf(
      data.frame(lon = seq(30, 170, length.out = 400), lat = rep(lat, 400)),
      coords = c("lon", "lat"), crs = 4326
    )
    xy <- sf::st_coordinates(sf::st_transform(pts, sf::st_crs(AEA)))
    k <- k + 1
    lines[[k]] <- sf::st_linestring(xy)
    attrs[[k]] <- data.frame(type = "N", degree = lat)
  }
  sf::st_sf(do.call(rbind, attrs), geometry = sf::st_sfc(lines, crs = sf::st_crs(AEA)))
}

graticule <- make_graticule()

# Longitude labels: where each meridian crosses the top of the frame.
# Latitude labels: placed in a consistent west-side column, using the parallel
# y value at the same inner-x position (50N enters through the top-left corner).
make_graticule_labels <- function() {
  cc <- as.data.frame(sf::st_coordinates(graticule))
  at <- sf::st_drop_geometry(graticule)
  at$L1 <- seq_len(nrow(at))
  dd <- merge(cc, at[, c("L1", "type", "degree")], by = "L1")
  top <- MAP_Y[2]; left <- MAP_X[1]
  dx <- diff(MAP_X); dy <- diff(MAP_Y)
  lx <- list(); ly <- list()

  for (lon in sort(unique(dd$degree[dd$type == "E"]))) {
    p <- dd[dd$type == "E" & dd$degree == lon, c("X", "Y")]
    p <- p[order(p$Y), ]
    for (i in seq_len(nrow(p) - 1)) {
      y1 <- p$Y[i]; y2 <- p$Y[i + 1]
      if ((y1 - top) * (y2 - top) <= 0 && y1 != y2) {
        x <- p$X[i] + (top - y1) * (p$X[i + 1] - p$X[i]) / (y2 - y1)
        if (x > MAP_X[1] && x < MAP_X[2]) {
          lx[[length(lx) + 1]] <- data.frame(
            x = x, y = top - 0.028 * dy, label = paste0(lon, "°E")
          )
          break
        }
      }
    }
  }

  xlat <- left + 0.040 * dx
  for (lat in sort(unique(dd$degree[dd$type == "N"]))) {
    p <- dd[dd$type == "N" & dd$degree == lat, c("X", "Y")]
    p <- p[order(p$X), ]
    y <- approx(p$X, p$Y, xout = xlat, ties = "ordered")$y
    if (is.finite(y)) {
      y <- min(y, top - 0.036 * dy)
      ly[[length(ly) + 1]] <- data.frame(
        x = xlat, y = y, label = paste0(lat, "°N")
      )
    }
  }
  list(lon = do.call(rbind, lx), lat = do.call(rbind, ly))
}

graticule_labels <- make_graticule_labels()
graticule_plot <- suppressWarnings(sf::st_crop(
  graticule, xmin = MAP_X[1], xmax = MAP_X[2],
  ymin = MAP_Y[1], ymax = MAP_Y[2]
))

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
    legend.title = element_text(size = 13.5, face = "bold"),
    legend.text = element_text(size = 14),
    legend.key.height = unit(0.50, "cm"), legend.key.width = unit(0.62, "cm"),
    plot.margin = margin(5, 5, 2, 5)
  )

base_china <- function(label_size = 2.35) {
  ggplot() +
    geom_sf(data = graticule_plot, colour = "#DDE4EC", linewidth = 0.16,
            inherit.aes = FALSE) +
    geom_sf(data = china_main, fill = "white", colour = "#9BA8B8",
            linewidth = 0.16, inherit.aes = FALSE) +
    geom_label(
      data = graticule_labels$lon,
      aes(x = x, y = y, label = label),
      size = label_size, family = FONT, colour = "#4B5563",
      fill = alpha("white", 0.82), linewidth = 0,
      label.padding = unit(0.05, "lines"), label.r = unit(0, "lines")
    ) +
    geom_label(
      data = graticule_labels$lat,
      aes(x = x, y = y, label = label),
      size = label_size, family = FONT, colour = "#4B5563",
      fill = alpha("white", 0.82), linewidth = 0,
      label.padding = unit(0.05, "lines"), label.r = unit(0, "lines")
    ) +
    coord_sf(crs = sf::st_crs(AEA), default_crs = sf::st_crs(AEA),
             xlim = MAP_X, ylim = MAP_Y, expand = FALSE, datum = NA) +
    theme_map
}

# Non-sf annotation layers (coordinate labels) can make coord_sf re-expand the
# panel once a point layer is added.  Re-assert the fixed window after all sf
# layers have been added to keep the map centred at its intended scale.
finalize_map <- function(p) {
  p + coord_sf(crs = sf::st_crs(AEA), default_crs = sf::st_crs(AEA),
               xlim = MAP_X, ylim = MAP_Y, expand = FALSE, datum = NA)
}

pts_sf <- function(df, crs_in = 4326) {
  sf::st_as_sf(df, coords = c("Longitude", "Latitude"), crs = crs_in,
               remove = FALSE) |>
    sf::st_transform(sf::st_crs(AEA))
}

add_scalebar <- function(p, text_size = 7.0) {
  p + ggspatial::annotation_scale(
    location = "bl", width_hint = 0.22, height = unit(0.13, "cm"),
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
