# PlotterTwist

PlotterTwist turns an **old Creality Ender 5** into a machine that paints **A5 Christmas cards** with a
real brush (or draws with a pen), using **acrylic paint in Bonne Maman mini jam jars**.
The hotend comes off and a magnetic quick-swap brush holder goes on in its place. A modular fixture on
the bed holds the card and the paint jars.

You can print the parts on the Ender 5 itself, before you convert it, or on a second 3D printer. We recommend a
**Prusa CORE One+**, which the parts were designed for. The three wide A5 parts also come in split versions that fit the Ender 5.

> **Status (December 2026):** in use. It draws cards, letters and SVG files with pens from a browser control panel, and
> can paint a brush-stroke fir tree. Swapping pens automatically from the tool station is optional. This is a hobby build
> that keeps changing: parts marked *prototype* or *experimental* below are just that. See
> [What's not done yet](#7-whats-not-done-yet).

---

## Contents

0. [**Build manual**](#0-build-manual) (flat-pack style, start here)
1. [How it works (overview)](#1-how-it-works-overview)
2. [Folder contents](#2-folder-contents)
3. [Parts to print and hardware to buy](#3-parts-to-print-and-hardware-to-buy)
4. [Assumptions and where each number came from](#4-assumptions-and-where-each-number-came-from)
5. [Check these before printing](#5-check-these-before-printing)
6. [Coordinate systems and the coordinates file](#6-coordinate-systems-and-the-coordinates-file)
7. [What's not done yet](#7-whats-not-done-yet)
8. [How to change the design](#8-how-to-change-the-design)
9. [Design decisions and history](#9-design-decisions-and-history)

---

## 0. Build manual

**[Download the PDF](images/manual/PlotterTwist_build_manual.pdf)**, or download the
**[3D version](images/manual/PlotterTwist_build_manual_3D.html)** and open it in your browser: there you can turn every step and slide
the parts together.

New parts are yellow, parts that are already there are grey, and magnets are red. The number on a part is the number of its print file.

<p align="center"><img src="images/manual/00a_cover.png" width="820" alt="PlotterTwist: an old Ender 5 that draws and paints"></p>

<p align="center"><img src="images/manual/00b_choose.png" width="820" alt="Choose your setup: A5 or A4, fixed pen, brush or spring pen, swapped by hand or by the printer"></p>

| Choice | | Print | Steps |
|---|---|---|---|
| **Everyone** | | `05` ×4, `06b` | 2, 4, 5, 16 to 20, 22 |
| **Size** | **A5 card**, for pens and brushes | `01`, `02`, `03`, or split | 1, 6 to 8 |
| | **A4 sheet**, pens only | `25d` ×2 | 9 |
| **Tool** | **Spring pen** (start with one): for pens of 9, 9.5 or 10 mm. Springs press it down, and you tune the pressure | `18g` and `19f` for each pen | 12 to 14 |
| | **Fixed pen**: the least to build, but the height needs **precise calibration** | `16` for each pen | 10 |
| | **Brush**: gravity presses it down. A5 only | `07`, `08` | 11 |
| **Paint**, for a brush | **Flat palette**: six colours on a throw-away sticker | `04b`, `04c` | |
| | **Jam jars**: a tray for five small jars | `04` | |
| | **No tray**: you keep the paint next to the printer | | |
| **Who swaps the pens** | **You, by hand** (start with this): works with every holder | | |
| | **The printer**, from a station in **one piece**: four spring pens. Works with any firmware, performs less well | `22d` | 15, 21 |
| | **The printer**, from a station in **two pieces**: four spring pens. Performs better, because a gap between the halves keeps the magnets of pens 2 and 3 apart. Needs the plotter firmware | `22c` (both halves) | 3, 15, 21 |
| **Where you print** | **On a second printer**: we recommend a Prusa CORE One+ | | |
| | **On the Ender 5 itself**, before step 4 (before step 3 with the plotter firmware) | | |
| **A5 bed parts** | **In one piece**: needs a print bed of 235 × 220 mm | `01`, `02`, `03` | |
| | **Split, then glued**: also fits on the Ender 5 | `01s`, `02s`, `03s` | glue before step 1 |
| **Firmware** | **Keep what the printer has** (start with this) | | |
| | **Plotter firmware**, [optional](#do-you-want-the-plotter-firmware) | | 3 |

You can make more than one, and add the A4 plate, another holder or the station later. The dock stays the same. Every picture says who it is for: **Everyone**, or a yellow label with the choice. In the 3D version you tap
your choices (one spring pen, swapped by hand, with the firmware your printer has, is picked at the start), and it shows only the steps, parts, products and notes for your setup. A link can carry the choices too:
`PlotterTwist_build_manual_3D.html#setup=a5,fixed,hand` (`a5`, `a4`, `fixed`, `brush`, `spring`, `pal`, `jars`, `none`, `hand`, `st1` (one-piece station), `st2` (two-piece station), `two`, `one`, `whole`, `split`, `stock`, `fw`).

### Do you want the plotter firmware?

It is optional, and you can install it later. Homing, A5 cards, the queue, the control panel and the one-piece pen station (`22d`) work without it. The two-piece station (`22c`) needs it.

<p align="center"><img src="images/manual/00f_firmware-choice.png" width="820" alt="What you gain with the plotter firmware and what it costs"></p>

| | With the plotter firmware | With the firmware your printer has |
|---|---|---|
| **Cancel** | stops at once | first finishes the moves it already has, a few seconds |
| **Resume after a pause** (pen change, next card) | click the printer's knob, or Resume in the control panel | Resume in the control panel |
| **Reach** | printer X −25 to 220: about 239 mm of an A4 sheet's width | X 0 to 220: about 220 mm. Set the left edge of the A4 printable area to 15 or more. A5 needs no change |
| **Pen station** | one piece (`22d`) or two pieces (`22c`, 7.75 mm apart: the head goes from X −18.75 to 220). Two pieces perform better, because the gap keeps the magnets of pens 2 and 3 apart | one piece (`22d`): the head stays between X 5.25 and 214.75 |
| **Heaters** | can never switch on, and the temperature sensor may be unplugged | leave the sensor plugged in, or the printer stops with an error, and never heat the loose hotend |
| **3D printing** | not possible, until you put a normal firmware and the hotend back. Get a copy of that firmware first | possible again when the hotend is back on |
| **Installing** | you flash the board. Some boards have no bootloader and need an extra programmer. It resets the saved settings, so keep the reply to `M503` | nothing to do |
| **Fits** | the original Ender 5 with the 8-bit board (1284p). If `M503` says `Z800`, build it from the zip | any Ender 5 firmware with the usual Marlin commands |

The panel's reach check allows X −25 for everyone, so it does not warn you when a drawing goes left of X 0 without the plotter firmware.
PlotterTwist first drew on TH3D firmware without these changes. It has not been tried on the firmware that Creality puts on the printer, so start with one simple drawing.

<p align="center"><img src="images/manual/00c_hardware.png" width="820" alt="What to buy, for each choice"></p>

**Where to buy.** Any product of the same size works. Found on 22 December 2026; only the size and the pack were compared, from the search results,
so check both, and the price, before you order. The list is also in `manual/shopping.json`.

| Part | For | You need | Amazon UK | Amazon US |
|---|---|---|---|---|
| Magnet 12 × 3 mm | Everyone | dock 4, fixed pen 4 each, brush 4, spring pen 2 each | [Round magnets, 12 × 3 mm](https://www.amazon.co.uk/dp/B0GRSMD4GB) (used in the original; check the size) | [Boom, 50 magnets, N42](https://www.amazon.com/dp/B075RCNTV6) |
| M3 × 8, M3 × 10 and M3 nuts | Everyone | dock 3, fixed pen 3 each, brush 2 nuts, spring pen 6 screws and 10 nuts each | [M3 set, 520 pieces](https://www.amazon.co.uk/dp/B0DHCR94ZG) | [DOOARC M3/M4/M5 set, 1777 pieces](https://www.amazon.com/dp/B0HCLB898L) |
| Magnet 6 × 2 mm | A5 | bed 30, palette 14, jar tray 6 | [Round magnets, 6 × 2 mm](https://www.amazon.co.uk/dp/B0GRSMD4GB) (used in the original; check the size) | [kkhouse, 100 magnets, N35](https://www.amazon.com/dp/B096RFNYD9) |
| Magnet 25 × 8 × 2 mm | A4 | 28 | [Spider Magnetics, 5 magnets, N52](https://www.amazon.co.uk/dp/B00WGA4U08) (buy 6 packs) | [A-Rating, 10 magnets, N52](https://a-rating.com/product/neodymium-block-magnets-25-mm-long-8-mm-wide/) (not on Amazon; buy 3 packs) |
| Acrylic A4, 6 mm thick | A4 | 1 | [CrestGlass, 297 × 210 × 6 mm](https://www.amazon.co.uk/dp/B00LHV83QE) | [Yana, 6 mm, cut to size](https://www.amazon.com/dp/B0F1DWRZCR) (order 297 × 210 mm) |
| M3 set screws, 5 and 8 mm | Brush, Spring pen | brush 1 of each, spring pen 4 of 5 mm each | [M3 set screws, 20 per size](https://www.amazon.co.uk/dp/B08G8KX5WT) (choose M3x5 and M3x8, CupPoint) | [M3 set screw set, 200 pieces](https://www.amazon.com/dp/B07STW1PND) |
| Mini jam jar, 34 mm wide at the bottom | Jam jars | 5 | [Bonne Maman 30 g, 15 jars](https://www.rattonpantry.co.uk/products/bonne-maman-strawberry-conserve-30g-mini-jams-6-12-24-pack) (not found on Amazon) | [Bonne Maman 1 oz, 15 jars](https://www.walmart.com/ip/Bonne-Maman-Mini-Preserves-Strawberry-1oz-Case-of-15/1631339048) (not found on Amazon) |
| Steel pin 3 × 70 mm | Spring pen | 2 for each pen | [Rod set, 100 mm long](https://www.amazon.co.uk/dp/B0DPKGXDH1) (cut the 3 mm rods to 70 mm) | [Metal shafts, 5 pieces](https://www.amazon.com/dp/B0CNCJRZKX) (choose 3 mm and 70 mm) |
| LM3UU bearing | Spring pen | 4 for each pen | [sourcing map, 6 bearings](https://www.amazon.co.uk/dp/B0DNSRWY3F) (used in the original) | [uxcell, 6 bearings](https://www.amazon.com/dp/B0D9N8XCP8) |
| Spring 5.5 × 17.5 mm | Spring pen | 2 for each pen | [Hilka spring set, 200 pieces](https://www.amazon.co.uk/dp/B00IJYC1DI) (use the 5.6 × 17.5 size) | [WMYCONGCONG spring set, 200 pieces](https://www.amazon.com/dp/B0B9B925KD) (use the 7/32″ × 11/16″ size) |
| M5 × 20 screw | Pen station | 4 | [A2 steel, 5 screws](https://www.amazon.co.uk/dp/B08KHMN2GL) | [Glarks M3/M4/M5 set, 510 pieces](https://www.amazon.com/dp/B08HHZHXTP) (has the nuts too) |
| M5 nut | Pen station | 4 | [A2 steel, 20 nuts](https://www.amazon.co.uk/dp/B0080VPFGA) | [In the Glarks set](https://www.amazon.com/dp/B08HHZHXTP) |

Every screw and nut per part: [section 3](#3-parts-to-print-and-hardware-to-buy).

<p align="center"><img src="images/manual/00d_print.png" width="820" alt="What to print, for each choice"></p>

**You do not need a second 3D printer.** We recommend one, a **Prusa CORE One+** (250 × 220 mm bed, every part fits), but the Ender 5 can print the parts
itself:
- **Print everything before step 4**, where the hotend comes off. To print again later, put it back. If you install the plotter firmware, print everything before step 3: it cannot heat, so you would also have to put a normal firmware back.
- Its print area is 220 × 220 mm. For A5, print the **split parts** `01s`, `02s` and `03s` and glue them together. The one-piece `01`, `02` and `03` are 227 to 235 mm wide.
- Lay `04`, `04b` and `04c` from corner to corner, and print `22d` as its two halves.

Clips and the jar tray in PETG (PLA cracks). On the CORE One+ the one-piece base plate only just fits, so turn the skirt off. Other pen and brush widths are in
[section 3](#3-parts-to-print-and-hardware-to-buy).

<p align="center"><img src="images/manual/00e_join.png" width="820" alt="Glue the split A5 parts together"></p>

### The magnets

<p align="center"><img src="images/manual/01_magnets-bed.png" width="820" alt="Step 1 (A5): glue the magnets in the bed parts"></p>

<p align="center"><img src="images/manual/02_magnets-tools.png" width="820" alt="Step 2: glue the magnets in the dock, holder, palette and jar tray"></p>

### The printer

<p align="center"><img src="images/manual/03_firmware.png" width="820" alt="Step 3 (plotter firmware): install the plotter firmware"></p>

Optional: [what you gain and what it costs](#do-you-want-the-plotter-firmware). How to flash it → [`firmware/README.md`](firmware/README.md)

<p align="center"><img src="images/manual/04_hotend.png" width="820" alt="Step 4: take the hotend off"></p>

⚠️ Without the step 3 firmware, **leave the thermistor plugged in** (or Marlin stops with MINTEMP), and never heat the hotend while it hangs loose.

<p align="center"><img src="images/manual/05_dock.png" width="820" alt="Step 5: bolt the dock on"></p>

Two of the screws go into the standoffs, the third into the upper fan-shroud thread.

### The bed

<p align="center"><img src="images/manual/06_base.png" width="820" alt="Step 6 (A5): clip the base plate on"></p>

<p align="center"><img src="images/manual/07_modules.png" width="820" alt="Step 7 (A5): drop the card holder and the palette or jar tray in"></p>

<p align="center"><img src="images/manual/08_card.png" width="820" alt="Step 8 (A5): lay the card in and close the frame"></p>

→ [sticker palette](#the-sticker-palette-alternative-to-the-jars)

⚠️ The jars are 46 mm high. Take them out before you draw with a spring pen, and never have them on the bed while pens are parked in the station.

<p align="center"><img src="images/manual/09_a4.png" width="820" alt="Step 9 (A4): put the A4 plate on"></p>

### The pens and the brush

<p align="center"><img src="images/manual/10_pen.png" width="820" alt="Step 10 (fixed pen): put a pen in the fixed holder"></p>

<p align="center"><img src="images/manual/11_brush.png" width="820" alt="Step 11 (brush): put a brush in the floating holder"></p>

Use exactly these set screw lengths: longer ones catch the sleeve. For more pressure, add M8 nuts on the collar.

<p align="center"><img src="images/manual/12_spring-carriage.png" width="820" alt="Step 12 (spring pen): the carriage"></p>

<p align="center"><img src="images/manual/13_spring-frame.png" width="820" alt="Step 13 (spring pen): the frame"></p>

<p align="center"><img src="images/manual/14_spring-join.png" width="820" alt="Step 14 (spring pen): put it together"></p>

The pen sits 2 mm behind the brush axis. → [spring pen with 70 mm pins](#long-pin-swap-pen-19f--18g-the-standard-spring-pen)

The shorter holder (`18d` + `19e`, 2 × 50 mm pins and 2 bearings) still fits the same dock and station, but it has more side-to-side play.

<p align="center"><img src="images/manual/15_station.png" width="820" alt="Step 15 (pen station): bolt the pen station on"></p>

<p align="center"><img src="images/manual/16_click.png" width="820" alt="Step 16: click the holder onto the dock"></p>

### The first drawing

<p align="center"><img src="images/manual/17_software.png" width="820" alt="Step 17: connect the software"></p>

Only standard-library Python is needed. Never commit `.secrets.env`.

<p align="center"><img src="images/manual/18_home.png" width="820" alt="Step 18: home the printer without a holder"></p>

⚠️ **Home with the holder OFF** (with the pen station: head empty, all pens in the station).

<p align="center"><img src="images/manual/19_calibrate.png" width="820" alt="Step 19: tell it where the pen is"></p>

- **Offset** = printer position (`M114`) − fixture position, in the Settings tab.
- **Outline calibration** draws dashed rectangles: check that they stay inside the frame.
- **Pen height**, for a pen in the floating holder: the button parks the holder just above the paper. Loosen the collar screw, let
  the pen rest on the card, tighten.

<details><summary>The two drawing setups, A5 and A4</summary>

The Settings tab has **two drawing setups**, each with its own pen offset, printable area
and pen settings: **A5 card** (base plate + card module) and **A4 acrylic plate** (the 2 × #25d holders). Pick one at
the top of the tab to see or change its settings; **Use this setup for drawing** makes it the active one (shown next to
*Settings* in the menu). Every design, letter, card and calibration job is generated with the active setup; G-code made
for the other one is marked *Made for the … setup: generate again*. The A4 setup starts from the A5 offset with Z raised
12.1 mm (the A4 paper top is at z 17.1 on the plate, the card at 5.0) and an area of X 15–234 × Y 14.5–200.5 (12 mm off
the front / back magnet edges); the head reaches paper X −10.5 … 234.5 (firmware X −25 … 220); calibrate it like below with the plate in, then Save.
**▭ Draw rectangle on outline** (same row) draws one solid rectangle exactly on the setup's printable area (saved
settings; *… without homing* if the printer is homed with the pen on): `gcode/outline_rect(_nohome).gcode`.

</details>

<p align="center"><img src="images/manual/20_pressure.png" width="820" alt="Step 20: set the pressure"></p>

The A5 and the A4 setup each have their own pen-down depth.

<p align="center"><img src="images/manual/21_load.png" width="820" alt="Step 21 (pen station): line the station up and load it"></p>

⚠️ The parked pens hang over the front of the bed. On **A4**, set the printable area to **Y 40 or more**, and take the pens out before you paint
with a **brush**.

In the 🔧 Tools tab pick *4 ports v6, entrances inside (#22d)* for the one-piece station. For the two-piece station pick *4 ports v5, halves 7.75 mm apart (#22c, left half further left)* and set *Head reaches X from* −18.75 *up to* 220. Leave 7.75 mm between the halves: the magnets of the pen holders in ports 2 and 3 then pull on each other less.
→ [calibrating a port](TOOL_POSITIONS.md#calibrating-a-port-do-this-once-per-port-after-bolting-the-station)

<p align="center"><img src="images/manual/22_draw.png" width="820" alt="Step 22: draw your first card"></p>

→ [Christmas cards](#christmas-cards--christmas-card-tab), [job queue](#job-queue--queue-tab). For a painted fir tree, use the 🖌 **Brush tree** tab. It waits while you
load the brush with paint by hand. It does not dip in the jars or the palette by itself yet.

<details><summary>How the pictures are made</summary>

The pictures, the PDF and the 3D version all come from one 3D model in [`manual/`](manual/), built from the real print files.
`python manual/build.py` puts the machine together step by step and ends with an error if parts overlap, cannot reach their place, or a
hex key does not reach a screw. `python manual/render.py` then makes the pictures. The words are in `manual/pages.js`, the steps in
`manual/steps.py`. It needs Google Chrome and `pip install cadquery trimesh manifold3d shapely playwright pillow`. The printer itself and the
hotend are simplified.

</details>

---

## 1. How it works (overview)

```
                Ender 5 X-carriage (stock steel plate)
                ┌──────────────────────────────┐
                │  BRUSH DOCK (bolted, 3×M3)   │  ← stays on the printer
                │   ┌──────────────┐           │
                │   │ TOOL         │ magnets + │  ← snaps on/off; one per tool
                │   │ CARTRIDGE    │ 2 cones   │
                │   │   ┌─PLUNGER─┐│           │  ← floats up/down in a hex sleeve,
                │   │   │ brush   ││           │    holds the brush with a set screw
                └───┴───┴────┬────┴┴───────────┘
                             │ brush tip
   ══════════════════════════╪══════════════════════  bed (glass on aluminium, 7.5 mm)
   [clip]  BASE PLATE (235 × 220, clipped on its left/right edges)  [clip]
           ├─ CARD MODULE   (A5 card, landscape, in a 1 mm pocket) + HOLD-DOWN FRAME (magnetic)
           └─ PAINT MODULE  (5 Bonne Maman mini jars in a row, octagonal collars)

   Seen from above (layout v2):        BACK of printer
                     ┌──────────────────────────────────────┐
                     │   ┌──────────────────────────────┐   │
                     │   │      A5 card, landscape      │   │
              [clip] │   │       210 × 148 mm           │   │ [clip]   ← Y 145 (clear of the bed heater)
              [clip] │   └──────────────────────────────┘   │ [clip]   ← Y 75
                     │ ┌──────────────────────────────────┐ │
                     │ │ (J1) (J2) (J3) (J4) (J5)  jars   │ │  ← paint module: full width, no clips
                     │ └──────────────────────────────────┘ │
                     └──────────────────────────────────────┘
                                   FRONT of printer
```

**Bed side (fixture)**
- **Base plate** (**235 × 220 mm**, as wide as the Ender 5's bed, so its left and right edges line up
  with the bed's edges): held by **4 printed C-clips** that hook under the aluminium bed and press down
  on the plate's edge, two on each side, **all beside the card** (at Y = 75 and 145 mm), so the paint
  area stays free and the back of the bed (heater wiring) is avoided. It never comes off. The card module and frame have small notches where the clip jaws
  sit.
- **Card module** and **paint module**: each drops into its own 1.5 mm-deep recess in the base plate
  and is held by **6 × 2 mm magnets**. The recess walls locate them to within about 0.3 mm, so they go
  back in the same place every time and the painting coordinates stay valid.
- **Hold-down frame**: a magnetic frame that sits on the card module and clamps the card's edges
  (4 mm overlap), so the card can't lift when it gets wet.

**Printer side (brush holder)**
- **Brush dock** (engraved **FRONT** and **BACK**): replaces the hotend. Its back sits flat on the
  carriage plate, and **two hex sockets slip over the carriage's two hex standoffs** (where the hotend
  was screwed on). That locates it. It's held by **3 × M3×10**: 2 into the standoffs and 1 into the upper
  fan-shroud thread. A large **open notch in the lower-left corner** clears the bottom eccentric
  bolt + nut. The dock is **narrowed** (24 mm each side of the brush axis) so it stays clear of
  the brass belt clamps and the belts. A pocket on the back clears the top-right wheel-bolt head.
- **Tool cartridge**: one per tool. **4 × 12×3 mm magnets** (12 mm diameter, 3 mm thick) pull it onto the dock and **2 conical
  locators** line it up. A small ledge at the bottom lets you hang it on one-handed.
- **Pens** go in the same straight cartridge as the brushes, using a **Pen plunger** (10 mm or 9.5 mm
  bore). The earlier tilted pen cartridge and swing-arm spring pen were dropped (2 Nov 2026); their
  STLs are in `prints/old_angled_pen/`.
- **Plunger**: a hex rod that slides freely in the cartridge's sleeve. The tool is clamped in it with
  an M3 set screw in the collar plus a second set screw near the bottom, each with a captive nut. The width it's made for is
  engraved on top of the collar. The brush presses on the card with **only the weight of the plunger and brush**, and
  can lift if it hits something, so Z doesn't need to be perfect. For more pressure, drop M8 nuts on the
  collar.

---

## 2. Folder contents

```
PlotterTwist/
├── README.md                  ← this file
├── TOOL_POSITIONS.md          ← where every swap tool / station port is (printer X/Y), the park / pick-up moves
├── prints/                    ← STLs to print (see section 3)
│   └── old_v1_layout/         ← superseded parts from the first (portrait, 4-jar) layout: don't print
├── manual/                    ← 3D model of the build manual: build.py checks that everything fits, render.py makes the pictures
├── cad-scripts/               ← Fusion + Python scripts (see section 8); old/ holds superseded ones
├── data/
│   ├── fixture_coordinates.json   ← where the card / jars are, for writing G-code (see section 6)
│   ├── tool_positions.json        ← tool station ports, windows, moves (same as TOOL_POSITIONS.md)
│   └── toolchanger.json           ← which pen is in which port (Tools tab)
├── fusion/
│   ├── Acrylic card painting fixture.f3d   ← full parametric Fusion design (import via File → Open → Open from my computer)
│   └── Acrylic card painting fixture.step  ← same assembly for any other CAD program
├── fonts/                     ← single-stroke handwriting fonts for the letter tool (OFL / public domain, see fonts/README.md)
├── templates/
│   └── palette_stickers_A4.pdf   ← printable throw-away palette stickers (4 per A4, print at 100 %)
└── images/                    ← screenshots of the Fusion model
    └── manual/                ← the build manual (section 0): pictures, PDF and 3D version, made by manual/
```

**Master design:** the Fusion 360 design **"Acrylic card painting fixture"** in the Fusion project
**"Admin Project"** (owner: Roland). It's version **v87** or later (layout v2b + dock v3 + plungers + palette + line guide + tool swap). A copy is in `fusion/` as `.f3d` and `.step`.
- It's parametric: change sizes under *Modify → Change Parameters*.
- **All the STLs in `prints/` were exported directly from this Fusion design.** The bed clip is the only
  part that can also be regenerated in Python (`clip75.py`).
- If Fusion and an STL ever disagree, **Fusion is the source of truth**.

The Fusion design also contains two **reference-only** bodies. Don't print these:
- **"Ender 5 carriage (reference)"**: a simplified stock carriage plate, there to show the dock fits.
- **"Brush (reference)"**: a dummy 7 mm brush, there to check clearances.

The extra plungers (7.25, 10.5 and 6 mm brush, 10 and 9.5 mm pen) are shown **parked in a row, 30 mm
apart, in front of** the plunger that sits in the cartridge. The tool-swap parts are parked 240 mm to the right.

---

## 3. Parts to print and hardware to buy

| # | File in `prints/` | Qty | Material | Orientation on the print bed | Notes |
|---|---|---|---|---|---|
| 1 | `01_base_plate.stl` | 1 | PETG or PLA | flat, as exported | **235 × 220 × 4.5 mm**. Too wide for the Ender 5's own 220 mm print area: use #1s. Fits the CORE One+ (250 × 220 × 270) only with the **skirt off**, 235 mm along X. |
| 1s | `01s_base_plate_split_front_left.stl`, `…_front_right`, `…_back_left`, `…_back_right` | optional: 1 set, **instead of #1** | as #1 | flat, as exported | **The base plate in 4 pieces** (largest 148 × 110 and 135 × 118 mm) for a 220 mm print bed such as the Ender 5's. Dovetails, 0.2 mm glue gap, superglue. Made by `cad-scripts/split_a5_parts.py`. |
| 2s | `02s_card_module_split_left.stl`, `…_right` | optional: 1 set, **instead of #2** | as #2 | flat, as exported | **The card module in 2 pieces**, joined the same way. The card lies on the seam, so sand it smooth. |
| 3s | `03s_hold_down_frame_split_left.stl`, `…_right` | optional: 1 set, **instead of #3** | as #3 | **as exported** (already turned over) | **The hold-down frame in 2 pieces**, joined with a slanted, hooked seam in the front and back bar. |
| 2 | `02_card_module.stl` | 1 | PLA/PETG | flat | 229 × 164.5 mm. A5 **landscape** pocket 211.2 × 149.2 mm × 1 mm deep, finger notch at the front, clip notches on both sides. |
| 3 | `03_hold_down_frame.stl` | 1 | PLA/PETG | **flip it in the slicer** so the flat top face is on the bed and the 0.8 mm lip points up (it's exported as assembled) | 227 × 169 mm, 3 mm thick. Narrow 5 mm border at the front (next to the jars), 8 mm elsewhere, lift tab at the **back**. |
| 3b | `03b_card_line_guide.stl` | 1 (optional) | PLA/PETG | flat, as exported | **Card line guide**: a flat 2 mm plate (**200 × 138 mm**) that **drops into the opening of the hold-down frame** (opening 202 × 140 mm, so 1 mm clearance on every side) and lies on the card, with the frame left on. Mark the card, then lift it out by the cut-outs. A **30 mm wide open band along the long centre line** (Y 117.9–147.9, `guide_band_w`), ending 6 mm from the guide's ends; 1.2 mm slots (`guide_slot_w`) on the **fold line X 117.5** and **X 65 / X 170**, stopping 3 mm short of the band. In the Fusion model it is shown hovering 50 mm above the card (component "Card centre marker"). |
| 4 | `04_paint_module_5_jars.stl` | 1 | **PETG** | flat | **229 × 47.5 mm**, full width with no notches, so it's the largest free area for jars now and other inserts later. **5** octagonal collars in a row, **20 mm tall**, tapered to follow the jar's shape. |
| 4b | `04b_palette_module.stl` | 1 (alternative to #4) | PETG/PLA | flat, as exported | **Sticker palette module**: drops into the same recess as #4 with the same 3 magnets (identical footprint, checked in CAD). 0.3 mm pocket for a 205 × 43.5 mm throw-away sticker, a nail notch at the front to peel it, and 4 magnet pockets on top for the frame. |
| 4c | `04c_palette_frame.stl` | 1 | PETG | flat, as exported (round bar up) | **Palette frame**: snaps onto #4b with 4 magnets and divides the sticker into **6 colour cells** (31 × 25 mm, 4 mm deep). Behind them a round **wipe bar** (Ø4, top at Z 13.4) and a **discard lane**. Lift tab at the front. |
| 5 | `05_bed_clip_print_4x.stl` | **4** | **PETG** (not PLA: too stiff, cracks) | on its side, C-shape flat on the bed, so the jaws bend along the layers | Opening 11.6 mm (7.5 mm bed + 4.5 mm base plate − 0.4 mm squeeze). |
| 6 | `06_brush_dock.stl` | 1 | PETG | lying on its **BACK** (engraving down): sockets and notch print without support, cones point up | 48 × 63.5 × 13.5 mm (+ cones). Version 3, refitted from photos of the real carriage. |
| 6b | `06b_brush_dock_no_ledge.stl` | 1 (**current**, instead of #6) | PETG/PLA | **as exported: lying on its BACK**, cones up, no supports | **Brush dock without the ledge** (3 Dec 2026): dock v3 (#6) with the small ledge at the bottom of the front face removed (it stuck out 4 mm, z 0…3.5), so the face is flat down to the bottom edge. Cones, magnet pockets and everything else unchanged. 48 × 63.5 × 13.5 mm (+ cones). In Fusion (**v76**) the *Hanging ledge* feature of *Brush dock* is suppressed (unsuppress it to get the ledge back); also made by `cad-scripts/dock_no_ledge.py`, STEP `fusion/brush_dock_no_ledge.step`. |
| 7 | `07_tool_cartridge.stl` | 1 per tool | PETG/PLA | upright, so the hex sleeve prints vertically | |
| 8 | `08_plunger_7mm_tool.stl` | 1 per tool | PETG/PLA | collar down | For a **7 mm** brush handle. Make another for each tool diameter (section 8). **Two clamp screws, both with a captive nut:** M3 set screw + nut in the collar, and at the bottom an **M3 × 5 set screw + M3 nut** (nut slides into a slot from the bottom end, screw goes in through the front hex corner, 5 mm above the end). The **width is engraved on top of the collar.** |
| 8b | `08b_plunger_7.25mm_brush.stl` | 1 per brush | PETG/PLA | collar down (flip it: exported collar up) | Same plunger as #8 for a **7.25 mm** brush handle (bore 7.55 mm). Fits the brush cartridge (#7). **Two clamp screws, both with a captive nut:** M3 set screw + nut in the collar, and at the bottom an **M3 × 5 set screw + M3 nut** (nut slides into a slot from the bottom end, screw goes in through the front hex corner, 5 mm above the end). The **width is engraved on top of the collar.** |
| 8c | `08c_plunger_10.5mm_brush.stl` | 1 per brush | PETG/PLA | collar down (flip it: exported collar up) | Same plunger as #8 for a **10.5 mm** brush handle (bore 10.8 mm). The M3 nut slot is moved 1.75 mm outwards so it doesn't break into the bigger bore. Fits #7. **Two clamp screws, both with a captive nut:** M3 set screw + nut in the collar, and at the bottom an **M2.5 × 3 set screw + M2.5 nut** (nut slides into a slot from the bottom end, screw goes in through the front hex corner, 5 mm above the end). The **width is engraved on top of the collar.** |
| 8d | `08d_plunger_6mm_brush.stl` | 1 per brush | PETG/PLA | collar down (flip it: exported collar up) | Same plunger as #8 for a **6 mm** brush handle (bore 6.3 mm). Fits the brush cartridge (#7). **Two clamp screws, both with a captive nut:** M3 set screw + nut in the collar, and at the bottom an **M3 × 6 set screw + M3 nut** (nut slides into a slot from the bottom end, screw goes in through the front hex corner, 5 mm above the end). The **width is engraved on top of the collar.** |
| 10 | `10_pen_plunger_10mm.stl` | optional, 1 per pen | PETG/PLA | **flip it** so the collar is down (it's exported collar up) | For a **10 mm** pen, in the normal cartridge (#7) or the swap tool (#14). **Two clamp screws, both with a captive nut:** M3 set screw + nut in the collar, and at the bottom an **M2.5 × 4 set screw + M2.5 nut** (nut slides into a slot from the bottom end, screw goes in through the front hex corner, 5 mm above the end). The **width is engraved on top of the collar.** The bottom 10 mm of the hex sticks out below the sleeve, so you can reach the bottom screw (1.3 mm hex key for M2.5, 1.5 mm for M3). |
| 10b | `10b_pen_plunger_9.5mm.stl` | optional, 1 per pen | PETG/PLA | **flip it** so the collar is down | Same as #10 for a **9.5 mm** pen (bore 9.8 mm, `pen_d_95`). **Two clamp screws, both with a captive nut:** M3 set screw + nut in the collar, and at the bottom an **M2.5 × 4 set screw + M2.5 nut** (nut slides into a slot from the bottom end, screw goes in through the front hex corner, 5 mm above the end). The **width is engraved on top of the collar.** |
| 8–10b tapped | `plungers_tapped/*_tapped.stl` | **alternative**, instead of the matching nut version | PETG (holds a tapped thread better than PLA), 4+ walls | **flip it** so the collar is down | **No-nut version** of each plunger (same file names with `_tapped`): the bottom set screw goes straight into a **2.5 mm hole** in the front hex corner and cuts its own M3 thread. No nut slot, so more plastic around the screw. The collar clamp (M3 set screw + nut) is the same. Screw: **M3 × 5** for 7 / 7.25 mm, **M3 × 6** for 6 mm, **M3 × 4** for 9.5 / 10 mm, **M3 × 3** for 10.5 mm (3.8–6.1 mm of thread in the plastic). Don't overtighten; the printed thread wears if you change tools often. |
| 13 | `13_swap_dock.stl` | optional, 1 (instead of #6) | PETG | lying on its **back**, like #6: cones point up, no supports | **Tool-swap dock**: same mounting as dock v3, but only **2 magnets** (12 × 3) and 2 locating cones (7 mm). Only the middle **24 mm** of the face sticks out (3 mm recess either side), so it never touches a neighbouring parked tool. |
| 14 | `14_swap_tool.stl` | optional, 1 per tool | PETG | upright (as exported, back plate standing), no supports; the hook's 4 mm overhang prints fine | **Swap tool**: 24 mm back plate with 2 magnets + 2 cone sockets, the same hex sleeve as #7 (so plungers #8–#8d and #10 fit), and a **T-hook on the front** (18 mm wide, head 4 × 26 mm on a 4 × 10 mm neck). |
| 15 | `15_swap_rail_1slot.stl` | optional, 1 | PETG | standing on its **left end** (the open end of the channel), no supports | **1-slot swap rail**: C-channel that holds the T-hook, bolted on top of the **front top 2020 extrusion** with 2 × M5. Open on the left; 22 mm slide-in; end stop on the right; 1 mm play all round. 54 × 33.5 × 43 mm. |
| 16 | `16_pen_cartridge_9.5mm_direct.stl` | optional, 1 | PETG/PLA | upright, like #7 (the nut slots and screw holes print as small bridges, no supports) | **Direct pen cartridge**: same back plate, 4 magnets, cones and notch as the brush cartridge #7, so it snaps onto the same brush dock (#6). Holds a **9.5 mm pen directly** (bore 9.8 mm, `pen_d_95` + `pen_clear`), **no plunger**. The pen axis is exactly where the brush is (holder frame x 0, y −28.5). Clamped by **3 × M3 screws** from the front (z 24 / 38 / 52 mm), each with a **captive M3 nut** that slides in from the right-hand side. The pen is fixed, so it doesn't float like the plungers do: set the height by Z in the G-code. |
| 16b | `16b_pen_cartridge_5mm_direct.stl` | optional, 1 | PETG/PLA | upright, like #16 (brim on; the nut slots and screw holes print as small bridges, no supports) | **Direct pen cartridge, 5 mm pen** (21 Dec 2026): a copy of #16 with the 9.8 mm bore filled and a **5.3 mm** bore (5 mm pen + 0.3) on the same axis (= the brush axis). Same back plate, magnets, cones, 3 × M3 screws + captive nuts. The sleeve front is now 10 mm from the pen, so use **M3 × 12** screws (M3 × 10 would bottom out before clamping). Built in Fusion by `cad-scripts/fusion_pen_cartridge_direct_5mm.py` (*Pen cartridge 5 mm (direct)*, parked 140 mm right of the brush set; user parameter `pen_d_5`; 10 checks, no interference on the dock). ~1.2 h, 16 g. |
| 17 | `17_spring_pen_frame.stl` | optional, 1 | PETG | **as exported: lying on its back** (the dock side of the plate on the bed), **no supports** | **Spring pen frame** (v15): one **solid 8.5 mm back** over the whole 48 × 54 mm plate (brush-cartridge plate with magnets, cones and notch, plus a spine; bolt-notch corner filled, with a 19 mm round, 4 mm deep pocket for the bottom wheel's eccentric nut). **Two 8 mm arms at the top** (flush with the top of the plate) and an **8 mm shelf** (z 4–12, flush with the bottom of the plate, so it lies flat: **no supports at all**, only bridges), each with a slip-fit hole for each pin (arm 3.2 through, shelf 3.15 × 5.5 deep with a 1.5 mm push-out hole) and an **M3 clamp screw hole from the front + an M3 nut slot from the side** per pin (4 in total); pen hole 12 mm; gussets on the outside. |
| 18 | `18_spring_pen_carriage.stl` | optional, 1 | PETG | as exported, standing, no supports | **Spring pen carriage** (v15): a 36 × 17 × 29 mm block. Each side takes **one LM3UU** linear bearing, slid in from below into a plain 7.5 mm pocket up to a 45° cone (no flat ceiling to sag; 4 mm pin hole above) and **clamped by an M3 × 10 from the front + captive nut** (slides in from the outside); above that an 8 mm deep spring pocket (6.2 mm). The middle holds a **9.5 mm pen** (bore 9.8) with **2 × M3 × 8** from the front + captive M3 nuts (slide in from the right). Stop bumps (3 mm) under the arms limit the lift to **6 mm**. |
| 17b + 18b | `17b_spring_pen_frame_11mm.stl` + `18b_spring_pen_carriage_11mm.stl` | optional, 1 set (instead of #17 + #18, for an **11 mm pen**) | PETG | frame on its back, carriage standing (as exported), no supports | **Spring pen set for an 11 mm pen.** Since v19 the **pen sits 2 mm further back** than the brush and the 9.5 mm set (pen axis x 0, y −26.5, i.e. 2 mm closer to the carriage plate): set a 2 mm Y offset for this tool. Pins, bearings and the carriage outline are where they were. Same pins, bearings, springs and screws. Frame: like #17, but with a **2.5 mm deep recess in the spine behind the carriage** (x ±19, between shelf and arms; the back is 6 mm there, 8.5 mm everywhere else), 13 mm pen hole in the shelf and arms starting 7 mm from the pen axis. Carriage: pen bore **11.3 mm** 2 mm towards the back, so it opens 0.8 mm through the back face (a 5.8 mm wide slit; the screws push the pen against both edges); pen nut slots 6.95 mm from the pen axis. The carriage runs **2.15 mm from the back wall**, the pen 1.5 mm. Above the arms the back wall has a 2.5 mm deep channel (13 mm wide) for the pen; the shelf's 13 mm pen hole moved back 2 mm with it. Pen clamp screws **M3 × 10** (the pen is now 8 mm behind the front face). |
| 18d | `18d_spring_pen_carriage_10mm_hole.stl` | optional, 1 (with frame **#17b**, instead of #18b) | PETG | as exported, standing, no supports | **Spring pen carriage with a pen hole of exactly 10.0 mm**, engraved "10": the 2-bearing layout of #18b (one LM3UU per pin, 45° cone above it, clamp M3 × 10) with the 10 mm hole 2 mm behind the brush axis like #18b (same 2 mm Y offset). Pen clamp M3 × 10, nuts from the right. Hole opens 0.15 mm through the back (2.4 mm slit). (The 4-bearing #18c had too much friction; it's in `prints/old_spring_pen_v22_4_bearings/`.) |
| 19 | `19_spring_pen_swap_frame.stl` | optional, 1 per swap pen (with carriage **#18d**) | PETG | **as exported: lying on its back**, no supports (only bridges) | **Spring pen swap frame**: the #17b frame (10 mm-hole set, same pen position) on the **narrow swap back plate** (24 mm, 2 magnets + 2 cone sockets: fits the **Swap dock #13**), with a **dovetail hook** on the outside of each arm (neck 6 × 8 mm out to the front, 45° dovetail head) for the front station #20. The arm pin-clamp nuts slide in **from the inside** (the pen gap), because the hook necks cover the outside of the arms. 56 mm wide over the hooks. Engraved "13". |
| 20 | `20_spring_pen_swap_station.stl` | optional, 1 per swap pen | PETG | **standing on its right end** (as exported), no supports | **Front tool station**: sits on top of the **front top extrusion** (2 × M5 + drop-in T-nuts), one block per tool with **two pockets**: a window where the hook comes in from behind, then 10 mm sideways under dovetail lips to an end stop. 73 × 32.5 × 51.5 mm. |
| 19c | `19c_spring_pen_swap_frame_1hook.stl` | optional, 1 per swap pen (with carriage **#18d**) — **current swap frame** | PETG/PLA | **as exported: lying on its back**, no supports (only bridges, the longest 14 mm over the pen gap) | **Spring pen swap frame with ONE hook**, on the **standard back plate** (identical to #17b / the brush cartridge #7: **4 × 12×3 magnet pockets, 2 cone sockets, bolt notch**), so it fits the normal **dock v3 (#6)**; for swapping, fill only some of the magnet pockets (e.g. 2 diagonally) so the printer can pull it off. A **bridge** joins the fronts of the two arms (y −36…−44, arm height) and **one central dovetail hook** (18 mm wide, neck to y −52, 45° head to y −56, head z 46…62) sticks out of its middle. Two 6.5 mm holes in the bridge give straight access to the arm pin-clamp screws; the arm nuts slide in from the outside. 48 mm wide. Engraved "13". (The first #19c of 24 Nov, on the narrow swap plate for dock #13, is in `prints/old_spring_pen_v26_swap_plate/`.) |
| 19d | `19d_spring_pen_swap_frame_2hooks.stl` | 1 per swap pen (with carriage **#18d**) — (for the v3 stations #20d / #22 / #22b) | PETG/PLA | **as exported: lying on its back**, no supports | **Spring pen swap frame with TWO hooks**: #19c (standard back plate, upper hook) plus a **second dovetail hook below**, same shape and x, on a bridge across the front of the shelf. The bridge runs **4.5 mm below the frame** (45° wedge, so it prints without support; neck z −0.5…7.5, head −4.5…11.5, so the carriage still slides in from the front). 6.5 mm access holes for the shelf pin-clamp screws. The label "13" is now on the front of the lower hook. Hooks 46 mm apart, so a parked tool can't tip or sag. *(Replaced by #19e on 27 Nov: shelf pen hole sagged in the print; now in `prints/old_spring_pen_v28_hole13/`.)* |
| 19e | `19e_spring_pen_swap_frame_2hooks.stl` | the shorter alternative to #19f, 1 per swap pen (with carriage **#18d**) (for the v5 stations #20d / #22 / #22c) | PETG/PLA | **as exported: lying on its back**, no supports | **#19d with a bigger, printable pen hole in the shelf**: the shelf hole is **15 mm** (was 13) with a **45° teardrop roof towards the front** (flat 1 mm past the circle), centred exactly on the carriage's pen bore (y −26.5). Printed on its back, this hole is horizontal; the round 13 mm hole's top (the front) sagged in and the pen rubbed it, so it looked too small and off-centre. Now it prints clean and leaves ≥ 2.5 mm around the pen everywhere. Label "15" on the front of the lower hook. Everything else as #19d (two hooks, standard back plate, same carriage #18d and hardware). |
| 18g | `18g_spring_pen_carriage_long_side_screws.stl` | 1 per spring pen (with #19f), **the standard one** | PETG/PLA | as exported, standing, no supports | **Long-pin spring pen carriage, bearing screws from the side** (5 Dec 2026, replaces #18f): as #18f (two LM3UU per pin at z 12–22 and 34–44, pen hole 10.0, pen clamps at z 16 / 39 from the front) but each bearing is clamped by an **M3 × 5 grub screw from the side** (z 17 / 39), through an M3 nut that slides in **from the front**. 43 mm wide (was 36) to fit the nut beside the bearing; the grub screw sits 0.5 mm inside the side face, so nothing sticks out (frame is 48 wide). Tighten with a 1.5 mm hex key from the side, also with the carriage in the frame. |
| 18g 9.5 mm | `18g_spring_pen_carriage_long_side_screws_9.5mm_pen.stl` | for a **9.5 mm pen**, instead of #18g | PETG/PLA | as exported, standing, no supports | **Long-pin carriage #18g with a 9.5 mm pen hole** (5 Dec 2026), engraved **9.5**: `spring_pen_cartridge.py . out swap long 9.5`. Same as the 9 mm version otherwise (same pen axis, fits frame #19f); all 61 tool checks pass. In Fusion (v80) it's *Spring pen carriage, long pins (side screws, 9.5 mm pen)*, shown 60 mm to the left of the tool. |
| 18g 9 mm | `18g_spring_pen_carriage_long_side_screws_9mm_pen.stl` | for a **9 mm pen**, instead of #18g | PETG/PLA | as exported, standing, no supports | **Long-pin carriage #18g with a 9.0 mm pen hole** (5 Dec 2026), engraved **9**. Same pen axis (x 0, y −26.5), so the pen tip is in the same place; the pen clamp nut slots sit 1.3 mm from the smaller bore, the pen clamps are M3 × 10 from the front. Everything else as #18g; fits frame #19f. In Fusion it's *Spring pen carriage, long pins (side screws, 9 mm pen)*, shown 60 mm to the right of the tool. |
| 18f | `old_long_pins_v30b_front_screws/18f_spring_pen_carriage_long_4_bearings.stl` | **replaced by #18g** (bearing screws from the front were hard to reach) | PETG/PLA | as exported, standing, no supports | **Long-pin spring pen carriage** (4 Dec 2026): the #18d carriage (10 mm pen hole, same outline 36 × 17 mm, same pen clamps at z 16 / 39 → same pen height) made 13 mm taller (z 12–54) for **two LM3UU per pin**: z 12–22 and 34–44 (12 mm gap, centres 22 mm apart), both slid up one 7.5 mm bore from below (the upper one first, it stops on a 45° cone), each clamped by its own M3 × 10 (z 17 / 39). Pen nut slots open at the bottom / top (drop the nuts in), bearing nuts slide in from the sides. Spring pockets on top as before. |
| 19f | `19f_spring_pen_swap_frame_long_pins_one_piece.stl` | 1 per spring pen (with carriage #18g), **the standard one** | PETG/PLA | **as exported: lying on its back**, no supports (the front plate prints as a ~50 mm bridge between the lower bridge and the arms) | **Long-pin swap frame, one piece** (4 Dec 2026): #19e (same standard back plate, shelf, 15 mm teardrop pen hole, lower hook) but for **3 × 70 mm pins**: arms at z 63–77 (14 thick, hold the whole pin), back plate / spine carried up to z 77. The upper hook (same place as always, z 50–58) sits on a **front plate** that runs from the lower bridge up to the arms, 1.5 mm in front of the carriage, with a slot for the pen clamp screws. **No side gussets** and a full-width recess in the back wall: the carriage slides in **from the side**. 48 × 81.5 × 42.5 mm. |
| 20c | `20c_spring_pen_swap_station_1hook.stl` | optional, 1 per swap pen — **current station** | PETG | **standing on its right end** (as exported), no supports | **Front tool station, one pocket**: on the front top extrusion (2 × M5 + drop-in T-nuts). One L-shaped dovetail pocket: a **21 × 19 mm window** with a 2 mm 45° lead-in chamfer, then **22 mm** to the right under the lips to the end stop. **1.5 mm play** round the hook everywhere (#20: 0.6, which needed force). 52 × 34.5 × 52.4 mm. |
| 24 | `24_a4_holder_print_standing.stl` | optional: 1, **instead of the base plate #01** (pens only, A4) | PLA/PETG | **as exported**: standing on its back edge, already turned 41.25° corner to corner (249.2 × 219.3 mm on the bed, 225 mm tall). Just load and print. No room for a brim: clean sheet / glue stick | **One-piece A4 holder** (v7, 6 Dec 2026): **327.6 × 225 mm**: the longest that fits the Core One printed on its side, corner to corner (328.6), minus 1 mm. The whole A4 sheet (landscape) lies on it, 15 mm of plastic beyond each short edge; the 2 clamp bars #24b hold both long edges over the paper's full width. Your 4 bed clips push in under its overhangs. A5: card module #02 + frame #03 on top. 14 × 6×2 mm magnets. Prusa's slicer (Core One profile) accepts it: ~20.5 h, ~366 g PLA. |
| 24b | `24b_a4_clamp_bar_print_2x.stl` | **2** (front + back are the same part) | PLA/PETG | as exported (flat, already diagonal) | **A4 clamp bar**: 305.6 mm, lies on the front / back rim, presses 7.5 mm of the paper's long edge over its whole 297 mm width (0.15 squeeze); 5 × 6×2 mm magnets. |
| 25d | `25d_acrylic_a4_plate_holder_embedded_print_2x.stl` | optional: **2** (left + right are the same part), on the bed **instead of the base plate #01** (pens only; for Roland's **6 mm A4 acrylic plate**, 297 × 210) | PLA/PETG | **flat, as exported** (218 × 77 × 17 mm; long side along X on the Core One), no supports | **Acrylic plate holder** (v11, 21 Dec 2026): one along each bed edge, clipped by 2 of your 4 bed clips. A **12 mm ledge under the plate edge** along the side and 74 mm along the front / back, with **7 slots for 25×8×2 magnets** right under the outer 8 mm of the paper (3 side, 2 front, 2 back): a magnet on the paper edge clamps it. A 3 mm raised edge along the side and the front / back ledges (flush with the plate top): the plate sits in a pocket at all 4 corners, 1 mm play all round; the middle of the front / back edges is open to lift it out. ~85 cm³ each. |
| 20d | `20d_tool_station_1_port.stl` | optional: 1 for a single pen | PETG/PLA | **as exported: lying on its back** (tool side on the bed), no supports (the 24 mm bridge over the dovetail cavity prints fine) | **One-port tool station** for the one-hook swap frame #19c: the #20c pocket (21 × 19 mm window with 2 mm lead-in, 22 mm slide, 1.5 mm play) with 2 mm more wall above / below the cavity, a solid back (prints flat) and a **tongue** (5.6 × 1.5 mm) under the base that drops into the **top slot of the front 2020 extrusion**, so it can't twist or tip. 2 × M5 + drop-in T-nuts. 52 × 34.5 × 56 mm, engraved "1" with an arrow at the window. **v3 (26 Nov):** second, lower pocket for the 2-hook frame **#19d** (hangs below the base, 0.5 mm behind the extrusion's inner face, down to z −10.5), and **1.0 mm** play in the pockets (v2: 1.5, too loose); windows keep 1.5 mm. 79 mm tall now. **v4 (25 Nov):** base **14.5 mm** thick for **M5 × 20 socket head bolts + hex nuts in the slot channel** (the bolt ends 5.5 mm below the extrusion top, through the whole nut, 0.5 mm above the slot bottom). **v5 (27 Nov):** each pocket = a slide path with little clearance (0.4 below, 1.0 above, 0.3 front/back) plus a **seat** at the end (hook outline + 0.25 mm, 0.8 mm lower) that the tool drops into when the head lets go: held to ±0.25 mm and can't creep back along the slide. |
| 22 | `22_tool_station_3_ports.stl` | optional: 1 for several pens | PETG/PLA | **as exported: lying on its back**, no supports | **Tool station row**: **3 identical ports** (as many as fit in the Ender 5's 220 mm X travel with 48 mm tools, 22 mm slide and 4 mm between tools), for 3 swap pens with the same frame #19c. Ports at **nozzle X 47 / 121 / 195** (74 mm apart, centred in the travel), engraved 1 / 2 / 3 with an arrow at each window. Same pocket and tongue as #20d, 4 × M5 + drop-in T-nuts. 200 × 34.5 × 56 mm (fits the Core One bed). **v3 (26 Nov):** second, lower pocket for the 2-hook frame **#19d** (hangs below the base, 0.5 mm behind the extrusion's inner face, down to z −10.5), and **1.0 mm** play in the pockets (v2: 1.5, too loose); windows keep 1.5 mm. 79 mm tall now. **v4 (25 Nov):** base **14.5 mm** thick for **M5 × 20 socket head bolts + hex nuts in the slot channel** (the bolt ends 5.5 mm below the extrusion top, through the whole nut, 0.5 mm above the slot bottom). **v5 (27 Nov):** each pocket = a slide path with little clearance (0.4 below, 1.0 above, 0.3 front/back) plus a **seat** at the end (hook outline + 0.25 mm, 0.8 mm lower) that the tool drops into when the head lets go: held to ±0.25 mm and can't creep back along the slide. |
| 22b | `22b_tool_station_4_ports.stl` | optional: 1 for four pens (instead of #22) | PETG/PLA | **as exported: lying on its back**, no supports; 247 mm long, so place it straight along X (or diagonally) on the Core One bed | **Tool station row, 4 ports**: same pocket, tongue and frame #19c as #22, but the **slide directions alternate** (port 1 → right, 2 ← left, 3 → right, 4 ← left), so ports 1+2 and 3+4 have their windows on the outside and sit only 50 mm apart. Ports at **nozzle X 24 / 74 / 146 / 196**, windows at **X 2 / 96 / 124 / 218** (2 mm inside the 220 mm travel), 2 mm between parked tools. 247 × 34.5 × 56 mm, 4 × M5 + drop-in T-nuts. **v3 (26 Nov):** second, lower pocket for the 2-hook frame **#19d** (hangs below the base, 0.5 mm behind the extrusion's inner face, down to z −10.5), and **1.0 mm** play in the pockets (v2: 1.5, too loose); windows keep 1.5 mm. 79 mm tall now. **v4 (25 Nov):** base **14.5 mm** thick for **M5 × 20 socket head bolts + hex nuts in the slot channel** (the bolt ends 5.5 mm below the extrusion top, through the whole nut, 0.5 mm above the slot bottom). *(Replaced by #22c on 27 Nov.)* |
| 22c | `22c_tool_station_4_ports_left_ports_1_2.stl` + `22c_tool_station_4_ports_right_ports_3_4.stl` | optional: 1 set for four pens (instead of #22b) | PETG/PLA | **as exported: lying on its back**, no supports; each half 131 mm | **4-port station v5**: like #22b (alternating slides) with the v5 seats, and **9.5 mm between the tools of a pair** (was 2: the magnets of neighbouring tools / the head pulled on each other), so it is **262 mm** long and printed as **two halves** (ports 1+2, ports 3+4, 2 × M5 each) that butt together on the extrusion. Ports at **nozzle X 16.5 / 74 / 146 / 203.5**, windows at **X −5.5 / 96 / 124 / 225.5**: **the head must reach X −5.5 … 225.5** (231 mm). `22c_tool_station_4_ports_whole.stl` is the one-piece version for a bigger printer. |
| 22d | `22d_tool_station_4_ports_v6_whole.stl` (or `22d_…_left_ports_1_2.stl` + `22d_…_right_ports_3_4.stl`) | optional: 1 for four pens (**the station for any firmware**; #22c performs better but needs the plotter firmware) | PETG/PLA | **as exported: lying on its back**, no supports; the whole one is 238.5 mm (fits the Core One along X) | **Tool station row, 4 ports v6**: same pockets and seats as #22c, but the slide directions are turned round (1 ←, 2 →, 3 ←, 4 →), so the entrances sit **between** ports 1+2 and 3+4 and everything is inside the stock X 0…220 travel: ports at **X 5.25 / 81.25 / 138.75 / 214.75**, entrances **27.25 / 59.25 / 160.75 / 192.75**. Parked tools 28 / 9.5 / 28 mm apart (#22c: 9.5 / 24 / 9.5), 6 mm when sliding past a neighbour. 4 × M5 × 20 + hex nuts. Positions and calibration: [`TOOL_POSITIONS.md`](TOOL_POSITIONS.md). |

Suggested settings: 0.2 mm layers, 4+ walls, 15–20 % infill. Use 5+ top/bottom layers on the paint
module.

**Hardware**

| Item | Qty | Where |
|---|---|---|
| Disc magnets **6 × 2 mm** | **36** (+ 8 for the palette: 4 in the module top, 4 in the frame) | base plate ↔ card module (4 pairs), base plate ↔ paint module (3 pairs), card module ↔ hold-down frame (11 pairs: 4 on each side, 3 at the back) |
| Disc magnets **12 × 3 mm** (12 mm diameter, 3 mm thick) | 4 + 4 per cartridge | dock ↔ cartridge |
| **M3 × 10** socket/button head screws | 3 | dock → carriage (2 into the hex standoffs, 1 into the upper fan-shroud thread) |
| M3 set screw (or M3 × 8) + M3 nut | 1 + 1 per plunger | clamps the tool in the plunger |
| **Bottom clamp: set screw (headless, cup point) + hex nut** | 1 + 1 per plunger: **M3 × 5** + M3 nut for #8 and #8b, **M3 × 6** + M3 nut for #8d, **M2.5 × 3** + M2.5 nut for #8c, **M2.5 × 4** + M2.5 nut for #10 and #10b | second clamp at the bottom of each plunger. Push the nut up into the slot in the bottom end, then screw in from the front corner. The 9.5–10.5 mm plungers use M2.5 because an M3 nut doesn't fit beside the big bore. Use exactly these lengths: a longer screw sticks out of the hex and catches the sleeve. |
| *or, for the tapped plungers:* **M3 set screw** (no nut) | 1 per plunger: M3 × 5 (7, 7.25 mm), M3 × 6 (6 mm), M3 × 4 (9.5, 10 mm), M3 × 3 (10.5 mm) | screws straight into the printed 2.5 mm hole |
| **M3 × 10** socket head (or M3 × 8 set screw) + **M3 nut** | 3 + 3 (direct pen cartridge #16 only) | clamp the pen; push each nut into its slot from the right, then screw in from the front. With an M3 × 10 the head stands ~2 mm off the sleeve when the pen is clamped. |
| **Steel pins 3 × 50 mm** ([TA-VIGOR 10 pcs, Amazon B0DLFZSZFJ](https://www.amazon.co.uk/dp/B0DLFZSZFJ)) | 2 (spring pen #17/#18) | the guides: slide in from the top through the arm, spring and bearing into the blind hole in the shelf; clamped by a screw in the shelf and one in the arm. |
| **Steel pins 3 × 70 mm** (Roland's) | 2 (long-pin swap pen #19f / #18f) | the guides of the long-pin spring pen; same fit as the 50 mm ones (not clamped). Plus 2 more LM3UU (4 per tool). The bearings are clamped by **4 × M3 × 5 grub screws** (set screws, cup point; the same as the plunger clamps; M3 × 6 sticks out 0.5 mm, still fine) + 4 M3 nuts, from the sides of carriage #18g. |
| **M3 × 8** socket head + **M3 nut** | 4 + 4 (spring pen frame #17) | clamp the pins: one in the front of the shelf and one in the front of the arm per pin; nuts slide in from the outside. |
| **LM3UU linear ball bearings** (3 mm bore, 7 mm OD, 10 mm long) ([sourcing map 6 pcs, Amazon B0DNSRWY3F](https://www.amazon.co.uk/dp/B0DNSRWY3F)) | 2 (one per pin; the pack of 6 leaves 4 spare) | slide into the carriage from below; they run on the pins |
| **M3 × 10** socket head + **M3 nut** | 2 + 2 (spring pen carriage #18) | clamp the bearings, from the front of the carriage; nuts slide in from the outside. Only snug. |
| **Compression spring 5.5 mm OD × 17.5 mm** (Roland's) | 2 (spring pen) | stand in the carriage pockets, around the guide screws: 17 mm at rest (0.5 mm preload), 11 mm at full lift. They slide over the 3 mm pins (hole inside assumed ~4.3). |
| **M3 × 8** socket head + **M3 nut** (M3 × 10 also works) | 2 + 2 (spring pen carriage #18) | clamp the pen; nuts slide into the carriage from the right side before you put it in the frame. Must be longer than 6.75 mm to reach the pen. |
| Disc magnets **12 × 3 mm** (tool swap) | 2 per swap dock + 2 per swap tool | swap dock ↔ swap tool |
| **M5 × 20** socket head (BaiMoure 304 stainless set) + **M5 hex nut** in the slot channel (or a drop-in T-nut) | 2 per one-port station #20d, 4 per row #22 / #22b; M5 × 10 + drop-in T-nut for the old #20 / #20c | station → front top extrusion |
| **M5 × 10** button/socket head + **M5 drop-in T-nut for 2020** | 2 (tool-swap rail) | rail → front top extrusion |
| Bonne Maman mini jars | 5 | paint (one can be rinse water) |
| Superglue or epoxy | – | if the magnets are loose in their pockets |

**Magnet polarity:** for every pair, glue one side first, then let the second magnet snap onto it before
gluing it in. A flipped magnet will push the part out of its recess.

---

## 4. Assumptions and where each number came from

"Measured" means Roland measured it on the real object. "Researched" means from a source. "Assumed"
means a reasonable default that **has not been checked**.

### The printer (Ender 5, original, not Pro/Plus/S1)

| Value | Used | Source | Confidence | What depends on it |
|---|---|---|---|---|
| Bed thickness: aluminium bed + glass | **7.5 mm** | measured | high | Bed clip opening (`bed_stack`). |
| Printable area | 220 × 220 mm | Ender 5 spec | high | Fixture footprint. |
| Physical bed plate width | 235 mm | researched (235 × 235 replacement beds for Ender 3/5); Roland's photo shows the bed is wider than the old 220 mm base | medium | The base plate is **235 mm wide** so its left/right edges line up with the bed edges, where the clips grip both. **If the bed is wider or narrower, change `plate_x`.** |
| Glass held by clips at the 4 corners | 12 mm corner notches | assumed | medium | Notches in the base plate and frame. Can be removed (`corner_r`) if not needed. |
| Stock X-carriage geometry | see below | **researched**: the Endorphin open-source Ender 5 CAD (github.com/endorphin3d/endorphin, STEP file, assembly `legacy-x-assem` = original Ender 5 printhead) | medium-high | The whole brush dock. |

**Stock carriage, as measured from that CAD** (frame: X along the gantry, Y up, Z out of the plate's front):
- Steel plate **2.5 mm** thick, flat front face, about 89 × 63.5 mm.
- **Hotend:** 2 × M3 threaded holes, **14.0 mm apart, side by side**, on round bosses 5.3 mm across and
  **4.5 mm tall**. The heatsink sat on these bosses.
- **Fan shroud:** 2 × M3 threaded holes in the flat face, 18 mm apart horizontally and 18 mm vertically.
- **Wheel bolts:** 3 × M5 button heads stick out 3.3 mm (top two) and 4.3 mm (lower eccentric one, with
  washer).
- **Nozzle tip:** 6 mm in front of the boss tops, **9 mm below the plate's bottom edge**, centred
  7 mm from each hotend hole.
- **Checked against Roland's photos of his own carriage** (27 Oct 2026; in `images/carriage_photo_*.jpg`),
  using the two top wheel bolts (40 mm apart in the CAD) as the scale. The hex standoffs (14 mm apart),
  the small fan-shroud holes and the top bolts all land within ~1 mm of the CAD positions. The real
  carriage differs from the CAD in two ways, which caused problems with the first printed dock:
  - The "bosses" are really **black hex standoffs** (M3 female). Their height and size aren't measured:
    the dock's sockets fit standoffs up to **7.5 mm tall and 5–5.5 mm across flats**.
  - The **bottom eccentric wheel bolt has a nut and protruding bolt end on the front**, much bigger than
    the CAD's bolt head. Its centre is about (−15.5, 12–19) mm from the brush axis / plate bottom. The
    dock and cartridge have an open notch there (x < −6.5 mm, z < 29 mm), so any length fits.
  - **Brass belt-end clamps** stick out at both plate edges, about 43 mm left and 34 mm right of the
    brush axis, at ~32 mm height. The narrowed dock clears them by > 15 mm.
- The Fusion reference body "Ender 5 carriage (reference)" includes these (bolt + nut modelled 12 mm
  long, belt clamps 8 mm). The interference check is clean.

### The card

| Value | Used | Source | Confidence |
|---|---|---|---|
| Card size | A5 **landscape**: 210 mm along X × 148 mm along Y, painted on directly | Roland asked for "an A5 card", then turned the layout so the card is landscape and the jars are at the front (28 Oct 2026 photo) | high (but see note) |
| Card thickness | 0.35 mm (≈ 300 gsm) | assumed | medium. Sets how far the frame's lip presses (`card_t`, `lip_h`). |

Note: we assumed the A5 card face is painted. If it's an A5 sheet that folds down to A6, the design still
works; only the painted area changes.

### Paint and jars

| Value | Used | Source |
|---|---|---|
| Paint | acrylic (originally watercolour; changed) | Roland |
| Jar | Bonne Maman mini jar, **octagonal** | Roland |
| Jar base across flats | **34 mm** | measured |
| Jar top across flats | **41 mm** | measured |
| Jar height | **46.13 mm** | measured |
| Clearance around jar base in its collar | 0.8 mm (kept the same all the way up) | assumed |
| Jar side taper | **4.34°** = atan((41 − 34) / 2 / 46.13), i.e. the jar assumed to widen evenly from base to top | derived from the measurements. The collar pockets follow it (Fusion parameter `jar_draft`), so a jar can't jam part-way down. If your jars have straight sides low down, the pockets are just slightly looser near the top. |
| Jar collar height | 20 mm | Roland |
| Gap between neighbouring jar tops | 1.5 mm | assumed |

**5 jars in one row** along the front: at 41 mm tops plus 1.5 mm gaps, 5 jars need 211 mm, and 6 would
need 254 mm, more than the 235 mm bed. A second row doesn't fit in front of the landscape card (the plate
is 220 mm deep). The jars are centred on X 32.5 / 75 / 117.5 / 160 / 202.5 mm, all inside the Ender 5's
220 mm X travel. There are no separate water wells, so use one jar for rinse water.

### Brush and pen

| Value | Used | Source | Confidence |
|---|---|---|---|
| Brush handle diameter | **7 mm** | assumed | low. Measure your brushes. |
| Pen diameter | **10 mm** (`pen_d`) and **9.5 mm** (`pen_d_95`), each + 0.3 mm clearance `pen_clear` | assumed | low. Measure the widest part of the pen that goes inside the plunger (62 mm long). |
| Brush stick-out below the holder | **≥ 45 mm** (set when clamping) | derived: the jars are 46 mm tall and the holder must stay above the rims | high |

### Magnets, screws, clips

| Value | Used | Confidence |
|---|---|---|
| Fixture magnets 6 × 2 mm (pockets 6.2 / 2.2 mm): assumed. Brush-holder magnets **12 × 3 mm (pockets 12.2 / 3.2 mm): chosen by Roland**. | | Adjust `magnet_d`/`magnet_t` (fixture) or `bh_mag_d`/`bh_mag_t` (brush holder) to suit the magnets you actually have. If the holder magnets change, recheck the layout (`MAGS`/`CONES` in `fusion_holder_v3.py`): the minimum wall is now 0.9 mm. |
| Clip squeeze (interference) | 0.4 mm | assumed. Tune after a test print (section 8). |
| Fit clearances (recesses 0.3 mm, cones 0.3 mm, hex sleeve 0.5 mm) | assumed for a well-tuned CORE One+ | medium |

---

## 5. Check these before printing

- [ ] **Hex standoffs:** 14.0 mm apart (confirmed from the photo), **≤ 7.5 mm tall** and **5–5.5 mm
  across flats**, so they fit the dock's sockets (`bh_sock_depth`, `bh_sock_af`). If they're taller,
  raise `bh_sock_depth`; the dock gets thicker automatically.
- [ ] **Upper fan-shroud thread** (small hole up and to the left of the standoffs) is free, for the third
  screw. If not, leave that screw out; the two standoff screws plus the sockets are enough.
- [ ] **Bed stack = 7.5 mm** (already measured) and the **bed plate is 235 mm wide**, so the base plate's
  edges line up with the bed's edges. Measure the bed width.
- [ ] **Under the bed** where the clips go (on the left and right edges, 75 mm and 145 mm from the front
  of the base plate, beside the card), the lower jaw needs about 10 mm of clear space, with no cables or thermistor in
  the way. To move them, change `clip_y1`/`clip_y2`.
- [ ] **Brush handle diameter.** Set `bh_tool_d` and re-export the plunger.
- [ ] **Magnet sizes** you actually bought.
- [ ] **Pen diameter.** Set `pen_d` / `pen_d_95` and re-export the pen plungers (re-run `fusion_plunger_labels.py`, it updates the labels and exports all plunger STLs).

---

## 6. Coordinate systems and the coordinates file

### Fixture coordinates (used in `data/fixture_coordinates.json`)
- **Origin:** front-left corner of the **base plate** (not the ears).
- **X:** to the right, along the bed. **Y:** towards the back of the printer. **Z:** up from the top of
  the glass.
- The base plate is 235 × 220 mm. Its left and right edges line up with the bed's edges, which fixes X.
  **Y depends on where you clip it:** push it against the same reference every time (e.g. its back
  edge flush with the bed's back edge). **This has not been calibrated:** jog the brush to a known point
  (e.g. the card's front-left corner, X 12.5 / Y 58.9) to find the real offset.

### What's in `fixture_coordinates.json` (all mm, fixture coordinates)

| Key | Meaning |
|---|---|
| `module_top_z` | Top surface of the card and paint modules (6.0). |
| `card_area` | The card itself (landscape): X 12.5–222.5, Y 58.9–206.9, card surface at **Z 5.0** (bottom of the 1 mm pocket). |
| `paint_window` | The opening in the hold-down frame, where the brush can actually paint: X 16.5–218.5, Y 62.9–202.9; frame top at Z 9.0. **Stay inside this.** |
| `paint_module_area` | The whole paint module (free space for jars or future inserts): X 3–232, Y 2.5–50. |
| `jars` | J1–J5, from left to right: centres X 32.5 / 75 / 117.5 / 160 / 202.5, all at Y 26.25; `floor_z` 6.0 (where the jar base sits); `rim_z` 52.13. |
| `jar_height` | 46.13 |
| `safe_travel_tip_z` | **57.1**: the brush tip must be at least this high when moving between jars and card. |
| `min_tool_stickout_below_holder` | 45 |

### Brush vs the old nozzle (needed for G-code offsets)
- **X:** same as the old nozzle (the brush axis is centred between the two hotend holes, as the nozzle was).
- **Y (front/back):** the brush axis is **28.5 mm in front of the carriage plate's face**. The stock
  nozzle was about 10.5 mm in front (6 mm in front of 4.5 mm bosses), so the brush is about **18 mm
  further forward** than the nozzle was. We assume the carriage plate faces the **front** of the
  printer, as on the stock Ender 5. **Check this on the machine.** It may cost up to about 18 mm of
  reach at the back of the card.
- **Z:** with 45 mm stick-out, the brush tip hangs about **36 mm below where the nozzle tip was**. So
  the printer's Z=0 (bed touching nozzle height) would drive the bed **through** the brush.

### Pens
Pens use the normal straight cartridge (#7), vertical, exactly like a brush: same X/Y offset as the brush,
only the stick-out (Z) differs. Pick the pen plunger that matches the barrel (10 or 9.5 mm, engraved on
top), tighten the collar screw, then the bottom screw (both have a captive nut). The tilted (30°) pen cartridge and the
swing-arm spring pen were removed on 2 Nov 2026; their STLs are in `prints/old_angled_pen/` and their
scripts in `cad-scripts/old/`.

**Direct pen cartridge (#16):** instead of a cartridge + plunger, the 9.5 mm pen can sit straight in its
own cartridge. It snaps onto the brush dock like #7 and puts the pen exactly where the brush is.
Push the three M3 nuts into the slots on the right side, slide the pen in to the stick-out you want,
and tighten the three screws from the front (they push the pen against the back of the bore, so it
always ends up in the same place). Unlike the plungers it doesn't float: the pen pressure comes from
how far Z goes down after touching, so only go **0.2–0.5 mm** past touching.

![Direct pen cartridge](images/pen_cartridge_direct_front_right.png)

**5 mm version (#16b):** the same cartridge for a 5 mm pen (bore 5.3 mm). Use M3 × 12 screws for it.

### The spring pen cartridge (straight, prototype, v15: everything clamped by M3 screws + captive nuts, prints without supports)
A pen held **straight down with no play sideways, only upwards** against two springs. Modelled on the reference
picture Roland sent. Parts #17 + #18. It runs on **two 3 × 50 mm steel pins and two LM3UU linear ball bearings**
(one per pin). Nothing to cut, nothing pressed in, nothing self-tapped: **everything is held the way the pen is held**,
by an M3 screw from the front pushing on it, with an M3 nut in a slot that slides in from the side.

![How it fits together](images/spring_pen_straight_sections.png)
![Spring pen cartridge](images/spring_pen_straight_iso.png)
![Exploded](images/spring_pen_straight_exploded.png)

(The iso and exploded pictures are from v12; the section drawing above is current.)

- **How it works:** the blue **carriage** holds the pen and runs on **one LM3UU bearing per pin**. Each spring sits
  over a pin, in a pocket above the bearing, and presses on the underside of the arm, so the carriage is pushed down
  onto the shelf. When the pen touches the paper and Z goes further down, the carriage rolls up the pins and the
  springs set the pressure.
- **The 8 clamps (all M3 socket head + M3 nut, holes 3.4 mm, nut slots 5.8 tall × 3.0 thick):**

  | What | Where | Screw | Nut slides in from |
  |---|---|---|---|
  | Pen (2) | carriage front, z 16 and 37 | M3 × 8 | the right |
  | Each pin, bottom (2) | front of the shelf, z 8 | M3 × 8 | the outside (left pin from the left, right pin from the right) |
  | Each pin, top (2) | front of the arm, z 54 | M3 × 8 | the outside |
  | Each bearing (2) | carriage front, z 26 | M3 × 10 | the outside |

  Every nut slot has at least 1.1 mm of plastic above and below it and 1.1 mm between it and the hole it clamps (slots 5.8 tall × 3.0 thick: 2.6 thick was too tight, 6.2 tall too loose). When
  tight, the screw heads stand about 2 mm off the face (pen 1.25 mm). Tighten the **bearing** screws only until they
  just touch: the bearing's outer shell is thin, and squeezing it hard can make the balls bind.
- **Numbers (z from the carriage plate's bottom edge):** shelf z 4–12 (8 mm, so a nut fits across it; **flush with the
  bottom of the back plate**), carriage z 12–41 at rest (36 × 17 × 29 block), bearing z 21–31 (plain 7.5 mm pocket
  from below up to a **45° cone**, then a 4 mm hole for the pin), spring floor z 33, arms z 50–58 (8 mm, **flush with
  the top of the back plate**), pins z 6.5–56.5 (standing on the bottom of a 5.5 mm blind hole in the shelf, 1.5 mm
  below the top of the arm). Springs **17 mm at rest**, **6 mm lift** until the
  stop bumps touch the arms, springs then **11 mm**.
- **Printing:** **frame lying on its back** (the dock side of the plate on the bed, as exported), **carriage
  standing** (as exported). **Neither needs supports**: the frame's bottom and top are flush with the back plate,
  so it lies flat, and the only things over air are bridges (5.8 mm over the nut slots, 12 mm over the magnet
  pockets, 19 mm over the bolt pocket) and the round pin holes. The carriage has no flat ceilings left: the stop
  above each bearing is a 45° cone (v14's flat ring sagged when printed and blocked the pin). Don't print the frame
  standing up: then the 14 mm deep arm undersides need supports.
- **Fits:** pin holes are a slip fit (shelf 3.15, arm 3.2) and the bearing pocket **7.5** for the 7 mm bearing (7.1 and
  7.25 printed too snug): they slide in by hand and the screws hold them. The screw pushes the pin or bearing against the back of its hole, so there is
  no play left.
- **Assembly:**
  1. Carriage: push the 2 pen nuts in from the right and the 2 bearing nuts in from the sides. Check a pin slides
     through each 4 mm hole on its own first. Slide a bearing up into each pocket from below until it stops on the cone, put an M3 × 10 into each bearing hole at the front and turn it until it
     just touches the bearing.
  2. Frame: push the 4 pin nuts into the shelf and arms from the sides; start the 4 M3 × 8 screws in the front a few turns.
  3. Stand the springs in the pockets on top of the carriage.
  4. Slide carriage + springs into the frame from the front, between the arms and the shelf (springs squeezed 0.5 mm).
  5. Slide each pin down from the top: through the arm, the spring, the bearing, into the shelf until it bottoms out.
     Tighten its two screws (shelf and arm).
  6. Slide the pen in from the top, set the stick-out, tighten the 2 pen screws at the front.
  To take it apart (and re-use the pins and bearings), undo the screws and slide the pins out (or push them up from
  below through the 1.5 mm holes).
- **Pen position:** exactly where the brush is (holder frame x 0, y −28.5), so no new offsets. In the G-code: touch
  off, then go **1–4 mm** further down for pressure (max 6).
- **Back:** brush-cartridge plate + spine, 8.5 mm solid over the whole plate; bottom-left corner filled with a 4 mm
  deep pocket for the wheel's eccentric nut (3 mm round it, 5.5 mm in front). Check the nut doesn't stick out more
  than ~17.5 mm in front of the carriage plate.
- **Checked (CadQuery and Fusion), with the pins, bearings, springs, all 8 screws and nuts and the pen modelled at real
  size:** frame and carriage are each one solid; nothing touches the dock or the Ender carriage (≥ 2.9 mm); no
  interference at rest or lifted 5.95 mm (Fusion interference check of everything: **zero** overlaps); stop bumps
  catch at 6 mm; carriage slides in from the front; pins touch only the bearings; the bearings touch no plastic;
  every screw goes through its nut and reaches what it clamps; each pin screw meets the pin with its full width.
- **Note:** the pins are plain stainless shelf pegs, not hardened shafts, so the bearing balls will slowly wear tracks
  in them. For a pen that's fine for a long time, and the pack has 8 spares.
- **History:** v1 squeezed the springs; v2 was a box on a plate (and had a 2 mm gap behind it from a bad cone
  clearance cut); v3 followed Roland's picture; v4 solid back; v5 recessed screw heads; v6/v7 M3.5 guides;
  v9 low-friction holes for M3 screws; v10 pins + 2 linear bearings per pin; v11 one bearing per pin; v12 pins held
  by an M3 screw + washer each; v13 no crush ribs, bearings held by a screw head; v14 pins and bearings clamped by
  M3 screws + captive nuts like the pen; v15 prints without supports, easier bearing fit, cone above the bearing.
- **CAD:** built **natively in Fusion** (`cad-scripts/fusion_spring_pen_native.py`): assembly *Spring pen cartridge
  (straight)* = **Spring pen frame** (a copy of the Tool cartridge cut back to its plate, plus spine, shelf, arms,
  gussets and holes) + **Spring pen carriage** + *Spring pen hardware (reference)* (pins, bearings, springs, screws,
  nuts, pen from `fusion/spring_pen_cartridge.step`) . It is parked 160 mm to the right of the brush set.
  The **11 mm set** is a second assembly, *Spring pen cartridge 11 mm (straight)* (frame #17b, carriage #18b,
  hardware from `fusion/spring_pen_cartridge_11mm.step`, pen diameter `pen_d_11`), built by the same script and
  parked 230 mm to the right; it shares all the `sp_*` parameters with the 9.5 mm set. A third assembly,
  *Spring pen cartridge 10 mm hole (straight)*, parked 300 mm to the right, has the same frame and carriage #18d (pen hole
  `sp_pen_hole_18c` = 10 mm; hardware from `fusion/spring_pen_cartridge_10mm_hole.step`). (Rebuilt on 23 Nov.)
  Every height, thickness, hole/pocket diameter and depth is a **user parameter `sp_*`** (Modify > Change Parameters),
  for example `sp_bear_pocket` (bearing fit), `sp_shelf_hole`, `sp_arm_hole`, `sp_clamp_hole`, `sp_nut_w` / `sp_nut_t`
  (nut slots), `sp_pin_clear`, `sp_travel`, `sp_spring_l`, `sp_preload`, `sp_arm_t`, `sp_shelf_t`, `sp_shelf_drop`
  (keep 0 so the frame prints flat), `sp_bear_below`;
  the heights (`sp_z_car0`, `sp_z_seat`, `sp_z_pocket`, `sp_z_car1`, `sp_z_arm`, `sp_z_arm_top`, `sp_bump_h`) and the
  screw heights (`sp_pin_screw_z1/z2`, `sp_bear_screw_z`, `sp_pen_screw_z1/z2`) follow from them, or can be set
  directly; holes and nut slots move with them. Pen bore = `pen_d_95 + pen_clear`.
  Plan positions (pins at x ±12.5, outlines) are plain sketch geometry: edit the sketch to move them. Changing a parameter only rebuilds the
  printed parts; the reference hardware does not move with it. Export STLs from Fusion after a change.
- The native parts match the CadQuery model exactly (v15 carriage: 0.00 mm³ difference; frame: only 0.05 mm
  slivers, because the CadQuery plate sat 0.05 mm off the real cartridge, plus slightly bigger cone-tip clearance).
  Fusion interference check: no overlaps at all. The STLs #17/#18 come from the CadQuery model (identical within 0.05 mm).
- The original CadQuery model (`cad-scripts/spring_pen/spring_pen_cartridge.py`, `sections.py out` draws the
  cross-sections) is kept as the reference; `fusion/native_check/` holds the STEP of the native parts used for
  the comparison.

### A4 holder (#24 + 2 × #24b; v7, 6 Dec 2026)
For bigger pen drawings: **one printed piece** that **replaces the base plate** and carries an **A4 sheet (landscape)**, plus two
identical clamp bars. Pens only: the jar / palette module doesn't fit on it.

![A4 holder](images/a4_v7_1_a4.png)

- **Size:** **327.6 × 225 mm**: as long as the Core One can print it on its side, corner to corner (328.6 mm), minus 1 mm;
  225 = the A4's 210 (+0.6 play) between a 7.2 mm magnet rim front and back. It sticks out 46 mm left and right of the bed.
- **Paper:** lay the sheet between the rims, centred: the whole sheet lies on plastic (15 mm spare beyond each short edge).
  The two **clamp bars** (#24b) go on the rims (magnets) and press both long edges over the paper's whole width.
- **On the bed:** lay it on the glass, its middle 235 mm lined up with the bed edges, then push your **4 bed clips** in from the
  side **under the overhangs** (same 4.5 mm grip as on the base plate; 0.6 mm free above the jaws). The bed corners are free
  up to 8.6 mm for the glass clips (*assumed* lower than 8 mm).
- **Drawable:** x 0–235 (in practice what the head can reach) × y 14.7–210.3 (between the bars).
- **A5:** card module #02 + hold-down frame #03 on the platform against the back rim (y 53–217.5), 4 magnets.
- **Printing:** both files are exported ready to print. The holder stands on its back edge, already turned 41.25° (249.2 ×
  219.3 mm on the bed, 225 mm tall; Prusa's slicer with the Core One profile: ~20.5 h, ~366 g; no room for a brim).
  24 magnets 6×2 mm (14 holder, 5 per bar).
- **Coordinates:** `data/a4_holder_coordinates.json`. **The control panel doesn't use it yet.**
- **Files:** `cad-scripts/a4_holder.py` (CadQuery, 14 checks, all pass), `cad-scripts/fusion_a4_holder.py` (Fusion assembly *A4
  holder (one piece)*), `fusion/a4_holder.step`. Earlier versions in `prints/old_a4_bed_v1/` … `old_a4_holder_v6/` and
  `cad-scripts/old/`.

### Acrylic A4 plate holder (2 × #25d; v11 "embedded", 21 Dec 2026)
For Roland's **6 mm acrylic plate, exactly A4 (297 × 210)**: two small identical holders, one along each bed edge, that
carry the plate at its edges and have **magnets under the paper's edges** so the paper can be clamped anywhere along the
sides or the front / back corners with a magnet on top.

![Holders](images/acr11_holders.png)
![With the plate](images/acr11_plate.png)

- **On the bed:** each holder is gripped by 2 of the same **4 bed clips** (4.5 mm where they grip, 0.6 mm free above the
  jaws; openings for the clips to slide in under the wall). The right one is the left one turned round, so each has
  openings for both clip positions (y 75.5 / 145.5 and 70.5 / 140.5). The glass corner clips stay free.
- **The plate** (opening **299 × 212** = A4 + 1 mm on every side) rests on a 16 mm strip over the bed, 3 cross webs and a
  **12 mm ledge under its edge**: along the side and 74 mm along the front and back from each corner. Plate bottom
  z 11.0, top z 17.0. A **3 mm raised edge**, flush with the plate top, runs along the side and the front / back ledges,
  so the plate sits in a pocket at all 4 corners; the middle of the front and back edges (x 42 … 193) is open to lift it out.
- **Magnets:** 14 slots for **25 × 8 × 2 mm** magnets (25.4 × 8.4 × 2.1 deep, ≥ 0.9 mm plastic below), flush with the
  ledge, **centred 4 mm in from the paper edge** (so a magnet covers the outer 8 mm of the paper): per holder 3 along the
  side (y 30 / 108 / 186, clear of the clip openings), 2 along the front, 2 along the back. Glue them in, all the same way
  up; a magnet on top of the paper edge (through 6 mm of acrylic + paper) holds the paper.
- **Drawable:** x 0–235 × y 3–213 (y 0 = the old tray's front edge, as before).
- **Printing:** flat as exported, no supports (the clip openings are short bridges), 2 copies with the long side along X.
- **Files:** `cad-scripts/acrylic_holder.py` (CadQuery; `acrylic_holder.py <out> embedded`, also `sides` / `open` for the
  variants without the front/back or any raised edge; 14 checks), `cad-scripts/fusion_acrylic_plate_holder.py` (Fusion
  assembly *Acrylic A4 plate holder*, 560 mm in front of the fixture, with a see-through reference plate; 12 checks, same
  volume within 3 mm³), `fusion/acrylic_plate_holder.step`, `data/acrylic_holder_coordinates.json`. Earlier versions:
  `prints/old_acrylic_holder_v1/` … `v8/`, `cad-scripts/old/`.

### Long-pin swap pen (#19f + #18g, the standard spring pen)
The spring pen in the build manual since 22 Dec 2026 (designed 4–5 Dec 2026), made against the side-to-side wobble: **two LM3UU bearings per pin, 12 mm apart**, on Roland's
**3 × 70 mm pins**. It docks on the same dock and fits the same stations as #19e. The frame is **one piece**.

In Fusion (**v80**) it's the assembly *Spring pen swap tool, long pins*, parked 500 mm to the right of the tool cartridge,
built natively by `cad-scripts/fusion_spring_pen_long.py`: the frame is a copy of the 2-hook swap frame with the new
features on top (all named "LP: …"), the carriage is its own body ("LC: …"), and the hardware is a reference import.
STEP of the Fusion version: `fusion/spring_pen_swap_tool_long_pins_fusion.step`.

![Current vs long-pin](images/long_1_compare.png)
![Carriage in from the side](images/long_2_side_insert.png)
![Section](images/long_3_section.png)
![Bearing screws from the side](images/long_4_side_screws.png)
![Carriage #18g](images/long_5_carriage_nuts.png)

The section picture still shows #18f (bearing screws from the front). Since 5 Dec the carriage is **#18g**: the bearing
clamps are grub screws from the sides (see below).

- **Same pen height:** the carriage still rests on the shelf at z 12 and the pen clamps are at the same height (z 16 / 39),
  so a pen set up the same way sticks out exactly as far as in #18d. Only the top of the tool is higher (z 77, was 62).
- **Bearings:** z 12–22 and 34–44 in one 7.5 mm bore from below. Put the **upper one in first** (it stops on the cone),
  then the lower one. Springs (the same 17.5 mm ones) on top, arms at z 63–77.
- **Upper hook:** on a front plate in front of the carriage (from the lower bridge up to the arms), at the usual place.
  The plate has a slot so you can reach the pen clamp screws.
- **Bearing clamps (#18g):** an **M3 × 5 grub screw** from each side at z 17 and 39 (4 in all), through an M3 nut pushed into
  its slot **from the front** of the carriage. The carriage is 43 mm wide so the nut fits beside the bearing (1 mm of plastic
  to the bore, 1.25 mm to the side face); the grub screw ends 0.5 mm inside the face. Use a 1.5 mm hex key from the side;
  that works with the carriage in the frame too (checked: straight path, at rest and lifted).
- **Assembly:** nuts into the carriage (pen nuts drop in from the bottom / top, bearing nuts from the front), bearings in,
  grub screws in from the sides, each only until it touches its bearing;
  put the springs on the carriage and **slide it in from the side** (no gussets any more; squeeze the springs 0.5 mm under
  the arms); pins down through the arms, springs and bearings into the shelf; pen in; then the 2 pen screws (through the
  slot), each only until it touches.
- **Width:** still 48 mm (the carriage 43). The back plate has to match the dock (magnets and cones).
- **Printing:** frame on its back, no supports. The front plate prints as a ~50 mm bridge; it has 1.5 mm to the carriage, so
  a little sag doesn't matter. Carriage standing, no supports.
- **Checked (CadQuery):** all tool checks (moving parts at rest and full lift, side insertion, screw access, labels) and the
  full station checks in the 4-port v5 and v6 rows (drop into the seats, held, lifts out, slides out, passes the row at Y +46).

### The front tool station + swap spring pen (#19c, #20c, #18d; prototype)
Lets the printer park the spring pen at the **front** of the printer (furthest from home) and pick it up again. The tool
docks on the **normal dock v3 (#6)** with the same back plate as every other cartridge (4 magnet pockets: fill only some of them, e.g. 2 diagonally, so the printer can pull it off); the station holds it by **one
central dovetail hook** while the head moves away.

**Current version: one hook, 1.5 mm play (#19c + #20c, 24 Nov 2026).** The first version (#19 + #20, two hooks with
0.6 mm play) worked but needed force to go in and out; Roland wanted one hook/pocket and more room. (A fence station
with bolt-on flat hook plates was designed in between but replaced before printing; its code is kept in the Fusion
script as `UNBUILT_VARIANTS`.)

![Parked](images/swap_front_1_parked.png)
![Released](images/swap_front_2_released.png)
![Coming in](images/swap_front_3_approach.png)
![Pocket](images/swap_front_4_pocket.png)
![Swap tool](images/swap_front_5_tool.png)

- **Tool (#19c + #18d):** the 10 mm-hole spring pen (same carriage, pins, bearings, springs, screws, same pen position:
  2 mm behind the brush axis) on the **standard 48 × 54 mm back plate** (byte-for-byte the #17b plate in Fusion: magnets, cone sockets and notch in the same places). A **bridge** joins the arm fronts (y −36…−44, z 50…58) in front of
  the pen; **one dovetail hook** in the middle: 18 mm wide (x ±9), neck to y −52, head to y −56, 4 mm wider above and
  below at 45° (head z 46…62). Centred, so the tool hangs straight. **Access holes** (6.5 mm) in the bridge for the two
  arm pin-clamp screws (x ±12.5, z 54); the hook is narrow enough to leave them a straight path. Arm nuts from the outside.
- **Station (#20c):** on top of the front top extrusion, 2 × M5 × 10 + drop-in T-nuts in the top slot (bolts at x −29.5
  and +6.5 relative to the parked tool, y −70.5). One pocket: a **window** 21 × 19 mm (x −32.5…−11.5) with a 2 mm 45°
  **lead-in chamfer** on the tool side, then **22 mm to the right** under the lips to an **end stop**. **1.5 mm play**
  round the hook in y, z and at the stop. Block y −61…−46, z 41.5…66.5; web y −64…−55; base flange y −80.5…−55.
- **Swap moves** (positions relative to the parking spot = where the tool sits in the station with the head docked,
  assumed at **nozzle Y = 0**):
  1. **Park:** travel with the tool at **Y +13 mm or more** to **X −22 mm**. Move **forward 13 mm** (hook through the
     window), **right 22 mm** (against the stop), then **back 13 mm**: the lips hold the hook, the magnets let go.
  2. **Pick up:** at **X 0, Y +13**, move **forward 13 mm** until the magnets snap (cones seat), **left 22 mm**, **back 13 mm**.
  At Y +13 a head with a tool can pass the station along X. Stations need **≥ 75 mm** between them along X.
- **Checked (CadQuery, with all hardware, the Swap dock and the Ender carriage modelled):** tool + head clear of the
  station when parked; drops 1.4 mm free onto the lower lip (blocked at 1.6); pulled back it is free for ~3 mm, then the
  dovetail holds it; end stop free 1.4 / blocked 1.6; tool + head slide out sideways the full 22 mm and move back 13 mm
  from the window without touching; coming in 1 mm off in X and Z still goes through the window; at Y +13 the head with
  the tool passes along X (−120…+120 mm); the head alone backs off the parked tool; station clear of the extrusion and
  bolts; pin-clamp screws clear of the bridge.
- **Fusion:** variant 5 in `cad-scripts/fusion_spring_pen_native.py` builds *Spring pen swap tool, 1 hook + station*
  (parked 580 mm right), tool shown parked in the station. All Fusion point checks pass, interference check clean, and frame and station are identical to the CadQuery model (volumes within 2.5 mm³: the label font and the lead-in chamfer). Saved as **v67**.
- **Printing:** frame #19c on its back (only bridges, the longest 14 mm over the pen gap), carriage #18d standing,
  station #20c standing on its right end: no supports.
- **Assumptions to check on the real printer:** the head reaches nozzle Y = 0 and the station's X; at Y = 0 the extrusion's
  inner face is 60.5 mm in front of the carriage plate face; the dock pulls off with the head's normal Y motor current.
- **CAD:** CadQuery `cad-scripts/spring_pen/spring_pen_cartridge.py . out swap` (parts + all the motion checks; the
  previous two-hook version is `cad-scripts/old/spring_pen_cartridge_v24.py`). Station STEP `fusion/spring_pen_swap_station_1hook.step`.

**First version (#19 + #20, 23 Nov 2026, still in `prints/` and in Fusion as *Spring pen swap tool + front station*):**
a dovetail hook on the outside of each arm, two pockets per tool, 10 mm slide, 0.6 mm play (moves: forward 12, right 10,
back 12). It worked but needed force to fit. Its pictures are in `images/old_swap_v24/`.

### Tool station row (#22) and one-port station (#20d)
For **several swap pens**: a bar on the front top extrusion with **3 identical ports**, all for the same one-hook swap frame
#19c (any tool goes in any port). Three is the most that fits: each port needs the 48 mm tool, the 22 mm slide and 4 mm
between tools (74 mm), and the left window must still be reachable at X ≥ 0. The **one-port station #20d** is the same
pocket on its own, for a single pen.

![Seat section](images/seat_1_section.png)
![4-port v5](images/seat_2_row4.png)
![M5 x 20 + hex nut in the slot](images/tool_m5_1_end.png)
![Row v4](images/tool_m5_2_row.png)
![Two-hook frame](images/tool2h_1_tool.png)
![Row v3](images/tool2h_2_row.png)
![Two windows per port](images/tool2h_3_tool_side.png)
![End view](images/tool2h_4_end.png)
![4-port row v3](images/tool2h_5_row4.png)
![Row](images/tool_row_1_overview.png)
![All parked](images/tool_row_2_parked.png)
![Station](images/tool_row_3_station.png)
![Tool side](images/tool_row_6_tool_side.png)
![Tongue](images/tool_row_4_tongue.png)
![One port](images/tool_row_5_one_port.png)

- **Ports (nozzle X with the tool parked, head at nozzle Y = 0):** 1 at **X 47**, 2 at **X 121**, 3 at **X 195**. Window
  (approach) X = port X − 22: 25 / 99 / 173.
- **Park a tool in port n:** travel at **Y +46 or more** (a carried tool's hook must clear the tools already parked), go
  to the port's window X, move **forward to Y 0** (hook through the window), **right 22 mm** to the stop, then **back
  13 mm or more** (the lips hold the hook, the magnets let go), then back up to Y +46 before moving along X.
- **Pick up from port n:** at the port X and Y +46 (empty head), **forward to Y 0** until the magnets snap, **left 22 mm**,
  **back to Y +46**.
- **Mounting:** the **tongue** under the base (5.6 × 1.5 mm, 0.3 mm play a side in the 6.2 mm slot opening) keeps the bar
  straight along X and stops it rotating or tipping when a tool is pulled; 4 × M5 × 10 (or 12) through the tongue into
  drop-in T-nuts. Slide the bar along the extrusion until port 1 is at nozzle X 47 (park a tool by hand with the head at
  X 47, Y 0), then tighten.
- **4 ports (#22b):** with every port sliding the same way only 3 fit (4 would need 244 mm of travel). Alternating the
  slide direction lets a pair of ports put both windows on the outside, so the pair needs only tool + gap (50 mm), and
  only the middle gap needs room for the slide (72 mm). Ports at **X 24 / 74 / 146 / 196**:
  - ports **1 and 3** (arrow →): window at port X − 22 (**2**, **124**): forward to Y 0, **right 22 mm**, back.
  - ports **2 and 4** (arrow ←): window at port X + 22 (**96**, **218**): forward to Y 0, **left 22 mm**, back.
  - pick-up is the reverse (forward at the port X until the magnets snap, slide 22 mm towards the window, back to Y +46).
  The outer windows are 2 mm inside the 0…220 X travel and the parked tools are 2 mm apart, so check that your printer
  really reaches X 0 and X 220 (Ender 5 stock: yes), and slide the bar until port 1 is exactly at X 24. All the row checks
  above pass for #22b too (tools in all four ports, slide out / back out / 1 mm off / pass the row at Y +46).
- **v3 (26 Nov 2026), two hooks + tighter:** after testing v2, the parked tool sagged (it hung from one hook with 1.5 mm
  play, so it could tip) and the fit was too loose. Now the frame **#19d** has a **second dovetail hook below** (on the
  shelf, 46 mm under the upper one) and every port has a **matching lower pocket**, with the same window and slide, so
  the moves are unchanged. Play in the pockets is **1.0 mm** (v2 1.5, #20 0.6 was too tight); the windows keep 1.5 mm and
  the 2 mm lead-in. Checked with #19d in every port: drop 0.9 free / 1.1 blocked, can't tip forward more than 1 mm, held
  when the head pulls back, end stop 0.9 / 1.1, slide out / back out / 1 mm off / pass the row at Y +46, all clean.
  The lower pocket block reaches down to z −10.5, between the tool and the front extrusion's inner face, so keep the bed
  well down (it already has to be for the pen) when parking. **The v2 stations (#20d / #22 / #22b without the lower
  pocket) are in `prints/old_tool_stations_v2/`; they still take #19d but don't hold the lower hook.**
- **v5 (27 Nov 2026), seats:** with v3/v4 a parked tool hung too loose (1.0 mm play all round, and the magnets of the
  next tool or the head could slide it back along the slide), yet it didn't always slide in well. Now every pocket has
  a **slide path** (where the tool moves while it hangs on the head: 0.4 mm below, 1.0 above, 0.3 front/back, nothing
  rubs because the head carries it) and, at the end of the slide, a **seat**: the hook outline + 0.25 mm, 0.8 mm lower.
  When the head lets go, both hooks drop 1.15 mm into their seats and land on the neck and the 45° face together, so the
  tool is held to ±0.25 mm in x and y and pressed forward against the seat front; to move back along the slide it would
  have to lift 0.75 mm, so neighbours' magnets can't pull it out of place. On pick-up the head's cones lift it out
  (1.15 mm). The windows still have 1.5 mm and the 2 mm lead-in. Checked for every port with tools in all ports (drop
  into the seat, held in x / y, lifts out freely, slide out, back out, pass the row): clean.
- **4 ports v5 (#22c):** 9.5 mm between the tools of a pair (was 2) because the magnets of tool 1 (and the head when
  it docks there) pulled on tool 2. The station is 15 mm longer (262 mm), so it's printed in **two halves** (each with
  its own tongue and two M5 bolts) that you push together on the extrusion. **The ports now need X −5.5 … 225.5**
  (231 mm of travel). Check first: home, then `G1 X0 F3000`, `M211 S0` (soft endstops off), `G1 X-5.5`, then `G1 X225.5`;
  if the head can't get there (or hits something), say so and I'll go back to a 2 mm pair gap or reduce the slide.
  #22c ports at **X 16.5 → / 74 ← / 146 → / 203.5 ←**, windows **−5.5 / 96 / 124 / 225.5**.
  **All tool positions: [`TOOL_POSITIONS.md`](TOOL_POSITIONS.md).**
- **4 ports v6 (#22d, 28 Nov 2026):** #22c needs X −5.5 … 225.5 because its outer entrances lie outside the outer
  ports. v6 turns the slide directions round (1 ←, 2 →, 3 ←, 4 →): the entrances of 1+2 share the space between those
  two ports (likewise 3+4), 2+3 sit back to back 9.5 mm apart, so the outermost positions are the ports themselves:
  **X 5.25 / 81.25 / 138.75 / 214.75**, entrances **27.25 / 59.25 / 160.75 / 192.75**, all inside 0 … 220 with ≥ 5 mm to
  spare. Parked, tools 1–2 and 3–4 are 28 mm apart (much less magnet pull), 2–3 9.5 mm; sliding past a neighbour 6 mm
  (was 2). 238.5 mm, prints in one piece on the Core One (halves exported too). All 71 CadQuery checks pass with
  #19e tools in every port. Tools tab preset **"4 ports v6, entrances inside (#22d)"**. **Calibrate each port's X**
  after bolting it on (the seat allows only ±0.25 mm): see [`TOOL_POSITIONS.md`](TOOL_POSITIONS.md).
- **4 ports v5, 4 mm further in (28 Nov 2026):** Tools tab preset **"4 ports v5, 4 mm further in (#22c, slide 26)"**,
  now the active setting: same station and entrances (−5.5 / 96 / 124 / 225.5), slide **26 mm**, so the ports are at
  **X 20.5 / 70 / 150 / 199.5**. The CAD pocket ends 0.25 mm past the nominal port, so watch the first parks: if a hook
  presses on the pocket end, take that port's X back.
- **v4 (25 Nov 2026), bolts:** Roland's bolts are **M5 × 20 socket head with hex nuts** ([BaiMoure set](https://www.amazon.co.uk/dp/B0FXLZ278T)).
  The base is now **14.5 mm** thick (was 5) so the 20 mm bolt ends **5.5 mm below the extrusion top**: right through
  the 4 mm nut, which sits in the slot channel under the 1.8 mm lip, and 0.5 mm above the slot bottom (2020 slot
  assumed 6.2 mm opening, 1.8 mm lip, 6.0 mm deep, ~11 mm channel; checked with the nuts and bolts modelled). A hex nut
  can't drop in from the top: slide the nuts into the top slot from one end of the front extrusion (loosen that end),
  one per bolt, before putting the station on. If your slot is shallower than 6 mm, add an M5 washer under each head.
- **Changes from #20c:** 2 mm more wall above and below the dovetail cavity (the cavity no longer runs out at the top /
  bottom edge), a solid web down to the base (flat back, so it prints on its back), the tongue, engraved port numbers
  and an arrow at each window.
- **Checked (CadQuery, with the full swap tool #19c + #18d + hardware in every port, dock v3 and the Ender carriage on
  the head):** every port: drop 1.4 free / 1.6 blocked, pulled back free 1.4 then held, end stop 1.4 / 1.6; tool + head
  slide out 22 mm and go straight back to Y +46 with the other ports full; coming in 1 mm off in X and Z still fits;
  carrying any tool at Y +46 the head passes the whole row (X −30…250) with the others parked; the empty head backs off
  a parked tool; all ports inside the X travel; the bar is clear of the extrusion and the bolts and its tongue sits in
  the slot. Same for #20d.
- **CAD:** CadQuery `cad-scripts/spring_pen/tool_station_row.py <dir with cart/dock/carriage .brep> <swap tool parts> <out> [ports]`
  (omitted = 3 ports #22, 4 = #22b with alternating slides, 1 = #20d); Fusion `cad-scripts/fusion_tool_station_row.py` builds *Tool stations (row of
  3, 1 port, row of 4)* with a copy of the 1-hook swap tool in every port, parked 700 mm right. All Fusion point checks pass, interference check clean (all tools in all ports), and both stations are identical to the CadQuery model (volumes within 0.05 %: only the label font differs). Saved as **v69**; the 4-port row was added in **v70**. STEP (CadQuery):
  `fusion/tool_station_row_3_ports.step`, `fusion/tool_station_1_port.step`.

### Automatic tool changes (control panel, 🔧 Tools tab)
The control panel can use the tool station by itself (`gcode/toolchanger.py`, settings in `data/toolchanger.json`).
- **Go to entrance (Tools tab, one button per port):** the bed goes down to the swap Z, the head goes back to "Y along the
  station", along X to that port's entrance (window) and forward to Y docked + slow (13), where it stops and **waits**:
  the hooks are then about 3 mm in front of the window, so you can check by eye that they line up with it (works with or
  without a tool on the head). For an entrance outside X 0…220 (#22c ports 1 and 4) the soft endstops stay off while the
  head waits there; the next Pick up / Park / Go to entrance switches them back on.
- **Set up (Tools tab):** pick the station (1 port #20d, 3 ports #22, 4 ports #22b, **4 ports v5 #22c** or **4 ports v6 #22d** (5.25 / 81.25 / 138.75 / 214.75, no extended X needed): fills in
  each slot's X and slide direction from [`TOOL_POSITIONS.md`](TOOL_POSITIONS.md); #22c: 16.5 / 74 / 146 / 203.5). **Head reaches X from … up
  to …** (Moves) is how far the head really gets: 0 / 220 by default, −5.5 / 225.5 for #22c. Swaps whose slot or window
  is outside X 0–220 switch the soft endstops off (`M211 S0`) for just those moves, bring the head back inside, and switch
  them on again (`M211 S1`). For every slot that holds a tool, tick **pen** (typing a name ticks it) and give the
  pen's colour and name, and optionally a per-tool pen-tip offset (dX/dY/dZ on top of the pen offset in Settings). Save.
- **Designs (Pens, on the design page):** three choices.
  - **All one pen:** one pen, put on by hand before it starts.
  - **Manually swap pens:** a pen colour + name per SVG colour; pauses at every change, you swap by hand.
  - **Auto swap pens:** each SVG colour gets a station slot, filled in by matching colour, else name (change it per
    colour). The pen's colour and name come from the slot; colours in the same slot are drawn in one go; a colour with
    no pen in the station pauses for a hand change (the tool on the head is parked first).
  Stored in the design file as `pen_mode` (`one` / `manual` / `auto`) and a `tool` per pen. Editing a Christmas card
  keeps them. G-code of an auto-swap design is marked out of date when the station's pens or moves change.
- **Convention:** a job with tool changes starts and ends with the head **EMPTY** (all tools in the station). It homes
  with the head empty, picks up the first pen, swaps between colours and parks the last one. No pause after homing.
- **Moves:** bed to the swap Z, head to Y 46, along X to the window, forward to Y 13 at travel speed and the last 13 mm
  slowly to Y 0, slide 22 mm to the end stop, back off slowly to Y 13 (pick-up is the reverse). The station moves run
  at **100 %**: each block saves the speed override (`M220 B`), sets `M220 S100` and restores it (`M220 R`), so the
  panel's 500 % never rams a tool into the station. `M220 B/R` need Marlin 2; on older firmware the speed stays at 100 %
  after the first tool change.
- **Homing (on by default, Tools tab → Moves):** *home before parking*, *home before pickup* and *home after pickup*
  each re-home **X/Y only** (`G28 X Y`, bed already down at the swap Z; never Z, which would drive the bed into the pen),
  so a skipped step can't make the head miss the station. A swap (park + pick up) homes up to three times.
- **Testing:** *Pick up* / *Park* buttons per slot send one move straight to the printer (homed, idle). The **test job**
  picks up and parks the ticked slots N times each, with the station moves slowed (e.g. 50 %), optionally pausing after
  every move and drawing a 10 mm square + slot-number ticks with each tool (checks dX/dY/dZ). **Pick random tools**
  instead picks a random ticked slot every time (never the same one twice in a row; N × slots pick-ups in total) and
  shows the order. Files: `gcode/toolchange_test.gcode` / `_nohome.gcode`
  (`python3 toolchanger.py test --ports 1,2,3 --cycles 3 --random [--seed 4]`).

### Drawing only some pens of a design
On the design page, every pen in the **Plan** has a tick box. Untick the pens you don't want, press **Make G-code for
pens …**, then **Draw these** (or *no home*). It writes `gcode/<name>_pen_part.gcode` (+ `_part_nohome`), with the tool
changes / pauses worked out again for just those pens (e.g. it starts by asking for the first ticked pen, or picks up
its tool from the station). The design's full G-code and preview are left alone. The page remembers the last part made.
Command line: `python3 svg_pen.py ../art/<name>.svg --both --only 2,5` (pen numbers in drawing order, as in the Plan).

### The sticker palette (alternative to the jars)
Jars turned out to be a bad idea, so there is a drop-in replacement for the paint module:
- **Palette module** (#4b): same recess, same magnets as the jar module, so you can swap them without
  recalibrating. A throw-away **sticker** goes in the shallow pocket on top.
- **Sticker:** print `templates/palette_stickers_A4.pdf` at **100 %** on full-sheet A4 label paper (4 strips
  per sheet), or cut palette / freezer paper to 205 × 43.5 mm. The markings show the 6 colour spots and the
  discard lane. Put it in with the "FRONT" edge towards the front of the printer.
- **Palette frame** (#4c): put it on top; the magnets hold the sticker flat. Put a blob of each colour in
  its cell. The walls keep colours apart.
- **Wiping off excess paint:** after dipping, move over the wipe bar, lower the brush until the bristles
  touch the bar, and drag towards the back (+Y) so the excess is scraped off into the discard lane. You can
  also dab in the lane.
- **Afterwards:** lift the frame (tab), peel the sticker (nail notch), throw it away, rinse the frame.
- Coordinates (fixture frame, also in `fixture_coordinates.json` → `palette_module`): cells 1–6 at
  X 32.5 / 66.5 / 100.5 / 134.5 / 168.5 / 202.5, Y 19.5 (each 31 × 25 mm), paint surface Z ≈ 5.7, frame top
  Z 10. Wipe bar along Y 35, top Z 13.4, X 17–218. Discard lane X 17–218, Y 38–46. With the palette fitted,
  travel with the tip at **Z ≥ 16.5** (instead of 57 for the jars).
- Parameters: `pal_frame_t` (4, cell depth), `pal_sticker_depth` (0.3), `pal_bar_d` (4). Cell layout:
  constants at the top of `cad-scripts/fusion_palette.py`. In the Fusion model the palette parts are shown
  parked 70 mm in front of the fixture, so the jar module stays visible.

### The tool-swap station (single slot, for trying it out)
Lets the printer put a tool down and pick it up again by itself. Parts #13–#15; the 5-slot version comes after this one works.

![Swap set](images/swap_single_iso.png)
![Hook in the rail, seen from the left](images/swap_single_side.png)

- **How a swap works** (animation of the idea: `images/toolchanger/tool_swap.gif`):
  1. **Park:** with the tool on the head, move to the **front** (nozzle Y = 0) at the rail's height, about 22 mm **left** of the slot. Move **right 22 mm**: the T-hook slides into the channel until it hits the end stop.
  2. **Release:** move the head **backwards (+Y) ~10 mm**. The hook is caught behind the rail's lips, so the magnets pull apart and the tool stays in the rail. The cones (3.5 mm) are clear after 4 mm.
  3. **Pick up:** come in from behind at the same X/Z, move **forward (−Y)** until the cones seat and the magnets snap, then move **left 22 mm** to slide the hook out.
- **Where it goes:** on top of the **front top extrusion** (where the jars/palette are now), anywhere along X the head can reach. Slide the T-nuts in, put the rail on, and tighten once the hook slides in and out without rubbing. The slots give ±5 mm in Y to tune.
- **Numbers (holder frame: x along the gantry, 0 = old nozzle; y = 0 at the carriage plate face, −y forward; z up from the plate's bottom edge):** the front extrusion's inner face is at y −60.5 and its top at z 14.1. Both come from the Endorphin Ender 5 CAD (`endorphin.step`: front top extrusion X ±185, Y 200–220, Z 185–205; carriage plate bottom Y 205.9, face Z 16.3). Hook head y −53…−49, z 26…52; channel y −54…−46 inside, z 25…53. Rail occupies x −39…15 (relative to the docked tool's centre), y −79.5…−46, z 14.1…57.
- **Assumptions to check on the real printer:**
  - At nozzle Y = 0 the nozzle is ~7.5 mm behind the bed's front edge. Then a parked pen hangs **~7 mm in front of the bed edge**, and the bed can move up and down past it.
  - The head can really reach Y = 0 and the X position of the rail.
  - The back wall of the hook is ~2.5 mm from the extrusion face.
- **Checked in Fusion:** no interference with the reference carriage when mounted. With the hook slid out to the gap, and moved back 30 mm, it is clear of the rail.
- In the Fusion model the three swap parts are shown **parked 240 mm to the right**. Parameters: `sw_slide` (22), `sw_play` (1), `sw_cone_d` (7), `sw_cone_h` (3.5). Magnet/cone positions and hook sizes are constants at the top of `cad-scripts/fusion_swap_single.py`.

### Very important when running
- **Home the printer with the cartridge OFF**, then snap the cartridge on. The Ender 5 homes Z by
  raising the bed, and the brush tip plus the 52 mm jars would crash.
- **Keep the hotend's thermistor plugged in.** Tie the removed hotend out of the way, or Marlin stops
  with a **MINTEMP** error. Don't heat the hotend.

---

### Bigger than the card: cut off at the edge

Any design can be made bigger than the printable area (design page: size above 100 %, or moved partly
off it), and so can letters (untick *Shrink the letters…*) and card items. Whatever ends up outside the
printable area is cut off exactly at its edge and not drawn (`svg_pen.py` cuts the lines; the design
page shows the cut-off part faint, and the G-code header notes how much was left out).

### Design folders

Designs can be in folders. **Drag a design onto a folder** above the designs, or onto **+ New folder** to make one for it.
Tick several designs (shift-click for a range) to move them together, by dragging or with **📁 Move to…**; **Undo** shows
for 10 seconds. Click a folder to open it; uploads, letters and cards you make then go in it. Folders are real ones below `art/`, so you can also
arrange the files in Finder (keep a design's `.svg` and `.json` files together). A design's name must be unique over
all folders, because its G-code is `gcode/<name>_pen.gcode`. The code for this is `gcode/design_store.py`.

**In git: only the default designs** (calibration card, kanji). `.gitignore` leaves out
everything else in `art/` and its G-code; to publish a design, add it to the list there.

### API and MCP server

Scripts can use the panel's HTTP API, and Claude can use it through `mcp_server.py`: see [`docs/API.md`](docs/API.md).

### Hand-written letters (Letter tab)

`python3 server.py`, then **Letter** (or *✎ New letter…* above the designs). Type the text, pick one of
19 handwriting fonts and set size, line/word/letter spacing, alignment, margin and the **wobble** (how
loose and hand-written it looks). The preview shows the letter on the card exactly as it will be drawn.
- Start a line with `>>` to put it on the right (the sign-off), `^^` to centre it.
- Kanji, kana and emoji work in any font (stroke data from KanjiVG and OpenMoji, see `fonts/README.md`);
  Japanese text wraps between characters, never before 。、」 or small kana. Also in Christmas card text.
- *Write it differently* picks another variation; the same variation number always gives the same letter.
- **Save & generate** writes `art/<name>.svg` (lines in mm), `art/<name>.letter.json` (text + options) and
  `art/<name>.design.json` (size/position set so svg_pen.py draws it 1:1 where the preview shows it), then
  makes the G-code. It's then a normal design: open it to check the order and draw. *✎ Edit letter* on
  its design page reopens the text.
- Command line: `cd gcode && python3 letter.py --list` and
  `python3 letter.py "Dear Alex,\n\nMerry Christmas!\n\n>>Love, Roland" --font EMSAllure --name letter_alex`.

### Christmas cards (🎄 Christmas card tab)

`python3 server.py`, then **🎄 Christmas card** (or *🎄 New Christmas card…* above the designs; the 🎄 filter
there shows only the cards). Start from *Tree and greeting*, *Snowman scene* or an empty card, then add a
**tree** (plain / baubles / baubles + garland, star on top), **star** (five points or twinkle, rays,
filled in), **snowman** (top hat / bobble hat / no hat, scarf, twig arms), the animals **seal**, **fox** and
**sugar glider** (Santa hat, scarf, mirror) and **text** (any letter font).
- Drag things on the preview to move them; click one to change its size, options and pen colour.
- Lower in the list = drawn on top: it hides the lines behind it (snowman in front of a tree, star over
  the branches), like a real drawing.
- *Full colour* gives each part its own pen (green tree, red baubles, gold star, brown trunk, orange
  nose...). Every colour is one pen: the job pauses for a pen change between colours (pen named on the
  printer's screen). Pick one colour per item to need fewer pens.
- Wobble / *Draw it differently*: a little hand-drawn unevenness, reproducible per variation number.
- **Save & generate** writes `art/<name>.svg`, `art/<name>.card.json` (the items) and `art/<name>.design.json`
  (one pen per colour, nearest-line order, drawn 1:1 where placed). *🎄 Edit card* on its design page
  reopens it. Command line: `cd gcode && python3 xmas_card.py --preset snowman --name my_card`.

### Job queue (📋 Queue tab)

- **Fill it:** **+ Queue** on a design (Control tab, the homing G-code) or on a job in *All G-code jobs*, or pick a job
  in the Queue tab. ↑ ↓ to reorder, ✕ to remove. Kept in `data/queue.json` (not in git), so it survives a restart.
- **Start queue:** the first job starts at once if the printer is free, otherwise when the running job ends.
- **Next job = a knob click.** Every job after that starts with a pause (`@pause` in front of the uploaded copy, made
  in `data/queue_uploads/`): the printer's screen shows *Paused: click=resume*. Put the next card in, then click the
  knob (or Resume in the panel). Pauses inside a job (attach the tool, manual pen changes) also continue with a knob
  click.
- **Stops by itself** when a job is cancelled, the printer goes into an error or a job doesn't start; the jobs left
  stay in the list: press **Start queue** to go on. **Stop queue** lets the running job finish and starts nothing new.
- **Needs:** the 6 Dec firmware setup: the knobresume build on the printer, and OctoPrint's *GCODE Scripts*: paused
  `M790`, before resume `M790 S0`, cancelled `… M790 S0` (see [firmware/README.md](firmware/README.md)). Without
  them the queue still works, but you press Resume in the panel instead of the knob.
- Run only one control panel at a time: each one watches the queue and would try to start the next job.

## 7. What's not done yet

1. **Painting from jars:** the routine that dips the brush in a jar, wipes it and rinses it is only a plan. The brush tree
   pauses so you can load the brush by hand.
2. **Brush pressure:** test whether the plunger's own weight gives good strokes; add M8 nuts on the
   collar if needed.
3. **Optional:** a lid for the jars so the acrylic doesn't skin over (it starts within 15–30 min; a
   drop of acrylic retarder helps).

---

## 8. How to change the design

### In Fusion (preferred)
Open **"Acrylic card painting fixture"** and go to *Modify → Change Parameters*. The useful user parameters:

| Area | Parameters |
|---|---|
| Bed and clips | `bed_stack` (7.5), `bed_w` (235), `plate_x` (235) / `plate_y` (220), `plate_t` (4.5), `clip_squeeze` (0.4: higher grips harder), `clip_w`, `clip_jaw_t`, `clip_reach_top`, `clip_reach_bottom`, `clip_y1`/`clip_y2` (clip positions, 75 / 145: keep them beside the card and away from the bed heater at the back), `clip_notch_d`/`clip_notch_l` (notches for the clip jaws) |
| Card and layout | `card_w` (210, along X), `card_h` (148, along Y), `card_clear`, `card_recess`, `card_t`, `card_x`/`card_y` (calculated), module outlines `pm_*` and `cm_*`, `frame_band_front` (5 mm frame border next to the paint area), `corner_r`/`pm_corner`/`cm_corner` (glass-clip corner cut-outs) |
| Hold-down frame | `frame_t`, `frame_overlap`, `frame_band`, `lip_h` |
| Jars | `jar_bot`, `jar_top`, `jar_h`, `jar_clear`, `jar_gap`, `collar_wall`, `collar_h` (20), `jar_draft` (calculated taper), `jar_y`, `jar_pitch`, `jar_x0` (calculated row position) |
| Magnets (fixture) | `magnet_d`, `magnet_t` |
| Module fit | `rec_d`, `rec_clear` |
| Brush holder (prefix `bh_`) | `bh_tool_d` (brush/pen diameter), `bh_tool_d_725` / `bh_tool_d_105` / `bh_tool_d_6` (bores of the 7.25, 10.5 and 6 mm brush plungers), `bh_tool_clear`, `bh_stickout` (only moves the reference brush), `bh_mag_d`/`bh_mag_t`, `bh_hex_af`/`bh_hex_clear`, `bh_cone_*`, `bh_dock_*` (`bh_dock_t` = `bh_sock_depth` + `bh_floor`), `bh_sock_af`/`bh_sock_depth` (standoff sockets), `bh_notch_right`/`bh_notch_h` (bottom-bolt notch), `bh_relief_depth`, `bh_head_depth`, `bh_label_depth` |
| Pen plungers | `pen_d` (10), `pen_d_95` (9.5), `pen_clear` (0.3). Bottom grub-screw position and label size: constants at the top of `fusion_plunger_labels.py`. |

Things that are **not** parameters (they need a script change):
- The number of jars (5), and the magnet positions in the fixture (`NJ`, `FR_MAGS`, `CM_MAGS`, `PM_MAGS` in `cad-scripts/fusion_fixture_v2.py`).
- The positions of the carriage standoffs, screw hole and bolt relief (fixed to the Ender 5 geometry
  above: `HOT`, `SHROUD_USED`, `HEAD_TR` in `cad-scripts/fusion_holder_v3.py`).
- The magnet and cone layout on the dock (`MAGS`, `CONES`), arranged to avoid the notch.

To export a part: right-click its component, then *Save as Mesh* (STL or 3MF).

**Ready-made plungers:** besides the 7 mm **Plunger** there are **"Plunger 7.25 mm brush"**, **"Plunger 10.5 mm brush"** and **"Plunger 6 mm brush"** (independent copies of the Plunger with their own bore parameters `bh_tool_d_725` / `bh_tool_d_105` / `bh_tool_d_6`; shown parked in a row 30 mm apart in front of the original), plus **"Pen plunger"** (10 mm) and **"Pen plunger 9.5 mm"**. All have the bottom grub screw and the width engraved on the collar (`fusion_plunger_labels.py`).

**A new tool:** set `bh_tool_d` to the handle diameter, export the **Plunger**, then print one plunger
plus one cartridge per tool.

### Scripts (`cad-scripts/`)
The Fusion scripts rebuild parts of the design from scratch. Run them inside Fusion (*Utilities → Scripts*)
with "Acrylic card painting fixture" open. Each one deletes and recreates its own components, so
hand-made edits to those components are lost.

| Script | Makes | Notes |
|---|---|---|
| `fusion_fixture_v2.py` | **current**: base plate, card module, paint module, hold-down frame (layout v2b). It also moves the clips and places the brush holder over jar 1, runs an interference check and prints the coordinates. | Layout parameters at the top (`PARAMS`), magnet positions further down. |
| `clip75.py` | bed clip as an STL, in Python (`pip install manifold3d trimesh numpy`) | `bed_stack`, `plate_t`, `squeeze`. The clip in Fusion is the same shape. |
| `step_extract.py` / `step_children.py` | pull named parts (and the individual carriage hardware) out of the Endorphin STEP file; run them from inside a `stock/` folder: `python3 ../step_children.py endorphin.step` | needs `pip install cadquery-ocp` and the STEP file from github.com/endorphin3d/endorphin (`CAD/endorphin.step`) |
| `fusion_holder_v3.py` | **current**: brush dock (v3), cartridge, plunger, reference brush and reference carriage, plus an interference check. | The "BACK" engraving sometimes fails on the first build; delete that one extrude and recreate it (cut 0.6 mm into the back face). |
| `fusion_palette.py` | **current**: Palette module + Palette frame (sticker palette). Checks the footprint against the jar module and runs an interference check. | `palette_sticker_template.py` makes `templates/palette_stickers_A4.pdf`. |
| `fusion_swap_single.py` | **current**: single-slot **tool swap** (Swap dock, Swap tool, Swap rail (1 slot)). Interference check against the carriage, slide-out/back-off check, then parks the set 240 mm to the right. | Run after `fusion_holder_v3.py` (needs the `bh_` parameters, the jar parameters and the reference carriage). Refuses to run if another document is active. |
| `fusion_plunger_labels.py` | **current**: adds the **bottom grub screw** to the brush plungers, makes **Pen plunger 9.5 mm** (copy of the Pen plunger), engraves the **width on top of every plunger's collar**, and exports all plunger STLs (#8–#8d, #10, #10b). | Run after `fusion_holder_v3.py` and the plunger copies. Safe to re-run (it replaces its own labels and the 9.5 mm copy). The Pen plunger itself was made by `old/fusion_pen_cartridge.py`. |
| `fusion_plunger_bottom_nut.py` | **current**: the **bottom clamp with captive nut** on all six plungers (replaces the self-tapping grub-screw hole). Picks M3 where the nut fits, otherwise M2.5, checks the walls and prints the set-screw length to use; exports all plunger STLs. | Run after `fusion_plunger_labels.py`. Safe to re-run. `SIDE_WALL` (0.4), `INNER_WALL` (1), `SCREW_Z` (5). |
| `fusion_plunger_tapped.py` | **current**: the **no-nut (tapped)** copies of all six plungers, parked 30 mm right of the nut versions; checks the hole and walls, prints the screw length; exports to `prints/plungers_tapped/`. | Run after `fusion_plunger_bottom_nut.py`. Safe to re-run. `PILOT` (2.5), `SCREW_Z` (5). |
| `fusion_pen_cartridge_direct_5mm.py` | **current**: **Pen cartridge 5 mm (direct)** (#16b): the same as `fusion_pen_cartridge_direct.py`, bore `pen_d_5 + pen_clear` (5.3 mm). Use M3 × 12 screws. | Run after `fusion_holder_v3.py`. Safe to re-run. |
| `fusion_pen_cartridge_direct.py` | **current**: **Pen cartridge 9.5 mm (direct)**: a copy of the Tool cartridge with the hex bore filled, a 9.5 mm pen bore on the brush axis, 3 M3 clearance holes and 3 captive-nut slots. Checks, interference check on the dock, STL export, then parks it 80 mm to the right. | Run after `fusion_holder_v3.py`. Safe to re-run. `SCREW_Z` (24/38/52), `NUT_R0` (6.2). Pen diameter: `pen_d_95`. |
| `fusion_spring_pen_native.py` | **current**: the **straight spring pen cartridge** (#17 frame, #18 carriage) built natively, driven by the `sp_*` user parameters; imports the reference hardware from `fusion/spring_pen_cartridge.step`. Runs point checks + an interference check (only crush ribs and screw threads may overlap), exports STEP of both parts to `fusion/native_check/`, parks the assembly 160 mm right. | Run after `fusion_holder_v3.py`. Safe to re-run (replaces *Spring pen cartridge (straight)*; parameters are updated to the script's values). |
| `spring_pen/spring_pen_cartridge.py` | reference (CadQuery, not a Fusion script): the **straight spring pen cartridge** (#17 frame, #18 carriage). Reads the brush cartridge, dock and carriage out of the Fusion STEP (`spring_pen/extract.py` writes them as `.brep`), builds the parts, runs the interference checks and exports STLs + STEP. | `pip install cadquery`, then `python3 extract.py "fusion/Acrylic card painting fixture.step"` and `python3 spring_pen_cartridge.py . out`. |
| `old/` | superseded scripts for the first (portrait) layout and the v2 dock | kept for reference only |

---

## 9. Design decisions and history

In order, so you can see why things are the way they are:

1. **First version:** one-piece watercolour fixture for an A6 card, with half-pan paint holders, water
   wells and a sponge.
2. **Printer for parts:** the Prusa CORE One+ (250 × 220 × 270 mm), so no part needed splitting. Since 22 Dec 2026 a second printer is optional: see 108.
3. **Paint:** switched to **acrylic**, so the half-pans became round paint wells.
4. **Card:** switched to **A5 portrait**, and the sponge was removed to make room. The fixture became
   the full 220 × 220 bed.
5. **Card hold-down:** recess plus a magnetic frame. This was chosen over tape or adhesive because cards
   are swapped often, and the frame also gives a clean white border.
6. **Holding the fixture to the bed:** clamp ears on the base plate, first with binder clips, then
   **printed C-clips** that grip ear + glass + aluminium bed. The clip opening was corrected as
   measurements came in. The final value is **bed 7.5 mm + ear 4.5 mm**.
7. **Modular:** split into base plate + card module + paint module, located by recesses and held by
   magnets, so either module can be swapped without losing calibration.
8. **Jars:** the printed paint wells and water wells were replaced by **4 Bonne Maman mini jars** in
   octagonal collars (Roland's choice of layout "C: jars only"). The collars were later raised from 6 mm to
   **20 mm**. Because the jar widens towards the top, the pockets and collar walls were tapered at the
   jar's angle (4.34°), so the jar still sits fully down.
9. **Brush holder:** a magnetic **quick-swap cartridge** system with a **gravity-floating plunger**,
   chosen for easy tool changes, constant gentle pressure and crash tolerance. It was then **refitted to
   the real stock Ender 5 carriage**, using geometry extracted from the open-source Endorphin CAD:
   mounted on the hotend bosses plus the fan-shroud holes, with reliefs for the wheel-bolt heads, and the
   brush on the old nozzle's X position.
10. **Dock v3 (after the first test fit, 27 Oct 2026):** Roland mounted the printed dock and sent photos.
    The bottom eccentric bolt (with a nut on the front) was much bigger than in the CAD, the belt clamps
    at the plate edges got in the way, and the hex standoffs could be used to locate the part. Changes:
    hex sockets over the standoffs (back now flat on the plate), an open lower-left notch through dock
    and cartridge, the dock narrowed to clear the belt clamps, the left fan-shroud screw dropped (3 screws
    now), the magnets and cones moved away from the notch, and **FRONT/BACK** engraved. The brush moved
    3 mm further forward as a result.
11. **Bigger holder magnets (27 Oct 2026):** the dock ↔ cartridge magnets changed from 10 × 3 mm to
    **12 × 3 mm** (Roland's choice). The 4 magnets and 2 cones were re-laid out at (1, 11), (15, 11),
    (15, 47), (−17, 36) and (8, 25), (−2, 51) mm (x from the brush axis, z from the plate bottom), keeping
    ≥ 0.9 mm walls to the notch, screw counterbores and edges. The dock and cartridge became 48 mm wide
    (24 mm each side), still > 6 mm clear of the right belt clamp.
12. **Layout v2 (28 Oct 2026):** Roland test-placed the printed fixture and turned it 90°, so the jars run
    along the **front** and the card is **landscape** behind them, to keep the printhead from hitting the
    paint area. The design followed: the card is still A5 but now landscape (210 × 148 mm). The base plate
    is **235 mm wide** (the bed's width) and the clips grip its left/right edges directly, so the ears
    are gone. The modules and frame have notches where the clip jaws sit. The wider front row fits
    **5 jars** instead of 4, and the frame's lift tab moved to the back.
13. **Layout v2b (28 Oct 2026):** at Roland's request, all four clips moved **beside the card** (Y 75 and
    195), so the paint module has no clip notches. To make the paint module as large as possible for
    future use, the frame's front border was narrowed to 5 mm (its front magnets moved to the sides) and
    the module grew to **229 × 47.5 mm**.
14. **Back clips moved forward (28 Oct 2026):** the back pair of clips (Y 195) hit the **bed heater**
    under the back of the bed, so they moved 50 mm forward to **Y 145**. The side frame magnets moved to
    Y 60.5 / 100 / 170 / 195 and the card-module magnets to Y 120 / 182, to stay clear of the new notches.
15. **Pen cartridge (29 Oct 2026):** Roland asked for an alternative cartridge that holds a **pen at a
    small angle**, with the original brush cartridge kept. Added **Pen cartridge** + **Pen plunger** (10 mm
    pen) as new components: same back plate, magnets, cones and bolt notch as the brush cartridge, so it
    snaps onto the same dock; the hex sleeve is tilted **15°** in the front/back plane (top away from the
    carriage), set 4 mm further from the plate so the pen and plunger clear the dock ledge, and joined to
    the plate by a rib that stays out of the bolt notch. The plunger uses the same hex, so either plunger
    fits either cartridge. Interference check clean; Fusion version v24.
16. **Pen at 30°, tilted sideways (29 Oct 2026):** Roland asked for **30°** and a **different axis**. The
    sleeve now tilts in the **X (gantry) plane**, parallel to the carriage plate (top leans right), on the
    same Y line as the brush, joined to the plate by a 14 mm rib along its length. The collar overlapped
    the plate's top-right corner by 1 mm, so a clearance channel (24 + 1 mm) is cut there along the axis,
    which also lets the plunger lift. The pen tip ends up about 17 mm left of the brush. Interference check
    clean.
17. **Spring-loaded pen cartridge (29 Oct 2026):** Roland asked for a third design: the same pen in a
    **smaller holder pushed down by a spring**. Added as separate components (the brush and tilted-pen
    tools stay): a cartridge with a short hex guide and a spine, a small hex **carrier** (14 mm hex instead
    of the 16 mm plunger, 44 mm long instead of 62, 20 mm collar instead of 24), a compression spring
    (OD ≤ 18, ID ≥ 13, ~25 mm free) and a screw-on **Spring cap**. The cap is a separate part so the carrier
    can be dropped in from the top. Kept the 30° sideways tilt from entry 16 (parameter `spr_tilt`, 0 =
    vertical). Interference check clean apart from the intended collar-on-guide contact.
18. **Spring pen v2: swing arm (29 Oct 2026):** Roland asked to move the pen a bit, use a **tiny spring**,
    and have the pen **pivot about a point on the holder** so the spring pushes it down like a car wheel.
    The sliding carrier/cap design (entry 17) was replaced (its STLs are in `prints/old_spring_pen_v1/`):
    the pen is now in a ring on a 25 mm arm that pivots on a printed spigot + M3 screw; a ballpoint-pen
    spring 8 mm from the pivot pushes it down onto a stop (motion ratio 0.32). "Move it a bit" was read
    as: put the pen tip under the brush position (x 0, y −28.5) instead of 16 mm left and 8.5 mm forward.
    Both parts print flat on their backs without supports. Interference check clean (at rest and lifted).
19. **Plungers for two more brushes (31 Oct 2026):** Roland measured brush handles of **7.25 mm** and
    **10.5 mm**. Added two copies of the original Plunger (same hex, collar, length and M3 clamp), with bores
    7.25 + 0.3 and 10.5 + 0.3 mm. On the 10.5 mm one the nut slot moved 1.75 mm outwards (1.65 mm wall to
    the bore, 2.15 mm to the outside). Exported as `08b_…` and `08c_…`. The 7 mm Plunger is unchanged.
20. **Sticker palette (31 Oct 2026):** Roland found the jars a bad idea and asked for a drop-in, stick-on,
    throw-away alternative with dedicated colour places and somewhere to discard paint. Added the Palette
    module (same footprint and magnets as the jar module), a magnetic Palette frame with 6 cells, a wipe bar
    and a discard lane, and a printable A4 sticker template (4 per sheet). The jar module is kept.
21. **6 mm brush plunger (1 Nov 2026):** one more copy of the Plunger with a 6 + 0.3 mm bore (`08d_…`).
22. **Card centre marker (1 Nov 2026):** Roland wanted to see clearly where the middle of the card is, to put paint there, with **no printed material in the middle**. Added a ring that sits on the hold-down frame with 4 arms pointing at the centre and a 40 mm clear circle. Interference check clean.
23. **Card line marker v3 (1 Nov 2026):** Roland wanted the centre lines visible with nothing printed on them. The arms were replaced by pairs of sight jaws with a 3 mm open slot on each line: fold line X 117.5 plus the middle of each half (X 65, X 170) with 40 mm jaws from front and back, and the long centre line Y 132.9 with short 8 mm jaws. One piece, interference check clean.
24. **Card line marker v4 (1 Nov 2026):** the v3 marker looked odd and sat on the frame. Remade as one flat 2 mm plate (flat bottom, no tabs) that lies on the card inside the card pocket; same jaws and lines. Verified in Fusion: one body, only two horizontal faces (flat bottom), no material on any marked line inside the border, jaws on both sides of every line, no interference with the card module.
25. **Card line guide v5 (1 Nov 2026):** Roland wants to put the marker into the A5 holder, draw the line, and take it out again. Remade as a drop-in drawing guide that fits the card pocket, with a full-length 1.2 mm slot on the long centre line (Y 132.9) and slots on X 65 / 117.5 / 170. Verified: one flat piece, slot open along the whole line, fits the pocket with 0.3 mm clearance, no interference with the card module. Shown 50 mm above the holder in the model so it no longer overlaps the hold-down frame.
26. **Card line guide v6 (1 Nov 2026):** the centre line opening is now a **30 mm wide band**, and the outline is 1 mm smaller in X and Y (209.6 × 147.6 mm) so it surely fits the pocket. Verified: one flat piece, band open over its full length and width, no interference.
27. **Card line guide v7 (2 Nov 2026):** it now fits **inside the hold-down frame's opening** (200 × 138 mm, 1 mm clearance all round), so it can be used with the frame on. Interference check with the card module and hold-down frame clean.
28. **Tool swap, single slot (2 Nov 2026):** after a fork holder that was too finicky, the swap uses a **T-hook on the front of the tool** sliding sideways into a **C-channel rail on the front top extrusion**; moving the head back pulls the 2-magnet dock off. Extrusion position taken from the Endorphin Ender 5 CAD. Built in Fusion as Swap dock / Swap tool / Swap rail (1 slot); interference and slide checks clean. 5-slot rail (48 mm pitch, ~214 of 220 mm X travel) to follow once this is tested.
29. **Pen plunger: second clamp screw (2 Nov 2026):** Roland wanted the pen held really tight, so the pen plunger (#10) got a second screw at the bottom: an M3 × 4 grub screw self-tapped into the front hex corner, 5 mm above the end, in a 1 mm spot face so nothing sticks out of the hex. Interference check still clean. Constants `BOTTOM_SCREW_Z`, `SPOT_DEPTH`, `BOTTOM_PILOT` at the top of `fusion_pen_cartridge.py`.
30. **Plungers tidied up (2 Nov 2026):** a **9.5 mm pen plunger** (#10b); the **bottom grub screw on every plunger**; the **width engraved on top of each collar** (7, 7.25, 10.5, 6, 10, 9.5). The **tilted pen cartridge and the swing-arm spring pen were removed** from the design (Roland: "remove the two weird angles pen ones"); pens now go straight in the normal cartridge. Old files in `prints/old_angled_pen/` and `cad-scripts/old/`. Interference check of the whole model clean.
31. **Bottom screw with captive nut (2 Nov 2026):** Roland wanted the bottom screw to work like the collar one. Each plunger now has a nut slot open from the bottom end and a clearance hole through the front hex corner, 5 mm above the end. An M3 nut fits next to the 6/7/7.25 mm bores; the 9.5/10/10.5 mm ones use **M2.5** (an M3 nut would break out of the hex). The 1 mm spot face was dropped so there is 1.8–2.5 mm of plastic behind each nut; the thinnest wall is 0.4 mm beside the M2.5 nut slots. Set-screw lengths are chosen so the screw end stays inside the hex. Interference check clean.
32. **No-nut alternative (2 Nov 2026):** Roland asked for a no-nut version too and picked "screw tapped straight into" the plastic. Six copies "… (tapped)" with a 2.5 mm pilot hole in the front hex corner instead of the nut slot; STLs in `prints/plungers_tapped/`. Nut versions kept. Interference check clean.
33. **Direct 9.5 mm pen cartridge (3 Nov 2026):** Roland asked for a cartridge that attaches to the brush dock with the magnets and holds a 9.5 mm pen directly, with the tool in the same place and several M3 screws. Built from a copy of the Tool cartridge so the dock interface is identical; pen on the brush axis; 3 × M3 screws with captive nuts (3.7 mm of plastic behind each nut). The first try overlapped the dock by 1.4 mm³ (the fill closed the end of a cone socket behind the plate); fixed by limiting the fill to 10 mm radius. Interference check on the dock clean.
34. **Straight spring pen cartridge (10 Nov 2026):** Roland wanted a pen held straight with no play except upwards, using his two 5.5 × 17.5 mm springs and locally available screws (sent a reference picture of a pen holder with a carriage on two spring-loaded guides). Frame on the brush-cartridge back plate + a carriage on 2 × M3 guide screws, 2 springs, 4 mm lift with hard stops, pen clamped by 2 × M3 with captive nuts. Fusion wasn't connected when building, so it was made in CadQuery and imported into Fusion afterwards.
35. **Spring pen cartridge v2 (10 Nov 2026):** Roland: "keep it m3. Right now the design doesnt make sense, make sure everything fits and does work". Review found the springs couldn't sensibly be fitted, the carriage ran on threads, a 0.9 mm wall, and a wrong print note. v2: springs stand in 8 mm pockets in the carriage and go in with it from the front; guide screws M3 × 50 from below with nuts on top of the bridge; guides moved to x ±12.5; lift 6 mm; all hardware modelled and checked for clashes at rest and lifted.
36. **Spring pen cartridge v3 (10 Nov 2026):** Roland: "the spring pen frame is super weird and feels like it's two things barely attached to each other. why not model the thing I sent before?" Re-modelled on his reference picture: thick back plate (cartridge plate + 4.5 mm spine) with two top arms, a bottom shelf and gussets; T-shaped carriage. Found and fixed the real cause of the "barely attached" look: the cone clearance cut a 2 mm gap between plate and frame (a bounding-box cylinder that also caught the dock's bottom ledge). Added a check that the joint is solid (99 %). All hardware clash checks clean at rest and lifted, in CadQuery and Fusion.
37. **Spring pen cartridge v4 (10 Nov 2026):** Roland: "Why not have the back be a bit thicker so at least the whole back connects and is solid to any pressure from the pen?" The spine now covers the whole plate (48 × 54) and the bolt-notch corner is filled flush, with a round pocket around the wheel's eccentric nut (3 mm clearance, measured from the Ender carriage model). Back is 8.5 mm solid everywhere (7 mm at the pocket). Frame now lies flat to print, no supports. All checks clean in CadQuery and Fusion.
38. **Guide screw heads recessed (10 Nov 2026):** Roland asked to embed the screw heads so they can't touch the paper. 6.2 mm counterbores under the shelf, heads 0.3 mm inside, 2.7 mm of shelf left above them. Nothing on the cartridge sticks out below z 4 except the pen.
39. **Wheel-nut pocket deeper (10 Nov 2026):** Roland: "make the hole you spared for the bolt a bit deeper". Pocket 1.5 → 4 mm deep: 5.5 mm room in front of the nut (was 3), back still 4.45 mm thick there.
40. **Spring pen cartridge v6: M3.5 (11 Nov 2026):** Roland: "redesign it to be m3.5 now". All screws M3.5 (guide 45–50 mm, clamp 8 mm) with M3.5 nuts: guide holes 3.9 (frame) / 3.7 (carriage), counterbores 6.6, nut pockets 6.3 AF and 3 mm deep (nut sunk), carriage nut slots 6.3 × 3.0. Shelf 6 → 7 mm so 3.2 mm stays above the recessed heads; everything above moved up 1 mm. All checks clean.
41. **Pen clamp back to M3 (11 Nov 2026):** Roland: "for the pen clamping keep using m3, just the guide screws m3.5". Carriage clamp holes 3.4 mm and M3 nut slots (5.8 × 2.6); 2.7 mm of plastic in front of the nuts. Frame unchanged. All checks clean.
42. **Low-friction guide holes, M3 guides (12 Nov 2026):** first print, assembled with ordinary M3 screws as guides: lots of friction and noise when the pen goes up. Carriage holes now touch the screw only over 2 × 5 mm (3.3 mm) with 4.2 mm relief in between; guide hardware back to M3 (frame holes 3.4, counterbores 6.2, nut pockets 2.6 deep). README tips: don't overtighten the guide nuts, drill 3.3, dry PTFE / silicone grease.
43. **Spring pen v10: steel pins + linear bearings (12 Nov 2026):** the first print with M3 screws as guides had lots of friction and noise. Roland ordered 3 × 50 mm stainless pins and LM3UU bearings (both next-day on Amazon) and can't cut rods. Frame: blind 5 mm pin holes in a 6 mm shelf (push-out holes), 3.1 mm holes in the arms, pins flush with the arm top. Carriage: 2 × LM3UU per side pressed in from below with crush ribs, 1 mm spring floor, 30 mm tall. No guide screws or nuts. All checks clean.
44. **One bearing per pin (12 Nov 2026):** Roland: "i want one bearing per pin". Carriage keeps the same heights; one LM3UU per side in the top seat (ribs only there), plain 7.4 mm bore below. Frame unchanged. All checks clean.
45. **Pins held by screws (12 Nov 2026):** Roland: "Make that I attach the bearing pins with screws as well so I can easily re-use them". Pin holes slip fit; each pin held by an M3 washer under an M3 × 6 screw 4 mm outboard of it on top of the arm (self-tapping 2.5 mm hole). Arms 6 → 7 mm and pins 1 mm higher (z 6–56) so they stay flush. Carriage unchanged. All checks clean.
46. **Spring pen rebuilt natively in Fusion (12 Nov 2026):** Roland: "make a new design for the sprint cartridge in the same fusion document" → chose to rebuild the current one natively. Same design (v12), now real Fusion features with a timeline and `sp_*` user parameters instead of an imported STEP (`cad-scripts/fusion_spring_pen_native.py`). Compared with the CadQuery v12: carriage identical, frame within 0.05 mm (and now exactly on the real cartridge plate). Tested by changing rib interference, travel, spring length and seat diameter: rebuilds cleanly. Interference check: only the intended overlaps.
47. **Spring pen v13: no crush ribs, bearings held by screws (12 Nov 2026):** Roland: "Do NOT have ribs, just put it together with screws". Bearing pockets are a plain 7.1 mm slip fit, open at the bottom; each LM3UU sits 3.2 mm up and is held against the shoulder by an M3 × 6 socket-head screw beside it whose head overlaps 0.6 mm of the bearing end (6 mm counterbore). The plastic between bearing and spring is now 8.8 mm, so every other height (springs, arms, pins, stop bumps) is unchanged; frame unchanged. Built in Fusion (new parameters `sp_head_recess`, `sp_bs_cb`, `sp_bs_pilot`, `sp_bs_pilot_depth`; the rib parameters are gone) and in CadQuery (identical). All checks clean. Old ribbed carriage in `prints/old_spring_pen_v12/`.
48. **Spring pen v14: pins and bearings clamped like the pen (12 Nov 2026):** Roland: "I want to tie down the rods in the same way we tie down the pen - with two embedded bolts at the top and bottom. I want to tie down the bearings in the same way - with the embedded bolts". Each pin: M3 × 8 + captive nut in the shelf (z 6) and in the arm (z 53); each bearing: M3 × 10 + captive nut from the carriage front (z 25); all nuts slide in from the outside. To fit a nut across them, shelf and arms are now 8 mm (shelf z 2–10, 2 mm below the back plate; arms z 49–57); pins z 4.5–54.5. Carriage is a full 36 × 17 block (the wings now reach the front), bearing z 20–30 in a plain 7.1 pocket, pen clamps moved to z 14 / 36 to make room. Washer screws, bearing screw heads and all self-tapping holes are gone. CadQuery and Fusion identical; all checks clean, Fusion interference check shows zero overlaps. Old files in `prints/old_spring_pen_v13/`, `fusion/old/spring_pen_v13/`, `cad-scripts/old/fusion_spring_pen_native_v13.py`.
49. **Spring pen v15, after printing v14 (13 Nov 2026):** Roland's problems: the bottom of the frame needed support from the build plate (the 8 mm shelf stuck out 2 mm below the back plate), the top needed supports, the bearing was too snug, and the pin wouldn't slide into the carriage because the print was messed up where the bearing should end. Fixes: shelf z 4–12 and arms z 50–58, flush with the bottom and top of the back plate, by making the carriage 1 mm shorter (bearing 1 mm lower relative to it) and moving everything up 2 mm. The frame now prints on its back with no supports at all; an overhang check of the model shows only bridges (5.8 mm nut slots, 12 mm magnet pockets, 19 mm bolt pocket) and round holes (standing up, the arm undersides would still need supports, so don't print it that way). Bearing pocket 7.1 → 7.25. The flat ring above each bearing (a 1.75 mm wide overhang that sagged into the pin hole) is now a 45° cone from the pocket down to a 4 mm pin hole (was 3.6), starting exactly at the bearing top so the bearing still stops at the same height. All checks clean. Old files in `prints/old_spring_pen_v14/`, `fusion/old/spring_pen_v14/`. Fusion updated to v15 the same evening (document v58): identical to the CadQuery model, no interferences.
50. **Bearing pocket 7.5 (14 Nov 2026):** Roland: "bearing still too snug" (with 7.25). Pocket now 7.5 mm (`sp_bear_pocket`); the clamp screw takes up the play. 1.1 mm of plastic left between pocket and bearing nut slot; cone now 1.75 mm high, still inside the 2 mm floor. Only the carriage (#18) changes. Fusion updated and saved, identical to CadQuery; all checks clean.
51. **Spring pen v16: bigger nut slots (14 Nov 2026):** Roland: "the slots for the nuts tend to be too low, can you make that bigger?" All 8 nut slots (frame and carriage) 5.8 × 2.6 → **6.2 × 3.0** mm (`sp_nut_w`, `sp_nut_t`), i.e. 0.7 / 0.6 mm play round an M3 nut. Plastic above / below the slots in the shelf, arms and carriage ends now 0.9 mm (was 1.1). Both parts change. Fusion updated and saved (still shows v58, see the note at the top), same volumes as CadQuery; all checks clean, no interferences. Old STLs in `prints/old_spring_pen_v15/`.
52. **Nut slot height back to 5.8 (14 Nov 2026):** Roland: "now the nut is too tall, go back to the 5.8. Thickness is correct". Slots now **5.8 tall × 3.0 thick** (`sp_nut_w` 5.8, `sp_nut_t` 3.0); 1.1 mm of plastic above / below them again. Both parts change. Fusion updated and saved, same volumes as CadQuery; all checks clean, no interferences. The 6.2 mm versions are in `prints/old_spring_pen_v16_slot6.2/`.
53. **11 mm pen carriage (15 Nov 2026):** Roland: "in the spring pen cartridge also add a spring pen carriage which has a diameter of 11mm". New #18b `18b_spring_pen_carriage_11mm.stl`: same as #18 but pen bore 11.3 and pen nut slots 6.95 mm from the axis; fits the same frame and hardware. In Fusion as a second component *Spring pen carriage 11 mm* in the same assembly (parameter `pen_d_11`), built by the same script; identical to CadQuery (`spring_pen_cartridge.py . out 11`). All checks clean, no interferences with it mounted.
54. **11 mm set with its own frame (15 Nov 2026):** Roland: "take that idea and design a new frame around it which also keeps the pen and holder a bit further from the back wall to prevent friction" and "make sure that the place the pen ends up at is still the same". New frame #17b + carriage #18b (replaces the 18b from entry 53, which is in `prints/old_spring_pen_v17/`). Pen axis unchanged (x 0, y −28.5 = brush axis). Instead of moving the pen, the back wall moves: a 2.5 mm deep recess in the spine behind the carriage (x ±19, from the shelf top to the arm underside), so the carriage runs 2.15 mm from it (was 1 mm) with a closed 1.2 mm wall behind the 11.3 mm bore (no more slit); arms, shelf and gussets still sit on the full 8.5 mm back. Shelf pen hole 13, arms start 7 mm from the axis (1 / 1.5 mm round the pen). Checked in CadQuery (`spring_pen_cartridge.py . out 11`, all checks clean, also with the carriage pushed 2 mm back) and Fusion (second assembly, identical to CadQuery, no interferences). Both parts print without supports. 9.5 mm set unchanged.
55. **11 mm set: pen hole 2 mm back (18 Nov 2026):** Roland: "move the hole in the cariage 2mm towards the back - leave the carriage alone. do this ONLY for the 11mm combination". In #18b the pen bore and its 2 clamp holes / nut slots moved 2 mm towards the back (pen axis y −26.5); the carriage outline, pins, bearings and everything else are unchanged (checked: the only differences from v18 are the bore and the two nut slots). Consequences: the pen tip is now 2 mm closer to the carriage plate than the brush (2 mm Y offset for this tool); the bore opens 0.8 mm through the carriage back (5.8 mm slit); pen clamp screws M3 × 10 instead of × 8. Frame #17b follows so the pen doesn't touch it: shelf pen hole 2 mm back, and a 13 mm wide, 2.5 mm deep channel in the back wall above the arms (pen 1.5 mm from the back wall). CadQuery and Fusion identical, all checks clean, no interferences. 9.5 mm set unchanged. Old 11 mm files in `prints/old_spring_pen_v18/`.
56. **10.25 mm carriage with 4 bearings (18 Nov 2026):** Roland: "make a copy and new version of the spring pen carriage but this time insert TWO bearing holders per side/slider. So there are 4 in total to give the pen extra stability" — for the 11 mm set, "but make the 11mm a 10.25mm set". New #18c (the 11 mm #18b stays). Same outline / pen position as #18b, fits frame #17b. To fit 2 × 10 mm bearings per side in the 29 mm carriage without changing the frame: bearings stacked from the carriage bottom (z 12–32), straight 7.5 mm bore through the whole carriage (no cone or floor), each bearing clamped by its own M3 × 10 + nut (z 17 / 27); the springs stand on 2 M3 washers on top of each stack (0.5 mm preload, same spring heights as before); pen nuts now drop in from below / above. The bore also cuts 0.45 mm off the inner edge of the inner stop bumps. CadQuery (`spring_pen_cartridge.py . out 10.25`) and Fusion (third assembly) identical; all checks clean, no interferences with all 4 bearings, 4 washers and 8 screws modelled. Extra hardware per carriage: 2 more LM3UU, 4 M3 washers, 2 more M3 × 10 + nuts.
57. **Pen size engraved on the spring pen parts (18 Nov 2026):** Roland: "make sure these components also have their hole size engraved in them". Like the plungers: bold text, 0.6 mm deep. Carriages: pen size on the front face between the pen clamp screws, 5 mm high: #18 "9.5", #18b "11", #18c "10.25". Frames: set size on the front of the shelf between the pin clamp screws, 4 mm high: #17 "9.5", #17b "11" (#17b is also the frame for the 10.25 mm carriage). Checked: every label is cut fully into solid plastic and stays ≥ 0.8 mm away from the clamp holes, nut slots and pen hole; reads correctly from the front. Print files use DejaVu Sans Bold (CadQuery), Fusion uses Arial Bold (as on the plungers); otherwise unchanged, all checks clean, no interferences. Unlabelled versions in `prints/old_spring_pen_v20_no_labels/`.
58. **Labels show the actual hole diameter (18 Nov 2026):** Roland: "put in the actual hole diameter instead". Carriages now say their pen hole: #18 "9.8", #18b "11.3", #18c "10.55"; frames their shelf pen hole: #17 "12", #17b "13". Same size, place and depth as entry 57; all checks clean (labels in solid plastic, clear of holes and slots). Print files updated. Fusion wasn't reachable that evening; updated the next morning with entry 59.
59. **4-bearing carriage with an exactly 10 mm pen hole (19 Nov 2026):** Roland: "Try it again, now at exactly 10mm hole". #18c remade with a 10.0 mm pen hole (was 10.55), engraved "10"; file `18c_spring_pen_carriage_10mm_hole_4_bearings.stl` (the 10.55 one is in `prints/old_spring_pen_v21/`). Pen nut slots follow the hole (6.3 mm from the axis, 1.3 mm of plastic); pen clamp screws M3 × 10; the hole now opens only 0.15 mm through the back (2.4 mm slit). Everything else unchanged; fits frame #17b. In Fusion the 10.25 mm assembly is replaced by *Spring pen cartridge 10 mm hole, 4 bearings (straight)* (parameter `sp_pen_hole_18c`), and all three sets now carry the hole-diameter labels of entry 58. CadQuery and Fusion identical apart from the lettering font; all checks clean, no interferences.
60. **Back to 2 bearings, 10 mm hole (19 Nov 2026):** Roland: "the 4 bearing version creates too much friction - probably because it's hard to align the bearings perfectly. go back to two bearings - any other way to reduce friction and wobbling? longer bearings available?" New #18d = #18b layout (one LM3UU per pin) with the exactly 10.0 mm pen hole and the "10" label; all checks clean. Why 4 bearings bind: 2 pins × 2 bearings = 4 tight guides that must all be perfectly in line with each other and with the pins in the frame; any print error twists the carriage. Tips that go with #18d: (1) fit the carriage on the pins first and tighten the pin clamp screws in the frame only then, with the carriage moved up and down a few times, so the pins line up with the bearings rather than the other way round; (2) bearing clamp screws only snug (they can squeeze the thin shell); (3) a drop of light oil on the pins. Longer bearings exist: **LM3LUU** (3 × 7 × 19 mm, one part instead of two stacked LM3UU, so no alignment problem), but no UK Amazon / quick-delivery listing found, only Chinese suppliers. The 4-bearing #18c files are in `prints/old_spring_pen_v22_4_bearings/`.
61. **Front tool station for the spring pen (23 Nov 2026):** Roland: "next up I want to work on the tool swapping again. come up with a new design for the spring pen cartridge which is toolswappable on the side of the ender 5", then "I want the tools to be at the front of the printer, so furthest from home. Design in a new component this station with pockets and a tool which can go in". New swap frame #19 (the 10 mm set's frame on the swap back plate for Swap dock #13, dovetail hook on the outside of each arm, arm nuts now from the inside) with carriage #18d, and front station #20 (two pockets per tool: window, 10 mm slide under dovetail lips, end stop; on the front top extrusion with 2 × M5). Swap = forward 12, right 10, back 12; pick-up the reverse. All parking / release / slide / pass-by checks clean in CadQuery; Fusion assembly identical, interference clean. Also rebuilt the third Fusion set as the 10 mm two-bearing #18d (pending since 19 Nov).
62. **Swap station: one hook, more room (24 Nov 2026):** Roland: "reconsider the design. it works, but it is difficult to fit it in (takes pressure to fit it) so it is hard to put it in and get it out. I rather have a larger surface and more space to put things in". First tried an open fence station with bolt-on flat hook plates (1.5 mm play, 18 mm slide); Roland then said "rather have one hole/holder instead of two - the dove tail design is not super bad but just needs more space". Final: frame #19c with a bridge across the arm fronts and ONE central 18 mm dovetail hook (access holes for the arm pin-clamp screws, arm nuts from the outside again) and station #20c with one pocket, 1.5 mm play everywhere, a 21 × 19 mm window with a 2 mm lead-in chamfer and a 22 mm slide. Swap = forward 13, right 22, back 13. All checks clean in CadQuery; built in Fusion (v67, identical, interference clean). First print sliced with PrusaSlicer's stock Core One HF0.4 / 0.25mm SPEED / Prusament PLA profiles and sent via Prusa Connect (`prints/Spring pen swap 1 hook frame + station_0.4n_0.25mm_PLA_COREONE.bgcode`, ~1 h, 37 g). The fence version stays in the Fusion script as unbuilt code; #19/#20 stay as the first version.
63. **Swap frame on the standard back plate (24 Nov 2026):** Roland: "make sure the swap frame is compatible with the existing backplate - so magnets and holes at the same place! I will not fill all magnets though". #19c now starts from the brush cartridge's back plate like #17b (4 magnet pockets, 2 cone sockets, bolt notch) instead of the 24 mm swap plate, so it docks on the normal dock v3; fewer magnets make it easy to pull off. The plate region is identical to the #17b frame in Fusion (sliced volumes equal) and the CadQuery plate is identical to the #17b print. All swap checks re-run with dock v3 on the head: clean. Fusion v68. New print file `prints/Spring pen swap frame 1 hook std back plate_0.4n_0.25mm_PLA_COREONE.bgcode` (frame only, ~40 min, 19 g; the station #20c is unchanged).
64. **Tool station row (25 Nov 2026):** Roland: "tool changer looks good - now make a new one with room for as many tools as you can fit on one row for the ender 5. Make sure we have a tool changer port for one pen, and for one with many pens. Also have a small added thing so it is stable in the slow for the beam we put it on", then "it needs to be one row of multiple pen swap stations which all use the same pen swap frame - so all the same width". Row #22 with 3 identical ports (X 47 / 121 / 195, the most that fit in 220 mm with 74 mm per port) and a one-port #20d, both with a tongue for the extrusion's top slot, 2 mm more wall round the dovetail cavity and a flat back for printing. All checks clean with a tool in every port; built in Fusion (v69, identical, interference clean).
65. **4-port tool station (25 Nov 2026):** Roland: "also make a version for 4 tool stations". Four don't fit with all ports sliding the same way (3 × 74 + 22 = 244 mm > 220), so #22b alternates the slide direction (→ ← → ←): pairs sit 50 mm apart with their windows outside, the middle gap is 72 mm, 2 mm between parked tools. Ports X 24 / 74 / 146 / 196, windows 2 / 96 / 124 / 218. All checks clean with a tool in every port; built in Fusion (v70, identical apart from the label font, interference clean).
66. **Two hooks, tighter (26 Nov 2026):** Roland: "The design is really good, but the toolhead starts sagging down after connecting. Also add a dovetail on the bottom of the holders, and an extension on the bottom of the pen swap frame. The connection is too loose at the moment, make that a bit tighter again." Frame #19d gets a second dovetail hook on a bridge across the shelf that extends 4.5 mm below the frame (45° wedge; head kept below the carriage so it still slides in from the front; access holes for the shelf pin-clamp screws; label moved to the lower hook). Stations #20d / #22 / #22b v3 get a matching lower pocket (same window / slide) and 1.0 mm play (windows 1.5). All checks clean in CadQuery; built in Fusion as *Spring pen swap tool, 2 hooks* (parked 640 mm right) and the rebuilt *Tool stations* assembly with #19d in every port: all point checks pass, interference clean, identical to CadQuery apart from the label font. Saved as **v72**.
67. **Bolts for the stations (25 Nov 2026):** Roland: "I have these screws: BaiMoure M5 Nut and Bolt Sets, 304 Stainless Steel 20mm Hex Socket. Make sure they perfectly fit in the T-slot by making the bottom higher". Stations v4 (#20d / #22 / #22b): base 14.5 mm thick so an M5 × 20 ends 5.5 mm below the extrusion top, through a hex nut in the slot channel and clear of the slot bottom. Bolts and nuts modelled and checked; rebuilt in Fusion (identical to CadQuery apart from the label font, interference clean), saved as **v73**.
68. **Seats + wider 4-port (27 Nov 2026):** Roland: "the spring pen swap frame now hangs too loose in the swap station. The margin is too large, but it also feels like sometimes the tool does not slide in well at the same time. But the tools are now influenced by the magnets next to them, so the tool swap station for 4 can be 1.5cm longer with this space opening up between parked tools. Right now when tool 1 is parked tool 2 will slightly move a bit because of the magnets of tool 1 and the tool head, and the loose fitting". Stations v5: slide path + drop-in seat per pocket (tool held to ±0.25 mm, can't creep); 4-port #22c with 9.5 mm between paired tools, 262 mm in two halves, needs X −5.5 … 225.5. Tools and dock unchanged. Rebuilt in Fusion (identical to CadQuery apart from the label font, interference clean, 4-port split into two bodies), saved as **v74**.
69. **Shelf pen hole (27 Nov 2026):** Roland: "the bottom of the spring pen frame has a hole, but the diameter is too small and the hole is not well aligned with the carriage. fix that". In the CAD the shelf hole (13 mm) and the carriage bore (10 mm) were exactly concentric (both at y −26.5), so the cause is the print: the frame prints on its back, which makes the shelf hole horizontal, and its top (the front, −y) sags in as an unsupported 13 mm arch, so the opening comes out smaller and shifted backwards. Frame **#19e**: the hole is now **15 mm** with a **45° teardrop roof** towards the front (flat-topped 1 mm past the circle), so it prints without sagging and leaves at least 2.5 mm around the pen; label "15". Overhang area down slightly (1196 vs 1243 mm²), all CadQuery checks clean. Fusion: *Spring pen swap tool, 2 hooks* rebuilt (new check "shelf pen hole 15 mm + teardrop, centred on the carriage bore" passes, interference clean, hole identical to CadQuery) and the tool stations rebuilt with the new frame. Saved as **v75**. Only the frame needs reprinting; carriage, stations and dock unchanged. Section: `images/shelf_hole_section.png`.
70. **Tool positions documented (28 Nov 2026):** Roland: "make sure positions of the tools are documented in the folder". New `TOOL_POSITIONS.md` (and the same as data in `data/tool_positions.json`): port X, slide direction, window X, dock / slow / clear Y, bed Z, station extent, bolt X and how to line each station up, for #20d, #22, #22c and the old #22b, plus where the pen sits on a swap tool and which file says which pen is in which port. `gcode/toolchanger.py` (presets incl. #22c "4w") points to it.
71. **Positions re-checked, 4 ports v6 (28 Nov 2026):** Roland: "explain better where are you sure? Check again how far to move, and where the entrances are, and create a new setting for 4 ports v6 where you reconsider the positions". Re-derived from the CAD: slide 22 mm, entrance = port X ∓ 22 (21 × 19 mm window, ±3.5 mm capture with the lead-in), Y 0 puts the hooks 10 mm into the station, Y 13 is 3 mm clear of it, Y ≥ 42.5 passes the parked tools (46 used). Not certain and to check on the printer: where the station sits along X, each port's X to ±0.25 mm (seat play; print shrinkage alone can move the outer ports ~0.5 mm, so calibrate each port), Y 0 to ±0.3 mm (slide path play; the 60.5 mm carriage-to-extrusion distance is from the model), the X travel. `TOOL_POSITIONS.md` rewritten with a "how sure" section and a per-port calibration. New station **#22d** (4 ports v6, all inside X 0…220) and Tools tab preset "4v6".
72. **v5 slides further in (28 Nov 2026):** Roland: "take 4 ports v5 and make it slide a bit further in". New Tools tab preset "4w+" for #22c: slide 22.5 instead of 22 with the entrances unchanged, so every tool ends 0.5 mm deeper (ports X 17 / 73.5 / 146.5 / 203). Applied to `data/toolchanger.json` (pens, Y 70 and the other settings kept). No new print. The pocket end is 0.25 mm past the nominal port, so if a hook now presses on it, take 0.2 mm off that port's X.
73. **2 mm more (28 Nov 2026):** Roland: "make it slide 2mm more". Preset "4w+" and the active setting: slide 24.5 (entrances unchanged), ports X 19 / 71.5 / 148.5 / 201, i.e. 2.5 mm past the CAD port positions. Only right if the tools were really stopping ~2 mm short on the printer; otherwise the hooks press on the pocket ends (see `TOOL_POSITIONS.md`).
74. **3.5 mm (28 Nov 2026):** Roland: "now make it 3.5mm". Preset "4w+" and the active setting: slide 25.5 (entrances unchanged), ports X 20 / 70.5 / 149.5 / 200, 3.5 mm past the CAD port positions.
75. **4 mm (28 Nov 2026):** Roland: "now make it 4mm". Preset "4w+" and the active setting: slide 26 (entrances unchanged), ports X 20.5 / 70 / 150 / 199.5, 4 mm past the CAD port positions.
76. **Go to entrance (28 Nov 2026):** Roland: "in the paint rig tool also allow a "go to entrance" for the toolhead where you simply go to the entrance and wait there". Tools tab: a *Go to entrance* button per port (`toolchanger.entrance()`), stops just in front of the window and waits. Every tool move now starts with `M211 S1` unless it goes outside X 0…220 (then `M211 S0`), so the soft endstops are always right again after waiting at an outside entrance. Also on 28 Nov: Fusion v75 cut views of #22c as printed (`images/fusion_22c_side.png`, `fusion_22c_side_hooks.png`, `fusion_22c_top.png`); the printed STLs match the model to 0.01 mm.
77. **Brush dock without ledge (3 Dec 2026):** Roland: "the brush dock currently has a ledge. I do NOT want to have that ledge. remove it, and send the new design to my 3D printer". New #06b: dock v3 minus the ledge (430 mm³ cut from in front of the face below z 4; nothing else changed), printed lying on its back on the Core One (PLA, 0.2 mm, ~57 min, 16 g). Fusion: the *Hanging ledge* extrude in the *Brush dock* component is suppressed (no other feature depended on it; the timeline has no new errors), so the master design matches the print (compared: identical to within 0.03 mm). Saved as **v76**, `.f3d` and `.step` re-exported.
78. **Long-pin swap pen, experimental (4 Dec 2026):** Roland: "the pen has too much play - it will go left and right because there is only one linear bearing on each side. If we have two on each side with space in between I expect less wobble. I also got longer pins, these are 70mm … Make sure that the pen keeps being at the same height in terms of tip, but we can have a higher toolhead … I currently only bolt down the pen and linear bearings, not the actual things we slide on - that size is good! … the pen swap frame is great and fits well on the carriage, but it is a bit wide and could maybe be smaller". New tool in addition to the others: frame **#19f**, carriage **#18f** (`spring_pen_cartridge.py . out swap long`). Two LM3UU per pin 12 mm apart (bearing support 32 mm long instead of 10), pins 3 × 70, carriage bottom and pen clamps unchanged (same pen tip height), arms / springs 13 mm higher, tool top at z 78.5 (was 62). Pin holes unchanged (3.15 / 3.2). The upper hook has to stay at z 50–58 for the stations but now sits in front of the carriage (first version: a separate bolted hook plate #19g, see #79). Width kept at 48 mm: the back plate must match the dock (magnets, cones) and the frame is only 2 mm wider than the carriage each side. All 63 tool checks pass (nothing in front of the stations except the hook), and the full station checks pass with this tool in all ports of the 4-port v5 (#22c) and v6 (#22d). STEP `fusion/spring_pen_swap_tool_long_pins.step`.
79. **Long-pin frame in one piece (4 Dec 2026):** Roland, on the bolted hook plate: "This looks ugly - make it printable in one piece. You do not need the sides here, we can remove this so we can slide the side in when putting it together". #19f is now one piece: the upper hook sits on a front plate from the lower bridge up to the arms (prints on its back as a bridge between the two; 1.5 mm in front of the carriage for any sag, 1 mm behind the stations' face; slot for the pen clamp screw heads, narrower below z 48.5 so the bearing screw heads pass beside it). The side gussets are gone and the back-wall recess runs across the whole width, so the carriage (bearings and nuts in, springs on top) slides in from either side; the 6 carriage screws go in afterwards from the front (checked: straight path to every screw). All 59 tool checks and the full station checks in the 4-port v5 and v6 rows pass. The two-piece version is in `prints/old_long_pins_v30_two_piece/`.
80. **Long-pin swap pen in Fusion (4 Dec 2026):** Roland: "also add it to fusion360 as a new head". New assembly *Spring pen swap tool, long pins* (parked +500 mm), built natively by `cad-scripts/fusion_spring_pen_long.py`. Frame: a copy of *Spring pen swap frame, 2 hooks*, with its arms, upper bridge, upper hook and gussets cut away, then the spine up to z 77, arms z 63–77, the arm bridge, the one-piece front plate with the upper hook (neck z 50–58), the full-width recess, pin clamps at z 70 and access holes. Carriage #18f: a new body. Checked against CadQuery v30b: the carriage matches (only the label font differs); the frame adds the same volume to within 3 mm³ (the only difference is inherited: the Fusion back plate's rear face is at y −13.5, CadQuery −13.55, and the new spine is flush with it). 13 point / volume checks pass, no interference with the hardware or the Ender carriage. Saved as **v77**, `.f3d` and `.step` re-exported, check exports in `fusion/native_check/` (`frame_long.step`, `carriage_long.step`, `long.log`).
81. **Long-pin carriage: bearing screws from the side (5 Dec 2026):** Roland: "It is still hard to put the screws in from the front of the carriage. Move the screws for the bearings to the side instead". New carriage **#18g** (`spring_pen_cartridge.py . out swap long`, v31; #18f moved to `prints/old_long_pins_v30b_front_screws/`). Each bearing is clamped by an M3 × 5 grub screw from the side through a captive nut that slides in from the front; the carriage grew from 36 to 43 mm wide to fit the nut beside the 7.5 mm bore (bore → 1.0 mm plastic → 3.0 nut slot → 1.25 plastic → side). Grub screws instead of socket heads, because a head would stick out 3 mm past the 48 mm tool. The frame #19f is unchanged (identical volume), and the pen clamps stay at the front. 61 tool checks pass (new: grub screws inside the carriage and through their nuts, reachable from the side with the carriage in the frame at rest and lifted, nut slots open at the front, carriage within the arms' width), and the full station checks in the 4-port v5 and v6 rows pass. Fusion: the *Spring pen swap tool, long pins* assembly is rebuilt with the new carriage (14 checks pass, no interference, matches CadQuery apart from the label font), saved as **v78**, `.f3d` / `.step` re-exported.
82. **9 mm long-pin carriage + first #18g print (5 Dec 2026):** Roland: "yes print the carriage now, also make a 9mm version". #18g (10 mm) sliced on the Core One (PLA 0.15 mm, ~1 h 18 min, 18 g; the slicer's "floating bridge anchors" warning is the 3–7 mm roofs over the nut slots / side holes, so no supports) and started as job 220 after a camera check showed an empty sheet. New **#18g 9 mm**: `spring_pen_cartridge.py . out swap long 9` (pen hole exactly 9.0, label 9, same pen axis); all 61 tool checks pass. Fusion: the long-pin assembly now also holds the 9 mm carriage (shown +60 mm), built by the same script (`build_car`), 16 checks pass, matches CadQuery to 4 mm³ (label font); saved as **v79**, `.f3d` / `.step` re-exported.
83. **9.5 mm long-pin carriage (5 Dec 2026):** Roland: "now print a 9.5mm one, and the outside to go with it". #18g 9 mm printed as job 221. New **#18g 9.5 mm** (`. out swap long 9.5`, all 61 tool checks pass), printed together with a second frame #19f on one plate (PLA 0.15 mm, ~3 h 11 min, 47 g; the usual bridge warnings for the front plate) as job 222, after a camera check showed an empty sheet.
84. **9.5 mm long-pin carriage in Fusion (5 Dec 2026):** added to the long-pin assembly by `fusion_spring_pen_long.py` (shown −60 mm); the first run hung Fusion, which Roland restarted (v79 was intact), the second passed all 18 checks (9.5 mm: volume within 6 mm³ of CadQuery, label font only; no interference). Saved as **v80**, `.f3d` / `.step` re-exported.
85. **A4 bed (5 Dec 2026):** Roland: "a new design for the 'printbed' which is still attachable to the normal bed, but where you can put an A4 paper on, or insert a holder with an A5 paper so I can make larger designs"; chose: whole plate, pens only; A4 landscape; replace the base plate. New #23 A4 bed + #23b/#23c magnetic clamp bars (see *A4 bed*); A5 reuses the card module #02 + frame #03 on top, at the same X/Y. CadQuery `a4_bed.py` (12 checks: clip notches, 4.5 mm clip zones, paper 1 mm above the jaws, A4 slot, card module fit and play, bars clear the rims and press the paper, magnets clear of clips/corners, fits the Core One). Fusion `fusion_a4_bed.py`, saved as **v81**, `.f3d` / `.step` re-exported. Not printed yet; the control panel doesn't know the A4 layout yet.
86. **A4 holder in one piece (5 Dec 2026):** Roland on v1: "Are you sure A4 paper fits on that? … clamp down the WHOLE paper … provide support for the whole paper" → v2 (centre + 2 wings + 6 bars, not printed). Then: "It's too many parts now and I don't like that you have to put wings on separately. Make the whole A4 holder one design …" and, on the 306 mm width vs the Core One: "can we not print it on one side diagonally and go upwards?" → **#24**, one piece, printed standing on its back edge diagonally (238 × 212 footprint, 225 tall), + 2 identical clamp bars **#24b**. Side edges of the sheet under built-in lips, front/back under the bars, whole sheet on plastic; the existing bed clips push in under the overhangs. Assumed (not answered): keep the 4 clips; glass clips < 8 mm. CadQuery 13 checks (one gap: the 0.5 mm clearance where each bar meets a side lip). Fusion: the old *A4 bed* assembly replaced by *A4 holder (one piece)*, 6 checks, same volumes; saved as **v82**, `.f3d` / `.step` re-exported.
87. **A4 holder v4, as long as the Core One allows (5 Dec 2026):** Roland: "redesign it again such that the side edges go over the edge of the plastic, make it exactly as long (or 1 mm shorter) than the Prusa Core One Plus supports" and "right now my Prusa printer says it does NOT fit in the slicer - make sure it fits in the slicer". Prusa's cloud slicer (Core One profile) accepted v3 when turned 41° (so his slicer most likely had it straight); v4 is therefore **exported already turned**. Length 327.6 = the longest that fits 250 × 220 standing on edge (328.6, found from the holder's real outline, best at 41.25°) − 1 mm; the sliced file fits (249.2 × 219.3, ~20.5 h, ~366 g; no room for a brim). Side lips replaced by 2 identical C-clamps #24c over the holder's ends (my reading of "the side edges go over the edge of the plastic"). 16 CadQuery checks (only the 0.5 mm gaps where the bars meet the side clamps), Fusion 7 checks, saved as **v83**, `.f3d` / `.step` re-exported.
88. **A4 holder v5, full print height (6 Dec 2026):** Roland: "max height is 270 mm, please adjust the holder". Printed standing, the holder's depth is the print height: now **269 mm** (270 − 1, like the length). The extra 44 mm is a flat 22 mm band in front of the front rim and behind the back rim; the sheet, rims, bars (#24b, unchanged), side clamps (#24c, unchanged) and the bed-clip notches keep their places relative to each other. Footprint unchanged (249.2 × 219.3); Prusa's slicer (Core One profile) accepts the file: ~24.5 h, ~434 g. CadQuery 16 checks (only the 0.5 mm bar/clamp gaps), Fusion 7 checks; saved as **v84**, `.f3d` / `.step` re-exported. v4 in `prints/old_a4_holder_v4/`.
89. **A4 holder v6: 269 long (6 Dec 2026):** Roland: "The bed in fusion is now 327mm high, it needs to be below 269" and "You misunderstood it. It needs to be 269mm long, and exactly wide enough to fit an A4 on the bed and clamp it down along the edge". (v5 had made the depth 269 instead of the length.) Now **269 × 225**: A4 landscape, its short edges hang 14 mm over the ends (no side clamps; the side clamps #24c are in `prints/old_a4_holder_v5/`), the 2 clamp bars are 269 long and hold both long edges along the whole holder. 14 CadQuery checks pass (no exceptions). Prusa's slicer (Core One profile, brim on) accepts the file: ~17.3 h, ~318 g.
90. **A4 holder v7: longest on the diagonal (6 Dec 2026):** Roland: "actually looks like we have room to spare if I print it diagonally on the print bed. Make it longer again using as much space on the diagonal bed as possible when printed on a side". → **327.6 × 225** (328.6 = longest that fits 250 × 220 standing on its back edge corner to corner, −1 mm); the whole A4 sheet lies on it; clamp bars 305.6 (both long edges over the paper's whole width); no side clamps. Same holder geometry as v4 (whose file Prusa's slicer already accepted: 249.2 × 219.3, ~20.5 h). 14 CadQuery checks pass. v6 (269 long) in `prints/old_a4_holder_v6/`. Fusion: rebuilt on 10 Dec (6 checks, same volumes), saved as **v86**, `.f3d` / `.step` re-exported.
91. **Acrylic A4 holder (10 Dec 2026):** Roland: "I bought an A4 acrylic sheet of 6mm thickness which is on length and width just a bit (3mm) shorter than A4. Design something to hold this to the print bed with the current setup, and which has magnets under it so I can nicely put a cover on top to hold the a4 in place". New #25 tray (pocket for the 294 × 207 × 6 sheet, flush with a 9 mm rim; bed clips under the overhangs like #24) + #25b cover in 2 identical halves. Magnets in the rim beside the acrylic rather than under it (6 mm acrylic gap would make 6×2 magnets ~10× weaker). 13 CadQuery checks pass; Prusa's slicer accepts both files; Fusion 7 checks, saved as **v87**, `.f3d` / `.step` re-exported. (Same session: the A4 holder v7 was built in Fusion and saved as v86.)
92. **Acrylic A4 holder v2: magnets under the acrylic (10 Dec 2026):** Roland: "I want to embed magnets in the holder so they are under the acrylic slate, and are on top of the holder again. These magnets are 25x8x2mm". 12 × 25×8×2 bar magnets now sit flush in the tray floor under the acrylic (floor 3.0 mm thick, 0.9 mm under each pocket), with 12 matching pockets in the cover halves right above them; the rim magnets are gone. The cover now covers 11 mm of the paper edge (window 275 × 188) so it reaches over the magnets. 14 CadQuery checks pass; Prusa's slicer accepts both (tray ~20.8 h / 370 g, cover half ~1 h / 23 g); Fusion 8 checks pass, saved as **v89** (a first attempt hung Fusion; v88 still has v1), `.f3d` / `.step` re-exported. v1 files moved to `prints/old_acrylic_holder_v1/`, `images/old_acrylic_holder_v1/`, `cad-scripts/old/`, `fusion/old/`.
93. **Acrylic A4 holder v3: split into flat prints (11 Dec 2026):** Roland: "The whole thing is an extremely big print now. can we split it into multiple prints such that we have the middle the acrylic sits on, with maybe somthing extra to tie down the edges at the end?" Now a middle #25 (235 × 214, prints flat) + 2 identical end pieces #25c (tongue on a ledge of the middle, 2 pegs; clamped by the acrylic and the cover's magnets) + the 2 cover halves. Front/back rims 3 mm (Prusa's slicer refused the 218-deep middle flat). 19 CadQuery checks pass; slicer: middle ~4.2 h (0.2 mm, 10 % infill, supports on the plate); Fusion 9 checks pass, saved as **v90**, `.f3d` / `.step` re-exported. The pocket stays sized for the acrylic (295 × 208), not A4.
94. **Acrylic A4 holder v4: the acrylic is exactly A4 (12 Dec 2026):** Roland: "the plate is exactly A4, and allow for a bit of play on all sides to accompany for play in the plastic". Pocket 299 × 212 (1 mm play each side). The middle is now just the 212-deep floor (no rims; a 218-deep middle would not slice flat), and the end pieces got 4 mm front/back rims that hold the sheet at its corners. Holder 317 × 220. 19 CadQuery checks pass; Fusion 9 checks pass, saved as **v91**, `.f3d` / `.step` re-exported. The v3 middle (for the 294 × 207 sheet) is in `prints/old_acrylic_holder_v3/`.
95. **Acrylic A4 holder v5: 2 mm rims (12 Dec 2026):** Roland: "add rims of 2mm each side, I can slice it manually". 2 mm front/back rims on the middle (back up to z 17.6) and on the end pieces; middle 235 × 216, holder 317 × 216. 19 CadQuery checks pass; Fusion 9 checks pass, saved as **v92**, `.f3d` / `.step` re-exported. v4 files in `prints/old_acrylic_holder_v4/`.
96. **Acrylic A4 holder laid out in Fusion (12 Dec 2026):** Roland: "make sure it's all layed out in fusion360". Added *Acrylic A4 holder - parts laid out* (linked copies of the middle, both end pieces, both cover halves and the A4 acrylic, side by side) and a reference A4 acrylic sheet in the assembly (+ check: it fits clear of all printed parts). Saved as **v93**.
97. **Direct pen cartridge for a 5 mm pen (21 Dec 2026):** Roland: "Make a copy of pen cartridge 9.5mm (direct) and create a version for 5mm. Send it to my prusa printer when done". #16b: #16's STL with the bore filled and re-bored to 5.3 mm, screw holes re-cut through the thicker wall (nut slot to bore 3.55 mm). Built in Fusion (`cad-scripts/fusion_pen_cartridge_direct_5mm.py`, same steps as #16 with `pen_d_5` = 5 mm: 10 checks, no interference on the dock); the STL is the Fusion export. (A first STL made from #16's mesh by `cad-scripts/pen_cartridge_direct_resize.py` was the same within 10 mm³.) Printed on the Core One (~1.2 h, brim).
98. **Fusion layout tidy (21 Dec 2026):** after Roland removed parts that weren't needed any more: "see if you want to move things around to have a nicer layout / whether everything still works". Nothing rebuilt, only moved: the tool row at y 55 / z 102 is now left to right with 15 mm gaps and no overlaps (9.5 mm direct pen 112, 5 mm direct pen 176, spring pens 240 / 304 / 368, long-pin swap tool 489, 1-hook swap tool + station 623, 2-hook swap tool 687, hidden tool stations from 717); the long-pin swap frame had drifted 640 mm into the tool stations and is back around its carriage; the laid-out acrylic middle sat on top of the assembled one (a copy added with a zero offset lands on the original) and is now in the layout; the one-piece A4 holder moved to y −312 so it no longer overlaps the palette. 5 failed *Capture Position* steps (left by the deleted parts) removed. Park positions updated in the scripts. The brush *Tool cartridge* is gone, so the scripts that copy it (`fusion_pen_cartridge_direct*.py`, `fusion_spring_pen_*.py`, `fusion_plunger_*.py`, `fusion_tool_station_row.py`, `fusion_holder_v3.py`, `fusion_fixture_v2.py`) can't be re-run as they are. Picture: `images/fusion_layout_overview.png`.
99. **Acrylic plate holder v6: two small holders (21 Dec 2026):** Roland: "take another look at the acrylic holder - can we make it such that we only hold the A4 plate with small holders which take less plastic? So only make a holder for the plate itself". The tray, end pieces, cover and magnets are gone; 2 identical side holders #25d (strip on the bed + outer wall with a ledge + 3 webs + corner stops), clipped by the bed clips, carry the plate: 127 cm³ for both instead of ~700. Prints flat without supports. 12 CadQuery checks; built in Fusion (9 checks, same volume), the v1–v5 assemblies removed from the Fusion model (still in its version history); STL exported from Fusion and checked in Prusa's slicer (both on one sheet ~4.4 h, 80 g).
100. **Magnet slots in the plate holders (21 Dec 2026):** Roland: "Can you also add slots for 25×8×2 magnets in the base? Are you sure the plate which fits is A4 sized now, with a tiny bit of extra to cover any manufacturing mistakes?" Opening confirmed 299 × 212 = A4 + 1 mm each side (now a check). v6b: 4 slots per holder (8 in all), flush under the plate: 3 along the bed strip, 1 across the middle web. 14 CadQuery checks, 10 in Fusion (same volume), Fusion saved as **v98**; the Fusion export is in Prusa Connect (both holders, ~4.5 h, 81 g).
101. **Acrylic plate holder v7–v11 (21 Dec 2026):** a wide magnet rim with paper strips (v7), two variants without / with side walls (v8), a wider rim with magnets only under the plate (v9), then Roland: "the heightened edge can be small, and at the edge of the paper needs to have magnets instead of in the middle of the paper" (v10: 12 mm ledges under the plate edge with 14 magnet slots 4 mm in from the paper edge, small raised edge) and "can we also have side walls so the acrylic is really embedded?" (v11 "embedded": the raised edge also along the front / back ledges). Built in Fusion (12 checks, same volume), the v6–v9 assemblies removed; v7/v8 STLs in `prints/old_acrylic_holder_v8/`.
102. **Two drawing setups: A4 and A5 (21 Dec 2026):** Roland: "add to the slicer settings that there are now two setups: one A4 drawing setup and an A5 drawing setup. Allow the user to switch between them and set settings for them separately". `gcode/pen_settings.py`: `load(setup=None)` returns the active setup (`"setup"` in `data/calibration.json`); A5 = the existing top-level settings (unchanged, same fingerprint, so A5 G-code stays current), A4 = `"setups": {"a4": {...}}`, defaulting to the A5 offset + 12.1 mm Z and an area on the A4 paper; the A4 setup's fingerprint includes its name. Control panel Settings tab: setup picker, *Use this setup for drawing*, saving per setup, area check against that setup's paper, map of the A4 paper and the head's reach; the menu shows the active setup; designs made for the other setup say so. Backups: `server.py.before_setups`, `gcode/pen_settings.py.before_setups`, `data/calibration.json.before_setups`.
103. **Draw rectangle on outline (21 Dec 2026):** Roland: "in Drawing setup allow a "draw rectangle on outline" button". Settings tab, Drawing setup row: *▭ Draw rectangle on outline* / *… without homing* → `/api/outline_rect` → `outline_calibrate.py --rect` (one ring, one dash longer than the outline = a solid line at the drawing depth) → `outline_rect(_nohome).gcode`, started like the outline calibration. It uses the active setup; if you're looking at the other one it offers to make it active first. Backups: `server.py.before_rect`, `gcode/outline_calibrate.py.before_rect`.
104. **Head reach X −25 for the pen (21 Dec 2026):** Roland: "red dashed: what the head can reach is not accurate. Left x can even go negative 10". The firmware (`xmin-25`, firmware/README.md) allows printer X −25 … 220, so with the −14.5 offset the head reaches paper X −10.5. Now used by the A4 setup's reach on the Settings map (X −10.5 … 234.5), the Settings save check (area corners may be at printer X ≥ −25; area values −40 … 270) and the reach checks in `svg_pen.py`, `outline_calibrate.py` and `pen_height_calibrate.py` (X −25 … 220; Y still 0 … 220). The limits are the firmware's exact soft limits, defined once in `gcode/pen_settings.py` (`X_MIN, X_MAX, Y_MIN, Y_MAX = -25, 220, 0, 220`, from `X_HOME_ADJUST_LOCATION -25` / `Y_HOME_ADJUST_LOCATION 0` and `X/Y_BED_SIZE 220` in the flashed knobresume build) and used by all of these. Backups: `gcode/svg_pen.py.before_xmin`, `gcode/pen_height_calibrate.py.before_xmin`.
105. **Design folders, API and MCP server (22 Dec 2026):** Roland: "make sure we can support folders for designs. Git push the latest version but without designs except for default designs. Make sure we support an API and MCP". Folders are real ones below `art/`; `.gitignore` now lists the designs that ARE published. Also fixed: `svg_pen.py` fitted drawings to the A5 area when the A4 setup was active.
106. **Renamed to PlotterTwist (22 Dec 2026):** Roland: "rename the project as PlotterTwist and update names everywhere". The control panel (was *Paint rig*), the MCP server (`paint-rig` → `plottertwist`), the manual's cover (was *PENSELDRAG*) and the docs. `PAINTRIG_URL` still works next to the new `PLOTTERTWIST_URL`. The folder on Roland's Mac is still `automatic-painting-printer`, because the CAD scripts have that path in them. Old logs, backups and quotes keep the old names.
107. **New build manual, made from a 3D model (22 Dec 2026):** Roland: "The current build manual looks really bad - redesign it, make sure it works in 3D, and then use that to create the images". `manual/` loads the print files, puts the machine together in the order of the manual and checks that the parts fit, that each one can get to its place and that the hex key reaches every screw. The pictures, PDF and turnable version are drawn from that model. It replaces the hand-drawn SVGs and `draw_manual.py`. It starts with the choices: Roland: "Make clear in the manual which choices people have - e.g. using A4 or A5 only, with or without brushes, simple holders or actuated holder" and "choices are: fixed pen (requires precision calibration!), brush (actuated by gravity) or pen (using springs to tune pressure)" and "make sure choices you make affect the manual in the future, or mark on pages what everything is for" (page *Choose your setup*; in the 3D version every page follows the choices, also its pictures and texts; in the PDF and the pictures everything is labelled). The 3D checks also cover the combinations: with pens parked, the head only clears them from Y 40, so A4 with the station needs a smaller printable area, and a brush needs an empty station. Fixed on the way: the manual named the older firmware `xmin-25` (now `knobresume`), and the M5 nuts of the station only go into the slot from the end of the beam.
108. **Second printer, paint tray and split parts are choices (22 Dec 2026):** Roland: "make the second 3d printer optional -> parts can be printed on the original 3d printer or on a second one, do recommend the prusa printer", "also make it optional to have a tray for small jam jars, or a flat palette, both are optional" and "make it optional to split the parts". The Ender 5 prints 220 × 220 mm and the A5 bed parts #1, #2 and #3 are wider, so they got split versions (#1s in 4 pieces, #2s and #3s in 2), cut by `cad-scripts/split_a5_parts.py`; not printed yet. The seams of #1s and #2s do not lie on top of each other and miss the magnets and clips. The jar tray (#4) is back in the manual as a choice. Checked in 3D: the jars clear the brush and the fixed pen, but not a spring pen in front of Y 80, and not pens parked in the station. Roland: "Make the spring pen the default option" "and first option": the setup page starts with one spring pen, swapped by hand.
109. **Spring pen first, with the longer pins (22 Dec 2026):** Roland: "Make the spring pen the default option", "and first option" and "make the default holder for the pring pen the one with the longer rods". The manual now starts with one spring pen, swapped by hand, and builds it as #19f + #18g: per pen 2 pins of 3 × 70 mm, 4 LM3UU, 2 springs, 4 set screws M3 × 5, 2 × M3 × 10, 4 × M3 × 8, 10 M3 nuts and 2 magnets. The nuts go in from the front, the bottom and the top, the carriage goes in from the side. All 378 checks pass, including the drawing corners, the jars and the four parked pens. #18d + #19e stays as the shorter alternative.
110. **Plotter firmware optional (22 Dec 2026):** Roland: "Make the plotter firmware optional, and list the benefits and downsides of installing it". Checked in the code: homing, the queue, the panel and station #22d (tool moves at X 5.25 to 214.75) use commands that a normal Marlin 1.1 has. What needs the plotter firmware: the quick stop on Cancel, the knob (`M790`), X below 0 and running without the temperature sensor. The manual starts with the firmware the printer has, and step 3 is only shown to people who choose the plotter firmware.
111. **Two pen stations to choose from (22 Dec 2026):** Roland: "For the station offer either the station in one piece (no firmware update needed, less performance), or in two pieces (firmware update needed, better performance)" and "station always has to hold 4 pens, but either the split design or in one piece". One piece = #22d, two pieces = #22c with a gap (see 112). The manual's 3D model now has both, and choosing two pieces also chooses the plotter firmware.
112. **Gap in the two-piece station (22 Dec 2026):** Roland: "the gap makes it work better because there is less interaction between magnets of the neigbouring pen holder". The manual now shows #22c as it is on the printer: 7.75 mm between the halves, ports at X 3.25 / 60.75 / 140.5 / 198, entrances −18.75 / 82.75 / 118.5 / 220. The holders in ports 2 and 3 are then 31.75 mm apart instead of 24.
