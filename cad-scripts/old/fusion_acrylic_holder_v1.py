import adsk.core, adsk.fusion, os

# Acrylic A4 holder (#25) + 2 identical magnetic cover halves (#25b), 10 Dec 2026. Native Fusion build of
# cad-scripts/acrylic_holder.py (same numbers; checked against its volumes). Tray for Roland's 294 x 207 x 6 acrylic sheet
# (pocket 0.5 mm play, top flush with a 9 mm rim, floor z 11 = 2.4 mm over the bed clips), held by the 4 bed clips like the
# A4 holder; 16 magnets 6x2 in the rim beside the acrylic; cover = frame 313 x 226 with a 285 x 198 window in 2 halves.
# Coordinates: x 0 = bed's left edge, y 0 = tray's front edge, z up from the glass. Assembly "Acrylic A4 holder",
# shown SHOW_DY in front of the fixture.

vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
BASE = os.path.expanduser("~/workspace/automatic-painting-printer")   # the repo folder: change if yours is elsewhere
NAME = "Acrylic A4 holder"
SHOW_DY = -560.0
EXPECT = {"tray": 671462.3, "cover": 20913.8}   # CadQuery (label: DejaVu there, Arial here)

BED_W, T_EDGE, CLIP_TOP, UNDER, CORNER = 235.0, 4.5, 8.0, 8.6, 12.0
NOTCH_D, NOTCH_L = 7.0, 21.0
ACR_W, ACR_H, ACR_T, ACR_CLR = 294.0, 207.0, 6.0, 0.5
A4_W, A4_H, PAPER_T = 297.0, 210.0, 0.1
RIM = 9.0
FLOOR = UNDER + 2.4
TOP = FLOOR + ACR_T
POCK_W, POCK_H = ACR_W + 2 * ACR_CLR, ACR_H + 2 * ACR_CLR
TL, TW = POCK_W + 2 * RIM, POCK_H + 2 * RIM
X0, X1 = BED_W / 2 - TL / 2, BED_W / 2 + TL / 2
Y0, Y1 = 0.0, TW
PX0, PX1, PY0, PY1 = X0 + RIM, X1 - RIM, Y0 + RIM, Y1 - RIM
CLIP_YS = (75.5, 145.5)
COVER_OVER, COVER_T, SPLIT_GAP = 6.0, 3.0, 0.4
WX0, WX1 = BED_W / 2 - A4_W / 2 + COVER_OVER, BED_W / 2 + A4_W / 2 - COVER_OVER
WY0, WY1 = TW / 2 - A4_H / 2 + COVER_OVER, TW / 2 + A4_H / 2 - COVER_OVER
MAG_D, MAG_T = 6.2, 2.2
RM = RIM / 2
MAGS = [(BED_W / 2 + dx, y) for dx in (-140.0, -90.0, -30.0, 30.0, 90.0, 140.0) for y in (Y0 + RM, Y1 - RM)] + \
       [(x, TW / 2 + dy) for x in (X0 + RM, X1 - RM) for dy in (-50.0, 50.0)]
NOTCH_W = 24.0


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
        ti.setAsMultiLine(sp(s, x - 30, y - h), sp(s, x + 30, y + h), adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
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

    # ---------- tray ----------
    tc = comp("Acrylic A4 tray (#25)")
    s = sk(tc, 0, "AT: over the bed, solid")
    s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, 0, Y0), sp(s, BED_W, Y1))
    tb = ext(tc, None, s, NB, TOP, "AT: over the bed, solid up to the rim top (z 17)").bodies.item(0)
    tb.name = "Acrylic A4 tray (#25)"
    B = lambda *a: box(tc, tb, *a)
    B(J, "AT: overhang left (open below z 8.6, over the clips)", X0, 0, Y0, Y1, UNDER, TOP)
    B(J, "AT: overhang right (open below z 8.6, over the clips)", BED_W, X1, Y0, Y1, UNDER, TOP)
    B(C, "AT: acrylic pocket 295 x 208, floor z 11", PX0, PX1, PY0, PY1, FLOOR, TOP + 1)
    B(C, "AT: finger notch front", BED_W / 2 - NOTCH_W / 2, BED_W / 2 + NOTCH_W / 2, PY0 - 4, PY0 + 8, FLOOR - 3, TOP + 1)
    B(C, "AT: finger notch back", BED_W / 2 - NOTCH_W / 2, BED_W / 2 + NOTCH_W / 2, PY1 - 8, PY1 + 4, FLOOR - 3, TOP + 1)
    for cy in CLIP_YS:
        B(C, "AT: clip notch left y %g" % cy, -1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER)
        B(C, "AT: clip notch right y %g" % cy, BED_W - NOTCH_D, BED_W + 1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER)
    for (x0, x1) in ((-1, CORNER), (BED_W - CORNER, BED_W + 1)):
        for (y0, y1) in ((Y0 - 1, Y0 + CORNER), (Y1 - CORNER, Y1 + 1)):
            B(C, "AT: glass clip corner %g/%g (free to z 8.6)" % (x0, y0), x0, x1, y0, y1, -1, UNDER)
    for (x, y) in MAGS:
        zcyl(tc, tb, C, "AT: rim magnet %g/%g" % (x, y), x, y, MAG_D, TOP - MAG_T, TOP + 1)
    text(tc, tb, "AT: label", "#25  acrylic A4", BED_W / 2 - 60, Y0 + RM, TOP - 0.5, 4, 1)

    # ---------- cover halves ----------
    def cover(nm, left):
        c = comp(nm)
        xa, xb = (X0, BED_W / 2 - SPLIT_GAP / 2) if left else (BED_W / 2 + SPLIT_GAP / 2, X1)
        s = sk(c, TOP + PAPER_T, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, xa, Y0), sp(s, xb, Y1))
        b = ext(c, None, s, NB, COVER_T, nm + ": plate").bodies.item(0)
        b.name = nm
        wa, wb = (WX0, BED_W / 2 + 5) if left else (BED_W / 2 - 5, WX1)
        box(c, b, C, nm + ": window (285 x 198)", wa, wb, WY0, WY1, TOP, TOP + 10)
        for (x, y) in MAGS:
            if (x < BED_W / 2) == left:
                zcyl(c, b, C, nm + ": magnet %g/%g" % (x, y), x, y, MAG_D, TOP + PAPER_T - 1, TOP + PAPER_T + MAG_T)
        return b

    cl = cover("Acrylic A4 cover left (#25b)", True)
    cr = cover("Acrylic A4 cover right (#25b)", False)

    # ---------- checks ----------
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    ins = lambda b, x, y, z: b.pointContainment(P3(x, y, z)) == IN
    v = {"tray": tb.volume * 1000, "cover_l": cl.volume * 1000, "cover_r": cr.volume * 1000}
    bb = tb.boundingBox
    chk = {
        "one body each": all(o.component.bRepBodies.count == 1 for o in pc.occurrences),
        "volumes vs CadQuery (tray +-60, covers +-3 mm3)": abs(v["tray"] - EXPECT["tray"]) < 60 and abs(v["cover_l"] - EXPECT["cover"]) < 3
                                                          and abs(v["cover_r"] - EXPECT["cover"]) < 3,
        "tray 313 x 226 x 17": abs((bb.maxPoint.x - bb.minPoint.x) * 10 - TL) < 0.01 and abs((bb.maxPoint.y - bb.minPoint.y) * 10 - TW) < 0.01
                               and abs(bb.maxPoint.z * 10 - TOP) < 0.01,
        "pocket: floor z 11, open to z 17": ins(tb, 100, 100, FLOOR - 0.1) and not ins(tb, 100, 100, FLOOR + 0.1) and not ins(tb, PX0 + 1, 100, TOP - 0.1)
                                            and ins(tb, PX0 - 1, 100, TOP - 0.1),
        "clip zones 4.5 thick, overhang free below z 8.6": all(ins(tb, x, cy, 4.3) and not ins(tb, x, cy, 4.7) for cy in CLIP_YS for x in (3, BED_W - 3))
                                                          and not ins(tb, -3, 75.5, 8.5) and ins(tb, -3, 75.5, 8.7),
        "rim magnets open": all(not ins(tb, x, y, TOP - 1) for (x, y) in MAGS),
        "cover presses all four paper edges": ins(cl, 0, TW / 2 - A4_H / 2 + 2, TOP + 0.2) and ins(cr, 200, TW / 2 + A4_H / 2 - 2, TOP + 0.2)
                                              and ins(cl, BED_W / 2 - A4_W / 2 + 2, 113, TOP + 0.2) and ins(cr, BED_W / 2 + A4_W / 2 - 2, 113, TOP + 0.2)
                                              and not ins(cl, 100, 113, TOP + 0.2),
    }
    for k, ok in chk.items():
        print(("OK   " if ok else "FAIL ") + k)
    print("volumes mm3: " + ", ".join("%s %.1f" % (k, x) for k, x in v.items()) + "  (CadQuery tray %.1f, cover %.1f)" % (EXPECT["tray"], EXPECT["cover"]))
    print("CHECKS", "all OK" if all(chk.values()) else "FAILED")
    em = design.exportManager
    em.execute(em.createSTEPExportOptions(os.path.join(BASE, "fusion", "native_check", "acrylic_holder.step"), pc))
    if not all(chk.values()):
        raise Exception("check failed: " + str([k for k, ok in chk.items() if not ok]))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("done; shown %.0f mm in front of the fixture" % -SHOW_DY)
