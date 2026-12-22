#!/usr/bin/env python3
"""Draw the painting plan for tree_brush.py: stroke order on the card + the brush height profile."""
import io, os, contextlib, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import tree_brush as T

order = T.ROW_ORDER
skipped = {r for k, r in enumerate(order) if k > 0 and r < order[k - 1]}

fig, (ax, az) = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [1.5, 1]})
PW = T.PW
ax.add_patch(plt.Rectangle((PW["x0"], PW["y0"]), PW["x1"] - PW["x0"], PW["y1"] - PW["y0"],
                           fill=False, ec="#aaa", ls="--"))
ox, oy = zip(*T.outline())
ax.plot(ox, oy, color="#e0902a", lw=1, ls=":")
cmap = plt.cm.viridis
n = len(T.S)
for k, pts in enumerate(T.S):
    L = T.stroke_len(pts)
    segs = [[pts[i], pts[i + 1]] for i in range(len(pts) - 1)]
    m = len(segs)
    w = [0.5 + 4.5 * max(0, 1 - (T.PRESS + T.LIFT) * T.lift_frac(i / m, L, pts.hold) / (T.PRESS + 4)) ** 1.5
         for i in range(m)]
    ax.add_collection(LineCollection(segs, linewidths=w, colors=[cmap(k / (n - 1))] * m, capstyle="round"))
# label rows in paint order along the spine
k = 0
for step, r in enumerate(order):
    pts = T.S[k]
    x = pts[0][0]
    late = r in skipped
    ax.annotate(str(step + 1), (x, T.CY), xytext=(x, T.CY + (-9 if step % 2 else 9) - (0 if not late else 0)),
                ha="center", va="center", fontsize=6.5,
                color="#c41f30" if late else "#222", weight="bold" if late else "normal",
                arrowprops=dict(arrowstyle="-", lw=0.4, color="#999"))
    k += 2 if k + 1 < n and abs(T.S[k + 1][0][0] - x) < 0.01 else 1
for pts in T.STAR_S:
    segs = [[pts[i], pts[i + 1]] for i in range(len(pts) - 1)]
    m = len(segs)
    w = [0.5 + 4.5 * max(0, 1 - (T.PRESS + T.LIFT) * T.star_frac((i + 0.5) / m) / (T.PRESS + 4)) ** 1.5
         for i in range(m)]
    ax.add_collection(LineCollection(segs, linewidths=w, colors=["#f1c232"] * m, capstyle="round"))
if T.STAR_S:
    ax.annotate("star (yellow,\npainted first)", T.STAR_C, xytext=(T.STAR_C[0] - 8, T.STAR_C[1] + 30),
                fontsize=7, ha="center", arrowprops=dict(arrowstyle="-", lw=0.4, color="#999"))
sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(1, n))
cb = fig.colorbar(sm, ax=ax, fraction=0.03, pad=0.01)
cb.set_label("stroke number (paint order)")
ax.set_aspect("equal"); ax.axis("off")
ax.set_title(f"Paint order: {len(order)} rows, {n} strokes, tip → base.  "
             f"Red numbers = skipped rows, painted two rows later ({len(skipped)})", fontsize=9)

by_x = sorted(T.S, key=lambda p: -p[0][0])                # tip first
picks = [("top row", by_x[0], "#b9dcc2"), ("upper middle", by_x[len(by_x) // 3], "#7cbf8e"),
         ("lower middle", by_x[2 * len(by_x) // 3], "#3c8f5a"), ("bottom row", max(by_x[-8:], key=T.stroke_len), "#1d6b3c")]
for name, pts, c in picks:
    Ls = T.stroke_len(pts)
    ts = [i / 200 for i in range(201)]
    az.plot([t * Ls for t in ts], [-T.PRESS + (T.PRESS + T.LIFT) * T.lift_frac(t, Ls, pts.hold) for t in ts],
            color=c, lw=1.6, label=f"{name}: {Ls:.0f} mm, lifts at {pts.hold:.0%}")
az.axhline(0, color="k", lw=0.8); az.text(1, 0.25, "paper", fontsize=7)
az.set_xlabel("distance from the centre line (mm)"); az.set_ylabel("brush tip above paper (mm)")
az.set_title(f"Brush height: {T.PRESS:g} mm pressed, then up to {T.LIFT:g} mm at the end of each stroke\n"
             f"lift starts at {T.HOLD_TOP:.0%} of the stroke at the top, {T.HOLD_BASE:.0%} at the bottom", fontsize=9)
az.legend(fontsize=8, loc="lower right"); az.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "tree_plan.png"), dpi=150, bbox_inches="tight")
print("wrote tree_plan.png")

# ---- close-up of the star strokes ----
if T.STAR_S:
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    cx, cy = T.STAR_C
    for k, pts in enumerate(T.S[:8]):                     # the tree tip strokes nearby, for context
        segs = [[pts[i], pts[i + 1]] for i in range(len(pts) - 1)]
        mm = len(segs); L = T.stroke_len(pts)
        w = [1 + 14 * max(0, 1 - (T.PRESS + T.LIFT) * T.lift_frac(i / mm, L) / (T.PRESS + 4)) ** 1.5 for i in range(mm)]
        ax.add_collection(LineCollection(segs, linewidths=w, colors=[(0.1, 0.42, 0.24, 0.35)] * mm, capstyle="round"))
    for k, pts in enumerate(T.STAR_S[:T.STAR_POINTS]):
        segs = [[pts[i], pts[i + 1]] for i in range(len(pts) - 1)]
        mm = len(segs)
        w = [1 + 14 * max(0, 1 - (T.PRESS + T.LIFT) * T.star_frac((i + 0.5) / mm) / (T.PRESS + 4)) ** 1.5 for i in range(mm)]
        ax.add_collection(LineCollection(segs, linewidths=w, colors=[(0.95, 0.76, 0.2, 0.75)] * mm, capstyle="round"))
        (x0, y0), (x1, y1) = pts[0], pts[-1]
        ax.annotate("", (x0 + (x1 - x0) * 0.8, y0 + (y1 - y0) * 0.8), (x0 + (x1 - x0) * 0.2, y0 + (y1 - y0) * 0.2),
                    arrowprops=dict(arrowstyle="-|>", color="#b5530c", lw=1.1))
        ax.plot([x0], [y0], "o", ms=4, color="#b5530c")
        ax.text(x0 + (x0 - cx) * 0.16, y0 + (y0 - cy) * 0.16, str(k + 1), ha="center", va="center",
                fontsize=13, weight="bold", color="#b5530c")
    ax.plot([], [], color=(0.1, 0.42, 0.24, 0.5), lw=6, label="tree tip (painted after the star)")
    ax.plot([], [], "o-", color="#b5530c", label="number = stroke start, arrow = direction")
    r = T.STAR_R * 1.45
    ax.set_xlim(cx - r, cx + r); ax.set_ylim(cy - r, cy + r)
    ax.set_aspect("equal"); ax.grid(alpha=0.25)
    ax.set_xlabel("fixture X (mm)"); ax.set_ylabel("fixture Y (mm)")
    ax.legend(fontsize=8, loc="lower left")
    ax.set_title(f"Star: {T.STAR_POINTS} strokes in paint order, point to point (each point = 2 stroke ends)"
                 + (f"; {T.STAR_PASSES} passes: forwards, backwards, ..." if T.STAR_PASSES > 1 else "") + "\n"
                 f"each starts at {T.LIFT:g} mm up, comes down to {T.PRESS:g} mm pressed in the middle, back up to {T.LIFT:g} mm",
                 fontsize=9)
    ins = ax.inset_axes([0.08, 0.8, 0.33, 0.16])
    ts = [i / 100 for i in range(101)]
    ins.plot(ts, [-T.PRESS + (T.PRESS + T.LIFT) * T.star_frac(t) for t in ts], color="#b5530c")
    ins.axhline(0, color="k", lw=0.6)
    ins.set_xticks([0, 0.5, 1]); ins.set_xticklabels(["point", "middle", "point"], fontsize=6)
    ins.tick_params(labelsize=6); ins.set_ylabel("Z above paper", fontsize=6)
    plt.savefig(os.path.join(HERE, "star_plan.png"), dpi=150, bbox_inches="tight")
    print("wrote star_plan.png")
