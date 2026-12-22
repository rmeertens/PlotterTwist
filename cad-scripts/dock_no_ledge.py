# Brush dock #06b (3 Dec 2026): the dock v3 (#6, Fusion "Brush dock") without the ledge under the tool's back plate.
# Roland: "the brush dock currently has a ledge. I do NOT want to have that ledge. remove it".
# The ledge stuck out 4.0 mm in front of the dock face (y -17.55 .. -13.53) at the bottom (z 0 .. 3.53, x -6.5 .. 24);
# everything in front of the face below z 4 is cut off, so the face is flat down to the bottom edge. Cones, magnet
# pockets, notch and everything else unchanged. Holder frame: y = 0 at the carriage plate face (-y forward).
# usage: python3 dock_no_ledge.py <dock.brep from spring_pen/extract.py> <out dir>
import sys, os
import cadquery as cq
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
d = cq.Shape.importBrep(src)
FACE_Y = d.BoundingBox().ymin + 4.54            # dock front face; only the cones stick out 4.54 further
n = d.cut(cq.Solid.makeBox(60, 10, 5, cq.Vector(-30, FACE_Y - 10, -1))).clean()
print("removed %.1f mm3 (old %.1f, new %.1f)" % (d.Volume() - n.Volume(), d.Volume(), n.Volume()))
n.exportBrep(f"{out}/dock_no_ledge.brep")
# printed lying on its BACK (the carriage side, y = 0, on the bed), like #6: cones point up
pr = cq.Workplane().add(n).rotate((0, 0, 0), (1, 0, 0), -90)
b = pr.val().BoundingBox()
pr = pr.translate((-(b.xmin + b.xmax) / 2, -(b.ymin + b.ymax) / 2, -b.zmin))
cq.exporters.export(pr, f"{out}/06b_brush_dock_no_ledge.stl", tolerance=0.01, angularTolerance=0.1)
