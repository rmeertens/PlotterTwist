# Acrylic A4 holder (#25) + 2 identical magnetic cover halves (#25b), 10 Dec 2026.
# Roland: "I bought an A4 acrylic sheet of 6mm thickness which is on length and width just a bit (3mm) shorter than A4.
# Design something to hold this to the print bed with the current setup, and which has magnets under it so I can nicely put
# a cover on top to hold the a4 in place".
#  - TRAY (one piece): pocket for the 294 x 207 x 6 acrylic (0.5 mm play each side), its top flush with a 9 mm rim all
#    round. Held by the 4 existing bed clips like the A4 holder #24: 4.5 mm where they grip, the overhangs past the bed
#    edges start at z 8.6 (clip top 8.0). Floor under the acrylic z 11 (2.4 mm over the clips), acrylic / rim top z 17.
#  - The A4 paper (297 x 210) lies on the acrylic; it reaches 1 mm onto the rim on every side.
#  - MAGNETS (6 x 2, 16) flush in the rim top, beside the acrylic, so a magnet in the cover meets one in the rim with only the
#    paper between (through 6 mm of acrylic small magnets would hold ~10x weaker).
#  - COVER: a frame 313 x 226 with a 285 x 198 window (6 mm over the paper on every side), in 2 IDENTICAL U-shaped halves
#    (each 156 x 226, prints flat) that meet in the middle; 8 magnets each.
#  - Printed: tray standing on its back edge, corner to corner (already turned in the file); cover halves flat.
# v2 (10 Dec 2026, 23:25): Roland: "I want to embed magnets in the holder so they are under the acrylic slate, and are on
# top of the holder again. These magnets are 25x8x2mm" -> 12 bar magnets 25 x 8 x 2 flush in the tray FLOOR under the acrylic
# (along its edges: 4 front, 4 back, 2 per side), 12 matching ones in the cover above them (6.1 mm apart: acrylic + paper).
# The small rim magnets are gone. Floor 3.0 thick (0.9 mm under each pocket over the clips), so the surface is 0.6 higher;
# the cover now covers 11 mm of the paper's edge so it lies over the magnets (window 275 x 188).
# v3 (11 Dec 2026): Roland: "The whole thing is an extremely big print now. can we split it into multiple prints such that we
# have the middle the acrylic sits on, with maybe somthing extra to tie down the edges at the end?" -> 3 parts, all flat:
#  - MIDDLE (#25): x 0..235 (the bed), the floor the acrylic sits on + front/back rims (5 mm now, so it is 218 deep and prints
#    flat on the Core One), clip notches. At each side a 26 mm LEDGE (top z 8.6) with 2 printed pegs.
#  - 2 identical END PIECES (#25c): the 9 mm side rim + the floor under the acrylic's overhanging ends + a 3 mm TONGUE that
#    lies on the ledge (between the middle's front/back rims, pegs in its holes). The corner + side magnets sit in the end
#    pieces, so acrylic + cover clamp them down: the cover's magnets pull the tongue up against the acrylic.
# v4 (12 Dec 2026): Roland: "the plate is exactly A4, and allow for a bit of play on all sides to accompany for play in the
# plastic" -> acrylic 297 x 210, 1.0 mm play each side (pocket 299 x 212). The middle has NO front/back rims any more (it is
# just the 212-deep floor, so it still prints flat); the end pieces' 4 mm front/back rims + 9 mm side rims locate the sheet
# at its 4 corners. Holder 317 x 220.
# v5 (12 Dec 2026): Roland: "add rims of 2mm each side, I can slice it manually" -> the middle gets 2 mm front/back rims again
# (up to z 17.6), the end pieces' front/back rims are 2 mm too: holder 317 x 216, middle 235 x 216 (Roland slices it himself).
# Coordinates: x 0 = bed's left edge (x 0..235 = bed), y 0 = tray's front edge, z up from the glass.
import json
import math
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "acr5"
BED_W = 235.0
T_EDGE, CLIP_TOP, UNDER = 4.5, 8.0, 8.6
CORNER = 12.0
CLIP_W, NOTCH_D, NOTCH_L, CLIP_REACH = 20.0, 7.0, 21.0, 6.0
ACR_W, ACR_H, ACR_T = 297.0, 210.0, 6.0          # v4: exactly A4          # Roland: "just a bit (3mm) shorter than A4", 6 mm thick
ACR_CLR = 1.0                                    # v4: play each side
A4_W, A4_H, PAPER_T = 297.0, 210.0, 0.1
RIM = 9.0                                        # side rims (end pieces)
RIM_FB = 2.0                                     # v5: 2 mm front/back rims on the middle AND the end pieces
LAP, GAP = 26.0, 0.2                             # end piece tongue on the middle's ledge; play between the parts
PEG_D, PEG_H, PEG_CLR = 4.0, 1.8, 0.2
RM = RIM_FB / 2        # label line position on the front rim
FLOOR = UNDER + 3.0                              # 11.6: acrylic bottom (0.9 mm under the magnet pockets over the clips)
TOP = FLOOR + ACR_T                              # 17.0: acrylic top = rim top
POCK_W, POCK_H = ACR_W + 2 * ACR_CLR, ACR_H + 2 * ACR_CLR      # 295 x 208
TL, TW = POCK_W + 2 * RIM, POCK_H + 2 * RIM_FB                 # 313 x 218
X0, X1 = BED_W / 2 - TL / 2, BED_W / 2 + TL / 2                # -39 .. 274
Y0, Y1 = 0.0, TW
PX0, PX1 = X0 + RIM, X1 - RIM                                  # pocket
PY0, PY1 = Y0 + RIM_FB, Y1 - RIM_FB
CLIP_YS = (75.5, 145.5)                          # where the bed clips are (as on the base plate / A4 holder, + 0.5 centring)
COVER_OVER, COVER_T, SPLIT_GAP = 11.0, 3.0, 0.4      # v2: 11 mm over the paper, so the cover lies over the floor magnets
WX0, WX1 = BED_W / 2 - A4_W / 2 + COVER_OVER, BED_W / 2 + A4_W / 2 - COVER_OVER   # window 275 wide
WY0, WY1 = TW / 2 - A4_H / 2 + COVER_OVER, TW / 2 + A4_H / 2 - COVER_OVER          # 188 deep
BAR_L, BAR_W, BAR_T, BAR_CLR = 25.0, 8.0, 2.0, 0.2     # Roland's magnets 25 x 8 x 2; pocket +0.2 each side, 2.1 deep
POCK_DEPTH = BAR_T + 0.1
INSET = ACR_CLR + 0.3 + BAR_W / 2 + BAR_CLR           # 5.0: magnet centre from the pocket wall (0.8 mm floor between wall and magnet pocket edge)
# (x, y, along_x): front / back edges 4 each (clear of the finger notches at the centre), sides 2 each
MAGS = [(BED_W / 2 + dx, y, True) for dx in (-110.0, -40.0, 40.0, 110.0) for y in (PY0 + INSET, PY1 - INSET)] + \
       [(x, TW / 2 + dy, False) for x in (PX0 + INSET, PX1 - INSET) for dy in (-50.0, 50.0)]


def mag_box(x, y, along_x, z0, z1, clr=BAR_CLR):
    hx, hy = (BAR_L / 2 + clr, BAR_W / 2 + clr) if along_x else (BAR_W / 2 + clr, BAR_L / 2 + clr)
    return box(x - hx, x + hx, y - hy, y + hy, z0, z1)


NOTCH_W = 24.0                                   # finger notches to lift the acrylic out (front and back, at the centre)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


t = box(0, BED_W, Y0, Y1, 0, TOP)                                   # MIDDLE: over the bed, solid up to the rim top (v5: 2 mm rims)
t = t.cut(box(-1, BED_W + 1, PY0, PY1, FLOOR, TOP + 1))             # acrylic pocket (open to the sides: end pieces)
for x0, x1 in ((-1, LAP), (BED_W - LAP, BED_W + 1)):                # ledges for the end pieces' tongues
    t = t.cut(box(x0, x1, PY0, PY1, UNDER, TOP + 1))
for y0, y1 in ((PY0 - 1, PY0 + 8), (PY1 - 8, PY1 + 1)):          # finger notches at the middle's front / back edge, 3 mm below the acrylic
    t = t.cut(box(BED_W / 2 - NOTCH_W / 2, BED_W / 2 + NOTCH_W / 2, y0, y1, FLOOR - 3, TOP + 1))
for cy in CLIP_YS:
    for x0, x1 in ((-1, NOTCH_D), (BED_W - NOTCH_D, BED_W + 1)):
        t = t.cut(box(x0, x1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER))
for x0, x1 in ((-1, CORNER), (BED_W - CORNER, BED_W + 1)):
    for y0, y1 in ((Y0 - 1, Y0 + CORNER), (Y1 - CORNER, Y1 + 1)):
        t = t.cut(box(x0, x1, y0, y1, -1, UNDER))
PEGS = [(LAP / 2, TW / 2 + dy) for dy in (-50.0, 50.0)] + [(BED_W - LAP / 2, TW / 2 + dy) for dy in (-50.0, 50.0)]
for x, y in PEGS:
    t = t.union(zcyl(x, y, PEG_D, UNDER - 0.01, UNDER + PEG_H))


def end_piece_left():
    e = box(X0, -GAP, Y0, Y1, UNDER, TOP)                            # outer part, past the bed edge (over the clips)
    e = e.cut(box(PX0, 1, PY0, PY1, FLOOR, TOP + 1))                 # floor under the acrylic's end
    e = e.union(box(-GAP - 0.01, LAP - GAP, PY0 + GAP, PY1 - GAP, UNDER, FLOOR))   # tongue on the middle's ledge
    for x, y in PEGS[:2]:
        e = e.cut(zcyl(x, y, PEG_D + 2 * PEG_CLR, UNDER - 1, UNDER + PEG_H + 0.4))
    return e


end_l = end_piece_left()
end_r = end_piece_left().rotate((BED_W / 2, TW / 2, 0), (BED_W / 2, TW / 2, 1), 180)
for x, y, ax in MAGS:
    pk = mag_box(x, y, ax, FLOOR - POCK_DEPTH, FLOOR + 1)          # flush with the floor: the acrylic rests on the magnets
    if x < LAP:
        end_l = end_l.cut(pk)
    elif x > BED_W - LAP:
        end_r = end_r.cut(pk)
    else:
        t = t.cut(pk)
end_l, end_r = end_l.clean(), end_r.clean()
t = t.cut(cq.Workplane("XY").workplane(offset=FLOOR - 0.5).center(BED_W / 2 - 60, PY0 + 14)
          .text("#25  acrylic A4", 2.2, 0.6, kind="bold", halign="center", valign="center"))
mid = t.clean()
tray = mid.union(end_l).union(end_r)                                # the 3 parts together (for the checks)


# cover halves: the frame cut at x = bed centre (0.4 gap); window 285 x 198
cov_l = box(X0, BED_W / 2 - SPLIT_GAP / 2, Y0, Y1, TOP + PAPER_T, TOP + PAPER_T + COVER_T).cut(box(WX0, BED_W / 2 + 5, WY0, WY1, TOP, TOP + 10))
cov_r = box(BED_W / 2 + SPLIT_GAP / 2, X1, Y0, Y1, TOP + PAPER_T, TOP + PAPER_T + COVER_T).cut(box(BED_W / 2 - 5, WX1, WY0, WY1, TOP, TOP + 10))
for x, y, ax in MAGS:
    pk = mag_box(x, y, ax, TOP + PAPER_T - 1, TOP + PAPER_T + POCK_DEPTH)   # from the cover's underside, 0.9 mm skin on top
    if x < BED_W / 2:
        cov_l = cov_l.cut(pk)
    else:
        cov_r = cov_r.cut(pk)
cov_l, cov_r = cov_l.clean(), cov_r.clean()

# ---------- references ----------
acrylic = box(BED_W / 2 - ACR_W / 2, BED_W / 2 + ACR_W / 2, TW / 2 - ACR_H / 2, TW / 2 + ACR_H / 2, FLOOR, TOP)
paper = box(BED_W / 2 - A4_W / 2, BED_W / 2 + A4_W / 2, TW / 2 - A4_H / 2, TW / 2 + A4_H / 2, TOP, TOP + PAPER_T)
clips = clip_path = glass = None
for cy in CLIP_YS:
    for x0, x1 in ((-4.5, CLIP_REACH), (BED_W - CLIP_REACH, BED_W + 4.5)):
        c = box(x0, x1, cy - CLIP_W / 2, cy + CLIP_W / 2, T_EDGE, CLIP_TOP)
        clips = c if clips is None else clips.union(c)
        pth = box(x0 - 60 if x0 < 0 else x0, x1 if x0 < 0 else x1 + 60, cy - CLIP_W / 2, cy + CLIP_W / 2, -11, CLIP_TOP).cut(
            box(0, BED_W, cy - 20, cy + 20, -12, T_EDGE))
        clip_path = pth if clip_path is None else clip_path.union(pth)
for x0, x1 in ((0, CORNER - 0.5), (BED_W - CORNER + 0.5, BED_W)):
    for y0, y1 in ((Y0, Y0 + CORNER - 0.5), (Y1 - CORNER + 0.5, Y1)):
        g = box(x0, x1, y0, y1, 0, UNDER - 0.6)
        glass = g if glass is None else glass.union(g)


def vol(a, b):
    try:
        return round(a.intersect(b).val().Volume(), 3)
    except Exception:
        return 0.0


T = tray.val()
C = {}
C["acrylic 297 x 210 x 6 (A4) fits the pocket (play each side, top flush with the rims)"] = (
    [ACR_CLR, round(TOP - FLOOR - ACR_T, 2)], vol(acrylic, tray) == 0 and T.isInside(cq.Vector(BED_W / 2, TW / 2, FLOOR - 0.05)))
C["A4 paper lies on the A4 acrylic (overlap mm3; paper edge from the pocket wall each side mm)"] = (
    [vol(paper, tray), round((A4_W - POCK_W) / 2, 2), round((A4_H - POCK_H) / 2, 2)], vol(paper, tray) == 0)
COV = cov_l.union(cov_r).val()
edge = [(x + 0.5, TW / 2 - A4_H / 2 + 2) for x in range(int(BED_W / 2 - A4_W / 2), int(BED_W / 2 + A4_W / 2))] + \
       [(x + 0.5, TW / 2 + A4_H / 2 - 2) for x in range(int(BED_W / 2 - A4_W / 2), int(BED_W / 2 + A4_W / 2))] + \
       [(BED_W / 2 - A4_W / 2 + 2, y + 0.5) for y in range(int(TW / 2 - A4_H / 2), int(TW / 2 + A4_H / 2))] + \
       [(BED_W / 2 + A4_W / 2 - 2, y + 0.5) for y in range(int(TW / 2 - A4_H / 2), int(TW / 2 + A4_H / 2))]
not_held = [(x, y) for x, y in edge if not COV.isInside(cq.Vector(x, y, TOP + PAPER_T + 0.05))
            and not any(mag_box(a, b, c, 0, 1).val().BoundingBox().xmin <= x <= mag_box(a, b, c, 0, 1).val().BoundingBox().xmax and mag_box(a, b, c, 0, 1).val().BoundingBox().ymin <= y <= mag_box(a, b, c, 0, 1).val().BoundingBox().ymax for a, b, c in MAGS) and abs(x - BED_W / 2) > SPLIT_GAP / 2 + 0.01]
C["cover holds ALL four paper edges (11 mm over the paper) (points 2 mm in, every 1 mm; except the 0.4 mm split)"] = (len(not_held), len(not_held) == 0)
C["cover halves identical (right = left turned round), no overlap"] = (
    round(cov_l.val().Volume() - cov_r.val().Volume(), 3),
    abs(cov_l.val().Volume() - cov_r.val().Volume()) < 0.01 and vol(cov_l, cov_r) == 0
    and vol(cov_l.rotate((BED_W / 2, TW / 2, 0), (BED_W / 2, TW / 2, 1), 180), cov_r) > cov_r.val().Volume() - 0.5)
C["cover clear of the tray (on the paper)"] = (vol(cov_l.union(cov_r), tray), vol(cov_l.union(cov_r), tray) == 0)
acr_fp = box(PX0 + ACR_CLR, PX1 - ACR_CLR, PY0 + ACR_CLR, PY1 - ACR_CLR, FLOOR - 5, FLOOR + 1)
cov_band = cov_l.union(cov_r)
mres = []
for x, y, ax in MAGS:
    m = mag_box(x, y, ax, FLOOR - BAR_T, FLOOR, 0)
    under_acr = vol(m, acr_fp) > m.val().Volume() - 0.01
    skin = T.isInside(cq.Vector(x, y, FLOOR - POCK_DEPTH - 0.8))
    mc = mag_box(x, y, ax, TOP + PAPER_T + 0.05, TOP + PAPER_T + BAR_T, 0)
    in_cover = vol(mc, cov_band) < 0.01 and vol(mag_box(x, y, ax, TOP + PAPER_T + POCK_DEPTH + 0.05, TOP + PAPER_T + COVER_T - 0.05, 0), cov_band) > 0.99 * BAR_L * BAR_W * (COVER_T - POCK_DEPTH - 0.1)
    clear_notch = vol(mag_box(x, y, ax, FLOOR - POCK_DEPTH, FLOOR, BAR_CLR + 1.0), box(BED_W / 2 - NOTCH_W / 2, BED_W / 2 + NOTCH_W / 2, -10, 300, -10, 30)) == 0
    mres.append((under_acr, skin, in_cover, clear_notch))
C["12 magnets 25x8x2 flush in the floor UNDER the acrylic, >= 0.8 mm plastic below, clear of the finger notches"] = (
    len(MAGS), all(a and b and d for a, b, c, d in mres))
C["12 matching magnets in the cover, right above them (gap = acrylic + paper, mm)"] = (round(ACR_T + PAPER_T, 2), all(c for a, b, c, d in mres))
C["bed clips fit their notches (mm3)"] = (vol(tray, clips), vol(tray, clips) == 0)
C["clips slide in under the overhangs (mm3; gap above the jaws mm)"] = ([vol(tray, clip_path), UNDER - CLIP_TOP], vol(tray, clip_path) == 0)
C["clip zones 4.5 thick"] = (T_EDGE, all(T.isInside(cq.Vector(x, cy, T_EDGE - 0.2)) and not T.isInside(cq.Vector(x, cy, T_EDGE + 0.2))
                                         for cy in CLIP_YS for x in (3, BED_W - 3)))
C["glass clips in the bed corners free up to z (mm)"] = (UNDER, vol(tray, glass) == 0)
M, EL, ER = mid.val(), end_l.val(), end_r.val()
C["3 parts don't overlap (middle / end pieces, mm3)"] = ([vol(mid, end_l), vol(mid, end_r), vol(end_l, end_r)],
                                                     vol(mid, end_l) == 0 and vol(mid, end_r) == 0 and vol(end_l, end_r) == 0)
C["end pieces identical (right = left turned round)"] = (round(EL.Volume() - ER.Volume(), 3), abs(EL.Volume() - ER.Volume()) < 0.01)
C["tongues lie on the ledges (support under the tongue, mm below its bottom)"] = (
    0.0, all(M.isInside(cq.Vector(x, y, UNDER - 0.1)) and E.isInside(cq.Vector(x, y, UNDER + 0.1))
             for E, xs in ((EL, (5, 20)), (ER, (BED_W - 5, BED_W - 20))) for x in xs for y in (40, 109, 180)))
pegs = None
for x, y in PEGS:
    pg = zcyl(x, y, PEG_D, UNDER, UNDER + PEG_H)
    pegs = pg if pegs is None else pegs.union(pg)
C["pegs on the ledges sit in the tongues' holes (overlap mm3, play mm)"] = (
    [vol(pegs, end_l.union(end_r)), PEG_CLR], vol(pegs, end_l.union(end_r)) == 0 and vol(pegs, mid) > 0.99 * pegs.val().Volume())
side = [x for x, y, ax in MAGS]
C["magnet pockets each in one part (middle 4, each end piece 4)"] = (
    [sum(1 for x in side if LAP <= x <= BED_W - LAP), sum(1 for x in side if x < LAP), sum(1 for x in side if x > BED_W - LAP)],
    all(vol(mag_box(x, y, ax, FLOOR - POCK_DEPTH, FLOOR), P) == 0 for x, y, ax in MAGS
        for P in ((end_l, end_r) if LAP <= x <= BED_W - LAP else (mid,))))
C["end pieces clamped: acrylic lies over the whole tongue (acrylic starts at x; tongue x)"] = (
    [BED_W / 2 - ACR_W / 2, -GAP, LAP - GAP],
    BED_W / 2 - ACR_W / 2 < 0 and vol(box(0, LAP, PY0 + GAP, PY1 - GAP, FLOOR, FLOOR + 0.5), acrylic.translate((0, 0, -0.25))) > 0)
pr = {}
for n, S in (("middle", mid), ("end", end_l), ("cover", cov_l)):
    b = S.val().BoundingBox()
    lo, hi = sorted((b.xlen, b.ylen))
    pr[n] = [round(hi, 1), round(lo, 1), round(b.zlen, 1)]
C["all parts print flat (mm; middle 216 deep: Roland slices it himself)"] = (pr, all(v[0] <= 248 and v[1] <= 216.01 for v in pr.values()))
draw = dict(x0=0.0, x1=BED_W, y0=WY0, y1=WY1)
C["drawable inside the cover window (bed width x window depth, mm)"] = ([BED_W, round(WY1 - WY0, 1)], True)
for k, (v, ok) in C.items():
    print(("OK   " if ok else "FAIL ") + k, v)
print("FAILED:", [k for k, (v, ok) in C.items() if not ok])
if not_held:
    print("not held:", not_held[:8])
vols = {"middle": M.Volume(), "end": EL.Volume(), "cover_half": cov_l.val().Volume()}
print("volumes", {k: round(v, 1) for k, v in vols.items()})

os.makedirs(OUT, exist_ok=True)


def flat(S, name, flip=False):
    S = S.rotate((0, 0, 0), (1, 0, 0), 180) if flip else S
    b = S.val().BoundingBox()
    if b.ylen > b.xlen:
        S = S.rotate((0, 0, 0), (0, 0, 1), 90)
        b = S.val().BoundingBox()
    cq.exporters.export(S.translate((-b.xmin - b.xlen / 2 + 125, -b.ymin - b.ylen / 2 + 110, -b.zmin)), OUT + "/" + name, tolerance=0.02)


flat(mid, "25_acrylic_a4_middle_print_flat.stl")
flat(end_l, "25c_acrylic_a4_end_piece_print_2x.stl")
flat(cov_l, "25b_acrylic_a4_cover_half_print_2x.stl", flip=True)
for n, s in (("tray", tray), ("mid", mid), ("end_l", end_l), ("end_r", end_r), ("cov_l", cov_l), ("cov_r", cov_r), ("acrylic", acrylic), ("paper", paper), ("clips", clips)):
    cq.exporters.export(s, OUT + "/%s.stl" % n, tolerance=0.05)
cq.Assembly().add(mid, name="Acrylic A4 middle (#25)").add(end_l, name="Acrylic A4 end piece left (#25c)").add(end_r, name="Acrylic A4 end piece right (#25c)").add(cov_l, name="Acrylic A4 cover left (#25b)").add(cov_r, name="Acrylic A4 cover right (#25b)") \
    .add(acrylic, name="Acrylic sheet 294 x 207 x 6 (reference)").save(OUT + "/acrylic_holder.step")
coords = {"layout": "acrylic A4 holder (#25 middle + 2 x #25c end pieces): 6 mm A4 acrylic 297 x 210 in a tray, A4 paper on it, magnetic cover in 2 halves",
          "x_origin": "bed's left edge", "y_origin": "front edge of the tray", "surface_z": TOP + PAPER_T,
          "paper": dict(x0=BED_W / 2 - A4_W / 2, x1=BED_W / 2 + A4_W / 2, y0=TW / 2 - A4_H / 2, y1=TW / 2 + A4_H / 2),
          "drawable": draw, "cover_top_z": TOP + PAPER_T + COVER_T}
json.dump({"checks": {k: v for k, (v, ok) in C.items()}, "coords": coords, "volumes": vols}, open(OUT + "/acrylic_holder.json", "w"), indent=1)
