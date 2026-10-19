# -*- coding: utf-8 -*-
import re, io
s = io.open(r'E:\mycode\CUGB-MS-thesis\chapters\chap02.tex', encoding='utf-8').read()
m = re.search(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', s, re.DOTALL)
assert m, 'tikzpicture not found'
io.open(r'E:\mycode\CUGB-MS-thesis\build\arch_tikz.tex', 'w', encoding='utf-8', newline='\n').write(m.group(0))
print('extracted ok;', '对照性输出' in m.group(0))
