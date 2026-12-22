# Firmware test in a simulator (4 Dec 2026)

Runs a firmware build (.elf) on a simulated ATmega1284p (simavr) and talks to it over the serial port the way
OctoPrint does: numbered lines with checksums, the next line only after "ok", emergency commands (M108/M410) sent
ahead of the queue.

    sudo apt install simavr libsimavr-dev libelf-dev gcc-avr avr-libc
    gcc -O2 -w -o sim sim.c -lsimavr -lelf
    ./sim fw.elf t2.txt 40 9.0 M410                    # 22 long moves queued, M410 at 9.0 s, then M105/M114
    ./sim fw.elf t4.txt 30 9.0 M108 9.3 M410 11.0 M410 12.0 M410   # OctoPrint's cancel + cancel script + M790

Script lines: `@<ms>` wait until that simulated time, `#<gcode>` send as a numbered line. Arguments after the
run time are `<seconds> <gcode>` pairs sent raw at that time (emergency).

Results (4 Dec):
- 1 Dec build: after the M410 the printer never answers again (stuck redrawing the LCD inside the serial
  interrupt, waiting for moves that can't run) = OctoPrint "Too many consecutive timeouts". On the real printer
  the watchdog sometimes reboots it instead = "Should resend line 1".
- knobresume build: answers 1 s after the M410, numbered lines carry on with no error or resend, M790 / M790 S0 ok.

Quirks of simavr 1.6 handled in sim.c: UART poll-sleep off, UDRE forced (never set again after a write), bytes
caught at UDR0. The simulated endstop pins read as hit, so positions after a move toward an endstop are not real.
