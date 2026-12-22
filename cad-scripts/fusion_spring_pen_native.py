import adsk.core, adsk.fusion, math, os

# Spring pen cartridges (straight) v24 - built natively in Fusion.
# v29: "Spring pen swap tool, 2 hooks" frame #19e: shelf pen hole 15 mm (was 13) with a 45 deg teardrop roof towards the
# front, so it prints round in the on-its-back orientation and clears the pen; label "15".
# v28: seventh assembly "Spring pen swap tool, 2 hooks" (SWAP_V = 4, #19d): the 1-hook tool plus a SECOND, lower dovetail
# hook (same shape and x) on a bridge across the front of the shelf, which runs 4.5 mm below the frame (neck z -0.5..7.5,
# head -4.5..11.5, so the carriage still slides in from the front); access holes for the shelf pin-clamp screws; the frame
# label moves to the front of the lower hook. No station here: the stations (#20d, #22, #22b) are built by
# fusion_tool_station_row.py, which copies this tool into every port.
# v27: the 1-hook swap tool now starts from the brush cartridge's back plate (like #17b: 4 magnets, 2 cone sockets, bolt
# notch), so it fits the normal dock v3; the swap plate side fills are only for SWAP_V 1/2.
# v26: sixth assembly "Spring pen swap tool, 1 hook + station" (SWAP_V = 3): ONE central dovetail hook on a bridge across
# the arm fronts (access holes for the arm pin-clamp screws, whose nuts go in from the outside again), and a one-pocket
# dovetail station (#20c) with 1.5 mm play, a 22 mm slide and a lead-in chamfer round the window.
# v25: fifth assembly "Spring pen swap tool v2 + fence station" (SWAP_V = 2): the dovetail station took force to fit, so
# the hooks are now a neck on each arm with a bolt-on flat hook plate (component "Swap hook plate", 2 occurrences, M3 x 10
# into a captive nut in the neck), and the station (#20b) is an open fence with big windows + neck slots, 1.5 mm play
# everywhere and an 18 mm slide. The v24 assembly stays as it was.
# v24: fourth assembly "Spring pen swap tool + front station": the 10 mm-hole spring pen (#18d carriage) on the narrow swap
# back plate (copy of the "Swap tool" component, fits Swap dock #13), a dovetail hook on the outside of each arm (arm nuts
# now slide in from the inside), and the new component "Spring pen swap station" (#20) on the front top extrusion with
# two pockets; shown with the tool parked in it.
# v23: third set is now carriage #18d: exactly 10 mm pen hole with ONE bearing per side (the 4-bearing #18c had too much
# friction); the FOUR code path is kept but no longer used.
# v22: the 4-bearing carriage #18c has a pen hole of exactly 10.0 (sp_pen_hole_18c), label "10"; replaces the 10.25 mm one.
# v21: hole diameter engraved on the front of each carriage (pen hole 9.8 / 11.3 / 10.55, 5 mm) and on the front of each
# frame's shelf (shelf pen hole 12 / 13, 4 mm), Arial bold, 0.6 mm deep.
# v20: third set "Spring pen cartridge 10.25 mm, 4 bearings (straight)": frame = the 11 mm frame (#17b), carriage #18c for a
# 10.25 mm pen (pen axis 2 mm back like #18b, same outline) with 2 LM3UU per side stacked from the carriage bottom in a
# straight bore (sp_bear_pocket), each clamped by its own M3 x 10 (z car0 + 5 / + 15); the springs stand on 2 M3 washers
# on top of the stack; pen nut slots open at the bottom (lower clamp) / top (upper clamp).
# v19 (11 mm set only): pen hole in the carriage + its clamp screws / nut slots and the frame's pen hole 2 mm further
# back (pen axis y -26.5), carriage outline unchanged, pen channel in the back wall above the arms. Two sets, built by the same code:
#   "Spring pen cartridge (straight)"        9.5 mm pen: frame #17 + carriage #18, parked 160 mm right of the brush set
#   "Spring pen cartridge 11 mm (straight)"  11 mm pen: frame #17b + carriage #18b, parked 230 mm right. Same pen axis
#     (= the brush axis, so the tool position is the same); the frame has a 2.5 mm deep recess in the spine behind the
#     carriage and the carriage a closed 1.2 mm wall behind the bore, so the carriage runs 2.15 mm from the back wall.
# v15: frame bottom / arm tops flush with the back plate (prints on its back without supports); bearing pocket 7.25;
# 45 deg cone above each bearing instead of a flat shoulder (it sagged when printed); pin hole above it 4.0.
# Frame (one print) + carriage (one print), 2 steel pins 3 x 50, one LM3UU per pin, springs 5.5 x 17.5 over the pins.
# Everything is held like the pen: an M3 screw from the front pushing on it + a captive M3 nut in a slot that slides
# in from the side. Pen: 2 x M3 x 8 (nuts from the right). Each pin: one M3 x 8 in the shelf (bottom) and one in the
# arm (top), nuts from the outside. Each bearing: plain 7.1 mm pocket from below up to a shoulder, one M3 x 10 from
# the front of the carriage, nut from the outside. No press fits, no ribs, no self-tapping.
#
# Driven by user parameters "sp_*" (heights incl. every clamp screw height, thicknesses, hole / pocket diameters,
# depths, nut slot size, travel, ...): Modify > Change Parameters and the timeline rebuilds. Plan positions (pin
# spacing 25, outlines, nut slot positions in y) are plain sketch geometry.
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
PARK_DX = 208.0   # 21 Dec 2026 layout (was 160)
FRAME_NAME, CAR_NAME, HW_NAME = "Spring pen frame", "Spring pen carriage", "Spring pen hardware (reference)"
PEN_EXPR, PEN_HOLE_EXPR = "pen_d_95 + pen_clear", "sp_pen_hole"
RECESS_Y = None                 # 11 mm frame: spine face behind the carriage (normal face -22)
RECESS_X = 19.0
SPINE_CHECK_Y = -20.0
CHECK_SUFFIX = ""
PEN_DY = 0.0                    # pen hole this far behind the pin / brush axis (11 mm set: 2, v19)
PEN_CHANNEL_X = 6.5             # 11 mm frame: pen channel in the back wall above the arms
FOUR = False                    # carriage with 2 bearings per side (#18c)
SWAP = False                    # v24: swap tool (swap back plate + dovetail hooks) + front station
SWAP_V = 1                      # v25: 2 = neck + bolt-on hook plates + fence station
SRC_NAME = "Tool cartridge"     # component whose back plate the frame starts from
DOCK_NAME = "Brush dock"        # dock used in the interference check (None: checked in CadQuery instead)
SPINE_H_EXPR = "bh_cart_h"      # spine height above sp_z_bot (swap plate: 58 mm, to z 62)
TOP_Z = 58.0                    # expected top of the frame
CAR_LABEL, FRAME_LABEL = "9.8", "12"   # engraved hole diameters: carriage pen hole (front) / frame shelf pen hole (shelf front)
CAR_LABEL_H, FRAME_LABEL_H, LABEL_DEPTH = 5.0, 4.0, 0.6

# plan geometry (holder frame, mm)
AX, AY = 0.0, -28.5
ROD_X = 12.5
PF = -17.5                      # front face of the back plate (= -(bh_dock_t + bh_cart_t))
SPINE_Y, ARM_Y = -22.0, -36.0
ARM_X = (6.0, 22.0)
GUS_X = (19.0, 22.0)
BOLT_XZ = (-15.6, 16.0)
NOTCH_X = -6.5
CONE_TIPS = ((8.0, 25.0), (-2.0, 51.0))
CAR_X, YF, CAR_YB = 18.0, -40.0, -23.0
BUMPS = ((6.6, 9.0), (16.2, 18.0))
BUMP_Y = (-34.0, -24.0)
NUT_HALF = 6.35 / 2 + 0.2       # nut slot reaches this far past the screw axis on the closed side
PIN_NUT_R0, BEAR_NUT_R0, PEN_NUT_R0 = 2.9, 4.85, 6.2
CONE_TAPER = "-45 deg"          # narrowing cut    # nut slot starts this far in front of the axis
OLD_PARAMS = ("sp_rib_w", "sp_rib_interf", "sp_lead_in", "sp_lead_in_l", "sp_ret_pilot", "sp_ret_depth",
              "sp_head_recess", "sp_bs_cb", "sp_bs_pilot", "sp_bs_pilot_depth")

PARAMS = [  # name, expression, comment
    ("sp_z_bot", "bh_ledge_h", "spring pen: bottom of the back plate / spine"),
    ("sp_shelf_t", "8 mm", "spring pen: shelf thickness (8 so an M3 nut fits across it)"),
    ("sp_shelf_drop", "0 mm", "spring pen: shelf bottom this far below the back plate (0 = flush, prints flat)"),
    ("sp_shelf_hole", "3.15 mm", "spring pen: pin hole in the shelf (slip fit)"),
    ("sp_shelf_hole_depth", "5.5 mm", "spring pen: pin hole depth in the shelf (pin bottom = carriage bottom - this)"),
    ("sp_poke_d", "1.5 mm", "spring pen: push-out hole under each pin"),
    ("sp_arm_t", "8 mm", "spring pen: top arm thickness (8 so an M3 nut fits across it)"),
    ("sp_arm_hole", "3.2 mm", "spring pen: pin hole in the arm (slip fit)"),
    ("sp_pen_hole", "12 mm", "spring pen: pen hole in the shelf"),
    ("sp_cone_tip_clear", "2.4 mm", "spring pen: clearance for the dock cone tips in the spine front"),
    ("sp_bolt_pocket_d", "19 mm", "spring pen: pocket for the Ender carriage bolt head (13 + 2 x 3)"),
    ("pen_d_11", "11 mm", "spring pen: pen diameter for the 11 mm set (#17b / #18b)"),
    ("sp_pen_hole_18c", "10 mm", "spring pen: pen hole of carriage #18d (exactly 10.0)"),
    ("sp_bear4_screw_z1", "sp_z_car0 + sp_bear_l / 2", "spring pen #18c: clamp screw of the lower bearing"),
    ("sp_bear4_screw_z2", "sp_z_car0 + sp_bear_l * 1.5", "spring pen #18c: clamp screw of the upper bearing"),
    ("sp_bear_l", "10 mm", "spring pen: LM3UU length"),
    ("sp_bear_od", "7 mm", "spring pen: LM3UU outer diameter"),
    ("sp_bear_pocket", "7.5 mm", "spring pen: bearing pocket (slip fit from below; the clamp screw holds it; 7.1 and 7.25 printed too snug)"),
    ("sp_bear_below", "9 mm", "spring pen: bearing bottom above the carriage bottom"),
    ("sp_floor", "2 mm", "spring pen: plastic between bearing top and spring pocket floor"),
    ("sp_pin_clear", "4 mm", "spring pen: pin hole through the carriage floor (the 45 deg cone above the bearing narrows to this)"),
    ("sp_spring_l", "17.5 mm", "spring pen: spring free length"),
    ("sp_spring_pocket_d", "6.2 mm", "spring pen: spring pocket diameter (spring 5.5 OD)"),
    ("sp_spring_pocket_depth", "8 mm", "spring pen: spring pocket depth"),
    ("sp_preload", "0.5 mm", "spring pen: spring preload at rest"),
    ("sp_travel", "6 mm", "spring pen: upward travel until the stop bumps hit the arms"),
    ("sp_clamp_hole", "3.4 mm", "spring pen: M3 clamp screw clearance hole (all clamps)"),
    ("sp_nut_w", "5.8 mm", "spring pen: M3 nut slot height (5.5 AF + 0.3; 6.2 was too loose)"),
    ("sp_nut_t", "3 mm", "spring pen: M3 nut slot thickness (2.4 + 0.6; 2.6 printed too tight)"),
    ("sp_pin_l", "50 mm", "spring pen: steel pin length (check only)"),
    # derived heights
    ("sp_z_car0", "sp_z_bot - sp_shelf_drop + sp_shelf_t", "spring pen: shelf top = carriage bottom (at rest)"),
    ("sp_z_shelf0", "sp_z_car0 - sp_shelf_t", "spring pen: shelf bottom"),
    ("sp_z_seat", "sp_z_car0 + sp_bear_below", "spring pen: bearing bottom (bearing goes up to a shoulder)"),
    ("sp_z_pocket", "sp_z_seat + sp_bear_l + sp_floor", "spring pen: spring pocket floor"),
    ("sp_z_car1", "sp_z_pocket + sp_spring_pocket_depth", "spring pen: carriage top"),
    ("sp_z_arm", "sp_z_pocket + sp_spring_l - sp_preload", "spring pen: arm underside"),
    ("sp_z_arm_top", "sp_z_arm + sp_arm_t", "spring pen: arm top"),
    ("sp_bump_h", "sp_z_arm - sp_z_car1 - sp_travel", "spring pen: stop bump height"),
    # clamp screw heights
    ("sp_pin_screw_z1", "sp_z_shelf0 + sp_shelf_t / 2", "spring pen: pin clamp screw in the shelf (bottom)"),
    ("sp_pin_screw_z2", "sp_z_arm + sp_arm_t / 2", "spring pen: pin clamp screw in the arm (top)"),
    ("sp_bear_screw_z", "sp_z_seat + sp_bear_l / 2", "spring pen: bearing clamp screw"),
    ("sp_pen_screw_z1", "sp_z_car0 + 4 mm", "spring pen: lower pen clamp screw"),
    ("sp_pen_screw_z2", "sp_z_car0 + 25 mm", "spring pen: upper pen clamp screw"),
]


VARIANTS = [
    {},   # 9.5 mm (the defaults above)
    dict(NAME="Spring pen cartridge 11 mm (straight)", HW_STEP=os.path.join(BASE, "fusion", "spring_pen_cartridge_11mm.step"),
         PARK_DX=272.0, FRAME_NAME="Spring pen frame 11 mm", CAR_NAME="Spring pen carriage 11 mm",
         HW_NAME="Spring pen hardware 11 mm (reference)", PEN_EXPR="pen_d_11 + pen_clear", PEN_HOLE_EXPR="pen_d_11 + 2 mm",
         PEN_NUT_R0=6.95, CAR_YB=-28.5 + 11.3 / 2 + 1.2, ARM_X=(7.0, 22.0), BUMPS=((7.2, 9.2), (16.2, 18.0)),
         RECESS_Y=-19.5, SPINE_CHECK_Y=-18.6, CHECK_SUFFIX="_11mm", PEN_DY=2.0, CAR_LABEL="11.3", FRAME_LABEL="13"),
    dict(NAME="Spring pen cartridge 10 mm hole (straight)", HW_STEP=os.path.join(BASE, "fusion", "spring_pen_cartridge_10mm_hole.step"),
         PARK_DX=336.0, FRAME_NAME="Spring pen frame 11 mm (for the 10 mm hole set)", CAR_NAME="Spring pen carriage 10 mm hole",
         HW_NAME="Spring pen hardware 10 mm hole (reference)", PEN_EXPR="sp_pen_hole_18c", PEN_HOLE_EXPR="pen_d_11 + 2 mm",
         PEN_NUT_R0=6.3, CAR_YB=-21.65, ARM_X=(7.0, 22.0), BUMPS=((7.2, 9.2), (16.2, 18.0)),
         RECESS_Y=-19.5, SPINE_CHECK_Y=-18.6, CHECK_SUFFIX="_10mm", PEN_DY=2.0, FOUR=False, CAR_LABEL="10", FRAME_LABEL="13"),
    dict(NAME="Spring pen swap tool + front station", HW_STEP=os.path.join(BASE, "fusion", "spring_pen_cartridge_10mm_hole.step"),
         PARK_DX=380.0, FRAME_NAME="Spring pen swap frame", CAR_NAME="Spring pen carriage 10 mm hole (swap tool)",
         HW_NAME="Spring pen hardware swap tool (reference)", PEN_EXPR="sp_pen_hole_18c", PEN_HOLE_EXPR="pen_d_11 + 2 mm",
         PEN_NUT_R0=6.3, CAR_YB=-21.65, ARM_X=(7.0, 22.0), BUMPS=((7.2, 9.2), (16.2, 18.0)),
         RECESS_Y=-19.5, SPINE_CHECK_Y=-18.6, CHECK_SUFFIX="_swap", PEN_DY=2.0, FOUR=False, CAR_LABEL="10", FRAME_LABEL="13",
         SWAP=True, SRC_NAME="Swap tool", DOCK_NAME=None, SPINE_H_EXPR="58 mm", TOP_Z=62.0, CONE_TIPS=()),
    dict(NAME="Spring pen swap tool, 2 hooks", HW_STEP=os.path.join(BASE, "fusion", "spring_pen_cartridge_10mm_hole.step"),
         PARK_DX=655.0, FRAME_NAME="Spring pen swap frame, 2 hooks", CAR_NAME="Spring pen carriage 10 mm hole (swap tool, 2 hooks)",
         HW_NAME="Spring pen hardware swap tool, 2 hooks (reference)", PEN_EXPR="sp_pen_hole_18c", PEN_HOLE_EXPR="pen_d_11 + 4 mm",
         PEN_NUT_R0=6.3, CAR_YB=-21.65, ARM_X=(7.0, 22.0), BUMPS=((7.2, 9.2), (16.2, 18.0)),
         RECESS_Y=-19.5, SPINE_CHECK_Y=-18.6, CHECK_SUFFIX="_swap4", PEN_DY=2.0, FOUR=False, CAR_LABEL="10", FRAME_LABEL="15",
         SWAP=True, SWAP_V=4, STATION_NAME=None),
    dict(NAME="Spring pen swap tool, 1 hook + station", HW_STEP=os.path.join(BASE, "fusion", "spring_pen_cartridge_10mm_hole.step"),
         PARK_DX=591.0, FRAME_NAME="Spring pen swap frame, 1 hook", CAR_NAME="Spring pen carriage 10 mm hole (swap tool, 1 hook)",
         HW_NAME="Spring pen hardware swap tool, 1 hook (reference)", PEN_EXPR="sp_pen_hole_18c", PEN_HOLE_EXPR="pen_d_11 + 2 mm",
         PEN_NUT_R0=6.3, CAR_YB=-21.65, ARM_X=(7.0, 22.0), BUMPS=((7.2, 9.2), (16.2, 18.0)),
         RECESS_Y=-19.5, SPINE_CHECK_Y=-18.6, CHECK_SUFFIX="_swap3", PEN_DY=2.0, FOUR=False, CAR_LABEL="10", FRAME_LABEL="13",
         SWAP=True, SWAP_V=3,
         STATION_NAME="Spring pen swap station, 1 hook"),
]
# v25 fence + bolt-on hook plates (SWAP_V = 2): designed but replaced by the 1-hook version before it was built; kept here, not run
UNBUILT_VARIANTS = [
    dict(NAME="Spring pen swap tool v2 + fence station", HW_STEP=os.path.join(BASE, "fusion", "spring_pen_cartridge_10mm_hole.step"),
         PARK_DX=480.0, FRAME_NAME="Spring pen swap frame v2", CAR_NAME="Spring pen carriage 10 mm hole (swap tool v2)",
         HW_NAME="Spring pen hardware swap tool v2 (reference)", PEN_EXPR="sp_pen_hole_18c", PEN_HOLE_EXPR="pen_d_11 + 2 mm",
         PEN_NUT_R0=6.3, CAR_YB=-21.65, ARM_X=(7.0, 22.0), BUMPS=((7.2, 9.2), (16.2, 18.0)),
         RECESS_Y=-19.5, SPINE_CHECK_Y=-18.6, CHECK_SUFFIX="_swap2", PEN_DY=2.0, FOUR=False, CAR_LABEL="10", FRAME_LABEL="13",
         SWAP=True, SWAP_V=2, SRC_NAME="Swap tool", DOCK_NAME=None, SPINE_H_EXPR="58 mm", TOP_Z=62.0, CONE_TIPS=(),
         STATION_NAME="Spring pen swap station v2"),
]
# swap hooks + station (holder frame with the head at the parking spot, nozzle Y = 0)
HOOK_X = (22.0, 28.0)
HOOK_NECK_Y, HOOK_HEAD_Y, HOOK_Y0 = -52.0, -56.0, -13.5
HOOK_DT = 4.0
ST_PL, ST_SLIDE = 0.6, 10.0
ST_Y0, ST_Y1 = -48.0, -60.0
ST_LIP_Y, ST_CAV_Y = HOOK_NECK_Y + ST_PL, HOOK_HEAD_Y - ST_PL
ST_WEB_Y = (-64.0, -56.0)
EXT_Y, EXT_TOP, EXT_DEPTH = -60.5, 14.1, 20.0
ST_BASE_T = 5.0
ST_BOLT_Y = EXT_Y - EXT_DEPTH / 2
STATION_NAME = "Spring pen swap station"
# v25 (SWAP_V = 2): necks + bolt-on hook plates, fence station (same numbers as spring_pen_cartridge.py v25)
NECK_X, NECK_C, NECK_Y = (22.0, 31.0), 26.5, (-55.0, -13.5)
HP_W, HP_HALF_H, HP_T, HP_BACK, HP_SOCKET = 14.0, 13.0, 6.0, -53.0, 0.2
HS_NUT_R0 = 19.5                # hook screw nut slot y -51 .. -48 (AY - r0 - t .. AY - r0)
HOOKS_STEP = os.path.join(BASE, "fusion", "spring_pen_swap_hooks.step")
HP_NAME = "Swap hook plate"
S2_SLIDE, S2_PL, S2_FB, S2_BASE_T, S2_F = 18.0, 1.5, -46.0, 5.0, 2.0
# v26 (SWAP_V = 3): one central dovetail hook (same numbers as spring_pen_cartridge.py v26)
H3_X, H3_BRIDGE_Y, H3_NECK_Y, H3_HEAD_Y, H3_DT, H3_ACCESS = (-9.0, 9.0), (-44.0, -36.0), -52.0, -56.0, 4.0, "6.5 mm"
H4_Z = (-0.5, 7.5)              # v28: lower hook neck (the bridge runs from H4_Z[0] up to the shelf top)
S3_PL, S3_Y0, S3_F, S3_WEB_Y = 1.5, -46.0, 2.0, (-64.0, -55.0)
DEFAULTS = {k: globals()[k] for k in set().union(*[set(v) for v in VARIANTS + UNBUILT_VARIANTS])}


OLD_ASSEMBLIES = ("Spring pen cartridge 10.25 mm, 4 bearings (straight)",     # replaced by the 10 mm hole version (v22)
                  "Spring pen cartridge 10 mm hole, 4 bearings (straight)")   # v23: back to 1 bearing per side (too much friction)


def run(context):
    app = adsk.core.Application.get()
    if not app.activeDocument.name.startswith("Acrylic card painting fixture"):
        raise Exception("Wrong document " + app.activeDocument.name)
    root = adsk.fusion.Design.cast(app.activeProduct).rootComponent
    for o in list(root.occurrences):
        if o.component.name in OLD_ASSEMBLIES:
            o.deleteMe()
    for v in VARIANTS:
        globals().update(DEFAULTS)
        globals().update(v)
        print("=====", NAME)
        build(context)
    globals().update(DEFAULTS)


def build(context):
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
    for n, e, cm in PARAMS:
        p = up.itemByName(n)
        if p:
            p.expression = e
            p.comment = cm
        else:
            up.add(n, vi(e), "mm", cm)
    for n in OLD_PARAMS:
        p = up.itemByName(n)
        if p:
            p.deleteMe()
    V = lambda expr: um.evaluateExpression(expr, "mm") * 10    # mm
    occ = {o.component.name: o for o in root.occurrences}
    tc = occ["Tool cartridge"]          # placement of the holder frame
    src = occ[SRC_NAME]                 # back plate source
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
    if SWAP and SWAP_V != 4:
        so = pc.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        sc = so.component
        sc.name = STATION_NAME
    if SWAP and SWAP_V == 2:
        ho = pc.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        hc = ho.component
        hc.name = HP_NAME
        mt = adsk.core.Matrix3D.create()
        mt.translation = adsk.core.Vector3D.create(-2 * NECK_C / 10, 0, 0)
        pc.occurrences.addExistingComponent(hc, mt)
        n1 = pc.occurrences.count
        app.importManager.importToTarget(app.importManager.createSTEPImportOptions(HOOKS_STEP), pc)
        hko = pc.occurrences.item(n1)
        hko.component.name = "Swap hook screws + nuts (reference)"
        for ch in list(hko.component.occurrences):
            if ch.component.name.startswith("Hook plates"):
                ch.deleteMe()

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

    def ext(c, body, s, op, expr, axis, positive, nm, profs=None, taper=None):
        col = adsk.core.ObjectCollection.create()
        for p in (profs if profs is not None else s.profiles):
            col.add(p)
        ef = c.features.extrudeFeatures
        inp = ef.createInput(col, op)
        if taper:
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi(expr)), direc(s, axis, positive), vi(taper))
        else:
            inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi(expr)), direc(s, axis, positive))
        if body is not None:
            inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = nm
        s.isLightBulbOn = False
        return f

    J, C, NB = OPS.JoinFeatureOperation, OPS.CutFeatureOperation, OPS.NewBodyFeatureOperation

    def clamp_holes(c, body, y_face, holes, nm):
        # holes = [(x, zexpr)], M3 clearance from the front face to the axis line y = AY. Each hole centre is
        # dimensioned from the sketch origin (z = its parameter, x = fixed), or aligned with an earlier hole that
        # has the same z / x (Fusion refuses a second identical dimension from the origin).
        pl = plane(c, "xz", "%.3f mm" % y_face, nm + " plane")
        s = sk(c, pl, nm)
        RO = adsk.fusion.DimensionOrientations
        GC = s.geometricConstraints
        org = s.originPoint
        by_z, by_x = {}, {}
        for (x, ze) in holes:
            z = V(ze)
            pt = sp(s, x, y_face, z)
            ci = s.sketchCurves.sketchCircles.addByCenterRadius(pt, V("sp_clamp_hole") / 20)
            cp = ci.centerSketchPoint
            dz = sp(s, x, y_face, z + 1)
            vert = abs(dz.y - pt.y) > abs(dz.x - pt.x)          # model z runs along the sketch's y
            tp = adsk.core.Point3D.create(pt.x + 0.7, pt.y - 0.7, 0)
            if ze in by_z:
                (GC.addHorizontalPoints if vert else GC.addVerticalPoints)(by_z[ze], cp)
            else:
                d = s.sketchDimensions.addDistanceDimension(org, cp, RO.VerticalDimensionOrientation if vert else RO.HorizontalDimensionOrientation, tp)
                d.parameter.expression = ze
                by_z[ze] = cp
            kx = round(x, 3)
            if kx in by_x:
                (GC.addVerticalPoints if vert else GC.addHorizontalPoints)(by_x[kx], cp)
            elif abs(x) > 0.01:
                d = s.sketchDimensions.addDistanceDimension(org, cp, RO.HorizontalDimensionOrientation if vert else RO.VerticalDimensionOrientation, tp)
                d.parameter.expression = "%.3f mm" % abs(x)
                by_x[kx] = cp
            else:
                (GC.addVerticalPoints if vert else GC.addHorizontalPoints)(org, cp)
                by_x[kx] = cp
            d = s.sketchDimensions.addDiameterDimension(ci, adsk.core.Point3D.create(pt.x + 0.5, pt.y + 0.5, 0))
            d.parameter.expression = "sp_clamp_hole"
        ext(c, body, s, C, "%.3f mm" % (AY - y_face), "y", True, nm)

    def engrave(c, body, y_face, x, zexpr, txt, h, nm):
        # text on a front face (y = y_face, facing -y), reading left to right from the front, cut LABEL_DEPTH deep
        pl = plane(c, "xz", "%.3f mm" % y_face, nm + " plane")
        s = sk(c, pl, nm)
        z = V(zexpr)
        a = sp(s, x - 10, y_face, z - h / 2 - 0.5)
        b = sp(s, x + 10, y_face, z + h / 2 + 0.5)
        ti = s.sketchTexts.createInput2(txt, h / 10)
        ti.setAsMultiLine(a, b, adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        ti.fontName = "Arial"
        ti.textStyle = adsk.fusion.TextStyles.TextStyleBold
        st = s.sketchTexts.add(ti)
        # seen from the front (-y): sketch x must be model +x and sketch y model +z, else flip the text
        zdir = sp(s, x, y_face, z + 1)
        z0 = sp(s, x, y_face, z)
        xdir = sp(s, x + 1, y_face, z)
        if (zdir.y - z0.y) < 0:
            st.isVerticalFlip = not st.isVerticalFlip
        if (xdir.x - z0.x) < 0:
            st.isHorizontalFlip = not st.isHorizontalFlip
        ef = c.features.extrudeFeatures
        inp = ef.createInput(st, OPS.CutFeatureOperation)
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(vi("%.2f mm" % LABEL_DEPTH)), direc(s, "y", True))
        inp.participantBodies = [body]
        f = ef.add(inp)
        f.name = nm
        s.isLightBulbOn = False
        return f

    def nut_slots(c, body, zexpr, slots, nm):
        # slots = [(x_axis, r0, x_out)]: M3 nut slot in front of an axis, open towards x_out
        pl = plane(c, "xy", "%s - sp_nut_w / 2" % zexpr, nm + " plane")
        z = V(zexpr) - V("sp_nut_w") / 2
        s = sk(c, pl, nm)
        t = V("sp_nut_t")
        for slot in slots:
            xa, r0, xo = slot[:3]
            ay = slot[3] if len(slot) > 3 else AY
            x0, x1 = (xa - NUT_HALF, xo) if xo > xa else (xo, xa + NUT_HALF)
            rect(s, sp(s, x0, ay - r0 - t, z), sp(s, x1, ay - r0, z))
        ext(c, body, s, C, "sp_nut_w", "z", True, nm)

    # ================= FRAME =================
    pl = plane(fc, "xy", "-10 mm", "SP frame: below")
    s = sk(fc, pl, "SP frame: front of the plate")
    rect(s, sp(s, -60, -80, -10), sp(s, 60, PF, -10))
    ext(fc, fbody, s, C, "100 mm", "z", True, "SP frame: cut the brush cartridge back to its plate")

    pl_bot = plane(fc, "xy", "sp_z_bot", "SP frame: plate bottom")
    zb = V("sp_z_bot")
    s = sk(fc, pl_bot, "SP frame: spine")
    rect(s, sp(s, -24, SPINE_Y, zb), sp(s, 24, PF, zb))
    ext(fc, fbody, s, J, SPINE_H_EXPR, "z", True, "SP frame: solid spine over the whole plate")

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

    pl_sh0 = plane(fc, "xy", "sp_z_shelf0", "SP frame: shelf bottom")
    zs0 = V("sp_z_shelf0")
    s = sk(fc, pl_sh0, "SP frame: shelf")
    rect(s, sp(s, -22, ARM_Y, zs0), sp(s, 22, SPINE_Y, zs0))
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
    if RECESS_Y is not None:
        s = sk(fc, pl_shelf, "SP frame: recess behind the carriage")
        rect(s, sp(s, -RECESS_X, SPINE_Y - 1, zc0), sp(s, RECESS_X, RECESS_Y, zc0))
        ext(fc, fbody, s, C, "sp_z_arm - sp_z_car0", "z", True, "SP frame: recess in the spine behind the carriage (keeps it off the back wall)")
    if PEN_DY:
        s = sk(fc, pl_arm, "SP frame: pen channel above the arms")
        rect(s, sp(s, -PEN_CHANNEL_X, SPINE_Y - 1, za), sp(s, PEN_CHANNEL_X, RECESS_Y, za))
        ext(fc, fbody, s, C, "sp_arm_t + %.1f mm" % (TOP_Z - 58.0 + 1.0), "z", True, "SP frame: pen channel in the back wall above the arms")
    s = sk(fc, pl_shelf, "SP frame: pin holes in the shelf")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zc0), "sp_shelf_hole")
    ext(fc, fbody, s, C, "sp_shelf_hole_depth", "z", False, "SP frame: pin holes in the shelf (blind)")
    s = sk(fc, pl_sh0, "SP frame: push-out holes + pen hole")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zs0), "sp_poke_d")
    circle(s, sp(s, AX, AY + PEN_DY, zs0), PEN_HOLE_EXPR)
    ext(fc, fbody, s, C, "sp_shelf_t", "z", True, "SP frame: push-out holes + pen hole")
    if SWAP and SWAP_V == 4:
        # v29 (#19e): the shelf pen hole is horizontal in the print (frame on its back) and its front sagged shut, so the
        # pen rubbed it: now 15 mm with a 45 deg teardrop roof towards the front (-y), flat-topped 1 mm past the circle
        _r = V("pen_d_11") / 2 + 2.0
        _t, _py = _r * math.sqrt(0.5), AY + PEN_DY
        _flat, _hw = _py - _r - 1.0, _r * math.sqrt(2) - (_r + 1.0)
        s = sk(fc, pl_sh0, "SP frame: teardrop roof of the shelf pen hole")
        poly(s, [sp(s, AX + _t, _py - _t, zs0), sp(s, AX + _hw, _flat, zs0), sp(s, AX - _hw, _flat, zs0), sp(s, AX - _t, _py - _t, zs0), sp(s, AX, _py, zs0)])
        ext(fc, fbody, s, C, "sp_shelf_t", "z", True, "SP frame: teardrop roof of the shelf pen hole (prints without sagging)")
    pl_top = plane(fc, "xy", "sp_z_arm_top", "SP frame: arm top")
    zt = V("sp_z_arm_top")
    s = sk(fc, pl_top, "SP frame: pin holes in the arms")
    for sx in (-1, 1):
        circle(s, sp(s, sx * ROD_X, AY, zt), "sp_arm_hole")
    ext(fc, fbody, s, C, "sp_arm_t", "z", False, "SP frame: pin holes through the arms")
    clamp_holes(fc, fbody, ARM_Y, [(sx * ROD_X, ze) for ze in ("sp_pin_screw_z1", "sp_pin_screw_z2") for sx in (-1, 1)],
                "SP frame: pin clamp screw holes (M3, from the front)")
    for k, ze in enumerate(("sp_pin_screw_z1", "sp_pin_screw_z2")):
        inner = SWAP and SWAP_V == 1 and k == 1      # swap tool: the hook necks cover the outside of the arms, so the arm nuts go in from the inside
        nut_slots(fc, fbody, ze, [(sx * ROD_X, PIN_NUT_R0, sx * ((ARM_X[0] - 1) if inner else (ARM_X[1] + 1))) for sx in (-1, 1)],
                  "SP frame: pin clamp nut slots %s (from the %s)" % (("bottom", "top")[k], "inside" if inner else "sides"))
    if CONE_TIPS:
        s = sk(fc, pl_pf, "SP frame: dock cone tip clearance")
        for (x, z) in CONE_TIPS:
            circle(s, sp(s, x, PF, z), "sp_cone_tip_clear")
        ext(fc, fbody, s, C, "0.9 mm", "y", False, "SP frame: clearance for the dock cone tips")
    if SWAP and SWAP_V not in (3, 4):
        # the swap plate is 24 wide: fill the 4 mm behind the spine on both sides so the frame lies flat on its back
        s = sk(fc, pl_pf, "SP swap: plate side fills")
        rect(s, sp(s, 12.0, PF, zb), sp(s, 24.0, PF, TOP_Z))
        rect(s, sp(s, -24.0, PF, 29.0), sp(s, -12.0, PF, TOP_Z))
        ext(fc, fbody, s, J, "bh_cart_t", "y", True, "SP swap: fill behind the spine beside the swap plate")
    if SWAP and SWAP_V == 2:
        # necks on the outside of the arms (arm height, y -13.5 .. -55); a flat hook plate is bolted on each neck end
        s = sk(fc, pl_arm, "SP swap v2: necks")
        for (x0, x1) in (NECK_X, (-NECK_X[1], -NECK_X[0])):
            rect(s, sp(s, x0, NECK_Y[0], za), sp(s, x1, NECK_Y[1], za))
        ext(fc, fbody, s, J, "sp_arm_t", "z", True, "SP swap v2: necks")
        hsz = za + V("sp_arm_t") / 2
        pn0 = plane(fc, "xz", "%.3f mm" % NECK_Y[0], "SP swap v2: neck end")
        s = sk(fc, pn0, "SP swap v2: hook screw holes")
        for sx in (-1, 1):
            circle(s, sp(s, sx * NECK_C, NECK_Y[0], hsz), "sp_clamp_hole")
        ext(fc, fbody, s, C, "10 mm", "y", True, "SP swap v2: hook screw holes (M3)")
        nut_slots(fc, fbody, "sp_z_arm + sp_arm_t / 2", [(sx * NECK_C, HS_NUT_R0, sx * (NECK_X[1] + 1)) for sx in (-1, 1)],
                  "SP swap v2: hook screw nut slots (from the outside)")
    if SWAP and SWAP_V in (3, 4):
        # one central dovetail hook on a bridge across the arm fronts (arm height)
        s = sk(fc, pl_arm, "SP swap 1 hook: bridge + neck")
        rect(s, sp(s, -ARM_X[1], H3_BRIDGE_Y[0], za), sp(s, ARM_X[1], H3_BRIDGE_Y[1], za))
        rect(s, sp(s, H3_X[0], H3_NECK_Y, za), sp(s, H3_X[1], H3_BRIDGE_Y[0], za))
        ext(fc, fbody, s, J, "sp_arm_t", "z", True, "SP swap 1 hook: bridge + neck")
        ph = plane(fc, "yz", "%.3f mm" % H3_X[0], "SP swap 1 hook: head plane")
        s = sk(fc, ph, "SP swap 1 hook: dovetail head")
        z0h, z1h = za, za + V("sp_arm_t")
        poly(s, [sp(s, H3_X[0], H3_NECK_Y, z0h), sp(s, H3_X[0], H3_HEAD_Y, z0h - H3_DT), sp(s, H3_X[0], H3_HEAD_Y, z1h + H3_DT), sp(s, H3_X[0], H3_NECK_Y, z1h)])
        ext(fc, fbody, s, J, "%.3f mm" % (H3_X[1] - H3_X[0]), "x", True, "SP swap 1 hook: dovetail head")
        pa = plane(fc, "xz", "%.3f mm" % H3_BRIDGE_Y[0], "SP swap 1 hook: bridge front")
        s = sk(fc, pa, "SP swap 1 hook: access holes")
        for sx in (-1, 1):
            circle(s, sp(s, sx * ROD_X, H3_BRIDGE_Y[0], V("sp_pin_screw_z2")), H3_ACCESS)
        ext(fc, fbody, s, C, "%.3f mm" % (H3_BRIDGE_Y[1] - H3_BRIDGE_Y[0]), "y", True, "SP swap 1 hook: access holes for the arm pin-clamp screws")
    if SWAP and SWAP_V == 4:
        # v28: second dovetail hook below, on a bridge across the shelf front that runs down to z -0.5
        plb = plane(fc, "xy", "%.3f mm" % H4_Z[0], "SP swap 2 hooks: lower bridge bottom")
        pbx = plane(fc, "yz", "%.3f mm" % -ARM_X[1], "SP swap 2 hooks: lower bridge side")
        s = sk(fc, pbx, "SP swap 2 hooks: lower bridge (shelf height + 45 deg wedge down to z -0.5)")
        yb0, yb1 = H3_BRIDGE_Y
        poly(s, [sp(s, -ARM_X[1], yb1, zc0), sp(s, -ARM_X[1], yb1, zb), sp(s, -ARM_X[1], yb1 - (zb - H4_Z[0]), H4_Z[0]),
                 sp(s, -ARM_X[1], yb0, H4_Z[0]), sp(s, -ARM_X[1], yb0, zc0)])
        ext(fc, fbody, s, J, "%.3f mm" % (2 * ARM_X[1]), "x", True, "SP swap 2 hooks: lower bridge (frame extension below the shelf)")
        s = sk(fc, plb, "SP swap 2 hooks: lower neck")
        rect(s, sp(s, H3_X[0], H3_NECK_Y, H4_Z[0]), sp(s, H3_X[1], H3_BRIDGE_Y[0], H4_Z[0]))
        ext(fc, fbody, s, J, "%.3f mm" % (H4_Z[1] - H4_Z[0]), "z", True, "SP swap 2 hooks: lower neck")
        ph2 = plane(fc, "yz", "%.3f mm" % H3_X[0], "SP swap 2 hooks: lower head plane")
        s = sk(fc, ph2, "SP swap 2 hooks: lower dovetail head")
        poly(s, [sp(s, H3_X[0], H3_NECK_Y, H4_Z[0]), sp(s, H3_X[0], H3_HEAD_Y, H4_Z[0] - H3_DT), sp(s, H3_X[0], H3_HEAD_Y, H4_Z[1] + H3_DT), sp(s, H3_X[0], H3_NECK_Y, H4_Z[1])])
        ext(fc, fbody, s, J, "%.3f mm" % (H3_X[1] - H3_X[0]), "x", True, "SP swap 2 hooks: lower dovetail head")
        pa2 = plane(fc, "xz", "%.3f mm" % H3_BRIDGE_Y[0], "SP swap 2 hooks: lower bridge front")
        s = sk(fc, pa2, "SP swap 2 hooks: lower access holes")
        for sx in (-1, 1):
            circle(s, sp(s, sx * ROD_X, H3_BRIDGE_Y[0], V("sp_pin_screw_z1")), H3_ACCESS)
        ext(fc, fbody, s, C, "%.3f mm" % (H3_BRIDGE_Y[1] - H3_BRIDGE_Y[0]), "y", True, "SP swap 2 hooks: access holes for the shelf pin-clamp screws")
    if SWAP and SWAP_V == 1:
        # dovetail hooks on the outside of the arms: neck (arm height) from the plate back face to y -52, head to -56
        s = sk(fc, pl_arm, "SP swap: hook necks")
        for (x0, x1) in (HOOK_X, (-HOOK_X[1], -HOOK_X[0])):
            rect(s, sp(s, x0, HOOK_NECK_Y, za), sp(s, x1, HOOK_Y0, za))
        ext(fc, fbody, s, J, "sp_arm_t", "z", True, "SP swap: hook necks")
        for i, x0 in enumerate((HOOK_X[0], -HOOK_X[1])):
            ph = plane(fc, "yz", "%.3f mm" % x0, "SP swap: hook head plane %d" % (i + 1))
            s = sk(fc, ph, "SP swap: dovetail head %d" % (i + 1))
            z0h, z1h = za, za + 8.0
            poly(s, [sp(s, x0, HOOK_NECK_Y, z0h), sp(s, x0, HOOK_HEAD_Y, z0h - HOOK_DT), sp(s, x0, HOOK_HEAD_Y, z1h + HOOK_DT), sp(s, x0, HOOK_NECK_Y, z1h)])
            ext(fc, fbody, s, J, "%.3f mm" % (HOOK_X[1] - HOOK_X[0]), "x", True, "SP swap: dovetail hook head %d" % (i + 1))

    # ================= CARRIAGE =================
    pc0 = plane(cc, "xy", "sp_z_car0", "SP carriage: bottom")
    s = sk(cc, pc0, "SP carriage: outline")
    rect(s, sp(s, -CAR_X, YF, zc0), sp(s, CAR_X, CAR_YB, zc0))
    ext(cc, None, s, NB, "sp_z_car1 - sp_z_car0", "z", True, "SP carriage: body")
    cbody = cc.bRepBodies.item(0)
    cbody.name = CAR_NAME
    pc1 = plane(cc, "xy", "sp_z_car1", "SP carriage: top")
    zc1 = V("sp_z_car1")
    s = sk(cc, pc1, "SP carriage: stop bumps")
    for (a, b) in BUMPS:
        for (x0, x1) in ((a, b), (-b, -a)):
            rect(s, sp(s, x0, BUMP_Y[0], zc1), sp(s, x1, BUMP_Y[1], zc1))
    ext(cc, cbody, s, J, "sp_bump_h", "z", True, "SP carriage: stop bumps")
    s = sk(cc, pc0, "SP carriage: pen bore")
    circle(s, sp(s, AX, AY + PEN_DY, zc0), PEN_EXPR)
    ext(cc, cbody, s, C, "sp_z_car1 - sp_z_car0", "z", True, "SP carriage: pen bore")
    zs = V("sp_z_seat")
    zcone = 0.0
    if FOUR:
        # 2 bearings per side, stacked from the carriage bottom in a straight bore; springs on 2 M3 washers on top
        s = sk(cc, pc0, "SP carriage: bearing bores (2 bearings each)")
        for sx in (-1, 1):
            circle(s, sp(s, sx * ROD_X, AY, zc0), "sp_bear_pocket")
        ext(cc, cbody, s, C, "sp_z_car1 - sp_z_car0 + sp_bump_h + 1 mm", "z", True, "SP carriage: straight bores for 2 x LM3UU + washers + spring (also through the edge of the stop bumps)")
        bzs = ("sp_bear4_screw_z1", "sp_bear4_screw_z2")
        clamp_holes(cc, cbody, YF, [(AX, "sp_pen_screw_z1"), (AX, "sp_pen_screw_z2")] + [(sx * ROD_X, bze) for bze in bzs for sx in (-1, 1)],
                    "SP carriage: pen + bearing clamp screw holes (M3, from the front)")
        for k, bze in enumerate(bzs):
            nut_slots(cc, cbody, bze, [(sx * ROD_X, BEAR_NUT_R0, sx * (CAR_X + 1)) for sx in (-1, 1)],
                      "SP carriage: bearing %d clamp nut slots (from the sides)" % (k + 1))
        t = V("sp_nut_t")
        pay = AY + PEN_DY
        s = sk(cc, pc0, "SP carriage: lower pen nut slot (from below)")
        rect(s, sp(s, AX - NUT_HALF, pay - PEN_NUT_R0 - t, zc0), sp(s, AX + NUT_HALF, pay - PEN_NUT_R0, zc0))
        ext(cc, cbody, s, C, "sp_pen_screw_z1 + sp_nut_w / 2 - sp_z_car0", "z", True, "SP carriage: lower pen nut slot (nut drops in from below)")
        s = sk(cc, pc1, "SP carriage: upper pen nut slot (from above)")
        rect(s, sp(s, AX - NUT_HALF, pay - PEN_NUT_R0 - t, zc1), sp(s, AX + NUT_HALF, pay - PEN_NUT_R0, zc1))
        ext(cc, cbody, s, C, "sp_z_car1 - sp_pen_screw_z2 + sp_nut_w / 2", "z", False, "SP carriage: upper pen nut slot (nut drops in from above)")
        return_values = None
    else:
        s = sk(cc, pc0, "SP carriage: bearing pockets")
        for sx in (-1, 1):
            circle(s, sp(s, sx * ROD_X, AY, zc0), "sp_bear_pocket")
        ext(cc, cbody, s, C, "sp_bear_below + sp_bear_l - (sp_bear_pocket - sp_bear_od) / 2", "z", True, "SP carriage: LM3UU pockets (slip fit, from below)")
        # 45 deg cone above each bearing (a flat shoulder sags when printed and blocks the pin); it starts where its
        # diameter equals the bearing OD = the bearing top, so the bearing stops exactly at sp_z_seat + sp_bear_l
        cone_expr = "sp_z_seat + sp_bear_l - (sp_bear_pocket - sp_bear_od) / 2"
        pcone = plane(cc, "xy", cone_expr, "SP carriage: cone start")
        zcone = V(cone_expr)
        s = sk(cc, pcone, "SP carriage: 45 deg cones above the bearings")
        for sx in (-1, 1):
            circle(s, sp(s, sx * ROD_X, AY, zcone), "sp_bear_pocket")
        ext(cc, cbody, s, C, "(sp_bear_pocket - sp_pin_clear) / 2", "z", True, "SP carriage: 45 deg cones above the bearings", taper=CONE_TAPER)
        zs = V("sp_z_seat")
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
        clamp_holes(cc, cbody, YF, [(AX, "sp_pen_screw_z1"), (AX, "sp_pen_screw_z2"), (-ROD_X, "sp_bear_screw_z"), (ROD_X, "sp_bear_screw_z")],
                    "SP carriage: pen + bearing clamp screw holes (M3, from the front)")
        for k, ze in enumerate(("sp_pen_screw_z1", "sp_pen_screw_z2")):
            nut_slots(cc, cbody, ze, [(AX, PEN_NUT_R0, CAR_X + 1, AY + PEN_DY)], "SP carriage: pen clamp nut slot %d (from the right)" % (k + 1))
        nut_slots(cc, cbody, "sp_bear_screw_z", [(sx * ROD_X, BEAR_NUT_R0, sx * (CAR_X + 1)) for sx in (-1, 1)],
                  "SP carriage: bearing clamp nut slots (from the sides)")

    if SWAP and SWAP_V == 4:
        engrave(fc, fbody, H3_HEAD_Y, AX, "%.3f mm" % ((H4_Z[0] + H4_Z[1]) / 2), FRAME_LABEL, FRAME_LABEL_H, "SP frame: label %s (front of the lower hook)" % FRAME_LABEL)
    else:
        engrave(fc, fbody, ARM_Y, AX, "sp_pin_screw_z1", FRAME_LABEL, FRAME_LABEL_H, "SP frame: label %s" % FRAME_LABEL)
    engrave(cc, cbody, YF, AX, "(sp_pen_screw_z1 + sp_pen_screw_z2) / 2", CAR_LABEL, CAR_LABEL_H, "SP carriage: label %s" % CAR_LABEL)
    if SWAP and SWAP_V == 2:
        # ================= HOOK PLATE (#21) =================  built at the right neck; the 2nd occurrence is moved -53 mm in x
        hm = za + V("sp_arm_t") / 2
        hz = (hm - HP_HALF_H, hm + HP_HALF_H)
        hx = (NECK_C - HP_W / 2, NECK_C + HP_W / 2)
        ph = plane(hc, "xz", "%.3f mm" % HP_BACK, "HP: bearing face")
        s = sk(hc, ph, "HP: outline")
        rect(s, sp(s, hx[0], HP_BACK, hz[0]), sp(s, hx[1], HP_BACK, hz[1]))
        ext(hc, None, s, NB, "%.3f mm" % HP_T, "y", False, "HP: plate")
        hbody = hc.bRepBodies.item(0)
        hbody.name = HP_NAME
        s = sk(hc, ph, "HP: socket for the neck end")
        rect(s, sp(s, NECK_X[0] - HP_SOCKET, HP_BACK, za - HP_SOCKET), sp(s, NECK_X[1] + HP_SOCKET, HP_BACK, za + V("sp_arm_t") + HP_SOCKET))
        ext(hc, hbody, s, C, "%.3f mm" % (HP_BACK - NECK_Y[0]), "y", False, "HP: socket (keys the plate on the neck end)")
        s = sk(hc, ph, "HP: screw hole")
        circle(s, sp(s, NECK_C, HP_BACK, hm), "sp_clamp_hole")
        ext(hc, hbody, s, C, "%.3f mm" % HP_T, "y", False, "HP: M3 screw hole")
        pf_ = plane(hc, "xz", "%.3f mm" % (HP_BACK - HP_T), "HP: front face")
        s = sk(hc, pf_, "HP: counterbore")
        circle(s, sp(s, NECK_C, HP_BACK - HP_T, hm), "6 mm")
        ext(hc, hbody, s, C, "3 mm", "y", True, "HP: counterbore (M3 head flush)")
        # ================= FENCE STATION (#20b) =================
        FF, FB = HP_BACK + S2_PL, S2_FB
        Z_TOP, Z_LOW = hz[1] + S2_PL + 3.5, hz[0] - S2_PL - 1.5
        FRONT_Y = FF - 10.5
        sweep = {sx: (sx * NECK_C - HP_W / 2 - S2_SLIDE - S2_PL, sx * NECK_C + HP_W / 2 + S2_PL) for sx in (-1, 1)}
        STX = (sweep[-1][0] - 5.0, sweep[1][1] + 8.0)
        zb_ = EXT_TOP + S2_BASE_T
        pb = plane(sc, "xy", "%.3f mm" % EXT_TOP, "ST: extrusion top")
        s = sk(sc, pb, "ST: base flange")
        rect(s, sp(s, STX[0], EXT_Y - EXT_DEPTH, EXT_TOP), sp(s, STX[1], FB, EXT_TOP))
        ext(sc, None, s, NB, "%.3f mm" % S2_BASE_T, "z", True, "ST: base flange")
        sbody = sc.bRepBodies.item(0)
        sbody.name = STATION_NAME
        pw = plane(sc, "xy", "%.3f mm" % zb_, "ST: base top")
        s = sk(sc, pw, "ST: fence")
        rect(s, sp(s, STX[0], FF, zb_), sp(s, STX[1], FB, zb_))
        ext(sc, sbody, s, J, "%.3f mm" % (Z_TOP - zb_), "z", True, "ST: fence")
        s = sk(sc, pw, "ST: lower front block")
        rect(s, sp(s, STX[0], FRONT_Y, zb_), sp(s, STX[1], FF, zb_))
        ext(sc, sbody, s, J, "%.3f mm" % (Z_LOW - zb_), "z", True, "ST: lower front block")
        pl_ = plane(sc, "xy", "%.3f mm" % Z_LOW, "ST: block top")
        s = sk(sc, pl_, "ST: end stops + ribs")
        for (x0, x1) in ((STX[0], sweep[-1][0] - 1.0), (sweep[-1][1], sweep[1][0] - 2.0), (sweep[1][1], STX[1])):
            rect(s, sp(s, x0, FRONT_Y, Z_LOW), sp(s, x1, FF, Z_LOW))
        ext(sc, sbody, s, J, "%.3f mm" % (Z_TOP - Z_LOW), "z", True, "ST: end stops + ribs (where no hook plate passes)")
        pfb = plane(sc, "xz", "%.3f mm" % FB, "ST: fence back")
        for sx in (-1, 1):
            nm = "left" if sx < 0 else "right"
            c = sx * NECK_C
            wx0, wx1 = c - HP_W / 2 - S2_SLIDE - S2_PL, c + HP_W / 2 - S2_SLIDE + S2_PL
            wz0, wz1 = hz[0] - S2_PL, hz[1] + S2_PL
            s = sk(sc, pfb, "ST: %s window" % nm)
            rect(s, sp(s, wx0, FB, wz0), sp(s, wx1, FB, wz1))
            ext(sc, sbody, s, C, "%.3f mm" % (FB - FF), "y", False, "ST: %s window (hook plate passes)" % nm)
            s = sk(sc, pfb, "ST: %s lead-in" % nm)
            rect(s, sp(s, wx0 - S2_F, FB, wz0 - S2_F), sp(s, wx1 + S2_F, FB, wz1 + S2_F))
            ext(sc, sbody, s, C, "%.3f mm" % S2_F, "y", False, "ST: %s lead-in funnel (45 deg)" % nm, taper=CONE_TAPER)
            nx0, nx1 = (NECK_X if sx > 0 else (-NECK_X[1], -NECK_X[0]))
            pn = plane(sc, "xy", "%.3f mm" % (za - S2_PL), "ST: %s neck slot bottom" % nm)
            s = sk(sc, pn, "ST: %s neck slot" % nm)
            rect(s, sp(s, nx0 - S2_SLIDE - S2_PL, FF - 1, za - S2_PL), sp(s, nx1 + S2_PL, FB + 1, za - S2_PL))
            ext(sc, sbody, s, C, "%.3f mm" % (V("sp_arm_t") + 2 * S2_PL), "z", True, "ST: %s neck slot" % nm)
        ST_BX = (STX[0] + 8.0, STX[1] - 8.0)
        s = sk(sc, pb, "ST: bolt holes")
        for bx in ST_BX:
            circle(s, sp(s, bx, ST_BOLT_Y, EXT_TOP), "5.5 mm")
        ext(sc, sbody, s, C, "%.3f mm" % (S2_BASE_T + 1), "z", True, "ST: M5 bolt holes")
    if SWAP and SWAP_V == 3:
        # ================= ONE-POCKET DOVETAIL STATION (#20c) =================
        hz0, hz1 = V("sp_z_arm"), V("sp_z_arm_top")
        LIP_Y, CAV_Y = H3_NECK_Y + S3_PL, H3_HEAD_Y - S3_PL
        Y1 = CAV_Y - 3.5
        SL3 = (H3_X[1] - H3_X[0]) + 2 * S3_PL + 1.0
        x0, x1 = H3_X[0] - S3_PL, H3_X[1] + S3_PL
        w0, w1 = x0 - SL3, x1 - SL3
        STX = (w0 - S3_F - 3.0, x1 + 4.0)
        STZ = (hz0 - H3_DT - S3_PL - 3.0, hz1 + H3_DT + S3_PL + 3.0)
        WZ = (hz0 - H3_DT - S3_PL, hz1 + H3_DT + S3_PL)
        pz = plane(sc, "xy", "%.3f mm" % STZ[0], "ST: block bottom")
        s = sk(sc, pz, "ST: pocket block")
        rect(s, sp(s, STX[0], Y1, STZ[0]), sp(s, STX[1], S3_Y0, STZ[0]))
        ext(sc, None, s, NB, "%.3f mm" % (STZ[1] - STZ[0]), "z", True, "ST: pocket block")
        sbody = sc.bRepBodies.item(0)
        sbody.name = STATION_NAME
        pw = plane(sc, "xy", "%.3f mm" % (EXT_TOP + ST_BASE_T), "ST: base top")
        s = sk(sc, pw, "ST: web")
        rect(s, sp(s, STX[0], S3_WEB_Y[0], EXT_TOP + ST_BASE_T), sp(s, STX[1], S3_WEB_Y[1], EXT_TOP + ST_BASE_T))
        ext(sc, sbody, s, J, "%.3f mm" % (STZ[0] - EXT_TOP - ST_BASE_T), "z", True, "ST: web")
        pb = plane(sc, "xy", "%.3f mm" % EXT_TOP, "ST: extrusion top")
        s = sk(sc, pb, "ST: base flange")
        rect(s, sp(s, STX[0], EXT_Y - EXT_DEPTH, EXT_TOP), sp(s, STX[1], S3_WEB_Y[1], EXT_TOP))
        ext(sc, sbody, s, J, "%.3f mm" % ST_BASE_T, "z", True, "ST: base flange")
        px = plane(sc, "yz", "%.3f mm" % w0, "ST: pocket start")
        s = sk(sc, px, "ST: dovetail cavity")
        dd = LIP_Y - CAV_Y
        poly(s, [sp(s, w0, LIP_Y, hz0 - S3_PL), sp(s, w0, CAV_Y, hz0 - S3_PL - dd), sp(s, w0, CAV_Y, hz1 + S3_PL + dd), sp(s, w0, LIP_Y, hz1 + S3_PL)])
        ext(sc, sbody, s, C, "%.3f mm" % (x1 - w0), "x", True, "ST: pocket (dovetail cavity)")
        pn = plane(sc, "xy", "%.3f mm" % (hz0 - S3_PL), "ST: neck slot bottom")
        s = sk(sc, pn, "ST: neck slot")
        rect(s, sp(s, w0, LIP_Y, hz0 - S3_PL), sp(s, x1, S3_Y0 + 1, hz0 - S3_PL))
        ext(sc, sbody, s, C, "%.3f mm" % (hz1 - hz0 + 2 * S3_PL), "z", True, "ST: neck slot between the lips")
        pwn = plane(sc, "xy", "%.3f mm" % WZ[0], "ST: window bottom")
        s = sk(sc, pwn, "ST: window")
        rect(s, sp(s, w0, CAV_Y, WZ[0]), sp(s, w1, S3_Y0 + 1, WZ[0]))
        ext(sc, sbody, s, C, "%.3f mm" % (WZ[1] - WZ[0]), "z", True, "ST: window (the hook comes in here)")
        pfb = plane(sc, "xz", "%.3f mm" % S3_Y0, "ST: back face")
        s = sk(sc, pfb, "ST: lead-in")
        rect(s, sp(s, w0 - S3_F, S3_Y0, WZ[0] - S3_F), sp(s, w1 + S3_F, S3_Y0, WZ[1] + S3_F))
        ext(sc, sbody, s, C, "%.3f mm" % S3_F, "y", False, "ST: lead-in chamfer round the window (45 deg)", taper=CONE_TAPER)
        ST_BX = (STX[0] + 8.0, STX[1] - 8.0)
        s = sk(sc, pb, "ST: bolt holes")
        for bx in ST_BX:
            circle(s, sp(s, bx, ST_BOLT_Y, EXT_TOP), "5.5 mm")
        ext(sc, sbody, s, C, "%.3f mm" % (ST_BASE_T + 1), "z", True, "ST: M5 bolt holes")
    if SWAP and SWAP_V == 1:
        # ================= FRONT STATION (#20) =================
        # one block per tool with two L-shaped pockets: window (the dovetail head comes in from behind), then +x ST_SLIDE
        # under the lips to the end stop. On the front top extrusion (2 x M5 + drop-in T-nuts).
        hz0, hz1 = V("sp_z_arm"), V("sp_z_arm_top")
        pkx = {1: (HOOK_X[0] - ST_PL, HOOK_X[1] + ST_PL), -1: (-HOOK_X[1] - ST_PL, -HOOK_X[0] + ST_PL)}
        STX = (pkx[-1][0] - ST_SLIDE - 3.0, pkx[1][1] + 3.0)
        STZ = (hz0 - HOOK_DT - ST_PL - 3.0, hz1 + HOOK_DT + ST_PL + 3.0)
        pz = plane(sc, "xy", "%.3f mm" % STZ[0], "ST: block bottom")
        s = sk(sc, pz, "ST: pocket block")
        rect(s, sp(s, STX[0], ST_Y1, STZ[0]), sp(s, STX[1], ST_Y0, STZ[0]))
        ext(sc, None, s, NB, "%.3f mm" % (STZ[1] - STZ[0]), "z", True, "ST: pocket block")
        sbody = sc.bRepBodies.item(0)
        sbody.name = STATION_NAME
        pw = plane(sc, "xy", "%.3f mm" % (EXT_TOP + ST_BASE_T), "ST: base top")
        s = sk(sc, pw, "ST: web")
        rect(s, sp(s, STX[0], ST_WEB_Y[0], EXT_TOP + ST_BASE_T), sp(s, STX[1], ST_WEB_Y[1], EXT_TOP + ST_BASE_T))
        ext(sc, sbody, s, J, "%.3f mm" % (STZ[0] - EXT_TOP - ST_BASE_T), "z", True, "ST: web")
        pb = plane(sc, "xy", "%.3f mm" % EXT_TOP, "ST: extrusion top")
        s = sk(sc, pb, "ST: base flange")
        rect(s, sp(s, STX[0], EXT_Y - EXT_DEPTH, EXT_TOP), sp(s, STX[1], ST_WEB_Y[1], EXT_TOP))
        ext(sc, sbody, s, J, "%.3f mm" % ST_BASE_T, "z", True, "ST: base flange")
        for sx in (-1, 1):
            x0, x1 = pkx[sx]
            w0, w1 = x0 - ST_SLIDE, x1 - ST_SLIDE
            nm = "left" if sx < 0 else "right"
            px = plane(sc, "yz", "%.3f mm" % w0, "ST: %s pocket start" % nm)
            s = sk(sc, px, "ST: %s dovetail cavity" % nm)
            dd = ST_LIP_Y - ST_CAV_Y
            poly(s, [sp(s, w0, ST_LIP_Y, hz0 - ST_PL), sp(s, w0, ST_CAV_Y, hz0 - ST_PL - dd), sp(s, w0, ST_CAV_Y, hz1 + ST_PL + dd), sp(s, w0, ST_LIP_Y, hz1 + ST_PL)])
            ext(sc, sbody, s, C, "%.3f mm" % (x1 - w0), "x", True, "ST: %s pocket (dovetail cavity)" % nm)
            pn = plane(sc, "xy", "%.3f mm" % (hz0 - ST_PL), "ST: %s neck slot bottom" % nm)
            s = sk(sc, pn, "ST: %s neck slot" % nm)
            rect(s, sp(s, w0, ST_LIP_Y, hz0 - ST_PL), sp(s, x1, ST_Y0 + 1, hz0 - ST_PL))
            ext(sc, sbody, s, C, "%.3f mm" % (hz1 - hz0 + 2 * ST_PL), "z", True, "ST: %s neck slot between the lips" % nm)
            pwn = plane(sc, "xy", "%.3f mm" % (hz0 - HOOK_DT - ST_PL), "ST: %s window bottom" % nm)
            s = sk(sc, pwn, "ST: %s window" % nm)
            rect(s, sp(s, w0, ST_CAV_Y, hz0 - HOOK_DT - ST_PL), sp(s, w1, ST_Y0 + 1, hz0 - HOOK_DT - ST_PL))
            ext(sc, sbody, s, C, "%.3f mm" % (hz1 - hz0 + 2 * HOOK_DT + 2 * ST_PL), "z", True, "ST: %s window (head comes in here)" % nm)
        s = sk(sc, pb, "ST: bolt holes")
        for bx in (STX[0] + 8.0, STX[1] - 8.0):
            circle(s, sp(s, bx, ST_BOLT_Y, EXT_TOP), "5.5 mm")
        ext(sc, sbody, s, C, "%.3f mm" % (ST_BASE_T + 1), "z", True, "ST: M5 bolt holes")
    if design.snapshots.hasPendingSnapshot:
        design.snapshots.add()
    design.computeAll()

    # ================= checks (mounted) =================
    fbody = fc.bRepBodies.item(0)
    cbody = cc.bRepBodies.item(0)
    fin = lambda x, y, z: fbody.pointContainment(P3(x, y, z)) == IN
    cin = lambda x, y, z: cbody.pointContainment(P3(x, y, z)) == IN
    zp, zcar1, zarm, ztop = V("sp_z_pocket"), V("sp_z_car1"), V("sp_z_arm"), V("sp_z_arm_top")
    pz1, pz2, bz = V("sp_pin_screw_z1"), V("sp_pin_screw_z2"), V("sp_bear_screw_z")
    BZS = (V("sp_bear4_screw_z1"), V("sp_bear4_screw_z2")) if FOUR else (bz,)
    ez1, ez2 = V("sp_pen_screw_z1"), V("sp_pen_screw_z2")
    zpin0 = zc0 - V("sp_shelf_hole_depth")
    zpin1 = zpin0 + V("sp_pin_l")
    t = V("sp_nut_t")
    chk = {
        "frame one body": fc.bRepBodies.count == 1,
        "carriage one body": cc.bRepBodies.count == 1,
        "pin covers both clamp screws": zpin0 <= pz1 - 1.5 + 1e-3 and zpin1 >= pz2 + 1.5 - 1e-3 and zpin1 <= ztop + 1e-3,
        "spine solid behind the pen": fin(0, SPINE_CHECK_Y, 30) and fin(-20, SPINE_CHECK_Y, 50) and fin(20, SPINE_CHECK_Y, 8),
        "pin hole open in shelf / arm": not fin(ROD_X, AY, zc0 - 1) and not fin(-ROD_X, AY, zarm + 1),
        "shelf floor under pin": fin(ROD_X + 1.0, AY, zpin0 - 1) and not fin(ROD_X, AY, zpin0 - 1),
        "bolt pocket open": not fin(BOLT_XZ[0], -15.5, BOLT_XZ[1]),
        "notch filled": fin(-10, -15.5, 27) and fin(-20, -15.5, 5),
        "nothing outside the plate width (swap: the hooks)": fbody.boundingBox.minPoint.x > -({1: 2.801, 2: 3.101, 3: 2.401, 4: 2.401}[SWAP_V] if SWAP else 2.401) and fbody.boundingBox.maxPoint.x < ({1: 2.801, 2: 3.101, 3: 2.401, 4: 2.401}[SWAP_V] if SWAP else 2.401),
        "frame bottom / top flush with the plate": abs(fbody.boundingBox.minPoint.z * 10 - (H4_Z[0] - H3_DT if (SWAP and SWAP_V == 4) else zb)) < 0.01 and abs(fbody.boundingBox.maxPoint.z * 10 - (V("sp_z_arm") + V("sp_arm_t") + H3_DT if (SWAP and SWAP_V in (3, 4)) else TOP_Z)) < 0.05,
        "swap: hooks (neck + dovetail head) present": (not SWAP) or SWAP_V != 1 or all(fin(sx * 25, -40, V("sp_z_arm") + 4) and fin(sx * 25, -55, V("sp_z_arm") - 2.5)
                                                                     and fin(sx * 25, -55, V("sp_z_arm") + 10.5) and not fin(sx * 25, -53, V("sp_z_arm") - 2.5) for sx in (-1, 1)),
        "cone: open at the bearing top, solid outside it 1 mm up, 4 mm hole stays open": FOUR or all(
            not cin(sx * ROD_X + 3.4, AY, zcone + 0.05) and cin(sx * ROD_X + 3.0, AY, zcone + 1.2) and not cin(sx * ROD_X + 1.9, AY, zcone + 1.2)
            and not cin(sx * ROD_X + 1.9, AY, zcone + 2.5) for sx in (-1, 1)),
        "pin clamp holes open": all(not fin(sx * ROD_X, ARM_Y + 0.5, z) and not fin(sx * ROD_X, AY - 2.0, z) for sx in (-1, 1) for z in (pz1, pz2)),
        "pin nut slots open to the side, wall to the pin hole": all(not fin(sx * (7.5 if (SWAP and SWAP_V == 1 and z == pz2) else 21.5), AY - PIN_NUT_R0 - t / 2, z) and not fin(sx * ROD_X, AY - PIN_NUT_R0 - t / 2, z)
                                                                    and fin(sx * (ROD_X + 2.0), AY - 2.2, z) for sx in (-1, 1) for z in (pz1, pz2)),
        "shelf / arm plastic around the nut slots": all(fin(sx * 15, AY - PIN_NUT_R0 - t / 2, z) for sx in (-1, 1) for z in (pz1 - 3.4, pz1 + 3.4, pz2 - 3.4, pz2 + 3.4)),
        "pen bore open": not cin(AX, AY + PEN_DY + 4.8, 25) and not cin(AX, AY + PEN_DY - 4.8, 25),
        "bearing pocket open from below, shoulder above": FOUR or not cin(ROD_X + 3.45, AY, zc0 + 1) and not cin(ROD_X + 3.45, AY, zs + 9) and cin(ROD_X + 3.45, AY, zs + V("sp_bear_l") + 0.5),
        "bearing + pen clamp holes open": all(not cin(x, YF + 0.5, z) for z_ in BZS for (x, z) in ((ROD_X, z_), (-ROD_X, z_), (0, ez1), (0, ez2))),
        "bearing nut slots open to the side, wall to the pocket": all(not cin(sx * 17.5, AY - BEAR_NUT_R0 - t / 2, z_) and cin(sx * (ROD_X + 2.0), AY - 4.2, z_) for sx in (-1, 1) for z_ in BZS),
        "#18c: bore straight through, pen nut slots open at bottom / top": (not FOUR) or (
            not cin(ROD_X + 3.7, AY, zc0 + 0.3) and not cin(ROD_X + 3.7, AY, zcar1 - 0.3) and not cin(-ROD_X - 3.7, AY, 32.5)
            and not cin(0, AY + PEN_DY - PEN_NUT_R0 - t / 2, zc0 + 0.3) and not cin(0, AY + PEN_DY - PEN_NUT_R0 - t / 2, zcar1 - 0.3)
            and cin(0, AY + PEN_DY - PEN_NUT_R0 - t / 2, (ez1 + ez2) / 2)),
        "pen nut slots open to the right": FOUR or all(not cin(17.5, AY + PEN_DY - PEN_NUT_R0 - t / 2, z) and not cin(0, AY + PEN_DY - PEN_NUT_R0 - t / 2, z)
                                                for z in (ez1, ez2)),
        "spring floor solid": FOUR or cin(ROD_X + 2.5, AY, zp - 0.5),
        "bumps": cin(7.8, -29, zcar1 + 1.5) and cin(-17, -29, zcar1 + 1.5),
        "closed wall behind the pen bore (not with PEN_DY: then it opens through the back)": bool(PEN_DY) or cin(AX, CAR_YB - 0.3, 25),
        "pen channel open above the arms": (not PEN_DY) or (not fin(0, RECESS_Y - 0.3, V("sp_z_arm") + 4) and fin(0, RECESS_Y + 0.3, V("sp_z_arm") + 4)),
        "back wall: recess open behind the carriage, solid above / below it": (RECESS_Y is None) or (
            not fin(0, RECESS_Y - 0.3, 30) and fin(0, RECESS_Y + 0.3, 30) and fin(10.0 if PEN_DY else 0.0, -21.7, zc0 - 1) and fin(10.0 if PEN_DY else 0.0, -21.7, zarm + 1)),
    }
    if SWAP and SWAP_V == 2:
        sbody = sc.bRepBodies.item(0)
        hbody = hc.bRepBodies.item(0)
        sin = lambda x, y, z: sbody.pointContainment(P3(x, y, z)) == IN
        hin = lambda x, y, z: hbody.pointContainment(P3(x, y, z)) == IN
        hm = za + V("sp_arm_t") / 2
        chk.update({
            "v2: necks present, hook screw hole + nut slot open": all(fin(sx * 30, -40, hm) and fin(sx * 30, -54.5, hm) and not fin(sx * NECK_C, -54.5, hm)
                                                                     and not fin(sx * 30.5, -49.5, hm) and fin(sx * 30.5, -46.5, hm) for sx in (-1, 1)),
            "v2: hook plate one body, socket / hole / counterbore": hc.bRepBodies.count == 1 and hin(NECK_C, -56, hm + 10) and not hin(NECK_C - 3, -54, hm)
                                                                   and hin(NECK_C - 5, -54, hm + 4.5) and not hin(NECK_C + 2.5, -57.5, hm) and hin(NECK_C + 2.5, -55.5, hm + 2.3),
            "station one body": sc.bRepBodies.count == 1,
            "station v2: windows + lead-in open, fence beside them": all(not sin(sx * NECK_C - S2_SLIDE, -48, hm + 12) and not sin(sx * NECK_C - S2_SLIDE - HP_W / 2 - S2_PL - 1.0, -46.3, hm) and sin(sx * NECK_C - S2_SLIDE - HP_W / 2 - S2_PL - 1.0, -48.5, hm + 16)
                                                                       and sin(sx * NECK_C - S2_SLIDE - 11.0, -48, hm + 16) for sx in (-1, 1)),
            "station v2: fence in front of the parked plates' outer parts, neck slot open": all(sin(sx * NECK_C + 5, -49, hm + 10) and sin(sx * NECK_C - 5, -49, hm - 10)
                                                                                                 and not sin(sx * NECK_C, -49, hm) for sx in (-1, 1)),
            "station v2: end stops, nothing in front of the plates": sin(40.0, -55, hm) and sin(-10.0, -55, hm) and not sin(NECK_C, -55, hm) and not sin(-NECK_C, -55, hm),
            "station v2: bolt holes open": all(not sin(bx, ST_BOLT_Y, EXT_TOP + 2) for bx in ST_BX),
        })
    if SWAP and SWAP_V == 4:
        hm = za + V("sp_arm_t") / 2
        hl = (H4_Z[0] + H4_Z[1]) / 2
        chk.update({
            "2 hooks: upper bridge, neck, dovetail head, access holes": fin(18, -40, hm + 3) and fin(0, -40, hm + 3) and fin(0, -48, hm) and fin(5, -55, hm - 6.5)
                and fin(5, -55, hm + 6.5) and not fin(5, -53, hm - 6.5) and not fin(10, -48, hm) and all(not fin(sx * ROD_X, -40, pz2) and not fin(sx * (ROD_X + 3.0), -40, pz2) and fin(sx * (ROD_X + 3.6), -40, pz2) for sx in (-1, 1)),
            "2 hooks: lower bridge (down to z -0.5, 45 deg wedge), neck, dovetail head, access holes": fin(18, -42, 0.0) and fin(0, -40, 2.0) and not fin(18, -37, 0.5) and fin(0, -48, hl) and fin(5, -55, hl - 6.5)
                and fin(5, -55, hl + 6.5) and not fin(5, -53, hl - 6.5) and not fin(10, -48, hl) and not fin(0, -40, -1.0) and not fin(0, -40, 12.5)
                and all(not fin(sx * ROD_X, -40, pz1) and not fin(sx * (ROD_X + 3.0), -40, pz1) and fin(sx * (ROD_X + 3.6), -40, pz1) for sx in (-1, 1)),
            "shelf pen hole 15 mm + teardrop, centred on the carriage bore": all(not fin(AX + dx, AY + PEN_DY + dy, zs0 + 1.5) for dx, dy in ((7.3, 0), (-7.3, 0), (0, 7.3), (0, -8.2), (1.8, -8.2)))
                and all(fin(AX + dx, AY + PEN_DY + dy, zs0 + 1.5) for dx, dy in ((7.8, 0), (-7.8, 0), (0, 7.8), (0, -8.8), (6.0, -7.0))),
        })
    if SWAP and SWAP_V == 3:
        sbody = sc.bRepBodies.item(0)
        sin = lambda x, y, z: sbody.pointContainment(P3(x, y, z)) == IN
        hm = za + V("sp_arm_t") / 2
        chk.update({
            "1 hook: bridge, neck, dovetail head, access holes": fin(18, -40, hm + 3) and fin(0, -40, hm + 3) and fin(0, -48, hm) and fin(5, -55, hm - 6.5)
                and fin(5, -55, hm + 6.5) and not fin(5, -53, hm - 6.5) and not fin(10, -48, hm) and all(not fin(sx * ROD_X, -40, pz2) and not fin(sx * (ROD_X + 3.0), -40, pz2) and fin(sx * (ROD_X + 3.6), -40, pz2) for sx in (-1, 1)),
            "station one body": sc.bRepBodies.count == 1,
            "station 1 hook: window + lead-in open": not sin(-24, -50, hm + 9) and not sin(-24, -56, hm - 9) and not sin(-33.5, -46.3, hm) and sin(-33.5, -48.5, hm),
            "station 1 hook: lips over the locked hook, neck slot, cavity": sin(0, -48, hm + 6) and sin(0, -48, hm - 6) and not sin(0, -48, hm) and not sin(0, -56.5, hm + 9) and not sin(0, -56.5, hm - 9),
            "station 1 hook: end stop, front wall": sin(13.0, -54, hm) and sin(0, -59, hm),
            "station 1 hook: bolt holes open": all(not sin(bx, ST_BOLT_Y, EXT_TOP + 2) for bx in ST_BX),
        })
    if SWAP and SWAP_V == 1:
        sbody = sc.bRepBodies.item(0)
        sin = lambda x, y, z: sbody.pointContainment(P3(x, y, z)) == IN
        hz0, hz1 = V("sp_z_arm"), V("sp_z_arm_top")
        chk.update({
            "station one body": sc.bRepBodies.count == 1,
            "station: windows open (head passes)": all(not sin(sx * 25 - ST_SLIDE, -50, hz0 - 2.5) and not sin(sx * 25 - ST_SLIDE, -50, hz1 + 2.5) for sx in (-1, 1)),
            "station: lips over the locked hooks, neck slot open": all(sin(sx * 25, -50, hz0 - 2.5) and sin(sx * 25, -50, hz1 + 2.5) and not sin(sx * 25, -50, (hz0 + hz1) / 2) for sx in (-1, 1)),
            "station: dovetail cavity open, end stops": all(not sin(sx * 25, -54, hz0 - 1.5) for sx in (-1, 1)) and sin(30.5, -54, (hz0 + hz1) / 2) and sin(-20.0, -54, (hz0 + hz1) / 2),
            "station: bolt holes open": not sin(STX[0] + 8.0, ST_BOLT_Y, EXT_TOP + 2) and not sin(STX[1] - 8.0, ST_BOLT_Y, EXT_TOP + 2),
        })
    print("CHECKS", chk)
    print("VOLUMES frame %.2f carriage %.2f mm3" % (fbody.volume * 1000, cbody.volume * 1000))
    col = adsk.core.ObjectCollection.create()
    kids = {o.component.name: o for o in parent.childOccurrences}
    col.add(kids[FRAME_NAME])
    col.add(kids[CAR_NAME])
    if SWAP and SWAP_V != 4:
        col.add(kids[STATION_NAME])
    if SWAP and SWAP_V == 2:
        for o in parent.childOccurrences:
            if o.component.name == HP_NAME:
                col.add(o)
        for o in kids["Swap hook screws + nuts (reference)"].childOccurrences:
            col.add(o)
    hwp = kids[HW_NAME]
    for o in hwp.childOccurrences:
        col.add(o)
    if DOCK_NAME:
        col.add(occ[DOCK_NAME])
    col.add(occ["Ender 5 carriage (reference)"])
    ir = design.analyzeInterference(design.createInterferenceInput(col))
    res = [(r.entityOne.name, r.entityTwo.name, round(r.interferenceBody.volume * 1000, 3)) for r in ir]
    print("INTERFERENCE", res)
    chk_dir = os.path.join(BASE, "fusion", "native_check")
    os.makedirs(chk_dir, exist_ok=True)
    em = design.exportManager
    for c, fn in ((fc, "frame%s.step" % CHECK_SUFFIX), (cc, "carriage%s.step" % CHECK_SUFFIX)) + (((sc, "station%s.step" % CHECK_SUFFIX),) if SWAP and SWAP_V != 4 else ()) + (((hc, "hook_plate%s.step" % CHECK_SUFFIX),) if SWAP and SWAP_V == 2 else ()):
        em.execute(em.createSTEPExportOptions(os.path.join(chk_dir, fn), c))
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
