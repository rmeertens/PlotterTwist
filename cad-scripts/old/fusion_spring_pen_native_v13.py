import adsk.core, adsk.fusion, math, os

# Spring pen cartridge (straight) v13 - built natively in Fusion (replaces the STEP import of the CadQuery model).
# Frame (one print) + carriage (one print), 2 steel pins 3 x 50, one LM3UU per pin in a plain slip-fit pocket in the
# carriage (no crush ribs), held in by an M3 x 6 screw whose head overlaps the bearing's bottom end; springs 5.5 x 17.5 over the pins, pins held down by an M3 x 6 screw + washer each,
# pen clamped by 2 x M3 x 8 + captive nuts.
#
# Everything is driven by user parameters "sp_*" (heights, thicknesses, hole / pocket diameters, depths,
# interference, travel, ...). Change one in Modify > Change Parameters and the timeline rebuilds. The plan positions
# (pin spacing 25, outlines) are plain sketch geometry - edit the sketch to move them.
# Coordinates: the component space of the brush "Tool cartridge" = holder frame (x along the gantry, y = 0 at the
# carriage plate face, -y forward, z up from the carriage plate's bottom edge); pen axis x 0, y -28.5.
# Structure: "Spring pen cartridge (straight)" (placed like the Tool cartridge) > "Spring pen frame" (copy of the
# Tool cartridge, cut back to its plate), "Spring pen carriage", "Spring pen hardware (reference)" (STEP).
# Safe to re-run: deletes the previous "Spring pen cartridge (straight)" first.

vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEGD = adsk.fusion.ExtentDirections.NegativeExtentDirection
NAME = "Spring pen cartridge (straight)"
BASE = os.path.expanduser("~/workspace/automatic-painting-printer")
HW_STEP = os.path.join(BASE, "fusion", "spring_pen_cartridge.step")
PARK_DX = 160.0

# plan geometry (holder frame, mm)
AX, AY = 0.0, -28.5
ROD_X = 12.5
RET_X = 16.5
PF = -17.5                      # front face of the back plate (= -(bh_dock_t + bh_cart_t))
SPINE_Y, ARM_Y = -22.0, -36.0
ARM_X = (6.0, 22.0)
GUS_X = (19.0, 22.0)
BOLT_XZ = (-15.6, 16.0)
NOTCH_X = -6.5
CONE_TIPS = ((8.0, 25.0), (-2.0, 51.0))
CAR_X, YF, CAR_YB, WING_YF = 18.0, -40.0, -23.0, -34.5
BUMPS = ((6.6, 9.0), (16.2, 18.0))
BUMP_Y = (-34.0, -24.0)
NUT_X = (-3.375, 9.5)
CLAMP_DZ = (7.0, 19.0)
BS_OFF = 5.65                   # bearing screw: this far from the pin axis, 45 deg towards the pen and the front
OLD_PARAMS = ("sp_rib_w", "sp_rib_interf", "sp_lead_in", "sp_lead_in_l")

PARAMS = [  # name, expression, comment
    ("sp_z_bot", "bh_ledge_h", "spring pen: frame bottom (= bottom of the back plate)"),
    ("sp_shelf_t", "6 mm", "spring pen: shelf thickness (carriage rests on it)"),
    ("sp_shelf_hole", "3.15 mm", "spring pen: pin hole in the shelf (slip fit)"),
    ("sp_shelf_hole_depth", "4 mm", "spring pen: pin engagement in the shelf"),
    ("sp_poke_d", "1.5 mm", "spring pen: push-out hole under each pin"),
    ("sp_arm_t", "7 mm", "spring pen: top arm thickness"),
    ("sp_arm_hole", "3.2 mm", "spring pen: pin hole in the arm (slip fit)"),
    ("sp_ret_pilot", "2.5 mm", "spring pen: pin retaining screw M3 x 6, self-tap hole"),
    ("sp_ret_depth", "6 mm", "spring pen: depth of the retaining screw hole"),
    ("sp_pen_hole", "12 mm", "spring pen: pen hole in the shelf"),
    ("sp_cone_tip_clear", "2.4 mm", "spring pen: clearance for the dock cone tips in the spine front"),
    ("sp_bolt_pocket_d", "19 mm", "spring pen: pocket for the Ender carriage bolt head (13 + 2 x 3)"),
    ("sp_bear_od", "7 mm", "spring pen: LM3UU outer diameter"),
    ("sp_bear_l", "10 mm", "spring pen: LM3UU length (= seat length)"),
    ("sp_bear_pocket", "7.1 mm", "spring pen: bearing pocket (slip fit, bearing slides in from below)"),
    ("sp_head_recess", "3.2 mm", "spring pen: bearing sits this far above the carriage bottom (room for the screw head)"),
    ("sp_bs_cb", "6 mm", "spring pen: counterbore for the bearing screw head (M3 socket head 5.5)"),
    ("sp_bs_pilot", "2.5 mm", "spring pen: bearing screw M3 x 6, self-tap hole"),
    ("sp_bs_pilot_depth", "7 mm", "spring pen: depth of the bearing screw hole"),
    ("sp_floor", "8.8 mm", "spring pen: plastic between bearing top and spring pocket floor"),
    ("sp_pin_clear", "3.6 mm", "spring pen: pin hole through the carriage floor"),
    ("sp_spring_l", "17.5 mm", "spring pen: spring free length"),
    ("sp_spring_pocket_d", "6.2 mm", "spring pen: spring pocket diameter (spring 5.5 OD)"),
    ("sp_spring_pocket_depth", "8 mm", "spring pen: spring pocket depth"),
    ("sp_preload", "0.5 mm", "spring pen: spring preload at rest"),
    ("sp_travel", "6 mm", "spring pen: upward travel until the stop bumps hit the arms"),
    ("sp_clamp_hole", "3.4 mm", "spring pen: M3 clamp screw clearance hole"),
    ("sp_nut_w", "5.8 mm", "spring pen: M3 nut slot width (5.5 AF + 0.3)"),
    ("sp_pin_l", "50 mm", "spring pen: steel pin length (check only: must equal arm top - pin hole bottom)"),
    # derived heights
    ("sp_z_car0", "sp_z_bot + sp_shelf_t", "spring pen: carriage bottom (at rest)"),
    ("sp_z_seat", "sp_z_car0 + sp_head_recess", "spring pen: bearing bottom"),
    ("sp_z_pocket", "sp_z_seat + sp_bear_l + sp_floor", "spring pen: spring pocket floor"),
    ("sp_z_car1", "sp_z_pocket + sp_spring_pocket_depth", "spring pen: carriage top"),
    ("sp_z_arm", "sp_z_pocket + sp_spring_l - sp_preload", "spring pen: arm underside"),
    ("sp_z_arm_top", "sp_z_arm + sp_arm_t", "spring pen: arm top (= pin top)"),
    ("sp_bump_h", "sp_z_arm - sp_z_car1 - sp_travel", "spring pen: stop bump height"),
]


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    um = design.unitsManager
    up = design.userParameters

    for o in list(root.occurrences):
        if o.component.name.startswith(NAME):
            o.deleteMe()
    for n in OLD_PARAMS:
        p = up.itemByName(n)
        if p:
            p.deleteMe()
    for n, e, cm in PARAMS:
        p = up.itemByName(n)
        if p:
            p.expression = e
            p.comment = cm
        else:
            up.add(n, vi(e), "mm", cm)
    V = lambda expr: um.evaluateExpression(expr, "mm") * 10    # mm
    occ = {o.component.name: o for o in root.occurrences}
    tc = occ["Tool cartridge"]
    P3 = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
    IN = adsk.fusion.PointContainment.PointInsidePointContainment

    # ---------- assembly structure ----------
    parent = root.occurrences.addNewComponent(tc.transform2)
    pc = parent.component
    pc.name = NAME
    # hardware reference (from the CadQuery STEP; frame + carriage removed)
    n0 = pc.occurrences.count
    app.importManager.importToTarget(app.importManager.createSTEPImportOptions(HW_STEP), pc)
    hw = pc.occurrences.item(n0)
    hw.component.name = "Spring pen hardware (reference)"
    for ch in list(hw.component.occurrences):
        if ch.component.name.startswith(("Spring pen frame", "Spring pen carriage")):
            ch.deleteMe()
    fo = pc.occurrences.addNewComponentCopy(tc.component, adsk.core.Matrix3D.create())
    fc = fo.component
    fc.name = "Spring pen frame"
    fbody = fc.bRepBodies.item(0)
    fbody.name = "Spring pen frame"
    co = pc.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cc = co.component
    cc.name = "Spring pen carriage"

    # ---------- helpers ----------
    def plane(c, kind, expr, nm):
        base = {"xy": c.xYConstructionPlane, "xz": c.xZConstructionPlane, "yz": c.yZConstructionPlane}[kind]
        n = base.geometry.normal
        comp = {"xy": n.z, "xz": n.y, "yz": n.x}[kind]
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(base, vi(expr if comp > 0 else "-(%s)" % expr))
        pl = c.constructionPlanes.add(pi)
        pl.name = nm
        pl.isLightBulbOn = False
        return pl

    def sk(c, pl, nm):
        s = c.sketches.add(pl)
        s.name = nm
        return s

    def sp(s, x, y, z):
        q = s.modelToSketchSpace(P3(x, y, z))
        if abs(q.z) > 0.001:
            raise Exception("point off sketch plane " + s.name)
        return adsk.core.Point3D.create(q.x, q.y, 0)

    def circle(s, pt, expr):
        ci = s.sketchCurves.sketchCircles.addByCenterRadius(pt, V(expr) / 20)
        ci.centerSketchPoint.isFixed = True
        d = s.sketchDimensions.addDiameterDimension(ci, adsk.core.Point3D.create(pt.x + 0.5, pt.y + 0.5, 0))
        d.parameter.expression = expr
        return ci

    def rect(s, a, b):
        return s.sketchCurves.sketchLines.addTwoPointRectangle(a, b)

    def poly(s, pts):
        L = s.sketchCurves.sketchLines
        for i in range(len(pts)):
            L.addByTwoPoints(pts[i], pts[(i + 1) % len(pts)])

    def direc(s, axis, positive):
        n = s.xDirection.crossProduct(s.yDirection)
        along = {"x": n.x, "y": n.y, "z": n.z}[axis] > 0
        return (POSD if along else NEGD) if positive else (NEGD if along else POSD)

    def ext(c, body, s, op, expr, axis, positive, nm, profs=None):
        col = adsk.core.ObjectCollection.create()
        for p in (profs if profs is not None else s.profiles):
            col.add(p)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(col, op)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi(expr)), direc(s, axis, positive))
        if body is not None:
            inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = nm
        s.isLightBulbOn = False
        return f

    J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation

    # ================= FRAME =================
    pl = plane(fc, "xy", "-10 mm", "SP frame: below")
    s = sk(fc, pl, "SP frame: front of the plate")
    rect(s, sp(s, -60, -80, -10), sp(s, 60, PF, -10))
    ext(fc, fbody, s, C, "100 mm", "z", True, "SP frame: cut the brush cartridge back to its plate")

    pl_bot = plane(fc, "xy", "sp_z_bot", "SP frame: bottom")
    zb = V("sp_z_bot")
    s = sk(fc, pl_bot, "SP frame: spine")
    rect(s, sp(s, -24, SPINE_Y, zb), sp(s, 24, PF, zb))
    ext(fc, fbody, s, J, "bh_cart_h", "z", True, "SP frame: solid spine over the whole plate")

    pl_pf = plane(fc, "xz", "-(bh_dock_t + bh_cart_t)", "SP frame: plate front")
    s = sk(fc, pl_pf, "SP frame: notch fill + bolt pocket")
    rect(s, sp(s, -24, PF, zb), sp(s, NOTCH_X, PF, 29.0))
    bc = sp(s, BOLT_XZ[0], PF, BOLT_XZ[1])
    circle(s, bc, "sp_bolt_pocket_d")
    ra, rb = sp(s, -24, PF, zb), sp(s, NOTCH_X, PF, 29.0)
    inside = lambda q: min(ra.x, rb.x) < q.x < max(ra.x, rb.x) and min(ra.y, rb.y) < q.y < max(ra.y, rb.y)
    keep = [p for p in s.profiles if inside(p.areaProperties().centroid)
            and math.hypot(p.areaProperties().centroid.x - bc.x, p.areaProperties().centroid.y - bc.y) > 0.5]
    if len(keep) != 2:
        raise Exception("notch fill: expected 2 profiles, got %d" % len(keep))
    ext(fc, fbody, s, J, "bh_cart_t", "y", True, "SP frame: fill the plate notch (round pocket for the bolt head)", keep)

    s = sk(fc, pl_bot, "SP frame: shelf")
    rect(s, sp(s, -22, ARM_Y, zb), sp(s, 22, SPINE_Y, zb))
    ext(fc, fbody, s, J, "sp_shelf_t", "z", True, "SP frame: shelf")

    pl_arm = plane(fc, "xy", "sp_z_arm", "SP frame: arm underside")
    za = V("sp_z_arm")
    s = sk(fc, pl_arm, "SP frame: arms")
    rect(s, sp(s, ARM_X[0], ARM_Y, za), sp(s, ARM_X[1], SPINE_Y, za))
    rect(s, sp(s, -ARM_X[1], ARM_Y, za), sp(s, -ARM_X[0], SPINE_Y, za))
    ext(fc, fbody, s, J, "sp_arm_t", "z", True, "SP frame: arms")

    zc0 = V("sp_z_car0")
    for i, x0 in enumerate((GUS_X[0], -GUS_X[1])):
        pg = plane(fc, "yz", "%.3f mm" % x0, "SP frame: gusset plane %d" % (i + 1))
        s = sk(fc, pg, "SP frame: gussets %d" % (i + 1))
        poly(s, [sp(s, x0, SPINE_Y, za), sp(s, x0, ARM_Y, za), sp(s, x0, SPINE_Y, za - 14)])
        poly(s, [sp(s, x0, SPINE_Y, zc0), sp(s, x0, ARM_Y, zc0), sp(s, x0, SPINE_Y, zc0 + 14)])
        ext(fc, fbody, s, J, "%.3f mm" % (GUS_X[1] - GUS_X[0]), "x", True, "SP frame: gussets %d" % (i + 1))

    pl_shelf = plane(fc, "xy", "sp_z_car0", "SP frame: shelf top")
    s = sk(fc, pl_shelf, "SP frame: pin holes in the shelf")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zc0), "sp_shelf_hole")
    ext(fc, fbody, s, C, "sp_shelf_hole_depth", "z", False, "SP frame: pin holes in the shelf (blind)")
    s = sk(fc, pl_bot, "SP frame: push-out holes + pen hole")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zb), "sp_poke_d")
    circle(s, sp(s, AX, AY, zb), "sp_pen_hole")
    ext(fc, fbody, s, C, "sp_shelf_t", "z", True, "SP frame: push-out holes + pen hole")
    pl_top = plane(fc, "xy", "sp_z_arm_top", "SP frame: arm top")
    zt = V("sp_z_arm_top")
    s = sk(fc, pl_top, "SP frame: pin holes in the arms")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zt), "sp_arm_hole")
    ext(fc, fbody, s, C, "sp_arm_t", "z", False, "SP frame: pin holes through the arms")
    s = sk(fc, pl_top, "SP frame: retaining screw holes")
    for sx in (-1, 1):
        circle(s, sp(s, sx * RET_X, AY, zt), "sp_ret_pilot")
    ext(fc, fbody, s, C, "sp_ret_depth", "z", False, "SP frame: pin retaining screw holes M3 x 6 (self-tap)")
    s = sk(fc, pl_pf, "SP frame: dock cone tip clearance")
    for (x, z) in CONE_TIPS:
        circle(s, sp(s, x, PF, z), "sp_cone_tip_clear")
    ext(fc, fbody, s, C, "0.9 mm", "y", False, "SP frame: clearance for the dock cone tips")

    # ================= CARRIAGE =================
    pc0 = plane(cc, "xy", "sp_z_car0", "SP carriage: bottom")
    s = sk(cc, pc0, "SP carriage: outline")
    poly(s, [sp(s, x, y, zc0) for (x, y) in ((-CAR_X, CAR_YB), (CAR_X, CAR_YB), (CAR_X, WING_YF), (8.5, WING_YF), (8.5, YF),
                                             (-8.5, YF), (-8.5, WING_YF), (-CAR_X, WING_YF))])
    ext(cc, None, s, NB, "sp_z_car1 - sp_z_car0", "z", True, "SP carriage: body")
    cbody = cc.bRepBodies.item(0)
    cbody.name = "Spring pen carriage"
    pc1 = plane(cc, "xy", "sp_z_car1", "SP carriage: top")
    zc1 = V("sp_z_car1")
    s = sk(cc, pc1, "SP carriage: stop bumps")
    for (a, b) in BUMPS:
        for (x0, x1) in ((a, b), (-b, -a)):
            rect(s, sp(s, x0, BUMP_Y[0], zc1), sp(s, x1, BUMP_Y[1], zc1))
    ext(cc, cbody, s, J, "sp_bump_h", "z", True, "SP carriage: stop bumps")
    s = sk(cc, pc0, "SP carriage: pen bore")
    circle(s, sp(s, AX, AY, zc0), "pen_d_95 + pen_clear")
    ext(cc, cbody, s, C, "sp_z_car1 - sp_z_car0", "z", True, "SP carriage: pen bore")
    s = sk(cc, pc0, "SP carriage: bearing pockets")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zc0), "sp_bear_pocket")
    ext(cc, cbody, s, C, "sp_head_recess + sp_bear_l", "z", True, "SP carriage: LM3UU pockets (slip fit, from below)")
    d45 = BS_OFF / math.sqrt(2)
    BS = [(sx * (ROD_X - d45), AY - d45) for sx in (-1, 1)]
    s = sk(cc, pc0, "SP carriage: bearing screw counterbores")
    for (x, y) in BS:
        circle(s, sp(s, x, y, zc0), "sp_bs_cb")
    ext(cc, cbody, s, C, "sp_head_recess", "z", True, "SP carriage: counterbores for the bearing screw heads")
    pseat = plane(cc, "xy", "sp_z_seat", "SP carriage: bearing bottom")
    zs = V("sp_z_seat")
    s = sk(cc, pseat, "SP carriage: bearing screw holes")
    for (x, y) in BS:
        circle(s, sp(s, x, y, zs), "sp_bs_pilot")
    ext(cc, cbody, s, C, "sp_bs_pilot_depth", "z", True, "SP carriage: bearing retaining screw holes M3 x 6 (self-tap)")
    pfl = plane(cc, "xy", "sp_z_seat + sp_bear_l", "SP carriage: bearing top")
    zf = V("sp_z_seat + sp_bear_l")
    s = sk(cc, pfl, "SP carriage: pin holes through the floor")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zf), "sp_pin_clear")
    ext(cc, cbody, s, C, "sp_floor + sp_spring_pocket_depth", "z", True, "SP carriage: pin holes through the floor")
    s = sk(cc, pc1, "SP carriage: spring pockets")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zc1), "sp_spring_pocket_d")
    ext(cc, cbody, s, C, "sp_spring_pocket_depth", "z", False, "SP carriage: spring pockets")
    pfr = plane(cc, "xz", "%.3f mm" % YF, "SP carriage: front")
    s = sk(cc, pfr, "SP carriage: clamp screw holes")
    for dz in CLAMP_DZ:
        circle(s, sp(s, AX, YF, zc0 + dz), "sp_clamp_hole")
    ext(cc, cbody, s, C, "%.3f mm" % (AY - YF), "y", True, "SP carriage: M3 clamp screw holes")
    nut_t = 2.6
    for i, dz in enumerate(CLAMP_DZ):
        pn = plane(cc, "xy", "sp_z_car0 + %.1f mm - sp_nut_w / 2" % dz, "SP carriage: nut slot %d" % (i + 1))
        z = zc0 + dz - V("sp_nut_w") / 2
        s = sk(cc, pn, "SP carriage: nut slot %d" % (i + 1))
        rect(s, sp(s, NUT_X[0], AY - 6.2 - nut_t, z), sp(s, NUT_X[1], AY - 6.2, z))
        ext(cc, cbody, s, C, "sp_nut_w", "z", True, "SP carriage: M3 nut slot %d (from the right)" % (i + 1))

    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    design.computeAll()

    # ================= checks (mounted) =================
    fbody = fc.bRepBodies.item(0)
    cbody = cc.bRepBodies.item(0)
    fin = lambda x, y, z: fbody.pointContainment(P3(x, y, z)) == IN
    cin = lambda x, y, z: cbody.pointContainment(P3(x, y, z)) == IN
    zp, zcar1, zarm, ztop = V("sp_z_pocket"), V("sp_z_car1"), V("sp_z_arm"), V("sp_z_arm_top")
    chk = {
        "frame one body": fc.bRepBodies.count == 1,
        "carriage one body": cc.bRepBodies.count == 1,
        "pin length fits (arm top - hole bottom = sp_pin_l)": abs((ztop - (zc0 - V("sp_shelf_hole_depth"))) - V("sp_pin_l")) < 0.01,
        "spine solid behind the pen": fin(0, -20, 30) and fin(-20, -20, 50) and fin(20, -20, 8),
        "pin hole open in shelf / arm": not fin(ROD_X, AY, zc0 - 1) and not fin(-ROD_X, AY, zarm + 1),
        "shelf floor under pin": fin(ROD_X + 1.0, AY, zb + 1) and not fin(ROD_X, AY, zb + 1),
        "bolt pocket open": not fin(BOLT_XZ[0], -15.5, BOLT_XZ[1]),
        "notch filled": fin(-10, -15.5, 27) and fin(-20, -15.5, 5),
        "nothing outside the plate width": fbody.boundingBox.minPoint.x > -2.401 and fbody.boundingBox.maxPoint.x < 2.401,
        "pen bore open": not cin(AX, AY + 4.8, 25),
        "bearing pocket open, shoulder above": not cin(ROD_X + 3.45, AY, zs + 5) and cin(ROD_X + 3.45, AY, zs + V("sp_bear_l") + 0.5),
        "screw hole + counterbore open": all(not cin(x, y, zs + 3) and not cin(x + 2.8, y, zc0 + 1) for (x, y) in BS),
        "plastic round the screw hole": all(cin(x, y + 1.9, zs + 3) for (x, y) in BS),
        "spring floor solid": cin(ROD_X + 2.5, AY, zp - 0.5),
        "nut slots open": not cin(1.5, AY - 7.5, zc0 + 7) and not cin(1.5, AY - 7.5, zc0 + 19),
        "bumps": cin(7.8, -29, zcar1 + 1.5) and cin(-17, -29, zcar1 + 1.5),
    }
    print("CHECKS", chk)
    print("VOLUMES frame %.2f carriage %.2f mm3" % (fbody.volume * 1000, cbody.volume * 1000))
    col = adsk.core.ObjectCollection.create()
    kids = {o.component.name: o for o in parent.childOccurrences}
    col.add(kids["Spring pen frame"])
    col.add(kids["Spring pen carriage"])
    hwp = kids["Spring pen hardware (reference)"]
    for o in hwp.childOccurrences:
        col.add(o)
    col.add(occ["Brush dock"])
    col.add(occ["Ender 5 carriage (reference)"])
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    print("INTERFERENCE", [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 3)) for r in ir])
    # STEP of the two printed parts in holder-frame coordinates, for comparison with the CadQuery v12 model
    chk_dir = os.path.join(BASE, "fusion", "native_check")
    os.makedirs(chk_dir, exist_ok=True)
    em = design.exportManager
    for c, fn in ((fc, "frame.step"), (cc, "carriage.step")):
        em.execute(em.createSTEPExportOptions(os.path.join(chk_dir, fn), c))
    if not all(chk.values()):
        raise Exception("check failed: " + str([k for k, v in chk.items() if not v]))
    # park it next to the other pen cartridges (like the imported version was)
    m = parent.transform2
    t = m.translation
    t.x += PARK_DX / 10
    m.translation = t
    parent.transform2 = m
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("done; parked at +%.0f mm x" % PARK_DX)
