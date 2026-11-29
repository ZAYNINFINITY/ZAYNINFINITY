#!/usr/bin/env python3
"""Builds the Featured Projects scroll from projects.json.

    pip install fonttools
    python scroll-builder/build_scroll.py

Writes assets/scroll/*.svg and rewrites the block between the
<!--FEATURED:START ...--> and <!--FEATURED:END--> markers in readme.md / README.md.
Text is converted to vector paths, so the fonts never need to load on GitHub.
"""
import html, json, math, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "assets" / "scroll"
README = next((f for f in ROOT.iterdir() if f.name.lower() == "readme.md"), ROOT / "README.md")
DATA = json.loads((HERE / "projects.json").read_text(encoding="utf-8"))
PROJECTS, TITLE = DATA["projects"], DATA.get("title", "Featured Projects")

sys.path.insert(0, str(HERE))
from textkit import F_NAME, F_BODY, F_META, text_width, text_path, wrap, slug

# ---------- geometry (px, 800 wide like the reference proportions) ----------
W = 800
CAP_L, CAP_R = (26, 82), (718, 774)
PAPER_X0, PAPER_X1 = 90, 710
TOP_Y, PLATE_B = 20, 96
TX0, TX1 = 126, 674
INK, INK2, META, RED = "#26170f", "#3a2719", "#5b4330", "#8a1c1c"
NAME_SZ, BODY_SZ, META_SZ, TITLE_SZ = 29, 17.5, 15.5, 30
HEADER_Y0 = 12

# ---------- layout ----------
rows, y = [], PLATE_B
for i, p in enumerate(PROJECTS):
    lines = wrap(F_BODY, p["description"], BODY_SZ, TX1 - TX0)
    pad_top = 46 if i == 0 else 26
    nb = pad_top + 24
    d0 = nb + 31
    mb = d0 + 24 * (len(lines) - 1) + 29
    h = mb + 26
    rows.append(dict(i=i, p=p, lines=lines, y0=y, y1=y + h, nb=y + nb, d0=y + d0, mb=y + mb))
    y += h
ROWS_END = y
H = ROWS_END + 34
MID = (PLATE_B + H) / 2

def spiral(cx, cy, turns=2.6, b=7.2, r0=6):
    n, tmax = 260, turns * 2 * math.pi
    L, R = [], []
    for k in range(n + 1):
        t = tmax * k / n
        r = r0 + b * t
        px, py = cx + r * math.cos(t), cy + r * math.sin(t)
        dx, dy = b * math.cos(t) - r * math.sin(t), b * math.sin(t) + r * math.cos(t)
        l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l
        w = (9 + 11 * (k / n)) / 2
        L.append((px + nx * w, py + ny * w)); R.append((px - nx * w, py - ny * w))
    return "M" + " L".join(f"{a:.1f},{c:.1f}" for a, c in L + R[::-1]) + "Z"

SPIRAL, SP_R = spiral(W / 2 + 4, MID + 6), 140

def defs():
    return f'''<defs>
<linearGradient id="paper" x1="0" x2="1"><stop offset="0" stop-color="#e4d9ba"/><stop offset=".05" stop-color="#efe6cc"/><stop offset=".5" stop-color="#f3ecd6"/><stop offset=".95" stop-color="#efe6cc"/><stop offset="1" stop-color="#e4d9ba"/></linearGradient>
<linearGradient id="shL" x1="0" x2="1"><stop offset="0" stop-color="#3b2a12" stop-opacity=".22"/><stop offset="1" stop-color="#3b2a12" stop-opacity="0"/></linearGradient>
<linearGradient id="shR" x1="1" x2="0"><stop offset="0" stop-color="#3b2a12" stop-opacity=".22"/><stop offset="1" stop-color="#3b2a12" stop-opacity="0"/></linearGradient>
<linearGradient id="cap" x1="0" x2="1"><stop offset="0" stop-color="#9c1018"/><stop offset=".22" stop-color="#e3242c"/><stop offset=".55" stop-color="#c4151d"/><stop offset="1" stop-color="#5e070d"/></linearGradient>
<linearGradient id="capGloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".78" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".55"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a2b1d"/><stop offset=".45" stop-color="#5a160f"/><stop offset="1" stop-color="#2e0907"/></linearGradient>
<linearGradient id="navy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a2147"/><stop offset="1" stop-color="#080c22"/></linearGradient>
<radialGradient id="scale" cx=".5" cy=".78" r=".75"><stop offset="0" stop-color="#e5262e"/><stop offset=".6" stop-color="#b8121b"/><stop offset="1" stop-color="#6d0a10"/></radialGradient>
<pattern id="scales" width="28" height="28" patternUnits="userSpaceOnUse">
 <g stroke="#2a0608" stroke-width="1.1" fill="url(#scale)"><circle cx="0" cy="0" r="14"/><circle cx="28" cy="0" r="14"/><circle cx="14" cy="14" r="14"/><circle cx="0" cy="28" r="14"/><circle cx="28" cy="28" r="14"/></g>
 <g fill="none" stroke="#7a0b12" stroke-width="1" opacity=".9"><circle cx="14" cy="14" r="9"/><circle cx="0" cy="0" r="9"/><circle cx="28" cy="0" r="9"/><circle cx="0" cy="28" r="9"/><circle cx="28" cy="28" r="9"/></g>
 <g fill="none" stroke="#f0707a" stroke-width=".7" opacity=".45"><circle cx="14" cy="14" r="4.6"/><circle cx="0" cy="0" r="4.6"/><circle cx="28" cy="0" r="4.6"/><circle cx="0" cy="28" r="4.6"/><circle cx="28" cy="28" r="4.6"/></g>
</pattern>
<filter id="grain" filterUnits="userSpaceOnUse" x="{PAPER_X0}" y="-100" width="{PAPER_X1-PAPER_X0}" height="{int(H)+200}"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="11"/><feColorMatrix type="matrix" values="0 0 0 0 .40  0 0 0 0 .31  0 0 0 0 .16  1.3 0 0 0 -.52"/></filter>
<filter id="mottle" filterUnits="userSpaceOnUse" x="{PAPER_X0}" y="-100" width="{PAPER_X1-PAPER_X0}" height="{int(H)+200}"><feTurbulence type="fractalNoise" baseFrequency=".012 .02" numOctaves="2" seed="4"/><feColorMatrix type="matrix" values="0 0 0 0 .62  0 0 0 0 .5  0 0 0 0 .28  1.4 0 0 0 -.62"/></filter>
</defs>'''

def paper_layers(a, b):
    h = b - a
    s = f'<clipPath id="pc"><rect x="{PAPER_X0}" y="{a}" width="{PAPER_X1-PAPER_X0}" height="{h}"/></clipPath>'
    s += f'<rect x="{PAPER_X0-8}" y="{a}" width="{PAPER_X1-PAPER_X0+16}" height="{h}" fill="#ece3c8"/>'
    s += f'<rect x="{PAPER_X0}" y="{a}" width="{PAPER_X1-PAPER_X0}" height="{h}" fill="url(#paper)"/>'
    s += f'<g clip-path="url(#pc)"><rect x="{PAPER_X0}" y="{a-100}" width="{PAPER_X1-PAPER_X0}" height="{h+200}" filter="url(#mottle)" opacity=".45"/>'
    s += f'<rect x="{PAPER_X0}" y="{a-100}" width="{PAPER_X1-PAPER_X0}" height="{h+200}" filter="url(#grain)" opacity=".32"/></g>'
    return s

def watermark(a, b):
    cy = MID + 6
    if cy + SP_R < a or cy - SP_R > b: return ""
    return f'<path d="{SPIRAL}" fill="#d6c186" opacity=".36"/>'

def edges(a, b):
    h = b - a
    return (f'<rect x="{PAPER_X0}" y="{a}" width="16" height="{h}" fill="url(#shL)"/>'
            f'<rect x="{PAPER_X1-16}" y="{a}" width="16" height="{h}" fill="url(#shR)"/>'
            f'<line x1="{PAPER_X0+.5}" x2="{PAPER_X0+.5}" y1="{a}" y2="{b}" stroke="#a89774" stroke-width="1"/>'
            f'<line x1="{PAPER_X1-.5}" x2="{PAPER_X1-.5}" y1="{a}" y2="{b}" stroke="#a89774" stroke-width="1"/>')

def strips(a, b):
    h = b - a
    s = ""
    for x0, x1 in (CAP_L, CAP_R):
        s += f'<rect x="{x0}" y="{a}" width="{x1-x0}" height="{h}" fill="url(#scales)"/>'
        s += f'<line x1="{x0+.5}" x2="{x0+.5}" y1="{a}" y2="{b}" stroke="#2a0608" stroke-width="1.4"/>'
        s += f'<line x1="{x1-.5}" x2="{x1-.5}" y1="{a}" y2="{b}" stroke="#2a0608" stroke-width="1.4"/>'
    return s

def header_block():
    s = '<path d="M26,38 H12 Q0,38 0,50 V66 Q0,78 12,78 H26 Z" fill="url(#wood)" stroke="#1d0504" stroke-width="1"/>'
    s += '<path d="M774,38 H788 Q800,38 800,50 V66 Q800,78 788,78 H774 Z" fill="url(#wood)" stroke="#1d0504" stroke-width="1"/>'
    s += '<path d="M6,44 H24" stroke="#c4553a" stroke-width="1.2" opacity=".45" stroke-linecap="round"/>'
    s += '<path d="M794,44 H776" stroke="#c4553a" stroke-width="1.2" opacity=".35" stroke-linecap="round"/>'
    s += f'<rect x="82" y="{TOP_Y}" width="636" height="{PLATE_B-TOP_Y}" fill="#ece3c8"/>'
    for x0, x1 in (CAP_L, CAP_R):
        s += f'<rect x="{x0}" y="{TOP_Y}" width="{x1-x0}" height="{PLATE_B-TOP_Y}" fill="url(#cap)" stroke="#2a0608" stroke-width="1.2"/>'
        s += f'<rect x="{x0}" y="{TOP_Y}" width="{x1-x0}" height="{PLATE_B-TOP_Y}" fill="url(#capGloss)"/>'
    s += f'<rect x="92" y="{TOP_Y}" width="616" height="{PLATE_B-TOP_Y}" fill="url(#navy)" stroke="#05081a" stroke-width="1"/>'
    s += f'<rect x="103" y="{TOP_Y+10}" width="594" height="{PLATE_B-TOP_Y-20}" fill="#f6efdc" stroke="#05081a" stroke-width="1"/>'
    s += f'<rect x="103" y="{TOP_Y+10}" width="594" height="5" fill="#000" opacity=".07"/>'
    # title written on the plate + animated open cue
    s += f'<path d="{text_path(F_NAME, TITLE, TITLE_SZ, TX0, 69)}" fill="{INK}"/>'
    hint = "Click to open or close"
    hw = text_width(F_META, hint, META_SZ, .4)
    hx = TX1 - 18 - hw
    cue = f'<path d="{text_path(F_META, hint, META_SZ, hx, 63, .4)}" fill="{RED}"/>'
    cue += (f'<path d="M0,0 L6,6.5 L12,0" transform="translate({TX1-12},53)" fill="none" stroke="{RED}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">'
            f'<animateTransform attributeName="transform" type="translate" values="{TX1-12} 51;{TX1-12} 57;{TX1-12} 51" '
            f'dur="1.4s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/></path>')
    s += f'<g>{cue}<animate attributeName="opacity" values="1;.35;1" dur="2.8s" repeatCount="indefinite"/></g>'
    return s

def bottom_block(b):
    return (f'<rect x="{PAPER_X0}" y="{b-9}" width="{PAPER_X1-PAPER_X0}" height="9" fill="#d3c7a4"/>'
            f'<line x1="{PAPER_X0}" x2="{PAPER_X1}" y1="{b-9.5}" y2="{b-9.5}" stroke="#a89774" stroke-width="1"/>')

def row_text(r):
    p, e = r["p"], html.escape
    out = f'<path d="{text_path(F_NAME, p["name"], NAME_SZ, TX0, r["nb"])}" fill="{INK}"/>'
    nw = text_width(F_NAME, p["name"], NAME_SZ)
    out += f'<line x1="{TX0}" x2="{TX0+nw:.1f}" y1="{r["nb"]+6:.1f}" y2="{r["nb"]+6:.1f}" stroke="{RED}" stroke-width="1" opacity=".5"/>'
    for k, ln in enumerate(r["lines"]):
        out += f'<path d="{text_path(F_BODY, ln, BODY_SZ, TX0, r["d0"]+24*k)}" fill="{INK2}"/>'
    out += f'<path d="{text_path(F_META, p["tech"], META_SZ, TX0, r["mb"], .6)}" fill="{META}"/>'
    sw = text_width(F_META, p["status"], META_SZ, .4)
    out += f'<path d="{text_path(F_META, p["status"], META_SZ, TX1-sw, r["mb"], .4)}" fill="{RED}"/>'
    if r["i"] < len(PROJECTS) - 1:
        out += f'<line x1="{TX0}" x2="{TX1}" y1="{r["y1"]-.5}" y2="{r["y1"]-.5}" stroke="#a68f5e" stroke-width="1" opacity=".35"/>'
    return out

def svg(a, b, body, title, href=None, width=W):
    inner = f'<a href="{html.escape(href)}" target="_blank">{body}</a>' if href else body
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{b-a}" viewBox="0 {a} {width} {b-a}" role="img">'
            f'<title>{html.escape(title)}</title>{defs()}{inner}</svg>')

def row_slice(r):
    a, b = r["y0"], r["y1"]
    body = paper_layers(a, b) + watermark(a, b) + row_text(r) + edges(a, b) + strips(a, b)
    return svg(a, b, body, r["p"]["name"], r["p"]["url"])

def header_slice():
    # header only: no paper layers needed.
    body = header_block()
    return svg(HEADER_Y0, PLATE_B, body, TITLE)

def bottom_slice():
    a, b = ROWS_END, H
    body = paper_layers(a, b) + watermark(a, b) + edges(a, b) + strips(a, b) + bottom_block(b)
    return svg(a, b, body, "End of scroll")

# ---------- write files ----------
OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob("scroll-*.svg"): old.unlink()
files = [("scroll-00-header.svg", header_slice(), TITLE, None)]
for r in rows:
    p = r["p"]
    alt = f'{p["name"]}: {p["description"]} {p["tech"]}. {p["status"]}.'
    files.append((f'scroll-{r["i"]+1:02d}-{slug(p["name"])}.svg', row_slice(r), alt, p["url"]))
files.append((f"scroll-{len(rows)+1:02d}-end.svg", bottom_slice(), "", None))
for fn, data, _, _ in files:
    (OUT / fn).write_text(data, encoding="utf-8")

# ---------- README block ----------
def q(s): return html.escape(s, quote=True)
lines = ["<!--FEATURED:START generated by scroll-builder/build_scroll.py from scroll-builder/projects.json - edit the JSON, not this block-->",
         '<div align="center">', "", "<details>",
         f'<summary><br/><img src="assets/scroll/{files[0][0]}" alt="{q(TITLE)}: click to open or close" align="top" width="{W}"/></summary>']
for k, (fn, _, alt, url) in enumerate(files[1:]):
    img = f'<img src="assets/scroll/{fn}" alt="{q(alt)}" align="top" width="{W}"/>'
    last = k == len(files) - 2
    lines.append((f'<a href="{q(url)}">{img}</a>' if url else img) + ("" if last else "<br/>"))
lines += ["</details>", "", "</div>", "<!--FEATURED:END-->"]
block = "\n".join(lines)

if README.exists():
    txt = README.read_text(encoding="utf-8")
    pat = re.compile(r"<!--FEATURED:START.*?<!--FEATURED:END-->", re.S)
    if pat.search(txt):
        README.write_text(pat.sub(lambda m: block, txt), encoding="utf-8")
        print("README.md updated between the FEATURED markers.")
    else:
        print("README.md has no FEATURED markers; paste this block under '## Featured Projects':\n" + block)
else:
    print("No README.md next to scroll-builder/; block printed below:\n" + block)
print(f"{len(rows)} projects, {len(files)} SVG files in {OUT}")
