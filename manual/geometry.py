"""Parts for the build manual: the real print files (prints/*.stl), the reference hardware out of the Fusion/CadQuery
STEP files, and simple generated hardware (magnets, screws, nuts) and props (card, pen, printer frame).
Everything is a watertight triangle mesh in mm.

Frames:  fixture = front-left corner of the base plate, z 0 = top of the glass (data/fixture_coordinates.json)
         holder  = x 0 / y 0 / z 0 at the brush axis, carriage plate face, plate bottom edge (cad-scripts/fusion_holder_v3.py)"""
import math, os, pickle, tempfile
import numpy as np, trimesh, manifold3d as m3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AY = -28.5                                                     # brush axis in the holder frame


# ---------- transforms
def tr(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M


def rot(axis, deg, about=(0, 0, 0)):
    return trimesh.transformations.rotation_matrix(math.radians(deg), axis, about)


def aim(to, at):
    """Pose for a part made along +z (a screw: tip towards -z): turn +z to the direction `to`, move the origin to `at`."""
    return tr(*at) @ trimesh.geometry.align_vectors([0, 0, 1], to)


# ---------- solids
def tm(m):
    k = m.to_mesh(); return trimesh.Trimesh(k.vert_properties[:, :3], k.tri_verts)


def man(t):
    m = m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
    if m.status() != m3.Error.NoError:
        t = t.copy(); t.merge_vertices(digits_vertex=4)
        m = m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
    assert m.status() == m3.Error.NoError and m.volume() > 0, m.status()
    return m


def box(x0, y0, z0, x1, y1, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(r, z0, z1, n=48, r1=None):
    return m3.Manifold.cylinder(z1 - z0, r, r if r1 is None else r1, n).translate([0, 0, z0])


def hexa(af, z0, z1):
    return cyl(af / 2 / math.cos(math.pi / 6), z0, z1, 6)


def lathe(profile, n=48):
    """(r, z) profile from bottom to top, closed on the axis."""
    pts = [(0, profile[0][1])] + list(profile) + [(0, profile[-1][1])]
    return m3.CrossSection([pts]).revolve(n)


def shcs(d, L):
    """Socket head cap screw: seat (under the head) at z 0, shank down to -L, head up to d."""
    af = {3: 2.5, 5: 4.0}[d]
    return cyl(d / 2, -L, 0.01) + cyl({3: 2.75, 5: 4.25}[d], 0, d) - hexa(af, d * .4, d + 1)


def grub(d, L):
    """Set screw: tip at z -L, socket end at z 0."""
    return cyl(d / 2, -L + .5, 0) + cyl(d / 2 - .5, -L, -L + .5, r1=d / 2) - hexa(d / 2, -min(1.6, L * .4), 1)


def nut(d):
    af, t = {3: (5.5, 2.4), 5: (8.0, 4.0)}[d]
    return hexa(af, -t / 2, t / 2) - cyl(d / 2 + .05, -t, t)


def coil(R, w, h, turns, n=26, m=8):
    a = np.linspace(0, 2 * math.pi * turns, int(n * turns) + 1); z = w + (h - 2 * w) * a / a[-1]; b = np.arange(m) * 2 * math.pi / m
    v = np.array([((R + w * math.cos(q)) * math.cos(p), (R + w * math.cos(q)) * math.sin(p), y + w * math.sin(q)) for p, y in zip(a, z) for q in b])
    f = [(i * m + j, (i + 1) * m + j, i * m + (j + 1) % m) for i in range(len(a) - 1) for j in range(m)] + [((i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(len(a) - 1) for j in range(m)]
    e = (len(a) - 1) * m; f += [(0, j, j + 1) for j in range(1, m - 1)] + [(e, e + j + 1, e + j) for j in range(1, m - 1)]
    t = trimesh.Trimesh(v, f); t.fix_normals(); return t


def magnet(d, t):
    return cyl(d / 2, 0, t)


def extrusion(L, top_nut_channel=False):
    """2020 profile along +x, centred on y 0 / z 0. Slot numbers as in cad-scripts/spring_pen/tool_station_row.py
    (6.2 mm opening, 1.8 lip, 6 deep); assumed, not measured on the printer."""
    c = m3.CrossSection.square([20, 20], True)
    c = c - m3.CrossSection.circle(2.1, 24)
    for k in range(4):
        w = 5.5 if (top_nut_channel and k == 0) else 5.0
        d = 4.0 if (top_nut_channel and k == 0) else 5.0
        s = m3.CrossSection([[(-3.1, 11), (-3.1, 8.2), (-w, 8.2), (-w, d + (0 if d == 4 else 1.2)), (-3.2 if d == 5 else -w, d),
                              (3.2 if d == 5 else w, d), (w, d + (0 if d == 4 else 1.2)), (w, 8.2), (3.1, 8.2), (3.1, 11)]])
        c = c - s.rotate(-90 * k)
    # extrude along z, then lie down along x with the profile's y = world z
    return m3.Manifold.extrude(c, L).rotate([90, 0, 0]).rotate([0, 0, 90])


# ---------- the real files
def stl(name):
    t = trimesh.load(f"{ROOT}/prints/{name}.stl"); t.merge_vertices(); return t


LIE = rot([1, 0, 0], 90)                                       # a part printed on its back -> standing (y=-z, z=y)

PRINTS = {   # key: (file, pose that takes the print orientation to the CAD frame). Checked against the STEP files.
    "01": ("01_base_plate", tr()), "02": ("02_card_module", tr()), "03": ("03_hold_down_frame", tr()),
    "04": ("04_paint_module_5_jars", tr()), "04b": ("04b_palette_module", tr()), "04c": ("04c_palette_frame", tr()),
    "05": ("05_bed_clip_print_4x", tr()),
    "06b": ("06b_brush_dock_no_ledge", tr(0, 0, 31.75) @ LIE),
    "07": ("07_tool_cartridge", tr()), "08": ("08_plunger_7mm_tool", tr()),
    "16": ("16_pen_cartridge_9.5mm_direct", tr()), "16b": ("16b_pen_cartridge_5mm_direct", tr()),
    "18g": ("18g_spring_pen_carriage_long_side_screws", tr(0, -30.831, 12)),
    "19f": ("19f_spring_pen_swap_frame_long_pins_one_piece", tr(0, -13.5, 36.25) @ LIE),
    "22d": ("22d_tool_station_4_ports_v6_whole", tr(110, -46, 29) @ LIE),
    "22cl": ("22c_tool_station_4_ports_left_ports_1_2", tr(31.25, -46, 29) @ LIE), "22cr": ("22c_tool_station_4_ports_right_ports_3_4", tr(170, -46, 29) @ LIE),   # as on the printer: a 7.75 mm gap between them
    "25d": ("25d_acrylic_a4_plate_holder_embedded_print_2x", tr()),
}


# the split versions of 01, 02 and 03 (cad-scripts/split_a5_parts.py prints where the middle of each piece belongs)
TURN = rot([1, 0, 0], 180)
PRINTS |= {
    "01a": ("01s_base_plate_split_front_left", tr(53.95, 58.95)), "01b": ("01s_base_plate_split_front_right", tr(167.55, 58.95)),
    "01c": ("01s_base_plate_split_back_left", tr(73.95, 165.05)), "01d": ("01s_base_plate_split_back_right", tr(187.55, 165.05)),
    "02a": ("02s_card_module_split_left", tr(47.95, 135.25, 3)), "02b": ("02s_card_module_split_right", tr(158.55, 135.25, 3)),
    "03a": ("03s_hold_down_frame_split_left", tr(83.4, 137.9, 9) @ TURN), "03b": ("03s_hold_down_frame_split_right", tr(184.1, 134.4, 9) @ TURN),
}


def step_solids(path):
    """{component name: [(solid centre, mesh)]} from a STEP assembly, placed. Slow, so kept in the temp folder."""
    c = os.path.join(tempfile.gettempdir(), f"plottertwist_{os.path.basename(path)}_{os.path.getmtime(path):.0f}.pkl".replace(" ", "_"))
    if not os.path.exists(c):
        with open(c + ".tmp", "wb") as f: pickle.dump(read_step(path), f)
        os.replace(c + ".tmp", c)
    return pickle.load(open(c, "rb"))


SKIP = ("Tool stations", "Spring pen", "A4 holder", "Paint module", "Card centre")    # in the big file, not needed here


def read_step(path):
    import cadquery as cq
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.XCAFApp import XCAFApp_Application
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
    from OCP.TDF import TDF_LabelSequence, TDF_Label
    from OCP.TDataStd import TDataStd_Name
    from OCP.TopLoc import TopLoc_Location
    app = XCAFApp_Application.GetApplication_s(); doc = TDocStd_Document(TCollection_ExtendedString("x")); app.InitDocument(doc)
    r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(path); r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); out = {}

    def name(l):
        a = TDataStd_Name(); return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else "?"

    def mesh(s):
        v, f = s.tessellate(0.03, 0.2); t = trimesh.Trimesh([(p.x, p.y, p.z) for p in v], f); t.merge_vertices(); return t

    def walk(l, loc, depth):
        if 'Acrylic card' in path and name(l).startswith(SKIP): return
        loc = loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l)); r = l
        if XCAFDoc_ShapeTool.IsReference_s(l):
            r = TDF_Label(); XCAFDoc_ShapeTool.GetReferredShape_s(l, r)
        q = TDF_LabelSequence(); XCAFDoc_ShapeTool.GetComponents_s(r, q)
        if XCAFDoc_ShapeTool.IsAssembly_s(r) and q.Length():
            for i in range(1, q.Length() + 1): walk(q.Value(i), loc, depth + 1)
        elif name(l).rsplit(":", 1)[0] not in out:
            s = cq.Shape.cast(XCAFDoc_ShapeTool.GetShape_s(r).Moved(loc))
            out[name(l).rsplit(":", 1)[0]] = [(x.Center().toTuple(), mesh(x)) for x in s.Solids()]
    q = TDF_LabelSequence(); st.GetFreeShapes(q)
    for i in range(1, q.Length() + 1): walk(q.Value(i), TopLoc_Location(), 0)
    return out


def twist_at(k):
    """What the plotter draws in the pictures: a twist. k 0..1 along the line -> x, y on the card."""
    t = k * 2 * math.pi * 7; r = 46 + 14 * math.cos(t * 12 / 7)
    return 117.5 + 1.45 * r * math.cos(t * 5 / 7), 132.9 + r * math.sin(t * 5 / 7)


def library():
    """{key: (trimesh, style)}"""
    L = {}
    for k, (f, T) in PRINTS.items():
        t = stl(f); t.apply_transform(T); L[k] = (t, "print")
    swap = step_solids(f"{ROOT}/fusion/spring_pen_swap_tool_long_pins.step")
    short = {"Springs": "spring", "Pins 3": "pin", "LM3UU": "bearing", "Pen clamp screws": "s_pen", "Pen clamp nuts": "n_pen",
             "Pin clamp screws": "s_pin", "Pin clamp nuts": "n_pin", "Bearing grub screws": "g_bear", "Bearing clamp nuts": "n_bear"}
    for n, sol in swap.items():
        for a, b in short.items():
            if n.startswith(a):
                sol = sorted(sol, key=lambda q: (round(q[0][2]), q[0][0]))   # low to high, left to right
                for i, (_, t) in enumerate(sol): L[f"{b}{i}"] = (t, "metal")
    L["cad19f"] = (swap["Spring pen frame"][0][1], "cad")
    L["cad18g"] = (swap["Spring pen carriage"][0][1], "cad")
    row = step_solids(f"{ROOT}/fusion/tool_station_row_4_ports_v6.step")
    L["cad22d"] = (row["Station"][0][1], "cad")
    c = step_solids(f"{ROOT}/fusion/tool_station_row_4_ports.step")["Station"][0][1]; c.apply_translation((-5.5, 0, 0)); L["cad22c"] = (c, "cad")
    for i, (_, t) in enumerate(sorted(row["M5 x 20 bolts (reference)"], key=lambda q: q[0][0])): L[f"m5b{i}"] = (t, "metal")
    for i, (_, t) in enumerate(sorted(row["M5 hex nuts in the slot (reference)"], key=lambda q: q[0][0])): L[f"m5n{i}"] = (t, "metal")
    L["cad06b"] = (step_solids(f"{ROOT}/fusion/brush_dock_no_ledge.step")["Brush dock (06b, no ledge)"][0][1], "cad")
    # the Ender 5 X carriage plate, standoffs, wheel bolts and belt clamps: the reference body in the Fusion design
    full = step_solids(f"{ROOT}/fusion/Acrylic card painting fixture.step")
    t = full["Ender 5 carriage (reference)"][0][1]; t.apply_translation((-32.5, -54.75, -102.04)); L["carriage"] = (t, "dark")
    for k, n, d in (("cad01", "Base plate", (0, 0, 0)), ("cad02", "Card module", (0, 0, 0)), ("cad03", "Hold-down frame", (0, 0, 0)),
                    ("cad04b", "Palette module", (0, 70, 0)), ("cad04c", "Palette frame", (0, 70, 0)), ("cad05", "Bed clip", (0, -75, 0)),
                    ("cad16", "Pen cartridge 9.5 mm (direct)", (-112.5, -54.75, -102.04)),
                    ("cad25d", "Acrylic plate holder left (#25d)", (0, 560, 0))):
        t = full[n][0][1]; t.apply_translation(d); L[k] = (t, "cad")
    # generated hardware
    P = lambda k, m, style="metal": L.__setitem__(k, (tm(m), style))
    P("mag6", magnet(6, 2), "magnet"); P("mag12", magnet(12, 3), "magnet"); P("magbar", box(-12.5, -4, 0, 12.5, 4, 2), "magnet")
    for k in [k for k in L if k.startswith(("s_", "m5b"))]:       # same screws as in the STEP files, now with a hex socket
        (x0, y0, z0), (x1, y1, z1) = L[k][0].bounds
        t = tm(shcs(3, round(y1 - y0 - 3)) if k[0] == "s" else shcs(5, 20))
        t.apply_transform(aim([0, -1, 0], ((x0 + x1) / 2, y0 + 3, (z0 + z1) / 2)) if k[0] == "s" else tr((x0 + x1) / 2, (y0 + y1) / 2, z1 - 5)); L[k] = (t, "metal")
    for i in (0, 1):
        c = L[f"spring{i}"][0].bounds.mean(0); L[f"coil{i}"] = (coil(2.3, .45, 17, 5.5).apply_translation((c[0], c[1], c[2] - 8.5)), "metal")
    for i, side in enumerate((-1, 1, -1, 1)):                     # grub screws in the sides, with a hex socket
        b = L[f"g_bear{i}"][0].bounds; c = b.mean(0); t = tm(grub(3, 5)); b2 = t.bounds; t.apply_translation(-b2.mean(0))
        t.apply_transform(aim([side, 0, 0], c)); L[f"g_bear{i}"] = (t, "metal")
    P("m3x10", shcs(3, 10)); P("m3x8", shcs(3, 8)); P("g3x5", grub(3, 5)); P("g3x8", grub(3, 8)); P("nut3", nut(3)); P("nut5", nut(5)); P("m5x20", shcs(5, 20))
    # props
    P("card", box(12.5, 58.9, 5.0, 222.5, 206.9, 5.35), "paper")
    P("pad", box(-34, -52, -43, 34, -5, -41), "paper")                      # a piece of the card, for the pressure page
    # a Bonne Maman mini jar (octagon, 34 mm at the bottom, 41 mm at the top, 46.13 mm high) and a second 3D printer, as a sketch
    def octo(a): return [(a / 2 / math.cos(math.pi / 8) * math.cos(math.pi / 8 + i * math.pi / 4), a / 2 / math.cos(math.pi / 8) * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    P("jar", m3.Manifold.extrude(m3.CrossSection([octo(34)]), 46.13, 0, 0, (41 / 34, 41 / 34)) - m3.Manifold.extrude(m3.CrossSection([octo(30)]), 46.13, 0, 0, (37 / 30, 37 / 30)).translate([0, 0, 25]), "glass")
    P("prn_body", box(0, 0, 0, 415, 440, 555) - box(35, -1, 75, 380, 400, 520), "dark"); P("prn_bed", box(80, 90, 200, 330, 310, 208), "print"); P("prn_head", box(35, 180, 420, 380, 200, 440) + box(170, 140, 380, 235, 180, 460), "metal")
    P("sticker", box(15, 4.5, 5.7, 220, 48, 5.8), "paper")
    P("a4", box(-31, 3, 17, 266, 213, 17.1), "paper"); P("acrylic", box(-31, 3, 11, 266, 213, 17), "glass")
    for i, x in enumerate((32.5, 66.5, 100.5, 134.5, 168.5, 202.5)):
        P(f"paint{i}", m3.Manifold.sphere(9, 40).scale([1, .85, .28]).translate([x, 19.5, 5.8]).trim_by_plane([0, 0, 1], 5.8), f"paint{i}")
    P("bed", box(0, -7.5, -7.5, 235, 227.5, -4), "dark"); P("glass", box(0, -7.5, -4, 235, 227.5, 0), "glass")
    z = -41.0                                                  # tip height in the holder frame (45 mm below the cartridge)
    P("brush", lathe([(.3, z), (1.6, z + 5), (2.3, z + 11), (2.0, z + 17)]).translate([0, AY, 0]), "bristle")
    P("brush_ferrule", lathe([(2.0, z + 17.01), (2.7, z + 24), (3.4, z + 38)]).translate([0, AY, 0]))
    P("brush_handle", lathe([(3.5, z + 38.01), (3.5, 82), (3.2, 100), (1.6, 150), (.8, 152)]).translate([0, AY, 0]), "wood")

    def pen(y, r, k, up=0):
        P(k + "_tip", lathe([(.25, z), (.3, z + 2), (1.0, z + 2.5), (1.2, z + 7)]).translate([0, y, up]))
        P(k, lathe([(2.0, z + 7.01), (r, z + 17), (r, 92), (r - .8, 93), (r - .8, 97)]).translate([0, y, up]), "pen")
    pen(AY, 4.75, "pen95"); pen(-26.5, 4.75, "penswap")
    # schematic printer (not measured, except: top frame 410 x 410 outside from the Endorphin CAD, see README section 6)
    P("ext370", extrusion(370)); P("ext370n", extrusion(370, True)); P("ext_post", extrusion(500)); P("ext390", extrusion(390))
    P("ext370y", extrusion(370).rotate([0, 0, 90])); P("rod", cyl(4, 0, 470, 24)); P("arm", box(-10, 0, -9, 10, 270, 0))
    P("ycar", box(-22, -22, 0, 22, 22, 6) + box(-16, -14, 6, 16, 14, 14), "dark"); P("post", extrusion(520).rotate([0, -90, 0]))
    P("wheel", cyl(12, 0, 10, 40) - cyl(3, -1, 11, 24))
    import shapely.geometry as sg
    def twist(k1):
        q = sg.LineString(np.array([twist_at(k) for k in np.linspace(0, k1, int(900 * k1) + 2)])).buffer(.55, 4)
        q = q if q.geom_type == "MultiPolygon" else sg.MultiPolygon([q])
        rings = [np.array(x.coords)[:-1] for p in map(sg.polygon.orient, q.geoms) for x in (p.exterior, *p.interiors)]
        return m3.Manifold.extrude(m3.CrossSection(rings), .12).translate([0, 0, 5.35])
    P("ink", twist(1), "ink"); P("ink_part", twist(.8), "ink")
    hs = sum((box(-14, 0, z, 14, 22, z + 1.6) for z in np.arange(0, 27, 3.0)), box(-6, 5, 0, 6, 17, 28))
    P("hotend", hs + box(-9, 3, -11, 11, 19, -2) + box(-3, 8, -3, 3, 14, 1) + cyl(4, -13, -11, 6).translate([0, 11, 0]) + cyl(.7, -15, -13, 24, r1=3.5).translate([0, 11, 0]), "metal")
    P("shroud", (box(-20, 0, 0, 20, 34, 42) - box(-18, -1, 2, 18, 30, 40) - cyl(16, 0, 40, 48).rotate([90, 0, 0]).translate([0, 40, 21])), "dark")
    return L
