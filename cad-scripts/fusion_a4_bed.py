import adsk.core, adsk.fusion, os

# A4 bed v2, 5 Dec 2026: native Fusion build of cad-scripts/a4_bed.py (same numbers, checked against its volumes).
# The WHOLE A4 sheet (landscape 297 x 210) is supported and clamped:
#  - centre plate #23 (replaces the base plate, same 4 bed clips; 4.5 mm where they grip; paper at z 12),
#    with a 3.4 mm rebate along its left / right edge (x 0-12 / 223-235, floor z 8.6),
#  - wings #23d / #23e (3.4 mm, x -38..12 / 223..273) in those rebates, flush with the centre, OVER the bed clips
#    (clip top z 8.0) and over the glass clips in the corners; 2 printed pins + 2 magnets each,
#  - 6 magnetic clamp bars round all four edges: front L/R #23f, back L/R #23g, sides #23h.
# Assembly "A4 bed (replaces the base plate)", shown SHOW_DY in front of the fixture; its own coordinates = fixture
# coordinates (origin front-left corner of the centre plate = bed edge, X right, Y back, Z up from the glass).

vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
BASE = os.path.expanduser("~/workspace/automatic-painting-printer")   # the repo folder: change if yours is elsewhere
NAME = "A4 bed (replaces the base plate)"
SHOW_DY = -260.0
EXPECT = {"centre": 596586.4, "wing_l": 36577.3, "wing_r": 36576.3, "front": 7267.6, "back": 5440.9, "side": 12862.7}

PX, PY, T_EDGE, CLIP_TOP = 235.0, 220.0, 4.5, 8.0
WING_Z0, WING_T = 8.6, 3.4
TOP = WING_Z0 + WING_T
RIM_H, REB, CORNER = 1.0, 12.0, 12.0
CLIP_YS, NOTCH_D, NOTCH_L = (75.0, 145.0), 7.0, 21.0
A4_W, A4_H, PAPER_T = 297.0, 210.0, 0.1
BACK_RIM0 = 217.8
FRONT_RIM1 = BACK_RIM0 - (A4_H + 0.6)
PAPER_Y0, PAPER_Y1 = FRONT_RIM1 + 0.3, FRONT_RIM1 + 0.3 + A4_H
PAPER_X0, PAPER_X1 = (PX - A4_W) / 2, (PX + A4_W) / 2
SIDE_OUT = 7.0
WX0, WX1 = PAPER_X0 - SIDE_OUT, PAPER_X1 + SIDE_OUT
MAG_D, MAG_T = 6.2, 2.2
CM_MAGS = [(7.5, 120.0), (227.5, 120.0), (7.5, 182.0), (227.5, 182.0)]
PIN_D, PIN_H, PIN_CLR = 4.0, 1.5, 0.2
WING_PINS = [(6.0, 45.0), (6.0, 195.0)]
WING_MAGS = [(6.0, 25.0), (6.0, 100.0)]
SQUEEZE, BAR_T, OVER = 0.15, 3.0, 7.5
FRONT_MAG_Y, BACK_MAG_Y = PAPER_Y0 + 3.6, PAPER_Y1 - 3.3
SIDE_MAG_X = (PAPER_X0 + 3.8, PAPER_X1 - 3.8)
FB_SPLIT = PX / 2
FB_X = (PAPER_X0 + OVER, PAPER_X1 - OVER)
FB_MAG_X = ((-12.0, 60.0), (175.0, 247.0))
SIDE_MAG_Y = (40.0, 180.0)
mirror_x = lambda pts: [(PX - x, y) for x, y in pts]


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    P3 = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
    for o in list(root.occurrences):
        if o.component.name.startswith(NAME):
            o.deleteMe()
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(0, SHOW_DY / 10, 0)
    parent = root.occurrences.addNewComponent(m)
    pc = parent.component
    pc.name = NAME

    def comp(nm):
        o = pc.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        o.component.name = nm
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

    def ext(c, body, s, op, h, nm, prof=None):
        col = adsk.core.ObjectCollection.create()
        if prof is not None:
            col.add(prof)
        else:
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

    def box(c, body, op, nm, x0, x1, y0, y1, z0, z1):
        s = sk(c, z0, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, x0, y0), sp(s, x1, y1))
        return ext(c, body, s, op, z1 - z0, nm)

    def zcyl(c, body, op, nm, x, y, d, z0, z1):
        s = sk(c, z0, nm)
        s.sketchCurves.sketchCircles.addByCenterRadius(sp(s, x, y), d / 20)
        return ext(c, body, s, op, z1 - z0, nm)

    def text(c, body, nm, txt, x, y, z0, h, depth):
        s = sk(c, z0, nm)
        ti = s.sketchTexts.createInput2(txt, h / 10)
        ti.setAsMultiLine(sp(s, x - 40, y - h), sp(s, x + 40, y + h), adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = "Arial"
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = s.sketchTexts.add(ti)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(st, C)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.2f mm" % depth)), POSD)
        inp.participantBodies = [body]
        ef.add(inp).name = nm
        s.isLightBulbOn = False

    def newbody(c, nm, x0, x1, y0, y1, z0, z1):
        s = sk(c, z0, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, x0, y0), sp(s, x1, y1))
        b = ext(c, None, s, NB, z1 - z0, nm).bodies.item(0)
        b.name = c.name
        return b

    # ---------- centre ----------
    cc = comp("A4 bed centre (#23)")
    cb = newbody(cc, "A4C: plate 235 x 220 x 12", 0, PX, 0, PY, 0, TOP)
    B = lambda *a: box(cc, cb, *a)
    B(J, "A4C: front rim", CORNER, PX - CORNER, 0, FRONT_RIM1, TOP, TOP + RIM_H)
    B(J, "A4C: back rim", CORNER, PX - CORNER, BACK_RIM0, PY, TOP, TOP + RIM_H)
    B(C, "A4C: rebate left for the wing (floor z 8.6)", -1, REB, -1, PY + 1, WING_Z0, TOP + 5)
    B(C, "A4C: rebate right for the wing (floor z 8.6)", PX - REB, PX + 1, -1, PY + 1, WING_Z0, TOP + 5)
    for cy in CLIP_YS:
        B(C, "A4C: clip notch left y %g (4.5 thick)" % cy, -1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, TOP + 5)
        B(C, "A4C: clip notch right y %g (4.5 thick)" % cy, PX - NOTCH_D, PX + 1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, TOP + 5)
    for (x0, x1) in ((-1, CORNER), (PX - CORNER, PX + 1)):
        for (y0, y1) in ((-1, CORNER), (PY - CORNER, PY + 1)):
            B(C, "A4C: corner cut (glass clip) %g/%g" % (x0, y0), x0, x1, y0, y1, -1, TOP + 5)
    for (x, y) in WING_PINS + mirror_x(WING_PINS):
        zcyl(cc, cb, J, "A4C: wing pin %g/%g" % (x, y), x, y, PIN_D, WING_Z0, WING_Z0 + PIN_H)
    for (x, y) in WING_MAGS + mirror_x(WING_MAGS):
        zcyl(cc, cb, C, "A4C: wing magnet %g/%g" % (x, y), x, y, MAG_D, WING_Z0 - MAG_T, WING_Z0 + 1)
    for x in FB_MAG_X[0] + FB_MAG_X[1]:
        if REB < x < PX - REB:
            zcyl(cc, cb, C, "A4C: front bar magnet x %g" % x, x, FRONT_MAG_Y, MAG_D, TOP - MAG_T, TOP + 1)
            zcyl(cc, cb, C, "A4C: back bar magnet x %g" % x, x, BACK_MAG_Y, MAG_D, TOP - MAG_T, TOP + 1)
    for (ya, yb) in ((0.0, 2.5), (PY, BACK_RIM0 + 0.6)):
        s = sk(cc, TOP + RIM_H - 0.5, "A4C: centre tick y %g" % ya)
        L = s.sketchCurves.sketchLines
        pts = [sp(s, PX / 2 - 1.5, ya), sp(s, PX / 2 + 1.5, ya), sp(s, PX / 2, yb)]
        for i in range(3):
            L.addByTwoPoints(pts[i], pts[(i + 1) % 3])
        ext(cc, cb, s, C, 1, "A4C: centre tick y %g" % ya)
    text(cc, cb, "A4C: label left", "A4  centre >", 50, FRONT_RIM1 / 2, TOP + RIM_H - 0.5, 3.8, 1)
    text(cc, cb, "A4C: label right", "< centre  #23", 185, FRONT_RIM1 / 2, TOP + RIM_H - 0.5, 3.8, 1)

    # ---------- wings ----------
    def wing(right):
        nm = "A4 bed wing right (#23e)" if right else "A4 bed wing left (#23d)"
        c = comp(nm)
        x0, x1 = (PX - REB + 0.3, WX1) if right else (WX0, REB - 0.3)
        b = newbody(c, nm + ": 3.4 mm plate", x0, x1, 0, PY, WING_Z0, TOP)
        pins = mirror_x(WING_PINS) if right else WING_PINS
        mags = mirror_x(WING_MAGS) if right else WING_MAGS
        for (x, y) in pins:
            zcyl(c, b, C, nm + ": pin hole %g" % y, x, y, PIN_D + 2 * PIN_CLR, WING_Z0 - 1, WING_Z0 + PIN_H + 0.3)
        for (x, y) in mags:
            zcyl(c, b, C, nm + ": magnet to the centre %g" % y, x, y, MAG_D, WING_Z0 - 1, WING_Z0 + MAG_T)
        tm = [(x, y) for x, y in CM_MAGS if (x > PX / 2) == right]
        tm += [(SIDE_MAG_X[1] if right else SIDE_MAG_X[0], y) for y in SIDE_MAG_Y]
        tm += [(x, yy) for x in (FB_MAG_X[0] + FB_MAG_X[1]) if (x > PX - REB if right else x < REB) for yy in (FRONT_MAG_Y, BACK_MAG_Y)]
        for (x, y) in tm:
            zcyl(c, b, C, nm + ": top magnet %g/%g" % (x, y), x, y, MAG_D, TOP - MAG_T, TOP + 1)
        text(c, b, nm + ": label", "#23e  R" if right else "#23d  L", (x0 + x1) / 2 + (4 if right else -4), 130, WING_Z0 - 0.5, 5, 1)
        return c, b

    wlc, wl = wing(False)
    wrc, wr = wing(True)

    # ---------- clamp bars ----------
    lip_lo = TOP + PAPER_T - SQUEEZE

    def fb_bar(nm, xa, xb, front):
        c = comp(nm)
        rim0, rim1 = (0.0, FRONT_RIM1) if front else (BACK_RIM0, PY)
        py0, py1 = (PAPER_Y0, PAPER_Y0 + OVER) if front else (PAPER_Y1 - OVER - 0.5, PAPER_Y1)
        y0, y1 = (0.0, py1) if front else (py0, PY)
        b = newbody(c, nm + ": bar", xa, xb, y0, y1, TOP + RIM_H, TOP + RIM_H + BAR_T)
        box(c, b, J, nm + ": lip onto the paper", xa, xb, py0 + (0.3 if front else 0), py1 - (0 if front else 0.3), lip_lo, TOP + RIM_H)
        for x in FB_MAG_X[0] + FB_MAG_X[1]:
            if xa + 4 < x < xb - 4:
                zcyl(c, b, C, nm + ": magnet x %g" % x, x, FRONT_MAG_Y if front else BACK_MAG_Y, MAG_D, lip_lo - 1, lip_lo + MAG_T)
        return b

    def side_bar(nm, right):
        c = comp(nm)
        xa, xb = (PAPER_X1 - OVER, WX1) if right else (WX0, PAPER_X0 + OVER)
        b = newbody(c, nm + ": bar", xa, xb, 0, PY, TOP + PAPER_T, TOP + PAPER_T + BAR_T + RIM_H)
        lx0, lx1 = (PAPER_X1 - OVER, PAPER_X1) if right else (PAPER_X0, PAPER_X0 + OVER)
        box(c, b, J, nm + ": lip onto the paper", lx0, lx1, PAPER_Y0 + 0.3, PAPER_Y1 - 0.3, lip_lo, TOP + PAPER_T)
        mx = SIDE_MAG_X[1] if right else SIDE_MAG_X[0]
        for y in SIDE_MAG_Y:
            zcyl(c, b, C, nm + ": magnet y %g" % y, mx, y, MAG_D, lip_lo - 1, lip_lo + MAG_T)
        return b

    bars = {
        "front_l": fb_bar("A4 clamp bar front left (#23f)", FB_X[0], FB_SPLIT - 0.2, True),
        "front_r": fb_bar("A4 clamp bar front right (#23f)", FB_SPLIT + 0.2, FB_X[1], True),
        "back_l": fb_bar("A4 clamp bar back left (#23g)", FB_X[0], FB_SPLIT - 0.2, False),
        "back_r": fb_bar("A4 clamp bar back right (#23g)", FB_SPLIT + 0.2, FB_X[1], False),
        "side_l": side_bar("A4 clamp bar side left (#23h)", False),
        "side_r": side_bar("A4 clamp bar side right (#23h)", True),
    }

    # ---------- checks ----------
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    ins = lambda b, x, y, z: b.pointContainment(P3(x, y, z)) == IN
    sup = lambda x, y: ins(cb, x, y, TOP - 0.05) or ins(wl, x, y, TOP - 0.05) or ins(wr, x, y, TOP - 0.05)
    v = {"centre": cb.volume * 1000, "wing_l": wl.volume * 1000, "wing_r": wr.volume * 1000}
    v.update({k: b.volume * 1000 for k, b in bars.items()})
    exp = lambda k: EXPECT[k] if k in EXPECT else EXPECT[k.split("_")[0]]
    tol = lambda k: 60 if k == "centre" else (30 if k.startswith("wing") else 5)
    bad_vol = [k for k in v if abs(v[k] - exp(k)) > tol(k)]
    grid = [(x, y) for x in range(-29, 265, 14) for y in range(9, 217, 14)]
    near_mag = lambda x, y: any((x - a) ** 2 + (y - b) ** 2 < 3.2 ** 2 for a, b in
                                CM_MAGS + [(xx, yy) for xx in FB_MAG_X[0] + FB_MAG_X[1] for yy in (FRONT_MAG_Y, BACK_MAG_Y)]
                                + [(xx, yy) for xx in SIDE_MAG_X for yy in SIDE_MAG_Y])
    unsup = [(x, y) for x, y in grid if not near_mag(x, y) and not sup(x, y)]
    chk = {
        "one body per part": all(c.bRepBodies.count == 1 for c in [o.component for o in pc.occurrences]),
        "volumes vs CadQuery (centre +-60, wings +-30, bars +-5 mm3)": not bad_vol,
        "clip zones 4.5 thick": all(ins(cb, x, cy, 4.3) and not ins(cb, x, cy, 4.7) for cy in CLIP_YS for x in (3, PX - 3)),
        "wings 0.6 mm over the bed clips": all(not ins(w, x, cy, CLIP_TOP + 0.5) and ins(w, x, cy, WING_Z0 + 0.1)
                                               for cy in CLIP_YS for (w, x) in ((wl, 3), (wl, -3), (wr, PX - 3), (wr, PX + 3))),
        "rebates: floor z 8.6, pins up": ins(cb, 9, 30, 8.5) and not ins(cb, 9, 30, 8.7) and ins(cb, 6, 45, 9.5),
        "wings flush with the centre (z 12), pin holes": abs(wl.boundingBox.maxPoint.z * 10 - TOP) < 0.01 and abs(wr.boundingBox.maxPoint.z * 10 - TOP) < 0.01
                                                       and not ins(wl, 6, 45, 9.0) and not ins(wr, PX - 6, 195, 9.0),
        "whole A4 sheet supported (14 mm grid, %d points; CadQuery checked every 3 mm)" % len(grid): not unsup,
        "bars press the paper on all four edges": ins(bars["front_l"], 30, 9.5, 12.0) and ins(bars["front_r"], 200, 9.5, 12.0)
                                                  and ins(bars["back_l"], 30, 215.5, 12.0) and ins(bars["back_r"], 200, 215.5, 12.0)
                                                  and ins(bars["side_l"], -29, 110, 12.0) and ins(bars["side_r"], 264, 110, 12.0),
        "corners of the paper clamped": ins(bars["side_l"], -29, 9.5, 12.05) and ins(bars["side_r"], 264, 215.5, 12.05),
    }
    for k, ok in chk.items():
        print(("OK   " if ok else "FAIL ") + k)
    print("volumes mm3: " + ", ".join("%s %.1f (CadQuery %.1f)" % (k, v[k], exp(k)) for k in v))
    if unsup:
        print("unsupported:", unsup[:10])
    print("CHECKS", "all OK" if all(chk.values()) else "FAILED")
    d = os.path.join(BASE, "fusion", "native_check")
    em = design.exportManager
    em.execute(em.createSTEPExportOptions(os.path.join(d, "a4_bed_v2.step"), pc))
    if not all(chk.values()):
        raise Exception("check failed: " + str([k for k, ok in chk.items() if not ok]))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("done; shown %.0f mm in front of the fixture" % -SHOW_DY)
