import adsk.core, adsk.fusion, os

# Long-pin swap spring pen (#19f one-piece frame + #18f carriage, v30b, 4 Dec 2026), built natively in Fusion.
# Same numbers as cad-scripts/spring_pen/spring_pen_cartridge.py ". out swap long".
#   Frame: a copy of the native "Spring pen swap frame, 2 hooks" (#19e: back plate, shelf, lower bridge + lower hook,
#   teardrop pen hole, label 15). Its arms, upper bridge, upper hook and all gussets are cut away; then the spine goes up
#   to z 77, new arms z 63-77 (3 x 70 mm pins), an arm bridge, the one-piece FRONT PLATE (y -45..-41.5) that carries the
#   upper dovetail hook at the stations' height (neck z 50-58), a full-width recess behind the carriage (it slides in
#   from the side), pin clamps at z 70 and screw access holes.
#   Carriage: new body, 2 LM3UU per pin (z 12-22 and 34-44) in one 7.5 bore, 45 deg cone, spring pocket from z 46,
#   pen hole 10.0 at y -26.5, clamps at z 16 / 39, bearing clamps at z 17 / 39.
#   v31 (#18g, 5 Dec 2026): the bearing clamps are M3 x 5 grub screws from the SIDE (nuts slide in from the front), so
#   the carriage is 43 wide (x +-21.5, was +-18).
# Assembly "Spring pen swap tool, long pins", parked PARK_DX to the right of the Tool cartridge.
# Holder frame: x along the gantry, y = 0 at the carriage plate face (-y forward), z up from the plate's bottom edge.

vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEGD = adsk.fusion.ExtentDirections.NegativeExtentDirection
J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation

BASE = os.path.expanduser("~/workspace/automatic-painting-printer")   # the repo folder: change if yours is elsewhere
NAME = "Spring pen swap tool, long pins"
SRC_ASM, SRC_FRAME = "Spring pen swap tool, 2 hooks", "Spring pen swap frame, 2 hooks"
FRAME_NAME = "Spring pen swap frame, long pins (one piece)"
CAR_NAME = "Spring pen carriage, long pins (side screws)"
CAR9_NAME = "Spring pen carriage, long pins (side screws, 9 mm pen)"   # spare, shown 60 mm to the right of the tool
CAR9_SHOW_DX = 60.0
CAR95_NAME = "Spring pen carriage, long pins (side screws, 9.5 mm pen)"   # spare, shown 60 mm to the left
CAR95_SHOW_DX = -60.0
HW_NAME = "Spring pen hardware, long pins (reference)"
HW_STEP = os.path.join(BASE, "fusion", "spring_pen_swap_tool_long_pins.step")
PARK_DX = 457.0   # 21 Dec 2026 layout (was 500)
EXPECT = {"frame_added": 10198.6, "carriage": 24953.92, "carriage9": 25564.22, "carriage95": 25259.50}
# mm3, from CadQuery v30b: carriage volume (labels: DejaVu there, Arial here); frame: volume added to the copied 2-hook
# frame (CadQuery 19f - 19e = 10153.0, + 45.6 because the Fusion back plate, so the spine above it, is 0.05 mm deeper)

AY, PAY, ROD_X = -28.5, -26.5, 12.5
FX, PLATE_REAR = 24.0, -13.5     # rear face of the copied Fusion back plate (CadQuery: -13.55)
SPINE_Y, ARM_Y, ARM_X = -22.0, -36.0, (7.0, 22.0)
Z_CAR0, Z_BR0, Z_BR1 = 12.0, 63.0, 77.0
RECESS_Y, PEN_CH_X = -19.5, 6.5
PIN_CLAMP_Z, CLR, ACCESS_D, ARM_HOLE = 70.0, 3.4, 6.5, 3.2
NUT_AC, SLOT_T, SLOT_W, PIN_NUT_R0 = 6.35, 3.0, 5.8, 2.9
UB_Y = (-41.5, -36.0)
PLATE_Y, PLATE_X_LOW, PLATE_X_TOP, PLATE_STEP_Z = (-45.0, -41.5), 8.5, 9.5, 48.5
PEN_SLOT_X = 3.25
HOOK_X, HOOK_Z, NECK_Y, HEAD_Y, DT = 9.0, (50.0, 58.0), -52.0, -56.0, 4.0
# carriage
YF, CAR_YB, CAR_X, Z_CAR1 = -40.0, -21.65, 21.5, 54.0
BUMPS, BUMP_Y, BUMP_H = ((7.2, 9.2), (16.2, 18.0)), (-34.0, -24.0), 3.0
PEN_HOLE = 10.0                  # v31b: also a 9.0 version (#18g 9 mm pen), same pen axis
BEAR_POCKET, BORE_TOP, CONE_H, PIN_CLR, Z_POCKET, POCKET_D = 7.5, 43.75, 1.75, 4.0, 46.0, 6.2
BEAR_SCREWS_Z, SIDE_NUT_X0 = (17.0, 39.0), 4.75   # nut slot from 1.0 mm outside the 7.5 bore
CLAMP_ZS, PEN_NUT_R0 = (16.0, 39.0), 6.3
LABEL, LABEL_H, LABEL_Z, LABEL_DEPTH = "10", 5.0, 27.5, 0.6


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
    occ = {o.component.name: o for o in root.occurrences}
    tc = occ["Tool cartridge"]
    src = [o for o in occ[SRC_ASM].childOccurrences if o.component.name == SRC_FRAME][0]

    parent = root.occurrences.addNewComponent(tc.transform2)
    pc = parent.component
    pc.name = NAME
    n0 = pc.occurrences.count
    app.importManager.importToTarget(app.importManager.createSTEPImportOptions(HW_STEP), pc)
    hw = pc.occurrences.item(n0)
    hw.component.name = HW_NAME
    for ch in list(hw.component.occurrences):
        if ch.component.name.startswith(("Spring pen frame", "Spring pen carriage")):
            ch.deleteMe()
    fo = pc.occurrences.addNewComponentCopy(src.component, adsk.core.Matrix3D.create())
    fc = fo.component
    fc.name = FRAME_NAME
    fbody = fc.bRepBodies.item(0)
    fbody.name = FRAME_NAME
    co = pc.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cc = co.component
    cc.name = CAR_NAME
    m9 = adsk.core.Matrix3D.create()
    m9.translation = adsk.core.Vector3D.create(CAR9_SHOW_DX / 10, 0, 0)
    co9 = pc.occurrences.addNewComponent(m9)
    cc9 = co9.component
    cc9.name = CAR9_NAME
    m95 = adsk.core.Matrix3D.create()
    m95.translation = adsk.core.Vector3D.create(CAR95_SHOW_DX / 10, 0, 0)
    co95 = pc.occurrences.addNewComponent(m95)
    cc95 = co95.component
    cc95.name = CAR95_NAME

    # ---------- helpers (sketch + extrude, all in holder coordinates) ----------
    def plane(c, kind, mm, nm):
        base = {"xy": c.xYConstructionPlane, "xz": c.xZConstructionPlane, "yz": c.yZConstructionPlane}[kind]
        n = base.geometry.normal
        comp = {"xy": n.z, "xz": n.y, "yz": n.x}[kind]
        pi = c.constructionPlanes.createInput()
        pi.setByOffset(base, vi("%.4f mm" % (mm if comp > 0 else -mm)))
        pl = c.constructionPlanes.add(pi)
        pl.name = nm
        pl.isLightBulbOn = False
        return pl

    def sk(c, kind, mm, nm):
        s = c.sketches.add(plane(c, kind, mm, nm + " plane"))
        s.name = nm
        return s

    def sp(s, x, y, z):
        q = s.modelToSketchSpace(P3(x, y, z))
        if abs(q.z) > 0.001:
            raise Exception("point off sketch plane " + s.name)
        return adsk.core.Point3D.create(q.x, q.y, 0)

    def direc(s, axis, positive):
        n = s.xDirection.crossProduct(s.yDirection)
        along = {"x": n.x, "y": n.y, "z": n.z}[axis] > 0
        return (POSD if along else NEGD) if positive else (NEGD if along else POSD)

    def ext(c, body, s, op, mm, axis, nm, prof=None):
        col = adsk.core.ObjectCollection.create()
        if prof is not None:
            col.add(prof)
        else:
            for p in s.profiles:
                col.add(p)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(col, op)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.4f mm" % mm)), direc(s, axis, True))
        if body is not None:
            inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = nm
        s.isLightBulbOn = False
        return f

    def box(c, body, op, nm, x0, x1, y0, y1, z0, z1):
        s = sk(c, "xy", z0, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, x0, y0, z0), sp(s, x1, y1, z0))
        return ext(c, body, s, op, z1 - z0, "z", nm)

    def zcyl(c, body, op, nm, x, y, d, z0, z1):
        s = sk(c, "xy", z0, nm)
        s.sketchCurves.sketchCircles.addByCenterRadius(sp(s, x, y, z0), d / 20)
        return ext(c, body, s, op, z1 - z0, "z", nm)

    def ycyl(c, body, op, nm, x, z, d, y0, y1):
        s = sk(c, "xz", y0, nm)
        s.sketchCurves.sketchCircles.addByCenterRadius(sp(s, x, y0, z), d / 20)
        return ext(c, body, s, op, y1 - y0, "y", nm)

    def xcyl(c, body, op, nm, y, z, d, x0, x1):
        s = sk(c, "yz", x0, nm)
        s.sketchCurves.sketchCircles.addByCenterRadius(sp(s, x0, y, z), d / 20)
        return ext(c, body, s, op, x1 - x0, "x", nm)

    def cone(c, body, nm, x, y, z0, d0, d1, h):
        # 45 deg shoulder: revolve the half section (x..x+r) about the vertical axis through (x, y)
        s = sk(c, "xz", y, nm)
        L = s.sketchCurves.sketchLines
        pts = [sp(s, x, y, z0), sp(s, x + d0 / 2, y, z0), sp(s, x + d1 / 2, y, z0 + h), sp(s, x, y, z0 + h)]
        for i in range(4):
            L.addByTwoPoints(pts[i], pts[(i + 1) % 4])
        ax = L.addByTwoPoints(sp(s, x, y, z0 - 1), sp(s, x, y, z0 + h + 1))
        ax.isConstruction = True
        rf = c.features.revolveFeatures
        inp = rf.createInput(s.profiles.item(0), ax, C)
        inp.setAngleExtent(False, vi("360 deg"))
        inp.participantBodies = [body]
        f = rf.add(inp)
        f.name = nm
        s.isLightBulbOn = False

    def label(c, body, y_face, z, txt, h, nm):
        s = sk(c, "xz", y_face, nm)
        a, b = sp(s, -8, y_face, z - h / 2 - 0.5), sp(s, 8, y_face, z + h / 2 + 0.5)
        ti = s.sketchTexts.createInput2(txt, h / 10)
        ti.setAsMultiLine(a, b, adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = "Arial"
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = s.sketchTexts.add(ti)
        zdir, z0, xdir = sp(s, 0, y_face, z + 1), sp(s, 0, y_face, z), sp(s, 1, y_face, z)
        if (zdir.y - z0.y) < 0:
            st.isVerticalFlip = not st.isVerticalFlip
        if (xdir.x - z0.x) < 0:
            st.isHorizontalFlip = not st.isHorizontalFlip
        ef = c.features.extrudeFeatures
        inp = ef.createInput(st, C)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.2f mm" % LABEL_DEPTH)), direc(s, "y", True))
        inp.participantBodies = [body]
        ef.add(inp).name = nm
        s.isLightBulbOn = False

    # ---------- frame: from the 2-hook frame ----------
    F = lambda *a: box(fc, fbody, *a)
    v_src = fbody.volume * 1000
    F(C, "LP: remove old arms, bridge, upper hook, upper gussets", -30, 30, -60, SPINE_Y, 35, 63)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 18.9, sx * 22.1))
        F(C, "LP: remove lower gusset %s" % ("left" if sx < 0 else "right"), x0, x1, -37, SPINE_Y, Z_CAR0, 27)
    F(J, "LP: spine up to z 77 (to the back plate's rear face)", -FX, FX, SPINE_Y, PLATE_REAR, 58.0, Z_BR1)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * ARM_X[0], sx * ARM_X[1]))
        F(J, "LP: arm %s (z 63-77)" % ("left" if sx < 0 else "right"), x0, x1, ARM_Y, SPINE_Y, Z_BR0, Z_BR1)
    F(J, "LP: arm bridge", -ARM_X[1], ARM_X[1], UB_Y[0], UB_Y[1], Z_BR0, Z_BR1)
    F(J, "LP: front plate, lower (+-8.5)", -PLATE_X_LOW, PLATE_X_LOW, PLATE_Y[0], PLATE_Y[1], 4.0, PLATE_STEP_Z)
    F(J, "LP: front plate, upper (+-9.5)", -PLATE_X_TOP, PLATE_X_TOP, PLATE_Y[0], PLATE_Y[1], PLATE_STEP_Z, Z_BR1)
    F(C, "LP: pen clamp screw head slot", -PEN_SLOT_X, PEN_SLOT_X, PLATE_Y[0] - 1, PLATE_Y[1] + 0.02, Z_CAR0, PLATE_STEP_Z)
    F(J, "LP: upper hook neck", -HOOK_X, HOOK_X, NECK_Y, PLATE_Y[0], HOOK_Z[0], HOOK_Z[1])
    s = sk(fc, "yz", -HOOK_X, "LP: upper hook dovetail head")
    pts = [sp(s, -HOOK_X, NECK_Y, HOOK_Z[0]), sp(s, -HOOK_X, HEAD_Y, HOOK_Z[0] - DT), sp(s, -HOOK_X, HEAD_Y, HOOK_Z[1] + DT),
           sp(s, -HOOK_X, NECK_Y, HOOK_Z[1])]
    for i in range(4):
        s.sketchCurves.sketchLines.addByTwoPoints(pts[i], pts[(i + 1) % 4])
    ext(fc, fbody, s, J, 2 * HOOK_X, "x", "LP: upper hook dovetail head")
    F(C, "LP: recess behind the carriage, full width (slides in from the side)", -30, 30, SPINE_Y - 1, RECESS_Y, Z_CAR0, Z_BR0)
    F(C, "LP: pen channel above the arms", -PEN_CH_X, PEN_CH_X, SPINE_Y - 1, RECESS_Y, Z_BR0 - 0.01, Z_BR1 + 1)
    for sx in (-1, 1):
        x, side = sx * ROD_X, ("left" if sx < 0 else "right")
        zcyl(fc, fbody, C, "LP: pin hole in the arm %s" % side, x, AY, ARM_HOLE, Z_BR0 - 0.01, Z_BR1 + 1)
        ycyl(fc, fbody, C, "LP: pin clamp screw %s (z 70)" % side, x, PIN_CLAMP_Z, CLR, ARM_Y - 1, AY)
        ycyl(fc, fbody, C, "LP: screw access hole %s (z 70)" % side, x, PIN_CLAMP_Z, ACCESS_D, UB_Y[0] - 0.01, UB_Y[1])
        x0, x1 = sorted((x - sx * (NUT_AC / 2 + 0.2), sx * (ARM_X[1] + 1)))
        F(C, "LP: pin clamp nut slot %s (from the outside)" % side, x0, x1, AY - PIN_NUT_R0 - SLOT_T, AY - PIN_NUT_R0,
          PIN_CLAMP_Z - SLOT_W / 2, PIN_CLAMP_Z + SLOT_W / 2)

    # ---------- carriage (10 mm pen hole, and the 9 mm version beside it) ----------
    def build_car(cc, name, pen_hole, lab):
        PEN_NUT_R0 = pen_hole / 2 + 1.3      # 1.3 mm of plastic between the pen bore and its nut slots
        cs = sk(cc, "xy", Z_CAR0, "LC: carriage block")
        cs.sketchCurves.sketchLines.addTwoPointRectangle(sp(cs, -CAR_X, YF, Z_CAR0), sp(cs, CAR_X, CAR_YB, Z_CAR0))
        cbody = ext(cc, None, cs, NB, Z_CAR1 - Z_CAR0, "z", "LC: carriage block").bodies.item(0)
        cbody.name = name
        B = lambda *a: box(cc, cbody, *a)
        for (a, b) in BUMPS:
            for (x0, x1) in ((a, b), (-b, -a)):
                B(J, "LC: stop bump %.1f..%.1f" % (x0, x1), x0, x1, BUMP_Y[0], BUMP_Y[1], Z_CAR1, Z_CAR1 + BUMP_H)
        zcyl(cc, cbody, C, "LC: pen hole %g" % pen_hole, 0, PAY, pen_hole, Z_CAR0 - 1, Z_CAR1 + 1)
        for sx in (-1, 1):
            x, side = sx * ROD_X, ("left" if sx < 0 else "right")
            zcyl(cc, cbody, C, "LC: bearing bore %s (2 x LM3UU)" % side, x, AY, BEAR_POCKET, Z_CAR0 - 1, BORE_TOP + 0.001)
            cone(cc, cbody, "LC: 45 deg shoulder %s" % side, x, AY, BORE_TOP, BEAR_POCKET, PIN_CLR, CONE_H)
            zcyl(cc, cbody, C, "LC: pin hole %s" % side, x, AY, PIN_CLR, BORE_TOP + CONE_H - 0.01, Z_CAR1 + 1)
            zcyl(cc, cbody, C, "LC: spring pocket %s" % side, x, AY, POCKET_D, Z_POCKET, Z_CAR1 + 1)
            for bz in BEAR_SCREWS_Z:
                xcyl(cc, cbody, C, "LC: bearing grub screw hole %s z %g (from the side)" % (side, bz), AY, bz, CLR, *sorted((x, sx * (CAR_X + 1))))
                n0 = x + sx * SIDE_NUT_X0
                x0, x1 = sorted((n0, n0 + sx * SLOT_T))
                B(C, "LC: bearing nut slot %s z %g (from the front)" % (side, bz), x0, x1, YF - 1, AY + NUT_AC / 2 + 0.2,
                  bz - SLOT_W / 2, bz + SLOT_W / 2)
        for zc in CLAMP_ZS:
            ycyl(cc, cbody, C, "LC: pen clamp screw z %g" % zc, 0, zc, CLR, YF - 1, PAY)
            z0, z1 = (Z_CAR0 - 1, zc + SLOT_W / 2) if zc < (Z_CAR0 + Z_CAR1) / 2 else (zc - SLOT_W / 2, Z_CAR1 + 1)
            B(C, "LC: pen nut slot z %g (%s)" % (zc, "from below" if zc < 30 else "from above"),
              -NUT_AC / 2 - 0.2, NUT_AC / 2 + 0.2, PAY - PEN_NUT_R0 - SLOT_T, PAY - PEN_NUT_R0, z0, z1)
        label(cc, cbody, YF, LABEL_Z, lab, LABEL_H, "LC: label " + lab)

        return cbody

    cbody = build_car(cc, CAR_NAME, PEN_HOLE, LABEL)
    cbody9 = build_car(cc9, CAR9_NAME, 9.0, "9")
    cbody95 = build_car(cc95, CAR95_NAME, 9.5, "9.5")

    # ---------- checks ----------
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    inside = lambda b, x, y, z: b.pointContainment(P3(x, y, z)) == IN
    vf, vc, vc9 = fbody.volume * 1000, cbody.volume * 1000, cbody9.volume * 1000
    vc95 = cbody95.volume * 1000
    bb = fbody.boundingBox
    chk = {
        "frame one body": fc.bRepBodies.count == 1,
        "carriage one body": cc.bRepBodies.count == 1,
        "frame: volume added vs CadQuery (+-15 mm3)": abs(vf - v_src - EXPECT["frame_added"]) < 15,
        "carriage volume vs CadQuery (+-15 mm3)": abs(vc - EXPECT["carriage"]) < 15,
        "frame top z 77": abs(bb.maxPoint.z * 10 - 77) < 0.01,
        "upper hook at z 50-58, y -56": inside(fbody, 0, -54, 54) and inside(fbody, 0, -48, 54) and not inside(fbody, 0, -54, 63),
        "lower hook kept": inside(fbody, 0, -50, 3.5),
        "no gussets (side insertion)": not inside(fbody, 20.5, -30, 15) and not inside(fbody, 20.5, -30, 45),
        "recess full width": not inside(fbody, 22, -21, 30) and inside(fbody, 22, -19, 30),
        "pin holes clear (arm, shelf)": not inside(fbody, 12.5, -28.5, 70) and not inside(fbody, 12.5, -28.5, 10),
        "pen slot in the plate": not inside(fbody, 0, -43, 30) and inside(fbody, 6, -43, 30),
        "carriage bores clear": not inside(cbody, 12.5, -28.5, 17) and not inside(cbody, -12.5, -28.5, 39)
                                and not inside(cbody, 12.5, -28.5, 50) and inside(cbody, 16.0, -28.5, 50),
        "carriage pen hole clear": not inside(cbody, 0, -26.5, 30),
        "9 mm carriage: one body, volume vs CadQuery (+-15 mm3)": cc9.bRepBodies.count == 1 and abs(vc9 - EXPECT["carriage9"]) < 15,
        "9 mm carriage: pen hole 9.0 (clear at r 4.4, plastic at r 4.6)": not inside(cbody9, 4.4, -26.5, 30) and inside(cbody9, 4.6, -26.5, 30)
            and not inside(cbody9, 0, -26.5 - 4.5 - 1.3 - 1.5, 14) and inside(cbody9, 0, -26.5 - 4.5 - 0.65, 14),
        "9.5 mm carriage: one body, volume vs CadQuery (+-15 mm3)": cc95.bRepBodies.count == 1 and abs(vc95 - EXPECT["carriage95"]) < 15,
        "9.5 mm carriage: pen hole 9.5 (clear at r 4.65, plastic at r 4.85)": not inside(cbody95, 4.65, -26.5, 30) and inside(cbody95, 4.85, -26.5, 30)
            and not inside(cbody95, 0, -26.5 - 4.75 - 1.3 - 1.5, 14) and inside(cbody95, 0, -26.5 - 4.75 - 0.65, 14),
        "carriage 43 wide, side screw holes + front nut slots": abs(cbody.boundingBox.maxPoint.x * 10 - 21.5) < 0.01
            and not inside(cbody, 21, -28.5, 17) and not inside(cbody, -21, -28.5, 39) and not inside(cbody, 18.75, -39.5, 17)
            and not inside(cbody, -18.75, -30, 39) and inside(cbody, 18.75, -24, 39) and inside(cbody, 21, -24, 39),
    }
    for k, v in chk.items():
        print(("OK   " if v else "FAIL ") + k)
    print("source frame %.2f -> frame %.2f mm3 (added %.2f, CadQuery %.2f), carriage %.2f (CadQuery %.2f)" % (v_src, vf, vf - v_src, EXPECT["frame_added"], vc, EXPECT["carriage"]))
    print("9 mm carriage %.2f (CadQuery %.2f)" % (vc9, EXPECT["carriage9"]))
    print("9.5 mm carriage %.2f (CadQuery %.2f)" % (vc95, EXPECT["carriage95"]))

    col = adsk.core.ObjectCollection.create()
    col.add(fo)
    col.add(co)
    for o in hw.childOccurrences:
        col.add(o)
    col.add(occ["Ender 5 carriage (reference)"])
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    print("INTERFERENCE", [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 3)) for r in ir])
    chk_dir = os.path.join(BASE, "fusion", "native_check")
    os.makedirs(chk_dir, exist_ok=True)
    em = design.exportManager
    for c, fn in ((fc, "frame_long.step"), (cc, "carriage_long.step"), (cc9, "carriage_long_9mm.step"), (cc95, "carriage_long_9.5mm.step")):
        em.execute(em.createSTEPExportOptions(os.path.join(chk_dir, fn), c))
    print("CHECKS", "all OK" if all(chk.values()) else "FAILED")
    if not all(chk.values()):
        raise Exception("check failed: " + str([k for k, v in chk.items() if not v]))
    m = parent.transform2
    tr = m.translation
    tr.x += PARK_DX / 10
    m.translation = tr
    parent.transform2 = m
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("done; parked at +%.0f mm x" % PARK_DX)
