"""Shared font helpers: measure text and convert it to SVG path data."""
import re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS = Path(__file__).resolve().parent / "fonts"

# Fonts (SIL Open Font License) are downloaded on first run instead of being stored in the repo.
FONT_FILES = {
    "yuji-syuku-latin-400-normal.woff": ("yuji-syuku", "5.3.1"),
    "shippori-mincho-latin-500-normal.woff": ("shippori-mincho", "5.3.0"),
    "shippori-mincho-latin-600-normal.woff": ("shippori-mincho", "5.3.0"),
    "jetbrains-mono-latin-500-normal.woff": ("jetbrains-mono", "5.3.0"),
    "jetbrains-mono-latin-700-normal.woff": ("jetbrains-mono", "5.3.0"),
}

def ensure_fonts():
    import os, urllib.request
    cdn = os.environ.get("FONT_CDN", "https://cdn.jsdelivr.net/npm")
    FONTS.mkdir(exist_ok=True)
    for fn, (pkg, ver) in FONT_FILES.items():
        dst = FONTS / fn
        if dst.exists() and dst.stat().st_size > 1000:
            continue
        url = f"{cdn}/@fontsource/{pkg}@{ver}/files/{fn}"
        try:
            dst.write_bytes(urllib.request.urlopen(url, timeout=30).read())
        except Exception as e:
            raise SystemExit(f"Could not download {url}\n{e}\n"
                             f"Download that file manually into {FONTS} and run again.")

ensure_fonts()
F_NAME = TTFont(FONTS / "yuji-syuku-latin-400-normal.woff")        # calligraphic headings
F_BODY = TTFont(FONTS / "shippori-mincho-latin-500-normal.woff")   # readable serif body
F_META = TTFont(FONTS / "shippori-mincho-latin-600-normal.woff")
F_MONO = TTFont(FONTS / "jetbrains-mono-latin-500-normal.woff")    # metadata
F_MONO_B = TTFont(FONTS / "jetbrains-mono-latin-700-normal.woff")

_cache = {}
def _m(font):
    if id(font) not in _cache:
        _cache[id(font)] = (font.getBestCmap(), font.getGlyphSet(), font["hmtx"], font["head"].unitsPerEm)
    return _cache[id(font)]

def text_width(font, s, size, track=0.0):
    cmap, _, hmtx, upm = _m(font)
    w = 0.0
    for ch in s:
        g = cmap.get(ord(ch))
        if g is None:
            raise SystemExit(f"Font has no glyph for {ch!r} in: {s!r}")
        w += hmtx[g][0] * size / upm + track
    return w - track if s else 0.0

def text_path(font, s, size, x, y, track=0.0):
    cmap, gs, hmtx, upm = _m(font)
    sc = size / upm
    pen = SVGPathPen(gs, ntos=lambda v: (f"{v:.1f}".rstrip("0").rstrip(".") if abs(v) >= 0.05 else "0"))
    cx = x
    for ch in s:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, cx, y)))
        cx += hmtx[g][0] * sc + track
    return pen.getCommands()

def wrap(font, s, size, maxw):
    lines, cur = [], ""
    for w in s.split(" "):
        t = (cur + " " + w).strip()
        if text_width(font, t, size) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
