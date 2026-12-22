import adsk.core, adsk.fusion, os

# Acrylic A4 plate holder v6 (#25d x 2, 21 Dec 2026), native in Fusion: the same as cad-scripts/acrylic_holder_v6.py.
# Roland: "take another look at the acrylic holder - can we make it such that we only hold the A4 plate with small holders
# which take less plastic? So only make a holder for the plate itself"
# 2 identical side holders (the right one is the left one turned 180 deg about the plate centre), each clipped by 2 bed
# clips: a 16 mm strip on the bed + an outer wall with a 4 mm ledge, joined by 3 cross webs; 2 corner stops. Replaces the
# tray / end pieces / cover of v1-v5 (assemblies "Acrylic A4 holder" and "... - parts laid out", removed).
# v6b (21 Dec 2026): Roland: "Can you also add slots for 25x8x2 magnets in the base?" -> 4 slots per holder, flush with
# the faces the plate rests on: 3 along the bed strip (y 30 / 108 / 186) and 1 across the middle web; 25.4 x 8.4 x 2.1.
# v10/v11 (21 Dec 2026): Roland: "the heightened edge can be small, and at the edge of the paper needs to have magnets
# instead of in the middle of the paper" + "can we also have side walls so the acrylic is really embedded?" ->
# the same as cad-scripts/acrylic_holder.py "embedded": a 12 mm ledge under the plate edge along the side and along the
# front / back (74 mm from each corner) with 7 magnet slots right under the outer 8 mm of the paper (3 side, 2 front,
# 2 back); a 3 mm raised edge along the side and the front / back ledges (plate top flush, the plate sits in a pocket at
# all 4 corners); the middle of the front / back edges open to lift it out. No corner stops, no magnets under the middle.
# Replaces the v6-v9 assemblies ("Acrylic A4 plate holder", "... (side walls)", "... (no inner walls)").
# Coordinates: x 0 = bed's left edge, y 0 = the old tray's front edge (plate centre y 108), z up from the glass.
# Assembly "Acrylic A4 plate holder", shown SHOW_DY in front of the fixture, with the plate as a see-through reference.
vi = adsk.core.ValueInput.createByString
J = adsk.fusion.FeatureOperations.JoinFeatureOperation
C = adsk.fusion.FeatureOperations.CutFeatureOperation
NB = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
NAME = "Acrylic A4 plate holder"
OLD = ("Acrylic A4 holder",)                      # v1-v5 assemblies (and their laid-out copy), replaced by this one
SHOW_DY = -560.0
EXPECT = 84500.0                                  # CadQuery volume of one holder (mm3)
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
WALL, IN_W, LEDGE, EDGE_W, EDGE_EXT, WEB = 3.0, 16.0, 12.0, 12.0, 74.0, 12.0
PX0 = BED_W / 2 - ACR_W / 2 - CLR
PY0, PY1 = CY - ACR_H / 2 - CLR, CY + ACR_H / 2 + CLR
X0 = PX0 - WALL
Y0, Y1 = PY0 - WALL, PY1 + WALL
BAR_L, BAR_W, BAR_CLR, POCK_DEPTH = 25.0, 8.0, 0.2, 2.1
XE = PX0 + EDGE_EXT
MAG_IN = 0.8 + BAR_W / 2 + BAR_CLR
MAGS_L = [(PX0 + MAG_IN, CY + dy, False) for dy in (-78.0, 0.0, 78.0)] + \
         [(x, y, True) for x in (-15.0, 28.0) for y in (PY0 + MAG_IN, PY1 - MAG_IN)]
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
        if o.component.name.startswith(NAME) or o.component.name.startswith(OLD):
            print("removed", o.component.name)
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
        bx(J, "side: outer wall + 12 mm ledge under the plate edge", X0, PX0 + LEDGE, Y0, Y1, 0, PB)
        for i, (y0, y1) in enumerate(((Y0, PY0 + EDGE_W), (PY1 - EDGE_W, Y1))):
            bx(J, "%s: 12 mm ledge under the plate edge" % ("front", "back")[i], X0, XE, y0, y1, 0, PB)
        bx(J, "raised edge (3 mm) along the side", X0, PX0, Y0, Y1, PB - 0.01, PT)
        for i, (y0, y1) in enumerate(((Y0, PY0), (PY1, Y1))):
            bx(J, "raised edge (3 mm) along the %s ledge" % ("front", "back")[i], X0, XE, y0, y1, PB - 0.01, PT)
        for cy in sorted(set(CLIP_YS) | {2 * CY - v for v in CLIP_YS}):   # openings for both clip positions: one part fits both sides
            bx(C, "clip notch y %g (jaw on 4.5 mm)" % cy, X0 - 1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER)
            bx(C, "clip way in y %g (under the wall)" % cy, X0 - 1, 0, cy - NOTCH_L / 2, cy + NOTCH_L / 2, -1, UNDER)
        for i, (y0, y1) in enumerate(((REF_Y0 - 2, REF_Y0 + CORNER), (REF_Y1 - CORNER, REF_Y1 + 2))):
            bx(C, "glass corner clip %s (free to z 8.6)" % ("front", "back")[i], -1, CORNER, y0, y1, -1, UNDER)
        for x, y, ax in MAGS_L:
            x0, x1, y0, y1 = mag_rect(x, y, ax)
            bx(C, "magnet slot 25x8x2 %g/%g" % (x, y), x0, x1, y0, y1, PB - POCK_DEPTH, PB + 1)
        # label on the front corner stop
        lx, ly = (20.0, Y0 + 1.5) if left else (BED_W - 20.0, 2 * CY - Y0 - 1.5)   # on the front ledge, in front of the plate
        s = sk(c, PB - 0.5, "label")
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
    occ = {o.component.name: o for o in parent.childOccurrences}
    bl = occ["Acrylic plate holder left (#25d)"].bRepBodies.item(0)
    br = occ["Acrylic plate holder right (#25d)"].bRepBodies.item(0)
    ins = lambda b, x, y, z: b.pointContainment(P3(x, y + SHOW_DY, z)) == IN
    both = lambda x, y, z: ins(bl, x, y, z) or ins(br, x, y, z)
    in_slot = lambda x, y: any(abs(x - mx) <= (BAR_L if ax else BAR_W) / 2 + BAR_CLR and abs(y - my) <= (BAR_W if ax else BAR_L) / 2 + BAR_CLR for mx, my, ax in MAGS)
    vl, vr = hl.volume * 1000, hr.volume * 1000
    bb = hl.boundingBox
    chk = {
        "one body each, holders identical": hl.parentComponent.bRepBodies.count == 1 and hr.parentComponent.bRepBodies.count == 1 and abs(vl - vr) < 0.5,
        "volume vs CadQuery (+-15 mm3: label font)": abs(vl - EXPECT) < 15,
        "holder 77 x 218 x 17": abs((bb.maxPoint.x - bb.minPoint.x) * 10 - (XE - X0)) < 0.01 and abs((bb.maxPoint.y - bb.minPoint.y) * 10 - (Y1 - Y0)) < 0.01
                               and abs(bb.maxPoint.z * 10 - PT) < 0.01,
        "14 magnet slots at the paper edge (centre 4 mm in)": len(MAGS) == 14 and all(min(abs(x - (BED_W / 2 - ACR_W / 2)), abs(x - (BED_W / 2 + ACR_W / 2)), abs(y - (CY - ACR_H / 2)), abs(y - (CY + ACR_H / 2))) <= 4.5 for x, y, ax in MAGS),
        "14 magnet slots 2.1 deep, open on top, 0.9 mm below": all(not both(x, y, PB - 1.0) and not both(x, y, PB + 0.1) and both(x, y, PB - POCK_DEPTH - 0.8) for x, y, ax in MAGS),
        "plate rests on both (strip, ledges, webs, or a magnet)": all(in_slot(x, y) or both(x, y, PB - 0.2) for x in (PX0 + 2, PX0 + 10, 2, 14, BED_W - 14, BED_W - 2, BED_W - PX0 - 10, BED_W - PX0 - 2) for y in (5, 40, 108, 180, 211))
                                                                 and all(in_slot(x, y) or both(x, y, PB - 0.2) for x in (-15, 30, BED_W - 30, BED_W + 15) for y in (5, 12, 204, 211)),
        "plate free (1 mm play) and embedded at all 4 corners": not any(both(x, y, PB + 3) for x, y in ((PX0 + 0.5, CY), (BED_W - PX0 - 0.5, CY), (PX0 + 5, PY0 + 0.5), (PX0 + 5, PY1 - 0.5)))
                                              and all(both(x, y, PB + 3) for x, y in ((PX0 - 1, CY), (BED_W - PX0 + 1, CY), (PX0 + 5, PY0 - 1), (XE - 1, PY0 - 1), (BED_W - PX0 - 5, PY1 + 1), (BED_W - XE + 1, PY1 + 1))),
        "middle of front / back open to lift the plate": not any(both(x, y, PB + 1) for x in (XE + 1, BED_W / 2, BED_W - XE - 1) for y in (PY0 - 1, PY1 + 1)),
        "plate top flush (z 17)": both(PX0 - 1, CY, PT - 0.2) and not both(PX0 - 1, CY, PT + 0.2),
        "clip zones 4.5 thick, way in open under the wall": all(ins(b, x, cy, T_EDGE - 0.2) and not ins(b, x, cy, T_EDGE + 0.2) for b, x in ((bl, 3), (br, BED_W - 3)) for cy in CLIP_YS)
                                                            and all(not both(x, cy, 5) for x in (-2, -20, X0 + 1, BED_W + 2, BED_W - X0 - 1) for cy in CLIP_YS),
        "glass corners free to z 8.6": not any(both(x, y, 8.0) for x in (5, BED_W - 5) for y in (REF_Y0 + 5, REF_Y1 - 5)),
        "stands on the sheet (z 0)": all(ins(bl, x, y, 0.2) for x in (X0 + 1, PX0 + 2, -15, 15) for y in (Y0 + 3, CY)) and ins(bl, XE - 1, PY0 + 5, 0.2),
    }
    for k, ok in chk.items():
        print("OK  " if ok else "FAIL", k)
    print("volumes mm3: left %.1f right %.1f (CadQuery %.1f)" % (vl, vr, EXPECT))
    print("CHECKS", "all OK" if all(chk.values()) else "FAILED")
    if not all(chk.values()):
        raise Exception("check failed")

    base = os.path.expanduser("~/workspace/automatic-painting-printer")
    em = design.exportManager
    o = em.createSTLExportOptions(hl, os.path.join(base, "prints", "25d_acrylic_a4_plate_holder_embedded_print_2x.stl"))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    em.execute(o)
    em.execute(em.createSTEPExportOptions(os.path.join(base, "fusion", "acrylic_plate_holder.step"), pc))
    print("exported 25d_acrylic_a4_plate_holder_embedded_print_2x.stl (left holder, as it sits on the bed: print flat as exported)")
