#!/usr/bin/env python3
"""MCP server for PlotterTwist: lets Claude (or any MCP client) work with the designs, folders, queue and printer.

It is a thin layer over the control panel's HTTP API (docs/API.md), so the panel must be running (python3 server.py).
The client starts this script itself and talks to it over stdin / stdout. Only standard-library Python.

    claude mcp add plottertwist -- python3 /path/to/mcp_server.py    (in this folder .mcp.json already does it)
    PLOTTERTWIST_URL=http://localhost:9000                           the panel's address, if it isn't the usual one

Speaks MCP 2026-07-28 (no handshake, version in every request) and the older versions that start with "initialize".
"""
import base64
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

URL = (os.environ.get("PLOTTERTWIST_URL") or os.environ.get("PAINTRIG_URL") or "http://localhost:8765").rstrip("/")
INFO = {"name": "plottertwist", "version": "1.0.0"}
MODERN = ["2026-07-28"]
LEGACY = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
META = "io.modelcontextprotocol/"
INSTRUCTIONS = (
    "PlotterTwist: designs for a pen plotter (a converted 3D printer). A design is an SVG with settings; it has a "
    "unique name and can be in a folder (\"Christmas/2026\"; \"\" is the top level). To draw one: upload_svg or create_letter, "
    "generate_gcode, look at preview_design, then start_job or queue_add with the G-code file name. "
    "start_job, queue_start and resume_job MOVE THE REAL MACHINE: only call them when the user has said that the paper "
    "and pen are ready. Removed designs can be restored.")


class Fail(Exception):
    pass


def call(path, body=None, raw=None, binary=False, **query):
    q = {k: v for k, v in query.items() if v is not None}
    url = URL + path + ("?" + urllib.parse.urlencode(q) if q else "")
    data = raw if raw is not None else None if body is None else json.dumps(body).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=620) as r:
            out = r.read()
    except urllib.error.HTTPError as e:
        text = e.read().decode(errors="replace")
        try:
            text = json.loads(text)["error"]
        except (ValueError, KeyError, TypeError):
            pass
        raise Fail(text)
    except OSError as e:
        raise Fail(f"Can't reach the control panel at {URL} ({getattr(e, 'reason', e)}). Start it: python3 server.py")
    return out if binary else json.loads(out)


def svg(name):
    return name if name.endswith(".svg") else name + ".svg"


def wait_task(task, timeout):
    end = time.time() + timeout
    while True:
        t = call("/api/task", id=task)
        if t["done"] or time.time() > end:
            break
        time.sleep(0.5)
    if t["done"] and not t["ok"]:
        raise Fail("Generating failed: " + t["msg"])
    return dict(t, task=task)


def generated(r, name, timeout=300):
    """The answer of a call that may have started G-code generation, with the result of that."""
    if not r.get("task"):
        return r
    t = wait_task(r["task"], timeout)
    if t["done"]:
        d = call("/api/design", svg=svg(name))["design"] or {}
        t.update(gcode=d.get("gcode"), gcode_nohome=d.get("gcode_nohome"), stale=d.get("stale"))
    return dict(r, generation=t)


def short(d):
    out = {k: d.get(k) for k in ("stem", "folder", "gcode", "gcode_nohome", "stale", "tags")}
    out["name"] = out.pop("stem")
    out.update({k: True for k in ("fav", "hidden", "card") if d.get(k)})
    if d.get("duplicates"):
        out["duplicates_in"] = d["duplicates"]
    return out


TOOLS = []


def tool(name, description, props=None, required=(), read=False, destructive=False):
    def add(fn):
        TOOLS.append({"name": name, "description": description, "fn": fn,
                      "inputSchema": {"type": "object", "properties": props or {}, "required": list(required),
                                      "additionalProperties": False},
                      "annotations": {"readOnlyHint": read, "destructiveHint": destructive, "openWorldHint": False}})
        return fn
    return add


def S(d):
    return {"type": "string", "description": d}


def B(d):
    return {"type": "boolean", "description": d}


NAME = {"name": S("Design name, e.g. calibration_card")}
FOLDER = {"folder": S("Folder path, e.g. Christmas/2026; \"\" = the top level. Must exist (create_folder)")}
READY = {"ready": B("true only if the user said, for this job, that the paper is in place and the pen / tool is as the "
                    "job needs it")}


def need_ready(a):
    if a.get("ready") is not True:
        raise Fail("Not started. Ask the user to check the paper and the pen first, then call again with ready=true")


# ------------------------------------------------------------ designs and folders
@tool("list_folders", "All design folders, with the number of designs in each.", read=True)
def _(a):
    return call("/api/folders")


@tool("create_folder", "Make a folder for designs (parent folders are made too).", {"path": FOLDER["folder"]}, ["path"])
def _(a):
    return call("/api/folders", {"op": "create", "path": a["path"]})["msg"]


@tool("rename_folder", "Rename or move a folder; its designs go along.",
      {"path": S("The folder now"), "to": S("The whole new path")}, ["path", "to"])
def _(a):
    return call("/api/folders", {"op": "rename", "path": a["path"], "to": a["to"]})["msg"]


@tool("delete_folder", "Delete an EMPTY folder. Refused while there is anything in it.", {"path": S("Folder path")}, ["path"])
def _(a):
    return call("/api/folders", {"op": "delete", "path": a["path"]})["msg"]


@tool("list_designs", "The designs, with their folder, G-code files and whether the G-code is out of date (stale).",
      {"folder": S("Only this folder (\"\" = designs that are in no folder). Leave out for every design"),
       "recursive": B("With folder: also the folders below it")}, read=True)
def _(a):
    if "folder" in a:
        return [short(d) for d in call("/api/designs", folder=a["folder"], recursive=int(bool(a.get("recursive"))))]
    return [short(d) for d in call("/api/designs")]


@tool("get_design", "One design: settings, size, colours, G-code state.", NAME, ["name"], read=True)
def _(a):
    return call("/api/design", svg=svg(a["name"]))


@tool("preview_design", "The picture of how the design is drawn on the paper (needs generated G-code).", NAME, ["name"], read=True)
def _(a):
    d = call("/api/design", svg=svg(a["name"]))["design"] or {}
    if not d.get("preview"):
        raise Fail("No preview yet: call generate_gcode first (previews need matplotlib in the Python that runs server.py)")
    img = call("/preview/" + urllib.parse.quote(d["preview"]), binary=True)
    out = [{"type": "image", "data": base64.b64encode(img).decode(), "mimeType": "image/png"}]
    if d.get("stale"):
        out.append({"type": "text", "text": "Out of date: " + d["stale"]})
    return {"content": out}


@tool("move_designs", "Move designs to a folder. Their G-code and settings stay valid.",
      dict(folder=S("Folder path; \"\" = the top level"), create=B("Make the folder if it doesn't exist"), names={"type": "array", "items": {"type": "string"}, "minItems": 1, "description": "Design names"}),
      ["names", "folder"])
def _(a):
    return call("/api/move", {"svgs": [svg(n) for n in a["names"]], "folder": a["folder"],
                              "create": bool(a.get("create"))})["msg"]


@tool("upload_svg", "Save an SVG drawing as a design. Only its lines are drawn (no fills, no text elements).",
      dict(NAME, svg=S("The SVG file's text"), overwrite=B("Replace the design with this name (it stays in its folder)"),
           **FOLDER), ["name", "svg"], destructive=True)
def _(a):
    return call("/api/upload", raw=a["svg"].encode(), name=svg(a["name"]), folder=a.get("folder"),
                overwrite=int(bool(a.get("overwrite"))))


@tool("update_design", "Change some of a design's settings; the others stay as they are. Settings: size (% of the largest "
      "that fits), rotate (0/90/180/270), shift_x, shift_y (mm), margin (mm), speed (%), sort (nearest line first), "
      "pen_mode (one / manual / auto), pens ({svg colour: {colour, name, tool}}), order (svg colours), drag, min_line (mm), "
      "home_pause. See get_design for the current ones.",
      dict(NAME, settings={"type": "object", "description": "The settings to change"},
           generate=B("Also generate the G-code and wait for it")), ["name", "settings"])
def _(a):
    cfg = call("/api/design", svg=svg(a["name"]))["config"]
    unknown = set(a["settings"]) - set(cfg)
    if unknown:
        raise Fail("Unknown settings: " + ", ".join(sorted(unknown)))
    new = dict(cfg, **a["settings"])
    if "pens" in a["settings"]:
        new["pens"] = dict(cfg["pens"], **a["settings"]["pens"])
    if "by_colour" in a["settings"] and "pen_mode" not in a["settings"]:
        new["pen_mode"] = None
    return generated(call("/api/design", {"svg": svg(a["name"]), "config": new, "generate": bool(a.get("generate"))}), a["name"])


@tool("generate_gcode", "Make the G-code and preview for a design with its settings, and wait until it is done.", NAME, ["name"])
def _(a):
    return generated(call("/api/generate", {"svg": svg(a["name"])}), a["name"])


@tool("task_status", "Progress of a G-code generation that was still running.", {"task": S("Task id")}, ["task"], read=True)
def _(a):
    return call("/api/task", id=a["task"])


@tool("flag_design", "Mark a design as favourite and / or hide it in the panel's list.",
      dict(NAME, favourite=B("Favourite or not"), hidden=B("Hidden or not")), ["name"])
def _(a):
    return call("/api/library", dict({k: a[k] for k in ("favourite", "hidden") if k in a}, svg=svg(a["name"])))["msg"]


@tool("remove_design", "Take a design out of the list. Its files are kept and restore_design brings it back.", NAME, ["name"],
      destructive=True)
def _(a):
    return call("/api/remove", {"svg": svg(a["name"])})["msg"]


@tool("list_removed", "Removed designs that can be restored.", read=True)
def _(a):
    return call("/api/removed")


@tool("restore_design", "Bring a removed design back to its folder.", {"id": S("id from list_removed")}, ["id"])
def _(a):
    return call("/api/restore", {"id": a["id"]})["msg"]


# ------------------------------------------------------------ letters and cards
@tool("letter_options", "The handwriting fonts and default options for create_letter.", read=True)
def _(a):
    r = call("/api/letter/fonts")
    return {"fonts": [{k: v for k, v in f.items() if k not in ("d", "bbox")} for f in r["fonts"]], "defaults": r["defaults"]}


@tool("create_letter", "Write a hand-written letter or text as a design. In the text, >> at a line start puts the line on "
      "the right and ^^ centres it.",
      dict(NAME, text=S("The text"), options={"type": "object", "description": "font, size, align, ...: see letter_options"},
           generate=B("Also generate the G-code and wait for it"), overwrite=B("Replace the letter with this name"), **FOLDER),
      ["name", "text"], destructive=True)
def _(a):
    r = call("/api/letter/save", {"name": a["name"], "params": dict(a.get("options") or {}, text=a["text"]),
                                  "folder": a.get("folder"), "generate": bool(a.get("generate")), "overwrite": bool(a.get("overwrite"))})
    return generated(r, r["svg"])


@tool("card_options", "What a Christmas card can be made of: items with their options, pen colours, ready-made cards.", read=True)
def _(a):
    return call("/api/card/meta")


@tool("create_card", "Compose a Christmas card as a design, from the items in card_options (start from one of its presets).",
      dict(NAME, card={"type": "object", "description": "The card, in the form of a preset from card_options"},
           generate=B("Also generate the G-code and wait for it"), overwrite=B("Replace the card with this name"), **FOLDER),
      ["name", "card"], destructive=True)
def _(a):
    r = call("/api/card/save", {"name": a["name"], "card": a["card"], "folder": a.get("folder"),
                                "generate": bool(a.get("generate")), "overwrite": bool(a.get("overwrite"))})
    return generated(r, r["svg"])


# ------------------------------------------------------------ printer and queue
@tool("printer_status", "What the machine is doing now: state, file, progress.", read=True)
def _(a):
    return call("/api/status")


@tool("camera_snapshot", "A picture from the machine's webcam.", read=True)
def _(a):
    return {"content": [{"type": "image", "data": base64.b64encode(call("/api/snapshot", binary=True)).decode(), "mimeType": "image/jpeg"}]}


@tool("get_settings", "Pen offset, printable area, speeds and the active drawing setup (A5 card or A4 plate).", read=True)
def _(a):
    return call("/api/settings")


@tool("job_plan", "What a G-code file does, in order: homing, pauses, pens, tool changes, time.",
      {"file": S("G-code file name")}, ["file"], read=True)
def _(a):
    p = call("/api/plan", file=a["file"])
    return {k: v for k, v in p.items() if len(json.dumps(v)) < 20000}   # without the drawn lines themselves


@tool("start_job", "Start drawing a G-code file NOW on the real machine. A file without _nohome homes first.",
      dict({"file": S("G-code file name from list_designs")}, **READY), ["file", "ready"], destructive=True)
def _(a):
    need_ready(a)
    return call("/api/send", {"file": a["file"]})["msg"]


@tool("pause_job", "Pause the running job.")
def _(a):
    return call("/api/action", {"action": "pause"})["msg"]


@tool("resume_job", "Go on with a paused job (the machine moves).", READY, ["ready"], destructive=True)
def _(a):
    need_ready(a)
    return call("/api/action", {"action": "resume"})["msg"]


@tool("cancel_job", "Stop the running job for good.", destructive=True)
def _(a):
    return call("/api/action", {"action": "cancel"})["msg"]


@tool("get_queue", "The job queue.", read=True)
def _(a):
    return call("/api/queue")


@tool("queue_add", "Add a G-code file to the end of the queue. If the queue is on, it starts by itself when its turn comes "
      "(after a knob click on the machine).", {"file": S("G-code file name")}, ["file"])
def _(a):
    return call("/api/queue", {"op": "add", "file": a["file"]})["msg"]


@tool("queue_edit", "Remove a job from the queue, move it up or down, or stop the queue after the running job.",
      {"op": {"type": "string", "enum": ["remove", "up", "down", "stop"]}, "id": S("The job's id from get_queue (not for stop)")}, ["op"])
def _(a):
    return call("/api/queue", {"op": a["op"], "id": a.get("id")})["msg"]


@tool("queue_start", "Turn the queue on: the first job starts NOW on the real machine if it is free.", READY, ["ready"], destructive=True)
def _(a):
    need_ready(a)
    return call("/api/queue", {"op": "start"})["msg"]


# ------------------------------------------------------------ MCP over stdin / stdout
class RpcError(Exception):
    def __init__(self, code, message, data=None):
        super().__init__(message)
        self.err = dict({"code": code, "message": message}, **({"data": data} if data else {}))


TYPES = {"string": str, "boolean": bool, "object": dict, "array": list}


def run_tool(params):
    t = next((t for t in TOOLS if t["name"] == params.get("name")), None)
    if not t:
        raise RpcError(-32602, f"Unknown tool: {params.get('name')}")
    a, sch = params.get("arguments") or {}, t["inputSchema"]
    try:
        for k in sch["required"]:
            if k not in a:
                raise Fail(f"{k} is missing")
        for k, v in a.items():
            p = sch["properties"].get(k)
            if not p:
                raise Fail(f"Unknown argument: {k}")
            if not isinstance(v, TYPES[p["type"]]) or "enum" in p and v not in p["enum"] or \
                    p["type"] == "array" and not (v and all(isinstance(x, str) for x in v)):
                raise Fail(f"{k}: expected {p.get('enum') or p['type']}")
        r = t["fn"](a)
    except Fail as e:
        return {"content": [{"type": "text", "text": str(e)}], "isError": True}
    except Exception as e:
        return {"content": [{"type": "text", "text": f"{type(e).__name__}: {e}"}], "isError": True}
    if isinstance(r, dict) and "content" in r:
        return r
    return {"content": [{"type": "text", "text": r if isinstance(r, str) else json.dumps(r, ensure_ascii=False, indent=1)}]}


def handle(method, params):
    version = (params.get("_meta") or {}).get(META + "protocolVersion")
    if version is not None and version not in MODERN:
        raise RpcError(-32022, "Unsupported protocol version", {"supported": MODERN + LEGACY, "requested": version})
    if method == "initialize":
        asked = params.get("protocolVersion")
        return {"protocolVersion": asked if asked in LEGACY else LEGACY[0], "capabilities": {"tools": {}},
                "serverInfo": INFO, "instructions": INSTRUCTIONS}
    if method == "ping":
        return {}
    cache = {"ttlMs": 3600000, "cacheScope": "public"}
    if method == "server/discover":
        r = dict(cache, supportedVersions=MODERN, capabilities={"tools": {}}, instructions=INSTRUCTIONS)
        version = version or MODERN[0]
    elif method == "tools/list":
        r = {"tools": [{k: v for k, v in t.items() if k != "fn"} for t in TOOLS]}
        if version:
            r.update(cache)
    elif method == "tools/call":
        r = run_tool(params)
    else:
        raise RpcError(-32601, f"Unknown method: {method}")
    if version:
        r = dict(r, resultType="complete", _meta={META + "serverInfo": INFO})
    return r


OUT = threading.Lock()
CANCELLED = set()


def send(msg):
    with OUT:
        sys.stdout.write(json.dumps(dict(jsonrpc="2.0", **msg)) + "\n")
        sys.stdout.flush()


def answer(m):
    params = m.get("params") if isinstance(m.get("params"), dict) else {}
    try:
        out = {"id": m["id"], "result": handle(m["method"], params)}
    except RpcError as e:
        out = {"id": m["id"], "error": e.err}
    if m["id"] in CANCELLED:
        CANCELLED.discard(m["id"])
    else:
        send(out)


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    running = []
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            m = json.loads(line)
        except ValueError:
            send({"id": None, "error": {"code": -32700, "message": "Not JSON"}})
            continue
        if not isinstance(m, dict) or not isinstance(m.get("method"), str):
            send({"id": None, "error": {"code": -32600, "message": "Not a request"}})
        elif "id" not in m:
            if m["method"] == "notifications/cancelled":
                rid = (m.get("params") or {}).get("requestId")
                if any(t.is_alive() and t.name == repr(rid) for t in running):
                    CANCELLED.add(rid)
        else:   # each request in its own thread: a long generation doesn't hold up the others
            running = [t for t in running if t.is_alive()]
            running.append(threading.Thread(target=answer, args=(m,), name=repr(m["id"]), daemon=True))
            running[-1].start()
    for t in running:   # stdin closed: let what is nearly done finish, then exit
        t.join(2)


if __name__ == "__main__":
    main()
