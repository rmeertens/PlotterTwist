# API and MCP server

Everything the control panel's page does goes through its HTTP API, so scripts can do the same. `mcp_server.py` offers
it to Claude (or any other MCP client). Both need the panel to be running: `python3 server.py`.

⚠️ There is no password. The panel only listens on this computer unless you start it with `--host 0.0.0.0`; whoever can
reach it can move the machine.

## HTTP API

Address: `http://localhost:8765`. Requests and answers are JSON. Errors have status 4xx/5xx and `{"error": "…"}`.
`GET /api` lists every endpoint. The main ones:

| Request | Body / query | |
|---|---|---|
| `GET /api/folders` | | every folder: `path` (`""` = no folder), `name`, `designs` (in it), `total` (also below it) |
| `POST /api/folders` | `{"op":"create","path":"Christmas/2026"}` | makes the folders above it too |
| | `{"op":"rename","path":"Christmas","to":"Xmas"}` | `to` is the whole new path, so this can also move a folder |
| | `{"op":"delete","path":"Xmas"}` | only an empty folder |
| `GET /api/designs` | `?folder=Christmas&recursive=1` (optional) | the designs with their folder, G-code and whether it is out of date |
| `POST /api/move` | `{"svg":"a.svg","folder":"Christmas"}` or `{"svgs":[…],"folder":""}` | `"create":true` makes the folder if needed |
| `POST /api/upload` | `?name=a.svg&folder=Christmas`, the SVG as body | `&overwrite=1` replaces the design where it is |
| `GET /api/design` | `?svg=a.svg` | settings, size, colours |
| `POST /api/design` | `{"svg":"a.svg","config":{…},"generate":true}` | `config` replaces **all** settings: start from the ones you got |
| `POST /api/generate` | `{"svg":"a.svg"}` | makes the G-code in the background: `{"task":"t…"}` |
| `GET /api/task` | `?id=t…` | progress: `pct`, `done`, `ok`, `msg` |
| `POST /api/letter/save` | `{"name":"hello","params":{"text":"Hi!"},"folder":"Letters","generate":true}` | |
| `POST /api/queue` | `{"op":"add","file":"a_pen.gcode"}` | also `remove`, `up`, `down` (with `id`), `clear`, `start`, `stop` |
| `POST /api/send` | `{"file":"a_pen.gcode"}` | ⚠️ starts drawing **now** |

```bash
curl -X POST localhost:8765/api/folders -d '{"op":"create","path":"Christmas"}'
curl -X POST 'localhost:8765/api/upload?name=star.svg&folder=Christmas' --data-binary @star.svg
curl -X POST localhost:8765/api/generate -d '{"svg":"star.svg"}'
```

## MCP server

Claude Code finds it by itself in this folder (`.mcp.json`; it asks once whether to use it). From anywhere else:

```bash
claude mcp add plottertwist -- python3 /path/to/mcp_server.py
```

Claude desktop app: add this to `claude_desktop_config.json`:

```json
{"mcpServers": {"plottertwist": {"command": "python3", "args": ["/path/to/mcp_server.py"]}}}
```

If the panel is at another address, set `PLOTTERTWIST_URL`.

Tools: folders (list, create, rename, delete), designs (list, get, preview, move, upload, change settings, generate,
flag, remove, restore), letters and Christmas cards, printer status, camera, settings, job plan, and starting, pausing,
cancelling and queueing jobs. The tools that can set the machine going (`start_job`, `resume_job`, `queue_start`) only
work with `ready: true`, which the model may only pass after you said that the paper and pen are in place. Homing,
jogging and tool-station moves are not offered: use the panel.

## Tests

```bash
python3 tests/test_api_mcp.py
```

Runs on a temporary copy with an unreachable printer address, so nothing can move.
