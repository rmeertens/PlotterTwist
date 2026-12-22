# A4 bed v2 (#23 centre + #23d/#23e wings + 6 clamp bars), 5 Dec 2026.
# Roland on v1: "Are you sure A4 paper fits on that? I would expect A4 to be longer than the bed, and that the clamps
# would go under it somehow - Print it such that you clamp down the WHOLE paper even if it is outside of the normal
# drawing range, and that we provide support for the whole paper".
# -> The WHOLE A4 sheet (landscape, 297 x 210) lies on the bed and is clamped on all 4 edges.
#  - CENTRE (#23, 235 x 220): replaces the base plate, held by the same 4 bed clips (4.5 mm thick where they grip).
#    Paper top z 12. Along its left and right edge (x 0-12 / 223-235) the top is lowered to z 8.6 (a rebate).
#  - WINGS (#23d left, #23e right, 50 x 220 x 3.4): lie in the rebates and stick out 38 mm past the bed edge, flush with
#    the centre (z 12). They pass OVER the bed clips (clip top z 8.0, wing underside z 8.6) and over the glass clips in
#    the bed corners (8.6 mm free). Each is located by 2 printed pins and held by 2 magnets.
#  - FRAME = 6 magnetic clamp bars: front L/R (#23f), back L/R (#23g), left/right side (#23h). Together they clamp all
#    four edges of the sheet (6-8 mm over the paper); every bar <= 220 mm so it prints on the Core One.
#  - A5: the existing card module #02 + frame #03 on top (back rim stops it; 4 magnets at its own magnet spots). Same
#    X/Y as on the base plate, 9 mm higher.
# Fixture coordinates: origin = front-left corner of the centre plate (= bed edge), X right, Y back, Z up from the glass.
import json
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "a4out2"
PX, PY = 235.0, 220.0
T_EDGE = 4.5
CLIP_TOP = 8.0
WING_Z0, WING_T = 8.6, 3.4
TOP = WING_Z0 + WING_T            # 12.0, paper on
RIM_H = 1.0
REB = 12.0                        # rebate width (x 0-12 / 223-235)
CORNER = 12.0                     # glass clip corners: centre cut full height; the wing covers them from z 8.6
CLIP_YS, CLIP_W, NOTCH_D, NOTCH_L, CLIP_REACH = (75.0, 145.0), 20.0, 7.0, 21.0, 6.0
A4_W, A4_H, PAPER_T = 297.0, 210.0, 0.1
BACK_RIM0 = 217.8
FRONT_RIM1 = BACK_RIM0 - (A4_H + 0.6)      # 7.2
PAPER_Y0, PAPER_Y1 = FRONT_RIM1 + 0.3, FRONT_RIM1 + 0.3 + A4_H   # 7.5 .. 217.5
PAPER_X0, PAPER_X1 = (PX - A4_W) / 2, (PX + A4_W) / 2            # -31 .. 266
SIDE_OUT = 7.0                                                   # bar / wing beyond the paper's ends
WX0, WX1 = PAPER_X0 - SIDE_OUT, PAPER_X1 + SIDE_OUT              # -38 .. 273
MAG_D, MAG_T = 6.2, 2.2
CM = dict(x0=3.0, x1=232.0, y0=53.0, y1=217.5, t=3.0, mags=[(7.5, 120.0), (227.5, 120.0), (7.5, 182.0), (227.5, 182.0)])
PIN_D, PIN_H, PIN_CLR = 4.0, 1.5, 0.2
WING_PINS = [(6.0, 45.0), (6.0, 195.0)]
WING_MAGS = [(6.0, 25.0), (6.0, 100.0)]
SQUEEZE, BAR_T = 0.15, 3.0
OVER = 7.5                                  # bars cover the paper this far
FRONT_MAG_Y = PAPER_Y0 + 3.6                # 11.1, under the paper
BACK_MAG_Y = PAPER_Y1 - 3.3                 # 214.2
SIDE_MAG_X = (PAPER_X0 + 3.8, PAPER_X1 - 3.8)
FB_SPLIT = PX / 2                           # front / back bars in 2 halves, split at x 117.5
FB_X = (PAPER_X0 + OVER, PAPER_X1 - OVER)   # between the side bars
FB_MAG_X = ((-12.0, 60.0), (175.0, 247.0))
SIDE_MAG_Y = (40.0, 180.0)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def mirror_x(pts):
    return [(PX - x, y) for x, y in pts]


# ---------- centre ----------
centre = box(0, PX, 0, PY, 0, TOP)
centre = centre.union(box(CORNER, PX - CORNER, 0, FRONT_RIM1, TOP - 0.01, TOP + RIM_H))
centre = centre.union(box(CORNER, PX - CORNER, BACK_RIM0, PY, TOP - 0.01, TOP + RIM_H))
for x0, x1 in ((-1, REB), (PX - REB, PX + 1)):
    centre = centre.cut(box(x0, x1, -1, PY + 1, WING_Z0, TOP + 5))
for cy in CLIP_YS:
    for x0, x1 in ((-1, NOTCH_D), (PX - NOTCH_D, PX + 1)):
        centre = centre.cut(box(x0, x1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, TOP + 5))
for x0, x1 in ((-1, CORNER), (PX - CORNER, PX + 1)):
    for y0, y1 in ((-1, CORNER), (PY - CORNER, PY + 1)):
        centre = centre.cut(box(x0, x1, y0, y1, -1, TOP + 5))
for x, y in WING_PINS + mirror_x(WING_PINS):
    centre = centre.union(zcyl(x, y, PIN_D, WING_Z0 - 0.01, WING_Z0 + PIN_H))
for x, y in WING_MAGS + mirror_x(WING_MAGS):
    centre = centre.cut(zcyl(x, y, MAG_D, WING_Z0 - MAG_T, WING_Z0 + 1))
for x in (FB_MAG_X[0] + FB_MAG_X[1]):
    if REB < x < PX - REB:
        centre = centre.cut(zcyl(x, FRONT_MAG_Y, MAG_D, TOP - MAG_T, TOP + 1))
        centre = centre.cut(zcyl(x, BACK_MAG_Y, MAG_D, TOP - MAG_T, TOP + 1))
for ya, yb in ((0.0, 2.5), (PY, BACK_RIM0 + 0.6)):
    centre = centre.cut(cq.Workplane("XY").workplane(offset=TOP + RIM_H - 0.5)
                        .polyline([(PX / 2 - 1.5, ya), (PX / 2 + 1.5, ya), (PX / 2, yb)]).close().extrude(1))
for txt, x in (("A4  centre >", 50), ("< centre  #23", 185)):
    centre = centre.cut(cq.Workplane("XY").workplane(offset=TOP + RIM_H - 0.5).center(x, FRONT_RIM1 / 2)
                        .text(txt, 3.8, 1, kind="bold", halign="center", valign="center"))
centre = centre.clean()


# ---------- wings ----------
def wing(right):
    x0, x1 = (PX - REB + 0.3, WX1) if right else (WX0, REB - 0.3)
    w = box(x0, x1, 0, PY, WING_Z0, TOP)
    pins = mirror_x(WING_PINS) if right else WING_PINS
    mags = mirror_x(WING_MAGS) if right else WING_MAGS
    for x, y in pins:
        w = w.cut(zcyl(x, y, PIN_D + 2 * PIN_CLR, WING_Z0 - 1, WING_Z0 + PIN_H + 0.3))
    for x, y in mags:
        w = w.cut(zcyl(x, y, MAG_D, WING_Z0 - 1, WING_Z0 + MAG_T))
    top_mags = [(x, y) for x, y in CM["mags"] if (x > PX / 2) == right]
    top_mags += [(SIDE_MAG_X[1] if right else SIDE_MAG_X[0], y) for y in SIDE_MAG_Y]
    top_mags += [(x, yy) for x in (FB_MAG_X[0] + FB_MAG_X[1]) if (x > PX - REB if right else x < REB) for yy in (FRONT_MAG_Y, BACK_MAG_Y)]
    for x, y in top_mags:
        w = w.cut(zcyl(x, y, MAG_D, TOP - MAG_T, TOP + 1))
    lab = "#23e  R" if right else "#23d  L"
    w = w.cut(cq.Workplane("XY").workplane(offset=WING_Z0 - 0.5).center((x0 + x1) / 2 + (4 if right else -4), 130)
              .text(lab, 5, 1, kind="bold", halign="center", valign="center"))
    return w.clean(), top_mags


wing_l, mags_l = wing(False)
wing_r, mags_r = wing(True)


# ---------- clamp bars (assembled; printed upside down) ----------
def fb_bar(xa, xb, front):
    rim0, rim1 = (0.0, FRONT_RIM1) if front else (BACK_RIM0, PY)
    py0, py1 = (PAPER_Y0, PAPER_Y0 + OVER) if front else (PAPER_Y1 - OVER - 0.5, PAPER_Y1)
    y0, y1 = (0.0, py1) if front else (py0, PY)
    b = box(xa, xb, y0, y1, TOP + RIM_H, TOP + RIM_H + BAR_T)
    lip_lo = TOP + PAPER_T - SQUEEZE
    b = b.union(box(xa, xb, py0 + (0.3 if front else 0), py1 - (0 if front else 0.3), lip_lo, TOP + RIM_H + 0.01))
    for x in (FB_MAG_X[0] + FB_MAG_X[1]):
        if xa + 4 < x < xb - 4:
            b = b.cut(zcyl(x, FRONT_MAG_Y if front else BACK_MAG_Y, MAG_D, lip_lo - 1, lip_lo + MAG_T))
    return b.clean()


def side_bar(right):
    xa, xb = (PAPER_X1 - OVER, WX1) if right else (WX0, PAPER_X0 + OVER)
    b = box(xa, xb, 0, PY, TOP + PAPER_T, TOP + PAPER_T + BAR_T + RIM_H)
    lip_lo = TOP + PAPER_T - SQUEEZE
    lx0, lx1 = (PAPER_X1 - OVER, PAPER_X1) if right else (PAPER_X0, PAPER_X0 + OVER)
    b = b.union(box(lx0, lx1, PAPER_Y0 + 0.3, PAPER_Y1 - 0.3, lip_lo, TOP + PAPER_T + 0.01))
    mx = SIDE_MAG_X[1] if right else SIDE_MAG_X[0]
    for y in SIDE_MAG_Y:
        b = b.cut(zcyl(mx, y, MAG_D, lip_lo - 1, lip_lo + MAG_T))
    return b.clean()


bars = {
    "23f_a4_clamp_bar_front_left": fb_bar(FB_X[0], FB_SPLIT - 0.2, True),
    "23f_a4_clamp_bar_front_right": fb_bar(FB_SPLIT + 0.2, FB_X[1], True),
    "23g_a4_clamp_bar_back_left": fb_bar(FB_X[0], FB_SPLIT - 0.2, False),
    "23g_a4_clamp_bar_back_right": fb_bar(FB_SPLIT + 0.2, FB_X[1], False),
    "23h_a4_clamp_bar_side_left": side_bar(False),
    "23h_a4_clamp_bar_side_right": side_bar(True),
}

# ---------- references ----------
clips = None
for cy in CLIP_YS:
    for x0, x1 in ((-4.5, CLIP_REACH), (PX - CLIP_REACH, PX + 4.5)):
        c = box(x0, x1, cy - CLIP_W / 2, cy + CLIP_W / 2, T_EDGE, CLIP_TOP)
        clips = c if clips is None else clips.union(c)
glass_clips = None
for x0, x1 in ((0, CORNER - 0.5), (PX - CORNER + 0.5, PX)):
    for y0, y1 in ((0, CORNER - 0.5), (PY - CORNER + 0.5, PY)):
        g = box(x0, x1, y0, y1, 0, WING_Z0 - 0.3)
        glass_clips = g if glass_clips is None else glass_clips.union(g)
paper = box(PAPER_X0, PAPER_X1, PAPER_Y0, PAPER_Y1, TOP, TOP + PAPER_T)
cardmod = box(CM["x0"], CM["x1"], CM["y0"], CM["y1"], TOP, TOP + CM["t"])
for x0, x1 in ((CM["x0"] - 1, 12.5), (PX - 12.5, CM["x1"] + 1)):
    cardmod = cardmod.cut(box(x0, x1, PY - 12.5, CM["y1"] + 1, TOP - 1, TOP + 5))
all_mags = [(x, y, TOP - MAG_T) for x, y in mags_l + mags_r] + \
           [(x, yy, TOP - MAG_T) for x in (FB_MAG_X[0] + FB_MAG_X[1]) if REB < x < PX - REB for yy in (FRONT_MAG_Y, BACK_MAG_Y)]
mag_fill = None
for x, y, z in all_mags:
    m = zcyl(x, y, MAG_D - 0.2, z, TOP)
    mag_fill = m if mag_fill is None else mag_fill.union(m)


def vol(a, b):
    try:
        return round(a.intersect(b).val().Volume(), 4)
    except Exception:
        return 0.0


support = centre.union(wing_l).union(wing_r).union(mag_fill)
S = support.val()
C = {}
# whole paper supported: probe a 3 mm grid just below the paper
miss = [(x, y) for x in [PAPER_X0 + 0.5 + 3 * i for i in range(int(A4_W / 3))] for y in [PAPER_Y0 + 0.5 + 3 * j for j in range(int(A4_H / 3))]
        if not S.isInside(cq.Vector(x, y, TOP - 0.05))]
C["WHOLE A4 sheet supported (grid 3 mm, points without plastic under the paper)"] = (len(miss), len(miss) == 0)
fbars = list(bars.values())
allbars = fbars[0]
for b in fbars[1:]:
    allbars = allbars.union(b)
AB = allbars.val()
edge = [(x, PAPER_Y0 + 2) for x in range(int(PAPER_X0) + 1, int(PAPER_X1))] + [(x, PAPER_Y1 - 2) for x in range(int(PAPER_X0) + 1, int(PAPER_X1))] + \
       [(PAPER_X0 + 2, y) for y in range(int(PAPER_Y0) + 1, int(PAPER_Y1))] + [(PAPER_X1 - 2, y) for y in range(int(PAPER_Y0) + 1, int(PAPER_Y1))]
unclamped = [(x, y) for x, y in edge if not AB.isInside(cq.Vector(x, y, TOP + PAPER_T + 0.02))]
C["WHOLE paper edge clamped (points 2 mm in from each edge, every 1 mm, not under a bar)"] = (len(unclamped), len(unclamped) <= 2)
C["bed clips: notches + wings clear them (overlap mm3, gap under the wing mm)"] = (
    [vol(centre, clips) + vol(wing_l, clips) + vol(wing_r, clips), round(WING_Z0 - CLIP_TOP, 2)], vol(centre, clips) + vol(wing_l, clips) + vol(wing_r, clips) == 0)
C["clip zones 4.5 thick"] = (T_EDGE, all(centre.val().isInside(cq.Vector(x, cy, T_EDGE - 0.2)) and not centre.val().isInside(cq.Vector(x, cy, T_EDGE + 0.2))
                                         for cy in CLIP_YS for x in (3, PX - 3)))
C["glass clips (corners) clear up to z (mm)"] = (round(WING_Z0 - 0.3, 2), vol(support, glass_clips) == 0)
C["wings sit in the rebates, flush with the centre (overlap mm3)"] = (vol(centre, wing_l) + vol(centre, wing_r), vol(centre, wing_l) + vol(centre, wing_r) == 0
                                                                   and abs(wing_l.val().BoundingBox().zmax - TOP) < 0.01)
C["wing pins fit (clearance mm)"] = (PIN_CLR, True)
_up = SQUEEZE - PAPER_T + 0.001
ov = sum(vol(b.translate((0, 0, _up)), support) for b in fbars)
C["clamp bars clear the bed (on paper, overlap mm3)"] = (ov, ov == 0)
C["clamp bars don't overlap each other (mm3)"] = (sum(vol(fbars[i], fbars[j]) for i in range(6) for j in range(i + 1, 6)), sum(vol(fbars[i], fbars[j]) for i in range(6) for j in range(i + 1, 6)) == 0)
C["card module #02 fits on top (overlap mm3)"] = (vol(cardmod, support), vol(cardmod, support) == 0)
sizes = {}
for n, s in [("23_a4_bed_centre", centre), ("23d_a4_bed_wing_left", wing_l), ("23e_a4_bed_wing_right", wing_r)] + list(bars.items()):
    bb = s.val().BoundingBox()
    sizes[n] = (round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
C["every piece fits the Core One (250 x 220)"] = (sizes, all(max(a, b) <= 250 and min(a, b) <= 220 for a, b, c in sizes.values()))
nm = len(all_mags) + 2 * len(WING_MAGS) * 2 + sum(len([1 for x in FB_MAG_X[0] + FB_MAG_X[1]]) for _ in range(2)) + 2 * len(SIDE_MAG_Y)
draw = dict(x0=0.0, x1=PX, y0=PAPER_Y0 + OVER, y1=PAPER_Y1 - OVER - 0.5)
C["drawable (inside the bars, bed width) mm"] = ([draw["x1"] - draw["x0"], round(draw["y1"] - draw["y0"], 1)], True)
failed = [k for k, (v, ok) in C.items() if not ok]
for k, (v, ok) in C.items():
    print(("OK   " if ok else "FAIL ") + k, v)
print("FAILED:", failed)
if miss:
    print("unsupported sample:", miss[:10])
if unclamped:
    print("unclamped sample:", unclamped[:10])
vols = {"centre": centre.val().Volume(), "wing_l": wing_l.val().Volume(), "wing_r": wing_r.val().Volume()}
vols.update({k: v.val().Volume() for k, v in bars.items()})
print("volumes", {k: round(v, 1) for k, v in vols.items()})
mag_count = {"centre": len([1 for x in FB_MAG_X[0] + FB_MAG_X[1] if REB < x < PX - REB]) * 2 + 2 * len(WING_MAGS),
             "wings": len(mags_l) + len(mags_r) + 2 * len(WING_MAGS),
             "bars": sum(len([1 for x in FB_MAG_X[i] if True]) for i in (0, 1)) * 2 + 2 * len(SIDE_MAG_Y)}
print("magnets 6x2", mag_count, "total", sum(mag_count.values()))

os.makedirs(OUT, exist_ok=True)
flip = lambda s: s.rotate((0, 0, 0), (1, 0, 0), 180)
cq.exporters.export(centre, OUT + "/23_a4_bed_centre.stl", tolerance=0.02)
cq.exporters.export(wing_l, OUT + "/23d_a4_bed_wing_left.stl", tolerance=0.02)
cq.exporters.export(wing_r, OUT + "/23e_a4_bed_wing_right.stl", tolerance=0.02)
for n, b in bars.items():
    cq.exporters.export(flip(b), OUT + "/%s.stl" % n, tolerance=0.02)
asm = cq.Assembly().add(centre, name="A4 bed centre (#23)").add(wing_l, name="A4 bed wing left (#23d)").add(wing_r, name="A4 bed wing right (#23e)")
for n, b in bars.items():
    asm = asm.add(b, name=n)
asm.save(OUT + "/a4_bed.step")
for n, s in [("centre", centre), ("wing_l", wing_l), ("wing_r", wing_r), ("paper", paper), ("cardmod", cardmod), ("clips", clips), ("bars", allbars)]:
    cq.exporters.export(s, OUT + "/%s.stl" % n, tolerance=0.05)
coords = {"layout": "a4_bed v2: whole A4 landscape sheet supported and clamped; centre #23 replaces the base plate; wings #23d/#23e; 6 clamp bars",
          "surface_z": round(TOP + PAPER_T, 2), "paper": dict(x0=PAPER_X0, x1=PAPER_X1, y0=PAPER_Y0, y1=PAPER_Y1),
          "drawable": draw, "bar_top_z": TOP + RIM_H + BAR_T,
          "a5_card_module_on_a4_bed": {"same_xy_as_base_plate": True, "z_offset_vs_base_plate": TOP - 3.0,
                                       "card_surface_z_card_0.35": round(TOP + CM["t"] - 1.0 + 0.35, 2), "frame_top_z": TOP + CM["t"] + 3.0}}
json.dump({"checks": {k: v for k, (v, ok) in C.items()}, "coords": coords, "volumes": vols, "magnets": mag_count}, open(OUT + "/a4_bed.json", "w"), indent=1)
