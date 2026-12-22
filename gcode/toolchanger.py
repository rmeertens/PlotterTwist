#!/usr/bin/env python3
"""Automatic tool changer: swap spring pens (#19c / #19d) parked in a tool station on the front top extrusion
(#20d 1 port, #22 3 ports, #22b / #22c 4 ports; see TOOL_POSITIONS.md and the README, "Tool station row"). Used by svg_pen.py (a design
set to "Auto swap pens" picks each pen from its slot in the station) and by the control panel's Tools tab (pick up / park one tool, test job).

Settings: ../data/toolchanger.json (edited in the Tools tab)
  station      "1" / "3" / "4" / "4w" / "4w+" / "4w-" / "4w-s" / "4v6": which station is on the printer (only used for the default port positions)
  ports        one per port, port 1 first: {"x", "dir", "colour", "name", "dx", "dy", "dz"}
                 x        head (nozzle) X with the tool parked in the port (head docked at Y y_dock)
                 dir      +1: the window is left of x, the tool slides RIGHT into the port; -1: slides LEFT
                 colour   the pen in that tool (#rrggbb), "" = no tool in this port. With name: what a
                          design's "Auto" pens are matched on (same colour, else same name)
                 name     e.g. "Stabilo red"
                 dx/dy/dz mm this tool's pen tip sits off the normal pen offset (Settings): +X right,
                          +Y towards the back, +Z = pen tip higher (draws less deep)
  x_min/x_max  how far the head really gets along X (default 0 / 220). The 4-port station v5 (#22c) needs
               -5.5 / 225.5: tool moves that go outside 0-220 switch the soft endstops off (M211 S0) and back on
               (M211 S1) around themselves. Check first that the head gets there (README, "4 ports v5").
  y_clear      head Y for moving along X: a carried tool's hook clears the parked tools (README: 46)
  y_dock       head Y with the tool in the port, where the magnets snap on (README: 0)
  y_slow       head Y where the slow part of the approach starts, and how far the head first backs off
               slowly (the lips hold the hook, the magnets let go) (README: 13 or more)
  slide        mm between the window and the port along X (README: 22)
  safe_z       bed Z (absolute) during every tool move: the lower pocket hangs below the head, so the bed
               must be well down
  approach_f   mm/min from y_slow to y_dock (docking / putting the hook through the window)
  slide_f      mm/min along X at the station, and backing off to y_slow
  dwell_ms     wait after the magnets snap on / the tool reaches the end stop
  home_before_park / home_before_pick / home_after_pick   (default all true) re-home X/Y (G28 X Y, never Z:
               a pen on the head would hit the bed) with the bed down at safe_z, so a skipped step never
               misses the station: before putting a tool away, before picking one up, and after picking one up

Every tool move block saves the panel's speed override (M220 B), runs at 100 % (M220 S100) and restores it
(M220 R, Marlin 2), so a 500 % print speed never rams a tool into the station. Moves along the station are
written with their real speeds; travel to and from it uses the pen travel speed.

Convention: a job that uses the tool changer starts and ends with an EMPTY head (all tools in the station),
so it can home with the head empty and needs no "attach the pen" pause.

Go to entrance (control panel, Tools tab): entrance(cfg, i) takes the head to a port's entrance, just in front of the
window (Y docked + slow), and leaves it there, to check by eye that the hooks line up with the window.

Test job (control panel, Tools tab):
    python3 toolchanger.py test [--ports 1,2] [--cycles 3] [--random] [--pause] [--mark] [--speed 50] [--both | --no-home]
--random: instead of port by port, every pick-up is a random one of the listed ports (never the same one twice
in a row), cycles x ports pick-ups in total; the order is printed and written into the file header.
writes toolchange_test.gcode (and toolchange_test_nohome.gcode).
"""
import argparse
import copy
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "data", "toolchanger.json")
BED = 220.0
Z_F = 600

# port positions of the stations (head X with the tool parked; dir = slide direction into the port).
# All positions are documented in ../TOOL_POSITIONS.md and ../data/tool_positions.json (keep them in step).
PRESETS = {
    "1": {"label": "1 port (#20d)", "ports": [(47, 1)]},
    "3": {"label": "3 ports (#22)", "ports": [(47, 1), (121, 1), (195, 1)]},
    "4": {"label": "4 ports, alternating (#22b, old)", "ports": [(24, 1), (74, -1), (146, 1), (196, -1)]},
    "4w": {"label": "4 ports v5, two halves (#22c)", "ports": [(16.5, 1), (74, -1), (146, 1), (203.5, -1)]},
    # 28 Nov: same station, each tool goes 4 mm further into its port (set slide 26 so the entrances stay where they are)
    "4w+": {"label": "4 ports v5, 4 mm further in (#22c, slide 26)", "ports": [(20.5, 1), (70.0, -1), (150.0, 1), (199.5, -1)]},
    # 28 Nov: the head can't get past X 220 (home switch), so #22c's port 4 entrance (225.5) was out of reach: the station
    # is bolted 5.5 mm further left, port 4's entrance at X 220 exactly, port 1's at -11 (the X axis has room left of 0)
    "4w-": {"label": "4 ports v5 bolted 5.5 mm left (#22c, entrance 4 at X 220)", "ports": [(11.0, 1), (68.5, -1), (140.5, 1), (198.0, -1)]},
    # 2 Dec: Roland moved the left half (ports 1 + 2) a further 7.75 mm left; the right half (ports 3 + 4) stayed, so
    # port 4's entrance is still at X 220 and the halves are 7.75 mm apart. Port 1's entrance is now at X -18.75
    "4w-s": {"label": "4 ports v5, halves 7.75 mm apart (#22c, left half further left)", "ports": [(3.25, 1), (60.75, -1), (140.5, 1), (198.0, -1)]},
    "4v6": {"label": "4 ports v6, entrances inside (#22d)", "ports": [(5.25, -1), (81.25, 1), (138.75, -1), (214.75, 1)]},
}
DEFAULTS = {"station": "4", "y_clear": 46.0, "y_dock": 0.0, "y_slow": 13.0, "slide": 22.0,
            "safe_z": 50.0, "approach_f": 600, "slide_f": 900, "dwell_ms": 300, "x_min": 0.0, "x_max": 220.0,
            "home_before_park": True, "home_before_pick": True, "home_after_pick": True}
HOMES = ("home_before_park", "home_before_pick", "home_after_pick")
NAMED = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000", "blue": "#0000ff",
         "yellow": "#ffff00", "orange": "#ffa500", "purple": "#800080", "pink": "#ffc0cb", "brown": "#a52a2a",
         "grey": "#808080", "gray": "#808080", "gold": "#ffd700", "silver": "#c0c0c0", "navy": "#000080",
         "darkgreen": "#006400", "darkred": "#8b0000", "magenta": "#ff00ff", "cyan": "#00ffff"}
COLOUR_RE = re.compile(r"^#[0-9a-f]{6}$")


def port(x, d):
    return {"x": float(x), "dir": int(d), "colour": "", "name": "", "dx": 0.0, "dy": 0.0, "dz": 0.0}


def preset_ports(station):
    return [port(x, d) for x, d in PRESETS[station]["ports"]]


def load():
    cfg = copy.deepcopy(DEFAULTS)
    if os.path.exists(PATH):
        cfg.update({k: v for k, v in json.load(open(PATH)).items() if not k.startswith("_") and k != "enabled"})
    if not cfg.get("ports"):
        cfg["ports"] = preset_ports(cfg["station"] if cfg["station"] in PRESETS else "4")
    for p in cfg["ports"]:
        for k, v in port(0, 1).items():
            p.setdefault(k, v)
    return cfg


class Bad(ValueError):
    pass


def _num(v, lo, hi, name):
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise Bad(f"{name}: not a number")
    if not lo <= x <= hi:
        raise Bad(f"{name} must be between {lo:g} and {hi:g}")
    return x


def norm(c):
    """'#F00', 'red', '#ff0000' -> '#ff0000'; '' for nothing / unknown."""
    c = str(c or "").strip().lower()
    c = NAMED.get(c, c)
    if re.match(r"^#[0-9a-f]{3}$", c):
        c = "#" + "".join(ch * 2 for ch in c[1:])
    return c if COLOUR_RE.match(c) else ""


def validate(body):
    """Clean a settings dict from the control panel; raises Bad with a readable message."""
    st = str(body.get("station", "4"))
    if st not in PRESETS:
        raise Bad("Unknown station")
    cfg = {"station": st,
           "y_clear": _num(body.get("y_clear"), 10, BED, "Y to move along the station"),
           "y_dock": _num(body.get("y_dock"), 0, 60, "Y docked"),
           "y_slow": _num(body.get("y_slow"), 3, 60, "Slow approach"),
           "slide": _num(body.get("slide"), 5, 60, "Slide"),
           "safe_z": _num(body.get("safe_z"), 15, 200, "Bed Z during tool moves"),
           "approach_f": round(_num(body.get("approach_f"), 60, 6000, "Docking speed")),
           "slide_f": round(_num(body.get("slide_f"), 60, 6000, "Slide speed")),
           "dwell_ms": round(_num(body.get("dwell_ms", 300), 0, 5000, "Wait"))}
    cfg.update({k: bool(body.get(k, True)) for k in HOMES})
    # 28 Nov: Roland's X axis physically travels ~30 mm more than the firmware's 0..220, so allow up to 35 mm either side
    cfg["x_min"] = _num(body.get("x_min", 0), -35, 0, "Head reaches X from")
    cfg["x_max"] = _num(body.get("x_max", BED), BED, BED + 35, "Head reaches X up to")
    lo, hi = cfg["x_min"], cfg["x_max"]
    if cfg["y_dock"] + cfg["y_slow"] > cfg["y_clear"]:
        raise Bad("Y docked + slow approach must not be more than the Y for moving along the station")
    ports = body.get("ports") or []
    if not 1 <= len(ports) <= 6:
        raise Bad("1 to 6 ports")
    cfg["ports"] = []
    for i, p in enumerate(ports, 1):
        d = int(p.get("dir", 1))
        if d not in (1, -1):
            raise Bad(f"Port {i}: slide direction must be +1 or -1")
        x = _num(p.get("x"), lo, hi, f"Port {i} X")
        win = x - d * cfg["slide"]
        if not lo <= win <= hi:
            raise Bad(f"Port {i}: its window would be at X {win:g}, outside the X {lo:g} to {hi:g} the head reaches"
                      " (set “head reaches X” under Moves if your printer gets further)")
        col = norm(p.get("colour"))
        if p.get("colour") and not col:
            raise Bad(f"Port {i}: pen colour must be #rrggbb")
        name = re.sub(r"[\x00-\x1f;@\[\]]", "", str(p.get("name", "")))[:40].strip()
        cfg["ports"].append({"x": x, "dir": d, "colour": col, "name": name,
                             "dx": _num(p.get("dx", 0), -10, 10, f"Port {i} dX"),
                             "dy": _num(p.get("dy", 0), -10, 10, f"Port {i} dY"),
                             "dz": _num(p.get("dz", 0), -10, 10, f"Port {i} dZ")})
    xs = sorted(p["x"] for p in cfg["ports"])
    for a, b in zip(xs, xs[1:]):
        if b - a < 48:
            raise Bad(f"Ports at X {a:g} and {b:g} are closer than one tool (48 mm)")
    return cfg


def save(body):
    cfg = validate(body)
    tmp = PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(dict(cfg, _note="Tool changer settings, see gcode/toolchanger.py. Set in the control panel's Tools tab."),
                  f, indent=2)
        f.write("\n")
    os.replace(tmp, PATH)
    return cfg


def fingerprint(cfg=None):
    cfg = cfg or load()
    return hashlib.sha1(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:8]


def label(cfg, i):
    p = cfg["ports"][i]
    return f"slot {i + 1}" + (f" ({p['name'] or p['colour']})" if p["colour"] else "")


def find(cfg, colour, name=""):
    """Port index holding a pen of this colour (else of this name), or None."""
    c, n = norm(colour), str(name or "").strip().lower()
    for i, p in enumerate(cfg["ports"]):
        if c and p["colour"] and p["colour"] == c:
            return i
    for i, p in enumerate(cfg["ports"]):
        if n and p["colour"] and p["name"].strip().lower() == n:
            return i
    return None


def resolve(cfg, choice, colour, name=""):
    """A design's tool choice for a pen -> port index, or None for a manual pen change.
    choice: "auto" (match colour / name), "manual", or a port number "1".."6"."""
    choice = str(choice or "auto")
    if choice == "manual":
        return None
    if choice == "auto":
        return find(cfg, colour, name)
    if not choice.isdigit() or not 1 <= int(choice) <= len(cfg["ports"]):
        raise Bad(f"Slot {choice}: the station has {len(cfg['ports'])} slot(s)")
    if not cfg["ports"][int(choice) - 1]["colour"]:
        raise Bad(f"Slot {choice} has no pen: fill it in on the Tools tab")
    return int(choice) - 1


def _outside(*xs):
    return any(not 0 <= x <= BED for x in xs)


def _start(cfg, what, outside=False):
    return [f"; >>> TOOL {what}", "M400", "M220 B ; save the speed override", "M220 S100 ; tool moves at their real speed",
            "G90"] + (["M211 S0 ; soft endstops off: this slot's moves go outside X 0-220"] if outside else
                      ["M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)"])


def _end(outside=False, end_x=None, travel_f=4000):
    back = ([f"G0 X{min(max(end_x, 0), BED):.2f} F{travel_f} ; back inside X 0-{BED:g} (still clear of the station)"]
            if outside and end_x is not None and _outside(end_x) else [])
    return back + ["M400"] + (["M211 S1 ; soft endstops back on"] if outside else []) + [
        "M220 R ; restore the speed override", "; <<< TOOL"]


def _f(v, speed):
    return max(30, round(v * speed))


def park(cfg, i, travel_f=4000, speed=1.0):
    """G-code lines: put the tool on the head into port i (0-based). Ends empty-handed at y_clear."""
    p = cfg["ports"][i]
    x, win = p["x"], p["x"] - p["dir"] * cfg["slide"]
    yd, ys, yc = cfg["y_dock"], cfg["y_dock"] + cfg["y_slow"], cfg["y_clear"]
    side = "right" if p["dir"] > 0 else "left"
    out = _outside(x, win)
    return _start(cfg, f"park {i + 1}: put the tool back in {label(cfg, i)}", out) + [
        f"G1 Z{cfg['safe_z']:.2f} F{Z_F} ; bed well down",
    ] + ([f"G28 X Y ; re-home X/Y before parking (bed down, Z untouched)"] if cfg.get("home_before_park", True) else []) + [
        f"G0 Y{yc:.2f} F{travel_f} ; in front of the station, hook clear of the parked tools",
        f"G0 X{win:.2f} F{travel_f} ; opposite port {i + 1}'s window",
        f"G1 Y{ys:.2f} F{travel_f}",
        f"G1 Y{yd:.2f} F{_f(cfg['approach_f'], speed)} ; hook through the window",
        f"G1 X{x:.2f} F{_f(cfg['slide_f'], speed)} ; slide {side} {cfg['slide']:g} mm to the end stop",
        "M400", f"G4 P{cfg['dwell_ms']}",
        f"G1 Y{ys:.2f} F{_f(cfg['slide_f'], speed)} ; back off: the lips hold the hook, the magnets let go",
        f"G0 Y{yc:.2f} F{travel_f}",
    ] + _end(out, x, travel_f)


def entrance(cfg, i, travel_f=4000):
    """G-code lines: take the head (with or without a tool) to port i's entrance and stop there, just in front of the
    window (Y docked + slow approach: the hooks are about 3 mm behind the station), so you can see whether the hooks
    line up with the window. Nothing goes into the station; the head stays there until the next move."""
    p = cfg["ports"][i]
    win = p["x"] - p["dir"] * cfg["slide"]
    ys, yc = cfg["y_dock"] + cfg["y_slow"], cfg["y_clear"]
    out = _outside(win)
    lines = _start(cfg, f"entrance {i + 1}: go to the entrance of {label(cfg, i)} and wait", out) + [
        f"G1 Z{cfg['safe_z']:.2f} F{Z_F} ; bed well down",
        f"G0 Y{yc:.2f} F{travel_f} ; in front of the station, a carried hook clears the parked tools",
        f"G0 X{win:.2f} F{travel_f} ; opposite port {i + 1}'s window (entrance)",
        f"G1 Y{ys:.2f} F{_f(cfg['approach_f'], 1.0)} ; stop just in front of the window and wait here",
        "M400"]
    # outside X 0-220 the soft endstops stay OFF while the head waits there: with them on, Marlin would pull X back
    # inside on the next move (e.g. a Y jog into the window) and drag the hooks sideways. Every following tool move
    # (pick up / park / entrance) sets them again at its start.
    return lines + (["; soft endstops stay off while the head waits outside X 0-220"] if out else []) + [
        "M220 R ; restore the speed override", "; <<< TOOL"]


def pick(cfg, i, travel_f=4000, speed=1.0):
    """G-code lines: pick up the tool in port i (0-based) with an empty head. Ends at y_clear."""
    p = cfg["ports"][i]
    x, win = p["x"], p["x"] - p["dir"] * cfg["slide"]
    yd, ys, yc = cfg["y_dock"], cfg["y_dock"] + cfg["y_slow"], cfg["y_clear"]
    side = "left" if p["dir"] > 0 else "right"
    out = _outside(x, win)
    return _start(cfg, f"pick {i + 1}: pick up the tool in {label(cfg, i)}", out) + [
        f"G1 Z{cfg['safe_z']:.2f} F{Z_F} ; bed well down",
    ] + ([f"G28 X Y ; re-home X/Y before picking up (head empty, Z untouched)"] if cfg.get("home_before_pick", True) else []) + [
        f"G0 Y{yc:.2f} F{travel_f} ; in front of the station",
        f"G0 X{x:.2f} F{travel_f} ; opposite port {i + 1}",
        f"G1 Y{ys:.2f} F{travel_f}",
        f"G1 Y{yd:.2f} F{_f(cfg['approach_f'], speed)} ; onto the tool: the magnets snap on, the cones seat",
        "M400", f"G4 P{cfg['dwell_ms']}",
        f"G1 X{win:.2f} F{_f(cfg['slide_f'], speed)} ; slide {side} {cfg['slide']:g} mm out of the port",
        f"G1 Y{ys:.2f} F{_f(cfg['slide_f'], speed)} ; back out of the window",
        f"G0 Y{yc:.2f} F{travel_f}",
    ] + ([f"G28 X Y ; re-home X/Y with the new tool on (bed down, Z untouched)", f"G0 Y{yc:.2f} F{travel_f}"] if cfg.get("home_after_pick", True) else []) + [
    ] + _end(out, None if cfg.get("home_after_pick", True) else win, travel_f)   # after homing it is inside already


def random_order(ports, n, seed=None):
    """n port indices from `ports`, picked at random, never the same one twice in a row (with 2+ ports)."""
    import random
    rnd, order = random.Random(seed), []
    for _ in range(n):
        order.append(rnd.choice([i for i in ports if len(ports) < 2 or not order or i != order[-1]]))
    return order


def test_job(cfg, ports, cycles=1, pause=False, mark=False, speed=1.0, no_home=False, order=None):
    """A job that picks up and parks each listed port (0-based) `cycles` times (or the ports in `order`), optionally pausing after
    every pick-up / park so you can look, and drawing a small square + port-number ticks on the card with
    each tool picked up (checks the tool's pen offset and that the pen really works)."""
    sys.path.insert(0, HERE)
    import pen_settings
    ps = pen_settings.load()
    travel, draw_f = ps["pen"]["travel_speed"], ps["pen"]["draw_speed"]
    o, a, card_z = ps["offset"], ps["area"], ps["card_z"]
    names = ", ".join(str(i + 1) for i in ports)
    how = (f"random order of {len(order)} pick-ups: {', '.join(str(i + 1) for i in order)}" if order
           else f"{cycles} time(s) each")
    order = order or [i for i in ports for _ in range(cycles)]
    g = [f"; TOOL CHANGE TEST: port(s) {names}, {how}"
         f"{', pause after every move' if pause else ''}{', test mark with each tool' if mark else ''}"
         f", station moves at {speed * 100:g} % of their speed",
         f"; settings tools {fingerprint(cfg)}",
         "; AUTOMATIC TOOL CHANGES: the head must be EMPTY (all tools in the station) when this starts"]
    if no_home:
        g += ["; NO HOMING: only for a printer that is already homed", "G21", "G90",
              f"G1 Z{cfg['safe_z']:.2f} F{Z_F} ; bed well down first", "G28 X Y ; re-home X/Y (head empty)"]
    else:
        g += ["M104 S0", "M140 S0", "M107", "G21", "G90", "G28 ; home with the head EMPTY",
              f"G1 Z{cfg['safe_z']:.2f} F{Z_F}"]
    n = len(ports)
    total, seen = {i: order.count(i) for i in ports}, {}
    for step, i in enumerate(order, 1):
        p, k = cfg["ports"][i], ports.index(i)
        r = seen.get(i, 0)
        seen[i], cyc = r + 1, total[i]
        g.append(f"; ===== TEST {step}/{len(order)}: {label(cfg, i)}, pick-up {r + 1} of {cyc} =====")
        g += pick(cfg, i, travel, speed)
        if pause:
            g += ["M400", f"M117 Tool {i + 1} on? Resume", f"@pause ; tool {i + 1} should be on the head now: check, then Resume"]
        if mark:
            fx = a["x0"] + (k + 0.5) * (a["x1"] - a["x0"]) / n
            fy = (a["y0"] + a["y1"]) / 2 + (r - (cyc - 1) / 2) * 14
            fy = min(max(fy, a["y0"] + 6), a["y1"] - 6)
            zd = card_z - ps["pen"]["down"] + o["z"] + p["dz"]
            zu = card_z + ps["pen"]["lift"] + o["z"] + p["dz"]

            def P(x, y):
                px, py = x + o["x"] + p["dx"], y + o["y"] + p["dy"]
                if not (0 <= px <= BED and 0 <= py <= BED):
                    raise Bad(f"Test mark out of reach at printer X{px:.1f} Y{py:.1f}")
                return f"X{px:.2f} Y{py:.2f}"
            sq = [(fx - 5, fy - 5), (fx + 5, fy - 5), (fx + 5, fy + 5), (fx - 5, fy + 5), (fx - 5, fy - 5)]
            g += [f"; test mark: 10 mm square + {i + 1} tick(s)", f"G0 {P(*sq[0])} F{travel}",
                  f"G1 Z{zu + 20:.2f} F{Z_F}", f"G1 Z{zu:.2f} F{Z_F}", f"G1 Z{zd:.2f} F{Z_F}"]
            g += [f"G1 {P(*q)} F{draw_f}" for q in sq[1:]]
            for t in range(i + 1):
                tx = fx - (i * 1.5) / 2 + t * 1.5
                g += [f"G1 Z{zu:.2f} F{Z_F}", f"G0 {P(tx, fy - 3)} F{travel}", f"G1 Z{zd:.2f} F{Z_F}",
                      f"G1 {P(tx, fy + 3)} F{draw_f}"]
            g += [f"G1 Z{zu:.2f} F{Z_F}"]
        g += park(cfg, i, travel, speed)
        if pause:
            g += ["M400", f"M117 Tool {i + 1} parked? Resume", f"@pause ; tool {i + 1} should be in its port and the head empty: check, then Resume"]
    g += [f"G1 Z{cfg['safe_z']:.2f} F{Z_F}", f"G0 X{BED:.2f} Y{BED:.2f} F{travel} ; park top-right", "M400",
          "M84 X Y ; X/Y motors off (Z stays on)", "M117 Tool test done"]
    return g


def main():
    ap = argparse.ArgumentParser(description="tool changer test job")
    ap.add_argument("cmd", choices=["test"])
    ap.add_argument("--ports", default="", help="comma-separated port numbers (default: every port with a pen)")
    ap.add_argument("--cycles", type=int, default=1)
    ap.add_argument("--random", action="store_true", help="pick the ports in a random order (cycles x ports pick-ups)")
    ap.add_argument("--seed", type=int, default=None, help="with --random: repeat the same order")
    ap.add_argument("--pause", action="store_true")
    ap.add_argument("--mark", action="store_true")
    ap.add_argument("--speed", type=float, default=100, help="%% of the station move speeds")
    ap.add_argument("--no-home", action="store_true")
    ap.add_argument("--both", action="store_true")
    a = ap.parse_args()
    cfg = load()
    try:
        if a.ports:
            ports = [int(s) - 1 for s in a.ports.split(",") if s.strip()]
        else:
            ports = [i for i, p in enumerate(cfg["ports"]) if p["colour"]] or list(range(len(cfg["ports"])))
        if not ports or any(not 0 <= i < len(cfg["ports"]) for i in ports):
            raise Bad(f"Ports must be between 1 and {len(cfg['ports'])}")
        if not 1 <= a.cycles <= 20:
            raise Bad("Cycles: 1 to 20")
        if not 10 <= a.speed <= 200:
            raise Bad("Speed: 10 to 200 %")
        order = None
        if a.random:
            if len(ports) < 2:
                raise Bad("Random tools needs at least 2 ports ticked")
            order = random_order(ports, a.cycles * len(ports), a.seed)   # the same order in both files
            print("random order:", " → ".join(str(i + 1) for i in order))
        for nh in ([False, True] if a.both else [a.no_home]):
            g = test_job(cfg, ports, a.cycles, a.pause, a.mark, a.speed / 100, nh, order)
            out = "toolchange_test_nohome.gcode" if nh else "toolchange_test.gcode"
            open(os.path.join(HERE, out), "w").write("\n".join(g) + "\n")
            print(f"wrote {out}: port(s) {', '.join(str(i + 1) for i in ports)}, "
                  + (f"{len(order)} pick-ups in random order" if order else f"{a.cycles} pick-up(s) each"))
    except Bad as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
