#!/usr/bin/env python3
"""Builds the machine in 3D from the real print files and checks it: do the parts fit, can every part get to its place
in the order of the manual, and can the hex key reach every screw. Writes checks.json and the 3D model for the pages.
  uv venv .venv && uv pip install -p .venv cadquery trimesh manifold3d scipy networkx shapely playwright pillow
  .venv/bin/python build.py            (about a minute; the parts are cached in the temp folder)"""
import hashlib, json, os, pickle, sys, tempfile, time
import numpy as np
import manifold3d as m3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geometry as g, steps as S
HERE = os.path.dirname(os.path.abspath(__file__))
TOL = 0.3                                  # mm3 of overlap that is only rounding of the meshes


def parts():
    h = hashlib.sha1(open(HERE + "/geometry.py", "rb").read())
    for f in sorted(os.listdir(g.ROOT + "/prints")): h.update(f"{f}{os.path.getmtime(g.ROOT + '/prints/' + f)}".encode())
    c = os.path.join(tempfile.gettempdir(), f"plottertwist_parts_{h.hexdigest()[:12]}.pkl")
    if not os.path.exists(c): pickle.dump(g.library(), open(c, "wb"))
    return pickle.load(open(c, "rb"))


L = parts(); BASE = {k: g.man(t) for k, (t, _) in L.items()}
place = {}


def solid(key, T):
    k = (key, T.tobytes())
    if k not in place: place[k] = BASE[key].transform(T[:3, :])
    return place[k]


def hit(a, b):
    A, B = a.bounding_box(), b.bounding_box()
    if any(A[i] >= B[i + 3] or B[i] >= A[i + 3] for i in range(3)): return 0.0
    return (a ^ b).volume()


rows, fails = [], []


def report(ok, step, what, **k):
    rows.append(dict(ok=bool(ok), step=step, check=what, **k))
    if not ok: fails.append(rows[-1]); print("  FAIL", step, what, k, flush=True)


def allowed(st, a, b): return any((a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)) for p, q, _ in st.allow)


def sweep(st, items, path, present, name):
    """Rest position first, then the way in, 1.5 mm at a time."""
    here = [(i, solid(k, T)) for i, k, T in items]
    worst = (0, "", None); rest = (0, "")
    pts = [np.zeros(3)]
    for a, b in zip(path[:-1], path[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(2, int(np.linalg.norm(b - a) / 1.5))
        pts += [a + (b - a) * i / n for i in range(n)]
    for j, p in enumerate(pts):
        for i, m in here:
            q = m.translate(p.tolist()) if j else m
            for pi, pm in present:
                if allowed(st, i, pi): continue
                v = hit(q, pm)
                if j == 0 and v > rest[0]: rest = (v, f"{i} in {pi}")
                if j and v > worst[0]: worst = (v, f"{i} in {pi}", p.round(1).tolist())
    report(rest[0] <= TOL, st.id, f"{name} fits", overlap_mm3=round(rest[0], 2), where=rest[1])
    report(worst[0] <= max(TOL, rest[0]), st.id, f"{name} can get there", overlap_mm3=round(worst[0], 2), where=worst[1], at=worst[2])


t0 = time.time()
for k in ("01", "02", "03", "04b", "04c", "05", "06b", "16", "18g", "19f", "22d", "25d"):
    # same shape within 0.1 mm: allow a 0.1 mm skin
    a, b = BASE[k], BASE["cad" + k]; d = (a - b).volume() + (b - a).volume()
    report(d < 0.1 * a.surface_area(), "files", f"print file #{k} is the same part as in the CAD", differs_mm3=round(d, 1), of_mm3=round(a.volume()))
a, b = BASE["22cl"].translate([7.75, 0, 0]) + BASE["22cr"], BASE["cad22c"]; d = (a - b).volume() + (b - a).volume()
report(d < 0.1 * a.surface_area(), "files", "print files #22c (both halves) are the same part as in the CAD", differs_mm3=round(d, 1), of_mm3=round(a.volume()))
report(min(S.PORTS + S.ENTR) >= 0 and max(S.PORTS + S.ENTR) <= 220, "station", "#22d: every tool move stays inside X 0 to 220, so any firmware will do")
report(-25 <= min(S.PORTS2 + S.ENTR2) < 0 and max(S.PORTS2 + S.ENTR2) <= 220, "station", "#22c: every tool move stays inside X -25 to 220, the plotter firmware's reach, and needs X below 0")
l, r = BASE["22cl"].bounding_box(), BASE["22cr"].bounding_box()
report(abs(r[0] - l[3] - 7.75) < .05, "station", "#22c: 7.75 mm between the halves", gap_mm=round(r[0] - l[3], 2))
for k, ps in (("01", "abcd"), ("02", "ab"), ("03", "ab")):      # the split parts: together they are the one-piece part, and they lock
    P = {c: solid(k + c, g.tr()) for c in ps}; whole = BASE[k]; u = sum(p.volume() for p in P.values())
    report(.99 < u / whole.volume() < 1 and max((p - whole).volume() for p in P.values()) < 1, "split", f"#{k}: the pieces together are the one-piece part, minus the glue gap", part_kept=round(u / whole.volume(), 4))
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
        for c, p in P.items():
            v = sum(hit(p.translate(d), q) for e, q in P.items() if e != c); report(v > 1, "split", f"#{k}{c}: cannot be pulled out towards {d}", held_by_mm3=round(v, 1))
    for i, key, T in [x for x in S.BASE + S.CARDM + S.FRAME if x[1] == "mag6" and x[0][:2] in dict([("01", ("bm",)), ("02", ("cb", "ct")), ("03", ("fm",))])[k]]:
        c = BASE[key].transform((T @ np.diag([1.12, 1.12, 1, 1]))[:3, :]); report(max(hit(solid(key, T), p) for p in P.values()) <= TOL and sum(hit(c, p) > 1 for p in P.values()) == 1, "split", f"#{k}: magnet {i} sits in one piece, away from the seams")
for st in S.STEPS:
    present = [(i, solid(k, T)) for i, k, T in st.have]
    if getattr(st, "free", False):          # magnets glued in on the bench
        cur = present[0]
        for ad in st.adds:
            i, k, T = ad["items"][0]
            if not k.startswith("mag"): cur = (i, solid(k, T)); continue
            sweep(st, ad["items"], ad["path"], [cur], f"{len(ad['items'])} magnets in #{next(x[1] for x in st.have + [y for z in st.adds for y in z['items']] if x[0] == cur[0])}")
            for i, k, T in ad["items"]:     # the pocket really surrounds it: a 0.5 mm wider magnet must bite into plastic
                M = T @ np.diag([1.12, 1.12, 1, 1]); c = BASE[k].transform(M[:3, :])
                report(hit(c, cur[1]) > 1, st.id, f"{i} sits in a pocket")
        continue
    gone = getattr(st, "replaces", {})
    for ad in st.adds:
        ids = {gone.get(i) for i, _, _ in ad["items"]}
        present = [(i, m) for i, m in present if i not in ids]
        sweep(st, ad["items"], ad["path"], present, ad["group"])
        present += [(i, solid(k, T)) for i, k, T in ad["items"]]
    for i, at, away, r in st.keys:
        c = g.cyl(r, 0.2, 45, 12).transform(g.aim(away, at)[:3, :])
        w = max(((hit(c, m), j) for j, m in present if j != i), default=(0, ""))
        report(w[0] <= TOL, st.id, f"hex key reaches {i}", blocked_by=w[1] if w[0] > TOL else "")
    print(f"{st.id}: {time.time() - t0:.0f}s", flush=True)

# ---- extra questions
for pk, ports in (("park", S.PORTS), ("park2", S.PORTS2)):
    park = next(s for s in S.STEPS if s.id == pk); env = [(i, solid(k, T)) for i, k, T in park.have]
    for n in range(4):
        v = max(hit(solid(k, T), m) for _, k, T in S.tool_at(n, -1.0, ports=ports) for _, m in env)
        report(v <= TOL, pk, f"port {n + 1}: the parked tool sinks 1 mm into its seat", overlap_mm3=round(v, 2))
        v = sum(hit(solid(k, g.tr(0, 3, 0) @ T), m) for _, k, T in S.tool_at(n, -1.0, ports=ports) for _, m in env)
        report(v > 5, pk, f"port {n + 1}: the station holds the tool when the head backs off")
head = [(i, solid(k, T)) for i, k, T in S.CARR + S.DOCK + S.DOCK_SCREWS]
for n, tool in (("pen cartridge", S.PEN16 + S.PC_NUT + S.PC_SCR), ("brush cartridge", S.CART + S.PLUNGER), ("spring pen", S.SW_ALL)):
    v = max(hit(solid(k, T), m) for _, k, T in tool for _, m in head)
    report(v <= TOL, "click", f"{n} sits on the dock without touching the carriage", overlap_mm3=round(v, 2))
# drawing: tip at the four corners of the drawing window, everything on the head clear of the bed parts
cal = json.load(open(g.ROOT + "/data/calibration.json"))["pen_area"]
bedset = [(i, solid(k, T)) for i, k, T in S.BASE + S.CLIPSET + S.CARDM + S.FRAME + S.PAL + S.PALF]
for n, tool, ty in (("pen", S.PEN16 + S.PC_SCR + S.PEN, g.AY), ("brush", S.CART + S.PLUNGER + S.BRUSH, g.AY), ("spring pen", S.SW_ALL, -26.5)):
    v = 0
    for x in (cal["x0"], cal["x1"]):
        for y in (cal["y0"], cal["y1"]):
            M = g.tr(x, y - ty, 5.36 + 41)
            v = max([v] + [hit(solid(k, M @ T), m) for _, k, T in tool + S.CARR + S.DOCK for _, m in bedset])
    report(v <= TOL, "draw", f"{n} at all four corners of the A5 drawing area: head clear of the frames and clips", overlap_mm3=round(v, 2))

# the choices of the "Choose your setup" page: A4 with every holder, and the pen station with both beds
area4 = dict(x0=15, y0=14.5, x1=234, y1=200.5)      # A4_AREA in gcode/pen_settings.py
a4 = next(s for s in S.STEPS if s.id == "a4"); a4set = [(i, solid(k, T)) for i, k, T in a4.have + [x for a in a4.adds for x in a["items"]]]
for n, tool, ty in (("pen", S.PEN16 + S.PC_SCR + S.PEN, g.AY), ("spring pen", S.SW_ALL, -26.5)):
    v = (0, "")
    for x in (area4["x0"], area4["x1"]):
        for y in (area4["y0"], area4["y1"]):
            M = g.tr(x, y - ty, 17.1 + .4 + 41)
            v = max([v] + [(hit(solid(k, M @ T), m), i) for _, k, T in tool + S.CARR + S.DOCK for i, m in a4set])
    report(v[0] <= TOL, "a4", f"{n} at all four corners of the A4 drawing area: head clear of the plate, clips and magnets", overlap_mm3=round(v[0], 2), part=v[1])
for n, bed, top in (("A5", [(i, solid(k, T)) for i, k, T in S.BED] + bedset, 5.0), ("A4", a4set, 17.1)):
    F = g.tr(S.FX, S.FY, top + .36 + 41); v = (0, "")
    for w, st, ports in (("22d", S.ST + S.STB, S.PORTS), ("22c", S.ST2 + S.STB2, S.PORTS2)):
        v = (0, "")
        for i, k, T in st + [x for q in range(4) for x in S.tool_at(q, -1.0, ports=ports)]: v = max([v] + [(hit(solid(k, F @ T), m), i + "/" + j) for j, m in bed])
        report(v[0] <= TOL, "station", f"{n} bed at drawing height: clear of station #{w} and the four parked pens", overlap_mm3=round(v[0], 2), part=v[1])
stn = [(i, solid(k, T)) for i, k, T in S.ST + S.STB]; pens4 = [(i, solid(k, T)) for q in range(4) for i, k, T in S.tool_at(q, -1.0)]
def head_at(tool, ty, x, y, obst): M = g.tr(x - S.FX, y - ty - S.FY, 0); return max(hit(solid(k, M @ T), m) for _, k, T in tool + S.CARR + S.DOCK for _, m in obst)
v = max(head_at(S.CART + S.PLUNGER + S.BRUSH, g.AY, x, 19.5, stn) for x in (32.5, 202.5))
report(v <= TOL, "station", "brush in the palette: clear of the station when no pens are parked", overlap_mm3=round(v, 2))
v = max(head_at(S.CART + S.PLUNGER + S.BRUSH, g.AY, x, 62.9, stn + pens4) for x in range(17, 220, 20))
report(v <= TOL, "station", "brush on the card: clear of the parked pens", overlap_mm3=round(v, 2))
v = max(head_at(S.SW_ALL, -26.5, x, 40, stn + pens4) for x in range(15, 235, 20))
report(v <= TOL, "station", "automatic pen drawing at Y 40 or further back: clear of the parked pens", overlap_mm3=round(v, 2))
pens42 = [(i, solid(k, T)) for i, k, T in S.ST2 + S.STB2 + [x for q in range(4) for x in S.tool_at(q, -1.0, ports=S.PORTS2)]]
v = max(head_at(S.SW_ALL, -26.5, x, 40, pens42) for x in range(15, 235, 20)); report(v <= TOL, "station", "the same with station #22c", overlap_mm3=round(v, 2))

# jam jars instead of the palette: painting, and lowering the brush into every jar; and which parts fit on the Ender 5's own 220 mm bed
jars = [(i, solid(k, T)) for i, k, T in S.JARS + S.TRAY]
def over(tool, ty, x, y, tip, obst): M = g.tr(x, y - ty, tip + 41); return max(hit(solid(k, M @ T), m) for _, k, T in tool + S.CARR + S.DOCK for _, m in obst)
for n, tool in (("brush", S.CART + S.PLUNGER + S.BRUSH), ("fixed pen", S.PEN16 + S.PC_SCR + S.PEN)):
    v = max(over(tool, g.AY, x, 62.9, 5.36, jars) for x in (16.5, 32.5, 75, 117.5, 160, 202.5, 218.5))
    report(v <= TOL, "jars", f"{n} at the front edge of the card: head clear of the jars", overlap_mm3=round(v, 2))
v = max(over(S.SW_ALL, -26.5, x, 80, 5.36, jars) for x in (32.5, 75, 117.5, 160, 202.5)); report(v <= TOL, "jars", "spring pen at Y 80 or further back: head clear of the jars", overlap_mm3=round(v, 2))
F = g.tr(S.FX, S.FY, 5.36 + 41); v = max(hit(solid(k, F @ T), m) for _, k, T in S.ST + S.STB for _, m in jars)
report(v <= TOL, "jars", "jars under the station without parked pens: clear at drawing height", overlap_mm3=round(v, 2))
def smallest(k):
    import shapely.geometry as sg, shapely.affinity as sa
    h = sg.MultiPoint(g.stl(g.PRINTS[k][0]).vertices[:, :2]).convex_hull
    return min(max(b[2] - b[0], b[3] - b[1]) for b in (sa.rotate(h, a, origin=(0, 0)).bounds for a in range(0, 180)))
for k in ("01a", "01b", "01c", "01d", "02a", "02b", "03a", "03b", "04", "04b", "04c", "05", "06b", "07", "08", "16", "18g", "19f", "22cl", "22cr", "25d"): report(smallest(k) <= 220, "one printer", f"{k} fits on the Ender 5's own 220 mm bed", size_mm=round(smallest(k), 1))
for k in ("01", "02", "03"): report(220 < smallest(k) <= 250, "one printer", f"{k} needs a bigger bed than the Ender 5's (the manual says so)", size_mm=round(smallest(k), 1))

# does the checker see a mistake? each of these is wrong on purpose and has to be caught
mist = {"dock 2 mm to the left": (S.DOCK[:1], (-2, 0, 0), S.CARR), "card module turned round": ([("x", "02", g.rot([0, 0, 1], 180, (117.5, 110, 0)))], (0, 0, 0), S.BASE),
        "clip 10 mm further back": (S.CLIPSET[1:2], (0, 12, 0), S.CARDM), "screw with a head in the plunger, plunger up": ([("x", "m3x10", S.PL_SCR[1][2])], (0, 0, 10), S.CART[:1]),
        "tool in port 1 without the slide": (S.tool_at(0, 0), (22, -4, 0), S.ST)}
for n, (items, d, against) in mist.items():
    v = sum(hit(solid(k, g.tr(*d) @ T), solid(k2, T2)) for _, k, T in items for _, k2, T2 in against)
    report(v > 1, "self-test", f"wrong on purpose, must collide: {n}", overlap_mm3=round(v, 1))

v = max(hit(solid(k, F @ T), m) for q in range(4) for _, k, T in S.tool_at(q, -1.0) for _, m in jars); report(v > 1, "self-test", "wrong on purpose, must collide: jars on the bed with the pens parked", overlap_mm3=round(v, 1))
v = head_at(S.SW_ALL, -26.5, 95, 25, pens4); report(v > 1, "self-test", "wrong on purpose, must collide: automatic pen drawing at Y 25 with the pens parked", overlap_mm3=round(v, 1))
v = head_at(S.CART + S.PLUNGER + S.BRUSH, g.AY, 95, 15, pens4); report(v > 1, "self-test", "wrong on purpose, must collide: brush in the palette with the pens parked", overlap_mm3=round(v, 1))

json.dump(dict(checks=rows, failed=len(fails)), open(HERE + "/checks.json", "w"), indent=1)
print(f"{len(rows)} checks, {len(fails)} failed, {time.time() - t0:.0f}s")

# ---- the 3D model for the pages: one binary with the meshes, one json with where everything goes
def item(i, k, T):
    k = k.replace("spring", "coil") if k.startswith("spring") else k
    return [i, k, [round(float(v), 4) for v in np.asarray(T).T.ravel()]]      # column-major, as three.js wants
scenes, used = {}, set()
for st in S.STEPS:
    scenes[st.id] = dict(have=[item(*x) for x in st.have],
                         adds=[dict(group=a["group"], on=a["on"], path=a["path"], items=[item(*x) for x in a["items"]]) for a in st.adds + getattr(st, "sketch", [])], replaces=getattr(st, "replaces", {}))
for n, it in S.SCENES.items(): scenes[n] = dict(have=[item(*x) for x in it], adds=[], replaces={})
PRINT = {"01": g.tr(), "03": g.rot([1, 0, 0], 180), "05": g.rot([1, 0, 0], 90), "08": g.rot([1, 0, 0], 180)}   # the others: as exported
for k, (f, T) in g.PRINTS.items():
    M = PRINT.get(k, np.linalg.inv(T)); b = L[k][0].copy().apply_transform(M).bounds
    M = g.tr(-b.mean(0)[0], -b.mean(0)[1], -b[0][2]) @ M
    scenes["print_" + k] = dict(have=[item("part", k, M)], adds=[], replaces={}, size=[round(float(v), 1) for v in np.ptp(b, 0)])
for k, ps, turn in (("01s", ("01a", "01b", "01c", "01d"), 0), ("02s", ("02a", "02b"), 0), ("03s", ("03a", "03b"), 1)):   # one picture with the pieces of a split part side by side
    it = [(p, g.tr(*((g.PRINTS[p][1][:3, 3] - (117.5, 110, 0)) * (.14, .14, 0)))) for p in ps]; R = g.TURN if turn else g.tr()
    scenes["print_" + k] = dict(have=[item("part" + p, p, R @ M) for p, M in it], adds=[], replaces={})
scenes["print_22c"] = dict(have=[item("part" + p, p, g.tr(0, y, 0) @ np.linalg.inv(g.PRINTS[p][1])) for p, y in (("22cl", 46), ("22cr", -46))], adds=[], replaces={})
for k in ("jar", "mag6", "mag12", "magbar", "m3x10", "m3x8", "g3x5", "g3x8", "nut3", "nut5", "m5x20", "pin0", "bearing0", "coil0"):
    c = L[k][0].bounds.mean(0); scenes["hw_" + k] = dict(have=[item("part", k, g.tr(*-c))], adds=[], replaces={})
for s in scenes.values():
    for x in s["have"] + [y for a in s["adds"] for y in a["items"]]: used.add(x[1])
blob, index = b"", {}
for k in sorted(used):
    t = L[k][0]; v = np.asarray(t.vertices, "<f4"); f = np.asarray(t.faces, "<u2" if len(v) < 65536 else "<u4")
    b = f.tobytes(); b += b"\0" * (-len(b) % 4)
    index[k] = dict(style=L[k][1], v=[len(blob), len(v)], f=[len(blob) + v.nbytes, len(f), f.itemsize]); blob += v.tobytes() + b
open(HERE + "/model.bin", "wb").write(blob)
json.dump(dict(parts=index, scenes=scenes), open(HERE + "/model.json", "w"), separators=(",", ":"))
print(f"model: {len(used)} parts, {len(blob) / 1e6:.1f} MB + {os.path.getsize(HERE + '/model.json') / 1e6:.2f} MB json")
sys.exit("some checks failed, see checks.json" if fails else 0)
