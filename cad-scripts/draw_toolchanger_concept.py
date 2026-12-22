import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch
INK, FIX, DOCK, CART, PEN, MAG, FORK, NOTE, ARR = "#222", "#d9dde3", "#9fb7d6", "#f2c27b", "#8db4e0", "#d0453c", "#7aa36b", "#555", "#d0453c"
def R(a, x, y, w, h, fc, lw=1.1, z=2, hatch=None, alpha=1):
    a.add_patch(Rectangle((x, y), w, h, fc=fc, ec=INK, lw=lw, zorder=z, hatch=hatch, alpha=alpha))
def lab(a, t, xy, xyt, col=INK, fs=8):
    a.annotate(t, xy=xy, xytext=xyt, fontsize=fs, color=col, zorder=20, arrowprops=dict(arrowstyle="-", lw=0.7, color=col))
def arrow(a, p0, p1, txt=None, off=(0, 0)):
    a.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=14, lw=1.8, color=ARR, zorder=30))
    if txt: a.text((p0[0]+p1[0])/2+off[0], (p0[1]+p1[1])/2+off[1], txt, color=ARR, fontsize=9, weight="bold", ha="center", zorder=31)

fig = plt.figure(figsize=(19, 12.5))
A = fig.add_axes([0.02, 0.36, 0.30, 0.56]); B = fig.add_axes([0.34, 0.36, 0.40, 0.56]); C = fig.add_axes([0.76, 0.36, 0.23, 0.56])
D = fig.add_axes([0.02, 0.03, 0.30, 0.29]); T = fig.add_axes([0.34, 0.01, 0.65, 0.31]); T.axis("off")

# ---------- A: side view of one tool, docked on the head and hanging in the fork
a = A
R(a, 0, 0, 2.5, 63.5, "#bbb"); a.text(1.2, 65, "carriage\nplate", fontsize=7, ha="center")
R(a, -13.5, 0, 13.5, 58, DOCK); a.text(-6.7, 30, "dock v4\n(2 magnets)", fontsize=8, ha="center", rotation=90, va="center")
R(a, -17.5, 4, 4, 54, CART); R(a, -16, 6, 3, 50, CART)
for z in (14, 46):
    R(a, -13.9, z - 6, 3.2, 12, MAG, z=3); R(a, -17.2, z - 6, 3.2, 12, MAG, z=3)
a.text(-20, 49, "2 × 12×3\nmagnets", fontsize=7, color=MAG, ha="right")
R(a, -41, -8, 25, 52, CART)                 # sleeve
R(a, -45.5, -8, 34, 3, CART); R(a, -45.5, -1, 34, 3, CART)  # collar flanges (groove between)
R(a, -37, -6, 17, 6, CART)
R(a, -33.5, -30, 10, 140, PEN, alpha=0.9, z=4)
a.add_patch(Polygon([(-33.5, -30), (-23.5, -30), (-28.5, -42)], fc=PEN, ec=INK, zorder=4))
# fork (station) around the groove
R(a, -52, -4.6, 31.5, 3.2, FORK, z=5)
R(a, -100, -12, 20, 20, "#aaa", hatch="xx"); a.text(-90, 11, "front frame\nextrusion\n(position = ?)", fontsize=7.5, ha="center")
R(a, -80, -4.6, 28, 3.2, FORK, z=5); R(a, -82, -12, 4, 20, FORK, z=5)
lab(a, "fork (station) slides\ninto the groove", (-30, -3), (-78, -32), "#3d6b30")
lab(a, "grooved collar on the\nbottom of the tool sleeve", (-44, 0), (-80, 32))
lab(a, "cone sockets + magnets\n(same idea as now)", (-17, 30), (-60, 70))
arrow(a, (-8, -18), (14, -18), "head moves BACK\n(+Y): magnets let go", (0, -12))
a.set_xlim(-104, 22); a.set_ylim(-46, 112); a.set_aspect("equal"); a.grid(alpha=.2)
a.set_title("A  Side view – tool parked in a fork", loc="left", fontsize=11, weight="bold")
a.set_xlabel("Y (mm, 0 = carriage plate face, − = towards the front)"); a.set_ylabel("Z (mm, 0 = bottom of carriage plate)")

# ---------- B: top view of the 5-slot station + tool-change moves
b = B
R(b, -15, -80, 270, 20, "#aaa", hatch="xx"); b.text(120, -73, "front frame extrusion", fontsize=8, ha="center")
P = 48
for i in range(5):
    x = 20 + i * P
    R(b, x - 4, -60, 8, 22, FORK)               # bracket arm
    b.add_patch(Polygon([(x - 22, -38), (x + 12, -38), (x + 12, -19), (x - 22, -19), (x - 22, -24), (x, -24), (x, -33), (x - 22, -33)], fc=FORK, ec=INK, zorder=3))
    b.add_patch(Circle((x - 6, -28.5), 8, fc="white", ec=INK, lw=0.6, zorder=4, ls=":"))
    b.text(x, -50, "slot %d" % (i + 1), fontsize=7.5, ha="center")
    if i != 2:
        R(b, x - 6 - 13, -17.5, 26, 4, CART, z=5); b.add_patch(Circle((x - 6, -28.5), 12.5, fc=CART, ec=INK, zorder=5, alpha=.85))
        b.add_patch(Circle((x - 6, -28.5), 5, fc=PEN, ec=INK, zorder=6))
x = 20 + 2 * P
for dx, al in ((-26, 0.35), (0, 0.9)):
    R(b, x - 6 + dx - 13, -17.5, 26, 4, CART, z=6, alpha=al); b.add_patch(Circle((x - 6 + dx, -28.5), 12.5, fc=CART, ec=INK, zorder=6, alpha=al))
    R(b, x - 6 + dx - 24, -13.5, 48, 13.5, DOCK, z=6, alpha=al)
arrow(b, (x - 32, 12), (x - 32, 2), "1", (-5, 3))
arrow(b, (x - 30, -6), (x - 8, -6), "2", (0, 3))
arrow(b, (x - 6, 2), (x - 6, 24), "3", (5, 0))
b.text(x + 20, 30, "PARK:  1 move to the gap next to the slot (and forward)\n          2 slide sideways into the fork\n          3 move back – magnets let go, tool stays\nPICK UP: the same in reverse (forward → magnets grab,\n          slide sideways out, move back)", fontsize=8.5, va="top")
lab(b, "fork opening", (x - 21, -28.5), (x - 70, -2), "#3d6b30")
b.set_xlim(-20, 260); b.set_ylim(-85, 70); b.set_aspect("equal"); b.grid(alpha=.2)
b.set_title("B  Top view – 5-slot station (48 mm pitch) and the tool-change moves", loc="left", fontsize=11, weight="bold")
b.set_xlabel("X along the gantry (mm)"); b.set_ylabel("Y (mm)")

# ---------- C: front view of the new dock + a narrow tool
c = C
R(c, -24, 0, 48, 58, DOCK); c.add_patch(Polygon([(-24, 0), (-6.5, 0), (-6.5, 29), (-24, 29)], fc="white", ec=INK, zorder=3))
c.text(-15, 14, "bolt\nnotch", fontsize=7, ha="center")
for xh in (-7, 7):
    c.add_patch(Circle((xh, 36), 2.8, fc="#666", ec=INK, zorder=4))
c.text(0, 40, "standoff sockets", fontsize=7, ha="center")
R(c, -5, 4, 26, 54, CART, z=5, alpha=.55)
for z in (12, 50):
    c.add_patch(Circle((8, z), 6.1, fc=MAG, ec=INK, zorder=6))
for xz in ((0, 24), (16, 24)):
    c.add_patch(Circle(xz, 3.5, fc="#999", ec=INK, zorder=6))
c.text(8, 61, "tool: 26 mm wide", fontsize=8, ha="center")
lab(c, "2 magnets", (14, 50), (20, 70), MAG)
lab(c, "2 cones", (16, 24), (26, 10))
c.set_xlim(-30, 40); c.set_ylim(-5, 78); c.set_aspect("equal"); c.grid(alpha=.2)
c.set_title("C  New dock (front view)", loc="left", fontsize=11, weight="bold"); c.set_xlabel("X (mm)")

# ---------- D: single-slot version
d = D
R(d, -40, -10, 120, 20, "#aaa", hatch="xx"); d.text(20, -3, "front frame extrusion", fontsize=8, ha="center")
R(d, 16, 10, 8, 22, FORK); d.add_patch(Polygon([(-2, 32), (32, 32), (32, 51), (-2, 51), (-2, 46), (20, 46), (20, 37), (-2, 37)], fc=FORK, ec=INK, zorder=3))
d.add_patch(Circle((14, 41.5), 12.5, fc=CART, ec=INK, zorder=5, alpha=.8)); d.add_patch(Circle((14, 41.5), 5, fc=PEN, ec=INK, zorder=6))
d.text(45, 40, "1 fork on a short bracket:\nholds the tool that is not\nin use (e.g. brush ↔ pen)", fontsize=8, va="center")
d.set_xlim(-45, 95); d.set_ylim(-15, 60); d.set_aspect("equal"); d.axis("off")
d.set_title("D  Single-slot version (top view)", loc="left", fontsize=11, weight="bold")

T.text(0, 1.0, "Assumptions and open points", fontsize=11, weight="bold", va="top")
T.text(0, 0.9,
 "• Each tool (pen) gets its own narrow 26 mm cartridge: 2 magnets + 2 cone sockets on the back, a sleeve for the pen, and a grooved collar at the bottom of the sleeve.\n"
 "• The fork grips that groove, so a parked tool can't follow the head backwards, and its weight hangs in the fork. Same principle as the tool racks on CNC machines.\n"
 "• 5 slots at 48 mm pitch need about 210 mm of X travel (the Ender 5 has 220 mm). Each tool has to slide sideways ~25 mm to go in or out.\n"
 "• The head only moves in X and Y, so the station must sit exactly at the tool's height and the head must be able to reach it in Y.\n"
 "• ⚠ Parked pens hang at the same height as the pen that's painting. If they hang over the bed, the bed (raised for painting) would hit them.\n"
 "   So the parked tools must be in front of the bed's front edge. I need these measurements (head pushed fully to the front):\n"
 "     a) the gap from the nozzle (or the carriage plate face) forwards to the inside of the front extrusion\n"
 "     b) the gap from the nozzle forwards to the front edge of the bed\n"
 "     c) the height of that extrusion relative to the nozzle tip (bottom and top of the extrusion)\n"
 "• Magnet pull: 2 × 12×3 mm magnets should let go easily when the head moves back while the fork holds the tool. If they're too strong, use 10×2 mm.",
 fontsize=9.2, va="top", linespacing=1.55)
fig.suptitle("Tool-swap concept – new 2-magnet dock, grooved tools, fork station on the front extrusion (1-slot and 5-slot)", fontsize=14, weight="bold", x=0.02, ha="left", y=0.985)
fig.savefig("toolchanger_concept.png", dpi=105)
