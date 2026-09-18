# -*- coding: utf-8 -*-
"""ms_draft.docx 后处理：
1. 摘要/Abstract 提为 Heading 1
2. 章标题 1/2 -> 第一章/第二章
3. 标题内制表符 -> 空格
4. 图题/表题补 '图 2.N '/'表 2.N ' 编号
"""
import re
from docx import Document

SRC = r'E:\mycode\CUGB-MS-thesis\build\ms_draft.docx'
DST = r'E:\mycode\CUGB-MS-thesis\build\ms_post.docx'

d = Document(SRC)
h1_style = next(p.style for p in d.paragraphs if p.style.name == 'Heading 1')

CN = {'1': '第一章', '2': '第二章', '3': '第三章', '4': '第四章'}

def set_text(p, text):
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ''
    else:
        p.add_run(text)

fig_no, tab_no = 0, 0
for p in d.paragraphs:
    st = p.style.name
    t = p.text
    if st == 'Heading 1':
        m = re.match(r'^(\d)\t(.*)$', t)
        if m and m.group(1) in CN:
            set_text(p, '%s %s' % (CN[m.group(1)], m.group(2)))
        elif '\t' in t:
            set_text(p, t.replace('\t', ' '))
    elif st == 'Heading 2' and t.strip() in ('摘\xa0要', '摘要', 'Abstract'):
        p.style = h1_style
        set_text(p, t.strip().replace('\xa0', ' '))
    elif st in ('Heading 2', 'Heading 3') and '\t' in t:
        set_text(p, t.replace('\t', ' '))
    elif st == 'Image Caption':
        fig_no += 1
        set_text(p, '图2.%d %s' % (fig_no, t))
    elif st == 'Table Caption':
        tab_no += 1
        set_text(p, '表2.%d %s' % (tab_no, t))
    elif st == 'Captioned Figure':
        # 图片段落：行距设为单倍（否则固定 20 磅行距会把图片裁剪成一条细带）
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.space_before = None
        pf.space_after = None

# 目录标题（在 SDT 内容控件内，d.paragraphs 遍历不到，直接改 XML）
from docx.oxml.ns import qn
toc_fixed = 0
for t_el in d.element.body.iter(qn('w:t')):
    if t_el.text and 'Table of Contents' in t_el.text:
        t_el.text = t_el.text.replace('Table of Contents', '目  录')
        toc_fixed += 1

print('fig captions:', fig_no, 'table captions:', tab_no)

# 规范顺序：摘要、Abstract 应在目录之前（pandoc 默认把目录放在文首，这里前移）
body = d.element.body
h1s = [p for p in d.paragraphs if p.style.name == 'Heading 1']
za = next((p for p in h1s if p.text.strip() == '摘 要'), None)
ch1 = next((p for p in h1s if p.text.strip().startswith('第一章')), None)
sdt = body.find(qn('w:sdt'))
if za is not None and ch1 is not None and sdt is not None:
    block = []
    el = za._p
    while el is not None and el is not ch1._p:
        nxt = el.getnext()
        block.append(el)
        el = nxt
    for el in block:
        body.remove(el)
    for el in block:
        sdt.addprevious(el)
    print('abstract blocks moved before TOC:', len(block))

# 参考文献块：pandoc --citeproc 把文献表追加到文末且无标题，
# 这里补“参考文献”章标题，并把整块移动到“致谢”之前（与 LaTeX 版顺序一致）
paras = d.paragraphs
bib_idx = [i for i, p in enumerate(paras) if p.style.name == 'Bibliography']
ack_el = next((p._p for p in paras if p.style.name == 'Heading 1' and '致' in p.text), None)
if bib_idx and ack_el is not None:
    block = [paras[i]._p for i in bib_idx]
    head = d.add_paragraph('参考文献', style=h1_style)
    head_el = head._p
    for el in [head_el] + block:
        par = el.getparent()
        if par is not None:
            par.remove(el)
    for el in [head_el] + block:
        ack_el.addprevious(el)
    print('bibliography moved:', len(block), 'entries')
d.save(DST)
print('ms_post.docx saved')
