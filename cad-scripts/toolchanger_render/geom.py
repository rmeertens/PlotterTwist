# Simplified 3D model of the tool-swap concept (holder frame, mm). Writes data.js for the three.js renderer.
import json, manifold3d as m3, numpy as np
def box(x0, y0, z0, x1, y1, z1): return m3.Manifold.cube([x1-x0, y1-y0, z1-z0]).translate([x0, y0, z0])
def cyl(x, y, z0, z1, r, n=48): return m3.Manifold.cylinder(z1-z0, r, r, n).translate([x, y, z0])
def cone(x, y, z0, z1, r0, r1, n=48): return m3.Manifold.cylinder(z1-z0, r0, r1, n).translate([x, y, z0])
def mesh(m):
    t = m.to_mesh(); return {"v": np.round(t.vert_properties[:, :3], 3).ravel().tolist(), "f": t.tri_verts.ravel().tolist()}
AY = -28.5                      # tool axis y when docked (head at hy = 0)
P, S = 48.0, 22.0               # slot pitch, sideways slide
XS = [30 + P * k for k in range(5)]
HZ0, HZ1, NZ0, NZ1 = 14.0, 40.0, 22.0, 32.0     # T-hook: head height, neck height
objs = {}
# ---- static: front extrusion + T-rail station (C-channel opening towards the head)
objs["extrusion"] = {"c": "#8a8f96", "m": mesh(box(-40, -100, 0, 290, -80, 20))}
X0, X1 = XS[0] - 34, XS[-1] + 26
rail = box(X0, -55, 7, X1, -51, 47)                                   # back wall of the channel
rail += box(X0, -51, 7, X1, -45.4, 12)                                # channel floor
rail += box(X0, -51, 42, X1, -45.4, 47)                               # channel roof
for x in XS:                                                          # lips only around each slot (gaps let the hook in)
    rail += box(x - 13, -45.4, 7, x + 15, -42.6, 21.0)
    rail += box(x - 13, -45.4, 33.0, x + 15, -42.6, 47)
    rail += box(x + 11, -51, 12, x + 15, -45.4, 42)                   # end stop
for x in (XS[0] + 26, XS[-1] - 26):
    rail += box(x - 7, -80, 7, x + 7, -55, 15)                        # arms to the extrusion
objs["station"] = {"c": "#6f9e5f", "m": mesh(rail)}
# ---- tool (relative to its axis at x=0, y=AY when docked): back plate | pen sleeve | front plate with T-hook
cart = box(-12, -17.5, 4, 12, -13.5, 58) + box(-4, AY + 6, 6, 4, -17.5, 44) + cyl(0, AY, 3, 44, 9)
cart += box(-4, -40, 6, 4, AY - 6, 44) + box(-12, -42, 6, 12, -38.5, 46)          # front plate
hook = box(-9, -46, NZ0, 9, -41.9, NZ1) + box(-9, -50, HZ0, 9, -46, HZ1)          # T-hook (neck + head)
pen = cyl(0, AY, -28, 78, 5) + cone(0, AY, -40, -28, 0.6, 5)
objs["tool_body"] = {"c": "#f0b860", "m": mesh(cart)}
objs["tool_collar"] = {"c": "#d99a3a", "m": mesh(hook)}
objs["tool_pen"] = {"c": "#ffffff", "m": mesh(pen)}
mag = cyl(0, 0, 0, 1, 6, 32)
# ---- head (relative to head position)
head = box(-44, 0, 0, 45, 2.5, 63.5)
for (x, z) in ((-20, 56), (20, 56), (-16, 8)):
    head += m3.Manifold.cylinder(9, 11, 11, 40).rotate([-90, 0, 0]).translate([x, 2.5, z])
objs["carriage"] = {"c": "#9aa0a6", "m": mesh(head)}
dock = box(-24, -8.5, 0, 24, 0, 58) + box(-12, -13.5, 4, 12, -8.5, 58)
objs["dock"] = {"c": "#7f9ccc", "m": mesh(dock)}
mags = box(-0.01, 0, 0, 0.01, 0.01, 0.01)
for z in (14, 48):
    mags += m3.Manifold.cylinder(0.8, 6, 6, 32).rotate([90, 0, 0]).translate([0, -13.5 + 0.79, z])
objs["magnets"] = {"c": "#d0453c", "m": mesh(mags)}
objs["gantry"] = {"c": "#5d6168", "m": mesh(box(-130, 14, 22, 370, 34, 62))}
# keyframes: head x, head y, which tools are on the head
K = [  # (hx, hy, caption)
    (XS[1] - S, 40, "1  Head carries the yellow pen; slot 2 is free"),
    (XS[1] - S, 0, "2  Move forward: the hook enters a gap in the rail"),
    (XS[1], 0, "3  Slide sideways: the hook on the front slides into the rail"),
    (XS[1], 40, "4  Move back: the rail holds the hook, magnets let go"),
    (XS[3], 40, "5  Move along to the red pen (slot 4)"),
    (XS[3], 0, "6  Move forward: cones + magnets grab the red pen"),
    (XS[3] - S, 0, "7  Slide sideways: the hook leaves the rail"),
    (XS[3] - S, 40, "8  Move back – painting with the red pen"),
]
tools = [  # colour, slot or None (on head), picked up at keyframe / parked at keyframe
    {"pen": "#3b6fd6", "x": XS[0]}, {"pen": "#f2d03b", "x": None, "park": 2, "slot": XS[1]},
    {"pen": "#3aa655", "x": XS[2]}, {"pen": "#d6453b", "x": XS[3], "pick": 5}, {"pen": "#8a4fc9", "x": XS[4]},
]
open("data.js", "w").write("const OBJS=" + json.dumps(objs) + ";\nconst KEYS=" + json.dumps(K) + ";\nconst TOOLS=" + json.dumps(tools) + ";\n")
print("ok", {k: len(v["m"]["f"]) // 3 for k, v in objs.items()})
