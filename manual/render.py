#!/usr/bin/env python3
"""Pictures, PDF and one-file 3D version of the manual, from the 3D model:  python render.py [page ids]  (run build.py first; needs Google Chrome)"""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), "images", "manual")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def one_file():
    """The turnable manual as one HTML file, which opens with a double click (index.html needs a web server)."""
    rd = lambda f: open(os.path.join(HERE, f), "rb").read(); url = lambda b, t: f"data:{t};base64," + base64.b64encode(b).decode(); js = "text/javascript"
    draw = rd("draw.js").decode().replace("./vendor/three.module.min.js", "three").replace("base + '/model.json'", f"'{url(rd('model.json'), 'application/json')}'").replace("base + '/model.bin'", f"'{url(rd('model.bin'), 'application/octet-stream')}'")
    maps = f"""<script type="importmap">{{"imports":{{"three":"{url(rd('vendor/three.module.min.js'), js)}","draw":"{url(draw.encode(), js)}","pages":"{url(rd('pages.js'), js)}"}}}}</script>"""
    h = rd("index.html").decode().replace("'./draw.js'", "'draw'").replace("'./pages.js'", "'pages'"); assert "'/model" not in draw and "'./" not in h.split("<script", 1)[1][:400]
    open(os.path.join(out, "PlotterTwist_build_manual_3D.html"), "w").write(h.replace("<script", maps + "\n<script", 1))


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=HERE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
only = ",".join(a for a in sys.argv[1:] if not a.startswith("--")); out = next((a[6:] for a in sys.argv if a.startswith("--out=")), OUT); os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--use-angle=metal"] if sys.platform == "darwin" else [])
    pg = b.new_page(viewport={"width": 1480, "height": 1046}, device_scale_factor=1.5)
    pg.on("pageerror", lambda e: print("ERROR", e)); pg.on("console", lambda m: m.type == "error" and print("console:", m.text))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html?print={only}"); pg.wait_for_function("window.done", timeout=45000)
    for i, e in enumerate(pg.query_selector_all(".page")):
        n = e.query_selector(".num"); name = (f"{int(n.inner_text()):02d}_" if n else f"00{dict(cover='a', choose='b', **{'firmware-choice': 'f'}, hardware='c', shop='c', print='d', join='e')[e.get_attribute('id')]}_") + e.get_attribute("id")
        im = Image.open(io.BytesIO(e.screenshot())).convert("RGB").quantize(200, dither=Image.Dither.NONE); im.save(f"{out}/{name}.png", optimize=True)
    for w in pg.evaluate("""() => [...document.querySelectorAll('.page')].flatMap(p => { const r = p.getBoundingClientRect(), o = [];
        if (p.scrollHeight > p.clientHeight + 1 || p.scrollWidth > p.clientWidth + 1) o.push(p.id + ': content is cut off');
        p.querySelectorAll('.chip,aside>*,.body>*').forEach(c => { const q = c.getBoundingClientRect(); if (q.left < r.left + 4 || q.right > r.right - 4 || q.top < r.top || q.bottom > r.bottom - 4) o.push(p.id + ': outside the page: ' + c.textContent.slice(0, 40)); }); return o; })"""): print("LAYOUT", w)
    if not only: open(os.path.join(HERE, "shopping.json"), "w").write(pg.evaluate("async () => JSON.stringify((await import('./pages.js')).SHOP.map(r => Array.isArray(r.need) ? {...r, need: r.need.map(x => x[1]).join(', '), needs: r.need.map(([f, text]) => ({for: f || null, text}))} : r), null, 1)") + "\n")
    if not only: one_file(); pg.pdf(path=os.path.join(out, "PlotterTwist_build_manual.pdf"), width="1480px", height="1046px", print_background=True, prefer_css_page_size=True)
    b.close()
