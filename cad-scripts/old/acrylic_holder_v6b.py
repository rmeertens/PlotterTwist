# Acrylic A4 plate holder v6 (#25d, 21 Dec 2026)
# Roland: "take another look at the acrylic holder - can we make it such that we only hold the A4 plate with small holders
# which take less plastic? So only make a holder for the plate itself"
# -> 2 IDENTICAL SIDE HOLDERS (left one turned 180 deg = right one), one along each bed edge, gripped by the same 4 bed clips
#    as the old tray (4.5 mm where the clip jaws grip, 0.6 mm free above them). Each one is an open frame: a 16 mm strip on
#    the bed and an outer wall with a 4 mm ledge, joined by 3 cross webs. The plate rests on the strip, the ledge and the
#    webs (the 6 mm acrylic spans the 203 mm between the two strips on its own: sag < 0.1 mm); the wall locates it
#    left/right, 2 corner stops front/back. Everything stands on the print sheet: prints flat, no supports (the openings
#    for the bed clips are short bridges). No middle floor, no cover.
# v6b (21 Dec 2026): Roland: "Can you also add slots for 25x8x2 magnets in the base?" -> 4 slots per holder, flush with the
#    faces the plate rests on (the plate lies on the magnets, as in v2-v5): 3 along the bed strip (y 30 / 108 / 186, clear of
#    the clip openings) and 1 across the middle web. 25.4 x 8.4 x 2.1 deep, 0.9 mm of plastic or more below.
# Coordinates: x 0 = bed's left edge, y 0 = front edge of the old tray (the plate's centre is at y 108 as before), z up
# from the glass.
import json
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "acr6"
BED_W = 235.0
T_EDGE, CLIP_TOP, UNDER = 4.5, 8.0, 8.6              # clip jaws grip 4.5 mm, jaw top z 8.0, 0.6 mm free above
CORNER = 12.0                                        # glass clips in the bed corners (free up to z 8.6)
CLIP_W, NOTCH_D, NOTCH_L, CLIP_REACH = 20.0, 7.0, 21.0, 6.0
CLIP_YS = (75.5, 145.5)
REF_Y0, REF_Y1 = 0.0, 216.0                          # the old tray's front / back (bed corner clips are at its ends)
ACR_W, ACR_H, ACR_T, CLR = 297.0, 210.0, 6.0, 1.0    # the A4 acrylic plate, 1 mm play each side
CY = (REF_Y0 + REF_Y1) / 2                           # 108: plate centre y
PB = UNDER + 2.4                                     # 11.0: plate bottom (2.4 mm of plastic over the clip notches)
PT = PB + ACR_T                                      # 17.0: plate top
WALL = 3.0                                           # end wall and corner stops
IN_W = 16.0                                          # strip on the bed (covers the clip notches x 0..7)
STOP_L = 20.0                                        # corner stops: 20 mm along the plate's front / back edge
LEDGE = 4.0                                          # plate rests 4 mm deep on the outer wall
WEB = 12.0                                           # cross webs (y width)
BAR_L, BAR_W, BAR_T, BAR_CLR = 25.0, 8.0, 2.0, 0.2     # Roland's magnets 25 x 8 x 2; slot +0.2 each side
POCK_DEPTH = BAR_T + 0.1
PX0 = BED_W / 2 - ACR_W / 2 - CLR                    # -32: end wall inner face
PY0, PY1 = CY - ACR_H / 2 - CLR, CY + ACR_H / 2 + CLR  # 2 .. 214: corner stop inner faces
X0 = PX0 - WALL                                      # -35
Y0, Y1 = PY0 - WALL, PY1 + WALL                      # -1 .. 217


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def mag_box(x, y, along_x, z0, z1):
    hx, hy = (BAR_L / 2 + BAR_CLR, BAR_W / 2 + BAR_CLR) if along_x else (BAR_W / 2 + BAR_CLR, BAR_L / 2 + BAR_CLR)
    return box(x - hx, x + hx, y - hy, y + hy, z0, z1)


MAGS_L = [(IN_W / 2, CY + dy, False) for dy in (-78.0, 0.0, 78.0)] + [(PX0 / 2, CY, True)]   # left holder; the right one turned round


def holder_left():
    h = box(0, IN_W, Y0, Y1, 0, PB)                                   # strip on the bed
    h = h.union(box(X0, PX0 + LEDGE, Y0, Y1, 0, PB))                   # outer wall, lower part with the ledge
    h = h.union(box(X0, PX0, Y0, Y1, PB - 0.01, PT))                   # outer wall, upper part (plate top flush)
    for y0, y1 in ((Y0, Y0 + WEB), (CY - WEB / 2, CY + WEB / 2), (Y1 - WEB, Y1)):   # cross webs, wall to strip
        h = h.union(box(PX0, 0.01, y0, y1, 0, PB))
    for y0, y1 in ((Y0, PY0), (PY1, Y1)):                              # corner stops
        h = h.union(box(X0, PX0 + STOP_L, y0, y1, PB - 0.01, PT))
    # the clips (y 75.5 / 145.5) aren't symmetric about the plate centre (y 108), so each holder gets the openings for
    # both sides (75.5 / 145.5 and 70.5 / 140.5): then the right one is the same part turned round
    for cy in sorted(set(CLIP_YS) | {2 * CY - c for c in CLIP_YS}):
        h = h.cut(box(X0 - 1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER))   # clip notch (jaw sits on 4.5 mm)
        h = h.cut(box(X0 - 1, 0, cy - NOTCH_L / 2, cy + NOTCH_L / 2, -1, UNDER))          # clip body + its way in, under the wall
    for y0, y1 in ((REF_Y0 - 2, REF_Y0 + CORNER), (REF_Y1 - CORNER, REF_Y1 + 2)):   # glass corner clips
        h = h.cut(box(-1, CORNER, y0, y1, -1, UNDER))
    for x, y, ax in MAGS_L:
        h = h.cut(mag_box(x, y, ax, PB - POCK_DEPTH, PB + 1))
    h = h.cut(cq.Workplane("XY").workplane(offset=PT - 0.5).center(X0 + 11.5, Y0 + WALL / 2)          # label on the front stop
              .text("#25d", 2.2, 0.6, kind="bold", halign="center", valign="center"))
    return h.clean()


left = holder_left()
right = holder_left().rotate((BED_W / 2, CY, 0), (BED_W / 2, CY, 1), 180)
both = left.union(right)

# ---------- references ----------
acrylic = box(BED_W / 2 - ACR_W / 2, BED_W / 2 + ACR_W / 2, CY - ACR_H / 2, CY + ACR_H / 2, PB, PT)
clips = clip_path = glass = None
for cy in CLIP_YS:
    for x0, x1 in ((-4.5, CLIP_REACH), (BED_W - CLIP_REACH, BED_W + 4.5)):
        c = box(x0, x1, cy - CLIP_W / 2, cy + CLIP_W / 2, T_EDGE, CLIP_TOP)
        clips = c if clips is None else clips.union(c)
        pth = box(x0 - 60 if x0 < 0 else x0, x1 if x0 < 0 else x1 + 60, cy - CLIP_W / 2, cy + CLIP_W / 2, -11, CLIP_TOP).cut(
            box(0, BED_W, cy - 20, cy + 20, -12, T_EDGE))
        clip_path = pth if clip_path is None else clip_path.union(pth)
for x0, x1 in ((0, CORNER - 0.5), (BED_W - CORNER + 0.5, BED_W)):
    for y0, y1 in ((REF_Y0, REF_Y0 + CORNER - 0.5), (REF_Y1 - CORNER + 0.5, REF_Y1)):
        g = box(x0, x1, y0, y1, 0, UNDER - 0.6)
        glass = g if glass is None else glass.union(g)


def vol(a, b):
    try:
        return round(a.intersect(b).val().Volume(), 3)
    except Exception:
        return 0.0


B = both.val()
ins = lambda x, y, z: B.isInside(cq.Vector(x, y, z))
C = {}
C["holders identical (right = left turned round)"] = (round(left.val().Volume() - right.val().Volume(), 3), abs(left.val().Volume() - right.val().Volume()) < 0.01)
C["plate 297 x 210 x 6 fits (overlap mm3; play x / y each side mm)"] = (
    [vol(both, acrylic), round((PX0 * -1) - (ACR_W / 2 - BED_W / 2), 2), round(CY - ACR_H / 2 - PY0, 2)], vol(both, acrylic) == 0)
MAGS = MAGS_L + [(BED_W - x, 2 * CY - y, ax) for x, y, ax in MAGS_L]
in_slot = lambda x, y: any(abs(x - mx) <= (BAR_L if ax else BAR_W) / 2 + BAR_CLR and abs(y - my) <= (BAR_W if ax else BAR_L) / 2 + BAR_CLR for mx, my, ax in MAGS)
C["plate rests on both holders (plastic or a magnet right under it, over and past the bed edge)"] = (
    PB, all(in_slot(x, y) or ins(x, y, PB - 0.2) for x in (PX0 + 2, 2, 14, BED_W - 14, BED_W - 2, BED_W - PX0 - 2) for y in (5, 40, 108, 180, 211))
    and all(in_slot(x, y) or ins(x, y, PB - 0.2) for x in (-20, -10, BED_W + 10, BED_W + 20) for y in (5, 108, 211)))
C["plate located: end walls left / right, corner stops front / back"] = (
    WALL, all(ins(x, CY, PB + 3) for x in (PX0 - 1, BED_W - PX0 + 1)) and all(ins(PX0 + 5, y, PB + 3) for y in (PY0 - 1, PY1 + 1))
    and all(ins(BED_W - PX0 - 5, y, PB + 3) for y in (PY0 - 1, PY1 + 1)))
C["plate top flush with the walls (z)"] = (PT, ins(PX0 - 1, CY, PT - 0.2) and not ins(PX0 - 1, CY, PT + 0.2))
C["front / back edges free to lift the plate (no stop past x)"] = (
    PX0 + STOP_L, not ins(PX0 + STOP_L + 1, PY0 - 1, PB + 1) and not ins(BED_W / 2, PY0 - 1, 2))
C["bed clips fit their notches (mm3)"] = (vol(both, clips), vol(both, clips) == 0)
C["clips slide in under the shelves (mm3; gap above the jaws mm)"] = ([vol(both, clip_path), round(UNDER - CLIP_TOP, 2)], vol(both, clip_path) == 0)
C["clip zones 4.5 thick"] = (T_EDGE, all(ins(x, cy, T_EDGE - 0.2) and not ins(x, cy, T_EDGE + 0.2) for cy in CLIP_YS for x in (3, BED_W - 3)))
C["glass clips in the bed corners free up to z (mm)"] = (UNDER, vol(both, glass) == 0)
clip_zone = None
for cy in sorted(set(CLIP_YS) | {2 * CY - c for c in CLIP_YS}):
    for x0, x1 in ((-60, NOTCH_D + 1), (BED_W - NOTCH_D - 1, BED_W + 60)):
        z = box(x0, x1, cy - NOTCH_L / 2 - 0.8, cy + NOTCH_L / 2 + 0.8, -1, UNDER)
        clip_zone = z if clip_zone is None else clip_zone.union(z)
C["8 magnet slots 25x8x2, flush under the plate, open on top, >= 0.8 mm plastic below, clear of the clip openings"] = (
    len(MAGS), all(not ins(x, y, PB - 1.0) and not ins(x, y, PB + 0.1) and ins(x, y, PB - POCK_DEPTH - 0.8) for x, y, ax in MAGS)
    and all(vol(mag_box(x, y, ax, PB - POCK_DEPTH - 0.8, PB), clip_zone) == 0 for x, y, ax in MAGS)
    and all(vol(mag_box(x, y, ax, PB - POCK_DEPTH, PB), acrylic.translate((0, 0, -POCK_DEPTH))) > 0.99 * (BAR_L + 0.4) * (BAR_W + 0.4) * POCK_DEPTH for x, y, ax in MAGS))
C["plate opening = A4 + 1 mm each side (mm)"] = ([round(BED_W - 2 * PX0, 2), round(PY1 - PY0, 2)], abs(BED_W - 2 * PX0 - 299) < 0.01 and abs(PY1 - PY0 - 212) < 0.01)
pr = {}
b = left.val().BoundingBox()
pr = [round(max(b.xlen, b.ylen), 1), round(min(b.xlen, b.ylen), 1), round(b.zlen, 1)]
C["prints flat (mm; <= 250 x 214)"] = (pr, pr[0] <= 248 and pr[1] <= 214)
C["stands on the sheet: wall, strip and webs reach z 0"] = (0, all(ins(x, y, 0.2) for x in (X0 + 1, PX0 + 2, -15, 14) for y in (Y0 + 3, CY)))
fails = [k for k, (v, ok) in C.items() if not ok]
for k, (v, ok) in C.items():
    print("OK  " if ok else "FAIL", k, v)
print("FAILED:", fails)
vols = {"holder": left.val().Volume()}
print("volumes", {k: round(v, 1) for k, v in vols.items()}, "both holders %.0f cm3" % (2 * vols["holder"] / 1000))

os.makedirs(OUT, exist_ok=True)
# print flat on its bottom, as it sits on the bed
S = left
bb = S.val().BoundingBox()
if bb.ylen > bb.xlen:
    S = S.rotate((0, 0, 0), (0, 0, 1), 90)
    bb = S.val().BoundingBox()
cq.exporters.export(S.translate((-bb.xmin - bb.xlen / 2 + 125, -bb.ymin - bb.ylen / 2 + 110, -bb.zmin)),
                    OUT + "/25d_acrylic_a4_plate_holder_print_2x.stl", tolerance=0.02)
for n, s in (("left", left), ("right", right), ("acrylic", acrylic), ("clips", clips)):
    cq.exporters.export(s, "%s/%s.stl" % (OUT, n), tolerance=0.05)
cq.exporters.export(cq.Assembly().add(left, name="Acrylic plate holder left (#25d)").add(right, name="Acrylic plate holder right (#25d)")
                    .toCompound(), OUT + "/acrylic_plate_holder.step")
json.dump({"checks": {k: v for k, (v, ok) in C.items()}, "volumes": vols,
           "coords": {"plate_x": [BED_W / 2 - ACR_W / 2, BED_W / 2 + ACR_W / 2], "plate_y": [CY - ACR_H / 2, CY + ACR_H / 2],
                      "plate_top_z": PT, "paper_top_z": PT + 0.1, "drawable_x": [0, BED_W], "drawable_y": [CY - ACR_H / 2, CY + ACR_H / 2],
                      "layout": "acrylic A4 plate holder v6 (#25d x 2): 6 mm A4 acrylic 297 x 210 on two side holders clipped to the bed"}},
          open(OUT + "/acrylic_holder.json", "w"), indent=1)
sys.exit(1 if fails else 0)
