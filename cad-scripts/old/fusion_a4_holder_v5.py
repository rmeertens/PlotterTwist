import adsk.core, adsk.fusion, os

# A4 holder v5 (#24, 6 Dec 2026: 269 deep = print height 270 - 1; 22 mm flat band in front of / behind the rims). v4 (#24): ONE piece, 327.6 long (longest that prints on the Core One, -1 mm) + 2 identical clamp bars (#24b)
# + 2 identical side C-clamps over its ends (#24c), 5 Dec 2026. Native Fusion build of
# cad-scripts/a4_holder.py (same numbers; checked against its volumes). Replaces the earlier "A4 bed" assembly (v1/v2).
# Whole A4 landscape sheet supported; side edges under built-in lips, front / back edges under the 2 magnetic bars;
# the 4 existing bed clips push in under the overhangs (4.5 mm where they grip; overhang underside z 8.6).
# Printed standing on its back edge, diagonally. Coordinates: x 0 = bed's left edge, y 0 = holder's front edge, z up from
# the glass. Assembly "A4 holder (one piece)", shown SHOW_DY in front of the fixture.

vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
BASE = os.path.expanduser("~/workspace/automatic-painting-printer")   # the repo folder: change if yours is elsewhere
NAME = "A4 holder (one piece)"
OLD = ("A4 bed (replaces the base plate)",)
HOLDER_L, BAR_L = 327.6, 305.6
CL_T, CL_JAW, CL_LOWER, CL_OVER, CL_SQ = 3.0, 2.5, 8.0, 6.0, 0.15
SHOW_DY = -300.0
EXPECT = {"holder": 830599.1, "bar": 15390.2, "clamp": 19891.0}   # CadQuery (labels: DejaVu there, Arial here)

BED_W, T_EDGE, CLIP_TOP, UNDER, TOP, RIM_H, CORNER = 235.0, 4.5, 8.0, 8.6, 12.0, 1.0, 12.0
NOTCH_D, NOTCH_L = 7.0, 21.0
A4_W, A4_H, PAPER_T = 297.0, 210.0, 0.1
RIM_W = 7.2
PY = 269.0                                   # v5: print height 270 - 1
OUTER = (PY - (2 * RIM_W + A4_H + 0.6)) / 2   # 22 mm flat band in front of / behind the rims
CLIP_YS = (75.0 + OUTER, 145.0 + OUTER)
SLOT_X = A4_W + 0.6
PX0, PX1 = (BED_W - SLOT_X) / 2, (BED_W + SLOT_X) / 2
HX0, HX1 = BED_W / 2 - HOLDER_L / 2, BED_W / 2 + HOLDER_L / 2
BX0, BX1 = BED_W / 2 - BAR_L / 2, BED_W / 2 + BAR_L / 2
PAPER_X0, PAPER_X1 = (BED_W - A4_W) / 2, (BED_W + A4_W) / 2
BAR_OVER, SQUEEZE, BAR_T = 7.5, 0.15, 3.0
BAR_W = RIM_W + BAR_OVER
CL_Y = (OUTER + BAR_W + 0.5, PY - OUTER - BAR_W - 0.5)
MAG_D, MAG_T = 6.2, 2.2
BAR_MAG_X = (-20.0, 40.0, 117.5, 195.0, 255.0)
CM_Y0 = PY - OUTER - RIM_W - 0.3 - 164.5
CM_MAGS = [(7.5, CM_Y0 + 67.0), (227.5, CM_Y0 + 67.0), (7.5, CM_Y0 + 129.0), (227.5, CM_Y0 + 129.0)]


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    P3 = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
    for o in list(root.occurrences):
        if o.component.name.startswith(NAME) or o.component.name.startswith(OLD):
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

    # ---------- holder ----------
    hc = comp("A4 holder (#24)")
    s = sk(hc, 0, "A4H: over the bed, solid")
    s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, 0, 0), sp(s, BED_W, PY))
    hb = ext(hc, None, s, NB, TOP, "A4H: over the bed, solid (235 wide)").bodies.item(0)
    hb.name = "A4 holder (#24)"
    B = lambda *a: box(hc, hb, *a)
    B(J, "A4H: overhang left (open below z 8.6, over the clips)", HX0, 0, 0, PY, UNDER, TOP)
    B(J, "A4H: overhang right (open below z 8.6, over the clips)", BED_W, HX1, 0, PY, UNDER, TOP)
    B(J, "A4H: front rim", HX0, HX1, OUTER, OUTER + RIM_W, TOP, TOP + RIM_H)
    B(J, "A4H: back rim", HX0, HX1, PY - OUTER - RIM_W, PY - OUTER, TOP, TOP + RIM_H)
    for cy in CLIP_YS:
        B(C, "A4H: clip notch left y %g" % cy, -1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER)
        B(C, "A4H: clip notch right y %g" % cy, BED_W - NOTCH_D, BED_W + 1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER)
    for (x0, x1) in ((-1, CORNER), (BED_W - CORNER, BED_W + 1)):
        for (y0, y1) in ((-1, OUTER + CORNER), (PY - OUTER - CORNER, PY + 1)):
            B(C, "A4H: glass clip corner %g/%g (free to z 8.6)" % (x0, y0), x0, x1, y0, y1, -1, UNDER)
    for x in BAR_MAG_X:
        for y in (OUTER + RIM_W / 2, PY - OUTER - RIM_W / 2):
            zcyl(hc, hb, C, "A4H: bar magnet %g/%g" % (x, y), x, y, MAG_D, TOP + RIM_H - MAG_T, TOP + RIM_H + 1)
    for (x, y) in CM_MAGS:
        zcyl(hc, hb, C, "A4H: card module magnet %g/%g" % (x, y), x, y, MAG_D, TOP - MAG_T, TOP + 1)
    for x in (80, 155):
        text(hc, hb, "A4H: label x %g" % x, "A4  #24", x, OUTER + RIM_W / 2, TOP + RIM_H - 0.5, 3.8, 1)

    # ---------- bars ----------
    lip_lo = TOP + PAPER_T - SQUEEZE

    def bar(nm, front):
        c = comp(nm)
        y0, y1 = (OUTER, OUTER + BAR_W) if front else (PY - OUTER - BAR_W, PY - OUTER)
        s = sk(c, TOP + RIM_H, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, BX0, y0), sp(s, BX1, y1))
        b = ext(c, None, s, NB, BAR_T, nm + ": bar").bodies.item(0)
        b.name = nm
        py0, py1 = (OUTER + RIM_W + 0.3, OUTER + BAR_W) if front else (PY - OUTER - BAR_W, PY - OUTER - RIM_W - 0.3)
        box(c, b, J, nm + ": lip onto the paper", PX0 + 0.3, PX1 - 0.3, py0, py1, lip_lo, TOP + RIM_H)
        ym = OUTER + RIM_W / 2 if front else PY - OUTER - RIM_W / 2
        for x in BAR_MAG_X:
            zcyl(c, b, C, nm + ": magnet x %g" % x, x, ym, MAG_D, TOP + RIM_H - 1, TOP + RIM_H + MAG_T)
        return b

    bf = bar("A4 clamp bar front (#24b)", True)
    bbk = bar("A4 clamp bar back (#24b)", False)

    def clamp(nm, right):
        c = comp(nm)
        e, sg = (HX1, 1) if right else (HX0, -1)
        o0, o1 = sorted((e, e + sg * CL_T))
        lj0, lj1 = sorted((e + sg * CL_T, e - sg * CL_LOWER))
        pe = PAPER_X1 if right else PAPER_X0
        uj0, uj1 = sorted((e + sg * CL_T, pe - sg * CL_OVER))
        l0, l1 = sorted((pe - sg * 0.3, pe - sg * CL_OVER))
        zlo, up0 = UNDER - CL_JAW, TOP + 0.4
        s = sk(c, zlo, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, o0, CL_Y[0]), sp(s, o1, CL_Y[1]))
        b = ext(c, None, s, NB, up0 + CL_JAW - zlo, nm + ": spine (outside the end)").bodies.item(0)
        b.name = nm
        box(c, b, J, nm + ": lower jaw (under the overhang)", lj0, lj1, CL_Y[0], CL_Y[1], zlo, UNDER)
        box(c, b, J, nm + ": upper jaw", uj0, uj1, CL_Y[0], CL_Y[1], up0, up0 + CL_JAW)
        box(c, b, J, nm + ": lip onto the paper (0.15 squeeze)", l0, l1, CL_Y[0], CL_Y[1], TOP + PAPER_T - CL_SQ, up0)
        return b

    cl = clamp("A4 side clamp left (#24c)", False)
    cr = clamp("A4 side clamp right (#24c)", True)

    # ---------- checks ----------
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    ins = lambda b, x, y, z: b.pointContainment(P3(x, y, z)) == IN
    v = {"holder": hb.volume * 1000, "bar_f": bf.volume * 1000, "bar_b": bbk.volume * 1000, "clamp_l": cl.volume * 1000, "clamp_r": cr.volume * 1000}
    pts = [(x, y) for x in (-45, -29, -10, 3, 60, 117.5, 180, 232, 250, 264, 280) for y in (2, 10 + OUTER, 40 + OUTER, 110 + OUTER, 180 + OUTER, 214 + OUTER, PY - 2)]
    unsup = [(x, y) for x, y in pts if not ins(hb, x, y, TOP - 0.05) and not any((x - a) ** 2 + (y - b) ** 2 < 3.3 ** 2 for a, b in CM_MAGS)]
    chk = {
        "one body each": all(o.component.bRepBodies.count == 1 for o in pc.occurrences),
        "volumes vs CadQuery (holder +-60, bars / clamps +-3 mm3)": abs(v["holder"] - EXPECT["holder"]) < 60 and abs(v["bar_f"] - EXPECT["bar"]) < 3
                                                           and abs(v["bar_b"] - EXPECT["bar"]) < 3 and abs(v["clamp_l"] - EXPECT["clamp"]) < 3 and abs(v["clamp_r"] - EXPECT["clamp"]) < 3,
        "holder 327.6 x 269": abs((hb.boundingBox.maxPoint.x - hb.boundingBox.minPoint.x) * 10 - HOLDER_L) < 0.01 and abs((hb.boundingBox.maxPoint.y - hb.boundingBox.minPoint.y) * 10 - PY) < 0.01,
        "whole sheet supported (77 points incl. both ends and the new front / back bands)": not unsup,
        "clip zones 4.5 thick; overhang free below z 8.6": all(ins(hb, x, cy, 4.3) and not ins(hb, x, cy, 4.7) for cy in CLIP_YS for x in (3, BED_W - 3))
                                                           and not ins(hb, -3, 75, 8.5) and ins(hb, -3, 75, 8.7) and not ins(hb, BED_W + 3, 145, 8.5),
        "side clamps grip the ends and press the paper": ins(cl, HX0 - 1, 100, 10) and ins(cl, HX0 + 4, 100, 8.0) and not ins(cl, HX0 + 4, 100, 10)
                                                         and ins(cl, PAPER_X0 + 2, 100, 12.0) and ins(cr, PAPER_X1 - 2, 100, 12.0) and ins(cr, HX1 - 4, 100, 8.0),
        "bars press the paper front and back": ins(bf, 100, OUTER + 10, 12.0) and ins(bbk, 100, PY - OUTER - 10, 12.0) and ins(bf, -29, OUTER + 10, 12.0) and ins(bbk, 264, PY - OUTER - 10, 12.0),
    }
    for k, ok in chk.items():
        print(("OK   " if ok else "FAIL ") + k)
    print("volumes mm3: " + ", ".join("%s %.1f" % (k, x) for k, x in v.items()) + "  (CadQuery holder %.1f, bar %.1f, clamp %.1f)" % (EXPECT["holder"], EXPECT["bar"], EXPECT["clamp"]))
    if unsup:
        print("unsupported:", unsup)
    print("CHECKS", "all OK" if all(chk.values()) else "FAILED")
    em = design.exportManager
    em.execute(em.createSTEPExportOptions(os.path.join(BASE, "fusion", "native_check", "a4_holder.step"), pc))
    if not all(chk.values()):
        raise Exception("check failed: " + str([k for k, ok in chk.items() if not ok]))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("done; shown %.0f mm in front of the fixture" % -SHOW_DY)
