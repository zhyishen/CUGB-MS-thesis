# -*- coding: utf-8 -*-
"""Write computed page numbers back into the regenerated docx (static TOC and lists)."""
import re
import sys
import json
from copy import deepcopy
from pathlib import Path
import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

sys.path.insert(0, str(Path(__file__).resolve().parent))


def clear_keep_ppr(p):
    ppr = p.find(qn("w:pPr"))
    for ch in list(p):
        if ch is not ppr:
            p.remove(ch)


def first_run_rpr(p):
    for r in p.iter(qn("w:r")):
        rpr = r.find(qn("w:rPr"))
        if rpr is not None:
            return deepcopy(rpr)
    return None


def add_run(p, text=None, tab=False, rpr=None):
    r = OxmlElement("w:r")
    if rpr is not None:
        r.append(deepcopy(rpr))
    if tab:
        r.append(OxmlElement("w:tab"))
    if text is not None and text != "":
        t = OxmlElement("w:t")
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = text
        r.append(t)
    p.append(r)
    return r


def main(docx_in, page_map, docx_out):
    pm = json.loads(Path(page_map).read_text(encoding="utf-8"))
    d = docx.Document(docx_in)
    missing = []
    # TOC entries
    for p in d.paragraphs:
        if p.style is None:
            continue
        name = p.style.name.lower()
        if name in ("toc 1", "toc 2", "toc 3"):
            txt = p.text
            if "\t" not in txt:
                continue
            title, old = txt.rsplit("\t", 1)
            title = title.strip()
            page = pm["toc"].get(title)
            if not page:
                missing.append(title)
                continue
            el = p._p
            rpr = first_run_rpr(el)
            clear_keep_ppr(el)
            add_run(el, title, rpr=rpr)
            add_run(el, tab=True, rpr=rpr)
            add_run(el, page, rpr=rpr)
    # figure and table lists
    state = None
    for p in d.paragraphs:
        if p.style is None:
            continue
        if p.style.name == "Heading 1":
            t = p.text.strip()
            if t == "图清单":
                state = "fig"
                continue
            if t == "表清单":
                state = "tab"
                continue
            if t == "第一章 绪论" or t == "第二章 湖泊水质演变趋势的时空特征分析":
                state = None
        if state and p.style.name == "Body Text":
            txt = p.text
            if "\t" in txt:
                cap, old = txt.rsplit("\t", 1)
            else:
                cap, old = txt, ""
            cap = cap.strip()
            m = re.match(r"^(图|表)\s*(\d+\.\d+)", cap)
            if not m:
                continue
            key = m.group(1) + m.group(2)
            info = pm["captions"].get(key)
            if not info:
                missing.append("caption " + key)
                continue
            page = info["page"]
            el = p._p
            rpr = first_run_rpr(el)
            clear_keep_ppr(el)
            add_run(el, cap, rpr=rpr)
            add_run(el, tab=True, rpr=rpr)
            add_run(el, page, rpr=rpr)
    d.save(docx_out)
    print("saved", docx_out, "missing", missing)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
