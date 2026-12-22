# Ender 5 pen plotter firmware: X down to -25, no heaters (28 Nov / 1 Dec 2026)

**This firmware is optional.** [What you gain and what it costs](../README.md#do-you-want-the-plotter-firmware).

TH3D Unified U1.R2.B3 (the version already on the printer, Marlin 1.1.9 based), configured for the Ender 5 with two
changes in `Configuration.h`:

- `#define ENDER5` (stock Ender 5, 8-bit Creality board, Sanguino 1284p)
- `#define HOME_ADJUST`, `X_HOME_ADJUST_LOCATION -25`, `Y_HOME_ADJUST_LOCATION 0`
- mesh bed leveling stays off (the old build had it; not needed for the pen plotter)
- `#define PEN_PLOTTER_FAST_CANCEL` (1 Dec, "whenever I cancel it feels like there is a delay"): Marlin keeps up to 16
  planned moves, so after a cancel the printer drew on for a few seconds. This turns on `EMERGENCY_PARSER` and the
  extended `M115` capability report: `M410` (quick stop, drops all planned moves), `M108` and `M112` are read straight
  off the serial line even when the queue is full, and OctoPrint (seeing `Cap:EMERGENCY_PARSER:1`) sends them ahead of
  everything else. PlotterTwist's Cancel sends `M410` right after cancelling (except while the printer may be homing,
  6 Dec). Don't put `M410` in OctoPrint's cancel script: it would also run during homing and halt the printer.
- 1 Dec, second build: with the capability report on, M115 also claimed `Cap:AUTOREPORT_TEMP:1`, but TH3D leaves M155
  out of the Ender 5 (SLIM_1284P) build, so OctoPrint waited for temperature reports that never came ("Too many
  consecutive timeouts"). Auto-reporting is now off on this board: M115 says `AUTOREPORT_TEMP:0` and OctoPrint polls
  with M105 as before.
- `#define PEN_PLOTTER_NO_HEATERS` (1 Dec, Roland: "remove the ability to heat the board, and also remove the ability
  to stop if we don't receive a temperature"):
  - no heated bed: bed sensor off (`TEMP_SENSOR_BED 0`), so the bed heater is never switched on and `M140` / `M190`
    do nothing;
  - the hotend can't heat either: a dummy sensor (`TEMP_SENSOR_0 998`) always reads 20 °C and `HEATER_0_MAXTEMP 22`
    limits any set temperature to 17 °C, below what it reads, so the heater output stays 0 (`M104 S200` sets 17);
  - so no MINTEMP / MAXTEMP / heating-failed / thermal-runaway stops, even with the thermistors unplugged
    (thermal protection is compiled out; with no heater that can switch on there is nothing for it to protect).
  The LCD and OctoPrint will always show 20 °C for the hotend and no bed. `M109 R…` (wait to cool) would wait forever;
  PlotterTwist never sends it.

- **4 Dec 2026, third build (`TH3DUF_R2_ender5_knobresume.hex` / `..._knobresume.zip`; flash this one now):**
  - **Fix: Cancel rebooted the printer.** OctoPrint then said *"Should resend line 1 but no sufficient history is
    available"* (octoprint.log 4 Dec 19:48: the printer's startup text right after the force-sent M410, then
    `Line Number is not Last Line Number+1, Last Line: 0`). Marlin 1.1.9's emergency parser ran the M410 quick stop
    inside the serial interrupt, and that waits for the steppers, so the watchdog reset the board and its line counter
    went back to 0. Now the interrupt only sets a flag and the quick stop runs in `idle()` (what Marlin 2 does); a move
    that was waiting for room in the planner when the stop came is dropped too (`planner.cpp`).
  - The same bug is behind OctoPrint's *"Too many consecutive timeouts, printer still connected and alive?"*: every one
    in the log (2 Dec 23:22, 3 Dec 10:40) came right after Cancel's force-sent M410. If the watchdog doesn't fire, the
    board stays stuck in the serial interrupt (redrawing the LCD while waiting for moves that can't run) and never
    answers again. Checked in a simulator (`sim_test/`): the 1 Dec build goes silent after M410, this build answers
    1 s later and carries on with the next line numbers, no resend.
  - **6 Dec 2026: M410 during homing still halts the printer** (this build and the earlier ones): the quick stop cuts the
    `G28` move short, Marlin sees no endstop hit and calls `kill()` ("Printer halted. kill() called!", OctoPrint
    disconnects; octoprint.log 6 Dec 18:48, Cancel 0.7 s into a job, right after `N7 G28`). Fixed in PlotterTwist,
    not here: Cancel looks at the job file around where OctoPrint is and leaves out the `M410` when a `G28` is among
    the last 5 lines sent or the next 3 (`homing_maybe()` in `server.py`), or when it can't check. The printer then
    finishes homing and the few moves it already has, and stops. Don't type `M410` by hand while it is homing either.
  - **`#define PEN_PLOTTER_KNOB_RESUME`: press the knob to continue an OctoPrint pause.** New `M790` (or `M790 S1`):
    the LCD shows *Paused: click=resume*, a click on the status screen sends `//action:resume` and OctoPrint resumes
    the job; the main menu also gets a *Resume OctoPrint* line. `M790 S0` switches it off. Needs these OctoPrint
    scripts (*Settings > GCODE Scripts*):
    - *After print job is paused*: `M790`
    - *Before print job is resumed*: `M790 S0`
    - *After print job is cancelled*: add `M790 S0` (no `M410`, see above)

    Set in OctoPrint on 6 Dec 2026 (all three were missing until then, so the knob did nothing): paused `M790`,
    resumed `M790 S0`, and `M790 S0` added at the end of the cancel script. `M410` is deliberately NOT in the cancel
    script: a quick stop while the printer is homing halts it (see the 6 Dec note above); PlotterTwist's Cancel
    decides when to send it.
    Works for `@pause` in the G-code and for the Pause button. Leave the knob alone for the first second of a pause:
    `M790` reaches the printer after the moves already queued.
  - Size: 104,540 bytes of 130,048 (80 %). Built with avr-gcc 7.3 + Arduino AVR core 1.8.6, Sanguino pin order
    (the same PA order as the 1 Dec hex); not byte-identical to an Arduino IDE build. Same flashing steps as below;
    `M502` / `M500` afterwards is not needed (no setting changed). The 1 Dec files stay for going back.

So G-code may use **X -25 ... 220** (was 0 ... 220). Homing, X 0 ... 220 and Y are exactly as before.
Compiled and checked here: 104,280 bytes of 130,048 (80 %).

Checked against the printer's `M503` (1 Dec 2026): Z 400 steps/mm (old leadscrew, so no `ENDER5_NEW_LEADSCREW`),
E 95, max feedrates 200/200/15/50, max accel 500/800/500/5000, accel 500, jerk 7/7/0.3/5: all the same as this
build's defaults. Only the hotend PID was tuned (`M301 P22.20 I1.08 D114.00`); it no longer matters, as the hotend can't heat.

Files:
- `TH3DUF_R2_ender5_xmin-25.hex`: ready to flash (no bootloader inside; the board's bootloader stays)
- `TH3DUF_R2_U1.R2.B3_ender5_xmin-25.zip`: the full source, to open in the Arduino IDE instead

## Before flashing
1. Send `M503` and save the reply (steps/mm, PID, Z offset). If it shows `M92 ... Z800`, the printer has the newer Z
   leadscrew: also uncomment `#define ENDER5_NEW_LEADSCREW` (use the source zip, not the .hex).
2. Stop the PlotterTwist control panel (and anything else using the printer's USB port), or flashing fails with
   "access denied" / "resource busy".

## Flash from OctoPrint (the printer is plugged into OctoPrint)
Settings > Plugin Manager > Get More > "Firmware Updater", restart OctoPrint; on the OctoPrint computer
`sudo apt install avrdude`; Settings > Firmware Updater: avrdude, ATmega1284p, `/usr/bin/avrdude`, programmer
arduino, 115200 baud; upload `TH3DUF_R2_ender5_xmin-25.hex`, Flash from file.

## Or flash from the Mac (OctoPrint: Disconnect, move the USB cable to the Mac, Terminal)
```
brew install avrdude
ls /dev/cu.usbserial*            # the printer's port
avrdude -p m1284p -c arduino -P /dev/cu.usbserial-XXXX -b 115200 -D -U flash:w:TH3DUF_R2_ender5_xmin-25.hex:i
```
If it says "not in sync" / "programmer is not responding", the board has no bootloader: flashing then needs an ISP
programmer (Arduino Uno as ISP or USBasp), see TH3D's bootloader guide.

## After flashing
1. `M502` then `M500` (load and save the new defaults).
2. `M105` should answer `T:20.00 /0.00` and no bed (`B:`); `M104 S200` then `M105` shows a target of 17.
3. `M115` should list `Cap:EMERGENCY_PARSER:1`. In OctoPrint, disconnect and connect again once so it picks that up.
4. `G28 X Y`, `G1 X0 F1500`, `G1 X-11 F600`, `M114`: the head should move 11 mm left of X 0 and report X:-11.00.
