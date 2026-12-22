"""The build, step by step: which parts are there, which are added, in which order, and the way each one goes in.
build.py checks exactly these moves for collisions and the pictures are drawn from the same data."""
import numpy as np
from geometry import tr, rot, aim, AY, twist_at

I = np.eye(4)
FX, FY = 14.5, 21.4                       # holder frame -> fixture frame at printer X/Y 0 (data/calibration.json; tip at printer Y - 7.1)


class Step:
    def __init__(s, id, title): s.id, s.title, s.have, s.adds, s.allow, s.keys = id, title, [], [], [], []

    def has(s, *items):
        """items: (id, key, pose)"""
        s.have += [(i, k, T) for i, k, T in items]; return s

    def add(s, items, path, group=None, on=None):
        """path: offsets from the final place, first = where the part starts (the exploded picture), last = in place"""
        s.adds.append(dict(items=[(i, k, T) for i, k, T in items], path=[tuple(p) for p in path] + [(0, 0, 0)], group=group or items[0][0], on=on)); return s

    def ok(s, a, b, why, depth=None):
        """a and b (id prefixes) may overlap: a press fit, or a thread"""
        s.allow.append((a, b, why)); return s

    def key(s, id, at, away, r):
        """a hex key (radius r, 45 mm long) must reach the screw at `at`, coming from direction `away`"""
        s.keys.append((id, at, away, r)); return s


def one(id, key=None, T=I): return (id, key or id, T)


# ---- positions read from the CAD (Fusion scripts; build.py checks that every magnet sits in a pocket)
BASE_MAG = [(7.5, 120), (227.5, 120), (7.5, 182), (227.5, 182)]
FRONT_MAG = [(53.75, 26.25), (117.5, 26.25), (181.25, 26.25)]
FRAME_MAG = [(x, y) for x in (7.9, 227.1) for y in (60.5, 100, 170, 195)] + [(60, 211.5), (117.5, 211.5), (175, 211.5)]
PAL_MAG = [(8.5, 24), (8.5, 42), (226.5, 24), (226.5, 42)]
DOCK_MAG = [(15, 47), (15, 11), (1, 11), (-17, 36)]
CLIPS = [("L", 75), ("L", 145), ("R", 75), ("R", 145)]


def clip_T(side, y): return tr(0, y) if side == "L" else tr(235, y) @ rot([0, 0, 1], 180)


FRONT = [-1 * 0, -1, 0]                   # screw heads on the front point to -y


def front_screw(id, key, x, seat_y, z): return (id, key, aim([0, -1, 0], (x, seat_y, z)))


def nut_y(id, x, y, z): return (id, "nut3", tr(x, y, z) @ rot([1, 0, 0], 90) @ rot([0, 0, 1], 90 * 0))


def mags(pre, pts, z): return [(f"{pre}{i}", "mag6", tr(x, y, z)) for i, (x, y) in enumerate(pts)]


def magsF(pre, y, idx=range(4)): return [(f"{pre}{i}", "mag12", tr(DOCK_MAG[i][0], y, DOCK_MAG[i][1]) @ rot([1, 0, 0], 90)) for i in idx]


BASE = [one("base", "01")] + mags("bm", BASE_MAG + FRONT_MAG, 1.0)
CARDM = [one("cardmod", "02")] + mags("cb", BASE_MAG, 3.0) + mags("ct", FRAME_MAG, 4.0)
FRAME = [one("frame", "03")] + mags("fm", FRAME_MAG, 6.0)
PAL = [one("palette", "04b")] + mags("pb", FRONT_MAG, 3.0) + mags("pt", PAL_MAG, 4.0)
PALF = [one("palframe", "04c")] + mags("pf", PAL_MAG, 6.0)
TRAY = [one("tray", "04")] + mags("tb", FRONT_MAG, 3.0)          # the other way to hold paint: 5 jam jars, on the same three magnets
JARS = [(f"jar{i}", "jar", tr(x, 26.25, 6)) for i, x in enumerate((32.5, 75, 117.5, 160, 202.5))]
CLIPSET = [(f"clip{i}", "05", clip_T(*c)) for i, c in enumerate(CLIPS)]
BED = [one("bed"), one("glass")]
CARR = [one("carriage")]
DOCK_SCREWS = [front_screw("ds0", "m3x10", -7, -10.5, 39), front_screw("ds1", "m3x10", 7, -10.5, 39), front_screw("ds2", "m3x10", -17.38, -7.5, 49.26)]
DOCK = [one("dock", "06b")] + magsF("dm", -10.5)
BRUSH = [one("brush"), one("brush_ferrule"), one("brush_handle")]
PEN = [one("pen95"), one("pen95_tip")]
SWPEN = [one("penswap"), one("penswap_tip")]
CARTMAG = magsF("cm", -13.5)
CART = [one("cart", "07")] + CARTMAG
# plunger #08: collar nut slot at x -(3.5+3.2), screw from -x; bottom nut 1 mm outside the bore, screw from the front corner
PL_NUTS = [("pn0", "nut3", tr(-6.7, AY, 64) @ rot([0, 1, 0], 90)), ("pn1", "nut3", tr(0, AY - 5.93, 13) @ rot([1, 0, 0], 90) @ rot([0, 0, 1], 30))]
PL_SCR = [("pg0", "g3x8", aim([-1, 0, 0], (-11.5, AY, 64))), ("pg1", "g3x5", aim([0, -1, 0], (0, AY - 8.5, 13)))]
PLUNGER = [one("plunger", "08")]
PEN16 = [one("pencart", "16")] + CARTMAG
PC_NUT = [("xn%d" % i, "nut3", tr(0, AY - 6.2 - 1.3, z) @ rot([1, 0, 0], 90)) for i, z in enumerate((24, 38, 52))]
PC_SCR = [front_screw("xs%d" % i, "m3x10", 0, AY - 4.75 - 10, z) for i, z in enumerate((24, 38, 52))]
CARRIAGE18 = [one("carr18", "18g")]
FR19 = [one("fr19", "19f")]
SWMAG = magsF("cm", -13.5, (1, 3))         # 2 of the 4 pockets, diagonally
SW_NUT_P, SW_NUT_B = [one("n_pen0"), one("n_pen1")], [one("n_bear%d" % i) for i in range(4)]
SW_ALL = FR19 + SWMAG + CARRIAGE18 + [one(k + str(i)) for k, n in (("spring", 2), ("pin", 2), ("bearing", 4), ("s_pen", 2), ("n_pen", 2), ("s_pin", 4), ("n_pin", 4), ("g_bear", 4), ("n_bear", 4)) for i in range(n)] + SWPEN
PORTS, ENTR = (5.25, 81.25, 138.75, 214.75), (27.25, 59.25, 160.75, 192.75)
EXT = [("ext", "ext370n", tr(110 - 7 - 185, -70.5, 4.1))]     # front top extrusion in the station frame (x = printer X)
ST = [one("station", "22d")]
STB = [one("m5b%d" % i) for i in range(4)]
STN = [one("m5n%d" % i) for i in range(4)]


def moved(items, T, pre=""): return [(pre + i, k, T @ M) for i, k, M in items]


STEPS = []


def step(id, title):
    s = Step(id, title); STEPS.append(s); return s


# =============== the split versions of the wide A5 parts, for a print bed of 220 mm
s = step("join_base", "Split base plate")
s.has(one("p0", "01a")).add([one("p1", "01b")], [(0, 0, 26)]).add([one("p2", "01c")], [(0, 0, 26)]).add([one("p3", "01d")], [(0, 0, 52)])
s = step("join_card", "Split card holder"); s.has(one("p0", "02a")).add([one("p1", "02b")], [(0, 0, 30)])
s = step("join_frame", "Split frame")                     # glued face down, the way it was printed
s.has(("p0", "03a", rot([1, 0, 0], 180))).add([("p1", "03b", rot([1, 0, 0], 180))], [(0, 0, 30)])
# =============== magnets
s = step("magnets_bed", "Magnets: bed parts")
s.has(one("base", "01")).add(BASE[1:], [(0, 0, 22)], "bm")
s.add([CARDM[0]], [(0, 0, 70)]).add(CARDM[1:5], [(0, 0, -16)], "cb", "cardmod").add(CARDM[5:], [(0, 0, 18)], "ct", "cardmod")
s.add([FRAME[0]], [(0, 0, 128)]).add(FRAME[1:], [(0, 0, -16)], "fm", "frame")
s.free = True                              # glued on the bench, one part at a time: each magnet is checked against its own part
s = step("magnets_palette", "Magnets: palette")
s.has(one("palette", "04b")).add(PAL[1:4], [(0, 0, -16)], "pb").add(PAL[4:], [(0, 0, 14)], "pt")
s.add([PALF[0]], [(0, 0, 50)]).add(PALF[1:], [(0, 0, -14)], "pf", "palframe"); s.free = True
s = step("magnets_tray", "Magnets: jar tray")
s.has(one("tray", "04")).add(TRAY[1:], [(0, 0, -16)], "tb"); s.free = True
s = step("magnets_head", "Magnets: dock and cartridge")
s.has(one("dock", "06b")).add(DOCK[1:], [(0, -22, 0)], "dm").add([one("cart", "07")], [(0, -60, 0)]).add(CARTMAG, [(0, 22, 0)], "cm", "cart"); s.free = True
s = step("magnets_head16", "Magnets: dock and pen holder")
s.has(one("dock", "06b")).add(DOCK[1:], [(0, -22, 0)], "dm").add([one("pencart", "16")], [(0, -60, 0)]).add(CARTMAG, [(0, 22, 0)], "cm", "pencart"); s.free = True

# =============== printer
s = step("hotend_off", "Take the hotend off")
s.has(*CARR); s.sketch = [dict(items=[("hotend", "hotend", tr(0, -27.2, 22))], path=[(0, -62, -6), (0, 0, 0)], group="hotend", on=None)]   # drawn only
s = step("dock", "Bolt on the dock")
s.has(*CARR).add(DOCK, [(0, -45, 0)], "dock").ok("ds", "carriage", "thread in the standoffs / plate")
s.add(DOCK_SCREWS, [(0, -75, 0)], "ds")
for i, x, z in ((0, -7, 39), (1, 7, 39), (2, -17.38, 49.26)): s.key("ds%d" % i, (x, -13.6 if i < 2 else -10.6, z), (0, -1, 0), 1.45)

# =============== bed
s = step("base_clips", "Clip the base plate on")
s.has(*BED).add(BASE, [(0, 0, 45)], "base")
for i, c in enumerate(CLIPS): s.add([CLIPSET[i]], [(-32 if c[0] == "L" else 32, 0, 0)])
s.ok("clip", "base", "0.4 mm squeeze").ok("clip", "bed", "0.4 mm squeeze").ok("clip", "glass", "0.4 mm squeeze")
s = step("modules", "Drop the modules in")
s.has(*BED, *BASE, *CLIPSET).add(CARDM, [(0, 0, 40)], "cardmod").add(PAL, [(0, 0, 40)], "palette")
s = step("modules_jars", "Drop the modules in (jar tray)")
s.has(*BED, *BASE, *CLIPSET).add(CARDM, [(0, 0, 40)], "cardmod").add(TRAY, [(0, 0, 40)], "tray")
s = step("card", "Card and frames")
s.has(*BED, *BASE, *CLIPSET, *CARDM, *PAL)
s.add([one("card")], [(0, 0, 28)]).add(FRAME, [(0, 0, 62)], "frame").ok("frame", "card", "the lip presses on the card")
s.add([one("sticker")], [(0, 0, 28)]).add(PALF, [(0, 0, 62)], "palframe")
s = step("card_jars", "Card, frame and jars")
s.has(*BED, *BASE, *CLIPSET, *CARDM, *TRAY)
s.add([one("card")], [(0, 0, 28)]).add(FRAME, [(0, 0, 62)], "frame").ok("frame", "card", "the lip presses on the card").add(JARS, [(0, 0, 62)], "jar0")
s = step("a4", "A4 plate")
R25 = tr(235, 216) @ rot([0, 0, 1], 180)
MB = [(-27, y, 0) for y in (30, 108, 186)] + [(x, y, 1) for x in (-15, 28) for y in (7, 209)]


def bars(pre, z, T): return [(f"{pre}{i}", "magbar", T @ tr(x, y, z) @ (I if a else rot([0, 0, 1], 90))) for i, (x, y, a) in enumerate(MB)]


s.has(*BED).add([one("hl", "25d")] + bars("hlm", 9, I), [(0, 0, 30)], "hl").add([("hr", "25d", R25)] + bars("hrm", 9, R25), [(0, 0, 30)], "hr")
for i, c in enumerate(CLIPS): s.add([CLIPSET[i]], [(-60 if c[0] == "L" else 60, 0, 0)])
for q in ("hl", "hr", "bed", "glass"): s.ok("clip", q, "0.4 mm squeeze")
s.add([one("acrylic")], [(0, 0, 45)]).add([one("a4")], [(0, 0, 70)])
s.add(bars("tl", 17.1, I) + bars("tr", 17.1, R25), [(0, 0, 85)], "tl")

# =============== brush tool
s = step("plunger", "Brush holder")
s.has(*PLUNGER).add([PL_NUTS[0]], [(0, 0, 24)]).add([PL_NUTS[1]], [(0, 0, -22)])
s.add([PL_SCR[0]], [(-24, 0, 0)]).add([PL_SCR[1]], [(0, -24, 0)])
s.add(BRUSH, [(0, 0, 100)], "brush")
s.order = "screws last"                    # the screws go home after the brush is in
s.key("pg0", (-11.5, AY, 64), (-1, 0, 0), .9).key("pg1", (0, AY - 8.5, 13), (0, -1, 0), .9)
s = step("brush_cart", "Brush holder into its cartridge")
s.has(*CART).add(PLUNGER + PL_NUTS + PL_SCR + BRUSH, [(0, 0, 105)], "plunger")
# =============== pen tool
s = step("pen_cart", "Pen cartridge")
s.has(*PEN16).add(PC_NUT, [(34, 0, 0)], "xn").add(PEN, [(0, 0, 110)], "pen95").add(PC_SCR, [(0, -28, 0)], "xs")
for i, z in enumerate((24, 38, 52)): s.key("xs%d" % i, (0, AY - 4.75 - 13.1, z), (0, -1, 0), 1.45)
s = step("click", "Click it on")
s.has(*CARR, *DOCK, *DOCK_SCREWS).add(PEN16 + PC_NUT + PC_SCR + PEN, [(0, -48, 0)], "pencart")
s2 = step("click_brush", "Click it on (brush)")
s2.has(*CARR, *DOCK, *DOCK_SCREWS).add(CART + PLUNGER + PL_NUTS + PL_SCR + BRUSH, [(0, -48, 0)], "cart")

# =============== swap pens
s = step("swap_carriage", "Spring pen: carriage")
s.has(*CARRIAGE18).add(SW_NUT_P[:1], [(0, 0, -30)], "n_pen0").add(SW_NUT_P[1:], [(0, 0, 40)], "n_pen1").add(SW_NUT_B, [(0, -24, 0)], "n_bear")
s.add([one("bearing2"), one("bearing3")], [(0, 0, -62)], "bearing2").add([one("bearing0"), one("bearing1")], [(0, 0, -28)], "bearing0")   # the upper ones first
s.add([one("g_bear0"), one("g_bear2")], [(-20, 0, 0)], "g_bear0").add([one("g_bear1"), one("g_bear3")], [(20, 0, 0)], "g_bear1")
for i, (x, z) in enumerate(((-21.1, 17), (21.1, 17), (-21.1, 39), (21.1, 39))): s.key("g_bear%d" % i, (x, -28.5, z), (x, 0, 0), 0.8)
s = step("swap_frame", "Spring pen: frame")
s.has(*FR19).add(SWMAG, [(0, 25, 0)], "cm")
s.add([one("n_pin0"), one("n_pin2")], [(-26, 0, 0)], "n_pin0").add([one("n_pin1"), one("n_pin3")], [(26, 0, 0)], "n_pin1")
BACK = tr(0, -3.2, 0)                      # pin screws only started: backed off 3.2 mm so the pins can pass
PIN_STARTED = moved([one("s_pin%d" % i) for i in range(4)], BACK)
s.add(PIN_STARTED, [(0, -34, 0)], "s_pin")
s = step("swap_join", "Spring pen: put together")
s.has(*FR19, *SWMAG, *[one("n_pin%d" % i) for i in range(4)], *PIN_STARTED)
s.add(CARRIAGE18 + SW_NUT_P + SW_NUT_B + [one(k + str(i)) for k, n in (("bearing", 4), ("g_bear", 4), ("spring", 2)) for i in range(n)], [(62, 0, 0)], "carr18")   # in from the side
s.add([one("pin0"), one("pin1")], [(0, 0, 84)], "pin")
s.add([("t_" + i, k, T) for i, k, T in [one("s_pin%d" % j) for j in range(4)]], [(0, -3.2, 0)], "t_s_pin")
s.replaces = {"t_s_pin%d" % i: "s_pin%d" % i for i in range(4)}
s.add(SWPEN, [(0, 0, 145)], "penswap").add([one("s_pen0"), one("s_pen1")], [(0, -34, 0)], "s_pen")
for i, (x, z) in enumerate(((-12.5, 8), (12.5, 8), (-12.5, 70), (12.5, 70))): s.key("t_s_pin%d" % i, (x, -41.1, z), (0, -1, 0), 1.45)
for i, z in enumerate((16, 39)): s.key("s_pen%d" % i, (0, -44.5, z), (0, -1, 0), 1.45)
s = step("station", "Tool station")
s.has(*EXT).add(STN, [(-250, 0, 0)], "m5n").add(ST, [(0, 0, 45)], "station").add(STB, [(0, 0, 78)], "m5b")
for i, x in enumerate((-1.25, 98, 122, 221.25)): s.key("m5b%d" % i, (x, -70.5, 33.7), (0, 0, 1), 2.3)


def tool_at(n, dz=-1.0, pre=None, ports=PORTS): return moved(SW_ALL, tr(ports[n], 0, dz), pre or f"t{n}_")


# the station in two halves (#22c) as on the printer: the last entrance at X 220, and a 7.75 mm gap between the halves, which
# keeps the magnets of the pens in ports 2 and 3 further apart (TOOL_POSITIONS.md)
PORTS2, ENTR2 = (3.25, 60.75, 140.5, 198.0), (-18.75, 82.75, 118.5, 220.0)
ST2 = [one("station_l", "22cl"), one("station_r", "22cr")]
STB2, STN2 = ([one(k + str(i), k + str(i), tr(d)) for i, d in enumerate((-25, -13.25, -5.5, 6.25))] for k in ("m5b", "m5n"))
s = step("station2", "Tool station in two halves")
s.has(*EXT).add(STN2, [(-250, 0, 0)], "m5n").add(ST2[:1], [(0, 0, 45)], "station_l").add(ST2[1:], [(0, 0, 45)], "station_r").add(STB2, [(0, 0, 78)], "m5b")
for i, x in enumerate((-26.25, 84.75, 116.5, 227.5)): s.key("m5b%d" % i, (x, -70.5, 33.7), (0, 0, 1), 2.3)


s = step("park", "Load the station")
s.has(*EXT, *ST, *STB, *STN)
for n in range(4):
    e = ENTR[n] - PORTS[n]
    s.add(tool_at(n, 0), [(e, 46, 0), (e, 0, 0), (0, 0, 0)], f"t{n}_")
s = step("park2", "Load the station in two halves")
s.has(*EXT, *ST2, *STB2, *STN2)
for n in range(4): s.add(tool_at(n, 0, ports=PORTS2), [(ENTR2[n] - PORTS2[n], 46, 0), (ENTR2[n] - PORTS2[n], 0, 0), (0, 0, 0)], f"t{n}_")
s.drop = 1.0                               # in the seat the tool sinks 1.15 mm; checked at 1.0 (free) in build.py

s = step("click_spring", "Click it on (spring pen)")
s.has(*CARR, *DOCK, *DOCK_SCREWS).add(SW_ALL, [(0, -48, 0)], "fr19")

# =============== scenes that are only drawn (the printer itself is schematic: not measured)
SCENES = {}
A4_UP = 17.1 - 5.36                        # the A4 sheet lies higher than the card
Z_DRAW = 5.36 + 41                         # holder height above the glass when the tip touches the card


def printer(px=None, py=None, bed=0.0, tool=None, parked=(), dock=True, card=("card",), station=True, paint=True, rig=True, size="a5p", halves=False):
    """px, py: where the tip is on the bed (fixture mm); bed: how far the bed is lowered; parked: ports with a pen;
    size: a5 (card only), a5p (with the palette), a5j (with the jars) or a4."""
    Z = Z_DRAW + (A4_UP if size == "a4" else 0); H = tr(px, py - AY, Z); zt = Z_DRAW + 4.1; it = []
    F = tr(FX, FY, Z)
    if rig:
        yb = F[1, 3] - 70.5 + 390; y0 = F[1, 3] - 70.5; x0 = -77.5; x1 = 312.5
        for i, (x, y) in enumerate(((x0, y0), (x1, y0), (x0, yb), (x1, yb))): it.append((f"rig_post{i}", "post", tr(x, y, zt + 10 - 520)))
        it += [("rig_f", "ext370n", tr(-67.5, y0, zt)), ("rig_b", "ext370", tr(-67.5, yb, zt)), ("rig_l", "ext370y", tr(x0, y0 + 10, zt)), ("rig_r", "ext370y", tr(x1, y0 + 10, zt))]
        zb = zt + 10 - 510
        it += [("rig_f2", "ext370", tr(-67.5, y0, zb)), ("rig_b2", "ext370", tr(-67.5, yb, zb)), ("rig_l2", "ext370y", tr(x0, y0 + 10, zb)), ("rig_r2", "ext370y", tr(x1, y0 + 10, zb))]
        it += [("rig_rod%d" % i, "rod", tr(x, yb - 40, zt - 490)) for i, x in enumerate((60, 175))]
        it += [("bed_arm%d" % i, "arm", tr(x, 55, -7.5 - bed)) for i, x in enumerate((60, 175))]
        gy = H[1, 3] + 22.5; gz = Z_DRAW + 33.9
        it += [("rig_gantry", "ext390", tr(-77.5, gy, gz)), ("rig_yc0", "ycar", tr(x0, gy, zt + 10)), ("rig_yc1", "ycar", tr(x1, gy, zt + 10))]
    else:
        it += [("rig_gantry", "ext390", tr(-77.5, H[1, 3] + 22.5, Z + 33.9))]
    it += [(f"rig_w{i}", "wheel", H @ tr(x, 2.6, z) @ rot([1, 0, 0], -90)) for i, (x, z) in enumerate(((3.5, 51.5), (-36.5, 51.5), (-15.6, 16.1)))]
    it += moved(CARR + (DOCK + DOCK_SCREWS if dock else []), H) + moved(tool or [], H, "tool_")
    B = tr(0, 0, -bed)
    if size == "a4": it += moved(BED + [one("hl", "25d"), ("hr", "25d", R25)] + CLIPSET + [one("acrylic"), one("a4")] + bars("tl", 17.1, I) + bars("tr", 17.1, R25), B) + moved([one(c) for c in card if c != "card"], tr(0, 0, A4_UP - bed))
    else: it += moved(BED + BASE[:1] + CLIPSET + CARDM[:1] + FRAME[:1] + (PAL[:1] + PALF[:1] if size == "a5p" else TRAY[:1] + JARS if size == "a5j" else []) + [one(c) for c in card], B)
    if paint and size == "a5p": it += moved([one(f"paint{i}") for i in range(6)] + [one("sticker")], B)
    if station:
        it += moved(ST2 + STB2 if halves else ST + STB, F)
        for n in parked: it += moved(tool_at(n, -1.0, ports=PORTS2 if halves else PORTS), F)
    return it


PENTOOL = PEN16 + PC_NUT + PC_SCR + PEN
SCENES["cover"] = printer(117.5 + 50, 150, tool=SW_ALL, parked=(0, 2, 3), card=("card", "ink"))
TOOLS = dict(fixed=PENTOOL, brush=CART + PLUNGER + PL_NUTS + PL_SCR + BRUSH, spring=SW_ALL)
for z in ("a5", "a5p", "a5j", "a4"):                   # one picture for each setup: bed _ tool
    SCENES[f"home_good_{z}"] = printer(117.5, 120, bed=-14, station=False, rig=False, paint=False, size=z)
    for t, T in TOOLS.items():
        if t == "brush" and z == "a4": continue
        SCENES[f"home_bad_{z}_{t}"] = printer(117.5, 120, bed=.64, tool=T, station=False, rig=False, paint=False, size=z)
        SCENES[f"calibrate_{z}_{t}"] = printer(*((117.5, 107.5) if z == "a4" else (19.5, 199.9)), tool=T, station=False, rig=False, paint=False, size=z)
        SCENES[f"draw_{z}_{t}"] = printer(*twist_at(.8), tool=T, station=False, rig=False, card=("card", "ink_part"), size=z)
    for h in ("", "2"): SCENES[f"draw_{z}_auto{h}"] = printer(*twist_at(.8), tool=SW_ALL, parked=(0, 2, 3), rig=False, card=("card", "ink_part"), size=z, halves=bool(h))
SCENES["align"] = moved(CARR + DOCK + DOCK_SCREWS + SW_ALL, tr(PORTS[1], 0, 0), "head_") + EXT + ST + STB
SCENES["align2"] = moved(CARR + DOCK + DOCK_SCREWS + SW_ALL, tr(PORTS2[1], 0, 0), "head_") + EXT + ST2 + STB2
SCENES["parked2"] = EXT + ST2 + STB2 + [x for n in range(4) for x in tool_at(n, ports=PORTS2)]
SCENES["printer2"] = [one("prn_body"), one("prn_bed"), one("prn_head")]
SCENES["parked"] = EXT + ST + STB + tool_at(0) + tool_at(1) + tool_at(2) + tool_at(3)
PAD = [("pad", "pad", I)]
SCENES["press_fixed"] = PAD + PENTOOL
SCENES["press_brush"] = PAD + CART + PLUNGER + BRUSH
SCENES["press_spring"] = PAD + SW_ALL
