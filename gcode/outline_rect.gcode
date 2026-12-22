; OUTLINE RECTANGLE (solid, on the printable area): drawing setup A4 acrylic plate (2 × #25d holders); 1 rings, outer = pen_area X-5.0-234.0 Y4.0-210.5, 2.0 mm apart
; using pen_offset: X -14.5  Y +7.1  Z +11.1;  lift 3 mm, draw F1200, travel F4000
; ring heights (mm vs paper, outside -> in): -1.0
; BEFORE STARTING: cartridge OFF (G28 raises the bed to nozzle height). Card in the frame.
M104 S0
M140 S0
M107
G21
G90
G28 ; home with the cartridge off
G1 Z61.10 F600
M400
M117 Attach pen, then Resume
@pause ; snap the pen cartridge on (cap off!), then press Resume
G1 Z36.10 F600
; ring 1: -1.0 mm vs paper (printer Z 15.10), fixture X-5.0-234.0 Y4.0-210.5
M117 Ring 1: -1.0 mm
G0 X100.00 Y11.10 F4000
G1 Z19.10 F600
G1 Z15.10 F300
G1 X219.50 Y11.10 F1200
G1 X219.50 Y217.60 F1200
G1 X-19.50 Y217.60 F1200
G1 X-19.50 Y11.10 F1200
G1 X100.00 Y11.10 F1200
G1 Z19.10 F600 ; lift between dashes, same as between strokes
G1 Z36.10 F600
G0 X220.00 Y220.00 F4000 ; park top-right
M400
M84 X Y ; X/Y motors off (Z stays on)
M117 Outline done
