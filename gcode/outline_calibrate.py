#!/usr/bin/env python3
"""Write outline_calibrate.gcode: draw dashed rectangles around the pen's printable area.

It follows the general pen settings (pen_settings.py = calibration.json, the control panel's
Settings tab): the OUTERMOST rectangle is the printable area ("pen_area"), every rectangle is drawn at
the normal drawing depth, and the pen lifts by the normal lift between dashes, at the normal speeds.
The next rectangles are --gap mm further in.

What to look at on the card:
  * the outer rectangle should sit where you expect the edge of a drawing: if it is too far left or
    right, change the pen offset X in Settings (front/back: Y);
  * the gaps between dashes should be clean (lift high enough, no drag marks), and every dash should
    start cleanly (pen comes down properly);
  * a rectangle with gaps along one side means the card/bed isn't level there.
--heights still lets you give each rectangle its own depth (mm vs paper, outermost first) for tests.

--rect (21 Dec 2026, control panel Settings "Draw rectangle on outline"): ONE solid rectangle exactly on the printable
area of the active drawing setup, written to outline_rect(_nohome).gcode (the dashed calibration files are untouched).

Run:  python3 outline_calibrate.py [--rings 5] [--gap 2] [--dash 5] [--space 3] [--no-home] [--rect]
      python3 octo.py send outline_calibrate.gcode
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = json.load(open(os.path.join(HERE, "..", "data", "fixture_coordinates.json")))
sys.path.insert(0, HERE)
import pen_settings  # noqa: E402  (offset, area, depth, lift and speeds: the control panel's Settings tab)
PS = pen_settings.load()
SRC = PS["offset_source"]
OX, OY, OZ = PS["offset"]["x"], PS["offset"]["y"], PS["offset"]["z"]
AREA = PS["area"]
CARD_Z = FIX["card_area"]["surface_z"]
PEN_DOWN, PEN_UP, APPROACH = PS["pen"]["down"], PS["pen"]["lift"], 20.0
DRAW_F, TRAVEL_F, Z_F = PS["pen"]["draw_speed"], PS["pen"]["travel_speed"], 600
BED = (220.0, 220.0)


def m(x, y):
    px, py = x + OX, y + OY
    if not (pen_settings.X_MIN <= px <= pen_settings.X_MAX and pen_settings.Y_MIN <= py <= pen_settings.Y_MAX):   # the firmware's soft limits
        sys.exit(f"Out of reach: fixture X{x:.1f} Y{y:.1f} -> printer X{px:.1f} Y{py:.1f}")
    return px, py


def dashes(path, dash, space):
    """Split a polyline into dashes of `dash` mm with `space` mm gaps; dashes follow it round corners."""
    import math
    out, cur, pos, on, left = [], [path[0]], 0.0, True, dash
    for a, b in zip(path, path[1:]):
        seg = math.dist(a, b)
        t0 = 0.0
        while seg - t0 > left:
            t0 += left
            p = (a[0] + (b[0] - a[0]) * t0 / seg, a[1] + (b[1] - a[1]) * t0 / seg)
            if on:
                cur.append(p); out.append(cur)
            else:
                cur = [p]
            on = not on
            left = dash if on else space
        left -= seg - t0
        if on:
            cur.append(b)
    if on and len(cur) > 1:
        out.append(cur)
    return out


def outline_gcode(heights=None, gap=2.0, home=True, dash=5.0, space=3.0, rings=5):
    """G-code lines for nested dashed rectangles. Ring 1 = the printable area; each next ring is `gap`
    mm further in. heights: mm vs paper per ring (default: all at the normal drawing depth).
    dash/space: mm drawn / mm skipped; the pen lifts PEN_UP between dashes, exactly as between strokes
    in svg_pen.py."""
    if heights is None:
        heights = [-PEN_DOWN] * rings
    z_up = CARD_Z + PEN_UP + OZ
    g = [f"; OUTLINE {'RECTANGLE (solid, on the printable area)' if dash > 1e5 else 'CALIBRATE'}: drawing setup {PS['setup_label']}; {len(heights)} rings, outer = {PS['area_source']} X{AREA['x0']:.1f}-{AREA['x1']:.1f} Y{AREA['y0']:.1f}-{AREA['y1']:.1f}, {gap} mm apart",
         f"; using {SRC}: X {OX:+.1f}  Y {OY:+.1f}  Z {OZ:+.1f};  lift {PEN_UP:g} mm, draw F{DRAW_F:g}, travel F{TRAVEL_F:g}",
         "; ring heights (mm vs paper, outside -> in): " + ", ".join(f"{h:+.1f}" for h in heights)]
    if home:
        g += ["; BEFORE STARTING: cartridge OFF (G28 raises the bed to nozzle height). Card in the frame.",
              "M104 S0", "M140 S0", "M107", "G21", "G90", "G28 ; home with the cartridge off",
              f"G1 Z{CARD_Z + 45 + OZ:.2f} F{Z_F}", "M400", "M117 Attach pen, then Resume",
              "@pause ; snap the pen cartridge on (cap off!), then press Resume"]
    else:
        g += ["; NO HOMING: only for a printer that is already homed with the pen attached",
              "M104 S0", "M140 S0", "M107", "G21", "G90", f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F{Z_F}",
              "G28 X Y ; re-home X/Y only (Z untouched)"]
    g.append(f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F{Z_F}")
    for i, h in enumerate(heights):
        d = i * gap
        x0, y0, x1, y1 = AREA["x0"] + d, AREA["y0"] + d, AREA["x1"] - d, AREA["y1"] - d
        if x1 - x0 < 10 or y1 - y0 < 10:
            sys.exit("too many rings for the area: use fewer rings or a smaller gap")
        z = CARD_Z + h + OZ
        # start mid-way along the front edge, so the pen-down blob isn't on a corner
        path = [((x0 + x1) / 2, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0), ((x0 + x1) / 2, y0)]
        g += [f"; ring {i + 1}: {h:+.1f} mm vs paper (printer Z {z:.2f}), fixture X{x0:.1f}-{x1:.1f} Y{y0:.1f}-{y1:.1f}",
              f"M117 Ring {i + 1}: {h:+.1f} mm"]
        for k, dsh in enumerate(dashes(path, dash, space)):
            sx, sy = m(*dsh[0])
            g += [f"G0 X{sx:.2f} Y{sy:.2f} F{TRAVEL_F}"]
            if k == 0:
                g.append(f"G1 Z{z_up:.2f} F{Z_F}")
            g.append(f"G1 Z{z:.2f} F300")
            g += [f"G1 X{m(x, y)[0]:.2f} Y{m(x, y)[1]:.2f} F{DRAW_F}" for x, y in dsh[1:]]
            g.append(f"G1 Z{z_up:.2f} F{Z_F} ; lift between dashes, same as between strokes")
    g += [f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F{Z_F}", f"G0 X{BED[0]:.2f} Y{BED[1]:.2f} F{TRAVEL_F} ; park top-right",
          "M400", "M84 X Y ; X/Y motors off (Z stays on)", "M117 Outline done"]
    return g


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rings", type=int, default=5)
    ap.add_argument("--heights", default=None, help="mm vs paper per ring, outermost first (default: drawing depth)")
    ap.add_argument("--gap", type=float, default=2.0, help="mm between rectangles")
    ap.add_argument("--dash", type=float, default=5.0, help="mm per dash")
    ap.add_argument("--space", type=float, default=3.0, help="mm between dashes")
    ap.add_argument("--no-home", action="store_true")
    ap.add_argument("--rect", action="store_true", help="one solid rectangle on the printable area -> outline_rect(_nohome).gcode")
    a = ap.parse_args()
    if a.rect:
        a.rings, a.dash, a.space, a.heights = 1, 1e6, 1.0, None     # one dash longer than the outline = a solid line
    hs = [float(v) for v in a.heights.split(",")] if a.heights else [-PEN_DOWN] * a.rings
    stem = "outline_rect" if a.rect else "outline_calibrate"
    out = f"{stem}_nohome.gcode" if a.no_home else f"{stem}.gcode"
    open(os.path.join(HERE, out), "w").write("\n".join(outline_gcode(hs, a.gap, not a.no_home, a.dash, a.space)) + "\n")
    print(f"wrote {out}: {len(hs)} rings at " + ", ".join(f"{h:+.1f}" for h in hs) + f" mm vs paper ({SRC})")
