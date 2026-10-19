# -*- coding: utf-8 -*-
"""将 chap02.tex 中的 \needcite{中文键} 替换为 \cite{bib键}"""
import io

p = r'E:\mycode\CUGB-MS-thesis\chapters\chap02.tex'
s = io.open(p, encoding='utf-8').read()
m = {
    '空间非平稳性文献': 'fotheringham2002gwr',
    'GWR原始文献': 'brunsdon1996gwr',
    'GWR局限文献': 'wheeler2005gwr',
    'GNNWR文献': 'du2020gnnwr',
    'CatGWR文献': 'wu2025catgwr',
    'GAT文献': 'velickovic2018gat',
    'LapPE文献': 'dwivedi2021laplacian',
    '符号增强文献': 'rampasek2022gps',
    'HyperNetwork文献': 'ha2017hypernetworks',
}
total = 0
for k, v in m.items():
    old = '\\needcite{%s}' % k
    c = s.count(old)
    s = s.replace(old, '\\cite{%s}' % v)
    total += c
    print('%s -> %s x%d' % (k, v, c))
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('total replaced:', total)
