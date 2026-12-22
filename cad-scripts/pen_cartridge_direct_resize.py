import sys, trimesh, numpy as np
from trimesh.creation import cylinder, box
src, dst, PEN = sys.argv[1], sys.argv[2], float(sys.argv[3])
m = trimesh.load(src)
AX, AY, CLR = 0.0, -28.5, 0.3          # pen axis (= brush axis) in the cartridge STL; pen_clear as for the 9.5 mm
bore = PEN + CLR
def zcyl(r, z0, z1):
    c = cylinder(radius=r, height=z1 - z0, sections=96); c.apply_translation((AX, AY, (z0 + z1) / 2)); return c
out = trimesh.boolean.union([m, zcyl(4.95, 18.0, 58.0)], engine="manifold")          # fill the 9.8 mm bore in the sleeve
out = trimesh.boolean.difference([out, zcyl(bore / 2, 14.0, 62.0)], engine="manifold")  # new pen bore
for zs in (24.0, 38.0, 52.0):                                                        # M3 clearance holes, front -> bore
    c = cylinder(radius=1.6, height=12.8, sections=48)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (1, 0, 0)))
    c.apply_translation((AX, AY - 6.3, zs))
    out = trimesh.boolean.difference([out, c], engine="manifold")
inside = lambda p: bool(out.contains([p])[0])
low = box(extents=(100, 100, 12)); low.apply_translation((0, -28, 10))
lowvol = lambda x: trimesh.boolean.intersection([x, low], engine="manifold").volume
chk = {
    "watertight, one body": out.is_watertight and len(out.split(only_watertight=False)) == 1,
    "bore open at the axis": not inside((AX, AY, 38)),
    "bore open at the pen radius": not inside((AX + PEN / 2 - 0.05, AY, 31)),
    "wall at bore + 0.3": inside((AX + bore / 2 + 0.3, AY, 31)),
    "old 9.8 mm bore filled": inside((AX + 4.0, AY, 31)) or bore / 2 > 4.0,
    "screw holes open from the front to the bore": all(not inside((AX, y, zs)) for zs in (24, 38, 52) for y in (-40.5, -35, -31, AY - bore / 2 - 0.2)),
    "nut slots still open": all(not inside((AX + 1.5, AY - 6.2 - 1.3, zs)) for zs in (24, 38, 52)),
    "back of the bore solid": inside((AX, AY + bore / 2 + 1.0, 31)),
    "back plate / magnets / cones unchanged (below z 16)": abs(lowvol(m) - lowvol(out)) < 0.5,
}
for k, v in chk.items(): print("OK  " if v else "FAIL", k)
print("bore %.2f; wall nut slot -> bore %.2f mm; sleeve front -> pen %.1f mm; volume %.0f mm3 (9.5 mm version %.0f)"
      % (bore, 6.2 - bore / 2, 12.5 - PEN / 2, out.volume, m.volume))
out.export(dst)
sys.exit(0 if all(chk.values()) else 1)
