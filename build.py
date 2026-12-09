"""Build the figures page of thesameground.com from data/figures.json.

    python3 build.py

Writes figures.html. Each figure carries the book's statement of it, any caveat, a small chart where one helps, its
sources with links where they are public, and, where NEPA Data carries the series, a link to the current figures.
Charts are drawn here as plain SVG, so the page needs no script.
"""
import html
import json

D = json.load(open("data/figures.json"))
E = html.escape
GOLD, PAPER, MIST, FAINT = "#c9a45c", "#f3eee4", "#b9c2cc", "rgba(243,238,228,.18)"


def fmt(v, unit):
    s = f"{v:,.1f}" if isinstance(v, float) else f"{v:,}"
    return (("+" if isinstance(v, float) and v > 0 else "") + s + unit) if unit == "%" else s


def chart(c):
    W, rows, t = 430, c["rows"], E(c["title"])
    if c["kind"] in ("change", "pairs"):
        lab, gap = 168, 14
        series = [r[1:] for r in rows] if c["kind"] == "pairs" else [[r[1]] for r in rows]
        k = len(series[0])
        bh = 18
        rh = k * bh + gap + (6 if k > 1 else 0)
        H = 34 + rh * len(rows) + (24 if k > 1 else 0)
        vals = [v for s in series for v in s]
        lo, hi = min(0, min(vals)), max(0, max(vals))
        pad = 56 if lo < 0 else 0                     # room for a negative bar's value, left of the bar
        x = lambda v: lab + pad + (W - lab - pad - 64) * (v - lo) / (hi - lo)
        out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{t}"><title>{t}</title>',
               f'<text x="0" y="16" fill="{MIST}" font-size="15" font-style="italic">{t}</text>']
        y = 34
        for r, s in zip(rows, series):
            out.append(f'<text x="{lab - 10}" y="{y + (k * bh) / 2 + 5}" fill="{PAPER}" font-size="15" text-anchor="end">{E(r[0])}</text>')
            for j, v in enumerate(s):
                fill = GOLD if (k == 1 or j == k - 1) else "#6b6256"
                x0, x1 = sorted((x(0), x(v)))
                out.append(f'<rect x="{x0:.1f}" y="{y + j * bh}" width="{max(1, x1 - x0):.1f}" height="{bh - 4}" fill="{fill}"/>')
                tx = (x1 + 6) if v >= 0 else (x0 - 6)
                out.append(f'<text x="{tx:.1f}" y="{y + j * bh + 13}" fill="{PAPER}" font-size="14" text-anchor="{"start" if v >= 0 else "end"}">{fmt(v, c["unit"])}</text>')
            y += rh
        out.append(f'<line x1="{x(0):.1f}" y1="30" x2="{x(0):.1f}" y2="{34 + rh * len(rows) - gap + 2}" stroke="{FAINT}"/>')
        if k > 1:
            lx = lab
            for j, name in enumerate(c["cols"]):
                fill = GOLD if j == k - 1 else "#6b6256"
                out.append(f'<rect x="{lx}" y="{H - 16}" width="12" height="12" fill="{fill}"/><text x="{lx + 18}" y="{H - 6}" fill="{MIST}" font-size="14">{E(name)}</text>')
                lx += 80
        return "".join(out) + "</svg>"
    # vertical bars
    H, top, bot = 230, 34, 30
    n, mx = len(rows), max(r[1] for r in rows)
    bw = (W - 20) / n
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{t}"><title>{t}</title>',
           f'<text x="0" y="16" fill="{MIST}" font-size="15" font-style="italic">{t}</text>']
    for i, (name, v) in enumerate(rows):
        h = (H - top - bot - 18) * v / mx
        x0 = 10 + i * bw + bw * .18
        out.append(f'<rect x="{x0:.1f}" y="{H - bot - h:.1f}" width="{bw * .64:.1f}" height="{h:.1f}" fill="{GOLD}"/>')
        out.append(f'<text x="{x0 + bw * .32:.1f}" y="{H - bot - h - 6:.1f}" fill="{PAPER}" font-size="14" text-anchor="middle">{fmt(v, c["unit"])}</text>')
        out.append(f'<text x="{x0 + bw * .32:.1f}" y="{H - 10}" fill="{MIST}" font-size="14" text-anchor="middle">{E(name)}</text>')
    out.append(f'<line x1="0" y1="{H - bot}" x2="{W}" y2="{H - bot}" stroke="{FAINT}"/>')
    return "".join(out) + "</svg>"


def figure(f):
    src = []
    for k in f["sources"]:
        s = D["sources"][k]
        src.append(f'<li><a href="{E(s["url"])}">{E(s["text"])}</a></li>' if s.get("url") else f'<li>{E(s["text"])}</li>')
    notes = []
    if f.get("note"):
        notes.append(E(f["note"]))
    if f.get("computed"):
        notes.append("Computed for the book from the public files named.")
    if f.get("hub"):
        h = D["hub"][f["hub"]]
        notes.append(f'The current series: <a href="{E(h["url"])}">{E(h["text"])}</a>.')
    return f'''
    <article class="fig" id="{E(f["id"])}">
      <p class="big">{E(f["figure"])}<a class="permalink" href="#{E(f["id"])}" aria-label="Link to this figure">#</a></p>
      <p class="label">{E(f["label"])}</p>
      <p class="text">{E(f["text"])}</p>
      {f'<p class="caveat">{E(f["caveat"])}</p>' if f.get("caveat") else ""}
      {chart(f["chart"]) if f.get("chart") else ""}
      <div class="src">Where it comes from:<ol>{"".join(src)}</ol>{(" ".join(notes)) if notes else ""}</div>
    </article>'''


toc, body = [], []
for ch in D["chapters"]:
    cid = f"chapter-{ch['n']}"
    toc.append(f'<li><a href="#{cid}">{E(ch["title"])}</a></li>')
    body.append(f'''
  <section class="chapter" id="{cid}">
    <h2><span class="num">Chapter {ch["n"]}</span>{E(ch["title"])}</h2>{"".join(figure(f) for f in ch["figures"])}
  </section>''')
count = sum(len(c["figures"]) for c in D["chapters"])

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Figures Behind the Book | We Share the Same Ground</title>
<meta name="description" content="The figures in We Share the Same Ground, chapter by chapter, each with where it comes from.">
<meta name="theme-color" content="#0e141c">
<meta property="og:title" content="The figures behind We Share the Same Ground">
<meta property="og:description" content="The book's figures, chapter by chapter, each with where it comes from.">
<meta property="og:image" content="https://thesameground.com/share.jpg">
<link rel="canonical" href="https://thesameground.com/figures.html">
<link rel="preload" href="fonts/crimson-pro-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
</head>
<body>
<div class="page">
  <p class="crumb"><a href="./">We Share the Same Ground</a></p>
  <h1>The figures behind the book</h1>
  <hr class="rule">
  <div class="intro">
    <p>The book tells its story plainly and keeps its sources out of the telling. This page gives them back: {count} of the figures it uses, chapter by chapter, each with where it comes from, so that any reader can check one.</p>
    <p>Where the book worked a figure out itself from public data, the page says so and links to the public files, and to the current series where NEPA Data keeps one. More figures will be added, and any correction will be noted here.</p>
    <p class="asof">{E(D["as_of"])}.</p>
  </div>
  <ul class="toc">{"".join(toc)}</ul>
{"".join(body)}
</div>
<div class="ground" aria-hidden="true"></div>
<footer><p>Copyright 2026 Frank Sindaco</p></footer>
</body>
</html>
'''
open("figures.html", "w").write(page)
print(f"figures.html: {count} figures in {len(D['chapters'])} chapters")
