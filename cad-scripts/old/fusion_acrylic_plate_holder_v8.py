import adsk.core, adsk.fusion, os

# Acrylic A4 plate holder v6 (#25d x 2, 21 Dec 2026), native in Fusion: the same as cad-scripts/acrylic_holder_v6.py.
# Roland: "take another look at the acrylic holder - can we make it such that we only hold the A4 plate with small holders
# which take less plastic? So only make a holder for the plate itself"
# 2 identical side holders (the right one is the left one turned 180 deg about the plate centre), each clipped by 2 bed
# clips: a 16 mm strip on the bed + an outer wall with a 4 mm ledge, joined by 3 cross webs; 2 corner stops. Replaces the
# tray / end pieces / cover of v1-v5 (assemblies "Acrylic A4 holder" and "... - parts laid out", removed).
# v6b (21 Dec 2026): Roland: "Can you also add slots for 25x8x2 magnets in the base?" -> 4 slots per holder, flush with
# the faces the plate rests on: 3 along the bed strip (y 30 / 108 / 186) and 1 across the middle web; 25.4 x 8.4 x 2.1.
# v7 (21 Dec 2026): Roland: "I also want a wider edge which can embed these magnets so I can hold the paper at the top/bottom
# edges or the side edges" (+ extend the holders' corners, printed strips with magnets): a 14 mm rim flush with the plate
# top along each side and 70 mm along front/back (hollow: 3.5 mm deck on walls and ribs), 7 magnet slots in its top; paper
# strips #25e (2, side) and #25f (4, front/back, one part) with magnets in their underside right over the rim magnets.
# v8 (21 Dec 2026): Roland: "Make two versions: one without the ribs to hold the glass plate, and one with the ribs on the
# side" (ribs = the inner walls against the plate edge). Set the environment variable ACR_VARIANT before running:
#   "open"  -> assembly "Acrylic A4 plate holder (no inner walls)": the rim stops 3 mm short of the plate all round;
#   "sides" -> assembly "Acrylic A4 plate holder (side walls)": inner walls only along the left / right plate edges.
# Rim, magnets, strips: the same in both. Front / back rims are tied to the bed strip by posts 2 mm off the plate.
# Coordinates: x 0 = bed's left edge, y 0 = the old tray's front edge (plate centre y 108), z up from the glass.
# Assembly "Acrylic A4 plate holder", shown SHOW_DY in front of the fixture, with the plate as a see-through reference.
vi = adsk.core.ValueInput.createByString
J = adsk.fusion.FeatureOperations.JoinFeatureOperation
C = adsk.fusion.FeatureOperations.CutFeatureOperation
NB = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
VARIANT = os.environ.get("ACR_VARIANT", "sides")
assert VARIANT in ("open", "sides")
TAG = {"open": "no_inner_walls", "sides": "side_walls"}[VARIANT]
NAME = "Acrylic A4 plate holder (%s)" % {"open": "no inner walls", "sides": "side walls"}[VARIANT]
SUF = " [%s]" % {"open": "no inner walls", "sides": "side walls"}[VARIANT]   # component names must be unique in the design
NAME_V7 = "Acrylic A4 plate holder"                 # v6 / v7 assembly, replaced by the two variants
OLD = ("Acrylic A4 holder",)                      # v1-v5 assemblies (and their laid-out copy), replaced by this one
SHOW_DY = {"sides": -560.0, "open": -880.0}[VARIANT]
EXPECT = {"open": 86870.7, "sides": 90017.7}[VARIANT]   # CadQuery volume of one holder (mm3)
EXPECT_SIDE, EXPECT_FRONT = 13775.8, 3041.4       # paper strips
BED_W = 235.0
T_EDGE, CLIP_TOP, UNDER = 4.5, 8.0, 8.6
CORNER = 12.0
NOTCH_D, NOTCH_L = 7.0, 21.0
CLIP_YS = (75.5, 145.5)
REF_Y0, REF_Y1 = 0.0, 216.0
ACR_W, ACR_H, ACR_T, CLR = 297.0, 210.0, 6.0, 1.0
CY = (REF_Y0 + REF_Y1) / 2
PB = UNDER + 2.4
PT = PB + ACR_T
WALL, IN_W, STOP_L, LEDGE, WEB = 3.0, 16.0, 20.0, 4.0, 12.0
PX0 = BED_W / 2 - ACR_W / 2 - CLR
PY0, PY1 = CY - ACR_H / 2 - CLR, CY + ACR_H / 2 + CLR
X0 = PX0 - WALL
Y0, Y1 = PY0 - WALL, PY1 + WALL
BAR_L, BAR_W, BAR_CLR, POCK_DEPTH = 25.0, 8.0, 0.2, 2.1
MAGS_L = [(IN_W / 2, CY + dy, False) for dy in (-78.0, 0.0, 78.0)] + [(PX0 / 2, CY, True)]
R_W, DECK_T, RIM_EXT, RIB = 14.0, 3.5, 70.0, 3.0
STRIP_T, STRIP_OVER, STRIP_GAP = 3.0, 6.0, 0.5
X0N = PX0 - R_W
Y0N, Y1N = PY0 - R_W, PY1 + R_W
XE = PX0 + RIM_EXT
PAPER_X0 = BED_W / 2 - ACR_W / 2
STRIP_SIDE = (X0N, PAPER_X0 + STRIP_OVER, Y0N, Y1N)
STRIP_FRONT = (PAPER_X0 + STRIP_OVER + STRIP_GAP, XE, Y0N, PY0 + 1 + STRIP_OVER)
FMX = (STRIP_FRONT[0] + STRIP_FRONT[1]) / 2
RIM_MAGS_L = [(X0N + R_W / 2, CY + dy, False) for dy in (-78.0, 0.0, 78.0)] + \
             [(x, y, True) for x in (FMX - 17.0, FMX + 17.0) for y in ((Y0N + PY0) / 2, (PY1 + Y1N) / 2)]
RIM_MAGS = RIM_MAGS_L + [(BED_W - x, 2 * CY - y, ax) for x, y, ax in RIM_MAGS_L]
SIDE_DECK_X1 = X0 + (0.01 if VARIANT == "sides" else 1.0)
FRONT_DECK_Y1, BACK_DECK_Y0 = Y0 + 1.0, Y1 - 1.0
MAGS = MAGS_L + [(BED_W - x, 2 * CY - y, ax) for x, y, ax in MAGS_L]


def mag_rect(x, y, along_x):
    hx, hy = (BAR_L / 2 + BAR_CLR, BAR_W / 2 + BAR_CLR) if along_x else (BAR_W / 2 + BAR_CLR, BAR_L / 2 + BAR_CLR)
    return x - hx, x + hx, y - hy, y + hy


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    P3 = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
    for o in list(root.occurrences):
        if o.component.name in (NAME, NAME_V7) or o.component.name.startswith(OLD):
            print("removed", o.component.name)
            o.deleteMe()
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(0, SHOW_DY / 10, 0)
    parent = root.occurrences.addNewComponent(m)
    pc = parent.component
    pc.name = NAME

    def comp(nm):
        o = pc.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        o.component.name = nm + SUF
        return o.component

    def sk(c, z, nm):
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.xYConstructionPlane, vi("%.4f mm" % z))
        pl = c.constructionPlanes.add(pi)
        pl.name = nm + " plane"
        pl.isLightBulbOn = False
        s = c.sketches.add(pl)
        s.name = nm
        return s

    def sp(s, x, y):
        q = s.modelToSketchSpace(P3(x, y, 0))
        return adsk.core.Point3D.create(q.x, q.y, 0)

    def ext(c, body, s, op, h, nm):
        col = adsk.core.ObjectCollection.create()
        for p in s.profiles:
            col.add(p)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(col, op)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.4f mm" % h)), POSD)
        if body is not None:
            inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = nm
        s.isLightBulbOn = False
        return f

    def holder(nm, left):
        c = comp(nm)
        # the right holder is the left one turned 180 deg about (BED_W / 2, CY)
        f = (lambda x0, x1, y0, y1: (x0, x1, y0, y1)) if left else (lambda x0, x1, y0, y1: (BED_W - x1, BED_W - x0, 2 * CY - y1, 2 * CY - y0))
        state = {"body": None}

        def bx(op, n, x0, x1, y0, y1, z0, z1):
            a, b, cc, d = f(x0, x1, y0, y1)
            s = sk(c, z0, n)
            s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, a, cc), sp(s, b, d))
            r = ext(c, state["body"], s, op, z1 - z0, n)
            if state["body"] is None:
                state["body"] = r.bodies.item(0)
                state["body"].name = nm

        bx(NB, "strip on the bed", 0, IN_W, Y0, Y1, 0, PB)
        for i, (y0, y1) in enumerate(((Y0, Y0 + WEB), (CY - WEB / 2, CY + WEB / 2), (Y1 - WEB, Y1))):   # a join must touch: webs first
            bx(J, "cross web %d" % (i + 1), PX0, 0.01, y0, y1, 0, PB)
        bx(J, "inner side wall, lower part with the 4 mm ledge", X0, PX0 + LEDGE, Y0, Y1, 0, PB)
        if VARIANT == "sides":
            bx(J, "inner side wall, upper part (locates the plate left/right)", X0, PX0, Y0, Y1, PB - 0.01, PT)
        for i, (y0, y1) in enumerate(((Y0, FRONT_DECK_Y1), (BACK_DECK_Y0, Y1))):
            bx(J, "post from the bed strip to the %s rim" % ("front", "back")[i], 0, IN_W, y0, y1, PB - 0.01, PT)
        for i, (y0, y1) in enumerate(((Y0N, FRONT_DECK_Y1), (BACK_DECK_Y0, Y1N))):   # front / back decks first: they touch the posts
            bx(J, "rim: %s deck" % ("front", "back")[i], X0N, XE, y0, y1, PT - DECK_T, PT)
        bx(J, "rim: side deck", X0N, SIDE_DECK_X1, Y0N, Y1N, PT - DECK_T, PT)
        bx(J, "rim: outer side wall", X0N, X0N + WALL, Y0N, Y1N, 0, PT)
        for i, (y0, y1) in enumerate(((Y0N, Y0N + WALL), (Y1N - WALL, Y1N))):
            bx(J, "rim: outer %s wall" % ("front", "back")[i], X0N, XE, y0, y1, 0, PT)
        for i, (y0, y1) in enumerate(((Y0N, FRONT_DECK_Y1), (BACK_DECK_Y0, Y1N))):
            bx(J, "rim: %s end cap" % ("front", "back")[i], XE - WALL, XE, y0, y1, 0, PT)
            for x in (-27.0, 17.0):
                bx(J, "rim: %s rib x %g" % (("front", "back")[i], x), x - RIB / 2, x + RIB / 2, y0, y1, 0, PT)
        for y in (CY - 68, CY - 20, CY + 20, CY + 68):
            bx(J, "rim: side rib y %g" % y, X0N, X0, y - RIB / 2, y + RIB / 2, 0, PT)
        for cy in sorted(set(CLIP_YS) | {2 * CY - v for v in CLIP_YS}):   # openings for both clip positions: one part fits both sides
            bx(C, "clip notch y %g (jaw on 4.5 mm)" % cy, X0N - 1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER)
            bx(C, "clip way in y %g (under the rim)" % cy, X0N - 1, 0, cy - NOTCH_L / 2, cy + NOTCH_L / 2, -1, UNDER)
        for i, (y0, y1) in enumerate(((Y0N - 1, REF_Y0 + CORNER), (REF_Y1 - CORNER, Y1N + 1))):
            bx(C, "glass corner clip %s (free to z 8.6)" % ("front", "back")[i], -2, CORNER + 2, y0, y1, -1, UNDER)
        for x, y, ax in MAGS_L:
            x0, x1, y0, y1 = mag_rect(x, y, ax)
            bx(C, "magnet slot 25x8x2 under the plate %g/%g" % (x, y), x0, x1, y0, y1, PB - POCK_DEPTH, PB + 1)
        for x, y, ax in RIM_MAGS_L:
            x0, x1, y0, y1 = mag_rect(x, y, ax)
            bx(C, "magnet slot 25x8x2 in the rim %g/%g" % (x, y), x0, x1, y0, y1, PT - POCK_DEPTH, PT + 1)
        # label on the front corner stop
        lx, ly = (XE - 12, Y0N + WALL / 2) if left else (BED_W - XE + 12, 2 * CY - Y0N - WALL / 2)
        s = sk(c, PT - 0.5, "label")
        ti = s.sketchTexts.createInput2("#25d", 0.22)
        ti.setAsMultiLine(sp(s, lx - 10, ly - 1.4), sp(s, lx + 10, ly + 1.4), adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = "Arial"
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = s.sketchTexts.add(ti)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(st, C)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("0.6 mm")), POSD)
        inp.participantBodies = [state["body"]]
        ef.add(inp).name = "label #25d"
        s.isLightBulbOn = False
        return state["body"]

    hl = holder("Acrylic plate holder left (#25d)", True)
    hr = holder("Acrylic plate holder right (#25d)", False)

    # paper strips: (component name, rectangle, magnets, transform) ; transforms on (x0, x1, y0, y1)
    T_ID = lambda x0, x1, y0, y1: (x0, x1, y0, y1)
    T_ROT = lambda x0, x1, y0, y1: (BED_W - x1, BED_W - x0, 2 * CY - y1, 2 * CY - y0)
    T_OWN = lambda x0, x1, y0, y1: (2 * FMX - x1, 2 * FMX - x0, 2 * CY - y1, 2 * CY - y0)   # front strip turned round about its middle -> back
    T_OWN_ROT = lambda x0, x1, y0, y1: T_ROT(*T_OWN(x0, x1, y0, y1))
    side_m = [m for m in RIM_MAGS_L if not m[2]]
    front_m = [m for m in RIM_MAGS_L if m[2] and m[1] < CY]
    strip_bodies = []
    for nm, rect, mags, T in (("Paper strip side left (#25e)", STRIP_SIDE, side_m, T_ID), ("Paper strip side right (#25e)", STRIP_SIDE, side_m, T_ROT),
                              ("Paper strip front left (#25f)", STRIP_FRONT, front_m, T_ID), ("Paper strip back left (#25f)", STRIP_FRONT, front_m, T_OWN),
                              ("Paper strip back right (#25f)", STRIP_FRONT, front_m, T_ROT), ("Paper strip front right (#25f)", STRIP_FRONT, front_m, T_OWN_ROT)):
        c = comp(nm)
        a0, a1, b0, b1 = T(*rect)
        s = sk(c, PT + 0.1, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, a0, b0), sp(s, a1, b1))
        body = ext(c, None, s, NB, STRIP_T, nm).bodies.item(0)
        body.name = nm
        for x, y, ax in mags:
            a0, a1, b0, b1 = T(*mag_rect(x, y, ax))
            s = sk(c, PT + 0.1 - 1, nm + " magnet slot")
            s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, a0, b0), sp(s, a1, b1))
            ext(c, body, s, C, POCK_DEPTH + 1, "magnet slot 25x8x2 (from below)")
        strip_bodies.append(body)

    ac = comp("A4 acrylic 297 x 210 x 6 (reference, not printed)")
    s = sk(ac, PB, "acrylic sheet")
    s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, BED_W / 2 - ACR_W / 2, CY - ACR_H / 2), sp(s, BED_W / 2 + ACR_W / 2, CY + ACR_H / 2))
    ab = ext(ac, None, s, NB, ACR_T, "acrylic sheet 297 x 210 x 6").bodies.item(0)
    ab.name = "A4 acrylic (reference)"
    ab.opacity = 0.35
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    design.computeAll()

    # ---------- checks (in the parent's frame: points are shifted by SHOW_DY) ----------
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    occ = {o.component.name.replace(SUF, ""): o for o in parent.childOccurrences}
    bl = occ["Acrylic plate holder left (#25d)"].bRepBodies.item(0)
    br = occ["Acrylic plate holder right (#25d)"].bRepBodies.item(0)
    ins = lambda b, x, y, z: b.pointContainment(P3(x, y + SHOW_DY, z)) == IN
    both = lambda x, y, z: ins(bl, x, y, z) or ins(br, x, y, z)
    sbs = {o.component.name.replace(SUF, ""): o.bRepBodies.item(0) for o in parent.childOccurrences if o.component.name.startswith("Paper strip")}
    strip_bodies = list(sbs.values())
    sins = lambda b, x, y, z: ins(b, x, y, z)
    vl, vr = hl.volume * 1000, hr.volume * 1000
    bb = hl.boundingBox
    chk = {
        "one body each, holders identical": hl.parentComponent.bRepBodies.count == 1 and hr.parentComponent.bRepBodies.count == 1 and abs(vl - vr) < 0.5,
        "volume vs CadQuery (+-15 mm3: label font)": abs(vl - EXPECT) < 15,
        "holder 84 x 240 x 17": abs((bb.maxPoint.x - bb.minPoint.x) * 10 - (XE - X0N)) < 0.01 and abs((bb.maxPoint.y - bb.minPoint.y) * 10 - (Y1N - Y0N)) < 0.01
                               and abs(bb.maxPoint.z * 10 - PT) < 0.01,
        "8 magnet slots 2.1 deep, open on top, 0.9 mm below": all(not both(x, y, PB - 1.0) and not both(x, y, PB + 0.1) and both(x, y, PB - POCK_DEPTH - 0.8) for x, y, ax in MAGS),
        "plate rests on both (strip, ledge, webs)": all(both(x, y, PB - 0.2) for x in (PX0 + 2, 2, 14, BED_W - 14, BED_W - 2, BED_W - PX0 - 2) for y in (5, 40, 108, 180, 211))
                                                     and all(both(x, y, PB - 0.2) for x in (-20, BED_W + 20) for y in (5, 103, 113, 211)),   # middle web beside its magnet slot
        "plate free (1 mm play)": not any(both(x, y, PB + 3) for x, y in ((PX0 + 0.5, CY), (BED_W - PX0 - 0.5, CY), (PX0 + 5, PY0 + 0.5), (PX0 + 5, PY1 - 0.5))),
        ("sides: located left/right by the inner side walls, front/back open" if VARIANT == "sides" else "open: nothing within 2.9 mm of the plate edge"):
            (all(both(x, CY, PB + 3) for x in (PX0 - 1, BED_W - PX0 + 1)) and not any(both(x, y, PB + 3) for x in (PX0 + 5, 20, BED_W - PX0 - 5) for y in (PY0 - 1.9, PY1 + 1.9)))
            if VARIANT == "sides" else
            not any(both(x, y, PB + 3) for x, y in ((PX0 - 1.9, CY), (BED_W - PX0 + 1.9, CY), (PX0 + 5, PY0 - 1.9), (20, PY1 + 1.9), (BED_W - PX0 - 5, PY1 + 1.9))),
        "plate top flush with the rim (z 17)": both(X0N + 1, CY, PT - 0.2) and not both(X0N + 1, CY, PT + 0.2),
        "front/back rims tied to the bed strip by posts": all(both(8, y, PB + 1) for y in (Y0 + 0.5, Y1 - 0.5)) and not both(8, PY0 - 1.5, PB + 1),
        "clip zones 4.5 thick, way in open under the wall": all(ins(b, x, cy, T_EDGE - 0.2) and not ins(b, x, cy, T_EDGE + 0.2) for b, x in ((bl, 3), (br, BED_W - 3)) for cy in CLIP_YS)
                                                            and all(not both(x, cy, 5) for x in (-2, -20, X0 + 1, BED_W + 2, BED_W - X0 - 1) for cy in CLIP_YS),
        "glass corners free to z 8.6": not any(both(x, y, 8.0) for x in (5, BED_W - 5) for y in (REF_Y0 + 5, REF_Y1 - 5)),
        "stands on the sheet (z 0)": all(ins(bl, x, y, 0.2) for x in (X0 + 1, PX0 + 2, -15, 15) for y in (Y0 + 3, CY))
                                     and all(ins(bl, x, y, 0.2) for x, y in ((X0N + 1, CY), (XE - 1, Y0N + 5), (17, Y0N + 5), (X0N + 5, CY - 20))),
        "14 rim magnet slots flush with the rim top, 1.2 mm+ below": all(not both(x, y, PT - 1.0) and not both(x, y, PT + 0.1) and both(x, y, PT - POCK_DEPTH - 1.2) for x, y, ax in RIM_MAGS),
        "rim 14 mm, flush with the plate top, sides + 70 mm front/back": all(both(x, y, PT - 0.2) for x, y in ((X0N + 1, CY + 20), (X0 - 0.5, CY + 20), (XE - 1, Y0N + 1), (BED_W - XE + 1, Y1N - 1)))
                                                                        and not both(X0N - 0.5, CY, PT - 0.2) and not both(XE + 1, PY0 - 1, PB + 1),
        "6 strips: volumes as CadQuery, on the rim, 6 mm over the paper": all(abs(b.volume * 1000 - (EXPECT_SIDE if "side" in b.name else EXPECT_FRONT)) < 2 for b in strip_bodies)
            and all(any(sins(b, x, y, PT + 1.5) for b in strip_bodies) for x, y in ((PAPER_X0 + 3, CY + 20), (BED_W - PAPER_X0 - 3, CY + 20), (0, CY - ACR_H / 2 + 3), (BED_W, CY + ACR_H / 2 - 3)))
            and not any(sins(b, PAPER_X0 + 7, CY, PT + 1.5) for b in strip_bodies),
        "strip magnet slots right over the 14 rim magnets": all(any(not sins(b, x, y, PT + 1.0) and sins(b, x, y, PT + 0.1 + POCK_DEPTH + 0.4) for b in strip_bodies) for x, y, ax in RIM_MAGS),
    }
    for k, ok in chk.items():
        print("OK  " if ok else "FAIL", k)
    print("volumes mm3: left %.1f right %.1f (CadQuery %.1f)" % (vl, vr, EXPECT))
    print("CHECKS", "all OK" if all(chk.values()) else "FAILED")
    if not all(chk.values()):
        raise Exception("check failed")

    base = os.path.expanduser("~/workspace/automatic-painting-printer")
    em = design.exportManager
    o = em.createSTLExportOptions(hl, os.path.join(base, "prints", "25d_acrylic_a4_plate_holder_%s_print_2x.stl" % TAG))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    em.execute(o)
    for nm, fn in (("Paper strip side left (#25e)", "25e_acrylic_paper_strip_side_print_2x.stl"), ("Paper strip front left (#25f)", "25f_acrylic_paper_strip_front_back_print_4x.stl")):
        o = em.createSTLExportOptions(sbs[nm], os.path.join(base, "prints", fn))
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        em.execute(o)
    em.execute(em.createSTEPExportOptions(os.path.join(base, "fusion", "acrylic_plate_holder_%s.step" % TAG), pc))
    print("exported 25d_acrylic_a4_plate_holder_print_2x.stl (left holder, as it sits on the bed: print flat as exported)")
