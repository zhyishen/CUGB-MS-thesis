# -*- coding: utf-8 -*-
"""Parse 第二章/01_论文稿/chap02.tex into editable blocks for the Word rebuild.

Only handles the LaTeX constructs used by the revised chapter: chapter/section/
subsection headings, unnumbered chapter-local appendix headings, paragraphs,
figure/table/equation environments.
"""
import re
from pathlib import Path


def find_matching(s, start, open_ch="{", close_ch="}"):
    """Return (content, end_index) for a balanced group starting at s[start]."""
    assert s[start] == open_ch, (start, s[start:start+50])
    depth = 0
    i = start
    while i < len(s):
        ch = s[i]
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return s[start + 1:i], i + 1
        i += 1
    raise ValueError("unbalanced group: " + s[start:start+80])


def extract_command_arg(text, command):
    """Return content of first \\command{...} and its end position."""
    pos = text.find(command + "{")
    if pos < 0:
        return None, -1
    content, end = find_matching(text, pos + len(command))
    return content, end


def split_cells(row):
    """Split a LaTeX table row on & at brace depth 0, respecting $...$."""
    cells = []
    buf = []
    depth = 0
    in_math = False
    i = 0
    while i < len(row):
        ch = row[i]
        if ch == "\\" and i + 1 < len(row) and row[i+1] == "$":
            buf.append(row[i:i+2]); i += 2; continue
        if ch == "$":
            in_math = not in_math
            buf.append(ch); i += 1; continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "&" and depth == 0 and not in_math:
            cells.append("".join(buf).strip()); buf = []
        else:
            buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def clean_row(row):
    row = row.strip()
    # drop common rule commands
    row = re.sub(r"\\(toprule|midrule|bottomrule|hline|addlinespace)(\[[^\]]*\])?", " ", row)
    return row.strip()


def parse_chapter(path):
    text = Path(path).read_text(encoding="utf-8")
    lines = text.splitlines()
    blocks = []
    para_lines = []

    def flush_para():
        nonlocal para_lines
        if para_lines:
            t = " ".join(x.strip() for x in para_lines if x.strip())
            if t:
                blocks.append({"type": "p", "tex": t})
            para_lines = []

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith("%"):
            flush_para()
            i += 1
            continue
        if line.startswith("\\chapter{"):
            flush_para()
            title, _ = extract_command_arg(line, "\\chapter")
            blocks.append({"type": "chapter", "title": title})
            i += 1
            continue
        if line.startswith("\\section*{"):
            flush_para()
            title, _ = extract_command_arg(line, "\\section*")
            blocks.append({"type": "appendix", "title": title})
            i += 1
            continue
        if (
            line.startswith("\\addcontentsline{")
            or line.startswith("\\phantomsection")
            or line.startswith("\\clearpage")
            or line.startswith("\\newpage")
        ):
            i += 1
            continue
        if line.startswith("\\section{"):
            flush_para()
            title, _ = extract_command_arg(line, "\\section")
            blocks.append({"type": "section", "title": title})
            i += 1
            continue
        if line.startswith("\\subsection{"):
            flush_para()
            title, _ = extract_command_arg(line, "\\subsection")
            blocks.append({"type": "subsection", "title": title})
            i += 1
            continue
        if line.startswith("\\label{"):
            title, _ = extract_command_arg(line, "\\label")
            if blocks:
                blocks[-1].setdefault("labels", []).append(title)
            i += 1
            continue
        if line.startswith("\\begin{figure}"):
            flush_para()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("\\end{figure}"):
                buf.append(lines[i].strip())
                i += 1
            i += 1
            body = " ".join(buf)
            m = re.search(r"\\includegraphics(?:\[([^\]]*)\])?\{([^}]*)\}", body)
            path_img = m.group(2) if m else None
            wm = re.search(r"width\s*=\s*([^,\]]+)", (m.group(1) or "")) if m else None
            width = wm.group(1).strip() if wm else None
            cap = None
            pos = body.find("\\caption{")
            if pos >= 0:
                cap, _ = find_matching(body, pos + len("\\caption"))
            lab = None
            m = re.search(r"\\label\{([^}]*)\}", body)
            if m:
                lab = m.group(1)
            blocks.append({"type": "figure", "path": path_img, "caption": cap, "label": lab,
                           "width": width})
            continue
        if line.startswith("\\begin{table}"):
            flush_para()
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("\\end{table}"):
                buf.append(lines[i].rstrip())
                i += 1
            i += 1
            body = "\n".join(buf)
            cap = None
            pos = body.find("\\caption{")
            if pos >= 0:
                cap, _ = find_matching(body, pos + len("\\caption"))
            lab = None
            m = re.search(r"\\label\{([^}]*)\}", body)
            if m:
                lab = m.group(1)
            # tabular content
            tpos = body.find("\\begin{tabular}")
            if tpos < 0:
                raise ValueError("table without tabular")
            spec_pos = body.find("{", tpos + len("\\begin{tabular}"))
            spec, spec_end = find_matching(body, spec_pos)
            end = body.find("\\end{tabular}", spec_end)
            tab = body[spec_end:end]
            # split rows by LaTeX row break \\
            raw_rows = re.split(r"\\\\", tab)
            rows = []
            for row in raw_rows:
                row = clean_row(row.replace("\n", " "))
                if not row:
                    continue
                # skip pure rule commands left over
                if not re.sub(r"[\s\\a-zA-Z{}]", "", row):
                    continue
                cells = split_cells(row)
                rows.append(cells)
            blocks.append({"type": "table", "caption": cap, "label": lab,
                           "colspec": spec, "rows": rows})
            continue
        if line.startswith("\\begin{equation}"):
            flush_para()
            buf = [line]
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("\\end{equation}"):
                buf.append(lines[i].strip())
                i += 1
            buf.append(lines[i].strip() if i < len(lines) else "")
            i += 1
            body = " ".join(buf)
            lab = None
            m = re.search(r"\\label\{([^}]*)\}", body)
            if m:
                lab = m.group(1)
            blocks.append({"type": "eq", "label": lab})
            continue
        para_lines.append(line)
        i += 1
    flush_para()

    # assign label numbers
    label_map = {}
    sec = 0
    sub = 0
    fig_no = 0
    tab_no = 0
    eq_no = 0
    for b in blocks:
        t = b["type"]
        if t == "chapter":
            for lab in b.get("labels", []):
                label_map[lab] = "2"
        elif t == "section":
            sec += 1
            sub = 0
            b["number"] = f"2.{sec}"
            for lab in b.get("labels", []):
                label_map[lab] = f"2.{sec}"
        elif t == "subsection":
            sub += 1
            b["number"] = f"2.{sec}.{sub}"
            for lab in b.get("labels", []):
                label_map[lab] = f"2.{sec}.{sub}"
        elif t == "appendix":
            sub = 0
        elif t == "figure":
            fig_no += 1
            b["number"] = f"2.{fig_no}"
            if b.get("label"):
                label_map[b["label"]] = b["number"]
        elif t == "table":
            tab_no += 1
            b["number"] = f"2.{tab_no}"
            if b.get("label"):
                label_map[b["label"]] = b["number"]
        elif t == "eq":
            eq_no += 1
            b["number"] = f"2.{eq_no}"
            if b.get("label"):
                label_map[b["label"]] = b["number"]
    return blocks, label_map


if __name__ == "__main__":
    blocks, label_map = parse_chapter("第二章/01_论文稿/chap02.tex")
    out = []
    for b in blocks:
        t = b["type"]
        if t in ("chapter", "section", "subsection"):
            out.append(f"{t:10s} {b.get('number','')} :: {b['title']}")
        elif t == "p":
            out.append(f"p          :: {b['tex'][:100]}")
        elif t == "figure":
            out.append(f"figure     {b['number']} :: {b.get('caption')}")
        elif t == "table":
            col_counts = [len(r) for r in b["rows"]]
            out.append(f"table      {b['number']} :: rows={len(b['rows'])} cols={col_counts} :: {b.get('caption')}")
        elif t == "eq":
            out.append(f"eq         :: {b.get('label')}")
    out.append("")
    out.append("LABELS:")
    for k, v in label_map.items():
        out.append(f"  {k} -> {v}")
    Path("analysis_output/ch2_blocks_dump.txt").write_text("\n".join(out), encoding="utf-8")
    print("blocks", len(blocks), "labels", len(label_map))
