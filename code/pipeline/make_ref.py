# -*- coding: utf-8 -*-
"""按学校《研究生学位论文写作规范》表3.8 修改 pandoc 默认 reference.docx 的样式。
输入: ref_base.docx (pandoc --print-default-data-file reference.docx)
输出: ref.docx
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn

SRC = r'E:/mycode/CUGB-MS-thesis/build/ref_base.docx'
DST = r'E:/mycode/CUGB-MS-thesis/build/ref.docx'

doc = Document(SRC)

# ---------- 页面设置：A4，上下左右 3cm，页眉 2.5 页脚 2.0 ----------
for sec in doc.sections:
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = sec.bottom_margin = Cm(3.0)
    sec.left_margin = sec.right_margin = Cm(3.0)
    sec.header_distance, sec.footer_distance = Cm(2.5), Cm(2.0)


def set_font(style, ascii_f, ea_f, size, bold=None):
    f = style.font
    f.name = ascii_f
    f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    f.color.rgb = RGBColor(0, 0, 0)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = rpr.makeelement(qn('w:rFonts'), {})
        rpr.append(rfonts)
    rfonts.set(qn('w:ascii'), ascii_f)
    rfonts.set(qn('w:hAnsi'), ascii_f)
    rfonts.set(qn('w:eastAsia'), ea_f)
    rfonts.set(qn('w:cs'), ascii_f)


def set_pf(style, align=None, before=None, after=None, line_exact=None,
           first_line_chars=None, page_break=None, keep_next=None):
    pf = style.paragraph_format
    if align is not None:
        pf.alignment = align
    if before is not None:
        pf.space_before = Pt(before)
    if after is not None:
        pf.space_after = Pt(after)
    if line_exact is not None:
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(line_exact)
    if first_line_chars is not None:
        ppr = style.element.get_or_add_pPr()
        ind = ppr.find(qn('w:ind'))
        if ind is None:
            ind = ppr.makeelement(qn('w:ind'), {})
            ppr.append(ind)
        ind.set(qn('w:firstLineChars'), str(first_line_chars))
        ind.set(qn('w:firstLine'), '480')  # 兜底：2 字符 ≈ 24pt
    if page_break is not None:
        pf.page_break_before = page_break
    if keep_next is not None:
        pf.keep_with_next = keep_next


S = {st.name: st for st in doc.styles}

# 正文：宋体小四(12pt)，固定行距 20 磅，两端对齐，首行缩进 2 字符，段前段后 0
for name in ('Normal', 'Body Text', 'First Paragraph', 'Compact'):
    if name in S:
        set_font(S[name], 'Times New Roman', '宋体', 12)
        set_pf(S[name], align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0,
               line_exact=20)
for name in ('Body Text', 'First Paragraph'):
    if name in S:
        set_pf(S[name], first_line_chars=200)

# 各章标题：黑体三号(16pt)加粗居中，单倍行距，上下空 2 行，另起一页
if 'Heading 1' in S:
    set_font(S['Heading 1'], 'Times New Roman', '黑体', 16, bold=True)
    set_pf(S['Heading 1'], align=WD_ALIGN_PARAGRAPH.CENTER,
           before=40, after=40, line_exact=None, page_break=True, keep_next=True)
    S['Heading 1'].paragraph_format.line_spacing = 1.0
# 一级节标题：黑体四号(14pt)加粗居中，上下空 1 行
if 'Heading 2' in S:
    set_font(S['Heading 2'], 'Times New Roman', '黑体', 14, bold=True)
    set_pf(S['Heading 2'], align=WD_ALIGN_PARAGRAPH.CENTER,
           before=20, after=20, keep_next=True)
    S['Heading 2'].paragraph_format.line_spacing = 1.0
# 二级节标题：黑体小四(12pt)居左，上下空 1 行
if 'Heading 3' in S:
    set_font(S['Heading 3'], 'Times New Roman', '黑体', 12, bold=True)
    set_pf(S['Heading 3'], align=WD_ALIGN_PARAGRAPH.LEFT,
           before=20, after=20, keep_next=True)
    S['Heading 3'].paragraph_format.line_spacing = 1.0
# 图表题：宋体五号(10.5pt)居中
for name in ('Caption', 'Image Caption', 'Table Caption'):
    if name in S:
        set_font(S[name], 'Times New Roman', '宋体', 10.5)
        set_pf(S[name], align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=6)
        S[name].paragraph_format.line_spacing = 1.0
# 其他常用
for name in ('Title',):
    if name in S:
        set_font(S[name], 'Times New Roman', '黑体', 18, bold=True)
        set_pf(S[name], align=WD_ALIGN_PARAGRAPH.CENTER)
for name in ('Abstract', 'Bibliography', 'Block Text'):
    if name in S:
        set_font(S[name], 'Times New Roman', '宋体', 12)
        set_pf(S[name], align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0, line_exact=20)
if 'TOC Heading' in S:
    set_font(S['TOC Heading'], 'Times New Roman', '黑体', 16, bold=True)
    set_pf(S['TOC Heading'], align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=20)

# 目录条目（表3.7）：章条目宋体四号，一级节宋体小四左缩进1字符，二级节左缩进2字符，
# 固定行距 20 磅，两端对齐，页码右对齐（右对齐制表位由 TOC 域自带）
def ensure_style(name):
    if name in S:
        return S[name]
    st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    S[name] = st
    return st

def set_left_chars(style, chars):
    ppr = style.element.get_or_add_pPr()
    ind = ppr.find(qn('w:ind'))
    if ind is None:
        ind = ppr.makeelement(qn('w:ind'), {})
        ppr.append(ind)
    ind.set(qn('w:leftChars'), str(chars))
    ind.set(qn('w:left'), str(int(chars * 12)))  # 兜底：小四 12pt ≈ 240 twip/字符

toc1 = ensure_style('TOC 1')
set_font(toc1, 'Times New Roman', '宋体', 14)
set_pf(toc1, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0, line_exact=20)
toc2 = ensure_style('TOC 2')
set_font(toc2, 'Times New Roman', '宋体', 12)
set_pf(toc2, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0, line_exact=20)
set_left_chars(toc2, 100)
toc3 = ensure_style('TOC 3')
set_font(toc3, 'Times New Roman', '宋体', 12)
set_pf(toc3, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0, line_exact=20)
set_left_chars(toc3, 200)

# 表格样式：近似三线表（上下粗线、表头下细线）
if 'Table' not in S:
    tbl_style = doc.styles.add_style('Table', WD_STYLE_TYPE.TABLE)
else:
    tbl_style = S['Table']
sty_el = tbl_style.element
tblpr = sty_el.find(qn('w:tblPr'))
if tblpr is None:
    tblpr = sty_el.makeelement(qn('w:tblPr'), {})
    sty_el.append(tblpr)
borders = tblpr.makeelement(qn('w:tblBorders'), {})
for edge, sz in (('top', '12'), ('bottom', '12'), ('insideH', '4')):
    el = borders.makeelement(qn(f'w:{edge}'), {})
    el.set(qn('w:val'), 'single')
    el.set(qn('w:sz'), sz)
    el.set(qn('w:color'), '000000')
    borders.append(el)
old = tblpr.find(qn('w:tblBorders'))
if old is not None:
    tblpr.remove(old)
tblpr.append(borders)
set_font(tbl_style, 'Times New Roman', '宋体', 10.5)

doc.save(DST)
print('ref.docx saved')
