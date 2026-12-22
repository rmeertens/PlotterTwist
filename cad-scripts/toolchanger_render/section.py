import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
INK, CART, HOOK, PEN, RAIL, DOCK = "#222", "#f0b860", "#d99a3a", "#8db4e0", "#6f9e5f", "#7f9ccc"
fig, a = plt.subplots(figsize=(6.4, 4.0))
R = lambda x, y, w, h, c, **k: a.add_patch(Rectangle((x, y), w, h, fc=c, ec=INK, lw=1, **k))
R(0, 0, 2.5, 63.5, "#9aa0a6"); R(-13.5, 0, 13.5, 58, DOCK)
R(-17.5, 4, 4, 54, CART); R(-37.5, 3, 18, 41, CART); R(-42, 6, 3.5, 40, CART)
R(-33.5, -40, 10, 118, PEN, alpha=.9)
R(-46, 22, 4.1, 10, HOOK); R(-50, 14, 4, 26, HOOK)
R(-55, 7, 4, 40, RAIL); R(-51, 7, 5.6, 5, RAIL); R(-51, 42, 5.6, 5, RAIL); R(-45.4, 7, 2.8, 14, RAIL); R(-45.4, 33, 2.8, 14, RAIL)
R(-100, 0, 20, 20, "#8a8f96", hatch="xx"); R(-80, 7, 25, 8, RAIL)
a.annotate("", xy=(14, -12), xytext=(-4, -12), arrowprops=dict(arrowstyle="-|>", color="#d0453c", lw=1.6))
a.text(5, -20, "head moves back:\nmagnets let go", color="#d0453c", fontsize=7.5, ha="center")
for t, xy, xyt in (("T-hook on the\nfront of the tool", (-48, 30), (-98, 52)), ("rail lips hold it\n(loose: ~1 mm play)", (-44, 38), (-80, 72)),
                   ("magnets + cones\nto the head", (-16, 45), (-5, 75)), ("rail on the\nfront extrusion", (-90, 10), (-98, -22))):
    a.annotate(t, xy=xy, xytext=xyt, fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6))
a.set_xlim(-104, 22); a.set_ylim(-44, 92); a.set_aspect("equal"); a.axis("off")
a.set_title("Side cut: one side mounts to the head, the other to the frame", fontsize=9.5, loc="left", weight="bold")
fig.tight_layout(); fig.savefig("section.png", dpi=100)
