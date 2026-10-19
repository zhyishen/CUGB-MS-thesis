# -*- coding: utf-8 -*-
"""test_D = C + rFonts（完全复刻 postprocess2 的公式段操作）"""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn

SRC = r'E:\mycode\CUGB-MS-thesis\build\ms_post.docx'
d = Document(SRC)
n = 0
for p in d.paragraphs:
    if p._p.find(qn('m:oMathPara')) is None:
        continue
    n += 1
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15), WD_TAB_ALIGNMENT.RIGHT)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run('\t(2.%d)' % n)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(10.5)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = rpr.makeelement(qn('w:rFonts'), {})
        rpr.append(rf)
    rf.set(qn('w:ascii'), 'Times New Roman')
    rf.set(qn('w:hAnsi'), 'Times New Roman')
    rf.set(qn('w:eastAsia'), '宋体')
d.save(r'E:\mycode\CUGB-MS-thesis\build\test_D.docx')
print('D saved, equations:', n)
