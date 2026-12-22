"""General pen settings, shared by svg_pen.py, outline_calibrate.py, pen_height_calibrate.py and the
control panel (server.py, Settings tab). Everything lives in ../data/calibration.json:

  "pen_offset": {"x", "y", "z"}   where the pen tip is: printer = fixture + offset.
                                  X = left/right, Y = front/back, Z = height. If missing, the pencil
                                  offset or else the measured brush offset is used.
  "pen_area":   {"x0","y0","x1","y1"}  fixture mm the pen may draw in (else the paint window).
  "pen":        {"down", "lift", "draw_speed", "travel_speed", "height_cal_offset"}
                  down               mm the tip is commanded BELOW the paper while drawing
                  lift               mm above the paper between strokes
                  draw_speed         mm/min while drawing
                  travel_speed       mm/min for moves with the pen up
                  height_cal_offset  mm above the paper for the pen-height calibration
                  min_line           mm: lines shorter than this (as drawn, after scaling) are skipped;
                                     0 = draw everything. A design can override it.
                  drag               mm: a gap to the next line up to this long is drawn with the pen
                                     down (no lift); 0 = always lift. A design can override it.
                  max_x/max_y/max_z  mm/s: the printer's top speed per axis (Marlin M203), sent by the control
                                     panel at the start of every job it starts: lower = quieter (10 Dec 2026).
                                     200 / 200 / 15 = the firmware's own limits. Not part of the G-code files.
  "printer":    {"speed_percent"}  NO LONGER USED (3 Dec 2026): the print speed % is a per-design setting
                                   ("speed" in art/<name>.design.json), written into the G-code as M220.

DRAWING SETUPS (21 Dec 2026, Roland: "add to the slicer settings that there are now two setups: one A4 drawing setup and
an A5 drawing setup. Allow the user to switch between them and set settings for them separately"):
  "setup":  "a5" | "a4"   the active one (Settings tab). Everything that calls load() gets the active setup.
  a5 = the A5 card on the base plate + card module: its settings are the top-level "pen_offset" / "pen_area" / "pen"
       above (unchanged, so all older files and scripts keep working).
  a4 = the 6 mm A4 acrylic plate in the two #25d holders: "setups": {"a4": {"pen_offset", "pen_area", "pen"}}, the
       same keys. Until saved, it starts from the A5 pen settings, the A5 offset raised by the paper height difference
       (A4 paper top z 17.1 vs the card's surface_z) and a default area on the A4 paper.
  The paper height is in the offset's Z (Z = pen tip above/below where a 0 offset puts it on the CARD surface), so
  the scripts keep using the card's surface_z and need no change. "card" = the paper of the setup (A4: the plate),
  "window" = A5: the paint window; A4: what the head can reach on the paper.
"""
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
CAL_PATH = os.path.join(DATA, "calibration.json")
FIX_PATH = os.path.join(DATA, "fixture_coordinates.json")
PEN_DEFAULTS = {"down": 1.0, "lift": 3.0, "draw_speed": 1200, "travel_speed": 4000, "height_cal_offset": 1.0,
                "drag": 0.2, "min_line": 0.1,
                "max_x": 200, "max_y": 200, "max_z": 15}   # mm/s: M203 at the start of every job (Settings)
PRINTER_DEFAULTS = {"speed_percent": 100}
SETUPS = {"a5": "A5 card (base plate + card module)", "a4": "A4 acrylic plate (2 \u00d7 #25d holders)"}
A4_PAPER = {"x0": -31.0, "y0": 2.5, "x1": 266.0, "y1": 212.5}   # fixture mm (holder y = fixture y + 0.5): the plate / paper
A4_SURFACE_Z = 17.1                                             # paper top on the acrylic plate (plate 11.0 + 6 + 0.1)
A4_AREA = {"x0": 15.0, "y0": 14.5, "x1": 234.0, "y1": 200.5}    # default: inside the head's reach, 12 mm off the magnet edges
# The printer's soft limits (printer mm), exactly as in the firmware on it: firmware/TH3DUF_R2_U1.R2.B3_ender5_knobresume.zip
# (also the xmin-25 build), Configuration.h: HOME_ADJUST with X_HOME_ADJUST_LOCATION -25 / Y_HOME_ADJUST_LOCATION 0, which
# Configuration_backend.h (ENDER5) turns into X_MIN_POS / Y_MIN_POS; X_MAX_POS / Y_MAX_POS = X_BED_SIZE / Y_BED_SIZE = 220.
# The one place the pen scripts (svg_pen, outline_calibrate, pen_height_calibrate) and the control panel take them from.
X_MIN, X_MAX, Y_MIN, Y_MAX = -25.0, 220.0, 0.0, 220.0


def active(cal=None):
    cal = cal if cal is not None else json.load(open(CAL_PATH))
    s = cal.get("setup") or "a5"
    return s if s in SETUPS else "a5"


def load(setup=None):
    """The settings of a drawing setup (default: the active one)."""
    cal = json.load(open(CAL_PATH))
    fix = json.load(open(FIX_PATH))
    name = setup if setup in SETUPS else active(cal)
    if cal.get("pen_offset"):
        off, src = cal["pen_offset"], "pen_offset"
    elif cal.get("pencil_offset"):
        off, src = cal["pencil_offset"], "pencil_offset"
    else:
        off, src = cal["offset"], "brush offset"
    pen = dict(PEN_DEFAULTS)
    pen.update({k: v for k, v in (cal.get("pen") or {}).items() if k in PEN_DEFAULTS})
    area, area_src = cal.get("pen_area") or fix["paint_window"], "pen_area" if cal.get("pen_area") else "paint window"
    card, window = fix["card_area"], fix["paint_window"]
    off = {k: float(off[k]) for k in "xyz"}
    if name == "a4":
        blk = (cal.get("setups") or {}).get("a4") or {}
        if blk.get("pen_offset"):
            off, src = {k: float(blk["pen_offset"][k]) for k in "xyz"}, "pen_offset"
        else:
            off = dict(off, z=round(off["z"] + A4_SURFACE_Z - fix["card_area"]["surface_z"], 3))
            src = "A5 pen offset, Z raised %.1f mm for the A4 paper (not saved yet)" % (A4_SURFACE_Z - fix["card_area"]["surface_z"])
        pen.update({k: v for k, v in (blk.get("pen") or {}).items() if k in PEN_DEFAULTS})
        area, area_src = (blk["pen_area"], "pen_area") if blk.get("pen_area") else (A4_AREA, "A4 default")
        card = dict(A4_PAPER, surface_z=A4_SURFACE_Z)
        window = {"x0": max(card["x0"], X_MIN - off["x"]), "x1": min(card["x1"], X_MAX - off["x"]),
                  "y0": max(card["y0"], Y_MIN - off["y"]), "y1": min(card["y1"], Y_MAX - off["y"])}
    pen["draw_speed"], pen["travel_speed"] = int(round(pen["draw_speed"])), int(round(pen["travel_speed"]))
    printer = dict(PRINTER_DEFAULTS)
    printer.update({k: v for k, v in (cal.get("printer") or {}).items() if k in PRINTER_DEFAULTS})
    return {"setup": name, "setup_label": SETUPS[name], "setups": SETUPS, "active_setup": active(cal),
            "offset": off, "offset_source": src,
            "brush_offset": cal["offset"], "area": {k: float(area[k]) for k in ("x0", "y0", "x1", "y1")},
            "area_source": area_src, "pen": pen, "printer": printer,
            "card": card, "window": window, "card_z": fix["card_area"]["surface_z"]}


def set_active(name):
    if name not in SETUPS:
        raise ValueError("unknown setup %r" % name)
    cal = json.load(open(CAL_PATH))
    cal["setup"] = name
    _write(cal)


def _write(cal):
    tmp = CAL_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(cal, f, indent=2)
        f.write("\n")
    os.replace(tmp, CAL_PATH)


def save(offset=None, area=None, pen=None, printer=None, setup=None):
    """Write the given parts into calibration.json for a drawing setup (default: the active one), keeping
    everything else (and the notes)."""
    cal = json.load(open(CAL_PATH))
    name = setup if setup in SETUPS else active(cal)
    root = cal
    if name != "a5":
        cal = root.setdefault("setups", {}).setdefault(name, {"_note": SETUPS[name] + ": its own settings (control panel Settings tab)."})
    if offset is not None:
        cal["pen_offset"] = {"x": offset["x"], "y": offset["y"], "z": offset["z"],
                             "_note": "Pen tip: printer = fixture + offset. Set in the control panel's Settings tab."}
    if area is not None:
        note = (cal.get("pen_area") or {}).get("_note")
        cal["pen_area"] = {k: area[k] for k in ("x0", "y0", "x1", "y1")}
        if note:
            cal["pen_area"]["_note"] = note
    if pen is not None:
        cal["pen"] = {k: pen[k] for k in PEN_DEFAULTS}
    if printer is not None:
        root["printer"] = {k: printer[k] for k in PRINTER_DEFAULTS}
    _write(root)


def fingerprint(s=None):
    """Short code for the settings that end up IN the G-code (offset, area, depth, lift, speeds; not the
    print speed %, which is applied when a job starts). svg_pen.py writes it into the file header so
    the control panel can tell whether a file was made with the current settings."""
    import hashlib
    s = s or load()
    key = {"offset": s["offset"], "area": s["area"],
           "pen": {k: float(s["pen"][k]) for k in ("down", "lift", "draw_speed", "travel_speed")}}
    for k in ("drag", "min_line"):            # only in the code when used, so old files stay "current"
        if float(s["pen"].get(k) or 0):
            key[k] = float(s["pen"][k])
    if s.get("setup", "a5") != "a5":          # A5 files made before the setups existed stay "current"
        key["setup"] = s["setup"]
    return hashlib.sha1(json.dumps(key, sort_keys=True).encode()).hexdigest()[:10]
