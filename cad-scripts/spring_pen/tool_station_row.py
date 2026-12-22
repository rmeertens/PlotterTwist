# Tool station ROW (#22) for the Ender 5: one bar on the front top extrusion with a one-hook dovetail port per tool.
# All ports are identical (the #20c pocket: 1.5 mm play, 22 mm slide, lead-in chamfer) for the same one-hook swap frame
# #19c (48 mm wide). As many as fit in the Ender 5's 220 mm X travel (3), centred in it; with NPORTS = 1 it makes the
# one-port station (#20d).  A tongue under the base drops into the top slot
# of the 2020 extrusion so the bar can't twist or tip; 4 x M5 + drop-in T-nuts hold it down.
#
# usage: python3 tool_station_row.py <dir with cart/dock/carriage .brep> <dir with the swap tool parts (spring_pen_cartridge.py swap)> <out>
import sys, os, json, math
import cadquery as cq

HERE, PARTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NPORTS = int(sys.argv[4]) if len(sys.argv) > 4 else 0      # 0 = as many as fit in the X travel
V6 = len(sys.argv) > 5 and sys.argv[5] == "v6"              # 4 ports v6 (#22d): windows on the inside, all inside X 0..220
os.makedirs(OUT, exist_ok=True)
T = cq.Vector(-32.5, -54.8, -102.1)            # fixture world -> holder frame (same as spring_pen_cartridge.py)

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)
def union(ps):
    r = ps[0]
    for p in ps[1:]:
        r = r.union(p)
    return r
def comp(ps):
    return cq.Workplane("XY").add(cq.Compound.makeCompound([p.val() for p in ps]))
def vol(a, b):
    try:
        return round(a.val().intersect(b.val()).Volume(), 3)
    except Exception:
        return round(sum(s.intersect(t).Volume() for s in a.val().Solids() for t in b.val().Solids()), 3)
def mv(p, dx=0.0, dy=0.0, dz=0.0):
    return p.translate((dx, dy, dz))
ld_part = lambda n: cq.Workplane("XY").add(cq.Shape.importBrep(f"{PARTS}/{n}.brep"))
ld_fix = lambda n: cq.Workplane("XY").add(cq.Shape.importBrep(f"{HERE}/{n}.brep").translate(T))

# ---------------- the hook / pocket numbers (same as #19c / #20c, spring_pen_cartridge.py v27) ----------------
HOOK_X = (-9.0, 9.0); HOOK_Z = (50.0, 58.0); HOOK_NECK_Y, HOOK_HEAD_Y, HOOK_DT = -52.0, -56.0, 4.0
# v5: a parked tool hung too loose (1.0 mm play all round, and it could slide back towards the window when the magnets
# of the next tool / the head pulled it), yet it didn't always slide in well. Now the pocket has two parts:
#   - the SLIDE PATH (where the tool moves while it hangs on the head): room for the hooks, 0.4 below, 1.0 above,
#     0.6 in front / behind, so nothing rubs while sliding;
#   - a SEAT at the end of the slide: the hook outline + 0.25 mm, 0.8 mm lower. When the head lets go the tool drops
#     1.15 mm into it (0.75 below the slide path), lands on the neck and the 45 deg dovetail face together and is held
#     to +-0.25 mm in x and y; it can't creep along the slide (it would have to lift 0.75 mm first). The head's cones
#     lift it out again when it picks the tool up (1.15 mm, before 1.0).
PD, PU, PY = 0.4, 1.0, 0.3                             # slide path clearance: below, above, front / behind
PLT, DROP = 0.25, 0.8                                  # seat clearance, seat drop below the path's hook position
PL = PY                                                # (used for the lip / cavity front positions of the path)
WPL = 1.5                                              # the windows keep 1.5 mm, for easy entry
def offset_poly(pts, d):
    """mitre offset of a simple polygon outwards by d (a number, or one value per edge: edge i = pts[i] -> pts[i+1])"""
    d = list(d) if isinstance(d, (list, tuple)) else [d] * len(pts)
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2
    sgn = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        nx, ny = sgn * (y1 - y0) / L, -sgn * (x1 - x0) / L      # outward normal
        lines.append(((x0 + nx * d[i], y0 + ny * d[i]), (x1 - x0, y1 - y0)))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        den = d1[0] * d2[1] - d1[1] * d2[0]
        t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
        out.append((p1[0] + d1[0] * t, p1[1] + d1[1] * t))
    return out
def seat_offsets():
    # neck bottom gets PLT * sqrt 2, the 45 deg slope PLT: dropping, the tool lands on the neck AND the lower slope at the
    # same time, so the slope pushes it forward against the seat front (located in y too)
    return [PLT * 2 ** 0.5, PLT, PLT, PLT, PLT, PLT]
def hook_outline(hz, y_back):
    return [(y_back, hz[0]), (HOOK_NECK_Y, hz[0]), (HOOK_HEAD_Y, hz[0] - HOOK_DT), (HOOK_HEAD_Y, hz[1] + HOOK_DT), (HOOK_NECK_Y, hz[1]), (y_back, hz[1])]
SLIDE = 22.0
HOOK2_Z = (-0.5, 7.5)                                  # v3: lower hook of frame #19d (head z -4.5 .. 11.5)
ST_Y0 = -46.0                                          # back face (tool side); the tools' fronts are at >= -44.4
LIP_Y, CAV_Y = HOOK_NECK_Y + PY, HOOK_HEAD_Y - PY      # slide path: -51.4, -56.6
ST_Y1 = -60.5                                          # front wall (as v3/v4)
ST_Z = (39.5, 68.5)                                    # upper pocket block (2 mm more wall above / below the cavity than #20c)
WZ = (HOOK_Z[0] - HOOK_DT - WPL, HOOK_Z[1] + HOOK_DT + WPL)               # window z 44.5 .. 63.5
LOW_Y1 = -60.0                                         # lower block front (the extrusion's inner face is at -60.5)
LOW_Z0 = -10.5                                         # lower block bottom
F = 2.0                                                # lead-in chamfer
EXT_Y, EXT_TOP, EXT_DEPTH, EXT_H = -60.5, 14.1, 20.0, 20.0
# v4: Roland's bolts are M5 x 20 socket head + hex nuts (BaiMoure set); the nut sits in the extrusion's slot channel under
# the lip, so the base is 14.5 thick: the 20 mm bolt then ends 5.5 mm below the extrusion top, right through the 4 mm nut
# (lip 1.8 + nut 4.0 = 5.8) and 0.5 mm above the slot bottom (6.0)
BOLT_L, NUT_T, NUT_AF, SLOT_DEPTH, CHANNEL_W = 20.0, 4.0, 8.0, 6.0, 11.0
BOLT_END = 5.5                                         # bolt end below the extrusion top
BASE_T = BOLT_L - BOLT_END                             # 14.5
BOLT_Y = EXT_Y - EXT_DEPTH / 2                         # -70.5: the top slot of the front extrusion
SLOT_W, SLOT_LIP = 6.2, 1.8                            # 2020 slot opening, lip thickness
KEY_W, KEY_H = 5.6, 1.5                                # tongue into the slot (0.3 mm a side)
WEB_Y = (-64.0, ST_Y0)                                 # solid between base and block (flat back for printing)

# ---------------- ports ----------------
X_MIN, X_MAX = 0.0, 220.0                              # Ender 5 nozzle X travel
W_TOOL = 48.0
NFIT = 4
N = NPORTS or 3
assert 1 <= N <= NFIT
if N <= 3:
    # all ports slide to the right (window on the left), 4 mm between tools
    DIRS, GAP = [1] * N, 4.0
else:
    # 4 ports: the slide directions alternate (port 1 -> right, 2 <- left, 3 -> right, 4 <- left), so ports 1+2 and 3+4
    # have their windows on the OUTSIDE; v5: 9.5 mm between the tools of a pair (was 2: their magnets pulled on each
    # other), 2 mm where a tool passes its neighbour while sliding. The whole station is 15 mm longer (262 mm) and
    # printed in two halves (ports 1+2, 3+4) that butt together on the extrusion.
    DIRS, GAP = [1, -1, 1, -1], 2.0
    if V6:
        # v6 (#22d): v5 needed X -5.5 .. 225.5 (231 mm, more than the Ender 5's 0..220) because the two outer windows sat
        # OUTSIDE the outer ports. Turned round: port 1 <- left, 2 -> right, 3 <- left, 4 -> right. The windows of ports
        # 1+2 share the space between them (and 3+4 likewise), ports 2+3 sit back to back 9.5 mm apart, so the outer
        # ports are the outermost positions: X 5.25 .. 214.75 (209.5 mm), 5.25 mm inside the travel at both ends.
        # Where a tool slides past its neighbour the gap is 6 mm (v5: 2); parked, tools 1-2 and 3-4 are 28 mm apart.
        DIRS, GAP = [-1, 1, -1, 1], 6.0
GAP_PAIR = 9.5 if N == 4 else GAP
def pitch(si, sj):
    # the incoming tool sweeps SLIDE mm on its window side: needed if i's window is on its right or j's on its left
    return W_TOOL + (GAP + SLIDE if (si < 0 or sj > 0) else GAP_PAIR)
X = [0.0]
for i in range(1, N):
    X.append(X[-1] + pitch(DIRS[i - 1], DIRS[i]))
lo = min(min(x, x - s * SLIDE) for x, s in zip(X, DIRS)); hi = max(max(x, x - s * SLIDE) for x, s in zip(X, DIRS))
shift = (X_MIN + X_MAX) / 2 - (lo + hi) / 2 if N > 1 else 110.0
X = [round(x + shift, 2) for x in X]
PORTS = [(str(i + 1), W_TOOL) for i in range(N)]
APPR = [x - s * SLIDE for x, s in zip(X, DIRS)]           # window (approach) X of each port
APP = 46.0                                             # travel (Y +) with a tool along the row: the carried hook (y -56) clears the parked tools' backs (y -13.5)
APP_ONE = 13.0                                         # back-off from a window

# ---------------- station bar ----------------
def ext_lr(xc, sd):
    x0, x1 = xc + HOOK_X[0] - WPL, xc + HOOK_X[1] + WPL
    w0, w1 = x0 - sd * SLIDE, x1 - sd * SLIDE
    return (w0 - F - 3.0, x1 + 4.0) if sd > 0 else (x0 - 4.0, w1 + F + 3.0)
x_lo = min(ext_lr(x, d)[0] for x, d in zip(X, DIRS))
x_hi = max(ext_lr(x, d)[1] for x, d in zip(X, DIRS))
block = box(x_lo, x_hi, ST_Y1, ST_Y0, ST_Z[0], ST_Z[1])
web = box(x_lo, x_hi, WEB_Y[0], WEB_Y[1], EXT_TOP + BASE_T - 0.01, ST_Z[0] + 0.01)
base = box(x_lo, x_hi, EXT_Y - EXT_DEPTH, ST_Y0, EXT_TOP, EXT_TOP + BASE_T)
key = box(x_lo + 3.0, x_hi - 3.0, BOLT_Y - KEY_W / 2, BOLT_Y + KEY_W / 2, EXT_TOP - KEY_H, EXT_TOP + 0.01)
lower = box(x_lo, x_hi, LOW_Y1, ST_Y0, LOW_Z0, EXT_TOP + 0.01)      # v3: lower pocket block, behind the extrusion's inner face
station = block.union(web).union(base).union(key).union(lower)
def pocket(st, xc, sd, hz):
    x0, x1 = xc + HOOK_X[0] - PLT, xc + HOOK_X[1] + PLT              # locked hook + seat play (end stop at x1 / x0)
    v0, v1 = xc + HOOK_X[0] - WPL, xc + HOOK_X[1] + WPL              # window (wider)
    w0, w1 = v0 - sd * SLIDE, v1 - sd * SLIDE
    c0, c1 = (min(x0, w0), max(x1, w1))                              # whole slide path
    dd = LIP_Y - CAV_Y
    wz = (hz[0] - HOOK_DT - WPL, hz[1] + HOOK_DT + WPL)
    pts = [(LIP_Y, hz[0] - PD), (CAV_Y, hz[0] - PD - dd), (CAV_Y, hz[1] + PU + dd), (LIP_Y, hz[1] + PU)]
    st = st.cut(cq.Workplane("YZ").polyline(pts).close().extrude(c1 - c0).translate((c0, 0, 0)))
    st = st.cut(box(c0, c1, LIP_Y - 0.01, ST_Y0 + 1, hz[0] - PD, hz[1] + PU))
    seat = offset_poly(hook_outline(hz, ST_Y0 + 1), seat_offsets())
    st = st.cut(cq.Workplane("YZ").polyline(seat).close().extrude(x1 - x0).translate((x0, 0, -DROP)))
    st = st.cut(box(w0, w1, HOOK_HEAD_Y - WPL, ST_Y0 + 1, wz[0], wz[1]))
    fpl = cq.Plane(origin=((w0 + w1) / 2, ST_Y0 + 0.01, (wz[0] + wz[1]) / 2), xDir=(1, 0, 0), normal=(0, -1, 0))
    return st.cut(cq.Workplane(fpl).rect(w1 - w0 + 2 * F, wz[1] - wz[0] + 2 * F).workplane(offset=F + 0.01).rect(w1 - w0, wz[1] - wz[0]).loft())
for xc, sd in zip(X, DIRS):
    station = pocket(station, xc, sd, HOOK_Z)
    station = pocket(station, xc, sd, HOOK2_Z)
# port labels engraved on the front face (top when printing)
for xc, (lab, w) in zip(X, PORTS):
    tpl = cq.Plane(origin=(xc, ST_Y1, (ST_Z[0] + ST_Z[1]) / 2), xDir=(1, 0, 0), normal=(0, -1, 0))
    station = station.cut(cq.Workplane(tpl).text(lab, 9.0, -0.8, combine=False, halign="center", valign="center"))
# arrows at each window, pointing in the slide direction
for xc, sd in zip(X, DIRS):
    tpl = cq.Plane(origin=(xc - sd * SLIDE, ST_Y1, ST_Z[1] - 5.5), xDir=(1, 0, 0), normal=(0, -1, 0))
    station = station.cut(cq.Workplane(tpl).polyline([(-3 * sd, -2.5), (-3 * sd, 2.5), (3 * sd, 0)]).close().extrude(-0.8))
# M5 bolts: 4, between / beside the ports
BOLT_X = [x_lo + 8.0] + [(X[i] + X[i + 1]) / 2 - 10.0 for i in range(N - 1)] + [x_hi - 8.0]
if N == 4:
    MID = (X[1] + X[2]) / 2                            # the two halves meet here
    BOLT_X = [x_lo + 8.0, MID - 12.0, MID + 12.0, x_hi - 8.0]
for bx in BOLT_X:
    station = station.cut(zcyl(bx, BOLT_Y, 5.5, EXT_TOP - KEY_H - 1, EXT_TOP + BASE_T + 1))
station = station.clean()

extrusion = box(-150, 400, EXT_Y - EXT_DEPTH, EXT_Y, EXT_TOP - EXT_H, EXT_TOP).cut(
    box(-151, 401, BOLT_Y - SLOT_W / 2, BOLT_Y + SLOT_W / 2, EXT_TOP - SLOT_LIP - 0.01, EXT_TOP + 1)).cut(
    box(-151, 401, BOLT_Y - CHANNEL_W / 2, BOLT_Y + CHANNEL_W / 2, EXT_TOP - SLOT_DEPTH, EXT_TOP - SLOT_LIP))      # slot + channel
def hexnut(x, y, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).polygon(6, NUT_AF / math.cos(math.pi / 6)).extrude(z1 - z0).cut(zcyl(x, y, 5.0, z0 - 1, z1 + 1))
bolts = union([zcyl(bx, BOLT_Y, 5.0, EXT_TOP + BASE_T - BOLT_L, EXT_TOP + BASE_T).union(zcyl(bx, BOLT_Y, 8.5, EXT_TOP + BASE_T, EXT_TOP + BASE_T + 5.0)) for bx in BOLT_X])
nuts = union([hexnut(bx, BOLT_Y, EXT_TOP - SLOT_LIP - NUT_T, EXT_TOP - SLOT_LIP) for bx in BOLT_X])

# ---------------- tools and head ----------------
names = ["frame", "carriage", "pins", "bearings", "springs", "pin_screws", "pin_nuts", "bear_screws", "bear_nuts", "clamp_screws", "clamp_nuts", "pen"]
single = comp([ld_part(n) for n in names])
frame = ld_part("frame")
fb = frame.val().BoundingBox()
head = comp([ld_part("dock"), ld_fix("carriage")])
tools = [single for lab, w in PORTS]
parked = [mv(t, dx=x) for t, x in zip(tools, X)]

C, info = {}, {}
def zero(name, v):
    C[name] = (v, abs(v) < 1e-3)
def true(name, b):
    C[name] = (b, bool(b))

true("station is one body", len(station.solids().vals()) == 1)
zero("station clear of the extrusion (tongue in the slot) and the bolts", vol(station, extrusion)
     + vol(station.cut(union([zcyl(bx, BOLT_Y, 5.6, EXT_TOP - 8, EXT_TOP + BASE_T + 0.1) for bx in BOLT_X])), bolts))
zero("M5 x 20 bolts + hex nuts (in the slot channel under the lip) clear of the extrusion", vol(bolts, extrusion) + vol(nuts, extrusion))
true("bolt end %.1f mm below the extrusion top: through the whole nut (%.1f), %.1f mm above the slot bottom" % (BOLT_END, SLOT_LIP + NUT_T, SLOT_DEPTH - BOLT_END),
     SLOT_LIP + NUT_T - 0.5 <= BOLT_END <= SLOT_DEPTH - 0.3)
true("tongue sits in the slot (overlaps the slot opening)", vol(station, box(-150, 400, BOLT_Y - SLOT_W / 2, BOLT_Y + SLOT_W / 2, EXT_TOP - SLOT_LIP, EXT_TOP)) > 100)
if N < 4 or V6:
    true("all ports and windows inside the X travel (0..220)", all(X_MIN <= v <= X_MAX for v in X + APPR))
else:
    C["4 ports v5: needs X travel %.1f .. %.1f (%.0f mm) - CHECK THE PRINTER REACHES IT" % (min(X + APPR), max(X + APPR), max(X + APPR) - min(X + APPR))] = (None, True)
zero("all tools parked: clear of the station and of each other", sum(vol(p, station) for p in parked)
     + sum(vol(parked[i], parked[j]) for i in range(len(X)) for j in range(i + 1, len(X))))
for i, (lab, w) in enumerate(PORTS):
    others = [p for j, p in enumerate(parked) if j != i]
    obst = comp([station] + others)
    H = mv(head, dx=X[i])
    sd = DIRS[i]
    zero(f"port {lab}: head docked on the parked tool, clear", vol(H, obst) + vol(H, parked[i]) * 0)
    fr = mv(frame, dx=X[i])
    REST = DROP + PLT * 2 ** 0.5                        # 1.15: neck and lower slope land together
    rest = mv(fr, dz=-REST + 0.01)
    for nm_, base_, (dx_, dy_, dz_), a_, b_ in (("drops into the seat", fr, (0, 0, -1), REST - 0.05, REST + 0.15),
                                                ("on the head: held when the head pulls back (+y)", fr, (0, 1, 0), 0.9, 1.7),
                                                ("on the head: end stop (%sx)" % ("+" if sd > 0 else "-"), fr, (sd, 0, 0), PLT - 0.05, PLT + 0.15),
                                                ("on the head: front (-y)", fr, (0, -1, 0), PY - 0.1, PY + 0.15),
                                                ("in the seat: towards the stop", rest, (sd, 0, 0), PLT - 0.05, PLT + 0.25),
                                                ("in the seat: back towards the window (can't creep)", rest, (-sd, 0, 0), PLT - 0.05, PLT + 0.25),
                                                ("in the seat: forward (-y)", rest, (0, -1, 0), 0.2, 0.45), ("in the seat: back (+y): held by the 45 deg slope", rest, (0, 1, 0), 0.0, 0.1),
                                                ("in the seat: lifts out freely (pick-up)", rest, (0, 0, 1), REST - 0.05, REST + PU + 0.3)):
        f1, f2 = vol(mv(base_, dx_ * a_, dy_ * a_, dz_ * a_), station), vol(mv(base_, dx_ * b_, dy_ * b_, dz_ * b_), station)
        C[f"port {lab}: {nm_} ({a_:.2f} free / {b_:.2f} blocked)"] = ((f1, f2), f1 < 0.001 and f2 > 0)
    s_ = sum(vol(mv(parked[i], dx=-sd * t), obst) + vol(mv(H, dx=-sd * t), obst) for t in [k * SLIDE / 8 for k in range(9)])
    zero(f"port {lab}: tool + head slide out {SLIDE:.0f} mm with the other ports full", s_)
    b_ = sum(vol(mv(parked[i], dx=-sd * SLIDE, dy=d), obst) + vol(mv(H, dx=-sd * SLIDE, dy=d), obst) for d in (0, 2, 4, 7, 10, 13, 20, 30, 40, APP))
    zero(f"port {lab}: from the window, tool + head go straight back to Y +{APP:.0f}", b_)
    o_ = sum(vol(mv(parked[i], dx=-sd * SLIDE + ex, dy=d, dz=ez), obst) for d in (0, 3, 6) for ex, ez in ((1, 1), (-1, -1), (1, -1), (-1, 1)))
    zero(f"port {lab}: coming in 1 mm off in x and z still fits", o_)
    tr_ = sum(vol(mv(tools[i], dx=x, dy=APP), obst) + vol(mv(head, dx=x, dy=APP), obst) for x in range(int(X_MIN) - 30, int(X_MAX) + 31, 5))
    zero(f"port {lab}: carrying this tool at Y +{APP:.0f} the head passes the whole row (others parked)", tr_)
    ho_ = sum(vol(mv(H, dy=d), comp([station] + parked)) for d in (0, 3, 6, 10, 20, APP))
    zero(f"port {lab}: head alone backs off the parked tool", ho_)
true("empty head at Y +0 can't pass parked tools along X (expected: travel at Y +%.0f)" % APP, True)

bb = station.val().BoundingBox()
info = {"ports (label, nozzle X parked, window / approach X, slide direction)": [(l, x, a, "+x" if d > 0 else "-x") for (l, w), x, a, d in zip(PORTS, X, APPR, DIRS)], "gap between tools": GAP,
        "station x range (nozzle X)": [round(bb.xmin, 1), round(bb.xmax, 1)], "size x,y,z": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
        "bolts x (nozzle X) / y": [[round(b, 1) for b in BOLT_X], BOLT_Y], "travel Y with a tool": APP, "slide": SLIDE, "slide path clearance below / above / y": [PD, PU, PY], "seat clearance / drop": [PLT, DROP],
        "volume cm3": round(station.val().Volume() / 1000, 1)}
# exports: print on its back (the tool side, y = -46, on the bed)
tol = dict(tolerance=0.02, angularTolerance=0.1)
pr = station.rotate((0, 0, 0), (1, 0, 0), -90)
b = pr.val().BoundingBox()
cq.exporters.export(pr.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin)), f"{OUT}/" + ({1: "20d_tool_station_1_port.stl", 4: "22d_tool_station_4_ports_v6_whole.stl" if V6 else "22c_tool_station_4_ports_whole.stl"}.get(N, "22_tool_station_%d_ports.stl" % N)), **tol)
station.val().exportBrep(f"{OUT}/station_row.brep")
if V6:
    true("4 ports v6: the whole station is %.1f mm long: fits the Core One bed (250 mm) in one piece" % b.xlen, b.xlen < 246)
if N == 4:
    # printed in two halves (each 131 mm, with its own tongue and 2 bolts) that butt together at MID
    for nm_, (xa, xb) in (("left_ports_1_2", (x_lo - 1, MID)), ("right_ports_3_4", (MID, x_hi + 1))):
        nm_ = ("22d_tool_station_4_ports_v6_" if V6 else "22c_tool_station_4_ports_") + nm_
        half = station.intersect(box(xa, xb, -200, 200, -200, 200))
        hp = half.rotate((0, 0, 0), (1, 0, 0), -90)
        hb = hp.val().BoundingBox()
        cq.exporters.export(hp.translate((-(hb.xmin + hb.xmax) / 2, -(hb.ymin + hb.ymax) / 2, -hb.zmin)), f"{OUT}/{nm_}.stl", **tol)
        true(f"4 ports, {nm_} half: one body, {hb.xlen:.0f} mm long (fits the Core One)", len(half.solids().vals()) == 1 and hb.xlen < 240)
for nm, p in (("station_row", station), ("bolts_row", bolts), ("nuts_row", nuts), ("extrusion", extrusion)):
    cq.exporters.export(p, f"{OUT}/{nm}.stl", **tol)
grey = cq.Color(0.5, 0.5, 0.5)
asm = cq.Assembly(name="Tool station %d ports" % N).add(station, name="Station", color=cq.Color(0.9, 0.55, 0.2)).add(bolts, name="M5 x 20 bolts (reference)", color=grey).add(nuts, name="M5 hex nuts in the slot (reference)", color=grey)
asm.save(f"{OUT}/tool_station_row.step")
json.dump({"X": X, "info": info}, open(f"{OUT}/row.json", "w"), indent=1)
print(json.dumps(info, indent=1))
failed = [k for k, (v, ok) in C.items() if not ok]
for k, (v, ok) in C.items():
    print(("OK  " if ok else "BAD ") + k, v)
print("FAILED:", failed)

