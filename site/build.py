"""Build a self-contained gallery from the public catalogue using Python 3."""
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "scratch/pages"
REPO = "https://github.com/tanaga9/ai-learns-to-draw"
NAME = "AI Learns to Draw"


@dataclass(frozen=True)
class Study:
    folder: str
    medium: str
    summary: str
    cover: str
    alt: str
    works: tuple  # (filename, caption) pairs in display order

    @property
    def number(self):
        return self.folder.split("-")[0]

    @property
    def title(self):
        heading = (ROOT / "studies" / self.folder / "README.md").read_text().splitlines()[0]
        return escape(heading.removeprefix("# ").removeprefix(self.number + " · "))


# Publication list. Only named files and the shared Canvas brush are copied.
studies = [
    Study("003-stroke-width", "SVG",
          "Seven fine lines suggest a single pen stroke. A little space between them lets the paper show through.",
          "dry-brush.png", "Bamboo leaves with three different amounts of dry ink",
          (("strokes.svg", "Follow the seven paths from hairline to full width. Look for the widest point in each of the last three marks."),
           ("dry-brush.svg", "The outer lines stay fixed. Four inner strokes move apart to leave streaks of paper in the leaves."))),
    Study("002-ceramic-cup", "SVG",
          "Three flat colours give a cup its curved sides, a thick rim and a place on the table.",
          "cup.svg", "Cream and terracotta cup casting a plum shadow",
          (("cup.svg", "Follow the strip of light across the table and through the handle. The dark shape beneath the foot anchors the cup."),)),
    Study("001-reeds", "Canvas",
          "A handful of tapered brush marks turn bare stems into reeds against a copper sky.",
          "reeds.webp", "Reeds silhouetted against a copper sunset over a lake",
          (("index.html", "Move the slider from 18 to 0 to strip the plumes down to their centre strokes. Return to 18 to restore the same marks."),)),
]


def copy_asset(relative):
    source = ROOT / relative
    if source.resolve() != source or not source.is_file():
        raise ValueError(f"Missing asset or symlink: {relative}")
    target = OUT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def page(title, body):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · {NAME}</title>
<link rel="stylesheet" href="gallery.css">
</head>
<body>
<header><a class="brand" href="index.html">
<svg width="44" height="34" viewBox="0 0 44 34" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round">
<path stroke-width="3" d="M2 27Q19 0 28 6T11 27Q2 26 40 12"/>
<path d="M3 29Q16 4 28 5T11 29Q2 26 43 10"/></svg>
{NAME}</a>
<nav><a href="index.html">Studies</a><a href="{REPO}/blob/main/techniques/README.md">Techniques ↗</a><a href="{REPO}/blob/main/IDEAS.md">Ideas ↗</a></nav></header>
<main>{body}</main>
<footer><span>Stroke by stroke, one drawing at a time.</span><a href="{REPO}">GitHub ↗</a></footer>
</body></html>
'''


def card(s):
    return f'''<article data-medium="{s.medium}">
<a href="{s.number}.html">
<div class="cover"><img src="studies/{s.folder}/{s.cover}" alt="{escape(s.alt)}"></div>
<div class="meta"><span>Study {s.number}</span><span>{s.medium}</span></div>
<h2>{s.title} <span aria-hidden="true">→</span></h2></a>
<p>{escape(s.summary)}</p></article>'''


def gallery():
    media = ["All"] + sorted({s.medium for s in studies})
    buttons = "".join(f'<button aria-pressed="{str(m == "All").lower()}">{m}</button>' for m in media)
    return page("Studies", f'''
<section class="intro">
<h1>Drawing studies</h1>
<p>An AI agent draws with code, inspects the picture and revises its marks. <a href="docs/images/drawing-as-code.svg">See the Drawing as Code workflow →</a></p>
</section>
<div class="tools"><div id="filters" role="group" aria-label="Filter by medium" hidden>{buttons}</div>
<span class="meta" aria-live="polite" id="count">{len(studies)} studies</span></div>
<div class="grid">{"".join(map(card, studies))}</div>
<script>
const filters = document.getElementById("filters");
const cards = [...document.querySelectorAll("article")];
filters.hidden = false;
for (const button of filters.children) {{
  button.onclick = () => {{
    for (const option of filters.children) option.setAttribute("aria-pressed", option === button);
    for (const card of cards) card.hidden = button.textContent !== "All" && card.dataset.medium !== button.textContent;
    const n = cards.filter(card => !card.hidden).length;
    document.getElementById("count").textContent = n + (n === 1 ? " study" : " studies");
  }};
}}
</script>''')


def detail(i, s):
    parts = [f'''<div class="detail"><a href="index.html">← All studies</a>
<p class="meta">Study {s.number} &nbsp; / &nbsp; {s.medium}</p>
<h1>{s.title}</h1><p>{escape(s.summary)}</p></div>''']
    for name, caption in s.works:
        url = f"studies/{s.folder}/{name}"
        if name.endswith(".html"):
            artwork = f'<iframe src="{url}" title="{s.title} interactive drawing"></iframe>'
        else:
            artwork = f'<a href="{url}"><img src="{url}" alt="{escape(caption)}"></a>'
        parts.append(f'''<figure>{artwork}<figcaption>{escape(caption)}
<a href="{url}">Open {Path(name).suffix[1:].upper()} ↗</a></figcaption></figure>''')
    other = studies[(i + 1) % len(studies)]
    parts.append(f'''<nav class="more"><a href="{REPO}/blob/main/studies/{s.folder}/README.md">Study notes on GitHub ↗</a>
<a href="{other.number}.html">Next · {other.title} →</a></nav>''')
    return page(s.title, "".join(parts))


def build():
    if OUT.resolve() != OUT:
        raise ValueError("Output must not be a symlink")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copyfile(ROOT / "site/gallery.css", OUT / "gallery.css")
    copy_asset("library/brushes.js")
    copy_asset("docs/images/drawing-as-code.svg")
    seen = set()
    for i, s in enumerate(studies):
        if not re.fullmatch(r"[0-9]{3,}-[a-z0-9-]+", s.folder) or s.number in seen:
            raise ValueError(s.folder)
        seen.add(s.number)
        for name in {s.cover, *(name for name, _ in s.works)}:
            if not re.fullmatch(r"[a-zA-Z0-9_-]+\.(svg|png|webp|jpg|html)", name):
                raise ValueError(name)
            copy_asset(f"studies/{s.folder}/{name}")
        (OUT / f"{s.number}.html").write_text(detail(i, s))
    (OUT / "index.html").write_text(gallery())


if __name__ == "__main__":
    build()
