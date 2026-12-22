; TOOL CHANGE TEST: port(s) 1, 2, 3, 4, random order of 20 pick-ups: 2, 1, 2, 3, 4, 2, 1, 4, 3, 2, 3, 1, 3, 1, 4, 2, 3, 1, 3, 2, station moves at 50 % of their speed
; settings tools 69883f7d
; AUTOMATIC TOOL CHANGES: the head must be EMPTY (all tools in the station) when this starts
; NO HOMING: only for a printer that is already homed
G21
G90
G1 Z50.00 F600 ; bed well down first
G28 X Y ; re-home X/Y (head empty)
; ===== TEST 1/20: slot 2 (Green), pick-up 1 of 6 =====
; >>> TOOL pick 2: pick up the tool in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X60.75 F4000 ; opposite port 2
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X82.75 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 2: put the tool back in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X82.75 F4000 ; opposite port 2's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X60.75 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 2/20: slot 1 (Blue), pick-up 1 of 5 =====
; >>> TOOL pick 1: pick up the tool in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X3.25 F4000 ; opposite port 1
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X-18.75 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
G0 X0.00 F4000 ; back inside X 0-220 (still clear of the station)
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 1: put the tool back in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X-18.75 F4000 ; opposite port 1's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X3.25 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 3/20: slot 2 (Green), pick-up 2 of 6 =====
; >>> TOOL pick 2: pick up the tool in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X60.75 F4000 ; opposite port 2
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X82.75 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 2: put the tool back in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X82.75 F4000 ; opposite port 2's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X60.75 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 4/20: slot 3 (Red), pick-up 1 of 6 =====
; >>> TOOL pick 3: pick up the tool in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X140.50 F4000 ; opposite port 3
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X118.50 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 3: put the tool back in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X118.50 F4000 ; opposite port 3's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X140.50 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 5/20: slot 4 (Black), pick-up 1 of 3 =====
; >>> TOOL pick 4: pick up the tool in slot 4 (Black)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X198.00 F4000 ; opposite port 4
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X220.00 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 4: put the tool back in slot 4 (Black)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X220.00 F4000 ; opposite port 4's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X198.00 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 6/20: slot 2 (Green), pick-up 3 of 6 =====
; >>> TOOL pick 2: pick up the tool in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X60.75 F4000 ; opposite port 2
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X82.75 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 2: put the tool back in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X82.75 F4000 ; opposite port 2's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X60.75 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 7/20: slot 1 (Blue), pick-up 2 of 5 =====
; >>> TOOL pick 1: pick up the tool in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X3.25 F4000 ; opposite port 1
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X-18.75 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
G0 X0.00 F4000 ; back inside X 0-220 (still clear of the station)
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 1: put the tool back in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X-18.75 F4000 ; opposite port 1's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X3.25 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 8/20: slot 4 (Black), pick-up 2 of 3 =====
; >>> TOOL pick 4: pick up the tool in slot 4 (Black)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X198.00 F4000 ; opposite port 4
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X220.00 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 4: put the tool back in slot 4 (Black)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X220.00 F4000 ; opposite port 4's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X198.00 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 9/20: slot 3 (Red), pick-up 2 of 6 =====
; >>> TOOL pick 3: pick up the tool in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X140.50 F4000 ; opposite port 3
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X118.50 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 3: put the tool back in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X118.50 F4000 ; opposite port 3's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X140.50 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 10/20: slot 2 (Green), pick-up 4 of 6 =====
; >>> TOOL pick 2: pick up the tool in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X60.75 F4000 ; opposite port 2
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X82.75 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 2: put the tool back in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X82.75 F4000 ; opposite port 2's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X60.75 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 11/20: slot 3 (Red), pick-up 3 of 6 =====
; >>> TOOL pick 3: pick up the tool in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X140.50 F4000 ; opposite port 3
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X118.50 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 3: put the tool back in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X118.50 F4000 ; opposite port 3's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X140.50 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 12/20: slot 1 (Blue), pick-up 3 of 5 =====
; >>> TOOL pick 1: pick up the tool in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X3.25 F4000 ; opposite port 1
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X-18.75 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
G0 X0.00 F4000 ; back inside X 0-220 (still clear of the station)
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 1: put the tool back in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X-18.75 F4000 ; opposite port 1's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X3.25 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 13/20: slot 3 (Red), pick-up 4 of 6 =====
; >>> TOOL pick 3: pick up the tool in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X140.50 F4000 ; opposite port 3
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X118.50 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 3: put the tool back in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X118.50 F4000 ; opposite port 3's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X140.50 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 14/20: slot 1 (Blue), pick-up 4 of 5 =====
; >>> TOOL pick 1: pick up the tool in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X3.25 F4000 ; opposite port 1
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X-18.75 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
G0 X0.00 F4000 ; back inside X 0-220 (still clear of the station)
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 1: put the tool back in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X-18.75 F4000 ; opposite port 1's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X3.25 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 15/20: slot 4 (Black), pick-up 3 of 3 =====
; >>> TOOL pick 4: pick up the tool in slot 4 (Black)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X198.00 F4000 ; opposite port 4
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X220.00 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 4: put the tool back in slot 4 (Black)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X220.00 F4000 ; opposite port 4's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X198.00 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 16/20: slot 2 (Green), pick-up 5 of 6 =====
; >>> TOOL pick 2: pick up the tool in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X60.75 F4000 ; opposite port 2
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X82.75 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 2: put the tool back in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X82.75 F4000 ; opposite port 2's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X60.75 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 17/20: slot 3 (Red), pick-up 5 of 6 =====
; >>> TOOL pick 3: pick up the tool in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X140.50 F4000 ; opposite port 3
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X118.50 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 3: put the tool back in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X118.50 F4000 ; opposite port 3's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X140.50 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 18/20: slot 1 (Blue), pick-up 5 of 5 =====
; >>> TOOL pick 1: pick up the tool in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X3.25 F4000 ; opposite port 1
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X-18.75 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
G0 X0.00 F4000 ; back inside X 0-220 (still clear of the station)
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 1: put the tool back in slot 1 (Blue)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S0 ; soft endstops off: this slot's moves go outside X 0-220
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X-18.75 F4000 ; opposite port 1's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X3.25 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M211 S1 ; soft endstops back on
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 19/20: slot 3 (Red), pick-up 6 of 6 =====
; >>> TOOL pick 3: pick up the tool in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X140.50 F4000 ; opposite port 3
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X118.50 F450 ; slide left 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 3: put the tool back in slot 3 (Red)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X118.50 F4000 ; opposite port 3's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X140.50 F450 ; slide right 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; ===== TEST 20/20: slot 2 (Green), pick-up 6 of 6 =====
; >>> TOOL pick 2: pick up the tool in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station
G0 X60.75 F4000 ; opposite port 2
G1 Y13.00 F4000
G1 Y0.00 F300 ; onto the tool: the magnets snap on, the cones seat
M400
G4 P300
G1 X82.75 F450 ; slide right 22 mm out of the port
G1 Y13.00 F450 ; back out of the window
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
; >>> TOOL park 2: put the tool back in slot 2 (Green)
M400
M220 B ; save the speed override
M220 S100 ; tool moves at their real speed
G90
M211 S1 ; soft endstops on (they may still be off after a Go to entrance outside X 0-220)
G1 Z50.00 F600 ; bed well down
G0 Y70.00 F4000 ; in front of the station, hook clear of the parked tools
G0 X82.75 F4000 ; opposite port 2's window
G1 Y13.00 F4000
G1 Y0.00 F300 ; hook through the window
G1 X60.75 F450 ; slide left 22 mm to the end stop
M400
G4 P300
G1 Y13.00 F450 ; back off: the lips hold the hook, the magnets let go
G0 Y70.00 F4000
M400
M220 R ; restore the speed override
; <<< TOOL
G1 Z50.00 F600
G0 X220.00 Y220.00 F4000 ; park top-right
M400
M84 X Y ; X/Y motors off (Z stays on)
M117 Tool test done
