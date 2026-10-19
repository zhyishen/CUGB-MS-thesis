# -*- coding: utf-8 -*-
"""把参考论文原图（裁剪）与我的仿制图并排拼图，方便挑选。
输出：figs/versions/compare/*.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

LIT = r'E:/mycode/CUGB-MS-thesis/build/lit'
FIG = r'E:/mycode/CUGB-MS-thesis/figs'
OUT = r'E:/mycode/CUGB-MS-thesis/figs/versions/compare'
os.makedirs(OUT, exist_ok=True)

FONT = r'C:/Windows/Fonts/msyh.ttc'


def crop_rel(path, box_rel):
    im = Image.open(path).convert('RGB')
    w, h = im.size
    x0, y0, x1, y1 = box_rel
    return im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))


def sheet(left_img, left_label, right_img, right_label, out, half_w=1080):
    def fit(im):
        w, h = im.size
        nh = int(h * half_w / w)
        return im.resize((half_w, nh), Image.LANCZOS)
    L, R = fit(left_img), fit(right_img)
    lab_h = 54
    margin = 16
    H = max(L.size[1], R.size[1]) + lab_h + margin * 2
    W = half_w * 2 + margin * 3
    cv = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(cv)
    f = ImageFont.truetype(FONT, 30)
    for im, lab, x in ((L, left_label, margin),
                       (R, right_label, margin * 2 + half_w)):
        tw = d.textlength(lab, font=f)
        d.text((x + (half_w - tw) / 2, 10), lab, fill='black', font=f)
        cv.paste(im, (x, lab_h + margin))
    cv.save(out, quality=92)
    print(os.path.basename(out))


# 1. 网格填色派：Nature Comms 湖泊有机碳图 vs 我们的 Sen 网格图
sheet(crop_rel(f'{LIT}/oc-2.png', (0.09, 0.455, 0.98, 0.925)),
      '参考：Wang et al. 2024, Nature Communications（1° 网格分档填色）',
      Image.open(f'{FIG}/chapter2/step2_trend/fig_sen_WT.png').convert('RGB'),
      '本文版：Sen 斜率 200 km 网格分档填色（现行版）',
      f'{OUT}/cmp1_网格填色_NatComm.png')

# 2. RS 派：Ren et al. 均值/斜率/显著性三联 vs 我们的网格+显著性叠加版
sheet(crop_rel(f'{LIT}/p4_fig2-08.png', (0.04, 0.10, 0.50, 0.63)),
      '参考：Ren et al. 2023, Remote Sensing（斜率图与显著性图分离）',
      Image.open(f'{FIG}/versions/mk_v4_grid_sig/fig_mk_WT.png').convert('RGB'),
      '本文版 v4：斜率网格 + 显著性三角叠加（二合一）',
      f'{OUT}/cmp2_斜率显著_Ren2023.png')

# 3. 显著性等级：Ren et al. 显著性等级图 vs 我们的 v5
sheet(crop_rel(f'{LIT}/p4_fig2-08.png', (0.04, 0.42, 0.50, 0.63)),
      '参考：Ren et al. 2023 的显著性等级图',
      Image.open(f'{FIG}/versions/mk_v5_siglevel/fig_mk_TN.png').convert('RGB'),
      '本文版 v5：显著性等级分色（深色 p<0.01）',
      f'{OUT}/cmp3_显著性等级_Ren2023.png')

# 4. 聚类地图：Lee et al. 2020 示意地图 vs 我们的 v3
sheet(crop_rel(f'{LIT}/p7_fig5-09.png', (0.15, 0.46, 0.92, 0.85)),
      '参考：Lee et al. 2020, Water（分簇站点图）',
      Image.open(f'{FIG}/versions/cluster_v3_radar.png').convert('RGB'),
      '本文版 v3：真实底图 + 特征雷达 + 簇规模',
      f'{OUT}/cmp4_聚类地图_Lee2020.png')

# 5. 聚类形态：Lee et al. 分簇时序网格 vs 我们的 spaghetti 版
sheet(crop_rel(f'{LIT}/p7_fig8-13.png', (0.16, 0.10, 0.84, 0.91)),
      '参考：Lee et al. 2020 分簇时序网格',
      Image.open(f'{FIG}/versions/cluster_v2_spaghetti.png').convert('RGB'),
      '本文版 v2：spaghetti 形态网格（逐湖细线+簇均值）',
      f'{OUT}/cmp5_聚类形态_Lee2020.png')

# 6. 旧版 vs 规范化新版（经典三角符号）
sheet(Image.open(r'E:/mycode/firstparagraf/outputs/ch3_1_Lakedata/figures/'
                 'fig2b_mk_trend_map_WT.png').convert('RGB'),
      '旧版：经纬度直投三角点图（无比例尺/南海图）',
      Image.open(f'{FIG}/versions/mk_v2_triangle/fig_mk_WT.png').convert('RGB'),
      '本文版 v2：标准底图 + 经典三角符号',
      f'{OUT}/cmp6_三角符号_旧vs新.png')

# 7. 时序图：Ren et al. 趋势线图 vs 我们的分位带时序图
sheet(crop_rel(f'{LIT}/p4_fig2-08.png', (0.04, 0.64, 0.98, 0.85)),
      '参考：Ren et al. 2023 的时间序列+趋势线',
      Image.open(f'{FIG}/chapter2/step2_trend/fig_ts_WT.png').convert('RGB'),
      '本文版：全国均值 + 湖间 10–90% 分位带',
      f'{OUT}/cmp7_时序_Ren2023.png')
print('done')
