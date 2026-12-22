# Tool positions (swap spring pens in the tool stations)

This file says where each swap tool sits on the printer, in **printer coordinates** (the X / Y you type in G-code), for
every tool station. It also says which numbers are certain and which you have to check on the printer. The same data
is in `data/tool_positions.json`. The control panel reads its numbers from the `gcode/toolchanger.py` presets and
`data/toolchanger.json`, which you set in the Tools tab. If you change a number in one of these places, change it in all three.

![4-port v5 vs v6](images/tool_positions_v5_v6.png)

## How sure is each number?

**Certain: measured in the CAD model and checked with the full tool, the head and the station modelled.**

| What | Value | Why |
|---|---|---|
| Slide (entrance → port) | **22 mm** | At the entrance the hooks (18 mm wide) are in the middle of the 21 mm window. After 22 mm they are fully under the lips, 2.5 mm past the window's edge, and right above the seat. |
| Entrance | port X **∓ 22** | The window is 21 mm wide in X and 19 mm in Z for a hook of 18 × 16 mm (1.5 mm each side), plus a 2 mm 45° lead-in. A tool that arrives up to **±3.5 mm** off in X or Z still goes in. |
| Depth | **Y 0 → hooks 10 mm into the station** | Y 13 (the slow start / back-off point): the hook tips are 3 mm behind the station's back face, so the head can move in X there without touching it. |
| Passing parked tools | **Y ≥ 42.5**, setting **Y 46** | Y 46 means a tool carried along the row is 3.5 mm behind the parked tools. Below Y 42.5 its hooks hit them. |
| Spacing between ports | as in the tables | These are fixed by the printed station. All the checks pass with tools in every port: slide in / out, back out, pass the row, dock / release. |

**Not certain: depends on the printer and the print, so check these on the machine.**

1. **Where the station is bolted along X.** The station slides along the extrusion, so the port X values below are where
   it *should* be bolted. Line it up as described for each station.
2. **Each port's X, to ±0.25 mm.** The seat that holds a parked tool is only **0.25 mm** bigger than the hook on each
   side. If the head stops more than 0.25 mm short of the port, the tool can't drop into its seat. If it goes more
   than 0.25 mm past, the hook hits the end of the pocket. Plastic shrinks about 0.3 % as it cools, so over the
   ~210 mm between port 1 and port 4 the printed spacing can be about 0.5 mm off. Bolting the station accurately
   therefore isn't enough: **set each port's X in the Tools tab** with the calibration below.
3. **Y 0, to ±0.3 mm.** While a tool slides along the pocket the hook has only **0.3 mm** in front and behind it. The CAD
   assumes that at Y 0 the carriage plate is 60.5 mm behind the front extrusion's inner face. That's from the model;
   it hasn't been measured on the printer. If tools rub or stick while sliding, Y 0 doesn't match. Fix it with
   **Y docked** in the Tools tab (a bit more if they rub at the front). The head can't go below Y 0.
4. **X travel.** Stock Ender 5 firmware allows X 0 … 220. v5 (#22c) needs −5.5 … 225.5. **v6 (#22d) needs only 5.25 … 214.75.**
5. **Pen tip.** On a swap tool the pen is 2 mm behind the brush axis. See "Where the pen is" below.

### Calibrating a port (do this once per port, after bolting the station)

1. Put a tool on the head by hand. Home, then bed to Z 50.
2. `G1 Y46`, then `G1 X<entrance X>`, then `G1 Y13`, then slowly `G1 Y0 F300`. The hooks should go into the window
   without touching. If they touch at the front, try `G1 Y0.3` and use that as Y docked.
3. Slide towards the port to 2 mm before its nominal X. Then go on in 0.1 mm steps (`G91`, `G1 X0.1`, `G90`) until the
   hooks just touch the end of the pocket (the tool starts to tilt or shift on the head). Go back **0.25 mm**. That
   position is this port's **X**: read it with `M114`.
4. `G1 Y13` (the station holds the tool, the magnets let go). The tool should have dropped about 1 mm into its seat
   and not wobble sideways. Then `G1 Y46`.
5. Enter that X for the port in the Tools tab, then do the same for the next port.

## The moves (what the control panel does)

- **Park a tool:** bed to Z 50 → Y 46 → X = **entrance X** → Y 13 → slowly to Y 0 (hooks through the window) → slide
  22 mm to the **port X** → wait 0.3 s → back to Y 13 (the station keeps the tool) → Y 46.
- **Pick up a tool (empty head):** bed to Z 50 → Y 46 → X = **port X** → Y 13 → slowly to Y 0 (magnets snap on, the cones
  lift the tool 1.15 mm out of its seat) → wait → slide 22 mm to the **entrance X** → Y 13 → Y 46.
- Speeds: docking 600 mm/min, sliding / backing off 900 mm/min. A job that changes tools starts and ends with the head
  **empty**.

## Ports per station

"→" = the tool slides right into the port (its entrance is on the left). "←" = it slides left (entrance on the right).

### #22c, halves 7.75 mm apart: **active setting since 2 Dec** (preset "4 ports v5, halves 7.75 mm apart (#22c, left half further left)")

The v5 station (#22c) as it is on the printer now. The right half (ports 3 + 4) is where it was in "bolted 5.5 mm left"
below, so port 4's entrance is still at X 220. The left half (ports 1 + 2) was moved **7.75 mm further left**, so the
two halves no longer touch: there's a 7.75 mm gap between them. Slide 22. The gap makes it work better, because the magnets of the neighbouring pen
holders (ports 2 and 3) pull on each other less. The build manual uses these positions too.

| Port | Port X | Slides | Entrance X |
|---|---|---|---|
| 1 | **3.25** | → right | **−18.75** |
| 2 | **60.75** | ← left | **82.75** |
| 3 | **140.5** | → right | **118.5** |
| 4 | **198.0** | ← left | **220.0** |

- **Needs X −18.75 … 220**: set **Head reaches X from −18.75 up to 220** (Tools tab, Moves; already saved). Port 1's
  moves switch the soft endstops off (`M211 S0`) for just those moves. **Check by hand first** that the head gets to
  X −18.75 without hitting anything: home, `G1 X0 F3000`, `M211 S0`, `G1 X-18.75 F1500`, `G1 X0`, `M211 S1`.
- Parked tools 2 and 3 are 79.75 mm apart (31.75 mm between the tools), so the gap changes nothing for passing the row.
- Then calibrate ports 1 and 2 again (see "Calibrating a port"): they moved, ports 3 and 4 didn't.

### #22c bolted 5.5 mm left: 28 Nov – 2 Dec (preset "4 ports v5 bolted 5.5 mm left (#22c, entrance 4 at X 220)")

The head can't get past X 220 (home switch), so #22c's port 4 entrance (225.5) was out of reach. The whole station was
bolted 5.5 mm further left, halves still touching: ports **11 → / 68.5 ← / 140.5 → / 198 ←**, entrances
**−11 / 90.5 / 118.5 / 220**, needs X −11 … 220.

### #22d, 4 ports v6: the one-piece station for any firmware (#22c performs better, but needs the plotter firmware) (Tools tab preset **"4 ports v6, entrances inside (#22d)"**)

Prints: `prints/22d_tool_station_4_ports_v6_whole.stl` (238.5 mm, fits the Core One in one piece), or the two halves
`…_left_ports_1_2.stl` + `…_right_ports_3_4.stl`.

| Port | Port X | Slides | Entrance X |
|---|---|---|---|
| 1 | **5.25** | ← left | **27.25** |
| 2 | **81.25** | → right | **59.25** |
| 3 | **138.75** | ← left | **160.75** |
| 4 | **214.75** | → right | **192.75** |

- **What changed from v5:** the directions are turned round. The entrances are now *between* ports 1 + 2 and between
  3 + 4, and the outermost points are the ports themselves. Everything is inside X 0 … 220, at least 5.25 mm from each
  end, so the soft endstops stay on and the firmware needs no change.
- **Gaps:** 9.5 mm between tools 2 and 3 when parked (as v5). Tools 1–2 and 3–4 are now **28 mm** apart (v5: 9.5),
  so the neighbour's and the head's magnets pull much less. When a tool slides in or out next to a parked one, the gap
  is 6 mm (v5: 2).
- Station X −9.25 … 229.25. M5 bolts at X −1.2 / 98 / 122 / 221.2; the halves meet at X 110.
- **Mounting:** a tool on the head at **X 81.25, Y 0**: slide the station (or the left half) until the tool drops into
  port 2's seat. With halves, line up the right half at **X 138.75** on port 3. Tighten, then calibrate every port.

### #22c, 4 ports v5 (Tools tab preset "4 ports v5, two halves (#22c)")

| Port | Port X | Slides | Entrance X |
|---|---|---|---|
| 1 | **16.5** | → right | **−5.5** |
| 2 | **74.0** | ← left | **96.0** |
| 3 | **146.0** | → right | **124.0** |
| 4 | **203.5** | ← left | **225.5** |

- Station X −21 … 241 (262 mm, two halves meeting at X 110). M5 bolts at X −13 / 98 / 122 / 233.
- **Needs X −5.5 … 225.5**, outside the stock 0 … 220. In the Tools tab set **Head reaches X from −5.5 up to 225.5**.
  Ports 1 and 4 then switch the soft endstops off (`M211 S0`) for their moves. Check by hand first that the head really gets
  there without hitting anything.

#### #22c, 4 mm further in: 28 Nov (replaced the same day by "bolted 5.5 mm left") (preset "4 ports v5, 4 mm further in (#22c, slide 26)")

Same station and entrances, but each tool slides **26 mm** instead of 22, so it ends 4 mm deeper in its port
(Roland's request, in steps 0.5 → 2.5 → 3.5 → 4 mm):

| Port | Port X | Slides | Entrance X (unchanged) |
|---|---|---|---|
| 1 | **20.5** | → right | **−5.5** |
| 2 | **70.0** | ← left | **96.0** |
| 3 | **150.0** | → right | **124.0** |
| 4 | **199.5** | ← left | **225.5** |

- Set **Slide 26** under Moves with this preset (the preset only sets the port X values).
- In the CAD the end of each pocket is only 0.25 mm past the nominal port (X 16.5 / 74 / 146 / 203.5). 4 mm further
  only works if the tools really were stopping about 4 mm short on the printer (station bolted that far off). If a
  station sits where the CAD says, the head now pushes the hook 3.75 mm into the end of the pocket: the tool tilts
  or shifts on the head, the motor may skip, or the hook can break. Watch the first park of each port at low speed; if it
  presses, take that port's X back in the Tools tab until it just doesn't.

### #22, 3 ports (preset "3 ports (#22)")

| Port | Port X | Slides | Entrance X |
|---|---|---|---|
| 1 | **47** | → right | **25** |
| 2 | **121** | → right | **99** |
| 3 | **195** | → right | **173** |

Station X 9.5 … 209.5 (200 mm), bolts at X 17.5 / 74 / 148 / 201.5. Line it up on port 1 (X 47).

### #20d, 1 port (preset "1 port (#20d)")

Port X **47** (default: bolt it anywhere and enter its X), slides → right, entrance X **25**. Station from port X − 37.5
to + 14.5, bolts at port X − 29.5 and + 6.5.

### #22b, 4 ports, old (2 mm pair gap)

Ports 24 → / 74 ← / 146 → / 196 ←, entrances 2 / 96 / 124 / 218. Replaced by #22c and #22d.

## Where the pen is on a swap tool

- The pen is on the same **X** as the nozzle / brush axis, **2 mm behind** the brush axis (towards the back of the printer).
- The pen offset in Settings (`data/calibration.json`, `pen_offset`) was measured on 3 Nov with a pen on the brush
  axis. If a swap pen draws 2 mm too far forward, set that port's **dY = +2** in the Tools tab, or re-measure the pen
  offset with a swap pen on the head.

## Which pen is in which port

The hardware doesn't fix this. It's set in `data/toolchanger.json` (Tools tab: colour + name per port). Designs set to
"Auto swap pens" pick the port whose **colour** matches, otherwise the one whose **name** matches. Make sure each port's
colour is the pen that is really in it.

## Tool geometry (holder frame, for CAD)

The holder frame measures x from the tool axis, y from the carriage plate face (y = 0, −y = forward) and z from the
back plate's bottom edge.

- Tool width 48 mm (back plate 48 × 54, z 4 … 58).
- Upper hook x ±9, neck y −52, head y −56, neck z 50 … 58; the lower hook is the same at neck z −0.5 … 7.5.
- Pocket: slide path +0.3 mm in front / behind, 0.4 below, 1.0 above; seat = hook + 0.25 mm, 0.8 mm lower (the tool
  drops 1.15 mm into it).
- Pen axis x 0, y −26.5.
- Front extrusion: inner face y −60.5, top z 14.1, top slot y −70.5.

Sources: `cad-scripts/spring_pen/tool_station_row.py` (`… 4 v6` builds #22d; writes `row.json`),
`cad-scripts/fusion_tool_station_row.py` (Fusion *Tool stations (row of 3, 1 port, row of 4)*, incl. *Tool station
row, 4 ports v6*), `gcode/toolchanger.py`.
