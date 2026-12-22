#!/usr/bin/env python3
"""Write tree_brush.gcode: a fir tree lying on its side (tip to the right), filled with brush strokes.

Every stroke starts on the tree's centre line with the brush pressed down (thick) and lifts
gradually as it moves out, so it thins to a point at the tree's edge. Strokes are painted from
the tip of the tree down to the base, each spot first towards one edge, then the other; now and
then a row is skipped and painted two rows later (SKIP_CHANCE).
Uses the measured offsets in ../data/calibration.json.

Settings: the built-in defaults below, replaced by your own defaults in ../data/tree_brush_defaults.json
(the tab's "Save as defaults"), and then by the saved tree in ../data/tree_brush.json (written by the
control panel's Brush tree tab, server.py). build(params) makes the tree for any settings without
writing anything; estimate() turns its G-code into minutes.
Run:   python3 tree_brush.py      then   python3 octo.py send tree_brush.gcode
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
CONFIG_PATH = os.path.join(DATA, "tree_brush.json")
DEFAULTS_PATH = os.path.join(DATA, "tree_brush_defaults.json")
FIX = json.load(open(os.path.join(DATA, "fixture_coordinates.json")))
CAL = json.load(open(os.path.join(DATA, "calibration.json")))
OX, OY, OZ = CAL["offset"]["x"], CAL["offset"]["y"], CAL["offset"]["z"]
PW = FIX["paint_window"]
CARD_Z = FIX["card_area"]["surface_z"]

# ---------------- SHAPE (fixture mm) ----------------
LENGTH = 193.0       # base to tip of the solid (pressed) part, along the card's long side (was 188)
WIDTH = 96.0         # widest point of the solid (pressed) part; every branch's soft tail reaches TAIL beyond it
# tiers as (start, end, half-width at start, half-width at end), in fractions of LENGTH / WIDTH/2
# Each tier narrows a lot before the next one starts, so the step back in to the trunk at each
# branch is deep and the three layers read clearly.
TIERS = [(0.00, 1.00, 1.00, 0.00)]   # one tier: a single triangle from the base to the tip
SHIFT_X = 1.5        # move the whole tree right (+) or left (-) on the card (tip ends 3 mm inside the paint window)
DENT = 20.0          # the base curves in towards the tip by this much in the middle (0 = straight)
# ---------------- BRUSH ----------------
PITCH = 3.5          # spacing between strokes along the tree (about one brush width)
CENTRE_OVERLAP = 1.5 # start each stroke this far past the centre line, so the halves join
EDGE_MARGIN = 6.0    # stop this far inside the outline (strokes end before the edge)
LEAN_DEG = 8.0       # strokes sweep back towards the base as they go out, like needles (at the tip)
LEAN_BASE_DEG = 30.0 # ... increasing to this at the base, so the lowest strokes reach the corners
JITTER_DEG = 3.0     # small random variation per stroke (fixed seed)
CURVE = 10.0         # strokes bend further back as they go out: extra droop (mm) at full half-width
CURVE_JITTER = 0.3   # +/- fraction of random variation in that bend
PRESS = 1.0          # start of stroke: tip this far below the paper (was 1.5)
# Stroke profile = line 9 of calib_strokes.gcode (Roland's pick, 31 Oct): 1.5 mm pressed for
# 12 mm, then a slow S-curve lift to 9 mm above the paper over 45 mm.
# (Before: LIFT 16 over the last 75 % of each stroke; kept in tree_brush_lift16.py.)
LIFT = 9.0           # max tip height above the paper (line 9 of calib_strokes; tried 8 and 7, back to 9)
TAIL = 30.0          # each branch carries on this far past the solid outline (at the base of the tree) ...
TAIL_TIP = 12.0      # ... shrinking to this at the tip, so the top stays narrow (1 Nov: 30 everywhere was too wide)
HOLD_TOP = 0.10      # top branches: full pressure for the first 10 % of the stroke, then a smooth lift to LIFT ...
HOLD_BASE = 0.50     # ... bottom branches: first 50 %; rows in between are interpolated
HOLD_FRAC = HOLD_BASE  # (default for anything without its own value)
                     # (1 Nov: pressing until the outline + 30 mm tail stayed down too long)
WINDOW_MARGIN = 3.0  # tails stop this far inside the paint window (and at the dented base)
STROKE_F = 1200
TRAVEL_F = 4000
HOVER = 19.0         # lift above the paper between strokes (above LIFT)
APPROACH = 20.0      # height above the paper for the first move after homing (clears the frame)
TOUCH_LEN = 6.0      # touch-down run-in: the brush lands moving, coming down at a slant over this many mm
                     # before the stroke's start, in the stroke's direction (0 = straight down, as before 24 Nov)
TOUCH_LEN_TOP = 6.0  # ... for the top rows (TOUCH_LEN is for the bottom rows; rows in between are blended)
TOUCH_FROM = 3.0     # ... starting this far above the paper (above that it comes straight down)
SEED = 3
# ---------------- STAR (painted FIRST in yellow; the tree goes on after a colour change) ----------------
STAR = False         # False = tree only (Roland didn't like the star on 1 Nov)
STAR_POINTS = 5
STAR_PASSES = 4      # times round the star loop, alternating forwards / backwards (reverse order and direction)
STAR_R = 19.0        # centre to point tip (mm)
STAR_GAP = 8.0       # star centre this far past the last painted tree stroke (the tree tip overlaps the star a bit)
# Each star stroke runs point -> point (pentagram): starts at LIFT, comes down slowly to -PRESS in the
# middle, goes back up to LIFT at the far point.
HOME_Z = True        # True: G28 all axes with the brush on (needed after a printer reset). False: home X/Y only
SHOW_START = True    # after homing, park the brush just above the first stroke's start (top of the tree, centre line)
SHOW_START_Z = 2.0   # ... this far above the paper
SKIP_CHANCE = 0.3    # chance a row (both halves at one spot) is skipped and painted two rows later
SKIP_SEED = 11       # separate seed, so the stroke shapes stay the same when the order changes
# -------------------------------------------------------
CX = (PW["x0"] + PW["x1"]) / 2
CY = (PW["y0"] + PW["y1"]) / 2
BED = (220.0, 220.0)
Z_MAX_MM_MIN = 300.0   # Ender 5 firmware max Z speed (~5 mm/s); the speed % override can't raise it
XY_MAX_MM_MIN = 30000.0
EST_SLACK = 1.3        # same slack as svg_pen.py / the Design page for short-segment slowdowns

# ---------------- settings the control panel can change ----------------
# key (= the constant above), label, group, min, max, step, unit, help
SPEC = [
    ("LENGTH", "Length", "Shape", 80, 205, 1, "mm", "Base to tip of the pressed part, along the card's long side."),
    ("WIDTH", "Width", "Shape", 30, 130, 1, "mm", "Widest point of the pressed part, at the base. The soft tails reach further."),
    ("DENT", "Base dent", "Shape", 0, 50, 1, "mm", "How far the base curves in towards the tip in the middle (0 = straight)."),
    ("SHIFT_X", "Move right / left", "Shape", -60, 60, 0.5, "mm", "Shift the whole tree along the card (+ = towards the tip)."),
    ("TAIL", "Tail length at the base", "Shape", 0, 60, 1, "mm", "How far each branch carries on past the outline, lifting, at the base."),
    ("TAIL_TIP", "Tail length at the tip", "Shape", 0, 60, 1, "mm", "The same at the tip: shorter keeps the top narrow."),
    ("EDGE_MARGIN", "Stop before the outline", "Shape", 0, 20, 0.5, "mm", "The pressed part ends this far inside the outline."),
    ("PITCH", "Stroke spacing", "Strokes", 1.5, 10, 0.1, "mm", "Distance between rows of strokes (about one brush width)."),
    ("CENTRE_OVERLAP", "Overlap at the centre", "Strokes", 0, 6, 0.5, "mm", "Each stroke starts this far past the centre line, so the halves join."),
    ("LEAN_DEG", "Needle angle at the tip", "Strokes", -10, 60, 1, "°", "How far strokes sweep back towards the base, near the tip."),
    ("LEAN_BASE_DEG", "Needle angle at the base", "Strokes", -10, 60, 1, "°", "The same near the base (more = drooping lower branches)."),
    ("CURVE", "Bend", "Strokes", 0, 40, 0.5, "mm", "Extra droop at the end of the widest strokes (0 = straight)."),
    ("JITTER_DEG", "Angle variation", "Strokes", 0, 15, 0.5, "°", "Random ± change of each stroke's angle."),
    ("CURVE_JITTER", "Bend variation", "Strokes", 0, 1, 0.05, "×", "Random ± fraction of each stroke's bend."),
    ("SKIP_CHANCE", "Out-of-order rows", "Strokes", 0, 0.8, 0.05, "", "Chance a row is skipped and painted two rows later (less mechanical)."),
    ("SEED", "Variation number", "Strokes", 0, 999999, 1, "", "Each number gives a different but repeatable set of angles and bends."),
    ("PRESS", "Press into the paper", "Brush", -3, 3, 0.1, "mm", "Start of each stroke: the tip is commanded this far below the paper. Negative = it starts that far ABOVE the paper (lighter, thinner start)."),
    ("LIFT", "Lift at the end", "Brush", 1, 25, 0.5, "mm", "Highest the tip goes at the end of a stroke (it leaves the paper well before)."),
    ("HOLD_TOP", "Full pressure, top rows", "Brush", 0, 0.95, 0.05, "×", "Fraction of each stroke kept pressed before lifting, at the tip of the tree."),
    ("HOLD_BASE", "Full pressure, bottom rows", "Brush", 0, 0.95, 0.05, "×", "The same at the base; rows in between are blended."),
    ("TOUCH_LEN_TOP", "Touch-down run-in, top rows", "Brush", 0, 20, 0.5, "mm", "The brush lands moving: it glides down at a slant over this distance, in the stroke's direction, and reaches full pressure exactly at the stroke's start (0 = straight down). This is for the rows at the tip of the tree."),
    ("TOUCH_LEN", "Touch-down run-in, bottom rows", "Brush", 0, 20, 0.5, "mm", "The same for the rows at the base; rows in between are blended."),
    ("TOUCH_FROM", "Touch-down from", "Brush", 0.5, 10, 0.5, "mm", "Height above the paper where that slanted glide starts; above it the brush comes straight down. It slows as it nears the paper."),
    ("STROKE_F", "Painting speed", "Brush", 200, 4000, 50, "mm/min", "Speed along a stroke, before the print speed %."),
    ("HOVER", "Lift between strokes", "Motion", 2, 40, 0.5, "mm", "Height above the paper while moving to the next stroke. Must be above the lift at the end."),
    ("APPROACH", "First approach height", "Motion", 5, 60, 1, "mm", "Height for the first move after homing (clears the frame)."),
    ("TRAVEL_F", "Travel speed", "Motion", 500, 9000, 250, "mm/min", "Speed between strokes, before the print speed %."),
    ("HOME_Z", "Home all axes (brush on)", "Motion", 0, 1, 1, "bool", "On: G28 all axes with the brush on. Off: home X/Y only (Z must still be homed)."),
    ("SHOW_START", "Show the start first", "Motion", 0, 1, 1, "bool", "After homing, hold the brush just above the top of the tree and pause, so you can check it."),
]
SPEC_KEYS = [s[0] for s in SPEC]
BUILTIN = {k: globals()[k] for k in SPEC_KEYS}   # the defaults written in this file
DEFAULTS = BUILTIN                                 # (old name)
INT_KEYS = {"SEED", "STROKE_F", "TRAVEL_F"}
BOOL_KEYS = {s[0] for s in SPEC if s[6] == "bool"}


def _checked(base, params):
    out = dict(base)
    for key, label, _, lo, hi, _, _, _ in SPEC:
        if key not in (params or {}):
            continue
        v = params[key]
        if key in BOOL_KEYS:
            out[key] = bool(v)
            continue
        try:
            x = float(v)
        except (TypeError, ValueError):
            raise ValueError(f"{label}: not a number")
        if not lo <= x <= hi:
            raise ValueError(f"{label} must be between {lo:g} and {hi:g}")
        out[key] = int(round(x)) if key in INT_KEYS else x
    return out


def defaults():
    """Your defaults (data/tree_brush_defaults.json, from "Save as defaults") over the built-in ones.
    A value that is out of range (e.g. after a range change here) falls back to the built-in one."""
    out = dict(BUILTIN)
    try:
        saved = json.load(open(DEFAULTS_PATH))
    except (OSError, ValueError):
        return out
    for k, v in saved.items():
        if k in SPEC_KEYS:
            try:
                out[k] = _checked(BUILTIN, {k: v})[k]
            except ValueError:
                pass
    return out


def clean(params, base=None):
    """Defaults + the given settings, each checked against SPEC (ValueError if out of range)."""
    out = _checked(defaults() if base is None else base, params)
    if out["TOUCH_FROM"] >= out["HOVER"]:
        raise ValueError("Touch-down from must be lower than the lift between strokes")
    if out["HOVER"] <= out["LIFT"]:
        raise ValueError("Lift between strokes must be higher than the lift at the end of a stroke")
    return out


def load_config():
    """The saved settings (data/tree_brush.json), or {} if there are none."""
    try:
        return {k: v for k, v in json.load(open(CONFIG_PATH)).items() if k in SPEC_KEYS}
    except (OSError, ValueError):
        return {}


def _write(path, d):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(d, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def save_config(params):
    """Save the tree with EVERY setting, so changing your defaults later doesn't change it."""
    p = clean(params)
    _write(CONFIG_PATH, {k: p[k] for k in SPEC_KEYS})
    return p


def save_defaults(params):
    """Make these settings your defaults (only the ones that differ from the built-in values are stored)."""
    p = clean(params)
    _write(DEFAULTS_PATH, {k: p[k] for k in SPEC_KEYS if p[k] != BUILTIN[k]})
    return p


def forget_defaults():
    """Back to the built-in defaults."""
    if os.path.exists(DEFAULTS_PATH):
        os.remove(DEFAULTS_PATH)


def apply(params):
    """Set the module settings (the constants above) from defaults + params."""
    global U0
    globals().update(clean(params))
    U0 = CX - LENGTH / 2 + SHIFT_X     # fixture X of the tree's base


U0 = CX - LENGTH / 2 + SHIFT_X # fixture X of the tree's base


class OutOfReach(ValueError):
    pass


def half_width(f):
    """Tree half-width at fraction f (0 = base, 1 = tip): the widest tier covering that point."""
    if f < 0 or f > 1:
        return 0.0
    w = 0.0
    for a, b, wa, wb in TIERS:
        if a <= f <= b:
            w = max(w, wa + (wb - wa) * (f - a) / (b - a))
    return w * WIDTH / 2


def base_u(v):
    """Where the (dented) base is, at distance v from the centre line."""
    h = WIDTH / 2
    return DENT * max(0.0, 1 - (v / h) ** 2)


def inside(u, v, margin):
    return u >= base_u(v) + margin * 0.5 and abs(v) <= half_width(u / LENGTH) - margin


def outline():
    n = 400
    top = [(U0 + LENGTH * i / n, CY + half_width(i / n)) for i in range(n + 1)]
    bot = [(x, 2 * CY - y) for x, y in top[::-1]]
    h = WIDTH / 2
    base = [(U0 + base_u(-h + 2 * h * i / n), CY - h + 2 * h * i / n) for i in range(n + 1)]
    return top + bot + base


class Stroke(list):
    """A list of points that also carries its own .hold (fraction kept at full pressure) and .touch
    (touch-down run-in, mm)."""
    hold = None
    touch = None


def strokes():
    """Points per stroke, in painting order: tip -> base, middle -> edge.
    Each stroke is pressed from the centre line out to the solid outline, then carries on for TAIL mm
    (the soft, lifting tail), so every branch, top or bottom, has the same feathery end."""
    rng = random.Random(SEED)
    rows = []
    u = LENGTH - PITCH
    while u > 0:
        hw = half_width(u / LENGTH)
        row = []
        if u >= DENT + EDGE_MARGIN * 0.5:
            for side in (+1, -1):
                lean = LEAN_BASE_DEG + (LEAN_DEG - LEAN_BASE_DEG) * (u / LENGTH)
                ang = math.radians(lean + rng.uniform(-JITTER_DEG, JITTER_DEG))
                du_dv = -math.tan(ang)                     # sweep back towards the base
                k = CURVE / (WIDTH / 2 + TAIL) ** 2 * (1 + rng.uniform(-CURVE_JITTER, CURVE_JITTER))
                def off(vv):                               # how far back the stroke is at vv: lean + bend
                    vv = max(vv, 0)
                    return du_dv * vv - k * vv * vv
                def ok(vv):                                # tail limit: paint window and the dented base
                    x, y = U0 + u + off(vv), CY + side * vv
                    return (PW["x0"] + WINDOW_MARGIN <= x <= PW["x1"] - WINDOW_MARGIN and
                            PW["y0"] + WINDOW_MARGIN <= y <= PW["y1"] - WINDOW_MARGIN and
                            u + off(vv) >= base_u(vv) + EDGE_MARGIN * 0.5)
                # solid part: from the centre line out to the outline
                v = 0.0
                while inside(u + off(v + 0.25), v + 0.25, EDGE_MARGIN):
                    v += 0.25
                # tail: further out (measured along the stroke), unless the window/base stops it
                tail = TAIL_TIP + (TAIL - TAIL_TIP) * (1 - u / LENGTH)
                path = 0.0
                while path < tail and ok(v + 0.25):
                    path += math.hypot(0.25, off(v + 0.25) - off(v))
                    v += 0.25
                if v < 4:
                    continue
                start = -CENTRE_OVERLAP
                n = max(6, int((v - start) / 1.0))
                pts = []
                for i in range(n + 1):
                    vv = start + (v - start) * i / n
                    pts.append((U0 + u + off(vv), CY + side * vv))
                row.append(Stroke(pts))
        if row:
            rows.append((u, row))
        u -= PITCH
    us = [u for u, _ in rows]
    for u, row in rows:                                    # lift earlier near the top, later near the base
        f = (max(us) - u) / (max(us) - min(us)) if len(us) > 1 else 1.0
        for pts in row:
            pts.hold = HOLD_TOP + (HOLD_BASE - HOLD_TOP) * f
            pts.touch = TOUCH_LEN_TOP + (TOUCH_LEN - TOUCH_LEN_TOP) * f
    return reorder([row for _, row in rows])


def reorder(rows):
    """Tip -> base, but now and then skip a row and come back to it after the next two rows."""
    rng = random.Random(SKIP_SEED)
    order, pending = [], None                      # pending = [row index, rows still to paint first]
    for i in range(len(rows)):
        if pending is None and 0 < i < len(rows) - 2 and rng.random() < SKIP_CHANCE:
            pending = [i, 2]
            continue
        order.append(i)
        if pending:
            pending[1] -= 1
            if pending[1] == 0:
                order.append(pending[0])
                pending = None
    if pending:
        order.append(pending[0])
    global ROW_ORDER
    ROW_ORDER = order
    return [pts for i in order for pts in rows[i]]


def lift_frac(t, length=None, hold=None):
    """0 = full pressure ... 1 = at LIFT, at fraction t of the stroke (0 = centre line, 1 = end)."""
    hold = HOLD_FRAC if hold is None else hold
    if t <= hold:
        return 0.0
    s = (t - hold) / (1 - hold)
    return s * s * (3 - 2 * s)                                 # smooth lift (same curve as calib_strokes)


def z_at(t, length, hold=None):
    """Brush tip height (fixture Z) along a stroke, t = 0 at the centre ... 1 at the edge."""
    return CARD_Z - PRESS + (PRESS + LIFT) * lift_frac(t, length, hold)


def stroke_len(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def m(x, y):
    px, py = x + OX, y + OY
    if not (0 <= px <= BED[0] and 0 <= py <= BED[1]):
        raise OutOfReach(f"Out of reach: fixture X{x:.1f} Y{y:.1f} -> printer X{px:.1f} Y{py:.1f}")
    return px, py


def star_strokes(S):
    """Pentagram: STAR_POINTS straight strokes, each from one point to the point two along, so every
    point is the end of two strokes. Painted as one loop (0 -> 2 -> 4 -> 1 -> 3 -> 0) with one point
    aiming along the tree (+X)."""
    tip_x = max(pts[0][0] for pts in S)                   # where the painted tree ends (not the outline tip)
    cx, cy = min(tip_x + STAR_GAP, PW["x1"] - 3 - STAR_R), CY   # slide back over the tree if it wouldn't fit
    tips = [(cx + STAR_R * math.cos(2 * math.pi * k / STAR_POINTS),
             cy + STAR_R * math.sin(2 * math.pi * k / STAR_POINTS)) for k in range(STAR_POINTS)]
    out = []
    k = 0
    for _ in range(STAR_POINTS):
        a, b = tips[k], tips[(k + 2) % STAR_POINTS]
        n = max(6, int(math.dist(a, b) / 1.0))
        out.append([(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)])
        k = (k + 2) % STAR_POINTS
    fwd, back = out, [pts[::-1] for pts in reversed(out)]
    out = [pts for p in range(STAR_PASSES) for pts in (fwd if p % 2 == 0 else back)]
    return out, (cx, cy)


def touch_len(pts):
    return TOUCH_LEN if getattr(pts, "touch", None) is None else pts.touch


def touch_down(pts):
    """Run-in points before a stroke: its touch-down length back along its first direction, ending at its start."""
    length = touch_len(pts)
    k = 1
    while k < len(pts) - 1 and math.dist(pts[0], pts[k]) < 2:
        k += 1
    dx, dy = pts[k][0] - pts[0][0], pts[k][1] - pts[0][1]
    d = math.hypot(dx, dy) or 1.0
    ux, uy = dx / d, dy / d
    n = max(3, int(round(length / 0.75)))
    return [(pts[0][0] - ux * length * (1 - i / n), pts[0][1] - uy * length * (1 - i / n)) for i in range(n + 1)]


def touch_z(t, z_from, z_land):
    """Height along the run-in, t = 0 ... 1: quick at first, then slowing to land almost flat."""
    return z_from + (z_land - z_from) * (1 - (1 - t) ** 2)


def star_frac(t, length=None):
    """Star stroke: at LIFT at both points, slowly down to full pressure in the middle, back up."""
    s = abs(2 * t - 1)
    return s * s * (3 - 2 * s)


def build(params=None):
    """Make the tree for defaults + params. Writes nothing. Returns the strokes, the G-code lines and
    a few numbers; raises ValueError (or OutOfReach) when the settings don't work on this card."""
    apply(params or {})
    S = strokes()
    if not S:
        raise ValueError("No strokes: the tree is too small for these settings")
    STAR_S, STAR_C = star_strokes(S) if STAR else ([], None)
    for pts in S + STAR_S:
        for x, y in pts:
            if not (PW["x0"] + 2 <= x <= PW["x1"] - 2 and PW["y0"] + 2 <= y <= PW["y1"] - 2):
                raise ValueError(f"The tree doesn't fit: a stroke would reach X{x:.1f} Y{y:.1f}, outside the frame "
                                 "opening. Make it shorter or narrower, or move it.")

    hover = CARD_Z + HOVER + OZ
    g = [
        "; TREE BRUSH: fir on its side (tip right), strokes from the centre line out to the edge,",
        f"; thick to thin, painted tip -> base. {len(S)} strokes.",
        f"; row order (0 = tip; some rows skipped and painted two rows later): {ROW_ORDER}",
        f"; offsets from data/calibration.json: X {OX:+.1f}  Y {OY:+.1f}  Z {OZ:+.1f}",
        ("; Homes ALL axes with the brush on." if HOME_Z else
         "; NO Z HOMING: only for a printer whose Z is still homed (Z motor left on since the last job)."),
        "; Load the brush with paint by hand at the pause (no jar dipping in this file).",
        "M104 S0", "M140 S0", "M107", "G21", "G90",
        f"G1 Z{hover + 40:.2f} F600 ; lift well clear of the paper first (bed down)",
    ]
    if HOME_Z:
        g += ["G28 ; home all axes WITH the brush on (tip only ~1 mm below the old nozzle height; the plunger floats)",
              f"G1 Z{hover + 40:.2f} F600 ; straight back up, clear of the frame"]
    else:
        g += ["G28 X Y ; home X/Y only; Z is not touched (Z must still be homed from an earlier job)"]
    if SHOW_START:                                             # show where the tree starts (top, on the centre line)
        sx, sy = m(S[0][0][0], CY)                            # exactly on the centre line
        g += [f"G0 X{sx:.2f} Y{sy:.2f} F{TRAVEL_F} ; over the first stroke: top of the tree, centre line",
              f"G1 Z{CARD_Z + SHOW_START_Z + OZ:.2f} F600 ; brush tip {SHOW_START_Z:g} mm above the paper",
              "M400",
              "M117 Brush = top of tree. Resume",
              "@pause ; the brush tip is just above the top of the tree, on its centre line. Press Resume",
              f"G1 Z{hover + 40:.2f} F600 ; lift for loading"]
    g += [
        "M400",
        "M117 Load brush " + ("YELLOW (star)" if STAR_S else "") + ", Resume",
        "@pause ; load the brush with paint" + (" (YELLOW, the star goes first)" if STAR_S else "") + ", then press Resume",
        f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F600 ; stay well clear of the paper and frame",
    ]

    leadins = []

    def paint(label, pts, first, frac=None):
        L = stroke_len(pts)
        zf = (lambda t: CARD_Z - PRESS + (PRESS + LIFT) * frac(t)) if frac else (lambda t: z_at(t, L, getattr(pts, 'hold', None)))
        z0, z_from = zf(0), CARD_Z + TOUCH_FROM
        run = touch_down(pts) if touch_len(pts) > 0 and z0 < z_from else []
        x0, y0 = m(*(run[0] if run else pts[0]))
        g.extend([f"; {label}", f"G0 X{x0:.2f} Y{y0:.2f} F{TRAVEL_F}"])
        if first:
            g.append(f"G1 Z{hover:.2f} F600 ; come down to hover height only once over the card")
        if run:
            leadins.append(run)
            g.append(f"G1 Z{z_from + OZ:.2f} F600 ; down to {TOUCH_FROM:g} mm above the paper, {touch_len(pts):.1f} mm before the start")
            n = len(run) - 1
            for i, (x, y) in enumerate(run[1:], 1):       # touch down while moving in the stroke's direction
                px, py = m(x, y)
                g.append(f"G1 X{px:.2f} Y{py:.2f} Z{touch_z(i / n, z_from, z0) + OZ:.2f} F{STROKE_F}")
        else:
            g.append(f"G1 Z{z0 + OZ:.2f} F400")
        for i, (x, y) in enumerate(pts[1:], 1):
            px, py = m(x, y)
            g.append(f"G1 X{px:.2f} Y{py:.2f} Z{zf(i / (len(pts) - 1)) + OZ:.2f} F{STROKE_F}")
        g.append(f"G1 Z{hover:.2f} F600")

    for k, pts in enumerate(STAR_S):
        paint(f"star stroke {k + 1}", pts, k == 0, star_frac)
    if STAR_S:
        g += [f"G1 Z{hover + 40:.2f} F600 ; lift for the colour change",
              f"G0 X{BED[0]:.2f} Y{BED[1]:.2f} F{TRAVEL_F} ; out of the way",
              "M400",
              "M117 Clean brush, load GREEN, Resume",
              "@pause ; rinse/dry the brush, load it with green, then press Resume",
              f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F600"]
    for k, pts in enumerate(S):
        paint(f"stroke {k + 1}", pts, k == 0)
    g += [f"G1 Z{hover + 30:.2f} F600 ; lift clear of the paper",
          f"G0 X{BED[0]:.2f} Y{BED[1]:.2f} F{TRAVEL_F} ; park top-right",
          "M400",
          "M84 X Y ; X/Y motors off (Z stays on)",
          "M117 Tree done"]
    return {"S": S, "STAR_S": STAR_S, "g": g, "rows": len(ROW_ORDER), "row_order": list(ROW_ORDER), "leadins": leadins}


def width_at(h):
    """Simulated brush width (mm) with the tip commanded h mm above the paper (negative = pressed in):
    full width (6 mm) pressed 1 mm, wider pressed harder (to ~8 mm), nothing from ~4 mm up."""
    return 0.6 + 5.4 * min(1.25, max(0.0, (4 - h) / 5)) ** 1.5


def contact_width(pts, k, n):
    """Simulated brush width (mm) at segment k of n of a stroke."""
    lf = lift_frac(k / n, None, getattr(pts, "hold", None))
    return width_at(-PRESS + (PRESS + LIFT) * lf)


def estimate(g, speed_pct=100.0):
    """Minutes the printer needs for these G-code lines, not counting the time you spend at pauses.
    Each move takes at least its length at the feed rate (× speed %, XY capped) and at least its Z
    travel at the Ender's max Z speed, which the speed % can't raise; plus the usual slack."""
    k = max(speed_pct, 1) / 100.0
    x = y = z = 0.0
    feed = TRAVEL_F
    minutes = paint_mm = 0.0
    pauses = 0
    for line in g:
        code = line.split(";", 1)[0].split()
        if not code:
            continue
        if code[0] == "@pause":
            pauses += 1
            continue
        if code[0] == "G28":
            minutes += 0.5 / EST_SLACK                         # homing: about half a minute
            continue
        if code[0] not in ("G0", "G1"):
            continue
        nx, ny, nz = x, y, z
        for w in code[1:]:
            if w[0] == "X":
                nx = float(w[1:])
            elif w[0] == "Y":
                ny = float(w[1:])
            elif w[0] == "Z":
                nz = float(w[1:])
            elif w[0] == "F":
                feed = float(w[1:])
        dxy, dz = math.hypot(nx - x, ny - y), abs(nz - z)
        minutes += max(math.hypot(dxy, dz) / min(feed * k, XY_MAX_MM_MIN), dz / Z_MAX_MM_MIN)
        if code[0] == "G1" and dxy and min(z, nz) - OZ < CARD_Z + 4:
            paint_mm += dxy                                    # roughly where the brush touches the paper
        x, y, z = nx, ny, nz
    return {"minutes": minutes * EST_SLACK, "paint_mm": paint_mm, "pauses": pauses}


def summary(r, speed_pct=100.0):
    """Numbers for the control panel: size, strokes, brush on paper, time."""
    S = r["S"]
    xs = [p[0] for pts in S for p in pts]
    ys = [p[1] for pts in S for p in pts]
    e100, e = estimate(r["g"], 100), estimate(r["g"], speed_pct)
    return {"strokes": len(S), "rows": r["rows"], "lines": len(r["g"]),
            "size": [max(xs) - min(xs), max(ys) - min(ys)],
            "stroke_m": sum(stroke_len(p) for p in S) / 1000, "paint_m": e100["paint_mm"] / 1000,
            "minutes_100": e100["minutes"], "minutes": e["minutes"], "speed_pct": speed_pct, "pauses": e["pauses"]}


def preview_png(r, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    S, STAR_S = r["S"], r["STAR_S"]
    fig, ax = plt.subplots(figsize=(9, 6.3))
    ax.add_patch(plt.Rectangle((PW["x0"], PW["y0"]), PW["x1"] - PW["x0"], PW["y1"] - PW["y0"],
                               fill=False, ec="#aaa", ls="--"))
    ox, oy = zip(*outline())
    ax.plot(ox, oy, color="#e0902a", lw=1, ls=":", label="tree outline (not painted)")
    for k, pts in enumerate(S):
        segs = [[pts[i], pts[i + 1]] for i in range(len(pts) - 1)]
        n = len(segs)
        L = stroke_len(pts)
        widths = [contact_width(pts, i, n) for i in range(n)]
        shade = 0.25 + 0.5 * k / len(S)
        ax.add_collection(LineCollection(segs, linewidths=widths, capstyle="round",
                                         colors=[(0.08, 0.32 + 0.2 * shade, 0.17, 0.85)] * n))
    for pts in STAR_S:
        segs = [[pts[i], pts[i + 1]] for i in range(len(pts) - 1)]
        n = len(segs)
        widths = [width_at(-PRESS + (PRESS + LIFT) * star_frac((i + 0.5) / n)) for i in range(n)]
        ax.add_collection(LineCollection(segs, linewidths=widths, capstyle="round",
                                         colors=[(0.95, 0.76, 0.2, 0.95)] * n))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("tree_brush.gcode - simulated brush width (thick at the centre line, thin at the edge)", fontsize=9)
    plt.savefig(path, dpi=150, bbox_inches="tight")


def main():
    params = load_config()
    try:
        r = build(params)
    except ValueError as e:
        sys.exit(str(e))
    open(os.path.join(HERE, "tree_brush.gcode"), "w").write("\n".join(r["g"]) + "\n")
    print(f"wrote tree_brush.gcode: {len(r['S'])} tree strokes + {len(r['STAR_S'])} star strokes, {len(r['g'])} lines"
          + (f" (settings from data/tree_brush.json, {n} different from the defaults)"
             if params and (n := sum(1 for k, v in clean(params).items() if v != defaults()[k])) else ""))
    try:
        preview_png(r, os.path.join(HERE, "tree_brush_preview.png"))
        print("wrote tree_brush_preview.png")
    except ImportError:
        pass


if __name__ == "__main__":
    main()
