; OUTLINE CALIBRATE: 5 rings, outer = pen_area X17.5-209.5 Y69.4-203.4, 2.0 mm apart
; using pen_offset: X -14.5  Y +7.1  Z -1.0;  lift 3 mm, draw F1200, travel F4000
; ring heights (mm vs paper, outside -> in): -1.0, -1.0, -1.0, -1.0, -1.0
; BEFORE STARTING: cartridge OFF (G28 raises the bed to nozzle height). Card in the frame.
M104 S0
M140 S0
M107
G21
G90
G28 ; home with the cartridge off
G1 Z49.00 F600
M400
M117 Attach pen, then Resume
@pause ; snap the pen cartridge on (cap off!), then press Resume
G1 Z24.00 F600
; ring 1: -1.0 mm vs paper (printer Z 3.00), fixture X17.5-209.5 Y69.4-203.4
M117 Ring 1: -1.0 mm
G0 X99.00 Y76.50 F4000
G1 Z7.00 F600
G1 Z3.00 F300
G1 X104.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X107.00 Y76.50 F4000
G1 Z3.00 F300
G1 X112.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X115.00 Y76.50 F4000
G1 Z3.00 F300
G1 X120.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X123.00 Y76.50 F4000
G1 Z3.00 F300
G1 X128.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X131.00 Y76.50 F4000
G1 Z3.00 F300
G1 X136.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X139.00 Y76.50 F4000
G1 Z3.00 F300
G1 X144.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X147.00 Y76.50 F4000
G1 Z3.00 F300
G1 X152.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X155.00 Y76.50 F4000
G1 Z3.00 F300
G1 X160.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X163.00 Y76.50 F4000
G1 Z3.00 F300
G1 X168.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X171.00 Y76.50 F4000
G1 Z3.00 F300
G1 X176.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X179.00 Y76.50 F4000
G1 Z3.00 F300
G1 X184.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y76.50 F4000
G1 Z3.00 F300
G1 X192.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y76.50 F4000
G1 Z3.00 F300
G1 X195.00 Y81.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y84.50 F4000
G1 Z3.00 F300
G1 X195.00 Y89.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y92.50 F4000
G1 Z3.00 F300
G1 X195.00 Y97.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y100.50 F4000
G1 Z3.00 F300
G1 X195.00 Y105.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y108.50 F4000
G1 Z3.00 F300
G1 X195.00 Y113.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y116.50 F4000
G1 Z3.00 F300
G1 X195.00 Y121.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y124.50 F4000
G1 Z3.00 F300
G1 X195.00 Y129.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y132.50 F4000
G1 Z3.00 F300
G1 X195.00 Y137.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y140.50 F4000
G1 Z3.00 F300
G1 X195.00 Y145.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y148.50 F4000
G1 Z3.00 F300
G1 X195.00 Y153.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y156.50 F4000
G1 Z3.00 F300
G1 X195.00 Y161.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y164.50 F4000
G1 Z3.00 F300
G1 X195.00 Y169.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y172.50 F4000
G1 Z3.00 F300
G1 X195.00 Y177.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y180.50 F4000
G1 Z3.00 F300
G1 X195.00 Y185.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y188.50 F4000
G1 Z3.00 F300
G1 X195.00 Y193.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y196.50 F4000
G1 Z3.00 F300
G1 X195.00 Y201.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X195.00 Y204.50 F4000
G1 Z3.00 F300
G1 X195.00 Y209.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y210.50 F4000
G1 Z3.00 F300
G1 X188.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X185.00 Y210.50 F4000
G1 Z3.00 F300
G1 X180.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X177.00 Y210.50 F4000
G1 Z3.00 F300
G1 X172.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X169.00 Y210.50 F4000
G1 Z3.00 F300
G1 X164.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X161.00 Y210.50 F4000
G1 Z3.00 F300
G1 X156.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X153.00 Y210.50 F4000
G1 Z3.00 F300
G1 X148.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X145.00 Y210.50 F4000
G1 Z3.00 F300
G1 X140.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X137.00 Y210.50 F4000
G1 Z3.00 F300
G1 X132.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X129.00 Y210.50 F4000
G1 Z3.00 F300
G1 X124.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X121.00 Y210.50 F4000
G1 Z3.00 F300
G1 X116.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X113.00 Y210.50 F4000
G1 Z3.00 F300
G1 X108.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X105.00 Y210.50 F4000
G1 Z3.00 F300
G1 X100.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X97.00 Y210.50 F4000
G1 Z3.00 F300
G1 X92.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X89.00 Y210.50 F4000
G1 Z3.00 F300
G1 X84.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X81.00 Y210.50 F4000
G1 Z3.00 F300
G1 X76.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X73.00 Y210.50 F4000
G1 Z3.00 F300
G1 X68.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X65.00 Y210.50 F4000
G1 Z3.00 F300
G1 X60.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X57.00 Y210.50 F4000
G1 Z3.00 F300
G1 X52.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X49.00 Y210.50 F4000
G1 Z3.00 F300
G1 X44.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X41.00 Y210.50 F4000
G1 Z3.00 F300
G1 X36.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X33.00 Y210.50 F4000
G1 Z3.00 F300
G1 X28.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X25.00 Y210.50 F4000
G1 Z3.00 F300
G1 X20.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X17.00 Y210.50 F4000
G1 Z3.00 F300
G1 X12.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y210.50 F4000
G1 Z3.00 F300
G1 X4.00 Y210.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y208.50 F4000
G1 Z3.00 F300
G1 X3.00 Y203.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y200.50 F4000
G1 Z3.00 F300
G1 X3.00 Y195.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y192.50 F4000
G1 Z3.00 F300
G1 X3.00 Y187.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y184.50 F4000
G1 Z3.00 F300
G1 X3.00 Y179.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y176.50 F4000
G1 Z3.00 F300
G1 X3.00 Y171.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y168.50 F4000
G1 Z3.00 F300
G1 X3.00 Y163.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y160.50 F4000
G1 Z3.00 F300
G1 X3.00 Y155.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y152.50 F4000
G1 Z3.00 F300
G1 X3.00 Y147.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y144.50 F4000
G1 Z3.00 F300
G1 X3.00 Y139.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y136.50 F4000
G1 Z3.00 F300
G1 X3.00 Y131.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y128.50 F4000
G1 Z3.00 F300
G1 X3.00 Y123.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y120.50 F4000
G1 Z3.00 F300
G1 X3.00 Y115.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y112.50 F4000
G1 Z3.00 F300
G1 X3.00 Y107.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y104.50 F4000
G1 Z3.00 F300
G1 X3.00 Y99.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y96.50 F4000
G1 Z3.00 F300
G1 X3.00 Y91.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y88.50 F4000
G1 Z3.00 F300
G1 X3.00 Y83.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X3.00 Y80.50 F4000
G1 Z3.00 F300
G1 X3.00 Y76.50 F1200
G1 X4.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y76.50 F4000
G1 Z3.00 F300
G1 X12.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X15.00 Y76.50 F4000
G1 Z3.00 F300
G1 X20.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X23.00 Y76.50 F4000
G1 Z3.00 F300
G1 X28.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X31.00 Y76.50 F4000
G1 Z3.00 F300
G1 X36.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X39.00 Y76.50 F4000
G1 Z3.00 F300
G1 X44.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X47.00 Y76.50 F4000
G1 Z3.00 F300
G1 X52.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X55.00 Y76.50 F4000
G1 Z3.00 F300
G1 X60.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X63.00 Y76.50 F4000
G1 Z3.00 F300
G1 X68.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X71.00 Y76.50 F4000
G1 Z3.00 F300
G1 X76.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X79.00 Y76.50 F4000
G1 Z3.00 F300
G1 X84.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X87.00 Y76.50 F4000
G1 Z3.00 F300
G1 X92.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X95.00 Y76.50 F4000
G1 Z3.00 F300
G1 X99.00 Y76.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
; ring 2: -1.0 mm vs paper (printer Z 3.00), fixture X19.5-207.5 Y71.4-201.4
M117 Ring 2: -1.0 mm
G0 X99.00 Y78.50 F4000
G1 Z7.00 F600
G1 Z3.00 F300
G1 X104.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X107.00 Y78.50 F4000
G1 Z3.00 F300
G1 X112.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X115.00 Y78.50 F4000
G1 Z3.00 F300
G1 X120.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X123.00 Y78.50 F4000
G1 Z3.00 F300
G1 X128.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X131.00 Y78.50 F4000
G1 Z3.00 F300
G1 X136.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X139.00 Y78.50 F4000
G1 Z3.00 F300
G1 X144.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X147.00 Y78.50 F4000
G1 Z3.00 F300
G1 X152.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X155.00 Y78.50 F4000
G1 Z3.00 F300
G1 X160.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X163.00 Y78.50 F4000
G1 Z3.00 F300
G1 X168.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X171.00 Y78.50 F4000
G1 Z3.00 F300
G1 X176.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X179.00 Y78.50 F4000
G1 Z3.00 F300
G1 X184.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y78.50 F4000
G1 Z3.00 F300
G1 X192.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y80.50 F4000
G1 Z3.00 F300
G1 X193.00 Y85.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y88.50 F4000
G1 Z3.00 F300
G1 X193.00 Y93.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y96.50 F4000
G1 Z3.00 F300
G1 X193.00 Y101.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y104.50 F4000
G1 Z3.00 F300
G1 X193.00 Y109.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y112.50 F4000
G1 Z3.00 F300
G1 X193.00 Y117.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y120.50 F4000
G1 Z3.00 F300
G1 X193.00 Y125.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y128.50 F4000
G1 Z3.00 F300
G1 X193.00 Y133.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y136.50 F4000
G1 Z3.00 F300
G1 X193.00 Y141.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y144.50 F4000
G1 Z3.00 F300
G1 X193.00 Y149.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y152.50 F4000
G1 Z3.00 F300
G1 X193.00 Y157.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y160.50 F4000
G1 Z3.00 F300
G1 X193.00 Y165.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y168.50 F4000
G1 Z3.00 F300
G1 X193.00 Y173.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y176.50 F4000
G1 Z3.00 F300
G1 X193.00 Y181.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y184.50 F4000
G1 Z3.00 F300
G1 X193.00 Y189.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y192.50 F4000
G1 Z3.00 F300
G1 X193.00 Y197.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y200.50 F4000
G1 Z3.00 F300
G1 X193.00 Y205.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X193.00 Y208.50 F4000
G1 Z3.00 F300
G1 X188.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X185.00 Y208.50 F4000
G1 Z3.00 F300
G1 X180.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X177.00 Y208.50 F4000
G1 Z3.00 F300
G1 X172.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X169.00 Y208.50 F4000
G1 Z3.00 F300
G1 X164.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X161.00 Y208.50 F4000
G1 Z3.00 F300
G1 X156.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X153.00 Y208.50 F4000
G1 Z3.00 F300
G1 X148.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X145.00 Y208.50 F4000
G1 Z3.00 F300
G1 X140.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X137.00 Y208.50 F4000
G1 Z3.00 F300
G1 X132.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X129.00 Y208.50 F4000
G1 Z3.00 F300
G1 X124.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X121.00 Y208.50 F4000
G1 Z3.00 F300
G1 X116.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X113.00 Y208.50 F4000
G1 Z3.00 F300
G1 X108.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X105.00 Y208.50 F4000
G1 Z3.00 F300
G1 X100.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X97.00 Y208.50 F4000
G1 Z3.00 F300
G1 X92.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X89.00 Y208.50 F4000
G1 Z3.00 F300
G1 X84.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X81.00 Y208.50 F4000
G1 Z3.00 F300
G1 X76.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X73.00 Y208.50 F4000
G1 Z3.00 F300
G1 X68.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X65.00 Y208.50 F4000
G1 Z3.00 F300
G1 X60.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X57.00 Y208.50 F4000
G1 Z3.00 F300
G1 X52.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X49.00 Y208.50 F4000
G1 Z3.00 F300
G1 X44.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X41.00 Y208.50 F4000
G1 Z3.00 F300
G1 X36.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X33.00 Y208.50 F4000
G1 Z3.00 F300
G1 X28.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X25.00 Y208.50 F4000
G1 Z3.00 F300
G1 X20.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X17.00 Y208.50 F4000
G1 Z3.00 F300
G1 X12.00 Y208.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y208.50 F4000
G1 Z3.00 F300
G1 X5.00 Y208.50 F1200
G1 X5.00 Y207.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y204.50 F4000
G1 Z3.00 F300
G1 X5.00 Y199.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y196.50 F4000
G1 Z3.00 F300
G1 X5.00 Y191.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y188.50 F4000
G1 Z3.00 F300
G1 X5.00 Y183.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y180.50 F4000
G1 Z3.00 F300
G1 X5.00 Y175.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y172.50 F4000
G1 Z3.00 F300
G1 X5.00 Y167.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y164.50 F4000
G1 Z3.00 F300
G1 X5.00 Y159.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y156.50 F4000
G1 Z3.00 F300
G1 X5.00 Y151.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y148.50 F4000
G1 Z3.00 F300
G1 X5.00 Y143.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y140.50 F4000
G1 Z3.00 F300
G1 X5.00 Y135.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y132.50 F4000
G1 Z3.00 F300
G1 X5.00 Y127.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y124.50 F4000
G1 Z3.00 F300
G1 X5.00 Y119.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y116.50 F4000
G1 Z3.00 F300
G1 X5.00 Y111.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y108.50 F4000
G1 Z3.00 F300
G1 X5.00 Y103.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y100.50 F4000
G1 Z3.00 F300
G1 X5.00 Y95.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y92.50 F4000
G1 Z3.00 F300
G1 X5.00 Y87.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X5.00 Y84.50 F4000
G1 Z3.00 F300
G1 X5.00 Y79.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y78.50 F4000
G1 Z3.00 F300
G1 X12.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X15.00 Y78.50 F4000
G1 Z3.00 F300
G1 X20.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X23.00 Y78.50 F4000
G1 Z3.00 F300
G1 X28.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X31.00 Y78.50 F4000
G1 Z3.00 F300
G1 X36.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X39.00 Y78.50 F4000
G1 Z3.00 F300
G1 X44.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X47.00 Y78.50 F4000
G1 Z3.00 F300
G1 X52.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X55.00 Y78.50 F4000
G1 Z3.00 F300
G1 X60.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X63.00 Y78.50 F4000
G1 Z3.00 F300
G1 X68.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X71.00 Y78.50 F4000
G1 Z3.00 F300
G1 X76.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X79.00 Y78.50 F4000
G1 Z3.00 F300
G1 X84.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X87.00 Y78.50 F4000
G1 Z3.00 F300
G1 X92.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X95.00 Y78.50 F4000
G1 Z3.00 F300
G1 X99.00 Y78.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
; ring 3: -1.0 mm vs paper (printer Z 3.00), fixture X21.5-205.5 Y73.4-199.4
M117 Ring 3: -1.0 mm
G0 X99.00 Y80.50 F4000
G1 Z7.00 F600
G1 Z3.00 F300
G1 X104.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X107.00 Y80.50 F4000
G1 Z3.00 F300
G1 X112.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X115.00 Y80.50 F4000
G1 Z3.00 F300
G1 X120.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X123.00 Y80.50 F4000
G1 Z3.00 F300
G1 X128.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X131.00 Y80.50 F4000
G1 Z3.00 F300
G1 X136.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X139.00 Y80.50 F4000
G1 Z3.00 F300
G1 X144.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X147.00 Y80.50 F4000
G1 Z3.00 F300
G1 X152.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X155.00 Y80.50 F4000
G1 Z3.00 F300
G1 X160.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X163.00 Y80.50 F4000
G1 Z3.00 F300
G1 X168.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X171.00 Y80.50 F4000
G1 Z3.00 F300
G1 X176.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X179.00 Y80.50 F4000
G1 Z3.00 F300
G1 X184.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y80.50 F4000
G1 Z3.00 F300
G1 X191.00 Y80.50 F1200
G1 X191.00 Y81.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y84.50 F4000
G1 Z3.00 F300
G1 X191.00 Y89.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y92.50 F4000
G1 Z3.00 F300
G1 X191.00 Y97.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y100.50 F4000
G1 Z3.00 F300
G1 X191.00 Y105.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y108.50 F4000
G1 Z3.00 F300
G1 X191.00 Y113.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y116.50 F4000
G1 Z3.00 F300
G1 X191.00 Y121.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y124.50 F4000
G1 Z3.00 F300
G1 X191.00 Y129.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y132.50 F4000
G1 Z3.00 F300
G1 X191.00 Y137.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y140.50 F4000
G1 Z3.00 F300
G1 X191.00 Y145.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y148.50 F4000
G1 Z3.00 F300
G1 X191.00 Y153.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y156.50 F4000
G1 Z3.00 F300
G1 X191.00 Y161.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y164.50 F4000
G1 Z3.00 F300
G1 X191.00 Y169.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y172.50 F4000
G1 Z3.00 F300
G1 X191.00 Y177.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y180.50 F4000
G1 Z3.00 F300
G1 X191.00 Y185.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y188.50 F4000
G1 Z3.00 F300
G1 X191.00 Y193.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y196.50 F4000
G1 Z3.00 F300
G1 X191.00 Y201.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X191.00 Y204.50 F4000
G1 Z3.00 F300
G1 X191.00 Y206.50 F1200
G1 X188.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X185.00 Y206.50 F4000
G1 Z3.00 F300
G1 X180.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X177.00 Y206.50 F4000
G1 Z3.00 F300
G1 X172.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X169.00 Y206.50 F4000
G1 Z3.00 F300
G1 X164.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X161.00 Y206.50 F4000
G1 Z3.00 F300
G1 X156.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X153.00 Y206.50 F4000
G1 Z3.00 F300
G1 X148.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X145.00 Y206.50 F4000
G1 Z3.00 F300
G1 X140.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X137.00 Y206.50 F4000
G1 Z3.00 F300
G1 X132.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X129.00 Y206.50 F4000
G1 Z3.00 F300
G1 X124.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X121.00 Y206.50 F4000
G1 Z3.00 F300
G1 X116.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X113.00 Y206.50 F4000
G1 Z3.00 F300
G1 X108.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X105.00 Y206.50 F4000
G1 Z3.00 F300
G1 X100.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X97.00 Y206.50 F4000
G1 Z3.00 F300
G1 X92.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X89.00 Y206.50 F4000
G1 Z3.00 F300
G1 X84.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X81.00 Y206.50 F4000
G1 Z3.00 F300
G1 X76.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X73.00 Y206.50 F4000
G1 Z3.00 F300
G1 X68.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X65.00 Y206.50 F4000
G1 Z3.00 F300
G1 X60.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X57.00 Y206.50 F4000
G1 Z3.00 F300
G1 X52.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X49.00 Y206.50 F4000
G1 Z3.00 F300
G1 X44.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X41.00 Y206.50 F4000
G1 Z3.00 F300
G1 X36.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X33.00 Y206.50 F4000
G1 Z3.00 F300
G1 X28.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X25.00 Y206.50 F4000
G1 Z3.00 F300
G1 X20.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X17.00 Y206.50 F4000
G1 Z3.00 F300
G1 X12.00 Y206.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y206.50 F4000
G1 Z3.00 F300
G1 X7.00 Y206.50 F1200
G1 X7.00 Y203.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y200.50 F4000
G1 Z3.00 F300
G1 X7.00 Y195.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y192.50 F4000
G1 Z3.00 F300
G1 X7.00 Y187.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y184.50 F4000
G1 Z3.00 F300
G1 X7.00 Y179.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y176.50 F4000
G1 Z3.00 F300
G1 X7.00 Y171.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y168.50 F4000
G1 Z3.00 F300
G1 X7.00 Y163.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y160.50 F4000
G1 Z3.00 F300
G1 X7.00 Y155.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y152.50 F4000
G1 Z3.00 F300
G1 X7.00 Y147.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y144.50 F4000
G1 Z3.00 F300
G1 X7.00 Y139.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y136.50 F4000
G1 Z3.00 F300
G1 X7.00 Y131.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y128.50 F4000
G1 Z3.00 F300
G1 X7.00 Y123.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y120.50 F4000
G1 Z3.00 F300
G1 X7.00 Y115.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y112.50 F4000
G1 Z3.00 F300
G1 X7.00 Y107.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y104.50 F4000
G1 Z3.00 F300
G1 X7.00 Y99.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y96.50 F4000
G1 Z3.00 F300
G1 X7.00 Y91.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y88.50 F4000
G1 Z3.00 F300
G1 X7.00 Y83.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X7.00 Y80.50 F4000
G1 Z3.00 F300
G1 X12.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X15.00 Y80.50 F4000
G1 Z3.00 F300
G1 X20.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X23.00 Y80.50 F4000
G1 Z3.00 F300
G1 X28.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X31.00 Y80.50 F4000
G1 Z3.00 F300
G1 X36.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X39.00 Y80.50 F4000
G1 Z3.00 F300
G1 X44.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X47.00 Y80.50 F4000
G1 Z3.00 F300
G1 X52.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X55.00 Y80.50 F4000
G1 Z3.00 F300
G1 X60.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X63.00 Y80.50 F4000
G1 Z3.00 F300
G1 X68.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X71.00 Y80.50 F4000
G1 Z3.00 F300
G1 X76.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X79.00 Y80.50 F4000
G1 Z3.00 F300
G1 X84.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X87.00 Y80.50 F4000
G1 Z3.00 F300
G1 X92.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X95.00 Y80.50 F4000
G1 Z3.00 F300
G1 X99.00 Y80.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
; ring 4: -1.0 mm vs paper (printer Z 3.00), fixture X23.5-203.5 Y75.4-197.4
M117 Ring 4: -1.0 mm
G0 X99.00 Y82.50 F4000
G1 Z7.00 F600
G1 Z3.00 F300
G1 X104.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X107.00 Y82.50 F4000
G1 Z3.00 F300
G1 X112.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X115.00 Y82.50 F4000
G1 Z3.00 F300
G1 X120.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X123.00 Y82.50 F4000
G1 Z3.00 F300
G1 X128.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X131.00 Y82.50 F4000
G1 Z3.00 F300
G1 X136.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X139.00 Y82.50 F4000
G1 Z3.00 F300
G1 X144.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X147.00 Y82.50 F4000
G1 Z3.00 F300
G1 X152.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X155.00 Y82.50 F4000
G1 Z3.00 F300
G1 X160.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X163.00 Y82.50 F4000
G1 Z3.00 F300
G1 X168.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X171.00 Y82.50 F4000
G1 Z3.00 F300
G1 X176.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X179.00 Y82.50 F4000
G1 Z3.00 F300
G1 X184.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y82.50 F4000
G1 Z3.00 F300
G1 X189.00 Y82.50 F1200
G1 X189.00 Y85.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y88.50 F4000
G1 Z3.00 F300
G1 X189.00 Y93.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y96.50 F4000
G1 Z3.00 F300
G1 X189.00 Y101.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y104.50 F4000
G1 Z3.00 F300
G1 X189.00 Y109.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y112.50 F4000
G1 Z3.00 F300
G1 X189.00 Y117.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y120.50 F4000
G1 Z3.00 F300
G1 X189.00 Y125.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y128.50 F4000
G1 Z3.00 F300
G1 X189.00 Y133.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y136.50 F4000
G1 Z3.00 F300
G1 X189.00 Y141.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y144.50 F4000
G1 Z3.00 F300
G1 X189.00 Y149.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y152.50 F4000
G1 Z3.00 F300
G1 X189.00 Y157.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y160.50 F4000
G1 Z3.00 F300
G1 X189.00 Y165.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y168.50 F4000
G1 Z3.00 F300
G1 X189.00 Y173.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y176.50 F4000
G1 Z3.00 F300
G1 X189.00 Y181.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y184.50 F4000
G1 Z3.00 F300
G1 X189.00 Y189.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y192.50 F4000
G1 Z3.00 F300
G1 X189.00 Y197.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X189.00 Y200.50 F4000
G1 Z3.00 F300
G1 X189.00 Y204.50 F1200
G1 X188.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X185.00 Y204.50 F4000
G1 Z3.00 F300
G1 X180.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X177.00 Y204.50 F4000
G1 Z3.00 F300
G1 X172.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X169.00 Y204.50 F4000
G1 Z3.00 F300
G1 X164.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X161.00 Y204.50 F4000
G1 Z3.00 F300
G1 X156.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X153.00 Y204.50 F4000
G1 Z3.00 F300
G1 X148.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X145.00 Y204.50 F4000
G1 Z3.00 F300
G1 X140.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X137.00 Y204.50 F4000
G1 Z3.00 F300
G1 X132.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X129.00 Y204.50 F4000
G1 Z3.00 F300
G1 X124.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X121.00 Y204.50 F4000
G1 Z3.00 F300
G1 X116.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X113.00 Y204.50 F4000
G1 Z3.00 F300
G1 X108.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X105.00 Y204.50 F4000
G1 Z3.00 F300
G1 X100.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X97.00 Y204.50 F4000
G1 Z3.00 F300
G1 X92.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X89.00 Y204.50 F4000
G1 Z3.00 F300
G1 X84.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X81.00 Y204.50 F4000
G1 Z3.00 F300
G1 X76.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X73.00 Y204.50 F4000
G1 Z3.00 F300
G1 X68.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X65.00 Y204.50 F4000
G1 Z3.00 F300
G1 X60.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X57.00 Y204.50 F4000
G1 Z3.00 F300
G1 X52.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X49.00 Y204.50 F4000
G1 Z3.00 F300
G1 X44.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X41.00 Y204.50 F4000
G1 Z3.00 F300
G1 X36.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X33.00 Y204.50 F4000
G1 Z3.00 F300
G1 X28.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X25.00 Y204.50 F4000
G1 Z3.00 F300
G1 X20.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X17.00 Y204.50 F4000
G1 Z3.00 F300
G1 X12.00 Y204.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y204.50 F4000
G1 Z3.00 F300
G1 X9.00 Y199.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y196.50 F4000
G1 Z3.00 F300
G1 X9.00 Y191.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y188.50 F4000
G1 Z3.00 F300
G1 X9.00 Y183.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y180.50 F4000
G1 Z3.00 F300
G1 X9.00 Y175.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y172.50 F4000
G1 Z3.00 F300
G1 X9.00 Y167.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y164.50 F4000
G1 Z3.00 F300
G1 X9.00 Y159.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y156.50 F4000
G1 Z3.00 F300
G1 X9.00 Y151.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y148.50 F4000
G1 Z3.00 F300
G1 X9.00 Y143.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y140.50 F4000
G1 Z3.00 F300
G1 X9.00 Y135.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y132.50 F4000
G1 Z3.00 F300
G1 X9.00 Y127.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y124.50 F4000
G1 Z3.00 F300
G1 X9.00 Y119.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y116.50 F4000
G1 Z3.00 F300
G1 X9.00 Y111.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y108.50 F4000
G1 Z3.00 F300
G1 X9.00 Y103.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y100.50 F4000
G1 Z3.00 F300
G1 X9.00 Y95.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y92.50 F4000
G1 Z3.00 F300
G1 X9.00 Y87.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X9.00 Y84.50 F4000
G1 Z3.00 F300
G1 X9.00 Y82.50 F1200
G1 X12.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X15.00 Y82.50 F4000
G1 Z3.00 F300
G1 X20.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X23.00 Y82.50 F4000
G1 Z3.00 F300
G1 X28.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X31.00 Y82.50 F4000
G1 Z3.00 F300
G1 X36.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X39.00 Y82.50 F4000
G1 Z3.00 F300
G1 X44.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X47.00 Y82.50 F4000
G1 Z3.00 F300
G1 X52.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X55.00 Y82.50 F4000
G1 Z3.00 F300
G1 X60.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X63.00 Y82.50 F4000
G1 Z3.00 F300
G1 X68.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X71.00 Y82.50 F4000
G1 Z3.00 F300
G1 X76.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X79.00 Y82.50 F4000
G1 Z3.00 F300
G1 X84.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X87.00 Y82.50 F4000
G1 Z3.00 F300
G1 X92.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X95.00 Y82.50 F4000
G1 Z3.00 F300
G1 X99.00 Y82.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
; ring 5: -1.0 mm vs paper (printer Z 3.00), fixture X25.5-201.5 Y77.4-195.4
M117 Ring 5: -1.0 mm
G0 X99.00 Y84.50 F4000
G1 Z7.00 F600
G1 Z3.00 F300
G1 X104.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X107.00 Y84.50 F4000
G1 Z3.00 F300
G1 X112.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X115.00 Y84.50 F4000
G1 Z3.00 F300
G1 X120.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X123.00 Y84.50 F4000
G1 Z3.00 F300
G1 X128.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X131.00 Y84.50 F4000
G1 Z3.00 F300
G1 X136.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X139.00 Y84.50 F4000
G1 Z3.00 F300
G1 X144.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X147.00 Y84.50 F4000
G1 Z3.00 F300
G1 X152.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X155.00 Y84.50 F4000
G1 Z3.00 F300
G1 X160.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X163.00 Y84.50 F4000
G1 Z3.00 F300
G1 X168.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X171.00 Y84.50 F4000
G1 Z3.00 F300
G1 X176.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X179.00 Y84.50 F4000
G1 Z3.00 F300
G1 X184.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y84.50 F4000
G1 Z3.00 F300
G1 X187.00 Y89.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y92.50 F4000
G1 Z3.00 F300
G1 X187.00 Y97.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y100.50 F4000
G1 Z3.00 F300
G1 X187.00 Y105.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y108.50 F4000
G1 Z3.00 F300
G1 X187.00 Y113.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y116.50 F4000
G1 Z3.00 F300
G1 X187.00 Y121.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y124.50 F4000
G1 Z3.00 F300
G1 X187.00 Y129.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y132.50 F4000
G1 Z3.00 F300
G1 X187.00 Y137.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y140.50 F4000
G1 Z3.00 F300
G1 X187.00 Y145.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y148.50 F4000
G1 Z3.00 F300
G1 X187.00 Y153.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y156.50 F4000
G1 Z3.00 F300
G1 X187.00 Y161.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y164.50 F4000
G1 Z3.00 F300
G1 X187.00 Y169.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y172.50 F4000
G1 Z3.00 F300
G1 X187.00 Y177.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y180.50 F4000
G1 Z3.00 F300
G1 X187.00 Y185.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y188.50 F4000
G1 Z3.00 F300
G1 X187.00 Y193.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X187.00 Y196.50 F4000
G1 Z3.00 F300
G1 X187.00 Y201.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X185.00 Y202.50 F4000
G1 Z3.00 F300
G1 X180.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X177.00 Y202.50 F4000
G1 Z3.00 F300
G1 X172.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X169.00 Y202.50 F4000
G1 Z3.00 F300
G1 X164.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X161.00 Y202.50 F4000
G1 Z3.00 F300
G1 X156.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X153.00 Y202.50 F4000
G1 Z3.00 F300
G1 X148.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X145.00 Y202.50 F4000
G1 Z3.00 F300
G1 X140.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X137.00 Y202.50 F4000
G1 Z3.00 F300
G1 X132.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X129.00 Y202.50 F4000
G1 Z3.00 F300
G1 X124.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X121.00 Y202.50 F4000
G1 Z3.00 F300
G1 X116.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X113.00 Y202.50 F4000
G1 Z3.00 F300
G1 X108.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X105.00 Y202.50 F4000
G1 Z3.00 F300
G1 X100.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X97.00 Y202.50 F4000
G1 Z3.00 F300
G1 X92.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X89.00 Y202.50 F4000
G1 Z3.00 F300
G1 X84.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X81.00 Y202.50 F4000
G1 Z3.00 F300
G1 X76.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X73.00 Y202.50 F4000
G1 Z3.00 F300
G1 X68.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X65.00 Y202.50 F4000
G1 Z3.00 F300
G1 X60.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X57.00 Y202.50 F4000
G1 Z3.00 F300
G1 X52.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X49.00 Y202.50 F4000
G1 Z3.00 F300
G1 X44.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X41.00 Y202.50 F4000
G1 Z3.00 F300
G1 X36.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X33.00 Y202.50 F4000
G1 Z3.00 F300
G1 X28.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X25.00 Y202.50 F4000
G1 Z3.00 F300
G1 X20.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X17.00 Y202.50 F4000
G1 Z3.00 F300
G1 X12.00 Y202.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y200.50 F4000
G1 Z3.00 F300
G1 X11.00 Y195.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y192.50 F4000
G1 Z3.00 F300
G1 X11.00 Y187.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y184.50 F4000
G1 Z3.00 F300
G1 X11.00 Y179.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y176.50 F4000
G1 Z3.00 F300
G1 X11.00 Y171.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y168.50 F4000
G1 Z3.00 F300
G1 X11.00 Y163.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y160.50 F4000
G1 Z3.00 F300
G1 X11.00 Y155.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y152.50 F4000
G1 Z3.00 F300
G1 X11.00 Y147.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y144.50 F4000
G1 Z3.00 F300
G1 X11.00 Y139.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y136.50 F4000
G1 Z3.00 F300
G1 X11.00 Y131.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y128.50 F4000
G1 Z3.00 F300
G1 X11.00 Y123.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y120.50 F4000
G1 Z3.00 F300
G1 X11.00 Y115.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y112.50 F4000
G1 Z3.00 F300
G1 X11.00 Y107.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y104.50 F4000
G1 Z3.00 F300
G1 X11.00 Y99.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y96.50 F4000
G1 Z3.00 F300
G1 X11.00 Y91.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X11.00 Y88.50 F4000
G1 Z3.00 F300
G1 X11.00 Y84.50 F1200
G1 X12.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X15.00 Y84.50 F4000
G1 Z3.00 F300
G1 X20.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X23.00 Y84.50 F4000
G1 Z3.00 F300
G1 X28.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X31.00 Y84.50 F4000
G1 Z3.00 F300
G1 X36.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X39.00 Y84.50 F4000
G1 Z3.00 F300
G1 X44.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X47.00 Y84.50 F4000
G1 Z3.00 F300
G1 X52.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X55.00 Y84.50 F4000
G1 Z3.00 F300
G1 X60.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X63.00 Y84.50 F4000
G1 Z3.00 F300
G1 X68.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X71.00 Y84.50 F4000
G1 Z3.00 F300
G1 X76.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X79.00 Y84.50 F4000
G1 Z3.00 F300
G1 X84.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X87.00 Y84.50 F4000
G1 Z3.00 F300
G1 X92.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G0 X95.00 Y84.50 F4000
G1 Z3.00 F300
G1 X99.00 Y84.50 F1200
G1 Z7.00 F600 ; lift between dashes, same as between strokes
G1 Z24.00 F600
G0 X220.00 Y220.00 F4000 ; park top-right
M400
M84 X Y ; X/Y motors off (Z stays on)
M117 Outline done
