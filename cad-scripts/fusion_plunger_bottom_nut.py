import adsk.core, adsk.fusion, math, os

# Bottom clamp screw with a captive nut (same idea as the collar screw): a nut slot open from the
# bottom end of the hex, a clearance hole through the front hex corner, and a 1 mm spot face so the
# (headless) set screw stays inside the hex outline and never catches on the sleeve.
# An M3 nut (5.5 AF, 2.4 thick) only fits next to the smaller bores; for the 9.5 / 10 / 10.5 mm plungers
# the wall is too thin, so they get an M2.5 nut (5.0 AF, 2.0 thick).
# Replaces the earlier self-tapping grub-screw hole. Run after fusion_plunger_labels.py. Safe to re-run.
vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEGD = adsk.fusion.ExtentDirections.NegativeExtentDirection
SCREW_Z = 5.0       # screw axis above the bottom end of the hex
SPOT = 0.0          # no spot face: the headless set screw sits recessed in the hole, and the wall behind the nut stays thicker
SIDE_WALL = 0.4     # minimum plastic beside the nut slot at its outer edge
INNER_WALL = 1.0    # wanted plastic between bore and nut slot (less if there is no room)
NUTS = {  # name: (across flats, thickness, across corners, clearance hole)
    "M3": (5.5, 2.4, 6.35, 3.2),
    "M2.5": (5.0, 2.0, 5.77, 2.7),
}
PLUNGERS = [  # component, tool-diameter parameter, STL
    ("Plunger", "bh_tool_d", "08_plunger_7mm_tool.stl"),
    ("Plunger 7.25 mm brush", "bh_tool_d_725", "08b_plunger_7.25mm_brush.stl"),
    ("Plunger 10.5 mm brush", "bh_tool_d_105", "08c_plunger_10.5mm_brush.stl"),
    ("Plunger 6 mm brush", "bh_tool_d_6", "08d_plunger_6mm_brush.stl"),
    ("Pen plunger", "pen_d", "10_pen_plunger_10mm.stl"),
    ("Pen plunger 9.5 mm", "pen_d_95", "10b_pen_plunger_9.5mm.stl"),
]


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    up = design.userParameters
    g = lambda n: up.itemByName(n).value * 10
    occ = {o.component.name: o for o in root.occurrences}
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    rc = g("bh_hex_af") / 2 / math.cos(math.radians(30))
    report = []
    for name, dpar, stl in PLUNGERS:
        c = occ[name].component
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
        P3 = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
        if body.pointContainment(P3(ax, ay - 8.9, zs)) != IN:
            raise Exception("no hex corner at -y on " + name)
        tool_r = g(dpar) / 2
        clear = "pen_clear" if dpar.startswith("pen") else "bh_tool_clear"
        bore_r = tool_r + g(clear) / 2
        # pick the nut: the biggest that fits
        for nut in ("M3", "M2.5"):
            af, th, ac, hole = NUTS[nut]
            t = th + 0.15
            w = af + 0.3
            rmax = rc - (w / 2 + SIDE_WALL) / math.sqrt(3) - t          # outer edge of the slot still inside the corner
            r0 = min(bore_r + INNER_WALL, rmax)
            if r0 >= tool_r + 0.05:
                break
        else:
            raise Exception("no nut fits on " + name)
        ef = c.features.extrudeFeatures

        def plane(base, off, nm):
            pi = c.constructionPlanes.createInput()
            pi.setByOffset(base, vi("%.4f mm" % off))
            pl = c.constructionPlanes.add(pi)
            pl.name = nm
            pl.isLightBulbOn = False
            return pl

        def sp(sk, x, y, z):
            q = sk.modelToSketchSpace(P3(x, y, z))
            return adsk.core.Point3D.create(q.x, q.y, 0)

        def cut(sk, dist, direction, nm, prof=None):
            inp = ef.createInput(prof or sk.profiles.item(0), OPS.CutFeatureOperation)
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.4f mm" % dist)), direction)
            inp.participantBodies = [body]
            f = ef.add(inp)
            f.name = nm
            sk.isLightBulbOn = False
            return f

        def dir_y(sk, positive):
            n = sk.xDirection.crossProduct(sk.yDirection)
            return (POSD if n.y > 0 else NEGD) if positive else (NEGD if n.y > 0 else POSD)

        def dir_z(sk, positive):
            n = sk.xDirection.crossProduct(sk.yDirection)
            return (POSD if n.z > 0 else NEGD) if positive else (NEGD if n.z > 0 else POSD)

        # spot face plane at y = ay - (rc - SPOT)
        xz = c.xZConstructionPlane
        ysf = ay - (rc - SPOT)
        pl = plane(xz, ysf * (1 if xz.geometry.normal.y > 0 else -1), "Bottom screw spot face plane")
        if SPOT > 0:
            sk = c.sketches.add(pl)
            sk.name = "Bottom screw spot face"
            sk.sketchCurves.sketchLines.addTwoPointRectangle(sp(sk, ax - 4.0, ysf, zs - 3.5), sp(sk, ax + 4.0, ysf, zs + 3.5))
            cut(sk, 3.0, dir_y(sk, False), "Bottom screw spot face")
        sk = c.sketches.add(pl)
        sk.name = "Bottom screw hole"
        sk.sketchCurves.sketchCircles.addByCenterRadius(sp(sk, ax, ysf, zs), hole / 20)
        cut(sk, rc - SPOT, dir_y(sk, True), "Bottom screw hole (%s clearance)" % nut)
        # nut slot, open at the bottom end
        pz = plane(c.xYConstructionPlane, z0, "Bottom end plane")
        sk = c.sketches.add(pz)
        sk.name = "Bottom nut slot"
        sk.sketchCurves.sketchLines.addTwoPointRectangle(sp(sk, ax - w / 2, ay - r0 - t, z0), sp(sk, ax + w / 2, ay - r0, z0))
        cut(sk, SCREW_Z + ac / 2 + 0.3, dir_z(sk, True), "Bottom nut slot (%s)" % nut)

        # checks
        rm = r0 + t / 2
        ok = {
            "slot open": body.pointContainment(P3(ax + 1.5, ay - rm, zs + 1.5)) != IN,
            "hole open": body.pointContainment(P3(ax, ay - (rc - SPOT - 0.3), zs)) != IN,
            "outer wall": body.pointContainment(P3(ax + 1.8, ay - (r0 + t + 0.2), zs)) == IN,
            "side wall": body.pointContainment(P3(ax + w / 2 + SIDE_WALL / 2, ay - (r0 + t - 0.05), zs)) == IN,
            "above slot": body.pointContainment(P3(ax, ay - rm, zs + ac / 2 + 0.6)) == IN,
            "one body": c.bRepBodies.count == 1,
        }
        side_wall = (rc - (r0 + t)) * math.sqrt(3) - w / 2
        outer = rc - SPOT - (r0 + t)
        L_max = rc - 0.2 - tool_r              # outer screw end stays 0.2 mm inside the hex corner when the tip touches the tool
        L = max(l for l in (3, 4, 5, 6, 8) if l <= L_max)
        if tool_r + L < r0 + t:
            raise Exception("set screw too short to pass the nut on " + name)
        report.append((name, nut, "slot r %.2f-%.2f (bore r %.2f, tool r %.2f)" % (r0, r0 + t, bore_r, tool_r),
                       "side wall %.2f, outer wall %.2f" % (side_wall, outer), "set screw %s x %d" % (nut, L),
                       all(ok.values()), {k: v for k, v in ok.items() if not v}))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    for r in report:
        print(r)
    if not all(r[5] for r in report):
        raise Exception("check failed")
    col = adsk.core.ObjectCollection.create()
    for o in root.occurrences:
        if o.component.name != "Bed clip":
            col.add(o)
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    print("INTERFERENCE", [(x.entityOne.name, x.entityTwo.name) for x in ir])
    base = os.path.expanduser("~/workspace/automatic-painting-printer")
    em = design.exportManager
    for name, _, stl in PLUNGERS:
        o = em.createSTLExportOptions(occ[name].component.bRepBodies.item(0), os.path.join(base, "prints", stl))
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        em.execute(o)
    print("exported")
