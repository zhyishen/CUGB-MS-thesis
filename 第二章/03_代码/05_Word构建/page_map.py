# -*- coding: utf-8 -*-
"""Compute printed page numbers from the exported PDF for TOC and caption lists."""
import re
import json
import sys
from pathlib import Path
import docx

try:
    import fitz
except ImportError:  # current DSH runtime has pypdf but not PyMuPDF
    fitz = None
    from pypdf import PdfReader


def norm(s):
    return re.sub(r"[\s\u200b\u2009\u00a0\u202f]+", "", s)


def page_lines(page):
    return [x.strip() for x in page.get_text().splitlines() if x.strip()]


def printed_number(lines):
    if lines and re.fullmatch(r"[IVXLCM]+", lines[0]):
        return lines[0], "front"
    for x in lines[:3]:
        if re.fullmatch(r"\d+", x):
            return x, "main"
    return None, None


def main(pdf_path, docx_path, out_json):
    d = docx.Document(docx_path)
    if fitz is not None:
        pdf = fitz.open(pdf_path)
        page_texts = [pg.get_text() for pg in pdf]
    else:
        reader = PdfReader(pdf_path)
        page_texts = [pg.extract_text() or "" for pg in reader.pages]
        pdf = page_texts
    pages = []
    for i, page_text in enumerate(page_texts):
        lines = [x.strip() for x in page_text.splitlines() if x.strip()]
        pn, kind = printed_number(lines)
        pages.append({"idx": i + 1, "lines": lines, "printed": pn, "kind": kind,
                      "norm": norm(page_text)})
    # TOC entries
    toc = []
    for p in d.paragraphs:
        if p.style is not None and p.style.name.lower().startswith("toc "):
            text = p.text
            if "\t" in text:
                title, old = text.rsplit("\t", 1)
            else:
                title, old = text, ""
            toc.append((title.strip(), old.strip()))
    # captions in document order
    captures = []
    for p in d.paragraphs:
        if p.style is not None and p.style.name in ("Image Caption", "Table Caption"):
            txt = p.text.strip()
            m = re.match(r"^(图|表)\s*(\d+\.\d+)\s*(.*)$", txt)
            if m:
                captures.append({"kind": m.group(1), "number": m.group(2),
                                 "text": txt, "norm": norm(txt)})

    report = []
    result = {"toc": {}, "captions": {}, "not_found": []}

    def find_main(pat):
        hits = [pg for pg in pages if pg["kind"] == "main" and pat in pg["norm"]]
        return hits

    # front matter headings
    for title in ["摘 要", "Abstract", "图清单", "表清单"]:
        hit = None
        for pg in pages:
            if pg["kind"] == "front" and len(pg["lines"]) >= 2 and norm(pg["lines"][1]) == norm(title):
                hit = pg
                break
        if hit:
            result["toc"][title] = hit["printed"]
            report.append(f"FRONT {title!r} -> {hit['printed']} (pdf {hit['idx']})")
        else:
            result["not_found"].append("front:" + title)

    for title, old in toc:
        if title in result["toc"]:
            continue
        hits = find_main(norm(title))
        if hits:
            pg = hits[0]
            result["toc"][title] = pg["printed"]
            report.append(f"TOC {title!r} old={old} -> {pg['printed']} (pdf {pg['idx']}) hits={len(hits)}")
        else:
            result["not_found"].append("toc:" + title)
            report.append(f"NOT FOUND TOC {title!r} old={old}")

    for c in captures:
        hits = find_main(c["norm"])
        if not hits:
            # fallback: use prefix through first punctuation cut
            key = c["norm"][:30]
            hits = find_main(key)
            report.append(f"CAPTION fallback {c['text'][:35]!r} key={key!r} hits={len(hits)}")
        if hits:
            # Prefer the first occurrence in the main body
            pg = hits[0]
            result["captions"][c["kind"] + c["number"]] = {"page": pg["printed"], "pdf": pg["idx"]}
            report.append(f"CAP {c['kind']}{c['number']} -> {pg['printed']} (pdf {pg['idx']}) hits={len(hits)}")
        else:
            result["not_found"].append("caption:" + c["kind"] + c["number"])
            report.append(f"NOT FOUND CAP {c['kind']}{c['number']} :: {c['text'][:80]}")

    result["pdf_pages"] = len(pdf)
    Path(out_json).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    Path("analysis_output/ch2_page_map_report.txt").write_text("\n".join(report), encoding="utf-8")
    print("toc", len(result["toc"]), "captions", len(result["captions"]), "notfound", len(result["not_found"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
