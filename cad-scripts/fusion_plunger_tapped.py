import adsk.core, adsk.fusion, math, os

# No-nut alternative for the bottom clamp: copies of the six plungers ("... (tapped)") where the bottom
# set screw is driven straight into a 2.5 mm hole in the front hex corner (it cuts its own M3 thread).
# The collar clamp (M3 set screw + nut) is unchanged. The nut versions stay as they are.
# STLs go to prints/plungers_tapped/. Run after fusion_plunger_bottom_nut.py. Safe to re-run.
vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEGD = adsk.fusion.ExtentDirections.NegativeExtentDirection
SCREW_Z = 5.0       # screw axis above the bottom end of the hex
PILOT = 2.5         # hole for an M3 screw to tap into PETG/PLA
PARK_DX = 30.0      # copies shown 30 mm to the right of the nut versions
PLUNGERS = [  # component, tool-diameter parameter, STL name
    ("Plunger", "bh_tool_d", "08_plunger_7mm_tool_tapped.stl"),
    ("Plunger 7.25 mm brush", "bh_tool_d_725", "08b_plunger_7.25mm_brush_tapped.stl"),
    ("Plunger 10.5 mm brush", "bh_tool_d_105", "08c_plunger_10.5mm_brush_tapped.stl"),
    ("Plunger 6 mm brush", "bh_tool_d_6", "08d_plunger_6mm_brush_tapped.stl"),
    ("Pen plunger", "pen_d", "10_pen_plunger_10mm_tapped.stl"),
    ("Pen plunger 9.5 mm", "pen_d_95", "10b_pen_plunger_9.5mm_tapped.stl"),
]


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    up = design.userParameters
    g = lambda n: up.itemByName(n).value * 10
    for o in list(root.occurrences):
        if o.component.name.endswith(" (tapped)"):
            o.deleteMe()
    occ = {o.component.name: o for o in root.occurrences}
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    P3 = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
    rc = g("bh_hex_af") / 2 / math.cos(math.radians(30))
    new = {}
    for name, dpar, stl in PLUNGERS:
        m = occ[name].transform2
        t = m.translation
        m.translation = adsk.core.Vector3D.create(t.x + PARK_DX / 10, t.y, t.z)
        o = root.occurrences.addNewComponentCopy(occ[name].component, m)
        o.component.name = name + " (tapped)"
        o.component.bRepBodies.item(0).name = name + " (tapped)"
        new[name] = (o, m)
    for name, (o, m) in new.items():
        o.transform2 = m
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()

    report = []
    for name, dpar, stl in PLUNGERS:
        o = new[name][0]
        c = o.component
        for f in list(c.features.extrudeFeatures):
            if f.name.startswith("Bottom "):
                f.deleteMe()
        for sk in list(c.sketches):
            if sk.name.startswith("Bottom "):
                sk.deleteMe()
        for pl in list(c.constructionPlanes):
            if pl.name.startswith("Bottom "):
                pl.deleteMe()
        body = c.bRepBodies.item(0)
        bb = body.boundingBox
        ax, ay = (bb.minPoint.x + bb.maxPoint.x) * 5, (bb.minPoint.y + bb.maxPoint.y) * 5
        z0 = bb.minPoint.z * 10
        zs = z0 + SCREW_Z
        if body.pointContainment(P3(ax, ay - 8.9, zs)) != IN:
            raise Exception("no solid hex corner at -y on " + name + " (old bottom features not removed?)")
        xz = c.xZConstructionPlane
        yc = ay - rc
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(xz, vi("%.4f mm" % (yc * (1 if xz.geometry.normal.y > 0 else -1))))
        pl = c.constructionPlanes.add(pi)
        pl.name = "Bottom tapped screw plane"
        pl.isLightBulbOn = False
        sk = c.sketches.add(pl)
        sk.name = "Bottom tapped screw hole"
        q = sk.modelToSketchSpace(P3(ax, yc, zs))
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(q.x, q.y, 0), PILOT / 20)
        n = sk.xDirection.crossProduct(sk.yDirection)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(sk.profiles.item(0), OPS.CutFeatureOperation)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.4f mm" % rc)), POSD if n.y > 0 else NEGD)
        inp.participantBodies = [body]
        ef.add(inp).name = "Bottom tapped screw hole (%.1f mm, M3 self-tap)" % PILOT
        sk.isLightBulbOn = False
        tool_r = g(dpar) / 2
        clear = "pen_clear" if dpar.startswith("pen") else "bh_tool_clear"
        bore_r = tool_r + g(clear) / 2
        L = max(l for l in (3, 4, 5, 6, 8) if l <= rc - 0.2 - tool_r)
        ok = (body.pointContainment(P3(ax, ay - (rc - 0.5), zs)) != IN and
              body.pointContainment(P3(ax + 1.6, ay - (rc - 1.5), zs)) == IN and
              body.pointContainment(P3(ax, ay + (bore_r + 0.5), zs)) == IN and
              c.bRepBodies.count == 1)
        report.append((name + " (tapped)", "thread length in plastic %.2f mm" % (rc - bore_r), "set screw M3 x %d" % L, ok))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    for r in report:
        print(r)
    if not all(r[3] for r in report):
        raise Exception("check failed")
    col = adsk.core.ObjectCollection.create()
    for o in root.occurrences:
        if o.component.name != "Bed clip":
            col.add(o)
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    print("INTERFERENCE", [(x.entityOne.name, x.entityTwo.name) for x in ir])
    base = os.path.expanduser("~/workspace/automatic-painting-printer")
    out = os.path.join(base, "prints", "plungers_tapped")
    os.makedirs(out, exist_ok=True)
    em = design.exportManager
    for name, _, stl in PLUNGERS:
        o = em.createSTLExportOptions(new[name][0].component.bRepBodies.item(0), os.path.join(out, stl))
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        em.execute(o)
    print("exported to", out)
