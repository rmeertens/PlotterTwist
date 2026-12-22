"""Spring pen cartridge v13 (prototype) - straight pen, only upward play.
Guides: 2 smooth 3 x 50 mm steel pins (TA-VIGOR dowel pins / shelf pegs), 2 x LM3UU linear ball bearings (one per pin)
(3 bore, 7 OD, 10 long) pressed into the carriage, 2 springs 5.5 OD x 17.5 over the pins. Pen clamped with 2 x M3 x 8.
No guide screws, no cutting.

Holder frame, mm: x along the gantry (0 = old nozzle), y = 0 at the carriage plate face (-y = forward),
z up from the carriage plate's bottom edge. The brush / pen axis is at x 0, y -28.5.
The back plate (magnets, cones, notch) is cut straight from the brush cartridge (#7) out of the Fusion STEP.

  * Frame (one print): solid 8.5 mm back over the whole plate, two arms at the top, a 6 mm shelf, gussets.
    Each pin drops through a slip-fit hole in the arm into a blind hole in the shelf (4 mm deep, 2 mm floor with a
    1.5 mm push-out hole), so nothing sticks out under the cartridge. Pin top is flush with the top of the arm and is
    held down by an M3 washer under an M3 x 6 screw next to it (self-tapping into a 2.5 mm blind hole in the arm):
    undo the screw and the pin slides out, so pins and bearings can be re-used.
  * Carriage (one print): one LM3UU per side, pressed in from the bottom through a plain 7.4 mm bore up into a ribbed
    seat against a 1 mm floor; the spring stands on that floor in an 8 mm deep pocket and presses on the underside of the arm.
  * Assembly: bearings into the carriage -> clamp nuts in -> springs in the pockets -> slide carriage into the frame
    from the front -> push the pins down from the top through arm, spring and both bearings into the shelf.
"""
import sys, json, os, math
import cadquery as cq

HERE = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
T = cq.Vector(-32.5, -54.8, -102.1)   # world -> holder frame (Tool cartridge placement in the fixture)

# ---------------- parameters ----------------
AX, AY = 0.0, -28.5          # pen axis (same as the brush)
PEN_D, PEN_CLR = 9.5, 0.3
PF = -17.5                   # front face of the back plate
YF = -40.0                   # front of the carriage centre body
Z_BOT = 4.0                  # bottom of the frame (= bottom of the back plate)
ROD_X = 12.5                 # pins at x = +-12.5, y = AY
PIN_D, PIN_L = 3.0, 50.0     # 3 x 50 mm steel pins
SHELF_HOLE = 3.15            # slip fit: the pin drops in (held by the retaining screw at the top)
ARM_HOLE = 3.2               # slip fit
SHELF_T = 6.0
SHELF_HOLE_DEPTH = 4.0       # pin engagement in the shelf (floor = SHELF_T - depth = 2 mm)
POKE_D = 1.5                 # push-out hole in the shelf floor
ARM_T = 7.0                  # 7 so the retaining screw has 6.5 mm of plastic to bite into
RET_D, RET_PILOT, RET_L = 3.0, 2.5, 6.0     # M3 x 6 retaining screw, self-tapping into a 2.5 mm hole
RET_HEAD_D, RET_HEAD_H = 5.5, 3.0
RET_OFF = 4.0                # screw centre this far outboard of the pin centre (in x)
WASHER_D, WASHER_T = 7.0, 0.5   # M3 washer (ISO 7089): covers 1 mm of the pin end
BEAR_OD, BEAR_L, BEAR_ID = 7.0, 10.0, 3.0      # LM3UU
BEAR_POCKET = 7.1            # plain slip-fit pocket, no ribs: the bearing slides in from below
HEAD_RECESS = 3.2            # the bearing sits this far up from the carriage bottom; the retaining screw head fits under it
BS_OFF = 5.65                # bearing retaining screw (M3 x 6) centre, this far from the pin axis, 45 deg towards the pen + front
BS_PILOT, BS_PILOT_DEPTH = 2.5, 7.0
BS_HEAD_D, BS_HEAD_H, BS_CB = 5.5, 3.0, 6.0  # M3 socket head, counterbore 6.0 x HEAD_RECESS
FLOOR = 8.8                  # plastic between the bearing top and the spring pocket floor (keeps all heights of v12)
PIN_CLEAR_IN_CARRIAGE = 3.6  # hole for the pin through the carriage outside the bearings
CAR_X = 18.0
CAR_Y = (YF, -23.0)
SPRING_OD, SPRING_ID, SPRING_L = 5.5, 4.3, 17.5
POCKET_D, POCKET_DEPTH = 6.2, 8.0
PRELOAD = 0.5
TRAVEL = 6.0
PEN_HOLE = 12.0
CLAMP_Z = (7.0, 19.0)
CLAMP_L = 8.0
CLAMP_D = 3.0
CLAMP_HEAD_D, CLAMP_HEAD_H = 5.5, 3.0
CLAMP_NUT_AF, CLAMP_NUT_T, CLAMP_NUT_AC = 5.5, 2.4, 6.35
NUT_R0 = 6.2
NOTCH = (-6.5, 29.0)

z_car0 = Z_BOT + SHELF_T                                  # 10: carriage rests on the shelf
z_b2 = (z_car0 + HEAD_RECESS, z_car0 + HEAD_RECESS + BEAR_L)   # the bearing (z_b1 kept for the json)
z_b1 = z_b2
z_pocket = z_b2[1] + FLOOR                                # spring stands here
z_car1 = z_pocket + POCKET_DEPTH
CAR_H = z_car1 - z_car0
z_br0 = z_pocket + SPRING_L - PRELOAD                     # arm underside
z_br1 = z_br0 + ARM_T
GAP = z_br0 - z_car1
bump_h = GAP - TRAVEL
spring_rest = z_br0 - z_pocket
z_pin0 = Z_BOT + SHELF_T - SHELF_HOLE_DEPTH               # pin bottom (in the shelf)
z_pin1 = z_pin0 + PIN_L                                   # pin top
RET_X = ROD_X + RET_OFF      # retaining screws at x = +-RET_X, y = AY

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def ycyl(x, z, d, y0, y1):
    return cq.Workplane("XZ").workplane(offset=-y1).center(x, z).circle(d / 2).extrude(y1 - y0)


def zhex(x, y, af, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).polygon(6, af / 0.8660254).extrude(z1 - z0)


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


cart = load("cart")
dock = load("dock")
carriage_ref = load("carriage")

# ---------------- back plate from the brush cartridge ----------------
cbb = cart.val().BoundingBox()
plate = cart.intersect(box(cbb.xmin - 1, cbb.xmax + 1, PF - 0.001, cbb.ymax + 1, cbb.zmin - 1, cbb.zmax + 1))
pbb = plate.val().BoundingBox()
# everything on the dock that sticks out past its front face (locating cones, bottom ledge): keep clear of it
# with its real shape + 0.3-0.4 mm clearance (v1/v2 used a bounding-box cylinder here, which cut a 2 mm gap
# between the plate and the frame across almost the whole width)
dock_front = dock.intersect(box(-60, 60, -30, -13.5, -10, 80))
dock_clear = union([dock_front.translate(d) for d in ((0, 0, 0), (0, -0.4, 0), (0.3, 0, 0), (-0.3, 0, 0), (0, 0, 0.3), (0, 0, -0.3),
                                                       (0.3, -0.4, 0), (-0.3, -0.4, 0), (0, -0.4, 0.3), (0, -0.4, -0.3))])
cones = dock_front

# ---------------- frame ----------------
SPINE_Y = -22.0
ARM_Y = -36.0
ARM_X = (6.0, 22.0)
GUS_X = (19.0, 22.0)
BOLT = (-15.6, 16.03, 13.0, -12.05)
BOLT_CLEAR = 3.0
BOLT_FRONT_CLEAR = 5.5
NOTCH_FILL_Y = BOLT[3] - BOLT_FRONT_CLEAR
spine = box(pbb.xmin, pbb.xmax, SPINE_Y, PF, Z_BOT, pbb.zmax)
notch_fill = box(pbb.xmin, NOTCH[0] + 0.01, PF - 0.01, pbb.ymax, Z_BOT, NOTCH[1]).cut(
    ycyl(BOLT[0], BOLT[1], BOLT[2] + 2 * BOLT_CLEAR, NOTCH_FILL_Y, pbb.ymax + 1))
arms = union([box(ARM_X[0], ARM_X[1], ARM_Y, SPINE_Y + 0.01, z_br0, z_br1),
              box(-ARM_X[1], -ARM_X[0], ARM_Y, SPINE_Y + 0.01, z_br0, z_br1)])
shelf = box(-22, 22, ARM_Y, SPINE_Y + 0.01, Z_BOT, Z_BOT + SHELF_T)
def gusset(x0, x1, z_edge, z_tip):
    # triangle in the y-z plane: full depth (SPINE_Y..ARM_Y) at z_edge, narrowing to the spine at z_tip
    pts = [(SPINE_Y + 0.01, z_edge), (ARM_Y, z_edge), (SPINE_Y + 0.01, z_tip)]
    tri = cq.Workplane("YZ").polyline(pts).close().extrude(x1 - x0)
    return tri.translate((x0, 0, 0))


gussets = union([gusset(x0, x1, z, zt) for (x0, x1) in ((GUS_X[0], GUS_X[1]), (-GUS_X[1], -GUS_X[0]))
                 for (z, zt) in ((z_br0, z_br0 - 14), (Z_BOT + SHELF_T, Z_BOT + SHELF_T + 14))])
frame_core = union([spine, notch_fill, arms, shelf, gussets])
for sx in (-1, 1):
    x = sx * ROD_X
    frame_core = frame_core.cut(zcyl(x, AY, SHELF_HOLE, z_pin0, Z_BOT + SHELF_T + 0.01))     # blind hole for the pin
    frame_core = frame_core.cut(zcyl(x, AY, POKE_D, Z_BOT - 1, z_pin0 + 0.01))               # push-out hole
    frame_core = frame_core.cut(zcyl(x, AY, ARM_HOLE, z_br0 - 0.01, z_br1 + 1))              # pin through the arm
    frame_core = frame_core.cut(zcyl(sx * RET_X, AY, RET_PILOT, z_br1 - RET_L - 0.5 + WASHER_T, z_br1 + 1))    # retaining screw, blind
frame_core = frame_core.cut(zcyl(AX, AY, PEN_HOLE, Z_BOT - 1, Z_BOT + SHELF_T + 1))
frame = plate.union(frame_core)
frame = frame.cut(dock_clear.cut(box(-60, 60, PF, 0, -10, 80)))
frame = frame.clean()

# ---------------- carriage ----------------
WING_Y = (CAR_Y[1], -34.5)
car = union([box(-CAR_X, CAR_X, WING_Y[1], WING_Y[0], z_car0, z_car1),
             box(-8.5, 8.5, YF, WING_Y[0], z_car0, z_car1)])
for (a, b) in ((6.6, 9.0), (16.2, CAR_X)):
    for (x0, x1) in ((a, b), (-b, -a)):
        car = car.union(box(x0, x1, -34.0, -24.0, z_car1, z_car1 + bump_h))
car = car.cut(zcyl(AX, AY, PEN_D + PEN_CLR, z_car0 - 1, z_car1 + 1))


def bs_xy(sx):
    # bearing retaining screw position for the pin at x = sx * ROD_X
    d = BS_OFF / math.sqrt(2)
    return sx * (ROD_X - d), AY - d


def bearing_pocket(x, ribs=True):
    # plain 7.1 bore from the bottom up to the top of the bearing + counterbore and pilot for the retaining screw
    sx = 1 if x > 0 else -1
    bx, by = bs_xy(sx)
    return (zcyl(x, AY, BEAR_POCKET, z_car0 - 1, z_b2[1])
            .union(zcyl(bx, by, BS_CB, z_car0 - 1, z_b2[0]))
            .union(zcyl(bx, by, BS_PILOT, z_b2[0] - 0.01, z_b2[0] + BS_PILOT_DEPTH)))


for sx in (-1, 1):
    x = sx * ROD_X
    car = car.cut(bearing_pocket(x))
    car = car.cut(zcyl(x, AY, PIN_CLEAR_IN_CARRIAGE, z_b2[1] - 0.01, z_car1 + 1))        # through the floor
    car = car.cut(zcyl(x, AY, POCKET_D, z_pocket, z_car1 + 1))                           # spring pocket
t, w = CLAMP_NUT_T + 0.2, CLAMP_NUT_AF + 0.3
clamp_zs = [z_car0 + dz for dz in CLAMP_Z]
for zc in clamp_zs:
    car = car.cut(ycyl(AX, zc, CLAMP_D + 0.4, YF - 1, AY))
    car = car.cut(box(AX - CLAMP_NUT_AC / 2 - 0.2, 8.5 + 1, AY - NUT_R0 - t, AY - NUT_R0, zc - w / 2, zc + w / 2))
car = car.clean()

# ---------------- hardware (real sizes) ----------------
tip = (cq.Workplane("XY").workplane(offset=z_car0 - 53).center(AX, AY).circle(0.6)
       .workplane(offset=8).circle(PEN_D / 2).loft())
pen = tip.union(zcyl(AX, AY, PEN_D, z_car0 - 45, z_car0 + 85))
pins = union([zcyl(sx * ROD_X, AY, PIN_D, z_pin0, z_pin1) for sx in (-1, 1)])
ret_screws = union([zcyl(sx * RET_X, AY, RET_D, z_br1 + WASHER_T - RET_L, z_br1 + WASHER_T)
                    .union(zcyl(sx * RET_X, AY, RET_HEAD_D, z_br1 + WASHER_T, z_br1 + WASHER_T + RET_HEAD_H))
                    .union(zcyl(sx * RET_X, AY, WASHER_D, z_br1, z_br1 + WASHER_T).cut(zcyl(sx * RET_X, AY, 3.2, z_br1 - 1, z_br1 + 1)))
                    for sx in (-1, 1)])
bear_screws = union([zcyl(*bs_xy(sx), BS_HEAD_D, z_b2[0] - BS_HEAD_H, z_b2[0]).union(zcyl(*bs_xy(sx), RET_D, z_b2[0], z_b2[0] + RET_L))
                     for sx in (-1, 1)])
bearings = union([zcyl(sx * ROD_X, AY, BEAR_OD, z_b2[0], z_b2[1]).cut(zcyl(sx * ROD_X, AY, BEAR_ID, z_b2[0] - 1, z_b2[1] + 1))
                  for sx in (-1, 1)])


def springs_at(lift):
    return union([zcyl(sx * ROD_X, AY, SPRING_OD, z_pocket + lift, z_br0).cut(
        zcyl(sx * ROD_X, AY, SPRING_ID, z_pocket + lift - 1, z_br0 + 1)) for sx in (-1, 1)])


springs = springs_at(0)
y_pen_front = AY - PEN_D / 2
clamp_screws = union([ycyl(AX, zc, CLAMP_D, y_pen_front - CLAMP_L, y_pen_front).union(
    ycyl(AX, zc, CLAMP_HEAD_D, y_pen_front - CLAMP_L - CLAMP_HEAD_H, y_pen_front - CLAMP_L)) for zc in clamp_zs])
clamp_nuts = union([yhex(AX, zc, CLAMP_NUT_AF, AY - NUT_R0 - CLAMP_NUT_T - 0.1, AY - NUT_R0 - 0.1).cut(
    ycyl(AX, zc, CLAMP_D, AY - NUT_R0 - CLAMP_NUT_T - 1, AY - NUT_R0 + 1)) for zc in clamp_zs])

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
true("carriage is one body", len(car.solids().vals()) == 1)
_fs = frame.val()
_pts = [(x, z) for x in range(-22, 23, 2) for z in range(6, 57, 2)]
_j = sum(1 for (x, z) in _pts if all(_fs.isInside(cq.Vector(x, y, z)) for y in (-21.5, -19.5, -17.6))) / len(_pts)
C["spine solid over the whole back (fraction)"] = (round(_j, 3), _j > 0.95)
zero("frame vs dock", vol(frame, dock))
zero("frame vs Ender carriage", vol(frame, carriage_ref))
zero("clearance to the Ender carriage + bolt >= 2.9 mm", vol(frame, carriage_ref.translate((0, -2.9, 0))))
moving = union([car, bearings, clamp_screws, clamp_nuts, bear_screws])
zero("carriage (+bearings, clamp screws/nuts) vs frame, at rest", vol(moving, frame))
zero("... lifted %.2f" % L, vol(up(moving, L), frame))
v = vol(up(car, TRAVEL + 0.2), frame)
C["stop bumps touch the arms just past %.0f mm" % TRAVEL] = (v, v > 0)
zero("carriage slides in from the front (5 positions)", sum(vol(car.translate((0, -d, 0)), frame) for d in (4, 8, 12, 16, 20)))
zero("carriage vs dock", vol(moving, dock))
zero("pen vs frame / carriage", vol(pen, frame) + vol(pen, car))
zero("pins vs carriage (the pin only touches the bearings)", vol(pins, car))
zero("pins vs carriage lifted", vol(pins, up(car, L)))
_pin_in_frame = vol(pins, frame)
zero("pins vs frame (holes are exact size, real fit is the print tolerance)", _pin_in_frame)
zero("bearings vs carriage (slip fit, nothing pressed)", vol(bearings, car))
zero("bearing screw heads vs carriage / bearings / pins", vol(bear_screws.cut(union([zcyl(*bs_xy(sx), 3.2, z_b2[0] - 0.01, z_b2[0] + 10) for sx in (-1, 1)])), car) + vol(bear_screws, bearings) + vol(bear_screws, pins) + vol(bear_screws, up(pins, 0)))
_head_over = BEAR_OD / 2 + BS_HEAD_D / 2 - BS_OFF
C["screw head overlaps the bearing end (mm)"] = (round(_head_over, 2), _head_over >= 0.5)
_bwall = BS_OFF - BS_PILOT / 2 - BEAR_POCKET / 2
C["wall between bearing pocket and screw hole (mm)"] = (round(_bwall, 2), _bwall >= 0.8)
true("screw head not below the carriage (carriage rests on the shelf)", z_b2[0] - BS_HEAD_H >= z_car0 + 0.1)
true("screw thread inside its pilot hole", RET_L <= BS_PILOT_DEPTH - 0.5)
zero("bearing screws vs frame (at rest and lifted)", vol(bear_screws, frame) + vol(up(bear_screws, L), frame))
zero("bearing screw pilots vs pen bore / clamp nut slots", vol(union([zcyl(*bs_xy(sx), BS_PILOT + 1.0, z_b2[0], z_b2[0] + BS_PILOT_DEPTH) for sx in (-1, 1)]), union([zcyl(AX, AY, PEN_D + PEN_CLR, z_car0, z_car1)] + [box(AX - CLAMP_NUT_AC / 2 - 0.2, 8.5 + 1, AY - NUT_R0 - t, AY - NUT_R0, zc - w / 2, zc + w / 2) for zc in clamp_zs])))
zero("pins vs bearings bore", vol(pins, bearings))
zero("springs vs carriage / frame / pins, at rest", vol(springs, car) + vol(springs, frame) + vol(springs, pins))
zero("springs vs carriage / frame, lifted", vol(springs_at(L), up(car, L)) + vol(springs_at(L), frame))
zero("clamp screws + nuts vs carriage", vol(clamp_screws, car) + vol(clamp_nuts, car))
true("clamp screw goes right through its nut", (y_pen_front - CLAMP_L) < (AY - NUT_R0 - CLAMP_NUT_T - 0.1))
true("pin top not above the back plate", z_pin1 <= pbb.zmax)
true("pin top flush with the arm top (so the screw head holds it)", abs(z_pin1 - z_br1) < 0.01)
_cover = WASHER_D / 2 - (RET_OFF - PIN_D / 2)
C["washer covers the pin end (mm of the pin's edge)"] = (round(_cover, 2), _cover >= 0.8)
true("washer sits on the arm, not over the edge or the spine", RET_X - WASHER_D / 2 >= ARM_X[0] and RET_X + WASHER_D / 2 <= ARM_X[1] and AY + WASHER_D / 2 <= SPINE_Y and AY - WASHER_D / 2 >= ARM_Y)
zero("retaining screws + washers vs frame above the arm (spine etc.)", vol(ret_screws, frame.cut(box(-60, 60, -60, 0, -10, z_br1))))
zero("retaining screws vs pins / springs / carriage (also lifted)", vol(ret_screws, pins) + vol(ret_screws, springs) + vol(ret_screws, car) + vol(ret_screws, up(car, L)))
_floor = (z_br1 - RET_L - 0.5 + WASHER_T) - z_br0
C["plastic left under the retaining screw hole (mm)"] = (round(_floor, 2), _floor >= 0.4)
_web = RET_OFF - RET_PILOT / 2 - ARM_HOLE / 2
C["wall between pin hole and screw hole (mm)"] = (round(_web, 2), _web >= 1.0)
true("pin reaches through the whole arm", z_pin1 >= z_br1 - 0.01)
true("pin stays through the bearing at full lift", z_pin1 >= z_b2[1] + TRAVEL and z_pin0 <= z_b2[0])
true("nothing below the frame bottom", min(frame.val().BoundingBox().zmin, pins.val().BoundingBox().zmin) >= Z_BOT - 0.01)
squeeze = (CAR_H + (SPRING_L - POCKET_DEPTH)) - (z_br0 - z_car0)
C["carriage + springs fit the front opening (squeeze mm)"] = (squeeze, squeeze <= 1.0)
info = {
    "shelf z": [Z_BOT, z_car0], "carriage z at rest": [z_car0, z_car1], "bearing z": z_b2, "plain lead-in bore z": [z_car0, z_b2[0]],
    "spring pocket floor z": z_pocket, "arm z": [z_br0, z_br1], "pin z": [z_pin0, z_pin1],
    "spring at rest / full lift": [spring_rest, spring_rest - TRAVEL], "stop bump height": bump_h,
    "pin in shelf / in arm (mm)": [SHELF_HOLE_DEPTH, round(z_pin1 - z_br0, 2)], "retaining screw": "M3 x 6 + M3 washer, 2.5 mm self-tap hole %.1f deep, %.1f mm outboard of each pin" % (RET_L + 0.5 - WASHER_T, RET_OFF),
    "pin top below plate top (mm)": round(pbb.zmax - z_pin1, 2),
    "walls round bearing pocket (to pen bore / outer / front / back)": [round(ROD_X - BEAR_POCKET / 2 - (PEN_D + PEN_CLR) / 2, 2), round(CAR_X - ROD_X - BEAR_POCKET / 2, 2), round((AY - BEAR_POCKET / 2) - WING_Y[1], 2), round(WING_Y[0] - (AY + BEAR_POCKET / 2), 2)],
    "plastic in front of clamp nut": round((AY - NUT_R0 - t) - YF, 2),
    "clamp screw": "M3 x %d: head stands %.2f mm off the carriage front when tight" % (CLAMP_L, YF - (y_pen_front - CLAMP_L)),
    "carriage size x,y,z": [2 * CAR_X, round(WING_Y[0] - YF, 1), CAR_H],
    "bearing retention": "slip fit %.2f pocket, held up against the shoulder by an M3 x 6 screw head (%.2f mm overlap), screw at %s" % (BEAR_POCKET, BEAR_OD / 2 + BS_HEAD_D / 2 - BS_OFF, [tuple(round(v, 2) for v in bs_xy(sx)) for sx in (-1, 1)]),
}
print(json.dumps({"checks": {k: v[0] for k, v in C.items()}, "info": info}, indent=1))
print("FAILED:", [k for k, v in C.items() if not v[1]])

# ---------------- export ----------------
os.makedirs(OUT, exist_ok=True)
tol = dict(tolerance=0.02, angularTolerance=0.1)
parts = {"frame": frame, "carriage": car, "pen": pen, "springs": springs, "pins": pins, "bearings": bearings,
         "clamp_screws": clamp_screws, "bear_screws": bear_screws, "clamp_nuts": clamp_nuts, "dock": dock, "ret_screws": ret_screws}
for nm, p in parts.items():
    cq.exporters.export(p, f"{OUT}/{nm}.stl", **tol)
    p.val().exportBrep(f"{OUT}/{nm}.brep")
fr_p = frame.rotate((0, 0, 0), (1, 0, 0), -90)
b = fr_p.val().BoundingBox()
fr_p = fr_p.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))
b = car.val().BoundingBox()
car_p = car.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))
cq.exporters.export(fr_p, f"{OUT}/17_spring_pen_frame.stl", **tol)
cq.exporters.export(car_p, f"{OUT}/18_spring_pen_carriage.stl", **tol)
asm = (cq.Assembly(name="Spring pen cartridge (straight)")
       .add(frame, name="Spring pen frame", color=cq.Color(0.75, 0.75, 0.78))
       .add(car, name="Spring pen carriage", color=cq.Color(0.35, 0.35, 0.85))
       .add(pen, name="Pen 9.5 mm (reference, spring pen)", color=cq.Color(0.15, 0.15, 0.15))
       .add(springs, name="Springs 5.5 x 17.5 (reference)", color=cq.Color(0.85, 0.6, 0.1))
       .add(pins, name="Pins 3 x 50 (reference)", color=cq.Color(0.8, 0.8, 0.82))
       .add(bearings, name="LM3UU bearings x2 (reference)", color=cq.Color(0.55, 0.55, 0.6))
       .add(clamp_screws, name="Clamp screws M3 x 8 (reference)", color=cq.Color(0.3, 0.3, 0.3))
       .add(ret_screws, name="Pin retaining screws M3 x 6 + washers (reference)", color=cq.Color(0.3, 0.3, 0.3))
       .add(bear_screws, name="Bearing retaining screws M3 x 6 (reference)", color=cq.Color(0.3, 0.3, 0.3))
       .add(clamp_nuts, name="Clamp nuts M3 (reference)", color=cq.Color(0.3, 0.3, 0.3)))
asm.save(f"{OUT}/spring_pen_cartridge.step")
json.dump({"z_pocket": z_pocket, "z_br0": z_br0, "TRAVEL": TRAVEL, "AY": AY, "ROD_X": ROD_X, "z_car0": z_car0, "z_car1": z_car1,
           "z_br1": z_br1, "Z_BOT": Z_BOT, "YF": YF, "PF": PF, "bump_h": bump_h, "z_pin1": z_pin1, "z_pin0": z_pin0,
           "clamp_zs": clamp_zs, "spring_rest": spring_rest, "CAR_X": CAR_X, "z_b1": z_b1, "z_b2": z_b2}, open(f"{OUT}/params.json", "w"))
print("exported to", OUT)
