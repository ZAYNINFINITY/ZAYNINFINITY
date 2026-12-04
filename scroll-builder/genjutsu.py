"""Genjutsu panel for the footer: the tagline as a reviewed diff.

Genjutsu works by hijacking what the target perceives until they notice the tell and break it.
Here a false line overwrites the tagline, then a review catches the illusion and the truth
returns: the same habit (verify, don't trust the surface) that code review and security rely on.
"""
from textkit import F_BODY, F_MONO, F_MONO_B, text_width, text_path, wrap

OBS0, OBS1 = "#04070f", "#0b1020"
CRIM, CRIM_L, CREAM, GOLD, MUTED = "#e5262e", "#c9444b", "#f3ecd6", "#d6c186", "#8d8571"
GRID = ('<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" '
        'fill="none" stroke="#fff" stroke-opacity=".035" stroke-width="1"/></pattern>')
T = 14.0   # loop length in seconds

QUOTE = '"Focus, strategy, and discipline are the keys to mastering any skill."'
LIE = "Trust what you see. Skip the review."
CAPTION = "Endure. Adapt. Prevail."
HEADS = [("pending review", MUTED), ("perception compromised", CRIM), ("illusion released", GOLD)]

def anim(attr, points, tag="animate", extra=""):
    """points = [(seconds, value), ...] from 0 to T."""
    vals = ";".join(str(v) for _, v in points)
    kts = ";".join(f"{s / T:.4f}" for s, _ in points)
    return f'<{tag} attributeName="{attr}" {extra}values="{vals}" keyTimes="{kts}" dur="{T}s" repeatCount="indefinite"/>'

def P(font, s, size, x, y, fill, track=0.0):
    return f'<path d="{text_path(font, s, size, x, y, track)}" fill="{fill}"/>'

def genjutsu():
    X0, TXT, W = 40, 74, 800
    q_lines = wrap(F_BODY, QUOTE, 22, W - TXT - X0)
    ay, ah = 74, 40
    by = 126
    bh = 32 + 30 * (len(q_lines) - 1) + 20
    cap_y = by + bh + 36
    H = cap_y + 26
    cx, cy = W / 2, (ay + by + bh) / 2

    s = f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/><rect width="{W}" height="{H}" rx="16" fill="url(#grid)"/>'
    s += f'<clipPath id="pc"><rect width="{W}" height="{H}" rx="16"/></clipPath>'

    # 1) the gaze: rings expand from the centre (the trigger)
    s += '<g clip-path="url(#pc)">'
    for i, start in enumerate((3.2, 3.55, 3.9)):
        s += (f'<circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{CRIM}" stroke-width="1.4" opacity="0">'
              + anim("r", [(0, 10), (start, 10), (start + 3.0, 330), (T, 330)])
              + anim("opacity", [(0, 0), (start, 0), (start + .4, .5), (start + 3.0, 0), (T, 0)]) + '</circle>')
    s += f'<rect width="{W}" height="{H}" fill="url(#vig)" opacity="0">' + anim("opacity", [(0, 0), (3.4, 0), (4.4, .9), (8.0, .9), (8.9, 0), (T, 0)]) + '</rect>'
    s += '</g>'

    # 2) hunk header: status changes with the stage
    for k, (txt, col) in enumerate(HEADS):
        pts = [[(0, 1), (3.2, 1), (3.6, 0), (13.2, 0), (13.6, 1), (T, 1)],
               [(0, 0), (3.4, 0), (3.9, 1), (8.0, 1), (8.3, 0), (T, 0)],
               [(0, 0), (8.2, 0), (8.7, 1), (13.2, 1), (13.6, 0), (T, 0)]][k]
        s += (f'<g opacity="{1 if k == 0 else 0}">' + P(F_MONO, "@@ genjutsu.patch @@  status: " + txt, 12.5, X0, 42, col, 1.0)
              + anim("opacity", pts) + '</g>')
    s += f'<line x1="{X0}" x2="{W-X0}" y1="58" y2="58" stroke="#fff" stroke-opacity=".08"/>'

    # 3) the illusion (deleted line): appears, wobbles, then is struck through and released
    lie_w = text_width(F_MONO, LIE, 17, .3)
    s += '<g opacity="0" filter="url(#bA)">'
    s += f'<rect x="{X0}" y="{ay}" width="{W-2*X0}" height="{ah}" rx="4" fill="{CRIM}" fill-opacity=".10"/><rect x="{X0}" y="{ay}" width="3" height="{ah}" fill="{CRIM}"/>'
    s += P(F_MONO_B, "-", 20, X0 + 16, ay + 27, CRIM) + P(F_MONO, LIE, 17, TXT, ay + 26, "#e8a6a2", .3)
    s += f'<rect x="{TXT}" y="{ay + 20}" width="0" height="2" fill="{CRIM}">' + anim("width", [(0, 0), (8.0, 0), (8.7, f"{lie_w:.1f}"), (T, f"{lie_w:.1f}")]) + '</rect>'
    s += anim("opacity", [(0, 0), (3.4, 0), (4.2, 1), (8.0, 1), (8.9, 0), (T, 0)]) + '</g>'

    # 4) the truth (added line): dims while the illusion holds, restored on release
    s += '<g filter="url(#bB)">'
    s += f'<rect x="{X0}" y="{by}" width="{W-2*X0}" height="{bh}" rx="4" fill="{GOLD}" fill-opacity=".05"/><rect x="{X0}" y="{by}" width="3" height="{bh}" fill="{GOLD}" fill-opacity=".8"/>'
    s += P(F_MONO_B, "+", 20, X0 + 16, by + 32, GOLD)
    for k, ln in enumerate(q_lines):
        s += P(F_BODY, ln, 22, TXT, by + 32 + 30 * k, CREAM)
    s += anim("opacity", [(0, 1), (3.2, 1), (4.2, .3), (8.0, .3), (8.9, 1), (T, 1)]) + '</g>'

    # 5) the release: a quiet sweep, then the caption
    s += (f'<g opacity="0"><rect x="0" y="0" width="70" height="{H}" fill="url(#sweep)"/><rect x="68" y="0" width="2" height="{H}" fill="{GOLD}" opacity=".85"/>'
          + anim("opacity", [(0, 0), (8.0, 0), (8.1, 1), (8.8, 1), (8.9, 0), (T, 0)])
          + anim("transform", [(0, "-80 0"), (8.0, "-80 0"), (8.9, f"{W + 10} 0"), (T, f"{W + 10} 0")], tag="animateTransform", extra='type="translate" ') + '</g>')
    cw = text_width(F_MONO, CAPTION, 12.5, 4.0)
    s += ('<g opacity="0">' + P(F_MONO, CAPTION, 12.5, (W - cw) / 2, cap_y, CRIM_L, 4.0)
          + anim("opacity", [(0, 0), (8.8, 0), (9.4, 1), (13.2, 1), (13.6, 0), (T, 0)]) + '</g>')
    s += f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="url(#edge)" stroke-width="1.2"/>'

    kt = [(0, 0), (3.4, 0), (4.2, 6), (5.5, 3.5), (7.2, 6), (8.4, 0), (T, 0)]
    kb = [(0, 0), (3.4, 0), (4.2, 4), (5.5, 2.5), (7.2, 4), (8.4, 0), (T, 0)]
    defs = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{OBS1}"/><stop offset="1" stop-color="{OBS0}"/></linearGradient>'
            f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CRIM}" stop-opacity=".8"/><stop offset=".5" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="{CRIM}" stop-opacity=".5"/></linearGradient>'
            f'<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".45" stop-color="{CRIM}" stop-opacity="0"/><stop offset="1" stop-color="{CRIM}" stop-opacity=".30"/></radialGradient>'
            f'<linearGradient id="sweep" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset="1" stop-color="{GOLD}" stop-opacity=".28"/></linearGradient>'
            + GRID
            + '<filter id="bA" x="-5%" y="-40%" width="110%" height="180%"><feTurbulence type="fractalNoise" baseFrequency=".01 .06" numOctaves="1" seed="5" result="n"/>'
              '<feDisplacementMap in="SourceGraphic" in2="n" scale="0" xChannelSelector="R" yChannelSelector="G">' + anim("scale", kt) + '</feDisplacementMap></filter>'
            + '<filter id="bB" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".008 .05" numOctaves="1" seed="9" result="n"/>'
              '<feDisplacementMap in="SourceGraphic" in2="n" scale="0" xChannelSelector="R" yChannelSelector="G">' + anim("scale", kb) + '</feDisplacementMap></filter>')
    title = "Genjutsu, reviewed: a false line overwrites the tagline until a code review breaks the illusion"
    desc = (f'Diff view. Removed line: "{LIE}". Added line: {QUOTE} {CAPTION}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">'
            f'<title>{title}</title><desc>{desc}</desc><defs>{defs}</defs>{s}</svg>')
