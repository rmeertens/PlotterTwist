# A4 holder v3 (#24), ONE piece + 2 identical clamp bars (#24b), 5 Dec 2026.
# Roland: "It's too many parts now and I don't like that you have to put wings on separately. Make the whole A4 holder one
# design we can slide onto the bed instead. Still ok to put a clamp on top though to put the paper down"
# + on printing a 306 mm part on the Core One (250 x 220): "can we not print it on one side diagonally and go upwards?"
# -> one holder, printed STANDING on its back edge, diagonally (footprint ~239 x 212, 225 tall).
#  - Whole A4 landscape sheet (297 x 210) lies on it. Paper top z 12 (1 mm... over the bed clips: clip top 8.0, the
#    overhang's underside 8.6). The 4 existing bed clips push in UNDER the overhang (4.5 mm thick where they grip).
#  - Side edges of the sheet: under built-in LIPS (0.4 mm gap, 5 mm over the paper); the paper slides in from the front.
#  - Front + back edges: 2 identical magnetic CLAMP BARS (#24b, print 2) on the front and back rims, 7.5 mm over the paper.
#  - A5: card module #02 + frame #03 on the platform against the back rim, 4 magnets at its own magnet spots.
# Coordinates: x 0 = bed's left edge (x 0..235 = bed), y 0 = front edge of the holder, z up from the glass.
import json
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "a4out5"
# v4 (5 Dec 2026, 22:xx): Roland: "redesign it again such that the side edges go over the edge of the plastic, make it exactly
# as long (or 1 mm shorter) than the Prusa Core One Plus supports" + "right now my Prusa printer says it does NOT fit in the
# slicer - make sure it fits in the slicer". -> holder 327.6 long (longest that fits 250 x 220 standing, turned 41.25 deg:
# 328.6, minus 1); exported ALREADY TURNED so it loads ready in the slicer. No built-in lips: the paper's short edges are
# held by 2 identical C-CLAMPS (#24c) that hook over the holder's ends.
# v5 (6 Dec 2026): Roland: "max height is 270 mm, please adjust the holder" -> printed standing, its depth is the print
# height: 269 (270 - 1, like the length). The extra 44 mm is a flat 22 mm band in front of the front rim and behind the
# back rim; sheet, rims, bars, clamps and the bed-clip notches keep their places relative to each other.
BED_W = 235.0
T_EDGE, CLIP_TOP, UNDER = 4.5, 8.0, 8.6      # clip grip thickness, clip jaw top, underside of the overhang
TOP = 12.0
RIM_H = 1.0
CORNER = 12.0
CLIP_W, NOTCH_D, NOTCH_L, CLIP_REACH = 20.0, 7.0, 21.0, 6.0
A4_W, A4_H, PAPER_T = 297.0, 210.0, 0.1
RIM_W = 7.2
SLOT_Y = A4_H + 0.6
PY = 269.0                                    # v5: print height 270 - 1
OUTER = (PY - (2 * RIM_W + SLOT_Y)) / 2       # 22: flat band in front of the front rim / behind the back rim
PAPER_Y0 = OUTER + RIM_W + 0.3
CLIP_YS = (75.0 + OUTER, 145.0 + OUTER)       # the bed clips stay where they were relative to the sheet
SLOT_X = A4_W + 0.6
PX0, PX1 = (BED_W - SLOT_X) / 2, (BED_W + SLOT_X) / 2      # -31.3 .. 266.3 (lip posts outside)
HOLDER_L = 327.6                              # longest that fits the Core One standing diagonally (328.6) - 1
PRINT_ANGLE = 41.25
HX0, HX1 = BED_W / 2 - HOLDER_L / 2, BED_W / 2 + HOLDER_L / 2     # -46.3 .. 281.3
BAR_L = 305.6                                  # bars: as before (fit flat, diagonally)
BX0, BX1 = BED_W / 2 - BAR_L / 2, BED_W / 2 + BAR_L / 2
CL_T, CL_JAW, CL_LOWER, CL_OVER, CL_SQ = 3.0, 2.5, 8.0, 6.0, 0.15   # side clamp: spine, jaw thickness, lower jaw reach, over the paper, squeeze
BAR_OVER, SQUEEZE, BAR_T = 7.5, 0.15, 3.0
BAR_W = RIM_W + BAR_OVER                     # 14.7
CL_Y = (OUTER + BAR_W + 0.5, PY - OUTER - BAR_W - 0.5)   # side clamps between the bars
MAG_D, MAG_T = 6.2, 2.2
BAR_MAG_X = (-20.0, 40.0, 117.5, 195.0, 255.0)
CM = dict(x0=3.0, x1=232.0, y1=PY - OUTER - RIM_W - 0.3, h=164.5, t=3.0)
CM["y0"] = CM["y1"] - CM["h"]
CM_MAGS = [(7.5, CM["y0"] + 67.0), (227.5, CM["y0"] + 67.0), (7.5, CM["y0"] + 129.0), (227.5, CM["y0"] + 129.0)]


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


h = box(0, BED_W, 0, PY, 0, TOP)                                  # over the bed: solid
h = h.union(box(HX0, 0.01, 0, PY, UNDER, TOP))                    # overhang left (open below z 8.6)
h = h.union(box(BED_W - 0.01, HX1, 0, PY, UNDER, TOP))            # overhang right
for y0, y1 in ((OUTER, OUTER + RIM_W), (PY - OUTER - RIM_W, PY - OUTER)):
    h = h.union(box(HX0, HX1, y0, y1, TOP - 0.01, TOP + RIM_H))   # front / back rims (full width)
for cy in CLIP_YS:
    for x0, x1 in ((-1, NOTCH_D), (BED_W - NOTCH_D, BED_W + 1)):
        h = h.cut(box(x0, x1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER))
for x0, x1 in ((-1, CORNER), (BED_W - CORNER, BED_W + 1)):
    for y0, y1 in ((-1, OUTER + CORNER), (PY - OUTER - CORNER, PY + 1)):
        h = h.cut(box(x0, x1, y0, y1, -1, UNDER))                 # glass clips: covered from z 8.6
for x in BAR_MAG_X:
    for y in (OUTER + RIM_W / 2, PY - OUTER - RIM_W / 2):
        h = h.cut(zcyl(x, y, MAG_D, TOP + RIM_H - MAG_T, TOP + RIM_H + 1))
for x, y in CM_MAGS:
    h = h.cut(zcyl(x, y, MAG_D, TOP - MAG_T, TOP + 1))
for txt, x in (("A4  #24", 80), ("A4  #24", 155)):
    h = h.cut(cq.Workplane("XY").workplane(offset=TOP + RIM_H - 0.5).center(x, OUTER + RIM_W / 2)
              .text(txt, 3.8, 1, kind="bold", halign="center", valign="center"))
holder = h.clean()


def make_bar(front):
    y0, y1 = (OUTER, OUTER + BAR_W) if front else (PY - OUTER - BAR_W, PY - OUTER)
    b = box(BX0, BX1, y0, y1, TOP + RIM_H, TOP + RIM_H + BAR_T)
    lip_lo = TOP + PAPER_T - SQUEEZE
    py0, py1 = (OUTER + RIM_W + 0.3, OUTER + BAR_W) if front else (PY - OUTER - BAR_W, PY - OUTER - RIM_W - 0.3)
    b = b.union(box(PX0 + 0.3, PX1 - 0.3, py0, py1, lip_lo, TOP + RIM_H + 0.01))
    ym = OUTER + RIM_W / 2 if front else PY - OUTER - RIM_W / 2
    for x in BAR_MAG_X:
        b = b.cut(zcyl(x, ym, MAG_D, TOP + RIM_H - 1, TOP + RIM_H + MAG_T))
    return b.clean()


bar_f, bar_b = make_bar(True), make_bar(False)
PAPER_X0, PAPER_X1 = (BED_W - A4_W) / 2, (BED_W + A4_W) / 2


def make_clamp(right):
    # C-clamp over the holder's end: lower jaw under the overhang (z 8.6), upper jaw over the end, lip onto the paper
    e = HX1 if right else HX0
    s = 1 if right else -1
    o0, o1 = sorted((e, e + s * CL_T))                              # spine, outside the end
    lj0, lj1 = sorted((e + s * CL_T, e - s * CL_LOWER))
    pe = PAPER_X1 if right else PAPER_X0
    uj0, uj1 = sorted((e + s * CL_T, pe - s * CL_OVER))
    lip0, lip1 = sorted((pe - s * 0.3, pe - s * CL_OVER))
    zlo = UNDER - CL_JAW
    up0 = TOP + 0.4
    c = box(o0, o1, CL_Y[0], CL_Y[1], zlo, up0 + CL_JAW)
    c = c.union(box(lj0, lj1, CL_Y[0], CL_Y[1], zlo, UNDER))
    c = c.union(box(uj0, uj1, CL_Y[0], CL_Y[1], up0, up0 + CL_JAW))
    c = c.union(box(lip0, lip1, CL_Y[0], CL_Y[1], TOP + PAPER_T - CL_SQ, up0 + 0.01))
    return c.clean()


clamp_l, clamp_r = make_clamp(False), make_clamp(True)

# ---------- references ----------
clips = None
for cy in CLIP_YS:
    for x0, x1 in ((-4.5, CLIP_REACH), (BED_W - CLIP_REACH, BED_W + 4.5)):
        c = box(x0, x1, cy - CLIP_W / 2, cy + CLIP_W / 2, T_EDGE, CLIP_TOP)
        clips = c if clips is None else clips.union(c)
clip_path = None   # each clip slides in from outside, under the overhang
for cy in CLIP_YS:
    for x0, x1 in ((-60, CLIP_REACH), (BED_W - CLIP_REACH, BED_W + 60)):
        c = box(x0, x1, cy - CLIP_W / 2, cy + CLIP_W / 2, -11, CLIP_TOP)
        c = c.cut(box(0, BED_W, cy - 20, cy + 20, -12, T_EDGE))      # minus the bed + the 4.5 mm edge it grips
        clip_path = c if clip_path is None else clip_path.union(c)
glass = None
for x0, x1 in ((0, CORNER - 0.5), (BED_W - CORNER + 0.5, BED_W)):
    for y0, y1 in ((OUTER, OUTER + CORNER - 0.5), (PY - OUTER - CORNER + 0.5, PY - OUTER)):
        g = box(x0, x1, y0, y1, 0, UNDER - 0.6)
        glass = g if glass is None else glass.union(g)
paper = box((BED_W - A4_W) / 2, (BED_W + A4_W) / 2, PAPER_Y0, PAPER_Y0 + A4_H, TOP, TOP + PAPER_T)
cardmod = box(CM["x0"], CM["x1"], CM["y0"], CM["y1"], TOP, TOP + CM["t"])
for x0, x1 in ((CM["x0"] - 1, 12.5), (BED_W - 12.5, CM["x1"] + 1)):
    cardmod = cardmod.cut(box(x0, x1, CM["y1"] - 12.5, CM["y1"] + 1, TOP - 1, TOP + 5))


def vol(a, b):
    try:
        return round(a.intersect(b).val().Volume(), 3)
    except Exception:
        return 0.0


H = holder.val()
C = {}
miss = [(x, y) for x in [(BED_W - A4_W) / 2 + 0.5 + 5 * i for i in range(60)] for y in [PAPER_Y0 + 0.5 + 5 * j for j in range(42)]
        if not H.isInside(cq.Vector(x, y, TOP - 0.05)) and not any((x - a) ** 2 + (y - b) ** 2 < 3.2 ** 2 for a, b in CM_MAGS)]
C["WHOLE A4 sheet supported (5 mm grid)"] = (len(miss), len(miss) == 0)
C["paper lies between the rims (overlap mm3)"] = (vol(paper, holder), vol(paper, holder) == 0)
AB = bar_f.union(bar_b).val()
edge = [(x, PAPER_Y0 + 2) for x in range(-30, 266)] + [(x, PAPER_Y0 + A4_H - 2) for x in range(-30, 266)]
side = [(x, y) for x in ((BED_W - A4_W) / 2 + 2, (BED_W + A4_W) / 2 - 2) for y in range(int(PAPER_Y0) + 1, int(PAPER_Y0 + A4_H))]
CLS = clamp_l.union(clamp_r).val()
held = lambda x, y: AB.isInside(cq.Vector(x, y, TOP + PAPER_T + 0.02)) or CLS.isInside(cq.Vector(x, y, TOP + PAPER_T + 0.02))
not_held = [(x, y) for x, y in edge + side if not held(x, y) and not any(abs(x - m) < 3.2 for m in BAR_MAG_X)]
C["WHOLE paper edge held: bars front/back, clamps at the sides (points 2 mm in, every 1 mm)"] = (len(not_held), len(not_held) == 0)
C["bed clips fit their notches (overlap mm3)"] = (vol(holder, clips), vol(holder, clips) == 0)
C["clips slide in from outside under the overhang (overlap with the path mm3; gap above the jaw mm)"] = (
    [vol(holder, clip_path), round(UNDER - CLIP_TOP, 2)], vol(holder, clip_path) == 0)
C["clip zones 4.5 thick"] = (T_EDGE, all(H.isInside(cq.Vector(x, cy, T_EDGE - 0.2)) and not H.isInside(cq.Vector(x, cy, T_EDGE + 0.2))
                                         for cy in CLIP_YS for x in (3, BED_W - 3)))
C["glass clips in the corners: free up to z (mm)"] = (UNDER, vol(holder, glass) == 0)
_up = SQUEEZE - PAPER_T + 0.001
ov = vol(bar_f.translate((0, 0, _up)), holder) + vol(bar_b.translate((0, 0, _up)), holder)
C["clamp bars sit on the rims, clear of the lips (overlap mm3)"] = (ov, ov == 0)
C["the 2 bars are identical (back = front turned round)"] = (
    round(bar_f.val().Volume() - bar_b.val().Volume(), 3),
    abs(bar_f.val().Volume() - bar_b.val().Volume()) < 0.01 and vol(bar_f.rotate((BED_W / 2, PY / 2, 0), (BED_W / 2, PY / 2, 1), 180), bar_b) > bar_b.val().Volume() - 0.5)
wing_pinch = (TOP + PAPER_T - CL_SQ) - UNDER
_nolip = lambda c: c.cut(box(-200, 500, -10, 300, TOP - 0.1, TOP + 0.001))   # the lip presses the paper (0.05 into the bare plate)
C["side clamps grip the end (wing + paper %.1f mm, opening %.2f: %.2f squeeze) and clear the holder elsewhere" % (TOP + PAPER_T - UNDER, wing_pinch, TOP + PAPER_T - UNDER - wing_pinch)] = (
    [vol(_nolip(clamp_l), holder), vol(_nolip(clamp_r), holder)], vol(_nolip(clamp_l), holder) == 0 and vol(_nolip(clamp_r), holder) == 0)
C["the 2 clamps are identical (right = left turned round)"] = (
    round(clamp_l.val().Volume() - clamp_r.val().Volume(), 3),
    abs(clamp_l.val().Volume() - clamp_r.val().Volume()) < 0.01 and vol(clamp_l.rotate((BED_W / 2, PY / 2, 0), (BED_W / 2, PY / 2, 1), 180), clamp_r) > clamp_r.val().Volume() - 0.5)
C["side clamps clear the bars and the bed clips (mm3)"] = (vol(clamp_l.union(clamp_r), bar_f.union(bar_b)) + vol(clamp_l.union(clamp_r), clips),
    vol(clamp_l.union(clamp_r), bar_f.union(bar_b)) + vol(clamp_l.union(clamp_r), clips) == 0)
C["card module #02 fits on the platform against the back rim (overlap mm3)"] = (vol(cardmod, holder), vol(cardmod, holder) == 0)
bb = H.BoundingBox()
L, W, Hh = bb.xlen, bb.zlen, bb.ylen
import math
th = math.atan2(220, 250)
fx, fy = L * math.cos(th) + W * math.sin(th), L * math.sin(th) + W * math.cos(th)
stand_rot = holder.rotate((0, 0, 0), (1, 0, 0), -90).rotate((0, 0, 0), (0, 0, 1), PRINT_ANGLE)
sbb = stand_rot.val().BoundingBox()
C["holder prints standing on its back edge, turned %.2f deg (footprint mm, needs <= 250 x 220; height <= 270)" % PRINT_ANGLE] = (
    [round(sbb.xlen, 2), round(sbb.ylen, 2), round(sbb.zlen, 1)], sbb.xlen <= 250 and sbb.ylen <= 220 and sbb.zlen <= 270)
bbb = bar_f.val().BoundingBox()
bfx, bfy = bbb.xlen * math.cos(th) + bbb.ylen * math.sin(th), bbb.xlen * math.sin(th) + bbb.ylen * math.cos(th)
C["bar prints flat, diagonally (footprint mm)"] = ([round(bfx, 1), round(bfy, 1)], bfx <= 245 and bfy <= 216)
draw = dict(x0=0.0, x1=BED_W, y0=OUTER + BAR_W, y1=PY - OUTER - BAR_W)
C["drawable (between the bars, bed width) mm"] = ([BED_W, round(draw["y1"] - draw["y0"], 1)], True)
failed = [k for k, (v, ok) in C.items() if not ok]
for k, (v, ok) in C.items():
    print(("OK   " if ok else "FAIL ") + k, v)
print("FAILED:", failed)
if miss:
    print("unsupported:", miss[:8])
if not_held:
    print("not held:", not_held[:8])
vols = {"holder": H.Volume(), "bar": bar_f.val().Volume(), "clamp": clamp_l.val().Volume()}
print("volumes", {k: round(v, 1) for k, v in vols.items()}, "size", [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)])
print("magnets 6x2: holder", 2 * len(BAR_MAG_X) + len(CM_MAGS), "bars", 2 * len(BAR_MAG_X))

os.makedirs(OUT, exist_ok=True)
stand = stand_rot                                          # standing on its back edge, already turned for the diagonal
sb = stand.val().BoundingBox()
stand = stand.translate((-sb.xmin - sb.xlen / 2 + 125, -sb.ymin - sb.ylen / 2 + 110, -sb.zmin))   # centred on a 250 x 220 bed
cq.exporters.export(stand, OUT + "/24_a4_holder_print_standing.stl", tolerance=0.02)
cq.exporters.export(holder, OUT + "/holder_assembled.stl", tolerance=0.05)
fb = bar_f.rotate((0, 0, 0), (1, 0, 0), 180).rotate((0, 0, 0), (0, 0, 1), PRINT_ANGLE)
fbb = fb.val().BoundingBox()
cq.exporters.export(fb.translate((-fbb.xmin - fbb.xlen / 2 + 125, -fbb.ymin - fbb.ylen / 2 + 110, -fbb.zmin)), OUT + "/24b_a4_clamp_bar_print_2x.stl", tolerance=0.02)
cp = clamp_l.rotate((0, 0, 0), (0, 1, 0), -90)                 # spine down, jaws up
cpb = cp.val().BoundingBox()
cq.exporters.export(cp.translate((-cpb.xmin, -cpb.ymin, -cpb.zmin)), OUT + "/24c_a4_side_clamp_print_2x.stl", tolerance=0.02)
for n, s in (("clamp_l", clamp_l), ("clamp_r", clamp_r), ("bar_f", bar_f), ("bar_b", bar_b), ("paper", paper), ("cardmod", cardmod), ("clips", clips)):
    cq.exporters.export(s, OUT + "/%s.stl" % n, tolerance=0.05)
cq.Assembly().add(holder, name="A4 holder (#24)").add(bar_f, name="A4 clamp bar front (#24b)").add(bar_b, name="A4 clamp bar back (#24b)") \
    .add(clamp_l, name="A4 side clamp left (#24c)").add(clamp_r, name="A4 side clamp right (#24c)").save(OUT + "/a4_holder.step")
coords = {"layout": "a4_holder v5 (#24): one-piece A4 holder 327.6 x 269, whole A4 landscape supported; 2 clamp bars + 2 side clamps",
          "x_origin": "bed's left edge", "y_origin": "front edge of the holder (22 mm flat band, then the 7.2 mm front rim)", "surface_z": TOP + PAPER_T,
          "paper": dict(x0=(BED_W - A4_W) / 2, x1=(BED_W + A4_W) / 2, y0=PAPER_Y0, y1=PAPER_Y0 + A4_H),
          "drawable": draw, "bar_top_z": TOP + RIM_H + BAR_T, "side_clamp_top_z": TOP + 0.4 + CL_JAW,
          "a5_card_module": dict(y0=CM["y0"], y1=CM["y1"], card_surface_z=TOP + CM["t"] - 1.0 + 0.35)}
json.dump({"checks": {k: v for k, (v, ok) in C.items()}, "coords": coords, "volumes": vols}, open(OUT + "/a4_holder.json", "w"), indent=1)
