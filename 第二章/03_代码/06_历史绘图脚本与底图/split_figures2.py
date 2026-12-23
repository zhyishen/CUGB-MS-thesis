# -*- coding: utf-8 -*-
"""逐行安全地把 chap02.tex 的组合图拆成单图（不再用贪婪正则）"""
import io

P = r'.\第二章\01_论文稿\chap02.tex'
lines = io.open(P, encoding='utf-8').read().split('\n')

INDS = ['WT', 'DO', 'TN', 'TP']

def single_fig(path, label, caption, width='10cm'):
    return ['\\begin{figure}[htbp]', '\\centering',
            f'\\includegraphics[width={width}]{{{path}}}',
            f'\\caption{{{caption}}}', f'\\label{{{label}}}',
            '\\end{figure}']

def group_lines(folder, name, labels_prefix, caption_unit):
    out = []
    for ind in INDS:
        out += single_fig(f'analysis_output/legacy_python_png/{folder}/{name}_{ind}.png',
                          f'fig:{labels_prefix}_{ind.lower()}',
                          f'{ind} 的{caption_unit}') + ['']
    return out

# 第一步：按块拆分。逐行扫描 figure 环境
out = []
i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith('\\begin{figure}'):
        # 收集整个块
        j = i
        while not lines[j].startswith('\\end{figure}'):
            j += 1
        block = '\n'.join(lines[i:j + 1])
        if 'fig_time_series.png' in block:
            out += group_lines('step2_trend', 'fig_ts', 'ts',
                               '全国湖泊月均值的逐月序列（蓝线为全国均值，浅蓝带为 10\%～90\% 分位带，红色虚线为线性趋势）')
        elif 'fig_spacetime.png' in block or 'fig_year_compare.png' in block:
            # 删除图块；同时删掉 out 末尾的正文段落（该图的导引段）
            while out and (out[-1] == '' or out[-1].startswith('%')):
                out.pop()
            if out and out[-1].strip() and not out[-1].startswith('\\'):
                out.pop()  # 删除导引段
        elif 'fig_trend_mk_cn.png' in block:
            out += group_lines('step2_trend', 'fig_mk', 'mk',
                               'Mann-Kendall 趋势检验结果空间分布（AR(1) 预白化，显著性水平 0.05；红三角为显著上升，蓝三角为显著下降，灰点为无显著趋势）')
        elif 'fig_trend_sen_cn.png' in block:
            out += group_lines('step2_trend', 'fig_sen', 'sen',
                               'Sen 斜率空间分布（全部 372 湖，含统计不显著序列；暖色为上升趋势，冷色为下降趋势；200 km 网格填色）')
        elif 'fig_mgwr_cn.png' in block:
            out += group_lines('step3_mgwr', 'fig_mgwr', 'mgwr',
                               'MGWR 多年均值局部回归系数空间分布（200 km 网格填色）')
        else:
            out += lines[i:j + 1]
        i = j + 1
    else:
        out.append(l)
        i += 1

s = '\n'.join(out)

# 第二步：正文引用
s = s.replace('图~\\ref{fig:time_series}', '图~\\ref{fig:ts_wt}—\\ref{fig:ts_tp}')
s = s.replace('图~\\ref{fig:mk_map}', '图~\\ref{fig:mk_wt}—\\ref{fig:mk_tp}')
s = s.replace('图~\\ref{fig:sen_map}', '图~\\ref{fig:sen_wt}—\\ref{fig:sen_tp}')
s = s.replace('图~\\ref{fig:mgwr_map}', '图~\\ref{fig:mgwr_wt}—\\ref{fig:mgwr_tp}')

# 第三步：STARIMA 补图（图引用句 + 4 张单图 + 空间解读句）
starima_figs = '\n\n'.join(
    '\n'.join(single_fig(f'analysis_output/legacy_python_png/step4_starima/fig_starima_{ind}.png',
                         f'fig:starima_{ind.lower()}',
                         f'{ind} 的 STARIMA 模型逐湖一步拟合优度 $R^2$ 空间分布（200 km 网格填色）'))
    for ind in INDS)
s = s.replace(
    '各指标 STARIMA 模型估计结果见表~\\ref{tab:starima}。',
    '各指标 STARIMA 模型估计结果见表~\\ref{tab:starima}，逐湖一步拟合优度的空间分布见图~\\ref{fig:starima_wt}—\\ref{fig:starima_tp}。\n\n' + starima_figs)
s = s.replace(
    'TN 单湖逐月波动的可解释部分有限。',
    'TN 单湖逐月波动的可解释部分有限。空间上（图~\\ref{fig:starima_wt}—\\ref{fig:starima_tp}），逐湖拟合优度在中东部湖泊密集区整体较高，而 TP 的逐湖 $R^2$ 普遍较高（0.48～0.88），TN 的低拟合区分布最广，与其空间异质性最强的特征一致。')

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('done')
