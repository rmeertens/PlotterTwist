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
# v7 (21 Dec 2026): Roland: "I also want a wider edge which can embed these magnets so I can hold the paper at the top/bottom
#    edges or the side edges" + answers: extend the holders' corners (no extra parts), printed strips with magnets on top.
#    -> each holder gets a 14 mm RIM, flush with the plate top (z 17): along its side and 70 mm along the front and back
#    from each corner (hollow: a 3.5 mm deck on walls and ribs, so it still prints flat without supports), with 7 magnet
#    slots in its top (3 side, 2 front, 2 back). PAPER STRIPS: printed bars (3 mm) with magnets in their underside that lie
#    on the rim and 6 mm over the paper edge: 2 side strips (#25e) and 4 front/back strips (#25f), magnets right over the
#    rim magnets. The 8 slots under the plate (v6b) stay.
# v8 (21 Dec 2026): Roland: "Make two versions: one without the ribs to hold the glass plate, and one with the ribs on the
#    side - the magnets and locations can stay the same between the two" (ribs = the inner walls against the plate edge):
#    VARIANT "open": no inner walls, the rim stops 3 mm short of the plate edge all round (plate free to shift ~3 mm);
#    VARIANT "sides": inner walls only along the left / right plate edges (located left/right), front / back open.
#    Usage: acrylic_holder.py <out dir> open|sides. Rim, magnets, strips: the same in both.
# Coordinates: x 0 = bed's left edge, y 0 = front edge of the old tray (the plate's centre is at y 108 as before), z up
# from the glass.
import json
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "acr8"
VARIANT = sys.argv[2] if len(sys.argv) > 2 else "sides"
assert VARIANT in ("open", "sides")
TAG = {"open": "no_inner_walls", "sides": "side_walls"}[VARIANT]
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
R_W, DECK_T, RIM_EXT, RIB = 14.0, 3.5, 70.0, 3.0     # v7 rim: width, deck thickness, reach along front/back from the plate corner, ribs
STRIP_T, STRIP_OVER, STRIP_GAP = 3.0, 6.0, 0.5      # paper strips: thickness, over the paper edge, gap between strips
PX0 = BED_W / 2 - ACR_W / 2 - CLR                    # -32: end wall inner face
PY0, PY1 = CY - ACR_H / 2 - CLR, CY + ACR_H / 2 + CLR  # 2 .. 214: corner stop inner faces
X0 = PX0 - WALL                                      # -35
Y0, Y1 = PY0 - WALL, PY1 + WALL                      # -1 .. 217
X0N = PX0 - R_W                                      # -46: rim outer edge (side)
Y0N, Y1N = PY0 - R_W, PY1 + R_W                      # -12 .. 228: rim outer edges (front / back)
XE = PX0 + RIM_EXT                                   # 38: end of the front / back rims
PAPER_X0 = BED_W / 2 - ACR_W / 2                     # -31: paper (= plate) edge
SIDE_DECK_X1 = X0 + (0.01 if VARIANT == "sides" else 1.0)   # side rim deck ends at the inner wall, or 0.8 mm past its magnet slots
FRONT_DECK_Y1, BACK_DECK_Y0 = Y0 + 1.0, Y1 - 1.0     # front / back rim decks end 0.8 mm past their magnet slots (y 0 / 216)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def mag_box(x, y, along_x, z0, z1):
    hx, hy = (BAR_L / 2 + BAR_CLR, BAR_W / 2 + BAR_CLR) if along_x else (BAR_W / 2 + BAR_CLR, BAR_L / 2 + BAR_CLR)
    return box(x - hx, x + hx, y - hy, y + hy, z0, z1)


MAGS_L = [(IN_W / 2, CY + dy, False) for dy in (-78.0, 0.0, 78.0)] + [(PX0 / 2, CY, True)]   # left holder; the right one turned round


STRIP_SIDE = (X0N, PAPER_X0 + STRIP_OVER, Y0N, Y1N)                   # 2 x #25e: whole side, rim + 6 mm of paper
STRIP_FRONT = (PAPER_X0 + STRIP_OVER + STRIP_GAP, XE, Y0N, PY0 + 1 + STRIP_OVER)   # 4 x #25f: front / back, past the side strip
FMX = (STRIP_FRONT[0] + STRIP_FRONT[1]) / 2                          # front magnets symmetric about the strip's middle, so
RIM_MAGS_L = [(X0N + R_W / 2, CY + dy, False) for dy in (-78.0, 0.0, 78.0)] + \
             [(x, y, True) for x in (FMX - 17.0, FMX + 17.0) for y in ((Y0N + PY0) / 2, (PY1 + Y1N) / 2)]   # all 4 strips are one part


def holder_left():
    h = box(0, IN_W, Y0, Y1, 0, PB)                                   # strip on the bed
    for y0, y1 in ((Y0, Y0 + WEB), (CY - WEB / 2, CY + WEB / 2), (Y1 - WEB, Y1)):   # cross webs, wall to strip
        h = h.union(box(PX0, 0.01, y0, y1, 0, PB))
    h = h.union(box(X0, PX0 + LEDGE, Y0, Y1, 0, PB))                   # inner side wall, lower part with the ledge
    if VARIANT == "sides":
        h = h.union(box(X0, PX0, Y0, Y1, PB - 0.01, PT))               # inner side wall, upper part (locates the plate left/right)
    for y0, y1 in ((Y0, FRONT_DECK_Y1), (BACK_DECK_Y0, Y1)):           # posts from the bed strip up to the front / back rim (2 mm off the plate)
        h = h.union(box(0, IN_W, y0, y1, PB - 0.01, PT))
    # v7 rim: outer walls, end caps, ribs, deck
    h = h.union(box(X0N, X0N + WALL, Y0N, Y1N, 0, PT))
    for y0, y1 in ((Y0N, Y0N + WALL), (Y1N - WALL, Y1N)):
        h = h.union(box(X0N, XE, y0, y1, 0, PT))
    for y0, y1 in ((Y0N, FRONT_DECK_Y1), (BACK_DECK_Y0, Y1N)):
        h = h.union(box(XE - WALL, XE, y0, y1, 0, PT))
        for x in (-27.0, 17.0):                                         # ribs across the front / back rim
            h = h.union(box(x - RIB / 2, x + RIB / 2, y0, y1, 0, PT))
    for y in (CY - 68, CY - 20, CY + 20, CY + 68):                     # ribs across the side rim (clear of the clip openings)
        h = h.union(box(X0N, X0, y - RIB / 2, y + RIB / 2, 0, PT))
    h = h.union(box(X0N, SIDE_DECK_X1, Y0N, Y1N, PT - DECK_T, PT))      # side deck
    for y0, y1 in ((Y0N, FRONT_DECK_Y1), (BACK_DECK_Y0, Y1N)):
        h = h.union(box(X0N, XE, y0, y1, PT - DECK_T, PT))              # front / back deck
    # the clips (y 75.5 / 145.5) aren't symmetric about the plate centre (y 108), so each holder gets the openings for
    # both sides (75.5 / 145.5 and 70.5 / 140.5): then the right one is the same part turned round
    for cy in sorted(set(CLIP_YS) | {2 * CY - c for c in CLIP_YS}):
        h = h.cut(box(X0N - 1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER))   # clip notch (jaw sits on 4.5 mm)
        h = h.cut(box(X0N - 1, 0, cy - NOTCH_L / 2, cy + NOTCH_L / 2, -1, UNDER))          # clip body + its way in, under the rim
    for y0, y1 in ((Y0N - 1, REF_Y0 + CORNER), (REF_Y1 - CORNER, Y1N + 1)):   # glass corner clips (generous: they may wrap the edge)
        h = h.cut(box(-2, CORNER + 2, y0, y1, -1, UNDER))
    for x, y, ax in MAGS_L:
        h = h.cut(mag_box(x, y, ax, PB - POCK_DEPTH, PB + 1))
    for x, y, ax in RIM_MAGS_L:
        h = h.cut(mag_box(x, y, ax, PT - POCK_DEPTH, PT + 1))
    h = h.cut(cq.Workplane("XY").workplane(offset=PT - 0.5).center(XE - 12, Y0N + WALL / 2)          # label on the front rim
              .text("#25d", 2.2, 0.6, kind="bold", halign="center", valign="center"))
    return h.clean()


def strip(x0, x1, y0, y1, mags):
    st = box(x0, x1, y0, y1, PT + 0.1, PT + 0.1 + STRIP_T)
    for x, y, ax in mags:
        st = st.cut(mag_box(x, y, ax, PT + 0.1 - 1, PT + 0.1 + POCK_DEPTH))   # from below, 0.9 mm on top
    return st.clean()


side_mags = [m for m in RIM_MAGS_L if not m[2]]
front_mags = [m for m in RIM_MAGS_L if m[2] and m[1] < CY]
strip_side_l = strip(*STRIP_SIDE, side_mags)
strip_front_l = strip(*STRIP_FRONT, front_mags)


left = holder_left()
right = holder_left().rotate((BED_W / 2, CY, 0), (BED_W / 2, CY, 1), 180)
both = left.union(right)
rot = lambda w: w.rotate((BED_W / 2, CY, 0), (BED_W / 2, CY, 1), 180)
mirror_fb = lambda w: w.mirror("XZ", (0, CY, 0))
strips = [strip_side_l, rot(strip_side_l), strip_front_l, mirror_fb(strip_front_l), rot(strip_front_l), rot(mirror_fb(strip_front_l))]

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
if VARIANT == "sides":
    C["plate located left / right by the inner side walls; front / back open (>= 2.9 mm free)"] = (
        WALL, all(ins(x, CY, PB + 3) for x in (PX0 - 1, BED_W - PX0 + 1))
        and not any(ins(x, y, PB + 3) for x in (PX0 + 5, 20, BED_W - PX0 - 5) for y in (PY0 - 1.9, PY1 + 1.9)))
else:
    C["no inner walls: nothing within 2.9 mm of the plate edge (plate free to shift ~3 mm)"] = (
        3.0, not any(ins(x, y, PB + 3) for x, y in ((PX0 - 1.9, CY), (BED_W - PX0 + 1.9, CY), (PX0 + 5, PY0 - 1.9), (20, PY1 + 1.9), (BED_W - PX0 - 5, PY1 + 1.9))))
C["plate top flush with the rim (z)"] = (PT, ins(X0N + 1, CY, PT - 0.2) and not ins(X0N + 1, CY, PT + 0.2))
C["front / back edges free in the middle to lift the plate (rims end at x)"] = (
    [XE, BED_W - XE], not ins(XE + 1, PY0 - 1, PB + 1) and not ins(BED_W / 2, PY0 - 1, 2))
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
C["front / back rims tied to the bed strip by posts 2 mm off the plate"] = (
    [Y0, FRONT_DECK_Y1], all(ins(8, y, PB + 1) for y in (Y0 + 0.5, Y1 - 0.5)) and not ins(8, PY0 - 1.5, PB + 1))
C["prints flat (mm; <= 250 x 214)"] = (pr, pr[0] <= 248 and pr[1] <= 214)
C["stands on the sheet: walls, ribs, strip and webs reach z 0"] = (0, all(ins(x, y, 0.2) for x in (X0 + 1, PX0 + 2, -15, 14) for y in (Y0 + 3, CY))
    and all(ins(x, y, 0.2) for x, y in ((X0N + 1, CY), (XE - 1, Y0N + 5), (17, Y0N + 5), (X0N + 5, CY - 20))))
RIM_MAGS = RIM_MAGS_L + [(BED_W - x, 2 * CY - y, ax) for x, y, ax in RIM_MAGS_L]
C["14 rim magnet slots, flush with the rim top (z 17), open on top, >= 1.2 mm under them"] = (
    len(RIM_MAGS), all(not ins(x, y, PT - 1.0) and not ins(x, y, PT + 0.1) and ins(x, y, PT - POCK_DEPTH - 1.2) for x, y, ax in RIM_MAGS))
C["rim 14 mm wide, flush with the plate top, along the sides and 70 mm along front / back"] = (
    [R_W, RIM_EXT], all(ins(x, y, PT - 0.2) for x, y in ((X0N + 1, CY + 20), (X0 - 0.5, CY + 20), (XE - 1, Y0N + 1), (XE - 1, Y0 + 0.5), (BED_W - XE + 1, Y1N - 1)))
    and not ins(X0N - 0.5, CY, PT - 0.2))
S_ALL = strips[0]
for st in strips[1:]:
    S_ALL = S_ALL.union(st)
paper = box(PAPER_X0, BED_W - PAPER_X0, CY - ACR_H / 2, CY + ACR_H / 2, PT, PT + 0.1)
pins = lambda w, x, y, z: w.val().isInside(cq.Vector(x, y, z))
C["6 paper strips: on the rim, 6 mm over the paper edge, not touching each other or the holders"] = (
    [STRIP_OVER, len(strips)], vol(S_ALL, both) == 0 and vol(S_ALL, paper) == 0
    and abs(S_ALL.val().Volume() - sum(st.val().Volume() for st in strips)) < 0.5
    and all(pins(S_ALL, x, y, PT + 1.5) for x, y in ((PAPER_X0 + 3, CY + 20), (BED_W - PAPER_X0 - 3, CY + 20), (0, CY - ACR_H / 2 + 3), (BED_W, CY + ACR_H / 2 - 3)))
    and not pins(S_ALL, PAPER_X0 + 7, CY, PT + 1.5) and not pins(S_ALL, BED_W / 2, CY - ACR_H / 2 + 7, PT + 1.5))
C["strip magnets right over the rim magnets (slot from below, 0.9 mm on top)"] = (
    len(RIM_MAGS), all(not pins(S_ALL, x, y, PT + 1.0) and pins(S_ALL, x, y, PT + 0.1 + POCK_DEPTH + 0.4) for x, y, ax in RIM_MAGS))
rot_own = strip_front_l.rotate((FMX, CY, 0), (FMX, CY, 1), 180)      # turned round about its own middle: = the back one?
C["the 4 front/back strips are one part (turned round), the 2 side strips too"] = (
    round(vol(rot_own, mirror_fb(strip_front_l)), 1), abs(vol(rot_own, mirror_fb(strip_front_l)) - strip_front_l.val().Volume()) < 0.5
    and abs(vol(rot(strip_side_l), strips[1]) - strip_side_l.val().Volume()) < 0.5)
for n, st in (("side strip #25e", strip_side_l), ("front/back strip #25f", strip_front_l)):
    b2 = st.val().BoundingBox()
    C["%s prints flat (mm)" % n] = ([round(max(b2.xlen, b2.ylen), 1), round(min(b2.xlen, b2.ylen), 1), round(b2.zlen, 1)],
                                    max(b2.xlen, b2.ylen) <= 248 and min(b2.xlen, b2.ylen) <= 214)
fails = [k for k, (v, ok) in C.items() if not ok]
for k, (v, ok) in C.items():
    print("OK  " if ok else "FAIL", k, v)
print("FAILED:", fails)
vols = {"holder": left.val().Volume(), "strip_side": strip_side_l.val().Volume(), "strip_front": strip_front_l.val().Volume()}
print("volumes", {k: round(v, 1) for k, v in vols.items()}, "all printed parts %.0f cm3" % ((2 * vols["holder"] + 2 * vols["strip_side"] + 4 * vols["strip_front"]) / 1000))

os.makedirs(OUT, exist_ok=True)
# print flat on its bottom, as it sits on the bed
S = left
bb = S.val().BoundingBox()
if bb.ylen > bb.xlen:
    S = S.rotate((0, 0, 0), (0, 0, 1), 90)
    bb = S.val().BoundingBox()
cq.exporters.export(S.translate((-bb.xmin - bb.xlen / 2 + 125, -bb.ymin - bb.ylen / 2 + 110, -bb.zmin)),
                    OUT + "/25d_acrylic_a4_plate_holder_%s_print_2x.stl" % TAG, tolerance=0.02)
STRIP_FILES = {"strip_side": "25e_acrylic_paper_strip_side_print_2x.stl", "strip_front": "25f_acrylic_paper_strip_front_back_print_4x.stl"}
for n, st in (("strip_side", strip_side_l), ("strip_front", strip_front_l)):
    T = st.rotate((0, 0, 0), (1, 0, 0), 180)                          # upside down: the magnet slots open upwards while printing
    b3 = T.val().BoundingBox()
    if b3.ylen > b3.xlen:
        T = T.rotate((0, 0, 0), (0, 0, 1), 90)
        b3 = T.val().BoundingBox()
    cq.exporters.export(T.translate((-b3.xmin - b3.xlen / 2 + 125, -b3.ymin - b3.ylen / 2 + 110, -b3.zmin)), OUT + "/" + STRIP_FILES[n], tolerance=0.02)
for i, st in enumerate(strips):
    cq.exporters.export(st, "%s/strip_%d.stl" % (OUT, i), tolerance=0.05)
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
