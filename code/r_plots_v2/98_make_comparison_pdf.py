# -*- coding: utf-8 -*-
"""Compose a side-by-side review PDF: old Python figures vs R-redrawn figures.

This is only a review aid; the thesis figures themselves are produced by the R
scripts in this folder. Run from the project root with the bundled Python.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT / "figs" / "chapter2" / "_trim"
NEW = ROOT / "figs" / "chapter2" / "_trim_R2"
OUT = ROOT / "deliverables" / "R精修预览_20261216"
OUT.mkdir(parents=True, exist_ok=True)

FIGURES = [
    ("2.1", "技术流程图", "fig_flow.png"),
    ("2.2", "372 个监测站点的空间分布", "fig_sites.png"),
    ("2.3", "数据质量控制概览", "step1_preprocess/fig_preprocess.png"),
    ("2.4", "四项指标月均值逐月序列", "step2_trend/fig_ts_4in1.png"),
    ("2.5", "Mann-Kendall 趋势空间分布", "step2_trend/fig_mk_4in1.png"),
    ("2.6", "Sen 斜率空间分布", "step2_trend/fig_sen_4in1.png"),
    ("2.7", "MGWR 局部系数空间分布", "step3_mgwr/fig_mgwr_4in1.png"),
    ("2.8", "STAR(1) 逐湖一步拟合 R² 空间分布", "step4_starima/fig_starima_4in1.png"),
    ("2.9", "STAR(1) 逐湖一步拟合示例", "step4_starima/fig_starima_example.png"),
    ("2.10", "两类演变模式湖泊的空间分布与特征对比", "step5_cluster/fig_cluster_mapbox.png"),
    ("2.11", "两类演变模式湖泊的逐月水质序列", "step5_cluster/fig_cluster_series.png"),
    ("2.12", "两类演变模式湖泊的季节气候态", "step5_cluster/fig_cluster_seasonal.png"),
    ("2.13", "聚类特征空间中的两类湖泊", "step5_cluster/fig_cluster_scatter.png"),
    ("2.14", "不同建模方法的同标尺对比", "fig_model_cmp_v2.png"),
]

W, H = 1754, 1240
BG = "#F4F6F8"
INK = "#172033"
MUTED = "#647084"
BORDER = "#D4DAE2"
REG = r"C:\Windows\Fonts\msyh.ttc"
BOLD = r"C:\Windows\Fonts\msyhbd.ttc"


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size)


def fit_image(img, box_w, box_h):
    img = img.convert("RGB")
    scale = min(box_w / img.width, box_h / img.height)
    new_size = (max(1, round(img.width * scale)), max(1, round(img.height * scale)))
    return img.resize(new_size, Image.Resampling.LANCZOS)


pages = []
margin = 44
gap = 30
panel_w = (W - 2 * margin - gap) // 2
box_top = 164
box_bottom = H - 70
box_h = box_bottom - box_top

for i, (num, title, rel) in enumerate(FIGURES, start=1):
    page = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(page)
    d.text((margin, 24), f"图 {num}　{title}", font=font(33, True), fill=INK)
    d.text((W - margin, 33), "原图（Python / matplotlib）  vs  R 精修版（ggplot2）",
           font=font(21), fill=MUTED, anchor="ra")
    d.line([(margin, 94), (W - margin, 94)], fill="#CBD3DD", width=2)

    for col, (label, color, src) in enumerate([
        ("原图 · Python / matplotlib", "#5A6574", OLD / rel),
        ("R 精修版 · ggplot2 + sf", "#1F5F8B", NEW / rel),
    ]):
        x0 = margin + col * (panel_w + gap)
        x1 = x0 + panel_w
        d.text((x0, 114), label, font=font(25, True), fill=color)
        d.rounded_rectangle([x0, box_top, x1, box_bottom], radius=10,
                            fill="white", outline=BORDER, width=2)
        try:
            img = Image.open(src)
            img = fit_image(img, panel_w - 24, box_h - 24)
            px = x0 + (panel_w - img.width) // 2
            py = box_top + (box_h - img.height) // 2
            page.paste(img, (px, py))
        except Exception as exc:  # pragma: no cover
            d.text((x0 + 20, box_top + 20), f"missing: {src}\n{exc}",
                   font=font(20), fill="#B00020")

    d.text((margin, H - 47),
           "预览版，仅用于比较；正式 第二章.docx / 第二章.pdf 尚未替换。R 脚本：code/r_plots_v2/",
           font=font(19), fill=MUTED)
    d.text((W - margin, H - 47), f"{i} / {len(FIGURES)}",
           font=font(19), fill=MUTED, anchor="ra")
    pages.append(page)

pdf_path = OUT / "旧图与R精修版对比.pdf"
pages[0].save(pdf_path, save_all=True, append_images=pages[1:],
              resolution=150.0)
print("saved", pdf_path)
