# -*- coding: utf-8 -*-
"""预处理 flat.tex -> flat_pandoc.tex，供 pandoc 转 docx 使用"""
import re, io

SRC = r'E:\mycode\CUGB-MS-thesis\build\flat.tex'
DST = r'E:\mycode\CUGB-MS-thesis\build\flat_pandoc.tex'

s = io.open(SRC, encoding='utf-8').read()

# 1) tikzpicture 整块 -> 架构图 PNG
s, n = re.subn(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}',
               r'\\includegraphics[width=14cm]{figs/chapter2/fig_arch.png}',
               s, flags=re.DOTALL)
print('tikzpicture replaced:', n)

# 2) \figwidth -> 14cm
s = s.replace(r'width=\figwidth', 'width=14cm')

# 3) PDF 图片 -> PNG
s, n = re.subn(r'(figs/chapter2/[\w-]+)\.pdf', r'\1.png', s)
print('pdf->png:', n)

# 4) 附录/简历章不编号
s = s.replace(r'\chapter{我是附录的标题}', r'\chapter*{我是附录的标题}')
s = s.replace(r'\chapter{附录}', r'\chapter*{附录}')
# 武汉模板：致谢环境与附录章 -> 不编号章
s = s.replace(r'\begin{acknowledgement}', r'\chapter*{致  谢}')
s = s.replace(r'\end{acknowledgement}', '')
s = s.replace(r'\chapter{补充材料}', r'\chapter*{附录A 补充材料}')
s = re.sub(r'^\\(begin|end)\{appendix\}.*$', '', s, flags=re.MULTILINE)

# 4b) 注入摘要占位（封面在转换时跳过，摘要环境随之丢失）
abstract_block = ('\\chapter*{摘  要}\n\n此处填入中文摘要。\n\n'
                  '\\chapter*{Abstract}\n\nEnglish abstract here.\n\n')
s = s.replace('\\begin{document}', '\\begin{document}\n\n' + abstract_block, 1)

# 5) 删除 \tableofcontents（用 pandoc --toc 生成 Word 目录域）
s = re.sub(r'^\\tableofcontents.*$', '', s, flags=re.MULTILINE)

# 5b) 清理 pandoc 无法解析的残留命令
for cmd in (r'\abovedisplayskip 2ex', r'\belowdisplayskip 2ex',
            r'\abovedisplayshortskip 2ex', r'\belowdisplayshortskip 2ex'):
    s = s.replace(cmd, '')
s = re.sub(r'^\\%include.*$', '', s, flags=re.MULTILINE)

# 6) 公式静态编号：仅记录标签顺序（编号由 postprocess2 以右对齐文本追加到公式段）
labels = {}
def eq_repl(m):
    body = m.group(1)
    lm = re.search(r'\\label\{(eq:[\w]+)\}', body)
    n = len(labels) + 1
    if lm:
        labels[lm.group(1)] = n
        body = body.replace(lm.group(0), '')
    return '\\begin{equation}\n' + body + '\\end{equation}'
s = re.sub(r'\\begin\{equation\}\s*\n(.*?)\\end\{equation\}', eq_repl, s, flags=re.DOTALL)
print('equations numbered:', len(labels))

def ref_repl(m):
    n = labels.get(m.group(1))
    return '(2.%d)' % n if n else m.group(0)
s, nrefs = re.subn(r'\\eqref\{(eq:[\w]+)\}', ref_repl, s)
print('eqrefs replaced:', nrefs)
s = s.replace('式~', '式')

io.open(DST, 'w', encoding='utf-8', newline='\n').write(s)
print('flat_pandoc.tex saved')
