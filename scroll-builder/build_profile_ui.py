#!/usr/bin/env python3
"""Builds the About card, dividers, tech labels, connect buttons and the footer tagline.

    pip install fonttools pillow
    python scroll-builder/build_profile_ui.py

Output goes to assets/ui/ and assets/about/. If kakashi_peek_transparent.png exists
next to README.md it is embedded in the About card and animated (peek in, hold, retreat).
"""
import base64, html, io, math, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from textkit import F_NAME, F_BODY, F_META, F_MONO, F_MONO_B, text_width, text_path, wrap

ROOT = HERE.parent
UI, ABOUT = ROOT / "assets" / "ui", ROOT / "assets" / "about"
KAKASHI = Path(os.environ.get("KAKASHI_PNG", ROOT / "kakashi_peek_transparent.png"))
UI.mkdir(parents=True, exist_ok=True); ABOUT.mkdir(parents=True, exist_ok=True)

OBS0, OBS1 = "#04070f", "#0b1020"
CRIM, CRIM_D, CRIM_L = "#e5262e", "#8a1c1c", "#c9444b"
CREAM, CREAM_D, GOLD, MUTED = "#f3ecd6", "#cfc4a6", "#d6c186", "#8d8571"
GRID = '<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#fff" stroke-opacity=".035" stroke-width="1"/></pattern>'

def P(font, s, size, x, y, fill, track=0.0, extra=""):
    return f'<path d="{text_path(font, s, size, x, y, track)}" fill="{fill}"{extra}/>'

def svg(w, h, inner, title, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<title>{html.escape(title)}</title><defs>{defs}</defs>{inner}</svg>')

def spiral(cx, cy, turns=2.6, b=7.2, r0=6, w0=9, w1=20):
    n, tmax = 240, turns * 2 * math.pi
    L, R = [], []
    for k in range(n + 1):
        t = tmax * k / n; r = r0 + b * t
        px, py = cx + r * math.cos(t), cy + r * math.sin(t)
        dx, dy = b * math.cos(t) - r * math.sin(t), b * math.sin(t) + r * math.cos(t)
        l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l
        w = (w0 + (w1 - w0) * k / n) / 2
        L.append((px + nx * w, py + ny * w)); R.append((px - nx * w, py - ny * w))
    return "M" + " L".join(f"{a:.1f},{c:.1f}" for a, c in L + R[::-1]) + "Z"

def write(path, s):
    path.write_text(s, encoding="utf-8"); return path.name

# ------------------------------------------------------------------ About card
ABOUT_ROWS = [
    ("Name", "Zain Ul Abideen", "name"),
    ("Alias", "ZAYNINFINITY", "alias"),
    ("University", "PAF-IAST", "text"),
    ("Role", "MERN Stack Developer & CS Student", "text"),
    ("Location", "Pakistan", "text"),
    ("Building", "Full-stack applications & software products", "text"),
    ("Learning", ["JavaScript", "TypeScript", "DSA", "Software architecture"], "chips"),
    ("Interests", ["Product development", "AI integration", "Cybersecurity"], "chips"),
    ("Fun Fact", "The World Is Unpredictable — so I build things that adapt", "text"),
]
ABOUT_ALT = ("About Zain Ul Abideen. Name: Zain Ul Abideen. Alias: ZAYNINFINITY. University: PAF-IAST. "
             "Role: MERN Stack Developer & CS Student. Location: Pakistan. "
             "Building: Full-stack applications & software products. "
             "Learning: JavaScript, TypeScript, DSA & software architecture. "
             "Interests: Product development, AI integration & cybersecurity. "
             "Fun Fact: The World Is Unpredictable — so I build things that adapt.")

def kakashi_data():
    if not KAKASHI.exists(): return None
    raw = KAKASHI.read_bytes()
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        im.thumbnail((340, 600))
        buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
        return base64.b64encode(buf.getvalue()).decode(), im.size
    except ImportError:
        print("Pillow not installed: embedding the PNG unresized (pip install pillow to shrink it).")
        import struct
        w, h = struct.unpack(">II", raw[16:24])
        return base64.b64encode(raw).decode(), (w, h)

def about_card():
    W, X0, LBL, VAL, VAL_MAX = 800, 40, 40, 205, 760
    kd = kakashi_data()
    DW = 176
    if kd:
        b64, (iw, ih) = kd
        DH = DW * ih / iw
        TUCK = 6                                   # bottom px of the image hidden behind the card edge (the "ledge")
        top = int(2 + DH - TUCK)
    else:
        top = 2
    y = top + 62
    rows = []
    for label, val, kind in ABOUT_ROWS:
        if kind == "chips":
            x, lines, placed = VAL, 1, []
            for it in val:
                cw = text_width(F_MONO, it, 12.5, .4) + 26
                if x + cw > VAL_MAX: x, lines = VAL, lines + 1
                placed.append((it, x, lines - 1, cw)); x += cw + 10
            h = max(46, 18 + lines * 34)
            rows.append((label, kind, placed, y, h))
        else:
            ls = [val] if kind in ("alias", "name") else wrap(F_BODY, val, 18, VAL_MAX - VAL)
            h = 46 + 24 * (len(ls) - 1)
            rows.append((label, kind, ls, y, h))
        y += h
    H = y + 22
    s = ""
    if kd:
        x0 = 64; hide = DH + 10
        cxr, cyr = x0 + DW / 2, 2 + DH                         # rotate about the bottom centre (the ledge)
        s += (f'<g><g><image href="data:image/png;base64,{b64}" x="{x0}" y="2" width="{DW}" height="{DH:.1f}" preserveAspectRatio="xMidYMax meet"/>'
              f'<animateTransform attributeName="transform" type="rotate" dur="9s" repeatCount="indefinite" '
              f'values="0 {cxr:.1f} {cyr:.1f};0 {cxr:.1f} {cyr:.1f};-2 {cxr:.1f} {cyr:.1f};2 {cxr:.1f} {cyr:.1f};0 {cxr:.1f} {cyr:.1f};0 {cxr:.1f} {cyr:.1f}" '
              f'keyTimes="0;.22;.36;.52;.62;1"/></g>'
              f'<animateTransform attributeName="transform" type="translate" dur="9s" repeatCount="indefinite" '
              f'values="0 {hide:.1f};0 {hide:.1f};0 0;0 0;0 {hide:.1f};0 {hide:.1f}" keyTimes="0;.06;.20;.60;.68;1" '
              f'calcMode="spline" keySplines="0 0 1 1;.2 .9 .3 1;0 0 1 1;.6 0 .8 .2;0 0 1 1"/></g>')
    s += f'<rect x="1" y="{top}" width="{W-2}" height="{H-top-1}" rx="14" fill="url(#bg)"/>'
    s += f'<rect x="1" y="{top}" width="{W-2}" height="{H-top-1}" rx="14" fill="url(#grid)"/>'
    s += f'<clipPath id="cc"><rect x="1" y="{top}" width="{W-2}" height="{H-top-1}" rx="14"/></clipPath>'
    s += f'<g clip-path="url(#cc)"><path d="{spiral(W-120, (top+H)/2+10, b=9.5, w0=11, w1=26)}" fill="{CRIM}" opacity=".055"/></g>'
    s += f'<rect x="1.5" y="{top+.5}" width="{W-3}" height="{H-top-2}" rx="13.5" fill="none" stroke="url(#edge)" stroke-width="1.2"/>'
    s += f'<rect x="{W-X0-64}" y="{top}" width="64" height="3" rx="1.5" fill="{CRIM}"/>'
    s += P(F_MONO, "zayninfinity / about", 12.5, X0, top + 38, MUTED, 1.2)
    s += f'<rect x="{W-X0-8}" y="{top+27}" width="8" height="8" fill="{CRIM}" opacity=".9"><animate attributeName="opacity" values=".9;.25;.9" dur="3.2s" repeatCount="indefinite"/></rect>'
    s += f'<line x1="{X0}" x2="{W-X0}" y1="{top+54}" y2="{top+54}" stroke="#fff" stroke-opacity=".08"/>'
    for i, (label, kind, data, ry, h) in enumerate(rows):
        base = ry + 29
        s += P(F_MONO, label.upper(), 12, LBL, base - 1, CRIM_L, 1.8)
        if kind == "chips":
            for it, cx, ln, cw in data:
                cy = ry + 10 + ln * 34
                s += f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="26" rx="13" fill="{CRIM}" fill-opacity=".09" stroke="{CRIM}" stroke-opacity=".55"/>'
                s += P(F_MONO, it, 12.5, cx + 13, cy + 17.5, "#eadfc4", .4)
        elif kind == "name":
            s += P(F_NAME, data[0], 25, VAL, base + 1, CREAM, 1.0)
        elif kind == "alias":
            s += P(F_MONO_B, data[0], 17, VAL, base, CRIM, 1.6)
        else:
            for k, ln in enumerate(data):
                s += P(F_BODY, ln, 18, VAL, base + 24 * k, CREAM)
        if i < len(rows) - 1:
            s += f'<line x1="{X0}" x2="{W-X0}" y1="{ry+h-.5}" y2="{ry+h-.5}" stroke="#fff" stroke-opacity=".055"/>'
    defs = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{OBS1}"/><stop offset="1" stop-color="{OBS0}"/></linearGradient>'
            f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CRIM}" stop-opacity=".85"/><stop offset=".35" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="{CRIM}" stop-opacity=".45"/></linearGradient>'
            + GRID)
    return svg(W, int(H), s, "About Zain Ul Abideen", defs)

name = write(ABOUT / "about-card.svg", about_card())
print("about:", name, "(kakashi embedded)" if KAKASHI.exists() else "(no kakashi_peek_transparent.png found: card built without the peek)")

# ------------------------------------------------------------------ divider
def divider():
    W, H, cx = 800, 28, 400
    sp = spiral(cx, 14, turns=2.2, b=0.62, r0=1, w0=1.1, w1=2.4)
    s = (f'<rect x="40" y="13.4" width="316" height="1.2" fill="url(#dl)"/><rect x="444" y="13.4" width="316" height="1.2" fill="url(#dr)"/>'
         f'<path d="{sp}" fill="#c9a94f"/>')
    defs = (f'<linearGradient id="dl" x1="0" x2="1"><stop offset="0" stop-color="{CRIM}" stop-opacity="0"/><stop offset="1" stop-color="{CRIM}" stop-opacity=".8"/></linearGradient>'
            f'<linearGradient id="dr" x1="0" x2="1"><stop offset="0" stop-color="{CRIM}" stop-opacity=".8"/><stop offset="1" stop-color="{CRIM}" stop-opacity="0"/></linearGradient>')
    return svg(W, H, s, "Divider", defs)
write(UI / "divider.svg", divider())

# ------------------------------------------------------------------ tech group labels
def group_label(text):
    W, H = 800, 34
    t = text.upper(); tw = text_width(F_MONO_B, t, 13, 2.2)
    x0 = (W - tw) / 2
    s = f'<rect x="{x0-22:.1f}" y="12.5" width="8" height="8" fill="{CRIM}" transform="rotate(45 {x0-18:.1f} 16.5)"/>'
    s += P(F_MONO_B, t, 13, x0, 22, "#d0202a", 2.2)
    s += f'<rect x="40" y="16.4" width="{x0-40-34:.1f}" height="1.2" fill="url(#ll)"/><rect x="{x0+tw+34:.1f}" y="16.4" width="{W-40-(x0+tw+34):.1f}" height="1.2" fill="url(#lr)"/>'
    defs = (f'<linearGradient id="ll" x1="0" x2="1"><stop offset="0" stop-color="{CRIM}" stop-opacity="0"/><stop offset="1" stop-color="{CRIM}" stop-opacity=".7"/></linearGradient>'
            f'<linearGradient id="lr" x1="0" x2="1"><stop offset="0" stop-color="{CRIM}" stop-opacity=".7"/><stop offset="1" stop-color="{CRIM}" stop-opacity="0"/></linearGradient>')
    return svg(W, H, s, text, defs)
for fn, t in [("tech-frontend", "Frontend"), ("tech-backend", "Backend & Database"), ("tech-tools", "Languages & Tools")]:
    write(UI / f"{fn}.svg", group_label(t))

# ------------------------------------------------------------------ connect buttons (mini scrolls)
def button(label):
    tw = text_width(F_NAME, label, 19, .8)
    W, H = int(tw + 74), 46
    s = f'<rect x="12" y="4" width="{W-24}" height="{H-8}" fill="url(#pp)"/>'
    s += f'<rect x="12" y="4" width="{W-24}" height="3" fill="#0c1330"/><rect x="12" y="{H-7}" width="{W-24}" height="3" fill="#0c1330"/>'
    for x in (2, W - 14):
        s += f'<rect x="{x}" y="2" width="12" height="{H-4}" rx="2" fill="url(#cp)" stroke="#2a0608"/>'
    s += P(F_NAME, label, 19, (W - tw) / 2, 29.5, "#26170f", .8)
    defs = (f'<linearGradient id="pp" x1="0" x2="1"><stop offset="0" stop-color="#e4d9ba"/><stop offset=".12" stop-color="#f3ecd6"/><stop offset=".88" stop-color="#f3ecd6"/><stop offset="1" stop-color="#e4d9ba"/></linearGradient>'
            f'<linearGradient id="cp" x1="0" x2="1"><stop offset="0" stop-color="#9c1018"/><stop offset=".4" stop-color="#e3242c"/><stop offset="1" stop-color="#5e070d"/></linearGradient>')
    return svg(W, H, s, label, defs), W, H
BTN = {}
for fn, t in [("btn-linkedin", "LinkedIn"), ("btn-email", "Email"), ("btn-github", "GitHub")]:
    doc, w, h = button(t); write(UI / f"{fn}.svg", doc); BTN[fn] = (w, h)

# ------------------------------------------------------------------ genjutsu tagline
TAGLINE = '"Focus, strategy, and discipline are the keys to mastering any skill."'
def tagline():
    W, H, cx, cy = 800, 170, 400, 85
    ls = wrap(F_BODY, TAGLINE, 24, 640)
    lh = 34; y0 = cy - (len(ls) - 1) * lh / 2 + 8
    body = ""
    for k, ln in enumerate(ls):
        x = (W - text_width(F_BODY, ln, 24)) / 2
        body += text_path(F_BODY, ln, 24, x, y0 + k * lh) + " "
    s = f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/><rect width="{W}" height="{H}" rx="16" fill="url(#grid)"/>'
    s += '<clipPath id="pc"><rect width="800" height="170" rx="16"/></clipPath><g clip-path="url(#pc)">'
    for i in range(3):
        s += (f'<circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{CRIM}" stroke-width="1.4" opacity="0">'
              f'<animate attributeName="r" values="10;330" dur="8s" begin="{i*2.67:.2f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines=".2 .6 .4 1"/>'
              f'<animate attributeName="opacity" values="0;.5;0" keyTimes="0;.18;1" dur="8s" begin="{i*2.67:.2f}s" repeatCount="indefinite"/></circle>')
    s += '</g>'
    # red afterimage (slowly drifting ghost) + main text with a faint displacement shimmer
    s += (f'<g opacity=".32" filter="url(#blur)"><path d="{body}" fill="{CRIM}"/>'
          f'<animateTransform attributeName="transform" type="translate" values="-2.5 0;2.5 .6;-2.5 0" dur="6s" repeatCount="indefinite"/></g>')
    s += f'<g filter="url(#bend)"><path d="{body}" fill="{CREAM}"/></g>'
    s += f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="url(#edge)" stroke-width="1.2"/>'
    defs = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{OBS1}"/><stop offset="1" stop-color="{OBS0}"/></linearGradient>'
            f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CRIM}" stop-opacity=".8"/><stop offset=".5" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="{CRIM}" stop-opacity=".5"/></linearGradient>'
            + GRID +
            '<filter id="blur" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="1.4"/></filter>'
            '<filter id="bend" x="-5%" y="-30%" width="110%" height="160%">'
            '<feTurbulence type="fractalNoise" baseFrequency=".008 .03" numOctaves="1" seed="3" result="n">'
            '<animate attributeName="baseFrequency" values=".008 .03;.013 .045;.008 .03" dur="7s" repeatCount="indefinite"/></feTurbulence>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G">'
            '<animate attributeName="scale" values="1.6;1.6;5.5;1.6;1.6" keyTimes="0;.72;.8;.9;1" dur="8s" repeatCount="indefinite"/></feDisplacementMap></filter>')
    return svg(W, H, s, "Focus, strategy, and discipline are the keys to mastering any skill.", defs)
from genjutsu import genjutsu
write(UI / "tagline-genjutsu.svg", genjutsu())
print("ui assets:", sorted(p.name for p in UI.glob("*.svg")))

# ------------------------------------------------------------------ header (name + typed roles) and footer
ROLES = ["MERN Stack Developer", "Software Developer", "Building Practical Products"]
def waves(W, H, base, layers):
    out = ""
    for amp, period, phase, op, dur, stroke in layers:
        pts = [f"{x},{base + amp*math.sin(2*math.pi*x/period + phase):.1f}" for x in range(0, W + int(period*2) + 1, 8)]
        d = "M" + " L".join(pts) + f" L{W+int(period*2)},{H} L0,{H}Z"
        st = f' stroke="{CRIM}" stroke-opacity=".5" stroke-width="1"' if stroke else ""
        out += (f'<path d="{d}" fill="{CRIM}" fill-opacity="{op}"{st}>'
                f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-period*2} 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    return out

def panel_defs():
    return (f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{OBS0}"/><stop offset="1" stop-color="{OBS1}"/></linearGradient>'
            f'<radialGradient id="glowR" cx=".82" cy=".1" r=".7"><stop offset="0" stop-color="{CRIM}" stop-opacity=".20"/><stop offset="1" stop-color="{CRIM}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="glowB" cx=".1" cy=".9" r=".6"><stop offset="0" stop-color="#1a2660" stop-opacity=".55"/><stop offset="1" stop-color="#1a2660" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CRIM}" stop-opacity=".8"/><stop offset=".5" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="{CRIM}" stop-opacity=".5"/></linearGradient>'
            '<filter id="soft" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="5"/></filter>' + GRID)

def header():
    W, H = 800, 224
    name = "Zain Ul Abideen"
    nw = text_width(F_NAME, name, 58, 2.0); nx = (W - nw) / 2
    meta = "@ZAYNINFINITY"; mw = text_width(F_MONO, meta, 12.5, 5.0)
    s = f'<clipPath id="pc"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
    s += f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/><g clip-path="url(#pc)">'
    s += f'<rect width="{W}" height="{H}" fill="url(#glowR)"/><rect width="{W}" height="{H}" fill="url(#glowB)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>'
    s += f'<path d="{spiral(640, 96, b=13, w0=14, w1=34)}" fill="{CRIM}" opacity=".06"/>'
    s += waves(W, H, 196, [(7, 400, 0.0, .10, 14, False), (6, 320, 1.7, .16, 10, False), (5, 280, 3.1, .26, 7, True)])
    s += '</g>'
    s += P(F_MONO, meta, 12.5, (W - mw) / 2, 52, CRIM_L, 5.0)
    s += f'<g filter="url(#soft)" opacity=".28"><path d="{text_path(F_NAME, name, 58, nx, 118, 2.0)}" fill="{CRIM}"/></g>'
    s += P(F_NAME, name, 58, nx, 118, CREAM, 2.0)
    # typed roles (SMIL): each role is revealed by an animated clip width, then replaced by the next
    S, TD, n = 3.8, 1.5, len(ROLES); T = S * n; f = 1 / n
    defs_clips = ""
    for i, r in enumerate(ROLES):
        txt = r; tw = text_width(F_MONO, "> " + txt, 20, .6); x0 = (W - tw) / 2
        kt = [0, i*f, i*f + TD/T, (i+1)*f - .02*f, (i+1)*f, 1] if i < n - 1 else [0, i*f, i*f + TD/T, 1 - .02*f, 1, 1]
        kts = ";".join(f"{k:.4f}" for k in kt)
        wv = f"0;0;{tw+4:.1f};{tw+4:.1f};0;0"
        base_w = tw + 4 if i == 0 else 0
        defs_clips += (f'<clipPath id="r{i}"><rect x="{x0-2:.1f}" y="146" width="{base_w:.1f}" height="34">'
                       f'<animate attributeName="width" values="{wv}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/></rect></clipPath>')
        cx_vals = ";".join([f"{x0-2:.1f}", f"{x0-2:.1f}", f"{x0+tw:.1f}", f"{x0+tw:.1f}", f"{x0-2:.1f}", f"{x0-2:.1f}"])
        s += (f'<g clip-path="url(#r{i})">{P(F_MONO_B, ">", 20, x0, 169, CRIM)}'
              f'{P(F_MONO, txt, 20, x0 + text_width(F_MONO, "> ", 20, .6) + .6, 169, CREAM, .6)}</g>')
        s += (f'<rect x="{x0+tw if i==0 else x0-2:.1f}" y="152" width="2" height="22" fill="{CRIM}" opacity="0">'
              f'<animate attributeName="x" values="{cx_vals}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/></rect>')
    s += f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="14.5" fill="none" stroke="url(#edge)" stroke-width="1.2"/>'
    return svg(W, H, s, "Zain Ul Abideen: MERN Stack Developer, Software Developer, Building Practical Products", panel_defs() + defs_clips)

def footer():
    W, H = 800, 84
    s = f'<clipPath id="pc"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
    s += f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/><g clip-path="url(#pc)"><rect width="{W}" height="{H}" fill="url(#glowR)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>'
    s += waves(W, H, 40, [(6, 400, 0.4, .10, 14, False), (5, 300, 2.0, .18, 9, False), (4, 260, 3.6, .30, 6, True)])
    s += f'<path d="{spiral(W/2, 30, turns=2.2, b=0.62, r0=1, w0=1.1, w1=2.4)}" fill="#c9a94f"/></g>'
    s += f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="14.5" fill="none" stroke="url(#edge)" stroke-width="1.2"/>'
    return svg(W, H, s, "", panel_defs())

write(UI / "header.svg", header()); write(UI / "footer.svg", footer())
print("header/footer built")
