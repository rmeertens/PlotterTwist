#!/usr/bin/env python3
"""Draw a ready-made line-art SVG (e.g. a vpype plot file) on the card with a pen.

The SVG's own lines are drawn as they are (no tracing): <line>, <polyline>, <polygon> and simple
<path> (M/L/H/V/Z, absolute or relative). Lines outside the SVG's page (viewBox) are left out, as an
SVG viewer would. The drawing is scaled to fit inside the paint window
(minus MARGIN) and centred on it, keeping its proportions. SVG order is kept (vpype `linesort`
already optimised it); a line that starts where the previous one ended is drawn without lifting.

Usage (from gcode/):
    python3 svg_pen.py ../art/drawing.svg            [--margin 3] [--no-home]
    python3 svg_pen.py ../art/two_colour_map.svg --by-colour --sort        (two pens, see below)
Writes <name>_pen.gcode (or <name>_pen_nohome.gcode) and <name>_pen_preview.png here.
--both writes both G-code files in one run (half the time of two runs: sorting is done once);
--progress prints "PROGRESS <percent> <stage>" lines, which the control panel turns into a progress bar.

--by-colour: lines are grouped by their stroke colour (inherited from parent <g>), black first, then the
other colours in the order they first appear. Between colours the pen lifts 45 mm, moves to the front
centre and pauses (@pause) for a pen change; Resume carries on with the next colour.
Per-design settings: ../art/<name>.design.json (written by the control panel's design page):
  {"by_colour": true, "sort": true, "margin": null, "size": 100, "rotate": 0, "shift_x": 0, "shift_y": 0,
   "pens": {"<svg colour>": {"colour": "#rrggbb", "name": "Stabilo red"}}}
  by_colour/sort  as the flags below (a flag on the command line also switches it on)
  margin          mm inside the printable area (null = default); --margin overrides it
  size            % of the largest size that fits (more than 100 % = bigger than the area: whatever ends
                  up outside the printable area is cut off and not drawn, as is anything moved off it); rotate: 0/90/180/270 degrees clockwise;
  shift_x/shift_y mm to move the drawing right / towards the back (it must stay in the printable area)
  home_pause      false = the homing file homes with the pen already on and starts drawing at once (no
                  "attach pen, Resume" pause); default true
  drag            mm: gaps to the next line up to this long are drawn with the pen down instead of
                  lifting (saves two slow Z moves each; leaves a short connecting line on the paper).
                  null = the general setting (pen_settings "drag"), 0 = always lift
  min_line        mm: skip lines shorter than this (measured as drawn, after scaling; lines that touch
                  are measured together, so short links between longer lines are kept); null = the
                  general setting (pen_settings "min_line"), 0 = draw everything
  pens            with by_colour: the pen for each SVG stroke colour. Lines are grouped by PEN (two SVG
                  colours with the same pen colour are one tool, no change between them), pen names go
                  into the pause messages, the preview uses the pen colours, and pens are ordered by the
                  SVG colours they draw (see "order").
  order           with by_colour: the SVG colours in the order to draw them, e.g. ["#d62728", "#000000"]. A pen
                  goes where the first of its SVG colours is in this list; colours not in the list come after,
                  the SVG's black first, then in the order they first appear. Missing/empty = that default.
  speed           print speed % for this design (feed-rate override, M220): written into the G-code, so the job
                  runs at it whoever starts it; 100 = the draw/travel speeds from the Settings tab. Tool-station
                  moves always run at 100 %. Missing = 100.
                  With pen_mode "auto" a pen also has "tool": a station slot "1".."6" (the pen's colour and
                  name then come from that slot), "auto" (the slot with the same colour, else the same name)
                  or "manual" (not in the station: pause for it).
                  A pen can also have "pass": 2, 3, ...: those SVG colours are drawn as a separate pass even when
                  another colour uses the same pen/tool (the tool is parked and picked up again for it).
  dip             a pen (in "pens") can have "dip": re-load it from a well on the bed while it draws (a pencil
                  dipped in tea, a dip pen, a brush): {"x": .., "y": ..} = the well's centre in fixture mm (inside
                  pen_area, e.g. a small printed cup standing on the card next to the drawing), "every": mm of
                  drawn line between dips (default 150), "floor": the well's inside floor in mm above the paper
                  (default 1.5), "rim": its rim in mm above the paper (default 10), "stir": radius of the little
                  circle drawn on the floor to soak the tip (default 1.5, 0 = none), "drip": seconds held just
                  above the tea to let it drip (default 1). The pen dips before its first line and then every
                  "every" mm, always at a line end or by splitting a long line. {"manual": true, "every": ..}
                  instead pauses at the front every "every" mm so you dip the pen by hand (no well, no x/y; the
                  first dip is done at the "put on the pen" pause). With one pen (no by_colour) put
                  "dip" at the top level of the design file instead.
  pen_mode        "one" (all one pen), "manual" (pause at every pen change, swap by hand) or "auto" (swap the
                  pens from the tool station by itself). Missing: from by_colour (on = "manual", off = "one"),
                  or "auto" if a pen already has a slot number.
Automatic tool changes (toolchanger.py, ../data/toolchanger.json, the control panel's Tools tab): with
pen_mode "auto", for every pen that has a slot, the job parks the tool on the head and picks up the
next one from the station by itself instead of pausing. Such a job must start with the head EMPTY (all
tools in the station): it homes with the head empty, picks up the first tool, and parks the last one at
the end. Each tool's dX/dY/dZ is added to the pen offset while it draws. Manual pens can be mixed in.
--only 1,3: draw only these pens of the plan (numbered in drawing order, as on the design page; one-pen
designs have just pen 1). Tool changes / pauses are worked out again for just those pens. Writes
<name>_pen_part.gcode (+ _part_nohome) and no preview, so the full design's files stay as they are.
--info: print the SVG's line bounding box and colours as JSON and stop (used by the control panel).
--sort: reorder the lines within each colour nearest-neighbour (reversing lines where shorter), which
cuts travel a lot for SVGs that weren't run through vpype linesort.

Pen offset, printable area, pen-down depth, lift and speeds come from pen_settings.py
(calibration.json; edit them in the control panel's Settings tab). Offset: "pen_offset", else
"pencil_offset", else the brush offset. The pen sits in a floating plunger, so like the pencil it's commanded PEN_DOWN mm
below the paper and the plunger weight sets the pressure.
"""
import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = json.load(open(os.path.join(HERE, "..", "data", "fixture_coordinates.json")))
CAL = json.load(open(os.path.join(HERE, "..", "data", "calibration.json")))
sys.path.insert(0, HERE)
import pen_settings  # noqa: E402  (offset, area, heights and speeds: the control panel's Settings tab)
PS = pen_settings.load()
import toolchanger  # noqa: E402  (automatic tool changes from the tool station: the Tools tab)
TC = toolchanger.load()
TD = [0.0, 0.0, 0.0]                             # the current tool's dX/dY/dZ on top of the pen offset
OX, OY, OZ = PS["offset"]["x"], PS["offset"]["y"], PS["offset"]["z"]
PW = FIX["paint_window"]
PA = PS["area"] if PS["area_source"] != "paint window" else None   # the active setup's printable area, else paint window - margin
CARD_Z = FIX["card_area"]["surface_z"]
PEN_DOWN, PEN_UP, APPROACH = PS["pen"]["down"], PS["pen"]["lift"], 20.0
DRAW_F, TRAVEL_F, Z_F = PS["pen"]["draw_speed"], PS["pen"]["travel_speed"], 600
JOIN_TOL = 0.05                                  # mm: ends closer than this count as connected
BED = (220.0, 220.0)

ap = argparse.ArgumentParser()
ap.add_argument("svg")
ap.add_argument("--margin", type=float, default=None,
                help="mm kept clear inside the area (default 0 inside pen_area, 3 inside the paint window)")
ap.add_argument("--no-home", action="store_true")
ap.add_argument("--by-colour", action="store_true", help="draw each stroke colour separately, pausing for a pen change")
ap.add_argument("--sort", action="store_true", help="nearest-neighbour line order within each colour")
ap.add_argument("--only", default="", help="comma-separated pen numbers (drawing order) to draw; writes *_pen_part*.gcode")
ap.add_argument("--both", action="store_true", help="write the homing AND the no-home G-code in one run")
ap.add_argument("--progress", action="store_true", help="print 'PROGRESS <percent> <stage>' lines (for the control panel)")
ap.add_argument("--info", action="store_true", help="print bbox and colours as JSON, write nothing")
args = ap.parse_args()
DESIGN_FILE = os.path.splitext(args.svg)[0] + ".design.json"
DESIGN = json.load(open(DESIGN_FILE)) if os.path.exists(DESIGN_FILE) else {}
MODE = DESIGN.get("pen_mode") or ("one" if not DESIGN.get("by_colour") else "auto" if any(
    str((v or {}).get("tool") or "").isdigit() for v in (DESIGN.get("pens") or {}).values()) else "manual")
if MODE not in ("one", "manual", "auto"):
    sys.exit(f"pen_mode must be one, manual or auto, not {MODE!r}")
if MODE == "one" and not args.by_colour:
    DESIGN["by_colour"] = False
args.by_colour = args.by_colour or bool(DESIGN.get("by_colour"))
args.sort = args.sort or bool(DESIGN.get("sort"))
if args.margin is None and DESIGN.get("margin") is not None:
    args.margin = float(DESIGN["margin"])
SIZE = float(DESIGN.get("size") or 100) / 100
ROTATE = int(DESIGN.get("rotate") or 0) % 360
SHIFT_X, SHIFT_Y = float(DESIGN.get("shift_x") or 0), float(DESIGN.get("shift_y") or 0)
HOME_PAUSE = DESIGN.get("home_pause", True) is not False   # false: home with the pen on and start drawing at once
DRAG = float(DESIGN["drag"]) if DESIGN.get("drag") is not None else float(PS["pen"].get("drag") or 0)
ORDER = [str(c).lower() for c in DESIGN.get("order") or []]
SPEED = round(float(DESIGN.get("speed") or 100))
if not 10 <= SPEED <= 1000:
    sys.exit(f"speed must be 10-1000 %, not {SPEED}")
MIN_LINE = float(DESIGN["min_line"]) if DESIGN.get("min_line") is not None else float(PS["pen"].get("min_line") or 0)
SORT_W = 50 if args.sort else 0          # share of the progress bar for each stage
GCODE_AT, PREVIEW_AT = 10 + SORT_W, 10 + SORT_W + (90 - SORT_W) * 0.35
_last = [-1]


def progress(pct, stage):
    if args.progress and int(pct) != _last[0]:
        _last[0] = int(pct)
        print(f"PROGRESS {pct:.0f} {stage}", flush=True)


progress(1, "Reading the SVG")


def num(s):
    return float(re.match(r"[-+0-9.eE]+", s).group(0))


root = ET.parse(args.svg).getroot()
vb = [float(v) for v in root.get("viewBox").replace(",", " ").split()]
if any(el.get("transform") for el in root.iter()):
    sys.exit("SVG has transforms: flatten them first (e.g. vpype read ... write)")


def pts(s):
    v = [float(t) for t in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", s)]
    return list(zip(v[0::2], v[1::2]))


def path_d(d):
    out, cur, x, y, start = [], [], 0.0, 0.0, (0.0, 0.0)
    for cmd, body in re.findall(r"([MLHVZmlhvz])([^MLHVZmlhvzCcSsQqTtAa]*)", d):
        v = [float(t) for t in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", body)]
        rel = cmd.islower()
        c = cmd.upper()
        if c == "Z":
            cur.append(start); x, y = start
            continue
        if c in "ML":
            for i in range(0, len(v), 2):
                nx, ny = (x + v[i], y + v[i + 1]) if rel else (v[i], v[i + 1])
                if c == "M" and i == 0:
                    if len(cur) > 1:
                        out.append(cur)
                    cur, start = [(nx, ny)], (nx, ny)
                else:
                    cur.append((nx, ny))
                x, y = nx, ny
        elif c == "H":
            for a in v:
                x = x + a if rel else a; cur.append((x, y))
        elif c == "V":
            for a in v:
                y = y + a if rel else a; cur.append((x, y))
    if len(cur) > 1:
        out.append(cur)
    if re.search(r"[CcSsQqTtAa]", d):
        sys.exit("SVG path has curves: run it through vpype (or linearize) first")
    return out


def colour_of(el, inherited):
    c = el.get("stroke") or inherited
    st = re.search(r"stroke\s*:\s*([^;]+)", el.get("style", ""))
    return (st.group(1).strip() if st else c).lower()


BLACK = {"#000", "#000000", "black"}
NAMES = {"#000": "black", "#000000": "black", "#e00000": "red", "#f00": "red", "#ff0000": "red", "red": "red",
         "#00f": "blue", "#0000ff": "blue", "#008000": "green", "green": "green", "blue": "blue"}
PEN_NAME = {}                                # pen colour -> name, from <name>.pens.json
def base(c):
    """A pen key without its pass: "#ff1414@2" -> "#ff1414" (see "pass" in the design's pens)."""
    return c.split("@")[0]


def nice(c):
    b = base(c)
    return (PEN_NAME.get(b) or NAMES.get(b, b)) + (f" (pass {c.split('@')[1]})" if "@" in c else "")
raw, cols = [], []


def collect(el, inherited="#000000"):
    col = colour_of(el, inherited)
    tag = el.tag.split("}")[-1]
    got = []
    if tag == "line":
        got = [[(num(el.get("x1", "0")), num(el.get("y1", "0"))), (num(el.get("x2", "0")), num(el.get("y2", "0")))]]
    elif tag == "polyline":
        got = [pts(el.get("points"))]
    elif tag == "polygon":
        p = pts(el.get("points"))
        got = [p + [p[0]]]
    elif tag == "path":
        got = path_d(el.get("d"))
    elif tag in ("rect", "circle", "ellipse"):
        sys.exit(f"SVG has <{tag}>: convert shapes to paths first (vpype read ... write does that)")
    for p in got:
        raw.append(p); cols.append(col)
    for ch in el:
        collect(ch, col)


def clip_seg(a, b, X0, Y0, X1, Y1):
    """Liang-Barsky: the part of segment a-b inside the rectangle, or None."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, a[0] - X0), (dx, X1 - a[0]), (-dy, a[1] - Y0), (dy, Y1 - a[1])):
        if pp == 0:
            if qq < 0:
                return None
            continue
        r = qq / pp
        if pp < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return None
    return (a[0] + t0 * dx, a[1] + t0 * dy), (a[0] + t1 * dx, a[1] + t1 * dy)


def clip_poly(p, X0, Y0, X1, Y1):
    out, cur = [], []
    for a, b in zip(p, p[1:]):
        seg = clip_seg(a, b, X0, Y0, X1, Y1)
        if seg is None:
            if len(cur) > 1:
                out.append(cur)
            cur = []
            continue
        c, d = seg
        if cur and math.dist(cur[-1], c) < 1e-6:
            cur.append(d)
        else:
            if len(cur) > 1:
                out.append(cur)
            cur = [c, d]
    if len(cur) > 1:
        out.append(cur)
    return [q for q in out if sum(math.dist(u, v) for u, v in zip(q, q[1:])) > 0.05]


collect(root)
keep = [i for i, p in enumerate(raw) if len(p) > 1]
raw, cols = [raw[i] for i in keep], [cols[i] for i in keep]
# like any SVG viewer, only draw what is on the SVG's page (its viewBox): lines outside it are
# cut off, and the drawing is fitted by what is on the page
VB_X0, VB_Y0, VB_X1, VB_Y1 = vb[0], vb[1], vb[0] + vb[2], vb[1] + vb[3]
if any(not (VB_X0 <= x <= VB_X1 and VB_Y0 <= y <= VB_Y1) for p in raw for x, y in p):
    raw2, cols2 = [], []
    for p, c in zip(raw, cols):
        for q in clip_poly(p, VB_X0, VB_Y0, VB_X1, VB_Y1):
            raw2.append(q); cols2.append(c)
    if not args.info:
        print(f"left out {len(raw) - sum(1 for p in raw if all(VB_X0 <= x <= VB_X1 and VB_Y0 <= y <= VB_Y1 for x, y in p))} "
              "line(s) that are (partly) outside the SVG's page")
    raw, cols = raw2, cols2
if not raw:
    sys.exit("No lines found in the SVG")

if args.info:
    xs = [x for p in raw for x, _ in p]
    ys = [y for p in raw for _, y in p]
    cnt = {}
    for c in cols:
        cnt[c] = cnt.get(c, 0) + 1
    order_ = sorted(cnt, key=lambda c: (c not in BLACK, cols.index(c)))
    print(json.dumps({"bbox": [min(xs), min(ys), max(xs), max(ys)], "viewBox": vb, "lines": len(raw),
                      "colours": [{"colour": c, "lines": cnt[c]} for c in order_]}))
    sys.exit(0)

# rotation (clockwise as seen; SVG y points down)
ROT = {0: lambda x, y: (x, y), 90: lambda x, y: (-y, x), 180: lambda x, y: (-x, -y), 270: lambda x, y: (y, -x)}
if ROTATE not in ROT:
    sys.exit("rotate must be 0, 90, 180 or 270")
if ROTATE:
    raw = [[ROT[ROTATE](x, y) for x, y in p] for p in raw]


# fit into the printable area minus the margin, centred, SVG Y down -> fixture Y up
if args.margin is None:
    args.margin = 0.0 if PA else 3.0
AR = PA or PW
AREA = (AR["x0"] + args.margin, AR["y0"] + args.margin, AR["x1"] - args.margin, AR["y1"] - args.margin)
print("fitting into", "pen_area" if PA else "paint window", f"X{AREA[0]:.1f}-{AREA[2]:.1f} Y{AREA[1]:.1f}-{AREA[3]:.1f}")
xs = [x for p in raw for x, _ in p]
ys = [y for p in raw for _, y in p]
w, h = max(xs) - min(xs), max(ys) - min(ys)
aw, ah = AREA[2] - AREA[0], AREA[3] - AREA[1]
s = min(aw / w, ah / h) * SIZE
scx, scy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
fcx, fcy = (AREA[0] + AREA[2]) / 2 + SHIFT_X, (AREA[1] + AREA[3]) / 2 + SHIFT_Y
S = [[(fcx + (x - scx) * s, fcy - (y - scy) * s) for x, y in p] for p in raw]


# a drawing that is bigger than the area, or moved partly off it, is cut at the area's edge:
# whatever lies outside the printable area is simply not drawn
CLIPPED_MM = 0.0
if any(not (AREA[0] <= x <= AREA[2] and AREA[1] <= y <= AREA[3]) for p in S for x, y in p):
    before = sum(math.dist(a, b) for p in S for a, b in zip(p, p[1:]))
    S2, cols2 = [], []
    for p, c in zip(S, cols):
        for q in clip_poly(p, *AREA):
            S2.append(q); cols2.append(c)
    S, cols = S2, cols2
    CLIPPED_MM = before - sum(math.dist(a, b) for p in S for a, b in zip(p, p[1:]))
    if CLIPPED_MM > 0.5:
        print(f"cut at the printable area's edge: {CLIPPED_MM / 1000:.2f} m of line outside it is not drawn")
    if not S:
        sys.exit("The whole drawing is outside the printable area: nothing left to draw")
SKIPPED, SKIPPED_MM = 0, 0.0
if MIN_LINE > 0:
    # "too short" = a line that is short AND not part of something longer: lines that touch (share a
    # point, same colour) are measured together, so the short links where streets meet are kept and
    # only stray marks and tiny isolated bits are skipped
    lens = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p in S]
    parent = list(range(len(S)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i, p in enumerate(S):
        for x, y in p:
            key = (cols[i], round(x / JOIN_TOL), round(y / JOIN_TOL))
            j = seen.setdefault(key, i)
            if j != i:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[ri] = rj
    group_len = {}
    for i, L in enumerate(lens):
        r = find(i)
        group_len[r] = group_len.get(r, 0) + L
    keep = [i for i in range(len(S)) if group_len[find(i)] >= MIN_LINE]
    SKIPPED, SKIPPED_MM = len(S) - len(keep), sum(lens) - sum(lens[i] for i in keep)
    S, cols = [S[i] for i in keep], [cols[i] for i in keep]
    print(f"skipped {SKIPPED} lines in isolated bits shorter than {MIN_LINE:g} mm ({SKIPPED_MM / 1000:.2f} m of line)")
    if not S:
        sys.exit(f"Every line is shorter than {MIN_LINE:g} mm: nothing left to draw")
wa = root.get("width") or ""
native = float(wa[:-2]) * 10 / vb[2] if wa.endswith("cm") else float(wa[:-2]) / vb[2] if wa.endswith("mm") else 25.4 / 96
pens = {k.lower(): v for k, v in (DESIGN.get("pens") or {}).items()} if args.by_colour else {}
if MODE == "auto":
    # each pen takes its colour and name from its station slot (as the slots are NOW), so colours put in the same
    # slot are drawn in one go; "auto" = the slot with the same colour, else name; no slot = a manual pause
    for sc in {c.lower() for c in cols}:
        v = pens.setdefault(sc, {"colour": sc})
        t = str(v.get("tool") or "auto")
        i = int(t) - 1 if t.isdigit() else toolchanger.find(TC, v.get("colour") or sc, v.get("name", "")) if t == "auto" else None
        if i is not None and i < len(TC["ports"]) and TC["ports"][i]["colour"]:
            v.update(colour=TC["ports"][i]["colour"], name=TC["ports"][i]["name"] or v.get("name", ""), tool=str(i + 1))
        else:
            v["tool"] = "manual"
if pens:
    for c, v in pens.items():
        pc = (v.get("colour") or c).lower()
        if v.get("name") and pc not in PEN_NAME:
            PEN_NAME[pc] = v["name"]
    svg_cols = cols
    # "pass": n (n > 1) keeps those SVG colours apart from the pen's other colours: the same tool is parked and
    # picked up again for them (4 Dec 2026, calibration card: tests that tool swaps land in the same place)
    cols = [(pens.get(c) or {}).get("colour", c).lower() + (f"@{int(pens[c]['pass'])}" if int((pens.get(c) or {}).get("pass") or 1) > 1 else "")
            for c in cols]
order = []                                   # pens (colours) in drawing order


def colour_rank(sc, i):
    """Sort key for SVG colour sc first seen at line i: the design's order, then black, then SVG order."""
    return (0, ORDER.index(sc), 0) if sc in ORDER else (1, sc not in BLACK, i)


if pens:
    # order pens by the SVG colours they draw: the design's "order" first, then the pen that draws the
    # SVG's black, then first appearance in the SVG (a pen chosen as #111 for black still goes first)
    rank = {}
    for i, (sc, pc) in enumerate(zip(svg_cols, cols)):
        k = colour_rank(sc, i)
        rank[pc] = min(rank.get(pc, k), k)
    order = sorted(rank, key=rank.get)
else:
    for c in sorted(set(cols), key=lambda c: colour_rank(c, cols.index(c))):
        order.append(c)
if not args.by_colour:
    order = ["all"]; cols = ["all"] * len(S)
groups = [[S[i] for i in range(len(S)) if cols[i] == c] for c in order]
ONLY, ONLY_TXT = [], ""
if args.only:
    try:
        ONLY = sorted({int(x) - 1 for x in args.only.split(",") if x.strip()})
    except ValueError:
        sys.exit(f"--only: pen numbers like 1,3, not {args.only!r}")
    if not ONLY or ONLY[0] < 0 or ONLY[-1] >= len(order):
        sys.exit(f"--only: this design has pens 1 to {len(order)}")
    ONLY_TXT = f"{','.join(str(k + 1) for k in ONLY)} ({', '.join(nice(order[k]) if order[k] != 'all' else 'pen' for k in ONLY)})"
    order, groups = [order[k] for k in ONLY], [groups[k] for k in ONLY]
    S = [pl for gr in groups for pl in gr]
    print("only pens", ONLY_TXT)


SORT_DONE, SORT_TOTAL = [0], max(1, len(S))


def nn_sort(lines):
    """Greedy order: from the current pen position, always draw the nearest line next (either end, so a
    line can be drawn backwards); a line that starts where the last one ended is taken first, so the pen
    doesn't lift. Starts at the back-left corner. Same choices (and tie-breaks) as checking every line,
    but endpoints sit in a grid so only nearby cells are searched: seconds instead of minutes."""
    n = len(lines)
    if n < 2:
        SORT_DONE[0] += n
        return list(lines)
    cell = max(1.0, math.sqrt(max(1e-9, (AREA[2] - AREA[0]) * (AREA[3] - AREA[1])) / n) * 2)
    grid = {}
    for i, p in enumerate(lines):
        for e, pt in ((0, p[0]), (1, p[-1])):
            grid.setdefault((int(pt[0] // cell), int(pt[1] // cell)), []).append((i, e))
    keys = list(grid)
    gx0, gx1 = min(k[0] for k in keys), max(k[0] for k in keys)
    gy0, gy1 = min(k[1] for k in keys), max(k[1] for k in keys)
    used = bytearray(n)
    pos, out = (AREA[0], AREA[3]), []
    for _ in range(n):
        cx, cy = int(pos[0] // cell), int(pos[1] // cell)
        best = None                                   # (d2, index, end)
        r = 0
        while True:
            for gx in range(cx - r, cx + r + 1):
                for gy in ((cy - r, cy + r) if 0 < r and not (gx == cx - r or gx == cx + r) else range(cy - r, cy + r + 1)):
                    for i, e in grid.get((gx, gy), ()):
                        if used[i]:
                            continue
                        pt = lines[i][-1] if e else lines[i][0]
                        d = (pt[0] - pos[0]) ** 2 + (pt[1] - pos[1]) ** 2
                        cand = (d, i, e)
                        if best is None or cand < best:
                            best = cand
            # every point in ring r+1 is at least r*cell away; stop once nothing there can be closer
            if best is not None and best[0] < (r * cell) ** 2:
                break
            if cx - r <= gx0 and cx + r >= gx1 and cy - r <= gy0 and cy + r >= gy1:
                break
            r += 1
        _, i, e = best
        used[i] = 1
        p = lines[i][::-1] if e else lines[i]
        out.append(p)
        pos = p[-1]
        SORT_DONE[0] += 1
        if SORT_DONE[0] % 200 == 0:
            progress(10 + SORT_W * SORT_DONE[0] / SORT_TOTAL, f"Sorting lines ({SORT_DONE[0]}/{SORT_TOTAL})")
    return out


progress(10, "Sorting lines" if args.sort else "Writing G-code")
if args.sort:
    groups = [nn_sort(gr) for gr in groups]
if args.by_colour:
    print("colours:", ", ".join(f"{nice(c)} ({len(gr)} lines)" for c, gr in zip(order, groups)))


def pen_target(col):
    """Port index (0-based) for the pen that draws `col`, or None for a manual pen change."""
    if col == "all" or MODE != "auto":
        return None
    else:
        ch = [str((v or {}).get("tool") or "auto") for sc, v in pens.items() if ((v or {}).get("colour") or sc).lower() == base(col)]
        choice = next((c for c in ch if c not in ("auto", "manual")), next((c for c in ch if c == "manual"), "auto"))
        name = PEN_NAME.get(base(col), "")
    try:
        return toolchanger.resolve(TC, choice, base(col), name)
    except toolchanger.Bad as e:
        sys.exit(f"{nice(col) if col != 'all' else 'pen'}: {e}")


def dip_of(col):
    """The design's dip settings (see "dip") for the pen drawing `col`, or None."""
    if col == "all":
        d = DESIGN.get("dip")
    else:
        d = next((v.get("dip") for sc, v in (DESIGN.get("pens") or {}).items()
                  if (v or {}).get("dip") and ((v.get("colour") or sc).lower() == base(col) or sc.lower() == base(col))), None)
    if not d:
        return None
    if d.get("manual"):
        try:
            d = {"manual": True, "every": float(d.get("every", 150))}
        except (TypeError, ValueError):
            sys.exit("dip: every must be a number (mm)")
        if d["every"] < 5:
            sys.exit("dip: every must be at least 5 mm")
        return d
    try:
        d = {"manual": False, "x": float(d["x"]), "y": float(d["y"]), "every": float(d.get("every", 150)), "floor": float(d.get("floor", 1.5)),
             "rim": float(d.get("rim", 10)), "stir": float(d.get("stir", 1.5)), "drip": float(d.get("drip", 1))}
    except (KeyError, TypeError, ValueError):
        sys.exit(f"dip for {nice(col) if col != 'all' else 'the pen'}: needs numbers x and y (fixture mm), see dip in svg_pen.py")
    if d["every"] < 5:
        sys.exit("dip: every must be at least 5 mm")
    return d


def with_dips(grp, d):
    """grp with "DIP" before the first line and after every d['every'] mm of line (long lines are split)."""
    out, left = ["DIP"], d["every"]
    for pl in grp:
        cur = [pl[0]]
        for a, b in zip(pl, pl[1:]):
            L = math.dist(a, b)
            while L > left:
                t = left / L
                c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                cur.append(c)
                out += [cur, "DIP"]
                cur, a, L, left = [c], c, L - left, d["every"]
            cur.append(b)
            left -= L
        if len(cur) > 1:
            out.append(cur)
    if out[-1] == "DIP":
        out.pop()
    if d.get("manual"):
        out.pop(0)          # the first dip happens at the "put on the pen" pause
    return out


DIPS = [dip_of(c) for c in order]
for c, d in zip(order, DIPS):
    if d:
        if d["manual"]:
            print(f"dip: {nice(c) if c != 'all' else 'pen'} pauses for a dip by hand every {d['every']:g} mm")
            groups[order.index(c)] = with_dips(groups[order.index(c)], d)
            continue
        near = min((math.dist((d["x"], d["y"]), q) for gr, c2 in zip(groups, order) for pl in gr for q in pl), default=99)
        print(f"dip: {nice(c) if c != 'all' else 'pen'} re-loads at X{d['x']:g} Y{d['y']:g} every {d['every']:g} mm"
              + (f" -- WARNING: the drawing comes within {near:.1f} mm of the well" if near < 12 else ""))
        groups[order.index(c)] = with_dips(groups[order.index(c)], d)
DIP_COUNT = sum(1 for gr in groups for pl in gr if pl == "DIP")
TARGET = [pen_target(c) for c in order]
USE_TOOLS = any(t is not None for t in TARGET)
TOOLS_TXT = ", ".join(f"{nice(c) if c != 'all' else 'pen'} = {'port ' + str(t + 1) if t is not None else 'manual'}"
                      for c, t in zip(order, TARGET))
if USE_TOOLS:
    print("tools:", TOOLS_TXT)
print(f"{len(S)} lines, drawing {w * s:.1f} x {h * s:.1f} mm ({s / native * 100:.1f} % of the SVG's own size)")

for pl in S:
    for x, y in pl:
        if not (AREA[0] - 0.01 <= x <= AREA[2] + 0.01 and AREA[1] - 0.01 <= y <= AREA[3] + 0.01):
            sys.exit(f"drawing leaves the printable area at X{x:.1f} Y{y:.1f}")


def m(x, y):
    px, py = x + OX + TD[0], y + OY + TD[1]
    if not (pen_settings.X_MIN <= px <= pen_settings.X_MAX and pen_settings.Y_MIN <= py <= pen_settings.Y_MAX):   # the firmware's soft limits
        sys.exit(f"Out of reach: fixture X{x:.1f} Y{y:.1f} -> printer X{px:.1f} Y{py:.1f}")
    return px, py


name = os.path.splitext(os.path.basename(args.svg))[0]
z_down, z_up = CARD_Z - PEN_DOWN + OZ, CARD_Z + PEN_UP + OZ
draw_len = sum(math.dist(a, b) for p in S for a, b in zip(p, p[1:]))
def set_tool(t):
    """Use tool t's (port index, None = no tool offsets) dX/dY/dZ for the following moves."""
    global z_down, z_up
    p = TC["ports"][t] if t is not None else {}
    TD[:] = [float(p.get("dx", 0)), float(p.get("dy", 0)), float(p.get("dz", 0))]
    z_down, z_up = CARD_Z - PEN_DOWN + OZ + TD[2], CARD_Z + PEN_UP + OZ + TD[2]


def build(no_home, p0, p1):
    """Write the homing (or no-home) G-code file; p0..p1 = its share of the progress bar."""
    g = [f"; PEN DRAWING: {os.path.basename(args.svg)}  ({len(S)} lines, {draw_len / 1000:.1f} m of line)",
         f"; fitted to {'pen_area' if PA else 'the paint window'} with {args.margin} mm margin, scale {s:.4f} mm/unit",
         f"; offsets: X {OX:+.1f}  Y {OY:+.1f}  Z {OZ:+.1f}  (pen down Z {z_down:.2f}, up Z {z_up:.2f})"]
    g.append(f"; settings {pen_settings.fingerprint(PS)}")
    if ONLY:
        g.append(f"; PART: only pens {ONLY_TXT} of the full plan")
    g.append(f"; options: {'pen per colour' if args.by_colour else 'one pen'}, "
             f"{'nearest-line order' if args.sort else 'SVG order'}, size {SIZE * 100:g} %, rotated {ROTATE} deg, "
             f"moved X {SHIFT_X:+g} Y {SHIFT_Y:+g} mm, margin {args.margin:g} mm, speed {SPEED} %, "
             f"{f'drag gaps up to {DRAG:g} mm' if DRAG else 'lift for every gap'}, "
             f"{f'skip lines under {MIN_LINE:g} mm ({SKIPPED} skipped)' if MIN_LINE else 'all lines'}"
             f"{f', cut at the area edge ({CLIPPED_MM / 1000:.2f} m not drawn)' if CLIPPED_MM > 0.5 else ''} "
             f"({'from ' + os.path.basename(DESIGN_FILE) if DESIGN else 'no design file'})"
             f"{', tools: ' + TOOLS_TXT if USE_TOOLS else ''}")
    first = TARGET[0]
    first_pen = f"the {nice(order[0])}" if args.by_colour else "the"
    if USE_TOOLS:
        g.append(f"; AUTOMATIC TOOL CHANGES ({TOOLS_TXT}): the head must be EMPTY (all tools in the station) "
                 f"when this starts; tools {toolchanger.fingerprint(TC)}")
    set_tool(None)
    if no_home and first is not None:
        g += ["; NO HOMING: only for a printer that is already homed, with the head EMPTY (all tools in the station)",
              "M104 S0", "M140 S0", "M107", "G21", "G90", f"M220 S{SPEED} ; print speed for this design", f"G1 Z{TC['safe_z']:.2f} F{Z_F} ; bed well down first",
              "G28 X Y ; re-home X/Y only (Z untouched), in case the X/Y motors were off"]
    elif first is not None:
        g += ["; BEFORE STARTING: head EMPTY (all tools in the station), card in the frame. Homes, then picks up",
              "; the first tool from the station by itself: NO pause after homing",
              "M104 S0", "M140 S0", "M107", "G21", "G90", f"M220 S{SPEED} ; print speed for this design", "G28 ; home with the head empty",
              f"G1 Z{TC['safe_z']:.2f} F{Z_F}", "M400", "M117 Drawing"]
    elif no_home:
        g += ["; NO HOMING: only for a printer that is already homed with the pen attached",
              "M104 S0", "M140 S0", "M107", "G21", "G90", f"M220 S{SPEED} ; print speed for this design", f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F{Z_F} ; lift off the paper first",
              "G28 X Y ; re-home X/Y only (Z untouched), in case the X/Y motors were off"]
    elif not HOME_PAUSE:
        g += ["; BEFORE STARTING: pen cartridge ON (cap off!), card in the frame. Homes with the pen on and starts",
              "; drawing straight away: NO pause after homing (design option home_pause: false)",
              "M104 S0", "M140 S0", "M107", "G21", "G90", f"M220 S{SPEED} ; print speed for this design", "G28 ; home with the pen on",
              f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F{Z_F} ; straight back up, clear of the frame", "M400", "M117 Drawing"]
    else:
        g += ["; BEFORE STARTING: cartridge OFF (G28 raises the bed to nozzle height). Card in the frame.",
              "M104 S0", "M140 S0", "M107", "G21", "G90", f"M220 S{SPEED} ; print speed for this design", "G28 ; home with the cartridge off",
              f"G1 Z{CARD_Z + 45 + OZ:.2f} F{Z_F}", "M400", f"M117 Attach {first_pen} pen, Resume",
              f"@pause ; snap {first_pen} pen cartridge on (cap off!), then press Resume", f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F{Z_F}"]
    cur, lifts, travel, drags, drag_mm = None, 0, 0.0, 0, 0.0
    k = 0
    loaded = None if first is not None else "manual"   # None = empty head, "manual" = a pen put on by hand, int = port
    for gi, (col, grp) in enumerate(zip(order, groups)):
        t = TARGET[gi]
        prev = nice(order[gi - 1]) if gi > 0 else None
        if (gi > 0 or t is not None) and not (t is not None and loaded == t):
            if gi > 0 and (t is not None or isinstance(loaded, int)):
                g.append(f"; ===== TOOL CHANGE: {prev} -> {nice(col)} =====")
            if gi > 0:
                g.append(f"G1 Z{z_up:.2f} F{Z_F}")
            cx, cy = m((AREA[0] + AREA[2]) / 2, AREA[1])
            if isinstance(loaded, int):
                g += toolchanger.park(TC, loaded, TRAVEL_F)
                loaded = None
            if loaded == "manual" and t is None:
                g += [f"; ===== PEN CHANGE: {prev} -> {nice(col)} =====",
                      f"G1 Z{CARD_Z + 45 + OZ:.2f} F{Z_F}",
                      f"G0 X{cx:.2f} Y{cy:.2f} F{TRAVEL_F} ; front centre, easy to reach",
                      "M400", f"M117 Put in the {nice(col)} pen, Resume",
                      f"@pause ; swap the {prev} pen for the {nice(col)} pen (same plunger, cap off), then press Resume"]
            elif loaded == "manual":
                g += [f"G1 Z{max(CARD_Z + 45 + OZ, TC['safe_z']):.2f} F{Z_F}",
                      f"G0 X{cx:.2f} Y{cy:.2f} F{TRAVEL_F} ; front centre, easy to reach",
                      "M400", f"M117 Take the {prev} pen off, Resume",
                      f"@pause ; take the {prev} pen cartridge OFF the head (the head must be empty for the tool changer), then press Resume"]
                loaded = None
            if loaded is None and t is not None:
                g += toolchanger.pick(TC, t, TRAVEL_F)
                loaded = t
            elif loaded is None:
                g += [f"G1 Z{max(CARD_Z + 45 + OZ, TC['safe_z']):.2f} F{Z_F}",
                      f"G0 X{cx:.2f} Y{cy:.2f} F{TRAVEL_F} ; front centre, easy to reach",
                      "M400", f"M117 Put on the {nice(col)} pen, Resume",
                      f"@pause ; snap the {nice(col)} pen cartridge on (cap off!), then press Resume"]
                loaded = "manual"
            set_tool(t)
            g.append(f"G1 Z{CARD_Z + APPROACH + OZ + TD[2]:.2f} F{Z_F}")
            cur = None
        if args.by_colour:
            g.append(f"; ===== COLOUR {gi + 1}/{len(order)}: {nice(col)} [{base(col)}] ({sum(1 for q in grp if q != 'DIP')} lines) =====")
        d = DIPS[gi]
        for pl in grp:
            if pl == "DIP" and d["manual"]:
                cx, cy = m((AREA[0] + AREA[2]) / 2, AREA[1])
                g += [f"; ----- dip {nice(col) if col != 'all' else 'pen'} by hand -----",
                      f"G1 Z{z_up:.2f} F{Z_F}", f"G1 Z{CARD_Z + 45 + OZ:.2f} F{Z_F}",
                      f"G0 X{cx:.2f} Y{cy:.2f} F{TRAVEL_F} ; front centre, easy to reach",
                      "M400", f"M117 Dip the {nice(col) if col != 'all' else 'pen'}, Resume",
                      f"@pause ; dip the {nice(col) if col != 'all' else 'pen'} (pen stays on the head), then press Resume",
                      f"G1 Z{CARD_Z + APPROACH + OZ + TD[2]:.2f} F{Z_F}"]
                travel += math.dist(cur, (cx - OX, cy - OY)) * 2 if cur is not None else 0
                cur = None
                continue
            if pl == "DIP":
                zs = CARD_Z + OZ + TD[2]
                wx, wy = m(d["x"], d["y"])
                g += [f"; ----- dip {nice(col) if col != 'all' else 'pen'} in the well -----",
                      f"G1 Z{z_up:.2f} F{Z_F}", f"G1 Z{zs + d['rim'] + 3:.2f} F{Z_F} ; clear the well's rim",
                      f"G0 X{wx:.2f} Y{wy:.2f} F{TRAVEL_F}", f"G1 Z{zs + d['floor'] - PEN_DOWN:.2f} F{Z_F} ; down to the floor"]
                if d["stir"] > 0:
                    g += [f"G1 X{m(d['x'] + d['stir'] * math.cos(a / 8 * math.pi), d['y'] + d['stir'] * math.sin(a / 8 * math.pi))[0]:.2f} "
                          f"Y{m(d['x'] + d['stir'] * math.cos(a / 8 * math.pi), d['y'] + d['stir'] * math.sin(a / 8 * math.pi))[1]:.2f} F600"
                          for a in range(17)] + [f"G1 X{wx:.2f} Y{wy:.2f} F600"]
                g += ["G4 P500", f"G1 Z{zs + d['floor'] + 3:.2f} F120 ; slowly out of the tea"]
                if d["drip"] > 0:
                    g.append(f"G4 P{int(d['drip'] * 1000)} ; let it drip")
                g.append(f"G1 Z{zs + d['rim'] + 3:.2f} F{Z_F}")
                travel += math.dist(cur, (d["x"], d["y"])) * 2 if cur is not None else 0
                cur = None
                continue
            k += 1
            if k % 500 == 0:
                progress(p0 + (p1 - p0) * k / len(S), "Writing G-code" + (" (no-home version)" if no_home else ""))
            gap = math.dist(cur, pl[0]) if cur is not None else None
            joined = gap is not None and gap < JOIN_TOL
            if gap is not None and not joined and gap <= DRAG:
                # short gap: keep the pen down and draw straight to the next line
                x0, y0 = m(*pl[0])
                g.append(f"G1 X{x0:.2f} Y{y0:.2f} F{DRAW_F} ; drag {gap:.2f} mm, pen stays down")
                drags += 1
                drag_mm += gap
                joined = True
            if not joined:
                if cur is not None:
                    g.append(f"G1 Z{z_up:.2f} F{Z_F}")
                    travel += math.dist(cur, pl[0])
                x0, y0 = m(*pl[0])
                g += [f"; line {k}", f"G0 X{x0:.2f} Y{y0:.2f} F{TRAVEL_F}"]
                if cur is None:
                    g.append(f"G1 Z{z_up:.2f} F{Z_F}")
                g.append(f"G1 Z{z_down:.2f} F{Z_F}")
                lifts += 1
            g += [f"G1 X{m(x, y)[0]:.2f} Y{m(x, y)[1]:.2f} F{DRAW_F}" for x, y in pl[1:]]
            cur = pl[-1]
    g += [f"G1 Z{z_up:.2f} F{Z_F}", f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F{Z_F}"]
    if isinstance(loaded, int):
        g += toolchanger.park(TC, loaded, TRAVEL_F)
    set_tool(None)
    g += [f"G0 X{BED[0]:.2f} Y{BED[1]:.2f} F{TRAVEL_F} ; park top-right",
          "M400", "M84 X Y ; X/Y motors off (Z stays on)", "M117 Drawing done"]
    part = "_part" if ONLY else ""
    out = f"{name}_pen{part}_nohome.gcode" if no_home else f"{name}_pen{part}.gcode"
    open(os.path.join(HERE, out), "w").write("\n".join(g) + "\n")
    est = (draw_len + drag_mm) / DRAW_F + travel / TRAVEL_F + lifts * 2 * (PEN_UP + PEN_DOWN) / 300  # Ender 5 Z max ~5 mm/s
    est += sum(1 for gr, d in zip(groups, DIPS) if d and not d["manual"] for q in gr if q == "DIP") * 0.25  # each dip: up/down past the rim, stir, slow lift, drip (~15 s)
    print(f"wrote {out}: {lifts} pen-downs, {draw_len / 1000:.1f} m drawn, {travel / 1000:.1f} m travel, "
          f"~{est * 1.3:.0f} min (incl. ~30 % for short-segment slowdowns)"
          + (f", {DIP_COUNT} dips" if DIP_COUNT else "") + (" (pauses: add your own time)" if any(d and d["manual"] for d in DIPS) else "")
          + (f"; {drags} gaps up to {DRAG:g} mm dragged without lifting ({drag_mm / 1000:.2f} m)" if drags else ""))


variants = [False, True] if args.both else [args.no_home]
for vi, nh in enumerate(variants):
    build(nh, GCODE_AT + (PREVIEW_AT - GCODE_AT) * vi / len(variants), GCODE_AT + (PREVIEW_AT - GCODE_AT) * (vi + 1) / len(variants))
if ONLY:   # a part of the plan: no preview (the design's own preview stays)
    progress(100, "Done")
    sys.exit(0)
progress(PREVIEW_AT, "Drawing the preview")

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ca = FIX["card_area"]
    fig, ax = plt.subplots(figsize=(12, 8.6))
    ax.add_patch(plt.Rectangle((ca["x0"], ca["y0"]), ca["x1"] - ca["x0"], ca["y1"] - ca["y0"], fill=False, ec="#999"))
    ax.add_patch(plt.Rectangle((PW["x0"], PW["y0"]), PW["x1"] - PW["x0"], PW["y1"] - PW["y0"], fill=False, ec="#d55", ls="--"))
    if PA:
        ax.add_patch(plt.Rectangle((PA["x0"], PA["y0"]), PA["x1"] - PA["x0"], PA["y1"] - PA["y0"], fill=False, ec="#2a2", ls=":"))
    from matplotlib.collections import LineCollection  # one batch per pen: much faster than a plot per line
    done = 0
    for col, grp in zip(order, groups):
        grp = [pl for pl in grp if pl != "DIP"]
        ax.add_collection(LineCollection(grp, colors="#123" if col in ("all",) or base(col) in BLACK else base(col), linewidths=0.4))
        done += len(grp)
        progress(PREVIEW_AT + (88 - PREVIEW_AT) * done / len(S), "Drawing the preview")
    for d in DIPS:
        if d and not d["manual"]:
            ax.add_patch(plt.Circle((d["x"], d["y"]), 10, fill=False, ec="#a0703f", ls="--"))
            ax.text(d["x"], d["y"], "well", ha="center", va="center", fontsize=8, color="#a0703f")
    ax.autoscale_view()
    progress(90, "Saving the preview")
    ax.set_title(f"{name}: card (grey), paint window (red dashed), printable area (green)")
    ax.set_aspect("equal")
    ax.axis("off")
    png = f"{name}_pen_preview.png"
    plt.savefig(os.path.join(HERE, png), dpi=170, bbox_inches="tight")
    print("wrote", png)
    progress(100, "Done")
except ImportError:
    pass
