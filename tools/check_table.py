#!/usr/bin/env python3
"""Check that the results table in index.html matches the paper's generated
LaTeX table cell by cell (text and bold), and that every local image exists.

usage: python3 tools/check_table.py /path/to/tables/tab_published_qwen25.tex

Parses both sides independently of build_table.py. Exit code 1 on any mismatch.
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def tex_rows(tex):
    """Flat list of rows: [section, method, ratio, (text, bold) x 10]."""
    body = tex[tex.index("\\midrule") + 8: tex.index("\\bottomrule")]
    rows, pending, section = [], [], None
    for chunk in body.split("\\\\"):
        s = re.sub(r"\\(hline|midrule|rowcolor\{mygray\})", " ", chunk)
        s = " ".join(s.split())
        if not s:
            continue
        if s.startswith("\\multicolumn"):
            section = re.search(r"\\textit\{(.*?)\}", s).group(1)
            continue
        cells = [c.strip() for c in s.split("&")]
        vals = []
        for c in [cells[0]] + cells[2:]:
            b = c.startswith("\\textbf{")
            vals.append((re.sub(r"^\\textbf\{(.*)\}$", r"\1", c).replace("\\%", "%"), b))
        pending.append([section, vals])
        r = cells[1]
        if r:
            r = re.sub(r"^\\multirow\{-\d+\}\{\*\}\{(.*)\}$", r"\1", r).replace("\\%", "%")
            for sec, v in pending:
                rows.append([sec, v[0][0], r] + v[1:])
            pending = []
    assert not pending
    return rows


class T(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_table = self.in_body = False
        self.rows, self.row, self.cell = [], None, None
        self.imgs = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img":
            self.imgs.append(a.get("src", ""))
        if tag == "table" and "results" in a.get("class", ""):
            self.in_table = True
        if not self.in_table:
            return
        if tag == "tbody":
            self.in_body = True
        if self.in_body and tag == "tr":
            self.row = []
        if self.in_body and tag in ("td", "th"):
            self.cell = {"text": "", "bold": False, "tag": tag,
                         "rowspan": int(a.get("rowspan", 1)), "cls": a.get("class", ""),
                         "colspan": int(a.get("colspan", 1))}
        if self.cell is not None and tag == "b":
            self.cell["bold"] = True

    def handle_data(self, data):
        if self.cell is not None:
            self.cell["text"] += data

    def handle_endtag(self, tag):
        if not self.in_table:
            return
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(self.cell)
            self.cell = None
        if tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        if tag == "table":
            self.in_table = self.in_body = False


def html_rows(page):
    p = T()
    p.feed(page)
    rows, section, ratio, left = [], None, None, 0
    for r in p.rows:
        if r[0]["colspan"] == 12:
            section = r[0]["text"].strip()
            continue
        cells = list(r)
        method = cells.pop(0)["text"].strip()
        if left == 0:
            rc = cells.pop(0)
            assert "ratio" in rc["cls"]
            ratio, left = rc["text"].strip(), rc["rowspan"]
        left -= 1
        rows.append([section, method, ratio] + [(c["text"].strip(), c["bold"]) for c in cells])
    return rows, p.imgs


def main():
    tex = tex_rows(Path(sys.argv[1]).read_text())
    page = (ROOT / "index.html").read_text()
    htm, imgs = html_rows(page)
    bad = 0
    if len(tex) != len(htm):
        print(f"row count differs: tex {len(tex)} html {len(htm)}")
        bad += 1
    ncell = 0
    for i, (a, b) in enumerate(zip(tex, htm)):
        if len(a) != len(b):
            print(f"row {i}: width differs {len(a)} vs {len(b)}")
            bad += 1
        for j, (x, y) in enumerate(zip(a, b)):
            ncell += 1
            if x != y:
                print(f"row {i} col {j}: tex {x!r} html {y!r}")
                bad += 1
    for src in imgs:
        if not src.startswith(("http:", "https:", "data:")) and not (ROOT / src).is_file():
            print(f"missing image: {src}")
            bad += 1
    print(f"{len(tex)} rows, {ncell} cells compared, {len(imgs)} images, {bad} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
