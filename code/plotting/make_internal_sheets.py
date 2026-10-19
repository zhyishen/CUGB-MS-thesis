# -*- coding: utf-8 -*-
"""本文各版本之间的对比拼图（方便一次性挑选）：
- MK 六版对比（以 WT 为例）：v1 网格多数类 / v2 三角符号 / v3 斜率连续色+显著黑边 /
  v4 网格+显著性叠加 / v5 显著性等级 / v6 气泡
- 聚类四版对比：v1 地图+均值曲线 / v2 spaghetti / v3 地图+雷达 / v4 地图+箱线
输出：figs/versions/compare/
"""
import os
from PIL import Image, ImageDraw, ImageFont

FIG = r'E:/mycode/CUGB-MS-thesis/figs'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/versions/compare'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:/Windows/Fonts/msyh.ttc'


def grid_sheet(items, cols, out, cell_w=880, lab_h=50, margin=14):
    """items: [(image_path, label)]，统一宽度网格拼图"""
    cells = []
    f = ImageFont.truetype(FONT, 28)
    for path, lab in items:
        im = Image.open(path).convert('RGB')
        w, h = im.size
        cells.append((im.resize((cell_w, int(h * cell_w / w)),
                                Image.LANCZOS), lab))
    rows = (len(cells) + cols - 1) // cols
    cell_h = max(im.size[1] for im, _ in cells)
    W = cols * cell_w + (cols + 1) * margin
    H = rows * (cell_h + lab_h) + (rows + 1) * margin
    cv = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(cv)
    for i, (im, lab) in enumerate(cells):
        r, c = divmod(i, cols)
        x = margin + c * (cell_w + margin)
        y = margin + r * (cell_h + lab_h + margin)
        tw = d.textlength(lab, font=f)
        d.text((x + (cell_w - tw) / 2, y), lab, fill='black', font=f)
        cv.paste(im, (x, y + lab_h))
    cv.save(out, quality=92)
    print(os.path.basename(out))


# MK 六版（WT）
mk = FIG + r'/versions/mk_v%d_%s/fig_mk_WT.png'
grid_sheet([
    (FIG + r'/chapter2/step2_trend/fig_mk_WT.png', 'v1 网格多数类（现行版）'),
    (mk % (2, 'triangle'), 'v2 三角符号（经典站点派）'),
    (mk % (3, 'slope_sig'), 'v3 斜率连续色+显著黑边（RS 派）'),
    (mk % (4, 'grid_sig'), 'v4 斜率网格+显著性叠加（二合一）'),
    (mk % (5, 'siglevel'), 'v5 显著性等级分色'),
    (mk % (6, 'bubble'), 'v6 气泡（大小∝|斜率|）'),
], 3, f'{OUT}/cmp0_MK六版对比_WT.png')

# 聚类四版
grid_sheet([
    (FIG + r'/chapter2/step5_cluster/fig_cluster_cn.png',
     'v1 地图+2×2 均值曲线（现行版）'),
    (FIG + r'/versions/cluster_v2_spaghetti.png',
     'v2 spaghetti 形态网格（仿 Lee 2020）'),
    (FIG + r'/versions/cluster_v3_radar.png', 'v3 地图+特征雷达+簇规模'),
    (FIG + r'/versions/cluster_v4_box.png', 'v4 地图+特征箱线图'),
], 2, f'{OUT}/cmp0_聚类四版对比.png')
print('done')
