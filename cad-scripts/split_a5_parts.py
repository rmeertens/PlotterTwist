#!/usr/bin/env python3
"""Split versions of the three A5 bed parts that are wider than the 220 mm print area of an Ender 5.
  python cad-scripts/split_a5_parts.py      (needs trimesh, manifold3d, shapely, numpy)
Reads prints/01, 02, 03 and writes prints/01s_*, 02s_*, 03s_*: the same parts, cut with dovetails (01, 02) or a hooked
scarf (03, its bars are too narrow for dovetails). Assembled, they are the one-piece part minus a glue gap.
Every piece is written the way it should lie on the print bed (03 is turned over), at z = 0."""
import os
import manifold3d as m3
import numpy as np
import trimesh
from shapely.geometry import LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import split

PRINTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prints")
GAP = 0.2          # mm between two glued faces (0.1 taken from each piece)
NECK, HEAD, DEPTH = 8.0, 12.0, 8.0          # dovetail
FAR = 400


def dovetails(a, b, tabs, side):
    """A cut from a to b (both on one x or one y) with dovetails at `tabs` that stick out to `side` (+1 / -1)."""
    x = a[0] == b[0]; p = lambda along, out: (a[0] + out, along) if x else (along, a[1] + out)
    pts = [a]
    for t in tabs: pts += [p(t - NECK / 2, 0), p(t - HEAD / 2, side * DEPTH), p(t + HEAD / 2, side * DEPTH), p(t + NECK / 2, 0)]
    return pts + [b]


def scarf(x, y0, y1, L=26.0, hook=1.6):
    """A slanted cut through a bar from y0 to y1 with a step in the middle, so the halves cannot be pulled apart."""
    m = (y0 + y1) / 2; h = hook / 2
    return [(x - L / 2, y0 - 5), (x - L / 2, y0 + 1.5), (x + 1, m + h), (x - 1, m - h), (x + L / 2, y1 - 1.5), (x + L / 2, y1 + 5)]


def cut(regions, line):
    return [q for r in regions for q in split(r, LineString(line)).geoms]


def pieces(name, regions):
    """regions = {piece name: polygon in the plane of the bed}"""
    t = trimesh.load(f"{PRINTS}/{name}.stl"); t.merge_vertices()
    M = m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))); out = {}
    for k, r in regions.items():
        r = r.buffer(-GAP / 2, join_style="mitre"); assert r.geom_type == "Polygon", (name, k)
        P = m3.Manifold.extrude(m3.CrossSection([list(orient(r).exterior.coords)[:-1]]), 100).translate([0, 0, -50]) ^ M
        assert len(P.decompose()) == 1, (name, k, "falls apart")
        out[k] = P
    return out


def build():
    """{file name: (piece in the frame of the printer bed, matrix that lays it on the print bed)}"""
    big = box(-FAR, -FAR, FAR, FAR); o = {}
    # base plate: four pieces, 220 mm deep is too long as well. The seams are staggered like bricks and miss magnets and clips.
    front, back = sorted(cut([big], dovetails((-FAR, 110), (FAR, 110), (25, 65, 118, 170, 210), 1)), key=lambda r: r.centroid.y)
    fl, fr = sorted(cut([front], dovetails((100, -FAR), (100, FAR), (22, 75), 1)), key=lambda r: r.centroid.x)
    bl, br = sorted(cut([back], dovetails((140, -FAR), (140, FAR), (140, 190), 1)), key=lambda r: r.centroid.x)
    for k, p in pieces("01_base_plate", dict(front_left=fl, front_right=fr, back_left=bl, back_right=br)).items(): o["01s_base_plate_split_" + k] = (p, False)
    l, r = sorted(cut([big], dovetails((85, -FAR), (85, FAR), (75, 105, 135, 165, 195), 1)), key=lambda r: r.centroid.x)
    for k, p in pieces("02_card_module", dict(left=l, right=r)).items(): o["02s_card_module_split_" + k] = (p, False)
    a = scarf(150, 53.3, 62.9); b = [(300 - x, y) for x, y in scarf(150, 202.9, 215.5)]      # mirrored, so the frame locks both ways
    l, r = sorted(cut([big], [(a[0][0], -FAR)] + a + b + [(b[-1][0], FAR)]), key=lambda r: r.centroid.x)
    for k, p in pieces("03_hold_down_frame", dict(left=l, right=r)).items(): o["03s_hold_down_frame_split_" + k] = (p, True)
    return o


if __name__ == "__main__":
    for n, (p, turn) in build().items():
        q = p.rotate([180, 0, 0]) if turn else p; c = p.bounding_box()
        b = q.bounding_box(); q = q.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]]); b = q.bounding_box(); m = q.to_mesh()
        t = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts); assert t.is_watertight, n
        t.export(f"{PRINTS}/{n}.stl"); print(f"{n:42} {b[3] - b[0]:6.1f} x {b[4] - b[1]:6.1f} x {b[5]:4.1f} mm   middle on the printer {(c[0] + c[3]) / 2:.3f}, {(c[1] + c[4]) / 2:.3f}, z {c[2]:.1f} to {c[5]:.1f}")
