import adsk.core, adsk.fusion, os

# Direct pen cartridge for a 5 mm pen (#16b, 21 Dec 2026; Roland: "Make a copy of pen cartridge 9.5mm (direct) and create a
# version for 5mm"). Same as fusion_pen_cartridge_direct.py (#16) with a 5.3 mm bore (user parameter pen_d_5 + pen_clear).
# Use M3 x 12 screws: the sleeve front is 10 mm from the pen.
#
# Direct pen cartridge (9.5 mm): a copy of the brush "Tool cartridge" (same back plate, 4 magnets, cones,
# notch, so it snaps onto the same brush dock), but the hex sleeve is filled and bored for a 9.5 mm pen
# directly - no plunger, the pen is fixed. The pen axis is exactly where the brush axis is
# (holder frame x 0, y -28.5). Clamped by 3 x M3 screws from the front, each with a captive M3 nut that
# slides in from the right-hand side.
# Holder frame: x along the gantry (0 = old nozzle), y = 0 at the carriage plate face (-y forward),
# z up from the carriage plate's bottom edge.
vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEGD = adsk.fusion.ExtentDirections.NegativeExtentDirection
NAME = "Pen cartridge 5 mm (direct)"
STL = "16b_pen_cartridge_5mm_direct.stl"
SLEEVE_Z = (18.0, 58.0)                 # sleeve of the brush cartridge (bottom, top)
SCREW_Z = (24.0, 38.0, 52.0)            # three clamp screws, from the front (-y)
NUT_AF, NUT_T, NUT_AC = 5.5, 2.4, 6.35  # M3 nut
NUT_R0 = 6.2                            # nut slot starts this far from the pen axis
PARK_DX = 144.0                         # shown 144 mm right of the brush set (the 9.5 mm one is at 80); 21 Dec 2026 layout


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    up = design.userParameters
    if up.itemByName("pen_d_5") is None:
        up.add("pen_d_5", vi("5 mm"), "mm", "5 mm pen barrel (direct cartridge #16b)")
    g = lambda n: up.itemByName(n).value * 10
    for o in list(root.occurrences):
        if o.component.name == NAME:
            o.deleteMe()
    occ = {o.component.name: o for o in root.occurrences}
    src = occ["Tool cartridge"]
    m = src.transform2
    new = root.occurrences.addNewComponentCopy(src.component, m)
    c = new.component
    c.name = NAME
    body = c.bRepBodies.item(0)
    body.name = NAME
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    P3 = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
    solid = lambda x, y, z: body.pointContainment(P3(x, y, z)) == IN

    R = g("bh_sleeve_od") / 2
    ay = -(g("bh_dock_t") + g("bh_cart_t")) + 1.5 - R          # brush / pen axis y (-28.5)
    ax = 0.0
    z0, z1 = SLEEVE_Z
    if not (solid(ax, ay - R + 1, z0 + 1) and solid(ax, ay - R + 1, z1 - 1) and not solid(ax, ay - R + 1, z0 - 1)):
        raise Exception("sleeve not where expected")
    bore_d = g("pen_d_5") + g("pen_clear")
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

    def along(sk, axis, positive):
        n = sk.xDirection.crossProduct(sk.yDirection)
        comp = {"x": n.x, "y": n.y, "z": n.z}[axis]
        return (POSD if comp > 0 else NEGD) if positive else (NEGD if comp > 0 else POSD)

    def extrude(sk, op, dist, direction, nm, prof=None, expr=None):
        inp = ef.createInput(prof or sk.profiles.item(0), op)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi(expr or "%.4f mm" % dist)), direction)
        inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = nm
        sk.isLightBulbOn = False
        return f

    # 1. fill the hex bore
    pb = plane(c.xYConstructionPlane, z0, "Direct pen: sleeve bottom")
    sk = c.sketches.add(pb)
    sk.name = "Direct pen: fill"
    # just bigger than the hex bore's corners (9.53), so it doesn't refill the cone sockets behind the plate
    sk.sketchCurves.sketchCircles.addByCenterRadius(sp(sk, ax, ay, z0), 10.0 / 10)
    extrude(sk, OPS.JoinFeatureOperation, z1 - z0, along(sk, "z", True), "Direct pen: fill hex bore")
    # 2. pen bore (through, parametric diameter)
    pb2 = plane(c.xYConstructionPlane, z0 - 2, "Direct pen: below sleeve")
    sk = c.sketches.add(pb2)
    sk.name = "Direct pen: bore"
    circ = sk.sketchCurves.sketchCircles.addByCenterRadius(sp(sk, ax, ay, z0 - 2), bore_d / 20)
    try:
        dd = sk.sketchDimensions.addDiameterDimension(circ, adsk.core.Point3D.create(circ.centerSketchPoint.geometry.x + 1, circ.centerSketchPoint.geometry.y + 1, 0))
        dd.parameter.expression = "pen_d_5 + pen_clear"
    except Exception:
        pass
    prof = min(sk.profiles, key=lambda p: p.areaProperties().area)
    extrude(sk, OPS.CutFeatureOperation, z1 - z0 + 4, along(sk, "z", True), "Direct pen: 5 mm pen bore", prof)
    # 3. clamp screws: clearance holes from the front, captive nuts sliding in from +x
    yf = ay - R
    pf = plane(c.xZConstructionPlane, yf * (1 if c.xZConstructionPlane.geometry.normal.y > 0 else -1), "Direct pen: sleeve front")
    sk = c.sketches.add(pf)
    sk.name = "Direct pen: screw holes"
    for zs in SCREW_Z:
        sk.sketchCurves.sketchCircles.addByCenterRadius(sp(sk, ax, yf, zs), 0.16)
    col = adsk.core.ObjectCollection.create()
    for p in sk.profiles:
        col.add(p)
    inp = ef.createInput(col, OPS.CutFeatureOperation)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.4f mm" % R)), along(sk, "y", True))
    inp.participantBodies = [body]
    ef.add(inp).name = "Direct pen: M3 clearance holes (3)"
    sk.isLightBulbOn = False
    t = NUT_T + 0.2
    w = NUT_AF + 0.3
    for i, zs in enumerate(SCREW_Z):
        pn = plane(c.xYConstructionPlane, zs - w / 2, "Direct pen: nut slot %d" % (i + 1))
        sk = c.sketches.add(pn)
        sk.name = "Direct pen: nut slot %d" % (i + 1)
        sk.sketchCurves.sketchLines.addTwoPointRectangle(sp(sk, ax - NUT_AC / 2 - 0.2, ay - NUT_R0 - t, zs - w / 2),
                                                         sp(sk, ax + R + 2, ay - NUT_R0, zs - w / 2))
        extrude(sk, OPS.CutFeatureOperation, w, along(sk, "z", True), "Direct pen: M3 nut slot %d (from the right)" % (i + 1))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    design.computeAll()

    # ---- checks (mounted) ----
    body = c.bRepBodies.item(0)
    r_pen = g("pen_d_5") / 2
    chk = {
        "one body": c.bRepBodies.count == 1,
        "bore open at axis": not solid(ax, ay, (z0 + z1) / 2),
        "bore open at r=pen": not solid(ax + r_pen - 0.05, ay, (z0 + z1) / 2),
        "wall at bore+0.3": solid(ax + bore_d / 2 + 0.3, ay, 31.0),
        "hex filled": solid(ax + 8.6, ay, 31.0),
        "holes open": all(not solid(ax, yf + 1.0, zs) for zs in SCREW_Z),
        "nut slots open": all(not solid(ax + 1.5, ay - NUT_R0 - t / 2, zs) for zs in SCREW_Z),
        "wall behind nut": all(solid(ax + 2.0, ay - NUT_R0 - t - 1.0, zs) for zs in SCREW_Z),
        "wall between slot and bore": all(solid(ax + 2.0, ay - (bore_d / 2 + 0.6), zs) for zs in SCREW_Z),
        "back of bore solid": solid(ax, ay + bore_d / 2 + 1.0, 31.0),
    }
    print("CHECKS", chk)
    col = adsk.core.ObjectCollection.create()
    for n in (NAME, "Brush dock", "Ender 5 carriage (reference)"):
        col.add(occ[n] if n in occ else new)
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    print("INTERFERENCE (mounted on the dock)", [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 3)) for r in ir])
    if not all(chk.values()) or ir.count:
        raise Exception("check failed")
    bb = new.boundingBox
    print("bbox (world)", [round(v * 10, 1) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)])
    print("pen axis (holder frame) x %.1f y %.1f; bore %.2f mm; wall behind nuts %.2f mm; screw length from the sleeve front to the pen %.2f mm"
          % (ax, ay, bore_d, R - NUT_R0 - t, R - r_pen))

    # export (in component space, same orientation as the brush cartridge STL)
    base = os.path.expanduser("~/workspace/automatic-painting-printer")
    em = design.exportManager
    o = em.createSTLExportOptions(body, os.path.join(base, "prints", STL))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    em.execute(o)
    # park it to the right of the brush set
    m2 = new.transform2
    tr = m2.translation
    tr.x += PARK_DX / 10
    m2.translation = tr
    new.transform2 = m2
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("exported", STL)
