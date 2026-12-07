#!/usr/bin/env python3
"""Write the hero strip into index.html between <!-- RIBBON:BEGIN --> and <!-- RIBBON:END -->.

The strip is one Video-MME frame (paper Fig. 1, Qwen2.5-VL-7B): its 299 visual tokens
in 34 groups, one segment per group, segment width proportional to the group size m.
Data: the film repo's data/scenes/09_close.json ("mass", heaviest first), itself
generated from the paper's figure data. Colours follow the film's groupColor().

Usage: python3 tools/build_ribbon.py ~/Developer/MassVID-film/data/scenes/09_close.json
"""
import json, re, sys
from pathlib import Path

GROUP = ["#d6336c", "#2b8a3e", "#1971c2", "#9c36b5"]


def group_color(i: int) -> str:
    if i < len(GROUP):
        return GROUP[i]
    h = (i * 137.508 + 200) % 360
    hh = 50 + h * 1.6 if h < 50 else (h - 30 if h > 345 else h)
    return f"hsl({hh:.1f} 55% {48 + (i * 7) % 14}%)"


def main():
    d = json.loads(Path(sys.argv[1]).expanduser().read_text())
    m = d["mass"]
    n, total = len(m), sum(m)
    gap = 0.12  # in token units
    W = total + gap * (n - 1)
    x, rects = 0.0, []
    for i, mi in enumerate(m):
        rects.append(f'<rect x="{x:.2f}" y="0" width="{mi:.2f}" height="1" fill="{group_color(i)}">'
                     f'<title>group {i + 1}: m = {mi}</title></rect>')
        x += mi + gap
    svg = (f'<svg class="ribbon-bar" viewBox="0 0 {W:.2f} 1" preserveAspectRatio="none" role="img" '
           f'aria-label="{total} tokens of one frame in {n} groups; each segment is one group, as wide as its size m.">'
           + "".join(rects) + "</svg>")
    page = Path(__file__).resolve().parent.parent / "index.html"
    html = page.read_text()
    new, k = re.subn(r"(<!-- RIBBON:BEGIN -->).*?(<!-- RIBBON:END -->)",
                     lambda mo: mo.group(1) + svg + mo.group(2), html, flags=re.S)
    if k != 1:
        sys.exit("RIBBON markers not found exactly once in index.html")
    page.write_text(new)
    print(f"ribbon: {n} groups, {total} tokens")


if __name__ == "__main__":
    main()
