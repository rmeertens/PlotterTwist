#!/usr/bin/env python3
"""Handwritten letters: lay out text in a single-stroke handwriting font and save it as a design.

The fonts in ../fonts/ are SVG stroke fonts made for pen plotters (EMS fonts: SIL Open Font License,
Hershey fonts: public domain). Every letter is one pen line, not an outline, so it draws like real
handwriting. This module only uses the standard library, so the control panel (server.py) can import
it for its live preview.

What it does
  * wraps the text to the printable area (pen_area from calibration.json, minus a margin), keeps
    blank lines, aligns left / centre / right; a line starting with ">>" is right-aligned (e.g. the
    sign-off), "^^" centred, "<<" left
  * "wobble" (0-10) makes it look hand-written instead of typeset: each line slopes a little and starts
    at a slightly different place, each word gets its own tiny size / angle / height change and the
    whole page gets a smooth, gentle warp. Words are moved as a whole and the warp is continuous, so
    joined-up script letters stay joined. The same seed always gives the same letter.
  * "fit" shrinks the letters until everything fits in the area
  * "rotate" 90 / -90 writes the letter sideways (turned a quarter turn) on the same printable area
  * "colours" (1-4 pens) are taken in turn down the letter, every typed line or every two
    ("colour_every"; a typed line is one Enter in the text: wrapped parts keep its colour, blank lines
    don't count). "colour_from" starts the turns at that typed line; the lines before it are all in
    "colour_lead" (e.g. "Dear Alex," in black, then red / green). With more than one pen the design
    pauses / swaps pens between colours
  * save() writes art/<name>.svg (lines in mm), art/<name>.letter.json (the text and options, so the
    control panel can edit it again) and art/<name>.design.json with size/position worked out so that
    svg_pen.py draws the letter at exactly the chosen size and place

Command line (from gcode/):
    python3 letter.py --list
    python3 letter.py "Dear Alex,\\n\\nMerry Christmas!\\n\\n>>Love, Roland" --font EMSDelight --size 4.5 --name letter_alex
then generate and draw it from the control panel (or: python3 svg_pen.py ../art/letter_alex.svg --both).
"""
import argparse
import gzip
import json
import math
import os
import random
import re
import sys
import xml.etree.ElementTree as ET

import design_store  # designs can be in folders below art/

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
FONTS = os.path.join(ROOT, "fonts")
ART = os.path.join(ROOT, "art")
NS = "{http://www.w3.org/2000/svg}"

# Curated list: file stem -> (label, short description, joined-up script?)
# Joined fonts only get word-level jitter (per-letter jitter would open the joins).
FONT_INFO = {
    "EMSDelight":          ("Delight", "relaxed, friendly handwriting", False),
    "EMSDelightSwashCaps": ("Delight swash", "Delight with curly capitals", False),
    "EMSCasualHand":       ("Casual hand", "quick everyday handwriting", False),
    "EMSPancakes":         ("Pancakes", "round, cheerful hand", False),
    "EMSFelix":            ("Felix", "neat italic hand", False),
    "EMSElfin":            ("Elfin", "light, slanted hand", False),
    "EMSPepita":           ("Pepita", "brush-pen script", True),
    "EMSAllure":           ("Allure", "elegant joined-up script", True),
    "EMSSociety":          ("Society", "formal copperplate script", True),
    "EMSDecorousScript":   ("Decorous", "classic joined script", True),
    "EMSBird":             ("Bird", "flowing pointed script", True),
    "EMSBirdSwashCaps":    ("Bird swash", "Bird with swash capitals", True),
    "EMSLittlePrincess":   ("Little Princess", "playful looped script", True),
    "EMSInvite":           ("Invite", "tall, airy script", True),
    "EMSBrush":            ("Brush", "bold brush lettering", True),
    "EMSHerculean":        ("Herculean", "upright print hand", False),
    "EMSReadability":      ("Readability", "very clear print", False),
    "HersheyScript1":      ("Hershey script", "classic plotter script", True),
    "HersheyScriptMed":    ("Hershey script bold", "double-line plotter script", True),
}
DEFAULT_FONT = "EMSDelight"

PALETTE = {  # pen colours: name -> SVG / preview colour (shared with xmas_card.py)
    "black": "#111111", "green": "#1f7a3a", "red": "#c62828", "gold": "#d4a017",
    "brown": "#7a4a1f", "orange": "#ef7d00", "blue": "#1e5aa8", "silver": "#8a8f98",
}
HEX_NAME = {v: k for k, v in PALETTE.items()}

DEFAULTS = {
    "text": "Dear friend,\n\nWishing you a very merry Christmas and a happy new year. "
            "This card was written by a little robot with a real pen.\n\n>>Love,\n>>Roland",
    "font": DEFAULT_FONT,
    "size": 4.5,         # mm: letter size = average of small-letter and capital height
    "spacing": 100,      # % of the font's natural line spacing
    "letter_space": 0,   # extra mm between letters
    "word_space": 100,   # % of the font's space width
    "align": "left",     # left / centre / right / justify
    "valign": "top",     # top / middle
    "margin": 6.0,       # mm inside the printable area (all four sides)
    "slant": 0,          # extra slant in degrees (+ = leans right)
    "wobble": 4,         # 0 (typeset) .. 10 (very loose)
    "seed": 1,
    "fit": True,         # shrink the letters if the text doesn't fit
    "indent": 0,         # mm first-line indent for each paragraph
    "rotate": 0,         # 0 upright; 90 = turned clockwise (lines run top to bottom), -90 = anticlockwise
    "colours": ["black"],  # 1-4 PALETTE pens, taken in turn down the letter (one pen = all one colour)
    "colour_every": 1,   # typed lines (Enter = new line, blank lines don't count) per colour (1 or 2)
    "colour_from": 1,    # typed line where the colours start taking turns (1 = from the first line)
    "colour_lead": "black",  # pen for the typed lines before colour_from
}

SUBST = {"‘": "'", "’": "'", "‚": ",", "“": '"', "”": '"', "„": '"',
         "–": "-", "—": "-", "…": "...", " ": " ", "\t": " "}

_FONT_CACHE = {}


def _num_pairs(d):
    """Polylines from an M/L-only path (the stroke fonts use nothing else)."""
    out, cur = [], []
    for cmd, body in re.findall(r"([MLml])([^MLml]*)", d):
        v = [float(t) for t in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", body)]
        ps = list(zip(v[0::2], v[1::2]))
        if cmd in "mM":
            if len(cur) > 1:
                out.append(cur)
            cur = []
        last = cur[-1] if cur else (out[-1][-1] if out else (0.0, 0.0))
        for i, (x, y) in enumerate(ps):
            if cmd.islower():
                x, y = last[0] + x, last[1] + y
            if cmd in "mM" and i == 0 and cur:
                out.append(cur); cur = []
            cur.append((x, y)); last = (x, y)
    if len(cur) > 1:
        out.append(cur)
    return out


def load_font(stem):
    if stem in _FONT_CACHE:
        return _FONT_CACHE[stem]
    if stem not in FONT_INFO or not os.path.exists(os.path.join(FONTS, stem + ".svg")):
        raise ValueError(f"Unknown font {stem}")
    font = ET.parse(os.path.join(FONTS, stem + ".svg")).getroot().find(f".//{NS}font")
    default_adv = float(font.get("horiz-adv-x") or 500)
    glyphs = {}
    for g in font.findall(f"{NS}glyph"):
        u = g.get("unicode")
        if not u or len(u) != 1:
            continue
        glyphs[u] = (float(g.get("horiz-adv-x") or default_adv), _num_pairs(g.get("d") or ""))
    def top(ch):
        st = glyphs.get(ch, (0, []))[1]
        return max((y for s in st for _, y in s), default=None)
    letters = [c for c in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ" if glyphs.get(c, (0, []))[1]]
    hi = max(y for c in letters for s in glyphs[c][1] for _, y in s)
    lo = min(y for c in letters for s in glyphs[c][1] for _, y in s)
    xh = top("x") or top("o") or 450.0
    caps = sorted(t for t in (top(c) for c in "ABCDEFGHIJKLMNOPRSTUVWXYZ") if t is not None)
    cap = caps[len(caps) // 2] if caps else xh * 1.5
    # "letter size" = the average of the small-letter and capital heights: scripts with tiny small
    # letters and tall capitals then come out about as big as plain handwriting at the same setting
    f = {"stem": stem, "glyphs": glyphs, "xh": xh, "ref": (xh + cap) / 2, "asc": hi, "desc": lo,
         "space": glyphs.get(" ", (default_adv, []))[0], "joined": FONT_INFO[stem][2]}
    # natural line pitch: most of the full letter height (descender loops of one line may dip
    # into the next line's ascenders a little, as in real handwriting)
    f["pitch"] = max((hi - lo) * 0.82, f["ref"] * 2.25)
    _FONT_CACHE[stem] = f
    return f


def list_fonts():
    out = []
    for stem, (label, desc, joined) in FONT_INFO.items():
        if os.path.exists(os.path.join(FONTS, stem + ".svg")):
            out.append({"id": stem, "label": label, "desc": desc, "joined": joined})
    return out


def clean_params(p):
    """Defaults + type/range checks, for anything coming from the browser or command line."""
    q = dict(DEFAULTS)
    q.update({k: v for k, v in (p or {}).items() if k in DEFAULTS and v is not None})
    def num(k, lo, hi):
        try:
            v = float(q[k])
        except (TypeError, ValueError):
            raise ValueError(f"{k}: not a number")
        if not lo <= v <= hi:
            raise ValueError(f"{k} must be between {lo:g} and {hi:g}")
        q[k] = v
    num("size", 1, 80); num("spacing", 50, 300); num("letter_space", -2, 10); num("word_space", 30, 400)
    num("margin", 0, 40); num("slant", -30, 30); num("wobble", 0, 10); num("indent", 0, 60)
    q["seed"] = int(float(q["seed"])) % 1000000
    q["text"] = str(q["text"])[:20000]
    if q["font"] not in FONT_INFO:
        raise ValueError(f"Unknown font {q['font']}")
    if q["align"] not in ("left", "centre", "right", "justify"):
        raise ValueError("align: left, centre, right or justify")
    if q["valign"] not in ("top", "middle"):
        raise ValueError("valign: top or middle")
    q["fit"] = bool(q["fit"])
    try:
        q["rotate"] = int(float(q["rotate"]))
    except (TypeError, ValueError):
        raise ValueError("rotate: 0, 90 or -90")
    if q["rotate"] not in (0, 90, -90):
        raise ValueError("rotate: 0, 90 or -90")
    cols = q["colours"]
    if isinstance(cols, str):
        cols = [c.strip() for c in cols.split(",")]
    cols = [str(c).strip().lower() for c in (cols or []) if c and str(c).strip()]
    if not 1 <= len(cols) <= 4:
        raise ValueError("colours: 1 to 4 pens")
    for c in cols:
        if c not in PALETTE:
            raise ValueError(f"Unknown colour {c} (pens: {', '.join(PALETTE)})")
    q["colours"] = cols
    try:
        q["colour_every"] = int(float(q["colour_every"]))
    except (TypeError, ValueError):
        raise ValueError("colour_every: 1 or 2")
    if q["colour_every"] not in (1, 2):
        raise ValueError("colour_every: 1 or 2")
    try:
        q["colour_from"] = int(float(q["colour_from"]))
    except (TypeError, ValueError):
        raise ValueError("colour_from: a line number")
    if not 1 <= q["colour_from"] <= 999:
        raise ValueError("colour_from: a line number from 1")
    q["colour_lead"] = str(q["colour_lead"] or "black").strip().lower()
    if q["colour_lead"] not in PALETTE:
        raise ValueError(f"Unknown colour {q['colour_lead']} (pens: {', '.join(PALETTE)})")
    return q


def _text(s):
    s = "".join(SUBST.get(c, c) for c in s.replace("\r\n", "\n").replace("\r", "\n"))
    return s.replace("\ufe0f", "").replace("\ufe0e", "")      # emoji/text variation selectors


# ---------------- kanji, kana and emoji ----------------
# The handwriting fonts only cover Latin letters. Other characters are drawn from stroke data in
# ../fonts/ (built by fonts/build_stroke_data.py): KanjiVG for kanji and kana (every stroke one pen
# line, in stroke order) and OpenMoji's black line-art emoji. They are scaled to sit on the font's
# baseline at a matching size. Lines may break between any two kanji/kana/emoji (Japanese has no
# spaces), but never before closing punctuation or small kana (、。」っ ...) and never after an
# opening bracket.
DB_FILES = {"cjk": "kanjivg_strokes.json.gz", "emoji": "openmoji_strokes.json.gz"}
_DB = {}
CJK_SCALE, EMOJI_SCALE = 1.5, 1.85        # drawing square, in units of the font's letter size
NO_START = set("、。，．・：；？！）」』】〉》〕｝〟ーゃゅょっぁぃぅぇぉゎャュョッァィゥェォヮヵヶ々〻ゝゞヽヾ～…‥,.!?;:)]}%")
OPENERS = set("「『（【〈《〔｛〝([{")
HANDMADE = {   # small punctuation KanjiVG doesn't have, in a 100 x 100 box (y down)
    "「": [[72, 12, 38, 12, 38, 58]], "」": [[62, 42, 62, 88, 28, 88]],
    "『": [[78, 8, 30, 8, 30, 64], [78, 16, 38, 16, 38, 64, 30, 64]],
    "』": [[22, 92, 70, 92, 70, 36], [22, 84, 62, 84, 62, 36, 70, 36]],
    "・": [[int(50 + 4 * math.cos(a / 8 * math.pi)), int(52 + 4 * math.sin(a / 8 * math.pi))] for a in range(17)],
    "〜": [[int(14 + 72 * t / 16), int(52 - 8 * math.sin(t / 16 * 2 * math.pi))] for t in range(17)],
    "\u3000": [],
}
HANDMADE["・"] = [[v for xy in HANDMADE["・"] for v in xy]]
HANDMADE["〜"] = [[v for xy in HANDMADE["〜"] for v in xy]]


def _db(kind):
    if kind not in _DB:
        path = os.path.join(FONTS, DB_FILES[kind])
        try:
            with gzip.open(path, "rt", encoding="utf-8") as f:
                d = json.load(f)
        except OSError:
            d = {"glyphs": {}, "box": 100, "scale": 1}
        d["maxlen"] = max((len(k) for k in d["glyphs"]), default=1)
        _DB[kind] = d
    return _DB[kind]


def _needs_db(text):
    return any(ord(c) > 0x2000 for c in text)


def _source(font, key):
    """Where a glyph comes from: 'font', 'cjk' (kanji/kana/CJK punctuation), 'emoji' or None (missing)."""
    if len(key) == 1 and key in font["glyphs"]:
        return "font"
    if key in HANDMADE:
        return "cjk"
    if len(key) == 1 and 0xFF01 <= ord(key) <= 0xFF5E and key not in _db("cjk")["glyphs"]:
        return "cjk" if chr(ord(key) - 0xFEE0) in font["glyphs"] else None      # full-width ASCII
    if len(key) == 1 and key in _db("cjk")["glyphs"]:
        return "cjk"
    if key in _db("emoji")["glyphs"]:
        return "emoji"
    return None


def _glyph(font, key):
    """(advance, strokes) in font units (y up, baseline 0) for a character or emoji sequence."""
    cache = font.setdefault("xcache", {})
    if key in cache:
        return cache[key]
    src = _source(font, key)
    if src == "font":
        g = font["glyphs"][key]
    elif src is None:
        g = font["glyphs"].get("?", (font["space"], []))
    elif len(key) == 1 and 0xFF01 <= ord(key) <= 0xFF5E and key not in HANDMADE and key not in _db("cjk")["glyphs"]:
        adv, st = font["glyphs"][chr(ord(key) - 0xFEE0)]                         # full-width ASCII
        S = font["ref"] * CJK_SCALE
        pad = (S - adv) / 2
        g = (S, [[(x + pad, y) for x, y in s] for s in st])
    else:
        if key in HANDMADE:
            box, sc, raw = 100, 1, HANDMADE[key]
        else:
            d = _db(src)
            box, sc, raw = d["box"], d["scale"], d["glyphs"][key]
        S = font["ref"] * (EMOJI_SCALE if src == "emoji" else CJK_SCALE)
        st = [[(s[i] / sc / box * S, (0.86 - s[i + 1] / sc / box) * S) for i in range(0, len(s) - 1, 2)] for s in raw]
        g = (S * (0.95 if src == "emoji" else 0.97), st)
    cache[key] = g
    return g


def _tokens(font, line):
    """Split one line of text into units that may be wrapped: [[glyph keys], space_before]."""
    toks, cur, cur_space, space, cur_cjk, glue = [], None, False, False, False, False
    edb = _db("emoji") if _needs_db(line) else {"glyphs": {}, "maxlen": 1}
    missing = set()
    i = 0
    while i < len(line):
        c = line[i]
        if c == " ":
            cur, space, glue = None, True, False
            i += 1
            continue
        key = c
        for L in range(min(edb["maxlen"], len(line) - i), 1, -1):        # longest emoji sequence first
            if line[i:i + L] in edb["glyphs"]:
                key = line[i:i + L]
                break
        src = _source(font, key) if (len(key) > 1 or ord(c) > 0x2000) else ("font" if c in font["glyphs"] else None)
        if src is None:
            missing.add(key)
        wide = src in ("cjk", "emoji")
        if cur is not None and (glue or key in NO_START or (not wide and not cur_cjk)):
            cur.append(key)                     # stays with the unit before it
        else:
            cur = [key]
            toks.append([cur, space])
        cur_cjk = wide
        glue = key in OPENERS
        space = False
        i += len(key)
    return toks, missing


def _word_width(font, word, k, ls):
    return sum(_glyph(font, c)[0] * k + ls for c in word) - (ls if word else 0)


def _layout(font, p, k, width):
    """Wrap into lines. Returns [(align, indent, [words], last of its paragraph, typed line no.) or None
    for a blank line], missing chars. Typed lines are numbered from 1, blank ones not counted."""
    ls, sp = p["letter_space"], font["space"] * k * p["word_space"] / 100
    lines, missing, para = [], set(), 0
    for raw in _text(p["text"]).split("\n"):
        align = p["align"]
        for pre, a in ((">>", "right"), ("^^", "centre"), ("<<", "left")):
            if raw.lstrip().startswith(pre):
                raw, align = raw.lstrip()[2:], a
                break
        toks, miss = _tokens(font, raw)
        missing |= miss
        if not toks:
            lines.append(None); continue
        para += 1
        cur, cw, first = [], 0.0, True
        for w, sb in toks:
            ww = _word_width(font, w, k, ls)
            gap = sp if sb else 0.0
            ind = p["indent"] if first else 0
            if cur and ind + cw + gap + ww > width:
                lines.append((align, ind, cur, False, para)); cur, cw, first = [], 0.0, False
                ind, gap = 0, 0.0
            cw = cw + gap + ww if cur else ww
            cur.append((w, sb))
        lines.append((align, p["indent"] if first else 0, cur, True, para))   # last line of the paragraph
    return lines, missing, sp


def _clip(strokes, w, h):
    """Cut the (dense) strokes at the box edges; returns (kept strokes, mm of line cut away)."""
    out, cut = [], 0.0
    inb = lambda q: -1e-9 <= q[0] <= w + 1e-9 and -1e-9 <= q[1] <= h + 1e-9
    for s in strokes:
        cur = []
        for a, b in zip(s, s[1:]):
            ia, ib = inb(a), inb(b)
            if ia and ib:
                cur = cur or [a]
                cur.append(b)
                continue
            # the segment crosses (or lies outside) the edge: keep the inside part (Liang-Barsky)
            dx, dy = b[0] - a[0], b[1] - a[1]
            t0, t1, ok = 0.0, 1.0, True
            for pp, qq in ((-dx, a[0]), (dx, w - a[0]), (-dy, a[1]), (dy, h - a[1])):
                if pp == 0:
                    ok = ok and qq >= 0
                    continue
                r = qq / pp
                t0, t1 = (max(t0, r), t1) if pp < 0 else (t0, min(t1, r))
            seg_len = math.dist(a, b)
            if not ok or t0 > t1:
                cut += seg_len
                if len(cur) > 1:
                    out.append(cur)
                cur = []
                continue
            c, d = (a[0] + t0 * dx, a[1] + t0 * dy), (a[0] + t1 * dx, a[1] + t1 * dy)
            cut += seg_len * (1 - (t1 - t0))
            if t0 > 0:
                if len(cur) > 1:
                    out.append(cur)
                cur = [c]
            cur = cur or [c]
            cur.append(d)
            if t1 < 1:
                out.append(cur)
                cur = []
        if len(cur) > 1:
            out.append(cur)
    return [s for s in out if math.dist(s[0], s[-1]) > 0.05 or len(s) > 2], cut


def render(params, area_w, area_h, clip=True):
    """Lay out the letter in an area_w x area_h mm box (origin top-left, y down). With clip, whatever
    ends up outside the box (text too big, too long or moved off) is cut off at the edge and not drawn.
    With rotate 90 / -90 the text is laid out in the turned box (area_h wide, area_w tall) and then
    turned onto the card, so the letter runs sideways while the working surface stays the same.
    With several colours, typed lines (blank lines don't count; a wrapped line keeps its colour) take
    the colours in turn, colour_every lines each, from typed line colour_from on (colour_lead before).
    Returns {"strokes": [[(x, y), ...]], "paths": [(hex colour, strokes)], "colours": [hex used],
    "size": used x-height, "lines", "overflow", "warnings", ...}."""
    p = clean_params(params)
    font = load_font(p["font"])
    m = p["margin"]
    rot = p["rotate"]
    lw, lh = (area_h, area_w) if rot else (area_w, area_h)     # layout box (before turning)
    W, Hh = lw - 2 * m, lh - 2 * m
    if W < 10 or Hh < 5:
        raise ValueError("Margin too big for the printable area")
    size, shrunk = p["size"], False
    while True:
        k = size / font["ref"]                      # mm per font unit
        lines, missing, sp = _layout(font, p, k, W)
        pitch = font["pitch"] * k * p["spacing"] / 100
        widest = max((_word_width(font, w, k, p["letter_space"]) for l in lines if l for w, _ in l[2]), default=0)
        n = len(lines)
        text_h = (n - 1) * pitch + font["asc"] * k - font["desc"] * k if n else 0
        fits = text_h <= Hh + 0.01 and widest <= W + 0.01
        if fits or not p["fit"] or size <= 1.0:
            break
        size, shrunk = round(max(1.0, size * 0.96), 3), True
    rnd = random.Random(p["seed"])
    wob = p["wobble"] / 10.0
    slant = math.tan(math.radians(p["slant"]))
    strokes = []
    top_pad = font["asc"] * k                        # baseline of line 1 sits this far below the top
    y0 = m + top_pad + (max(0.0, Hh - text_h) / 2 if p["valign"] == "middle" else 0)
    overflow = 0
    # smooth page warp: a few long, gentle waves (continuous, so joined letters stay joined)
    waves = [(rnd.uniform(0.012, 0.03), rnd.uniform(0.012, 0.03), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3))
             for _ in range(3)]
    amp = 0.35 * wob * min(1.0, size / 4.5)
    def warp(x, y):
        dx = sum(math.sin(x * a + y * b + ph) for a, b, ph, _ in waves) / 3
        dy = sum(math.sin(x * b - y * a + ph2) for a, b, _, ph2 in waves) / 3
        return x + dx * amp, y + dy * amp
    ln = 0
    pens = [p["colour_lead"]] + p["colours"]          # index 0: the lines before colour_from
    for li, L in enumerate(lines):
        base = y0 + li * pitch
        if L is None:
            continue
        ln += 1
        para = L[4]
        ci = 0 if para < p["colour_from"] else 1 + ((para - p["colour_from"]) // p["colour_every"]) % len(p["colours"])
        if base - font["desc"] * k > m + Hh + 0.01:
            overflow += 1
        align, ind, toks, last, _ = L
        words = [w for w, _ in toks]
        ls = p["letter_space"]
        wws = [_word_width(font, w, k, ls) for w in words]
        gaps = [(sp * (1 + rnd.uniform(-0.18, 0.18) * wob) if sb else ls) for _, sb in toks[1:]]
        total = ind + sum(wws) + sum(gaps)
        if align == "justify" and not last and len(words) > 1:
            extra = (W - total) / len(gaps)
            gaps = [g + extra for g in gaps]
            total = W
        x = m + ind + {"left": 0, "justify": 0, "centre": (W - total) / 2, "right": W - total}[align]
        x += rnd.uniform(-0.6, 0.6) * wob * (0 if align == "right" else 1)
        line_slope = math.tan(math.radians(rnd.gauss(0, 0.45) * wob))
        line_dy = rnd.uniform(-0.04, 0.04) * pitch * wob
        line_x0 = x
        for wi, (w, ww) in enumerate(zip(words, wws)):
            # per word: size, angle and height change around the word's own start
            ws = 1 + rnd.uniform(-0.035, 0.035) * wob
            wa = math.radians(rnd.uniform(-1.6, 1.6) * wob)
            wdy = rnd.uniform(-0.05, 0.05) * size * wob
            ca, sa = math.cos(wa), math.sin(wa)
            bx = x
            by = base + line_dy + (x - line_x0) * line_slope + wdy
            gx = 0.0
            for c in w:
                adv, st = _glyph(font, c)
                gdy = 0.0 if font["joined"] else rnd.uniform(-0.04, 0.04) * size * wob
                gs = 1.0 if font["joined"] else 1 + rnd.uniform(-0.03, 0.03) * wob
                for s in st:
                    pts = []
                    for (ux, uy) in s:
                        lx = gx + ux * k * gs
                        ly = -uy * k * gs + gdy          # y down
                        lx -= ly * slant                  # slant: shift by height above baseline
                        lx, ly = lx * ws, ly * ws
                        pts.append((bx + lx * ca - ly * sa, by + lx * sa + ly * ca))
                    strokes.append((ci, pts))
                gx += adv * k + ls
            x += ww * ws + (gaps[wi] if wi < len(gaps) else 0)
    # subdivide long segments so the warp bends them smoothly, then warp
    out = []
    for ci, s in strokes:
        dense = [s[0]]
        for a, b in zip(s, s[1:]):
            d = math.dist(a, b)
            n = int(d / 0.6)
            for i in range(1, n + 1):
                t = i / (n + 1)
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            dense.append(b)
        out.append((ci, [warp(*q) for q in dense] if amp > 0 else dense))
    cut = 0.0
    if clip:
        kept = []
        for i in range(len(pens)):               # clip per colour, keeping the drawing order within it
            got, c = _clip([s for ci, s in out if ci == i], lw, lh)
            cut += c
            kept += [(i, s) for s in got]
        out = kept
    if rot == 90:        # clockwise: the layout's top edge goes to the card's right edge
        out = [(ci, [(area_w - y, x) for x, y in s]) for ci, s in out]
    elif rot == -90:     # anticlockwise: the layout's top edge goes to the card's left edge
        out = [(ci, [(y, area_h - x) for x, y in s]) for ci, s in out]
    paths = [(PALETTE[c], [s for ci, s in out if ci == i]) for i, c in enumerate(pens)]
    merged = {}                                   # the same pen twice in the list: one group
    for c, st in paths:
        merged.setdefault(c, []).extend(st)
    paths = [(c, st) for c, st in merged.items() if st]
    out = [s for _, s in out]
    xs = [x for s in out for x, _ in s]
    ys = [y for s in out for _, y in s]
    bbox = [min(xs), min(ys), max(xs), max(ys)] if xs else None
    warns = []
    if missing:
        warns.append("No pen strokes for: " + " ".join(sorted(missing)) + " (drawn as ?)")
    if shrunk:
        warns.append(f"Shrunk to {size:.2f} mm letters to fit")
    if overflow:
        warns.append(f"{overflow} line(s) run past the bottom" + (" and are cut off" if clip else "")
                     + ": shorten the text, make the letters smaller or tick 'fit' if that's not what you want")
    if clip and cut > 0.5:
        warns.append(f"Cut off at the edge of the printable area: {cut:.0f} mm of line outside it is not drawn")
    elif not clip and bbox and (bbox[0] < -0.01 or bbox[2] > area_w + 0.01 or bbox[1] < -0.01 or bbox[3] > area_h + 0.01):
        warns.append("Some strokes leave the box")
    length = sum(math.dist(a, b) for s in out for a, b in zip(s, s[1:]))
    return {"strokes": out, "paths": paths, "colours": [c for c, _ in paths], "size": size, "shrunk": shrunk, "lines": ln, "overflow": overflow, "bbox": bbox,
            "warnings": warns, "params": p, "length_mm": length, "area": [area_w, area_h]}


def to_svg(r):
    """One <g> per pen colour (svg_pen.py groups the lines by these stroke colours)."""
    w, h = r["area"]
    groups = r.get("paths") or [("#000000", r["strokes"])]
    gs = []
    for colour, strokes in groups:
        body = "\n".join('<polyline points="' + " ".join(f"{x:.2f},{y:.2f}" for x, y in s) + '"/>'
                         for s in strokes if len(s) > 1)
        gs.append(f'<g fill="none" stroke="{colour}" stroke-width="0.35" stroke-linecap="round" stroke-linejoin="round">\n'
                  f'{body}\n</g>\n')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}mm" height="{h:g}mm" viewBox="0 0 {w:g} {h:g}">\n'
            + "".join(gs) + '</svg>\n')


def pen_area():
    sys.path.insert(0, HERE)
    import pen_settings
    return pen_settings.load()["area"]


def safe_name(name):
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", (name or "").strip()).strip("_")[:60]
    if not name:
        raise ValueError("Give the letter a name")
    return name


def save(params, name, overwrite=False, folder=None):
    """Write art/<name>.svg, .letter.json and .design.json. Returns (svg file name, render result).
    folder: an existing folder below art/ for a new letter; one that exists already stays where it is."""
    name = safe_name(name)
    art = design_store.place(name, folder)
    A = pen_area()
    aw, ah = A["x1"] - A["x0"], A["y1"] - A["y0"]
    r = render(params, aw, ah)
    if not r["bbox"]:
        raise ValueError("Nothing to draw: the text is empty")
    svg = os.path.join(art, name + ".svg")
    if os.path.exists(svg) and not overwrite:
        lp = os.path.join(art, name + ".letter.json")
        raise FileExistsError(f"art/{name}.svg already exists" + ("" if os.path.exists(lp) else " (and isn't a letter)"))
    with open(svg, "w") as f:
        f.write(to_svg(r))
    with open(os.path.join(art, name + ".letter.json"), "w") as f:
        json.dump(dict(r["params"], _note="Handwritten letter: text and options (control panel Letter tab / gcode/letter.py). "
                       "The SVG next to it is made from this."), f, indent=2)
        f.write("\n")
    # svg_pen.py scales the lines' bounding box to fit the area, times 'size' %, centred, plus shift.
    # Choose size and shift so the result is 1 SVG unit = 1 mm at exactly the laid-out position.
    x0, y0, x1, y1 = r["bbox"]
    bw, bh = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
    size = 100 * max(bw / aw, bh / ah)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    multi = len(r["colours"]) > 1
    # one pen: as before (no pen changes). Several: one pen per colour, pause / swap between them; the
    # lines keep their written order within each pen (sort off)
    design = {"by_colour": multi, "sort": False, "margin": 0, "size": round(size, 4), "rotate": 0,
              "shift_x": round(A["x0"] + cx - (A["x0"] + A["x1"]) / 2, 4),
              "shift_y": round((A["y1"] - cy) - (A["y0"] + A["y1"]) / 2, 4),
              "drag": 0, "min_line": 0,   # text: never drag (would join i-dots), keep full stops
              "pens": {c: {"colour": c, "name": HEX_NAME.get(c, c)} for c in r["colours"]} if multi else {},
              "_note": "Written by the letter tool so the letter is drawn at its own size and place "
                       "(margin 0, size/shift worked out from the layout). Editing the letter rewrites this."}
    dp = os.path.join(art, name + ".design.json")
    try:   # keep what was chosen on the design page: print speed and, with several pens, Pens (swaps, slots, order)
        old = json.load(open(dp)) if os.path.exists(dp) else {}
    except ValueError:
        old = {}
    if old.get("speed") is not None:
        design["speed"] = old["speed"]
    if not multi:
        old = {}
    if old.get("order"):
        design["order"] = old["order"]
    if old.get("pen_mode") in ("manual", "auto"):
        design["pen_mode"] = old["pen_mode"]
    for c, pen in design["pens"].items():
        t = ((old.get("pens") or {}).get(c) or {}).get("tool")
        if t:
            pen["tool"] = t
    with open(os.path.join(art, name + ".design.json"), "w") as f:
        json.dump(design, f, indent=2)
        f.write("\n")
    return name + ".svg", r


def load_letter(svg_name):
    p = design_store.beside(svg_name, ".letter.json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p))
    d.pop("_note", None)
    return clean_params(d)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", nargs="?", help="the letter; \\n for a new line, >> at a line start = right-aligned")
    ap.add_argument("--list", action="store_true", help="list the fonts")
    ap.add_argument("--name", help="save as art/<name>.svg (+ .letter.json, .design.json)")
    ap.add_argument("--overwrite", action="store_true")
    for k, v in DEFAULTS.items():
        if k in ("text", "fit", "colours"):
            continue
        ap.add_argument("--" + k.replace("_", "-"), type=type(v) if not isinstance(v, (int, float)) else float, default=None)
    ap.add_argument("--no-fit", action="store_true")
    ap.add_argument("--colours", help="1-4 pens taken in turn per line, e.g. red,green (" + ", ".join(PALETTE) + ")")
    a = ap.parse_args()
    if a.list:
        for f in list_fonts():
            print(f"{f['id']:22} {f['label']:20} {f['desc']}{' (joined)' if f['joined'] else ''}")
        return
    p = {k: getattr(a, k) for k in DEFAULTS if k not in ("text", "fit") and getattr(a, k, None) is not None}
    if a.text:
        p["text"] = a.text.replace("\\n", "\n")
    p["fit"] = not a.no_fit
    if a.name:
        svg, r = save(p, a.name, a.overwrite)
        print(f"Saved art/{svg}: {r['lines']} lines, letters {r['size']:.2f} mm, {r['length_mm'] / 1000:.2f} m of pen line")
    else:
        A = pen_area()
        r = render(p, A["x1"] - A["x0"], A["y1"] - A["y0"])
        sys.stdout.write(to_svg(r))
    for w in r["warnings"]:
        print("warning:", w, file=sys.stderr)


if __name__ == "__main__":
    main()
