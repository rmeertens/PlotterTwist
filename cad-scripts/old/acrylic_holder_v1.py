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
# Coordinates: x 0 = bed's left edge (x 0..235 = bed), y 0 = tray's front edge, z up from the glass.
import json
import math
import os
import sys

import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "acr1"
BED_W = 235.0
T_EDGE, CLIP_TOP, UNDER = 4.5, 8.0, 8.6
CORNER = 12.0
CLIP_W, NOTCH_D, NOTCH_L, CLIP_REACH = 20.0, 7.0, 21.0, 6.0
ACR_W, ACR_H, ACR_T = 294.0, 207.0, 6.0          # Roland: "just a bit (3mm) shorter than A4", 6 mm thick
ACR_CLR = 0.5
A4_W, A4_H, PAPER_T = 297.0, 210.0, 0.1
RIM = 9.0
FLOOR = UNDER + 2.4                              # 11.0: acrylic bottom
TOP = FLOOR + ACR_T                              # 17.0: acrylic top = rim top
POCK_W, POCK_H = ACR_W + 2 * ACR_CLR, ACR_H + 2 * ACR_CLR      # 295 x 208
TL, TW = POCK_W + 2 * RIM, POCK_H + 2 * RIM                    # 313 x 226
X0, X1 = BED_W / 2 - TL / 2, BED_W / 2 + TL / 2                # -39 .. 274
Y0, Y1 = 0.0, TW
PX0, PX1 = X0 + RIM, X1 - RIM                                  # pocket
PY0, PY1 = Y0 + RIM, Y1 - RIM
CLIP_YS = (75.5, 145.5)                          # where the bed clips are (as on the base plate / A4 holder, + 0.5 centring)
COVER_OVER, COVER_T, SPLIT_GAP = 6.0, 3.0, 0.4
WX0, WX1 = BED_W / 2 - A4_W / 2 + COVER_OVER, BED_W / 2 + A4_W / 2 - COVER_OVER   # window 285 wide
WY0, WY1 = TW / 2 - A4_H / 2 + COVER_OVER, TW / 2 + A4_H / 2 - COVER_OVER          # 198 deep
MAG_D, MAG_T = 6.2, 2.2
RM = RIM / 2
MAGS = [(BED_W / 2 + dx, y) for dx in (-140.0, -90.0, -30.0, 30.0, 90.0, 140.0) for y in (Y0 + RM, Y1 - RM)] + \
       [(x, TW / 2 + dy) for x in (X0 + RM, X1 - RM) for dy in (-50.0, 50.0)]
NOTCH_W = 24.0                                   # finger notches to lift the acrylic out (front and back, at the centre)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


t = box(0, BED_W, Y0, Y1, 0, TOP)                                   # over the bed: solid up to the rim top
t = t.union(box(X0, 0.01, Y0, Y1, UNDER, TOP))                      # overhangs (open below z 8.6, over the clips)
t = t.union(box(BED_W - 0.01, X1, Y0, Y1, UNDER, TOP))
t = t.cut(box(PX0, PX1, PY0, PY1, FLOOR, TOP + 1))                  # acrylic pocket
for y0, y1 in ((PY0 - 4, PY0 + 8), (PY1 - 8, PY1 + 4)):          # finger notches: 4 mm into the rim, 3 mm below the acrylic
    t = t.cut(box(BED_W / 2 - NOTCH_W / 2, BED_W / 2 + NOTCH_W / 2, y0, y1, FLOOR - 3, TOP + 1))
for cy in CLIP_YS:
    for x0, x1 in ((-1, NOTCH_D), (BED_W - NOTCH_D, BED_W + 1)):
        t = t.cut(box(x0, x1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER))
for x0, x1 in ((-1, CORNER), (BED_W - CORNER, BED_W + 1)):
    for y0, y1 in ((Y0 - 1, Y0 + CORNER), (Y1 - CORNER, Y1 + 1)):
        t = t.cut(box(x0, x1, y0, y1, -1, UNDER))
for x, y in MAGS:
    t = t.cut(zcyl(x, y, MAG_D, TOP - MAG_T, TOP + 1))
t = t.cut(cq.Workplane("XY").workplane(offset=TOP - 0.5).center(BED_W / 2 - 60, Y0 + RM)
          .text("#25  acrylic A4", 4, 1, kind="bold", halign="center", valign="center"))
tray = t.clean()


# cover halves: the frame cut at x = bed centre (0.4 gap); window 285 x 198
cov_l = box(X0, BED_W / 2 - SPLIT_GAP / 2, Y0, Y1, TOP + PAPER_T, TOP + PAPER_T + COVER_T).cut(box(WX0, BED_W / 2 + 5, WY0, WY1, TOP, TOP + 10))
cov_r = box(BED_W / 2 + SPLIT_GAP / 2, X1, Y0, Y1, TOP + PAPER_T, TOP + PAPER_T + COVER_T).cut(box(BED_W / 2 - 5, WX1, WY0, WY1, TOP, TOP + 10))
for x, y in MAGS:
    if x < BED_W / 2:
        cov_l = cov_l.cut(zcyl(x, y, MAG_D, TOP + PAPER_T - 1, TOP + PAPER_T + MAG_T))
    else:
        cov_r = cov_r.cut(zcyl(x, y, MAG_D, TOP + PAPER_T - 1, TOP + PAPER_T + MAG_T))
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
C["acrylic 294 x 207 x 6 fits the pocket (play each side, top flush with the rim)"] = (
    [ACR_CLR, round(TOP - FLOOR - ACR_T, 2)], vol(acrylic, tray) == 0 and T.isInside(cq.Vector(BED_W / 2, TW / 2, FLOOR - 0.05)))
C["A4 paper lies on the acrylic + rim (overlap mm3; paper onto the rim each side mm)"] = (
    [vol(paper, tray), round((A4_W - POCK_W) / 2, 2), round((A4_H - POCK_H) / 2, 2)], vol(paper, tray) == 0)
COV = cov_l.union(cov_r).val()
edge = [(x + 0.5, TW / 2 - A4_H / 2 + 2) for x in range(int(BED_W / 2 - A4_W / 2), int(BED_W / 2 + A4_W / 2))] + \
       [(x + 0.5, TW / 2 + A4_H / 2 - 2) for x in range(int(BED_W / 2 - A4_W / 2), int(BED_W / 2 + A4_W / 2))] + \
       [(BED_W / 2 - A4_W / 2 + 2, y + 0.5) for y in range(int(TW / 2 - A4_H / 2), int(TW / 2 + A4_H / 2))] + \
       [(BED_W / 2 + A4_W / 2 - 2, y + 0.5) for y in range(int(TW / 2 - A4_H / 2), int(TW / 2 + A4_H / 2))]
not_held = [(x, y) for x, y in edge if not COV.isInside(cq.Vector(x, y, TOP + PAPER_T + 0.05))
            and not any((x - a) ** 2 + (y - b) ** 2 < 3.2 ** 2 for a, b in MAGS) and abs(x - BED_W / 2) > SPLIT_GAP / 2 + 0.01]
C["cover holds ALL four paper edges (points 2 mm in, every 1 mm; except the 0.4 mm split)"] = (len(not_held), len(not_held) == 0)
C["cover halves identical (right = left turned round), no overlap"] = (
    round(cov_l.val().Volume() - cov_r.val().Volume(), 3),
    abs(cov_l.val().Volume() - cov_r.val().Volume()) < 0.01 and vol(cov_l, cov_r) == 0
    and vol(cov_l.rotate((BED_W / 2, TW / 2, 0), (BED_W / 2, TW / 2, 1), 180), cov_r) > cov_r.val().Volume() - 0.5)
C["cover clear of the tray (on the paper)"] = (vol(cov_l.union(cov_r), tray), vol(cov_l.union(cov_r), tray) == 0)
mag_ok = all(x - MAG_D / 2 >= X0 + 1.2 and x + MAG_D / 2 <= X1 - 1.2 and
             ((y - MAG_D / 2 >= Y0 + 1.2 and y + MAG_D / 2 <= PY0 - 1.2) or (y - MAG_D / 2 >= PY1 + 1.2 and y + MAG_D / 2 <= Y1 - 1.2) or
              (x + MAG_D / 2 <= PX0 - 1.2) or (x - MAG_D / 2 >= PX1 + 1.2)) for x, y in MAGS)
mag_ok = mag_ok and all(abs(x - BED_W / 2) > NOTCH_W / 2 + MAG_D / 2 + 1 for x, y in MAGS if y < PY0 or y > PY1)
C["16 magnets in the rim, beside the acrylic, >= 1.2 mm walls, clear of the finger notches"] = (len(MAGS), mag_ok)
C["bed clips fit their notches (mm3)"] = (vol(tray, clips), vol(tray, clips) == 0)
C["clips slide in under the overhangs (mm3; gap above the jaws mm)"] = ([vol(tray, clip_path), UNDER - CLIP_TOP], vol(tray, clip_path) == 0)
C["clip zones 4.5 thick"] = (T_EDGE, all(T.isInside(cq.Vector(x, cy, T_EDGE - 0.2)) and not T.isInside(cq.Vector(x, cy, T_EDGE + 0.2))
                                         for cy in CLIP_YS for x in (3, BED_W - 3)))
C["glass clips in the bed corners free up to z (mm)"] = (UNDER, vol(tray, glass) == 0)
best = (None, -1)
for i in range(0, 9001, 25):
    a = i / 100
    b = tray.rotate((0, 0, 0), (1, 0, 0), -90).rotate((0, 0, 0), (0, 0, 1), a).val().BoundingBox()
    m = min(250 - b.xlen, 220 - b.ylen)
    if m >= 0 and m > best[1]:
        best = (a, m, b.xlen, b.ylen, b.zlen)
C["tray prints standing on its back edge, corner to corner (angle, footprint, height; <= 250 x 220 x 270)"] = (
    [best[0]] + ([round(best[2], 1), round(best[3], 1), round(best[4], 1)] if best[0] is not None else []), best[0] is not None and best[4] <= 270)
cb = cov_l.val().BoundingBox()
C["cover half prints flat (mm, turned 90 deg: <= 250 x 220)"] = ([round(cb.ylen, 1), round(cb.xlen, 1)], cb.ylen <= 250 and cb.xlen <= 220)
draw = dict(x0=0.0, x1=BED_W, y0=WY0, y1=WY1)
C["drawable inside the cover window (bed width x window depth, mm)"] = ([BED_W, round(WY1 - WY0, 1)], True)
for k, (v, ok) in C.items():
    print(("OK   " if ok else "FAIL ") + k, v)
print("FAILED:", [k for k, (v, ok) in C.items() if not ok])
if not_held:
    print("not held:", not_held[:8])
vols = {"tray": T.Volume(), "cover_half": cov_l.val().Volume()}
print("volumes", {k: round(v, 1) for k, v in vols.items()}, "tray", [round(T.BoundingBox().xlen, 1), round(T.BoundingBox().ylen, 1), round(T.BoundingBox().zlen, 1)])

os.makedirs(OUT, exist_ok=True)
if best[0] is not None:
    st = tray.rotate((0, 0, 0), (1, 0, 0), -90).rotate((0, 0, 0), (0, 0, 1), best[0])
    sb = st.val().BoundingBox()
    cq.exporters.export(st.translate((-sb.xmin - sb.xlen / 2 + 125, -sb.ymin - sb.ylen / 2 + 110, -sb.zmin)), OUT + "/25_acrylic_a4_tray_print_standing.stl", tolerance=0.02)
cp = cov_l.rotate((0, 0, 0), (1, 0, 0), 180).rotate((0, 0, 0), (0, 0, 1), 90)
cpb = cp.val().BoundingBox()
cq.exporters.export(cp.translate((-cpb.xmin - cpb.xlen / 2 + 125, -cpb.ymin - cpb.ylen / 2 + 110, -cpb.zmin)), OUT + "/25b_acrylic_a4_cover_half_print_2x.stl", tolerance=0.02)
for n, s in (("tray", tray), ("cov_l", cov_l), ("cov_r", cov_r), ("acrylic", acrylic), ("paper", paper), ("clips", clips)):
    cq.exporters.export(s, OUT + "/%s.stl" % n, tolerance=0.05)
cq.Assembly().add(tray, name="Acrylic A4 tray (#25)").add(cov_l, name="Acrylic A4 cover left (#25b)").add(cov_r, name="Acrylic A4 cover right (#25b)") \
    .add(acrylic, name="Acrylic sheet 294 x 207 x 6 (reference)").save(OUT + "/acrylic_holder.step")
coords = {"layout": "acrylic A4 holder (#25): 6 mm acrylic 294 x 207 in a tray, A4 paper on it, magnetic cover in 2 halves",
          "x_origin": "bed's left edge", "y_origin": "front edge of the tray", "surface_z": TOP + PAPER_T,
          "paper": dict(x0=BED_W / 2 - A4_W / 2, x1=BED_W / 2 + A4_W / 2, y0=TW / 2 - A4_H / 2, y1=TW / 2 + A4_H / 2),
          "drawable": draw, "cover_top_z": TOP + PAPER_T + COVER_T}
json.dump({"checks": {k: v for k, (v, ok) in C.items()}, "coords": coords, "volumes": vols, "print_angle": best[0]}, open(OUT + "/acrylic_holder.json", "w"), indent=1)
