#!/usr/bin/env python3
"""Write pen_height_calibrate.gcode: park the pen holder over the top-right of the paper, a bit
ABOVE the paper, so you can set the pen in its plunger at exactly the right height.

It homes (unless --no-home), moves to the top-right (back-right) corner of the pen's printable area
("pen_area" in ../data/calibration.json, CORNER_INSET mm inside it), and lowers the holder to
OFFSET mm (default 1) above the paper height. Then it STOPS there with the motors on.

There: loosen the plunger's set screw, let the pen tip rest on the paper, tighten. While drawing,
svg_pen.py commands the tip 1 mm BELOW the paper, so with a 1 mm offset here the floating plunger is
lifted 2 mm off its stop while drawing: the pen always presses with the full plunger weight, even
where the card is a little low. Then start a drawing WITHOUT homing (it lifts first).

Run:  python3 pen_height_calibrate.py [--offset 1] [--no-home]
      python3 octo.py send pen_height_calibrate.gcode      (or the button in server.py)
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = json.load(open(os.path.join(HERE, "..", "data", "fixture_coordinates.json")))
sys.path.insert(0, HERE)
import pen_settings  # noqa: E402  (offset, area and the default offset: the control panel's Settings tab)
PS = pen_settings.load()
OX, OY, OZ = PS["offset"]["x"], PS["offset"]["y"], PS["offset"]["z"]
PA = PS["area"]
CARD_Z = FIX["card_area"]["surface_z"]
APPROACH = 20.0
CORNER_INSET = 5.0
BED = (220.0, 220.0)


def target():
    """Fixture X/Y of the calibration point: top-right (back-right) of the pen area, inset."""
    return PA["x1"] - CORNER_INSET, PA["y1"] - CORNER_INSET


def build(offset=1.0, home=True):
    x, y = target()
    px, py = x + OX, y + OY
    if not (pen_settings.X_MIN <= px <= pen_settings.X_MAX and pen_settings.Y_MIN <= py <= pen_settings.Y_MAX):   # the firmware's soft limits
        sys.exit(f"Out of reach: fixture X{x:.1f} Y{y:.1f} -> printer X{px:.1f} Y{py:.1f}")
    z = CARD_Z + offset + OZ
    g = [f"; PEN HEIGHT CALIBRATE: holder {offset:+.1f} mm above the paper at the top-right of the paper",
         f"; fixture X{x:.1f} Y{y:.1f} -> printer X{px:.2f} Y{py:.2f} Z{z:.2f}  (offsets X {OX:+.1f} Y {OY:+.1f} Z {OZ:+.1f})",
         "; then: loosen the set screw, let the pen tip rest on the paper, tighten, and draw WITHOUT homing",
         "M104 S0", "M140 S0", "M107", "G21", "G90"]
    if home:
        g += ["G28 ; home all (fine with the plunger in and no pen / pen pulled up)"]
    else:
        g += [f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F600 ; lift first", "G28 X Y ; re-home X/Y only"]
    g += [f"G1 Z{CARD_Z + APPROACH + OZ:.2f} F600",
          f"G0 X{px:.2f} Y{py:.2f} F{PS['pen']['travel_speed']:g} ; top-right of the paper",
          f"G1 Z{z:.2f} F300 ; {offset:+.1f} mm above the paper",
          "M400", "M117 Set pen: tip on paper",
          "; stays here with the motors ON"]
    return g


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--offset", type=float, default=PS["pen"]["height_cal_offset"], help="mm above the paper (default: settings)")
    ap.add_argument("--no-home", action="store_true")
    a = ap.parse_args()
    out = "pen_height_calibrate_nohome.gcode" if a.no_home else "pen_height_calibrate.gcode"
    open(os.path.join(HERE, out), "w").write("\n".join(build(a.offset, not a.no_home)) + "\n")
    x, y = target()
    print(f"wrote {out}: holder {a.offset:+.1f} mm above the paper at fixture X{x:.1f} Y{y:.1f} (top-right)")
