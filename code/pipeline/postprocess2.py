# -*- coding: utf-8 -*-
"""ms_post.docx -> ms_final.docx
1. 摘要/Abstract 章标题按表3.6 用黑体小二(18pt)
2. 公式段（oMathPara）末尾追加右对齐编号 (2.N)，Times New Roman 五号(10.5pt)（表3.8 表达式要求）
"""
import io
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml.ns import qn

SRC = r'E:\mycode\CUGB-MS-thesis\build\ms_post.docx'
DST = r'E:\mycode\CUGB-MS-thesis\build\ms_final.docx'

d = Document(SRC)

# 1) 摘要类章标题 18pt（规范表3.6：黑体小二加粗居中）
for p in d.paragraphs:
    if p.style.name == 'Heading 1' and p.text.strip() in ('摘 要', 'Abstract'):
        for r in p.runs:
            r.font.size = Pt(18)

# 2) 公式编号右对齐
M = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
eq_no = 0
for p in d.paragraphs:
    if p._p.find(qn('m:oMathPara')) is None:
        continue
    eq_no += 1
    # 右对齐制表位（版心宽 = 21cm - 3cm - 3cm = 15cm）
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15), WD_TAB_ALIGNMENT.RIGHT)
    p.paragraph_format.line_spacing = 1.0  # 公式段不限 20 磅，避免高公式被裁剪
    run = p.add_run('\t(2.%d)' % eq_no)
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
print('equations numbered right-aligned:', eq_no)

# 3) 表格单元格内图片段落行距修复（pandoc 把 subfigure 子图排成表格，单元格段落固定 20 磅行距会裁图）
from docx.text.paragraph import Paragraph
n_img = 0
for pel in d.element.body.iter(qn('w:p')):
    if 'graphicData' in pel.xml:
        Paragraph(pel, None).paragraph_format.line_spacing = 1.0
        n_img += 1
print('image paragraphs fixed:', n_img)

# 4) 文本表格整体重建（pandoc 转换的表格在 Word 里布局错乱，补丁式修宽度不可靠）
#    图片布局表（子图）完全不动
def rebuild_text_tables(doc):
    from docx.shared import Cm, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    tbl_style = doc.styles['Table']
    for t in list(doc.tables):
        if 'graphicData' in t._tbl.xml:
            continue
        data = [[c.text for c in r.cells] for r in t.rows]
        nrow, ncol = len(data), len(t.columns)

        new_t = doc.add_table(rows=nrow, cols=ncol, style=tbl_style)
        new_t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for ri, row in enumerate(data):
            for ci, txt in enumerate(row):
                cell = new_t.rows[ri].cells[ci]
                # 搬移原单元格的段落元素（保留 OMML 行内公式），替换默认空段落
                old_cell = t.rows[ri].cells[ci]
                old_ps = old_cell._tc.findall(qn('w:p'))
                for new_p in cell._tc.findall(qn('w:p')):
                    cell._tc.remove(new_p)
                for op in old_ps:
                    # 段落格式：居中、单倍行距、去首行缩进
                    ppr = op.find(qn('w:pPr'))
                    if ppr is None:
                        ppr = op.makeelement(qn('w:pPr'), {})
                        op.insert(0, ppr)
                    jc = ppr.find(qn('w:jc'))
                    if jc is None:
                        jc = ppr.makeelement(qn('w:jc'), {})
                        ppr.append(jc)
                    jc.set(qn('w:val'), 'center')
                    spc = ppr.find(qn('w:spacing'))
                    if spc is None:
                        spc = ppr.makeelement(qn('w:spacing'), {})
                        ppr.append(spc)
                    spc.set(qn('w:line'), '240')
                    spc.set(qn('w:lineRule'), 'auto')
                    ind = ppr.find(qn('w:ind'))
                    if ind is not None:
                        ppr.remove(ind)
                    if ri == 0:
                        for r in op.findall(qn('w:r')):
                            rpr = r.find(qn('w:rPr'))
                            if rpr is None:
                                rpr = r.makeelement(qn('w:rPr'), {})
                                r.insert(0, rpr)
                            if rpr.find(qn('w:b')) is None:
                                b = rpr.makeelement(qn('w:b'), {})
                                rpr.append(b)
                    cell._tc.append(op)
        # 布局交给 Word 内容自适应（finalize 里 AutoFitBehavior）；不写死列宽
        tblpr = new_t._tbl.tblPr
        layout = tblpr.makeelement(qn('w:tblLayout'), {})
        layout.set(qn('w:type'), 'autofit')
        tblpr.append(layout)
        # 移动到原表位置并删除原表
        t._tbl.addprevious(new_t._tbl)
        t._tbl.getparent().remove(t._tbl)

rebuild_text_tables(d)

d.save(DST)
print('ms_final.docx saved')