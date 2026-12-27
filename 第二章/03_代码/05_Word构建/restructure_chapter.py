# -*- coding: utf-8 -*-
"""Historical first-pass restructurer (superseded 2026-12-27).

Kept for provenance of the earlier 2.1--2.5 reorder.  The current chapter uses
the mentor-approved eight-method/seven-result outline plus appendices A--D;
see 第二章/05_说明与校验/第二章导师提纲结构重排_20261227.md.  Do not rerun this
file against the current chap02.tex: its old section assertions no longer hold.
"""
import re
from pathlib import Path

SRC = Path("第二章/01_论文稿/chap02.tex")
DST = Path("analysis_output/chap02_restructured.tex")


def heading_title(line, cmd):
    m = re.match(r"^\s*\\" + cmd + r"\{(.*)\}\s*$", line)
    if not m:
        raise ValueError(line[:100])
    return m.group(1)


def join_block(lines):
    return "\n".join(lines).rstrip() + "\n"


def main():
    text = SRC.read_text(encoding="utf-8")
    lines = text.splitlines()
    top_idx = [i for i, l in enumerate(lines) if re.match(r"^\s*\\section\{", l)]
    header = lines[:top_idx[0]]
    sections = []
    for k, start in enumerate(top_idx):
        end = top_idx[k + 1] if k + 1 < len(top_idx) else len(lines)
        block = lines[start:end]
        subidx = [j for j, l in enumerate(block) if re.match(r"^\s*\\subsection\{", l)]
        head = block[:subidx[0]] if subidx else block
        subs = []
        for m, js in enumerate(subidx):
            je = subidx[m + 1] if m + 1 < len(subidx) else len(block)
            subs.append(block[js:je])
        sections.append({"head": head, "subs": subs})
    assert len(sections) == 9, len(sections)
    expected = ["前言", "研究数据与质量控制", "Mann-Kendall", "多尺度地理加权回归", "STARIMA", "K-Means", "不同建模方法", "讨论", "本章小结"]
    for i, e in enumerate(expected):
        title = heading_title(sections[i]["head"][0], "section")
        assert e in title, (i, title)
    assert [len(s["subs"]) for s in sections] == [0, 3, 3, 2, 2, 2, 2, 3, 0]

    def sub_title(block):
        return heading_title(block[0], "subsection")

    expected_subs = {
        1: ["研究数据", "质量控制方法", "质量控制结果"],
        2: ["算法设计", "水质指标的时间变化特征", "趋势方向与强度的空间格局"],
        3: ["算法设计", "趋势与多年平均水平关系的空间异质性"],
        4: ["算法设计", "湖泊水质演变的时空联动特征"],
        5: ["算法设计", "演变模式的空间分区"],
        6: ["实验设计", "对比结果"],
        7: ["长序列湖泊水质演变的时空分异规律", "不同分析方法的互补性与适用性", "本章的局限与不确定性"],
    }
    for si, titles in expected_subs.items():
        got = [sub_title(b) for b in sections[si]["subs"]]
        assert got == titles, (si, got)

    def rewrite_sub(block, title, label=None):
        out = list(block)
        out[0] = "\\subsection{" + title + "}"
        if label is not None:
            # drop an immediately following old label if any
            if len(out) > 1 and out[1].strip().startswith("\\label{"):
                out[1] = "\\label{" + label + "}"
            else:
                out.insert(1, "\\label{" + label + "}")
        return join_block(out)

    def sub(sec_idx, sub_idx):
        return sections[sec_idx]["subs"][sub_idx]

    new22 = []
    new22.append("\\section{研究数据与方法}\n\\label{sec:data}\n")
    new22.append(join_block(sub(1, 0)))
    new22.append(join_block(sub(1, 1)))
    new22.append(rewrite_sub(sub(2, 0), "趋势检验与强度量化方法", "sec:mk"))
    new22.append(rewrite_sub(sub(3, 0), "空间异质性分析方法", "sec:mgwr"))
    new22.append(rewrite_sub(sub(4, 0), "时空联动分析方法", "sec:starima"))
    new22.append(rewrite_sub(sub(5, 0), "演变模式聚类方法", "sec:cluster"))
    new22.append(rewrite_sub(sub(6, 0), "同标尺对比设计", "sec:result_cmp"))

    new23 = []
    new23.append("\\section{结果}\n\\label{sec:results}\n")
    new23.append(rewrite_sub(sub(1, 2), "数据质量控制结果"))
    new23.append(join_block(sub(2, 1)))  # already labelled sec:ts
    new23.append(join_block(sub(2, 2)))
    new23.append(join_block(sub(3, 1)))
    new23.append(join_block(sub(4, 1)))
    new23.append(join_block(sub(5, 1)))
    new23.append(join_block(sub(6, 1)))

    # 2.1, 2.4 (old 2.8 discussion), 2.5 (old 2.9 summary) reused unchanged.
    out_parts = []
    out_parts.append(join_block(header))
    out_parts.append(join_block(sections[0]["head"]))
    out_parts.extend(new22)
    out_parts.extend(new23)
    out_parts.append(join_block(sections[7]["head"]))
    for b in sections[7]["subs"]:
        out_parts.append(join_block(b))
    out_parts.append(join_block(sections[8]["head"]))
    text2 = "\n".join(p.rstrip() for p in out_parts).rstrip() + "\n"

    intro_new = (r"本章为数据驱动的观测分析，不涉及现场实验与样品测定。第~\ref{sec:trend_intro} 节为前言；"
                 r"第~\ref{sec:data} 节集中说明研究数据、样本筛选、质量控制与分析方法，其中"
                 r"第~\ref{sec:mk} 节至第~\ref{sec:cluster} 节依次阐述 Mann-Kendall 趋势检验与 Sen 斜率估计、"
                 r"多尺度地理加权回归（MGWR）、时空自回归建模（STAR(1)，STARIMA 模型族的无差分、无移动平均一阶特例）与 "
                 r"K-Means 演变模式聚类，第~\ref{sec:result_cmp} 节说明不同建模方法的同标尺对比设计；"
                 r"第~\ref{sec:results} 节报告相应结果；第~\ref{sec:discussion} 节为讨论；"
                 r"第~\ref{sec:trend_summary} 节为本章小结。")
    text2, n = re.subn(r"^本章为数据驱动的观测分析.*$", lambda m: intro_new, text2, flags=re.M)
    assert n == 1, n
    DST.write_text(text2, encoding="utf-8")
    print("wrote", DST, "chars", len(text2))


if __name__ == "__main__":
    main()
