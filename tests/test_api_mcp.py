#!/usr/bin/env python3
"""Checks the design folders, the HTTP API and the MCP server, on a temporary copy that can't reach the printer.

    python3 tests/test_api_mcp.py
"""
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60">'
       '<path d="M0 0 L100 0 L100 60 L0 60 Z" fill="none" stroke="#111111"/></svg>')


class Rig(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="plottertwist-test-")
        for f in ("server.py", "mcp_server.py"):
            shutil.copy(os.path.join(ROOT, f), cls.tmp)
        os.makedirs(os.path.join(cls.tmp, "gcode"))
        for f in os.listdir(os.path.join(ROOT, "gcode")):
            if f.endswith(".py"):
                shutil.copy(os.path.join(ROOT, "gcode", f), os.path.join(cls.tmp, "gcode"))
        shutil.copytree(os.path.join(ROOT, "fonts"), os.path.join(cls.tmp, "fonts"))
        shutil.copytree(os.path.join(ROOT, "data"), os.path.join(cls.tmp, "data"),
                        ignore=shutil.ignore_patterns("queue*", "job_uploads", "library.json", "aoc*"))
        cls.art = os.path.join(cls.tmp, "art")
        os.makedirs(cls.art)
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            cls.url = f"http://127.0.0.1:{s.getsockname()[1]}"
        env = dict(os.environ, OCTOPRINT_URL="http://127.0.0.1:9", OCTOPRINT_KEY="test", PLOTTERTWIST_URL=cls.url)
        cls.log = open(os.path.join(cls.tmp, "log"), "w")
        cls.srv = subprocess.Popen([sys.executable, "server.py", "--port", cls.url.rsplit(":", 1)[1]], cwd=cls.tmp, env=env,
                                   stdout=cls.log, stderr=cls.log)
        for _ in range(100):
            try:
                urllib.request.urlopen(cls.url + "/api")
                break
            except OSError:
                time.sleep(0.1)
        cls.mcp = subprocess.Popen([sys.executable, "mcp_server.py"], cwd=cls.tmp, env=env, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, text=True, encoding="utf-8")
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        cls.mcp.stdin.close()
        cls.mcp_exit = cls.mcp.wait(10)
        cls.mcp.stdout.close()
        cls.srv.terminate()
        cls.srv.wait(10)
        cls.log.close()
        shutil.rmtree(cls.tmp)

    def api(self, path, body=None, raw=None, code=200):
        data = raw if raw is not None else None if body is None else json.dumps(body).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(self.url + path, data=data)) as r:
                got, out = r.status, r.read()
        except urllib.error.HTTPError as e:
            got, out = e.code, e.read()
            e.close()
        self.assertEqual(got, code, out[:300])
        return json.loads(out) if out[:1] in b"{[" else out

    def rpc(self, method, params=None):
        type(self).n += 1
        self.mcp.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}}) + "\n")
        self.mcp.stdin.flush()
        m = json.loads(self.mcp.stdout.readline())
        self.assertEqual(m["id"], self.n)
        return m

    def tool(self, name, /, error=False, **args):
        r = self.rpc("tools/call", {"name": name, "arguments": args})["result"]
        self.assertEqual(bool(r.get("isError")), error, r["content"][0].get("text"))
        c = r["content"][0]
        if c["type"] == "image":
            return c
        try:
            return json.loads(c["text"])
        except ValueError:
            return c["text"]

    def has(self, *p):
        return os.path.exists(os.path.join(self.art, *p))

    def test_folders(self):
        up = lambda n, f="", more="", code=200: self.api(
            f"/api/upload?name={n}.svg&folder={urllib.parse.quote(f)}{more}", raw=SVG.encode(), code=code)
        self.api("/api/folders", {"op": "create", "path": "Kerst & nieuw/2026"})
        up("box", "Kerst & nieuw/2026")
        up("box", "", code=400)                              # names are unique over all folders
        up("BOX", "", code=400)
        up("box", "", "&overwrite=1")                        # replaced where it is
        self.assertTrue(self.has("Kerst & nieuw", "2026", "box.svg"))
        self.assertFalse(self.has("box.svg"))
        up("nope", "Missing", code=400)
        for bad in ("../x", "_removed", ".git", "a//b", "a/../b", "", "/", "a<b"):
            self.api("/api/folders", {"op": "create", "path": bad}, code=400)
        for bad in ("../gcode", "_removed"):
            self.api("/api/move", {"svg": "box.svg", "folder": bad}, code=400)
            self.api("/api/move", {"svg": "box.svg", "folder": bad, "create": True}, code=400)
        self.api("/api/design?svg=" + urllib.parse.quote("../server.py", safe=""), code=400)
        t = self.api("/api/generate", {"svg": "box.svg"})["task"]
        while not self.api("/api/task?id=" + t)["done"]:
            time.sleep(0.2)
        self.assertTrue(self.api("/api/task?id=" + t)["ok"], self.api("/api/task?id=" + t)["msg"])
        d = self.api("/api/designs?folder=" + urllib.parse.quote("Kerst & nieuw") + "&recursive=1")[0]
        self.assertEqual((d["folder"], d["gcode"], d["stale"]), ("Kerst & nieuw/2026", "box_pen.gcode", None))
        self.assertEqual(self.api("/api/designs?folder="), [x for x in self.api("/api/designs") if not x["folder"]])
        self.api("/api/library", {"svg": "box.svg", "favourite": True})
        self.api("/api/move", {"svg": "box.svg", "folder": ""})   # settings go along, G-code stays valid
        self.assertTrue(self.has("box.svg") and self.has("box.design.json"))
        d = next(x for x in self.api("/api/designs") if x["svg"] == "box.svg")
        self.assertEqual((d["folder"], d["gcode"], d["stale"], d["fav"]), ("", "box_pen.gcode", None, True))
        self.assertIn(b"<svg", self.api("/art/box.svg"))
        self.api("/api/move", {"svg": "box.svg", "folder": "kerst & nieuw"})
        self.api("/api/folders", {"op": "delete", "path": "Kerst & nieuw"}, code=400)
        self.api("/api/folders", {"op": "rename", "path": "Kerst & nieuw", "to": "Kerst & nieuw/x"}, code=400)
        self.api("/api/folders", {"op": "rename", "path": "Kerst & nieuw", "to": "kerst"})
        self.assertTrue(self.has("kerst", "box.svg"))
        self.api("/api/remove", {"svg": "box.svg"})
        self.api("/api/folders", {"op": "delete", "path": "kerst/2026"})
        self.api("/api/folders", {"op": "delete", "path": "kerst"})
        self.api("/api/restore", {"id": self.api("/api/removed")[0]["id"]})   # its folder comes back
        self.assertTrue(self.has("kerst", "box.svg") and self.has("kerst", "box.design.json"))
        os.makedirs(os.path.join(self.art, "zz"))            # the same name twice, put there by hand
        shutil.copy(os.path.join(self.art, "kerst", "box.svg"), os.path.join(self.art, "zz"))
        d = [x for x in self.api("/api/designs") if x["svg"] == "box.svg"]
        self.assertEqual([(x["folder"], x["duplicates"]) for x in d], [("kerst", ["zz"])])

    def test_api_index(self):
        for e in self.api("/api")["endpoints"]:
            method, path = e.split()
            if method == "GET" and "<" not in path and path != "/api/snapshot":
                try:
                    with urllib.request.urlopen(self.url + path) as r:
                        self.assertEqual(r.status, 200, e)
                except urllib.error.HTTPError as x:       # a missing ?svg= / ?file= is a 400, never "not found"
                    self.assertEqual(x.code, 400, e)
                    x.close()

    def test_setups(self):
        """A drawing is fitted to the area of the setup that is active."""
        self.api("/api/upload?name=fit.svg", raw=SVG.encode())
        for setup in ("a5", "a4"):
            self.api("/api/settings/setup", {"setup": setup})
            a = self.api("/api/settings")["area"]
            t = self.api("/api/generate", {"svg": "fit.svg"})["task"]
            while not self.api("/api/task?id=" + t)["done"]:
                time.sleep(0.2)
            self.assertIn(f"X{a['x0']:.1f}-{a['x1']:.1f} Y{a['y0']:.1f}-{a['y1']:.1f}", self.api("/api/task?id=" + t)["msg"])

    def test_mcp(self):
        r = self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}})["result"]
        self.assertEqual(r["protocolVersion"], "2025-06-18")
        meta = {"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}
        r = self.rpc("server/discover", meta)["result"]
        self.assertEqual((r["supportedVersions"], r["resultType"]), (["2026-07-28"], "complete"))
        self.assertIn("ttlMs", self.rpc("tools/list", meta)["result"])
        meta["_meta"]["io.modelcontextprotocol/protocolVersion"] = "1900-01-01"
        self.assertEqual(self.rpc("tools/list", meta)["error"]["code"], -32022)
        self.assertEqual(self.rpc("nope")["error"]["code"], -32601)
        self.assertGreater(len(self.rpc("tools/list")["result"]["tools"]), 20)
        self.tool("create_folder", path="Letters")
        r = self.tool("create_letter", name="hoi", text="Hoi é 猫", folder="Letters", generate=True)
        self.assertTrue(r["generation"]["ok"])
        self.assertEqual(r["generation"]["gcode"], "hoi_pen.gcode")
        self.assertTrue(self.has("Letters", "hoi.letter.json"))
        self.tool("create_letter", name="hoi", text="Dag", overwrite=True)   # stays in its folder
        self.assertTrue(self.has("Letters", "hoi.svg") and not self.has("hoi.svg"))
        self.tool("upload_svg", name="vak", svg=SVG)
        r = self.tool("update_design", name="vak", settings={"size": 50}, generate=True)
        self.assertTrue(r["generation"]["ok"])
        self.tool("update_design", name="vak", settings={"speed": 80})
        p = os.path.join(self.art, "vak.design.json")
        with open(p) as f:
            d = dict(json.load(f), dip={"manual": True, "every": 99})
        with open(p, "w") as f:
            json.dump(d, f)
        self.tool("update_design", name="vak", settings={"margin": 2})
        with open(p) as f:
            self.assertEqual(json.load(f)["dip"], d["dip"])        # hand-written settings survive
        c = self.tool("get_design", name="vak")["config"]
        self.assertEqual((c["size"], c["speed"]), (50, 80))
        self.tool("update_design", error=True, name="vak", settings={"sise": 50})
        if importlib.util.find_spec("matplotlib"):         # without it svg_pen.py makes no preview
            self.assertEqual(self.tool("preview_design", name="vak")["mimeType"], "image/png")
        self.assertIsInstance(self.tool("job_plan", file="vak_pen.gcode"), dict)
        self.tool("move_designs", error=True, names=["vak"], folder="Nieuw/diep")
        self.tool("move_designs", names=["vak"], folder="Nieuw/diep", create=True)
        self.assertTrue(self.has("Nieuw", "diep", "vak.svg"))
        self.tool("move_designs", names=["vak"], folder="Letters")
        self.assertEqual({d["name"] for d in self.tool("list_designs", folder="Letters")}, {"hoi", "vak"})
        card = self.tool("card_options")["presets"]
        card = card[0] if isinstance(card, list) else next(iter(card.values()))
        self.tool("create_card", name="kaart", card=card.get("card", card), folder="Letters")
        self.assertTrue(self.has("Letters", "kaart.card.json"))
        self.assertFalse(self.tool("printer_status")["ok"])
        self.assertIn("Ask the user", self.tool("start_job", error=True, file="vak_pen.gcode", ready=False))
        self.tool("start_job", error=True, file="vak_pen.gcode", ready=True)   # no printer here
        self.tool("queue_add", file="vak_pen.gcode")
        i = self.tool("get_queue")["items"][0]["id"]
        self.tool("queue_edit", op="remove", id=i)
        self.assertEqual(self.tool("get_queue")["items"], [])
        self.tool("remove_design", name="vak")
        self.tool("restore_design", id=next(x["id"] for x in self.tool("list_removed") if x["svg"] == "vak.svg"))
        self.tool("get_design", error=True, name="../server")


if __name__ == "__main__":
    unittest.main()
