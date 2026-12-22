# A4 bed (#23) for the Ender 5 pen plotter, 5 Dec 2026.
# Roland: "a new design for the 'printbed' which is still attachable to the normal bed, but where you can put an A4
# paper on, or insert a holder with an A5 paper so I can make larger designs". Chosen: whole plate, pens only (no jars),
# A4 landscape, REPLACES the base plate (#01) and is held by the same 4 bed clips (#05).
#
# Fixture coordinates (same as the base plate): origin = front-left corner of the plate, X right, Y to the back,
# Z up from the glass.
#  - Plate 235 x 220 (= base plate), 9 mm thick so the paper lies 1 mm above the clip jaws (jaw top z 8.0 nominal,
#    7.6 squeezed). At the 4 clips it is cut down to the base plate's 4.5 mm (notch 7 x 21, as in the modules).
#    Corners cut 12.5 x 12.5 for the glass clips.
#  - A4 landscape (297 x 210) lies between a FRONT rim (y 0-7.2) and a BACK rim (y 217.8-220), 1 mm high: Y is set by
#    the rims; X by the centre ticks (x 117.5) on both rims; the paper sticks out 31 mm left and right.
#  - Two magnetic CLAMP BARS (#23b, 2x) hold the paper's front and back edges (5 x 6x2 magnets each, 10 more in the plate).
#  - A5: the existing CARD MODULE (#02) + HOLD-DOWN FRAME (#03) sit on top of the plate: located by the back rim and two
#    low side rims (x 0-2.7 / 232.3-235), held by 4 magnets at the card module's own magnet spots. The card area is at the
#    SAME X/Y as on the base plate; only Z is 6 mm higher.
import json
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "a4out"
PX, PY = 235.0, 220.0
T_EDGE = 4.5          # clip zones (= base plate thickness)
TOP = 9.0             # paper platform
RIM_H = 1.0
CORNER = 12.5
CLIP_YS, CLIP_W, NOTCH_D, NOTCH_L = (75.0, 145.0), 20.0, 7.0, 21.0
JAW_TOP = T_EDGE + 3.5    # clip jaw top, nominal (squeezed: 7.6)
CLIP_REACH = 6.0
PAPER_T = 0.1
A4_W, A4_H = 297.0, 210.0
SLOT = A4_H + 0.6
BACK_RIM0 = 217.8                 # card module back edge 217.5 + 0.3
FRONT_RIM1 = BACK_RIM0 - SLOT     # 7.2
SIDE_RIM = 2.7                    # card module x 3..232, 0.3 clearance
MAG_D, MAG_T = 6.2, 2.2
CM = dict(x0=3.0, x1=232.0, y0=53.0, y1=217.5, t=3.0, mags=[(7.5, 120.0), (227.5, 120.0), (7.5, 182.0), (227.5, 182.0)])
BAR_X = (CORNER, PX - CORNER)
BAR_MAG_X = (25.0, 70.0, 117.5, 165.0, 210.0)
FRONT_MAG_Y = FRONT_RIM1 / 2                     # 3.6, in the front rim
BACK_MAG_Y = 214.2                               # under the paper (pocket 211.1-217.3; paper ends 217.5)
BAR_T = 3.0
SQUEEZE = 0.15
FRONT_BAR_Y = (0.0, FRONT_RIM1 + 6.0)            # 6 mm over the paper
BACK_BAR_Y = (BACK_MAG_Y - MAG_D / 2 - 0.6, PY)  # 210.9: covers its magnets + the back rim


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


# ---------- plate ----------
plate = box(0, PX, 0, PY, 0, TOP)
plate = plate.union(box(BAR_X[0], BAR_X[1], 0, FRONT_RIM1, TOP - 0.01, TOP + RIM_H))
plate = plate.union(box(BAR_X[0], BAR_X[1], BACK_RIM0, PY, TOP - 0.01, TOP + RIM_H))
for x0, x1 in ((0, SIDE_RIM), (PX - SIDE_RIM, PX)):
    plate = plate.union(box(x0, x1, CORNER, PY - CORNER, TOP - 0.01, TOP + RIM_H))
for cy in CLIP_YS:
    for x0, x1 in ((-1, NOTCH_D), (PX - NOTCH_D, PX + 1)):
        plate = plate.cut(box(x0, x1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, TOP + RIM_H + 1))
for x0, x1 in ((-1, CORNER), (PX - CORNER, PX + 1)):
    for y0, y1 in ((-1, CORNER), (PY - CORNER, PY + 1)):
        plate = plate.cut(box(x0, x1, y0, y1, -1, TOP + RIM_H + 1))
for x in BAR_MAG_X:
    plate = plate.cut(zcyl(x, FRONT_MAG_Y, MAG_D, TOP + RIM_H - MAG_T, TOP + RIM_H + 1))
    plate = plate.cut(zcyl(x, BACK_MAG_Y, MAG_D, TOP - MAG_T, TOP + 1))
for x, y in CM["mags"]:
    plate = plate.cut(zcyl(x, y, MAG_D, TOP - MAG_T, TOP + 1))
# centre ticks (x 117.5) on both rims + label
for y0, y1 in ((0, 2.5), (BACK_RIM0 + 0.6, PY)):
    tri = (cq.Workplane("XY").workplane(offset=TOP + RIM_H - 0.5)
           .polyline([(117.5 - 1.5, y0 if y0 == 0 else y1), (117.5 + 1.5, y0 if y0 == 0 else y1), (117.5, y1 if y0 == 0 else y0)])
           .close().extrude(1))
    plate = plate.cut(tri)
lab = (cq.Workplane("XY").workplane(offset=TOP + RIM_H - 0.5).center(45, FRONT_RIM1 / 2)
       .text("A4  centre >", 3.8, 1, kind="bold", halign="center", valign="center"))
plate = plate.cut(lab)
lab2 = (cq.Workplane("XY").workplane(offset=TOP + RIM_H - 0.5).center(190, FRONT_RIM1 / 2)
        .text("< centre  #23", 3.8, 1, kind="bold", halign="center", valign="center"))
plate = plate.cut(lab2)
plate = plate.clean()


# ---------- clamp bars (as assembled; print them upside down: flat top on the bed) ----------
def bar(y0, y1, rim_y0, rim_y1, mag_y, mag_on_rim):
    b = box(BAR_X[0], BAR_X[1], y0, y1, TOP + RIM_H, TOP + RIM_H + BAR_T)
    lip_lo = TOP + PAPER_T - SQUEEZE                        # presses the paper
    py0, py1 = (rim_y1, y1) if rim_y0 <= y0 + 0.01 else (y0, rim_y0)   # the part over the paper
    front = rim_y0 <= y0 + 0.01
    b = b.union(box(BAR_X[0], BAR_X[1], py0 + (0.3 if front else 0), py1 - (0 if front else 0.3), lip_lo, TOP + RIM_H + 0.01))   # 0.3 from the rim
    for x in BAR_MAG_X:
        z0 = TOP + RIM_H if mag_on_rim else lip_lo
        b = b.cut(zcyl(x, mag_y, MAG_D, z0 - 1, z0 + MAG_T))
    return b.clean()


front_bar = bar(FRONT_BAR_Y[0], FRONT_BAR_Y[1], 0.0, FRONT_RIM1, FRONT_MAG_Y, True)
back_bar = bar(BACK_BAR_Y[0], BACK_BAR_Y[1], BACK_RIM0, PY, BACK_MAG_Y, False)

# ---------- references ----------
clips = [box(-4.5, CLIP_REACH, cy - CLIP_W / 2, cy + CLIP_W / 2, T_EDGE, JAW_TOP) for cy in CLIP_YS] + \
        [box(PX - CLIP_REACH, PX + 4.5, cy - CLIP_W / 2, cy + CLIP_W / 2, T_EDGE, JAW_TOP) for cy in CLIP_YS]
clips = clips[0].union(clips[1]).union(clips[2]).union(clips[3])
paper = box((PX - A4_W) / 2, (PX + A4_W) / 2, FRONT_RIM1 + 0.3, FRONT_RIM1 + 0.3 + A4_H, TOP, TOP + PAPER_T)
cardmod = box(CM["x0"], CM["x1"], CM["y0"], CM["y1"], TOP, TOP + CM["t"])
for x0, x1 in ((CM["x0"] - 1, CORNER), (PX - CORNER, CM["x1"] + 1)):
    cardmod = cardmod.cut(box(x0, x1, PY - CORNER, CM["y1"] + 1, TOP - 1, TOP + 5))


def vol(a, b):
    try:
        return round(a.intersect(b).val().Volume(), 4)
    except Exception:
        return 0.0


C = {}
bb = plate.val().BoundingBox()
C["plate 235 x 220, max height (mm)"] = ([round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zmax, 2)], abs(bb.xlen - PX) < 0.01 and abs(bb.ylen - PY) < 0.01)
C["clips fit their notches (overlap mm3)"] = (vol(plate, clips), vol(plate, clips) == 0)
C["clip zones 4.5 thick (clips grip the same thickness as the base plate)"] = (
    T_EDGE, all(plate.val().isInside(cq.Vector(x, cy, T_EDGE - 0.2)) and not plate.val().isInside(cq.Vector(x, cy, T_EDGE + 0.2))
                for cy in CLIP_YS for x in (3, PX - 3)))
C["paper above the clip jaws by (mm)"] = (round(TOP - JAW_TOP, 2), TOP - JAW_TOP >= 0.9)
_pin = paper.intersect(box(SIDE_RIM, PX - SIDE_RIM, -5, PY + 5, -5, 30))   # outside the low side rims it lies over them
C["A4 fits between the rims, flat inside the side rims (clearance mm)"] = (round(SLOT - A4_H, 2), vol(_pin, plate) == 0)
C["card module #02 fits on top (overlap mm3, x/y play mm)"] = (
    [vol(cardmod, plate), round(CM["x0"] - SIDE_RIM, 2), round(BACK_RIM0 - CM["y1"], 2)], vol(cardmod, plate) == 0)
_up = SQUEEZE - PAPER_T + 0.001     # lifted by what the paper takes up: no overlap left
C["clamp bars clear the plate (on paper, overlap mm3)"] = (vol(front_bar.translate((0, 0, _up)), plate) + vol(back_bar.translate((0, 0, _up)), plate),
    vol(front_bar.translate((0, 0, _up)), plate) + vol(back_bar.translate((0, 0, _up)), plate) == 0)
C["clamp bar lips 0.3 from the rims, magnets inside the lips"] = ((0.3, round(BACK_MAG_Y + MAG_D / 2, 2)), BACK_MAG_Y + MAG_D / 2 <= BACK_RIM0 - 0.3 - 0.15 and vol(back_bar, box(0, PX, BACK_RIM0 - 0.3, PY + 1, 0, TOP + RIM_H - 0.001)) == 0
    and vol(front_bar, box(0, PX, -1, FRONT_RIM1 + 0.3, 0, TOP + RIM_H - 0.001)) == 0)
C["clamp bars press the paper (squeeze mm)"] = (SQUEEZE, vol(front_bar, paper) > 0 and vol(back_bar, paper) > 0)
pm = [zcyl(x, y, MAG_D, -5, 30) for x, y in CM["mags"]] + [zcyl(x, FRONT_MAG_Y, MAG_D, -5, 30) for x in BAR_MAG_X] + \
     [zcyl(x, BACK_MAG_Y, MAG_D, -5, 30) for x in BAR_MAG_X]
mags_cl = min(min(abs(x - n) for n in (0, PX)) for x, y in CM["mags"])
C["magnet pockets clear the clip notches and corners"] = (
    True, all(vol(m, clips) == 0 for m in pm) and all(not (min(abs(y - cy) for cy in CLIP_YS) < NOTCH_L / 2 + MAG_D / 2 and min(x, PX - x) < NOTCH_D + MAG_D / 2) for x, y in CM["mags"]))
draw = dict(x0=0.0, x1=PX, y0=FRONT_BAR_Y[1], y1=BACK_BAR_Y[0])
C["drawable on A4 (between the bars, plate width) mm"] = ([round(draw["x1"] - draw["x0"], 1), round(draw["y1"] - draw["y0"], 1)], True)
C["fits the Core One bed (250 x 220)"] = ([PX, PY], PX <= 250 and PY <= 220)
failed = [k for k, (v, ok) in C.items() if not ok]
for k, (v, ok) in C.items():
    print(("OK   " if ok else "FAIL ") + k, v)
print("FAILED:", failed)
print("volumes mm3: plate %.0f, front bar %.0f, back bar %.0f" % (plate.val().Volume(), front_bar.val().Volume(), back_bar.val().Volume()))

import os
os.makedirs(OUT, exist_ok=True)
cq.exporters.export(plate, OUT + "/23_a4_bed.stl", tolerance=0.02)
fb_print = front_bar.rotate((0, 0, 0), (1, 0, 0), 180)
bb_print = back_bar.rotate((0, 0, 0), (1, 0, 0), 180)
cq.exporters.export(fb_print, OUT + "/23b_a4_clamp_bar_front.stl", tolerance=0.02)
cq.exporters.export(bb_print, OUT + "/23c_a4_clamp_bar_back.stl", tolerance=0.02)
for n, s in (("plate", plate), ("front_bar", front_bar), ("back_bar", back_bar), ("paper", paper), ("cardmod", cardmod), ("clips", clips)):
    cq.exporters.export(s, OUT + "/%s.stl" % n, tolerance=0.05)
    s.val().exportBrep(OUT + "/%s.brep" % n)
asm = cq.Assembly().add(plate, name="A4 bed (#23)").add(front_bar, name="A4 clamp bar front (#23b)").add(back_bar, name="A4 clamp bar back (#23c)")
asm.save(OUT + "/a4_bed.step")
coords = {
    "layout": "a4_bed: A4 landscape on bed #23 (replaces the base plate), pens only; or the card module #02 + frame #03 on top for A5",
    "surface_z": round(TOP + PAPER_T, 2),
    "paper": {"x0": (PX - A4_W) / 2, "x1": (PX + A4_W) / 2, "y0": FRONT_RIM1 + 0.3, "y1": FRONT_RIM1 + 0.3 + A4_H},
    "drawable": draw,
    "clamp_bar_top_z": TOP + RIM_H + BAR_T,
    "a5_card_module_on_a4_bed": {"card_area_same_xy_as_base_plate": True, "z_offset_vs_base_plate": TOP - 3.0,
                                 "card_surface_z_card_0.35": round(TOP + CM["t"] - 1.0 + 0.35, 2), "frame_top_z": TOP + CM["t"] + 3.0},
}
json.dump({"checks": {k: v for k, (v, ok) in C.items()}, "coords": coords}, open(OUT + "/a4_bed.json", "w"), indent=1)
print(json.dumps(coords, indent=1))
