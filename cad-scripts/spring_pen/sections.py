import json, sys, numpy as np
import cadquery as cq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
O = sys.argv[1] if len(sys.argv) > 1 else "out"; P = json.load(open(f"{O}/params.json"))
names = ["dock", "frame", "carriage", "pen", "springs", "pins", "bearings", "clamp_screws", "clamp_nuts", "pin_screws", "pin_nuts", "bear_screws", "bear_nuts"]
S = {n: cq.Shape.importBrep(f"{O}/{n}.brep") for n in names}
COL = {"dock": "#ececec", "frame": "#aeb4bf", "carriage": "#5b67e0", "pen": "#3a3a3a", "springs": "#e39a1c",
       "pins": "#9aa3ad", "bearings": "#3d7a3d", "clamp_screws": "#6b6b6b", "clamp_nuts": "#b5651d",
       "pin_screws": "#6b6b6b", "pin_nuts": "#b5651d", "bear_screws": "#6b6b6b", "bear_nuts": "#b5651d"}
MOVING = {"carriage", "pen", "clamp_screws", "clamp_nuts", "bearings", "bear_screws", "bear_nuts"}
def springs_at(lift):
    r = None
    for sx in (-1, 1):
        s = (cq.Workplane("XY").workplane(offset=P["z_pocket"] + lift).center(sx * P["ROD_X"], P["AY"]).circle(2.75).circle(2.15).extrude(P["z_br0"] - P["z_pocket"] - lift))
        r = s if r is None else r.union(s)
    return r.val()
def section(shape, axis, pos):
    if axis == "y":
        pl = cq.Face.makePlane(400, 400, cq.Vector(0, pos, 30), cq.Vector(0, 1, 0)); pick = lambda v: (v.x, v.z)
    else:
        pl = cq.Face.makePlane(400, 400, cq.Vector(pos, 0, 30), cq.Vector(1, 0, 0)); pick = lambda v: (v.y, v.z)
    r = shape.intersect(pl)
    tris, lines = [], []
    for f in r.Faces():
        vs, ts = f.tessellate(0.03)
        p = [pick(v) for v in vs]
        tris += [[p[a], p[b], p[c]] for a, b, c in ts]
        for e in f.Edges():
            n = 2 if e.geomType() == "LINE" else 40
            lines.append([pick(e.positionAt(t)) for t in np.linspace(0, 1, n)])
    return tris, lines
def draw(ax, axis, pos, lift, which):
    for n in which:
        sh = S[n]
        if n == "springs": sh = springs_at(lift)
        elif n in MOVING and lift: sh = sh.translate(cq.Vector(0, 0, lift))
        tris, lines = section(sh, axis, pos)
        if tris:
            ax.add_collection(PolyCollection(tris, facecolors=COL[n], edgecolors=COL[n], linewidths=0.4, zorder=2))
            ax.add_collection(LineCollection(lines, colors="#222", linewidths=0.5, zorder=3))
    ax.set_aspect("equal"); ax.axis("off")
def dim(ax, x, z0, z1, txt, side=1, color="#b00020"):
    ax.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", color=color, lw=1), zorder=5)
    ax.text(x + side * 1.0, (z0 + z1) / 2, txt, color=color, fontsize=8.5, va="center", ha="left" if side > 0 else "right", zorder=5)
def note(ax, xy, xytext, txt, ha="left"):
    ax.annotate(txt, xy=xy, xytext=xytext, fontsize=8.5, ha=ha, va="center", color="#111",
                arrowprops=dict(arrowstyle="-", color="#555", lw=0.7, shrinkA=1, shrinkB=1), zorder=6)
fig, axs = plt.subplots(1, 3, figsize=(19, 7.8), gridspec_kw=dict(width_ratios=[1.3, 1.15, 1.25]))
AY, RX = P["AY"], P["ROD_X"]
ALL = ["frame", "carriage", "pen", "springs", "pins", "bearings", "clamp_screws", "clamp_nuts", "pin_screws", "pin_nuts", "bear_screws", "bear_nuts"]
a = axs[0]; draw(a, "y", AY, 0, ["frame", "carriage", "pen", "springs", "pins", "bearings"])
a.set_xlim(-60, 66); a.set_ylim(-46, 86)
a.set_title("FRONT SECTION through the pins - at rest", fontsize=11, fontweight="bold")
note(a, (RX, P["z_pin1"] - 1), (30, 78), "3 x 50 mm steel pin, slides in from the top")
note(a, (RX + 2.6, P["z_br0"] - 6), (27, 62), "spring 5.5 x 17.5 over the pin,\npresses on the arm underside")
note(a, (RX + 3.1, P["z_pocket"] + 3), (27, 48), "spring stands in an 8 mm deep pocket")
note(a, (RX + 3.4, (P["z_b2"][0] + P["z_b2"][1]) / 2), (27, 32), "1 x LM3UU per pin: slides into a plain\n7.25 mm pocket from below, up to a 45 deg cone")
note(a, (RX, P["z_pin0"] + 1), (27, 4), "pin stands in a blind hole in the 8 mm shelf;\n1.5 mm hole below to push it out")
note(a, (-P["CAR_X"] + 2, 18), (-27, 22), "carriage\n(moves up only)", ha="right")
note(a, (-20, P["z_br0"] + 3), (-27, 66), "8 mm top arm (one each side,\non the thick back plate)", ha="right")
note(a, (0, -30), (-27, -30), "9.5 mm pen", ha="right")
note(a, (-8, P["z_car0"] - 3), (-27, -10), "carriage rests on\nthe shelf", ha="right")
note(a, (-8, P["z_car1"] + 4), (-27, 80), "9 mm gap; stop bumps on the carriage\n(3 mm high) allow 6 mm lift", ha="right")
dim(a, -RX - 6.3, P["z_pocket"], P["z_br0"], "spring 17.0\n(free 17.5)", side=-1)
b = axs[1]; draw(b, "x", RX, 0, ["dock"] + ALL)
b.set_xlim(-80, 30); b.set_ylim(-46, 86)
b.set_title("SIDE SECTION through the right pin (front is left)", fontsize=11, fontweight="bold")
z1, z2 = P["PIN_SCREW_Z"]; zb = P["BEAR_SCREW_Z"]
note(b, (-40, z2), (-78, 74), "top pin clamp: M3 x 8 + nut in the arm", ha="left")
note(b, (-40, zb), (-78, 36), "bearing clamp: M3 x 10 + nut\n(nut slides in from the side)", ha="left")
note(b, (-40, z1), (-78, -4), "bottom pin clamp: M3 x 8 + nut\nin the shelf", ha="left")
note(b, (AY, 45), (-10, 80), "pin")
c = axs[2]; draw(c, "x", 0.0, 0, ["dock", "frame", "carriage", "pen", "clamp_screws", "clamp_nuts"])
c.set_xlim(-90, 30); c.set_ylim(-46, 86); c.set_title("SIDE SECTION through the pen (front is left)", fontsize=11, fontweight="bold")
e1, e2 = P["clamp_zs"]
note(c, (-43.5, e2), (-88, 50), "2 x M3 x 8 pen clamp screws\n+ nuts (slide in from the right)", ha="left")
note(c, (-20, 46), (-88, 72), "back: brush-cartridge plate + spine,\n8.5 mm solid over the whole plate", ha="left")
note(c, (-33, P["Z_BOT"] + 3), (-88, -14), "shelf (pen hole 12 mm)", ha="left")
note(c, (-15.5, 54), (-4, 70), "back plate = brush cartridge:\nmagnets + cones, snaps on the dock")
note(c, (-6, 14), (2, -14), "brush dock\n(on the printer)")
fig.suptitle("Spring pen cartridge v15 - everything clamped by M3 screws + captive nuts; frame prints flat on its back without supports (all sizes in mm, drawn from the CAD model)", fontsize=13, fontweight="bold", y=0.985)
fig.tight_layout(rect=(0, 0, 1, 0.965))
fig.savefig("render/spring_pen_straight_sections.png", dpi=110, facecolor="white")
print("ok")
