#!/usr/bin/env python3
"""Render the paper's main results table (generated LaTeX) as an HTML table
and splice it into index.html between the TABLE markers.

usage: python3 tools/build_table.py /path/to/tables/tab_published_qwen25.tex

Numbers are copied as strings; nothing is computed here.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEGIN, END = "<!-- TABLE:BEGIN -->", "<!-- TABLE:END -->"

HEAD = """<table class="results">
<thead>
<tr>
<th rowspan="2" scope="col" class="l">Method</th>
<th rowspan="2" scope="col">Retention ratio <i>R</i></th>
<th colspan="4" scope="colgroup" class="grp">Video-MME</th>
<th colspan="2" scope="colgroup" class="grp">EgoSchema</th>
<th rowspan="2" scope="col">LongVideo&shy;Bench</th>
<th rowspan="2" scope="col">MVBench</th>
<th colspan="2" scope="colgroup" class="grp">Avg.</th>
</tr>
<tr>
<th scope="col">Short</th><th scope="col">Medium</th><th scope="col">Long</th><th scope="col">Overall</th>
<th scope="col">Subset</th><th scope="col">Total</th>
<th scope="col">Score</th><th scope="col">Rel. Acc (%)</th>
</tr>
</thead>
"""


def clean(cell):
    cell = cell.strip()
    bold = False
    m = re.fullmatch(r"\\textbf\{(.*)\}", cell)
    if m:
        bold, cell = True, m.group(1)
    return cell.replace("\\%", "%"), bold


def parse(tex):
    """-> list of sections: (title, [blocks]); block = (ratio, [rows]); row = [(text, bold)]"""
    body = tex.split("\\midrule", 1)[1].split("\\bottomrule")[0]
    sections, block = [], []
    for raw in body.split("\\\\"):
        line = " ".join(raw.split())
        for tok in ("\\hline", "\\midrule", "\\rowcolor{mygray}"):
            line = line.replace(tok, " ")
        line = line.strip()
        if not line:
            continue
        m = re.fullmatch(r"\\multicolumn\{12\}\{c\}\{\\textit\{(.*)\}\}", line)
        if m:
            sections.append((m.group(1), []))
            block = []
            continue
        cells = [c.strip() for c in line.split("&")]
        assert len(cells) == 12, line
        ratio = cells[1]
        row = [clean(cells[0])] + [clean(c) for c in cells[2:]]
        block.append(row)
        if ratio:
            mm = re.fullmatch(r"\\multirow\{-(\d+)\}\{\*\}\{(.*)\}", ratio)
            if mm:
                assert int(mm.group(1)) == len(block), line
                ratio = mm.group(2)
            else:
                assert len(block) == 1, line
            sections[-1][1].append((ratio.replace("\\%", "%"), block))
            block = []
    assert not block
    return sections


def render(sections):
    out = [HEAD]
    for title, blocks in sections:
        out.append("<tbody>\n")
        out.append(f'<tr class="backbone"><th colspan="12" scope="rowgroup">{html.escape(title)}</th></tr>\n')
        for ratio, rows in blocks:
            for i, row in enumerate(rows):
                name = row[0][0]
                cls = []
                if i == 0:
                    cls.append("first")
                if name == "MassVID":
                    cls.append("ours")
                if name == "Vanilla":
                    cls.append("vanilla")
                tr = f'<tr class="{" ".join(cls)}">' if cls else "<tr>"
                tds = [f'<th scope="row" class="l">{html.escape(name)}</th>']
                if i == 0:
                    tds.append(f'<td class="ratio" rowspan="{len(rows)}">{html.escape(ratio)}</td>')
                for text, bold in row[1:]:
                    t = html.escape(text)
                    tds.append(f"<td><b>{t}</b></td>" if bold else f"<td>{t}</td>")
                out.append(tr + "".join(tds) + "</tr>\n")
        out.append("</tbody>\n")
    out.append("</table>\n")
    return "".join(out)


def main():
    tex = Path(sys.argv[1]).read_text()
    table = render(parse(tex))
    index = ROOT / "index.html"
    page = index.read_text()
    a, b = page.index(BEGIN) + len(BEGIN), page.index(END)
    index.write_text(page[:a] + "\n" + table + page[b:])
    print(f"wrote table: {table.count('<tr')} rows")


if __name__ == "__main__":
    main()
