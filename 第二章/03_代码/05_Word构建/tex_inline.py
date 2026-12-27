# -*- coding: utf-8 -*-
"""Convert the small LaTeX subset in chap02.tex to Word-friendly Unicode runs."""
import re
from chapter_parser import find_matching

CITE_ORDER = [
    "ma2020china", "gilarranz2022lakes", "mann1945trend", "kendall1975rank",
    "sen1968slope", "hounslow2018wq", "yue2002prewhitening", "moran1950notes",
    "anselin1995local", "pfeifer1980starima", "rousseeuw1993alternatives",
    "hirsch1982seasonal", "benjamini1995fdr", "benjamini2001control",
    "hirsch1984nonparametric", "hamed1998modified", "newey1987hac",
    "fotheringham2017mgwr", "brunsdon1996gwr", "fotheringham2002gwr",
    "oshan2019mgwr", "cooley1965fft", "macqueen1967kmeans",
    "rousseeuw1987silhouette",
]
CITE_NUM = {k: i + 1 for i, k in enumerate(CITE_ORDER)}

SUPER = dict(zip("0123456789-+=()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺⁼⁽⁾ⁿ"))
SUPER.update({"i": "ⁱ", "a": "ᵃ", "b": "ᵇ", "c": "ᶜ", "d": "ᵈ", "e": "ᵉ",
              "f": "ᶠ", "g": "ᵍ", "j": "ʲ", "k": "ᵏ", "l": "ˡ", "m": "ᵐ",
              "o": "ᵒ", "p": "ᵖ", "r": "ʳ", "s": "ˢ", "t": "ᵗ", "u": "ᵘ",
              "v": "ᵛ", "w": "ʷ", "x": "ˣ", "y": "ʸ", "z": "ᶻ", "°": "°",
              "′": "′"})
SUB = dict(zip("0123456789-+=()", "₀₁₂₃₄₅₆₇₈₉₋₊₌₍₎"))
SUB.update({"a": "ₐ", "e": "ₑ", "h": "ₕ", "i": "ᵢ", "j": "ⱼ", "k": "ₖ",
            "l": "ₗ", "m": "ₘ", "n": "ₙ", "o": "ₒ", "p": "ₚ", "r": "ᵣ",
            "s": "ₛ", "t": "ₜ", "u": "ᵤ", "v": "ᵥ", "x": "ₓ"})

MACROS = {
    "Phi": "Φ", "Theta": "Θ", "alpha": "α", "beta": "β",
    "varepsilon": "ε", "epsilon": "ε", "sigma": "σ", "mu": "μ",
    "lambda": "λ", "rho": "ρ", "theta": "θ", "phi": "φ",
    "times": "×", "sim": "~", "leq": "≤", "le": "≤", "geq": "≥",
    "ge": "≥", "pm": "±", "in": "∈", "cdot": "·", "ldots": "…",
    "dots": "…", "circ": "°", "approx": "≈", "to": "→",
    "left": "", "right": "", "quad": " ", "qquad": "  ",
    "mathrm": "", "mathbf": "", "mathit": "", "boldsymbol": "", "text": "",
    "operatorname": "", "max": "max", "min": "min", "log": "log", "ln": "ln",
    "exp": "exp", "sgn": "sgn", "Var": "Var",
}


def _read_group(s, i):
    """Read a braced group or one token at i; return content,new_i."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i < len(s) and s[i] == "{":
        content, end = find_matching(s, i)
        return content, end
    if i < len(s):
        if s[i] == "\\":
            m = re.match(r"\\[A-Za-z]+", s[i:])
            if m:
                return m.group(0), i + len(m.group(0))
        return s[i], i + 1
    return "", i


def math_to_unicode(s):
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:], flags=re.S)
            if not m:
                i += 1
                continue
            cmd = m.group(1)
            i += len(m.group(0))
            if cmd in ("frac", "dfrac", "tfrac"):
                a, i = _read_group(s, i)
                b, i = _read_group(s, i)
                out.append(f"({math_to_unicode(a)})/({math_to_unicode(b)})")
                continue
            if cmd == "sqrt":
                a, i = _read_group(s, i)
                out.append("√(" + math_to_unicode(a) + ")")
                continue
            if cmd in ("mathrm", "mathbf", "mathit", "boldsymbol", "text", "operatorname"):
                a, i = _read_group(s, i)
                out.append(math_to_unicode(a))
                continue
            if cmd == "\\":
                out.append(" ")
                continue
            if cmd == ",":
                out.append("\u2009")
                continue
            if cmd in (";", ":", "!"):
                out.append(" " if cmd != "!" else "")
                continue
            if cmd == " ":
                out.append(" ")
                continue
            if cmd in ("{", "}", "%", "_", "&", "#", "$"):
                out.append(cmd)
                continue
            if cmd in ("Vert", "vert", "|"):
                out.append("‖" if cmd == "Vert" else "|")
                continue
            out.append(MACROS.get(cmd, ""))
            continue
        if ch in "^_":
            grp, i = _read_group(s, i + 1)
            g = math_to_unicode(grp)
            table = SUPER if ch == "^" else SUB
            out.append("".join(table.get(c, c) for c in g))
            continue
        if ch == "{":
            grp, i = find_matching(s, i)
            out.append(math_to_unicode(grp))
            continue
        if ch == "}":
            i += 1
            continue
        if ch == "~":
            out.append(" ")
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def text_to_unicode(s):
    """Convert pure text (already outside math) to Word text."""
    s = s.replace("\\noindent", " ")
    s = s.replace("\\,", "\u2009").replace("\\;", " ").replace("\\!", "")
    s = s.replace("\\ ", " ").replace("~", "\u00a0")
    s = s.replace("\\%", "%").replace("\\&", "&").replace("\\_", "_")
    s = s.replace("\\#", "#").replace("\\$", "$").replace("\\{", "{").replace("\\}", "}")
    s = s.replace("---", "—").replace("--", "–")
    # remove any remaining simple commands and their braces where harmless
    s = re.sub(r"\\(noindent|centering|small|setlength|label|index)\b", " ", s)
    # unknown commands: keep braces content
    s = re.sub(r"\\[A-Za-z]+\*?", "", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"[ \t]+", " ", s)
    return s


def segments(tex, label_map):
    """Return list of (kind,text); kind in text/math/cite."""
    if tex is None:
        return []
    # Remove \noindent in the beginning
    tex = tex.strip()
    if tex.startswith("\\noindent"):
        tex = tex[len("\\noindent"):].lstrip()
    # Replace \ref{...} immediately (numbers are plain text)
    def ref_repl(m):
        key = m.group(1).strip()
        return label_map.get(key, "??" + key)
    tex = re.sub(r"\\ref\{([^}]*)\}", ref_repl, tex)
    # Tokenize citations and inline math
    out = []
    i = 0
    buf = []
    def flush_text():
        if buf:
            t = text_to_unicode("".join(buf))
            if t:
                out.append(("text", t))
            buf.clear()
    while i < len(tex):
        if tex.startswith("\\cite{", i):
            flush_text()
            content, end = find_matching(tex, i + len("\\cite"))
            names = [k.strip() for k in content.split(",") if k.strip()]
            nums = sorted(CITE_NUM[k] for k in names)
            out.append(("cite", "[" + ",".join(str(n) for n in nums) + "]"))
            i = end
            continue
        if tex[i] == "$" and (i == 0 or tex[i-1] != "\\"):
            flush_text()
            j = i + 1
            while j < len(tex):
                if tex[j] == "$" and tex[j-1] != "\\":
                    break
                j += 1
            if j >= len(tex):
                raise ValueError("unclosed math in: " + tex[max(0, i-50):i+100])
            out.append(("math", math_to_unicode(tex[i+1:j])))
            i = j + 1
            continue
        buf.append(tex[i])
        i += 1
    flush_text()
    # merge adjacent text segments
    merged = []
    for kind, txt in out:
        if merged and kind == "text" and merged[-1][0] == "text":
            merged[-1] = ("text", merged[-1][1] + txt)
        else:
            merged.append((kind, txt))
    return merged


def plain(tex, label_map):
    return "".join(t for _, t in segments(tex, label_map))


def check_leftovers(tex, label_map):
    s = plain(tex, label_map)
    return re.findall(r"\\[A-Za-z]+", s)


if __name__ == "__main__":
    from chapter_parser import parse_chapter
    from pathlib import Path
    blocks, labels = parse_chapter("第二章/01_论文稿/chap02.tex")
    warnings = []
    for b in blocks:
        texts = []
        if b["type"] == "p":
            texts = [b["tex"]]
        elif b["type"] in ("figure", "table"):
            texts = [b.get("caption") or ""]
            if b["type"] == "table":
                for row in b["rows"]:
                    texts.extend(row)
        elif b["type"] in ("section", "subsection", "chapter"):
            texts = [b["title"]]
        for t in texts:
            segs = segments(t, labels)
            s = "".join(x for _, x in segs)
            if "\\" in s:
                warnings.append(f"{b.get('number','')} :: {s[:200]}")
    out = []
    for t in ["$R^2$", "P<0.001", "$\\Phi_1=0.8294$", "$|Z|\\geq1.96$", "$155\\times4=620$",
              "$Z=(S+1)/\\sqrt{\\mathrm{Var}(S)}$", "$-1.14\\times10^{-3} \\sim -9.5\\times10^{-5}$",
              "$s(i)\\in[-1,1]$", "$\\beta_k(u_i,v_i;b_k)$", "26\\,490", "$20.6\\,^{\\circ}\\mathrm{C}$"]:
        out.append(t + "  ->  " + repr("".join(x for _, x in segments(t, labels))))
    out.append("\nWARNINGS with backslash:")
    out.extend(warnings[:100])
    Path("analysis_output/inline_conversion_check.txt").write_text("\n".join(out), encoding="utf-8")
    print("blocks", len(blocks), "warnings", len(warnings))
