import adsk.core, adsk.fusion, os

# Acrylic A4 holder (#25) + 2 identical magnetic cover halves (#25b), 10 Dec 2026. Native Fusion build of
# cad-scripts/acrylic_holder.py (same numbers; checked against its volumes). Tray for Roland's 294 x 207 x 6 acrylic sheet
# (pocket 0.5 mm play, top flush with a 9 mm rim, floor z 11 = 2.4 mm over the bed clips), held by the 4 bed clips like the
# A4 holder; 16 magnets 6x2 in the rim beside the acrylic; cover = frame 313 x 226 with a 285 x 198 window in 2 halves.
# Coordinates: x 0 = bed's left edge, y 0 = tray's front edge, z up from the glass. Assembly "Acrylic A4 holder",
# shown SHOW_DY in front of the fixture.
# v2 (10 Dec 2026): Roland: "I want to embed magnets in the holder so they are under the acrylic slate, and are on top of the
# holder again. These magnets are 25x8x2mm" -> 12 bar magnets 25 x 8 x 2 flush in the tray floor under the acrylic (4 front,
# 4 back, 2 per side, 5 mm in from the pocket wall), 12 matching pockets in the cover right above them; rim magnets removed.
# Floor 3.0 mm over the clips (z 11.6, 0.9 mm under each pocket); cover 11 mm over the paper (window 275 x 188).
# v3 (11 Dec 2026): Roland: "The whole thing is an extremely big print now. can we split it into multiple prints..." -> MIDDLE
# (#25, 235 x 214, prints flat; front/back rims 3 mm) + 2 identical END PIECES (#25c) whose 26 mm tongues lie on ledges of the
# middle (z 8.6) over 2 printed pegs each; corner + side magnets in the end pieces.
# v4 (12 Dec 2026): Roland: "the plate is exactly A4, and allow for a bit of play on all sides" -> acrylic 297 x 210, 1 mm play
# each side (pocket 299 x 212); the middle is just the 212-deep floor (no front/back rims), the end pieces carry 4 mm front/back
# rims. Holder 317 x 220.
# v5 (12 Dec 2026): Roland: "add rims of 2mm each side, I can slice it manually" -> 2 mm front/back rims on the middle and
# the end pieces; holder 317 x 216, middle 235 x 216.

vi = adsk.core.ValueInput.createByString
OPS = adsk.fusion.FeatureOperations
J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation
POSD = adsk.fusion.ExtentDirections.PositiveExtentDirection
BASE = os.path.expanduser("~/workspace/automatic-painting-printer")   # the repo folder: change if yours is elsewhere
NAME = "Acrylic A4 holder"
SHOW_DY = -560.0
EXPECT = {"middle": 550729.1, "end": 53511.3, "cover": 22452.9}   # CadQuery (label: DejaVu there, Arial here)

BED_W, T_EDGE, CLIP_TOP, UNDER, CORNER = 235.0, 4.5, 8.0, 8.6, 12.0
NOTCH_D, NOTCH_L = 7.0, 21.0
ACR_W, ACR_H, ACR_T, ACR_CLR = 297.0, 210.0, 6.0, 1.0
A4_W, A4_H, PAPER_T = 297.0, 210.0, 0.1
RIM = 9.0
RIM_FB = 2.0
LAP, GAP = 26.0, 0.2
PEG_D, PEG_H, PEG_CLR = 4.0, 1.8, 0.2
FLOOR = UNDER + 3.0
TOP = FLOOR + ACR_T
POCK_W, POCK_H = ACR_W + 2 * ACR_CLR, ACR_H + 2 * ACR_CLR
TL, TW = POCK_W + 2 * RIM, POCK_H + 2 * RIM_FB
X0, X1 = BED_W / 2 - TL / 2, BED_W / 2 + TL / 2
Y0, Y1 = 0.0, TW
PX0, PX1, PY0, PY1 = X0 + RIM, X1 - RIM, Y0 + RIM_FB, Y1 - RIM_FB
CLIP_YS = (75.5, 145.5)
COVER_OVER, COVER_T, SPLIT_GAP = 11.0, 3.0, 0.4
WX0, WX1 = BED_W / 2 - A4_W / 2 + COVER_OVER, BED_W / 2 + A4_W / 2 - COVER_OVER
WY0, WY1 = TW / 2 - A4_H / 2 + COVER_OVER, TW / 2 + A4_H / 2 - COVER_OVER
RM = RIM_FB / 2
BAR_L, BAR_W, BAR_T, BAR_CLR = 25.0, 8.0, 2.0, 0.2
POCK_DEPTH = BAR_T + 0.1
INSET = ACR_CLR + 0.3 + BAR_W / 2 + BAR_CLR      # 5.0 in from the pocket wall
MAGS = [(BED_W / 2 + dx, y, True) for dx in (-110.0, -40.0, 40.0, 110.0) for y in (PY0 + INSET, PY1 - INSET)] + \
       [(x, TW / 2 + dy, False) for x in (PX0 + INSET, PX1 - INSET) for dy in (-50.0, 50.0)]


def mag_rect(x, y, along_x, clr=BAR_CLR):
    hx, hy = (BAR_L / 2 + clr, BAR_W / 2 + clr) if along_x else (BAR_W / 2 + clr, BAR_L / 2 + clr)
    return x - hx, x + hx, y - hy, y + hy
NOTCH_W = 24.0
PEGS = [(LAP / 2, TW / 2 + dy) for dy in (-50.0, 50.0)] + [(BED_W - LAP / 2, TW / 2 + dy) for dy in (-50.0, 50.0)]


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

    def box(c, body, op, nm, x0, x1, y0, y1, z0, z1):
        s = sk(c, z0, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, x0, y0), sp(s, x1, y1))
        return ext(c, body, s, op, z1 - z0, nm)

    def zcyl(c, body, op, nm, x, y, d, z0, z1):
        s = sk(c, z0, nm)
        s.sketchCurves.sketchCircles.addByCenterRadius(sp(s, x, y), d / 20)
        return ext(c, body, s, op, z1 - z0, nm)

    def text(c, body, nm, txt, x, y, z0, h, depth):
        s = sk(c, z0, nm)
        ti = s.sketchTexts.createInput2(txt, h / 10)
        ti.setAsMultiLine(sp(s, x - 30, y - h), sp(s, x + 30, y + h), adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = "Arial"
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = s.sketchTexts.add(ti)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(st, C)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.2f mm" % depth)), POSD)
        inp.participantBodies = [body]
        ef.add(inp).name = nm
        s.isLightBulbOn = False

    # ---------- middle ----------
    tc = comp("Acrylic A4 middle (#25)")
    s = sk(tc, 0, "AM: over the bed, solid")
    s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, 0, Y0), sp(s, BED_W, Y1))
    tb = ext(tc, None, s, NB, TOP, "AM: over the bed, solid up to the rim top (z 17.6; 2 mm front/back rims)").bodies.item(0)
    tb.name = "Acrylic A4 middle (#25)"
    B = lambda *a: box(tc, tb, *a)
    B(C, "AM: acrylic pocket, floor z 11.6", -1, BED_W + 1, PY0, PY1, FLOOR, TOP + 1)
    B(C, "AM: ledge left (z 8.6) for the end piece's tongue", -1, LAP, PY0, PY1, UNDER, TOP + 1)
    B(C, "AM: ledge right (z 8.6) for the end piece's tongue", BED_W - LAP, BED_W + 1, PY0, PY1, UNDER, TOP + 1)
    B(C, "AM: finger notch front", BED_W / 2 - NOTCH_W / 2, BED_W / 2 + NOTCH_W / 2, PY0 - 1, PY0 + 8, FLOOR - 3, TOP + 1)
    B(C, "AM: finger notch back", BED_W / 2 - NOTCH_W / 2, BED_W / 2 + NOTCH_W / 2, PY1 - 8, PY1 + 1, FLOOR - 3, TOP + 1)
    for cy in CLIP_YS:
        B(C, "AM: clip notch left y %g" % cy, -1, NOTCH_D, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER)
        B(C, "AM: clip notch right y %g" % cy, BED_W - NOTCH_D, BED_W + 1, cy - NOTCH_L / 2, cy + NOTCH_L / 2, T_EDGE, UNDER)
    for (x0, x1) in ((-1, CORNER), (BED_W - CORNER, BED_W + 1)):
        for (y0, y1) in ((Y0 - 1, Y0 + CORNER), (Y1 - CORNER, Y1 + 1)):
            B(C, "AM: glass clip corner %g/%g (free to z 8.6)" % (x0, y0), x0, x1, y0, y1, -1, UNDER)
    for (x, y) in PEGS:
        zcyl(tc, tb, J, "AM: peg %g/%g" % (x, y), x, y, PEG_D, UNDER - 0.01, UNDER + PEG_H)
    for (x, y, ax) in MAGS:
        if LAP <= x <= BED_W - LAP:
            x0, x1, y0, y1 = mag_rect(x, y, ax)
            B(C, "AM: floor magnet 25x8x2 %g/%g" % (x, y), x0, x1, y0, y1, FLOOR - POCK_DEPTH, FLOOR + 1)
    text(tc, tb, "AM: label", "#25  acrylic A4", BED_W / 2 - 60, PY0 + 14, FLOOR - 0.5, 2.2, 0.6)

    # ---------- end pieces (right = left turned 180 deg about the centre) ----------
    def end_piece(nm, left):
        c = comp(nm)
        f = (lambda x0, x1, y0, y1: (x0, x1, y0, y1)) if left else (lambda x0, x1, y0, y1: (BED_W - x1, BED_W - x0, TW - y1, TW - y0))
        bx = lambda body, op, n, x0, x1, y0, y1, z0, z1: box(c, body, op, n, *f(x0, x1, y0, y1), z0, z1)
        e = bx(None, NB, nm + ": outer part (over the clips)", X0, -GAP, Y0, Y1, UNDER, TOP).bodies.item(0)
        e.name = nm
        bx(e, C, nm + ": floor under the acrylic end", PX0, 1, PY0, PY1, FLOOR, TOP + 1)
        bx(e, J, nm + ": tongue on the middle's ledge", -GAP - 0.01, LAP - GAP, PY0 + GAP, PY1 - GAP, UNDER, FLOOR)
        for (x, y) in PEGS:
            if (x < BED_W / 2) == left:
                zcyl(c, e, C, nm + ": peg hole %g/%g" % (x, y), x, y, PEG_D + 2 * PEG_CLR, UNDER - 1, UNDER + PEG_H + 0.4)
        for (x, y, ax) in MAGS:
            if (x < LAP and left) or (x > BED_W - LAP and not left):
                x0, x1, y0, y1 = mag_rect(x, y, ax)
                box(c, e, C, nm + ": floor magnet 25x8x2 %g/%g" % (x, y), x0, x1, y0, y1, FLOOR - POCK_DEPTH, FLOOR + 1)
        return e

    el = end_piece("Acrylic A4 end piece left (#25c)", True)
    er = end_piece("Acrylic A4 end piece right (#25c)", False)

    # ---------- cover halves ----------
    def cover(nm, left):
        c = comp(nm)
        xa, xb = (X0, BED_W / 2 - SPLIT_GAP / 2) if left else (BED_W / 2 + SPLIT_GAP / 2, X1)
        s = sk(c, TOP + PAPER_T, nm)
        s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, xa, Y0), sp(s, xb, Y1))
        b = ext(c, None, s, NB, COVER_T, nm + ": plate").bodies.item(0)
        b.name = nm
        wa, wb = (WX0, BED_W / 2 + 5) if left else (BED_W / 2 - 5, WX1)
        box(c, b, C, nm + ": window (275 x 188)", wa, wb, WY0, WY1, TOP, TOP + 10)
        for (x, y, ax) in MAGS:
            if (x < BED_W / 2) == left:
                x0, x1, y0, y1 = mag_rect(x, y, ax)
                box(c, b, C, nm + ": magnet 25x8x2 %g/%g" % (x, y), x0, x1, y0, y1, TOP + PAPER_T - 1, TOP + PAPER_T + POCK_DEPTH)
        return b

    cl = cover("Acrylic A4 cover left (#25b)", True)
    cr = cover("Acrylic A4 cover right (#25b)", False)

    # ---------- reference: the A4 acrylic sheet ----------
    ac = comp("A4 acrylic 297 x 210 x 6 (reference, not printed)")
    s = sk(ac, FLOOR, "acrylic sheet")
    s.sketchCurves.sketchLines.addTwoPointRectangle(sp(s, BED_W / 2 - ACR_W / 2, TW / 2 - ACR_H / 2), sp(s, BED_W / 2 + ACR_W / 2, TW / 2 + ACR_H / 2))
    ab = ext(ac, None, s, NB, ACR_T, "acrylic sheet 297 x 210 x 6").bodies.item(0)
    ab.name = "A4 acrylic (reference)"
    ab.opacity = 0.35

    # ---------- checks ----------
    IN = adsk.fusion.PointContainment.PointInsidePointContainment
    ins = lambda b, x, y, z: b.pointContainment(P3(x, y, z)) == IN
    v = {"middle": tb.volume * 1000, "end_l": el.volume * 1000, "end_r": er.volume * 1000, "cover_l": cl.volume * 1000, "cover_r": cr.volume * 1000}
    bb = tb.boundingBox
    chk = {
        "one body each": all(o.component.bRepBodies.count == 1 for o in pc.occurrences),
        "volumes vs CadQuery (middle +-60, ends / covers +-3 mm3)": abs(v["middle"] - EXPECT["middle"]) < 60
            and all(abs(v[k] - EXPECT["end"]) < 3 for k in ("end_l", "end_r")) and all(abs(v[k] - EXPECT["cover"]) < 3 for k in ("cover_l", "cover_r")),
        "middle 235 x 216 x 17.6 with 2 mm rims": abs((bb.maxPoint.x - bb.minPoint.x) * 10 - BED_W) < 0.01 and abs((bb.maxPoint.y - bb.minPoint.y) * 10 - TW) < 0.01
                                                  and abs(bb.maxPoint.z * 10 - TOP) < 0.01 and ins(tb, 60, Y0 + 1, TOP - 0.1) and ins(tb, 60, Y1 - 1, TOP - 0.1),
        "pocket 299 x 212: floor z 11.6, rims to z 17.6": ins(tb, 100, 100, FLOOR - 0.1) and not ins(tb, 100, 100, FLOOR + 0.1) and ins(el, -20, PY0 - 1, TOP - 0.1) and not ins(el, -20, PY0 + 0.5, TOP - 0.1) and ins(el, PX0 - 1, 100, TOP - 0.1),
        "ledges z 8.6 with pegs; tongues on them": ins(tb, 20, 100, UNDER - 0.1) and not ins(tb, 20, 100, UNDER + 0.1) and ins(el, 20, 100, UNDER + 0.1)
                                                   and ins(er, BED_W - 20, 100, UNDER + 0.1) and ins(tb, PEGS[0][0], PEGS[0][1], UNDER + 1)
                                                   and not ins(el, PEGS[0][0], PEGS[0][1], UNDER + 1),
        "clip zones 4.5 thick, end pieces free below z 8.6": all(ins(tb, x, cy, 4.3) and not ins(tb, x, cy, 4.7) for cy in CLIP_YS for x in (3, BED_W - 3))
                                                            and not ins(el, -3, 75.5, 8.5) and ins(el, -3, 75.5, 8.7),
        "12 floor magnet pockets 2.1 deep, 0.9 mm plastic below": all(not ins(P, x, y, FLOOR - 2.0) and ins(P, x, y, FLOOR - POCK_DEPTH - 0.1)
            for (x, y, ax) in MAGS for P in ((el if x < LAP else er if x > BED_W - LAP else tb),)),
        "12 cover magnet pockets right above them": all(not ins(cl if x < BED_W / 2 else cr, x, y, TOP + PAPER_T + 1.0)
                                                         and ins(cl if x < BED_W / 2 else cr, x, y, TOP + PAPER_T + POCK_DEPTH + 0.2) for (x, y, ax) in MAGS),
        "cover presses all four paper edges": ins(cl, 40, TW / 2 - A4_H / 2 + 2, TOP + 0.2) and ins(cr, 200, TW / 2 + A4_H / 2 - 2, TOP + 0.2)
                                              and ins(cl, BED_W / 2 - A4_W / 2 + 2, TW / 2, TOP + 0.2) and ins(cr, BED_W / 2 + A4_W / 2 - 2, TW / 2, TOP + 0.2)
                                              and not ins(cl, 100, TW / 2, TOP + 0.2),
    }
    chk["acrylic sheet fits (clear of all printed parts)"] = all(
        not ins(P, x, y, FLOOR + 3) for P in (tb, el, er) for x, y in ((BED_W / 2 - ACR_W / 2 + 0.5, TW / 2 - ACR_H / 2 + 0.5), (BED_W / 2 + ACR_W / 2 - 0.5, TW / 2 + ACR_H / 2 - 0.5), (BED_W / 2, TW / 2)))
    for k, ok in chk.items():
        print(("OK   " if ok else "FAIL ") + k)
    print("volumes mm3: " + ", ".join("%s %.1f" % (k, x) for k, x in v.items()) + "  (CadQuery %s)" % EXPECT)
    print("CHECKS", "all OK" if all(chk.values()) else "FAILED")
    em = design.exportManager
    em.execute(em.createSTEPExportOptions(os.path.join(BASE, "fusion", "native_check", "acrylic_holder.step"), pc))
    if not all(chk.values()):
        raise Exception("check failed: " + str([k for k, ok in chk.items() if not ok]))
    # ---------- the same parts laid out side by side (linked copies), in front of the assembled holder ----------
    m2 = adsk.core.Matrix3D.create()
    m2.translation = adsk.core.Vector3D.create(0, (SHOW_DY - 320) / 10, 0)
    lay = root.occurrences.addNewComponent(m2)
    lay.component.name = NAME + " - parts laid out"
    POS = {"Acrylic A4 middle (#25)": (0, 0, 0), "Acrylic A4 end piece left (#25c)": (-70, 0, -UNDER),
           "Acrylic A4 end piece right (#25c)": (70, 0, -UNDER), "Acrylic A4 cover left (#25b)": (-45, -250, -(TOP + PAPER_T)),
           "Acrylic A4 cover right (#25b)": (45, -250, -(TOP + PAPER_T)), "A4 acrylic 297 x 210 x 6 (reference, not printed)": (0, -500, -FLOOR)}
    for o in list(pc.occurrences):
        dx, dy, dz = POS[o.component.name]
        mm = adsk.core.Matrix3D.create()
        # a zero offset makes Fusion put the copy on top of the original, so never pass exactly 0
        mm.translation = adsk.core.Vector3D.create(dx / 10 + 0.00001, dy / 10, dz / 10)
        lay.component.occurrences.addExistingComponent(o.component, mm)
    print("laid out: " + ", ".join(o.component.name for o in lay.component.occurrences))
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    print("done; shown %.0f mm in front of the fixture" % -SHOW_DY)
