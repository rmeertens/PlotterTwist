#!/usr/bin/env python3
"""Compare the current tree stroke lift curve with two slower proposals (writes curve_options.png)."""
import io, os, contextlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
with contextlib.redirect_stdout(io.StringIO()):
    import tree_brush as T

HERE = os.path.dirname(os.path.abspath(__file__))
Ls = sorted(T.stroke_len(p) for p in T.S)


def z_old(t, L, tail=30.0):
    """This morning's print: pressed until the last 30 mm, then lift."""
    tl = min(tail, 0.6 * L); left = (1 - t) * L
    f = 0.0 if left >= tl else (lambda s: s * s * (3 - 2 * s))(1 - left / tl)
    return -T.PRESS + (T.PRESS + T.LIFT) * f


def z_new(t, L):
    return -T.PRESS + (T.PRESS + T.LIFT) * T.lift_frac(t, L)


OPTIONS = [("this morning: pressed until the last 30 mm", z_old, "#999", "--"),
           (f"now: pressed for the first {T.HOLD_FRAC:.0%}, then up", z_new, "#1d6b3c", "-")]


fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.6, 1]})
for ax, L, title in ((axes[0], Ls[-1], f"Longest strokes (base of the tree, {Ls[-1]:.0f} mm)"),
                     (axes[1], Ls[len(Ls) // 2], f"Typical stroke (middle of the tree, {Ls[len(Ls) // 2]:.0f} mm)")):
    ts = [i / 400 for i in range(401)]
    for name, fn, c, ls in OPTIONS:
        zs = [fn(t, L) for t in ts]
        top = next((t * L for t, v in zip(ts, zs) if v >= T.LIFT - 1e-6), L)
        off = next((t * L for t, v in zip(ts, zs) if v > 0), L)
        ax.plot([t * L for t in ts], zs, color=c, ls=ls, lw=2,
                label=f"{name}  (leaves paper at {off:.0f} mm)")
    ax.axhline(0, color="k", lw=0.8)
    ax.text(0.5, 0.25, "paper", fontsize=7)
    ax.set_title(title, fontsize=9)
    ax.set_xlabel("distance from the centre line (mm)")
    ax.grid(alpha=0.3)
axes[0].set_ylabel("brush tip above paper (mm)")
axes[1].legend(fontsize=7, loc='upper left')
axes[0].legend(fontsize=7.5, loc="upper left")
fig.suptitle(f"Tree stroke curves: {T.PRESS:g} mm pressed, then up to {T.LIFT:g} mm", fontsize=10)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "curve_options.png"), dpi=150, bbox_inches="tight")
print("wrote curve_options.png")
