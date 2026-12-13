# -*- coding: utf-8 -*-
"""把四指标同结构图件合并为 2x2 组合图（a WT, b DO, c TN, d TP）。
输入为 _trim 下的裁边图，输出同时写回 stepX/ 与 _trim/stepX/。
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"E:\mycode\CUGB-MS-thesis\figs\chapter2"
FONT = ImageFont.truetype(r"C:\Windows\Fonts\simhei.ttf", 68)
LABEL_BAND = 96
GUTTER = 36

GROUPS = [
    # (子目录, 文件前缀, 输出名, 指标简称)
    ("step2_trend",  "fig_ts",      "fig_ts_4in1.png",      None),
    ("step2_trend",  "fig_mk",      "fig_mk_4in1.png",      None),
    ("step2_trend",  "fig_sen",     "fig_sen_4in1.png",     None),
    ("step3_mgwr",   "fig_mgwr",    "fig_mgwr_4in1.png",    None),
    ("step4_starima","fig_starima", "fig_starima_4in1.png", None),
]
INDS = [("WT", "(a) 水温（WT）"), ("DO", "(b) 溶解氧（DO）"),
        ("TN", "(c) 总氮（TN）"), ("TP", "(d) 总磷（TP）")]


def make_cell(path, cw, ch, label):
    """统一单元尺寸：图像等比缩放到 (cw, ch-LABEL_BAND) 内，顶部加标签带。"""
    im = Image.open(path).convert("RGB")
    avail_h = ch - LABEL_BAND
    s = min(cw / im.width, avail_h / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    cell = Image.new("RGB", (cw, ch), "white")
    d = ImageDraw.Draw(cell)
    d.text((8, 10), label, font=FONT, fill=(0, 0, 0))
    cell.paste(im, ((cw - im.width) // 2, LABEL_BAND + (avail_h - im.height) // 2))
    return cell


for sub, prefix, outname, _ in GROUPS:
    paths = [os.path.join(ROOT, "_trim", sub, f"{prefix}_{k}.png") for k, _ in INDS]
    for p in paths:
        assert os.path.exists(p), p
    sizes = [Image.open(p).size for p in paths]
    cw = max(w for w, _ in sizes)
    ch = max(h for _, h in sizes) + LABEL_BAND
    W = cw * 2 + GUTTER
    H = ch * 2 + GUTTER
    canvas = Image.new("RGB", (W, H), "white")
    for i, (p, (_, lab)) in enumerate(zip(paths, INDS)):
        cell = make_cell(p, cw, ch, lab)
        x = (i % 2) * (cw + GUTTER)
        y = (i // 2) * (ch + GUTTER)
        canvas.paste(cell, (x, y))
    for base in (os.path.join(ROOT, sub), os.path.join(ROOT, "_trim", sub)):
        canvas.save(os.path.join(base, outname))
    print("saved", outname, canvas.size)
