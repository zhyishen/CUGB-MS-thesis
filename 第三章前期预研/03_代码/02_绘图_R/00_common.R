# Shared ggplot2 settings for the Method 2 pre-study figures.
# Reuse the same publication theme, Okabe-Ito indicator palette, Chinese font
# and China-map helpers as the chapter-2 R figures, but write only to the
# third-chapter pre-study folders.
source("第二章/03_代码/02_绘图_R/01_common.R")

FIG_DIR <- file.path(ROOT, "第三章前期预研", "04_图件", "正式PNG")
SVG_DRAFT_DIR <- file.path(ROOT, "第三章前期预研", "04_图件", "可编辑SVG", "svg")
dir.create(FIG_DIR, recursive = TRUE, showWarnings = FALSE)
dir.create(SVG_DRAFT_DIR, recursive = TRUE, showWarnings = FALSE)

MODEL_ORDER <- c("Persistence", "ETS", "Kalman", "TCN", "PatchTST")
MODEL_LABEL <- c(Persistence = "持续性基准", ETS = "ETS", Kalman = "Kalman",
                 TCN = "TCN", PatchTST = "PatchTST")
MODEL_COL <- c(Persistence = "#9AA5B1", ETS = "#0072B2", Kalman = "#009E73",
               TCN = "#E69F00", PatchTST = "#CC79A7")

# Dynamic-type labels are the exploratory k=3 names used in the pre-study report.
CL3_ORDER <- c("渐变稳定型", "高频强波动型", "低频缓变型")
CL3_COL <- c("渐变稳定型" = "#2A9D8F", "高频强波动型" = "#E76F51",
             "低频缓变型" = "#6C5B7B")

read_m2 <- function(name, ...) {
  readr::read_csv(file.path(ROOT, "第三章前期预研", "02_数据", name),
                  show_col_types = FALSE, ...)
}

ind_lab <- c(WT = "水温\nWT", DO = "溶解氧\nDO", TN = "总氮\nTN", TP = "总磷\nTP")
ind_lab_one <- c(WT = "水温（WT）", DO = "溶解氧（DO）", TN = "总氮（TN）", TP = "总磷（TP）")
