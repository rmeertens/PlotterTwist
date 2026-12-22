#!/usr/bin/env python3
"""Christmas cards: compose a card from small pen drawings (tree, star, snowman) and greeting text.

A card is a list of items placed on the printable area (mm from its top-left corner, y down):
  tree     {"type": "tree", "cx", "cy", "size", "decor": "plain"|"baubles"|"garland", "topper": true, "colour"}
  star     {"type": "star", "cx", "cy", "size", "style": "classic"|"twinkle", "rays": false, "filled": false,
            "angle": 0, "colour"}
  snowman  {"type": "snowman", "cx", "cy", "size", "hat": "top"|"beanie"|"none", "scarf": true, "arms": true,
            "colour"}
  snowflake {"style": "classic"|"fern"|"simple"}       bauble {"pattern": "stripes"|"zigzag"|"dots"|"star"|"plain", "shine"}
  present  {"bow", "pattern": "dots"|"stripes"|"plain"}  candycane {"stripes"}   holly {"leaves": 2|3, "angle"}
  bell     {"bow"}                                      gingerbread {"icing"}
  dog      {"mirror": false}   (a doodle in a Christmas hat, data/xmas_dog.svg)
  seal / fox / glider (sugar glider)  {"hat": "santa"|"none", "scarf": true, "mirror": false}
                                   (all also cx, cy, size, colour)
  text     {"type": "text", "cx", "cy", "text", "font", "size" (letter size mm), "width" (mm), "align", "colour"}
cx/cy is the item's centre, size its height in mm. "colour" is "full" (every part in its own pen colour:
green tree, red baubles, blue star, red carrot nose, ...) or one PALETTE name for the whole item. Only the four
station pens: black, red, green, blue (PEN_OF swaps gold / silver -> blue, brown -> black, orange -> red).
Later items sit on top of earlier ones and hide the lines behind them (the tree's top tier hides the
tier below, the scarf hides the neck, a star in front of the tree hides the branches), like a real
drawing. "wobble" (0-10) bends every drawing a little so it looks hand-drawn; "seed" picks the variation.

Drawn lines are grouped by colour: with more than one colour the G-code pauses for a pen change between
colours (svg_pen.py --by-colour); the pen names go into the pause messages.

save() writes art/<name>.svg, art/<name>.card.json (the items, so the control panel can edit the card
again) and art/<name>.design.json (pens, nearest-line order, and size/position so svg_pen.py draws the
card 1:1 where it was placed). Standard library only (the control panel imports it for its preview).

    python3 xmas_card.py --preset tree --name card_test        then generate it in the control panel
"""
import argparse
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design_store  # noqa: E402  (designs can be in folders below art/)
import letter  # noqa: E402  (handwriting fonts for the greeting)

ART = os.path.join(HERE, "..", "art")

# 9 Dec 2026, Roland: "make sure the colors in the Christmas card are only Red, Blue, Green, and Black" (the four pens
# in the tool station). Parts drawn in another colour are drawn with one of these instead (PEN_OF), and an old card
# that asks for gold / silver / brown / orange gets the same swap.
PALETTE = {k: letter.PALETTE[k] for k in ("black", "red", "green", "blue")}   # pen colours: name -> SVG colour
PEN_OF = {"gold": "blue",      # star, tree topper and garland, bauble cap and pattern, present ribbon, bell
          "silver": "blue",
          "brown": "black",    # tree trunk, snowman arms, gingerbread
          "orange": "red"}     # snowman's carrot nose
HEX_NAME = letter.HEX_NAME

ITEM_DEFAULTS = {
    "tree": {"size": 70, "decor": "baubles", "topper": True, "colour": "full"},
    "star": {"size": 14, "style": "classic", "rays": False, "filled": False, "angle": 0, "colour": "full"},
    "snowman": {"size": 55, "hat": "top", "scarf": True, "arms": True, "colour": "full"},
    "text": {"text": "Merry Christmas", "font": "HersheyScriptMed", "size": 8, "width": 110, "align": "centre",
             "colour": "full"},
}
CARD_DEFAULTS = {"wobble": 0, "seed": 1, "items": [], "pens": "multi", "pen_colour": "black", "home_pause": True}
# pens: "multi" = every item/part in its own colour (pauses for pen changes); "auto" = the same, but the printer
# swaps the pens from the tool station by itself (9 Dec 2026); "single" = the whole card
# with one pen (pen_colour, a PALETTE name): no pen changes at all
DENSE = 0.35          # mm between points after densifying (for the wobble and for hiding lines)


# ---------------------------------------------------------------- geometry helpers (unit drawings)
def circle(cx, cy, r, n=None):
    n = n or max(16, int(80 * r) + 16)
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def quad(a, c, b, n=16):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in (i / n for i in range(n + 1))]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def closed(p):
    return p if p[0] == p[-1] else p + [p[0]]


class Shape:
    """Lines in one colour; 'mask' (a closed outline) hides whatever is drawn behind it."""
    def __init__(self, strokes, colour, mask=None):
        self.strokes, self.colour, self.mask = strokes, PEN_OF.get(colour, colour), mask


def S(poly, colour, filled=True):
    """A closed outline that is also opaque."""
    p = closed(poly)
    return Shape([p], colour, p if filled else None)


# ---------------------------------------------------------------- the drawings (front-most shape first)
def draw_tree(it, rnd):
    decor, topper = it["decor"], it["topper"]
    tiers = [(-0.5, 0.1, 0.25, 4), (0.1, 0.5, 0.37, 5), (0.5, 0.88, 0.49, 6)]   # apex/top y, bottom y, half width, scallops
    shapes_tier, hems, sides = [], [], []
    prev = None
    for i, (top, bot, w, n) in enumerate(tiers):
        if i == 0:
            sl, sr = (0.0, -0.5), (0.0, -0.5)
        else:
            pt, pb, pw, _ = prev
            sl, sr = (-pw * 0.55, pb - 0.04), (pw * 0.55, pb - 0.04)
        el, er = (-w, bot), (w, bot)
        left = quad(sl, ((sl[0] + el[0]) * 0.5 * 0.82, sl[1] + (el[1] - sl[1]) * 0.62), el)
        right = quad(er, ((sr[0] + er[0]) * 0.5 * 0.82, sr[1] + (er[1] - sr[1]) * 0.62), sr)
        hem, lows = [], []
        d = 0.03 + 0.004 * i
        for k in range(n):
            x0, x1 = -w + 2 * w * k / n, -w + 2 * w * (k + 1) / n
            seg = [(x0 + (x1 - x0) * t / 10, bot + d * math.sin(math.pi * t / 10)) for t in range(11)]
            hem += seg[1:] if hem else seg
            lows.append(((x0 + x1) / 2, bot + d))
        outline = left + hem[1:] + right[1:]
        shapes_tier.append(outline)
        hems.append(lows)
        sides.append((left, right))
        prev = (top, bot, w, n)
    green = "green"
    front = []
    if topper:
        front.append(("star", star_outline(0.0, -0.55, 0.1, "classic", 0)))
    if decor in ("baubles", "garland"):
        for i, lows in enumerate(hems):
            for k, (x, y) in enumerate(lows):
                if (k + i) % 2 == 0:
                    r = 0.024
                    front.append(("bauble", circle(x + rnd.uniform(-0.01, 0.01), y + r * 0.8, r, 20)))
        for i, (top, bot, w, n) in enumerate(tiers):   # a few baubles inside each tier
            placed = 0
            for _ in range(30):
                if placed == 1 + i:
                    break
                fy = rnd.uniform(0.35, 0.75)
                y = (-0.5 if i == 0 else tiers[i - 1][1]) * (1 - fy) + bot * fy
                half = w * (fy if i == 0 else 0.55 + 0.4 * fy) * 0.55
                x = rnd.uniform(-half, half)
                if all(math.dist((x, y), (p[0][0] - 0.02, p[0][1])) > 0.09 for k_, p in front if k_ == "bauble"):
                    front.append(("bauble", circle(x, y, 0.02, 18)))
                    placed += 1
    out = []
    for kind, p in front:
        out.append(S(p, "gold" if kind == "star" else "red"))
    for i, outline in enumerate(shapes_tier):
        if decor == "garland":
            left, right = sides[i]
            a, b = left[9], right[16 - 11]
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 0.07)
            out.append(Shape([quad(a, mid, b, 24)], "gold"))
        out.append(S(outline, green))
    out.append(S(rect(-0.07, 0.84, 0.07, 0.99), "brown"))
    return out


def star_outline(cx, cy, R, style, angle):
    a0 = math.radians(angle - 90)
    if style == "twinkle":   # 4 points with curved, pinched sides
        tips = [(cx + R * math.cos(a0 + k * math.pi / 2), cy + R * math.sin(a0 + k * math.pi / 2)) for k in range(4)]
        pts = []
        for k in range(4):
            a, b = tips[k], tips[(k + 1) % 4]
            am = a0 + (k + 0.5) * math.pi / 2
            c = (cx + 0.12 * R * math.cos(am), cy + 0.12 * R * math.sin(am))
            q = quad(a, c, b, 14)
            pts += q if not pts else q[1:]
        return pts
    pts = []
    for k in range(11):
        r = R if k % 2 == 0 else R * 0.42
        a = a0 + k * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_star(it, rnd):
    style, ang = it["style"], float(it["angle"])
    out = [S(star_outline(0, 0, 0.5, style, ang), "gold")]
    if it["filled"]:
        for f in (0.68, 0.38, 0.14):
            out.insert(0, Shape([closed(star_outline(0, 0, 0.5 * f, style, ang))], "gold"))
    if it["rays"]:
        n, off = (5, math.pi / 5) if style == "classic" else (4, math.pi / 4)
        a0 = math.radians(ang - 90) + off
        for k in range(n):
            a = a0 + k * 2 * math.pi / n
            r0, r1 = (0.3, 0.52) if style == "classic" else (0.22, 0.42)
            out.append(Shape([[(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a))]], "gold"))
    return out


def draw_snowman(it, rnd):
    hat, scarf, arms = it["hat"], it["scarf"], it["arms"]
    head, mid, bot = (0, -0.305, 0.12), (0, -0.06, 0.165), (0, 0.28, 0.22)
    out = []
    if hat == "top":
        out.append(S(rect(-0.095, -0.475, 0.095, -0.445), "red"))           # hat band
        out.append(S(rect(-0.15, -0.445, 0.15, -0.42), "black"))            # brim
        out.append(S(rect(-0.095, -0.62, 0.095, -0.445), "black"))          # crown
    elif hat == "beanie":
        out.append(S(circle(0, -0.54, 0.04, 20), "red"))                    # pompom
        out.append(S(rect(-0.128, -0.405, 0.128, -0.365), "red"))           # cuff
        dome = [(0.12 * math.cos(math.pi * (1 + t / 20)), -0.405 + 0.125 * math.sin(math.pi * (1 + t / 20)))
                for t in range(21)]
        out.append(S(dome, "red"))
    if scarf:
        tail = [(0.045, -0.2), (0.095, -0.2), (0.125, -0.045), (0.075, -0.035)]
        out.append(Shape([[(0.075 + 0.05 * k / 3 * 1.0 - 0.0, -0.038 - 0.002 * k), (0.07 + 0.05 * k / 3, -0.005)]
                          for k in range(4)], "red"))                         # fringe
        out.append(S(tail, "red"))
        band = [(-0.13 + 0.26 * t / 20, -0.212 + 0.018 * math.sin(math.pi * t / 20)) for t in range(21)]
        band += [(0.135 - 0.27 * t / 20, -0.168 + 0.022 * math.sin(math.pi * t / 20)) for t in range(21)]
        out.append(S(band, "red"))
    for x in (-0.042, 0.042):                                                # eyes (a dot = two rings)
        out.append(S(circle(x, -0.335, 0.014, 12), "black"))
        out.append(Shape([circle(x, -0.335, 0.006, 8)], "black"))
    out.append(S([(0.004, -0.312), (0.12, -0.296), (0.004, -0.282)], "orange"))   # carrot nose
    for k in range(5):                                                       # smile
        a = math.radians(60 + 15 * k)
        out.append(S(circle(0.065 * math.cos(a), -0.32 + 0.075 * math.sin(a), 0.007, 8), "black"))
    out.append(S(circle(*head), "black"))
    for y in (-0.11, -0.05, 0.01):
        out.append(S(circle(0, y, 0.017, 12), "black"))                     # buttons
    out.append(S(circle(*mid), "black"))
    if arms:
        for sx, lift in ((-1, 0.13), (1, 0.06)):
            a, b = (sx * 0.1, -0.08), (sx * 0.37, -0.08 - lift)
            f = (a[0] + (b[0] - a[0]) * 0.82, a[1] + (b[1] - a[1]) * 0.82)
            out.append(Shape([[a, b], [f, (f[0] + sx * 0.02, f[1] - 0.075)], [f, (f[0] + sx * 0.075, f[1] + 0.01)]], "brown"))
    out.append(S(circle(*bot), "black"))
    return out


# ---- more drawings: snowflake, bauble, present, candy cane, holly, bell, gingerbread man
def chaikin(pts, n=3):
    """Round off a closed polygon's corners (n passes)."""
    p = pts[:-1] if pts[0] == pts[-1] else pts
    for _ in range(n):
        q = []
        for a, b in zip(p, p[1:] + p[:1]):
            q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        p = q
    return p + [p[0]]


def mirror(pts):
    """Right half (top to bottom) -> whole closed outline, symmetric about x = 0."""
    return pts + [(-x, y) for x, y in reversed(pts)] + [pts[0]]


def keep_inside(strokes, poly, step=0.008):
    """The parts of the strokes that lie inside the closed outline poly (unit coordinates)."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    bb = (min(xs), min(ys), max(xs), max(ys))
    out = []
    for s in strokes:
        out += visible_parts(densify(s, step), lambda p: not inside(p, poly, bb))
    return out


def rot(pts, a, ox=0.0, oy=0.0):
    c, s = math.cos(a), math.sin(a)
    return [(ox + x * c - y * s, oy + x * s + y * c) for x, y in pts]


def draw_snowflake(it, rnd):
    style = it["style"]
    arm = []
    if style == "simple":
        arm = [[(0, 0), (0, -0.5)], [(-0.06, -0.44), (0, -0.5), (0.06, -0.44)]]
    else:
        arm = [[(0, 0), (0, -0.5)]]
        branches = [(0.2, 0.13), (0.32, 0.11), (0.42, 0.07)] if style == "fern" else [(0.24, 0.13), (0.37, 0.09)]
        for r, L in branches:
            for sx in (-1, 1):
                arm.append([(0, -r), (sx * L * 0.7, -r - L * 0.7)])
    out = []
    for k in range(6):
        a = k * math.pi / 3
        out += [rot(s, a) for s in arm]
    if style == "classic":
        hexa = [(0.09 * math.cos(k * math.pi / 3 + math.pi / 6), 0.09 * math.sin(k * math.pi / 3 + math.pi / 6)) for k in range(7)]
        out.append(hexa)
    return [Shape(out, "blue")]


def draw_bauble(it, rnd):
    body = circle(0, 0.1, 0.4, 90)
    cap = rect(-0.1, -0.37, 0.1, -0.28)
    loop = circle(0, -0.42, 0.055, 24)
    pat, ptn = [], it["pattern"]
    if ptn == "stripes":
        for y0 in (-0.05, 0.25):
            for dy in (0, 0.06):
                pat.append([(x / 40 - 0.5, y0 + dy + 0.025 * math.sin(x / 40 * 2 * math.pi * 2.5)) for x in range(41)])
    elif ptn == "zigzag":
        for y0 in (0.02, 0.18):
            pat.append([(-0.5 + k * 0.0625, y0 + (0.05 if k % 2 else -0.05)) for k in range(17)])
    elif ptn == "dots":
        for x, y in ((0, 0.1), (-0.2, -0.02), (0.2, -0.02), (-0.2, 0.22), (0.2, 0.22), (0, -0.15), (0, 0.35),
                     (-0.3, 0.1), (0.3, 0.1)):
            pat.append(circle(x, y, 0.03, 14))
    elif ptn == "star":
        pat.append(closed(star_outline(0, 0.1, 0.2, "classic", 0)))
    out = [S(cap, "gold")]
    if it["shine"]:
        out.append(Shape([[(0.3 * math.cos(a), 0.1 + 0.3 * math.sin(a)) for a in
                           (math.radians(200 + 50 * k / 12) for k in range(13))]], "gold"))      # highlight (same pen as the pattern)
    out.append(Shape(keep_inside(pat, body), "gold"))
    out.append(S(body, "red"))
    out.append(Shape([loop], "gold"))
    return out


def draw_present(it, rnd):
    box, lid = rect(-0.4, -0.12, 0.4, 0.5), rect(-0.46, -0.25, 0.46, -0.12)
    rb, rl = rect(-0.065, -0.12, 0.065, 0.5), rect(-0.065, -0.25, 0.065, -0.12)
    out = []
    if it["bow"]:
        out.append(S(circle(0, -0.27, 0.045, 18), "gold"))                     # knot
        for sx in (-1, 1):
            lp = chaikin([(0, -0.27), (sx * 0.12, -0.46), (sx * 0.3, -0.48), (sx * 0.27, -0.33), (sx * 0.05, -0.25)], 3)
            out.append(S(lp, "gold"))
            out.append(Shape([[(sx * 0.04, -0.27), (sx * 0.1, -0.35)]], "gold"))     # fold inside the loop
    out += [S(rl, "gold"), S(lid, "red"), S(rb, "gold")]
    if it["pattern"] == "dots":
        dots = [circle(x, y, 0.025, 12) for x in (-0.28, -0.16, 0.16, 0.28) for y in (0.02, 0.18, 0.34)]
        out.append(Shape(dots, "green"))
    elif it["pattern"] == "stripes":
        out.append(Shape(keep_inside([[(x, -0.12), (x + 0.25, 0.5)] for x in (-0.6, -0.42, -0.24, 0.06, 0.24, 0.42)], box), "green"))
    out.append(S(box, "red"))
    return out


def draw_candycane(it, rnd):
    # centre line: straight up, then a hook to the left, resampled evenly; the outline is offset either side
    raw = [(0.12, 0.5 - 0.92 * k / 20) for k in range(21)]
    for k in range(1, 31):
        a = math.pi * k / 30
        raw.append((-0.06 + 0.18 * math.cos(a), -0.42 - 0.18 * math.sin(a)))
    raw.append((-0.24, -0.3))
    c = [raw[0]]
    for a, b in zip(raw, raw[1:]):
        n = max(1, int(math.dist(a, b) / 0.015))
        c += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(1, n + 1)]
    w = 0.075
    left, right = [], []
    for i, p in enumerate(c):
        a, b = c[max(0, i - 1)], c[min(len(c) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        left.append((p[0] + nx * w, p[1] + ny * w))
        right.append((p[0] - nx * w, p[1] - ny * w))
    ex, ey = c[-1]
    end = [(ex + w * math.cos(t), ey + w * math.sin(t)) for t in (math.pi - k / 8 * math.pi for k in range(9))]
    outline = left + end[1:-1] + right[::-1] + [left[0]]
    out = []
    if it["stripes"]:
        st, step = [], 7                      # one pair of diagonal stripes every ~0.1
        for i in range(2, len(c) - 4, step):
            for d in (0, 2):
                st.append([right[i + d], left[min(len(c) - 1, i + d + 3)]])
        out.append(Shape(keep_inside(st, outline), "red"))
    out.append(S(outline, "red"))
    return out


def holly_leaf(L, W):
    """A spiky holly leaf along -y from the origin: sharp points joined by inward-curving edges."""
    n = 4
    tips = [(0.0, 0.0)] + [(W * math.sin(math.pi * j / n) ** 0.6, -L * j / n) for j in range(1, n)] + [(0.0, -L)]
    right = [tips[0]]
    for a, b in zip(tips, tips[1:]):
        m = ((a[0] + b[0]) / 2 * 0.62, (a[1] + b[1]) / 2)
        right += quad(a, m, b, 8)[1:]
    left = [(-x, y) for x, y in reversed(right)][1:]
    return right + left, [(0, -0.02 * L), (0, -0.9 * L)]


def draw_holly(it, rnd):
    out = []
    berries = [(0, 0.02), (-0.075, 0.06), (0.07, 0.07)]
    for x, y in berries:
        out.append(S(circle(x, y, 0.06, 24), "red"))
        out.append(Shape([[(x - 0.025, y - 0.03), (x - 0.01, y - 0.04)]], "red"))   # highlight
    angles = (-58, 58) if int(it["leaves"]) == 2 else (-62, 0, 62)
    for a in angles:
        outline, rib = holly_leaf(0.48, 0.15)
        aa = math.radians(a)
        out.append(Shape([rot(rib, aa)], "green"))
        out.append(S(rot(outline, aa), "green"))
    return out


def draw_bell(it, rnd):
    prof = [(0.0, -0.42), (0.1, -0.41), (0.18, -0.35), (0.21, -0.22), (0.23, -0.05), (0.28, 0.1), (0.36, 0.2),
            (0.42, 0.27)]
    rim = [(0.42 - 0.84 * k / 20, 0.27 + 0.05 * math.sin(math.pi * k / 20)) for k in range(21)]
    outline = prof + rim + [(-x, y) for x, y in reversed(prof)][1:] + [prof[0]]
    band = [(0.36 - 0.72 * k / 20, 0.18 + 0.035 * math.sin(math.pi * k / 20)) for k in range(21)]
    out = []
    if it["bow"]:
        out.append(S(circle(0, -0.46, 0.04, 16), "red"))
        for sx in (-1, 1):
            out.append(S(chaikin([(0, -0.46), (sx * 0.12, -0.58), (sx * 0.24, -0.55), (sx * 0.2, -0.45), (sx * 0.04, -0.44)], 3), "red"))
            out.append(S([(sx * 0.03, -0.44), (sx * 0.14, -0.3), (sx * 0.18, -0.33), (sx * 0.06, -0.45)], "red"))
    else:
        out.append(Shape([circle(0, -0.47, 0.05, 20)], "gold"))
    out.append(Shape([band], "gold"))
    out.append(S(outline, "gold"))
    out.append(S(circle(0, 0.36, 0.06, 20), "gold"))                         # clapper
    return out


def draw_gingerbread(it, rnd):
    half = [(0.0, -0.2), (0.1, -0.19), (0.18, -0.15), (0.4, -0.13), (0.46, -0.07), (0.41, -0.01), (0.2, 0.01),
            (0.19, 0.15), (0.32, 0.42), (0.28, 0.5), (0.17, 0.5), (0.0, 0.26)]
    body = chaikin(half + [(-x, y) for x, y in reversed(half[1:-1])], 3)
    head = circle(0, -0.33, 0.16, 50)
    out = []
    for x in (-0.055, 0.055):                                                # eyes
        out.append(S(circle(x, -0.36, 0.018, 12), "black"))
    out.append(Shape([[(0.07 * math.cos(a / 10 * math.pi * 0.8 + 0.6), -0.31 + 0.05 * math.sin(a / 10 * math.pi * 0.8 + 0.6))
                       for a in range(11)]], "black"))                        # smile
    out.append(S(head, "brown"))
    for y in (-0.08, 0.02, 0.12):
        out.append(S(circle(0, y, 0.028, 14), "red"))                         # buttons
    if it["icing"]:
        ic = []
        for sx in (-1, 1):
            ic.append([(sx * (0.35 + (0.022 if k % 2 else -0.022)), -0.12 + 0.11 * k / 4) for k in range(5)])   # wrists
            ic.append([(sx * (0.17 + 0.13 * k / 6), 0.41 + (0.022 if k % 2 else -0.022)) for k in range(7)])     # ankles
        out.append(Shape(keep_inside(ic, body), "black"))
    out.append(S(body, "brown"))
    return out


DOG_SVG = os.path.join(HERE, "..", "data", "xmas_dog.svg")
_DOG = []


def dog_lines():
    """The dog's pen lines from data/xmas_dog.svg (a one-pen line drawing: paths of M/L commands only)."""
    if not _DOG:
        import re
        for d in re.findall(r'<path[^>]*\sd="([^"]*)"', open(DOG_SVG).read()):
            for part in re.split(r"(?=M)", d.strip()):
                nums = [float(v) for v in re.findall(r"-?[\d.]+(?:e-?\d+)?", part)]
                pts = list(zip(nums[0::2], nums[1::2]))
                if len(pts) > 1:
                    _DOG.append([(x / 100, y / 100) for x, y in pts])
    return _DOG


def draw_dog(it, rnd):
    """A shaggy doodle in a Christmas hat with collar and tags (data/xmas_dog.svg); "mirror" flips it."""
    sx = -1 if it["mirror"] else 1
    return [Shape([[(sx * x, y) for x, y in s] for s in dog_lines()], "black")]


# ---- 14 Dec 2026: Christmas animals: seal, fox, sugar glider (each with a Santa hat and a scarf to switch off)
def smooth(pts, n=2):
    """Closed, rounded outline through the corner points (chaikin)."""
    return chaikin(pts, n)


def ellipse(cx, cy, rx, ry, n=48, a=0.0):
    return [(cx + rx * math.cos(2 * math.pi * i / n) * math.cos(a) - ry * math.sin(2 * math.pi * i / n) * math.sin(a),
             cy + rx * math.cos(2 * math.pi * i / n) * math.sin(a) + ry * math.sin(2 * math.pi * i / n) * math.cos(a))
            for i in range(n + 1)]


def dot(x, y, r, colour="black"):
    """A filled-looking dot: an opaque ring with a smaller ring inside."""
    return [Shape([circle(x, y, r * 0.45, 10)], colour), S(circle(x, y, r, 16), colour)]


def clip(strokes, poly):
    """keep_inside for the small animal details (its minimum piece length is meant for bigger drawings)."""
    big = lambda s: [(10 * x, 10 * y) for x, y in s]                       # noqa: E731
    return [[(x / 10, y / 10) for x, y in s] for s in keep_inside([big(s) for s in strokes], big(poly), 0.08)]


def scaled(shapes, k, ox, oy):
    f = lambda s: [(ox + (x - ox) * k, oy + (y - oy) * k) for x, y in s]   # noqa: E731
    return [Shape([f(s) for s in sh.strokes], sh.colour, f(sh.mask) if sh.mask else None) for sh in shapes]


def santa_hat(bx, by, w, h, angle=0.0, flop=1.0):
    """A Santa hat whose brim is centred on (bx, by), w wide; the cone leans to the side 'flop' (+1 right, -1 left)
    and its tip hangs down a little with a pompom. Front-most shape first."""
    bh = 0.26 * w
    tip = (flop * 0.62 * w, -h * 0.78)
    left = quad((-0.44 * w, 0), (-0.28 * w + flop * 0.05 * w, -0.95 * h), tip, 18)
    right = quad(tip, (0.32 * w * flop if flop > 0 else 0.2 * w, -0.45 * h), (0.44 * w, 0), 14)
    if flop < 0:
        left = quad((-0.44 * w, 0), (-0.2 * w, -0.45 * h), tip, 14)
        right = quad(tip, (0.28 * w, -0.95 * h), (0.44 * w, 0), 18)
    cone = left + right[1:]
    brim = smooth(rect(-0.52 * w, -bh / 2, 0.52 * w, bh / 2), 3)
    fur = [[(-0.36 * w + 0.72 * w * k / 12, (0.14 if k % 2 else -0.14) * bh) for k in range(13)]]
    pom = circle(tip[0] + flop * 0.04 * w, tip[1] + 0.06 * w, 0.13 * w, 24)
    a = math.radians(angle)
    tr = lambda p: rot(p, a, bx, by)                                       # noqa: E731
    return [S(tr(pom), "red"), Shape([tr(f) for f in fur], "red"), S(tr(brim), "red"), S(tr(cone), "red")]


def flip_shapes(shapes):
    return [Shape([[(-x, y) for x, y in s] for s in sh.strokes], sh.colour,
                  [(-x, y) for x, y in sh.mask] if sh.mask else None) for sh in shapes]


def spline(pts, loop=True, n=10):
    """A smooth curve through the points (Catmull-Rom), closed when loop."""
    P = pts[:-1] if loop and pts[0] == pts[-1] else pts
    m = len(P)
    out = []
    for i in range(m if loop else m - 1):
        q = [P[(i + d) % m] if loop else P[min(max(i + d, 0), m - 1)] for d in (-1, 0, 1, 2)]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * q[1][k] + (q[2][k] - q[0][k]) * t
                                    + (2 * q[0][k] - 5 * q[1][k] + 4 * q[2][k] - q[3][k]) * t * t
                                    + (3 * q[1][k] - q[0][k] - 3 * q[2][k] + q[3][k]) * t ** 3) for k in (0, 1)))
    return out + [out[0] if loop else P[-1]]


def eye(x, y, r):
    """A happy closed eye, one pen line: an arc curving up, with a lash at its outer ends."""
    arc = [(x + 1.05 * r * math.cos(a), y + 0.35 * r + 1.05 * r * math.sin(a))
           for a in (math.radians(200 + 140 * k / 14) for k in range(15))]
    return [Shape([arc], "black")]


def scarf(inner, outer, tail, stripes=5):
    """Scarf round a neck: a band between two curves (same direction), striped, with a hanging end 'tail'
    (four corners, the last two are its fringed bottom edge). Front-most shape first."""
    band = outer + inner[::-1]
    at = lambda c, t: c[min(int(t * (len(c) - 1)), len(c) - 1)]            # noqa: E731
    lines = [[at(inner, (k + 1) / (stripes + 1)), at(outer, (k + 1) / (stripes + 1))] for k in range(stripes)]
    a, b, c, d = tail
    fx, fy = (c[0] - b[0]) * 0.16, (c[1] - b[1]) * 0.16
    fringe = [[(c[0] + (d[0] - c[0]) * k / 4, c[1] + (d[1] - c[1]) * k / 4),
               (c[0] + (d[0] - c[0]) * k / 4 + fx, c[1] + (d[1] - c[1]) * k / 4 + fy)] for k in range(5)]
    cross = [[(a[0] + (d[0] - a[0]) * t, a[1] + (d[1] - a[1]) * t), (b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t)]
             for t in (0.45, 0.7)]
    return [Shape(lines, "green"), S(band, "green"),                       # the end hangs out from under the band
            Shape(fringe + cross, "green"), S(chaikin(list(tail), 1), "green")]


def draw_seal(it, rnd):
    """A chubby seal pup lying on its belly, facing right, its big round head turned to us."""
    nape, chin = (0.2, -0.3), (0.62, 0.17)
    pts = [nape, (0.36, -0.42), (0.56, -0.44), (0.74, -0.33), (0.81, -0.12), (0.75, 0.06), chin,       # head
           (0.57, 0.3), (0.4, 0.39), (0.05, 0.42), (-0.35, 0.39), (-0.62, 0.29), (-0.78, 0.18),         # belly
           (-0.77, 0.08), (-0.55, 0.02), (-0.25, -0.07), (0.02, -0.17)]                                  # back
    n = 10
    whole = spline(pts, True, n)
    head_arc, rest = whole[:6 * n + 1], whole[6 * n:]
    scarf_on = it["scarf"]
    jaw = quad(chin, (0.26, 0.1), nape, 16)
    out = []
    if it["hat"] == "santa":
        out += santa_hat(0.5, -0.4, 0.44, 0.44, angle=-12, flop=-1)
    out += eye(0.43, -0.13, 0.052) + eye(0.69, -0.13, 0.052)
    face = [circle(0.41, -0.235, 0.008, 8), circle(0.7, -0.235, 0.008, 8),                              # brow dots
            [(0.56, -0.01), (0.56, 0.015)],
            quad((0.56, 0.015), (0.535, 0.06), (0.49, 0.03), 8), quad((0.56, 0.015), (0.585, 0.06), (0.63, 0.03), 8),
            [(0.47, 0.0), (0.33, -0.03)], [(0.47, 0.025), (0.32, 0.04)], [(0.48, 0.05), (0.35, 0.1)],   # whiskers
            [(0.65, 0.0), (0.82, -0.03)], [(0.65, 0.025), (0.83, 0.04)], [(0.64, 0.05), (0.8, 0.1)]]
    out.append(Shape(face, "black"))
    out.append(Shape([ellipse(0.56, -0.035, 0.016, 0.009, 12)], "black"))
    out.append(S(ellipse(0.56, -0.035, 0.036, 0.024, 18), "black"))                                     # nose
    out.append(Shape([head_arc] + ([jaw] if scarf_on else []), "black", head_arc + jaw[1:]))
    flipper = spline([(0.4, 0.2), (0.5, 0.3), (0.45, 0.42), (0.3, 0.5), (0.19, 0.5), (0.25, 0.4), (0.33, 0.29)], True, 8)
    out.append(Shape([[(0.24, 0.5), (0.28, 0.45)], [(0.31, 0.49), (0.34, 0.44)]], "black"))
    out.append(S(flipper, "black"))
    if scarf_on:
        out += scarf(quad((0.26, -0.3), (0.3, 0.06), (0.6, 0.12), 20), quad((0.15, -0.27), (0.17, 0.2), (0.6, 0.25), 20),
                     [(0.2, -0.06), (0.32, 0.04), (0.17, 0.34), (0.05, 0.27)], stripes=4)
    out.append(Shape([quad((-0.5, 0.2), (-0.2, 0.3), (0.12, 0.3), 12),                                  # belly, back spots
                      circle(-0.2, 0.06, 0.012, 8), circle(-0.32, 0.1, 0.012, 8), circle(-0.1, -0.01, 0.012, 8)], "black"))
    out.append(Shape([rest], "black", whole))
    for lobe in ([(-0.74, 0.1), (-0.86, -0.03), (-1.0, -0.12), (-1.07, -0.03), (-0.99, 0.09), (-0.84, 0.16)],
                 [(-0.76, 0.13), (-0.9, 0.15), (-1.05, 0.2), (-1.07, 0.3), (-0.94, 0.32), (-0.8, 0.24)]):
        out.append(S(spline(lobe, True, 8), "black"))                                                   # tail flippers
    return flip_shapes(out) if it["mirror"] else out


def draw_fox(it, rnd):
    """A fox sitting, facing us: big ears, fluffy cheeks, its bushy tail curled up beside it."""
    head = chaikin(mirror([(0, -0.5), (0.1, -0.52), (0.2, -0.62), (0.31, -0.84), (0.34, -0.86), (0.4, -0.62),
                           (0.43, -0.44), (0.48, -0.33), (0.6, -0.21), (0.45, -0.17), (0.47, -0.08), (0.3, -0.08),
                           (0.14, 0.0), (0, 0.03)]), 2)
    body = spline(mirror([(0.0, -0.06), (0.15, -0.05), (0.23, 0.12), (0.31, 0.32), (0.33, 0.47), (0.26, 0.57),
                          (0.1, 0.59)])[:-1], True, 8)
    tail = spline([(0.2, 0.5), (0.42, 0.57), (0.62, 0.51), (0.75, 0.33), (0.76, 0.12), (0.7, 0.0), (0.6, 0.1),
                   (0.55, 0.26), (0.44, 0.37), (0.28, 0.42)], True, 8)
    out = []
    if it["hat"] == "santa":
        out += santa_hat(0.0, -0.51, 0.4, 0.4, angle=8, flop=1)
    for sx in (-1, 1):
        out += eye(sx * 0.2, -0.3, 0.047)
    out.append(Shape([ellipse(0, -0.09, 0.02, 0.012, 12)], "black"))
    out.append(S(ellipse(0, -0.09, 0.045, 0.03, 18), "black"))                                         # nose
    out.append(Shape([[(0, -0.06), (0, -0.04)], quad((0, -0.04), (-0.03, -0.005), (-0.07, -0.03), 8),
                      quad((0, -0.04), (0.03, -0.005), (0.07, -0.03), 8)], "black"))                    # mouth
    face = []
    for sx in (-1, 1):
        face.append(quad((sx * 0.03, -0.11), (sx * 0.15, -0.24), (sx * 0.5, -0.24), 14))              # white cheeks
        face.append([(sx * 0.23, -0.57), (sx * 0.32, -0.76), (sx * 0.37, -0.55)])                      # inside the ears
        face.append([(sx * 0.07, -0.42), (sx * 0.13, -0.44)])                                          # brows
    out.append(Shape(face, "red"))
    out.append(S(head, "red"))
    if it["scarf"]:
        out += scarf(quad((-0.27, -0.07), (0, 0.03), (0.27, -0.07), 16), quad((-0.29, 0.03), (0, 0.2), (0.29, 0.03), 16),
                     [(0.08, 0.08), (0.2, 0.06), (0.25, 0.33), (0.13, 0.35)])
    det = [[(0, 0.3), (0, 0.585)],
           [(-0.13, 0.03), (-0.09, 0.14), (-0.045, 0.09), (0, 0.19), (0.045, 0.09), (0.09, 0.14), (0.13, 0.03)]]   # bib
    for sx in (-1, 1):
        det.append(quad((sx * 0.14, 0.2), (sx * 0.17, 0.42), (sx * 0.15, 0.585), 10))                  # front legs
        det.append(quad((sx * 0.31, 0.36), (sx * 0.2, 0.38), (sx * 0.19, 0.5), 8))                     # haunches
        det += [[(sx * 0.05, 0.55), (sx * 0.05, 0.585)], [(sx * 0.1, 0.55), (sx * 0.1, 0.585)]]        # toes
    out.append(Shape(clip(det, body), "red"))
    out.append(S(body, "red"))
    zig = [(0.5, 0.2), (0.57, 0.13), (0.6, 0.22), (0.66, 0.14), (0.7, 0.23), (0.76, 0.16), (0.8, 0.22)]  # white tail tip
    out.append(Shape(clip([zig, [(0.3, 0.47), (0.4, 0.5)], [(0.45, 0.44), (0.56, 0.43)]], tail), "red"))
    out.append(S(tail, "red"))
    return flip_shapes(out) if it["mirror"] else out


def tube(centre, width):
    """Closed outline round a centre line; width(t) is the half width at t = 0 (start) .. 1 (rounded end)."""
    L, R = [], []
    for i, p in enumerate(centre):
        a, b = centre[max(i - 1, 0)], centre[min(i + 1, len(centre) - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny, w = (b[1] - a[1]) / d, (a[0] - b[0]) / d, width(i / (len(centre) - 1))
        L.append((p[0] + nx * w, p[1] + ny * w))
        R.append((p[0] - nx * w, p[1] - ny * w))
    a, b = centre[-2], centre[-1]
    ang, w = math.atan2(b[1] - a[1], b[0] - a[0]), width(1.0)
    cap = [(b[0] + w * math.cos(ang - math.pi / 2 + math.pi * k / 8), b[1] + w * math.sin(ang - math.pi / 2 + math.pi * k / 8))
           for k in range(1, 8)]
    return L + cap + R[::-1] + [L[0]]


def draw_glider(it, rnd):
    """A sugar glider gliding towards us: arms and legs spread with the skin stretched between them, huge eyes,
    big ears, the dark stripe over its head and back, a long bushy tail."""
    out = []
    if it["hat"] == "santa":
        out += santa_hat(0.0, -0.53, 0.36, 0.36, angle=8, flop=1)
    for sx in (-1, 1):
        out += eye(sx * 0.135, -0.31, 0.078)
    out.append(Shape([ellipse(0, -0.185, 0.012, 0.007, 10)], "black"))
    out.append(S(ellipse(0, -0.185, 0.028, 0.019, 16), "black"))                                       # nose
    out.append(Shape([[(0, -0.166), (0, -0.15)], quad((0, -0.15), (-0.025, -0.125), (-0.055, -0.145), 8),
                      quad((0, -0.15), (0.025, -0.125), (0.055, -0.145), 8)], "black"))
    head = spline(mirror([(0, -0.55), (0.14, -0.535), (0.255, -0.45), (0.3, -0.32), (0.25, -0.2), (0.13, -0.12),
                          (0, -0.095)])[:-1], True, 8)
    out.append(Shape([[(dx, -0.55), (dx * 0.9, -0.42), (dx * 0.25, -0.25)] for dx in (-0.045, 0.045)], "black"))   # stripe
    out.append(S(head, "black"))
    for sx in (-1, 1):
        out.append(Shape([ellipse(sx * 0.29, -0.6, 0.055, 0.1, 24, sx * 0.45)], "black"))
        out.append(S(ellipse(sx * 0.28, -0.6, 0.105, 0.15, 36, sx * 0.45), "black"))                   # ears
    if it["scarf"]:
        out += scarf(quad((-0.2, -0.17), (0, -0.08), (0.2, -0.17), 16), quad((-0.22, -0.09), (0, 0.04), (0.22, -0.09), 16),
                     [(0.06, -0.06), (0.16, -0.08), (0.22, 0.14), (0.12, 0.16)], stripes=4)
    hand, foot = (0.57, -0.19), (0.47, 0.47)
    half = ([(0.0, -0.14), (0.13, -0.13)] + quad((0.13, -0.13), (0.34, -0.2), hand, 10)[1:]
            + quad(hand, (0.33, 0.13), foot, 16)[1:] + quad(foot, (0.24, 0.4), (0.07, 0.47), 10)[1:] + [(0.0, 0.48)])
    skin = half + [(-x, y) for x, y in reversed(half[:-1])]
    for sx in (-1, 1):
        for (px, py), base in ((hand, -0.5), (foot, 0.75)):                                             # paws
            toes = [[(sx * px, py), (sx * (px + 0.05 * math.cos(base + k * 0.45)), py + 0.05 * math.sin(base + k * 0.45))]
                    for k in (-1.5, -0.5, 0.5, 1.5)]
            out.append(Shape(toes, "black"))
    det = [[(dx, -0.14), (dx * 0.7, 0.2), (dx * 0.4, 0.47)] for dx in (-0.03, 0.03)]                    # stripe down the back
    for sx in (-1, 1):
        det.append(quad((sx * 0.13, -0.1), (sx * 0.21, 0.2), (sx * 0.09, 0.46), 16))                   # body inside the skin
        det.append(quad((sx * 0.155, 0.0), (sx * 0.36, -0.1), (sx * 0.55, -0.15), 10))                 # arm
        det.append(quad((sx * 0.14, 0.34), (sx * 0.3, 0.36), (sx * 0.44, 0.44), 10))                   # leg
    out.append(Shape(clip(det, skin), "black"))
    out.append(S(skin, "black"))
    centre = spline([(0.0, 0.42), (-0.02, 0.58), (0.02, 0.74), (0.12, 0.88), (0.2, 1.02), (0.2, 1.14)], False, 10)
    tail = tube(centre, lambda t: 0.035 + 0.045 * math.sin(math.pi * min(1.0, t * 1.5) / 2))
    k = int(len(centre) * 0.72)
    dark = [[tail[i], tail[len(tail) - 2 - i]] for i in range(k, len(centre), 2)]                       # dark tail tip
    out.append(Shape(dark, "black"))
    out.append(S(tail, "black"))
    return flip_shapes(out) if it["mirror"] else out


DRAW_MORE = {"snowflake": draw_snowflake, "bauble": draw_bauble, "present": draw_present,
             "candycane": draw_candycane, "holly": draw_holly, "bell": draw_bell, "gingerbread": draw_gingerbread,
             "dog": draw_dog, "seal": draw_seal, "fox": draw_fox, "glider": draw_glider}
MORE_DEFAULTS = {
    "snowflake": {"size": 22, "style": "classic", "colour": "full"},
    "bauble": {"size": 26, "pattern": "stripes", "shine": True, "colour": "full"},
    "present": {"size": 30, "bow": True, "pattern": "dots", "colour": "full"},
    "candycane": {"size": 36, "stripes": True, "colour": "full"},
    "holly": {"size": 26, "leaves": 3, "angle": 0, "colour": "full"},
    "bell": {"size": 26, "bow": True, "colour": "full"},
    "gingerbread": {"size": 40, "icing": True, "colour": "full"},
    "dog": {"size": 90, "mirror": False, "colour": "full"},
    "seal": {"size": 40, "hat": "santa", "scarf": True, "mirror": False, "colour": "full"},
    "fox": {"size": 60, "hat": "santa", "scarf": True, "mirror": False, "colour": "full"},
    "glider": {"size": 50, "hat": "santa", "scarf": True, "mirror": False, "colour": "full"},
}


DRAW = {"tree": draw_tree, "star": draw_star, "snowman": draw_snowman}
DRAW.update(DRAW_MORE)
ITEM_DEFAULTS.update(MORE_DEFAULTS)


# ---------------------------------------------------------------- hiding lines behind shapes
def inside(p, poly, bb):
    x, y = p
    if not (bb[0] <= x <= bb[2] and bb[1] <= y <= bb[3]):
        return False
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def densify(s, step=DENSE):
    out = [s[0]]
    for a, b in zip(s, s[1:]):
        n = int(math.dist(a, b) / step)
        for i in range(1, n + 1):
            t = i / (n + 1)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        out.append(b)
    return out


def visible_parts(stroke, hidden):
    """Split a (dense) stroke where hidden(p) is true; the cut points are found by bisection."""
    parts, cur = [], []
    prev, prev_h = None, None
    for p in stroke:
        h = hidden(p)
        if prev is not None and h != prev_h:
            a, b = (prev, p) if not prev_h else (p, prev)        # a visible, b hidden
            for _ in range(7):
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if hidden(m):
                    b = m
                else:
                    a = m
            if prev_h:
                cur = [a]
            else:
                cur.append(a)
                if len(cur) > 1:
                    parts.append(cur)
                cur = []
        if not h:
            cur.append(p)
        prev, prev_h = p, h
    if len(cur) > 1:
        parts.append(cur)
    return [q for q in parts if sum(math.dist(u, v) for u, v in zip(q, q[1:])) > 0.15]


# ---------------------------------------------------------------- items -> placed shapes
def clean_card(card):
    c = dict(CARD_DEFAULTS)
    c.update({k: v for k, v in (card or {}).items() if k in CARD_DEFAULTS})
    try:
        c["wobble"] = max(0.0, min(10.0, float(c["wobble"])))
        c["seed"] = int(float(c["seed"])) % 1000000
        c["home_pause"] = c["home_pause"] is not False
        if c["pens"] not in ("multi", "auto", "single"):
            raise ValueError("pens must be multi, auto or single")
        c["pen_colour"] = PEN_OF.get(c["pen_colour"], c["pen_colour"])
        if c["pen_colour"] not in PALETTE:
            raise ValueError(f"unknown pen colour {c['pen_colour']}")
    except (TypeError, ValueError):
        raise ValueError("wobble/seed must be numbers")
    items = []
    for raw in (c["items"] or [])[:40]:
        t = raw.get("type")
        if t not in ITEM_DEFAULTS:
            raise ValueError(f"Unknown item type {t}")
        it = dict(ITEM_DEFAULTS[t], type=t)
        it.update({k: v for k, v in raw.items() if k in ITEM_DEFAULTS[t] or k in ("cx", "cy", "seed")})
        for k in ("cx", "cy", "size") + (("width",) if t == "text" else ()) + (("angle",) if "angle" in ITEM_DEFAULTS[t] else ()):
            try:
                it[k] = float(it.get(k, 0))
            except (TypeError, ValueError):
                raise ValueError(f"{t}: {k} must be a number")
        lim = (1, 80) if t == "text" else (3, 500)
        if not lim[0] <= it["size"] <= lim[1]:
            raise ValueError(f"{t}: size must be between {lim[0]} and {lim[1]} mm")
        it["colour"] = PEN_OF.get(it["colour"], it["colour"])
        if it["colour"] != "full" and it["colour"] not in PALETTE:
            raise ValueError(f"{t}: unknown colour {it['colour']}")
        if t == "text":
            it["text"] = str(it["text"])[:2000]
            it["width"] = max(10.0, min(400.0, it["width"]))
            if it["font"] not in letter.FONT_INFO:
                raise ValueError(f"Unknown font {it['font']}")
        it["seed"] = int(float(it.get("seed", 0) or 0)) % 1000000
        items.append(it)
    c["items"] = items
    return c


def place_item(i, it, card):
    """Shapes of one item in area mm (y down), front-most first, with the hand-drawn wobble applied."""
    rnd = random.Random(card["seed"] * 7919 + i * 104729 + it["seed"])
    single = card["pen_colour"] if card["pens"] == "single" else None if it["colour"] == "full" else it["colour"]
    if it["type"] == "text":
        r = letter.render({"text": it["text"], "font": it["font"], "size": it["size"], "align": it["align"],
                           "margin": 0, "fit": False, "wobble": card["wobble"] * 0.8,
                           "seed": card["seed"] + i + it["seed"]}, it["width"], 400, clip=False)
        if not r["bbox"]:
            return [], None
        x0, y0, x1, y1 = r["bbox"]
        dx, dy = it["cx"] - (x0 + x1) / 2, it["cy"] - (y0 + y1) / 2
        st = [[(x + dx, y + dy) for x, y in s] for s in r["strokes"]]
        return [Shape(st, single or "black")], None
    shapes = DRAW[it["type"]](it, rnd)
    pts = [p for sh in shapes for s in sh.strokes for p in s]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    k = it["size"] / (y1 - y0)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    # turn the whole drawing around its centre (the star turns itself); size stays the upright height
    ang = math.radians(float(it.get("angle", 0))) if it["type"] != "star" else 0.0
    ca, sa = math.cos(ang), math.sin(ang)
    wob = card["wobble"] / 10
    amp = min(1.2, 0.016 * it["size"] * wob)
    waves = [(rnd.uniform(0.5, 1.4), rnd.uniform(0.5, 1.4), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)) for _ in range(3)]
    f = 2 * math.pi / max(it["size"], 1)

    def tf(p):
        x0_, y0_ = (p[0] - mx) * k, (p[1] - my) * k
        x, y = it["cx"] + x0_ * ca - y0_ * sa, it["cy"] + x0_ * sa + y0_ * ca
        if amp:
            u, v = (x - it["cx"]) * f, (y - it["cy"]) * f
            x += amp * sum(math.sin(u * a + v * b + ph) for a, b, ph, _ in waves) / 3
            y += amp * sum(math.sin(u * b - v * a + q) for a, b, _, q in waves) / 3
        return x, y
    out = []
    for sh in shapes:
        out.append(Shape([[tf(p) for p in densify(s, DENSE / k)] for s in sh.strokes], single or sh.colour,
                         [tf(p) for p in densify(sh.mask, DENSE / k)] if sh.mask else None))
    hw, hh = (x1 - x0) * k / 2, it["size"] / 2
    ex, ey = abs(hw * ca) + abs(hh * sa), abs(hw * sa) + abs(hh * ca)
    return out, (it["cx"] - ex, it["cy"] - ey, it["cx"] + ex, it["cy"] + ey)


def render(card, area_w, area_h):
    """-> {"items": [{"paths": [(colour hex, [strokes])], "bbox"}], "warnings", "colours", ...}"""
    c = clean_card(card)
    placed = [place_item(i, it, c) for i, it in enumerate(c["items"])]
    # hide: walk from the front-most shape (last item, first shape) to the back
    masks = []
    per_item = [dict() for _ in placed]
    out_of_area = False
    for idx in range(len(placed) - 1, -1, -1):
        for sh in placed[idx][0]:
            bbs = [(m, mb) for m, mb in masks]

            def hidden(p, bbs=bbs):
                return not (0 <= p[0] <= area_w and 0 <= p[1] <= area_h) or any(inside(p, m, mb) for m, mb in bbs)
            dense = sh.strokes if c["items"][idx]["type"] != "text" else [densify(s) for s in sh.strokes]
            for s in dense:
                parts = visible_parts(s, hidden)
                if not out_of_area and any(not (0 <= x <= area_w and 0 <= y <= area_h) for x, y in s):
                    out_of_area = True
                per_item[idx].setdefault(PALETTE[sh.colour], []).extend(parts)
            if sh.mask:
                xs, ys = [p[0] for p in sh.mask], [p[1] for p in sh.mask]
                masks.append((sh.mask, (min(xs), min(ys), max(xs), max(ys))))
    items, colours, length, n = [], [], 0.0, 0
    for (shapes, bb), it, paths in zip(placed, c["items"], per_item):
        if bb is None:
            pts = [p for s in sum(paths.values(), []) for p in s]
            bb = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)) if pts else \
                (it["cx"] - 5, it["cy"] - 3, it["cx"] + 5, it["cy"] + 3)
        items.append({"paths": list(paths.items()), "bbox": bb})
        for col, st in paths.items():
            if st and col not in colours:
                colours.append(col)
            length += sum(math.dist(a, b) for s in st for a, b in zip(s, s[1:]))
            n += len(st)
    warns = []
    if out_of_area:
        warns.append("Part of the card runs off the printable area (green): those lines are left out")
    if len(colours) > 1:
        if c["pens"] == "auto":
            warns.append(f"{len(colours)} pen colours, swapped from the tool station by itself: start with the head EMPTY "
                         "(all pens in the station)")
        else:
            warns.append(f"{len(colours)} pen colours: the drawing pauses {len(colours) - 1}× for a pen change")
    if c["pens"] == "auto":
        try:
            import toolchanger
            tc = toolchanger.load()
            missing = [HEX_NAME.get(col, col) for col in colours
                       if toolchanger.find(tc, col, HEX_NAME.get(col, "")) is None]
        except Exception:      # no tool station settings: svg_pen falls back to pausing
            missing = []
        if missing:
            warns.append("No pen in the tool station for " + ", ".join(missing) + ": the drawing pauses for "
                         + ("it" if len(missing) == 1 else "them") + " (Tools tab: colour / name per port)")
    return {"items": items, "colours": colours, "warnings": warns, "length_mm": length, "strokes": n, "card": c,
            "area": [area_w, area_h]}


def all_strokes(r):
    """[(colour, stroke)] in drawing order: per colour, items in order."""
    out = []
    for col in r["colours"]:
        for it in r["items"]:
            for c, st in it["paths"]:
                if c == col:
                    out += [(c, s) for s in st]
    return out


def to_svg(r):
    w, h = r["area"]
    groups = []
    for col in r["colours"]:
        lines = "\n".join('<polyline points="' + " ".join(f"{x:.2f},{y:.2f}" for x, y in s) + '"/>'
                          for c, s in all_strokes(r) if c == col and len(s) > 1)
        groups.append(f'<g stroke="{col}">\n{lines}\n</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" viewBox="0 0 {w:g} {h:g}">\n'
            f'<g fill="none" stroke-width="0.35" stroke-linecap="round" stroke-linejoin="round">\n'
            + "\n".join(groups) + "\n</g>\n</svg>\n")


# ---------------------------------------------------------------- presets, save, load
def presets(aw, ah):
    return {
        "tree": {"label": "Tree and greeting", "card": {"wobble": 0, "seed": 1, "items": [
            {"type": "tree", "cx": aw * 0.22, "cy": ah * 0.52, "size": ah * 0.88},
            {"type": "star", "cx": aw * 0.53, "cy": ah * 0.17, "size": 9, "style": "twinkle"},
            {"type": "star", "cx": aw * 0.9, "cy": ah * 0.24, "size": 12, "rays": True},
            {"type": "star", "cx": aw * 0.84, "cy": ah * 0.83, "size": 7, "style": "twinkle"},
            {"type": "text", "cx": aw * 0.69, "cy": ah * 0.46, "text": "Merry Christmas", "font": "HersheyScriptMed",
             "size": 8, "width": aw * 0.64},
            {"type": "text", "cx": aw * 0.69, "cy": ah * 0.62, "text": "and a happy new year", "font": "HersheyScriptMed",
             "size": 5, "width": aw * 0.64}]}},
        "snowman": {"label": "Snowman scene", "card": {"wobble": 0, "seed": 1, "items": [
            {"type": "tree", "cx": aw * 0.4, "cy": ah * 0.64, "size": ah * 0.6, "decor": "plain", "topper": False},
            {"type": "snowman", "cx": aw * 0.2, "cy": ah * 0.55, "size": ah * 0.8},
            {"type": "star", "cx": aw * 0.62, "cy": ah * 0.15, "size": 10, "filled": True},
            {"type": "star", "cx": aw * 0.92, "cy": ah * 0.12, "size": 7, "style": "twinkle"},
            {"type": "text", "cx": aw * 0.72, "cy": ah * 0.5, "text": "Season's\ngreetings", "font": "HersheyScriptMed",
             "size": 9, "width": aw * 0.5}]}},
        "dog": {"label": "Dog in a Christmas hat", "card": {"wobble": 0, "seed": 1, "items": [
            {"type": "dog", "cx": aw * 0.26, "cy": ah * 0.5, "size": ah * 0.96},
            {"type": "star", "cx": aw * 0.62, "cy": ah * 0.14, "size": 9, "style": "twinkle"},
            {"type": "star", "cx": aw * 0.92, "cy": ah * 0.2, "size": 12, "rays": True},
            {"type": "holly", "cx": aw * 0.9, "cy": ah * 0.85, "size": 18},
            {"type": "text", "cx": aw * 0.76, "cy": ah * 0.42, "text": "Merry Christmas", "font": "HersheyScriptMed",
             "size": 8, "width": aw * 0.46},
            {"type": "text", "cx": aw * 0.76, "cy": ah * 0.66, "text": "and a happy new year", "font": "HersheyScriptMed",
             "size": 5, "width": aw * 0.46}]}},
        "blank": {"label": "Empty card", "card": {"wobble": 0, "seed": 1, "items": []}},
    }


def area():
    import pen_settings
    A = pen_settings.load()["area"]
    return A, A["x1"] - A["x0"], A["y1"] - A["y0"]


def save(card, name, overwrite=False, folder=None):
    name = letter.safe_name(name)
    art = design_store.place(name, folder)   # a new card: in this folder; an existing one stays where it is
    A, aw, ah = area()
    r = render(card, aw, ah)
    pts = [p for _, s in all_strokes(r) for p in s]
    if not pts:
        raise ValueError("Nothing to draw: add a tree, star, snowman or text")
    svg = os.path.join(art, name + ".svg")
    if os.path.exists(svg) and not overwrite:
        raise FileExistsError(f"art/{name}.svg already exists")
    with open(svg, "w") as f:
        f.write(to_svg(r))
    with open(os.path.join(art, name + ".card.json"), "w") as f:
        json.dump(dict(r["card"], _note="Christmas card: the items and their places (control panel 'Christmas card' "
                       "tab / gcode/xmas_card.py). The SVG next to it is made from this."), f, indent=2)
        f.write("\n")
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    bw, bh = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    design = {"by_colour": True, "sort": True,   # also with one pen: the preview and pause message use its colour/name
              "margin": 0,
              "size": round(100 * max(bw / aw, bh / ah), 4), "rotate": 0,
              "shift_x": round(A["x0"] + cx - (A["x0"] + A["x1"]) / 2, 4),
              "shift_y": round((A["y1"] - cy) - (A["y0"] + A["y1"]) / 2, 4),
              "home_pause": r["card"]["home_pause"], "drag": 0, "min_line": 0,   # text/baubles: never drag, keep dots
              "pens": {c: {"colour": c, "name": HEX_NAME.get(c, c)} for c in r["colours"]},
              "_note": "Written by the Christmas card tool: drawn 1:1 where the card places it, one pen per colour. "
                       "Editing the card rewrites this."}
    dp = os.path.join(art, name + ".design.json")
    try:   # keep what was chosen under Pens on the design page (one pen / manual / auto swap, and the slots)
        old = json.load(open(dp)) if os.path.exists(dp) else {}
    except ValueError:
        old = {}
    for k in ("speed", "order"):   # print speed and pen order from the design page
        if old.get(k) not in (None, []):
            design[k] = old[k]
    if r["card"]["pens"] == "auto":
        # 9 Dec 2026: auto-swap chosen on the card: the tool station swaps the pens; each pen finds its slot by
        # colour, else by name (black / red / green / blue), unless a slot was picked for it on the design page
        design["pen_mode"], design["by_colour"] = "auto", True
    elif old.get("pen_mode") in ("one", "manual"):
        design["pen_mode"] = old["pen_mode"]
        design["by_colour"] = old["pen_mode"] != "one"
    elif old.get("pen_mode") == "auto":         # the card was switched back from auto-swap: pause for each pen
        design["pen_mode"] = "manual"
    for c, p in design["pens"].items():
        t = ((old.get("pens") or {}).get(c) or {}).get("tool")
        if t and (t != "manual" or design.get("pen_mode") != "auto"):
            p["tool"] = t
        elif design.get("pen_mode") == "auto":
            p["tool"] = "auto"
    with open(dp, "w") as f:
        json.dump(design, f, indent=2)
        f.write("\n")
    return name + ".svg", r


def load_card(svg_name):
    p = design_store.beside(svg_name, ".card.json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p))
    d.pop("_note", None)
    try:   # auto-swap picked on the design page instead of here: show it on the card too
        dj = json.load(open(p[:-len(".card.json")] + ".design.json"))
        if dj.get("pen_mode") == "auto" and d.get("pens", "multi") == "multi":
            d["pens"] = "auto"
    except (OSError, ValueError):
        pass
    return clean_card(d)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--preset", default="tree", help="tree / snowman / blank, or a .card.json file")
    ap.add_argument("--name", help="save as art/<name>.svg (+ .card.json, .design.json); else print the SVG")
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    A, aw, ah = area()
    card = json.load(open(a.preset)) if a.preset.endswith(".json") else presets(aw, ah)[a.preset]["card"]
    if a.name:
        svg, r = save(card, a.name, a.overwrite)
        print(f"Saved art/{svg}: {r['strokes']} lines, {r['length_mm'] / 1000:.2f} m, pens: "
              + ", ".join(HEX_NAME.get(c, c) for c in r["colours"]))
    else:
        r = render(card, aw, ah)
        sys.stdout.write(to_svg(r))
    for w in r["warnings"]:
        print("note:", w, file=sys.stderr)


if __name__ == "__main__":
    main()
