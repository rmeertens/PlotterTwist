#!/usr/bin/env python3
"""Control panel for the painting rig: a small web server you open in your browser.

    python3 server.py                 then open http://localhost:8765
    python3 server.py --port 9000     other port
    python3 server.py --host 0.0.0.0  reachable from other devices on your network (e.g. your phone).
                                      There is NO password: only do this on a network you trust.

Two tabs:
  Control   * Printer: live status, webcam snapshot, Home all / Home X-Y, Z jog, park, motors off,
              Pause / Resume / Cancel, pen-height calibration (gcode/pen_height_calibrate.py).
            * Designs: every SVG in art/ and its folders (gcode/design_store.py) with its preview; generate pen G-code (gcode/svg_pen.py, with a
              progress bar) and start it with or without homing; upload a new SVG.
  Design    (click a design) its own page: size, rotation, position, margin, line order, a pen per
            colour (colour + name), with a live placement preview; saved as art/<name>.design.json
            and used by svg_pen.py. Also the plan read from the G-code: homing, pauses, pens and
            tool changes in order, with the drawing coloured per pen.
            * Outline calibration (gcode/outline_calibrate.py): dashed rectangles around the
              printable area, using the settings.
            * All jobs: every .gcode file in gcode/.
  Letter    (New letter… / Edit letter) write a hand-written letter: text, a single-stroke handwriting
            font from fonts/, size, spacing, alignment and a natural 'wobble', with a live preview on the
            card; saved as a design (art/<name>.svg + .letter.json + .design.json, see gcode/letter.py)
            that is generated and drawn like any other.
  Christmas card  (🎄 tab, or New Christmas card…) compose a card from pen drawings (tree, star, snowman)
            and greeting text: drag them into place on the card preview, choose their options and pen
            colours; saved as a design (art/<name>.svg + .card.json + .design.json, see gcode/xmas_card.py).
            The Designs list has a 🎄 filter for the cards.
  Brush tree (🖌 tab) the brush-painted fir lying on its side (gcode/tree_brush.py): shape, strokes, brush
            pressure and motion settings with a live preview (simulated brush width) and an estimate of
            strokes, paint and time; saved in data/tree_brush.json, generated as gcode/tree_brush.gcode.
  Tools     (🔧 tab) the automatic tool changer (gcode/toolchanger.py, data/toolchanger.json): which station is
            on the printer, where its ports are, which pen is in which port (colour + name, used by the designs'
            "Auto" tool choice) and each tool's pen-tip offset; a top view of the station. Testing: Pick up / Park / Go to entrance
            buttons per port that send the moves straight to the printer, and a test job (pick up and park the
            chosen ports N times, optionally pausing after every move and drawing a test mark with each tool,
            with the station moves slowed down).
            On the design page, Pens: All one pen / Manually swap pens (pause at every change) / Auto swap pens
            (each colour gets a station slot, matched on colour, else name; the printer swaps the pens itself).
  Queue     (📋 tab) jobs to draw one after the other (data/queue.json; "+ Queue" on a design or job). A watcher
            starts the next one when the printer is free; each next job starts paused (LCD "Paused: click=resume"):
            put the next card in and click the printer's knob. A cancel or printer error stops the queue.
  Settings  General pen/printer settings, stored in data/calibration.json (see gcode/pen_settings.py)
            and used by all the pen scripts: pen tool offset (left/right X, front/back Y, height Z),
            printable area, pen-down depth, lift, speeds and the pen-height calibration offset. The print
            speed % is set per design (design page), written into its G-code as M220.
            Two DRAWING SETUPS (21 Dec 2026), each with its own offset, area and pen settings: "A5 card"
            (base plate + card module) and "A4 acrylic plate" (2 x #25d holders). The picker at the top of the
            tab shows either one; "Use this setup for drawing" makes it the active one, which every job is
            generated with (pen_settings.load()). G-code made for the other setup is marked out of date.
Everything the page does goes through the HTTP API (GET /api, docs/API.md); mcp_server.py offers it to Claude (MCP).
Only standard-library Python; OctoPrint address and key come from .secrets.env, as for octo.py.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(ROOT, "art")
GC = os.path.join(ROOT, "gcode")
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, GC)
import octo  # noqa: E402  (OctoPrint URL/key handling and upload, shared with the command line)
import pen_settings  # noqa: E402  (the general settings, shared with the G-code scripts)
import design_store  # noqa: E402  (designs in art/ and its folders)
import letter  # noqa: E402  (hand-written letters in single-stroke fonts: the Letter tab)
import xmas_card  # noqa: E402  (Christmas cards: tree / star / snowman drawings + greeting)
import tree_brush  # noqa: E402  (the brush-painted fir: the Brush tree tab)
import toolchanger  # noqa: E402  (automatic tool changes from the tool station: the Tools tab)

SEND_LOCK = threading.Lock()
IDLE = ("Operational",)
BED = 220.0
CORNER_INSET = 5.0  # same as pen_height_calibrate.py


class Fail(Exception):
    pass


def octo_call(fn, *a, **k):
    """octo.py exits on errors (it's a CLI); turn that into an exception the server can report."""
    try:
        return fn(*a, **k)
    except SystemExit as e:
        raise Fail(str(e) or "OctoPrint call failed")
    except Exception as e:  # network errors, e.g. octopi.local not resolving
        raise Fail(f"Can't reach OctoPrint at {octo.URL}: {getattr(e, 'reason', e)}")


def printer_state():
    try:
        p = octo_call(octo.req, "GET", "/api/printer?exclude=temperature,sd")
        j = octo_call(octo.req, "GET", "/api/job") or {}
    except Fail as e:
        msg = str(e)
        if "409" in msg:
            return {"ok": True, "state": "Printer not connected (OctoPrint is up)", "idle": False}
        return {"ok": False, "state": "Offline", "error": msg, "idle": False}
    prog = j.get("progress") or {}
    st = p["state"]["text"]
    return {"ok": True, "state": st, "idle": st in IDLE,
            "file": ((j.get("job") or {}).get("file") or {}).get("name"),
            "completion": prog.get("completion") or 0,
            "time_left": prog.get("printTimeLeft"), "time_spent": prog.get("printTime")}


def gcode_cmd(*cmds):
    octo_call(octo.req, "POST", "/api/printer/command", {"commands": list(cmds)})


def set_speed(pct):
    """Feed-rate override (M220), the same as OctoPrint's feed-rate slider. Works while printing too."""
    octo_call(octo.req, "POST", "/api/printer/printhead", {"command": "feedrate", "factor": int(pct)})


def need_idle():
    s = printer_state()
    if not s.get("idle"):
        raise Fail(f"Printer is '{s['state']}', not idle: not doing that.")


def header(path, n=6):
    out = []
    with open(path, errors="replace") as f:
        for line in f:
            if not line.startswith(";"):
                if out:
                    break
                continue
            out.append(line[1:].strip())
            if len(out) >= n:
                break
    return out


def settings_time():
    return os.path.getmtime(pen_settings.CAL_PATH)


def made_with_current_settings(path, s, fp):
    """True/False from the settings code svg_pen.py writes into the header; for older files without one,
    compare the offsets/heights line (that is what changes when the pen settings change)."""
    h = header(path, 8)
    for line in h:
        if line.startswith("settings "):
            return line.split()[1] == fp
    o, z = s["offset"], s["card_z"]
    want = (f"offsets: X {o['x']:+.1f}  Y {o['y']:+.1f}  Z {o['z']:+.1f}  (pen down Z {z - s['pen']['down'] + o['z']:.2f}, "
            f"up Z {z + s['pen']['lift'] + o['z']:.2f})")
    return any(line == want for line in h)


def made_for_other(path, fp_other, s_now):
    """The stale message for a file made with other settings: names the drawing setup it was made for, if it was."""
    fp = next((line.split()[1] for line in header(path, 8) if line.startswith("settings ")), None)
    if fp in fp_other:
        return f"Made for the {fp_other[fp]} setup: generate again for the {s_now['setup_label']} setup (or switch back in Settings)"
    return "Settings changed since this G-code was made"


LIB_PATH = os.path.join(DATA, "library.json")
REMOVED = os.path.join(ART, "_removed")
LIB_LOCK = threading.Lock()
FOLDER_LOCK = threading.Lock()   # one change to the folders below art/ at a time


def art_svg(svg):
    """The path of a design's SVG, in whichever folder it is."""
    folder = design_store.find(svg) if svg and os.path.basename(svg) == svg and svg.endswith(".svg") else None
    if folder is None:
        raise Fail(f"Unknown file: {svg}")
    return os.path.join(design_store.full(folder), svg)


def art_name(svg):
    return "/".join(x for x in ("art", design_store.find(svg), svg) if x)


def folder_list():
    """Every folder ("" = art/ itself) with the number of designs in it, and in it and the folders below it."""
    n = {f: sum(x.lower().endswith(".svg") for x in files) for f, files in design_store.walk()}
    return [{"path": f, "name": f.split("/")[-1], "designs": c,
             "total": sum(v for k, v in n.items() if not f or k == f or k.startswith(f + "/"))} for f, c in n.items()]


def designs_in(folder, recursive=False):
    f = old_folder(folder)
    return [d for d in designs() if d["folder"] == f or recursive and (not f or d["folder"].startswith(f + "/"))]


def old_folder(f):
    try:
        return design_store.check_folder(f)
    except ValueError as e:
        raise Fail(str(e))


def new_folder(f):
    try:
        f = design_store.clean_folder(f)
    except ValueError as e:
        raise Fail(str(e))
    return f


def not_generating(svgs):
    busy = [t["svg"] for t in list(TASKS.values()) if not t["done"] and t["svg"] in svgs]
    if busy:
        raise Fail(f"G-code is being generated for {busy[0]}: wait until that is done")


def folder_edit(body):
    """op create (path) | rename (path, to: the whole new path, so this also moves it) | delete (path; empty ones only)."""
    op = body.get("op")
    with FOLDER_LOCK:
        if op == "create":
            f = new_folder(body.get("path"))
            if os.path.exists(design_store.full(f)):
                raise Fail(f"{f} already exists")
            os.makedirs(design_store.full(f))
            return f"Made folder {f}"
        if op not in ("rename", "delete"):
            raise Fail("Unknown folder action")
        f = old_folder(body.get("path"))
        if not f:
            raise Fail("Choose a folder")
        src = design_store.full(f)
        if op == "delete":
            left = [x for x in os.listdir(src) if x != ".DS_Store"]
            if left:
                raise Fail(f"{f} isn't empty ({len(left)} item(s) in it): move or remove those first")
            if os.path.exists(os.path.join(src, ".DS_Store")):
                os.remove(os.path.join(src, ".DS_Store"))
            os.rmdir(src)
            return f"Deleted the empty folder {f}"
        to = new_folder(body.get("to"))
        if (to + "/").lower().startswith(f.lower() + "/") and to.lower() != f.lower():
            raise Fail("A folder can't go inside itself")
        dest = design_store.full(to)
        if os.path.exists(dest) and to.lower() != f.lower():
            raise Fail(f"{to} already exists")
        not_generating({x for d, files in design_store.walk() if d == f or d.startswith(f + "/") for x in files})
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        os.rename(src, dest)
        return f"Renamed {f} to {to}"


def move_designs(body):
    """Move design(s) (svg, or a list svgs) with their settings files to a folder ("" = art/ itself); create: make the
    folder if it isn't there yet."""
    svgs = list(dict.fromkeys(body.get("svgs") or [body.get("svg")]))
    if "folder" not in body:
        raise Fail("Say which folder to move to")
    with FOLDER_LOCK:
        try:
            folder = design_store.check_folder(body["folder"])
        except ValueError as e:
            if not body.get("create"):
                raise Fail(str(e))
            folder = new_folder(body["folder"])
        dest = design_store.full(folder)
        for svg in svgs:
            art_svg(svg)
        not_generating(svgs)
        moves = []
        for svg in svgs:
            src = os.path.dirname(art_svg(svg))
            if src != dest:
                moves += [(os.path.join(src, svg[:-4] + x), os.path.join(dest, svg[:-4] + x)) for x in design_store.EXTS
                          if os.path.exists(os.path.join(src, svg[:-4] + x))]
        for _, d in moves:   # check everything before moving anything
            if os.path.exists(d):
                raise Fail(f"{os.path.relpath(d, ROOT)} already exists")
        os.makedirs(dest, exist_ok=True)
        for s, d in moves:
            os.rename(s, d)
    return f"Moved {svgs[0][:-4] if len(svgs) == 1 else f'{len(svgs)} designs'} to {'art/' + folder if folder else 'art/ (no folder)'}"


def load_lib():
    try:
        lib = json.load(open(LIB_PATH))
    except (OSError, ValueError):
        lib = {}
    return {"favourites": list(lib.get("favourites") or []), "hidden": list(lib.get("hidden") or [])}


def save_lib(lib):
    tmp = LIB_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(dict(lib, _note="Control panel: favourite and hidden designs (SVG file names in art/)."), f, indent=2)
        f.write("\n")
    os.replace(tmp, LIB_PATH)


def set_flag(svg, key, on):
    art_svg(svg)
    with LIB_LOCK:
        lib = load_lib()
        s = [x for x in lib[key] if x != svg]
        if on:
            s.append(svg)
        lib[key] = s
        save_lib(lib)


def design_files(stem):
    """Every file that belongs to a design: (folder, name)."""
    art = design_store.full(design_store.find(stem + ".svg") or "")
    out = [(art, stem + x) for x in design_store.EXTS]
    out += [(GC, f"{stem}_pen{x}") for x in (".gcode", "_nohome.gcode", "_preview.png")]
    return [(d, n) for d, n in out if os.path.exists(os.path.join(d, n))]


def remove_design(svg):
    """Move a design's files into art/_removed/<name>-<time>/ (restorable from the panel)."""
    art_svg(svg)
    stem = svg[:-4]
    st = printer_state()
    if st.get("file") and st["file"].startswith(stem + "_pen") and not st.get("idle"):
        raise Fail(f"{st['file']} is on the printer right now: not removing it")
    dest_id = f"{stem}-{time.strftime('%Y%m%d-%H%M%S')}"
    dest = os.path.join(REMOVED, dest_id)
    os.makedirs(dest, exist_ok=True)
    moved = []
    for folder, name in design_files(stem):
        os.replace(os.path.join(folder, name), os.path.join(dest, name))
        moved.append({"name": name, "folder": os.path.relpath(folder, ROOT)})
    with open(os.path.join(dest, "removed.json"), "w") as f:
        json.dump({"svg": svg, "removed": time.strftime("%Y-%m-%d %H:%M"), "files": moved}, f, indent=2)
    with LIB_LOCK:
        lib = load_lib()
        lib = {k: [x for x in v if x != svg] for k, v in lib.items()}
        save_lib(lib)
    return f"Removed {stem}: {len(moved)} file(s) moved to art/_removed/{dest_id}/ (you can restore it)."


def removed_list():
    out = []
    if os.path.isdir(REMOVED):
        for d in sorted(os.listdir(REMOVED), reverse=True):
            m = os.path.join(REMOVED, d, "removed.json")
            if os.path.exists(m):
                info = json.load(open(m))
                out.append({"id": d, "svg": info["svg"], "removed": info.get("removed"), "files": len(info.get("files", []))})
    return out


def restore_design(rid):
    if not rid or os.path.basename(rid) != rid or not os.path.exists(os.path.join(REMOVED, rid, "removed.json")):
        raise Fail("Unknown removed design")
    src = os.path.join(REMOVED, rid)
    info = json.load(open(os.path.join(src, "removed.json")))
    if design_store.find(info["svg"]) is not None:
        raise Fail(f"Can't restore: there is a design called {info['svg']} again")
    clashes = [f["name"] for f in info["files"] if os.path.exists(os.path.join(ROOT, f["folder"], f["name"]))]
    if clashes:
        raise Fail("Can't restore: these files exist again: " + ", ".join(clashes))
    for f in info["files"]:
        os.makedirs(os.path.join(ROOT, f["folder"]), exist_ok=True)   # its folder may be gone by now
        os.replace(os.path.join(src, f["name"]), os.path.join(ROOT, f["folder"], f["name"]))
    os.remove(os.path.join(src, "removed.json"))
    try:
        os.rmdir(src)
    except OSError:
        pass
    return f"Restored {info['svg']}"


PAIR_CACHE = {}


def pair_matches(g, gn):
    """Do the homing and no-home files draw the same thing? (Everything from the first line onwards;
    only the start differs.) Cached per pair of file versions."""
    key = (g, os.path.getmtime(g), gn, os.path.getmtime(gn))
    if key not in PAIR_CACHE:
        def body(f):
            t = open(f, errors="replace").read()
            i = t.find("\n; line 1\n")
            if i < 0:  # colour files start with a COLOUR marker before line 1
                i = t.find("\n; ===== COLOUR 1/")
            return t[i:] if i >= 0 else t
        PAIR_CACHE[key] = body(g) == body(gn)
    return PAIR_CACHE[key]


def tools_stale(path, fp):
    """True if the file changes tools automatically and was made with other tool-station settings."""
    for line in header(path, 8):
        m = re.search(r"AUTOMATIC TOOL CHANGES.*tools ([0-9a-f]+)\s*$", line)
        if m:
            return m.group(1) != fp
    return False


def designs():
    lib = load_lib()
    out, st = [], settings_time()
    s_now = pen_settings.load()
    fp_now = pen_settings.fingerprint(s_now)
    fp_other = {pen_settings.fingerprint(pen_settings.load(k)): v for k, v in pen_settings.SETUPS.items() if k != s_now["setup"]}
    fp_tools = toolchanger.fingerprint()
    seen = {}
    for folder, f in [(d, x) for d, files in design_store.walk() for x in files]:
        if not f.lower().endswith(".svg"):
            continue
        if f in seen:   # designs are found by name, so the second one can't be used: say so on the first
            seen[f]["duplicates"].append(folder)
            continue
        stem, art = f[:-4], design_store.full(folder)
        g = os.path.join(GC, f"{stem}_pen.gcode")
        gn = os.path.join(GC, f"{stem}_pen_nohome.gcode")
        pv = os.path.join(GC, f"{stem}_pen_preview.png")
        svg_t = os.path.getmtime(os.path.join(art, f))
        d = {"svg": f, "stem": stem, "folder": folder, "duplicates": [], "mtime": svg_t, "fav": f in lib["favourites"], "hidden": f in lib["hidden"],
             "gcode": os.path.basename(g) if os.path.exists(g) and os.path.getsize(g) else None,
             "gcode_nohome": os.path.basename(gn) if os.path.exists(gn) and os.path.getsize(gn) else None,
             "preview": os.path.basename(pv) if os.path.exists(pv) else None,
             "card": os.path.exists(os.path.join(art, stem + ".card.json"))}
        seen[f] = d
        pp, ppn = os.path.join(GC, f"{stem}_pen_part.gcode"), os.path.join(GC, f"{stem}_pen_part_nohome.gcode")
        if d["gcode"] and os.path.exists(pp) and os.path.getmtime(pp) >= os.path.getmtime(g) - 1:
            m = next((re.match(r"PART: only pens ([\d,]+) \((.*)\)", x) for x in header(pp, 8) if x.startswith("PART:")), None)
            if m:
                d["part"] = {"file": os.path.basename(pp), "nohome": os.path.basename(ppn) if os.path.exists(ppn) else None,
                             "pens": [int(k) for k in m.group(1).split(",")], "names": m.group(2)}
        if d["gcode"]:
            gt = os.path.getmtime(g)
            pf = os.path.join(art, stem + ".design.json")
            d["stale"] = "SVG is newer than the G-code" if gt < svg_t else \
                         "Design settings changed since this G-code was made" if os.path.exists(pf) and gt < os.path.getmtime(pf) else \
                         made_for_other(g, fp_other, s_now) if not made_with_current_settings(g, s_now, fp_now) else \
                         "The tool station's pens or moves changed since this G-code was made" if tools_stale(g, fp_tools) else \
                         "The no-home G-code is from a different generation than the homing one" \
                         if d["gcode_nohome"] and abs(os.path.getmtime(gn) - gt) > 120 and not pair_matches(g, gn) else None
            h = header(g, 8)
            d["info"] = h[:2] + [x[0].upper() + x[1:] for x in h if x.startswith("options: ")]
        pf = os.path.join(art, stem + ".design.json")
        if os.path.exists(pf):
            try:
                c = json.load(open(pf))
                tags = ["hand-written letter"] if os.path.exists(os.path.join(art, stem + ".letter.json")) else \
                    ["🎄 Christmas card"] if os.path.exists(os.path.join(art, stem + ".card.json")) else []
                if c.get("by_colour"):
                    tags.append("auto pen swaps" if c.get("pen_mode") == "auto" else "pen per colour")
                if c.get("sort"):
                    tags.append("nearest-line order")
                if (c.get("size") or 100) != 100:
                    tags.append(f"size {c['size']:g} %")
                if c.get("rotate"):
                    tags.append(f"rotated {c['rotate']}°")
                if c.get("shift_x") or c.get("shift_y"):
                    tags.append("moved")
                if c.get("min_line"):
                    tags.append(f"skip bits < {c['min_line']:g} mm")
                if (c.get("speed") or 100) != 100:
                    tags.append(f"speed {c['speed']:g} %")
                if c.get("drag") is not None:
                    tags.append(f"drag ≤ {c['drag']:g} mm" if c["drag"] else "always lift")
                d["tags"] = tags
            except ValueError:
                d["tags"] = ["design settings file unreadable"]
        out.append(d)
    return sorted(out, key=lambda d: (not d["fav"], d["stem"].lower()))


PLAN_CACHE = {}
JOB_UPLOADS = os.path.join(DATA, "job_uploads")   # the uploaded copies with the max axis speeds (M203) in front


def max_speeds():
    p = pen_settings.load()["pen"]
    return float(p["max_x"]), float(p["max_y"]), float(p["max_z"])


def printer_max_speeds():
    """The max axis speeds stored on the printer's board (10 Dec 2026, Settings: "Fetch from printer"): M501 loads
    the settings saved in its EEPROM (undoing any lower M203 sent since), M503 prints them, and the reply is read
    from OctoPrint's live connection (SockJS over plain HTTP: the REST API doesn't return printer replies)."""
    import random as _r, string as _s
    need_idle()
    login = octo_call(octo.req, "POST", "/api/login", {"passive": True})
    sid = "".join(_r.choice(_s.ascii_lowercase) for _ in range(8))
    base, H = f"{octo.URL}/sockjs/000/{sid}", {"X-Api-Key": octo.KEY}
    try:
        stream = urllib.request.urlopen(urllib.request.Request(base + "/xhr_streaming", data=b"", method="POST",
                                                               headers=H), timeout=5)
    except OSError as e:
        raise Fail(f"Couldn't listen to OctoPrint: {e}")

    def send(msg):
        urllib.request.urlopen(urllib.request.Request(base + "/xhr_send", data=json.dumps([json.dumps(msg)]).encode(),
                               method="POST", headers=dict(H, **{"Content-Type": "text/plain"})), timeout=5).read()
    sent, t0 = False, time.time()
    try:
        while time.time() - t0 < 12:
            line = stream.readline().strip()
            if not line:
                break
            if line == b"o":
                send({"auth": f"{login['name']}:{login['session']}"})
                continue
            if not line.startswith(b"a"):
                continue
            for m in json.loads(line[1:]):
                m = m if isinstance(m, dict) else json.loads(m)
                if ("connected" in m or "history" in m) and not sent:
                    with SEND_LOCK:
                        need_idle()
                        gcode_cmd("M501", "M503")
                    sent = True
                    continue
                for ln in (m.get("current") or {}).get("logs") or []:
                    r = re.search(r"Recv: .*M203 X([\d.]+) Y([\d.]+) Z([\d.]+)", ln)
                    if r and sent:
                        return {"max_x": float(r.group(1)), "max_y": float(r.group(2)), "max_z": float(r.group(3))}
    except OSError:
        pass
    finally:
        stream.close()
    raise Fail("The printer didn't report its max speeds (M503): is it connected in OctoPrint?")


def max_speed_gcode():
    mx, my, mz = max_speeds()
    return f"M203 X{mx:g} Y{my:g} Z{mz:g} ; max axis speeds, mm/s (control panel Settings: lower = quieter)"


# Ender 5 limits from M503 (firmware/README.md): max X/Y 200 mm/s, print accel 500 mm/s^2, jerk 7 mm/s. M220 scales
# the feed rates but not these, so at high speed % short lines never get up to speed. Z: ~5 mm/s in practice.
XY_MAX, XY_ACC, XY_JERK, Z_MAX, Z_ACC, Z_JERK = 200.0, 500.0, 7.0, 5.0, 500.0, 0.3


def move_s(d, v, a, vj):
    """Seconds for one straight move of d mm at up to v mm/s: speeds up from the jerk speed at accel a and
    slows down to it again at the end (a corner or a stop), cruising in between if there is room."""
    vj = min(vj, v)
    ramp = (v * v - vj * vj) / (2 * a)
    if 2 * ramp <= d:
        return 2 * (v - vj) / a + (d - 2 * ramp) / v
    return 2 * ((vj * vj + a * d) ** 0.5 - vj) / a


def plan(name):
    """Read a G-code file in order and list what happens: homing, pauses, pen changes and the drawing
    done with each pen (lines, metres, rough minutes), plus the drawn lines per pen for a picture."""
    path = safe_file(GC, name, ".gcode")
    MX, MY, MZ = max_speeds()
    key = (path, os.path.getmtime(path), MX, MY, MZ)
    if key in PLAN_CACHE:
        return PLAN_CACHE[key]
    text = open(path, errors="replace").read()
    m = re.search(r"pen down Z ([-\d.]+), up Z ([-\d.]+)", text)
    if m:
        z_down = float(m.group(1))
    else:  # other jobs (brush etc.): call the lowest Z the drawing height
        zs = [float(v) for v in re.findall(r"^G[01][^;\n]*Z(-?[\d.]+)", text, re.M)]
        z_down = min(zs) if zs else 0.0
    steps, blocks = [], []
    x = y = z = 0.0
    feed = 1000.0
    spd = file_speed(path) / 100   # the design's speed % as a factor

    def block(label, colour):
        b = {"type": "draw", "label": label, "colour": colour, "downs": 0, "drags": 0, "draw_mm": 0.0, "travel_mm": 0.0,
             "minutes": 0.0, "minutes_100": 0.0, "paths": [], "_cur": None}
        blocks.append(b)
        steps.append(b)
        return b

    cur = None
    in_tool = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("; ===== TOOL CHANGE:"):
            a, b2 = s[len("; ===== TOOL CHANGE:"):].strip(" =").split("->")
            steps.append({"type": "change", "label": f"Tool change: {a.strip()} \u2192 {b2.strip()}",
                          "detail": "Automatic, at the tool station"})
            continue
        if s.startswith("; >>> TOOL"):
            what = s[len("; >>> TOOL"):].split(":", 1)[-1].strip()
            steps.append({"type": "tool", "label": what[:1].upper() + what[1:],
                          "detail": "Bed down, head to the station at the front, station moves at 100 % speed"})
            in_tool = True
            if cur is not None:
                cur["_cur"] = None
            continue
        if s.startswith("; <<< TOOL"):
            in_tool = False
            continue
        if s.startswith("; ===== COLOUR"):
            mm = re.match(r"; ===== COLOUR (\d+)/(\d+): (.+?)(?: \[([^\]]+)\])? \(\d+ lines\)", s)
            cur = block(f"Pen {mm.group(1)} of {mm.group(2)}: {mm.group(3)}", mm.group(4) or mm.group(3))
            continue
        if s.startswith("; ===== PEN CHANGE:"):
            a, b2 = s[len("; ===== PEN CHANGE:"):].strip(" =").split("->")
            steps.append({"type": "change", "label": f"Pen change: {a.strip()} \u2192 {b2.strip()}",
                          "detail": "Bed down, head to the front centre, pauses for the swap"})
            continue
        if s.startswith("@pause"):
            note = s.split(";", 1)[1].strip() if ";" in s else "pause"
            if not (steps and steps[-1]["type"] == "change"):
                steps.append({"type": "pause", "label": "Pause", "detail": note})
            continue
        if s.startswith(";") or not s:
            continue
        if "; drag " in s and cur is not None:
            cur["drags"] += 1
        code = s.split(";", 1)[0].split()
        if not code:
            continue
        c = code[0]
        if c == "G28":
            steps.append({"type": "home", "label": "Home " + ("X/Y" if " X" in s and "Z" not in s.split(";")[0] else "all axes")})
            continue
        if c not in ("G0", "G1"):
            continue
        nx, ny, nz = x, y, z
        for tok in code[1:]:
            k, v = tok[0], tok[1:]
            try:
                v = float(v)
            except ValueError:
                continue
            if k == "X": nx = v
            elif k == "Y": ny = v
            elif k == "Z": nz = v
            elif k == "F": feed = v
        if in_tool:  # station moves: not drawing, not part of a pen's time
            x, y, z = nx, ny, nz
            continue
        d = ((nx - x) ** 2 + (ny - y) ** 2) ** 0.5
        down = nz <= z_down + 0.01
        if (nx, ny) != (x, y) or nz != z:
            if cur is None and (down or d):
                cur = block("Drawing", "black")
            if cur is not None:
                if nz != z:
                    for kk, key in ((spd, "minutes"), (1, "minutes_100")):
                        cur[key] += move_s(abs(nz - z), min(feed / 60 * kk, Z_MAX, MZ), Z_ACC, Z_JERK) / 60
                    if down and z > z_down + 0.01:
                        cur["downs"] += 1
                        cur["_cur"] = [[round(x, 2), round(y, 2)]]
                        cur["paths"].append(cur["_cur"])
                if d:
                    for kk, key in ((spd, "minutes"), (1, "minutes_100")):
                        cap = min(XY_MAX, MX * d / abs(nx - x) if abs(nx - x) > 1e-9 else XY_MAX,
                                  MY * d / abs(ny - y) if abs(ny - y) > 1e-9 else XY_MAX)   # per-axis M203 limits
                        cur[key] += move_s(d, min(max(feed, 1) / 60 * kk, cap), XY_ACC, XY_JERK) / 60
                    if down and z <= z_down + 0.01:
                        cur["draw_mm"] += d
                        if cur["_cur"] is None:
                            cur["_cur"] = [[round(x, 2), round(y, 2)]]
                            cur["paths"].append(cur["_cur"])
                        last = cur["_cur"][-1]
                        if abs(nx - last[0]) + abs(ny - last[1]) > 0.25:  # thin the points a bit
                            cur["_cur"].append([round(nx, 2), round(ny, 2)])
                    else:
                        cur["travel_mm"] += d
            if not down:
                if cur is not None:
                    cur["_cur"] = None
        x, y, z = nx, ny, nz
    for b in blocks:
        b.pop("_cur", None)
        b["minutes"], b["minutes_100"] = round(b["minutes"], 1), round(b["minutes_100"], 1)  # at the design's speed / 100 %
        b["draw_mm"], b["travel_mm"] = round(b["draw_mm"]), round(b["travel_mm"])
    steps.append({"type": "end", "label": "Lift, park back-right, X/Y motors off"})
    out = {"file": name, "steps": steps, "changes": sum(1 for s in steps if s["type"] == "change"), "speed": file_speed(path),
           "minutes": round(sum(b["minutes"] for b in blocks), 1), "minutes_100": round(sum(b["minutes_100"] for b in blocks), 1)}
    PLAN_CACHE.clear()
    PLAN_CACHE[key] = out
    return out


DESIGN_DEFAULTS = {"by_colour": False, "sort": False, "margin": None, "size": 100, "rotate": 0,
                   "shift_x": 0, "shift_y": 0, "drag": None, "min_line": None, "pens": {}, "home_pause": True,
                   "pen_mode": None, "order": [], "speed": 100}
INFO_CACHE = {}
COLOUR_RE = re.compile(r"^(#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}|[a-zA-Z]{3,20})$")


def design_path(svg):
    return os.path.splitext(art_svg(svg))[0] + ".design.json"


def load_design(svg):
    p = design_path(svg)
    cfg = dict(DESIGN_DEFAULTS)
    if os.path.exists(p):
        cfg.update({k: v for k, v in json.load(open(p)).items() if k in DESIGN_DEFAULTS})
    return cfg, os.path.exists(p)


def svg_info(svg):
    """Line bounding box and colours of an SVG, from svg_pen.py --info (cached per file version)."""
    path = art_svg(svg)
    key = (path, os.path.getmtime(path))
    if key not in INFO_CACHE:
        INFO_CACHE[key] = json.loads(run_script(["svg_pen.py", path, "--info"]).splitlines()[-1])
    return INFO_CACHE[key]


def get_design(svg):
    cfg, saved = load_design(svg)
    d = next((x for x in designs() if x["svg"] == svg), None)
    try:
        info, err = svg_info(svg), None
    except Fail as e:
        info, err = None, str(e)
    return {"svg": svg, "config": cfg, "saved": saved, "info": info, "info_error": err, "design": d,
            "letter": os.path.exists(design_store.beside(svg, ".letter.json")),
            "card": os.path.exists(design_store.beside(svg, ".card.json"))}


def tool_choice(v, default):
    """A design's tool for a pen: "auto", "manual" or a port number "1".."6"."""
    v = str(v or default)
    if v in ("auto", "manual") or (v.isdigit() and 1 <= int(v) <= 6):
        return v
    raise Fail(f"Unknown tool: {v}")


def save_design(body):
    svg = body.get("svg")
    c = body.get("config") or {}
    info = svg_info(svg)
    known = {x["colour"] for x in info["colours"]}
    rot = int(num(c.get("rotate", 0), 0, 270, "Rotation"))
    if rot not in (0, 90, 180, 270):
        raise Fail("Rotation must be 0, 90, 180 or 270")
    margin = c.get("margin")
    pens = {}
    for sc, v in (c.get("pens") or {}).items():
        if sc not in known:
            raise Fail(f"{sc} is not a colour in {svg}")
        col = str(v.get("colour", "")).strip().lower()
        if not COLOUR_RE.match(col):
            raise Fail(f"Pen colour for {sc}: use #rrggbb")
        name = re.sub(r"[\x00-\x1f;@\[\]]", "", str(v.get("name", "")))[:40].strip()  # safe inside G-code comments/M117
        pens[sc] = {"colour": col, "name": name, "tool": tool_choice(v.get("tool"), "auto")}
    mode = c.get("pen_mode") or ("manual" if c.get("by_colour") else "one")
    if mode not in ("one", "manual", "auto"):
        raise Fail("Pens: choose one pen, manual swaps or auto swaps")
    if mode == "auto":  # the pen in a slot decides its colour and name
        tc = toolchanger.load()
        for sc, v in pens.items():
            if v["tool"].isdigit():
                i = int(v["tool"]) - 1
                if i >= len(tc["ports"]) or not tc["ports"][i]["colour"]:
                    raise Fail(f"Slot {v['tool']} has no pen: fill it in on the Tools tab")
                v["colour"], v["name"] = tc["ports"][i]["colour"], tc["ports"][i]["name"] or v["name"]
    order = []
    for sc in c.get("order") or []:   # SVG colours in drawing order (pens go where their first colour is)
        sc = str(sc).lower()
        if sc not in known:
            raise Fail(f"Pen order: {sc} is not a colour in {svg}")
        if sc not in order:
            order.append(sc)
    cfg = {"by_colour": mode != "one", "pen_mode": mode, "sort": bool(c.get("sort")),
           "margin": None if margin in (None, "") else num(margin, 0, 40, "Margin"),
           "size": num(c.get("size", 100), 1, 1000, "Size"), "rotate": rot,
           "shift_x": num(c.get("shift_x", 0), -500, 500, "Move X"), "shift_y": num(c.get("shift_y", 0), -500, 500, "Move Y"),
           "drag": None if c.get("drag") in (None, "") else num(c.get("drag"), 0, 10, "Drag distance"),
           "min_line": None if c.get("min_line") in (None, "") else num(c.get("min_line"), 0, 50, "Shortest line"),
           "pens": pens, "order": order,
           "speed": round(num(c.get("speed", 100) if c.get("speed") not in (None, "") else 100, 10, 1000, "Print speed")),
           "home_pause": (c["home_pause"] is not False) if "home_pause" in c else load_design(svg)[0].get("home_pause", True) is not False}
    try:   # "dip" (see svg_pen.py) is only set by hand in the file: keep it
        old = json.load(open(design_path(svg))) if os.path.exists(design_path(svg)) else {}
    except ValueError:
        old = {}
    if old.get("dip"):
        cfg["dip"] = old["dip"]
    for sc, v in (old.get("pens") or {}).items():
        if sc in pens and (v or {}).get("dip"):
            pens[sc]["dip"] = v["dip"]
    with open(design_path(svg), "w") as f:
        json.dump(dict(cfg, _note="Per-design settings for gcode/svg_pen.py, set on the control panel's design page."), f, indent=2)
        f.write("\n")
    return cfg


def strokes_d(strokes):
    return " ".join("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in st) for st in strokes if len(st) > 1)


FONT_SAMPLES = []


def letter_fonts():
    """The handwriting fonts, each with a small sample (path in mm) for the font picker."""
    if not FONT_SAMPLES:
        for f in letter.list_fonts():
            r = letter.render({"font": f["id"], "text": "Dear friend,", "size": 6, "margin": 1, "wobble": 0,
                               "fit": False, "align": "left"}, 80, 16)
            FONT_SAMPLES.append(dict(f, d=strokes_d(r["strokes"]), bbox=r["bbox"]))
    return {"fonts": FONT_SAMPLES, "defaults": letter.DEFAULTS}


def letter_render(params):
    s = pen_settings.load()
    A = s["area"]
    try:
        r = letter.render(params, A["x1"] - A["x0"], A["y1"] - A["y0"])
    except ValueError as e:
        raise Fail(str(e))
    n = len(r["strokes"])
    # rough time: drawing at the draw speed, a lift + travel for every stroke
    minutes = r["length_mm"] / s["pen"]["draw_speed"] + n * (2 * s["pen"]["lift"] / 600 + 4 / s["pen"]["travel_speed"])
    return {"d": strokes_d(r["strokes"]), "area": A, "size": r["size"], "lines": r["lines"], "strokes": n,
            "paths": [{"colour": c, "name": letter.HEX_NAME.get(c, c), "d": strokes_d(st)} for c, st in r["paths"]],
            "palette": letter.PALETTE,
            "warnings": r["warnings"], "length_m": r["length_mm"] / 1000, "minutes": minutes, "params": r["params"]}


def letter_save(body):
    try:
        name = letter.safe_name(body.get("name") or "")
    except ValueError as e:
        raise Fail(str(e))
    st = printer_state()
    if st.get("file") and st["file"].startswith(name + "_pen") and not st.get("idle"):
        raise Fail(f"{st['file']} is on the printer right now: save the letter under another name")
    try:
        svg, r = letter.save(body.get("params") or {}, name, overwrite=bool(body.get("overwrite")), folder=body.get("folder"))
    except FileExistsError as e:
        raise Fail(str(e))
    except ValueError as e:
        raise Fail(str(e))
    pens = ", ".join(letter.HEX_NAME.get(c, c) for c in r["colours"])
    out = {"svg": svg, "msg": f"Saved {art_name(svg)}: {r['lines']} lines, letters {r['size']:.2f} mm, "
           + (f"pens: {pens}" if len(r["colours"]) > 1 else f"one pen ({pens})")
           + "".join("\n⚠ " + w for w in r["warnings"])}
    if body.get("generate"):
        out["task"] = start_generate(art_svg(svg), [])
    return out


def card_meta():
    A, aw, ah = xmas_card.area()
    return {"palette": xmas_card.PALETTE, "defaults": xmas_card.ITEM_DEFAULTS, "card_defaults": xmas_card.CARD_DEFAULTS,
            "presets": xmas_card.presets(aw, ah), "area": A}


def card_render(card):
    s = pen_settings.load()
    A = s["area"]
    try:
        r = xmas_card.render(card, A["x1"] - A["x0"], A["y1"] - A["y0"])
    except ValueError as e:
        raise Fail(str(e))
    minutes = r["length_mm"] / s["pen"]["draw_speed"] + r["strokes"] * (2 * s["pen"]["lift"] / 600 + 4 / s["pen"]["travel_speed"])
    return {"area": A, "items": [{"paths": [{"colour": c, "d": strokes_d(st)} for c, st in it["paths"] if st],
                                  "bbox": it["bbox"]} for it in r["items"]],
            "pens": [{"colour": c, "name": xmas_card.HEX_NAME.get(c, c)} for c in r["colours"]],
            "warnings": r["warnings"], "strokes": r["strokes"], "length_m": r["length_mm"] / 1000, "minutes": minutes}


def card_save(body):
    try:
        name = letter.safe_name(body.get("name") or "")
    except ValueError as e:
        raise Fail(str(e))
    st = printer_state()
    if st.get("file") and st["file"].startswith(name + "_pen") and not st.get("idle"):
        raise Fail(f"{st['file']} is on the printer right now: save the card under another name")
    try:
        svg, r = xmas_card.save(body.get("card") or {}, name, overwrite=bool(body.get("overwrite")), folder=body.get("folder"))
    except (FileExistsError, ValueError) as e:
        raise Fail(str(e))
    pens = ", ".join(xmas_card.HEX_NAME.get(c, c) for c in r["colours"])
    out = {"svg": svg, "msg": f"Saved {art_name(svg)}: {r['strokes']} lines, pens: {pens}"}
    if body.get("generate"):
        out["task"] = start_generate(art_svg(svg), [])
    return out


TREE_LOCK = threading.Lock()   # tree_brush.build() sets module-wide settings: one at a time


def tree_spec():
    return [{"key": k, "label": l, "group": g, "min": lo, "max": hi, "step": st, "unit": u, "help": h}
            for k, l, g, lo, hi, st, u, h in tree_brush.SPEC]


def tree_state():
    """Is gcode/tree_brush.gcode there, and is it what the saved settings make now?"""
    path = os.path.join(GC, "tree_brush.gcode")
    if not os.path.exists(path):
        return {"exists": False}
    with TREE_LOCK:
        try:
            cur = "\n".join(tree_brush.build(tree_brush.load_config())["g"]) + "\n"
        except ValueError:
            cur = None
    return {"exists": True, "mtime": os.path.getmtime(path), "current": open(path).read() == cur}


def tree_get():
    saved, d = tree_brush.load_config(), tree_brush.defaults()
    try:
        params = tree_brush.clean(saved)
    except ValueError:
        params = dict(d)
    return {"params": params, "defaults": d, "builtin": tree_brush.BUILTIN, "custom": d != tree_brush.BUILTIN,
            "spec": tree_spec(), "changed": sorted(k for k in d if params[k] != d[k]), "gcode": tree_state()}


def tree_defaults(body):
    """Save the page's settings as your defaults, or (forget) go back to the built-in ones."""
    with TREE_LOCK:
        if body.get("forget"):
            tree_brush.forget_defaults()
            msg = "Back to the built-in defaults"
        else:
            try:
                p = tree_brush.clean(body.get("params") or {}, base=tree_brush.BUILTIN)
                tree_brush.build(p)
            except ValueError as e:
                raise Fail(str(e))
            tree_brush.save_defaults(p)
            msg = "These settings are now your defaults (data/tree_brush_defaults.json)"
        d = tree_brush.defaults()
    return {"msg": msg, "defaults": d, "custom": d != tree_brush.BUILTIN}


def tree_preview(body):
    """The tree for the settings on the page: strokes with a simulated brush width per segment, the
    outline, and the estimate. Nothing is written."""
    pct = 100   # the tree job starts at 100 % (print speed is a per-design setting now)
    with TREE_LOCK:
        try:
            r = tree_brush.build(body.get("params") or {})
        except ValueError as e:
            raise Fail(str(e))
        strokes = []
        for pts in r["S"]:
            n = len(pts) - 1
            strokes.append([[round(x, 2), round(y, 2)] for x, y in pts] +
                           [[round(tree_brush.contact_width(pts, k, n), 2) for k in range(n)]])
        out = {"strokes": strokes, "outline": [[round(x, 2), round(y, 2)] for x, y in tree_brush.outline()[::4]],
               "start": [round(c, 2) for c in r["S"][0][0]], "summary": tree_brush.summary(r, pct),
               "leadins": [[[round(x, 2), round(y, 2)] for x, y in (ld[0], ld[-1])] for ld in r["leadins"]]}
    out["warnings"] = []
    return out


def tree_save(body):
    st = printer_state()
    if body.get("generate") and st.get("file") == "tree_brush.gcode" and not st.get("idle"):
        raise Fail("tree_brush.gcode is on the printer right now: wait until it has finished")
    with TREE_LOCK:
        try:
            p = tree_brush.clean(body.get("params") or {})
            tree_brush.build(p)                       # refuse settings that don't fit before saving anything
            tree_brush.save_config(p)
        except ValueError as e:
            raise Fail(str(e))
    msg = "Saved the tree settings (data/tree_brush.json)"
    if body.get("generate"):
        msg = run_script(["tree_brush.py"])
    return {"msg": msg, "gcode": tree_state()}


def jobs():
    out = []
    for f in sorted(os.listdir(GC)):
        p = os.path.join(GC, f)
        if f.endswith(".gcode") and os.path.getsize(p):
            out.append({"file": f, "mtime": os.path.getmtime(p), "info": header(p, 2)})
    return sorted(out, key=lambda d: -d["mtime"])


def run_script(args):
    r = subprocess.run([sys.executable] + args, cwd=GC, capture_output=True, text=True, timeout=600)
    text = (r.stdout + r.stderr).strip()
    if r.returncode:
        raise Fail(text or f"{args[0]} failed")
    return text


TASKS, TASK_LOCK = {}, threading.Lock()


def start_generate(svg_path, flags):
    """Run svg_pen.py (both G-code variants + preview) in the background; returns a task id the page
    polls for its progress. A second request for the same SVG while it runs gets the same task."""
    svg = os.path.basename(svg_path)
    with TASK_LOCK:
        for tid, tk in TASKS.items():
            if tk["svg"] == svg and tk.get("flags") == flags and not tk["done"]:
                return tid
        tid = f"t{int(time.time() * 1000)}"
        TASKS[tid] = {"svg": svg, "flags": flags, "pct": 0, "stage": "Starting", "done": False, "ok": None, "out": [], "start": time.time()}
        for old in sorted(TASKS)[:-30]:
            if TASKS[old]["done"]:
                del TASKS[old]
    tk = TASKS[tid]

    def run():
        try:
            pr = subprocess.Popen([sys.executable, "-u", "svg_pen.py", svg_path, "--both", "--progress"] + flags, cwd=GC,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in pr.stdout:
                line = line.rstrip()
                m = re.match(r"PROGRESS (\d+) (.*)", line)
                if m:
                    tk["pct"], tk["stage"] = int(m.group(1)), m.group(2)
                elif line:
                    tk["out"].append(line)
            pr.wait()
            tk["ok"] = pr.returncode == 0
        except Exception as e:
            tk["ok"], tk["out"] = False, tk["out"] + [f"{type(e).__name__}: {e}"]
        tk["pct"] = 100 if tk["ok"] else tk["pct"]
        tk["stage"] = "Done" if tk["ok"] else "Failed"
        tk["done"] = True
    threading.Thread(target=run, daemon=True).start()
    return tid


def task_info(tid):
    tk = TASKS.get(tid)
    if not tk:
        raise Fail("Unknown task (the server may have restarted)")
    return {"svg": tk["svg"], "pct": tk["pct"], "stage": tk["stage"], "done": tk["done"], "ok": tk["ok"],
            "elapsed": round(time.time() - tk["start"]), "msg": "\n".join(tk["out"][-40:])}


def num(v, lo, hi, name):
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise Fail(f"{name}: not a number")
    if not lo <= x <= hi:
        raise Fail(f"{name} must be between {lo:g} and {hi:g}")
    return x


def safe_file(folder, name, ext):
    if not name or os.path.basename(name) != name or not name.endswith(ext) or name not in os.listdir(folder):
        raise Fail(f"Unknown file: {name}")
    return os.path.join(folder, name)


SPEED_RE = re.compile(r"^M220 S(\d+) ; print speed for this design", re.M)


def file_speed(path):
    """The print speed % a job starts at: the design's (svg_pen.py writes it as an M220 near the top),
    else 100 % (calibration jobs, the tree, tool-change tests)."""
    with open(path, errors="replace") as f:
        m = SPEED_RE.search("".join(next(f, "") for _ in range(40)))
    return int(m.group(1)) if m else 100


def send_job(name, wait_for_knob=False):
    """Upload and start a job. wait_for_knob (the queue, from the second job on): the uploaded copy starts with an
    @pause, so the printer waits (LCD "Paused: click=resume", from OctoPrint's after-pause script M790) until you
    click the knob or press Resume: time to put the next card in."""
    path = safe_file(GC, name, ".gcode")
    pct = file_speed(path)
    with SEND_LOCK:
        need_idle()
        # 10 Dec 2026: every job goes up as a copy that starts with the max axis speeds from Settings (M203), so
        # they count for the whole job, tool changes and homing included; the queue's knob pause goes in front too
        folder = QUEUE_UPLOADS if wait_for_knob else JOB_UPLOADS
        os.makedirs(folder, exist_ok=True)
        tmp = os.path.join(folder, os.path.basename(path))
        with open(path, "rb") as src, open(tmp, "wb") as dst:
            dst.write((max_speed_gcode() + "\n").encode())
            if wait_for_knob:
                dst.write(f"; QUEUE: waits for a knob click (or Resume) before this job starts\n"
                          f"M117 Next: {os.path.basename(path)[:-6][:13]}\n"
                          f"@pause ; queue: put the next card in, then click the knob\n".encode())
            dst.write(src.read())
        path = tmp
        up = octo_call(octo.upload, path)
        set_speed(pct)
        octo_call(octo.req, "POST", f"/api/files/local/{urllib.parse.quote(up)}", {"command": "select", "print": True})
    homes = "nohome" not in name and "pen_height" not in name
    with open(path, errors="replace") as f:
        head = "".join(next(f, "") for _ in range(40))
    pauses = homes and "NO pause after homing" not in head
    if "AUTOMATIC TOOL CHANGES" in head:
        return (f"Started {up} at {pct:g} % speed. " + ("It homes with the head empty, then picks up its tools from the "
                "station by itself." if homes else "No homing: the head must be empty (all tools in the station)."))
    return (f"Started {up} at {pct:g} % speed"
            + (". It homes, then pauses: attach the tool and press Resume." if pauses else
               ". It homes with the pen on and starts drawing straight away." if homes else ""))


# ---------------------------------------------------------------- job queue (Queue tab)
# data/queue.json: {"running", "items": [{"id", "file"}], "current": {"file", "started", "busy", "cancelled"} | None,
# "note"}. The watcher thread starts the next item when the printer is free; every job it starts itself waits for a
# knob click first (send_job(wait_for_knob=True)). A cancelled job, a printer error or a job that doesn't start
# stops the queue (running = False); the items stay.
QUEUE_FILE = os.path.join(DATA, "queue.json")
QUEUE_UPLOADS = os.path.join(DATA, "queue_uploads")   # the uploaded copies with the knob pause in front
QLOCK = threading.Lock()
BUSY = ("Printing", "Paused", "Pausing", "Resuming", "Starting", "Cancelling", "Finishing", "Printing from SD")


def queue_load():
    try:
        with open(QUEUE_FILE) as f:
            q = json.load(f)
    except (OSError, ValueError):
        q = {}
    return {"running": bool(q.get("running")), "items": list(q.get("items") or []), "current": q.get("current"),
            "note": q.get("note") or ""}


def queue_save(q):
    tmp = QUEUE_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(q, f, indent=1)
    os.replace(tmp, QUEUE_FILE)


def job_preview(job):
    """The preview picture for a G-code job, or None: x_pen.gcode / x_pen_nohome.gcode / x_pen_part.gcode ->
    x_pen_preview.png (a part file shows the whole design), other jobs: <name>_preview.png (9 Dec 2026, queue)."""
    stem = re.sub(r"(_nohome)?\.gcode$", "", os.path.basename(job or ""))
    for cand in (stem, re.sub(r"_part$", "", stem)):
        pv = cand + "_preview.png"
        if os.path.exists(os.path.join(GC, pv)):
            return f"{pv}?t={int(os.path.getmtime(os.path.join(GC, pv)))}"
    return None


def queue_get():
    q = queue_load()
    for it in q["items"]:
        p = os.path.join(GC, it["file"])
        it["missing"] = not os.path.exists(p)
        it["info"] = [] if it["missing"] else header(p, 2)
        it["preview"] = job_preview(it["file"])
    if q.get("current"):
        q["current"]["preview"] = job_preview(q["current"].get("file"))
    return q


def queue_start_next(q, wait_for_knob):
    """Start the first item (caller holds QLOCK, printer idle). Returns a message; stops the queue on failure."""
    while q["items"] and not os.path.exists(os.path.join(GC, q["items"][0]["file"])):
        gone = q["items"].pop(0)
        q["note"] = f"Skipped {gone['file']}: the G-code file is gone."
    if not q["items"]:
        q["running"], q["current"] = False, None
        q["note"] = (q["note"] + " " if q["note"].startswith("Skipped") else "") + "Queue done: nothing left to draw."
        return q["note"]
    it = q["items"][0]
    try:
        msg = send_job(it["file"], wait_for_knob=wait_for_knob)
    except Fail as e:
        q["running"] = False
        q["note"] = f"Couldn't start {it['file']}: {e}. Queue stopped."
        return q["note"]
    q["items"].pop(0)
    q["current"] = {"file": it["file"], "started": time.time(), "busy": False, "cancelled": False}
    q["note"] = (f"Started {it['file']}: waiting for a knob click on the printer (or Resume) before it begins."
                 if wait_for_knob else msg)
    return q["note"]


def queue_tick():
    """One look at the printer (every few seconds, from the watcher thread)."""
    with QLOCK:
        q = queue_load()
        if not q["running"] and not q["current"]:
            return
        try:
            j = octo_call(octo.req, "GET", "/api/job") or {}
        except Fail:
            return                                   # OctoPrint unreachable: try again next time
        state = j.get("state") or ""
        name = ((j.get("job") or {}).get("file") or {}).get("name")
        done = ((j.get("progress") or {}).get("completion") or 0) >= 99.9
        cur, before = q["current"], json.dumps(q, sort_keys=True)
        if cur:
            if state in BUSY:
                cur["busy"] = True
                cur["cancelled"] = cur["cancelled"] or state == "Cancelling"
            elif state == "Operational" and not cur["busy"]:
                # not seen printing yet: OctoPrint may still show the last run of the same file at 100 %, so wait.
                # After a minute: done (a job short enough to start and end between two looks) or it never started.
                if time.time() - cur["started"] > 60:
                    q["current"] = None
                    if name == cur["file"] and done:
                        q["note"] = f"Finished {cur['file']}."
                    else:
                        q["running"] = False
                        q["note"] = f"{cur['file']} didn't start. Queue stopped."
            elif state == "Operational" and name == cur["file"] and done and not cur["cancelled"]:
                q["current"] = None
                q["note"] = f"Finished {cur['file']}."
                cur = None
            else:
                q["current"], q["running"] = None, False
                q["note"] = (f"{cur['file']} was cancelled. Queue stopped: press Start queue to go on with the next one."
                             if state == "Operational" else f"Printer {state or 'unreachable'}: queue stopped.")
        if q["running"] and not q["current"] and state == "Operational" and q["items"]:
            queue_start_next(q, wait_for_knob=True)
        elif q["running"] and not q["current"] and not q["items"]:
            q["running"] = False
            q["note"] += " Queue done."
        if json.dumps(q, sort_keys=True) != before:
            queue_save(q)


def queue_watch():
    while True:
        try:
            queue_tick()
        except Exception as e:  # keep watching whatever happens; show it in the Queue tab
            try:
                with QLOCK:
                    q = queue_load()
                    q["note"] = f"Queue watcher error: {type(e).__name__}: {e}"
                    queue_save(q)
            except Exception:
                pass
        time.sleep(3)


def queue_edit(body):
    op = body.get("op")
    with QLOCK:
        q = queue_load()
        if op == "add":
            f = os.path.basename(safe_file(GC, body.get("file") or "", ".gcode"))
            if not os.path.exists(os.path.join(GC, f)):
                raise Fail(f"No such job: {f}")
            q["items"].append({"id": os.urandom(4).hex(), "file": f})
            msg = f"Added {f} to the queue ({len(q['items'])} waiting)."
        elif op in ("remove", "up", "down"):
            i = next((k for k, it in enumerate(q["items"]) if it["id"] == body.get("id")), None)
            if i is None:
                raise Fail("That job is no longer in the queue")
            if op == "remove":
                msg = f"Removed {q['items'].pop(i)['file']} from the queue."
            else:
                k = i - 1 if op == "up" else i + 1
                if 0 <= k < len(q["items"]):
                    q["items"][i], q["items"][k] = q["items"][k], q["items"][i]
                msg = "Moved."
        elif op == "clear":
            q["items"] = []
            msg = "Queue cleared."
        elif op == "start":
            if not q["items"]:
                raise Fail("The queue is empty: add jobs first")
            q["running"] = True
            st = printer_state()
            if q["current"] or not st.get("idle"):
                q["note"] = msg = ("Queue on: the next job starts when the printer is free, and waits for a knob "
                                   "click first.")
            else:
                msg = queue_start_next(q, wait_for_knob=False)   # you're at the panel: start the first one now
        elif op == "stop":
            q["running"] = False
            q["note"] = msg = ("Queue stopped: the job that is running finishes, nothing new starts."
                               if q["current"] else "Queue stopped.")
        else:
            raise Fail("Unknown queue action")
        queue_save(q)
    return msg


def tools_get():
    return {"config": toolchanger.load(), "bed": toolchanger.BED,
            "presets": {k: {"label": v["label"], "ports": [{"x": x, "dir": d} for x, d in v["ports"]]}
                        for k, v in toolchanger.PRESETS.items()}}


def tools_save(body):
    try:
        cfg = toolchanger.save(body)
    except toolchanger.Bad as e:
        raise Fail(str(e))
    used = ", ".join(f"{i + 1} {p['name'] or p['colour']}" for i, p in enumerate(cfg["ports"]) if p["colour"]) or "none"
    return (f"Saved. Pens in the slots: {used}. Designs set to “Auto swap pens” use these: regenerate them so their "
            "G-code uses the new settings.")


def tool_move(body):
    """Pick up / park one tool right now (printer homed and idle)."""
    cfg = toolchanger.load()
    i = int(num(body.get("port"), 1, len(cfg["ports"]), "Port")) - 1
    travel = pen_settings.load()["pen"]["travel_speed"]
    if body.get("move") == "pick":
        lines, msg = toolchanger.pick(cfg, i, travel), f"Picking up the tool in port {i + 1}"
    elif body.get("move") == "park":
        lines, msg = toolchanger.park(cfg, i, travel), f"Parking the tool in port {i + 1}"
    elif body.get("move") == "entrance":
        p = cfg["ports"][i]
        win = p["x"] - p["dir"] * cfg["slide"]
        lines = toolchanger.entrance(cfg, i, travel)
        msg = (f"Head at port {i + 1}'s entrance: X {win:g}, Y {cfg['y_dock'] + cfg['y_slow']:g} (just in front of the window), "
               f"waiting there" + (" (soft endstops stay off while it's outside X 0-220; the next tool move switches them back on)"
                                   if not 0 <= win <= toolchanger.BED else ""))
    else:
        raise Fail("move must be pick, park or entrance")
    cmds = [c for c in (ln.split(";", 1)[0].strip() for ln in lines) if c]
    with SEND_LOCK:
        need_idle()
        gcode_cmd(*cmds)
    return msg + f" (bed to Z {cfg['safe_z']:g} first; station moves at 100 % speed)"


def tools_test(body):
    cfg = toolchanger.load()
    ports = sorted({int(num(p, 1, len(cfg["ports"]), "Port")) for p in body.get("ports") or []})
    if not ports:
        raise Fail("Tick at least one port to test")
    args = ["toolchanger.py", "test", "--both", f"--ports={','.join(map(str, ports))}",
            f"--cycles={int(num(body.get('cycles', 1), 1, 20, 'Times each'))}",
            f"--speed={num(body.get('speed', 100), 10, 200, 'Station speed %'):g}"]
    args += (["--pause"] if body.get("pause") else []) + (["--mark"] if body.get("mark") else [])
    if body.get("random"):
        if len(ports) < 2:
            raise Fail("Random tools: tick at least 2 ports")
        args.append("--random")
    msg = run_script(args)
    if body.get("start"):
        msg += "\n" + send_job("toolchange_test_nohome.gcode" if body.get("nohome") else "toolchange_test.gcode")
    return msg


def job_info(name):
    path = safe_file(GC, name, ".gcode")
    with open(path, errors="replace") as f:
        head = "".join(next(f, "") for _ in range(40))
    return {"tools": "AUTOMATIC TOOL CHANGES" in head, "speed": file_speed(path)}


def get_settings(setup=None):
    s = pen_settings.load(setup)
    a = s["area"]
    s["pen_point"] = [a["x1"] - CORNER_INSET, a["y1"] - CORNER_INSET]
    return s


def set_setup(body):
    """Make a drawing setup (A5 card / A4 acrylic plate) the active one: every job generated from now on uses its settings."""
    name = body.get("setup")
    if name not in pen_settings.SETUPS:
        raise Fail(f"Unknown setup {name!r}")
    pen_settings.set_active(name)
    try:   # its speed limits count right away if the printer is idle
        with SEND_LOCK:
            need_idle()
            gcode_cmd(max_speed_gcode().split(" ;")[0])
    except Exception:
        pass
    return (f"Active setup: {pen_settings.SETUPS[name]}. Generate designs and calibration jobs again: "
            "G-code made for the other setup is marked as out of date.")


def put_settings(body):
    o, a, p = body.get("offset") or {}, body.get("area") or {}, body.get("pen") or {}
    setup = body.get("setup") if body.get("setup") in pen_settings.SETUPS else pen_settings.active()
    off = {"x": num(o.get("x"), -60, 60, "Offset X"), "y": num(o.get("y"), -60, 60, "Offset Y"),
           "z": num(o.get("z"), -20, 60, "Offset Z")}
    card = pen_settings.load(setup)["card"]
    area = {k: num(a.get(k), -40, 270, f"Area {k}") for k in ("x0", "y0", "x1", "y1")}
    if area["x1"] - area["x0"] < 20 or area["y1"] - area["y0"] < 20:
        raise Fail("Printable area: right must be > left and back > front (at least 20 mm)")
    if area["x0"] < card["x0"] or area["x1"] > card["x1"] or area["y0"] < card["y0"] or area["y1"] > card["y1"]:
        raise Fail(f"Printable area must stay on the {'A4 paper' if setup == 'a4' else 'card'} (X {card['x0']}-{card['x1']}, Y {card['y0']}-{card['y1']})")
    for x, y in ((area["x0"], area["y0"]), (area["x1"], area["y1"])):
        px, py = x + off["x"], y + off["y"]
        if not (pen_settings.X_MIN <= px <= pen_settings.X_MAX and pen_settings.Y_MIN <= py <= pen_settings.Y_MAX):
            raise Fail(f"With this offset, area corner X{x:g} Y{y:g} is at printer X{px:.1f} Y{py:.1f}: out of reach "
                       f"(the firmware's limits: X {pen_settings.X_MIN:g} to {pen_settings.X_MAX:g}, Y {pen_settings.Y_MIN:g} to {pen_settings.Y_MAX:g})")
    pen = {"down": num(p.get("down"), 0, 3, "Pen-down depth"), "lift": num(p.get("lift"), 0.5, 20, "Lift"),
           "draw_speed": round(num(p.get("draw_speed"), 100, 6000, "Draw speed")),
           "travel_speed": round(num(p.get("travel_speed"), 500, 9000, "Travel speed")),
           "height_cal_offset": num(p.get("height_cal_offset"), 0, 10, "Pen-height calibration offset"),
           "drag": num(p.get("drag", 0.2), 0, 10, "Drag distance"),
           "min_line": num(p.get("min_line", 0.1), 0, 50, "Shortest line"),
           "max_x": num(p.get("max_x", 200), 5, 500, "Max X speed"),
           "max_y": num(p.get("max_y", 200), 5, 500, "Max Y speed"),
           "max_z": num(p.get("max_z", 15), 1, 50, "Max Z speed")}
    pen_settings.save(offset=off, area=area, pen=pen, setup=setup)   # print speed: per design (design page), not here
    label = pen_settings.SETUPS[setup]
    if setup != pen_settings.active():
        return f"Saved for the {label} setup (not the active one: switch to it to use these settings)."
    try:   # the speed limits also count right away (jogging, homing) if the printer is idle
        with SEND_LOCK:
            need_idle()
            gcode_cmd(max_speed_gcode().split(" ;")[0])
    except Exception:
        pass
    return f"Saved for the {label} setup. Regenerate designs and calibration jobs so their G-code uses the new settings."


HOMING_BACK = 5    # G-code lines already sent that the printer may not have finished (Marlin queue: 4 + the one running)
HOMING_AHEAD = 3   # lines OctoPrint may send between our job check and the cancel


def g28_near(blob, cut, back=HOMING_BACK, ahead=HOMING_AHEAD):
    """Is there a G28 among the last `back` commands before byte `cut` of `blob` (a piece of the job file), or among
    the first `ahead` commands from `cut` on? Comments, blank lines and OctoPrint's @-commands don't count."""
    sent, coming, pos = [], [], 0
    for raw in blob.split(b"\n"):
        start, pos = pos, pos + len(raw) + 1
        cmd = raw.split(b";", 1)[0].strip().upper()
        if not cmd or cmd.startswith(b"@"):
            continue
        (sent if start < cut else coming).append(cmd)
    return any(re.match(rb"G0*28(?![0-9.])", c) for c in sent[-back:] + coming[:ahead])


def homing_maybe(job):
    """Why the printer may be homing right now (a short reason), or "" if it isn't. Looks at the job file around
    where OctoPrint is (from /api/job, read just before cancelling). When that can't be checked, say so: skipping the
    quick stop costs a few seconds of drawing, a quick stop during homing costs the connection."""
    f = (job.get("job") or {}).get("file") or {}
    pos = (job.get("progress") or {}).get("filepos")
    if not job or job.get("state") not in ("Printing", "Paused", "Pausing", "Printing from SD"):
        return "" if job else "couldn't check whether the printer is homing"
    if f.get("origin") != "local" or not f.get("path") or pos is None:
        return "couldn't check whether the printer is homing"
    start = max(0, int(pos) - 4000)
    try:
        r = urllib.request.Request(octo.URL + "/downloads/files/local/" + urllib.parse.quote(f["path"]),
                                   headers={"X-Api-Key": octo.KEY, "Range": f"bytes={start}-{int(pos) + 600}"})
        with urllib.request.urlopen(r, timeout=5) as resp:
            blob = resp.read()
            if resp.status == 200:          # no range support: we got the whole file
                blob = blob[start:int(pos) + 600]
    except Exception:
        return "couldn't check whether the printer is homing"
    if start > 0:                           # drop the partial first line
        nl = blob.find(b"\n")
        blob, start = (blob[nl + 1:], start + nl + 1) if nl >= 0 else (b"", start)
    return "the printer may be homing (G28)" if g28_near(blob, int(pos) - start) else ""


def action(a, body):
    v = body.get("value")
    if a == "pause":
        octo_call(octo.req, "POST", "/api/job", {"command": "pause", "action": "pause"}); return "Pausing"
    if a == "resume":
        octo_call(octo.req, "POST", "/api/job", {"command": "pause", "action": "resume"}); return "Resumed"
    if a == "cancel":
        try:
            job = octo_call(octo.req, "GET", "/api/job") or {}
        except Fail:
            job = {}
        octo_call(octo.req, "POST", "/api/job", {"command": "cancel"})
        # 1 Dec 2026: M410 (quick stop) drops the moves the printer has already planned (up to 16), so it stops at once
        # instead of drawing on for a few seconds. With the pen-plotter firmware (EMERGENCY_PARSER) OctoPrint sends it
        # ahead of everything else; with older firmware it is harmless, just later. The position stays known.
        # 6 Dec 2026: but NOT while the printer may be homing: M410 cuts the homing move short, Marlin sees no endstop
        # hit ("homing failed") and calls kill(), and OctoPrint disconnects ("Printer halted. kill() called!", cancel
        # 0.7 s into a job, during its first G28). Then the printer finishes homing and the planned moves, and stops.
        homing = homing_maybe(job)
        if homing:
            return (f"Cancelled, without a quick stop (M410): {homing}, and a quick stop during homing halts the "
                    "printer. It finishes the moves it already has (a few seconds), then stops. Z is usually released "
                    "on cancel: home again before the next job.")
        try:
            octo_call(octo.req, "POST", "/api/printer/command", {"commands": ["M410"]})
        except Exception:
            pass
        return "Cancelled and stopped (M410). Z is usually released on cancel: home again before the next job."
    if a == "speed":  # allowed while printing: that's the point
        pct = num(v, 10, 1000, "Speed %")
        set_speed(pct)
        return f"Speed set to {pct:g} % (Z moves stay capped by the firmware's max Z speed)"
    need_idle()
    if a == "home":
        gcode_cmd("G90", "G28", f"G1 Z{octo.HOME_DROP} F600")
        return f"Homing all axes, then the bed goes {octo.HOME_DROP} mm down"
    if a == "home_xy":
        gcode_cmd("G91", "G1 Z5 F600", "G90", "G28 X Y")
        return "Bed down 5 mm, then homing X/Y"
    if a == "jog":
        z = num(v, -20, 50, "Z step")
        gcode_cmd("G91", f"G1 Z{z:g} F300", "G90", "M114")
        return f"Z {z:+g} mm ({'bed down' if z > 0 else 'bed UP towards the tool'})"
    if a == "bed_10cm":  # fast 10 cm bed move; F6000 = as fast as the firmware's max Z speed allows
        z = 100 if v == "down" else -100 if v == "up" else None
        if z is None:
            raise Fail("bed_10cm needs value 'up' or 'down'")
        gcode_cmd("G91", f"G1 Z{z} F6000", "G90", "M114")
        return f"Bed {'down' if z > 0 else 'UP'} 10 cm at max Z speed"
    if a == "park":
        gcode_cmd("G91", "G1 Z10 F600", "G90", "G0 X220 Y220 F4000")
        return "Bed down 10 mm, head parked back-right"
    if a == "motors_off":
        gcode_cmd("M84")
        return "All motors off (Z too: the bed may sink; home before the next job)"
    raise Fail(f"Unknown action {a}")


# GET /api: the endpoints, for scripts (docs/API.md explains them; mcp_server.py offers the same to Claude)
API = {"docs": "docs/API.md", "endpoints": {
    "GET /api/folders": "all design folders with their number of designs",
    "POST /api/folders": "op: create (path) | rename (path, to) | delete (path; empty folders only)",
    "GET /api/designs": "?folder=&recursive=1: the designs (all, or those in a folder)",
    "POST /api/move": "svg or svgs, folder, create: move designs to a folder (create: make it if needed)",
    "POST /api/upload": "?name=&folder=&overwrite=1, the SVG as body",
    "GET /api/design": "?svg=: one design with its settings", "POST /api/design": "svg, config, generate: save settings",
    "POST /api/generate": "svg, only: make G-code in the background, returns a task",
    "GET /api/task": "?id=: progress of a task", "GET /api/tasks": "running tasks",
    "GET /art/<name>.svg": "a design's drawing", "GET /preview/<name>_pen_preview.png": "a design's preview",
    "POST /api/library": "svg, favourite, hidden", "POST /api/remove": "svg: remove a design (restorable)",
    "GET /api/removed": "removed designs", "POST /api/restore": "id: restore a removed design",
    "GET /api/letter/fonts": "fonts and defaults", "GET /api/letter": "?svg=: a letter's text and options",
    "POST /api/letter/preview": "params", "POST /api/letter/save": "name, params, folder, overwrite, generate",
    "GET /api/card/meta": "card items, colours, presets", "GET /api/card": "?svg=: a card's items",
    "POST /api/card/preview": "card", "POST /api/card/save": "name, card, folder, overwrite, generate",
    "GET /api/tree": "brush tree settings", "POST /api/tree/preview": "params", "POST /api/tree/save": "params, generate",
    "POST /api/tree/defaults": "params, or forget",
    "GET /api/jobs": "all G-code files", "GET /api/jobinfo": "?file=", "GET /api/plan": "?file=: what a job does, in order",
    "POST /api/send": "file: START a job now", "GET /api/queue": "the job queue",
    "POST /api/queue": "op: add (file) | remove, up, down (id) | clear | start | stop",
    "GET /api/status": "printer state", "GET /api/snapshot": "webcam picture",
    "POST /api/action": "action: pause | resume | cancel | speed (value) | home | home_xy | jog (value) | bed_10cm (value) | park | motors_off",
    "GET /api/settings": "?setup=a5|a4", "POST /api/settings": "offset, area, pen, setup",
    "POST /api/settings/setup": "setup: make a drawing setup active", "POST /api/settings/fetch_max": "read the printer's max speeds",
    "GET /api/tools": "tool station", "POST /api/tools": "save the tool station",
    "POST /api/tools/move": "port, move: pick | park | entrance", "POST /api/tools/test": "ports, cycles, speed, pause, mark, random, start, nohome",
    "POST /api/penheight": "home: MOVES to the pen-height point", "POST /api/outline": "rings, gap, dash, space, start, nohome",
    "POST /api/outline_rect": "setup, start, nohome"}}


class H(BaseHTTPRequestHandler):
    server_version = "PlotterTwist/2"

    def log_message(self, fmt, *a):
        if "/api/status" not in (a[0] if a else ""):
            sys.stderr.write("%s - %s\n" % (time.strftime("%H:%M:%S"), fmt % a))

    def send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def file(self, path, ctype):
        with open(path, "rb") as f:
            self.send(200, f.read(), ctype)

    def do_GET(self):
        p = urllib.parse.unquote(urllib.parse.urlparse(self.path).path)
        try:
            if p == "/":
                return self.send(200, PAGE, "text/html; charset=utf-8")
            if p == "/api/status":
                return self.send(200, printer_state())
            if p == "/api":
                return self.send(200, API)
            if p == "/api/folders":
                return self.send(200, folder_list())
            if p == "/api/designs":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query, keep_blank_values=True)
                return self.send(200, designs_in(q["folder"][0], q.get("recursive", ["0"])[0] == "1") if "folder" in q else designs())
            if p == "/api/jobs":
                return self.send(200, jobs())
            if p == "/api/queue":
                return self.send(200, queue_get())
            if p == "/api/settings":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self.send(200, get_settings(q.get("setup", [None])[0]))
            if p == "/api/plan":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self.send(200, plan(q.get("file", [""])[0]))
            if p == "/api/removed":
                return self.send(200, removed_list())
            if p == "/api/design":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self.send(200, get_design(q.get("svg", [""])[0]))
            if p == "/api/letter/fonts":
                return self.send(200, letter_fonts())
            if p == "/api/letter":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                svg = art_svg(q.get("svg", [""])[0])
                return self.send(200, {"params": letter.load_letter(os.path.basename(svg))})
            if p == "/api/card/meta":
                return self.send(200, card_meta())
            if p == "/api/card":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                svg = art_svg(q.get("svg", [""])[0])
                return self.send(200, {"card": xmas_card.load_card(os.path.basename(svg))})
            if p == "/api/tree":
                return self.send(200, tree_get())
            if p == "/api/tools":
                return self.send(200, tools_get())
            if p == "/api/jobinfo":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self.send(200, job_info(q.get("file", [""])[0]))
            if p == "/api/task":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self.send(200, task_info(q.get("id", [""])[0]))
            if p == "/api/tasks":
                return self.send(200, [dict(task_info(k), id=k) for k, v in list(TASKS.items()) if not v["done"]])
            if p.startswith("/art/"):
                return self.file(art_svg(p[5:]), "image/svg+xml")
            if p.startswith("/preview/"):
                return self.file(safe_file(GC, p[9:], ".png"), "image/png")
            if p == "/api/snapshot":
                img = urllib.request.urlopen(octo.URL + "/webcam/?action=snapshot", timeout=10).read()
                return self.send(200, img, "image/jpeg")
            self.send(404, {"error": "not found"})
        except Fail as e:
            self.send(400, {"error": str(e)})
        except Exception as e:
            self.send(502, {"error": f"{type(e).__name__}: {e}"})

    def do_POST(self):
        p = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(p.query)
        n = int(self.headers.get("Content-Length") or 0)
        if n > 30_000_000:
            return self.send(413, {"error": "too big"})
        raw = self.rfile.read(n) if n else b""
        try:
            if p.path == "/api/upload":
                name = re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.basename(q.get("name", [""])[0]))
                if not name.lower().endswith(".svg") or b"<svg" not in raw[:5000]:
                    raise Fail("Only SVG files")
                if design_store.find(name) is not None and q.get("overwrite", ["0"])[0] != "1":
                    raise Fail(f"{art_name(name)} already exists")
                with FOLDER_LOCK:
                    try:
                        dest = os.path.join(design_store.place(name[:-4], q.get("folder", [""])[0]), name)
                    except (ValueError, FileExistsError) as e:
                        raise Fail(str(e))
                    with open(dest, "wb") as f:
                        f.write(raw)
                return self.send(200, {"svg": name, "msg": f"Saved {art_name(name)}"})
            body = json.loads(raw or b"{}")
            if p.path == "/api/action":
                return self.send(200, {"msg": action(body.get("action"), body)})
            if p.path == "/api/letter/preview":
                return self.send(200, letter_render(body.get("params") or {}))
            if p.path == "/api/letter/save":
                return self.send(200, letter_save(body))
            if p.path == "/api/card/preview":
                return self.send(200, card_render(body.get("card") or {}))
            if p.path == "/api/card/save":
                return self.send(200, card_save(body))
            if p.path == "/api/tree/preview":
                return self.send(200, tree_preview(body))
            if p.path == "/api/tree/defaults":
                return self.send(200, tree_defaults(body))
            if p.path == "/api/tree/save":
                return self.send(200, tree_save(body))
            if p.path == "/api/tools":
                return self.send(200, {"msg": tools_save(body)})
            if p.path == "/api/tools/move":
                return self.send(200, {"msg": tool_move(body)})
            if p.path == "/api/tools/test":
                return self.send(200, {"msg": tools_test(body)})
            if p.path == "/api/send":
                return self.send(200, {"msg": send_job(body.get("file"))})
            if p.path == "/api/queue":
                return self.send(200, {"msg": queue_edit(body), "queue": queue_get()})
            if p.path == "/api/settings":
                return self.send(200, {"msg": put_settings(body)})
            if p.path == "/api/settings/setup":
                return self.send(200, {"msg": set_setup(body)})
            if p.path == "/api/settings/fetch_max":
                return self.send(200, printer_max_speeds())
            if p.path == "/api/library":
                svg = body.get("svg")
                if "favourite" in body:
                    set_flag(svg, "favourites", bool(body["favourite"]))
                if "hidden" in body:
                    set_flag(svg, "hidden", bool(body["hidden"]))
                return self.send(200, {"msg": "ok"})
            if p.path == "/api/folders":
                return self.send(200, {"msg": folder_edit(body), "folders": folder_list()})
            if p.path == "/api/move":
                return self.send(200, {"msg": move_designs(body)})
            if p.path == "/api/remove":
                return self.send(200, {"msg": remove_design(body.get("svg"))})
            if p.path == "/api/restore":
                return self.send(200, {"msg": restore_design(body.get("id"))})
            if p.path == "/api/design":
                save_design(body)
                if not body.get("generate"):
                    return self.send(200, {"msg": f"Saved settings for {body.get('svg')}"})
            if p.path in ("/api/generate", "/api/design"):
                # options come from the design's own settings file (art/<name>.design.json); a design
                # generated for the first time gets one with the defaults, so its settings are always saved
                svg = art_svg(body.get("svg"))
                if not os.path.exists(design_path(os.path.basename(svg))):
                    save_design({"svg": os.path.basename(svg), "config": dict(DESIGN_DEFAULTS)})
                only = body.get("only")
                if only:  # only some pens of the plan: <name>_pen_part(_nohome).gcode
                    nums = sorted({int(num(k, 1, 99, "Pen")) for k in only})
                    return self.send(200, {"task": start_generate(svg, ["--only", ",".join(map(str, nums))]),
                                           "msg": f"Generating pens {', '.join(map(str, nums))} of {os.path.basename(svg)} …"})
                return self.send(200, {"task": start_generate(svg, []), "msg": f"Generating {os.path.basename(svg)} …"})
            if p.path == "/api/penheight":
                out = run_script(["pen_height_calibrate.py"]) + "\n" + run_script(["pen_height_calibrate.py", "--no-home"])
                out += "\n" + send_job("pen_height_calibrate.gcode" if body.get("home", True) else "pen_height_calibrate_nohome.gcode")
                off = pen_settings.load()["pen"]["height_cal_offset"]
                out += (f"\nThe holder stops {off:g} mm above the paper at the top-right. Loosen the set screw, let the pen"
                        " tip rest on the paper, tighten. Then draw WITHOUT homing.")
                return self.send(200, {"msg": out})
            if p.path == "/api/outline_rect":
                # Settings, Drawing setup: one solid rectangle on the printable area of the ACTIVE setup
                if body.get("setup") and body["setup"] != pen_settings.active():
                    raise Fail("That setup isn't the active one: make it active first (the rectangle uses the active setup)")
                msg = run_script(["outline_calibrate.py", "--rect"]) + "\n" + run_script(["outline_calibrate.py", "--rect", "--no-home"])
                if body.get("start"):
                    msg += "\n" + send_job("outline_rect_nohome.gcode" if body.get("nohome") else "outline_rect.gcode")
                return self.send(200, {"msg": msg})
            if p.path == "/api/outline":
                args = ["outline_calibrate.py", f"--rings={int(num(body.get('rings', 5), 1, 15, 'Rectangles'))}",
                        f"--gap={num(body.get('gap', 2), 0.5, 20, 'Spacing'):g}",
                        f"--dash={num(body.get('dash', 5), 0.5, 100, 'Dash'):g}",
                        f"--space={num(body.get('space', 3), 0.5, 100, 'Gap between dashes'):g}"]
                msg = run_script(args) + "\n" + run_script(args + ["--no-home"])
                if body.get("start"):
                    msg += "\n" + send_job("outline_calibrate_nohome.gcode" if body.get("nohome") else "outline_calibrate.gcode")
                return self.send(200, {"msg": msg})
            self.send(404, {"error": "not found"})
        except Fail as e:
            self.send(400, {"error": str(e)})
        except Exception as e:
            self.send(500, {"error": f"{type(e).__name__}: {e}"})


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PlotterTwist</title>
<style>
:root{--bg:#f6f4ef;--card:#fff;--ink:#1d1d1b;--mute:#6b6a64;--line:#e2dfd6;--acc:#2f6f4f;--warn:#b5462f;--chip:#efece4}
@media (prefers-color-scheme:dark){:root{--bg:#171715;--card:#22221f;--ink:#ecebe6;--mute:#a09e95;--line:#383731;--acc:#6fbf94;--warn:#e07a62;--chip:#2c2b27}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--acc)}
header{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
header h1{font-size:17px;margin:0 8px 0 0}header h1 a{color:inherit;text-decoration:none}
#state{font-weight:600}#bar{height:6px;width:160px;background:var(--chip);border-radius:3px;overflow:hidden}#bar i{display:block;height:100%;background:var(--acc);width:0}
nav{display:flex;gap:4px;max-width:1200px;margin:0 auto;padding:12px 16px 0}
nav a{border:1px solid var(--line);border-bottom:none;border-radius:7px 7px 0 0;padding:6px 12px;color:var(--mute);text-decoration:none}nav a.on{background:var(--card);color:var(--ink);font-weight:600}
main{max-width:1200px;margin:0 auto;padding:0 16px 16px;display:grid;gap:16px}main[hidden]{display:none}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
h2{font-size:15px;margin:0 0 10px;text-transform:uppercase;letter-spacing:.04em;color:var(--mute)}
h3{font-size:14px;margin:18px 0 6px}h3:first-child{margin-top:0}
button{font:inherit;border:1px solid var(--line);background:var(--chip);color:var(--ink);border-radius:7px;padding:6px 11px;cursor:pointer}
button:hover{border-color:var(--mute)}button.go{background:var(--acc);border-color:var(--acc);color:#fff}button.bad{color:var(--warn);border-color:var(--warn)}
button:disabled{opacity:.45;cursor:not-allowed}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}.row+.row{margin-top:10px}
.top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}@media(max-width:800px){.top{grid-template-columns:1fr}}
#cam{width:100%;border-radius:8px;background:#000;min-height:120px;display:block}#cam[hidden]{display:none}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.d{border:1px solid var(--line);border-radius:9px;padding:10px;display:flex;flex-direction:column;gap:8px}
.d img{width:100%;aspect-ratio:210/148;object-fit:contain;background:#fff;border-radius:5px;border:1px solid var(--line);cursor:pointer}
.d b{word-break:break-all}.small{font-size:12.5px;color:var(--mute)}.stale{color:var(--warn)}
.star{background:none;border:none;font-size:20px;line-height:1;padding:0 2px;color:var(--mute);cursor:pointer}.star.on{color:#e0a400}
.d .dh{display:flex;align-items:flex-start;gap:6px;justify-content:space-between}.d.hid{opacity:.55}
.d .more{position:relative}.d .menu{position:absolute;right:0;top:100%;z-index:4;background:var(--card);border:1px solid var(--line);border-radius:8px;box-shadow:0 6px 20px rgba(0,0,0,.15);display:flex;flex-direction:column;min-width:150px;padding:4px}
.d .menu button{border:none;background:none;text-align:left;border-radius:5px}.d .menu button:hover{background:var(--chip)}.d .menu[hidden]{display:none}
.tag{display:inline-block;font-size:11.5px;background:var(--chip);border-radius:20px;padding:1px 8px;margin:2px 4px 0 0;color:var(--mute)}
label{font-size:13px;color:var(--mute);display:flex;flex-direction:column;gap:2px}label.in{flex-direction:row;gap:6px;align-items:center}
input[type=number]{width:84px;font:inherit;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
input[type=text]{font:inherit;font-size:13.5px;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);width:100%;min-width:110px}
input[type=color]{width:40px;height:28px;padding:0;border:1px solid var(--line);border-radius:6px;background:none}
#log{white-space:pre-wrap;font:12.5px/1.4 ui-monospace,Menlo,monospace;max-height:180px;overflow:auto;background:var(--chip);border-radius:7px;padding:8px;margin:0}
table{width:100%;border-collapse:collapse;font-size:13.5px}td{border-top:1px solid var(--line);padding:6px 4px;vertical-align:top}
#big{position:fixed;inset:0;background:rgba(0,0,0,.8);display:none;align-items:center;justify-content:center;z-index:9;padding:16px}#big img{max-width:100%;max-height:100%;background:#fff;border-radius:6px}
.map svg{width:100%;background:#fff;border-radius:6px;border:1px solid var(--line);display:block}#oprev svg,#sprev svg{max-width:560px}
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px}@media(max-width:860px){.split{grid-template-columns:1fr}}
.note{font-size:13px;color:var(--mute);margin:4px 0 0;max-width:62ch}
.nudge button{padding:3px 8px;font-size:13px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}.seg button{border:none;border-radius:0;background:transparent;padding:5px 12px}.seg button+button{border-left:1px solid var(--line)}.seg button.on{background:var(--acc);color:#fff}
/* progress */
#progs{position:fixed;right:16px;bottom:16px;z-index:12;display:flex;flex-direction:column;gap:8px;width:min(360px,calc(100vw - 32px))}
.prog{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px;box-shadow:0 6px 24px rgba(0,0,0,.18);font-size:13.5px}
.prog .pb,.d .pb{height:8px;background:var(--chip);border-radius:4px;overflow:hidden;margin:6px 0 4px}.prog .pb i,.d .pb i{display:block;height:100%;background:var(--acc);width:0;transition:width .4s}
.prog.err .pb i{background:var(--warn)}.prog .top{display:flex;justify-content:space-between;gap:8px}.prog b{word-break:break-all}
/* design page */
.dhead{gap:10px;margin-bottom:12px}.dhead h2{margin:0;text-transform:none;letter-spacing:0;color:var(--ink);font-size:18px;word-break:break-all}
.back{text-decoration:none;font-size:14px}
.chip{font-size:12px;border-radius:20px;padding:2px 10px;background:var(--chip);color:var(--mute)}.chip.ok{background:color-mix(in srgb,var(--acc) 15%,transparent);color:var(--acc)}.chip.warn{background:color-mix(in srgb,var(--warn) 14%,transparent);color:var(--warn)}
.dpage{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:22px}@media(max-width:900px){.dpage{grid-template-columns:1fr}}
.dleft{position:sticky;top:70px;align-self:start}@media(max-width:900px){.dleft{position:static}}
#dg_pic svg g.blk{transition:opacity .15s}#dg_pic svg.hl g.blk{opacity:.12}#dg_pic svg.hl g.blk.on{opacity:1}
#dg_warn{margin-top:6px;min-height:1.4em}
#sc_cv{width:100%;display:block;background:#fff;border-radius:6px;border:1px solid var(--line)}
.scrub{margin-top:8px;display:flex;flex-direction:column;gap:6px}.scrub .row{gap:6px}.scrub button{padding:4px 9px;min-width:34px}
.scrub input[type=range]{flex:1;min-width:160px}#sc_info{font-size:13px;color:var(--ink)}#sc_info .small{display:block}
.ctl{display:grid;grid-template-columns:auto 1fr;gap:10px 14px;align-items:center}.ctl>span{font-size:13px;color:var(--mute)}
input[type=range]{width:100%;accent-color:var(--acc)}
#dg_pens td{border:none;padding:3px 4px;vertical-align:middle}#dg_pens .mv{padding:0 6px;font-size:12px;margin-right:2px}#dg_pens.off{opacity:.45;pointer-events:none}
#dg_steps{list-style:none;padding:0;margin:10px 0 0;counter-reset:s}
#dg_steps li{counter-increment:s;display:grid;grid-template-columns:28px 1fr;gap:4px 8px;padding:8px 6px;border-top:1px solid var(--line);border-radius:6px}
#dg_steps li::before{content:counter(s);font-weight:600;color:var(--mute);text-align:right}
#dg_steps li.draw{cursor:pointer}#dg_steps li.draw:hover,#dg_steps li.draw.on{background:var(--chip)}
#dg_steps li .pick{margin:0 6px 0 0;vertical-align:-2px;cursor:pointer}#dg_part{margin-top:10px;padding:10px;border:1px solid var(--line);border-radius:8px}
#dg_steps li.tool{background:color-mix(in srgb,var(--acc) 8%,transparent)}
#tc_ports td{border:none;padding:3px 4px;vertical-align:middle}#tc_ports input[type=number]{width:68px}#tc_ports input[type=text]{width:100%;min-width:90px}
#tc_ports select,#tc_station,#dg_pens select{font:inherit;font-size:13.5px;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
#tc_map svg{max-width:640px}#tc_log{white-space:pre-wrap;font:12.5px/1.4 ui-monospace,Menlo,monospace;max-height:240px;overflow:auto;background:var(--chip);border-radius:7px;padding:8px;margin:10px 0 0}
.tport{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:8px;padding:5px 8px}
#dg_steps li.change{background:color-mix(in srgb,var(--warn) 10%,transparent)}
.sw{display:inline-block;width:12px;height:12px;border-radius:3px;border:1px solid var(--line);vertical-align:-1px;margin-right:6px}
.radio{display:flex;flex-direction:column;gap:6px}.radio label{flex-direction:row;gap:8px;align-items:flex-start;color:var(--ink);font-size:14px}
/* letter page */
textarea{width:100%;font:15px/1.5 system-ui,sans-serif;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);resize:vertical}
.fonts{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px}
.fonts button{background:#fff;color:#222;padding:5px 7px 4px;text-align:left;display:flex;flex-direction:column;gap:1px;border-radius:8px}
.fonts button svg{width:100%;height:30px;display:block}.fonts button span{font-size:11.5px;color:#666}
.fonts button.on{outline:2.5px solid var(--acc);outline-offset:1px}
#lt_pic svg{max-width:100%}
#lt_cols{gap:6px}#lt_lead,#lt_cols select{font:inherit;font-size:13.5px;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
.seg button:disabled{opacity:.45}
.folders{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:0 -16px 12px;padding:8px 16px;position:sticky;top:var(--hh,56px);z-index:4;background:var(--card);border-bottom:1px solid var(--line)}
.folders .crumb{border:none;background:none;padding:4px 3px;color:var(--acc)}.folders .crumb.on{color:var(--ink);font-weight:600}
.folders .drop,.folders .crumb.drop{outline:2.5px solid var(--acc);outline-offset:1px;background:color-mix(in srgb,var(--acc) 18%,transparent)}
body.drag .folders [data-p],body.drag .folders .nf{outline:1.5px dashed var(--acc);outline-offset:1px}body.drag .folders .drop{outline:2.5px solid var(--acc)!important}
.folders input,#mv_new{font:inherit;padding:5px 8px;border:1px solid var(--acc);border-radius:7px;background:var(--bg);color:var(--ink)}
.selbar{flex-basis:100%;display:flex;gap:8px;align-items:center;flex-wrap:wrap}.selbar[hidden]{display:none}
.d{position:relative}.d.sel{outline:2.5px solid var(--acc);outline-offset:-1px}.d .pick{position:absolute;left:16px;top:16px;z-index:2;background:rgba(255,255,255,.9);border-radius:6px;padding:5px;line-height:0;cursor:pointer;box-shadow:0 0 0 1px #0002}
.d .pick input{width:18px;height:18px;margin:0;cursor:pointer}
#mv_list{display:flex;flex-direction:column;gap:5px;margin:10px 0;max-height:45vh;overflow:auto}#mv_list button{text-align:left}
#undo{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:9;background:var(--ink);color:var(--bg);border-radius:9px;padding:9px 14px;display:flex;gap:12px;align-items:center}#undo[hidden]{display:none}
#undo button{background:transparent;color:inherit;border-color:currentColor}
dialog{background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:10px;padding:16px;max-width:min(92vw,420px)}dialog::backdrop{background:rgba(0,0,0,.4)}
/* christmas card page */
#cd_pic svg{max-width:100%;touch-action:none;user-select:none}
/* brush tree page */
#tr_pic svg{max-width:100%}
#tr_form .ctl{grid-template-columns:minmax(120px,auto) 1fr}#tr_form .hint{font-size:12px;color:var(--mute);grid-column:2;margin-top:-6px}
#tr_form .row{flex-wrap:nowrap}#tr_form .chg{color:var(--acc);font-weight:600}
#tr_est{font-size:13.5px;margin-top:8px;line-height:1.6}#tr_est b{font-size:15px}
#tr_form .u{min-width:46px;display:inline-block}#tr_pic.bad svg,#tr_est.bad{opacity:.35}
@media(max-width:600px){#tr_form .ctl{grid-template-columns:1fr;gap:4px}#tr_form .hint{grid-column:1;margin:0 0 8px}}
#cd_pic .hit{cursor:grab;pointer-events:all}#cd_pic .hit:active{cursor:grabbing}
.cdadd button{font-size:15px}
#cd_items{list-style:none;padding:0;margin:8px 0 0}
#cd_items li{display:flex;align-items:center;gap:6px;padding:5px 6px;border-top:1px solid var(--line);border-radius:6px;cursor:pointer}
#cd_items li.on{background:color-mix(in srgb,var(--acc) 14%,transparent)}#cd_items li .lbl{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#cd_items li button{padding:1px 7px;font-size:12.5px}
#cd_edit select{font:inherit;font-size:13.5px;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}
.pen{display:inline-flex;align-items:center;margin-right:8px}
.qthumb{display:block;width:150px;max-width:28vw;border:1px solid var(--line);border-radius:6px;background:#fff}
.qnone{height:60px;display:flex;align-items:center;justify-content:center;color:var(--mute);background:transparent}
#q_now .qthumb{width:240px;max-width:60vw;margin:4px 0 10px}#q_items td{vertical-align:top}
</style></head><body>
<header><h1><a href="#/">PlotterTwist</a></h1><span id="state">…</span><div id="bar"><i></i></div><span id="job" class="small"></span>
<span style="flex:1"></span>
<button onclick="act('pause')">Pause</button><button class="go" onclick="act('resume')">Resume</button>
<button class="bad" onclick="if(confirm('Cancel the running job? Z is usually released, so you will need to home again.'))act('cancel')">Cancel</button></header>
<nav><a id="t_control" href="#/">Control</a><a id="t_letter" href="#/letter">Letter</a><a id="t_card" href="#/card">🎄 Christmas card</a><a id="t_tree" href="#/tree">🖌 Brush tree</a><a id="t_tools" href="#/tools">🔧 Tools</a><a id="t_queue" href="#/queue">📋 Queue</a><a id="t_settings" href="#/settings">Settings <span id="t_setup" class="small"></span></a></nav>

<main id="control">
<div class="top">
<section><h2>Printer</h2>
<div class="row"><button onclick="if(confirm('Home ALL axes? G28 raises the bed to nozzle height: fine with a floating plunger and short stick-out, otherwise take the cartridge off first.'))act('home')">Home all</button>
<button onclick="act('home_xy')">Home X/Y</button><button onclick="act('park')">Park</button>
<button onclick="if(confirm('Turn all motors off? The bed may sink.'))act('motors_off')">Motors off</button></div>
<div class="row"><span class="small">Pen height:</span>
<button class="go needidle" onclick="penh(true)">Calibrate pen height</button><button class="needidle" onclick="penh(false)">…without homing</button>
<span class="small" id="ph_note"></span></div>
<div class="row"><span class="small">Speed:</span><label class="in"><input type="number" id="spd_now" step="10" min="10" max="1000"> %</label>
<button onclick="act('speed',$('#spd_now').value)">Apply now</button><span class="small">jobs start at their design's speed</span></div>
<div class="row"><span class="small">Z jog (+ = bed down):</span>
<button onclick="jog(-1)">−1</button><button onclick="jog(-0.1)">−0.1</button><button onclick="jog(0.1)">+0.1</button><button onclick="jog(1)">+1</button><button onclick="jog(10)">+10</button></div>
<div class="row"><span class="small">Bed 10 cm, max speed:</span>
<button onclick="if(confirm('Move the bed UP 10 cm at max speed? Make sure there is at least 10 cm clear between the bed and the tool.'))act('bed_10cm','up')">▲ Bed up 10 cm</button>
<button onclick="act('bed_10cm','down')">▼ Bed down 10 cm</button></div>
<div class="row"><pre id="log">Ready.</pre></div></section>
<section><h2>Camera</h2><img id="cam" alt="" hidden><div id="nocam" class="small">No camera image (OctoPrint unreachable or no webcam).</div>
<div class="row"><label class="in"><input type="checkbox" id="camon" checked> refresh every 5 s</label></div></section>
</div>

<section><h2>Designs</h2>
<div class="row" style="margin-bottom:10px"><div class="seg" id="dfilter"><button data-f="all" class="on">All</button><button data-f="fav">★ Favourites</button><button data-f="card">🎄 Christmas cards</button></div>
<label class="in"><input type="checkbox" id="showhid"> show hidden <span id="nhid"></span></label>
<span style="flex:1"></span><span class="small">Click a design to open it. Drag it onto a folder to move it.</span>
<input type="file" id="up" accept=".svg,image/svg+xml" hidden onchange="upload(this)"><button onclick="location.hash='#/card'">🎄 New Christmas card…</button><button onclick="location.hash='#/letter'">✎ New letter…</button><button onclick="up.click()">Upload SVG…</button></div>
<div class="folders" id="folders"></div>
<div class="grid" id="designs"></div>
<dialog id="mvdlg"><b id="mv_title"></b><div id="mv_list"></div>
<form class="row" onsubmit="mvNew();return false"><input id="mv_new" placeholder="New folder name" style="flex:1;min-width:150px"><button class="go">Make &amp; move</button></form>
<div class="row"><button onclick="$('#mvdlg').close()">Cancel</button></div></dialog>
<div id="undo" hidden><span></span><button onclick="undoMove()">Undo</button></div>
<details id="removedbox" style="margin-top:12px" hidden><summary class="small" style="cursor:pointer">Removed designs (<span id="nrem"></span>)</summary><table id="removed" style="margin-top:6px"></table></details></section>

<section id="outline"><h2>Outline calibration</h2>
<p class="note" style="margin:0 0 10px">Dashed rectangles: the outer one is the printable area; all are drawn at the drawing depth, with the normal lift between dashes, at the normal speeds, using the pen offset (all from <a href="#/settings">Settings</a>).</p>
<div class="row">
<label>rectangles<input type="number" id="o_rings" value="5" min="1" max="15"></label>
<label>spacing mm<input type="number" id="o_gap" value="2" step="0.5"></label>
<label>dash mm<input type="number" id="o_dash" value="5" step="0.5"></label>
<label>dash gap mm<input type="number" id="o_space" value="3" step="0.5"></label></div>
<div class="row"><div class="map" id="oprev" style="flex:1;min-width:260px"></div>
<div style="display:flex;flex-direction:column;gap:8px">
<button class="go needidle" onclick="outline(true,false)">Generate + start (homes, then pauses)</button>
<button class="needidle" onclick="outline(true,true)">Generate + start without homing</button>
<button onclick="outline(false)">Only generate</button>
<span class="small">Grey: card · red dashed: paint window<br>green: printable area · black: rectangles<br>red cross: pen-height calibration point</span></div></div></section>

<section><h2>All G-code jobs</h2><table id="jobs"></table></section>
</main>

<main id="settings" hidden>
<section><h2>Printer settings</h2>
<div class="row" id="s_setups" style="align-items:center;margin-bottom:6px"><b>Drawing setup:</b>
<label><input type="radio" name="s_setup" value="a5" onchange="pickSetup(this.value)"> A5 card</label>
<label><input type="radio" name="s_setup" value="a4" onchange="pickSetup(this.value)"> A4 acrylic plate</label>
<button id="s_activate" onclick="activateSetup()">Use this setup for drawing</button>
<button onclick="outlineRect(false)" title="Draws one solid rectangle exactly on this setup's printable area (saved settings). Homes first, then pauses for the pen.">▭ Draw rectangle on outline</button>
<button onclick="outlineRect(true)" title="The same, without homing: only if the printer is homed and the pen is on">… without homing</button>
<span class="small" id="s_active"></span></div>
<p class="note" style="margin-top:0">Each setup has its own pen offset (incl. the height: the A4 paper is ~12 mm higher), printable area and pen
settings. The <b>active</b> one is what every design, letter, card and calibration job is generated with. Switching marks G-code made for the
other setup as out of date (generate it again).</p>
<div class="split"><div>
<h3>Pen tool offset</h3>
<p class="note">Where the pen tip is, in printer mm: printer = paper position + offset. Measured brush: <span id="brush"></span>.
<b>If drawings land too far left, increase X</b> by that many mm (too far right: decrease). Too far to the front: increase Y.</p>
<div class="row">
<label>X: left / right<input type="number" id="s_ox" step="0.1"></label>
<span class="nudge"><button onclick="nudge('s_ox',-0.5)">← 0.5</button> <button onclick="nudge('s_ox',0.5)">0.5 →</button></span>
<label>Y: front / back<input type="number" id="s_oy" step="0.1"></label>
<label>Z: height<input type="number" id="s_oz" step="0.1"></label></div>
<h3>Printable area (paper mm)</h3>
<p class="note">Where pen drawings may go. Drawings are scaled to fit it; the outline calibration draws its edge.</p>
<div class="row">
<label>left X<input type="number" id="s_x0" step="0.5"></label><label>right X<input type="number" id="s_x1" step="0.5"></label>
<label>front Y<input type="number" id="s_y0" step="0.5"></label><label>back Y<input type="number" id="s_y1" step="0.5"></label></div>
<h3>Pen motion</h3>
<div class="row">
<label>pen-down depth mm<input type="number" id="s_down" step="0.1" min="0"></label>
<label>lift mm<input type="number" id="s_lift" step="0.5" min="0.5"></label>
<label>draw mm/min<input type="number" id="s_draw" step="100"></label>
<label>travel mm/min<input type="number" id="s_travel" step="250"></label></div>
<div class="row"><label>pen-height calibration: mm above paper<input type="number" id="s_hcal" step="0.1" min="0"></label>
<label>drag gaps up to mm<input type="number" id="s_drag" step="0.1" min="0"></label>
<label>skip bits shorter than mm<input type="number" id="s_minline" step="0.1" min="0"></label></div>
<div class="row"><label>max X speed mm/s<input type="number" id="s_maxx" step="10" min="5" max="500"></label>
<label>max Y speed mm/s<input type="number" id="s_maxy" step="10" min="5" max="500"></label>
<label>max Z speed mm/s<input type="number" id="s_maxz" step="1" min="1" max="50"></label>
<button onclick="fetchMax()" title="Read the max speeds stored on the printer's board (M501 + M503) and put them in the boxes">⤓ Fetch from printer</button></div>
<p class="note">Max speeds: the fastest each axis may ever move (Marlin M203), for every move of every job the panel starts,
tool changes and homing included: lower = quieter (and slower). 200 / 200 / 15 = the printer's own limits;
<i>Fetch from printer</i> puts the board's stored limits back in the boxes (then Save; the printer must be idle). For comparison,
travel 4000 mm/min = 67 mm/s and draw 1200 mm/min = 20 mm/s. Takes effect from the next job (and right away when idle);
no need to generate designs again.</p>
<p class="note">Drag: when the next line starts this close to where the last one ended, the pen stays down and draws straight there
instead of lifting (each lift is two slow Z moves). It leaves a short connecting line on the paper. 0 = always lift.<br>
Skip: lines shorter than this are left out, measured as drawn. Lines that touch count together, so short links where longer lines meet are kept; only stray marks and tiny isolated bits go. 0 = draw everything.
Each design can override both.</p>
<p class="note">The print speed % is set per design, on its design page (under Print speed).</p>
<div class="row" style="margin-top:16px"><button class="go" onclick="saveSettings()">Save settings</button><button onclick="loadSettings()">Undo changes</button>
<span class="small" id="s_src"></span></div>
</div>
<div><div class="map" id="sprev"></div>
<p class="note"><span id="s_legend">Grey: card · red dashed: paint window (frame opening)</span> · green: printable area · red cross: pen-height calibration point.
After saving, regenerate designs and calibration jobs: G-code made before uses the old numbers.</p></div></div>
</section></main>

<main id="queue" hidden>
<section><h2>📋 Queue</h2>
<p class="note">The jobs here are drawn one after the other. <b>Start queue</b> starts the first one now if the printer is
free, otherwise when the job that is running ends. Every next job starts paused: the printer's screen shows
<i>Paused: click=resume</i>. Put the next card in, then <b>click the knob</b> on the printer (or press Resume on the
Control tab). Pauses inside a job (attach the tool, pen changes) are continued with the knob the same way.
Cancelling a job stops the queue; the jobs left stay in the list.</p>
<div class="row"><button class="go" onclick="qOp('start')">▶ Start queue</button><button onclick="qOp('stop')" title="The job that is running finishes; nothing new starts">⏸ Stop queue</button><button onclick="if(confirm('Remove every job from the queue?'))qOp('clear')">Clear</button></div>
<p id="q_state" class="small"></p><p id="q_msg" class="small"></p>
<div id="q_now"></div>
<table id="q_items"></table>
<div class="row" style="margin-top:10px"><select id="q_add" style="max-width:420px"></select><button onclick="qAdd($('#q_add').value)">+ Add to queue</button></div>
</section></main>

<main id="tools" hidden>
<section><h2>🔧 Tool changer</h2>
<div class="split"><div>
<p class="note" style="margin-top:0">Fill in which pen is in which slot. A design set to <b>Auto swap pens</b> (Pens, on its page) picks
each colour's pen from its slot by itself. Such a job starts and ends with the head <b>EMPTY</b>, all tools in the station: it homes
with the head empty, picks up the first pen, swaps pens between colours, and parks the last one at the end.</p>
<h3>Station and pens</h3>
<div class="row"><label>station on the printer<select id="tc_station"></select></label>
<button onclick="tcPreset()" style="align-self:flex-end">Reset port positions</button></div>
<table id="tc_ports"></table>
<p class="note"><b>X</b>: head X with the tool parked (printer mm, head at “Y docked”). <b>Slides</b>: the way the tool slides
<i>into</i> the port from its window. <b>Pen</b>: tick it and give the pen's colour and name; “Auto swap pens” puts each design colour in the
slot whose pen has the same colour, else the same name (you can change it per design). <b>dX / dY / dZ</b>: how far this tool's pen tip is off the pen offset in
Settings (+X right, +Y back, +Z higher = draws less deep).</p>
<h3>Moves</h3>
<div class="row"><label>Y along the station<input type="number" id="tc_y_clear" step="1"></label>
<label>Y docked<input type="number" id="tc_y_dock" step="0.5"></label>
<label>slow last mm<input type="number" id="tc_y_slow" step="0.5"></label>
<label>slide mm<input type="number" id="tc_slide" step="0.5"></label></div>
<div class="row"><label>bed Z during swaps<input type="number" id="tc_safe_z" step="1"></label>
<label>docking mm/min<input type="number" id="tc_approach_f" step="50"></label>
<label>slide mm/min<input type="number" id="tc_slide_f" step="50"></label>
<label>wait ms<input type="number" id="tc_dwell_ms" step="50"></label></div>
<div class="row"><label>head reaches X from<input type="number" id="tc_x_min" step="0.5"></label>
<label>…up to X<input type="number" id="tc_x_max" step="0.5"></label>
<span class="small" id="tc_xnote" style="align-self:flex-end;max-width:52ch"></span></div>
<div class="row"><label class="in"><input type="checkbox" id="tc_home_before_park"> home before parking</label>
<label class="in"><input type="checkbox" id="tc_home_before_pick"> home before pickup</label>
<label class="in"><input type="checkbox" id="tc_home_after_pick"> home after pickup</label></div>
<p class="note">Park: bed down to the swap Z, head to “Y along the station” (a carried hook clears the parked tools), along X to the
window, forward to “Y docked” (the last “slow” mm at the docking speed), slide to the end stop, back off slowly (the lips hold
the hook, the magnets let go). Pick up: forward onto the tool at the port, wait, slide out to the window, back off.
These station moves always run at 100 % (the speed % is saved and restored around them, Marlin M220 B/R).
README values: Y along 46, docked 0, slow 13, slide 22.
Homing re-zeroes <b>X/Y only</b> (<code>G28 X Y</code>, with the bed down; never Z, which would drive the bed into the pen), so a
skipped step can't make the head miss the station.</p>
<div class="row" style="margin-top:16px"><button class="go" onclick="tcSave()">Save</button><button onclick="openTools()">Undo changes</button>
<span class="small stale" id="tc_dirty" hidden>Unsaved changes</span></div>
</div>
<div><div class="map" id="tc_map"></div>
<p class="note">Top view of the station on the front extrusion: X across, the printer's front at the bottom. Boxes: the parked tools
(filled with their pen colour), dashed: each port's window, arrow: the slide into the port.</p></div></div></section>

<section><h2>Test the tool changer</h2>
<h3>One move at a time</h3>
<p class="note">Sends the moves straight to the printer, using the <b>saved</b> settings. The printer must be idle and <b>homed</b>
(Home all on the Control tab, with the head empty). <i>Pick up</i>: head empty, tool in that port. <i>Park</i>: that port empty, its tool on the head.
<i>Go to entrance</i>: the head goes to that port's entrance, stops just in front of the window (Y docked + slow) and waits there,
so you can check by eye that the hooks line up with the window.</p>
<div class="row" id="tc_moves"></div>
<h3>Test job</h3>
<p class="note">Picks up and parks each ticked port, as often as you like. Start with the head empty and all tools in their ports.</p>
<div class="row" id="tc_tports"></div>
<div class="row"><label>times each<input type="number" id="tc_cycles" value="1" min="1" max="20"></label>
<label>station speed %<input type="number" id="tc_speed" value="50" min="10" max="200" step="10"></label>
<label class="in"><input type="checkbox" id="tc_random"> pick random tools: every pick-up is a random ticked slot, never the same one twice in a row
(times each × slots pick-ups in total)</label>
<label class="in"><input type="checkbox" id="tc_pause" checked> pause after every pick-up and park, so you can look</label>
<label class="in"><input type="checkbox" id="tc_mark"> draw a test mark with each tool (10 mm square + port-number ticks)</label></div>
<div class="row"><button class="go needidle" onclick="tcTest(true,false)">Generate + start (homes, head EMPTY)</button>
<button class="needidle" onclick="tcTest(true,true)">…without homing</button><button onclick="tcTest(false)">Only generate</button></div>
<pre id="tc_log" hidden></pre>
</section></main>

<main id="design" hidden>
<section>
<div class="row dhead"><a class="back" href="#/">← All designs</a><button class="star" id="dg_star" title="Favourite" onclick="dgFav()">☆</button><h2 id="dg_title"></h2><span id="dg_state" class="chip"></span>
<a id="dg_card" hidden><button style="font-size:13px;padding:3px 9px">🎄 Edit card</button></a><a id="dg_letter" hidden><button style="font-size:13px;padding:3px 9px">✎ Edit letter</button></a><button id="dg_hide" onclick="dgHide()" style="font-size:13px;padding:3px 9px"></button><button class="bad" onclick="dgRemove()" style="font-size:13px;padding:3px 9px">Remove…</button>
<span style="flex:1"></span><span id="dg_dirty" class="small stale" hidden>Unsaved changes</span>
<button onclick="dgSave(false)">Save</button><button class="go" id="dg_gen" onclick="dgSave(true)">Save &amp; generate</button><span id="dg_draw" class="row"></span></div>
<div class="dpage">
<div class="dleft">
<div class="row" style="margin-bottom:8px"><div class="seg"><button id="v_place" class="on" onclick="dgView('place')">Placement</button><button id="v_gcode" onclick="dgView('gcode')">G-code result</button></div>
<span class="small" id="dg_viewnote"></span></div>
<div id="dg_pic" class="map"></div>
<div id="dg_warn" class="small"></div>
</div>
<div class="dright">
<h3>Size and position</h3>
<div class="ctl">
<span>Size</span><div class="row" style="flex-wrap:nowrap"><input type="range" id="dg_size" min="5" max="300" step="1"><label class="in"><input type="number" id="dg_size_n" min="1" max="1000" step="1" style="width:70px"> %</label></div>
<span></span><span class="small">100 % = as big as fits. Bigger (or moved off the edge) is fine: whatever is outside the printable area is cut off and not drawn.</span>
<span>Rotate</span><div class="seg" id="dg_rot"><button data-r="0">0°</button><button data-r="90">90°</button><button data-r="180">180°</button><button data-r="270">270°</button></div>
<span>Move</span><div class="row">
 <label class="in">X <input type="number" id="dg_sx" step="0.5" style="width:70px"> mm</label><span class="nudge"><button onclick="dgNudge('dg_sx',-1)">←</button><button onclick="dgNudge('dg_sx',1)">→</button></span>
 <label class="in">Y <input type="number" id="dg_sy" step="0.5" style="width:70px"> mm</label><span class="nudge"><button onclick="dgNudge('dg_sy',1)">↑</button><button onclick="dgNudge('dg_sy',-1)">↓</button></span>
 <button onclick="$('#dg_sx').value=0;$('#dg_sy').value=0;dgChanged()">Centre</button></div>
<span>Margin</span><label class="in"><input type="number" id="dg_margin" step="0.5" min="0" placeholder="auto" style="width:70px"> mm inside the printable area</label>
</div>
<h3>Pen lifts</h3>
<label class="in"><span style="color:var(--ink);font-size:14px">Drag gaps up to</span> <input type="number" id="dg_drag" step="0.1" min="0" style="width:70px"> mm without lifting</label>
<p class="note" id="dg_dragnote"></p>
<h3>Short lines</h3>
<label class="in"><span style="color:var(--ink);font-size:14px">Skip bits shorter than</span> <input type="number" id="dg_minline" step="0.1" min="0" style="width:70px"> mm</label>
<p class="note" id="dg_minnote"></p>
<h3>Print speed</h3>
<label class="in"><input type="number" id="dg_speed" step="10" min="10" max="1000" style="width:70px"> %</label>
<p class="note">Written into this design's G-code (M220), so the job runs at this speed whoever starts it. 100 % = the draw and travel speeds in Settings.
Pen lifts stay limited by the Ender's max Z speed; tool-station moves always run at 100 %. During a job you can still change it on the Control tab.</p>
<h3>Line order</h3>
<div class="radio">
<label><input type="radio" name="dg_order" id="dg_ord_svg" value="svg"><span>As in the SVG<br><span class="small">Best for files already optimised (e.g. by vpype linesort).</span></span></label>
<label><input type="radio" name="dg_order" id="dg_ord_nn" value="nn"><span>Nearest line next (greedy)<br><span class="small">Always draws the closest line next, either way round, from the back-left corner. Much less travel for unsorted SVGs.</span></span></label></div>
<h3>Pens</h3>
<div class="seg" id="dg_penmode"><button data-m="one">✒ All one pen</button><button data-m="manual">✋ Manually swap pens</button><button data-m="auto">🔧 Auto swap pens</button></div>
<p class="note" id="dg_pennote"></p>
<table id="dg_pens"></table>
<h3>Plan</h3>
<div id="dg_sum" class="small"></div><ol id="dg_steps"></ol><div id="dg_part" hidden></div>
</div></div></section></main>

<main id="letter" hidden>
<section>
<div class="row dhead"><a class="back" href="#/">← All designs</a><h2 id="lt_title">New letter</h2><span id="lt_state" class="chip" hidden></span>
<span style="flex:1"></span><span id="lt_dirty" class="small stale" hidden>Not saved</span>
<label class="in">Name <input type="text" id="lt_name" style="width:170px" placeholder="letter_alex"></label>
<button onclick="ltSave(false)">Save</button><button class="go" id="lt_gen" onclick="ltSave(true)">Save &amp; generate</button></div>
<div class="dpage">
<div class="dleft"><div id="lt_pic" class="map"></div>
<div id="lt_info" class="small" style="margin-top:6px"></div><div id="lt_warn" class="small stale"></div>
<p class="note">Green: printable area · light dashes: your margin. Saved letters become a design: open it to generate, check the line order and draw.</p></div>
<div class="dright">
<h3>Text</h3>
<textarea id="lt_text" rows="10" spellcheck="true"></textarea>
<p class="note">A blank line leaves a gap. Start a line with <code>&gt;&gt;</code> to put it on the right (for <i>Love, Roland</i>), with <code>^^</code> to centre it.</p>
<h3>Handwriting</h3>
<div id="lt_fonts" class="fonts"></div>
<h3>Pen colours</h3>
<div class="ctl">
<span>Colours</span><div class="row" id="lt_cols"></div>
<span>Change pen</span><div class="seg" id="lt_every"><button data-v="1">Every line</button><button data-v="2">Every two lines</button></div>
<span>Start at line</span><div class="row"><input type="number" id="lt_from" min="1" max="999" step="1" style="width:60px">
 <label class="in" id="lt_leadw">lines before it in <select id="lt_lead"></select></label></div>
</div>
<p class="note">A line is what you typed up to an Enter: if it wraps on the card, the wrapped part keeps its colour, and blank lines don't count. With red and green: line 1 red, line 2 green, line 3 red, and so on. <i>Start at line 2</i> keeps line 1 (e.g. <i>Dear Gemma,</i>) in its own pen and starts the turns at line 2. One colour = the whole letter with one pen, no pen changes. With more, the design draws one colour at a time and pauses (or swaps pens from the tool station) in between.</p>
<h3>Size and layout</h3>
<div class="ctl">
<span>Letter size</span><div class="row" style="flex-wrap:nowrap"><input type="range" id="lt_size" min="2" max="40" step="0.1"><label class="in"><input type="number" id="lt_size_n" min="1" max="80" step="0.1" style="width:70px"> mm</label></div>
<span>Line spacing</span><div class="row" style="flex-wrap:nowrap"><input type="range" id="lt_spacing" min="60" max="220" step="1"><label class="in"><input type="number" id="lt_spacing_n" min="50" max="300" style="width:70px"> %</label></div>
<span>Word spacing</span><div class="row" style="flex-wrap:nowrap"><input type="range" id="lt_wspace" min="50" max="250" step="1"><label class="in"><input type="number" id="lt_wspace_n" min="30" max="400" style="width:70px"> %</label></div>
<span>Letter spacing</span><div class="row" style="flex-wrap:nowrap"><input type="range" id="lt_lspace" min="-1" max="3" step="0.05"><label class="in"><input type="number" id="lt_lspace_n" min="-2" max="10" step="0.05" style="width:70px"> mm</label></div>
<span>Align</span><div class="seg" id="lt_align"><button data-v="left">Left</button><button data-v="centre">Centre</button><button data-v="right">Right</button><button data-v="justify">Justify</button></div>
<span>Direction</span><div class="seg" id="lt_rotate"><button data-v="0" title="Lines run left to right across the card">Upright</button><button data-v="90" title="Turned a quarter turn clockwise: lines run top to bottom, read with the card's right edge up">Sideways ↻</button><button data-v="-90" title="Turned a quarter turn anticlockwise: lines run bottom to top, read with the card's left edge up">Sideways ↺</button></div>
<span>On the card</span><div class="seg" id="lt_valign"><button data-v="top">Top</button><button data-v="middle">Middle</button></div>
<span>Margin</span><div class="row"><label class="in"><input type="number" id="lt_margin" min="0" max="40" step="0.5" style="width:70px"> mm</label>
 <label class="in" style="margin-left:10px">first-line indent <input type="number" id="lt_indent" min="0" max="60" step="1" style="width:60px"> mm</label></div>
<span></span><label class="in" style="color:var(--ink);font-size:14px"><input type="checkbox" id="lt_fit"> Shrink the letters if the text doesn't fit <span class="small">(untick to go bigger than the card: whatever doesn't fit is cut off at the edge)</span></label>
</div>
<h3>Hand-written feel</h3>
<div class="ctl">
<span>Wobble</span><div class="row" style="flex-wrap:nowrap"><input type="range" id="lt_wobble" min="0" max="10" step="0.5"><span id="lt_wobble_v" class="small" style="min-width:90px"></span></div>
<span>Slant</span><div class="row" style="flex-wrap:nowrap"><input type="range" id="lt_slant" min="-15" max="15" step="0.5"><span id="lt_slant_v" class="small" style="min-width:90px"></span></div>
<span>Variation</span><div class="row"><span class="small">no. <span id="lt_seed_v"></span></span><button onclick="ltSeed()">🎲 Write it differently</button></div>
</div>
<p class="note">Wobble makes it look written rather than typeset: lines slope a little and start in slightly different places, every word gets its own tiny size, angle and height change, and the page gets a soft, uneven flow. Joined-up scripts stay joined. Each variation number always gives the same result, so what you see is what gets drawn.</p>
<p class="note">Saving again rewrites the design's size and position (the letter is drawn exactly where the preview shows it).</p>
</div></div></section></main>

<main id="card" hidden>
<section>
<div class="row dhead"><a class="back" href="#/">← All designs</a><h2 id="cd_title">New Christmas card</h2><span id="cd_state" class="chip" hidden></span>
<span style="flex:1"></span><span id="cd_dirty" class="small stale" hidden>Not saved</span>
<label class="in">Name <input type="text" id="cd_name" style="width:170px" placeholder="christmas_card"></label>
<button onclick="cdSave(false)">Save</button><button id="cd_gen" onclick="cdSave(true)">Save &amp; generate</button>
<button class="go needidle" id="cd_gendraw" onclick="cdSave(true,'home')" title="Save, make the G-code, show it and start drawing (homes first)">▶ Generate &amp; draw</button>
<button class="needidle" id="cd_gendraw_nh" onclick="cdSave(true,'nohome')" title="Same, but without homing: only if the printer is homed and the pen is on">▶ Generate &amp; draw, no home</button>
<span id="cd_draw" class="row"></span></div>
<div class="dpage">
<div class="dleft">
<div class="row" style="margin-bottom:8px"><div class="seg"><button id="cv_card" class="on" onclick="cdView('card')">Card</button><button id="cv_gcode" onclick="cdView('gcode')">Generated drawing</button></div>
<span style="flex:1"></span><a id="cd_svglink" class="small" hidden download>⬇ SVG</a></div>
<div id="cd_pic" class="map"></div>
<div id="cd_res" hidden><img id="cd_resimg" alt="" style="width:100%;background:#fff;border-radius:6px;border:1px solid var(--line);cursor:zoom-in" onclick="big(this.src)">
<div id="cd_resinfo" class="small" style="margin-top:6px"></div></div>
<div id="cd_info" class="small" style="margin-top:6px"></div><div id="cd_warn" class="small"></div>
<p class="note">Drag the drawings and text to move them; click one to change it. Things lower in the list are drawn on top and hide the lines behind them. Green: printable area.</p></div>
<div class="dright">
<div id="cd_presets"><h3>Start from</h3><div class="row" id="cd_presetbtns"></div></div>
<h3>Add</h3>
<div class="row cdadd"><button onclick="cdAdd('tree')">🎄 Tree</button><button onclick="cdAdd('star')">⭐ Star</button><button onclick="cdAdd('snowman')">⛄ Snowman</button><button onclick="cdAdd('snowflake')">❄️ Snowflake</button><button onclick="cdAdd('bauble')">🔴 Bauble</button><button onclick="cdAdd('present')">🎁 Present</button><button onclick="cdAdd('candycane')">🍬 Candy cane</button><button onclick="cdAdd('holly')">🌿 Holly</button><button onclick="cdAdd('bell')">🔔 Bell</button><button onclick="cdAdd('gingerbread')">🍪 Gingerbread man</button><button onclick="cdAdd('dog')">🐶 Dog</button><button onclick="cdAdd('seal')">🦭 Seal</button><button onclick="cdAdd('fox')">🦊 Fox</button><button onclick="cdAdd('glider')">🐿️ Sugar glider</button><button onclick="cdAdd('text')">✎ Text</button></div>
<ul id="cd_items"></ul>
<div id="cd_edit"></div>
<h3>Hand-drawn feel</h3>
<div class="ctl">
<span>Wobble</span><div class="row" style="flex-wrap:nowrap"><input type="range" id="cd_wobble" min="0" max="10" step="0.5"><span id="cd_wobble_v" class="small" style="min-width:70px"></span></div>
<span>Variation</span><div class="row"><span class="small">no. <span id="cd_seed_v"></span></span><button onclick="cdSeed()">🎲 Draw it differently</button></div>
</div>
<p class="note">Wobble bends every drawing and the text a little, so the card looks drawn by hand. Each variation number always gives the same result.</p>
<h3>Pens</h3>
<div class="row"><div class="seg" id="cd_pens"><button data-v="multi">🎨 Multi-colour</button><button data-v="auto">🔄 Auto-swap pens</button><button data-v="single">✒ One pen</button></div>
<label class="in" id="cd_pencolw">colour <select id="cd_pencol"></select></label></div>
<p class="note" id="cd_pennote"></p>
<h3>Starting</h3>
<label class="in" style="color:var(--ink);font-size:14px"><input type="checkbox" id="cd_nopause"> No pause after homing</label>
<p class="note">Ticked: put the pen in <i>before</i> starting; the printer homes with the pen on and starts drawing straight away.
Unticked: it homes, then pauses so you can attach the pen, and you press Resume. (Pauses between pen colours stay.) Generate again after changing this.</p>
</div></div></section></main>

<main id="tree" hidden>
<section>
<div class="row dhead"><a class="back" href="#/">← Control</a><h2>🖌 Brush tree</h2><span id="tr_state" class="chip" hidden></span>
<span style="flex:1"></span><span id="tr_dirty" class="small stale" hidden>Not saved</span>
<button onclick="trDefaults()" title="Put every setting back to your defaults">Reset</button><button onclick="trSetDefaults()" title="Make the settings on this page your defaults">Save as defaults</button><button onclick="trSave(false)">Save</button>
<button class="go" id="tr_gen" onclick="trSave(true)">Save &amp; generate</button><button class="go needidle" id="tr_paint" onclick="trPaint()">Paint…</button></div>
<div class="dpage">
<div class="dleft"><div id="tr_pic" class="map"></div>
<div id="tr_est"></div><div id="tr_warn" class="small stale"></div>
<p class="note">The fir lies along the card, tip to the right. Green: each stroke, drawn as wide as the brush should be
(full pressure at the centre line, thinning as it lifts) · orange dots: the tree outline (not painted) · red dashes: the frame opening ·
red cross: where it shows the start · thin red lines: each stroke's touch-down run-in (mostly in the air: the brush glides down
in the stroke's direction and only touches the paper near the end). Strokes are painted from the tip to the base.</p>
<p class="note">The estimate works through the G-code move by move: the Ender's Z can't go faster than ~5 mm/s, so the lifts
between strokes take most of the time and a higher speed % helps less than you'd think. Your time at the pauses (check the
start, load the brush) comes on top.</p></div>
<div class="dright" id="tr_form"></div></div></section></main>

<div id="big" onclick="this.style.display='none'"><img></div>
<div id="progs"></div>
<script>
const $=s=>document.querySelector(s);let ST={},SET=null,DS=[];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function log(t,err){const l=$('#log');l.textContent=(err?'⚠ ':'')+t;l.style.color=err?'var(--warn)':''}
async function api(path,body){const r=await fetch(path,body===undefined?{}:{method:'POST',body:typeof body==='string'||body instanceof Blob?body:JSON.stringify(body)});
 const j=await r.json().catch(()=>({error:'bad reply'}));if(!r.ok)throw new Error(j.error||r.statusText);return j}

// ---------- pages
function show(page){for(const n of['control','settings','design','letter','card','tree','tools','queue'])$('#'+n).hidden=n!==page;if(page!=='settings'&&SET&&SET.setup!==SET.active_setup){SSHOW=null;loadSettings()}$('#t_tools').classList.toggle('on',page==='tools');$('#t_queue').classList.toggle('on',page==='queue');$('#t_card').classList.toggle('on',page==='card');$('#t_tree').classList.toggle('on',page==='tree');
 $('#t_control').classList.toggle('on',page==='control');$('#t_settings').classList.toggle('on',page==='settings');$('#t_letter').classList.toggle('on',page==='letter');if(page==='settings')sprev()}
let lastHash=location.hash;
function route(){const h=location.hash||'#/';
 if(DG&&DG.dirty&&!h.startsWith('#/design/'+encodeURIComponent(DG.svg))&&!confirm('Leave this design without saving your changes?')){history.replaceState(null,'',lastHash);return}
 const lsvg=h.startsWith('#/letter')?decodeURIComponent(h.slice(9))||null:undefined;
 const csvg=h.startsWith('#/card')?decodeURIComponent(h.slice(7))||null:undefined;
 if(LT&&LT.dirty&&lsvg!==LT.svg&&!(lsvg===null&&!LT.svg)&&!confirm('Leave this letter without saving it?')){history.replaceState(null,'',lastHash);return}
 if(CD&&CD.dirty&&csvg!==CD.svg&&!(csvg===null&&!CD.svg)&&!confirm('Leave this card without saving it?')){history.replaceState(null,'',lastHash);return}
 if(TR&&TR.dirty&&h!=='#/tree'&&!confirm('Leave the tree without saving your settings?')){history.replaceState(null,'',lastHash);return}
 if(TC&&TC.dirty&&h!=='#/tools'&&!confirm('Leave the tool changer without saving your changes?')){history.replaceState(null,'',lastHash);return}
 if(h!=='#/tools'&&TC)TC.dirty=false;
 lastHash=h;if(h!=='#/tree'&&TR)TR.dirty=false;
 if(lsvg===undefined){if(LT)LT.dirty=false;LT=null}
 if(csvg===undefined){if(CD)CD.dirty=false;CD=null}
 if(h.startsWith('#/design/')){show('design');openDesign(decodeURIComponent(h.slice(9)))}
 else if(lsvg!==undefined){if(DG)DG.dirty=false;DG=null;show('letter');if(!LT||LT.svg!==lsvg)openLetter(lsvg)}
 else if(csvg!==undefined){if(DG)DG.dirty=false;DG=null;show('card');if(!CD||CD.svg!==csvg)openCard(csvg)}
 else if(h==='#/tree'){if(DG)DG.dirty=false;DG=null;show('tree');if(!TR)openTree()}
 else if(h==='#/tools'){if(DG)DG.dirty=false;DG=null;show('tools');if(!TC||!TC.dirty)openTools()}
 else if(h==='#/queue'){if(DG)DG.dirty=false;DG=null;show('queue');queue();qJobs()}
 else{if(DG)DG.dirty=false;DG=null;show(h==='#/settings'?'settings':'control');if(h!=='#/settings')designs()}window.scrollTo(0,0)}
window.addEventListener('hashchange',route);window.addEventListener('beforeunload',e=>{if((DG&&DG.dirty)||(TC&&TC.dirty)||(LT&&LT.dirty)||(CD&&CD.dirty)||(TR&&TR.dirty)){e.preventDefault();e.returnValue=''}});

// ---------- printer
async function act(a,value){try{log((await api('/api/action',{action:a,value})).msg)}catch(e){log(e.message,1)}status()}
function jog(z){if(z<0&&!confirm('Move the bed UP '+(-z)+' mm towards the tool?'))return;act('jog',z)}
function fmt(s){if(s==null)return'';s=Math.round(s);return Math.floor(s/60)+' min '+(s%60)+' s'}
async function status(){try{const s=await api('/api/status');ST=s;$('#state').textContent=s.state;$('#state').style.color=s.ok?'':'var(--warn)';
 $('#bar i').style.width=(s.completion||0)+'%';$('#job').textContent=s.file?`${s.file} · ${(s.completion||0).toFixed(0)}%`+(s.time_left?` · ${fmt(s.time_left)} left`:''):(s.error||'');
 document.querySelectorAll('.needidle').forEach(b=>b.disabled=!s.idle);document.querySelectorAll('.qbusy').forEach(b=>b.classList.toggle('go',!s.idle))}catch(e){$('#state').textContent='Server not responding'}}
function cam(){if(!$('#camon').checked||$('#control').hidden)return;const i=new Image();i.onload=()=>{$('#cam').src=i.src;$('#cam').hidden=false;$('#nocam').hidden=true};i.onerror=()=>{$('#cam').hidden=true;$('#nocam').hidden=false};i.src='/api/snapshot?t='+Date.now()}
function big(src){const b=$('#big');b.querySelector('img').src=src;b.style.display='flex'}
async function send(f,homeNote){const home=!f.includes('nohome');let tools=false,spd=100;try{const j=await api('/api/jobinfo?file='+encodeURIComponent(f));tools=j.tools;spd=j.speed||100}catch(e){}
 if(tools)homeNote='The head must be EMPTY, all tools in the station: it homes, then picks up its tools from the station by itself.';
 if(!confirm(`Start ${f} at ${spd} % speed?\n\n`+(!home&&tools?'NO homing: only if the printer is homed and the head is EMPTY (all tools in the station).':home?(homeNote||'It homes all axes, then pauses for you to attach the tool.'):'NO homing: only if the printer is homed and the tool is already on.')))return;
 try{log((await api('/api/send',{file:f})).msg);if(!$('#design').hidden)alert('Started '+f)}catch(e){log(e.message,1);if(!$('#design').hidden)alert(e.message)}status()}
// ---------- job queue
let QU=null;
async function queue(){try{QU=await api('/api/queue')}catch(e){return}qRender()}
function qRender(){const q=QU;if(!q)return;$('#t_queue').textContent='📋 Queue'+(q.items.length?` (${q.items.length})`:'');if($('#queue').hidden)return;
 $('#q_state').innerHTML=(q.running?'<b>Queue on.</b> ':'<b>Queue stopped.</b> ')+(q.current?`Now: <b>${esc(q.current.file)}</b>. `:'')+esc(q.note||'');
 $('#q_now').innerHTML=q.current&&q.current.preview?`<a href="/preview/${esc(q.current.preview)}" target="_blank" title="Open the preview"><img class="qthumb" src="/preview/${esc(q.current.preview)}" alt=""></a>`:'';
 $('#q_items').innerHTML=q.items.length?q.items.map((it,i)=>`<tr><td>${i+1}</td><td>${it.preview?`<a href="/preview/${esc(it.preview)}" target="_blank" title="Open the preview"><img class="qthumb" src="/preview/${esc(it.preview)}" alt=""></a>`:'<div class="qthumb qnone small">no preview</div>'}</td><td><b>${esc(it.file)}</b>${it.missing?' <span class="stale">file gone</span>':''}<div class="small">${(it.info||[]).map(esc).join('<br>')}</div></td>
 <td style="white-space:nowrap"><button title="Up" onclick="qOp('up','${it.id}')"${i?'':' disabled'}>↑</button><button title="Down" onclick="qOp('down','${it.id}')"${i<q.items.length-1?'':' disabled'}>↓</button><button title="Remove" onclick="qOp('remove','${it.id}')">✕</button></td></tr>`).join('')
 :'<tr><td class="small">Nothing queued: add a job below, or use “+ Queue” on a design or in All G-code jobs (Control tab).</td></tr>'}
function qMsg(t,err){log(t,err);const m=$('#q_msg');m.textContent=(err?'⚠ ':'')+t;m.style.color=err?'var(--warn)':''}
async function qOp(op,id){try{const r=await api('/api/queue',{op,id});qMsg(r.msg);QU=r.queue;qRender()}catch(e){qMsg(e.message,1)}status()}
async function qAdd(file){if(!file)return null;try{const r=await api('/api/queue',{op:'add',file});qMsg(r.msg);QU=r.queue;qRender();return r}catch(e){qMsg(e.message,1);if(!$('#design').hidden||!$('#card').hidden)alert(e.message);return null}}
async function qJobs(){try{const js=await api('/api/jobs');$('#q_add').innerHTML='<option value="">Choose a job…</option>'+js.map(j=>`<option>${esc(j.file)}</option>`).join('')}catch(e){}}
async function penh(home){const off=SET?SET.pen.height_cal_offset:1;
 if(!confirm(`Move the pen holder to the top-right of the paper, ${off} mm above it?`+(home?'\n\nIt homes all axes first: pull the pen up in the plunger (or leave it out).':'\n\nNo homing: only if the printer is homed.')))return;
 try{log((await api('/api/penheight',{home})).msg)}catch(e){log(e.message,1)}status()}

// ---------- background generation with progress (bottom-right box + on the design's card)
const WATCH={};
function progBox(id,svg){let el=document.getElementById('pg_'+id);if(!el){el=document.createElement('div');el.className='prog';el.id='pg_'+id;
 el.innerHTML=`<div class="top"><b></b><span class="pc"></span></div><div class="pb"><i></i></div><div class="small st"></div>`;el.querySelector('b').textContent='Generating '+svg;$('#progs').appendChild(el)}return el}
function cardProg(svg,pct,stage){const c=document.querySelector(`.d[data-svg="${CSS.escape(svg)}"] .cp`);if(c){c.hidden=pct==null;if(pct!=null){c.querySelector('i').style.width=pct+'%';c.querySelector('span').textContent=`${stage} · ${pct} %`}}
 if(DG&&DG.svg===svg){$('#dg_gen').disabled=pct!=null;$('#dg_gen').textContent=pct!=null?`Generating ${pct} %`:'Save & generate'}}
function watch(id,svg){if(WATCH[id])return WATCH[id];WATCH[id]=new Promise(res=>{const el=progBox(id,svg);
 const tick=async()=>{let k;try{k=await api('/api/task?id='+id)}catch(e){el.classList.add('err');el.querySelector('.st').textContent=e.message;setTimeout(()=>el.remove(),8000);delete WATCH[id];cardProg(svg,null);return res(null)}
  el.querySelector('.pb i').style.width=k.pct+'%';el.querySelector('.pc').textContent=k.pct+' %';el.querySelector('.st').textContent=`${k.stage} · ${k.elapsed} s`;cardProg(svg,k.pct,k.stage);
  if(!k.done)return setTimeout(tick,500);
  delete WATCH[id];cardProg(svg,null);
  if(k.ok){el.querySelector('.st').textContent=`Done in ${k.elapsed} s`;log(k.msg);setTimeout(()=>el.remove(),3000)}
  else{el.classList.add('err');el.querySelector('.st').textContent='Failed: '+(k.msg.split('\n').pop()||'see the log');log(k.msg||'Generation failed',1);setTimeout(()=>el.remove(),12000)}
  if(!$('#control').hidden){await designs();jobs()}if(DG&&DG.svg===svg&&!$('#design').hidden)openDesign(svg,true);res(k)};tick()});return WATCH[id]}
async function gen(svg,btn){if(btn)btn.disabled=true;try{const r=await api('/api/generate',{svg});await watch(r.task,svg)}catch(e){log(e.message,1)}if(btn)btn.disabled=false}
async function resumeTasks(){try{(await api('/api/tasks')).forEach(k=>watch(k.id,k.svg))}catch(e){}}

// ---------- designs list
async function upload(inp){const f=inp.files[0];if(!f)return;let q='/api/upload?name='+encodeURIComponent(f.name)+'&folder='+encodeURIComponent(FOLDER);
 try{log((await api(q,f)).msg)}catch(e){if(/exists/.test(e.message)&&confirm(e.message+'. Replace it?')){try{log((await api(q+'&overwrite=1',f)).msg)}catch(e2){log(e2.message,1)}}else log(e.message,1)}inp.value='';designs()}
const dlink=svg=>'#/design/'+encodeURIComponent(svg);
let DFILTER='all';
document.querySelectorAll('#dfilter button').forEach(b=>b.onclick=()=>{DFILTER=b.dataset.f;document.querySelectorAll('#dfilter button').forEach(x=>x.classList.toggle('on',x===b));drawDesigns()});
$('#showhid').onchange=()=>drawDesigns();
// folders: FOLDER is the open one ('' = art/ itself); names go in data- attributes, never in onclick code
let FS=[],FOLDER=localStorage.getItem('folder')||'';
const inFolder=(d,deep)=>d.folder===FOLDER||(deep&&(!FOLDER||d.folder.startsWith(FOLDER+'/')));
function openFolder(p){FOLDER=p;localStorage.setItem('folder',p);drawDesigns()}
$('#folders').onclick=e=>{const b=e.target.closest('[data-p]');if(b)openFolder(b.dataset.p)};
// selecting and moving: tick designs (shift = a range), drag them onto a folder, or 📁 Move
let SEL=new Set(),LASTPICK=null,DRAG=null,MOVING=[],UNDO=null,UNDOT=null;
const shown=()=>[...document.querySelectorAll('#designs .d')].map(x=>x.dataset.svg);
function pick(svg,on,range){const l=shown(),a=l.indexOf(LASTPICK),b=l.indexOf(svg);
 for(const s of range&&a>=0?l.slice(Math.min(a,b),Math.max(a,b)+1):[svg])on?SEL.add(s):SEL.delete(s);LASTPICK=svg;drawSel()}
function drawSel(){SEL=new Set([...SEL].filter(s=>DS.some(d=>d.svg===s)));
 document.querySelectorAll('#designs .d').forEach(c=>{const on=SEL.has(c.dataset.svg);c.classList.toggle('sel',on);c.querySelector('.pick input').checked=on});
 const b=$('#selbar');if(!b)return;b.hidden=!SEL.size;b.querySelector('b').textContent=`${SEL.size} selected`}
$('#designs').addEventListener('click',e=>{const p=e.target.closest('.pick');if(!p||e.target.tagName!=='INPUT')return;pick(p.closest('.d').dataset.svg,e.target.checked,e.shiftKey)});
$('#designs').addEventListener('dragstart',e=>{const c=e.target.closest('.d');if(!c)return;const s=c.dataset.svg;DRAG=SEL.has(s)?[...SEL]:[s];
 e.dataTransfer.effectAllowed='move';e.dataTransfer.setData('text/plain',DRAG.join('\n'));setTimeout(()=>document.body.classList.add('drag'))});
document.addEventListener('dragend',()=>{DRAG=null;document.body.classList.remove('drag');document.querySelectorAll('.drop').forEach(x=>x.classList.remove('drop'))});
const dropOn=e=>DRAG&&e.target.closest&&e.target.closest('#folders [data-p],#folders .nf');
$('#folders').addEventListener('dragover',e=>{const b=dropOn(e);document.querySelectorAll('.drop').forEach(x=>x!==b&&x.classList.remove('drop'));if(b){e.preventDefault();b.classList.add('drop')}});
$('#folders').addEventListener('dragleave',e=>{if(!$('#folders').contains(e.relatedTarget))document.querySelectorAll('.drop').forEach(x=>x.classList.remove('drop'))});
$('#folders').addEventListener('drop',e=>{const b=dropOn(e);if(!b)return;e.preventDefault();const l=DRAG;if(b.dataset.p!==undefined)moveTo(l,b.dataset.p);else newFolder(l)});
async function moveTo(svgs,folder,create){const from={};for(const s of svgs){const d=DS.find(x=>x.svg===s);if(d&&d.folder!==folder)(from[d.folder]=from[d.folder]||[]).push(s)}
 if(!Object.keys(from).length)return true;
 try{const m=(await api('/api/move',{svgs,folder,create:!!create})).msg;log(m);svgs.forEach(s=>SEL.delete(s));await designs();
  UNDO={from,made:create&&folder};$('#undo span').textContent=m;$('#undo').hidden=false;clearTimeout(UNDOT);UNDOT=setTimeout(()=>$('#undo').hidden=true,10000);return true}
 catch(e){alert(e.message);await designs();return false}}
async function undoMove(){const u=UNDO;UNDO=null;$('#undo').hidden=true;if(!u)return;
 try{for(const[f,svgs]of Object.entries(u.from))log((await api('/api/move',{svgs,folder:f})).msg);if(u.made)await api('/api/folders',{op:'delete',path:u.made})}catch(e){alert(e.message)}designs()}
new ResizeObserver(()=>document.documentElement.style.setProperty('--hh',document.querySelector('header').offsetHeight+'px')).observe(document.querySelector('header'));
function drawFolders(){if(FOLDER&&!FS.some(f=>f.path===FOLDER))FOLDER='';
 const parts=FOLDER?FOLDER.split('/'):[],pre=FOLDER?FOLDER+'/':'';
 const subs=FS.filter(f=>f.path&&f.path.startsWith(pre)&&!f.path.slice(pre.length).includes('/'));
 $('#folders').innerHTML=`<button class="crumb${FOLDER?'':' on'}" data-p="">Designs</button>`+parts.map((x,i)=>`<span class="small">/</span><button class="crumb${i===parts.length-1?' on':''}" data-p="${esc(parts.slice(0,i+1).join('/'))}">${esc(x)}</button>`).join('')
  +'<span style="width:8px"></span>'+subs.map(f=>`<button class="fold" data-p="${esc(f.path)}">📁 <b>${esc(f.name)}</b> <span class="small">${f.total}</span></button>`).join('')
  +`<button class="nf" onclick="newFolder()" title="Click, or drop designs here to put them in a new folder">+ New folder</button>`+(FOLDER?`<button onclick="renameFolder()">Rename…</button>${FS.some(f=>f.path===FOLDER&&!f.total)&&!subs.length?'<button onclick="deleteFolder()">Delete empty folder</button>':''}`:'')
  +`<span class="selbar" id="selbar" hidden><b></b><button class="go" onclick="moveDialog([...SEL])">📁 Move to…</button><button onclick="shown().forEach(s=>SEL.add(s));drawSel()">Select all here</button><button onclick="SEL.clear();drawSel()">Clear</button></span>`
  +(FS.length<2?'<span class="small">Make a folder, then drag designs onto it.</span>':'')}
async function folderOp(o,then){try{const r=await api('/api/folders',o);log(r.msg);FS=r.folders;if(then!=null)FOLDER=then;localStorage.setItem('folder',FOLDER);await designs();return true}catch(e){alert(e.message);return false}}
const inHere=n=>(FOLDER?FOLDER+'/':'')+n.trim();
// the button turns into a name field: Enter makes the folder (and moves `svgs`, dropped on the button, into it)
function newFolder(svgs){const b=$('#folders .nf');if(!b)return;const f=document.createElement('input');let done=false;
 f.placeholder=svgs?`Folder for ${svgs.length} design${svgs.length>1?'s':''}, then Enter`:'Folder name, then Enter';f.style.width='230px';b.replaceWith(f);f.focus();
 const end=async ok=>{if(done)return;done=true;const n=f.value.trim();if(!ok||!n)return drawDesigns();
  if(!(svgs?await moveTo(svgs,inHere(n),!FS.some(x=>x.path===inHere(n))):await folderOp({op:'create',path:inHere(n)})))drawDesigns()};
 f.onkeydown=e=>{if(e.key==='Enter')end(true);if(e.key==='Escape')end(false)};f.onblur=()=>end(true)}
async function renameFolder(){const up=FOLDER.split('/').slice(0,-1).join('/'),n=prompt('New name:',FOLDER.split('/').pop());if(!n||!n.trim())return;
 const to=(up?up+'/':'')+n.trim();if(to!==FOLDER)await folderOp({op:'rename',path:FOLDER,to},to)}
async function deleteFolder(){await folderOp({op:'delete',path:FOLDER},FOLDER.split('/').slice(0,-1).join('/'))}
function moveDialog(svgs){if(!svgs.length)return;MOVING=svgs;const d=svgs.length===1&&DS.find(x=>x.svg===svgs[0]),at=svgs.map(s=>(DS.find(x=>x.svg===s)||{}).folder);
 $('#mv_title').textContent=`Move ${d?d.stem:svgs.length+' designs'} to:`;
 $('#mv_list').innerHTML=FS.filter(f=>!at.every(x=>x===f.path)).map(f=>`<button data-p="${esc(f.path)}">📁 ${f.path?esc(f.path):'Designs (no folder)'}</button>`).join('');
 $('#mv_new').value='';$('#mv_new').placeholder='New folder name'+(FOLDER?` (in ${FOLDER})`:'');$('#mvdlg').showModal();if(FS.length<2)$('#mv_new').focus()}
$('#mv_list').onclick=e=>{const b=e.target.closest('[data-p]');if(!b)return;$('#mvdlg').close();moveTo(MOVING,b.dataset.p)};
async function mvNew(){const n=$('#mv_new').value.trim();if(!n)return;if(await moveTo(MOVING,inHere(n),!FS.some(x=>x.path===inHere(n))))$('#mvdlg').close()}
async function designs(){[DS,FS]=await Promise.all([api('/api/designs'),api('/api/folders')]);drawDesigns();removed();if(CD&&!$('#card').hidden)cdState()}
async function libSet(svg,o){try{await api('/api/library',Object.assign({svg},o))}catch(e){log(e.message,1)}}
async function toggleFav(svg){const d=DS.find(x=>x.svg===svg);if(!d)return;d.fav=!d.fav;drawDesigns();await libSet(svg,{favourite:d.fav});designs()}
async function toggleHide(svg){const d=DS.find(x=>x.svg===svg);if(!d)return;d.hidden=!d.hidden;drawDesigns();await libSet(svg,{hidden:d.hidden});log(`${d.stem} ${d.hidden?'hidden':'shown again'}`);designs()}
async function removeDesign(svg){const d=DS.find(x=>x.svg===svg)||{stem:svg};
 if(!confirm(`Remove ${d.stem}?\n\nIts SVG, settings, G-code and preview are moved to art/_removed/ (not deleted). You can restore it under “Removed designs”.`))return false;
 try{log((await api('/api/remove',{svg})).msg);await designs();return true}catch(e){alert(e.message);return false}}
async function removed(){let r=[];try{r=await api('/api/removed')}catch(e){}$('#removedbox').hidden=!r.length;$('#nrem').textContent=r.length;
 $('#removed').innerHTML=r.map(x=>`<tr><td><b>${esc(x.svg)}</b><div class="small">removed ${esc(x.removed||'')} · ${x.files} file(s) · art/_removed/${esc(x.id)}/</div></td>
 <td><button onclick="restore('${esc(x.id)}')">Restore</button></td></tr>`).join('')}
async function restore(id){try{log((await api('/api/restore',{id})).msg);designs()}catch(e){alert(e.message)}}
function menu(btn){const m=btn.nextElementSibling;const open=m.hidden;document.querySelectorAll('.d .menu').forEach(x=>x.hidden=true);m.hidden=!open}
document.addEventListener('click',e=>{if(!e.target.closest('.more'))document.querySelectorAll('.d .menu').forEach(x=>x.hidden=true)});
function drawDesigns(){drawFolders();const deep=DFILTER!=='all',nh=DS.filter(d=>d.hidden&&inFolder(d,deep)).length;$('#nhid').textContent=nh?`(${nh})`:'';
 const show=DS.filter(d=>inFolder(d,deep)&&(DFILTER==='all'||(DFILTER==='fav'&&d.fav)||(DFILTER==='card'&&d.card))&&($('#showhid').checked||!d.hidden));
 $('#designs').innerHTML=show.length?show.map(d=>{
 const img=d.preview?`/preview/${encodeURIComponent(d.preview)}?t=${Date.now()}`:`/art/${encodeURIComponent(d.svg)}`;
 return `<div class="d${d.hidden?' hid':''}" draggable="true" data-svg="${esc(d.svg)}"><label class="pick" title="Select (shift-click for a range)"><input type="checkbox"></label><a href="${dlink(d.svg)}" draggable="false"><img src="${img}" draggable="false" title="Click to open, drag onto a folder to move"></a>
 <div class="dh"><a href="${dlink(d.svg)}" draggable="false" style="color:inherit;text-decoration:none"><b>${esc(d.stem)}</b>${d.hidden?' <span class="tag">hidden</span>':''}</a>
 <span class="row" style="flex-wrap:nowrap;gap:2px"><button class="star${d.fav?' on':''}" title="${d.fav?'Remove from favourites':'Add to favourites'}" onclick="toggleFav('${esc(d.svg)}')">${d.fav?'★':'☆'}</button>
 <span class="more"><button class="star" title="More" onclick="menu(this)">⋯</button><span class="menu" hidden>
 <button onclick="toggleHide('${esc(d.svg)}')">${d.hidden?'Show again':'Hide'}</button><button onclick="removeDesign('${esc(d.svg)}')" style="color:var(--warn)">Remove…</button></span></span></span></div>
 <div class="small">${d.folder!==FOLDER?`📁 ${esc(d.folder||'Designs')}<br>`:''}${d.duplicates.length?`<span class="stale">Same name also in ${d.duplicates.map(x=>esc(x||'art/')).join(', ')}: rename that file to use it</span><br>`:''}${d.gcode?(d.info||[]).map(esc).join('<br>')+(d.stale?`<br><span class="stale">${esc(d.stale)}: regenerate</span>`:''):'No pen G-code yet'}
 ${(d.tags||[]).length?'<br>'+d.tags.map(x=>`<span class="tag">${esc(x)}</span>`).join(''):''}</div>
 <div class="cp" hidden><div class="pb"><i></i></div><span class="small"></span></div>
 <div class="row"><a href="${dlink(d.svg)}" draggable="false"><button>Open</button></a><button onclick="moveDialog(SEL.has('${esc(d.svg)}')?[...SEL]:['${esc(d.svg)}'])" title="Move to a folder">📁 Move</button><button onclick="gen('${esc(d.svg)}',this)">${d.gcode?'Regenerate':'Generate G-code'}</button>
 ${d.gcode?`<button class="go needidle" onclick="send('${esc(d.gcode)}')">Draw (home)</button>`:''}
 ${d.gcode_nohome?`<button class="needidle" onclick="send('${esc(d.gcode_nohome)}')">Draw, no home</button>`:''}
 ${d.gcode?`<button title="Add to the job queue (homes)" onclick="qAdd('${esc(d.gcode)}')">+ Queue</button>`:''}</div></div>`}).join('')
  :`<p class="small">${DFILTER==='fav'?'No favourites yet: click ☆ on a design.':DFILTER==='card'?'No Christmas cards yet: click 🎄 New Christmas card….':'No designs in this folder.'}${nh&&!$('#showhid').checked?` ${nh} hidden: tick “show hidden”.`:''}</p>`;drawSel();status()}
async function jobs(){const js=await api('/api/jobs');$('#jobs').innerHTML=js.map(j=>`<tr><td><b>${esc(j.file)}</b><div class="small">${(j.info||[]).map(esc).join('<br>')}</div></td>
 <td class="small" style="white-space:nowrap">${new Date(j.mtime*1000).toLocaleString([], {dateStyle:'short',timeStyle:'short'})}</td>
 <td style="white-space:nowrap"><button class="needidle" onclick="send('${esc(j.file)}')">Start</button><button title="Add to the job queue" onclick="qAdd('${esc(j.file)}')">+ Queue</button></td></tr>`).join('');status()}

// ---------- card map (outline + settings previews)
function cardMap(area,point,rings,extra){const c=SET.card,w=SET.window,H=c.y1+5,Y=y=>H-y;
 const R=(a,st)=>`<rect x="${a.x0}" y="${Y(a.y1)}" width="${a.x1-a.x0}" height="${a.y1-a.y0}" ${st}/>`;
 let s=`<svg viewBox="${c.x0-4} ${Y(c.y1)-4} ${c.x1-c.x0+8} ${c.y1-c.y0+8}">`+R(c,'fill="#fafafa" stroke="#999" stroke-width=".6"')+R(w,'fill="none" stroke="#d55" stroke-width=".5" stroke-dasharray="3 2"');
 if(!rings)s+=R(area,'fill="rgba(40,160,60,.08)" stroke="#2a2" stroke-width=".7"');
 for(const r of rings||[])s+=R(r.a,`fill="none" stroke="${r.first?'#2a2':'#111'}" stroke-width="${r.first?.6:.45}" stroke-dasharray="${r.da} ${r.sp}"`);
 if(extra)s+=extra(H);
 if(point){const[x,y]=point;s+=`<g stroke="#c22" stroke-width=".8"><line x1="${x-3}" y1="${Y(y)}" x2="${x+3}" y2="${Y(y)}"/><line x1="${x}" y1="${Y(y)-3}" x2="${x}" y2="${Y(y)+3}"/></g>`}
 return s+'</svg>'}
const ov=id=>parseFloat($('#'+id).value);
function oprev(){if(!SET)return;const a=SET.area,n=ov('o_rings'),g=ov('o_gap'),rings=[];
 for(let i=0;i<n;i++){const d=i*g,r={x0:a.x0+d,y0:a.y0+d,x1:a.x1-d,y1:a.y1-d};if(r.x1-r.x0<10||r.y1-r.y0<10)break;rings.push({a:r,da:ov('o_dash'),sp:ov('o_space'),first:i===0})}
 $('#oprev').innerHTML=cardMap(a,SET.pen_point,rings)}
document.querySelectorAll('#outline input').forEach(i=>i.oninput=oprev);
async function outline(start,nohome){if(start&&!confirm(nohome?'Start WITHOUT homing? Only if the printer is homed and the pen is on.':'Start the outline? It homes all axes, then pauses for the pen.'))return;
 log('Generating outline …');try{log((await api('/api/outline',{rings:ov('o_rings'),gap:ov('o_gap'),dash:ov('o_dash'),space:ov('o_space'),start,nohome})).msg);jobs()}catch(e){log(e.message,1)}status()}

// ---------- settings
const F={s_ox:['offset','x'],s_oy:['offset','y'],s_oz:['offset','z'],s_x0:['area','x0'],s_x1:['area','x1'],s_y0:['area','y0'],s_y1:['area','y1'],
 s_down:['pen','down'],s_lift:['pen','lift'],s_draw:['pen','draw_speed'],s_travel:['pen','travel_speed'],s_hcal:['pen','height_cal_offset'],s_drag:['pen','drag'],s_minline:['pen','min_line'],
 s_maxx:['pen','max_x'],s_maxy:['pen','max_y'],s_maxz:['pen','max_z']};
let SSHOW=null;   // the setup shown on the Settings tab (default: the active one)
async function loadSettings(){SET=await api('/api/settings'+(SSHOW?'?setup='+SSHOW:''));SSHOW=SET.setup;showSetup();try{TCFG=(await api('/api/tools')).config}catch(e){}for(const[id,[g,k]]of Object.entries(F))$('#'+id).value=SET[g][k];
 const b=SET.brush_offset;$('#brush').textContent=`X ${b.x}, Y ${b.y}, Z ${b.z}`;
 $('#s_src').textContent=SET.offset_source==='pen_offset'?'':'Pen offset not saved yet: using the '+SET.offset_source+'.';
 $('#ph_note').textContent=`${SET.pen.height_cal_offset} mm above the paper, top-right`;if(!$('#spd_now').value)$('#spd_now').value=100;oprev();sprev()}
function formSettings(){const o={offset:{},area:{},pen:{},printer:{},setup:SSHOW};for(const[id,[g,k]]of Object.entries(F))o[g][k]=parseFloat($('#'+id).value);return o}
function showSetup(){for(const r of document.querySelectorAll('input[name=s_setup]'))r.checked=r.value===SET.setup;
 const act=SET.setup===SET.active_setup;$('#s_activate').hidden=act;
 $('#s_active').textContent=act?`active: ${SET.setup_label}`:`showing ${SET.setup_label} · active: ${SET.setups[SET.active_setup]}`;
 $('#t_setup').textContent='('+SET.active_setup.toUpperCase()+')';
 $('#s_legend').textContent=SET.setup==='a4'?'Grey: A4 paper on the acrylic plate · red dashed: what the head can reach':'Grey: card · red dashed: paint window (frame opening)'}
function setupDirty(){return SET&&Object.entries(F).some(([id,[g,k]])=>parseFloat($('#'+id).value)!==SET[g][k])}
async function pickSetup(v){if(setupDirty()&&!confirm('Show the other setup without saving your changes?')){showSetup();return}SSHOW=v;await loadSettings()}
async function outlineRect(nohome){const a=SET.area;
 if(SET.setup!==SET.active_setup){if(!confirm(`${SET.setup_label} isn't the active setup. Make it the active one and draw its outline?`))return;
  try{log((await api('/api/settings/setup',{setup:SSHOW})).msg);await loadSettings();designs()}catch(e){alert('Not switched: '+e.message);return}}
 if(setupDirty()&&!confirm('You have unsaved changes: the rectangle uses the SAVED area and offset. Go on?'))return;
 if(!confirm(`Draw a rectangle on the printable area of the ${SET.setup_label} setup?\nX ${a.x0}–${a.x1}, Y ${a.y0}–${a.y1} (paper mm)\n\n`+
  (nohome?'WITHOUT homing: only if the printer is homed and the pen is on.':'It homes all axes (cartridge OFF), then pauses for the pen.')))return;
 log('Generating the outline rectangle …');try{log((await api('/api/outline_rect',{setup:SET.setup,start:true,nohome})).msg);jobs()}catch(e){log(e.message,1)}status()}
async function activateSetup(){if(setupDirty()&&!confirm('You have unsaved changes for this setup. Switch without saving them?'))return;
 try{const m=(await api('/api/settings/setup',{setup:SSHOW})).msg;await loadSettings();designs();alert(m)}catch(e){alert('Not switched: '+e.message)}}
function sprev(){if(!SET)return;const f=formSettings();$('#sprev').innerHTML=cardMap(f.area,[f.area.x1-5,f.area.y1-5])}
document.querySelectorAll('#settings input').forEach(i=>i.oninput=sprev);
function nudge(id,d){const i=$('#'+id);i.value=(parseFloat(i.value)+d).toFixed(1);sprev()}
async function fetchMax(){try{const r=await api('/api/settings/fetch_max',{});$('#s_maxx').value=r.max_x;$('#s_maxy').value=r.max_y;$('#s_maxz').value=r.max_z;
 log(`Printer's own max speeds: X ${r.max_x}, Y ${r.max_y}, Z ${r.max_z} mm/s (now in the boxes: Save settings to use them)`)}catch(e){alert('Not fetched: '+e.message)}}
async function saveSettings(){try{const m=(await api('/api/settings',formSettings())).msg;await loadSettings();designs();alert(m)}catch(e){alert('Not saved: '+e.message)}}

// ---------- tools tab (tool changer)
let TC=null,TCFG=null;const TCN=['y_clear','y_dock','y_slow','slide','safe_z','approach_f','slide_f','dwell_ms','x_min','x_max'],TCB=['home_before_park','home_before_pick','home_after_pick'];
async function openTools(){let r;try{r=await api('/api/tools')}catch(e){tlog(e.message,1);return}
 TC={presets:r.presets,bed:r.bed,dirty:false};TCFG=r.config;
 $('#tc_station').innerHTML=Object.entries(r.presets).map(([k,v])=>`<option value="${k}">${esc(v.label)}</option>`).join('');
 const c=r.config;$('#tc_station').value=c.station;for(const k of TCN)$('#tc_'+k).value=c[k];for(const k of TCB)$('#tc_'+k).checked=c[k]!==false;tcPorts(c.ports);tcDirty(false)}
function tcPorts(ps){$('#tc_ports').innerHTML='<tr class="small"><td>slot</td><td>X</td><td>slides in</td><td>pen</td><td></td><td>name</td><td>dX</td><td>dY</td><td>dZ</td></tr>'
 +ps.map((p,i)=>`<tr data-i="${i}"><td><b>${i+1}</b></td><td><input type="number" step="0.5" data-k="x" value="${p.x}"></td>
 <td><select data-k="dir"><option value="1"${p.dir>0?' selected':''}>→ right</option><option value="-1"${p.dir<0?' selected':''}>← left</option></select></td>
 <td><input type="checkbox" data-k="has"${p.colour?' checked':''} title="a tool with a pen is in this port"></td>
 <td><input type="color" data-k="colour" value="${esc(p.colour||'#000000')}"></td>
 <td><input type="text" data-k="name" value="${esc(p.name||'')}" placeholder="e.g. Stabilo red"></td>
 ${['dx','dy','dz'].map(k=>`<td><input type="number" step="0.1" data-k="${k}" value="${p[k]||0}" style="width:58px"></td>`).join('')}</tr>`).join('');
 $('#tc_ports').querySelectorAll('input,select').forEach(e=>e.oninput=()=>{if(['name','colour'].includes(e.dataset.k)&&(e.dataset.k==='colour'||e.value.trim()))e.closest('tr').querySelector('[data-k=has]').checked=true;tcChanged()});tcMap();tcTestUi()}
function tcRead(){const ports=[...document.querySelectorAll('#tc_ports tr[data-i]')].map(r=>{const v=k=>r.querySelector(`[data-k=${k}]`);
 return{x:+v('x').value,dir:+v('dir').value,colour:v('has').checked?v('colour').value:'',name:v('name').value,dx:+v('dx').value||0,dy:+v('dy').value||0,dz:+v('dz').value||0}});
 const o={station:$('#tc_station').value,ports};for(const k of TCN)o[k]=+$('#tc_'+k).value;for(const k of TCB)o[k]=$('#tc_'+k).checked;return o}
function tcDirty(v){if(TC)TC.dirty=v;$('#tc_dirty').hidden=!v}
function tcChanged(){tcDirty(true);tcMap();tcTestUi()}
function tcPreset(){const p=TC.presets[$('#tc_station').value],old=tcRead().ports,sl=+$('#tc_slide').value||22;
 const xs=p.ports.flatMap(q=>[q.x,q.x-q.dir*sl]);$('#tc_x_min').value=Math.min(0,...xs);$('#tc_x_max').value=Math.max(TC.bed,...xs);
 tcPorts(p.ports.map((q,i)=>Object.assign({colour:'',name:'',dx:0,dy:0,dz:0},old[i]||{},{x:q.x,dir:q.dir})));tcDirty(true)}
$('#tc_station').onchange=tcPreset;TCN.concat(TCB).forEach(k=>$('#tc_'+k).oninput=tcChanged);
function tcMap(){const c=tcRead(),B=TC.bed,sl=c.slide,lo=c.x_min,hi=c.x_max;let g='';
 g+=`<rect x="0" y="4" width="${B}" height="4" fill="#ddd"/>`+(lo<0?`<rect x="${lo}" y="4" width="${-lo}" height="4" fill="#f1c27d"/>`:'')+(hi>B?`<rect x="${B}" y="4" width="${hi-B}" height="4" fill="#f1c27d"/>`:'')
  +`<text x="${lo}" y="2" font-size="5" fill="#888">X ${lo}</text><text x="${hi}" y="2" font-size="5" fill="#888" text-anchor="end">X ${hi}: head travel</text>`;
 const outs=c.ports.filter(p=>[p.x,p.x-p.dir*sl].some(x=>x<0||x>B)).length;
 $('#tc_xnote').innerHTML=outs?`<b>${outs} slot${outs>1?'s go':' goes'} outside X 0–${B}</b> (orange): those swaps switch the soft endstops off (<code>M211 S0</code>) and back on. Check first that the head gets to X ${lo} and ${hi} without hitting anything.`:'All slots inside X 0–'+B+'.';
 g+=`<rect x="-15" y="54" width="${B+30}" height="8" fill="#eee" stroke="#ccc" stroke-width=".4"/><text x="${B/2}" y="60" font-size="5" fill="#999" text-anchor="middle">front top extrusion</text>`;
 c.ports.forEach((p,i)=>{const w=p.x-p.dir*sl,col=p.colour||'none',bad=w<lo||w>hi||p.x<lo||p.x>hi;
  g+=`<rect x="${p.x-24}" y="14" width="48" height="22" rx="2" fill="${col}" fill-opacity="${p.colour?.35:0}" stroke="${bad?'#c33':'#555'}" stroke-width=".6"/>`;
  g+=`<rect x="${w-10.5}" y="38" width="21" height="10" fill="none" stroke="${bad?'#c33':'#2f6f4f'}" stroke-dasharray="2 1.5" stroke-width=".6"/>`;
  g+=`<line x1="${w}" y1="43" x2="${p.x-p.dir*3}" y2="43" stroke="#2f6f4f" stroke-width=".7"/><path d="M${p.x} 43 l${-p.dir*4} -2.2 v4.4z" fill="#2f6f4f"/>`;
  g+=`<line x1="${p.x}" y1="36" x2="${p.x}" y2="48" stroke="#555" stroke-width=".4" stroke-dasharray="1 1"/>`;
  g+=`<text x="${p.x}" y="27" font-size="8" font-weight="700" text-anchor="middle" fill="#222">${i+1}</text>`;
  g+=`<text x="${p.x}" y="33.5" font-size="4" text-anchor="middle" fill="#444">X ${p.x}${p.name?' · '+esc(p.name):''}</text>`;
  g+=`<text x="${w}" y="53" font-size="3.6" text-anchor="middle" fill="#2f6f4f">window ${Math.round(w*10)/10}</text>`});
 $('#tc_map').innerHTML=`<svg viewBox="${Math.min(-18,lo-14)} -3 ${Math.max(B+18,hi+14)-Math.min(-18,lo-14)} 68" xmlns="http://www.w3.org/2000/svg" font-family="system-ui,sans-serif">${g}</svg>`}
function tcTestUi(){const c=tcRead(),was=new Set([...document.querySelectorAll('#tc_tports input:checked')].map(i=>+i.value)),fresh=!document.querySelector('#tc_tports input');
 const nm=(p,i)=>`<b>${i+1}</b>${p.colour?`<span class="sw" style="background:${esc(p.colour)}"></span>${esc(p.name||'')}`:'<span class="small">(no pen)</span>'}`;
 $('#tc_moves').innerHTML=c.ports.map((p,i)=>`<span class="tport">${nm(p,i)}<button class="needidle" onclick="tcMove('pick',${i+1})">Pick up</button><button class="needidle" onclick="tcMove('park',${i+1})">Park</button><button class="needidle" onclick="tcMove('entrance',${i+1})" title="Go to this port's entrance (in front of the window) and wait there">Go to entrance</button></span>`).join('');
 $('#tc_tports').innerHTML=c.ports.map((p,i)=>`<label class="in tport"><input type="checkbox" value="${i+1}"${(fresh?!!p.colour:was.has(i+1))?' checked':''}> slot ${nm(p,i)}</label>`).join('');status()}
function tlog(t,err){const l=$('#tc_log');l.hidden=false;l.textContent=(err?'⚠ ':'')+t;l.style.color=err?'var(--warn)':''}
async function tcSave(){try{const m=(await api('/api/tools',tcRead())).msg;await openTools();designs();alert(m)}catch(e){alert('Not saved: '+e.message)}}
async function tcMove(m,p){if(TC.dirty&&!confirm('You have unsaved changes: the move uses the SAVED settings. Go on?'))return;const z=TCFG?TCFG.safe_z:'';
 if(!confirm(m==='entrance'?`Go to the entrance of port ${p} and wait there?\n\nThe printer must be homed. The bed goes down to Z ${z}, the head goes to Y ${TCFG?TCFG.y_clear:''}, along X to port ${p}'s window and forward to Y ${TCFG?TCFG.y_dock+TCFG.y_slow:''}, just in front of the window. It stays there (with or without a tool on the head).`
  :m==='pick'?`Pick up the tool in port ${p}?\n\nThe printer must be homed, the head EMPTY and the tool in port ${p}. The bed goes down to Z ${z} first.`
  :`Park the tool on the head in port ${p}?\n\nThe printer must be homed and port ${p} must be empty. The bed goes down to Z ${z} first.`))return;
 try{tlog((await api('/api/tools/move',{move:m,port:p})).msg)}catch(e){tlog(e.message,1)}status()}
async function tcTest(start,nohome){if(TC.dirty&&!confirm('You have unsaved changes: the test uses the SAVED settings. Go on?'))return;
 const ports=[...document.querySelectorAll('#tc_tports input:checked')].map(i=>+i.value);if(!ports.length){tlog('Tick at least one port to test',1);return}
 const o={ports,cycles:+$('#tc_cycles').value,speed:+$('#tc_speed').value,pause:$('#tc_pause').checked,mark:$('#tc_mark').checked,random:$('#tc_random').checked,start,nohome};
 if(o.random&&ports.length<2){tlog('Random tools: tick at least 2 slots',1);return}
 if(start&&!confirm(`Start the tool-change test (slot ${ports.join(', ')}, ${o.random?`${o.cycles*ports.length} pick-ups in random order`:`${o.cycles}× each`}) at 100 % speed?\n\n`
  +'The head must be EMPTY with every tool in its port'+(nohome?', and the printer already homed.':'. It homes first.')+(o.mark?'\nA card must be in the frame for the test marks.':'')))return;
 tlog('Generating the test job …');try{tlog((await api('/api/tools/test',o)).msg);jobs()}catch(e){tlog(e.message,1)}status()}

// ---------- design page
let DG=null,VIEW='place';
function toHex(c){const x=document.createElement('canvas').getContext('2d');x.fillStyle='#000';x.fillStyle=c;return x.fillStyle}
function cssCol(c){return !c||c==='all'?'#111':c}
async function openDesign(svg,keepForm){let r;try{r=await api('/api/design?svg='+encodeURIComponent(svg))}catch(e){$('#dg_title').textContent=svg;$('#dg_warn').textContent=e.message;return}
 const wasDirty=keepForm&&DG&&DG.svg===svg&&DG.dirty;const prev=wasDirty?readForm():null;
 DG={svg,cfg:r.config,saved:r.saved,info:r.info,d:r.design,plan:null,dirty:false};
 $('#dg_title').textContent=r.design?r.design.stem:svg;
 $('#dg_star').textContent=r.design&&r.design.fav?'★':'☆';$('#dg_star').classList.toggle('on',!!(r.design&&r.design.fav));
 $('#dg_hide').textContent=r.design&&r.design.hidden?'Show again':'Hide';
 $('#dg_card').hidden=!r.card;$('#dg_card').href='#/card/'+encodeURIComponent(svg);$('#dg_letter').hidden=!r.letter;$('#dg_letter').href='#/letter/'+encodeURIComponent(svg);
 if(!r.info){$('#dg_warn').innerHTML=`<span class="stale">${esc(r.info_error||'Cannot read this SVG')}</span>`}
 fillForm(prev||r.config);if(wasDirty)setDirty(true);else setDirty(false);
 const d=r.design||{};
 const st=$('#dg_state');st.className='chip '+(!d.gcode?'':d.stale?'warn':'ok');st.textContent=!d.gcode?'No G-code yet':d.stale?d.stale:'G-code up to date';
 $('#dg_draw').innerHTML=`${d.gcode?`<button class="go needidle" onclick="dgDraw('${esc(d.gcode)}')">Draw (home)</button>`:''}${d.gcode_nohome?`<button class="needidle" onclick="dgDraw('${esc(d.gcode_nohome)}')">Draw, no home</button>`:''}${d.gcode?`<button class="qbusy" title="Add to the job queue (homes): it is drawn when the printer is free, after a knob click" onclick="dgQueue('${esc(d.gcode)}',this)">+ Add to queue</button>`:''}`;status();
 if(d.gcode){$('#dg_sum').textContent='Reading the G-code …';try{DG.plan=await api('/api/plan?file='+encodeURIComponent(d.gcode))}catch(e){$('#dg_sum').textContent=e.message}}
 renderPlan();dgView(VIEW)}
function dgQueue(f,b){if(DG.dirty&&!confirm('You have unsaved changes: the G-code does not include them. Queue it anyway?'))return;if(DG.d&&DG.d.stale&&!confirm(DG.d.stale+'. Queue the old G-code anyway?'))return;qBtn(f,b)}
function cdQueue(f,b){if(CD.dirty&&!confirm('You have unsaved changes: the G-code does not include them. Queue the saved version anyway?'))return;qBtn(f,b)}
function qBtn(f,b){qAdd(f).then(r=>{if(!r)return;b.textContent='✓ Queued ('+r.queue.items.length+' waiting)';setTimeout(()=>b.textContent='+ Add to queue',4000)})}
function dgDraw(f){if(DG.dirty&&!confirm('You have unsaved changes: the G-code does not include them. Draw anyway?'))return;if(DG.d&&DG.d.stale&&!confirm(DG.d.stale+'. Draw the old G-code anyway?'))return;send(f)}
function fillForm(c){$('#dg_size').value=$('#dg_size_n').value=c.size;setRot(c.rotate||0);$('#dg_sx').value=c.shift_x||0;$('#dg_sy').value=c.shift_y||0;
 $('#dg_margin').value=c.margin==null?'':c.margin;$('#dg_drag').value=c.drag==null?'':c.drag;$('#dg_minline').value=c.min_line==null?'':c.min_line;
 $('#dg_minline').placeholder=SET?String(SET.pen.min_line):'';$('#dg_minnote').textContent=`Measured as drawn (after scaling). Lines that touch count together, so only stray marks and tiny isolated bits are skipped. Empty = the general setting (${SET?SET.pen.min_line:0} mm), 0 = draw everything.`;
 $('#dg_drag').placeholder=SET?String(SET.pen.drag):'';$('#dg_dragnote').textContent=`Empty = the general setting (${SET?SET.pen.drag:0} mm, in Settings). 0 = always lift. Saves two slow Z moves per gap, but leaves a short connecting line.`;$('#dg_ord_nn').checked=!!c.sort;$('#dg_ord_svg').checked=!c.sort;DG.mode=penMode(c);DG.pens=JSON.parse(JSON.stringify(c.pens||{}));
 $('#dg_speed').value=c.speed||100;DG.order=normOrder(c.order||[]);renderPens()}
function defOrder(){return((DG.info&&DG.info.colours)||[]).map(x=>x.colour)}
function normOrder(o){const all=defOrder();o=o.map(c=>String(c).toLowerCase()).filter(c=>all.includes(c));return[...new Set(o),...all.filter(c=>!o.includes(c))]}
function penMove(c,d){syncPens();const o=DG.order,i=o.indexOf(c),j=i+d;if(i<0||j<0||j>=o.length)return;[o[i],o[j]]=[o[j],o[i]];renderPens();dgChanged()}
function penMode(c){return c.pen_mode||(!c.by_colour?'one':Object.values(c.pens||{}).some(p=>/^\d$/.test(String((p||{}).tool||'')))?'auto':'manual')}
function slots(){return((TCFG&&TCFG.ports)||[]).map((p,i)=>({n:String(i+1),colour:p.colour,name:p.name||p.colour})).filter(p=>p.colour)}
function guessSlot(sc,p){const S=slots(),c=toHex(p.colour||sc).toLowerCase(),n=String(p.name||'').trim().toLowerCase();
 const s=S.find(q=>q.colour===c)||(n&&S.find(q=>q.name.trim().toLowerCase()===n));return s?s.n:'manual'}
function slotOf(sc,p){const t=String(p.tool||'');return /^\d$/.test(t)&&slots().some(q=>q.n===t)?t:t==='manual'?'manual':guessSlot(sc,p)}
function syncPens(){if(!DG)return;document.querySelectorAll('#dg_pens tr[data-c]').forEach(r=>{const p=DG.pens[r.dataset.c]=DG.pens[r.dataset.c]||{};
 const ci=r.querySelector('input[type=color]'),ni=r.querySelector('input[type=text]'),si=r.querySelector('select');
 if(ci){p.colour=ci.value;p.name=ni.value}if(si)p.tool=si.value})}
function renderPens(){DG.order=normOrder(DG.order||[]);const cols=((DG.info&&DG.info.colours)||[]).slice().sort((a,b)=>DG.order.indexOf(a.colour)-DG.order.indexOf(b.colour)),m=DG.mode,S=slots();
 document.querySelectorAll('#dg_penmode button').forEach(b=>b.classList.toggle('on',b.dataset.m===m));
 $('#dg_pens').style.display=m==='one'?'none':'';
 $('#dg_pens').innerHTML=m==='one'?'':cols.map((x,i)=>{const p=DG.pens[x.colour]||{};
  const head=`<td style="white-space:nowrap"><button class="mv" title="Draw earlier" onclick="penMove('${esc(x.colour)}',-1)"${i?'':' disabled'}>↑</button><button class="mv" title="Draw later" onclick="penMove('${esc(x.colour)}',1)"${i<cols.length-1?'':' disabled'}>↓</button></td><td style="white-space:nowrap"><span class="sw" style="background:${esc(x.colour)}"></span><span class="small">${esc(x.colour)} · ${x.lines} line${x.lines==1?'':'s'}</span></td><td>→</td>`;
  if(m==='manual')return `<tr data-c="${esc(x.colour)}">${head}<td><input type="color" value="${esc(toHex(p.colour||x.colour))}"></td><td style="width:55%"><input type="text" placeholder="pen name, e.g. Stabilo red" value="${esc(p.name||'')}"></td></tr>`;
  const v=slotOf(x.colour,p),cur=S.find(q=>q.n===v);
  return `<tr data-c="${esc(x.colour)}">${head}<td><span class="sw" style="background:${esc(cur?cur.colour:'transparent')};${cur?'':'outline:1px dashed var(--mute)'}"></span></td>
  <td style="width:60%"><select>${S.map(q=>`<option value="${q.n}"${q.n===v?' selected':''}>Slot ${q.n}: ${esc(q.name)}</option>`).join('')}<option value="manual"${v==='manual'?' selected':''}>Not in the station: pause, put it on by hand</option></select></td></tr>`}).join('');
 $('#dg_pens').querySelectorAll('input,select').forEach(i=>i.oninput=()=>{syncPens();if(i.tagName==='SELECT')renderPens();dgChanged()});penNote()}
function penNote(){if(!DG)return;const m=DG.mode,n=((DG.info&&DG.info.colours)||[]).length,S=slots();
 $('#dg_pennote').innerHTML=m==='one'?(n>1?`The SVG has ${n} colours; they are all drawn with the one pen you put on.`:'One pen, put on by hand before it starts.')
  :m==='manual'?'Choose the pen for each colour. It pauses at every change so you can swap the pen by hand. Colours given the same pen are drawn as one (no change between them). Pens are drawn top to bottom: use ↑ ↓ to change the order.'
  :S.length?'Each colour gets a slot of the tool station (matched on colour, else name, from the slots filled in on the <a href="#/tools">🔧 Tools</a> tab). The printer swaps the pens by itself: start with the head empty. Colours in the same slot are drawn in one go. Pens are drawn top to bottom: use ↑ ↓ to change the order.'
  :'No pens in the station yet: fill in the slots on the <a href="#/tools">🔧 Tools</a> tab first. Until then every colour pauses for a manual change.'}
document.querySelectorAll('#dg_penmode button').forEach(b=>b.onclick=()=>{if(!DG)return;syncPens();DG.mode=b.dataset.m;renderPens();dgChanged()});
function setRot(r){document.querySelectorAll('#dg_rot button').forEach(b=>b.classList.toggle('on',+b.dataset.r===+r))}
function readForm(){syncPens();const pens={};((DG.info&&DG.info.colours)||[]).forEach(x=>{const p=DG.pens[x.colour]||{};
 pens[x.colour]={colour:toHex(p.colour||x.colour),name:p.name||'',tool:DG.mode==='auto'?slotOf(x.colour,p):String(p.tool||'auto')}});
 const rb=document.querySelector('#dg_rot button.on');return{size:+$('#dg_size_n').value,rotate:rb?+rb.dataset.r:0,shift_x:+$('#dg_sx').value||0,shift_y:+$('#dg_sy').value||0,
 margin:$('#dg_margin').value===''?null:+$('#dg_margin').value,drag:$('#dg_drag').value===''?null:+$('#dg_drag').value,min_line:$('#dg_minline').value===''?null:+$('#dg_minline').value,sort:$('#dg_ord_nn').checked,by_colour:DG.mode!=='one',pen_mode:DG.mode,pens,
 order:DG.order&&DG.order.join()!==defOrder().join()?DG.order:[],speed:+$('#dg_speed').value||100}}
function setDirty(v){if(DG)DG.dirty=v;$('#dg_dirty').hidden=!v}
function dgChanged(){setDirty(true);penNote();if(VIEW!=='place')dgView('place');else renderPlace()}
function dgNudge(id,d){const i=$('#'+id);i.value=((+i.value||0)+d).toFixed(1).replace(/\.0$/,'');dgChanged()}
$('#dg_size').oninput=()=>{$('#dg_size_n').value=$('#dg_size').value;dgChanged()};$('#dg_size_n').oninput=()=>{$('#dg_size').value=$('#dg_size_n').value;dgChanged()};
document.querySelectorAll('#dg_rot button').forEach(b=>b.onclick=()=>{setRot(b.dataset.r);dgChanged()});
['dg_sx','dg_sy','dg_margin','dg_drag','dg_minline','dg_speed','dg_ord_svg','dg_ord_nn'].forEach(id=>$('#'+id).addEventListener('input',dgChanged));
// placement: the same maths as svg_pen.py
function placement(c){const i=DG.info,base=SET.area,m=c.margin==null?(SET.area_source==='pen_area'?0:3):c.margin;
 const A={x0:base.x0+m,y0:base.y0+m,x1:base.x1-m,y1:base.y1-m};const[bx0,by0,bx1,by1]=i.bbox;const w0=bx1-bx0,h0=by1-by0,r=c.rotate%360;
 const[w,h]=r%180?[h0,w0]:[w0,h0];const s=Math.min((A.x1-A.x0)/w,(A.y1-A.y0)/h)*c.size/100;
 const fcx=(A.x0+A.x1)/2+c.shift_x,fcy=(A.y0+A.y1)/2+c.shift_y;
 return{A,s,r,cx:(bx0+bx1)/2,cy:(by0+by1)/2,fcx,fcy,box:{x0:fcx-w*s/2,x1:fcx+w*s/2,y0:fcy-h*s/2,y1:fcy+h*s/2},wmm:w*s,hmm:h*s}}
function renderPlace(){if(!DG||!DG.info||!SET)return;SC=null;const c=readForm(),P=placement(c),A=P.A,b=P.box,i=DG.info,vb=i.viewBox;
 const out=b.x0<A.x0-.01||b.x1>A.x1+.01||b.y0<A.y0-.01||b.y1>A.y1+.01;
 const img=H=>`<g transform="translate(${P.fcx} ${H-P.fcy}) scale(${P.s}) rotate(${P.r}) translate(${-P.cx} ${-P.cy})">
  <image href="/art/${encodeURIComponent(DG.svg)}" x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${vb[3]}" preserveAspectRatio="none"/></g>`;
 $('#dg_pic').innerHTML=cardMap(A,null,null,H=>`<defs><clipPath id="dg_clip"><rect x="${A.x0}" y="${H-A.y1}" width="${A.x1-A.x0}" height="${A.y1-A.y0}"/></clipPath></defs>
  ${out?`<g opacity=".15">${img(H)}</g>`:''}<g clip-path="url(#dg_clip)">${img(H)}</g>
  <rect x="${b.x0}" y="${H-b.y1}" width="${b.x1-b.x0}" height="${b.y1-b.y0}" fill="none" stroke="${out?'#e08a00':'#2a6fdb'}" stroke-width="${out?.7:.5}" stroke-dasharray="2 1.5"/>`);
 $('#dg_viewnote').textContent=`${P.wmm.toFixed(1)} × ${P.hmm.toFixed(1)} mm`;
 $('#dg_warn').innerHTML=out?`<span style="color:#b86e00">Part of the drawing is outside the printable area (green). It is cut off at the edge: the faint part is not drawn.</span>`
  :'Green: printable area · blue dashed: the drawing’s extent · red dashed: paint window.'}
function dgView(v){VIEW=v;$('#v_place').classList.toggle('on',v==='place');$('#v_gcode').classList.toggle('on',v==='gcode');stopPlay();
 if(v==='place')return renderPlace();
 if(!DG.plan){$('#dg_pic').innerHTML=cardMap(SET.area,null,null);$('#dg_warn').textContent='No G-code yet: Save & generate.';$('#dg_viewnote').textContent='';return}
 buildScrub();$('#dg_viewnote').textContent='as in the G-code file';
 $('#dg_warn').innerHTML=DG.d&&DG.d.stale?`<span class="stale">${esc(DG.d.stale)}: this is the old G-code.</span>`:''}

// ---- drawing-order scrubber (canvas: fast with thousands of lines)
let SC=null,PLAY=null;
function buildScrub(){const o=SET.offset,L=[];let drawn=0;
 DG.plan.steps.filter(s=>s.type==='draw').forEach((s,b)=>s.paths.forEach(p=>{const pts=p.map(([x,y])=>[x-o.x,y-o.y]);let len=0;
  for(let k=1;k<pts.length;k++)len+=Math.hypot(pts[k][0]-pts[k-1][0],pts[k][1]-pts[k-1][1]);drawn+=len;L.push({pts,col:cssCol(s.colour),b,label:s.label,cum:drawn})}));
 SC={L,n:L.length,pos:L.length,total:drawn,ghost:true};
 $('#dg_pic').innerHTML=`<canvas id="sc_cv"></canvas><div class="scrub">
  <div class="row"><button title="Start" onclick="scTo(0)">⏮</button><button title="Previous line" onclick="scTo(SC.pos-1)">◀</button>
  <button id="sc_play" title="Play / pause" onclick="togglePlay()" style="min-width:64px">▶ Play</button><button title="Next line" onclick="scTo(SC.pos+1)">▶</button><button title="End" onclick="scTo(SC.n)">⏭</button>
  <select id="sc_speed" title="Lines per step"><option value="1">1×</option><option value="5">5×</option><option value="25" selected>25×</option><option value="100">100×</option></select>
  <label class="in small"><input type="checkbox" id="sc_ghost" checked> show the rest faintly</label></div>
  <div class="row"><input type="range" id="sc_pos" min="0" max="${SC.n}" step="1" value="${SC.n}"></div><div id="sc_info"></div></div>`;
 $('#sc_pos').oninput=e=>{stopPlay();scTo(+e.target.value)};$('#sc_ghost').onchange=e=>{SC.ghost=e.target.checked;scDraw()};
 new ResizeObserver(()=>scDraw()).observe($('#sc_cv'));scDraw()}
function scTo(k){if(!SC)return;SC.pos=Math.max(0,Math.min(SC.n,k));const r=$('#sc_pos');if(r)r.value=SC.pos;scDraw()}
function togglePlay(){if(PLAY)return stopPlay();if(SC.pos>=SC.n)SC.pos=0;$('#sc_play').textContent='❚❚ Pause';
 PLAY=setInterval(()=>{const step=+$('#sc_speed').value;if(SC.pos>=SC.n)return stopPlay();scTo(SC.pos+step)},60)}
function stopPlay(){if(PLAY){clearInterval(PLAY);PLAY=null}const b=$('#sc_play');if(b)b.textContent='▶ Play'}
function scDraw(){const cv=$('#sc_cv');if(!cv||!SC)return;const c=SET.card,w=SET.window,a=SET.area,pad=4;
 const W=cv.clientWidth,dpr=window.devicePixelRatio||1,sx=W/(c.x1-c.x0+2*pad),H=(c.y1-c.y0+2*pad)*sx;
 cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);cv.style.height=H+'px';const g=cv.getContext('2d');g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,W,H);
 const X=x=>(x-c.x0+pad)*sx,Y=y=>(c.y1-y+pad)*sx,rect=(r,st,dash,fill)=>{g.setLineDash(dash||[]);if(fill){g.fillStyle=fill;g.fillRect(X(r.x0),Y(r.y1),(r.x1-r.x0)*sx,(r.y1-r.y0)*sx)}g.strokeStyle=st;g.lineWidth=1;g.strokeRect(X(r.x0),Y(r.y1),(r.x1-r.x0)*sx,(r.y1-r.y0)*sx);g.setLineDash([])};
 rect(c,'#999',null,'#fafafa');rect(w,'#d55',[5,4]);rect(a,'#2a2',[2,3]);
 const lw=Math.max(.6,sx*.3),path=l=>{g.beginPath();g.moveTo(X(l.pts[0][0]),Y(l.pts[0][1]));for(let k=1;k<l.pts.length;k++)g.lineTo(X(l.pts[k][0]),Y(l.pts[k][1]));g.stroke()};
 g.lineJoin='round';g.lineCap='round';
 if(SC.ghost){g.strokeStyle='rgba(0,0,0,.09)';g.lineWidth=lw;for(let i=SC.pos;i<SC.n;i++)path(SC.L[i])}
 let col=null;g.lineWidth=lw;for(let i=0;i<SC.pos;i++){const l=SC.L[i];if(l.col!==col){col=l.col;g.strokeStyle=col}path(l)}
 const info=$('#sc_info');
 if(SC.pos>0){const cur=SC.L[SC.pos-1],prev=SC.pos>1?SC.L[SC.pos-2]:null;
  if(prev){const p=prev.pts[prev.pts.length-1],q=cur.pts[0];g.setLineDash([4,3]);g.strokeStyle='#2a6fdb';g.lineWidth=1.2;g.beginPath();g.moveTo(X(p[0]),Y(p[1]));g.lineTo(X(q[0]),Y(q[1]));g.stroke();g.setLineDash([])}
  g.strokeStyle='#ff2d55';g.lineWidth=lw*3.2;path(cur);const e=cur.pts[cur.pts.length-1];g.fillStyle='#ff2d55';g.beginPath();g.arc(X(e[0]),Y(e[1]),4,0,7);g.fill();
  const jump=prev?Math.hypot(cur.pts[0][0]-prev.pts[prev.pts.length-1][0],cur.pts[0][1]-prev.pts[prev.pts.length-1][1]):0;
  info.innerHTML=`<b>Line ${SC.pos} of ${SC.n}</b> · <span class="sw" style="background:${esc(cur.col)}"></span>${esc(cur.label)}
   <span class="small">${(cur.cum/1000).toFixed(2)} of ${(SC.total/1000).toFixed(1)} m drawn · ${jump<.05?'continues without lifting':`pen lifts and moves ${jump.toFixed(1)} mm (blue dashes)`}</span>`}
 else info.innerHTML=`<b>Start</b> <span class="small">Nothing drawn yet: ${SC.n} lines to go. Press play or drag the slider.</span>`;
 document.querySelectorAll('#dg_steps li.draw').forEach(li=>li.classList.toggle('on',SC.pos>0&&+li.dataset.b===SC.L[SC.pos-1].b))}
function hl(i){if(i<0)return;if(VIEW!=='gcode')dgView('gcode');if(!SC)return;stopPlay();let last=0;SC.L.forEach((l,k)=>{if(l.b===i)last=k+1});scTo(last)}
function renderPlan(){const P=DG.plan,n=((DG.info&&DG.info.colours)||[]).length;
 if(!P){$('#dg_sum').innerHTML='No G-code yet. <b>Save &amp; generate</b> to see the order of pens and tool changes.';$('#dg_steps').innerHTML='';return}
 const draws=P.steps.filter(s=>s.type==='draw');
 let sum=`<b>${P.changes} tool change${P.changes==1?'':'s'}</b> · ${draws.length} pen${draws.length==1?'':'s'} · about ${Math.round(P.minutes)} min at ${P.speed!=100?`this design's ${P.speed} % speed (${Math.round(P.minutes_100)} min at 100 %)`:'100 % speed'}. Order as in <code>${esc(P.file)}</code>.`;
 if(DG.d&&DG.d.stale)sum+=`<br><span class="stale">${esc(DG.d.stale)}: Save &amp; generate to update.</span>`;
 else if(draws.length==1&&n>1)sum+=`<br><span class="stale">The SVG has ${n} colours but they are drawn with one pen: choose “Manually swap pens” or “Auto swap pens” under Pens.</span>`;
 $('#dg_sum').innerHTML=sum;let bi=0;const part=DG.d&&DG.d.part,many=draws.length>1;
 $('#dg_steps').innerHTML=P.steps.map(s=>{if(s.type==='draw'){const i=bi++,ck=part?part.pens.includes(i+1):true;
  return `<li class="draw" data-b="${i}" title="Show the drawing up to the end of this pen" onclick="hl(${i})"><span>${many?`<input type="checkbox" class="pick" data-n="${i+1}"${ck?' checked':''} title="Draw this pen" onclick="event.stopPropagation()" onchange="partUi()">`:''}<span class="sw" style="background:${esc(cssCol(s.colour))}"></span><b>${esc(s.label)}</b><br>
  <span class="small">${s.downs} pen-downs${s.drags?` · ${s.drags} gaps dragged`:''} · ${(s.draw_mm/1000).toFixed(1)} m drawn · ${s.minutes<1?'<1':'~'+Math.round(s.minutes)} min</span></span></li>`}
  return `<li class="${s.type}"><span><b>${esc(s.label)}</b>${s.detail?`<br><span class="small">${esc(s.detail)}</span>`:''}</span></li>`}).join('');partUi()}
function partUi(){const box=$('#dg_part'),P=DG&&DG.plan,picks=[...document.querySelectorAll('#dg_steps .pick')];
 if(!P||!picks.length){box.hidden=true;return}box.hidden=false;
 const on=picks.filter(c=>c.checked).map(c=>+c.dataset.n),part=DG.d&&DG.d.part,same=part&&part.pens.join()===on.join();
 let h=`<div class="row"><b>Draw only some pens</b><span class="small">Tick the pens to draw (${on.length} of ${picks.length}); tool changes and pauses are worked out again for just those.</span>
  <button onclick="partAll(true)">All</button><button onclick="partAll(false)">None</button></div>
  <div class="row" style="margin-top:6px">`;
 if(!on.length)h+='<span class="small">Tick at least one pen.</span>';
 else if(on.length===picks.length)h+='<span class="small">All pens ticked: use <b>Draw</b> at the top for the whole design.</span>';
 else if(same)h+=`<span class="small">Ready: pens ${esc(part.pens.join(', '))} (${esc(part.names)})</span>`
  +`<button class="go needidle" onclick="dgDraw('${esc(part.file)}')">Draw these (home)</button>`+(part.nohome?`<button class="needidle" onclick="dgDraw('${esc(part.nohome)}')">Draw these, no home</button>`:'')
  +`<button onclick="partGen()">Make again</button>`;
 else h+=`<button class="go" onclick="partGen()">Make G-code for pen${on.length==1?'':'s'} ${on.join(', ')}</button>`;
 box.innerHTML=h+'</div>';status()}
function partAll(v){document.querySelectorAll('#dg_steps .pick').forEach(c=>c.checked=v);partUi()}
async function partGen(){const on=[...document.querySelectorAll('#dg_steps .pick:checked')].map(c=>+c.dataset.n);
 if(DG.dirty){alert('Save & generate first: the pen numbers are from the last generated G-code.');return}
 if(DG.d&&DG.d.stale){alert(DG.d.stale+': Save & generate first, so the pens match the plan.');return}
 const svg=DG.svg;try{const r=await api('/api/generate',{svg,only:on});log(r.msg);await watch(r.task,svg)}catch(e){alert(e.message)}}
async function dgFav(){const on=!$('#dg_star').classList.contains('on');$('#dg_star').classList.toggle('on',on);$('#dg_star').textContent=on?'★':'☆';
 await libSet(DG.svg,{favourite:on});if(DG.d)DG.d.fav=on}
async function dgHide(){const on=$('#dg_hide').textContent==='Hide';await libSet(DG.svg,{hidden:on});$('#dg_hide').textContent=on?'Show again':'Hide';if(DG.d)DG.d.hidden=on;
 if(on)log(DG.d?DG.d.stem+' hidden: it only shows in the list with “show hidden” ticked':'hidden')}
async function dgRemove(){if(!DS.length)await designs();const svg=DG.svg;DG.dirty=false;if(await removeDesign(svg))location.hash='#/'}
async function dgSave(generate){const svg=DG.svg;try{const r=await api('/api/design',{svg,config:readForm(),generate});setDirty(false);
 if(generate)await watch(r.task,svg);else{log(r.msg);openDesign(svg)}}catch(e){alert('Not saved: '+e.message)}}

// ---------- letter page
let LT=null,LFONTS=null,LDEF=null,LTIMER=null,LSEQ=0;
const LSL=[['lt_size','size'],['lt_spacing','spacing'],['lt_wspace','word_space'],['lt_lspace','letter_space']];
async function openLetter(svg){
 if(!LFONTS){try{const r=await api('/api/letter/fonts');LFONTS=r.fonts;LDEF=r.defaults}catch(e){$('#lt_warn').textContent=e.message;return}drawFonts()}
 let p=Object.assign({},LDEF),name='';
 if(svg){try{const r=await api('/api/letter?svg='+encodeURIComponent(svg));if(r.params){p=r.params;name=svg.replace(/\.svg$/,'')}else{alert(svg+' is not a letter: starting a new one.');svg=null}}catch(e){alert(e.message);svg=null}}
 LT={svg,p,font:p.font,seed:p.seed,dirty:false};
 ltFill(p);$('#lt_name').value=name;$('#lt_title').textContent=svg?name:'New letter';ltSetDirty(false);ltState();ltPreview()}
function drawFonts(){$('#lt_fonts').innerHTML=LFONTS.map(f=>{const b=f.bbox||[0,0,80,16],w=b[2]-b[0]+1,h=b[3]-b[1]+1;
 return `<button data-f="${esc(f.id)}" title="${esc(f.desc)}"><svg viewBox="${b[0]-.5} ${b[1]-.5} ${w} ${h}" preserveAspectRatio="xMinYMid meet"><path d="${f.d}" fill="none" stroke="#111" stroke-width="${Math.max(.25,h/40)}" stroke-linecap="round" stroke-linejoin="round"/></svg>
 <span><b style="color:#222">${esc(f.label)}</b> · ${esc(f.desc)}</span></button>`}).join('');
 document.querySelectorAll('#lt_fonts button').forEach(b=>b.onclick=()=>{LT.font=b.dataset.f;markFont();ltChanged()})}
function markFont(){document.querySelectorAll('#lt_fonts button').forEach(b=>b.classList.toggle('on',b.dataset.f===LT.font))}
function segSet(id,v){document.querySelectorAll('#'+id+' button').forEach(b=>b.classList.toggle('on',b.dataset.v===v))}
function segGet(id){const b=document.querySelector('#'+id+' button.on');return b?b.dataset.v:null}
function ltFill(p){$('#lt_text').value=p.text;for(const[id,k]of LSL){$('#'+id).value=$('#'+id+'_n').value=p[k]}
 segSet('lt_align',p.align);segSet('lt_valign',p.valign);segSet('lt_rotate',String(p.rotate||0));segSet('lt_every',String(p.colour_every||1));ltCols(p.colours||['black']);$('#lt_from').value=p.colour_from||1;
 $('#lt_lead').innerHTML=LPAL.map(c=>`<option value="${c}"${(p.colour_lead||'black')===c?' selected':''}>${c}</option>`).join('');ltColsShow();$('#lt_margin').value=p.margin;$('#lt_indent').value=p.indent;$('#lt_fit').checked=!!p.fit;
 $('#lt_wobble').value=p.wobble;$('#lt_slant').value=p.slant;markFont();ltLabels()}
function ltRead(){const p={text:$('#lt_text').value,font:LT.font,seed:LT.seed,align:segGet('lt_align'),valign:segGet('lt_valign'),rotate:+(segGet('lt_rotate')||0),
 colours:[...document.querySelectorAll('#lt_cols select')].map(s=>s.value).filter(v=>v),colour_every:+(segGet('lt_every')||1),
 colour_from:Math.max(1,Math.round(+$('#lt_from').value||1)),colour_lead:$('#lt_lead').value||'black',
 margin:+$('#lt_margin').value||0,indent:+$('#lt_indent').value||0,fit:$('#lt_fit').checked,wobble:+$('#lt_wobble').value,slant:+$('#lt_slant').value};
 for(const[id,k]of LSL)p[k]=+$('#'+id+'_n').value;return p}
function ltLabels(){const w=+$('#lt_wobble').value,s=+$('#lt_slant').value;
 $('#lt_wobble_v').textContent=w==0?'0 · typeset':w<=2?w+' · very neat':w<=5?w+' · natural':w<=7.5?w+' · relaxed':w+' · in a hurry';
 $('#lt_slant_v').textContent=s==0?'as the font':(s>0?'+':'')+s+'° '+(s>0?'right':'left');$('#lt_seed_v').textContent=LT?LT.seed:''}
const LPAL=['black','blue','red','green','gold','orange','brown','silver'];
function ltCols(cols){$('#lt_cols').innerHTML=[0,1,2,3].map(i=>`<select data-i="${i}" title="Pen ${i+1}">${i?'<option value="">—</option>':''}${LPAL.map(c=>`<option value="${c}"${cols[i]===c?' selected':''}>${i+1}. ${c}</option>`).join('')}</select>`).join('');
 document.querySelectorAll('#lt_cols select').forEach(s=>s.onchange=ltChanged);ltColsShow()}
function ltColsShow(){const ss=[...document.querySelectorAll('#lt_cols select')];let gap=false;
 ss.forEach((s,i)=>{if(i)s.hidden=gap||!ss[i-1].value;if(i&&!ss[i-1].value)s.value='';gap=s.hidden});
 const n=ss.filter(s=>s.value).length,from=+$('#lt_from').value||1;document.querySelectorAll('#lt_every button').forEach(b=>b.disabled=n<2);
 $('#lt_leadw').hidden=from<=1}
function ltSetDirty(v){if(LT)LT.dirty=v;$('#lt_dirty').hidden=!v}
function ltChanged(){ltSetDirty(true);ltLabels();ltColsShow();clearTimeout(LTIMER);LTIMER=setTimeout(ltPreview,220)}
function ltSeed(){LT.seed=Math.floor(Math.random()*999999);ltChanged()}
for(const[id]of LSL){$('#'+id).addEventListener('input',()=>{$('#'+id+'_n').value=$('#'+id).value;ltChanged()});$('#'+id+'_n').addEventListener('input',()=>{$('#'+id).value=$('#'+id+'_n').value;ltChanged()})}
['lt_text','lt_margin','lt_indent','lt_fit','lt_wobble','lt_slant','lt_from','lt_lead'].forEach(id=>$('#'+id).addEventListener('input',ltChanged));
$('#lt_name').addEventListener('input',()=>ltSetDirty(true));
['lt_align','lt_valign','lt_rotate','lt_every'].forEach(id=>document.querySelectorAll('#'+id+' button').forEach(b=>b.onclick=()=>{segSet(id,b.dataset.v);ltChanged()}));
async function ltPreview(){if(!LT||!SET)return;const seq=++LSEQ;let r;
 try{r=await api('/api/letter/preview',{params:ltRead()})}catch(e){if(seq===LSEQ){$('#lt_warn').textContent=e.message}return}
 if(seq!==LSEQ)return;const A=r.area,m=r.params.margin;
 $('#lt_pic').innerHTML=cardMap(A,null,null,H=>`<rect x="${A.x0+m}" y="${H-A.y1+m}" width="${A.x1-A.x0-2*m}" height="${A.y1-A.y0-2*m}" fill="none" stroke="#9bc" stroke-width=".3" stroke-dasharray="1.5 1.5"/>
  <g transform="translate(${A.x0} ${H-A.y1})" fill="none" stroke-width=".35" stroke-linecap="round" stroke-linejoin="round">${r.paths.map(q=>`<path d="${q.d}" stroke="${q.colour==='#111111'?'#1b2a4a':esc(q.colour)}"/>`).join('')}</g>`);
 $('#lt_info').innerHTML=`${r.lines} line${r.lines==1?'':'s'} · letters ${(+r.size).toFixed(2)} mm · ${r.strokes} pen strokes · ${r.length_m.toFixed(1)} m of line · about ${Math.max(1,Math.round(r.minutes))} min at 100 % speed`
  +(r.paths.length>1?`<br>Pens: `+r.paths.map(q=>`<span class="pen"><span class="sw" style="background:${esc(q.colour)}"></span>${esc(q.name)}</span>`).join(''):'');
 $('#lt_warn').innerHTML=r.warnings.map(esc).join('<br>')}
function ltState(){const c=$('#lt_state');const d=LT&&LT.svg&&DS.find(x=>x.svg===LT.svg);c.hidden=!d;if(!d)return;
 c.className='chip '+(!d.gcode?'':d.stale?'warn':'ok');c.textContent=!d.gcode?'No G-code yet':d.stale?'G-code out of date':'G-code up to date'}
function ltDefaultName(){const t=$('#lt_text').value.split('\n').find(l=>l.trim())||'letter';
 const w=t.replace(/^(dear|hi|hello|to)\s+/i,'').replace(/[^A-Za-z0-9 ]/g,'').trim().split(/\s+/).slice(0,2).join('_').toLowerCase();return 'letter_'+(w||'new')}
async function ltSave(gen){if(!$('#lt_name').value.trim())$('#lt_name').value=ltDefaultName();
 const name=$('#lt_name').value.trim(),body={name,params:ltRead(),generate:gen,overwrite:LT.svg===name.replace(/[^A-Za-z0-9_-]+/g,'_')+'.svg',folder:FOLDER};let r;
 try{r=await api('/api/letter/save',body)}catch(e){
  if(/already exists/.test(e.message)&&confirm(e.message+'.\n\nReplace it?')){try{r=await api('/api/letter/save',Object.assign(body,{overwrite:true}))}catch(e2){return alert('Not saved: '+e2.message)}}
  else return alert(/already exists/.test(e.message)?'Not saved: choose another name.':'Not saved: '+e.message)}
 LT.svg=r.svg;ltSetDirty(false);$('#lt_name').value=r.svg.replace(/\.svg$/,'');$('#lt_title').textContent=$('#lt_name').value;
 history.replaceState(null,'','#/letter/'+encodeURIComponent(r.svg));lastHash=location.hash;log(r.msg);
 await designs();ltState();
 if(gen&&r.task){$('#lt_gen').disabled=true;const k=await watch(r.task,r.svg);$('#lt_gen').disabled=false;
  if(k&&k.ok&&LT&&!LT.dirty&&!$('#letter').hidden&&confirm('G-code ready. Open the design to check it and draw?'))location.hash=dlink(r.svg);else{await designs();ltState()}}}

// ---------- brush tree page
let TR=null,TTIMER=null,TSEQ=0;
async function openTree(){let r;try{r=await api('/api/tree')}catch(e){$('#tr_warn').textContent=e.message;return}
 TR={spec:r.spec,defaults:r.defaults,builtin:r.builtin,custom:r.custom,dirty:false,gcode:r.gcode};trForm(r.params);trState();trPreview()}
function trNum(v,st){return String(+(+v).toFixed(String(st).includes('.')?String(st).split('.')[1].length:0))}
function trForm(p){let h='',grp='';
 for(const s of TR.spec){if(s.group!==grp){if(grp)h+='</div>';grp=s.group;h+=`<h3>${esc({Shape:'Shape',Strokes:'Strokes',Brush:'Brush pressure',Motion:'Moves and homing'}[grp]||grp)}</h3><div class="ctl">`}
  const id='tr_'+s.key,v=p[s.key];
  if(s.unit==='bool')h+=`<span id="${id}_l">${esc(s.label)}</span><label class="in" style="color:var(--ink)"><input type="checkbox" id="${id}" ${v?'checked':''}> on</label>`;
  else h+=`<span id="${id}_l">${esc(s.label)}</span><div class="row"><input type="range" id="${id}_r" min="${s.min}" max="${s.max}" step="${s.step}" value="${v}">`+
   `<label class="in"><input type="number" id="${id}" min="${s.min}" max="${s.max}" step="${s.step}" value="${trNum(v,s.step)}" style="width:82px"> <span class="u">${esc(s.unit==='×'?'':s.unit)}</span></label>`+
   (s.key==='SEED'?'<button onclick="trSeed()" title="Another variation">🎲</button>':'')+`</div>`;
  h+=`<span class="hint">${esc(s.help)} <span class="small">(default ${s.unit==='bool'?(TR.defaults[s.key]?'on':'off'):trNum(TR.defaults[s.key],s.step)})</span></span>`}
 $('#tr_form').innerHTML=h+'</div><p class="note" id="tr_bi"></p>';
 for(const s of TR.spec){const i=$('#tr_'+s.key),r=$('#tr_'+s.key+'_r');
  if(r){r.oninput=()=>{i.value=trNum(r.value,s.step);trChanged()};i.oninput=()=>{r.value=i.value;trChanged()}}else i.onchange=trChanged}
 trMarks();trBI()}
function trBI(){$('#tr_bi').innerHTML=TR.custom?'Defaults: <b>yours</b> (saved with <i>Save as defaults</i>). <a href="javascript:trBuiltin()">Use the built-in settings</a> · <a href="javascript:trForget()">forget my defaults</a>':
 'Defaults: built-in. <i>Save as defaults</i> makes the settings above your defaults: what <i>Reset</i> goes back to and what the tree uses when nothing is saved.'}
async function trSetDefaults(){if(!confirm('Make the settings on this page your defaults?\n\nReset will go back to them, and the hints show them. Your saved tree is not changed.'))return;
 try{const r=await api('/api/tree/defaults',{params:trRead()});TR.defaults=r.defaults;TR.custom=r.custom;trForm(trRead());log(r.msg)}catch(e){alert('Not saved: '+e.message)}}
function trBuiltin(){if(!confirm('Put every setting back to the built-in value? (Nothing is saved until you press Save.)'))return;trForm(TR.builtin);trChanged()}
async function trForget(){if(!confirm('Forget your defaults and go back to the built-in ones? The settings on this page and your saved tree stay as they are.'))return;
 try{const r=await api('/api/tree/defaults',{forget:true});TR.defaults=r.defaults;TR.custom=r.custom;trForm(trRead());log(r.msg)}catch(e){alert(e.message)}}
function trRead(){const p={};for(const s of TR.spec){const i=$('#tr_'+s.key);p[s.key]=s.unit==='bool'?i.checked:+i.value}return p}
function trMarks(){const p=trRead();for(const s of TR.spec)$('#tr_'+s.key+'_l').classList.toggle('chg',p[s.key]!=TR.defaults[s.key])}
function trSetDirty(v){if(TR)TR.dirty=v;$('#tr_dirty').hidden=!v;trState()}
function trChanged(){trSetDirty(true);trMarks();clearTimeout(TTIMER);TTIMER=setTimeout(trPreview,200)}
function trSeed(){const i=$('#tr_SEED');i.value=$('#tr_SEED_r').value=Math.floor(Math.random()*999999);trChanged()}
function trDefaults(){if(!confirm('Put every tree setting back to its default? (Nothing is saved until you press Save.)'))return;trForm(TR.defaults);trChanged()}
function trState(){const c=$('#tr_state'),g=TR&&TR.gcode;if(!g){c.hidden=true;return}c.hidden=false;
 const ok=g.exists&&g.current&&!TR.dirty;c.className='chip '+(!g.exists?'':ok?'ok':'warn');
 c.textContent=!g.exists?'No G-code yet':TR.dirty?'Not saved: G-code is for the saved settings':g.current?'G-code up to date':'G-code out of date: generate'}
function trMin(m){return m<1?'<1 min':m<60?Math.round(m)+' min':Math.floor(m/60)+' h '+Math.round(m%60)+' min'}
async function trPreview(){if(!TR||!SET)return;const seq=++TSEQ;let r;
 try{r=await api('/api/tree/preview',{params:trRead()})}catch(e){if(seq===TSEQ){$('#tr_warn').textContent='⚠ '+e.message;$('#tr_gen').disabled=true;
  $('#tr_pic').classList.add('bad');$('#tr_est').classList.add('bad')}return}
 if(seq!==TSEQ)return;$('#tr_gen').disabled=false;$('#tr_pic').classList.remove('bad');$('#tr_est').classList.remove('bad');
 const s=r.summary,pct=s.speed_pct;
 $('#tr_pic').innerHTML=cardMap(null,r.start,[],H=>{let o=`<polyline points="${r.outline.map(([x,y])=>x+','+(H-y)).join(' ')}" fill="none" stroke="#e0902a" stroke-width=".5" stroke-dasharray="1 1.5"/>`;
  o+='<g stroke-linecap="round" fill="none">';
  r.strokes.forEach((st,k)=>{const w=st[st.length-1],col=`rgba(${20},${Math.round(82+51*(.25+.5*k/r.strokes.length))},${43},.85)`;
   for(let i=0;i<w.length;i++)o+=`<line x1="${st[i][0]}" y1="${H-st[i][1]}" x2="${st[i+1][0]}" y2="${H-st[i+1][1]}" stroke="${col}" stroke-width="${w[i]}"/>`});
  o+='</g><g stroke="#c0392b" stroke-width=".3" opacity=".55">'+r.leadins.map(([a,b])=>`<line x1="${a[0]}" y1="${H-a[1]}" x2="${b[0]}" y2="${H-b[1]}"/>`).join('')+'</g>';
  return o});
 $('#tr_est').innerHTML=`<b>About ${trMin(s.minutes)}</b> at ${pct} % speed <span class="small">(${trMin(s.minutes_100)} at 100 %)</span>, plus your time at the ${s.pauses} pause${s.pauses==1?'':'s'}<br>`+
  `${s.strokes} strokes in ${s.rows} rows · ${Math.round(s.size[0])} × ${Math.round(s.size[1])} mm · ${s.stroke_m.toFixed(1)} m of strokes, about ${s.paint_m.toFixed(1)} m with the brush on the paper · ${s.lines} G-code lines`;
 $('#tr_warn').innerHTML=r.warnings.map(esc).join('<br>')}
async function trSave(gen){let r;$('#tr_gen').disabled=true;if(gen)log('Generating tree_brush.gcode …');
 try{r=await api('/api/tree/save',{params:trRead(),generate:gen})}catch(e){$('#tr_gen').disabled=false;return alert('Not saved: '+e.message)}
 $('#tr_gen').disabled=false;TR.gcode=r.gcode;trSetDirty(false);log(r.msg);jobs();if(gen)alert(r.msg)}
async function trPaint(){const p=trRead(),g=TR.gcode||{};
 if(!g.exists)return alert('Generate the G-code first (Save & generate).');
 if((TR.dirty||!g.current)&&!confirm('The G-code is not made from the settings on this page'+(TR.dirty?' (unsaved changes)':'')+'. Paint the existing tree_brush.gcode anyway?'))return;
 send('tree_brush.gcode',(p.HOME_Z?'It homes ALL axes with the brush on':'It homes X/Y only (Z must still be homed)')+
  (p.SHOW_START?', then holds the brush just above the top of the tree and pauses so you can check it':'')+
  ', then pauses for you to load the brush. Press Resume after each pause.')}

// ---------- christmas card page
let CD=null,CMETA=null,CTIMER=null,CSEQ=0,CR=null;
const CICON={tree:'🎄',star:'⭐',snowman:'⛄',text:'✎',snowflake:'❄️',bauble:'🔴',present:'🎁',candycane:'🍬',holly:'🌿',bell:'🔔',gingerbread:'🍪',dog:'🐶',seal:'🦭',fox:'🦊',glider:'🐿️'},
 CNAME={tree:'Tree',star:'Star',snowman:'Snowman',text:'Text',snowflake:'Snowflake',bauble:'Bauble',present:'Present',candycane:'Candy cane',holly:'Holly',bell:'Bell',gingerbread:'Gingerbread man',dog:'Dog',seal:'Seal',fox:'Fox',glider:'Sugar glider'};
const clone=o=>JSON.parse(JSON.stringify(o));
async function openCard(svg){
 try{if(!CMETA)CMETA=await api('/api/card/meta');if(!LFONTS){const r=await api('/api/letter/fonts');LFONTS=r.fonts;LDEF=r.defaults;drawFonts()}}
 catch(e){$('#cd_warn').innerHTML=`<span class="stale">${esc(e.message)}</span>`;return}
 let card=null,name='';
 if(svg){try{const r=await api('/api/card?svg='+encodeURIComponent(svg));if(r.card){card=r.card;name=svg.replace(/\.svg$/,'')}else{alert(svg+' is not a Christmas card: starting a new one.');svg=null}}catch(e){alert(e.message);svg=null}}
 if(!card)card=clone(CMETA.presets.tree.card);
 cdNorm(card);
 CD={svg,card,sel:-1,dirty:false};
 $('#cd_name').value=name;$('#cd_title').textContent=svg?name:'New Christmas card';
 $('#cd_presets').hidden=!!svg;$('#cd_presetbtns').innerHTML=Object.entries(CMETA.presets).map(([k,v])=>`<button onclick="cdPreset('${k}')">${esc(v.label)}</button>`).join('');
 $('#cd_wobble').value=card.wobble;$('#cd_nopause').checked=card.home_pause===false;cdPensFill();cdSetDirty(false);cdLabels();cdState();cdList();cdEdit();cdView('card');cdPreview()}
function cdNorm(card){card.pens=card.pens||'multi';if(card.home_pause===undefined)card.home_pause=true;card.pen_colour=card.pen_colour||'black';card.items=card.items.map(it=>Object.assign(clone(CMETA.defaults[it.type]),{seed:0},it));return card}
function cdPreset(k){if(CD.card.items.length&&CD.dirty&&!confirm('Replace what is on the card with “'+CMETA.presets[k].label+'”?'))return;
 const pens=[CD.card.pens,CD.card.pen_colour];CD.card=cdNorm(clone(CMETA.presets[k].card));[CD.card.pens,CD.card.pen_colour]=pens;CD.sel=-1;$('#cd_wobble').value=CD.card.wobble;cdChanged(true)}
function cdSetDirty(v){if(CD)CD.dirty=v;$('#cd_dirty').hidden=!v}
function cdLabels(){$('#cd_wobble_v').textContent=(+$('#cd_wobble').value)==0?'0 · ruler-neat':$('#cd_wobble').value;$('#cd_seed_v').textContent=CD.card.seed}
function cdChanged(full){cdSetDirty(true);cdLabels();
 if(full!==false){cdList();cdEdit()}clearTimeout(CTIMER);CTIMER=setTimeout(cdPreview,200)}
$('#cd_wobble').addEventListener('input',()=>{CD.card.wobble=+$('#cd_wobble').value;cdChanged(false)});
function cdSeed(){CD.card.seed=Math.floor(Math.random()*999999);cdChanged(false)}
function cdArea(){const A=(CR&&CR.area)||CMETA.area;return[A.x1-A.x0,A.y1-A.y0]}
function cdAdd(type){const[aw,ah]=cdArea(),it=Object.assign({type},clone(CMETA.defaults[type]),{cx:+(aw/2).toFixed(1),cy:+(ah/2).toFixed(1)});
 if(!['tree','snowman','dog','fox','glider','text'].includes(type)){it.cx=+(aw*(0.15+0.7*Math.random())).toFixed(1);it.cy=+(ah*(0.2+0.6*Math.random())).toFixed(1)}
 if(type==='star'){it.cx=+(aw*(0.3+0.4*Math.random())).toFixed(1);it.cy=+(ah*0.2).toFixed(1)}
 CD.card.items.push(it);CD.sel=CD.card.items.length-1;cdChanged()}
function cdLabel(it){if(it.type==='text')return `“${it.text.split('\n')[0].slice(0,28)}”`;
 const ex={tree:it.decor==='plain'?'plain':it.decor==='garland'?'baubles + garland':'baubles',star:it.style,snowman:it.hat==='none'?'no hat':it.hat==='top'?'top hat':'bobble hat',snowflake:it.style,bauble:it.pattern,
  present:(it.pattern==='plain'?'plain':it.pattern)+(it.bow?' + bow':''),candycane:it.stripes?'striped':'plain',holly:it.leaves+' leaves',
  bell:it.bow?'with bow':'plain',gingerbread:it.icing?'iced':'plain',dog:it.mirror?'Christmas hat · mirrored':'Christmas hat',
  seal:0,fox:0,glider:0}[it.type]||[it.hat==='santa'?'Santa hat':'no hat',it.scarf?'scarf':'',it.mirror?'mirrored':''].filter(Boolean).join(' · ');
 return `${CNAME[it.type]} · ${Math.round(it.size)} mm · ${ex}`}
function cdList(){const its=CD.card.items;$('#cd_items').innerHTML=its.length?its.map((it,i)=>`<li class="${i===CD.sel?'on':''}" onclick="cdSelect(${i})">
 <span>${CICON[it.type]}</span><span class="lbl">${esc(cdLabel(it))}</span>
 <button title="Draw behind (move up the list)" onclick="event.stopPropagation();cdMove(${i},-1)" ${i?'':'disabled'}>↑</button>
 <button title="Draw in front (move down the list)" onclick="event.stopPropagation();cdMove(${i},1)" ${i<its.length-1?'':'disabled'}>↓</button>
 <button class="bad" title="Remove" onclick="event.stopPropagation();cdDel(${i})">✕</button></li>`).join('')
 :'<li class="small" style="cursor:default">Nothing on the card yet: add something above.</li>'}
function cdSelect(i){CD.sel=i;cdList();cdEdit();cdHighlight()}
function cdMove(i,d){const its=CD.card.items,j=i+d;[its[i],its[j]]=[its[j],its[i]];if(CD.sel===i)CD.sel=j;else if(CD.sel===j)CD.sel=i;cdChanged()}
function cdDel(i){CD.card.items.splice(i,1);CD.sel=CD.sel===i?-1:CD.sel>i?CD.sel-1:CD.sel;cdChanged()}
function opt(v,cur,label){return `<option value="${esc(v)}"${String(v)===String(cur)?' selected':''}>${esc(label)}</option>`}
function cdEdit(){const it=CD.card.items[CD.sel];if(!it){$('#cd_edit').innerHTML='';return}
 const num=(k,label,min,max,step,unit)=>`<span>${label}</span><div class="row" style="flex-wrap:nowrap"><input type="range" data-k="${k}" min="${min}" max="${max}" step="${step}" value="${it[k]}"><label class="in"><input type="number" data-k="${k}" min="${min}" step="${step}" value="${it[k]}" style="width:70px"> ${unit}</label></div>`;
 const chk=(k,label)=>`<label class="in" style="color:var(--ink);font-size:14px"><input type="checkbox" data-k="${k}"${it[k]?' checked':''}> ${label}</label>`;
 const sel=(k,o)=>`<select data-k="${k}">${o.map(([v,l])=>opt(v,it[k],l)).join('')}</select>`;
 const pal=Object.keys(CMETA.palette);
 const col=`<span>Pen colour</span><div class="row">${sel('colour',[['full',it.type==='text'||it.type==='dog'?'Black (default)':it.type==='seal'||it.type==='glider'?'Full colour: black, red hat, green scarf':it.type==='star'?'Gold (default)':'Full colour: each part its own pen'],...pal.map(c=>[c,'All '+c])])}</div>`;
 let f='';
 if(it.type==='tree')f=num('size','Height',15,130,1,'mm')+`<span>Decorations</span><div class="row">${sel('decor',[['plain','Plain'],['baubles','Baubles'],['garland','Baubles + garland']])}${chk('topper','Star on top')}</div>`+col;
 if(it.type==='star')f=num('size','Size',4,80,0.5,'mm')+`<span>Shape</span><div class="row">${sel('style',[['classic','Five points'],['twinkle','Twinkle (four points)']])}${chk('rays','Rays')}${chk('filled','Filled in')}</div>`+num('angle','Turn',-36,36,1,'°')+col;
 if(it.type==='snowflake')f=num('size','Size',5,100,0.5,'mm')+`<span>Shape</span><div class="row">${sel('style',[['classic','Classic'],['fern','Fern (more branches)'],['simple','Simple']])}</div>`+col;
 if(it.type==='bauble')f=num('size','Height',5,100,0.5,'mm')+`<span>Pattern</span><div class="row">${sel('pattern',[['stripes','Wavy stripes'],['zigzag','Zigzag'],['dots','Dots'],['star','Star'],['plain','Plain']])}${chk('shine','Shine')}</div>`+col;
 if(it.type==='present')f=num('size','Height',5,120,0.5,'mm')+`<span>Wrapping</span><div class="row">${sel('pattern',[['dots','Dots'],['stripes','Stripes'],['plain','Plain']])}${chk('bow','Bow')}</div>`+col;
 if(it.type==='candycane')f=num('size','Height',5,120,0.5,'mm')+`<span>Stripes</span><div class="row">${chk('stripes','Striped')}</div>`+col;
 if(it.type==='holly')f=num('size','Height',5,100,0.5,'mm')+`<span>Leaves</span><div class="row">${sel('leaves',[['3','Three'],['2','Two']])}</div>`+num('angle','Turn',-180,180,1,'°')+col;
 if(it.type==='bell')f=num('size','Height',5,100,0.5,'mm')+`<span>Bow</span><div class="row">${chk('bow','Red bow on top')}</div>`+col;
 if(it.type==='gingerbread')f=num('size','Height',5,130,0.5,'mm')+`<span>Icing</span><div class="row">${chk('icing','Icing on hands and feet')}</div>`+col;
 if(['seal','fox','glider'].includes(it.type))f=num('size','Height',10,130,1,'mm')+`<span>Dressed up</span><div class="row">${sel('hat',[['santa','Santa hat'],['none','No hat']])}${chk('scarf','Scarf')}${chk('mirror','Mirror (look the other way)')}</div>`+col;
 if(it.type==='dog')f=num('size','Height',15,130,1,'mm')+`<span>Facing</span><div class="row">${chk('mirror','Mirror (look the other way)')}</div>`+col;
 if(it.type==='snowman')f=num('size','Height',15,130,1,'mm')+`<span>Hat</span><div class="row">${sel('hat',[['top','Top hat'],['beanie','Bobble hat'],['none','No hat']])}${chk('scarf','Scarf')}${chk('arms','Twig arms')}</div>`+col;
 if(it.type==='text')f=`<span>Text</span><textarea data-k="text" rows="2">${esc(it.text)}</textarea>
  <span>Font</span><div class="row">${sel('font',LFONTS.map(x=>[x.id,x.label+' · '+x.desc]))}</div>`+num('size','Letter size',2,20,0.1,'mm')+num('width','Line width',20,196,1,'mm')
  +`<span>Align</span><div class="row">${sel('align',[['left','Left'],['centre','Centre'],['right','Right']])}</div>`+col;
 $('#cd_edit').innerHTML=`<h3>${CICON[it.type]} ${CNAME[it.type]}</h3><div class="ctl">${f}
  <span>Position</span><div class="row"><label class="in">X <input type="number" data-k="cx" step="0.5" value="${it.cx}" style="width:70px"> mm</label><label class="in">Y <input type="number" data-k="cy" step="0.5" value="${it.cy}" style="width:70px"> mm from the top</label></div></div>`;
 $('#cd_edit').querySelectorAll('[data-k]').forEach(el=>el.addEventListener('input',()=>{const k=el.dataset.k;
  let v=el.type==='checkbox'?el.checked:el.type==='range'||el.type==='number'?+el.value:el.value;if((el.type==='number'||el.type==='range')&&isNaN(v))return;
  it[k]=v;$('#cd_edit').querySelectorAll(`[data-k="${k}"]`).forEach(o=>{if(o!==el&&o.type!=='checkbox')o.value=el.value});cdList();cdChanged(false)}))}
async function cdPreview(){if(!CD)return;const seq=++CSEQ;let r;
 try{r=await api('/api/card/preview',{card:CD.card})}catch(e){if(seq===CSEQ)$('#cd_warn').innerHTML=`<span class="stale">${esc(e.message)}</span>`;return}
 if(seq!==CSEQ)return;CR=r;cdDraw();
 $('#cd_info').innerHTML=`${CD.card.items.length} item${CD.card.items.length==1?'':'s'} · ${r.strokes} lines · ${r.length_m.toFixed(1)} m · about ${Math.max(1,Math.round(r.minutes))} min at 100 % speed<br>Pens in order: `
  +(r.pens.length?r.pens.map(p=>`<span class="pen"><span class="sw" style="background:${esc(p.colour)}"></span>${esc(p.name)}</span>`).join(''):'none');
 $('#cd_warn').innerHTML=r.warnings.map(w=>/runs off/.test(w)?`<span class="stale">${esc(w)}</span>`:esc(w)).join('<br>')}
function cdDraw(){const r=CR,A=r.area;
 $('#cd_pic').innerHTML=cardMap(A,null,null,H=>`<g id="cd_g" transform="translate(${A.x0} ${H-A.y1})">`+r.items.map((it,i)=>{const b=it.bbox,p=1.2;
  return `<g class="cit" data-i="${i}">${it.paths.map(q=>`<path d="${q.d}" fill="none" stroke="${q.colour}" stroke-width=".4" stroke-linecap="round" stroke-linejoin="round"/>`).join('')}
  <rect class="hit" data-i="${i}" x="${b[0]-p}" y="${b[1]-p}" width="${b[2]-b[0]+2*p}" height="${b[3]-b[1]+2*p}" rx="1.5" fill="transparent" stroke="none" stroke-width=".5" stroke-dasharray="1.5 1"/></g>`}).join('')+'</g>');
 cdHighlight();$('#cd_pic').querySelectorAll('.hit').forEach(h=>h.addEventListener('pointerdown',cdDown))}
function cdHighlight(){document.querySelectorAll('#cd_pic .hit').forEach(h=>h.setAttribute('stroke',+h.dataset.i===CD.sel?'#2a6fdb':'none'))}
function cdDown(e){e.preventDefault();const h=e.currentTarget,i=+h.dataset.i,g=h.parentNode,base=$('#cd_g');
 const m=base.getScreenCTM().inverse(),pt=ev=>{const q=new DOMPoint(ev.clientX,ev.clientY).matrixTransform(m);return[q.x,q.y]};
 const[x0,y0]=pt(e);let dx=0,dy=0;if(CD.sel!==i)cdSelect(i);h.setPointerCapture(e.pointerId);
 const move=ev=>{const[x,y]=pt(ev);dx=x-x0;dy=y-y0;g.setAttribute('transform',`translate(${dx} ${dy})`)};
 const up=()=>{h.removeEventListener('pointermove',move);h.removeEventListener('pointerup',up);h.removeEventListener('pointercancel',up);
  if(Math.hypot(dx,dy)>0.3){const it=CD.card.items[i];it.cx=Math.round((it.cx+dx)*10)/10;it.cy=Math.round((it.cy+dy)*10)/10;cdEdit();cdChanged(false)}};
 h.addEventListener('pointermove',move);h.addEventListener('pointerup',up);h.addEventListener('pointercancel',up)}
function cdPensFill(){const pal=Object.keys(CMETA.palette);
 $('#cd_pencol').innerHTML=pal.map(c=>opt(c,CD.card.pen_colour,c)).join('');cdPensShow()}
function cdPensShow(){const single=CD.card.pens==='single';document.querySelectorAll('#cd_pens button').forEach(b=>b.classList.toggle('on',b.dataset.v===CD.card.pens));
 $('#cd_pencolw').hidden=!single;$('#cd_pencol').value=CD.card.pen_colour;
 $('#cd_pennote').textContent=single?'The whole card is drawn with one pen, in one go: no pen changes. Each item’s own colour setting is ignored.'
  :CD.card.pens==='auto'?'Each item uses its own colours, like Multi-colour, but the printer swaps the pens from the tool station by itself: no pauses. Start with the head EMPTY (all pens in the station). Each colour uses the station pen of the same colour or name (black, red, green, blue; Tools tab).'
  :'Each item uses its own colours (set per item; “Full colour” gives every part its own pen). Every colour is drawn in one go, with a pause for a pen change between colours.'}
document.querySelectorAll('#cd_pens button').forEach(b=>b.onclick=()=>{CD.card.pens=b.dataset.v;cdPensShow();cdChanged(false)});
$('#cd_nopause').addEventListener('change',()=>{CD.card.home_pause=!$('#cd_nopause').checked;cdChanged(false)});
$('#cd_pencol').addEventListener('change',()=>{CD.card.pen_colour=$('#cd_pencol').value;cdChanged(false)});
let CVIEW='card';
function cdView(v){CVIEW=v;$('#cv_card').classList.toggle('on',v==='card');$('#cv_gcode').classList.toggle('on',v==='gcode');
 $('#cd_pic').hidden=v!=='card';$('#cd_res').hidden=v!=='gcode';if(v==='gcode')cdResult()}
async function cdResult(){const d=CD&&CD.svg&&DS.find(x=>x.svg===CD.svg);
 if(!d||!d.preview){$('#cd_resimg').hidden=true;$('#cd_resinfo').innerHTML='No G-code yet: click <b>Save &amp; generate</b> (or <b>▶ Generate &amp; draw</b>).';return}
 $('#cd_resimg').hidden=false;$('#cd_resimg').src=`/preview/${encodeURIComponent(d.preview)}?t=${Date.now()}`;
 let h=(CD.dirty?'<span class="stale">You have unsaved changes: this is the last generated version.</span><br>':'')+(d.stale?`<span class="stale">${esc(d.stale)}: generate again.</span><br>`:'');
 $('#cd_resinfo').innerHTML=h+'Reading the G-code …';
 try{const P=await api('/api/plan?file='+encodeURIComponent(d.gcode));const draws=P.steps.filter(x=>x.type==='draw');
  h+=`This is exactly what the printer will draw: ${draws.length} pen${draws.length==1?'':'s'}, ${P.changes} pen change${P.changes==1?'':'s'}, about ${Math.round(P.minutes)} min at this design's ${P.speed} % speed${P.speed!=100?` (${Math.round(P.minutes_100)} min at 100 %)`:''}.<br>`
   +draws.map(x=>`<span class="pen"><span class="sw" style="background:${esc(cssCol(x.colour))}"></span>${esc(x.label)}</span>`).join('')
   +`<br><a href="${dlink(CD.svg)}">Open the design page</a> to step through the drawing order.`}
 catch(e){h+=esc(e.message)}
 if(CVIEW==='gcode')$('#cd_resinfo').innerHTML=h}
function cdState(){const c=$('#cd_state');const d=CD&&CD.svg&&DS.find(x=>x.svg===CD.svg);c.hidden=!d;
 $('#cd_svglink').hidden=!(CD&&CD.svg);if(CD&&CD.svg){$('#cd_svglink').href='/art/'+encodeURIComponent(CD.svg);$('#cd_svglink').setAttribute('download',CD.svg)}
 $('#cd_draw').innerHTML=d&&d.gcode&&!d.stale?`<button class="needidle" onclick="cdDrawJob('${esc(d.gcode)}')">Draw (home)</button>${d.gcode_nohome?`<button class="needidle" onclick="cdDrawJob('${esc(d.gcode_nohome)}')">Draw, no home</button>`:''}<button class="qbusy" title="Add to the job queue (homes): it is drawn when the printer is free, after a knob click" onclick="cdQueue('${esc(d.gcode)}',this)">+ Add to queue</button>`:'';
 status();if(!d)return;
 c.className='chip '+(!d.gcode?'':d.stale?'warn':'ok');c.textContent=!d.gcode?'No G-code yet':d.stale?'G-code out of date':'G-code up to date';
 if(CVIEW==='gcode')cdResult()}
async function cdDrawJob(f){if(CD.dirty&&!confirm('You have unsaved changes: the G-code does not include them. Draw the saved version anyway?'))return;
 await send(f,CD.card.home_pause===false?'The pen must be ON now: it homes all axes with the pen on and starts drawing straight away (no pause).':null);$('#cd_warn').innerHTML=esc($('#log').textContent)}
async function cdSave(gen,draw){if(!$('#cd_name').value.trim()){let k=1;while(DS.some(d=>d.svg===`christmas_card_${k}.svg`))k++;$('#cd_name').value='christmas_card_'+k}
 const name=$('#cd_name').value.trim(),body={name,card:CD.card,generate:gen,overwrite:CD.svg===name.replace(/[^A-Za-z0-9_-]+/g,'_')+'.svg',folder:FOLDER};let r;
 try{r=await api('/api/card/save',body)}catch(e){
  if(/already exists/.test(e.message)&&confirm(e.message+'.\n\nReplace it?')){try{r=await api('/api/card/save',Object.assign(body,{overwrite:true}))}catch(e2){return alert('Not saved: '+e2.message)}}
  else return alert(/already exists/.test(e.message)?'Not saved: choose another name.':'Not saved: '+e.message)}
 CD.svg=r.svg;cdSetDirty(false);$('#cd_name').value=r.svg.replace(/\.svg$/,'');$('#cd_title').textContent=$('#cd_name').value;$('#cd_presets').hidden=true;
 history.replaceState(null,'','#/card/'+encodeURIComponent(r.svg));lastHash=location.hash;log(r.msg);
 await designs();cdState();
 if(gen&&r.task){const gb=['#cd_gen','#cd_gendraw','#cd_gendraw_nh'];gb.forEach(x=>$(x).disabled=true);const k=await watch(r.task,r.svg);gb.forEach(x=>$(x).disabled=false);status();
  await designs();if(!CD||CD.svg!==r.svg)return;cdState();
  if(k&&k.ok){cdView('gcode');const d=DS.find(x=>x.svg===r.svg);
   const f=d&&(draw==='nohome'?d.gcode_nohome:draw?d.gcode:null);
   if(f){await new Promise(res=>setTimeout(res,400));await cdDrawJob(f)}}}}

(async()=>{await loadSettings();route();status();await designs();resumeTasks();jobs();cam();queue();setInterval(status,3000);setInterval(queue,3000);setInterval(cam,5000)})();
</script></body></html>
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    srv = ThreadingHTTPServer((a.host, a.port), H)
    threading.Thread(target=queue_watch, daemon=True).start()   # starts the next queued job when the printer is free
    shown = "localhost" if a.host in ("127.0.0.1", "0.0.0.0") else a.host
    print(f"PlotterTwist control panel: http://{shown}:{a.port}   (OctoPrint: {octo.URL})   Ctrl+C to stop")
    if a.host == "0.0.0.0":
        print("Listening on all network interfaces, with no password.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
