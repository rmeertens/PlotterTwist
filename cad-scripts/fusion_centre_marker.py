import adsk.core, adsk.fusion, math, os

# Card line guide (v6: 30 mm wide band on the long centre line, outline 1 mm smaller in X and Y than v5)
# Card line guide (v5): a flat drawing guide that drops into the A5 card pocket of the card module, on top of the card
# (hold-down frame off). Draw the lines through the slots with a pencil / fine pen, then lift it out.
#   - long centre line Y 132.9 ("red line"): one slot along its full length (6 mm short of the card edges)
#   - fold line X 117.5 and middle of each half X 65 / X 170 ("blue lines"): slots front and back, stopping before the red slot
#   - 8 large cut-outs between the lines: lighter, and finger holes to lift it out
# In the model it is shown hovering PARK_DZ above the card pocket so it doesn't overlap the hold-down frame.
# Fixture coordinates (mm): origin = base plate front-left corner, X right, Y back, Z up from the glass.
vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEG = adsk.fusion.ExtentDirections.NegativeExtentDirection
NAME = "Card centre marker"
PARAMS = [("guide_slot_w", "1.2 mm", "Card line guide: width of the drawing slots on the cross lines (pencil / fine pen)"),
          ("guide_band_w", "30 mm", "Card line guide: width of the open band along the long centre line")]
T = 2.0             # plate thickness
CLR = 0.8           # clearance to the card pocket walls (outline 1 mm smaller than v5 in both directions)
END = 6.0           # slots stop this far from the card edges (plate stays one piece)
CROSS = 3.0         # blue slots stop this far from the red line
RIB = 8.0           # material either side of each line / along the border
PARK_DZ = 5.0       # cm: shown 50 mm above the pocket in the model


def run(context):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    for o in list(root.occurrences):
        if o.component.name == NAME:
            o.deleteMe()
    up = design.userParameters
    for n, e, cmt in PARAMS:
        p = up.itemByName(n)
        if p is None:
            up.add(n, vi(e), "mm", cmt)
        else:
            p.expression = e
    g = lambda n: up.itemByName(n).value * 10
    SW = g("guide_slot_w")
    BW = g("guide_band_w")
    px0, py0 = g("card_x"), g("card_y")
    px1, py1 = px0 + g("card_w") + 2 * g("card_clear"), py0 + g("card_h") + 2 * g("card_clear")
    cx0, cy0 = px0 + g("card_clear"), py0 + g("card_clear")
    cx1, cy1 = cx0 + g("card_w"), cy0 + g("card_h")
    z0 = g("mod_z") + g("base_t") - g("card_recess") + g("card_t")
    ox0, oy0, ox1, oy1 = px0 + CLR, py0 + CLR, px1 - CLR, py1 - CLR
    XL = (cx0 + g("card_w") / 4, (cx0 + cx1) / 2, cx0 + 3 * g("card_w") / 4)
    YL = (cy0 + cy1) / 2

    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    c = occ.component
    c.name = NAME
    pi = c.constructionPlanes.createInput()
    pi.setByOffset(c.xYConstructionPlane, vi("%.4f mm" % z0))
    pl = c.constructionPlanes.add(pi)
    pl.name = "Card top"
    pl.isLightBulbOn = False

    def P(s, x, y):
        p = s.modelToSketchSpace(adsk.core.Point3D.create(x / 10, y / 10, z0 / 10))
        p.z = 0
        return p

    def rect(s, x0, y0, x1, y1):
        s.sketchCurves.sketchLines.addTwoPointRectangle(P(s, x0, y0), P(s, x1, y1))

    def up_dir(s):
        n = s.xDirection.crossProduct(s.yDirection)
        return POS if n.z > 0 else NEG

    ef = c.features.extrudeFeatures

    def extrude(s, op, name, body=None):
        col = adsk.core.ObjectCollection.create()
        for p in s.profiles:
            col.add(p)
        inp = ef.createInput(col, op)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.2f mm" % T)), up_dir(s))
        if body is not None:
            inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = name
        s.isLightBulbOn = False
        return f

    s = c.sketches.add(pl); s.name = "Plate"
    rect(s, ox0, oy0, ox1, oy1)
    body = extrude(s, OPS.NewBodyFeatureOperation, "Plate").bodies.item(0)
    body.name = "Card line guide"

    s = c.sketches.add(pl); s.name = "Drawing slots"
    h = SW / 2
    hb = BW / 2
    rect(s, cx0 + END, YL - hb, cx1 - END, YL + hb)                  # wide band along the long centre line
    for lx in XL:                                                   # blue lines, front and back parts
        rect(s, lx - h, cy0 + END, lx + h, YL - hb - CROSS)
        rect(s, lx - h, YL + hb + CROSS, lx + h, cy1 - END)
    extrude(s, OPS.CutFeatureOperation, "Drawing slots", body)

    s = c.sketches.add(pl); s.name = "Cut-outs"
    xs = [ox0 + RIB] + [v for lx in XL for v in (lx - RIB, lx + RIB)] + [ox1 - RIB]
    ys = [(oy0 + RIB, YL - hb - RIB), (YL + hb + RIB, oy1 - RIB)]
    for i in range(0, len(xs), 2):
        for ya, yb in ys:
            rect(s, xs[i], ya, xs[i + 1], yb)
    extrude(s, OPS.CutFeatureOperation, "Cut-outs (light + finger holes)", body)
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    design.computeAll()

    # ================= checks (in place, on the card) =================
    body = c.bRepBodies.item(0)
    bb = body.boundingBox
    print("bodies", c.bRepBodies.count, "healthy", all(ft.healthState == 0 for ft in c.features),
          "bbox", [round(v * 10, 2) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)], "vol", round(body.volume, 2))
    zs = sorted(set(round(fc.boundingBox.minPoint.z * 10, 3) for fc in body.faces if abs(fc.boundingBox.maxPoint.z - fc.boundingBox.minPoint.z) < 1e-6))
    print("horizontal face heights (flat = only 2):", zs)
    print("fits in the pocket: outline x %.2f-%.2f (pocket %.2f-%.2f), y %.2f-%.2f (pocket %.2f-%.2f)" % (ox0, ox1, px0, px1, oy0, oy1, py0, py1))
    zm = (z0 + T / 2) / 10
    inside = adsk.fusion.PointContainment.PointInsidePointContainment
    solid = lambda x, y: body.pointContainment(adsk.core.Point3D.create(x / 10, y / 10, zm)) == inside
    red_open = [solid(cx0 + END + 0.5 + (cx1 - cx0 - 2 * END - 1) * k / 200, YL + dy) for k in range(201) for dy in (-hb + 0.3, 0, hb - 0.3)]
    print("band Y %.2f-%.2f (centre %.2f, %.0f mm wide) open: %s, solid just outside: %s/%s" % (YL - hb, YL + hb, YL, BW, not any(red_open), solid(cx0 + 30, YL - hb - 1), solid(cx0 + 30, YL + hb + 1)))
    for lx in XL:
        print("blue line X %.2f open front/back: %s/%s" % (lx, not solid(lx, cy0 + 30), not solid(lx, cy1 - 30)))
    col = adsk.core.ObjectCollection.create()
    for o in root.occurrences:
        if o.component.name in (NAME, "Card module"):
            col.add(o)
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    print("INTERFERENCE with card module", [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 3)) for r in ir])
    if c.bRepBodies.count != 1 or any(red_open):
        raise Exception("guide check failed")

    em = design.exportManager
    base = os.path.expanduser("~/workspace/automatic-painting-printer")
    o = em.createSTLExportOptions(body, os.path.join(base, "prints", "03b_card_line_guide.stl"))
    o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    em.execute(o)
    vp = app.activeViewport
    was = {}
    for oc in root.occurrences:
        was[oc.name] = oc.isLightBulbOn
        oc.isLightBulbOn = oc.component.name in (NAME, "Card module", "Base plate")
    for i in range(2):
        cam = vp.camera
        cam.isSmoothTransition = False
        cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
        cam.target = adsk.core.Point3D.create(11.75, 13.29, 0.6)
        cam.eye = adsk.core.Point3D.create(11.75, 13.29, 60)
        cam.upVector = adsk.core.Vector3D.create(0, 1, 0)
        vp.camera = cam
        vp.fit()
        vp.refresh()
        adsk.doEvents()
    vp.saveAsImageFile(os.path.join(base, "images", "card_line_guide_in_pocket.png"), 1600, 1100)
    # park it above the pocket so it doesn't overlap the hold-down frame in the model
    m = occ.transform2
    tr = m.translation
    tr.z += PARK_DZ
    m.translation = tr
    occ.transform2 = m
    for oc in root.occurrences:
        oc.isLightBulbOn = was.get(oc.name, True) if oc.component.name != NAME else True
    for i in range(2):
        cam = vp.camera
        cam.isSmoothTransition = False
        cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
        cam.target = adsk.core.Point3D.create(11.75, 13.29, 2.5)
        cam.eye = adsk.core.Point3D.create(19.75, -18.0, 30)
        cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
        vp.camera = cam
        vp.fit()
        vp.refresh()
        adsk.doEvents()
    vp.saveAsImageFile(os.path.join(base, "images", "card_line_guide_above_holder.png"), 1600, 1100)
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    app.activeDocument.save("Card line guide v6: 30 mm band on the long centre line, outline 1 mm smaller")
    em.execute(em.createFusionArchiveExportOptions(os.path.join(base, "fusion", "Acrylic card painting fixture.f3d")))
    em.execute(em.createSTEPExportOptions(os.path.join(base, "fusion", "Acrylic card painting fixture.step")))
    print("saved; band Y %.2f +- %.1f, blue lines X %s, slot width %.2f, outline %.2f x %.2f" % (YL, hb, [round(v, 2) for v in XL], SW, ox1 - ox0, oy1 - oy0))
