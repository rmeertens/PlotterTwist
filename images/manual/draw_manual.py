#!/usr/bin/env python3
"""Draw the flat-pack style build manual pictures (images/manual/*.svg) used in README.md.

Plain line drawings, black on white, no words where a picture will do. Standard library only.

    python3 draw_manual.py            writes the SVGs next to this script
    python3 draw_manual.py OUT_DIR    writes them somewhere else
"""
import math
import os
import sys

FONT = "Verdana, 'DejaVu Sans', Arial, sans-serif"
INK = "#111"
G1 = "#ececec"   # light grey (side faces)
G2 = "#cfcfcf"   # mid grey (right faces)
G3 = "#9a9a9a"   # dark grey (paint, holes)
W, H = 640, 420


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Svg:
    def __init__(self, w=W, h=H):
        self.w, self.h, self.el = w, h, []

    # ---------- basic shapes ----------
    def add(self, s):
        self.el.append(s)

    def poly(self, pts, fill="#fff", sw=2.2, close=True, dash=None, stroke=INK):
        d = " ".join(f"{f(x)},{f(y)}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        da = f' stroke-dasharray="{dash}"' if dash else ""
        fl = fill if close else "none"
        self.add(f'<{tag} points="{d}" fill="{fl}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{da}/>')

    def line(self, x1, y1, x2, y2, sw=2.2, dash=None, stroke=INK):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{da}/>')

    def rect(self, x, y, w, h, fill="#fff", sw=2.2, rx=0, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"{da}/>')

    def circle(self, cx, cy, r, fill="#fff", sw=2.2, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"{da}/>')

    def ellipse(self, cx, cy, rx, ry, fill="#fff", sw=2.2):
        self.add(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>')

    def path(self, d, fill="none", sw=2.2, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{da}/>')

    def text(self, x, y, s, size=16, weight="normal", anchor="middle", fill=INK, italic=False):
        st = ' font-style="italic"' if italic else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(f'<text x="{f(x)}" y="{f(y)}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}"{st}>{s}</text>')

    # ---------- manual furniture ----------
    def step(self, n):
        self.text(18, 58, str(n), size=56, weight="bold", anchor="start")

    def arrow(self, x1, y1, x2, y2, sw=3.2, head=13):
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * 0.8 * math.cos(a), y2 - head * 0.8 * math.sin(a)
        self.line(x1, y1, bx, by, sw=sw)
        self._head(x2, y2, a, head)

    def curved(self, x1, y1, cx, cy, x2, y2, sw=3.2, head=13):
        a = math.atan2(y2 - cy, x2 - cx)
        bx, by = x2 - head * 0.8 * math.cos(a), y2 - head * 0.8 * math.sin(a)
        self.path(f"M{f(x1)},{f(y1)} Q{f(cx)},{f(cy)} {f(bx)},{f(by)}", sw=sw)
        self._head(x2, y2, a, head)

    def _head(self, x, y, a, h):
        p1 = (x, y)
        p2 = (x - h * math.cos(a) + h * 0.5 * math.sin(a), y - h * math.sin(a) - h * 0.5 * math.cos(a))
        p3 = (x - h * math.cos(a) - h * 0.5 * math.sin(a), y - h * math.sin(a) + h * 0.5 * math.cos(a))
        self.poly([p1, p2, p3], fill=INK, sw=1)

    def rotate_arrow(self, cx, cy, r, a0=200, a1=-20, sw=3):
        """Circular 'turn the screw' arrow, angles in degrees (screen, clockwise positive)."""
        pts = []
        n = 14
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.poly(pts[:-1], close=False, sw=sw)
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        self._head(x2, y2, math.atan2(y2 - y1, x2 - x1), 11)

    def check(self, x, y, ok=True, size=34):
        """✓ / ✗ in a box, top-left corner at x, y."""
        self.rect(x, y, size, size, sw=2.4)
        if ok:
            self.poly([(x + size * .2, y + size * .52), (x + size * .42, y + size * .74), (x + size * .82, y + size * .24)], close=False, sw=4)
        else:
            self.line(x + size * .22, y + size * .22, x + size * .78, y + size * .78, sw=4)
            self.line(x + size * .78, y + size * .22, x + size * .22, y + size * .78, sw=4)

    def bang(self, x, y, r=16):
        """The '!' warning circle."""
        self.circle(x, y, r, fill=INK, sw=1)
        self.text(x, y + r * 0.42, "!", size=r * 1.3, weight="bold", fill="#fff")

    def qty(self, x, y, n, size=18):
        self.text(x, y, f"{n}×" if isinstance(n, int) else n, size=size, weight="bold")

    def callout(self, cx, cy, r, tx, ty):
        """Zoom circle at (cx, cy) with a thin line to the detail it magnifies at (tx, ty)."""
        a = math.atan2(ty - cy, tx - cx)
        self.line(cx + r * math.cos(a), cy + r * math.sin(a), tx, ty, sw=1.6)
        self.circle(tx, ty, 6, fill="none", sw=1.6)
        self.circle(cx, cy, r, fill="#fff", sw=2.6)

    def divider(self, x1, y1, x2, y2):
        self.line(x1, y1, x2, y2, sw=1.4, dash="6 5")

    def person(self, x, y, s=1.0):
        self.circle(x, y, 9 * s, sw=2.2)
        self.path(f"M{f(x-14*s)},{f(y+40*s)} L{f(x-12*s)},{f(y+20*s)} Q{f(x)},{f(y+10*s)} {f(x+12*s)},{f(y+20*s)} L{f(x+14*s)},{f(y+40*s)}", fill="#fff")

    # ---------- isometric ----------
    def iso(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def P(self, x, y, z):
        return (self.ox + (x - y) * 0.866 * self.s, self.oy + (x + y) * 0.5 * self.s - z * self.s)

    def box(self, x, y, z, dx, dy, dz, top="#fff", left=G1, right=G2, sw=2.2, dash=None):
        P = self.P
        self.poly([P(x, y + dy, z), P(x + dx, y + dy, z), P(x + dx, y + dy, z + dz), P(x, y + dy, z + dz)], fill=left, sw=sw, dash=dash)
        self.poly([P(x + dx, y, z), P(x + dx, y + dy, z), P(x + dx, y + dy, z + dz), P(x + dx, y, z + dz)], fill=right, sw=sw, dash=dash)
        self.poly([P(x, y, z + dz), P(x + dx, y, z + dz), P(x + dx, y + dy, z + dz), P(x, y + dy, z + dz)], fill=top, sw=sw, dash=dash)

    def quad(self, pts3, fill="#fff", sw=2.2, dash=None):
        self.poly([self.P(*p) for p in pts3], fill=fill, sw=sw, dash=dash)

    def cyl(self, x, y, z, r, h, fill="#fff", side=G1, sw=2.2):
        """Vertical cylinder standing at (x, y, z)."""
        bx, by = self.P(x, y, z)
        tx, ty = self.P(x, y, z + h)
        rx, ry = 1.2247 * r * self.s, 0.7071 * r * self.s
        self.path(f"M{f(bx-rx)},{f(by)} A{f(rx)},{f(ry)} 0 0 0 {f(bx+rx)},{f(by)} L{f(tx+rx)},{f(ty)} L{f(tx-rx)},{f(ty)} Z", fill=side, sw=sw)
        self.ellipse(tx, ty, rx, ry, fill=fill, sw=sw)

    def write(self, path):
        body = "\n".join(self.el)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">\n'
               f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>\n{body}\n</svg>\n')
        open(path, "w").write(svg)


# ---------------------------------------------------------------- shared objects

def screw(s, x, y, length=30, head=10, set_screw=False, sw=2):
    """Screw seen from the side, pointing down, top of the head at (x, y)."""
    if set_screw:
        s.rect(x - 5, y, 10, length, fill="#fff", sw=sw)
        s.line(x - 3, y + 2, x + 3, y + 2, sw=1.6)
        for i in range(3, int(length), 3):
            s.line(x - 5, y + i, x + 5, y + i + 1.5, sw=1)
        return
    s.rect(x - head / 2 - 2, y, head + 4, head * 0.75, fill=G2, sw=sw, rx=2)
    s.rect(x - 4, y + head * 0.75, 8, length, fill="#fff", sw=sw)
    for i in range(int(head * 0.75) + 3, int(head * 0.75 + length), 3):
        s.line(x - 4, y + i, x + 4, y + i + 1.5, sw=1)


def nut(s, x, y, r=9, sw=2):
    pts = [(x + r * math.cos(math.radians(30 + 60 * i)), y + r * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    s.poly(pts, fill=G2, sw=sw)
    s.circle(x, y, r * 0.5, fill="#fff", sw=1.6)


def magnet(s, x, y, r=10, t=4, sw=2):
    s.path(f"M{f(x-r)},{f(y)} A{f(r)},{f(r*0.35)} 0 0 0 {f(x+r)},{f(y)} L{f(x+r)},{f(y-t)} L{f(x-r)},{f(y-t)} Z", fill=G3, sw=sw)
    s.ellipse(x, y - t, r, r * 0.35, fill=G2, sw=sw)


def hex_key(s, x, y, size=1.0, label=None):
    k = size
    s.poly([(x, y), (x, y + 70 * k), (x + 26 * k, y + 70 * k)], close=False, sw=6 * k)
    s.poly([(x, y), (x, y + 70 * k), (x + 26 * k, y + 70 * k)], close=False, sw=3.2 * k, stroke="#fff")
    if label:
        s.text(x + 14 * k, y - 8, label, size=14, weight="bold")


def ender_frame(s, size=220, h=300, bed_z=150, show_bed=True, bed_fill="#fff"):
    """Simple Ender 5 cube frame: 4 posts, top rails, bed. Origin front-left-bottom = (0, 0, 0) at back."""
    e = 14
    L = size + 2 * e
    s.box(0, 0, 0, e, e, h)              # back-left post
    s.box(L - e, 0, 0, e, e, h)          # back-right post
    s.box(0, 0, h - e, L, e, e)          # back top rail
    s.box(0, 0, h - e, e, L, e)          # left top rail
    if show_bed:
        s.box(e + 6, e + 6, bed_z, size - 12, size - 12, 6, top=bed_fill)
    s.box(L - e, 0, h - e, e, L, e)      # right top rail
    s.box(0, L - e, 0, e, e, h)          # front-left post
    s.box(L - e, L - e, 0, e, e, h)      # front-right post
    s.box(0, L - e, h - e, L, e, e)      # front top rail


# ---------------------------------------------------------------- pages

def cover(d):
    s = Svg(640, 600)
    s.text(320, 62, "PLOTTERTWIST", size=58, weight="bold")
    s.text(320, 94, "Ender 5 → painting & pen-plotting machine", size=17)
    s.iso(320, 330, 0.95)
    ender_frame(s, size=200, h=230, bed_z=70)
    # card on the bed
    s.box(70, 60, 76, 120, 90, 1.5, top="#fff")
    # little tree on the card
    tx, ty = s.P(130, 105, 78)
    s.poly([(tx, ty - 40), (tx - 22, ty + 2), (tx + 22, ty + 2)], fill=G1, sw=2)
    s.line(tx, ty + 2, tx, ty + 10, sw=3)
    # gantry + head with brush
    s.box(14, 105, 200, 200, 14, 14)
    s.box(105, 100, 160, 30, 26, 40)
    s.cyl(120, 126, 95, 3, 65, fill="#fff")
    bx, by = s.P(120, 126, 95)
    s.path(f"M{f(bx-5)},{f(by-6)} Q{f(bx)},{f(by+16)} {f(bx+5)},{f(by-6)} Z", fill=INK, sw=1)
    s.line(30, 556, 610, 556, sw=1.4)
    s.person(52, 562, 0.6)
    s.qty(80, 588, 1, size=15)
    s.text(610, 584, "Designed by Roland · printed on a CORE One+", size=13, anchor="end")
    s.write(os.path.join(d, "00_cover.svg"))


def tools(d):
    s = Svg(640, 260)
    s.text(320, 34, "You need", size=20, weight="bold")
    for i, (sz, lab) in enumerate([(0.7, "1.3"), (0.75, "1.5"), (0.9, "2.5"), (1.05, "4")]):
        hex_key(s, 40 + i * 62, 80, sz, lab)
    s.text(140, 200, "hex keys (mm)", size=13)
    # superglue
    s.rect(300, 90, 34, 70, fill=G1, rx=6)
    s.poly([(306, 90), (317, 62), (328, 90)], fill=G2)
    s.line(317, 62, 317, 50, sw=3)
    s.text(317, 200, "superglue", size=13)
    # printer
    s.rect(390, 60, 90, 100, fill="#fff")
    s.rect(400, 120, 70, 8, fill=G2)
    s.rect(425, 70, 20, 16, fill=G1)
    s.line(435, 86, 435, 112, sw=2)
    s.text(435, 200, "3D printer", size=13)
    # laptop
    s.rect(520, 76, 80, 56, fill=G1, rx=4)
    s.poly([(508, 132), (612, 132), (620, 146), (500, 146)], fill=G2)
    s.text(560, 200, "computer", size=13)
    # no hammer
    s.divider(20, 220, 620, 220)
    s.rect(270, 230, 46, 10, fill=G2)
    s.rect(290, 226, 6, 30, fill=G1)
    s.check(330, 224, ok=False, size=28)
    s.write(os.path.join(d, "01_tools.svg"))


def parts(d):
    s = Svg(640, 470)
    s.text(320, 32, "Printed parts", size=20, weight="bold")

    def cell(cx, cy, label, n, draw):
        draw(cx, cy)
        s.text(cx, cy + 62, label, size=15, weight="bold")
        s.qty(cx, cy + 82, n, size=14)

    def plate(cx, cy, dx, dy, dz, extra=None):
        s.iso(cx - (dx - dy) * 0.866 * 0.33 / 2, cy - 20, 0.33)
        s.box(0, 0, 0, dx, dy, dz)
        if extra:
            extra()

    # row 1: fixture
    cell(70, 90, "01", 1, lambda cx, cy: plate(cx, cy, 235, 220, 8))

    def card_mod(cx, cy):
        plate(cx, cy, 229, 164, 8)
        s.quad([(9, 7, 8), (220, 7, 8), (220, 157, 8), (9, 157, 8)], fill=G1, sw=1.6)
    cell(190, 90, "02", 1, card_mod)

    def frame(cx, cy):
        plate(cx, cy, 227, 169, 5)
        s.quad([(12, 14, 5), (215, 14, 5), (215, 155, 5), (12, 155, 5)], fill="#fff", sw=1.6)
    cell(310, 90, "03", 1, frame)

    def palette(cx, cy):
        s.iso(cx - 70, cy - 30, 0.42)
        s.box(0, 0, 0, 229, 48, 6)
        s.box(0, 0, 6, 229, 48, 8, top="#fff")
        for i in range(6):
            s.quad([(14 + i * 34, 8, 14), (44 + i * 34, 8, 14), (44 + i * 34, 30, 14), (14 + i * 34, 30, 14)], fill=G1, sw=1.4)
    cell(450, 90, "04b + 04c", 1, palette)

    def clip(cx, cy):
        x, y = cx - 22, cy - 34
        s.path(f"M{x},{y} h44 v14 h-30 v26 h30 v14 h-44 Z", fill=G1)
    cell(580, 90, "05", 4, clip)

    s.divider(20, 200, 620, 200)

    # row 2: head
    def dock(cx, cy):
        s.rect(cx - 26, cy - 36, 52, 66, fill=G1)
        for dx, dy in [(-14, -22), (14, -22), (-14, 14), (14, 14)]:
            s.circle(cx + dx, cy + dy, 6, fill=G3, sw=1.6)
        s.circle(cx, cy - 4, 5, fill="#fff", sw=1.6)
        s.circle(cx, cy + 26, 4, fill="#fff", sw=1.6)
    cell(90, 268, "06b", 1, dock)

    def cart(cx, cy):
        s.rect(cx - 26, cy - 40, 30, 70, fill=G1)
        s.rect(cx + 4, cy - 34, 22, 58, fill="#fff")
        s.line(cx + 10, cy - 34, cx + 10, cy + 24, sw=1.4)
        s.line(cx + 20, cy - 34, cx + 20, cy + 24, sw=1.4)
    cell(230, 268, "07", "1× per tool", cart)

    def plunger(cx, cy):
        s.rect(cx - 12, cy - 42, 24, 12, fill=G2)
        s.rect(cx - 8, cy - 30, 16, 62, fill="#fff")
        s.line(cx, cy - 30, cx, cy + 32, sw=1.4)
        s.text(cx, cy - 33, "7", size=9, weight="bold")
    cell(370, 268, "08 / 10", "1× per tool", plunger)

    # optional box
    s.rect(450, 214, 176, 176, fill="none", sw=1.6, dash="7 5")
    s.text(538, 236, "optional: tool changer", size=12, italic=True)

    def swap(cx, cy):
        s.rect(cx - 22, cy - 34, 44, 60, fill=G1)
        s.rect(cx - 14, cy - 20, 28, 30, fill="#fff")
        s.rect(cx - 8, cy - 48, 16, 14, fill=G2)
    cell(497, 288, "19e+18d", "1× per pen", swap)

    def station(cx, cy):
        s.rect(cx - 34, cy - 14, 68, 30, fill=G1)
        for i in range(4):
            s.rect(cx - 30 + i * 16, cy - 8, 10, 14, fill="#fff", sw=1.4)
    cell(585, 288, "22d", 1, station)

    s.text(320, 452, "Files: prints/<number>_*.stl  ·  full list in section 3", size=13, italic=True)
    s.write(os.path.join(d, "02_parts.svg"))


def hardware(d):
    s = Svg(640, 330)
    s.text(320, 32, "Hardware", size=20, weight="bold")
    # magnets
    magnet(s, 60, 110, r=9, t=3)
    s.text(60, 150, "6 × 2", size=13)
    s.qty(60, 172, 44, size=16)
    magnet(s, 150, 112, r=17, t=5)
    s.text(150, 150, "12 × 3", size=13)
    s.qty(150, 172, "4 + 4 per tool", size=14)
    # screws
    screw(s, 235, 70, length=40)
    s.text(235, 150, "M3 × 10", size=13)
    s.qty(235, 172, 3, size=16)
    screw(s, 320, 84, length=16, set_screw=True)
    nut(s, 345, 92)
    s.text(332, 150, "set screw + nut", size=12)
    s.qty(332, 172, "2× per plunger", size=14)
    screw(s, 440, 60, length=56, head=14)
    nut(s, 470, 100, r=12)
    s.text(452, 150, "M5 × 20 + nut", size=13)
    s.qty(452, 172, "4× (optional)", size=14)
    # jars / sticker
    s.rect(550, 72, 50, 52, fill=G1, rx=6)
    s.rect(546, 64, 58, 10, fill=G2, rx=3)
    s.text(575, 150, "paint", size=13)
    s.divider(20, 196, 620, 196)
    s.text(620, 214, "optional, per spring pen", size=13, italic=True, anchor="end")
    # pins, bearings, springs
    for i in range(2):
        s.rect(120 + i * 14, 236, 5, 70, fill=G2, sw=1.6)
    s.text(132, 322, "pin 3 × 50", size=12)
    for qx in (132, 241, 334):
        s.qty(qx, 230, 2, size=14)
    for i in range(2):
        s.rect(220 + i * 26, 260, 16, 22, fill=G1, sw=1.8)
        s.ellipse(228 + i * 26, 260, 8, 3, fill="#fff", sw=1.4)
    s.text(241, 322, "LM3UU", size=12)
    for i in range(2):
        x = 320 + i * 28
        s.path(" ".join(f"{'M' if k == 0 else 'L'}{x + (8 if k % 2 else -8)},{240 + k * 6}" for k in range(11)), sw=1.8)
    s.text(334, 322, "spring 5.5 × 17.5", size=12)
    screw(s, 440, 240, length=24, head=8)
    nut(s, 462, 262, r=7)
    s.text(452, 322, "M3 + nut", size=12)
    s.qty(452, 230, 8, size=14)
    s.write(os.path.join(d, "03_hardware.svg"))


def s01_print(d):
    s = Svg()
    s.step(1)
    # three panels: base plate flat (no skirt), clip on its side, dock on its back
    s.divider(213, 40, 213, 400)
    s.divider(426, 40, 426, 400)
    # panel 1
    s.rect(30, 290, 170, 16, fill=G2)            # bed
    s.rect(38, 276, 154, 14, fill=G1)            # plate
    s.text(115, 340, "01", size=18, weight="bold")
    s.text(115, 362, "flat · skirt off", size=13)
    s.rect(24, 270, 182, 28, fill="none", sw=1.6, dash="4 4")
    s.check(170, 210, ok=False, size=26)
    s.text(135, 230, "skirt", size=12)
    # panel 2: clip on its side
    s.rect(243, 290, 170, 16, fill=G2)
    x, y = 288, 210
    s.path(f"M{x},{y+80} v-80 h80 v18 h-60 v44 h60 v18 Z", fill=G1)
    s.arrow(380, 200, 380, 285, sw=2)
    s.text(395, 245, "Z", size=13, anchor="start")
    s.text(328, 340, "05", size=18, weight="bold")
    s.text(328, 362, "on its side · PETG", size=13)
    # panel 3: dock on its back
    s.rect(456, 290, 170, 16, fill=G2)
    s.rect(486, 266, 110, 24, fill=G1)
    for cx in (510, 572):
        s.poly([(cx - 9, 266), (cx, 248), (cx + 9, 266)], fill="#fff")
    s.text(541, 284, "BACK", size=10, weight="bold")
    s.arrow(541, 236, 541, 200, sw=2)
    s.text(541, 192, "cones up", size=12)
    s.text(541, 340, "06b", size=18, weight="bold")
    s.text(541, 362, "on its back · no supports", size=13)
    s.text(320, 404, "0.2 mm layers · 4+ walls · 15–20 % infill", size=13, italic=True)
    s.write(os.path.join(d, "s01_print.svg"))


def s02_magnets(d):
    s = Svg()
    s.step(2)
    s.divider(320, 30, 320, 400)

    def part(x, y):
        s.rect(x, y, 200, 40, fill=G1)
        s.rect(x + 80, y, 40, 14, fill="#fff", sw=1.6)  # pocket

    # wrong: flipped magnet pushes part out
    s.check(40, 80, ok=False)
    part(70, 300)
    s.rect(150, 286, 40, 14, fill=G3)
    s.text(170, 297, "N", size=11, weight="bold", fill="#fff")
    s.rect(70, 200, 200, 40, fill=G1)
    s.rect(150, 240, 40, 14, fill=G3)
    s.text(170, 251, "N", size=11, weight="bold", fill="#fff")
    s.arrow(250, 270, 250, 210)
    s.arrow(90, 270, 90, 210)
    # right: let it snap, then glue
    s.check(360, 80, ok=True)
    part(400, 300)
    s.rect(480, 286, 40, 14, fill=G3)
    s.text(500, 297, "N", size=11, weight="bold", fill="#fff")
    s.rect(480, 272, 40, 14, fill=G3)
    s.text(500, 283, "S", size=11, weight="bold", fill="#fff")
    s.text(500, 236, "click", size=14, italic=True)
    # glue bottle
    s.rect(560, 150, 26, 50, fill=G1, rx=5)
    s.poly([(564, 200), (573, 222), (582, 200)], fill=G2)
    s.path("M573,232 q-6,10 0,14 q6,-4 0,-14 Z", fill=INK, sw=1)
    s.text(480, 392, "glue one, let the second snap onto it, then glue it", size=12, italic=True)
    s.write(os.path.join(d, "s02_magnets.svg"))


def s03_firmware(d):
    s = Svg()
    s.step(3)
    # laptop
    s.rect(80, 150, 150, 100, fill=G1, rx=6)
    s.rect(92, 162, 126, 76, fill="#fff", sw=1.6)
    s.text(155, 196, ".hex", size=18, weight="bold")
    s.text(155, 222, "avrdude", size=12)
    s.poly([(60, 250), (250, 250), (264, 272), (46, 272)], fill=G2)
    # cable
    s.path("M250,262 C330,262 330,210 420,210", sw=3)
    # printer control box
    s.rect(420, 150, 150, 110, fill=G1, rx=4)
    s.rect(436, 166, 64, 40, fill="#fff", sw=1.6)
    s.text(468, 192, "1284p", size=11)
    s.circle(540, 186, 10, fill="#fff")
    s.text(495, 300, "firmware/TH3DUF_R2_ender5_xmin-25.hex", size=12, italic=True)
    s.bang(95, 330)
    s.text(122, 336, "M503 first: save the reply", size=14, anchor="start")
    s.text(122, 360, "Z800? → build from the source zip", size=13, anchor="start", italic=True)
    s.write(os.path.join(d, "s03_firmware.svg"))


def carriage_plate(s, x, y, w=180, h=128, standoffs=True):
    """Ender 5 X-carriage seen from the front: plate, 3 wheels, 2 hex standoffs, upper shroud hole."""
    s.rect(x, y, w, h, fill=G1, rx=6)
    for cx, cy in [(x + 50, y + 22), (x + w - 50, y + 22), (x + 40, y + h - 26)]:
        s.circle(cx, cy, 13, fill=G2)
        s.circle(cx, cy, 4, fill="#fff", sw=1.4)
    if standoffs:
        for cx in (x + w / 2 - 14, x + w / 2 + 14):
            pts = [(cx + 6 * math.cos(math.radians(60 * i)), y + 70 + 6 * math.sin(math.radians(60 * i))) for i in range(6)]
            s.poly(pts, fill=INK, sw=1)
    s.circle(x + w / 2 - 18, y + 44, 3.5, fill="#fff", sw=1.4)


def s04_hotend(d):
    s = Svg()
    s.step(4)
    carriage_plate(s, 120, 110)
    # hotend + shroud pulled off to the right
    s.rect(380, 150, 90, 100, fill="#fff", rx=8, dash="7 5")
    s.circle(425, 190, 26, fill=G1, sw=1.8, dash="6 4")
    s.rect(415, 250, 20, 34, fill=G2, dash="5 4")
    s.poly([(415, 284), (425, 300), (435, 284)], fill=G2, dash="4 3")
    s.arrow(310, 200, 372, 200)
    # 4 screws out
    for i in range(4):
        screw(s, 520 + i * 26, 120, length=26, head=9)
    s.qty(559, 186, 4)
    s.rotate_arrow(196, 180, 26, 210, -40)
    # thermistor note
    s.bang(70, 352)
    s.text(96, 348, "Not flashed (step 3)? Keep the thermistor plugged in", size=13, anchor="start")
    s.text(96, 368, "or Marlin stops with MINTEMP.", size=13, anchor="start")
    s.write(os.path.join(d, "s04_hotend_off.svg"))


def s05_dock(d):
    s = Svg()
    s.step(5)
    carriage_plate(s, 90, 120)
    # dock (front view) offset to the right, arrow to the plate
    x, y = 340, 130
    s.path(f"M{x},{y} h96 v127 h-74 v-58 h-22 Z", fill="#fff")   # open notch bottom-left clears the eccentric bolt
    for dx, dy in [(70, 22), (30, 22), (74, 64), (52, 104)]:
        s.circle(x + dx, y + dy, 10, fill=G3, sw=1.6)
    for dx, dy in [(48, 46), (48, 84)]:
        s.circle(x + dx, y + dy, 6, fill="#fff", sw=1.6)
    s.text(x + 58, y + 120, "FRONT", size=11, weight="bold")
    s.arrow(330, 190, 280, 190)
    s.text(388, 120, "06b", size=16, weight="bold")
    # screws + key
    screw(s, 500, 136, length=30, head=10)
    screw(s, 528, 136, length=30, head=10)
    screw(s, 556, 136, length=30, head=10)
    s.qty(528, 210, 3)
    s.text(528, 230, "M3 × 10", size=13)
    hex_key(s, 590, 140, 0.8, "2.5")
    s.callout(150, 330, 48, 180, 190)
    s.rect(122, 316, 56, 30, fill=G1, sw=1.8)
    s.poly([(150 + 9 * math.cos(math.radians(60 * i)), 331 + 9 * math.sin(math.radians(60 * i))) for i in range(6)], fill=INK, sw=1)
    s.text(240, 326, "hex sockets slip over", size=13, anchor="start")
    s.text(240, 346, "the two hex standoffs", size=13, anchor="start")
    s.write(os.path.join(d, "s05_dock.svg"))


def s06_clips(d):
    s = Svg()
    s.step(6)
    s.iso(300, 120, 0.95)
    # bed (alu + glass)
    s.box(0, 0, 0, 235, 235, 8, top=G1)
    # base plate
    s.box(0, 0, 8, 235, 220, 4.5, top="#fff")
    # clips at y 75 and 145 on both sides
    for yy in (75, 145):
        s.box(-10, yy, -6, 14, 22, 24, top=G2)
    for yy in (75, 145):
        s.box(231, yy, -6, 14, 22, 24, top=G2)
    s.qty(105, 300, 4)
    # zoom: clip section
    s.callout(540, 300, 72, 395, 225)
    x, y = 510, 262
    s.rect(x + 8, y + 20, 62, 14, fill=G2, sw=1.6)          # bed
    s.rect(x + 8, y + 10, 62, 10, fill="#fff", sw=1.6)       # plate
    s.path(f"M{x+34},{y+2} h-30 v44 h30 v-10 h-20 v-24 h20 Z", fill=G1)
    s.text(540, 394, "PETG", size=13, weight="bold")
    s.text(160, 395, "edges flush with the bed · back edge to the same stop every time", size=12, italic=True)
    s.write(os.path.join(d, "s06_clips.svg"))


def s07_modules(d):
    s = Svg()
    s.step(7)
    s.iso(300, 150, 0.95)
    s.box(0, 0, 0, 235, 220, 4.5, top="#fff")
    # recesses
    s.quad([(3, 4, 4.5), (232, 4, 4.5), (232, 165, 4.5), (3, 165, 4.5)], fill=G1, sw=1.6)
    s.quad([(3, 170, 4.5), (232, 170, 4.5), (232, 217.5, 4.5), (3, 217.5, 4.5)], fill=G1, sw=1.6)
    # card module hovering (back)
    s.box(3, 4, 70, 229, 161, 6, top="#fff", sw=2, dash="7 4")
    s.quad([(12, 11, 76), (222, 11, 76), (222, 157, 76), (12, 157, 76)], fill=G1, sw=1.4, dash="6 4")
    # palette module hovering (front)
    s.box(3, 170, 36, 229, 47.5, 6, top="#fff", sw=2, dash="7 4")
    ax, ay = s.P(232, 60, 66)
    bx, by = s.P(232, 60, 12)
    s.arrow(ax, ay, bx, by)
    ax, ay = s.P(3, 194, 32)
    bx, by = s.P(3, 194, 8)
    s.arrow(ax, ay, bx, by)
    s.text(*s.P(150, 4, 96), "02", size=16, weight="bold")
    s.text(*s.P(-30, 250, 40), "04b", size=16, weight="bold")
    s.text(520, 360, "click", size=15, italic=True)
    s.write(os.path.join(d, "s07_modules.svg"))


def s08_card(d):
    s = Svg()
    s.step(8)
    s.iso(300, 160, 0.95)
    s.box(0, 0, 0, 229, 164, 6, top="#fff")
    s.quad([(9, 7, 6), (220, 7, 6), (220, 157, 6), (9, 157, 6)], fill=G1, sw=1.6)
    # card dropping in
    s.quad([(9, 7, 40), (220, 7, 40), (220, 157, 40), (9, 157, 40)], fill="#fff", sw=2.2)
    s.text(*s.P(115, 82, 40), "A5", size=18, weight="bold")
    # frame hovering higher
    pts_o = [(0, 0, 96), (227, 0, 96), (227, 169, 96), (0, 169, 96)]
    pts_i = [(12, 14, 96), (215, 14, 96), (215, 155, 96), (12, 155, 96)]
    s.quad(pts_o, fill=G2, sw=2, dash="7 4")
    s.quad(pts_i, fill="#fff", sw=1.8, dash="6 4")
    ax, ay = s.P(-10, 140, 88)
    bx, by = s.P(-10, 140, 14)
    s.arrow(ax, ay, bx, by)
    s.text(*s.P(115, -18, 98), "tab → back", size=12, italic=True)
    s.text(520, 368, "03", size=16, weight="bold")
    s.check(40, 330, ok=True, size=26)
    s.text(76, 350, "landscape", size=13, anchor="start")
    s.write(os.path.join(d, "s08_card.svg"))


def s09_plunger(d):
    s = Svg()
    s.step(9)
    cx = 200
    # plunger: collar + hex rod
    s.rect(cx - 26, 80, 52, 26, fill=G2)
    s.text(cx, 98, "7", size=13, weight="bold")
    s.rect(cx - 16, 106, 32, 170, fill="#fff")
    s.line(cx, 106, cx, 276, sw=1.4)
    # nut into collar from the side, set screw from the front
    nut(s, cx + 70, 93, r=9)
    s.arrow(cx + 56, 93, cx + 30, 93, sw=2.4)
    screw(s, cx - 70, 62, length=14, set_screw=True)
    s.curved(cx - 56, 80, cx - 40, 92, cx - 28, 92, sw=2.4)
    # bottom nut slides up from below, bottom set screw from the front corner
    nut(s, cx + 6, 330, r=8)
    s.arrow(cx + 6, 316, cx + 6, 284, sw=2.4)
    screw(s, cx - 70, 250, length=12, set_screw=True)
    s.arrow(cx - 58, 262, cx - 22, 262, sw=2.4)
    hex_key(s, 40, 260, 0.6, "1.5")
    # brush going in from the top
    bx = 450
    s.rect(bx - 5, 60, 10, 220, fill=G1)
    s.rect(bx - 7, 280, 14, 22, fill=G2)
    s.path(f"M{bx-7},{302} Q{bx},{350} {bx+7},{302} Z", fill=INK, sw=1)
    s.curved(bx - 18, 120, 330, 40, cx + 2, 70, sw=2.6)
    # stick-out dimension
    s.line(520, 276, 520, 346, sw=1.6)
    s.line(512, 276, 528, 276, sw=1.6)
    s.line(512, 346, 528, 346, sw=1.6)
    s.text(535, 316, "≥ 45 mm", size=14, anchor="start", weight="bold")
    s.text(535, 336, "(jars)", size=12, anchor="start", italic=True)
    s.text(320, 398, "width is engraved on the collar · pick the plunger that matches", size=12, italic=True)
    s.write(os.path.join(d, "s09_plunger.svg"))


def s10_cartridge(d):
    s = Svg()
    s.step(10)
    # dock on the carriage (side view): plate | dock with cones
    s.rect(80, 90, 14, 200, fill=G2)                 # carriage plate
    s.rect(94, 110, 30, 140, fill=G1)                # dock
    for y in (150, 210):
        s.poly([(124, y - 8), (138, y), (124, y + 8)], fill="#fff")
    for y in (130, 230):
        s.rect(118, y - 9, 6, 18, fill=G3, sw=1.4)
    # cartridge coming in from the right
    x = 260
    s.rect(x, 104, 26, 150, fill=G1, dash="7 4")
    s.rect(x + 26, 120, 48, 120, fill="#fff", dash="7 4")
    s.rect(x + 40, 96, 20, 24, fill=G2)              # plunger collar
    s.line(x + 50, 120, x + 50, 300, sw=6)           # brush
    s.path(f"M{x+45},{300} Q{x+50},{334} {x+55},{300} Z", fill=INK, sw=1)
    for y in (130, 230):
        s.rect(x, y - 9, 6, 18, fill=G3, sw=1.4)
    s.arrow(250, 180, 150, 180)
    s.text(205, 160, "click", size=15, italic=True)
    s.text(x + 50, 360, "07 + 08", size=16, weight="bold")
    # plunger floats: up arrow
    s.arrow(x + 100, 230, x + 100, 160, sw=2.4)
    s.text(x + 112, 200, "floats", size=13, anchor="start", italic=True)
    s.bang(440, 340)
    s.text(466, 346, "homing? take it OFF", size=13, anchor="start", weight="bold")
    s.write(os.path.join(d, "s10_cartridge.svg"))


def s11_spring_pen(d):
    s = Svg()
    s.step(11)
    s.text(470, 50, "optional · per pen", size=13, italic=True)
    # frame (front view): back plate, top arms, shelf
    fx, fy = 150, 90
    s.rect(fx, fy, 160, 240, fill=G1)
    s.rect(fx + 10, fy, 140, 26, fill="#fff")            # arms
    s.rect(fx + 10, fy + 214, 140, 26, fill="#fff")      # shelf
    s.text(fx + 80, fy + 20, "19e", size=13, weight="bold")
    # carriage + bearings sliding in from the front (below/right)
    cx, cy = 420, 200
    s.rect(cx, cy, 110, 86, fill="#fff", dash="7 4")
    for bx in (cx + 14, cx + 80):
        s.rect(bx, cy + 30, 16, 30, fill=G2, sw=1.6)
    s.circle(cx + 55, cy + 43, 15, fill=G1, sw=1.6)
    s.text(cx + 55, cy + 106, "18d", size=13, weight="bold")
    s.curved(cx - 6, cy + 40, 360, 270, fx + 125, fy + 160, sw=2.6)
    # springs on top of the carriage
    for k, x in enumerate((cx + 22, cx + 88)):
        s.path(" ".join(f"{'M' if i == 0 else 'L'}{x + (6 if i % 2 else -6)},{cy - 40 + i * 4}" for i in range(10)), sw=1.6)
    # pins from the top
    for x in (fx + 38, fx + 122):
        s.rect(x - 3, 30, 6, 52, fill=G2, sw=1.6)
        s.arrow(x, 30 + 58, x, 30 + 82, sw=2.2, head=10)
    # pen from the top
    s.rect(fx + 74, 20, 12, 60, fill="#fff")
    s.text(560, 110, "3 × 50 pins", size=12)
    s.text(560, 128, "LM3UU · springs", size=12)
    s.bang(70, 380)
    s.text(96, 386, "bearing screws: only until they touch", size=13, anchor="start")
    s.write(os.path.join(d, "s11_spring_pen.svg"))


def s12_station(d):
    s = Svg()
    s.step(12)
    s.text(470, 50, "optional", size=13, italic=True)
    # front extrusion (end view slot hint) as a long bar
    s.iso(130, 170, 1.45)
    s.box(-20, 0, 0, 280, 20, 20, top="#fff")
    s.quad([(-20, 8, 20), (260, 8, 20), (260, 12, 20), (-20, 12, 20)], fill=G3, sw=1.2)  # top slot
    # station hovering
    s.box(10, -2, 70, 220, 24, 16, top="#fff", dash="7 4")
    for i, x in enumerate((15, 72, 132, 190)):
        s.quad([(x, -2, 86), (x + 22, -2, 86), (x + 22, 6, 86), (x, 6, 86)], fill=G1, sw=1.4)
        s.text(*s.P(x + 11, 2, 92), str(i + 1), size=13, weight="bold")
    for x in (40, 102, 160, 218):
        ax, ay = s.P(x, 10, 64)
        bx, by = s.P(x, 10, 24)
        s.arrow(ax, ay, bx, by, sw=2.4, head=10)
    s.text(520, 120, "22d", size=16, weight="bold")
    screw(s, 520, 300, length=44, head=12)
    nut(s, 560, 330, r=11)
    s.qty(545, 395, 4)
    s.text(300, 395, "nuts slide into the slot · tongue sits in it", size=12, italic=True)
    s.write(os.path.join(d, "s12_station.svg"))


def s13_software(d):
    s = Svg()
    s.step(13)
    # Raspberry Pi box (OctoPrint)
    s.rect(70, 170, 120, 70, fill=G1, rx=6)
    s.text(130, 210, "OctoPrint", size=14, weight="bold")
    s.path("M190,205 C240,205 240,260 290,260", sw=3)
    s.rect(290, 230, 70, 60, fill=G2, rx=4)
    s.text(325, 266, "Ender 5", size=11)
    # laptop with browser
    s.rect(400, 110, 200, 130, fill=G1, rx=6)
    s.rect(412, 122, 176, 106, fill="#fff", sw=1.6)
    s.rect(412, 122, 176, 18, fill=G2, sw=1.6)
    s.text(500, 135, "localhost:8765", size=11)
    for i, lab in enumerate(["Control", "🎄", "🖌", "🔧", "Settings"]):
        s.rect(418 + i * 34, 146, 30, 14, fill="#fff", sw=1.2)
    s.rect(420, 168, 160, 52, fill=G1, sw=1.2)
    s.poly([(386, 240), (614, 240), (628, 262), (372, 262)], fill=G2)
    s.path("M400,180 C320,180 280,180 190,190", sw=1.8, dash="6 5")
    s.text(500, 300, "python3 server.py", size=14, weight="bold")
    # secrets file
    s.path("M70,300 h86 l14,14 v56 h-100 Z", fill="#fff")
    s.text(120, 330, ".secrets.env", size=11, weight="bold")
    s.text(120, 348, "OCTOPRINT_URL", size=9)
    s.text(120, 362, "OCTOPRINT_KEY", size=9)
    s.write(os.path.join(d, "s13_software.svg"))


def s14_home(d):
    s = Svg()
    s.step(14)
    s.divider(320, 30, 320, 400)

    def scene(x0, tool_on):
        s.rect(x0 + 30, 90, 220, 14, fill=G2)          # gantry
        s.rect(x0 + 120, 104, 40, 40, fill=G1)         # head
        if tool_on:
            s.line(x0 + 140, 144, x0 + 140, 250, sw=6)
        s.rect(x0 + 40, 270, 200, 16, fill="#fff")    # bed
        s.arrow(x0 + 60, 340, x0 + 60, 292)
        s.text(x0 + 60, 362, "G28", size=13, weight="bold")

    scene(0, True)
    s.check(130, 30, ok=False)
    # crash star
    cx, cy = 140, 262
    pts = []
    for i in range(16):
        r = 22 if i % 2 == 0 else 10
        a = math.radians(i * 22.5)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    s.poly(pts, fill="#fff", sw=2)
    scene(320, False)
    s.check(430, 30, ok=True)
    # then snap tool on
    s.rect(560, 180, 22, 60, fill=G1, dash="6 4")
    s.curved(575, 176, 560, 130, 482, 130, sw=2.4)
    s.text(570, 268, "then", size=13, italic=True)
    s.write(os.path.join(d, "s14_home.svg"))


def s15_calibrate(d):
    s = Svg()
    s.step(15)
    # top view card in frame
    s.rect(80, 90, 300, 220, fill=G2)
    s.rect(96, 104, 268, 192, fill="#fff")
    # crosshair at back-left (top-left in top view)
    cx, cy = 114, 122
    s.circle(cx, cy, 10, fill="none", sw=2)
    s.line(cx - 18, cy, cx + 18, cy, sw=1.6)
    s.line(cx, cy - 18, cx, cy + 18, sw=1.6)
    s.text(230, 82, "back", size=12, italic=True)
    s.text(230, 330, "front", size=12, italic=True)
    # dashed outline rectangles (outline calibration)
    s.rect(106, 114, 248, 172, fill="none", sw=1.4, dash="6 5")
    s.rect(116, 124, 228, 152, fill="none", sw=1.4, dash="6 5")
    # side zoom: tip just touching paper
    s.callout(520, 190, 82, cx, cy)
    s.rect(470, 210, 100, 10, fill="#fff", sw=1.6)      # paper
    s.rect(507, 110, 26, 80, fill=G1, sw=1.8)            # pen / plunger
    s.poly([(507, 190), (520, 210), (533, 190)], fill=G3, sw=1.8)
    s.text(520, 300, "just touching", size=13, italic=True)
    s.text(320, 372, "Settings: offset X / Y / Z  ·  Tools: Y docked + each port X", size=13)
    s.text(320, 396, "M114", size=13, weight="bold")
    s.write(os.path.join(d, "s15_calibrate.svg"))


def s16_done(d):
    s = Svg()
    s.step(16)
    s.rect(170, 70, 300, 214, fill="#fff", sw=2.4)
    s.line(320, 70, 320, 284, sw=1.2, dash="5 5")
    # tree on the right half
    tx, ty = 395, 110
    for i in range(4):
        w = 22 + i * 16
        s.poly([(tx, ty + i * 30), (tx - w, ty + 40 + i * 30), (tx + w, ty + 40 + i * 30)], fill=G1 if i % 2 else "#fff", sw=2)
    s.rect(tx - 7, ty + 130, 14, 16, fill=G2)
    pts = []
    for i in range(10):
        r = 12 if i % 2 == 0 else 5
        a = math.radians(-90 + i * 36)
        pts.append((tx + r * math.cos(a), ty - 6 + r * math.sin(a)))
    s.poly(pts, fill=INK, sw=1)
    s.text(245, 180, "God Jul!", size=22, italic=True)
    s.person(560, 250, 1.4)
    s.text(320, 340, "🎄 Christmas card tab → Save & generate → Draw", size=14)
    s.write(os.path.join(d, "s16_done.svg"))


PAGES = [cover, tools, parts, hardware, s01_print, s02_magnets, s03_firmware, s04_hotend, s05_dock, s06_clips,
         s07_modules, s08_card, s09_plunger, s10_cartridge, s11_spring_pen, s12_station, s13_software, s14_home,
         s15_calibrate, s16_done]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)
    for page in PAGES:
        page(out)
    print(f"{len(PAGES)} drawings written to {out}")
