#!/usr/bin/env python3
"""Rebuild the stroke data used by gcode/letter.py for kanji/kana and emoji.

    pip install svgelements          (only needed to rebuild; letter.py itself needs nothing extra)
    python3 build_stroke_data.py kanjivg-YYYYMMDD.xml.gz openmoji-svg-black.zip

Inputs (download from the projects' GitHub releases):
  KanjiVG   https://kanjivg.tagaini.net   kanjivg-*.xml.gz         CC BY-SA 3.0, (c) Ulrich Apel
  OpenMoji  https://openmoji.org           openmoji-svg-black.zip   CC BY-SA 4.0
Writes kanjivg_strokes.json.gz and openmoji_strokes.json.gz next to this script:
  {"source", "license", "box": size of the drawing square, "scale": 10,
   "glyphs": {"<characters>": [[x0, y0, x1, y1, ...], ...]}}   (coordinates * 10 as integers, y down)
Every stroke is one pen line (KanjiVG: in stroke order; OpenMoji: its black line-art version; filled
dots such as eyes become small outlines). Emoji keys are the emoji's characters without U+FE0F.
"""
import gzip
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from io import BytesIO

from svgelements import SVG, Path, Shape, Move, Close, Line

HERE = os.path.dirname(os.path.abspath(__file__))
TOL = 0.12          # simplification tolerance, in drawing units (box 109 / 72)


def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    best, idx = -1, 0
    for i in range(1, len(pts) - 1):
        p = pts[i]
        d = abs(dy * (p[0] - a[0]) - dx * (p[1] - a[1])) / L if L else math.dist(p, a)
        if d > best:
            best, idx = d, i
    if best <= eps:
        return [a, b]
    return rdp(pts[:idx + 1], eps)[:-1] + rdp(pts[idx:], eps)


def path_polylines(path):
    out, cur = [], []
    for seg in path:
        if isinstance(seg, Move):
            if len(cur) > 1:
                out.append(cur)
            cur = [(seg.end.x, seg.end.y)]
            continue
        if seg.start is None or seg.end is None:
            continue
        if not cur:
            cur = [(seg.start.x, seg.start.y)]
        if isinstance(seg, (Line, Close)):
            cur.append((seg.end.x, seg.end.y))
        else:
            n = max(4, int(seg.length(error=1e-3) / 0.4) + 1)
            for i in range(1, n + 1):
                q = seg.point(i / n)
                cur.append((q.x, q.y))
    if len(cur) > 1:
        out.append(cur)
    return out


def pack(polys):
    res = []
    for p in polys:
        p = rdp(p, TOL)
        flat = [int(round(v * 10)) for xy in p for v in xy]
        if len(flat) >= 4:
            res.append(flat)
    return res


def kanji(src):
    root = ET.fromstring(gzip.open(src).read())
    glyphs = {}
    for k in root.iter("kanji"):
        hexcode = k.get("id").split("_")[-1]
        if "-" in hexcode:
            continue
        ch = chr(int(hexcode, 16))
        if ord(ch) < 0x2E80:          # Latin letters/digits come from the handwriting font
            continue
        polys = []
        for p in k.iter("path"):
            polys += path_polylines(Path(p.get("d")))
        glyphs[ch] = pack(polys)
    return {"source": "KanjiVG (https://kanjivg.tagaini.net), (c) Ulrich Apel and contributors",
            "license": "CC BY-SA 3.0", "box": 109, "scale": 10, "glyphs": glyphs}


def emoji(src):
    z = zipfile.ZipFile(src)
    glyphs = {}
    for name in sorted(z.namelist()):
        if not name.lower().endswith(".svg"):
            continue
        cps = [int(h, 16) for h in os.path.basename(name)[:-4].split("-") if re.fullmatch(r"[0-9A-Fa-f]+", h)]
        if not cps or any(0xE000 <= c <= 0xF8FF or c >= 0xF0000 for c in cps):
            continue                  # OpenMoji's own extra (private-use) symbols
        key = "".join(chr(c) for c in cps if c != 0xFE0F)
        svg = SVG.parse(BytesIO(z.read(name)), reify=True)
        polys = []
        for el in svg.elements():
            if not isinstance(el, Shape):
                continue
            stroke = el.stroke is not None and el.stroke.value is not None
            fill = el.fill is not None and el.fill.value is not None
            if not (stroke or fill):
                continue
            polys += path_polylines(Path(el))
        if polys:
            glyphs[key] = pack(polys)
    return {"source": "OpenMoji (https://openmoji.org), black line-art set",
            "license": "CC BY-SA 4.0", "box": 72, "scale": 10, "glyphs": glyphs}


def write(name, data):
    out = os.path.join(HERE, name)
    with gzip.open(out, "wt", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{name}: {len(data['glyphs'])} glyphs, {os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    write("kanjivg_strokes.json.gz", kanji(sys.argv[1]))
    write("openmoji_strokes.json.gz", emoji(sys.argv[2]))
