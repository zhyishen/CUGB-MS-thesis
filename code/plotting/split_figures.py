# -*- coding: utf-8 -*-
"""把 chap02.tex 里含 subfigure 的 2×2 组合块拆成独立 figure，并更新正文引用"""
import io, re

P = r'E:\mycode\CUGB-MS-thesis\chapters\chap02.tex'
s = io.open(P, encoding='utf-8').read()

def block_caption(label_prefix, caption_unit):
    out = []
    for ind in ['WT', 'DO', 'TN', 'TP']:
        out.append(
            '\\begin{figure}[htbp]\n\\centering\n'
            f'\\includegraphics[width=10cm]{{figs/chapter2/{label_prefix}_{ind}.png}}\n'
            f'\\caption{{{ind} 的{caption_unit}}}\n'
            f'\\label{{fig:{label_prefix.split("/")[-1].replace("fig_","")}_{ind.lower()}}}\n\\end{{figure}}')
    return '\n\n'.join(out)

# 按组处理：找含 subfigure 且含 fig:xx_map/fig:starima 的 figure 块
groups = {
    'mk': ('step2_trend/fig_mk', 'fig:mk_map',
           'Mann-Kendall 趋势检验结果空间分布（AR(1) 预白化，显著性水平 0.05；红三角为显著上升，蓝三角为显著下降，灰点为无显著趋势）'),
    'sen': ('step2_trend/fig_sen', 'fig:sen_map',
            'Sen 斜率空间分布（全部 372 湖，含统计不显著序列；暖色为上升趋势，冷色为下降趋势；200 km 网格填色）'),
    'mgwr': ('step3_mgwr/fig_mgwr', 'fig:mgwr_map',
             'MGWR 多年均值局部回归系数空间分布（200 km 网格填色）'),
    'starima': ('step4_starima/fig_starima', 'fig:starima',
                'STARIMA 模型逐湖一步拟合优度 $R^2$ 空间分布（200 km 网格填色）'),
}

for key, (prefix, glabel, capunit) in groups.items():
    # 找含 glabel 的 figure 环境
    pat = re.compile(r'\\begin\{figure\}\[htbp\].*?\\label\{' + re.escape(glabel) + r'\}\s*\\end\{figure\}', re.DOTALL)
    m = pat.search(s)
    assert m, key
    s = s[:m.start()] + block_caption(prefix, capunit) + '\n' + s[m.end():]

# 正文引用更新为区间引用
s = s.replace('图~\\ref{fig:time_series}', '图~\\ref{fig:ts_wt}—\\ref{fig:ts_tp}')
s = s.replace('图~\\ref{fig:mk_map}', '图~\\ref{fig:mk_wt}—\\ref{fig:mk_tp}')
s = s.replace('图~\\ref{fig:sen_map}', '图~\\ref{fig:sen_wt}—\\ref{fig:sen_tp}')
s = s.replace('图~\\ref{fig:mgwr_map}', '图~\\ref{fig:mgwr_wt}—\\ref{fig:mgwr_tp}')
s = s.replace('图~\\ref{fig:starima}', '图~\\ref{fig:starima_wt}—\\ref{fig:starima_tp}')

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('split done')
