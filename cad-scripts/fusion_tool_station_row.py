import adsk.core, adsk.fusion, math, os, json

# Tool stations for the one-hook swap frame #19c, built natively in Fusion (same numbers as tool_station_row.py):
#   "Tool station row, 3 ports" (#22): identical ports at nozzle X 47 / 121 / 195 (74 mm apart, centred in the 220 mm
#   X travel), and "Tool station, 1 port" (#20d). Both have a tongue under the base for the top slot of the front 2020
#   extrusion; and "Tool station row, 4 ports" (#22b): alternating slide directions (1 ->, <- 2, 3 ->, <- 4) so the pairs
#   sit 50 mm apart, ports at X 24 / 74 / 146 / 196, windows at 2 / 96 / 124 / 218, 2 mm between tools.
#   Shown in the assembly "Tool stations (row of 3, 1 port, row of 4)", parked PARK_DX to the right, with copies of the
#   1-hook swap tool parked in every port, and an interference check.

vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
NEGD = adsk.fusion.ExtentDirections.NegativeExtentDirection
J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation

NAME = "Tool stations (row of 3, 1 port, row of 4)"      # v6: also "Tool station row, 4 ports v6" (#22d)
TOOL_ASM = "Spring pen swap tool, 2 hooks"                # the tool parts are copied from here (#19d, 2 hooks)
TOOL_PARTS = ("Spring pen swap frame, 2 hooks", "Spring pen carriage 10 mm hole (swap tool, 2 hooks)", "Spring pen hardware swap tool, 2 hooks (reference)")
PARK_DX = 685.0   # 21 Dec 2026 layout (was 700)
ROW_NAME, ONE_NAME, ROW4_NAME = "Tool station row, 3 ports", "Tool station, 1 port", "Tool station row, 4 ports"

# hook / pocket (holder frame: x = nozzle X when parked, y = 0 at the carriage plate face, -y forward, z up)
HOOK_X = (-9.0, 9.0); HOOK_Z = (50.0, 58.0); HOOK_NECK_Y, HOOK_HEAD_Y, HOOK_DT = -52.0, -56.0, 4.0
# v5: slide path with small clearance + a SEAT at the end of the slide (hook outline + 0.25, 0.8 mm lower) that the
# tool drops into when the head lets go: held to +-0.25 mm, can't creep back along the slide (see tool_station_row.py)
PD, PU, PY = 0.4, 1.0, 0.3   # slide path clearance below / above / front-behind
PLT, DROP = 0.25, 0.8        # seat clearance, seat drop
PL = PY
WPL = 1.5                    # windows keep 1.5 mm
def offset_poly(pts, d):
    """mitre offset of a simple polygon outwards by d (a number, or one value per edge: edge i = pts[i] -> pts[i+1])"""
    d = list(d) if isinstance(d, (list, tuple)) else [d] * len(pts)
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2
    sgn = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        nx, ny = sgn * (y1 - y0) / L, -sgn * (x1 - x0) / L      # outward normal
        lines.append(((x0 + nx * d[i], y0 + ny * d[i]), (x1 - x0, y1 - y0)))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        den = d1[0] * d2[1] - d1[1] * d2[0]
        t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
        out.append((p1[0] + d1[0] * t, p1[1] + d1[1] * t))
    return out
def seat_offsets():
    # neck bottom gets PLT * sqrt 2, the 45 deg slope PLT: dropping, the tool lands on the neck AND the lower slope at the
    # same time, so the slope pushes it forward against the seat front (located in y too)
    return [PLT * 2 ** 0.5, PLT, PLT, PLT, PLT, PLT]
def hook_outline(hz, y_back):
    return [(y_back, hz[0]), (HOOK_NECK_Y, hz[0]), (HOOK_HEAD_Y, hz[0] - HOOK_DT), (HOOK_HEAD_Y, hz[1] + HOOK_DT), (HOOK_NECK_Y, hz[1]), (y_back, hz[1])]
SLIDE = 22.0
HOOK2_Z = (-0.5, 7.5)                                  # v3: lower hook of frame #19d (head z -4.5 .. 11.5)
ST_Y0 = -46.0                                          # back face (tool side); the tools' fronts are at >= -44.4

SLIDE = 22.0
HOOK2_Z = (-0.5, 7.5)        # v3: lower hook of #19d
ST_Y0 = -46.0
LIP_Y, CAV_Y = HOOK_NECK_Y + PL, HOOK_HEAD_Y - PL
ST_Y1 = -60.5
ST_Z = (39.5, 68.5)
WZ = (HOOK_Z[0] - HOOK_DT - WPL, HOOK_Z[1] + HOOK_DT + WPL)
LOW_Y1 = -60.0                                           # lower block front (extrusion inner face -60.5)
LOW_Z0 = -10.5
F = 2.0
EXT_Y, EXT_TOP, EXT_DEPTH = -60.5, 14.1, 20.0
BASE_T = 14.5                # v4: M5 x 20 socket head + hex nut in the slot channel: bolt ends 5.5 below the extrusion top
BOLT_Y = EXT_Y - EXT_DEPTH / 2
KEY_W, KEY_H = 5.6, 1.5
WEB_Y = (-64.0, ST_Y0)
X_MIN, X_MAX, GAP, W_TOOL = 0.0, 220.0, 4.0, 48.0
PITCH = W_TOOL + GAP + SLIDE
N = int((X_MAX - X_MIN - SLIDE) // PITCH) + 1
X0 = X_MIN + SLIDE + (X_MAX - X_MIN - SLIDE - (N - 1) * PITCH) / 2
ROW_X = [round(X0 + i * PITCH, 1) for i in range(N)]
ONE_X = [ROW_X[-1] + 160.0]            # the 1-port station is shown beside the row
DIRS4, GAP4, GAP4_PAIR = [1, -1, 1, -1], 2.0, 9.5     # v5: 9.5 mm between the tools of a pair (magnets), 262 mm long, two halves
def _pitch(si, sj):
    return W_TOOL + (GAP4 + SLIDE if (si < 0 or sj > 0) else GAP4_PAIR)
_x = [0.0]
for _i in range(1, 4):
    _x.append(_x[-1] + _pitch(DIRS4[_i - 1], DIRS4[_i]))
_lo = min(min(x, x - d * SLIDE) for x, d in zip(_x, DIRS4)); _hi = max(max(x, x - d * SLIDE) for x, d in zip(_x, DIRS4))
ROW4_X_PRINTER = [round(x + (X_MIN + X_MAX) / 2 - (_lo + _hi) / 2, 2) for x in _x]     # nozzle X: 16.5 / 74 / 146 / 203.5
ROW4_SHOW = 400.0                        # shown this far right of the others in the assembly
ROW4_X = [x + ROW4_SHOW for x in ROW4_X_PRINTER]
# v6 (#22d): turned round (1 <-, 2 ->, 3 <-, 4 ->): the windows of 1+2 and of 3+4 share the space between those ports, 2+3
# sit back to back 9.5 mm apart, 6 mm where a tool slides past its neighbour, so everything is inside X 0..220
DIRS6, GAP6, GAP6_PAIR = [-1, 1, -1, 1], 6.0, 9.5
def _pitch6(si, sj):
    return W_TOOL + (GAP6 + SLIDE if (si < 0 or sj > 0) else GAP6_PAIR)
_x = [0.0]
for _i in range(1, 4):
    _x.append(_x[-1] + _pitch6(DIRS6[_i - 1], DIRS6[_i]))
_lo = min(min(x, x - d * SLIDE) for x, d in zip(_x, DIRS6)); _hi = max(max(x, x - d * SLIDE) for x, d in zip(_x, DIRS6))
ROW6_X_PRINTER = [round(x + (X_MIN + X_MAX) / 2 - (_lo + _hi) / 2, 2) for x in _x]     # nozzle X: 5.25 / 81.25 / 138.75 / 214.75
ROW6_SHOW = 720.0
ROW6_X = [x + ROW6_SHOW for x in ROW6_X_PRINTER]
ROW6_NAME = "Tool station row, 4 ports v6"
LABEL_DEPTH = 0.8


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    design = adsk.fusion.Design.cast(app.activeProduct)
    root = design.rootComponent
    um = design.unitsManager
    V = lambda expr: um.evaluateExpression(expr, "mm") * 10
    P3 = lambda x, y, z: adsk.core.Point3D.create(x / 10, y / 10, z / 10)
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    for o in list(root.occurrences):
        if o.component.name.startswith(NAME):
            o.deleteMe()
    occ = {o.component.name: o for o in root.occurrences}
    tc = occ["Tool cartridge"]
    parent = root.occurrences.addNewComponent(tc.transform2)
    pc = parent.component
    pc.name = NAME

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

    def sk(c, pl, nm):
        s = c.sketches.add(pl)
        s.name = nm
        return s

    def sp(s, x, y, z):
        q = s.modelToSketchSpace(P3(x, y, z))
        if abs(q.z) > 0.001:
            raise Exception("point off sketch plane " + s.name)
        return adsk.core.Point3D.create(q.x, q.y, 0)

    def rect(s, a, b):
        return s.sketchCurves.sketchLines.addTwoPointRectangle(a, b)

    def poly(s, pts):
        L = s.sketchCurves.sketchLines
        for i in range(len(pts)):
            L.addByTwoPoints(pts[i], pts[(i + 1) % len(pts)])

    def circle(s, pt, d):
        s.sketchCurves.sketchCircles.addByCenterRadius(pt, d / 20)

    def direc(s, axis, positive):
        n = s.xDirection.crossProduct(s.yDirection)
        along = {"x": n.x, "y": n.y, "z": n.z}[axis] > 0
        return (POSD if along else NEGD) if positive else (NEGD if along else POSD)

    def ext(c, body, s, op, mm, axis, positive, nm, taper=None, profs=None):
        col = adsk.core.ObjectCollection.create()
        for p in (profs if profs is not None else s.profiles):
            col.add(p)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(col, op)
        if taper:
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.4f mm" % mm)), direc(s, axis, positive), vi(taper))
        else:
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.4f mm" % mm)), direc(s, axis, positive))
        if body is not None:
            inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = nm
        s.isLightBulbOn = False
        return f

    def label(c, body, x, z, txt, h, nm):
        pl = plane(c, "xz", ST_Y1, nm + " plane")
        s = sk(c, pl, nm)
        a = sp(s, x - 8, ST_Y1, z - h / 2 - 0.5)
        b = sp(s, x + 8, ST_Y1, z + h / 2 + 0.5)
        ti = s.sketchTexts.createInput2(txt, h / 10)
        ti.setAsMultiLine(a, b, adsk.core.HorizontalAlignments.CenterHorizontalAlignment, adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = "Arial"
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = s.sketchTexts.add(ti)
        zdir, z0, xdir = sp(s, x, ST_Y1, z + 1), sp(s, x, ST_Y1, z), sp(s, x + 1, ST_Y1, z)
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

    def build_station(name, X, DIRS=None):
        DIRS = DIRS or [1] * len(X)
        o = pc.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        c = o.component
        c.name = name
        def ext_lr(xc, sd):
            x0, x1 = xc + HOOK_X[0] - WPL, xc + HOOK_X[1] + WPL
            w0, w1 = x0 - sd * SLIDE, x1 - sd * SLIDE
            return (w0 - F - 3.0, x1 + 4.0) if sd > 0 else (x0 - 4.0, w1 + F + 3.0)
        x_lo = min(ext_lr(x, d)[0] for x, d in zip(X, DIRS))
        x_hi = max(ext_lr(x, d)[1] for x, d in zip(X, DIRS))
        s = sk(c, plane(c, "xy", EXT_TOP, "ST: extrusion top"), "ST: base flange")
        rect(s, sp(s, x_lo, EXT_Y - EXT_DEPTH, EXT_TOP), sp(s, x_hi, ST_Y0, EXT_TOP))
        ext(c, None, s, NB, BASE_T, "z", True, "ST: base flange")
        body = c.bRepBodies.item(0)
        body.name = name
        s = sk(c, plane(c, "xy", EXT_TOP + BASE_T, "ST: base top"), "ST: web")
        rect(s, sp(s, x_lo, WEB_Y[0], EXT_TOP + BASE_T), sp(s, x_hi, WEB_Y[1], EXT_TOP + BASE_T))
        ext(c, body, s, J, ST_Z[0] - EXT_TOP - BASE_T, "z", True, "ST: web (solid back for printing)")
        s = sk(c, plane(c, "xy", ST_Z[0], "ST: block bottom"), "ST: pocket block")
        rect(s, sp(s, x_lo, ST_Y1, ST_Z[0]), sp(s, x_hi, ST_Y0, ST_Z[0]))
        ext(c, body, s, J, ST_Z[1] - ST_Z[0], "z", True, "ST: pocket block")
        s = sk(c, plane(c, "xy", EXT_TOP, "ST: key plane"), "ST: tongue")
        rect(s, sp(s, x_lo + 3, BOLT_Y - KEY_W / 2, EXT_TOP), sp(s, x_hi - 3, BOLT_Y + KEY_W / 2, EXT_TOP))
        ext(c, body, s, J, KEY_H, "z", False, "ST: tongue into the extrusion's top slot")
        s = sk(c, plane(c, "xy", LOW_Z0, "ST: lower block bottom"), "ST: lower pocket block")
        rect(s, sp(s, x_lo, LOW_Y1, LOW_Z0), sp(s, x_hi, ST_Y0, LOW_Z0))
        ext(c, body, s, J, EXT_TOP - LOW_Z0, "z", True, "ST: lower pocket block (behind the extrusion's inner face)")
        dd = LIP_Y - CAV_Y
        for i, xc in enumerate(X):
            nm = "port %d" % (i + 1)
            sd = DIRS[i]
            x0, x1 = xc + HOOK_X[0] - PLT, xc + HOOK_X[1] + PLT
            v0, v1 = xc + HOOK_X[0] - WPL, xc + HOOK_X[1] + WPL
            w0, w1 = v0 - sd * SLIDE, v1 - sd * SLIDE
            c0, c1 = min(x0, w0), max(x1, w1)
            for lev, hz in (("upper", HOOK_Z), ("lower", HOOK2_Z)):
                wz = (hz[0] - HOOK_DT - WPL, hz[1] + HOOK_DT + WPL)
                n2 = "%s %s" % (nm, lev)
                s = sk(c, plane(c, "yz", c0, "ST: %s start" % n2), "ST: %s dovetail cavity" % n2)
                poly(s, [sp(s, c0, LIP_Y, hz[0] - PD), sp(s, c0, CAV_Y, hz[0] - PD - dd), sp(s, c0, CAV_Y, hz[1] + PU + dd), sp(s, c0, LIP_Y, hz[1] + PU)])
                ext(c, body, s, C, c1 - c0, "x", True, "ST: %s slide path (dovetail cavity)" % n2)
                s = sk(c, plane(c, "xy", hz[0] - PD, "ST: %s neck slot bottom" % n2), "ST: %s neck slot" % n2)
                rect(s, sp(s, c0, LIP_Y, hz[0] - PD), sp(s, c1, ST_Y0 + 1, hz[0] - PD))
                ext(c, body, s, C, hz[1] - hz[0] + PD + PU, "z", True, "ST: %s neck slot" % n2)
                s = sk(c, plane(c, "yz", x0, "ST: %s seat start" % n2), "ST: %s seat" % n2)
                poly(s, [sp(s, x0, yy, zz - DROP) for yy, zz in offset_poly(hook_outline(hz, ST_Y0 + 1), seat_offsets())])
                ext(c, body, s, C, x1 - x0, "x", True, "ST: %s seat (hook + 0.25, 0.8 lower: the parked tool drops in)" % n2)
                s = sk(c, plane(c, "xy", wz[0], "ST: %s window bottom" % n2), "ST: %s window" % n2)
                rect(s, sp(s, w0, HOOK_HEAD_Y - WPL, wz[0]), sp(s, w1, ST_Y0 + 1, wz[0]))
                ext(c, body, s, C, wz[1] - wz[0], "z", True, "ST: %s window" % n2)
                s = sk(c, plane(c, "xz", ST_Y0, "ST: %s back face" % n2), "ST: %s lead-in" % n2)
                rect(s, sp(s, w0 - F, ST_Y0, wz[0] - F), sp(s, w1 + F, ST_Y0, wz[1] + F))
                ext(c, body, s, C, F, "y", False, "ST: %s lead-in chamfer (45 deg)" % n2, taper="-45 deg")
            label(c, body, xc, (ST_Z[0] + ST_Z[1]) / 2, str(i + 1), 9.0, "ST: %s label" % nm)
            s = sk(c, plane(c, "xz", ST_Y1, "ST: %s arrow plane" % nm), "ST: %s arrow" % nm)
            za = ST_Z[1] - 5.5
            xa = xc - sd * SLIDE
            poly(s, [sp(s, xa - 3 * sd, ST_Y1, za - 2.5), sp(s, xa - 3 * sd, ST_Y1, za + 2.5), sp(s, xa + 3 * sd, ST_Y1, za)])
            ext(c, body, s, C, LABEL_DEPTH, "y", True, "ST: %s arrow at the window" % nm)
        bolts = [x_lo + 8.0] + [(X[i] + X[i + 1]) / 2 - 10.0 for i in range(len(X) - 1)] + [x_hi - 8.0]
        if len(X) == 4:
            mid = (X[1] + X[2]) / 2
            bolts = [x_lo + 8.0, mid - 12.0, mid + 12.0, x_hi - 8.0]
        s = sk(c, plane(c, "xy", EXT_TOP + BASE_T, "ST: bolt plane"), "ST: M5 bolt holes")
        for bx in bolts:
            circle(s, sp(s, bx, BOLT_Y, EXT_TOP + BASE_T), 5.5)
        ext(c, body, s, C, BASE_T + KEY_H + 1, "z", False, "ST: M5 bolt holes")
        return o, body, bolts

    row_o, row_b, row_bolts = build_station(ROW_NAME, ROW_X)
    one_o, one_b, one_bolts = build_station(ONE_NAME, ONE_X)
    r4_o, r4_b, r4_bolts = build_station(ROW4_NAME, ROW4_X, DIRS4)
    r6_o, r6_b, r6_bolts = build_station(ROW6_NAME, ROW6_X, DIRS6)

    # copies of the 2-hook swap tool parked in every port
    ta = occ[TOOL_ASM].component
    parts = [o.component for o in ta.occurrences if o.component.name in TOOL_PARTS]
    if len(parts) != len(TOOL_PARTS):
        raise Exception("tool parts missing: %s" % [o.component.name for o in ta.occurrences])
    tool_occs = []
    for xc in ROW_X + ONE_X + ROW4_X + ROW6_X:
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(xc / 10, 0, 0)
        for cpt in parts:
            tool_occs.append(pc.occurrences.addExistingComponent(cpt, m))

    # ---------- checks ----------
    hm = (HOOK_Z[0] + HOOK_Z[1]) / 2
    def pin(b, x, y, z):
        return b.pointContainment(P3(x, y, z)) == IN
    chk = {"row: one body": row_o.component.bRepBodies.count == 1, "1 port: one body": one_o.component.bRepBodies.count == 1,
           "4-port row: one body": r4_o.component.bRepBodies.count == 1, "4-port v6: one body": r6_o.component.bRepBodies.count == 1}
    for nm, b, X, bl, D in (("row", row_b, ROW_X, row_bolts, [1] * len(ROW_X)), ("1 port", one_b, ONE_X, one_bolts, [1]), ("4-port row", r4_b, ROW4_X, r4_bolts, DIRS4), ("4-port v6", r6_b, ROW6_X, r6_bolts, DIRS6)):
        ok = True
        for xc, sd in zip(X, D):
            xw = xc - sd * SLIDE
            ok &= not pin(b, xw, -50, hm + 9) and not pin(b, xw, -56, hm - 9)                            # window
            ok &= not pin(b, xw - sd * 11.5, -46.3, hm) and pin(b, xw - sd * 11.5, -48.5, hm)            # lead-in
            ok &= pin(b, xc, -48, hm + 6) and pin(b, xc, -48, hm - 6) and not pin(b, xc, -48, hm)        # lips, neck slot
            hl = (HOOK2_Z[0] + HOOK2_Z[1]) / 2
            ok &= not pin(b, xw, -50, hl + 7) and not pin(b, xw, -56, hl - 7)                            # lower window
            ok &= pin(b, xc, -48, hl + 6) and pin(b, xc, -48, hl - 6) and not pin(b, xc, -48, hl)        # lower lips, neck slot
            ok &= not pin(b, xc, -56.1, hl + 9) and not pin(b, xc, -56.1, hl - 9) and pin(b, xc, -59, hl) # lower cavity, front wall
            ok &= pin(b, xc, -55, LOW_Z0 + 1.5) and not pin(b, xc, -60.3, hl)                            # lower block bottom, clear of the extrusion
            ok &= not pin(b, xc, -56.1, hm + 9) and not pin(b, xc, -56.1, hm - 9)                        # cavity
            ok &= pin(b, xc + sd * 13.0, -54, hm) and pin(b, xc, -59, hm) and pin(b, xc, -59, hm + 13.5)  # end stop, front wall, wall above
            for hz_ in (HOOK_Z, HOOK2_Z):
                ok &= not pin(b, xc, -50, hz_[0] - 0.9) and pin(b, xc - sd * 10.5, -50, hz_[0] - 0.9)    # seat below the path, notch wall
        ok &= all(not pin(b, bx, BOLT_Y, EXT_TOP + 2) for bx in bl)
        ok &= pin(b, (X[0] + X[-1]) / 2 + 3, BOLT_Y, EXT_TOP - 1.0) and not pin(b, (X[0] + X[-1]) / 2 + 3, BOLT_Y + 3.0, EXT_TOP - 1.0)
        chk["%s: windows, lead-ins, lips, cavities, stops, bolt holes, tongue" % nm] = ok
    bb = row_b.boundingBox
    chk["row: 200 mm long, ports at %s" % ROW_X] = abs((bb.maxPoint.x - bb.minPoint.x) * 10 - (ROW_X[-1] - ROW_X[0] + SLIDE + 2 * (HOOK_X[1] + WPL) + F + 7.0)) < 0.05
    col = adsk.core.ObjectCollection.create()
    for o in parent.childOccurrences:
        col.add(o)
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    res = [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 3)) for r in ir]
    print("CHECKS", chk)
    _w4 = [x - d * SLIDE for x, d in zip(ROW4_X_PRINTER, DIRS4)]
    chk["4-port row: ports %s, windows %s (needs X -5.5 .. 225.5)" % (ROW4_X_PRINTER, _w4)] = abs(min(_w4) + 5.5) < 0.01 and abs(max(_w4) - 225.5) < 0.01
    _w6 = [x - d * SLIDE for x, d in zip(ROW6_X_PRINTER, DIRS6)]
    chk["4-port v6: ports %s, windows %s, all inside X 0..220" % (ROW6_X_PRINTER, _w6)] = all(0 <= v <= 220 for v in ROW6_X_PRINTER + _w6)
    _bb6 = r6_b.boundingBox
    chk["4-port v6: one piece %.1f mm long (Core One bed 250)" % ((_bb6.maxPoint.x - _bb6.minPoint.x) * 10)] = (_bb6.maxPoint.x - _bb6.minPoint.x) * 10 < 246
    print("VOLUMES row %.2f, 1 port %.2f, 4-port row %.2f, 4-port v6 %.2f cm3" % (row_b.volume, one_b.volume, r4_b.volume, r6_b.volume))
    print("INTERFERENCE", res)
    if not all(chk.values()):
        raise Exception("check failed: %s" % [k for k, v in chk.items() if not v])
    base = os.path.expanduser("~/workspace/automatic-painting-printer/fusion/native_check")
    # the 4-port row is printed in two halves (ports 1+2, 3+4) that butt together on the extrusion
    c4 = r4_o.component
    mid4 = (ROW4_X[1] + ROW4_X[2]) / 2
    spl = c4.features.splitBodyFeatures.createInput(r4_b, plane(c4, "yz", mid4, "ST: split between the halves"), True)
    c4.features.splitBodyFeatures.add(spl).name = "ST: split into two halves (ports 1+2 | 3+4)"
    bs = sorted([c4.bRepBodies.item(i) for i in range(c4.bRepBodies.count)], key=lambda b_: b_.boundingBox.minPoint.x)
    if len(bs) != 2:
        raise Exception("4-port split gave %d bodies" % len(bs))
    bs[0].name, bs[1].name = ROW4_NAME + " - left half (ports 1+2)", ROW4_NAME + " - right half (ports 3+4)"
    print("4-port halves (mm long):", [round((b_.boundingBox.maxPoint.x - b_.boundingBox.minPoint.x) * 10, 1) for b_ in bs])
    for o, fn in ((row_o, "station_row3.step"), (one_o, "station_1port.step"), (r4_o, "station_row4.step"), (r6_o, "station_row4_v6.step")):
        em = design.exportManager
        em.execute(em.createSTEPExportOptions(os.path.join(base, fn), o.component))
    m = parent.transform2
    tr = m.translation
    tr.x += PARK_DX / 10
    m.translation = tr
    parent.transform2 = m
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("done; parked at +%.0f mm x" % PARK_DX)
