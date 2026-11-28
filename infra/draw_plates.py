#!/usr/bin/env python3
"""Draw the Institute's plates: small diagrams of real art-and-science ideas.

Each plate is computed from the function it names, then written as an SVG to
../assets/visuals/. Run from anywhere:  python3 infra/draw_plates.py

Plates 01 (harmonic) and 02 (cantilever) were drawn earlier by another tool
and are kept as they are; this script continues the series in the same form.
"""
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "visuals")
W, H = 1800, 1200
INK, GOLD, GRAY, PAPER = "#101C2C", "#A8842C", "#8A8576", "#FCFBF8"
FONT = "'IBM Plex Mono', ui-monospace, Menlo, monospace"


def text(x, y, s, size=30, fill=INK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
            f'fill="{fill}" text-anchor="{anchor}">{s}</text>')


def line(pts, stroke=INK, width=3, dash=None, close=False):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    tag = "polygon" if close else "polyline"
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<{tag} points="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')


def dot(x, y, r=7, fill=GOLD):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}"/>'


def plate(name, num, title, sub, body, formula, note):
    parts = [
        f'<svg role="img" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
        text(110, 118, f"{num} / {title}", 48),
        text(112, 164, sub, 30, GRAY),
        line([(110, 205), (1690, 205)], GRAY, 1),
        *body,
        text(110, 1060, formula, 34),
        text(110, 1110, note, 28, GRAY),
        "</svg>",
    ]
    with open(os.path.join(OUT, f"plate-{name}.svg"), "w") as f:
        f.write("\n".join(parts))
    print("wrote", f"plate-{name}.svg")


# 03 — a musical fifth, drawn: two vibrations at 3:2 on perpendicular axes.
def lissajous():
    cx, cy, r = 900, 610, 330
    pts = [(cx + r * math.sin(3 * t + math.pi / 2), cy + r * math.sin(2 * t))
           for t in (i * 2 * math.pi / 900 for i in range(901))]
    body = [
        line([(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)], GRAY, 1, close=True),
        line(pts, INK, 4),
        text(cx, cy + r + 50, "3 vibrations", 28, GRAY, "middle"),
        text(cx - r - 30, cy + 10, "2", 28, GRAY, "end"),
        dot(*pts[0]),
    ]
    plate("fifth", "03", "A FIFTH, DRAWN", "SOUND  /  RATIO  /  LISSAJOUS FIGURE", body,
          "x = sin(3t + π/2)    y = sin(2t)",
          "TWO NOTES A PERFECT FIFTH APART, FREQUENCIES 3 : 2")


# 04 — one-point perspective: a square floor receding to a single vanishing point.
def perspective():
    hz, vx = 430, 900
    left, right, base = 300, 1500, 960
    body = [line([(110, hz), (1690, hz)], GRAY, 1, dash="6 10"),
            text(1690, hz - 18, "HORIZON", 26, GRAY, "end"),
            dot(vx, hz), text(vx, hz - 26, "V", 30, GOLD, "middle")]
    n = 8
    for i in range(n + 1):
        x = left + (right - left) * i / n
        body.append(line([(x, base), (vx, hz)], GRAY, 1.5))
    # transversals found by the diagonal to a distance point on the horizon
    dx = vx + 900
    for i in range(1, n + 1):
        xb = left + (right - left) * i / n
        # The diagonal from (left, base) to the distance point (dx, hz) crosses the
        # orthogonal that starts at (xb, base). Both reach height y at the same
        # fraction s of the way to the horizon, which gives s directly.
        s = (xb - left) / ((dx - left) - (vx - xb))
        y = base + s * (hz - base)
        xl = left + s * (vx - left)
        xr = right + s * (vx - right)
        body.append(line([(xl, y), (xr, y)], INK, 3))
    body.append(line([(left, base), (right, base)], INK, 4))
    body.append(line([(left, base), (vx, hz)], INK, 3))
    body.append(line([(right, base), (vx, hz)], INK, 3))
    plate("perspective", "04", "ONE POINT", "PAINTING  /  GEOMETRY  /  PERSPECTIVE", body,
          "parallel lines meet at V",
          "THE CONSTRUCTION ALBERTI WROTE DOWN IN 1435")


# 05 — the golden rectangle and its spiral of quarter circles.
def golden():
    phi = (1 + 5 ** 0.5) / 2
    w = 1000.0
    h = w / phi
    x0, y0 = 400.0, 290.0
    body = [line([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], INK, 3, close=True)]
    x, y, ww, hh = x0, y0, w, h
    arcs = []
    for k in range(8):
        d = k % 4
        if d == 0:      # cut a square off the left; arc centre bottom-right of the square
            s = hh
            body.append(line([(x + s, y), (x + s, y + hh)], GRAY, 1.5))
            c, a0 = (x + s, y + s), math.pi
            x, ww = x + s, ww - s
        elif d == 1:    # square off the top
            s = ww
            body.append(line([(x, y + s), (x + ww, y + s)], GRAY, 1.5))
            c, a0 = (x, y + s), 1.5 * math.pi
            y, hh = y + s, hh - s
        elif d == 2:    # square off the right
            s = hh
            body.append(line([(x + ww - s, y), (x + ww - s, y + hh)], GRAY, 1.5))
            c, a0 = (x + ww - s, y), 0.0
            ww = ww - s
        else:           # square off the bottom
            s = ww
            body.append(line([(x, y + hh - s), (x + ww, y + hh - s)], GRAY, 1.5))
            c, a0 = (x + s, y + hh - s), 0.5 * math.pi
            hh = hh - s
        arcs += [(c[0] + s * math.cos(a0 + i * (math.pi / 2) / 24),
                  c[1] + s * math.sin(a0 + i * (math.pi / 2) / 24)) for i in range(25)]
    body.append(line(arcs, GOLD, 4))
    plate("golden", "05", "THE GOLDEN RECTANGLE", "PROPORTION  /  GROWTH  /  SELF-SIMILARITY", body,
          "φ = (1 + √5) / 2 ≈ 1.618",
          "REMOVE A SQUARE AND THE SAME RECTANGLE REMAINS")


# 06 — Kepler's second law: equal areas swept in equal times.
def kepler():
    a, e = 420.0, 0.5
    b = a * (1 - e * e) ** 0.5
    cx, cy = 900.0, 625.0
    fx = cx + a * e                       # the sun, at one focus
    def pos(M):
        E = M
        for _ in range(40):
            E = M + e * math.sin(E)
        return (cx + a * math.cos(E), cy - b * math.sin(E))
    ell = [(cx + a * math.cos(t), cy - b * math.sin(t)) for t in (i * 2 * math.pi / 360 for i in range(361))]
    body = [line(ell, INK, 3)]
    n = 12
    for k in range(n):
        p = pos(2 * math.pi * k / n)
        body.append(line([(fx, cy), p], GRAY, 1.5))
        body.append(dot(p[0], p[1], 6, INK))
    # shade one near and one far sector with a gold outline
    for k0 in (0, 6):
        seg = [pos(2 * math.pi * (k0 + i / 20) / n) for i in range(21)]
        body.append(line([(fx, cy)] + seg, GOLD, 4, close=True))
    body += [dot(fx, cy, 12), text(fx, cy + 60, "SUN", 26, GOLD, "middle")]
    plate("kepler", "06", "EQUAL AREAS", "ASTRONOMY  /  ORBIT  /  KEPLER 1609", body,
          "dA/dt = constant",
          "TWELVE EQUAL INTERVALS OF TIME. THE TWO GOLD SECTORS HAVE THE SAME AREA.")


# 07 — a mixed tide: the two largest constituents, added.
def tide():
    x0, x1, mid, amp = 250, 1650, 610, 150
    hours = 72
    def y(t):
        return 1.0 * math.cos(2 * math.pi * t / 12.42) + 0.62 * math.cos(2 * math.pi * t / 23.93 - 1.1)
    pts = [(x0 + (x1 - x0) * i / 720, mid - amp * y(hours * i / 720)) for i in range(721)]
    body = [line([(x0, mid), (x1, mid)], GRAY, 1), line(pts, INK, 4)]
    for d in range(4):
        x = x0 + (x1 - x0) * d * 24 / hours
        body.append(line([(x, mid - 300), (x, mid + 300)], GRAY, 1, dash="4 10"))
        if d < 3:
            body.append(text(x + 16, mid + 290, f"DAY {d + 1}", 26, GRAY))
    hi = min(pts, key=lambda p: p[1])
    lo = max(pts, key=lambda p: p[1])
    body += [dot(*hi), dot(*lo),
             text(hi[0] + 22, hi[1] - 14, "HIGHER HIGH", 26, GOLD),
             text(lo[0] + 22, lo[1] + 40, "LOWER LOW", 26, GOLD),
             text(x0 - 30, mid + 10, "0", 28, GRAY, "end")]
    plate("tide", "07", "A MIXED TIDE", "OCEAN  /  SUPERPOSITION  /  THREE DAYS", body,
          "h(t) = cos(2πt / 12.42 h) + 0.62 cos(2πt / 23.93 h − 1.1)",
          "THE MOON TWICE A DAY, PLUS A ONCE-A-DAY TERM: TWO UNEQUAL HIGHS AND LOWS")


# 08 — the hanging chain, and the arch it becomes when turned over.
def catenary():
    a, span = 420.0, 520.0
    cx = 900.0
    sag = a * (math.cosh(span / a) - 1)
    xs = [(-span + 2 * span * i / 200) for i in range(201)]
    chain_top = 290.0
    chain = [(cx + x, chain_top + sag - a * (math.cosh(x / a) - 1)) for x in xs]
    arch_base = 960.0
    scale = 0.62
    arch = [(cx + x, arch_base - scale * (sag - a * (math.cosh(x / a) - 1))) for x in xs]
    body = [
        line([(cx - span - 60, chain_top), (cx + span + 60, chain_top)], GRAY, 2),
        dot(cx - span, chain_top, 8, INK), dot(cx + span, chain_top, 8, INK),
        line(chain, INK, 4),
        text(cx + span + 80, chain_top + 60, "CHAIN", 26, GRAY),
        line([(cx - span - 60, arch_base), (cx + span + 60, arch_base)], GRAY, 2),
        line(arch, GOLD, 5),
        text(cx + span + 80, arch_base - 40, "ARCH", 26, GOLD),
    ]
    plate("catenary", "08", "THE HANGING CHAIN", "STRUCTURE  /  GRAVITY  /  CATENARY", body,
          "y = a cosh(x / a)",
          "HOOKE, 1675: AS HANGS THE FLEXIBLE LINE, SO BUT INVERTED WILL STAND THE RIGID ARCH")


if __name__ == "__main__":
    for f in (lissajous, perspective, golden, kepler, tide, catenary):
        f()
