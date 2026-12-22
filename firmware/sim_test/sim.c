// Run a Marlin build in simavr: feed G-code over UART0 like OctoPrint, record what the printer answers.
// usage: sim fw.elf script.txt
// script lines:  "@<ms>"            wait until simulated time >= previous mark + ms
//                "#<text>"          send <text> as an OctoPrint numbered line (N.. *checksum)
//                "!<text>"          send <text> raw (no line number), e.g. emergency M410
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "simavr/sim_avr.h"
#include "simavr/sim_elf.h"
#include "simavr/avr_uart.h"
#include "simavr/avr_ioport.h"

static avr_t *avr;
static char outbuf[1 << 20]; static int outlen = 0;
static double tnow() { return (double)avr->cycle / avr->frequency; }
static char line[256]; static int llen = 0; static int pending = 0;

static void uart_out(struct avr_irq_t *irq, uint32_t v, void *p);
static void udr_w(struct avr_t *a, avr_io_addr_t addr, uint8_t v, void *p) { a->data[addr] = v; uart_out(NULL, v, NULL); }
static void uart_out(struct avr_irq_t *irq, uint32_t v, void *p) {
    if (outlen < (int)sizeof(outbuf) - 1) outbuf[outlen++] = (char)v;
    if (v == '\n') { line[llen] = 0; printf("[%8.3f] < %s\n", tnow(), line); if (!strncmp(line, "ok", 2) && pending > 0) pending--; llen = 0; }
    else if (v != '\r' && llen < 250) line[llen++] = (char)v;
}

static char sendq[1 << 16]; static int sq_head = 0, sq_tail = 0;
static int xon = 1;
static void xon_h(struct avr_irq_t *irq, uint32_t v, void *p) { xon = 1; }
static void xoff_h(struct avr_irq_t *irq, uint32_t v, void *p) { xon = 0; }
static void enqueue(const char *s) { while (*s) { sendq[sq_tail++ & 0xffff] = *s++; } }

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    elf_firmware_t f = {{0}};
    if (elf_read_firmware(argv[1], &f)) { fprintf(stderr, "elf?\n"); return 1; }
    strcpy(f.mmcu, "atmega1284p"); f.frequency = 16000000;
    avr = avr_make_mcu_by_name(f.mmcu);
    avr_init(avr); avr_load_firmware(avr, &f);
    uint32_t flags = 0;
    avr_ioctl(avr, AVR_IOCTL_UART_GET_FLAGS('0'), &flags);
    flags &= ~(AVR_UART_FLAG_STDIO | AVR_UART_FLAG_POLL_SLEEP);
    avr_ioctl(avr, AVR_IOCTL_UART_SET_FLAGS('0'), &flags);
    avr_register_io_write(avr, 0xC6, udr_w, NULL);
    avr_irq_register_notify(avr_io_getirq(avr, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_OUT_XON), xon_h, NULL);
    avr_irq_register_notify(avr_io_getirq(avr, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_OUT_XOFF), xoff_h, NULL);
    for (int b = 2; b <= 4; b++)   // PC2..PC4 = X/Y/Z endstops (Melzi): hold them LOW = open (not hit)
        avr_raise_irq(avr_io_getirq(avr, AVR_IOCTL_IOPORT_GETIRQ('C'), b), 1);
    avr_irq_t *in = avr_io_getirq(avr, AVR_IOCTL_UART_GETIRQ('0'), UART_IRQ_INPUT);

    FILE *sc = fopen(argv[2], "r"); char sl[256]; double mark = 0, wait_until = 0; long N = 0;
    uint64_t next_byte = 0; const uint64_t byte_cycles = 16000000 / 11520;  // 115200 baud
    double tmax = argc > 3 ? atof(argv[3]) : 30;
    int script_done = 0, have = 0;
    double raw_t[16]; char raw_txt[16][64]; int raw_sent[16] = {0}, nraw = 0;
    for (int k = 4; k + 1 < argc && nraw < 16; k += 2) { raw_t[nraw] = atof(argv[k]); strncpy(raw_txt[nraw], argv[k + 1], 63); raw_txt[nraw][63] = 0; nraw++; }
    double lastp = 0;
    while (tnow() < tmax) {
        if (tnow() - lastp >= 0.5) { lastp = tnow(); fprintf(stderr, "t=%.1f pc=%04x\n", lastp, avr->pc); }
        avr->data[0xC0] |= 0x20;   // UDRE: simavr 1.6 never sets it back after a write
        int st = avr_run(avr);
        if (st == cpu_Done || st == cpu_Crashed) { printf("[%8.3f] CPU %s\n", tnow(), st == cpu_Done ? "done" : "CRASHED"); break; }
        // script
        while (!script_done && sq_head == sq_tail) {
            if (!have) { if (!fgets(sl, sizeof sl, sc)) { script_done = 1; break; } sl[strcspn(sl, "\r\n")] = 0; have = 1; }
            if (sl[0] == '@') { wait_until = atof(sl + 1) / 1000.0; have = 0; continue; }
            if (tnow() < wait_until) break;
            if (sl[0] == '#') {
                if (pending) break;
                char body[256], full[300]; snprintf(body, sizeof body, "N%ld %s", ++N, sl + 1);
                if (strstr(sl + 1, "M110")) N = 0;
                uint8_t cs = 0; for (char *c = body; *c; c++) cs ^= (uint8_t)*c;
                snprintf(full, sizeof full, "%s*%u\n", body, cs); enqueue(full); pending = 1;
                printf("[%8.3f] > %s", tnow(), full);
            } else if (sl[0] == '!' && 0) { char full[300]; snprintf(full, sizeof full, "%s\n", sl + 1); enqueue(full); printf("[%8.3f] > (raw) %s", tnow(), full); }
            have = 0;
        }
        for (int r = 0; r < nraw; r++) if (!raw_sent[r] && tnow() >= raw_t[r]) {
            raw_sent[r] = 1; char full[300]; snprintf(full, sizeof full, "%s\n", raw_txt[r]);
            // jump the queue: put it in front of whatever is waiting
            int n = strlen(full); for (int k = n - 1; k >= 0; k--) sendq[--sq_head & 0xffff] = full[k];
            printf("[%8.3f] > (emergency) %s", tnow(), full);
        }
        // feed bytes at line speed when the UART can take them
        if (sq_head != sq_tail && avr->cycle >= next_byte && xon) {
            avr_raise_irq(in, (uint8_t)sendq[sq_head++ & 0xffff]);
            next_byte = avr->cycle + byte_cycles;
        }
    }
    printf("[%8.3f] END\n", tnow());
    return 0;
}
