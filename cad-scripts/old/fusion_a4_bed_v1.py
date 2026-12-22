import adsk.core, adsk.fusion, os

# A4 bed (#23) + 2 magnetic clamp bars (#23b front, #23c back), 5 Dec 2026. Native Fusion build of
# cad-scripts/a4_bed.py (same numbers; checked against its volumes). Replaces the base plate (#01) on the Ender 5 bed,
# held by the same 4 bed clips; A4 landscape between a front and a back rim; for A5 the existing card module (#02) +
# hold-down frame (#03) sit on top (back rim + low side rims locate it, 4 magnets at its own magnet spots).
# Assembly "A4 bed (replaces the base plate)", shown SHOW_DY in front of the fixture (its own coordinates =
# fixture coordinates: origin front-left corner of the plate, X right, Y back, Z up from the glass).

vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
BASE = os.path.expanduser("~/workspace/automatic-painting-printer")   # the repo folder: change if yours is elsewhere
NAME = "A4 bed (replaces the base plate)"
SHOW_DY = -260.0
EXPECT = {"plate": 458876.0, "front_bar": 9241.0, "back_bar": 7196.0}   # CadQuery (labels: DejaVu there, Arial here)

PX, PY, T_EDGE, TOP, RIM_H, CORNER = 235.0, 220.0, 4.5, 9.0, 1.0, 12.5
CLIP_YS, NOTCH_D, NOTCH_L = (75.0, 145.0), 7.0, 21.0
PAPER_T, SQUEEZE, BAR_T = 0.1, 0.15, 3.0
BACK_RIM0 = 217.8
FRONT_RIM1 = BACK_RIM0 - 210.6
SIDE_RIM = 2.7
MAG_D, MAG_T = 6.2, 2.2
CM_MAGS = ((7.5, 120.0), (227.5, 120.0), (7.5, 182.0), (227.5, 182.0))
BAR_X = (CORNER, PX - CORNER)
BAR_MAG_X = (25.0, 70.0, 117.5, 165.0, 210.0)
FRONT_MAG_Y, BACK_MAG_Y = FRONT_RIM1 / 2, 214.2
FRONT_BAR_Y = (0.0, FRONT_RIM1 + 6.0)
BACK_BAR_Y = (BACK_MAG_Y - MAG_D / 2 - 0.6, PY)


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
        return o, o.component

    def sk(c, z, nm):
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.xYConstructionPlane, vi("%.4f mm" % z))
        pl = c.constructionPlanes.add(pi)
        pl.name = nm + " plane"
        pl.isLightBulbOn = False
        s = c.sketches.add(pl)
        s.name = nm
        return s

    def sp(s, x, y, z):
        q = s.modelToSketchSpace(P3(x, y, z))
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
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, x0, y0, z0), sp(s, x1, y1, z0))
        return ext(c, body, s, op, z1 - z0, nm)

    def zcyl(c, body, op, nm, x, y, d, z0, z1):
        s = sk(c, z0, nm)
        s.sketchCurves.sketchCircles.addByCenterRadius(sp(s, x, y, z0), d / 20)
        return ext(c, body, s, op, z1 - z0, nm)

    def text(c, body, nm, txt, x, y, z_top, h, depth):
        s = sk(c, z_top - depth, nm)
        ti = s.sketchTexts.createInput2(txt, h / 10)
        ti.setAsMultiLine(sp(s, x - 40, y - h, 0), sp(s, x + 40, y + h, 0), adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = "Arial"
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = s.sketchTexts.add(ti)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(st, C)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.2f mm" % (depth + 1))), POSD)
        inp.participantBodies = [body]
        ef.add(inp).name = nm
        s.isLightBulbOn = False

    # ---------- plate ----------
    po, cp = comp("A4 bed (#23)")
    s = sk(cp, 0, "A4: plate 235 x 220")
    s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, 0, 0, 0), sp(s, PX, PY, 0))
    plate = ext(cp, None, s, NB, TOP, "A4: plate 235 x 220, 9 thick (paper 1 mm above the clip jaws)").bodies.item(0)
    plate.name = "A4 bed (#23)"
    Bp = lambda *a: box(cp, plate, *a)
    Bp(J, "A4: front rim (sets the paper's Y)", BAR_X[0], BAR_X[1], 0, FRONT_RIM1, TOP, TOP + RIM_H)
    Bp(J, "A4: back rim (paper + card module stop)", BAR_X[0], BAR_X[1], BACK_RIM0, PY, TOP, TOP + RIM_H)
    Bp(J, "A4: side rim left (card module X)", 0, SIDE_RIM, CORNER, PY - CORNER, TOP, TOP + RIM_H)
    Bp(J, "A4: side rim right (card module X)", PX - SIDE_RIM, PX, CORNER, PY - CORNER, TOP, TOP + RIM_H)
    for cy in CLIP_YS:
        Bp(C, "A4: clip notch left y %g (down to 4.5)" % cy, -1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, TOP + RIM_H + 1)
        Bp(C, "A4: clip notch right y %g (down to 4.5)" % cy, PX - NOTCH_D, PX + 1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, TOP + RIM_H + 1)
    for (x0, x1) in ((-1, CORNER), (PX - CORNER, PX + 1)):
        for (y0, y1) in ((-1, CORNER), (PY - CORNER, PY + 1)):
            Bp(C, "A4: corner cut (glass clip) %g/%g" % (x0, y0), x0, x1, y0, y1, -1, TOP + RIM_H + 1)
    for x in BAR_MAG_X:
        zcyl(cp, plate, C, "A4: front bar magnet x %g (in the rim)" % x, x, FRONT_MAG_Y, MAG_D, TOP + RIM_H - MAG_T, TOP + RIM_H + 1)
        zcyl(cp, plate, C, "A4: back bar magnet x %g (under the paper)" % x, x, BACK_MAG_Y, MAG_D, TOP - MAG_T, TOP + 1)
    for (x, y) in CM_MAGS:
        zcyl(cp, plate, C, "A4: card module magnet %g/%g" % (x, y), x, y, MAG_D, TOP - MAG_T, TOP + 1)
    for (ya, yb) in ((0.0, 2.5), (PY, BACK_RIM0 + 0.6)):
        s = sk(cp, TOP + RIM_H - 0.5, "A4: centre tick y %g" % ya)
        L = s.sketchCurves.sketchLines
        pts = [sp(s, 117.5 - 1.5, ya, 0), sp(s, 117.5 + 1.5, ya, 0), sp(s, 117.5, yb, 0)]
        for i in range(3):
            L.addByTwoPoints(pts[i], pts[(i + 1) % 3])
        ext(cp, plate, s, C, 1, "A4: centre tick y %g" % ya)
    text(cp, plate, "A4: label left", "A4  centre >", 45, FRONT_RIM1 / 2, TOP + RIM_H, 3.8, 0.5)
    text(cp, plate, "A4: label right", "< centre  #23", 190, FRONT_RIM1 / 2, TOP + RIM_H, 3.8, 0.5)

    # ---------- clamp bars (assembled position) ----------
    def bar(nm, y0, y1, rim_y0, rim_y1, mag_y, on_rim):
        bo, cb = comp(nm)
        s = sk(cb, TOP + RIM_H, nm + ": bar")
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, BAR_X[0], y0, 0), sp(s, BAR_X[1], y1, 0))
        body = ext(cb, None, s, NB, BAR_T, nm + ": bar 3 mm").bodies.item(0)
        body.name = nm
        lip_lo = TOP + PAPER_T - SQUEEZE
        py0, py1 = (rim_y1, y1) if rim_y0 <= y0 + 0.01 else (y0, rim_y0)
        front = rim_y0 <= y0 + 0.01
        box(cb, body, J, nm + ": lip onto the paper (0.15 squeeze, 0.3 from the rim)", BAR_X[0], BAR_X[1], py0 + (0.3 if front else 0), py1 - (0 if front else 0.3), lip_lo, TOP + RIM_H)
        for x in BAR_MAG_X:
            z0 = TOP + RIM_H if on_rim else lip_lo
            zcyl(cb, body, C, nm + ": magnet x %g" % x, x, mag_y, MAG_D, z0 - 1, z0 + MAG_T)
        return bo, body

    fo, fbar = bar("A4 clamp bar front (#23b)", FRONT_BAR_Y[0], FRONT_BAR_Y[1], 0.0, FRONT_RIM1, FRONT_MAG_Y, True)
    bo, bbar = bar("A4 clamp bar back (#23c)", BACK_BAR_Y[0], BACK_BAR_Y[1], BACK_RIM0, PY, BACK_MAG_Y, False)

    # ---------- checks ----------
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    inside = lambda b, x, y, z: b.pointContainment(P3(x, y, z)) == IN
    v = {"plate": plate.volume * 1000, "front_bar": fbar.volume * 1000, "back_bar": bbar.volume * 1000}
    bb = plate.boundingBox
    chk = {
        "one body each": cp.bRepBodies.count == 1 and fbar.parentComponent.bRepBodies.count == 1 and bbar.parentComponent.bRepBodies.count == 1,
        "plate 235 x 220, top of rims z 10": abs((bb.maxPoint.x - bb.minPoint.x) * 10 - PX) < 0.01 and abs((bb.maxPoint.y - bb.minPoint.y) * 10 - PY) < 0.01
                                            and abs(bb.maxPoint.z * 10 - 10) < 0.01,
        "volumes vs CadQuery (plate +-60, bars +-5 mm3)": abs(v["plate"] - EXPECT["plate"]) < 60 and abs(v["front_bar"] - EXPECT["front_bar"]) < 5
                                                          and abs(v["back_bar"] - EXPECT["back_bar"]) < 5,
        "clip zones 4.5 thick": all(inside(plate, x, cy, 4.3) and not inside(plate, x, cy, 4.7) for cy in CLIP_YS for x in (3, PX - 3)),
        "paper platform z 9 between the rims, solid below": inside(plate, 117.5, 100, 8.9) and not inside(plate, 117.5, 100, 9.1)
                                                            and inside(plate, 117.5, 3.6, 7.0) and inside(plate, 100, 219, 9.9),
        "corners cut": not inside(plate, 5, 5, 4) and not inside(plate, PX - 5, PY - 5, 4),
        "magnet pockets open": all(not inside(plate, x, y, 8.0) for (x, y) in CM_MAGS) and not inside(plate, 25, FRONT_MAG_Y, 9.0)
                               and not inside(plate, 25, BACK_MAG_Y, 8.0),
        "bars press the paper (lip below z 9.1)": inside(fbar, 95, FRONT_RIM1 + 3, 9.0) and inside(bbar, 95, 212.5, 9.0),
    }
    for k, ok in chk.items():
        print(("OK   " if ok else "FAIL ") + k)
    print("volumes mm3: " + ", ".join("%s %.1f (CadQuery %.0f)" % (k, v[k], EXPECT[k]) for k in v))
    print("CHECKS", "all OK" if all(chk.values()) else "FAILED")
    d = os.path.join(BASE, "fusion", "native_check")
    em = design.exportManager
    em.execute(em.createSTEPExportOptions(os.path.join(d, "a4_bed.step"), pc))
    if not all(chk.values()):
        raise Exception("check failed: " + str([k for k, ok in chk.items() if not ok]))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("done; shown %.0f mm in front of the fixture" % -SHOW_DY)
