; PEN HEIGHT CALIBRATE: holder +0.2 mm above the paper at the top-right of the paper
; fixture X229.0 Y195.5 -> printer X214.50 Y202.60 Z16.30  (offsets X -14.5 Y +7.1 Z +11.1)
; then: loosen the set screw, let the pen tip rest on the paper, tighten, and draw WITHOUT homing
M104 S0
M140 S0
M107
G21
G90
G28 ; home all (fine with the plunger in and no pen / pen pulled up)
G1 Z36.10 F600
G0 X214.50 Y202.60 F4000 ; top-right of the paper
G1 Z16.30 F300 ; +0.2 mm above the paper
M400
M117 Set pen: tip on paper
; stays here with the motors ON
