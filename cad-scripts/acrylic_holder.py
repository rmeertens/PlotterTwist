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
# v10 (21 Dec 2026): Roland: "wrong again - the heightened edge can be small, and at the edge of the paper needs to have
#    magnets instead of in the middle of the paper" -> back to the small 3 mm raised edge; the LEDGE under the plate edge is
#    now 12 mm wide along the sides AND along the front / back (74 mm from each corner), with the magnets in it right under
#    the outer 8 mm of the paper: per holder 3 along the side, 2 along the front, 2 along the back (14 in all). No magnets
#    under the middle of the paper, none in the raised edge. Two variants (argv[2]): "sides" = the raised edge along the
#    left / right plate edges only; "open" = no raised edge at all.
# v11 (21 Dec 2026): Roland: "looks good, can we also have side walls so the acrylic is really embedded?" -> variant
#    "embedded": the 3 mm raised edge along the sides AND along the front / back ledges (74 mm from each corner): the plate
#    sits in a pocket at all 4 corners; the middle of the front / back edges stays open to lift it out.
# Coordinates: x 0 = bed's left edge, y 0 = front edge of the old tray (the plate's centre is at y 108 as before), z up
# from the glass.
import json
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "acr10"
VARIANT = sys.argv[2] if len(sys.argv) > 2 else "sides"
assert VARIANT in ("open", "sides", "embedded")
TAG = {"open": "no_inner_walls", "sides": "side_walls", "embedded": "embedded"}[VARIANT]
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
LEDGE = 12.0                                         # v10: plate edge rests 12 mm deep on the side ledge (magnets in it)
EDGE_W = 12.0                                        # v10: front / back ledge under the plate edge
EDGE_EXT = 74.0                                      # front / back ledges reach 74 mm in from the plate corner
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


XE = PX0 + EDGE_EXT                                  # 42: end of the front / back ledges
MAG_IN = 0.8 + BAR_W / 2 + BAR_CLR                   # 5.0: magnet centre from the pocket wall (slot edge 0.2 past the plate edge)
MAGS_L = [(PX0 + MAG_IN, CY + dy, False) for dy in (-78.0, 0.0, 78.0)] + \
         [(x, y, True) for x in (-15.0, 28.0) for y in (PY0 + MAG_IN, PY1 - MAG_IN)]   # left holder; the right one turned round


def holder_left():
    h = box(0, IN_W, Y0, Y1, 0, PB)                                   # strip on the bed
    for y0, y1 in ((Y0, Y0 + WEB), (CY - WEB / 2, CY + WEB / 2), (Y1 - WEB, Y1)):   # cross webs, wall to strip
        h = h.union(box(PX0, 0.01, y0, y1, 0, PB))
    h = h.union(box(X0, PX0 + LEDGE, Y0, Y1, 0, PB))                   # side: outer wall + 12 mm ledge under the plate edge
    for y0, y1 in ((Y0, PY0 + EDGE_W), (PY1 - EDGE_W, Y1)):            # front / back: 12 mm ledges under the plate edge
        h = h.union(box(X0, XE, y0, y1, 0, PB))
    if VARIANT in ("sides", "embedded"):
        h = h.union(box(X0, PX0, Y0, Y1, PB - 0.01, PT))               # small raised edge (3 mm) along the side
    if VARIANT == "embedded":
        for y0, y1 in ((Y0, PY0), (PY1, Y1)):                          # ... and along the front / back ledges
            h = h.union(box(X0, XE, y0, y1, PB - 0.01, PT))
    # the clips (y 75.5 / 145.5) aren't symmetric about the plate centre (y 108), so each holder gets the openings for
    # both sides (75.5 / 145.5 and 70.5 / 140.5): then the right one is the same part turned round
    for cy in sorted(set(CLIP_YS) | {2 * CY - c for c in CLIP_YS}):
        h = h.cut(box(X0 - 1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER))   # clip notch (jaw sits on 4.5 mm)
        h = h.cut(box(X0 - 1, 0, cy - NOTCH_L / 2, cy + NOTCH_L / 2, -1, UNDER))          # clip body + its way in, under the wall
    for y0, y1 in ((REF_Y0 - 2, REF_Y0 + CORNER), (REF_Y1 - CORNER, REF_Y1 + 2)):   # glass corner clips
        h = h.cut(box(-1, CORNER, y0, y1, -1, UNDER))
    for x, y, ax in MAGS_L:
        h = h.cut(mag_box(x, y, ax, PB - POCK_DEPTH, PB + 1))
    h = h.cut(cq.Workplane("XY").workplane(offset=PB - 0.5).center(20.0, Y0 + 1.5)          # label on the front ledge, in front of the plate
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
if VARIANT == "embedded":
    C["plate embedded: 3 mm raised edge along the sides and the front / back ledges, flush with the plate top"] = (
        WALL, all(ins(x, y, PT - 0.2) and not ins(x, y, PT + 0.2) for x, y in ((PX0 - 1, CY), (BED_W - PX0 + 1, CY), (PX0 + 5, PY0 - 1), (XE - 1, PY0 - 1),
                                                                               (PX0 + 5, PY1 + 1), (BED_W - XE + 1, PY1 + 1), (BED_W - PX0 - 5, PY0 - 1)))
        and not ins(PX0 + 1, PY0 + 1, PB + 3))
    C["middle of the front / back edges open to lift the plate (raised edge ends at x)"] = (
        [XE, BED_W - XE], not any(ins(x, y, PB + 1) for x in (XE + 1, BED_W / 2, BED_W - XE - 1) for y in (PY0 - 1, PY1 + 1)))
elif VARIANT == "sides":
    C["small raised edge (3 mm) along the left / right plate edges, flush with the plate top"] = (
        WALL, all(ins(x, CY, PT - 0.2) and not ins(x, CY, PT + 0.2) for x in (PX0 - 1, BED_W - PX0 + 1)) and not ins(PX0 - 3.5, CY, PB + 3))
else:
    C["no raised edge at all"] = (0, not any(ins(x, CY, PB + 1) for x in (X0 + 0.5, PX0 - 0.5, BED_W - X0 - 0.5)))
if VARIANT != "embedded":
  C["nothing above the plate bottom along the front / back edges (lift it out anywhere)"] = (
    0, not any(ins(x, y, PB + 1) for x in (PX0 + 5, 20, BED_W / 2, BED_W - 20, BED_W - PX0 - 5) for y in (PY0 - 1, PY1 + 1)))
C["bed clips fit their notches (mm3)"] = (vol(both, clips), vol(both, clips) == 0)
C["clips slide in under the shelves (mm3; gap above the jaws mm)"] = ([vol(both, clip_path), round(UNDER - CLIP_TOP, 2)], vol(both, clip_path) == 0)
C["clip zones 4.5 thick"] = (T_EDGE, all(ins(x, cy, T_EDGE - 0.2) and not ins(x, cy, T_EDGE + 0.2) for cy in CLIP_YS for x in (3, BED_W - 3)))
C["glass clips in the bed corners free up to z (mm)"] = (UNDER, vol(both, glass) == 0)
clip_zone = None
for cy in sorted(set(CLIP_YS) | {2 * CY - c for c in CLIP_YS}):
    for x0, x1 in ((-60, NOTCH_D + 1), (BED_W - NOTCH_D - 1, BED_W + 60)):
        z = box(x0, x1, cy - NOTCH_L / 2 - 0.8, cy + NOTCH_L / 2 + 0.8, -1, UNDER)
        clip_zone = z if clip_zone is None else clip_zone.union(z)
edge_d = lambda x, y, ax: min(abs(x - (BED_W / 2 - ACR_W / 2)), abs(x - (BED_W / 2 + ACR_W / 2)), abs(y - (CY - ACR_H / 2)), abs(y - (CY + ACR_H / 2)))
C["14 magnet slots right at the paper edge (slot centre this far in from the paper edge, mm)"] = (
    sorted({round(edge_d(*m), 1) for m in MAGS}), len(MAGS) == 14 and all(edge_d(*m) <= 4.5 for m in MAGS))
C["14 magnet slots 25x8x2, flush under the plate, open on top, >= 0.8 mm plastic below, clear of the clip openings and corner clips"] = (
    len(MAGS), all(not ins(x, y, PB - 1.0) and not ins(x, y, PB + 0.1) and ins(x, y, PB - POCK_DEPTH - 0.8) for x, y, ax in MAGS)
    and all(vol(mag_box(x, y, ax, PB - POCK_DEPTH - 0.8, PB), clip_zone) == 0 for x, y, ax in MAGS)
    and all(vol(mag_box(x, y, ax, PB - POCK_DEPTH, PB), acrylic.translate((0, 0, -POCK_DEPTH))) > 0.95 * (BAR_L + 0.4) * (BAR_W + 0.4) * POCK_DEPTH for x, y, ax in MAGS)
    and all(vol(mag_box(x, y, ax, PB - POCK_DEPTH - 0.8, PB), glass.union(glass.translate((0, 0, 0)))) == 0 for x, y, ax in MAGS))
C["plate opening = A4 + 1 mm each side (mm)"] = ([round(BED_W - 2 * PX0, 2), round(PY1 - PY0, 2)], abs(BED_W - 2 * PX0 - 299) < 0.01 and abs(PY1 - PY0 - 212) < 0.01)
pr = {}
b = left.val().BoundingBox()
pr = [round(max(b.xlen, b.ylen), 1), round(min(b.xlen, b.ylen), 1), round(b.zlen, 1)]
C["prints flat (mm; <= 250 x 214)"] = (pr, pr[0] <= 248 and pr[1] <= 214)
C["stands on the sheet: wall, ledges, strip and webs reach z 0"] = (0, all(ins(x, y, 0.2) for x in (X0 + 1, PX0 + 2, -15, 14) for y in (Y0 + 3, CY))
    and all(ins(x, y, 0.2) for x, y in ((XE - 1, PY0 + 5), (30, PY1 - 5))))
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
                    OUT + "/25d_acrylic_a4_plate_holder_%s_print_2x.stl" % TAG, tolerance=0.02)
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
