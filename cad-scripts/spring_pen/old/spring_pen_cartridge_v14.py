"""Spring pen cartridge v14 (prototype) - straight pen, only upward play.
Guides: 2 smooth 3 x 50 mm steel pins, 2 x LM3UU linear ball bearings (one per pin), 2 springs 5.5 OD x 17.5 over
the pins. Everything is held the same way as the pen: an M3 screw from the front pushing on it, with a captive M3 nut
in a slot that slides in from the side. No press fits, no ribs, no self-tapping.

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
T = cq.Vector(-32.5, -54.8, -102.1)   # world -> holder frame (Tool cartridge placement in the fixture)

# ---------------- parameters ----------------
AX, AY = 0.0, -28.5          # pen axis (same as the brush)
PEN_D, PEN_CLR = 9.5, 0.3
PF = -17.5                   # front face of the back plate
YF = -40.0                   # front of the carriage
Z_BOT = 4.0                  # bottom of the back plate
Z_CAR0 = 10.0                # top of the shelf = carriage bottom at rest
ROD_X = 12.5                 # pins at x = +-12.5, y = AY
PIN_D, PIN_L = 3.0, 50.0     # 3 x 50 mm steel pins
SHELF_HOLE = 3.15            # slip fit; the clamp screw holds the pin
ARM_HOLE = 3.2
SHELF_T = 8.0                # 8 so an M3 nut fits across it (shelf z 2-10, 2 mm below the back plate)
ARM_T = 8.0                  # 8 for the same reason (arm z 49-57)
POKE_D = 1.5                 # push-out hole in the shelf floor
NUT_AF, NUT_T, NUT_AC = 5.5, 2.4, 6.35       # M3 nut
SLOT_T, SLOT_W = NUT_T + 0.2, NUT_AF + 0.3   # nut slot 2.6 x 5.8
CLR = 3.4                    # M3 clearance hole
SCR_D, HEAD_D, HEAD_H = 3.0, 5.5, 3.0         # M3 socket head
PIN_SCREW_Z = (6.0, 53.0)    # pin clamp screws: in the shelf / in the arm
PIN_NUT_R0 = 2.9             # nut slot starts this far in front of the pin axis (1.3 mm of plastic to the pin hole)
PIN_SCREW_L = 8
BEAR_OD, BEAR_L, BEAR_ID = 7.0, 10.0, 3.0    # LM3UU
BEAR_POCKET = 7.1            # plain slip-fit pocket, open at the bottom
Z_BEAR = 20.0                # bearing bottom (top = 30, against a shoulder)
BEAR_SCREW_Z = 25.0
BEAR_NUT_R0 = 4.85           # 1.3 mm of plastic between pocket and nut
BEAR_SCREW_L = 10
FLOOR = 2.0                  # between the bearing top and the spring pocket floor
PIN_CLEAR_IN_CARRIAGE = 3.6
CAR_X = 18.0
CAR_Y = (YF, -23.0)
SPRING_OD, SPRING_ID, SPRING_L = 5.5, 4.3, 17.5
POCKET_D, POCKET_DEPTH = 6.2, 8.0
PRELOAD = 0.5
TRAVEL = 6.0
PEN_HOLE = 12.0
CLAMP_Z = (4.0, 26.0)        # pen clamp screws above the carriage bottom (z 14 and 36)
CLAMP_L = 8
PEN_NUT_R0 = 6.2
NOTCH = (-6.5, 29.0)

z_car0 = Z_CAR0
z_shelf0 = Z_CAR0 - SHELF_T                               # 2
z_b2 = (Z_BEAR, Z_BEAR + BEAR_L)
z_b1 = z_b2
z_pocket = z_b2[1] + FLOOR                                # 32: spring stands here
z_car1 = z_pocket + POCKET_DEPTH                          # 40
CAR_H = z_car1 - z_car0
z_br0 = z_pocket + SPRING_L - PRELOAD                     # 49: arm underside
z_br1 = z_br0 + ARM_T                                     # 57
GAP = z_br0 - z_car1
bump_h = GAP - TRAVEL
spring_rest = z_br0 - z_pocket
z_pin0 = PIN_SCREW_Z[0] - PIN_D / 2                       # 4.5: the screw meets the pin with its full width
z_pin1 = z_pin0 + PIN_L                                   # 54.5
SHELF_HOLE_DEPTH = Z_CAR0 - z_pin0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def ycyl(x, z, d, y0, y1):
    return cq.Workplane("XZ").workplane(offset=-y1).center(x, z).circle(d / 2).extrude(y1 - y0)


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


def nut_slot(x_axis, r0, zc, x_out):
    # slot for an M3 nut in front of an axis at (x_axis, AY), open towards x_out (the side it slides in from)
    x0, x1 = (x_axis - NUT_AC / 2 - 0.2, x_out) if x_out > x_axis else (x_out, x_axis + NUT_AC / 2 + 0.2)
    return box(x0, x1, AY - r0 - SLOT_T, AY - r0, zc - SLOT_W / 2, zc + SLOT_W / 2)


def clamp_hw(x, zc, r_obj, r0, length):
    # M3 screw from the front, tip touching the object (radius r_obj round (x, AY)); nut in its slot
    tip = AY - r_obj
    scr = ycyl(x, zc, SCR_D, tip - length, tip).union(ycyl(x, zc, HEAD_D, tip - length - HEAD_H, tip - length))
    nut = yhex(x, zc, NUT_AF, AY - r0 - NUT_T - 0.1, AY - r0 - 0.1).cut(ycyl(x, zc, SCR_D, AY - r0 - 5, AY - r0 + 1))
    return scr, nut


cart = load("cart")
dock = load("dock")
carriage_ref = load("carriage")

# ---------------- back plate from the brush cartridge ----------------
cbb = cart.val().BoundingBox()
plate = cart.intersect(box(cbb.xmin - 1, cbb.xmax + 1, PF - 0.001, cbb.ymax + 1, cbb.zmin - 1, cbb.zmax + 1))
pbb = plate.val().BoundingBox()
dock_front = dock.intersect(box(-60, 60, -30, -13.5, -10, 80))
dock_clear = union([dock_front.translate(d) for d in ((0, 0, 0), (0, -0.4, 0), (0.3, 0, 0), (-0.3, 0, 0), (0, 0, 0.3), (0, 0, -0.3),
                                                       (0.3, -0.4, 0), (-0.3, -0.4, 0), (0, -0.4, 0.3), (0, -0.4, -0.3))])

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
shelf = box(-22, 22, ARM_Y, SPINE_Y + 0.01, z_shelf0, Z_CAR0)


def gusset(x0, x1, z_edge, z_tip):
    pts = [(SPINE_Y + 0.01, z_edge), (ARM_Y, z_edge), (SPINE_Y + 0.01, z_tip)]
    return cq.Workplane("YZ").polyline(pts).close().extrude(x1 - x0).translate((x0, 0, 0))


gussets = union([gusset(x0, x1, z, zt) for (x0, x1) in ((GUS_X[0], GUS_X[1]), (-GUS_X[1], -GUS_X[0]))
                 for (z, zt) in ((z_br0, z_br0 - 14), (Z_CAR0, Z_CAR0 + 14))])
frame_core = union([spine, notch_fill, arms, shelf, gussets])
for sx in (-1, 1):
    x = sx * ROD_X
    frame_core = frame_core.cut(zcyl(x, AY, SHELF_HOLE, z_pin0, Z_CAR0 + 0.01))          # blind hole for the pin
    frame_core = frame_core.cut(zcyl(x, AY, POKE_D, z_shelf0 - 1, z_pin0 + 0.01))        # push-out hole
    frame_core = frame_core.cut(zcyl(x, AY, ARM_HOLE, z_br0 - 0.01, z_br1 + 1))          # pin through the arm
    for zc in PIN_SCREW_Z:                                                              # pin clamps
        frame_core = frame_core.cut(ycyl(x, zc, CLR, ARM_Y - 1, AY))
        frame_core = frame_core.cut(nut_slot(x, PIN_NUT_R0, zc, sx * (ARM_X[1] + 1)))
frame_core = frame_core.cut(zcyl(AX, AY, PEN_HOLE, z_shelf0 - 1, Z_CAR0 + 1))
frame = plate.union(frame_core)
frame = frame.cut(dock_clear.cut(box(-60, 60, PF, 0, -10, 80)))
frame = frame.clean()

# ---------------- carriage ----------------
WING_Y = (CAR_Y[1], YF)
car = box(-CAR_X, CAR_X, YF, CAR_Y[1], z_car0, z_car1)
for (a, b) in ((6.6, 9.0), (16.2, CAR_X)):
    for (x0, x1) in ((a, b), (-b, -a)):
        car = car.union(box(x0, x1, -34.0, -24.0, z_car1, z_car1 + bump_h))
car = car.cut(zcyl(AX, AY, PEN_D + PEN_CLR, z_car0 - 1, z_car1 + 1))


def bearing_pocket(x):
    return zcyl(x, AY, BEAR_POCKET, z_car0 - 1, z_b2[1])


for sx in (-1, 1):
    x = sx * ROD_X
    car = car.cut(bearing_pocket(x))
    car = car.cut(zcyl(x, AY, PIN_CLEAR_IN_CARRIAGE, z_b2[1] - 0.01, z_car1 + 1))
    car = car.cut(zcyl(x, AY, POCKET_D, z_pocket, z_car1 + 1))
    car = car.cut(ycyl(x, BEAR_SCREW_Z, CLR, YF - 1, AY))
    car = car.cut(nut_slot(x, BEAR_NUT_R0, BEAR_SCREW_Z, sx * (CAR_X + 1)))
clamp_zs = [z_car0 + dz for dz in CLAMP_Z]
for zc in clamp_zs:
    car = car.cut(ycyl(AX, zc, CLR, YF - 1, AY))
    car = car.cut(nut_slot(AX, PEN_NUT_R0, zc, CAR_X + 1))
car = car.clean()

# ---------------- hardware (real sizes) ----------------
tip = (cq.Workplane("XY").workplane(offset=z_car0 - 53).center(AX, AY).circle(0.6)
       .workplane(offset=8).circle(PEN_D / 2).loft())
pen = tip.union(zcyl(AX, AY, PEN_D, z_car0 - 45, z_car0 + 85))
pins = union([zcyl(sx * ROD_X, AY, PIN_D, z_pin0, z_pin1) for sx in (-1, 1)])
bearings = union([zcyl(sx * ROD_X, AY, BEAR_OD, z_b2[0], z_b2[1]).cut(zcyl(sx * ROD_X, AY, BEAR_ID, z_b2[0] - 1, z_b2[1] + 1))
                  for sx in (-1, 1)])


def springs_at(lift):
    return union([zcyl(sx * ROD_X, AY, SPRING_OD, z_pocket + lift, z_br0).cut(
        zcyl(sx * ROD_X, AY, SPRING_ID, z_pocket + lift - 1, z_br0 + 1)) for sx in (-1, 1)])


springs = springs_at(0)
_pc = [clamp_hw(AX, zc, PEN_D / 2, PEN_NUT_R0, CLAMP_L) for zc in clamp_zs]
clamp_screws, clamp_nuts = union([a for a, b in _pc]), union([b for a, b in _pc])
_pn = [clamp_hw(sx * ROD_X, zc, PIN_D / 2, PIN_NUT_R0, PIN_SCREW_L) for sx in (-1, 1) for zc in PIN_SCREW_Z]
pin_screws, pin_nuts = union([a for a, b in _pn]), union([b for a, b in _pn])
_bn = [clamp_hw(sx * ROD_X, BEAR_SCREW_Z, BEAR_OD / 2, BEAR_NUT_R0, BEAR_SCREW_L) for sx in (-1, 1)]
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
true("carriage is one body", len(car.solids().vals()) == 1)
_fs = frame.val()
_pts = [(x, z) for x in range(-22, 23, 2) for z in range(6, 57, 2)]
_j = sum(1 for (x, z) in _pts if all(_fs.isInside(cq.Vector(x, y, z)) for y in (-21.5, -19.5, -17.6))) / len(_pts)
C["spine solid over the whole back (fraction)"] = (round(_j, 3), _j > 0.95)
zero("frame vs dock", vol(frame, dock))
zero("frame vs Ender carriage", vol(frame, carriage_ref))
zero("clearance to the Ender carriage + bolt >= 2.9 mm", vol(frame, carriage_ref.translate((0, -2.9, 0))))
frame_hw = union([pin_screws, pin_nuts])
moving = union([car, bearings, clamp_screws, clamp_nuts, bear_screws, bear_nuts])
zero("carriage (+bearings, all its screws/nuts) vs frame (+pin screws/nuts), at rest", vol(moving, frame) + vol(moving, frame_hw))
zero("... lifted %.2f" % L, vol(up(moving, L), frame) + vol(up(moving, L), frame_hw))
v = vol(up(car, TRAVEL + 0.2), frame)
C["stop bumps touch the arms just past %.0f mm" % TRAVEL] = (v, v > 0)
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
    "carriage: plastic bearing pocket -> nut / nut -> front": (round(BEAR_NUT_R0 - BEAR_POCKET / 2, 2), round((AY - BEAR_NUT_R0 - SLOT_T) - YF, 2)),
    "carriage: bearing nut slot -> pen nut slots (z)": (round(BEAR_SCREW_Z - SLOT_W / 2 - (clamp_zs[0] + SLOT_W / 2), 2), round(clamp_zs[1] - SLOT_W / 2 - (BEAR_SCREW_Z + SLOT_W / 2), 2)),
    "carriage: pen nut slots -> bottom / top": (round(clamp_zs[0] - SLOT_W / 2 - z_car0, 2), round(z_car1 - clamp_zs[1] - SLOT_W / 2, 2)),
}
for k, (a, b) in _w.items():
    C[k] = ((a, b), min(a, b) >= 1.0)
for nm, (tipy, r0, Ls, yface) in {"pen": (AY - PEN_D / 2, PEN_NUT_R0, CLAMP_L, YF), "pin": (AY - PIN_D / 2, PIN_NUT_R0, PIN_SCREW_L, ARM_Y),
                                  "bearing": (AY - BEAR_OD / 2, BEAR_NUT_R0, BEAR_SCREW_L, YF)}.items():
    head_off = yface - (tipy - Ls)
    C["%s screw M3 x %d: through its nut, head %.2f mm off the face" % (nm, Ls, head_off)] = (round(head_off, 2), (tipy - Ls) < (AY - r0 - NUT_T - 0.1) and 0.3 <= head_off <= 3.0)
true("nothing sticks out under the shelf (pins)", z_pin0 >= z_shelf0)
squeeze = (CAR_H + (SPRING_L - POCKET_DEPTH)) - (z_br0 - z_car0)
C["carriage + springs fit the front opening (squeeze mm)"] = (squeeze, squeeze <= 1.0)
info = {
    "shelf z": [z_shelf0, Z_CAR0], "carriage z at rest": [z_car0, z_car1], "bearing z": z_b2, "spring pocket floor z": z_pocket,
    "arm z": [z_br0, z_br1], "pin z": [z_pin0, z_pin1], "pin clamp screws z": PIN_SCREW_Z, "bearing clamp screw z": BEAR_SCREW_Z,
    "pen clamp screws z": clamp_zs, "spring at rest / full lift": [spring_rest, spring_rest - TRAVEL], "stop bump height": bump_h,
    "frame bottom below the back plate (mm)": Z_BOT - z_shelf0, "frame top below the back plate top (mm)": round(pbb.zmax - z_br1, 2),
    "carriage size x,y,z": [2 * CAR_X, CAR_Y[1] - YF, CAR_H],
}
print(json.dumps({"checks": {k: v[0] for k, v in C.items()}, "info": info}, indent=1))
print("FAILED:", [k for k, v in C.items() if not v[1]])

# ---------------- export ----------------
os.makedirs(OUT, exist_ok=True)
tol = dict(tolerance=0.02, angularTolerance=0.1)
parts = {"frame": frame, "carriage": car, "pen": pen, "springs": springs, "pins": pins, "bearings": bearings,
         "clamp_screws": clamp_screws, "clamp_nuts": clamp_nuts, "dock": dock, "pin_screws": pin_screws, "pin_nuts": pin_nuts,
         "bear_screws": bear_screws, "bear_nuts": bear_nuts}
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
grey = cq.Color(0.3, 0.3, 0.3)
asm = (cq.Assembly(name="Spring pen cartridge (straight)")
       .add(frame, name="Spring pen frame", color=cq.Color(0.75, 0.75, 0.78))
       .add(car, name="Spring pen carriage", color=cq.Color(0.35, 0.35, 0.85))
       .add(pen, name="Pen 9.5 mm (reference, spring pen)", color=cq.Color(0.15, 0.15, 0.15))
       .add(springs, name="Springs 5.5 x 17.5 (reference)", color=cq.Color(0.85, 0.6, 0.1))
       .add(pins, name="Pins 3 x 50 (reference)", color=cq.Color(0.8, 0.8, 0.82))
       .add(bearings, name="LM3UU bearings x2 (reference)", color=cq.Color(0.55, 0.55, 0.6))
       .add(clamp_screws, name="Pen clamp screws M3 x 8 (reference)", color=grey)
       .add(clamp_nuts, name="Pen clamp nuts M3 (reference)", color=cq.Color(0.7, 0.4, 0.1))
       .add(pin_screws, name="Pin clamp screws M3 x 8 (reference)", color=grey)
       .add(pin_nuts, name="Pin clamp nuts M3 (reference)", color=cq.Color(0.7, 0.4, 0.1))
       .add(bear_screws, name="Bearing clamp screws M3 x 10 (reference)", color=grey)
       .add(bear_nuts, name="Bearing clamp nuts M3 (reference)", color=cq.Color(0.7, 0.4, 0.1)))
asm.save(f"{OUT}/spring_pen_cartridge.step")
json.dump({"z_pocket": z_pocket, "z_br0": z_br0, "TRAVEL": TRAVEL, "AY": AY, "ROD_X": ROD_X, "z_car0": z_car0, "z_car1": z_car1,
           "z_br1": z_br1, "Z_BOT": z_shelf0, "YF": YF, "PF": PF, "bump_h": bump_h, "z_pin1": z_pin1, "z_pin0": z_pin0,
           "clamp_zs": clamp_zs, "spring_rest": spring_rest, "CAR_X": CAR_X, "z_b1": z_b1, "z_b2": z_b2,
           "PIN_SCREW_Z": PIN_SCREW_Z, "BEAR_SCREW_Z": BEAR_SCREW_Z}, open(f"{OUT}/params.json", "w"))
print("exported to", OUT)
