#!/usr/bin/env python3
"""Two-colour A5 map: streets around home in black, runs from runs_london_2026/ in red.

Home = the most common start point of the runs. Streets come from OpenStreetMap (Overpass),
cached per map width and centre in ../.osm_streets_cache_<w>km_<lat>_<lon>.json.
Usage (from art/): python3 run_map.py [--width-km 9]
Writes run_map_home.svg (A5 landscape, 210 x 148 mm, one <polyline> per line, two groups).
"""
import argparse, collections, glob, json, math, os, re, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
W_MM, H_MM, MARGIN = 210.0, 148.0, 6.0
ROADS = "motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|pedestrian"
MAJOR = {"motorway", "trunk", "primary", "secondary"}

ap = argparse.ArgumentParser()
ap.add_argument("--width-km", type=float, default=9.0)
ap.add_argument("--runs", default=os.path.join(HERE, "..", "runs_london_2026"), help="folder of .gpx files (subfolders included)")
ap.add_argument("--centre", choices=["home", "coverage", "often"], default="home",
                help="home = most common start point; coverage = the window with the most different streets run, often;\n"
                     "often = the window with the most kilometres run inside it")
ap.add_argument("--max-jump-m", type=float, default=150,
                help="lift the pen where consecutive GPS points are further apart than this (GPS jumps)")
ap.add_argument("--out", default=os.path.join(HERE, "run_map_home.svg"))
args = ap.parse_args()

tracks = []
for f in sorted(glob.glob(os.path.join(args.runs, "**", "*.gpx"), recursive=True)):
    pts = [(float(a), float(b)) for a, b in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)"', open(f).read())]
    if pts: tracks.append(pts)
home = collections.Counter((round(t[0][0], 3), round(t[0][1], 3)) for t in tracks).most_common(1)[0][0]
lat0, lon0 = home
kx = 111.32 * math.cos(math.radians(lat0))  # km per degree lon
ky = 110.57
w_km = args.width_km
h_km = w_km * (H_MM - 2 * MARGIN) / (W_MM - 2 * MARGIN)
if args.centre == "coverage":
    # 100 m cells touched by each run. Slide the map window over a 500 m grid and score it as
    # (distinct cells inside) x (runs with >2 km inside): lots of different streets AND run often.
    C = 0.1
    runcells = []
    for t in tracks:
        rc = set()
        for (a1, b1), (a2, b2) in zip(t, t[1:]):
            n = max(1, int(math.hypot((a2 - a1) * ky, (b2 - b1) * kx) / (C / 2)))
            for i in range(n + 1):
                rc.add((math.floor((a1 + (a2 - a1) * i / n) * ky / C), math.floor((b1 + (b2 - b1) * i / n) * kx / C)))
        runcells.append(rc)
    cells = set().union(*runcells)
    best, S = None, 0.5
    cand = collections.Counter((round(i * C / S), round(j * C / S)) for i, j in cells)
    for (ci, cj), _ in cand.most_common(300):
        cy, cx = ci * S, cj * S                         # window centre in km
        inside = lambda c: abs(c[0] * C + C / 2 - cy) < h_km / 2 and abs(c[1] * C + C / 2 - cx) < w_km / 2
        k = sum(1 for c in cells if inside(c))
        nr = sum(1 for rc in runcells if sum(1 for c in rc if inside(c)) > 20)
        if not best or k * nr > best[0]: best = (k * nr, cy, cx, k, nr)
    lat0, lon0 = best[1] / ky, best[2] / kx
    print(f"coverage window: {best[3]} of {len(cells)} 100 m cells, {best[4]} runs")
if args.centre == "often":
    # total km run inside the window, tried on a 250 m grid around the busiest spots
    segs = [((a1 + a2) / 2 * ky, (b1 + b2) / 2 * kx, math.hypot((a2 - a1) * ky, (b2 - b1) * kx))
            for t in tracks for (a1, b1), (a2, b2) in zip(t, t[1:])]
    G = 0.25
    busy = collections.Counter()
    for y, x, d in segs: busy[(round(y / G), round(x / G))] += d
    best = None
    for (i, j), _ in busy.most_common(400):
        cy, cx = i * G, j * G
        km = sum(d for y, x, d in segs if abs(y - cy) < h_km / 2 and abs(x - cx) < w_km / 2)
        if not best or km > best[0]: best = (km, cy, cx)
    lat0, lon0 = best[1] / ky, best[2] / kx
    print(f"busiest window: {best[0]:.0f} km run inside")
s = (W_MM - 2 * MARGIN) / w_km                # mm per km
bbox = (lat0 - h_km / 2 / ky, lon0 - w_km / 2 / kx, lat0 + h_km / 2 / ky, lon0 + w_km / 2 / kx)

def to_mm(lat, lon):
    return (W_MM / 2 + (lon - lon0) * kx * s, H_MM / 2 - (lat - lat0) * ky * s)

X0, Y0, X1, Y1 = MARGIN, MARGIN, W_MM - MARGIN, H_MM - MARGIN
def clip(p, q):  # Liang-Barsky
    (x0, y0), (x1, y1) = p, q
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, x0 - X0), (dx, X1 - x0), (-dy, y0 - Y0), (dy, Y1 - y0)):
        if pp == 0:
            if qq < 0: return None
        else:
            r = qq / pp
            if pp < 0: t0 = max(t0, r)
            else: t1 = min(t1, r)
            if t0 > t1: return None
    return (x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy)

def clip_line(pts):
    out, cur = [], []
    for a, b in zip(pts, pts[1:]):
        c = clip(a, b)
        if not c:
            if len(cur) > 1: out.append(cur)
            cur = []; continue
        if cur and math.dist(cur[-1], c[0]) < 1e-6: cur.append(c[1])
        else:
            if len(cur) > 1: out.append(cur)
            cur = [c[0], c[1]]
        if c[1] != b:
            out.append(cur); cur = []
    if len(cur) > 1: out.append(cur)
    return out

def rdp(pts, eps):
    if len(pts) < 3: return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]
    L = math.hypot(bx - ax, by - ay) or 1e-9
    d = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / L for x, y in pts[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    if d[i] > eps:
        return rdp(pts[:i + 2], eps)[:-1] + rdp(pts[i + 1:], eps)
    return [pts[0], pts[-1]]

CACHE = os.path.join(HERE, "..", f".osm_streets_cache_{w_km:g}km_{lat0:.3f}_{lon0:.3f}.json")
if not os.path.exists(CACHE) or os.path.getsize(CACHE) == 0:
    pad = 0.003
    q = f'[out:json][timeout:90];way["highway"~"^({ROADS})$"]({bbox[0]-pad},{bbox[1]-pad},{bbox[2]+pad},{bbox[3]+pad});out geom;'
    req = urllib.request.Request("https://overpass-api.de/api/interpreter",
                                 data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "PlotterTwist/1.0"})
    for attempt in range(5):  # Overpass often answers 502/504 when busy
        try:
            body = urllib.request.urlopen(req, timeout=120).read(); break
        except urllib.error.HTTPError as e:
            if attempt == 4 or e.code not in (429, 502, 503, 504): raise
            time.sleep(15 * (attempt + 1))
    open(CACHE, "wb").write(body)
osm = json.load(open(CACHE))

streets = []
for e in osm["elements"]:
    hw = e.get("tags", {}).get("highway", "")
    if not re.fullmatch(ROADS, hw) or "geometry" not in e: continue
    for seg in clip_line([to_mm(g["lat"], g["lon"]) for g in e["geometry"]]):
        streets.append((hw in MAJOR, rdp(seg, 0.05)))

def split_jumps(t, max_m):
    """Cut a track wherever two consecutive GPS points are more than max_m apart (GPS jumps)."""
    out, cur = [], [t[0]]
    for p, q in zip(t, t[1:]):
        if math.hypot((q[0] - p[0]) * ky, (q[1] - p[1]) * kx) * 1000 > max_m:
            if len(cur) > 1: out.append(cur)
            cur = []
        cur.append(q)
    if len(cur) > 1: out.append(cur)
    return out


runs, n_runs, n_jumps = [], 0, 0
for t in tracks:
    pieces = split_jumps(t, args.max_jump_m)
    n_jumps += max(0, len(pieces) - 1)
    segs = [rdp(sg, 0.08) for pc in pieces for sg in clip_line([to_mm(a, b) for a, b in pc])]
    segs = [sg for sg in segs if sum(math.dist(p, q) for p, q in zip(sg, sg[1:])) > 2]
    if segs: n_runs += 1; runs += segs

pl = lambda pts: '<polyline points="' + " ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + '"/>'
svg = [f'<?xml version="1.0" encoding="utf-8"?>',
       f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_MM}mm" height="{H_MM}mm" viewBox="0 0 {W_MM} {H_MM}">',
       f'<!-- {w_km:g} x {h_km:.2f} km ({args.centre}); {n_runs} runs; streets (c) OpenStreetMap contributors, ODbL -->',
       '<g id="streets" stroke="#000000" fill="none" stroke-linecap="round" stroke-linejoin="round">',
       '<g id="streets-major" stroke-width="0.6">', *[pl(p) for m, p in streets if m], '</g>',
       '<g id="streets-minor" stroke-width="0.3">', *[pl(p) for m, p in streets if not m], '</g>', '</g>',
       '<g id="runs" stroke="#e00000" fill="none" stroke-width="0.35" stroke-opacity="0.8" stroke-linecap="round" stroke-linejoin="round">',
       *[pl(p) for p in runs], '</g>', '</svg>']
open(args.out, "w").write("\n".join(svg) + "\n")
print(f"centre {lat0:.4f},{lon0:.4f}  area {w_km:g}x{h_km:.2f} km  streets {len(streets)} lines  runs {n_runs} ({len(runs)} lines, {n_jumps} GPS jumps cut) -> {args.out}")
