"""Spring pen cartridge v24 (prototype) - straight pen, only upward play.
Guides: 2 smooth 3 x 50 mm steel pins, 2 x LM3UU linear ball bearings (one per pin), 2 springs 5.5 OD x 17.5 over
the pins. Everything is held the same way as the pen: an M3 screw from the front pushing on it, with a captive M3 nut
in a slot that slides in from the side. No press fits, no ribs, no self-tapping.
v15 (after the first v14 print): frame bottom flush with the back plate (z 4) and arm tops flush with its top (z 58),
so the frame prints lying on its back with no supports at all (only bridges); bearing pocket 7.25 (was 7.1, too snug);
the shoulder above each bearing is a 45 deg cone (the flat ring sagged and blocked the pin), pin hole above it 4.0.

  * Pen: 2 x M3 x 8 from the front of the carriage (nuts slide in from the right).
  * Each pin: clamped at the bottom (in the shelf) and at the top (in the arm) by an M3 x 8 from the front
    (nuts slide in from the outside, left or right). 4 screws + 4 nuts.
  * Each bearing: slides into a plain 7.1 mm pocket from below up to a shoulder, clamped by an M3 x 10 from the front
    of the carriage (nuts slide in from the outside). 2 screws + 2 nuts.

Holder frame, mm: x along the gantry (0 = old nozzle), y = 0 at the carriage plate face (-y = forward),
z up from the carriage plate's bottom edge. The brush / pen axis is at x 0, y -28.5.
"""
import sys, json, os, math
import cadquery as cq

HERE = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
SWAP = len(sys.argv) > 3 and sys.argv[3] == "swap"
# v30 "swap long" (#19f frame + #18f carriage): 3 x 70 mm pins and TWO LM3UU bearings per pin, 12 mm
# apart (z 12-22 and 34-44, centres 22 mm apart instead of one 10 mm bearing), so the carriage can't rock left / right.
# The carriage bottom and the pen clamps stay where they were (same pen tip height); the carriage, springs and arms
# move up (arms z 63-77, the tool is 16 mm taller). The upper hook must stay at z 50-58 for the stations, so it sits on a
# FRONT PLATE in front of the carriage, from the lower bridge up to the arms (one piece, prints on its back: the plate is
# a bridge between the two). v30b: no side gussets, so the carriage (with its springs) slides in from the SIDE.
LONG = SWAP and len(sys.argv) > 4 and sys.argv[4] == "long"
# v24 "swap": the 10 mm-hole spring pen (#18d carriage) on the narrow swap back plate (fits Swap dock #13, 2 magnets),
# with a dovetail hook on the outside of each arm, plus the front tool station (#20) with two pockets.
PEN_VARIANT = 10.0 if SWAP else (float(sys.argv[3]) if len(sys.argv) > 3 else 9.5)
SWAP_SRC = sys.argv[4] if SWAP and len(sys.argv) > 4 else "/home/claude/swapfront"
# 9.5: frame #17 + carriage #18.  11: its own frame #17b + carriage #18b for an 11 mm pen. The pen axis is the same
# (x 0, y -28.5 = the brush axis, so the tool position doesn't change); to keep the carriage and pen away from the
# back wall, the 11 mm frame has a 2.5 mm deep recess in the spine behind the carriage (between shelf and arms) and the
# carriage has a closed 1.2 mm wall behind the pen bore.
V11 = PEN_VARIANT in (11, 10.25, 10)     # the "big pen" set: frame #17b (the 4-bearing carriage uses the same frame)
FOUR = PEN_VARIANT == 10.25 or (PEN_VARIANT == 10 and len(sys.argv) > 4 and sys.argv[4] == "4")
# argument 10 = pen hole exactly 10.0 (pen modelled as 9.7). v23: by default with ONE bearing per side (#18d, like #18b);
# "10 4" gives the 4-bearing version (#18c, too much friction in practice).
# #18c: same outline / pen axis as #18b. Bearings stacked from the carriage bottom (z 12-22, 22-32) in a straight 7.5 mm
# bore through the whole carriage, each clamped by its own M3 x 10 from the front (z 17 / 27). The springs sit on 2 M3
# washers (7 x 0.5) on top of the stack (on the bearing's steel outer ring); the washers make the 0.5 mm preload. The
# bearing nuts take the space the pen nuts used, so the pen nuts drop in from below (lower clamp) / from above (upper).
# v19, 11 mm set only: the pen hole in the carriage (with its clamp screws / nuts) and the frame's pen hole are 2 mm
# further back than the pins / brush axis (pen axis y -26.5); the carriage outline is unchanged. Above the arms the
# back wall gets a 2.5 mm deep channel for the pen.
PEN_DY = 2.0 if V11 else 0.0
T = cq.Vector(-32.5, -54.8, -102.1)   # world -> holder frame (Tool cartridge placement in the fixture)

# ---------------- parameters ----------------
AX, AY = 0.0, -28.5          # pen axis (same as the brush)
PEN_D, PEN_CLR = PEN_VARIANT, 0.3
if PEN_VARIANT == 10:
    PEN_D = 10.0 - PEN_CLR          # v22: pen hole exactly 10.0 (pen modelled as 9.7 for the checks)
# v31b (5 Dec 2026): "swap long 9" = the long-pin carriage with a pen hole of exactly 9.0 (#18g 9 mm; same pen axis, same
# frame #19f). Only the pen hole, its clamp nut slots (1.3 mm from the bore) and the label change.
PEN_HOLE_LONG = float(sys.argv[5]) if (SWAP and len(sys.argv) > 5 and sys.argv[4] == "long") else None
if PEN_HOLE_LONG:
    PEN_D = PEN_HOLE_LONG - PEN_CLR
PF = -17.5                   # front face of the back plate
YF = -40.0                   # front of the carriage
RECESS_Y = -19.5 if V11 else None   # 11 mm frame: spine face behind the carriage (normal spine face -22)
RECESS_X = 19.0                     # recess x +-19 (carriage is +-18), z from the shelf top to the arm underside
if LONG:
    RECESS_X = 30.0                 # v30b: recess across the whole width, so the carriage slides in from the side
PEN_CHANNEL_X = 6.5                 # 11 mm frame: pen channel in the back wall above the arms (arms start at 7)
Z_BOT = 4.0                  # bottom of the back plate
SHELF_T = 8.0                # 8 so an M3 nut fits across it; shelf z 4-12, flush with the bottom of the back plate
Z_CAR0 = Z_BOT + SHELF_T     # 12: top of the shelf = carriage bottom at rest
ROD_X = 12.5                 # pins at x = +-12.5, y = AY
PIN_D, PIN_L = 3.0, 50.0     # 3 x 50 mm steel pins
if LONG:
    PIN_L = 70.0             # v30: 3 x 70 mm
SHELF_HOLE = 3.15            # slip fit; the clamp screw holds the pin
ARM_HOLE = 3.2
ARM_T = 8.0                  # 8 for the same reason (arm z 50-58, flush with the top of the back plate)
if LONG:
    ARM_T = 14.0             # v30: arm z 63-77 holds the whole 70 mm pin (top at 76.5)
POKE_D = 1.5                 # push-out hole in the shelf floor
NUT_AF, NUT_T, NUT_AC = 5.5, 2.4, 6.35       # M3 nut
SLOT_T, SLOT_W = 3.0, 5.8                    # nut slot 3.0 thick x 5.8 tall (v16b; 2.6 was too thin, 6.2 too tall)
CLR = 3.4                    # M3 clearance hole
SCR_D, HEAD_D, HEAD_H = 3.0, 5.5, 3.0         # M3 socket head
PIN_SCREW_Z = (Z_CAR0 - SHELF_T / 2, 54.0)    # pin clamp screws: in the shelf / in the arm
PIN_NUT_R0 = 2.9             # nut slot starts this far in front of the pin axis (1.3 mm of plastic to the pin hole)
PIN_SCREW_L = 8
BEAR_OD, BEAR_L, BEAR_ID = 7.0, 10.0, 3.0    # LM3UU
BEAR_POCKET = 7.5            # plain slip-fit pocket, open at the bottom (7.1 and 7.25 printed too snug)
Z_BEAR = Z_CAR0 + 9.0        # bearing bottom (z 21; top = 31, against a 45 deg cone)
BEAR_SCREW_Z = Z_BEAR + 5.0
WASHER_D, WASHER_ID, WASHER_T = 7.0, 3.2, 0.5      # M3 washers under each spring (#18c)
if FOUR:
    BEAR_POCKET = 7.5
    Z_BEAR = Z_CAR0                                  # bottom bearing flush with the carriage bottom
    BEAR_ZS = [(Z_BEAR, Z_BEAR + 10.0), (Z_BEAR + 10.0, Z_BEAR + 20.0)]
    BEAR_SCREWS_Z = [b[0] + 5.0 for b in BEAR_ZS]   # 17, 27
else:
    BEAR_ZS = None
    BEAR_SCREWS_Z = [BEAR_SCREW_Z]
if LONG:
    # v30: lower bearing flush with the carriage bottom, upper one 12 mm higher, both in one 7.5 bore from below (the upper
    # goes in first and stops on the 45 deg cone), each clamped by its own M3 x 10 at its middle (z 17 / 39)
    Z_BEAR = Z_CAR0 + 22.0
    BEAR_ZS = [(Z_CAR0, Z_CAR0 + BEAR_L), (Z_BEAR, Z_BEAR + BEAR_L)]
    BEAR_SCREWS_Z = [b[0] + BEAR_L / 2 for b in BEAR_ZS]
    BEAR_SCREW_Z = BEAR_SCREWS_Z[1]
BEAR_NUT_R0 = 4.85           # 1.3 mm of plastic between pocket and nut
BEAR_SCREW_L = 10
FLOOR = 2.0                  # between the bearing top and the spring pocket floor (holds the 45 deg cone)
PIN_CLEAR_IN_CARRIAGE = 4.0  # pin hole above the bearing (spring ID 4.3 still sits on the floor)
CAR_X = 18.0
# v31 (long, 5 Dec 2026): Roland: "It is still hard to put the screws in from the front of the carriage. Move the screws for
# the bearings to the side instead". Each bearing is now clamped by an M3 x 5 GRUB screw (set screw, no head) from the
# carriage's SIDE, through a captive M3 nut that slides in from the front. To fit the nut beside the 7.5 bore the carriage
# is 43 wide (x +-21.5, was +-18; the frame is +-24): bore -> 1.0 plastic -> 3.0 nut slot -> 1.25 plastic -> side face.
# The grub screw sits 0.5 mm inside the side face, so nothing sticks out; tighten it with a 1.5 mm hex key from the side.
SIDE_BEAR = LONG
if SIDE_BEAR:
    CAR_X = 21.5
    SIDE_NUT_X0 = BEAR_POCKET / 2 + 1.0          # nut slot from 1.0 mm outside the bore ...
    GRUB_L = 5                                    # M3 x 5 set screw
CAR_Y = (YF, -21.65 if V11 else -23.0)   # 11 mm set: back of the carriage (outline as in v18 / v19)
PAY = AY + PEN_DY            # pen axis y   # 11 mm: 1.2 mm wall behind the bore (back at -21.65)
SPRING_OD, SPRING_ID, SPRING_L = 5.5, 4.3, 17.5
POCKET_D, POCKET_DEPTH = 6.2, 8.0
PRELOAD = 0.5
TRAVEL = 6.0
PEN_HOLE = 15.0 if SWAP else (13.0 if V11 else 12.0)
# v29 (#19e): the swap frame prints on its back, so the shelf's pen hole is a HORIZONTAL hole in the print: its top
# (the front, -y) sagged, which made it smaller and moved it backwards, off the carriage's bore. Now it is 15 mm (was 13)
# with a 45 deg teardrop roof towards the front (the print's "up"), flat-topped 1 mm past the circle, so it prints true
# and stays centred on the carriage bore (x 0, y PAY).
TEAR = SWAP
CLAMP_Z = (4.0, 25.0)        # pen clamp screws above the carriage bottom (z 16 and 37)
if LONG:
    CLAMP_Z = (4.0, 27.0)    # v30: z 16 / 39 (nut slots open down / up, so they don't cross the bearing nut slots)
CLAMP_L = 10 if V11 else 8   # v19 11 mm: the pen is 2 mm further from the front, so M3 x 10
PEN_NUT_R0 = round((PEN_D + PEN_CLR) / 2 + 1.3, 4)     # 6.2 for the 9.5 mm pen, 6.95 for 11 mm (1.3 mm of plastic between bore and nut)
NOTCH = (-6.5, 29.0)

z_car0 = Z_CAR0
z_shelf0 = Z_CAR0 - SHELF_T                               # 4 (= Z_BOT)
z_b2 = (Z_BEAR, Z_BEAR + (20.0 if FOUR else BEAR_L))     # #18c: the whole stack
z_b1 = z_b2
z_pocket = (z_b2[1] + 2 * WASHER_T) if FOUR else (z_b2[1] + FLOOR)   # spring stands here (33)
z_car1 = z_pocket + POCKET_DEPTH                          # 40
CAR_H = z_car1 - z_car0
z_br0 = z_pocket + SPRING_L - PRELOAD                     # 49: arm underside
z_br1 = z_br0 + ARM_T                                     # 57
GAP = z_br0 - z_car1
bump_h = GAP - TRAVEL
spring_rest = z_br0 - z_pocket
z_pin0 = PIN_SCREW_Z[0] - PIN_D / 2                       # 6.5: the screw meets the pin with its full width
z_pin1 = z_pin0 + PIN_L                                   # 54.5
if LONG:
    PIN_SCREW_Z = (PIN_SCREW_Z[0], z_br0 + ARM_T / 2)     # 70: in the middle of the taller arm
SHELF_HOLE_DEPTH = Z_CAR0 - z_pin0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def ycyl(x, z, d, y0, y1):
    return cq.Workplane("XZ").workplane(offset=-y1).center(x, z).circle(d / 2).extrude(y1 - y0)


def xcyl(y, z, d, x0, x1):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)


def xhex(y, z, af, x0, x1):
    # hex prism along x, flats top and bottom (as it sits in a slot entered along y)
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).polygon(6, af / 0.8660254).extrude(x1 - x0)


def yhex(x, z, af, y0, y1):
    # hex prism along y, corners left/right (flats top and bottom)
    return cq.Workplane("XZ").workplane(offset=-y1).center(x, z).polygon(6, af / 0.8660254).extrude(y1 - y0)


def union(parts):
    r = parts[0]
    for p in parts[1:]:
        r = r.union(p)
    return r


def load(name):
    s = cq.Shape.importBrep(f"{HERE}/{name}.brep").translate(T)
    return cq.Workplane("XY").add(s)


def nut_slot(x_axis, r0, zc, x_out, ay=None):
    AY_ = AY if ay is None else ay
    # slot for an M3 nut in front of an axis at (x_axis, AY), open towards x_out (the side it slides in from)
    x0, x1 = (x_axis - NUT_AC / 2 - 0.2, x_out) if x_out > x_axis else (x_out, x_axis + NUT_AC / 2 + 0.2)
    return box(x0, x1, AY_ - r0 - SLOT_T, AY_ - r0, zc - SLOT_W / 2, zc + SLOT_W / 2)


def clamp_hw(x, zc, r_obj, r0, length, ay=None):
    AY = globals()["AY"] if ay is None else ay
    # M3 screw from the front, tip touching the object (radius r_obj round (x, AY)); nut in its slot
    tip = AY - r_obj
    scr = ycyl(x, zc, SCR_D, tip - length, tip).union(ycyl(x, zc, HEAD_D, tip - length - HEAD_H, tip - length))
    nut = yhex(x, zc, NUT_AF, AY - r0 - NUT_T - 0.1, AY - r0 - 0.1).cut(ycyl(x, zc, SCR_D, AY - r0 - 5, AY - r0 + 1))
    return scr, nut


# v27: the swap tool uses the SAME back plate as the brush cartridge / #17b (4 magnets, 2 cone sockets, bolt notch), so it
# fits the normal dock v3 (#6); for swapping, leave some of the magnet pockets empty
if True:
    cart = load("cart")
    dock = load("dock")
    carriage_ref = load("carriage")

# ---------------- back plate from the brush cartridge ----------------
cbb = cart.val().BoundingBox()
plate = cart.intersect(box(cbb.xmin - 1, cbb.xmax + 1, PF - 0.001, cbb.ymax + 1, cbb.zmin - 1, cbb.zmax + 1))
pbb = plate.val().BoundingBox()
FX = (pbb.xmin, pbb.xmax)     # frame width = the back plate
dock_front = dock.intersect(box(-60, 60, -30, -13.5, -10, 80))
dock_clear = union([dock_front.translate(d) for d in ((0, 0, 0), (0, -0.4, 0), (0.3, 0, 0), (-0.3, 0, 0), (0, 0, 0.3), (0, 0, -0.3),
                                                       (0.3, -0.4, 0), (-0.3, -0.4, 0), (0, -0.4, 0.3), (0, -0.4, -0.3))])

# ---------------- frame ----------------
SPINE_Y = -22.0
ARM_Y = -36.0
ARM_X = (7.0, 22.0) if V11 else (6.0, 22.0)
GUS_X = (19.0, 22.0)
BOLT = (-15.6, 16.03, 13.0, -12.05)
BOLT_CLEAR = 3.0
BOLT_FRONT_CLEAR = 5.5
NOTCH_FILL_Y = BOLT[3] - BOLT_FRONT_CLEAR
spine = box(FX[0], FX[1], SPINE_Y, PF, Z_BOT, max(pbb.zmax, z_br1))
if LONG:   # v30: above the back plate the spine goes back to the plate's rear face, so the frame still prints flat on its back
    spine = spine.union(box(FX[0], FX[1], PF - 0.01, pbb.ymax, pbb.zmax - 0.01, z_br1))
notch_fill = box(FX[0], NOTCH[0] + 0.01, PF - 0.01, pbb.ymax, Z_BOT, NOTCH[1]).cut(
    ycyl(BOLT[0], BOLT[1], BOLT[2] + 2 * BOLT_CLEAR, NOTCH_FILL_Y, pbb.ymax + 1))
arms = union([box(ARM_X[0], ARM_X[1], ARM_Y, SPINE_Y + 0.01, z_br0, z_br1),
              box(-ARM_X[1], -ARM_X[0], ARM_Y, SPINE_Y + 0.01, z_br0, z_br1)])
shelf = box(-22, 22, ARM_Y, SPINE_Y + 0.01, z_shelf0, Z_CAR0)


def gusset(x0, x1, z_edge, z_tip):
    pts = [(SPINE_Y + 0.01, z_edge), (ARM_Y, z_edge), (SPINE_Y + 0.01, z_tip)]
    return cq.Workplane("YZ").polyline(pts).close().extrude(x1 - x0).translate((x0, 0, 0))


gussets = union([gusset(x0, x1, z, zt) for (x0, x1) in ((GUS_X[0], GUS_X[1]), (-GUS_X[1], -GUS_X[0]))
                 for (z, zt) in ((z_br0, z_br0 - 14), (Z_CAR0, Z_CAR0 + 14))])
frame_core = union([spine, notch_fill, arms, shelf] + ([] if LONG else [gussets]))   # long: no gussets (carriage goes in from the side)
# ---------------- swap hook (v26: ONE central dovetail hook) ----------------
# A bridge joins the fronts of the two arms (in front of the pen, arm height); one dovetail hook sticks forward from its
# middle. Access holes in the bridge for the two arm pin-clamp screws.
BRIDGE_Y = (-44.0, ARM_Y)        # bridge in front of the arms
HOOK_X = (-9.0, 9.0)             # hook 18 wide, centred on the tool (leaves a straight path to the arm screws at x +-12.5)
HOOK_Y0, HOOK_NECK_Y, HOOK_HEAD_Y = BRIDGE_Y[0], -52.0, -56.0   # neck from the bridge (-44) to -52, dovetail head to -56
HOOK_Z = (z_br0, z_br1)          # neck height = the arm (50-58)
if LONG:
    HOOK_Z = (50.0, 58.0)        # v30: the stations' upper pocket; the arms are higher now, so the hook is on the plate
    PLATE_Y = (-45.0, -41.5)     # front plate: 1.5 mm in front of the carriage (-40; it prints as a bridge, room for sag), 1 mm behind the station face (-46)
    HOOK_Y0 = PLATE_Y[0]
    PLATE_Z = (Z_BOT, z_br1)      # from the shelf (on the lower bridge) to the top of the arms
    PLATE_X_TOP, PLATE_X_LOW, PLATE_STEP_Z = 9.5, 8.5, 48.5   # +-9.5 round the hook; +-8.5 below z 48.5, so the
                                 # bearing screw heads (x >= 9.75, z <= 47.75 at full lift) pass beside it
    PEN_SLOT_X, PEN_SLOT_Z = 3.25, (Z_CAR0, PLATE_STEP_Z)   # slot for the pen clamp screw heads (z 13.25..47.75 over the travel)
    UB_Y = (PLATE_Y[1], ARM_Y)   # bridge across the arm fronts, z 63-77
HOOK_DT = 4.0                    # dovetail: head widens 4 mm above and below over its 4 mm depth (45 deg): head z 46-62
ACCESS_D = 6.5                   # screwdriver / screw-head access hole through the bridge
def hook():
    x0, x1 = HOOK_X
    neck = box(x0, x1, HOOK_NECK_Y, HOOK_Y0 + 0.01, HOOK_Z[0], HOOK_Z[1])
    pts = [(HOOK_NECK_Y + 0.01, HOOK_Z[0]), (HOOK_HEAD_Y, HOOK_Z[0] - HOOK_DT), (HOOK_HEAD_Y, HOOK_Z[1] + HOOK_DT), (HOOK_NECK_Y + 0.01, HOOK_Z[1])]
    head = cq.Workplane("YZ").polyline(pts).close().extrude(x1 - x0).translate((x0, 0, 0))
    return neck.union(head)
# v28 (#19d): a SECOND, lower dovetail hook (same shape, same x) on a bridge across the front of the shelf, so the parked
# tool hangs on two hooks 46 mm apart and can't tip / sag in the station
HOOK2_Z = (-0.5, 7.5)            # lower neck: the frame gets a 4.5 mm extension below the shelf (bridge z -0.5..12) so the
                                 # head (z -4.5..11.5) stays below the carriage, which still slides in from the front
def hook_at(zr, y0=None):
    global HOOK_Z, HOOK_Y0
    _hz, _hy = HOOK_Z, HOOK_Y0
    HOOK_Z = zr
    HOOK_Y0 = BRIDGE_Y[0] if y0 is None else y0      # the lower hook always starts at the lower bridge (-44)
    h = hook()
    HOOK_Z, HOOK_Y0 = _hz, _hy
    return h
if SWAP and LONG:
    frame_core = frame_core.union(box(-ARM_X[1], ARM_X[1], UB_Y[0], UB_Y[1] + 0.01, z_br0, z_br1))           # arm bridge
    _plate = (box(-PLATE_X_LOW, PLATE_X_LOW, PLATE_Y[0], PLATE_Y[1] + 0.01, PLATE_Z[0], PLATE_STEP_Z + 0.01)
              .union(box(-PLATE_X_TOP, PLATE_X_TOP, PLATE_Y[0], PLATE_Y[1] + 0.01, PLATE_STEP_Z, PLATE_Z[1])))
    _plate = _plate.cut(box(-PEN_SLOT_X, PEN_SLOT_X, PLATE_Y[0] - 1, PLATE_Y[1] + 0.02, PEN_SLOT_Z[0], PEN_SLOT_Z[1]))
    frame_core = frame_core.union(_plate).union(hook())
elif SWAP:
    frame_core = frame_core.union(box(-ARM_X[1], ARM_X[1], BRIDGE_Y[0], BRIDGE_Y[1] + 0.01, z_br0, z_br1)).union(hook())
if SWAP:
    # lower bridge: shelf height, plus a 45 deg wedge down to z -0.5 at its front (so it prints on its back without support)
    _w = (cq.Workplane("YZ").polyline([(BRIDGE_Y[1] + 0.01, Z_CAR0), (BRIDGE_Y[1] + 0.01, z_shelf0), (BRIDGE_Y[1] - (z_shelf0 - HOOK2_Z[0]), HOOK2_Z[0]),
                                       (BRIDGE_Y[0], HOOK2_Z[0]), (BRIDGE_Y[0], Z_CAR0)]).close().extrude(2 * ARM_X[1]).translate((-ARM_X[1], 0, 0)))
    frame_core = frame_core.union(_w).union(hook_at(HOOK2_Z))
    for sx in (-1, 1):
        frame_core = frame_core.cut(ycyl(sx * ROD_X, PIN_SCREW_Z[1], ACCESS_D, (UB_Y[0] if LONG else BRIDGE_Y[0]) - 0.01, BRIDGE_Y[1]))
        frame_core = frame_core.cut(ycyl(sx * ROD_X, PIN_SCREW_Z[0], ACCESS_D, BRIDGE_Y[0] - 0.01, BRIDGE_Y[1]))
for sx in (-1, 1):
    x = sx * ROD_X
    frame_core = frame_core.cut(zcyl(x, AY, SHELF_HOLE, z_pin0, Z_CAR0 + 0.01))          # blind hole for the pin
    frame_core = frame_core.cut(zcyl(x, AY, POKE_D, z_shelf0 - 1, z_pin0 + 0.01))        # push-out hole
    frame_core = frame_core.cut(zcyl(x, AY, ARM_HOLE, z_br0 - 0.01, z_br1 + 1))          # pin through the arm
    for zc in PIN_SCREW_Z:                                                              # pin clamps
        frame_core = frame_core.cut(ycyl(x, zc, CLR, ARM_Y - 1, AY))
        # swap tool: the arm nuts slide in from the inside (the hook necks cover the outside of the arms)
        x_out = sx * (ARM_X[1] + 1)          # v26: from the outside again (no side hooks)
        frame_core = frame_core.cut(nut_slot(x, PIN_NUT_R0, zc, x_out))
if TEAR:
    _r = PEN_HOLE / 2
    _t = _r * math.sqrt(0.5)
    _flat = PAY - _r - 1.0                                   # flat top 1 mm past the circle
    _hw = (_r * math.sqrt(2) - (_r + 1.0))                  # half width of the flat
    _roof = (cq.Workplane("XY").workplane(offset=z_shelf0 - 1).polyline([(AX + _t, PAY - _t), (AX + _hw, _flat), (AX - _hw, _flat), (AX - _t, PAY - _t), (AX, PAY)])
             .close().extrude(Z_CAR0 - z_shelf0 + 2))
    frame_core = frame_core.cut(zcyl(AX, PAY, PEN_HOLE, z_shelf0 - 1, Z_CAR0 + 1)).cut(_roof)
else:
    frame_core = frame_core.cut(zcyl(AX, PAY, PEN_HOLE, z_shelf0 - 1, Z_CAR0 + 1))
if V11:
    frame_core = frame_core.cut(box(-RECESS_X, RECESS_X, SPINE_Y - 1, RECESS_Y, Z_CAR0, z_br0))
    if PEN_DY:
        frame_core = frame_core.cut(box(-PEN_CHANNEL_X, PEN_CHANNEL_X, SPINE_Y - 1, RECESS_Y, z_br0 - 0.01, max(pbb.zmax, z_br1) + 1))
frame = plate.union(frame_core)
if True:       # clearance for the dock's cones
    frame = frame.cut(dock_clear.cut(box(-60, 60, PF, 0, -10, 80)))
frame = frame.clean()

# ---------------- carriage ----------------
WING_Y = (CAR_Y[1], YF)
car = box(-CAR_X, CAR_X, YF, CAR_Y[1], z_car0, z_car1)
BUMPS = ((7.2, 9.2), (16.2, 18.0)) if V11 else ((6.6, 9.0), (16.2, CAR_X))   # v31: bumps unchanged under the arms
for (a, b) in BUMPS:
    for (x0, x1) in ((a, b), (-b, -a)):
        car = car.union(box(x0, x1, -34.0, -24.0, z_car1, z_car1 + bump_h))
car = car.cut(zcyl(AX, PAY, PEN_D + PEN_CLR, z_car0 - 1, z_car1 + 1))


CONE_H = (BEAR_POCKET - PIN_CLEAR_IN_CARRIAGE) / 2      # 45 deg
CONE_START = (BEAR_POCKET - BEAR_OD) / 2                 # cone starts this far below the bearing top, so the bearing stops exactly there


def bearing_pocket(x):
    cone = cq.Workplane("XY").add(cq.Solid.makeCone(BEAR_POCKET / 2, PIN_CLEAR_IN_CARRIAGE / 2, CONE_H,
                                                    cq.Vector(x, AY, z_b2[1] - CONE_START), cq.Vector(0, 0, 1)))
    return zcyl(x, AY, BEAR_POCKET, z_car0 - 1, z_b2[1] - CONE_START + 0.001).union(cone)


for sx in (-1, 1):
    x = sx * ROD_X
    if FOUR:
        car = car.cut(zcyl(x, AY, BEAR_POCKET, z_car0 - 1, z_car1 + bump_h + 1))   # straight bore, bottom to top (also through the edge of the stop bumps)
    else:
        car = car.cut(bearing_pocket(x))
        car = car.cut(zcyl(x, AY, PIN_CLEAR_IN_CARRIAGE, z_b2[1] - 0.01, z_car1 + 1))
        car = car.cut(zcyl(x, AY, POCKET_D, z_pocket, z_car1 + 1))
    for bz in BEAR_SCREWS_Z:
        if SIDE_BEAR:      # v31: grub screw from the side (x), nut slot open to the front
            car = car.cut(xcyl(AY, bz, CLR, *sorted((x, sx * (CAR_X + 1)))))
            n0 = x + sx * SIDE_NUT_X0
            car = car.cut(box(*sorted((n0, n0 + sx * SLOT_T)), YF - 1, AY + NUT_AC / 2 + 0.2, bz - SLOT_W / 2, bz + SLOT_W / 2))
            continue
        car = car.cut(ycyl(x, bz, CLR, YF - 1, AY))
        car = car.cut(nut_slot(x, BEAR_NUT_R0, bz, sx * (CAR_X + 1)))
clamp_zs = [z_car0 + dz for dz in CLAMP_Z]
for zc in clamp_zs:
    car = car.cut(ycyl(AX, zc, CLR, YF - 1, PAY))
    if FOUR or LONG:   # pen nut slots open downwards (lower clamp) / upwards (upper clamp)
        z0, z1 = (z_car0 - 1, zc + SLOT_W / 2) if zc < (z_car0 + z_car1) / 2 else (zc - SLOT_W / 2, z_car1 + 1)
        car = car.cut(box(AX - NUT_AC / 2 - 0.2, AX + NUT_AC / 2 + 0.2, PAY - PEN_NUT_R0 - SLOT_T, PAY - PEN_NUT_R0, z0, z1))
    else:
        car = car.cut(nut_slot(AX, PEN_NUT_R0, zc, CAR_X + 1, ay=PAY))
car = car.clean()

# ---------------- engraved labels (v21) ----------------
# carriage: its pen hole diameter on the front face (between the clamp screws); frame: its shelf pen hole diameter on the front of the shelf
LABEL_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
LABEL_DEPTH = 0.6
CAR_LABEL = ("%.2f" % (PEN_D + PEN_CLR)).rstrip("0").rstrip(".")   # pen hole diameter: 9.8 / 11.3 / 10.55
FRAME_LABEL = ("%.2f" % PEN_HOLE).rstrip("0").rstrip(".")           # shelf pen hole diameter: 12 / 13
CAR_LABEL_H, FRAME_LABEL_H = 5.0, 4.0
CAR_LABEL_Z = (clamp_zs[0] + clamp_zs[1]) / 2                 # z 26.5, between the pen clamp screws (bearing screws are at x +-12.5)
FRAME_LABEL_Z = PIN_SCREW_Z[0]


def engraving(txt, h, y_face, zc):
    # text on a face at y = y_face that faces -y (front), reading left to right from the front, cut LABEL_DEPTH deep
    pl = cq.Plane(origin=(0, y_face, zc), xDir=(1, 0, 0), normal=(0, -1, 0))
    return cq.Workplane(pl).text(txt, h, -LABEL_DEPTH - 0.01, kind="bold", fontPath=LABEL_FONT, halign="center", valign="center",
                                 combine=False).translate((0, -0.01, 0))


car_text = engraving(CAR_LABEL, CAR_LABEL_H, YF, CAR_LABEL_Z)
frame_text = engraving(FRAME_LABEL, FRAME_LABEL_H, HOOK_HEAD_Y if SWAP else ARM_Y, (HOOK2_Z[0] + HOOK2_Z[1]) / 2 if SWAP else FRAME_LABEL_Z)   # swap: on the front of the lower hook
_car_before, _frame_before = car, frame
car = car.cut(car_text).clean()
frame = frame.cut(frame_text).clean()
frame_print = frame

# ---------------- hardware (real sizes) ----------------
tip = (cq.Workplane("XY").workplane(offset=z_car0 - 53).center(AX, PAY).circle(0.6)
       .workplane(offset=8).circle(PEN_D / 2).loft())
pen = tip.union(zcyl(AX, PAY, PEN_D, z_car0 - 45, z_car0 + 85))
pins = union([zcyl(sx * ROD_X, AY, PIN_D, z_pin0, z_pin1) for sx in (-1, 1)])
bearings = union([zcyl(sx * ROD_X, AY, BEAR_OD, b0, b1).cut(zcyl(sx * ROD_X, AY, BEAR_ID, b0 - 1, b1 + 1))
                  for sx in (-1, 1) for (b0, b1) in (BEAR_ZS or [z_b2])])
washers = union([zcyl(sx * ROD_X, AY, WASHER_D, z_b2[1] + k * WASHER_T, z_b2[1] + (k + 1) * WASHER_T - 0.001)
                 .cut(zcyl(sx * ROD_X, AY, WASHER_ID, z_b2[1] - 1, z_b2[1] + 2)) for sx in (-1, 1) for k in (0, 1)]) if FOUR else None


def springs_at(lift):
    return union([zcyl(sx * ROD_X, AY, SPRING_OD, z_pocket + lift, z_br0).cut(
        zcyl(sx * ROD_X, AY, SPRING_ID, z_pocket + lift - 1, z_br0 + 1)) for sx in (-1, 1)])


springs = springs_at(0)
_pc = [clamp_hw(AX, zc, PEN_D / 2, PEN_NUT_R0, CLAMP_L, ay=PAY) for zc in clamp_zs]
clamp_screws, clamp_nuts = union([a for a, b in _pc]), union([b for a, b in _pc])
_pn = [clamp_hw(sx * ROD_X, zc, PIN_D / 2, PIN_NUT_R0, PIN_SCREW_L) for sx in (-1, 1) for zc in PIN_SCREW_Z]
pin_screws, pin_nuts = union([a for a, b in _pn]), union([b for a, b in _pn])
if SIDE_BEAR:
    _bn = []
    for sx in (-1, 1):
        for bz in BEAR_SCREWS_Z:
            tip = sx * (ROD_X + BEAR_OD / 2)                  # touches the bearing (centred in its bore)
            n0 = sx * (ROD_X + SIDE_NUT_X0 + 0.1)
            _bn.append((xcyl(AY, bz, SCR_D, *sorted((tip, tip + sx * GRUB_L)))
                        .cut(xcyl(AY, bz, 1.6, *sorted((tip + sx * (GRUB_L - 1.5), tip + sx * (GRUB_L + 0.1))))),   # hex socket
                        xhex(AY, bz, NUT_AF, *sorted((n0, n0 + sx * NUT_T))).cut(xcyl(AY, bz, SCR_D, -40, 40))))
else:
    _bn = [clamp_hw(sx * ROD_X, bz, BEAR_OD / 2, BEAR_NUT_R0, BEAR_SCREW_L) for sx in (-1, 1) for bz in BEAR_SCREWS_Z]
bear_screws, bear_nuts = union([a for a, b in _bn]), union([b for a, b in _bn])

# ---------------- checks ----------------
def vol(a, b):
    try:
        return round(a.intersect(b).val().Volume(), 3)
    except Exception:
        return 0.0


def up(p, dz):
    return p.translate((0, 0, dz))


L = TRAVEL - 0.05
C = {}
def zero(name, v):
    C[name] = (v, v == 0)
def true(name, v):
    C[name] = (v, bool(v))

true("frame is one body", len(frame.solids().vals()) == 1)
_ct, _ft = car_text.val().Volume(), frame_text.val().Volume()
C["carriage label %s: cut fully into solid plastic (engraved / in solid, mm3)" % CAR_LABEL] = ((round(_car_before.val().Volume() - car.val().Volume(), 2), round(_ct, 2)),
    vol(car_text, _car_before) >= 0.98 * _ct)
C["frame label %s: cut fully into solid plastic (engraved / in solid, mm3)" % FRAME_LABEL] = ((round(_frame_before.val().Volume() - frame.val().Volume(), 2), round(_ft, 2)),
    vol(frame_text, _frame_before) >= 0.98 * _ft)
_cb_ = car_text.val().BoundingBox(); _fb_ = frame_text.val().BoundingBox()
info_labels = {"carriage label": [CAR_LABEL, [round(v, 2) for v in (_cb_.xmin, _cb_.zmin, _cb_.xmax, _cb_.zmax)]],
               "frame label": [FRAME_LABEL, [round(v, 2) for v in (_fb_.xmin, _fb_.zmin, _fb_.xmax, _fb_.zmax)]]}
# holes near the labels must stay clear of them
zero("carriage label clear of the clamp holes / nut slots (0.8 mm round them)", vol(car_text, union(
    [ycyl(x, z, CLR + 1.6, YF - 2, AY) for x, z in [(AX, zc) for zc in clamp_zs] + ([] if SIDE_BEAR else [(sx * ROD_X, bz) for sx in (-1, 1) for bz in BEAR_SCREWS_Z])])))
zero("frame label clear of the pin clamp holes / pen hole (0.8 mm)", vol(frame_text, union(
    [ycyl(sx * ROD_X, zc, CLR + 1.6, ARM_Y - 2, AY) for sx in (-1, 1) for zc in PIN_SCREW_Z] + [zcyl(AX, PAY, PEN_HOLE + 1.6, z_shelf0 - 1, Z_CAR0 + 1)])))
true("carriage is one body", len(car.solids().vals()) == 1)
_fs = frame.val()
_pts = [(x, z) for x in range(-22, 23, 2) for z in range(6, 57, 2)]
_j = sum(1 for (x, z) in _pts if all(_fs.isInside(cq.Vector(x, y, z)) for y in ((-19.4, -17.6) if V11 else (-21.5, -19.5, -17.6)))) / len(_pts)
C["spine solid over the whole back (fraction)"] = (round(_j, 3), _j > 0.95)
zero("frame vs dock", vol(frame, dock))
zero("frame vs Ender carriage", vol(frame, carriage_ref))
zero("clearance to the Ender carriage + bolt >= 2.9 mm", vol(frame, carriage_ref.translate((0, -2.9, 0))))
frame_hw = union([pin_screws, pin_nuts])
moving = union([car, bearings, clamp_screws, clamp_nuts, bear_screws, bear_nuts] + ([washers] if FOUR else []))
zero("carriage (+bearings, all its screws/nuts) vs frame (+pin screws/nuts), at rest", vol(moving, frame) + vol(moving, frame_hw))
zero("... lifted %.2f" % L, vol(up(moving, L), frame) + vol(up(moving, L), frame_hw))
v = vol(up(car, TRAVEL + 0.2), frame)
C["stop bumps touch the arms just past %.0f mm" % TRAVEL] = (v, v > 0)
if not LONG:
    zero("carriage slides in from the front (5 positions)", sum(vol(car.translate((0, -d, 0)), frame) for d in (4, 8, 12, 16, 20)))
zero("carriage + frame hardware vs dock", vol(moving, dock) + vol(frame_hw, dock))
zero("pen vs frame / carriage", vol(pen, frame) + vol(pen, car))
zero("pins vs carriage", vol(pins, car) + vol(pins, up(car, L)))
zero("pins vs frame", vol(pins, frame))
zero("bearings vs carriage (slip fit, nothing pressed)", vol(bearings, car))
zero("pins vs bearings bore", vol(pins, bearings))
zero("springs vs carriage / frame / pins, at rest", vol(springs, car) + vol(springs, frame) + vol(springs, pins))
zero("springs vs carriage / frame, lifted", vol(springs_at(L), up(car, L)) + vol(springs_at(L), frame))
zero("pen clamp screws + nuts vs carriage", vol(clamp_screws, car) + vol(clamp_nuts, car))
zero("bearing clamp screws + nuts vs carriage / pins", vol(bear_screws, car) + vol(bear_nuts, car) + vol(bear_screws, pins))
zero("pin clamp screws + nuts vs frame / pen", vol(pin_screws, frame) + vol(pin_nuts, frame) + vol(pin_screws, pen))
zero("screws vs each other / springs", vol(union([pin_screws, pin_nuts]), union([clamp_screws, bear_screws, springs])) + vol(bear_screws, clamp_screws))
true("pin screws: full width on the pin (bottom / top)", z_pin0 <= PIN_SCREW_Z[0] - PIN_D / 2 + 1e-6 and z_pin1 >= PIN_SCREW_Z[1] + PIN_D / 2)
true("pin top not above the arm", z_pin1 <= z_br1)
true("pin stays through the bearing at full lift", z_pin1 >= z_b2[1] + TRAVEL and z_pin0 <= z_b2[0])
_w = {
    "shelf: plastic below / above the nut slot": (round(PIN_SCREW_Z[0] - SLOT_W / 2 - z_shelf0, 2), round(Z_CAR0 - PIN_SCREW_Z[0] - SLOT_W / 2, 2)),
    "arm: plastic below / above the nut slot": (round(PIN_SCREW_Z[1] - SLOT_W / 2 - z_br0, 2), round(z_br1 - PIN_SCREW_Z[1] - SLOT_W / 2, 2)),
    "frame: plastic pin hole -> nut / nut -> front": (round(PIN_NUT_R0 - ARM_HOLE / 2, 2), round((AY - PIN_NUT_R0 - SLOT_T) - ARM_Y, 2)),
    "carriage: plastic bearing pocket -> nut / nut -> front": (round(BEAR_NUT_R0 - BEAR_POCKET / 2, 2), round((AY - BEAR_NUT_R0 - SLOT_T) - YF, 2)) if not SIDE_BEAR
        else (round(SIDE_NUT_X0 - BEAR_POCKET / 2, 2), round(CAR_X - (ROD_X + SIDE_NUT_X0 + SLOT_T), 2)),   # v31: bore -> nut / nut -> side face
    "carriage: bearing nut slot -> pen nut slots (z)": (round(BEAR_SCREW_Z - SLOT_W / 2 - (clamp_zs[0] + SLOT_W / 2), 2), round(clamp_zs[1] - SLOT_W / 2 - (BEAR_SCREW_Z + SLOT_W / 2), 2)) if not (FOUR or LONG)
        else (round((ROD_X - NUT_AC / 2 - 0.2) - (NUT_AC / 2 + 0.2), 2), 9.9),   # #18c: pen and bearing nut slots side by side (x gap)
    "carriage: pen bore -> pen nut slot / pen nut slot -> front": (round(PEN_NUT_R0 - (PEN_D + PEN_CLR) / 2, 2), round((PAY - PEN_NUT_R0 - SLOT_T) - YF, 2)),
    "carriage: pen bore -> bearing pockets": (round(math.hypot(ROD_X, PEN_DY) - BEAR_POCKET / 2 - (PEN_D + PEN_CLR) / 2, 2), 9.9),
    "carriage: pen nut slots -> bottom / top": (round(clamp_zs[0] - SLOT_W / 2 - z_car0, 2), round(z_car1 - clamp_zs[1] - SLOT_W / 2, 2)) if not (FOUR or LONG) else (9.9, 9.9),
}
for k, (a, b) in _w.items():
    C[k] = ((a, b), min(a, b) >= 0.85)
for nm, (tipy, r0, Ls, yface, ay_) in {"pen": (PAY - PEN_D / 2, PEN_NUT_R0, CLAMP_L, YF, PAY), "pin": (AY - PIN_D / 2, PIN_NUT_R0, PIN_SCREW_L, ARM_Y, AY),
                                  **({} if SIDE_BEAR else {"bearing": (AY - BEAR_OD / 2, BEAR_NUT_R0, BEAR_SCREW_L, YF, AY)})}.items():
    head_off = yface - (tipy - Ls)
    C["%s screw M3 x %d: through its nut, head %.2f mm off the face" % (nm, Ls, head_off)] = (round(head_off, 2), (tipy - Ls) < (ay_ - r0 - NUT_T - 0.1) and 0.3 <= head_off <= 3.0)
true("nothing sticks out under the shelf (pins)", z_pin0 >= z_shelf0)
fb = frame.val().BoundingBox()
true("frame bottom flush with the back plate (prints flat; swap: only the lower hook head, to z 0)", abs(fb.zmin - (HOOK2_Z[0] - HOOK_DT if SWAP else pbb.zmin)) < 0.05)
if LONG:
    true("long: tool top = top of the arms (z %.1f)" % z_br1, abs(fb.zmax - z_br1) < 0.05)
else:
    true("frame top flush with the back plate (arms not above it; swap: only the hook head, to z 62)", abs(fb.zmax - (HOOK_Z[1] + HOOK_DT if SWAP else pbb.zmax)) < 0.05)
if LONG:
    _side = [d for d in (40, 34, 28, 22, 16, 10, 5, 2)]
    zero("long: carriage slides in from the right side (x 40 .. 2 mm out)", sum(vol(car.translate((d, 0, 0)), frame) for d in _side))
    zero("long: ... and from the left side", sum(vol(car.translate((-d, 0, 0)), frame) for d in _side))
    zero("long: ... with its bearings and nuts in (screws go in afterwards)", sum(vol(union([car, bearings, bear_nuts, clamp_nuts]).translate((d, 0, 0)), frame) for d in _side))
    _paths = union([ycyl(x, z, HEAD_D + 0.6, -70.0, YF - 0.01) for x, z in [(AX, zc) for zc in clamp_zs]])
    zero("long: pen clamp screws can be put in / reached from the front (straight path, head + 0.3, at rest)", vol(_paths, frame))
    _spaths = union([xcyl(AY, bz + dz, 4.0, *sorted((sx * (CAR_X + 0.01), sx * 80))) for sx in (-1, 1) for bz in BEAR_SCREWS_Z for dz in (0, TRAVEL)])
    zero("long v31: bearing grub screws reachable from the side with the carriage in the frame (4 mm path, at rest and lifted)", vol(_spaths, frame) + vol(_spaths, frame_hw))
    _gb = bear_screws.val().BoundingBox()
    true("long v31: grub screws inside the carriage side (|x| <= %.1f) and through their nuts" % CAR_X, max(-_gb.xmin, _gb.xmax) <= CAR_X - 0.2 and vol(bear_screws, bear_nuts) == 0
         and vol(bear_screws, union([xcyl(AY, bz, SCR_D, -40, 40) for bz in BEAR_SCREWS_Z]).intersect(union([box(*sorted((sx * (ROD_X + SIDE_NUT_X0), sx * (ROD_X + SIDE_NUT_X0 + SLOT_T))), -60, 0, 0, 80) for sx in (-1, 1)]))) > 0)
    true("long v31: carriage within the tool width (x +-24) and the arms' outer edge", CAR_X <= ARM_X[1])
    _sp = [(sx * (ROD_X + SIDE_NUT_X0 + SLOT_T / 2), YF + 0.3, bz) for sx in (-1, 1) for bz in BEAR_SCREWS_Z]
    true("long v31: bearing nut slots open at the carriage front", all(not car.val().isInside(cq.Vector(*q)) for q in _sp))
    _stz = box(-200, 200, -60.5, -46.0, 39.5, 68.5 + 1.15 + 0.5)
    _tool_front = frame.cut(box(HOOK_X[0] - 0.01, HOOK_X[1] + 0.01, -60, PLATE_Y[0] + 0.001, HOOK_Z[0] - HOOK_DT - 0.5, HOOK_Z[1] + HOOK_DT + 0.5))
    zero("long: apart from the upper hook nothing is in front of y -46 between z 39.5 and the stations' top + 1.65 (seat drop + 0.5)", vol(_tool_front, _stz))
    true("long: pen clamps and carriage bottom unchanged (same pen tip height)", (z_car0, clamp_zs[0]) == (12.0, 16.0))
    true("long: 2 bearings per pin, gap between them", len(BEAR_ZS) == 2 and BEAR_ZS[1][0] - BEAR_ZS[0][1] >= 10)
    true("long: pen clamp screw heads move in the plate's slot", clamp_zs[0] - HEAD_D / 2 >= PEN_SLOT_Z[0] and clamp_zs[1] + TRAVEL + HEAD_D / 2 <= PEN_SLOT_Z[1] and HEAD_D / 2 + 0.4 <= PEN_SLOT_X)
if not FOUR:
  true("cone shoulder fits in the floor under the spring", CONE_H - CONE_START <= FLOOR - 0.3)
_cb = car.val()
if not FOUR:
  true("bearing stops on the cone (solid just inside the bearing OD above its top)", _cb.isInside(cq.Vector(ROD_X + 3.45, AY, z_b2[1] + 0.06)) and not _cb.isInside(cq.Vector(ROD_X + 3.45, AY, z_b2[1] - 0.06)))
if not FOUR:
  zero("bearings lifted 0.05 mm hit the cone (they stop at their design height)", 0 if vol(up(bearings, 0.05), car) > 0 else 1)
else:
    zero("#18c: washers vs carriage / pins / bearings / springs", vol(washers, car) + vol(washers, pins) + vol(washers, bearings) + vol(washers, springs))
    true("#18c: 2 bearings per side, stacked from the carriage bottom", len(BEAR_ZS) == 2 and BEAR_ZS[0][0] == z_car0 and BEAR_ZS[1][0] == BEAR_ZS[0][1])
    true("#18c: springs stand on the washers (0.5 mm preload)", abs(z_pocket - (BEAR_ZS[1][1] + 2 * WASHER_T)) < 1e-6 and abs(z_br0 - z_pocket - (SPRING_L - PRELOAD)) < 1e-6)
    true("#18c: frame heights unchanged (fits frame #17b)", (z_br0, z_br1, Z_CAR0, z_car1) == (50.0, 58.0, 12.0, 41.0))
    true("#18c: each bearing has its own clamp screw at its middle", BEAR_SCREWS_Z == [17.0, 27.0])
    _ps = [(0.0, PAY - PEN_NUT_R0 - SLOT_T / 2, z_car0 + 0.3), (0.0, PAY - PEN_NUT_R0 - SLOT_T / 2, z_car1 - 0.3)]
    true("#18c: pen nut slots open at the bottom / top face", all(not _cb.isInside(cq.Vector(*q)) for q in _ps))
    true("#18c: bearing bore straight through (no ledge to sag)", not _cb.isInside(cq.Vector(ROD_X + 3.7, AY, z_car1 - 0.5)) and not _cb.isInside(cq.Vector(ROD_X + 3.7, AY, 32.5)))
squeeze = (CAR_H + (SPRING_L - POCKET_DEPTH)) - (z_br0 - z_car0)
C["carriage + springs fit the front opening (squeeze mm)"] = (squeeze, squeeze <= 1.0)
if V11:
    true("11 mm: pins / carriage outline unchanged, pen axis 2 mm back", (AX, AY, PAY, CAR_Y[0]) == (0.0, -28.5, -26.5, -40.0) and abs(CAR_Y[1] + 21.65) < 1e-6)
    true("11 mm: pen >= 1 mm from the back wall (recess and channel)", RECESS_Y - (PAY + PEN_D / 2) >= 1.0)
    true("11 mm: carriage >= 2 mm from the back wall", RECESS_Y - CAR_Y[1] >= 2.0)
    zero("11 mm: carriage moved 2 mm back still clear of the frame (rest and lifted)", vol(car.translate((0, 2.0, 0)), frame) + vol(up(car, L).translate((0, 2.0, 0)), frame))
info = {
    "shelf z": [z_shelf0, Z_CAR0], "carriage z at rest": [z_car0, z_car1], "bearing z": z_b2, "spring pocket floor z": z_pocket,
    "arm z": [z_br0, z_br1], "pin z": [z_pin0, z_pin1], "pin clamp screws z": PIN_SCREW_Z, "bearing clamp screw z": BEAR_SCREW_Z,
    "pen clamp screws z": clamp_zs, "spring at rest / full lift": [spring_rest, spring_rest - TRAVEL], "stop bump height": bump_h,
    "frame bottom below the back plate (mm)": Z_BOT - z_shelf0, "frame top below the back plate top (mm)": round(pbb.zmax - z_br1, 2),
    "carriage size x,y,z": [2 * CAR_X, CAR_Y[1] - YF, CAR_H],
    "pen bore %.1f breaks through the carriage back by (mm)" % (PEN_D + PEN_CLR): round(max(0.0, PAY + (PEN_D + PEN_CLR) / 2 - CAR_Y[1]), 2),
    "pen to back wall / shelf hole / arms (mm)": [round((RECESS_Y if V11 else SPINE_Y) - (PAY + PEN_D / 2), 2), round((PEN_HOLE - PEN_D) / 2, 2), round(ARM_X[0] - PEN_D / 2, 2)],
    "carriage back to back wall (mm)": round((RECESS_Y if V11 else SPINE_Y) - CAR_Y[1], 2),
    "back wall thickness behind the carriage (mm)": round((RECESS_Y if V11 else SPINE_Y) - pbb.ymax, 2) * -1,
    "pen axis (x, y)": [AX, PAY],
}

# ======================= front tool station (#20c, v26) =======================
# Holder frame with the head at the parking spot (nozzle Y = 0): front top extrusion inner face y -60.5, top z 14.1.
# ONE L-shaped dovetail pocket: a big window (with a lead-in chamfer) lets the hook in from behind, then the tool
# slides +x SLIDE mm under the lips to the end stop. Moving the head back (+y) leaves the tool hanging on the lips.
# 1.5 mm play round the hook everywhere (v24: 0.6).
# v28: the stations (#20d one port, #22 / #22b rows, with the lower pocket for the 2-hook frame #19d) are made by
# tool_station_row.py; this old single-hook #20c is no longer built here (it doesn't fit the lower hook).
STATION_HERE = False
if SWAP and STATION_HERE:
    EXT_Y, EXT_TOP, EXT_DEPTH, EXT_H = -60.5, 14.1, 20.0, 20.0
    PL = 1.5                     # play round the hook (y, z and the end stop)
    SLIDE = (HOOK_X[1] - HOOK_X[0]) + 2 * PL + 1.0      # 22: the whole head (+play) moves out from behind the lips
    ST_Y0 = -46.0                # back face of the station (towards the tool); the tool's front is the bridge at -44
    LIP_Y = HOOK_NECK_Y + PL     # -50.5: lips' front face (holds the hook head)
    CAV_Y = HOOK_HEAD_Y - PL     # -57.5: front of the cavity
    ST_Y1 = CAV_Y - 3.5          # -61: front wall
    ST_Z = (HOOK_Z[0] - HOOK_DT - PL - 3.0, HOOK_Z[1] + HOOK_DT + PL + 3.0)   # block z 41.5 .. 66.5
    WEB_Y = (-64.0, -55.0)       # upright web under the block
    BASE_T = 5.0                 # base flange on the extrusion top
    BOLT_Y = EXT_Y - EXT_DEPTH / 2   # -70.5: top slot of the extrusion
    F = 2.0                      # lead-in chamfer round the window (tool side)
    x0, x1 = HOOK_X[0] - PL, HOOK_X[1] + PL              # locked hook x range with play
    w0, w1 = x0 - SLIDE, x1 - SLIDE                      # window
    pk = {0: (x0, x1)}
    ST_X = (w0 - F - 3.0, x1 + 4.0)                      # left end wall beyond the window chamfer, right end stop 4 mm
    block = box(ST_X[0], ST_X[1], ST_Y1, ST_Y0, ST_Z[0], ST_Z[1])
    web = box(ST_X[0], ST_X[1], WEB_Y[0], WEB_Y[1], EXT_TOP + BASE_T - 0.01, ST_Z[0] + 0.01)
    base = box(ST_X[0], ST_X[1], EXT_Y - EXT_DEPTH, WEB_Y[1], EXT_TOP, EXT_TOP + BASE_T)
    station = block.union(web).union(base)
    pts = [(LIP_Y, HOOK_Z[0] - PL), (CAV_Y, HOOK_Z[0] - PL - (LIP_Y - CAV_Y)), (CAV_Y, HOOK_Z[1] + PL + (LIP_Y - CAV_Y)), (LIP_Y, HOOK_Z[1] + PL)]
    station = station.cut(cq.Workplane("YZ").polyline(pts).close().extrude(x1 - w0).translate((w0, 0, 0)))   # dovetail cavity
    station = station.cut(box(w0, x1, LIP_Y - 0.01, ST_Y0 + 1, HOOK_Z[0] - PL, HOOK_Z[1] + PL))               # neck slot
    WZ = (HOOK_Z[0] - HOOK_DT - PL, HOOK_Z[1] + HOOK_DT + PL)
    station = station.cut(box(w0, w1, CAV_Y + 0.01, ST_Y0 + 1, WZ[0], WZ[1]))                               # window
    fpl = cq.Plane(origin=((w0 + w1) / 2, ST_Y0 + 0.01, (WZ[0] + WZ[1]) / 2), xDir=(1, 0, 0), normal=(0, -1, 0))
    station = station.cut(cq.Workplane(fpl).rect(w1 - w0 + 2 * F, WZ[1] - WZ[0] + 2 * F).workplane(offset=F + 0.01).rect(w1 - w0, WZ[1] - WZ[0]).loft())
    BOLT_X = (ST_X[0] + 8.0, ST_X[1] - 8.0)
    for bx in BOLT_X:
        station = station.cut(zcyl(bx, BOLT_Y, 5.5, EXT_TOP - 1, EXT_TOP + BASE_T + 1))
    station = station.clean()
    extrusion = box(-200, 200, EXT_Y - EXT_DEPTH, EXT_Y, EXT_TOP - EXT_H, EXT_TOP)
    bolts = union([zcyl(bx, BOLT_Y, 5.0, EXT_TOP - 6, EXT_TOP + BASE_T).union(zcyl(bx, BOLT_Y, 8.5, EXT_TOP + BASE_T, EXT_TOP + BASE_T + 2.75)) for bx in BOLT_X])
    TOOL = cq.Workplane("XY").add(cq.Compound.makeCompound([p.val() for p in (frame, car, pins, bearings, springs, pin_screws, pin_nuts,
                                                                              bear_screws, bear_nuts, clamp_screws, clamp_nuts, pen)]))
    HEAD = cq.Workplane("XY").add(cq.Compound.makeCompound([dock.val(), carriage_ref.val()]))
    mv = lambda p, dx=0.0, dy=0.0, dz=0.0: p.translate((dx, dy, dz))
    true("station is one body", len(station.solids().vals()) == 1)
    zero("bridge: pin clamp screws clear (access holes)", vol(pin_screws, frame))
    zero("station: parked tool + head clear of the station", vol(TOOL, station) + vol(HEAD, station))
    zero("station: clear of the front extrusion and its bolts", vol(station, extrusion) + vol(station.cut(union([zcyl(bx, BOLT_Y, 5.6, EXT_TOP - 7, EXT_TOP + BASE_T + 0.1) for bx in BOLT_X])), bolts))
    zero("swap dock on the tool: seats with no overlap", vol(dock, frame))
    def free_block(nm, d, a_, b_):
        f1, f2 = vol(mv(frame, d[0] * a_, d[1] * a_, d[2] * a_), station), vol(mv(frame, d[0] * b_, d[1] * b_, d[2] * b_), station)
        C["station: %s (%.1f free / %.1f blocked)" % (nm, a_, b_)] = ((f1, f2), f1 == 0 and f2 > 0)
    free_block("tool drops onto the lower lip", (0, 0, -1), 1.4, 1.6)
    free_block("held when the head pulls back (+y)", (0, 1, 0), 1.4, 4.0)
    free_block("end stop (+x)", (1, 0, 0), 1.4, 1.6)
    _yb = [d / 10 for d in range(14, 41) if vol(mv(frame, dy=d / 10), station) > 0]
    info["hold-back: first blocked +y (mm)"] = _yb[0] if _yb else None
    _slide = sum(vol(mv(TOOL, dx=-t), station) + vol(mv(HEAD, dx=-t), station) for t in [i * SLIDE / 8 for i in range(9)])
    zero("station: tool + head slide out sideways %.0f mm (9 positions)" % SLIDE, _slide)
    APP = 13.0
    _back = sum(vol(mv(TOOL, dx=-SLIDE, dy=d), station) + vol(mv(HEAD, dx=-SLIDE, dy=d), station) for d in (0, 1, 2, 3, 4, 5, 6, 8, 10, 13))
    zero("station: from the window, tool + head move back %.0f mm (10 positions)" % APP, _back)
    _off = sum(vol(mv(TOOL, dx=-SLIDE + ex, dy=d, dz=ez), station) for d in (0, 2, 4, 6) for ex, ez in ((1.0, 1.0), (-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0)))
    zero("station: coming in 1 mm off in x and z still goes through the window", _off)
    _travel = sum(vol(mv(TOOL, dx=d, dy=APP), station) + vol(mv(HEAD, dx=d, dy=APP), station) for d in range(-120, 121, 6))
    zero("station: at y +%.0f the head with the tool passes along x (-120..+120)" % APP, _travel)
    _head_only = sum(vol(mv(HEAD, dy=d), station) for d in (0, 3, 6, 10, 20))
    zero("station: head alone moves back from the parked tool", _head_only)
    _sb = station.val().BoundingBox()
    info["station"] = {"size x,y,z": [round(_sb.xlen, 1), round(_sb.ylen, 1), round(_sb.zlen, 1)], "x range": [round(_sb.xmin, 1), round(_sb.xmax, 1)],
                       "pocket (locked hook x, with play)": [x0, x1], "window x / z": [[w0, w1], list(WZ)], "slide": SLIDE, "play": PL,
                       "approach / leave at y": APP, "bolts x / y": [list(BOLT_X), BOLT_Y], "hook x / head z": [list(HOOK_X), [HOOK_Z[0] - HOOK_DT, HOOK_Z[1] + HOOK_DT]],
                       "tool front (hook head) y": HOOK_HEAD_Y, "volume cm3": round(station.val().Volume() / 1000, 1)}
info.update(info_labels)
print(json.dumps({"checks": {k: v[0] for k, v in C.items()}, "info": info}, indent=1))
print("FAILED:", [k for k, v in C.items() if not v[1]])

# ---------------- export ----------------
os.makedirs(OUT, exist_ok=True)
tol = dict(tolerance=0.02, angularTolerance=0.1)
parts = {"frame": frame, "carriage": car, "pen": pen, "springs": springs, "pins": pins, "bearings": bearings,
         "clamp_screws": clamp_screws, "clamp_nuts": clamp_nuts, "dock": dock, "pin_screws": pin_screws, "pin_nuts": pin_nuts,
         "bear_screws": bear_screws, "bear_nuts": bear_nuts}
if FOUR:
    parts["washers"] = washers
for nm, p in parts.items():
    cq.exporters.export(p, f"{OUT}/{nm}.stl", **tol)
    p.val().exportBrep(f"{OUT}/{nm}.brep")
fr_p = frame_print.rotate((0, 0, 0), (1, 0, 0), -90)
b = fr_p.val().BoundingBox()
fr_p = fr_p.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))
b = car.val().BoundingBox()
car_p = car.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))
FR_STL = "19f_spring_pen_swap_frame_long_pins_one_piece.stl" if LONG else "19e_spring_pen_swap_frame_2hooks.stl" if SWAP else ("17b_spring_pen_frame_11mm.stl" if V11 else "17_spring_pen_frame.stl")
cq.exporters.export(fr_p, f"{OUT}/{FR_STL}", **tol)
CAR_STL = ("18g_spring_pen_carriage_long_side_screws%s.stl" % ("_%gmm_pen" % PEN_HOLE_LONG if PEN_HOLE_LONG else "")) if LONG else ("18c_spring_pen_carriage_10mm_hole_4_bearings.stl" if PEN_VARIANT == 10 else "18c_spring_pen_carriage_10.25mm_4_bearings.stl") if FOUR else "18d_spring_pen_carriage_10mm_hole.stl" if PEN_VARIANT == 10 else ("18b_spring_pen_carriage_11mm.stl" if V11 else "18_spring_pen_carriage.stl")
cq.exporters.export(car_p, f"{OUT}/{CAR_STL}", **tol)
grey = cq.Color(0.3, 0.3, 0.3)
asm = (cq.Assembly(name="Spring pen cartridge (straight)")
       .add(frame_print, name="Spring pen frame", color=cq.Color(0.75, 0.75, 0.78))
       .add(car, name="Spring pen carriage", color=cq.Color(0.35, 0.35, 0.85))
       .add(pen, name="Pen 9.5 mm (reference, spring pen)", color=cq.Color(0.15, 0.15, 0.15))
       .add(springs, name="Springs 5.5 x 17.5 (reference)", color=cq.Color(0.85, 0.6, 0.1))
       .add(pins, name="Pins 3 x %d (reference)" % PIN_L, color=cq.Color(0.8, 0.8, 0.82))
       .add(bearings, name=("LM3UU bearings x4 (reference)" if (FOUR or LONG) else "LM3UU bearings x2 (reference)"), color=cq.Color(0.55, 0.55, 0.6))
       .add(clamp_screws, name="Pen clamp screws M3 x 8 (reference)", color=grey)
       .add(clamp_nuts, name="Pen clamp nuts M3 (reference)", color=cq.Color(0.7, 0.4, 0.1))
       .add(pin_screws, name="Pin clamp screws M3 x 8 (reference)", color=grey)
       .add(pin_nuts, name="Pin clamp nuts M3 (reference)", color=cq.Color(0.7, 0.4, 0.1))
       .add(bear_screws, name=("Bearing grub screws M3 x 5 (reference)" if SIDE_BEAR else "Bearing clamp screws M3 x 10 (reference)"), color=grey)
       .add(bear_nuts, name="Bearing clamp nuts M3 (reference)", color=cq.Color(0.7, 0.4, 0.1)))
if FOUR:
    asm.add(washers, name="Spring washers M3 x4 (reference)", color=grey)
asm.save(f"{OUT}/spring_pen_cartridge.step")
if SWAP and STATION_HERE:
    # station: printed standing on its right end (x up), so the pockets and dovetails need no supports
    st_p = station.rotate((0, 0, 0), (0, 1, 0), 90)     # +90 about y: the right end (x max) goes down onto the bed
    b = st_p.val().BoundingBox()
    st_p = st_p.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))
    cq.exporters.export(st_p, f"{OUT}/20c_spring_pen_swap_station_1hook.stl", **tol)
    station.val().exportBrep(f"{OUT}/station.brep")
    cq.exporters.export(station, f"{OUT}/station.stl", **tol)
    (cq.Assembly(name="Spring pen swap station 1 hook").add(station, name="Station", color=cq.Color(0.9, 0.55, 0.2))
     .add(bolts, name="Station bolts M5 x 10 (reference)", color=grey)).save(f"{OUT}/spring_pen_swap_station_1hook.step")
json.dump({"z_pocket": z_pocket, "z_br0": z_br0, "TRAVEL": TRAVEL, "AY": AY, "ROD_X": ROD_X, "z_car0": z_car0, "z_car1": z_car1,
           "z_br1": z_br1, "Z_BOT": z_shelf0, "YF": YF, "PF": PF, "bump_h": bump_h, "z_pin1": z_pin1, "z_pin0": z_pin0,
           "clamp_zs": clamp_zs, "spring_rest": spring_rest, "CAR_X": CAR_X, "z_b1": z_b1, "z_b2": z_b2,
           "PIN_SCREW_Z": PIN_SCREW_Z, "BEAR_SCREW_Z": BEAR_SCREW_Z}, open(f"{OUT}/params.json", "w"))
print("exported to", OUT)
