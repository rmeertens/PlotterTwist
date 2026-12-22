#!/usr/bin/env python3
"""Advent of Code 2026 day 3: draw every square of trees on an A5 card (SVG, mm).

Finds the same squares as the puzzle solution:
  * straight squares  (sides along the grid)
  * tilted squares    (corners p1, p2 = p1+(dy,dx), p3 = p1+(dx,-dy), p4 = p2+(dx,-dy))
and writes a landscape A5 SVG (210 x 148 mm) with one colour per kind, so
svg_pen.py can give each kind its own pen:
  blue  = straight squares
  red   = tilted squares
  black = trees (tiny octagons; skip with --no-trees)

Each shared edge is drawn once, so the pen does not go over the same line twice.

Usage:
  python3 aoc2026_day03_squares.py ../data/aoc2026_day03.txt -o aoc2026_day03_squares.svg
  options: --max-side 20, --portrait, --margin 8, --no-trees, --tree-radius 0.25
"""
import argparse
import math

COLOURS = {"straight": "#1f4fbf", "tilted": "#d62728", "trees": "#000000"}


def read_trees(path):
    rows = [line.rstrip("\n") for line in open(path) if line.strip()]
    trees = {(y, x) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "#"}
    return trees, len(rows), max(len(r) for r in rows)


def find_squares(trees, height, width):
    straight, tilted = [], []
    # Straight: (y, x) is the top-left corner, side d
    for (y, x) in trees:
        for d in range(1, min(height - y, width - x)):
            if (y + d, x) in trees and (y, x + d) in trees and (y + d, x + d) in trees:
                straight.append(((y, x), (y, x + d), (y + d, x + d), (y + d, x)))
    # Tilted: edge vector (dy, dx) with both > 0, square on its down-left side
    tl = sorted(trees)
    for i, p1 in enumerate(tl):
        for p2 in tl[i + 1:]:
            dy, dx = p2[0] - p1[0], p2[1] - p1[1]
            if dy > 0 and dx > 0:
                p3 = (p1[0] + dx, p1[1] - dy)
                p4 = (p2[0] + dx, p2[1] - dy)
                if p3 in trees and p4 in trees:
                    tilted.append((p1, p2, p4, p3))  # in drawing order around the square
    return straight, tilted


def unique_edges(squares):
    edges = set()
    for sq in squares:
        for a, b in zip(sq, sq[1:] + sq[:1]):
            edges.add((min(a, b), max(a, b)))
    return edges


def chain_edges(edges):
    """Join edges into polylines so the pen lifts less often (greedy walk)."""
    adj = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    paths = []
    # start at odd-degree nodes first: fewer, longer paths
    starts = sorted(adj, key=lambda n: len(adj[n]) % 2 == 0)
    for s in starts:
        while adj.get(s):
            path, cur = [s], s
            while adj.get(cur):
                nxt = min(adj[cur])
                adj[cur].discard(nxt)
                adj[nxt].discard(cur)
                path.append(nxt)
                cur = nxt
            paths.append(path)
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("-o", "--output", default="aoc2026_day03_squares.svg")
    ap.add_argument("--portrait", action="store_true", help="148 x 210 mm instead of landscape")
    ap.add_argument("--margin", type=float, default=8.0, help="mm around the grid (default 8)")
    ap.add_argument("--no-trees", action="store_true", help="do not draw the trees")
    ap.add_argument("--tree-radius", type=float, default=0.25, help="mm (default 0.25)")
    ap.add_argument("--max-side", type=float, default=None,
                    help="only draw squares whose side is at most this many grid steps")
    ap.add_argument("--stroke", type=float, default=0.3, help="line width in mm (preview only)")
    args = ap.parse_args()

    trees, height, width = read_trees(args.input)
    straight, tilted = find_squares(trees, height, width)
    print(f"trees: {len(trees)}  straight squares: {len(straight)}  tilted squares: {len(tilted)}"
          f"  total: {len(straight) + len(tilted)}")
    if args.max_side:
        side = lambda sq: ((sq[1][0] - sq[0][0]) ** 2 + (sq[1][1] - sq[0][1]) ** 2) ** 0.5
        straight = [s for s in straight if side(s) <= args.max_side]
        tilted = [s for s in tilted if side(s) <= args.max_side]
        print(f"  drawing {len(straight)} straight + {len(tilted)} tilted with side <= {args.max_side}")

    page_w, page_h = (148.0, 210.0) if args.portrait else (210.0, 148.0)
    cells = max(height, width) - 1
    cell = min(page_w - 2 * args.margin, page_h - 2 * args.margin) / cells
    off_x = (page_w - (width - 1) * cell) / 2
    off_y = (page_h - (height - 1) * cell) / 2

    def pt(p):
        y, x = p
        return f"{off_x + x * cell:.3f},{off_y + y * cell:.3f}"

    out = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
        f'width="{page_w}mm" height="{page_h}mm" viewBox="0 0 {page_w} {page_h}">',
    ]
    for kind, squares in (("straight", straight), ("tilted", tilted)):
        paths = chain_edges(unique_edges(squares))
        out.append(f'<g id="{kind}" inkscape:groupmode="layer" inkscape:label="{kind} squares" '
                   f'fill="none" stroke="{COLOURS[kind]}" stroke-width="{args.stroke}" '
                   f'stroke-linecap="round" stroke-linejoin="round">')
        for path in paths:
            out.append(f'<polyline points="{" ".join(pt(p) for p in path)}"/>')
        out.append("</g>")
        ink = sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
                  for p in paths for a, b in zip(p, p[1:])) * cell
        print(f"  {kind}: {len(paths)} pen strokes, {ink / 1000:.1f} m of line")
    if not args.no_trees:
        r = args.tree_radius
        out.append(f'<g id="trees" inkscape:groupmode="layer" inkscape:label="trees" '
                   f'fill="none" stroke="{COLOURS["trees"]}" stroke-width="{args.stroke}">')
        # small 8-sided polygons, not <circle>: svg_pen.py only takes straight lines
        ring = [(math.cos(k * math.pi / 4) * r, math.sin(k * math.pi / 4) * r) for k in range(8)]
        for p in sorted(trees):
            cx, cy = (float(v) for v in pt(p).split(","))
            pts = " ".join(f"{cx + dx:.3f},{cy + dy:.3f}" for dx, dy in ring)
            out.append(f'<polygon points="{pts}"/>')
        out.append("</g>")
    out.append("</svg>")
    with open(args.output, "w") as f:
        f.write("\n".join(out) + "\n")
    print(f"wrote {args.output} ({page_w:g} x {page_h:g} mm, {cell:.3f} mm per grid step)")


if __name__ == "__main__":
    main()
