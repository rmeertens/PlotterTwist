import adsk.core, adsk.fusion, math, os

# Tool swap – single-slot test version.
#   "Swap dock"   : replaces the Brush dock on the carriage. Same mounting (hex standoff sockets, M3 screws, bolt notch,
#                   wheel-bolt relief) but only 2 magnets and 2 small cones, on a 24 mm wide raised face (the rest of the
#                   front is recessed 3 mm so a 5-slot station's neighbouring tools are never touched).
#   "Swap tool"   : 24 mm wide tool. Back plate (2 magnets + 2 cone sockets) | hex sleeve that takes the existing plungers
#                   (brush 6 / 7 / 7.25 / 10.5 mm, pen 10 mm) | front plate with a T-hook.
#   "Swap rail (1 slot)": C-channel on the front frame extrusion. The hook enters through the gap, slides sideways
#                   (+X) under the lips to the end stop; when the head moves back the lips hold it and the magnets let go.
# Holder frame (as fusion_holder_v3.py): x along the gantry (0 = old nozzle x), y = 0 carriage plate face (-y forward),
# z up from the bottom edge of the carriage plate. The model shows the tool parked in the rail with the head docked.
vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
POS = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEG = adsk.fusion.ExtentDirections.NegativeExtentDirection
SK = []
EXT_Y = -60.5              # y of the face of the front top extrusion that faces the head (holder frame, mm)
EXT_TOP = 14.1           # z of the top face of that extrusion (holder frame, mm)
PARAMS = [
    ("sw_slide", "22 mm", "Tool swap: sideways slide from the gap into the rail"),
    ("sw_play", "1 mm", "Tool swap: play between the T-hook and the rail (each side)"),
    ("sw_cone_d", "7 mm", "Tool swap: locating cone base diameter"),
    ("sw_cone_h", "3.5 mm", "Tool swap: locating cone height"),
]
HOT = [(-7.0, 39.0), (7.0, 39.0)]
SHROUD_USED = [(-17.38, 49.26)]
HEAD_TR = (3.5, 51.5, 12.0)
MAGS = [(2.0, 12.0), (0.0, 54.0)]          # 12x3 magnets: clear of the bolt notch, counterbores and edges
CONES = [(5.5, 27.0), (0.0, 43.0)]
FACE_W = 24.0                              # raised dock face / tool width
RECESS = 3.0
TOOL_Z = (4.0, 62.0)
SY = -30.0                                 # sleeve axis (1.5 mm further forward than the brush cartridge so the
                                           # plunger collar clears the taller back plate)
SLEEVE_Z = (18.0, 58.0)
FP_Y = (-45.0, -40.5)                      # tool front plate
NECK = (-49.0, -45.0, 34.0, 44.0)          # y0, y1, z0, z1
HEAD = (-53.0, -49.0, 26.0, 52.0)
HOOK_W = 18.0
NAMES = ("Swap dock", "Swap tool", "Swap rail (1 slot)")


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    for o in list(root.occurrences):
        if o.component.name in NAMES:
            o.deleteMe()
    up = design.userParameters
    for n, e, c in PARAMS:
        p = up.itemByName(n)
        if p is None:
            up.add(n, vi(e), "mm", c)
        else:
            p.expression = e
            p.comment = c
    V = {p.name: p.value * 10.0 for p in up if p.unit != "deg"}
    num = lambda e: float(eval(e.replace(" mm", ""), {}, V))
    DT, CT = V["bh_dock_t"], V["bh_cart_t"]
    yb, yf = -DT, -DT - CT
    PL = V["sw_play"]

    class Part:
        def __init__(self, name):
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ.component.name = name
            self.occ, self.c, self.body = occ, occ.component, None

        def plane(self, base, mm, name):
            pi = self.c.constructionPlanes.createInput()
            pi.setByOffset(base, vi("%.4f mm" % mm))
            pl = self.c.constructionPlanes.add(pi)
            pl.name = name
            pl.isLightBulbOn = False
            return pl

        def xz(self, y, name):
            n = self.c.xZConstructionPlane.geometry.normal
            return self.plane(self.c.xZConstructionPlane, y if n.y > 0 else -y, name)

        def xy(self, z, name):
            return self.plane(self.c.xYConstructionPlane, z, name)

        def yz(self, x, name):
            n = self.c.yZConstructionPlane.geometry.normal
            return self.plane(self.c.yZConstructionPlane, x if n.x > 0 else -x, name)

        def sk(self, pl, name):
            s = self.c.sketches.add(pl)
            s.name = name
            return s

    def sp(s, x, y, z):
        p = s.modelToSketchSpace(adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0))
        if abs(p.z) > 0.01:
            raise Exception("point off sketch " + s.name)
        p.z = 0
        return p

    def circle(s, pt, d_expr):
        p = sp(s, *pt)
        c = s.sketchCurves.sketchCircles.addByCenterRadius(p, num(d_expr) / 20.0)
        try:
            dd = s.sketchDimensions.addDiameterDimension(c, adsk.core.Point3D.create(p.x + 0.6, p.y + 0.6, 0))
            dd.parameter.expression = d_expr
        except Exception:
            SK.append(s.name)
        return c

    def rect(s, a, b):
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, *a), sp(s, *b))

    def hexagon(s, pt, af_expr):
        p = sp(s, *pt)
        cp = s.sketchPoints.add(p)
        q = s.modelToSketchSpace(adsk.core.Point3D.create(pt[0] / 10.0 + 1, pt[1] / 10.0, pt[2] / 10.0))
        s.sketchCurves.sketchLines.addScribedPolygon(cp, 6, math.atan2(q.y - p.y, q.x - p.x), num(af_expr) / 20.0, False)

    def toward(s, axis, negative):
        n = s.xDirection.crossProduct(s.yDirection)
        along = {"x": n.x, "y": n.y, "z": n.z}[axis] > 0
        if negative:
            return NEG if along else POS
        return POS if along else NEG

    def ext(part, s, op, dist, direction, name, taper=None, pick=None):
        col = adsk.core.ObjectCollection.create()
        profs = [p for p in s.profiles]
        if pick:
            profs = pick(profs)
        for p in profs:
            col.add(p)
        ef = part.c.features.extrudeFeatures
        inp = ef.createInput(col, op)
        de = adsk.fusion.DistanceExtentDefinition.create(vi(dist))
        if taper:
            inp.setOneSideExtent(de, direction, vi(taper))
        else:
            inp.setOneSideExtent(de, direction)
        if op != OPS.NewBodyFeatureOperation:
            inp.participantBodies = [part.body]
        f = ef.add(inp)
        f.name = name
        if op == OPS.NewBodyFeatureOperation:
            part.body = f.bodies.item(0)
        s.isLightBulbOn = False
        return f

    mm = lambda v: "%.4f mm" % v
    smallest = lambda ps: [min(ps, key=lambda p: p.areaProperties().area)]

    # ================= SWAP DOCK =================
    dk = Part("Swap dock")
    back = dk.xz(0, "Dock back")
    front = dk.xz(yb, "Dock front")
    L, Rr, NR, NH = V["bh_dock_left"], V["bh_dock_right"], V["bh_notch_right"], V["bh_notch_h"]
    s = dk.sk(back, "Dock plate")
    rect(s, (-L, 0, 0), (Rr, 0, V["bh_dock_h"]))
    ext(dk, s, OPS.NewBodyFeatureOperation, "bh_dock_t", toward(s, "y", True), "Dock plate")
    dk.body.name = "Swap dock"
    s = dk.sk(back, "Bottom bolt notch")
    rect(s, (-L - 1, 0, -1), (-NR, 0, NH))
    ext(dk, s, OPS.CutFeatureOperation, "bh_dock_t", toward(s, "y", True), "Notch for bottom bolt + nut")
    s = dk.sk(front, "Recess either side of the face")
    rect(s, (-L - 1, yb, -1), (-FACE_W / 2, yb, V["bh_dock_h"] + 1))
    rect(s, (FACE_W / 2, yb, -1), (Rr + 1, yb, V["bh_dock_h"] + 1))
    ext(dk, s, OPS.CutFeatureOperation, mm(RECESS), toward(s, "y", False), "Recess (only the 24 mm face touches a tool)")
    s = dk.sk(front, "Locating cones")
    for x, z in CONES:
        circle(s, (x, yb, z), "sw_cone_d")
    ext(dk, s, OPS.JoinFeatureOperation, "sw_cone_h", toward(s, "y", True), "Locating cones", taper="-40 deg")
    s = dk.sk(back, "Standoff sockets")
    for x, z in HOT:
        hexagon(s, (x, 0, z), "bh_sock_af")
    ext(dk, s, OPS.CutFeatureOperation, "bh_sock_depth", toward(s, "y", True), "Hex sockets for carriage standoffs")
    s = dk.sk(back, "Bolt head relief")
    circle(s, (HEAD_TR[0], 0, HEAD_TR[1]), "%s mm" % HEAD_TR[2])
    ext(dk, s, OPS.CutFeatureOperation, "bh_relief_depth", toward(s, "y", True), "Top-right wheel bolt relief")
    s = dk.sk(front, "Screw holes")
    for x, z in HOT + SHROUD_USED:
        circle(s, (x, yb, z), "bh_screw_d")
    ext(dk, s, OPS.CutFeatureOperation, "bh_dock_t", toward(s, "y", False), "M3 holes")
    s = dk.sk(front, "Counterbores standoffs")
    for x, z in HOT:
        circle(s, (x, yb, z), "bh_head_d")
    ext(dk, s, OPS.CutFeatureOperation, "bh_head_depth", toward(s, "y", False), "Counterbores (standoff screws)")
    s = dk.sk(dk.xz(yb + RECESS, "Recessed front"), "Counterbore plate screw")
    for x, z in SHROUD_USED:
        circle(s, (x, yb + RECESS, z), "bh_head_d")
    ext(dk, s, OPS.CutFeatureOperation, mm(DT - RECESS - 7.5), toward(s, "y", False), "Counterbore (plate screw)")
    s = dk.sk(front, "Dock magnets")
    for x, z in MAGS:
        circle(s, (x, yb, z), "bh_mag_d")
    ext(dk, s, OPS.CutFeatureOperation, "bh_mag_t", toward(s, "y", False), "Dock magnet pockets (2)")

    # ================= SWAP TOOL =================
    tl = Part("Swap tool")
    cb = tl.xz(yb, "Tool back")
    s = tl.sk(cb, "Back plate")
    rect(s, (-FACE_W / 2, yb, TOOL_Z[0]), (FACE_W / 2, yb, TOOL_Z[1]))
    ext(tl, s, OPS.NewBodyFeatureOperation, "bh_cart_t", toward(s, "y", True), "Back plate")
    tl.body.name = "Swap tool"
    s = tl.sk(cb, "Bolt notch")
    rect(s, (-FACE_W / 2 - 1, yb, TOOL_Z[0] - 1), (-NR, yb, NH))
    ext(tl, s, OPS.CutFeatureOperation, "bh_cart_t", toward(s, "y", True), "Notch for bottom bolt + nut")
    sb = tl.xy(SLEEVE_Z[0], "Sleeve bottom")
    s = tl.sk(sb, "Sleeve")
    circle(s, (0, SY, SLEEVE_Z[0]), "bh_sleeve_od")
    rect(s, (-6, SY, SLEEVE_Z[0]), (6, yf + 0.5, SLEEVE_Z[0]))
    rect(s, (-FACE_W / 2, FP_Y[0], SLEEVE_Z[0]), (FACE_W / 2, FP_Y[1], SLEEVE_Z[0]))
    ext(tl, s, OPS.JoinFeatureOperation, mm(SLEEVE_Z[1] - SLEEVE_Z[0]), POS, "Sleeve + ribs + front plate")
    s = tl.sk(sb, "Hex bore")
    hexagon(s, (0, SY, SLEEVE_Z[0]), "bh_hex_af + bh_hex_clear")
    ext(tl, s, OPS.CutFeatureOperation, mm(SLEEVE_Z[1] - SLEEVE_Z[0]), POS, "Hex bore (takes the existing plungers)", pick=smallest)
    hl = tl.yz(-HOOK_W / 2, "Hook left side")
    s = tl.sk(hl, "T-hook")
    rect(s, (-HOOK_W / 2, NECK[0], NECK[2]), (-HOOK_W / 2, NECK[1] + 0.5, NECK[3]))
    rect(s, (-HOOK_W / 2, HEAD[0], HEAD[2]), (-HOOK_W / 2, HEAD[1] + 0.01, HEAD[3]))
    ext(tl, s, OPS.JoinFeatureOperation, mm(HOOK_W), toward(s, "x", False), "T-hook")
    s = tl.sk(cb, "Cone sockets")
    for x, z in CONES:
        circle(s, (x, yb, z), "sw_cone_d + 0.6 mm")
    ext(tl, s, OPS.CutFeatureOperation, "sw_cone_h + 0.4 mm", toward(s, "y", True), "Cone sockets", taper="-40 deg")
    s = tl.sk(cb, "Tool magnets")
    for x, z in MAGS:
        circle(s, (x, yb, z), "bh_mag_d")
    ext(tl, s, OPS.CutFeatureOperation, "bh_mag_t", toward(s, "y", True), "Tool magnet pockets (2)")

    # ================= SWAP RAIL (1 slot) =================
    rl = Part("Swap rail (1 slot)")
    S = V["sw_slide"]
    XA, XB = -S - HOOK_W / 2 - 8, HOOK_W / 2 + 6          # rail extent in X (parked hook at x 0)
    cy0, cy1 = HEAD[0] - PL, HEAD[1] + PL                  # cavity in y
    cz0, cz1 = HEAD[2] - PL, HEAD[3] + PL                  # cavity in z
    ly0, ly1 = cy1, NECK[1] - PL                           # lips in y
    oz0, oz1 = NECK[2] - PL, NECK[3] + PL                  # opening between the lips
    W = 4.0
    pr = rl.yz(XA, "Rail start")
    s = rl.sk(pr, "Rail section")
    rect(s, (XA, cy0 - W, cz0 - W), (XA, cy0, cz1 + W))                 # back wall
    rect(s, (XA, cy0, cz0 - W), (XA, ly1, cz0))                          # floor
    rect(s, (XA, cy0, cz1), (XA, ly1, cz1 + W))                          # roof
    ext(rl, s, OPS.NewBodyFeatureOperation, mm(XB - XA), toward(s, "x", False), "Channel")
    rl.body.name = "Swap rail (1 slot)"
    lip0 = -HOOK_W / 2 - 4                                               # lips start here; left of it is the entry gap
    pl2 = rl.yz(lip0, "Lips start")
    s = rl.sk(pl2, "Lips")
    rect(s, (lip0, ly0, cz0), (lip0, ly1, oz0))
    rect(s, (lip0, ly0, oz1), (lip0, ly1, cz1))
    ext(rl, s, OPS.JoinFeatureOperation, mm(XB - lip0), toward(s, "x", False), "Lips (hold the hook)")
    ps = rl.yz(HOOK_W / 2 + PL, "End stop")
    s = rl.sk(ps, "End stop")
    rect(s, (HOOK_W / 2 + PL, cy0, cz0), (HOOK_W / 2 + PL, ly1, cz1))
    ext(rl, s, OPS.JoinFeatureOperation, mm(XB - HOOK_W / 2 - PL), toward(s, "x", False), "End stop")
    # base block: sits on top of the front extrusion and carries the channel; 2 x M5 into the top T-slot,
    # slotted front/back (+-5 mm) so the rail can be moved towards / away from the head
    yo = EXT_Y - 20.0                                                   # outer face of the extrusion
    s = rl.sk(rl.xy(EXT_TOP, "Extrusion top"), "Base block")
    rect(s, (XA, yo + 1, EXT_TOP), (XB, ly1, EXT_TOP))
    ext(rl, s, OPS.JoinFeatureOperation, mm(cz0 - EXT_TOP), toward(s, "z", False), "Base block (on the extrusion)")
    s = rl.sk(rl.xy(EXT_TOP, "Extrusion top 2"), "M5 slots")
    for x in (XA + 9, XB - 9):
        rect(s, (x - 2.75, EXT_Y - 10 - 5, EXT_TOP), (x + 2.75, EXT_Y - 10 + 5, EXT_TOP))
    ext(rl, s, OPS.CutFeatureOperation, mm(cz0 - EXT_TOP), toward(s, "z", False), "M5 slots (+-5 mm)")
    s = rl.sk(rl.xy(cz0, "Floor top"), "Counterbores")
    for x in (XA + 9, XB - 9):
        rect(s, (x - 5, EXT_Y - 10 - 5 - 2.25, cz0), (x + 5, EXT_Y - 10 + 5 + 2.25, cz0))
    ext(rl, s, OPS.CutFeatureOperation, mm(max(cz0 - EXT_TOP - 5.0, 1.0)), toward(s, "z", True), "Counterbores for M5 heads")
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()

    # ================= placement: head on jar 1 like the brush holder; tool docked and parked in the rail =================
    jx, jy = num("jar_x0"), num("jar_y")
    SYb = -(V["bh_dock_t"] + V["bh_cart_t"]) - V["bh_sleeve_od"] / 2 + 1.5
    place = (jx, jy - SYb, num("mod_z + base_t + jar_h") + 5 + V["bh_stickout"])
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(place[0] / 10, place[1] / 10, place[2] / 10)
    for o in root.occurrences:
        if o.component.name in NAMES:
            o.transform2 = m
    design.computeAll()
    occ = {o.component.name: o for o in root.occurrences}
    col = adsk.core.ObjectCollection.create()
    for n in NAMES + ("Ender 5 carriage (reference)",):
        if n in occ:
            col.add(occ[n])
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    print("INTERFERENCE", [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 3)) for r in ir])
    for n in NAMES:
        c = occ[n].component
        b = c.bRepBodies.item(0).boundingBox
        print(n, "bodies", c.bRepBodies.count, "healthy", all(f.healthState == 0 for f in c.features),
              [round(v * 10, 1) for v in (b.minPoint.x, b.minPoint.y, b.minPoint.z, b.maxPoint.x, b.maxPoint.y, b.maxPoint.z)])
    print("SKIPPED", SK)
    # check the swap moves: tool slid out to the gap (x - slide) and head moved back must not hit the rail
    def moved(dx_mm, dy_mm, names):
        for n in names:
            mm_ = occ[n].transform2
            tr = mm_.translation
            tr.x += dx_mm / 10
            tr.y += dy_mm / 10
            mm_.translation = tr
            occ[n].transform2 = mm_
    c2 = adsk.core.ObjectCollection.create()
    for n in ("Swap tool", "Swap rail (1 slot)"):
        c2.add(occ[n])
    for label, dx, dy in (("hook at the gap (slid out)", -S, 0), ("hook at the gap, moved back 30 mm", -S, 30)):
        moved(dx, dy, ["Swap tool"])
        ir2 = design.analyzeInterference(design.createInterferenceInput(c2))
        print("CHECK", label, [round(r.interferenceBody.volume * 1000, 3) for r in ir2])
        moved(-dx, -dy, ["Swap tool"])
    moved(240, 0, NAMES)                        # show the swap set 240 mm to the right of the brush set
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
