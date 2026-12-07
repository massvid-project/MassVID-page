# MassVID project page

Static project page for the paper *Every Token Counts: Mass-Preserving Visual
Token Compression for Video LLMs*. One `index.html`, one stylesheet, four
figure images and the intro video. No build step, no JavaScript framework.

Design (2026-12-06): the top is the intro film's own stage (warm black `#14110f`,
the film's palette) with the video right under the title; the body is white
because the paper figures are. Orange `#e8590c` means MassVID only. Type:
Instrument Sans (title at width 78%, headings, UI), Source Serif 4 (body),
JetBrains Mono (BibTeX). The strip under the byline is real data: one
Video-MME frame's 299 tokens as 34 segments, width = group size m.

Live at <https://massvid-project.github.io/MassVID-page/> (GitHub Pages, root of the
default branch). The page text names no venue and says nothing about review
status; keep it that way.

## Preview

```sh
python3 -m http.server 8000 --bind 127.0.0.1
# open http://127.0.0.1:8000/
```

## Where the content comes from

Everything on the page is taken from the paper sources (the Overleaf repo):

| Page element | Source |
|---|---|
| Abstract, captions, method and results sentences | `sections/*.tex`, `appendices/C_ablation.tex` |
| Results table | `tables/tab_published_qwen25.tex` (generated; both backbones) |
| `assets/fig/fig1_teaser.png` | `figures/fig1_teaser.pdf` |
| `assets/fig/fig4_framework.png` | `figures/fig4_framework.pdf` |
| `assets/fig/fig3_budget.png` | `figures/fig3_budget.pdf` |
| `assets/fig/figC1_ablation_groups.png` | `figures/figC1_ablation_groups.pdf` (supplementary) |
| Hero strip (`RIBBON` markers) | film repo `data/scenes/09_close.json` → `python3 tools/build_ribbon.py <that file>` |
| `assets/video/MassVID_intro.mp4`, `_poster.jpg`, `.en.vtt` | intro film repo `massvid-project/MassVID-film` (private): `out/MassVID_film_v<N>_1080p.mp4`, the caption-free title frame (`remotion still … Film --frame=366 --props='{"captions":false}'`), `data/captions.srt` converted to WebVTT |

Figures are converted with
`pdftocairo -png -singlefile -scale-to-x <width> -scale-to-y -1 <pdf> <out>`.

The results table is never typed by hand. To regenerate and check it against
the paper's table file:

```sh
python3 tools/build_table.py  <overleaf>/tables/tab_published_qwen25.tex
python3 tools/check_table.py  <overleaf>/tables/tab_published_qwen25.tex
```

`check_table.py` parses the LaTeX and the HTML independently and compares every
cell (text and bold), and confirms each local image file exists. It exits
non-zero on any difference.

## Placeholders still open

Search `index.html` for `data-placeholder`:

1. `data-placeholder="arxiv"`: turn the disabled "Paper (arXiv)" button into a
   link to the arXiv abstract page; put the identifier in the BibTeX block
   (`arXiv:XXXX.XXXXX`) and remove the note under it.
2. `data-placeholder="code"`: turn the disabled "Code" button into a link to
   the public code repository.

Not done yet: a social preview image and a canonical URL.

## Publishing

The public repository holds one commit per update of the page, with no
earlier history: edits are made in a separate working copy and the tree is
exported into the public repository as a new commit.

Fonts load from Google Fonts with system-font fallbacks.
