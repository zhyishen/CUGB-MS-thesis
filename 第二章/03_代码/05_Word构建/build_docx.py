# -*- coding: utf-8 -*-
"""Rebuild the formatted Word chapter from chap02.tex using the archived docx as template.

The archived docx supplies the thesis styles, page setup, headers/footers, equation
objects, figure/table formatting and front matter structure.  New text is written
with the same paragraph styles; figures are the regenerated PNGs; tables are
re-populated from the LaTeX table rows.
"""
import re
import sys
import json
import os
import zipfile
import shutil
from copy import deepcopy
from pathlib import Path
from PIL import Image
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chapter_parser import parse_chapter
from tex_inline import segments, plain
import tex_inline

ARCHIVE_DOCX = Path(os.environ.get("CH2_TEMPLATE", "第二章/05_说明与校验/历史版本/archive/before_rerun_20261214/第二章.docx"))
TEX = Path(os.environ.get("CH2_TEX", "第二章/01_论文稿/chap02.tex"))
OUT = Path(os.environ.get("CH2_OUT", "analysis_output/ch2_regenerated.docx"))
TEMPLATE_LAYOUT = os.environ.get("CH2_TEMPLATE_LAYOUT", "archive")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
XML = "http://www.w3.org/XML/1998/namespace"

# The archived Word template has these sixteen references in this order.  They
# are re-used as formatted reference text, while the final citation numbers and
# order are derived from the current chap02.tex.
TEMPLATE_CITE_ORDER = [
    "ma2020china", "gilarranz2022lakes", "mann1945trend", "kendall1975rank",
    "sen1968slope", "hounslow2018wq", "yue2002prewhitening", "brunsdon1996gwr",
    "fotheringham2002gwr", "fotheringham2017mgwr", "pfeifer1980starima",
    "macqueen1967kmeans", "rousseeuw1987silhouette", "rousseeuw1993alternatives",
    "cooley1965fft",
]
NEW_WORD_REFS = {
    "oshan2019mgwr": "Oshan T. M., Li Z., Kang W., Wolf L. J., Fotheringham A. S. mgwr: A Python Implementation of Multiscale Geographically Weighted Regression for Investigating Process Spatial Heterogeneity and Scale. ISPRS International Journal of Geo-Information, 2019, 8, 269.",
    "moran1950notes": "Moran P. A. P. Notes on Continuous Stochastic Phenomena. Biometrika, 1950, 37, 17–23.",
    "anselin1995local": "Anselin L. Local Indicators of Spatial Association—LISA. Geographical Analysis, 1995, 27, 93–115.",
    "hirsch1982seasonal": "Hirsch R. M., Slack J. R., Smith R. A. Techniques of Trend Analysis for Monthly Water Quality Data. Water Resources Research, 1982, 18, 107–121.",
    "benjamini1995fdr": "Benjamini Y., Hochberg Y. Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. Journal of the Royal Statistical Society: Series B (Methodological), 1995, 57, 289–300.",
    "benjamini2001control": "Benjamini Y., Yekutieli D. The Control of the False Discovery Rate in Multiple Testing under Dependency. The Annals of Statistics, 2001, 29, 1165–1188.",
    "hirsch1984nonparametric": "Hirsch R. M., Slack J. R. A Nonparametric Trend Test for Seasonal Data with Serial Dependence. Water Resources Research, 1984, 20, 727–732.",
    "hamed1998modified": "Hamed K. H., Rao A. R. A Modified Mann-Kendall Trend Test for Autocorrelated Data. Journal of Hydrology, 1998, 204, 182–196.",
    "newey1987hac": "Newey W. K., West K. D. A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. Econometrica, 1987, 55, 703–708.",
}


def tag(el):
    return etree.QName(el).localname


def citation_order(path):
    """Return citation keys in first-appearance order from the current chapter."""
    text = Path(path).read_text(encoding="utf-8")
    found = []
    for line in text.splitlines():
        if line.lstrip().startswith("%"):
            continue
        for group in re.findall(r"\\cite\{([^}]*)\}", line):
            for key in group.split(","):
                key = key.strip()
                if key and key not in found:
                    found.append(key)
    return found


def get_style_id(p):
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        return None
    st = ppr.find(qn("w:pStyle"))
    return st.get(qn("w:val")) if st is not None else None


def p_text(p):
    return "".join(t.text or "" for t in p.iter(qn("w:t")))


def clear_runs(p):
    """Remove everything except pPr from a paragraph element."""
    ppr = p.find(qn("w:pPr"))
    for ch in list(p):
        if ch is not ppr:
            p.remove(ch)


def add_text_run(p, text, rpr=None):
    if text == "":
        return None
    r = OxmlElement("w:r")
    if rpr is not None:
        r.append(deepcopy(rpr))
    t = OxmlElement("w:t")
    t.set("{" + XML + "}space", "preserve")
    t.text = text
    r.append(t)
    p.append(r)
    return r


def set_keep_next(p):
    """Set w:keepNext on a paragraph so a table/caption block stays together."""
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p.insert(0, ppr)
    if ppr.find(qn("w:keepNext")) is None:
        ppr.append(OxmlElement("w:keepNext"))


def set_page_break_before(p):
    """Start a paragraph (used for appendix headings) on a new page."""
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p.insert(0, ppr)
    if ppr.find(qn("w:pageBreakBefore")) is None:
        ppr.append(OxmlElement("w:pageBreakBefore"))


def add_citation_run(p, text, citation_rpr):
    r = OxmlElement("w:r")
    r.append(deepcopy(citation_rpr))
    t = OxmlElement("w:t")
    t.text = text
    r.append(t)
    p.append(r)
    return r


def make_math_rpr():
    rpr = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    fonts.set(qn("w:ascii"), "Cambria Math")
    fonts.set(qn("w:hAnsi"), "Cambria Math")
    rpr.append(fonts)
    return rpr


def fill_paragraph(p, segs, body_kind, citation_rpr, math_rpr, heading_rpr=None):
    """Add runs for converted segments to an already-cleared paragraph."""
    for kind, text in segs:
        if kind == "text":
            add_text_run(p, text, heading_rpr if body_kind == "heading" else None)
        elif kind == "cite":
            add_citation_run(p, text, citation_rpr)
        elif kind == "math":
            add_text_run(p, text, heading_rpr if body_kind == "heading" else math_rpr)


def set_paragraph_text(p, text, rpr=None):
    clear_runs(p)
    add_text_run(p, text, rpr)


def make_rpr_from_template(p):
    for r in p.iter(qn("w:r")):
        rpr = r.find(qn("w:rPr"))
        if rpr is not None:
            return deepcopy(rpr)
    return None


def _toc_parse(txt):
    txt = txt.strip()
    m = re.match(r"^(.*?)([IVX]+|\d+)$", txt)
    return (m.group(1).rstrip(), m.group(2)) if m else (txt, "")


def _make_toc_entry(template, title, page):
    newp = deepcopy(template)
    clear_runs(newp)
    add_text_run(newp, title)
    r = OxmlElement("w:r")
    r.append(OxmlElement("w:tab"))
    newp.append(r)
    add_text_run(newp, page)
    return newp


def staticize_toc(body, old_toc_paras, blocks):
    """Replace the archived TOC sdt with static entries matching the new chapter structure.

    Front matter and chapter-1 entries are kept from the archived TOC; chapter-2 entries
    are rebuilt from the parsed restructured chapter; back matter entries are kept.
    """
    entries = []
    for p in old_toc_paras[1:]:
        txt = p_text(p).strip()
        if not txt:
            continue
        title, page = _toc_parse(txt)
        entries.append((title, page, p))
    ci = next(i for i, (t, _, _) in enumerate(entries) if t.startswith("第二章"))
    bi = next(i for i, (t, _, _) in enumerate(entries) if t.strip() == "参考文献")
    before = entries[:ci]
    # The archived template has an empty thesis-level "附录A 补充材料".
    # Chapter 2 now supplies its own four appendices, so keep the back-matter
    # entries after the bibliography but not that obsolete placeholder entry.
    after = [entry for entry in entries[bi:] if not entry[0].strip().startswith("附录")]
    toc1_tpl = entries[ci][2]
    toc2_tpl = next(p for t, _, p in entries if re.match(r"^2\.\d+ ", t) and not re.match(r"^2\.\d+\.\d+ ", t))
    toc3_tpl = next(p for t, _, p in entries if re.match(r"^2\.\d+\.\d+ ", t))
    result = []
    # title paragraph
    tpl_title = deepcopy(old_toc_paras[0])
    clear_runs(tpl_title)
    add_text_run(tpl_title, "目  录")
    result.append(tpl_title)
    for title, page, p in before:
        result.append(_make_toc_entry(p, title, page))
    # chapter 2 title (style TOC1)
    chapter_block = next(b for b in blocks if b["type"] == "chapter")
    result.append(_make_toc_entry(toc1_tpl, "第二章 " + chapter_block["title"], entries[ci][1]))
    # chapter 2 sections / subsections in new order
    for b in blocks:
        if b["type"] == "section":
            result.append(_make_toc_entry(toc2_tpl, f"{b['number']} {b['title']}", "0"))
        elif b["type"] == "subsection":
            result.append(_make_toc_entry(toc3_tpl, f"{b['number']} {b['title']}", "0"))
        elif b["type"] == "appendix":
            result.append(_make_toc_entry(toc2_tpl, b["title"], "0"))
    for title, page, p in after:
        result.append(_make_toc_entry(p, title, page))
    return result


def main():
    global TEMPLATE_CITE_ORDER
    old_tex = os.environ.get("CH2_OLD_TEX")
    if old_tex:
        TEMPLATE_CITE_ORDER = citation_order(old_tex)
    cite_order = citation_order(TEX)
    tex_inline.CITE_ORDER = cite_order
    tex_inline.CITE_NUM = {k: i + 1 for i, k in enumerate(cite_order)}
    blocks, label_map = parse_chapter(str(TEX))
    doc = Document(str(ARCHIVE_DOCX))
    body = doc.element.body
    children = list(body)

    # ---- locate old chapter and templates ----
    chap_start = None
    bib_start = None
    for i, ch in enumerate(children):
        if tag(ch) == "p" and get_style_id(ch) == "1":
            txt = p_text(ch)
            if txt.startswith("第二章"):
                chap_start = i
            if txt.strip() == "参考文献":
                bib_start = i
    if chap_start is None or bib_start is None:
        raise RuntimeError("chapter/bibliography boundaries not found")
    old_chapter = children[chap_start:bib_start]

    # TOC sdt (body child containing TOC field)
    toc_sdt = None
    for ch in children:
        if tag(ch) == "sdt" and "TOC" in "".join((t.text or "") for t in ch.iter(qn("w:instrText"))):
            toc_sdt = ch
            break
    if toc_sdt is not None:
        toc_paras = [x for x in toc_sdt.iter() if tag(x) == "p"]
    else:
        # Later previews already contain a static TOC instead of an SDT.
        toc_paras = [x for x in children if tag(x) == "p" and (get_style_id(x) or "").upper().startswith("TOC")]
        if not toc_paras or "目" not in p_text(toc_paras[0]):
            raise RuntimeError("neither TOC sdt nor static TOC paragraphs found")
    toc_new = staticize_toc(body, toc_paras, blocks)

    # figure list paragraphs and table list paragraphs are the a0 paragraphs before chapter 1
    fig_list = []
    tab_list = []
    in_fig = in_tab = False
    for ch in children:
        if tag(ch) == "p" and get_style_id(ch) == "1":
            t = p_text(ch).strip()
            if t == "图清单":
                in_fig, in_tab = True, False
                continue
            if t == "表清单":
                in_fig, in_tab = False, True
                continue
            if t.startswith("第一章"):
                in_fig = in_tab = False
        if tag(ch) == "p" and get_style_id(ch) == "a0":
            if in_fig:
                fig_list.append(ch)
            elif in_tab:
                tab_list.append(ch)
    # Trim archived figure/table list entries to the current chapter's counts.
    new_fig_count = sum(1 for b in blocks if b["type"] == "figure")
    new_tab_count = sum(1 for b in blocks if b["type"] == "table")
    while len(fig_list) > new_fig_count:
        removed = fig_list.pop()
        body.remove(removed)
    while len(tab_list) > new_tab_count:
        removed = tab_list.pop()
        body.remove(removed)
    if len(fig_list) != new_fig_count or len(tab_list) != new_tab_count:
        raise RuntimeError(f"list template mismatch: figure {len(fig_list)} vs {new_fig_count}, table {len(tab_list)} vs {new_tab_count}")

    # ---- templates from old chapter ----
    heads = {}
    bodies = {}
    image_cap_tpl = table_cap_tpl = fig_tpl = None
    eq_tpls = []
    figure_pairs = []
    table_pairs = []
    for k, ch in enumerate(old_chapter):
        if tag(ch) != "p":
            continue
        sid = get_style_id(ch)
        if sid in ("1", "2", "3") and sid not in heads:
            heads[sid] = ch
        if sid in ("FirstParagraph", "a0") and sid not in bodies:
            bodies[sid] = ch
        if sid == "ImageCaption" and image_cap_tpl is None:
            image_cap_tpl = ch
        if sid == "TableCaption" and table_cap_tpl is None:
            table_cap_tpl = ch
        if sid == "CaptionedFigure" and fig_tpl is None:
            fig_tpl = ch
        if len(list(ch.iter("{" + M + "}oMath"))) and len(p_text(ch)) < 10:
            eq_tpls.append(ch)
        if sid == "CaptionedFigure":
            if k + 1 >= len(old_chapter) or get_style_id(old_chapter[k+1]) != "ImageCaption":
                raise RuntimeError("figure caption missing")
            figure_pairs.append((ch, old_chapter[k+1]))
        if sid == "TableCaption":
            if k + 1 >= len(old_chapter) or tag(old_chapter[k+1]) != "tbl":
                raise RuntimeError("table missing after caption")
            table_pairs.append((ch, old_chapter[k+1]))
    print("templates heads", heads.keys(), "bodies", bodies.keys(), "eq", len(eq_tpls), "figs", len(figure_pairs), "tables", len(table_pairs))
    assert len(eq_tpls) == 7, len(eq_tpls)
    if TEMPLATE_LAYOUT == "final20261229":
        assert len(figure_pairs) == 13, len(figure_pairs)
    else:
        assert len(figure_pairs) == 14, len(figure_pairs)
    assert len(table_pairs) == 8, len(table_pairs)
    # The archived template preserves the pre-restructure order.  Section
    # restructuring moves tables/equations between 2.2, 2.3 and the appendices,
    # so templates must be selected by their stable label rather than position.
    if TEMPLATE_LAYOUT == "final20261229":
        old_eq_labels = [
            "eq:starima", "eq:mk_s", "eq:mk_var", "eq:prewhitening", "eq:sen",
            "eq:mgwr", "eq:silhouette",
        ]
        old_fig_labels = [
            "fig:sites", "fig:quality", "fig:seasonal", "fig:sen_map", "fig:stability",
            "fig:sensitivity", "fig:lisa", "fig:star_increment", "fig:mgwr_all",
            "fig:cluster_map", "fig:cluster_series", "fig:cluster_seasonal",
            "fig:cluster_scatter",
        ]
        old_tab_labels = [
            "tab:quality", "tab:seasonal_sen", "tab:method_sensitivity", "tab:basin",
            "tab:star_nested", "tab:mgwr", "tab:cmp_spatial", "tab:cluster",
        ]
    else:
        old_eq_labels = [
            "eq:mk_s", "eq:mk_var", "eq:prewhitening", "eq:sen",
            "eq:mgwr", "eq:starima", "eq:silhouette",
        ]
        old_fig_labels = [
            "fig:flow", "fig:sites", "fig:preprocess", "fig:ts_all", "fig:mk_all",
            "fig:sen_all", "fig:mgwr_all", "fig:starima_all", "fig:starima_example",
            "fig:cluster_map", "fig:cluster_series", "fig:cluster_seasonal",
            "fig:cluster_scatter", "fig:model_cmp",
        ]
        old_tab_labels = [
            "tab:preprocessing", "tab:mk", "tab:mgwr", "tab:starima", "tab:cluster",
            "tab:cmp_spatial", "tab:cmp_temporal", "tab:method_compare",
        ]
    eq_templates = dict(zip(old_eq_labels, eq_tpls))
    figure_templates_old = dict(zip(old_fig_labels, figure_pairs))
    table_templates_old = dict(zip(old_tab_labels, table_pairs))
    # New figure/table labels in the recalculated chapter are mapped to the
    # archived template slots with the same layout (templates themselves are
    # generic image/table shells; captions and cell content are rebuilt).
    if TEMPLATE_LAYOUT == "final20261229":
        figure_label_map = {label: label for label in old_fig_labels}
        table_label_map = {label: label for label in old_tab_labels}
    else:
        figure_label_map = {
            "fig:flow": "fig:flow",
            "fig:sites": "fig:sites",
            "fig:quality": "fig:preprocess",
            "fig:seasonal": "fig:ts_all",
            "fig:sen_map": "fig:mk_all",
            "fig:stability": "fig:sen_all",
            "fig:sensitivity": "fig:starima_all",
            "fig:lisa": "fig:starima_example",
            "fig:star_increment": "fig:model_cmp",
            "fig:mgwr_all": "fig:mgwr_all",
            "fig:cluster_map": "fig:cluster_map",
            "fig:cluster_series": "fig:cluster_series",
            "fig:cluster_seasonal": "fig:cluster_seasonal",
            "fig:cluster_scatter": "fig:cluster_scatter",
        }
        table_label_map = {
            "tab:quality": "tab:preprocessing",
            "tab:seasonal_sen": "tab:mk",
            "tab:method_sensitivity": "tab:starima",
            "tab:basin": "tab:cmp_temporal",
            "tab:star_nested": "tab:method_compare",
            "tab:mgwr": "tab:mgwr",
            "tab:cmp_spatial": "tab:cmp_spatial",
            "tab:cluster": "tab:cluster",
        }
    figure_templates = {
        new: figure_templates_old[old] for new, old in figure_label_map.items()
    }
    table_templates = {
        new: table_templates_old[old] for new, old in table_label_map.items()
    }

    # citation run rPr from an old body paragraph
    citation_rpr = None
    for r in old_chapter[1].iter(qn("w:r")) if False else []:
        pass
    for p in old_chapter:
        if tag(p) != "p":
            continue
        for r in p.iter(qn("w:r")):
            rpr = r.find(qn("w:rPr"))
            if rpr is not None:
                va = rpr.find(qn("w:vertAlign"))
                if va is not None and va.get(qn("w:val")) == "superscript":
                    citation_rpr = deepcopy(rpr)
                    break
        if citation_rpr is not None:
            break
    if citation_rpr is None:
        raise RuntimeError("superscript citation run template not found")
    math_rpr = make_math_rpr()

    # heading run rPr templates (they include rStyle SectionNumber)
    heading_rprs = {}
    for sid, hp in heads.items():
        heading_rprs[sid] = make_rpr_from_template(hp)

    # body text templates should have no old runs/math; we clear after copy anyway.
    new_chapter = []
    prev_type = None
    eq_i = 0
    fig_i = 0
    tab_i = 0
    media_replace = {}
    for b in blocks:
        t = b["type"]
        if t == "chapter":
            p = deepcopy(heads["1"])
            clear_runs(p)
            add_text_run(p, "第二章 " + plain(b["title"], label_map), heading_rprs["1"])
            new_chapter.append(p)
            prev_type = "chapter"
        elif t == "section":
            p = deepcopy(heads["2"])
            clear_runs(p)
            add_text_run(p, f"{b['number']} {plain(b['title'], label_map)}", heading_rprs["2"])
            new_chapter.append(p)
            prev_type = "head"
        elif t == "subsection":
            p = deepcopy(heads["3"])
            clear_runs(p)
            add_text_run(p, f"{b['number']} {plain(b['title'], label_map)}", heading_rprs["3"])
            new_chapter.append(p)
            prev_type = "head"
        elif t == "appendix":
            p = deepcopy(heads["2"])
            clear_runs(p)
            add_text_run(p, plain(b["title"], label_map), heading_rprs["2"])
            set_page_break_before(p)
            new_chapter.append(p)
            prev_type = "head"
        elif t == "p":
            style_id = "FirstParagraph" if prev_type in ("chapter", "head", "eq") else "a0"
            p = deepcopy(bodies[style_id])
            clear_runs(p)
            segs = segments(b["tex"], label_map)
            fill_paragraph(p, segs, "body", citation_rpr, math_rpr)
            new_chapter.append(p)
            prev_type = "para"
        elif t == "eq":
            if not b.get("label") or b["label"] not in eq_templates:
                raise RuntimeError(f"equation template label not found: {b.get('label')}")
            p = deepcopy(eq_templates[b["label"]])
            number_nodes = [
                t for t in p.iter(qn("w:t"))
                if t.text and re.fullmatch(r"\(\d+\.\d+\)", t.text.strip())
            ]
            if len(number_nodes) != 1:
                raise RuntimeError(
                    f"equation number text not uniquely found for {b['label']}: {len(number_nodes)}"
                )
            number_nodes[0].text = f"({b['number']})"
            # Equation templates come from CH2_TEMPLATE.  Its STAR(1) equation was
            # patched to the fixed-effects specification used by the final text.
            new_chapter.append(p)
            eq_i += 1
            prev_type = "eq"
        elif t == "figure":
            if not b.get("label") or b["label"] not in figure_templates:
                raise RuntimeError(f"figure template label not found: {b.get('label')}")
            draw_p, cap_p = figure_templates[b["label"]]
            d2 = deepcopy(draw_p)
            c2 = deepcopy(cap_p)
            clear_runs(c2)
            cap_text = "图 " + b["number"] + " " + plain(b.get("caption") or "", label_map)
            add_text_run(c2, cap_text)
            # adapt displayed height to new image aspect
            img_path = Path(b["path"])
            with Image.open(img_path) as im:
                iw, ih = im.size
            ext = d2.find(".//{" + WP + "}extent")
            if ext is not None:
                cx = int(ext.get("cx"))
                if os.environ.get("CH2_USE_TEX_WIDTH") == "1" and b.get("width"):
                    wm = re.match(r"([0-9.]+)\s*cm", b["width"])
                    if wm:
                        cx = int(round(float(wm.group(1)) * 360000))
                cy = int(round(cx * ih / iw))
                ext.set("cx", str(cx))
                ext.set("cy", str(cy))
                for aext in d2.iter("{" + A + "}ext"):
                    aext.set("cx", str(cx))
                    aext.set("cy", str(cy))
            # find relationship target for media replacement
            blip = d2.find(".//{" + A + "}blip")
            if blip is not None:
                rid = blip.get("{" + R + "}embed")
                target = doc.part.rels[rid].target_ref
                media_replace[target] = str(img_path)
            new_chapter.append(d2)
            new_chapter.append(c2)
            fig_i += 1
            prev_type = "figcap"
        elif t == "table":
            if not b.get("label") or b["label"] not in table_templates:
                raise RuntimeError(f"table template label not found: {b.get('label')}")
            cap_tpl, tbl_tpl = table_templates[b["label"]]
            c2 = deepcopy(cap_tpl)
            clear_runs(c2)
            add_text_run(c2, "表 " + b["number"] + " " + plain(b.get("caption") or "", label_map))
            tb = deepcopy(tbl_tpl)
            # Resize the archived table to this revision's column count by
            # dropping trailing template columns (e.g. old Table 2.5 had six
            # columns, the revised eight-feature table has three).
            expected_cols = len(b["rows"][0])
            grid = tb.find(qn("w:tblGrid"))
            gcols = grid.findall(qn("w:gridCol")) if grid is not None else []
            current_cols = len(gcols) if gcols else len(tb.findall(qn("w:tr"))[0].findall(qn("w:tc")))
            if expected_cols > current_cols:
                raise RuntimeError(f"table {b['number']} needs more columns than template")
            if expected_cols < current_cols:
                removed_w = 0
                for gcol in gcols[expected_cols:]:
                    removed_w += int(gcol.get(qn("w:w")))
                    grid.remove(gcol)
                if gcols and removed_w:
                    # Re-spread removed width over the retained columns so the
                    # table continues to use the original text width.
                    share = removed_w // expected_cols
                    for gcol in gcols[:expected_cols]:
                        gcol.set(qn("w:w"), str(int(gcol.get(qn("w:w"))) + share))
                for tr in tb.findall(qn("w:tr")):
                    tcs = tr.findall(qn("w:tc"))
                    for tc in tcs[expected_cols:]:
                        tr.remove(tc)
                    tcw_share = removed_w // expected_cols
                    for tc in tcs[:expected_cols]:
                        tcpr = tc.find(qn("w:tcPr"))
                        tcw = tcpr.find(qn("w:tcW")) if tcpr is not None else None
                        if tcw is not None:
                            tcw.set(qn("w:w"), str(int(tcw.get(qn("w:w"))) + tcw_share))
            # The archived Table 2.4 carries a trailing empty 7th column that
            # the revised 6-column table does not have.  Drop it (and its grid
            # column) so the new content fills exactly six columns.
            if b["label"] == "tab:starima":
                grid = tb.find(qn("w:tblGrid"))
                removed_w = 0
                if grid is not None:
                    gcols = grid.findall(qn("w:gridCol"))
                    if len(gcols) == 7:
                        removed_w = int(gcols[-1].get(qn("w:w")))
                        grid.remove(gcols[-1])
                for tr in tb.findall(qn("w:tr")):
                    tcs = tr.findall(qn("w:tc"))
                    if len(tcs) == 7:
                        tr.remove(tcs[-1])
                # keep the archived table's full width: move the removed
                # trailing column's width to the (previously cramped)
                # "time autoregression coefficient" column.
                if removed_w and grid is not None:
                    gcols = grid.findall(qn("w:gridCol"))
                    gcols[1].set(qn("w:w"), str(int(gcols[1].get(qn("w:w"))) + removed_w))
                    for tr in tb.findall(qn("w:tr")):
                        tcs = tr.findall(qn("w:tc"))
                        if len(tcs) > 1:
                            tcpr = tcs[1].find(qn("w:tcPr"))
                            tcw = tcpr.find(qn("w:tcW")) if tcpr is not None else None
                            if tcw is not None:
                                tcw.set(qn("w:w"), str(int(tcw.get(qn("w:w"))) + removed_w))
            # Final-layout column widths (twips; total 8505 = original text width)
            # for tables whose revised headings/values need a different balance.
            custom_widths = {
                "tab:quality": [3500, 5005],
                "tab:seasonal_sen": [1500, 2150, 1300, 1000, 850, 1705],
                "tab:method_sensitivity": [1705, 1700, 1700, 1700, 1700],
                "tab:basin": [650, 850, 800, 700, 700, 700, 2755, 1350],
                "tab:star_nested": [1000, 2000, 2400, 3105],
                "tab:mgwr": [550, 950, 950, 750, 1000, 1600, 2705],
                "tab:cmp_spatial": [650, 850, 820, 1050, 1100, 800, 1785, 1450],
                "tab:cluster": [3300, 2650, 2555],
            }
            if b["label"] in custom_widths:
                widths = custom_widths[b["label"]]
                grid = tb.find(qn("w:tblGrid"))
                gcols = grid.findall(qn("w:gridCol"))
                if len(gcols) != len(widths):
                    raise RuntimeError(f"width map mismatch for table {b['number']}")
                for gcol, width in zip(gcols, widths):
                    gcol.set(qn("w:w"), str(width))
                for tr in tb.findall(qn("w:tr")):
                    tcs = tr.findall(qn("w:tc"))
                    if len(tcs) != len(widths):
                        raise RuntimeError(f"cell width map mismatch for table {b['number']}")
                    for tc, width in zip(tcs, widths):
                        tcpr = tc.find(qn("w:tcPr"))
                        if tcpr is not None:
                            tcw = tcpr.find(qn("w:tcW"))
                            if tcw is not None:
                                tcw.set(qn("w:w"), str(width))
            trs = tb.findall(qn("w:tr"))
            need_rows = len(b["rows"])
            if len(trs) < need_rows:
                last_tr = trs[-1]
                for _ in range(need_rows - len(trs)):
                    tb.append(deepcopy(last_tr))
                trs = tb.findall(qn("w:tr"))
            if len(trs) != need_rows:
                raise RuntimeError(f"table {b['number']} row count {len(trs)} != {need_rows}")
            for ri, tr in enumerate(trs):
                tcs = tr.findall(qn("w:tc"))
                cells = b["rows"][ri]
                if len(tcs) != len(cells):
                    raise RuntimeError(f"table {b['number']} row {ri} cells {len(tcs)} != {len(cells)}")
                for tc, cell_tex in zip(tcs, cells):
                    txt = plain(cell_tex, label_map)
                    if b["label"] == "tab:starima" and ri == 0:
                        # Keep the archived table's plain-digit header style
                        # (Φ1 / Θ1) so the narrow columns do not wrap.
                        txt = txt.replace("Φ₁", "Φ1").replace("Θ₁", "Θ1")
                    ps = tc.findall(qn("w:p"))
                    if not ps:
                        continue
                    p0 = ps[0]
                    for extra in ps[1:]:
                        tc.remove(extra)
                    rpr = make_rpr_from_template(p0)
                    clear_runs(p0)
                    if txt:
                        add_text_run(p0, txt, rpr)
            # Keep the caption with the table and keep rows together so a
            # table is not split at a page boundary when it can fit on the
            # following page as a block (the archived tables had no keepNext).
            set_keep_next(c2)
            for tr in trs[:-1]:
                for tp in tr.iter(qn("w:p")):
                    set_keep_next(tp)
            new_chapter.append(c2)
            new_chapter.append(tb)
            tab_i += 1
            prev_type = "table"
        else:
            raise RuntimeError("unknown block " + t)

    # ---- replace old chapter in body ----
    for el in list(old_chapter):
        body.remove(el)
    bib_heading = children[bib_start]
    idx = list(body).index(bib_heading)
    for offset, el in enumerate(new_chapter):
        body.insert(idx + offset, el)

    # ---- bibliography ----
    bibps = [p for p in doc.paragraphs if p.style is not None and p.style.name == "Bibliography"]
    # The archived template retains the old reference list (in the old citation
    # order) and supplies the paragraph style.  Reorder the original entries
    # and add the new methodological references according to the final chapter's
    # actual first-citation order, so Word and LaTeX share the same numbering.
    if len(bibps) != len(TEMPLATE_CITE_ORDER):
        raise RuntimeError("unexpected bibliography paragraph count: " + str(len(bibps)))
    refs = {}
    for key, p in zip(TEMPLATE_CITE_ORDER, bibps):
        refs[key] = re.sub(r"^\[\d+\]\s*", "", p_text(p._p).strip())
    refs.update(NEW_WORD_REFS)
    missing_refs = [k for k in cite_order if k not in refs]
    if missing_refs:
        raise RuntimeError("bibliography text missing for: " + ", ".join(missing_refs))
    ref_template = deepcopy(bibps[0]._p)
    rpr = make_rpr_from_template(bibps[0]._p)
    for p in bibps:
        body.remove(p._p)
    bib_index = list(body).index(bib_heading)
    for offset, key in enumerate(cite_order):
        newp = deepcopy(ref_template)
        set_paragraph_text(newp, f"[{offset + 1}] {refs[key]}", rpr)
        body.insert(bib_index + 1 + offset, newp)

    # ---- figure list and table list ----
    figs = [b for b in blocks if b["type"] == "figure"]
    tabs = [b for b in blocks if b["type"] == "table"]
    assert len(fig_list) == len(figs), (len(fig_list), len(figs))
    assert len(tab_list) == len(tabs), (len(tab_list), len(tabs))
    # old pages: derive from old list paragraph text (last digits)
    def old_page(p):
        txt = p_text(p).strip()
        m = re.search(r"(\d+)$", txt)
        return m.group(1) if m else ""
    for p, b in zip(fig_list, figs):
        oldp = old_page(p)
        rpr = make_rpr_from_template(p)
        # rebuild: caption tab page
        clear_runs(p)
        add_text_run(p, "图 " + b["number"] + " " + plain(b.get("caption") or "", label_map), rpr)
        r = OxmlElement("w:r"); r.append(deepcopy(rpr)); r.append(OxmlElement("w:tab")); p.append(r)
        add_text_run(p, oldp, rpr)
    for p, b in zip(tab_list, tabs):
        oldp = old_page(p)
        rpr = make_rpr_from_template(p)
        clear_runs(p)
        add_text_run(p, "表 " + b["number"] + " " + plain(b.get("caption") or "", label_map), rpr)
        r = OxmlElement("w:r"); r.append(deepcopy(rpr)); r.append(OxmlElement("w:tab")); p.append(r)
        add_text_run(p, oldp, rpr)

    # Remove the archived empty thesis-level appendix placeholder.  The four
    # chapter-2 appendices (A-D) already appear immediately after section 2.5.
    for p in list(doc.paragraphs):
        if p.style is not None and p.style.name == "Heading 1" and p.text.strip() == "附录A 补充材料":
            el = p._p
            nxt = el.getnext()
            if nxt is not None and tag(nxt) == "p" and p_text(nxt).strip() == "此处填入附录内容。":
                doc.element.body.remove(nxt)
            doc.element.body.remove(el)

    # ---- staticize TOC (replace sdt or old static entries) ----
    if toc_sdt is not None:
        parent = toc_sdt.getparent()
        ti = list(parent).index(toc_sdt)
        parent.remove(toc_sdt)
    else:
        parent = toc_paras[0].getparent()
        ti = list(parent).index(toc_paras[0])
        for p in toc_paras:
            parent.remove(p)
    for off, p in enumerate(toc_new):
        parent.insert(ti + off, p)

    doc.save(str(OUT))

    # ---- replace image media in the saved package ----
    tmp = OUT.with_suffix(".tmp.docx")
    with zipfile.ZipFile(OUT, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            target = item.filename[5:] if item.filename.startswith("word/") else item.filename
            # targets from relationships are 'media/imageN.png'
            if target in media_replace:
                data = Path(media_replace[target]).read_bytes()
            zout.writestr(item, data)
    shutil.move(str(tmp), str(OUT))
    Path("analysis_output/docx_media_replace_map.json").write_text(json.dumps(media_replace, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", OUT, "blocks", len(blocks), "figures", fig_i, "tables", tab_i, "equations", eq_i)
    print("media replaced", len(media_replace))


if __name__ == "__main__":
    main()
