#!/usr/bin/env python3
"""Calibration card: a four-colour rosette that also measures the printer (4 Dec 2026).

Roland: "some lines are not aligned - a two-colour drawing shows the red in a different place ... create a
calibration print which is both beautiful and tests how good the printer is".

Writes ../art/calibration_card.svg + ../art/calibration_card.design.json; draw it like any design (control
panel, or `python3 svg_pen.py ../art/calibration_card.svg --both`). Black is the reference and is drawn first;
blue, green and red are each compared with it.

The drawing is exactly 192 mm wide (= pen_area), so svg_pen fits it at scale 1.0000: every mm here is a real mm.
SVG coordinates: x right, y DOWN (y = 0 is the back edge of the area); on the card "up" = towards the back.

Three passes (4 Dec 2026, Roland: "more tool swaps, so we can also make sure the tool swapping is reliable over
time"): every tool is picked up three times (12 pick-ups). Pass 1 draws the card as before (black first), pass 2
the upper rows of the swap scales + the coloured subtitle, pass 3 the lower rows + the outer braid.
Needs svg_pen's per-pen "pass" (design json).

What is on the card (read it with a loupe or a phone macro photo):
  1. Rosette, centre. Rings: black r, blue r+0.6, green r+1.2, red r+1.8, every 2.5 mm. Lined up, each colour
     is an even band. Outer braid (pass 3): each colour draws the same 8-lobed wave, a quarter wave apart.
     Centre: black 36-spoke star (pen width, wobble).
  2. Offset verniers, left = X, right = Y, one per colour. Black ruler: ticks every 1.0 mm, long ticks at -5, 0,
     5, 10. Colour: ticks every 0.9 mm, the long one is its zero.
        shift = (black mm just left of / below the colour zero) + (number of the colour tick that lines up
                exactly with a black tick) / 10
     Tools tab: that tool's dX = -shift (X verniers), dY = -shift (Y verniers), added to what is there now.
  3. Swap scales, one per tool: X along the bottom, Y on the right. The middle row (ticks every 1.0 mm) is the
     tool's pass 1; the 0.9 mm rows are passes 2 (above / right) and 3 (below / left). Read them like the
     verniers: 0.0 = the tool came back to exactly the same place. A few tenths = the tool seats a little
     differently each time (cones, magnets, pen in its holder); the same for every tool = homing.
  4. Backlash combs (black): X, Y and both diagonals. A kink where the two rows meet = backlash / slack belt.
  5. Repeat circle (black): the same 6 mm circle drawn 5 times. One clean line = repeatable.
  6. Corner crosses (black): centres 184.0 mm apart in X and 126.0 mm in Y, diagonals 223.0 mm.
  7. Text in five sizes (1 to 5 mm) and four colours: the smallest size each pen still writes cleanly.
  8. Line gap wedges (black): two lines from 2.0 mm apart down to 0, the gap written along them (horizontal
     wedge: gap in Y; vertical: gap in X). Where they merge into one line = the smallest gap the pen can draw.
  9. Line spacing ladder (black, left): groups of three vertical lines 2, 1.5, 1, .8, .6, .5, .4, .3, .2, .1 mm
     apart. The smallest group that still shows three separate lines = how close the pen can draw lines.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import letter  # noqa: E402  (single-stroke fonts)

W, H = 192.0, 134.0          # pen_area (fixture mm)
NAME = "calibration_card"
TOOLS = [("black", "#000000", "Black", "4"), ("blue", "#0000ff", "Blue", "1"),
         ("green", "#00a000", "Green", "2"), ("red", "#ff0000", "Red", "3")]
PASSES = 3
BLACK, BLUE, GREEN, RED = (t[1] for t in TOOLS)
CX, CY = 96.0, 64.0          # rosette centre


def svgcol(col, ps):
    """A separate SVG colour for each (tool, pass): pass 2 of #0000ff = #0101fe, pass 3 = #0202fd."""
    if ps == 1:
        return col
    r, g, b = (int(col[k:k + 2], 16) for k in (1, 3, 5))
    d = ps - 1
    return "#%02x%02x%02x" % tuple(min(255, v + d) if v < 128 else v - d for v in (r, g, b))


paths = {}                    # svg colour -> polylines, in drawing order
ORDER = [svgcol(c, ps) for ps in range(1, PASSES + 1) for _, c, _, _ in TOOLS]
THIN = []                     # black pass-1 lines written with a thinner stroke in the SVG (the line spacing ladder)
for k in ORDER:
    paths[k] = []
PASS = 1                      # the pass that add() draws into


def add(col, pts, ps=None):
    paths[svgcol(col, ps or PASS)].append([(round(x, 3), round(y, 3)) for x, y in pts])


def circle(cx, cy, r, a0=0.0, seg=0.35):
    n = max(24, int(2 * math.pi * r / seg))
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n + 1)]


FONT = letter.load_font("EMSReadability")


def text_width(s, h):
    k = h / FONT["ref"]
    return sum(letter._glyph(FONT, ch)[0] if ch != " " else FONT["space"] for ch in s) * k


def text(col, s, x, y, h, anchor="l"):
    """Single-stroke text, baseline at y (SVG, y down), letter size ~h mm."""
    k = h / FONT["ref"]
    x0 = x - (text_width(s, h) if anchor == "r" else text_width(s, h) / 2 if anchor == "c" else 0)
    for ch in s:
        if ch == " ":
            x0 += FONT["space"] * k
            continue
        a, st = letter._glyph(FONT, ch)
        for stroke in st:
            add(col, [(x0 + px * k, y - py * k) for px, py in stroke])
        x0 += a * k
    return x0


def words(parts, x, y, h, anchor="c"):
    """Several (colour, text) parts on one line, e.g. a multi-coloured subtitle."""
    full = "".join(t for _, t in parts)
    x0 = x - (text_width(full, h) / 2 if anchor == "c" else 0)
    for col, t in parts:
        x0 = text(col, t, x0, y, h)


# ================================================================ PASS 1 (black, blue, green, red)
# ---------------------------------------------------------------- corner crosses (frame, exact width 192)
for (x, y) in ((4, 4), (188, 4), (4, 130), (188, 130)):
    add(BLACK, [(x - 4, y), (x + 4, y)])
    add(BLACK, [(x, y - 4), (x, y + 4)])
text(BLACK, "184 mm", 30.0, 3.2, 1.6, "c")
text(BLACK, "126 mm", 2.0, 67.0, 1.6, "l")

# ---------------------------------------------------------------- title
text(BLACK, "PEN PLOTTER CALIBRATION", CX, 11.5, 4.2, "c")

# ---------------------------------------------------------------- rosette (the braid is pass 3)
for i in range(36):
    a = 2 * math.pi * i / 36
    q = [(CX + 1.2 * math.cos(a), CY + 1.2 * math.sin(a)), (CX + 6.5 * math.cos(a), CY + 6.5 * math.sin(a))]
    add(BLACK, q if i % 2 == 0 else q[::-1])
for c, (_, col, _, _) in enumerate(TOOLS):
    for k in range(9):
        add(col, circle(CX, CY, 8.0 + 2.5 * k + 0.6 * c, a0=0.37 * k + c * 0.9))
add(BLACK, circle(CX, CY, 31.0))
add(BLACK, circle(CX, CY, 40.6))

# ---------------------------------------------------------------- offset verniers (colour vs black)
MAIN = range(-5, 15)
VERN = range(0, 11)


def vernier_x(col, x0, yj):
    for j in MAIN:
        L = 4.0 if j % 5 == 0 else 2.5
        add(BLACK, [(x0 + j, yj + L), (x0 + j, yj)])
        if j % 5 == 0:
            text(BLACK, str(j), x0 + j, yj + L + 2.6, 1.6, "c")
    for n in VERN:
        L = 4.0 if n in (0, 10) else 3.0 if n == 5 else 2.5
        add(col, [(x0 + 0.9 * n, yj - L), (x0 + 0.9 * n, yj)])
        if n in (0, 5, 10):
            text(col, str(n), x0 + 0.9 * n, yj - L - 0.9, 1.6, "c")


def vernier_y(col, xj, y0):
    for j in MAIN:
        L = 4.0 if j % 5 == 0 else 2.5
        add(BLACK, [(xj - L, y0 - j), (xj, y0 - j)])
        if j % 5 == 0:
            text(BLACK, str(j), xj - L - 0.8, y0 - j + 0.8, 1.6, "r")
    for n in VERN:
        L = 4.0 if n in (0, 10) else 3.0 if n == 5 else 2.5
        add(col, [(xj + L, y0 - 0.9 * n), (xj, y0 - 0.9 * n)])
        if n in (0, 5, 10):
            text(col, str(n), xj + L + 0.8, y0 - 0.9 * n + 0.8, 1.6, "l")


text(BLACK, "X offset", 22.0, 14.5, 2.6, "c")
for i, (nm, col, _, _) in enumerate(TOOLS[1:]):
    vernier_x(col, 17.0, 25.0 + 15.5 * i)
    text(col, nm, 36.0, 25.0 + 15.5 * i - 0.6, 1.8, "l")
text(BLACK, "Y offset", 164.5, 14.5, 2.6, "c")
for i, (nm, col, _, _) in enumerate(TOOLS[1:]):
    vernier_y(col, 146.0 + 18.5 * i, 40.0)
    text(col, nm, 146.0 + 18.5 * i, 23.5, 1.8, "c")

# ---------------------------------------------------------------- backlash combs (black)
xs = [12 + 2 * i for i in range(15)]
for x in xs:
    add(BLACK, [(x, 92.0), (x, 88.0)])
for x in reversed(xs):
    add(BLACK, [(x, 84.0), (x, 88.0)])
text(BLACK, "X backlash", 26.0, 97.5, 1.8, "c")
ys = [102 - 2 * i for i in range(12)]   # y 80 .. 102
for y in ys:
    add(BLACK, [(170.0, y), (166.0, y)])
for y in reversed(ys):
    add(BLACK, [(162.0, y), (166.0, y)])
text(BLACK, "Y backlash", 166.0, 106.8, 1.8, "c")


def comb(cx, cy, ux, uy, n=9, pitch=2.0, L=3.5):
    """Comb along the unit direction (ux, uy) (SVG coords): lower row visited along +u, upper row along -u."""
    nx, ny = -uy, ux
    pts = [(cx + (i - (n - 1) / 2) * pitch * ux, cy + (i - (n - 1) / 2) * pitch * uy) for i in range(n)]
    for x, y in pts:
        add(BLACK, [(x + nx * L, y + ny * L), (x, y)])
    for x, y in reversed(pts):
        add(BLACK, [(x - nx * L, y - ny * L), (x, y)])


r2 = math.sqrt(0.5)
comb(16.0, 107.5, r2, -r2)        # "/": +u = right and towards the back
text(BLACK, "/ backlash", 16.0, 119.0, 1.6, "c")
comb(37.0, 107.5, r2, r2)         # "\": +u = right and towards the front
text(BLACK, "\\ backlash", 37.0, 119.0, 1.6, "c")

# ---------------------------------------------------------------- repeat circle
for i in range(5):
    add(BLACK, circle(181.0, 90.0, 3.0))
text(BLACK, "repeat x5", 181.0, 96.8, 1.6, "c")

# ---------------------------------------------------------------- line gap wedges (6 Dec 2026, Roland: "start having
# 2mm between lines, and go slowly down to zero. Put in text how far the distance between the lines is at different
# points"). Two black lines, 2.0 mm apart at the start, closing to 0 at the end; the gap shrinks as 2 (1 - t)^2, so
# half the length is spent below 0.5 mm. Where the two lines merge into one = the smallest gap this pen can draw.
# Horizontal wedge (lines along X, gap measured in Y) on the left; vertical one (gap in X) on the right.
GAPS = (2, 1.5, 1, 0.5, 0.25, 0.1, 0)
WL = 30.0                                            # wedge length, mm


def gap_t(g):                                        # where along the wedge (0..1) the gap is g
    return 1 - math.sqrt(g / 2.0)


def gap_label(g):
    return "0" if g == 0 else f"{g:g}".lstrip("0") if g < 1 else f"{g:g}"


x0, yb = 14.0, 76.0                                  # horizontal: base line y = 76, x 14 .. 44
add(BLACK, [(x0, yb), (x0 + WL, yb)])
add(BLACK, [(x0 + WL * t, yb - 2.0 * (1 - t) ** 2) for t in (i / 120 for i in range(121))])
for g in GAPS:
    x = x0 + WL * gap_t(g)
    add(BLACK, [(x, yb + 0.6), (x, yb + 1.6)])
    text(BLACK, gap_label(g), x, yb + 3.6, 1.3, "c")

# ---------------------------------------------------------------- line spacing ladder (6 Dec 2026, Roland: "vertical
# lines with a certain spacing between them ... but keep this line gap"). Groups of three vertical lines, evenly
# spaced inside a group, the spacing written under it: 2 mm down to 0.1 mm. Every line is drawn top to bottom (no
# backlash in it). In the SVG they have a thinner stroke (0.1 mm) so the spacings can be judged on screen. The smallest group that still shows three separate lines = how close this pen can draw lines.
SPACINGS = (2, 1.5, 1, 0.8, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1)
x = 14.0
for g in SPACINGS:
    for k in range(3):
        THIN.append([(round(x + k * g, 3), 64.5), (round(x + k * g, 3), 69.5)])
    text(BLACK, gap_label(g), x + g, 71.9, 1.3, "c")
    x += 2 * g + 2.5

xb, y0w = 152.0, 79.0                                # vertical: base line x = 152, y 79 .. 109 (SVG)
add(BLACK, [(xb, y0w), (xb, y0w + WL)])
add(BLACK, [(xb - 2.0 * (1 - t) ** 2, y0w + WL * t) for t in (i / 120 for i in range(121))])
for g in GAPS:
    y = y0w + WL * gap_t(g)
    add(BLACK, [(xb + 0.6, y), (xb + 1.6, y)])
    text(BLACK, gap_label(g), xb + 2.2, y + 0.5, 1.3, "l")

# ---------------------------------------------------------------- swap scales: main rows (pass 1 of each tool)
SW_MAIN = range(-3, 13)          # pass-1 ticks, 1.0 mm
SW_VERN = range(0, 11)           # pass-2 / pass-3 ticks, 0.9 mm
SWX = [(t, 58.0 + 22.0 * i) for i, t in enumerate(TOOLS)]          # X: zero at x0, rows around y = 117
SWY = [(t, 148.0 + 12.0 * i) for i, t in enumerate(TOOLS)]         # Y: zero at y = 70, rows around x = xm
YM, Y0 = 117.0, 70.0
for (nm, col, _, _), x0 in SWX:
    for j in SW_MAIN:
        L = 2.2 if j % 5 else 3.0
        add(col, [(x0 + j, YM - L / 2), (x0 + j, YM + L / 2)])
    text(col, nm, x0 + 4.5, 110.8, 1.8, "c")
for (nm, col, _, _), xm in SWY:
    for j in SW_MAIN:
        L = 2.2 if j % 5 else 3.0
        add(col, [(xm - L / 2, Y0 - j), (xm + L / 2, Y0 - j)])
    text(col, nm, xm, 55.0, 1.5, "c")
text(BLACK, "tool swaps: pass 1 middle, pass 2 above / right, pass 3 below / left", CX, 126.0, 1.6, "c")
text(BLACK, "tool swaps", 166.0, 51.0, 1.6, "c")

# ---------------------------------------------------------------- text in different sizes and colours
x = 140.5
for h, (_, col, _, _) in zip((1.0, 1.5, 2.2, 3.2, 4.6), (TOOLS[1], TOOLS[2], TOOLS[3], TOOLS[0], TOOLS[1])):
    x = text(col, "Aa", x, 121.0, h) + 1.2
text(GREEN, "1 to 5 mm", 166.0, 124.5, 1.4, "c")
words([(RED, "Roland's "), (BLACK, "paint "), (BLUE, "rig")], 26.0, 126.5, 2.4)
text(BLACK, "4 Dec 2026", 182.0, 129.0, 1.6, "r")


def swap_rows(ps):
    """Pass 2: the 0.9 mm rows above (X) / right (Y); pass 3: below (X) / left (Y)."""
    sgn = -1 if ps == 2 else 1
    for (nm, col, _, _), x0 in SWX:
        for n in SW_VERN:
            L = 3.0 if n in (0, 10) else 2.4 if n == 5 else 1.8
            add(col, [(x0 + 0.9 * n, YM + sgn * (1.5 + L)), (x0 + 0.9 * n, YM + sgn * 1.5)])
        text(col, str(ps), x0 - 4.6, YM + sgn * 2.2 + 0.7, 1.4, "c")
    for (nm, col, _, _), xm in SWY:
        for n in SW_VERN:
            L = 3.0 if n in (0, 10) else 2.4 if n == 5 else 1.8
            add(col, [(xm - sgn * (1.5 + L), Y0 - 0.9 * n), (xm - sgn * 1.5, Y0 - 0.9 * n)])
        text(col, str(ps), xm - sgn * 2.6, Y0 + 4.6, 1.4, "c")


# ================================================================ PASS 2
PASS = 2
swap_rows(2)
words([(BLACK, "four pens, "), (BLUE, "three passes, "), (GREEN, "twelve tool swaps, "), (RED, "one card")], CX, 17.8, 2.2)

# ================================================================ PASS 3
PASS = 3
swap_rows(3)
for c, (_, col, _, _) in enumerate(TOOLS):
    n = 720
    add(col, [(CX + (35.8 + 4.0 * math.sin(8 * a + c * math.pi / 2)) * math.cos(a),
               CY + (35.8 + 4.0 * math.sin(8 * a + c * math.pi / 2)) * math.sin(a))
              for a in (2 * math.pi * i / n for i in range(n + 1))])

# ---------------------------------------------------------------- write
allx = [x for c in list(paths.values()) + [THIN] for p in c for x, _ in p]
ally = [y for c in list(paths.values()) + [THIN] for p in c for _, y in p]
assert abs(min(allx)) < 1e-6 and abs(max(allx) - W) < 1e-6, (min(allx), max(allx))
assert min(ally) >= -1e-6 and max(ally) <= H + 1e-6, (min(ally), max(ally))

out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:g}mm" height="{H:g}mm" viewBox="0 0 {W:g} {H:g}">']
for k in ORDER:
    out.append(f'<g stroke="{k}" fill="none" stroke-width="0.35">')
    for p in paths[k]:
        out.append('<polyline points="' + " ".join(f"{x:g},{y:g}" for x, y in p) + '"/>')
    out.append("</g>")
    if k == BLACK:            # same colour = still black pass 1 for svg_pen, just a thinner stroke on screen
        out.append(f'<g stroke="{BLACK}" fill="none" stroke-width="0.1">')
        for p in THIN:
            out.append('<polyline points="' + " ".join(f"{x:g},{y:g}" for x, y in p) + '"/>')
        out.append("</g>")
out.append("</svg>")
ART = os.path.join(HERE, "..", "art")
open(os.path.join(ART, NAME + ".svg"), "w").write("\n".join(out) + "\n")
pens = {}
for ps in range(1, PASSES + 1):
    for nm, col, name, tool in TOOLS:
        e = {"colour": col, "name": name, "tool": tool}
        if ps > 1:
            e["pass"] = ps
        pens[svgcol(col, ps)] = e
design = {
    "by_colour": True, "pen_mode": "auto", "sort": False, "margin": 0, "size": 100.0, "rotate": 0,
    "shift_x": 0.0, "shift_y": 0.0, "drag": 0, "min_line": 0, "pens": pens, "order": ORDER,
    "speed": 100, "home_pause": True,
    "_note": "Calibration card (gcode/calibration_card.py). Keep margin 0, size 100 %, rotate 0, shift 0: "
             "the drawing must come out at scale 1.0000. Keep sort off: the backlash combs rely on the drawing order. "
             "\"pass\" keeps each tool's passes 2 and 3 apart, so every tool is picked up three times.",
}
json.dump(design, open(os.path.join(ART, NAME + ".design.json"), "w"), indent=2)
print(f"wrote art/{NAME}.svg ({sum(len(v) for v in paths.values())} lines, {len(ORDER)} passes) and art/{NAME}.design.json")
