import adsk.core, adsk.fusion, os

# Plunger labels + extra pen plunger.
#  1. "Pen plunger 9.5 mm": a copy of the Pen plunger (both clamp screws) with the pen bore for a 9.5 mm pen.
#  2. Engraves the tool width (e.g. "7.25") into the top of the collar of every plunger.
#  3. Exports all plunger STLs.
# Run after fusion_holder_v3.py, fusion_pen_cartridge.py and the 8b/8c/8d plunger copies. Safe to re-run:
# it removes its own earlier labels and the 9.5 mm copy first.
vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
NEW_PEN = "Pen plunger 9.5 mm"
NEW_PEN_D = "9.5 mm"
TEXT_H = 3.5            # mm, letter height
TEXT_Y = 8.6            # mm, centre of the text from the plunger axis (on the +y side, away from the nut slot)
TEXT_DEPTH = 0.6        # mm, engraving depth
# the tilted pen cartridge and the swing-arm spring pen were dropped (2 Nov 2026); the pen plungers stay
# and go in the normal (straight) cartridge
REMOVED = ("Pen cartridge", "Pen (reference)", "Spring pen cartridge", "Pen swing arm", "Spring (reference)",
           "Pen (reference, spring)")
UNUSED_PARAMS = ("pen_tilt", "pen_tip_below", "spr_travel", "spr_free", "spr_od", "spr_arm", "spr_pivot",
                 "spr_pocket", "spr_preload")
# component name -> (label parameter / expression, STL file)
PLUNGERS = [
    ("Plunger", "bh_tool_d", "08_plunger_7mm_tool.stl"),
    ("Plunger 7.25 mm brush", "bh_tool_d_725", "08b_plunger_7.25mm_brush.stl"),
    ("Plunger 10.5 mm brush", "bh_tool_d_105", "08c_plunger_10.5mm_brush.stl"),
    ("Plunger 6 mm brush", "bh_tool_d_6", "08d_plunger_6mm_brush.stl"),
    ("Pen plunger", "pen_d", "10_pen_plunger_10mm.stl"),
    (NEW_PEN, "pen_d_95", "10b_pen_plunger_9.5mm.stl"),
]


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    up = design.userParameters
    p = up.itemByName("pen_d_95")
    if p is None:
        up.add("pen_d_95", vi(NEW_PEN_D), "mm", "Pen plunger 9.5 mm: pen barrel diameter")
    else:
        p.expression = NEW_PEN_D
    for o in list(root.occurrences):
        if o.component.name in (NEW_PEN,) + REMOVED:
            o.deleteMe()
    for q in [q for q in up if q.name in UNUSED_PARAMS or q.name.startswith("spr_")]:
        try:
            q.deleteMe()
        except Exception:
            pass
    occ = {o.component.name: o for o in root.occurrences}
    # pen plunger: upright, parked in line with the brush plungers (same step as 10.5 -> 6)
    t105 = occ["Plunger 10.5 mm brush"].transform2.translation
    m6 = occ["Plunger 6 mm brush"].transform2
    t6 = m6.translation
    step = adsk.core.Vector3D.create(t6.x - t105.x, t6.y - t105.y, t6.z - t105.z)
    if step.length < 3.0:              # make sure the collars (24 mm) don't overlap
        step.normalize()
        step.scaleBy(3.0)
    PEN_STEP = step

    def parked(k):
        m = m6.copy()
        m.translation = adsk.core.Vector3D.create(t6.x + k * step.x, t6.y + k * step.y, t6.z + k * step.z)
        return m
    occ["Pen plunger"].transform2 = parked(1)

    # ---- 1. the 9.5 mm pen plunger ----
    src = occ["Pen plunger"]
    new = root.occurrences.addNewComponentCopy(src.component, parked(2))
    new.component.name = NEW_PEN
    nc = new.component
    done = False
    for sk in nc.sketches:
        if sk.name.startswith("Pen bore"):
            for dmn in sk.sketchDimensions:
                if "pen_d" in dmn.parameter.expression:
                    dmn.parameter.expression = "pen_d_95 + pen_clear"
                    done = True
    if not done:
        raise Exception("pen bore dimension not found in the copy")
    nc.bRepBodies.item(0).name = NEW_PEN
    occ[NEW_PEN] = new
    design.computeAll()

    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    # ---- 1b. second clamp screw on the brush plungers (the pen plungers already have it) ----
    # M3 x 4 grub screw, 2.5 mm self-tap hole on a hex corner, 5 mm above the bottom, in a 1 mm spot face.
    import math
    screws = []
    for name, expr, stl in PLUNGERS:
        c = occ[name].component
        if any(f.name.startswith("Bottom screw hole") for f in c.features.extrudeFeatures):
            screws.append((name, "already"))
            continue
        body = c.bRepBodies.item(0)
        bbx = body.boundingBox
        ax, ay = (bbx.minPoint.x + bbx.maxPoint.x) * 5, (bbx.minPoint.y + bbx.maxPoint.y) * 5   # axis (mm)
        zb = bbx.minPoint.z * 10 + 5.0
        rc = up.itemByName("bh_hex_af").value * 10 / 2 / math.cos(math.radians(30))
        probe = lambda x, y: body.pointContainment(adsk.core.Point3D.create((ax + x) / 10, (ay + y) / 10, zb / 10)) == IN
        if probe(0, -8.9):
            axis = "y"
        elif probe(-8.9, 0):
            axis = "x"
        else:
            raise Exception("no hex corner at -y or -x on " + name)
        base_pl = c.xZConstructionPlane if axis == "y" else c.yZConstructionPlane
        nrm = base_pl.geometry.normal
        sgn = (nrm.y if axis == "y" else nrm.x)
        pi = c.constructionPlanes.createInput()
        off = (ay if axis == "y" else ax) - (rc - 1.0)
        pi.setByOffset(base_pl, vi("%.4f mm" % (off * (1 if sgn > 0 else -1))))
        pl = c.constructionPlanes.add(pi)
        pl.name = "Bottom screw spot face"
        pl.isLightBulbOn = False
        P = lambda sk, a, z: (lambda q: adsk.core.Point3D.create(q.x, q.y, 0))(sk.modelToSketchSpace(
            adsk.core.Point3D.create((ax + a if axis == "y" else off) / 10, (off if axis == "y" else ay + a) / 10, z / 10)))
        def outward(sk, out):
            n = sk.xDirection.crossProduct(sk.yDirection)
            comp = n.y if axis == "y" else n.x
            # outward = towards -axis
            if out:
                return adsk.fusion.ExtentDirections.PositiveExtentDirection if comp < 0 else adsk.fusion.ExtentDirections.NegativeExtentDirection
            return adsk.fusion.ExtentDirections.PositiveExtentDirection if comp > 0 else adsk.fusion.ExtentDirections.NegativeExtentDirection
        ef = c.features.extrudeFeatures
        sk = c.sketches.add(pl)
        sk.name = "Bottom screw spot face"
        sk.sketchCurves.sketchLines.addTwoPointRectangle(P(sk, -4.0, zb - 3.5), P(sk, 4.0, zb + 3.5))
        inp = ef.createInput(sk.profiles.item(0), OPS.CutFeatureOperation)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("3 mm")), outward(sk, True))
        inp.participantBodies = [body]
        ef.add(inp).name = "Bottom screw spot face"
        sk.isLightBulbOn = False
        sk = c.sketches.add(pl)
        sk.name = "Bottom screw hole"
        sk.sketchCurves.sketchCircles.addByCenterRadius(P(sk, 0.0, zb), 0.125)
        inp = ef.createInput(sk.profiles.item(0), OPS.CutFeatureOperation)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.4f mm" % (rc - 1.0))), outward(sk, False))
        inp.participantBodies = [body]
        ef.add(inp).name = "Bottom screw hole (M3 grub, self-tap)"
        sk.isLightBulbOn = False
        rb = (up.itemByName(expr).value * 10) / 2
        mid = -(rc - 1.0 - 0.5)                       # inside the wall, on the hole axis
        pt = (ax, ay + mid) if axis == "y" else (ax + mid, ay)
        ok = body.pointContainment(adsk.core.Point3D.create(pt[0] / 10, pt[1] / 10, zb / 10)) != IN
        screws.append((name, axis, round(zb, 1), "hole open" if ok else "HOLE MISSING", c.bRepBodies.count))
    print("BOTTOM SCREWS", screws)

    # ---- 2. labels ----
    report = []
    for name, expr, stl in PLUNGERS:
        c = occ[name].component
        for f in list(c.features.extrudeFeatures):
            if f.name.startswith("Width label"):
                f.deleteMe()
        for sk in list(c.sketches):
            if sk.name.startswith("Width label"):
                sk.deleteMe()
        for pl in list(c.constructionPlanes):
            if pl.name.startswith("Width label"):
                pl.deleteMe()
        body = c.bRepBodies.item(0)
        bbx = body.boundingBox
        ax, ay = (bbx.minPoint.x + bbx.maxPoint.x) * 5, (bbx.minPoint.y + bbx.maxPoint.y) * 5
        zt = bbx.maxPoint.z * 10          # collar top (mm, component space)
        width = up.itemByName(expr).value * 10
        label = ("%.2f" % width).rstrip("0").rstrip(".")
        # the label area must be solid collar top before we cut into it
        for x in (-5.0, 0.0, 5.0):
            for y in (TEXT_Y - TEXT_H / 2, TEXT_Y + TEXT_H / 2):
                if body.pointContainment(adsk.core.Point3D.create((ax + x) / 10, (ay + y) / 10, (zt - 0.3) / 10)) != IN:
                    raise Exception("label area not solid on %s at %.1f,%.1f" % (name, x, y))
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(c.xYConstructionPlane, vi("%.4f mm" % zt))
        pl = c.constructionPlanes.add(pi)
        pl.name = "Width label plane"
        pl.isLightBulbOn = False
        sk = c.sketches.add(pl)
        sk.name = "Width label"
        a = sk.modelToSketchSpace(adsk.core.Point3D.create((ax - 6.5) / 10, (ay + TEXT_Y - TEXT_H / 2 - 0.3) / 10, zt / 10))
        b = sk.modelToSketchSpace(adsk.core.Point3D.create((ax + 6.5) / 10, (ay + TEXT_Y + TEXT_H / 2 + 0.3) / 10, zt / 10))
        a.z = 0
        b.z = 0
        ti = sk.sketchTexts.createInput2(label, TEXT_H / 10)
        ti.setAsMultiLine(a, b, adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = "Arial"
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = sk.sketchTexts.add(ti)
        # sketch x must run along model +x and y along +y, so the text reads correctly from above
        if sk.xDirection.x < 0.99 or sk.yDirection.y < 0.99:
            raise Exception("label sketch is mirrored/rotated on " + name)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(st, OPS.CutFeatureOperation)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.2f mm" % TEXT_DEPTH)),
                             adsk.fusion.ExtentDirections.NegativeExtentDirection)
        inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = "Width label " + label
        sk.isLightBulbOn = False
        report.append((name, label, round(zt, 2), f.healthState, c.bRepBodies.count))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    design.computeAll()
    print("LABELS", report)

    # check the 9.5 bore
    nb = nc.bRepBodies.item(0)
    print("9.5 bore: solid at r=4.95", nb.pointContainment(adsk.core.Point3D.create(0.495, 0, -2.0)) == IN,
          "open at r=4.85", nb.pointContainment(adsk.core.Point3D.create(0.485, 0, -2.0)) != IN)
    col = adsk.core.ObjectCollection.create()
    for o in root.occurrences:
        if o.component.name in [n for n, _, _ in PLUNGERS]:
            col.add(o)
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    print("INTERFERENCE (parked)", [(r.entityOne.name, r.entityTwo.name) for r in ir])

    # ---- 3. STLs ----
    base = os.path.expanduser("~/workspace/automatic-painting-printer")
    em = design.exportManager
    for name, expr, stl in PLUNGERS:
        o = em.createSTLExportOptions(occ[name].component.bRepBodies.item(0), os.path.join(base, "prints", stl))
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        em.execute(o)
    print("exported", [s for _, _, s in PLUNGERS])
