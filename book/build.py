"""Build the course as a PDF (book/HFT-course.pdf) and as a web page (book/build/web/).

Requirements: pandoc, node (with playwright available), python packages pypdf.
    cd book && npm install          # KaTeX and fonts, once
    python book/build.py            # PDF + web page
    python book/build.py --web      # web page only

Pipeline: pandoc (markdown -> HTML fragments) -> KaTeX (math pre-rendered)
-> Chromium (print to PDF, twice: the second pass fills in the page numbers
of the table of contents) -> pypdf (cover + body).
"""
from __future__ import annotations

import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book"
OUT = BOOK / "build"
REPO_URL = "https://github.com/LianSLi/HFTproject/blob/main/"
NODE_PATH = os.pathsep.join([str(BOOK / "node_modules"), "/opt/node22/lib/node_modules",
                             os.environ.get("NODE_PATH", "")])

PARTS = [
    ("I", "Foundations", "What markets are, who trades and why, the mathematics you need, and the two "
     "forces that set every spread: adverse selection and inventory risk.", [1, 2, 3, 4, 5]),
    ("II", "The order book", "The limit order book as a data structure, as data, and as a "
     "stochastic system you can model.", [6, 7]),
    ("III", "Strategies", "Market making, short-horizon signals, latency arbitrage and execution: "
     "how high-frequency firms actually earn.", [8, 9, 10, 11]),
    ("IV", "Engineering", "Backtesting without fooling yourself, the latency stack, and risk "
     "management.", [12, 13, 14]),
    ("V", "Brazil and money", "B3's rules, costs and taxes, and a staged plan to find out whether "
     "you can make money.", [15, 16]),
]
SHORT = {1: "Orientation", 2: "Markets from zero", 3: "Math toolkit", 4: "Adverse selection",
         5: "Inventory and impact", 6: "Order book mechanics", 7: "Order book models",
         8: "Market making", 9: "Signals", 10: "Latency arbitrage", 11: "Execution",
         12: "Backtesting", 13: "Infrastructure", 14: "Risk and performance",
         15: "Costs, taxes, rules", 16: "Capstone"}
APPENDICES = [("solutions", "course/solutions.md", "A", "Solutions to selected problems"),
              ("literature", "LITERATURE.md", "B", "Annotated literature"),
              ("results", "results/experiments.md", "C", "Experiment results")]


def module_file(n: int) -> Path:
    return next((ROOT / "course").glob(f"{n:02d}-*.md"))


def part_of(n: int) -> tuple[str, str]:
    for roman, name, _, mods in PARTS:
        if n in mods:
            return roman, name
    raise KeyError(n)


# ------------------------------------------------------------------ markdown
def pandoc(path: Path, prefix: str) -> str:
    r = subprocess.run(["pandoc", str(path), "-f", "gfm+tex_math_dollars+implicit_figures",
                        "-t", "html5", "--mathjax", "--no-highlight", "--section-divs", "--wrap=none",
                        f"--id-prefix={prefix}-"], capture_output=True, text=True, check=True)
    return r.stdout


def fix_links(h: str, fig_prefix: str) -> str:
    def repl(m: re.Match) -> str:
        url = m.group(1)
        if url.startswith(("http", "#", "mailto")):
            return m.group(0)
        name = os.path.basename(url.split("#")[0])
        mm = re.match(r"(\d\d)-.*\.md$", name)
        if mm:
            return f'href="#{"syllabus" if mm.group(1) == "00" else "m" + mm.group(1)}"'
        for aid, p, _, _ in APPENDICES:
            if name == os.path.basename(p):
                return f'href="#{aid}"'
        clean = re.sub(r"^(\.\./)+", "", url)
        return f'href="{REPO_URL}{clean}"'
    h = re.sub(r'href="([^"]*)"', repl, h)
    h = re.sub(r'src="figures/', f'src="{fig_prefix}', h)
    return h


def number_figures(h: str, label: str) -> str:
    """<p><img alt="caption"></p> (pandoc's GFM output) -> numbered <figure>."""
    k = 0

    def repl(m: re.Match) -> str:
        nonlocal k
        k += 1
        src, cap = m.group(1), m.group(2)
        tag = f"<b>Figure {label}.{k}</b> " if label else ""
        return (f'<figure><img src="{src}" alt="{cap}" loading="lazy">'
                f'<figcaption>{tag}{cap}</figcaption></figure>')
    return re.sub(r'<p><img src="([^"]+)" alt="([^"]*)"\s*/?></p>', repl, h)


def style_headings(h: str) -> str:
    # "8.1 The model" -> blue section number
    return re.sub(r'(<h2[^>]*>)(\d+\.\d+)\s', r'\1<span class="secnum">\2</span> ', h)


def wide_tables(h: str) -> str:
    def repl(m: re.Match) -> str:
        t = m.group(0)
        ncol = len(re.findall(r"<th", t.split("</tr>")[0]))
        cls = "wide" if ncol >= 8 else ""
        return f'<div class="tbl {cls}">{t}</div>'
    return re.sub(r"<table.*?</table>", repl, h, flags=re.S)


def module_html(n: int, fig_prefix: str) -> tuple[str, str]:
    raw = pandoc(module_file(n), f"m{n:02d}")
    m = re.search(r"<h1[^>]*>Module \d+ — (.*?)</h1>", raw, flags=re.S)
    title = m.group(1).strip()
    raw = raw.replace(m.group(0), "", 1)
    roman, pname = part_of(n)
    opener = (f'<header class="opener"><span class="mk">@@m{n:02d}@@</span>'
              f'<div class="olabel">Part {roman} — {html.escape(pname)}</div>'
              f'<div class="onum">{n}</div><h1>{title}</h1></header>')
    body = number_figures(style_headings(wide_tables(fix_links(raw, fig_prefix))), str(n))
    return title, f'<section class="mod" id="m{n:02d}">{opener}{body}</section>'


def plain_section(sid: str, path: Path, label: str, title: str, fig_prefix: str) -> str:
    raw = pandoc(path, sid)
    raw = re.sub(r"<h1[^>]*>.*?</h1>", "", raw, count=1, flags=re.S)
    body = number_figures(style_headings(wide_tables(fix_links(raw, fig_prefix))), "")
    opener = (f'<header class="opener"><span class="mk">@@{sid}@@</span>'
              f'<div class="olabel">{label}</div><h1>{title}</h1></header>')
    return f'<section class="mod" id="{sid}">{opener}{body}</section>'


def katex(h: str) -> str:
    r = subprocess.run(["node", str(BOOK / "katex_render.js")], input=h, capture_output=True,
                       text=True, check=True, env={**os.environ, "NODE_PATH": NODE_PATH})
    sys.stderr.write(r.stderr)
    return r.stdout


def content(fig_prefix: str) -> tuple[dict[int, str], str, str]:
    titles, mods = {}, {}
    for n in range(1, 17):
        titles[n], mods[n] = module_html(n, fig_prefix)
    syll = plain_section("syllabus", ROOT / "course" / "00-syllabus.md", "Before you start",
                         "Syllabus", fig_prefix)
    apps = "".join(plain_section(sid, ROOT / p, f"Appendix {letter}", t, fig_prefix)
                   for sid, p, letter, t in APPENDICES)
    return titles, syll, mods, apps


# ------------------------------------------------------------------- PDF
def cover_html() -> str:
    import random
    rng = random.Random(8)
    bars = []
    for i in range(14):           # an order book 'skyline': bids left, asks right
        hb = 18 + 150 * (1 - abs(i - 2.5) / 14) * (0.55 + 0.45 * rng.random())
        ha = 18 + 150 * (1 - abs(i - 2.5) / 14) * (0.55 + 0.45 * rng.random())
        xb, xa = 92 - 8 - i * 6.2, 118 + i * 6.2
        bars.append(f'<rect x="{xb:.1f}" y="{230 - hb:.1f}" width="5" height="{hb:.1f}" rx="1" fill="#8fa2ff" opacity="{0.95 - i * 0.045:.2f}"/>')
        bars.append(f'<rect x="{xa:.1f}" y="{230 - ha:.1f}" width="5" height="{ha:.1f}" rx="1" fill="#ff8fb4" opacity="{0.95 - i * 0.045:.2f}"/>')
    pts, y = [], 120.0
    for i in range(80):
        y += rng.gauss(0, 3.2) - (y - 115) * 0.05
        pts.append(f"{i * 210 / 79:.1f},{y:.1f}")
    art = (f'<svg viewBox="0 0 210 240" xmlns="http://www.w3.org/2000/svg" class="art">'
           f'<polyline points="{" ".join(pts)}" fill="none" stroke="#ffffff" stroke-width="0.7" opacity="0.75"/>'
           f'{"".join(bars)}<line x1="105" y1="40" x2="105" y2="232" stroke="#fff" stroke-width="0.4" '
           f'stroke-dasharray="2 2" opacity="0.8"/><line x1="0" y1="230.5" x2="210" y2="230.5" stroke="#fff" '
           f'stroke-width="0.6" opacity="0.6"/></svg>')
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Cover</title>
<link rel="stylesheet" href="{BOOK / 'print.css'}"></head><body class="cover">
<div class="cv">
  <div class="cv-top">A graduate course</div>
  <h1>High-frequency trading and market microstructure</h1>
  <div class="cv-sub">applied to B3, Brazil's exchange</div>
  {art}
  <div class="cv-foot"><p>Sixteen modules, from zero economics to a capstone project: derivations, figures,
  problem sets with solutions, Python notebooks and a C++ order book.</p>
  <p class="cv-ed">December 2026 edition</p></div>
</div></body></html>"""


def toc_html(titles: dict[int, str], pages: dict[str, int]) -> str:
    def row(aid: str, num: str, title: str, cls: str = "") -> str:
        pg = pages.get(aid, "")
        return (f'<a class="trow {cls}" href="#{aid}"><span class="tn">{num}</span>'
                f'<span class="tt">{title}</span><span class="tl"></span><span class="tp">{pg}</span></a>')
    parts = [row("syllabus", "", "Syllabus", "front")]
    for i, (roman, name, _, mods) in enumerate(PARTS, 1):
        parts.append(f'<div class="tpart"><span>Part {roman}</span> {html.escape(name)}</div>')
        parts += [row(f"m{n:02d}", str(n), titles[n]) for n in mods]
    parts.append('<div class="tpart"><span>Appendices</span></div>')
    parts += [row(sid, letter, t) for sid, _, letter, t in APPENDICES]
    return f'<section class="toc"><h1>Contents</h1>{"".join(parts)}</section>'


def part_page(i: int) -> str:
    roman, name, summary, mods = PARTS[i]
    items = "".join(f'<li><span>{n}</span>{html.escape(SHORT[n])}</li>' for n in mods)
    return (f'<section class="partpage" id="part-{roman}"><div class="panel">'
            f'<div class="pl">Part {roman}</div><div class="pn">{html.escape(name)}</div>'
            f'<p>{html.escape(summary)}</p><ol>{items}</ol></div></section>')


def book_html(titles, syll, mods, apps, pages) -> str:
    body = [toc_html(titles, pages), syll]
    for i, (_, _, _, ms) in enumerate(PARTS):
        body.append(part_page(i))
        body += [mods[n] for n in ms]
    body.append(apps)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>High-frequency trading and market microstructure, applied to B3</title>
<link rel="stylesheet" href="{BOOK / 'node_modules/katex/dist/katex.min.css'}">
<link rel="stylesheet" href="{BOOK / 'print.css'}"></head>
<body class="book">{"".join(body)}</body></html>"""


def node_print(src: Path, dst: Path, mode: str = "") -> None:
    subprocess.run(["node", str(BOOK / "print.js"), str(src), str(dst)] + ([mode] if mode else []),
                   check=True, env={**os.environ, "NODE_PATH": NODE_PATH})


def find_pages(pdf: Path) -> dict[str, int]:
    from pypdf import PdfReader
    pages = {}
    for i, p in enumerate(PdfReader(str(pdf)).pages, 1):
        for mk in re.findall(r"@@([a-z0-9]+)@@", p.extract_text() or ""):
            pages.setdefault(mk, i)
    return pages


def build_pdf() -> Path:
    from pypdf import PdfReader, PdfWriter
    OUT.mkdir(parents=True, exist_ok=True)
    titles, syll, mods, apps = content(fig_prefix=f"file://{ROOT / 'course' / 'figures'}/")
    pages: dict[str, int] = {k: 0 for k in ["syllabus"] + [f"m{n:02d}" for n in range(1, 17)] +
                             [a[0] for a in APPENDICES]}
    for attempt in range(3):
        h = katex(book_html(titles, syll, mods, apps, pages))
        (OUT / "book.html").write_text(h)
        node_print(OUT / "book.html", OUT / "body.pdf")
        found = find_pages(OUT / "body.pdf")
        print(f"pass {attempt + 1}: located {len(found)} sections")
        if found == pages:
            break
        pages = found
    (OUT / "cover.html").write_text(cover_html())
    node_print(OUT / "cover.html", OUT / "cover.pdf", "cover")
    w = PdfWriter()
    w.append(PdfReader(str(OUT / "cover.pdf")))
    w.append(PdfReader(str(OUT / "body.pdf")))
    w.add_metadata({"/Title": "High-frequency trading and market microstructure, applied to B3",
                    "/Subject": "A graduate course"})
    dst = BOOK / "HFT-course.pdf"
    with open(dst, "wb") as f:
        w.write(f)
    print("wrote", dst.relative_to(ROOT), f"({len(w.pages)} pages)")
    return dst


# ------------------------------------------------------------------- web
def build_web() -> Path:
    web = OUT / "web"
    if web.exists():
        shutil.rmtree(web)
    (web / "figures").mkdir(parents=True)
    for f in (ROOT / "course" / "figures").glob("*.svg"):
        shutil.copy(f, web / "figures" / f.name)
    titles, syll, mods, apps = content(fig_prefix="figures/")
    route = "".join(
        f'<div class="zone"><p class="zl"><b>{roman}</b> {html.escape(name)}</p><ol>' +
        "".join(f'<li><a href="#m{n:02d}"><span class="st">{n}</span><span>{html.escape(SHORT[n])}</span></a></li>'
                for n in ms) + "</ol></div>" for roman, name, _, ms in PARTS)
    toc = ('<a href="#syllabus">Syllabus</a>' +
           "".join(f'<a href="#m{n:02d}"><b>{n}</b> {html.escape(SHORT[n])}</a>' for n in range(1, 17)) +
           "".join(f'<a href="#{sid}">{html.escape(t)}</a>' for sid, _, _, t in APPENDICES))
    body = syll + "".join(mods[n] for n in range(1, 17)) + apps
    tpl = (BOOK / "web_template.html").read_text()
    page = (tpl.replace("{{ROUTE}}", route).replace("{{TOC}}", toc).replace("{{BODY}}", body)
            .replace("{{CSS}}", (BOOK / "web.css").read_text()))
    page = katex(page)
    (web / "index.html").write_text(page)
    print("wrote", (web / "index.html").relative_to(ROOT), f"{len(page) / 1e6:.2f} MB")
    return web


if __name__ == "__main__":
    if "--web" not in sys.argv:
        build_pdf()
    if "--pdf" not in sys.argv:
        build_web()
