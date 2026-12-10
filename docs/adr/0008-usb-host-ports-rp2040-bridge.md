# 0008. USB host on ports B and C through an RP2040 bridge

- Status: superseded by 0011
- Date: 2026-12-07
- Requirements: F10, F12, F17, F19, N5, N9, D8, D11
- Changes: ADR 0002 (rules 5–8, the GP5–GP11 pins, PIO use), ADR 0005 (port B enable pin),
  PRD F12 (v0.8), CLAUDE.md (bridge firmware rules), the carrier-board design doc

## Context

- Ports A–C carry 3.3 V TTL serial on D+/D− (ADR 0002 rule 5). Only our own handset and a future
  GoTo unit of ours want that.
- The devices people already own are USB devices that expect the DSC to be the USB host
  (`docs/reference/serial-pinouts.md`):
  - eFinder Lite mk2: a Pi Zero 2 W in gadget mode. Its install script loads `g_serial`, and
    `Nexus_Lite_2.py` opens `/dev/ttyGS0` at 115200 and sends `:P#` to find a Nexus DSC Pro. On
    failure it tries TCP `10.0.0.1:4060` over WiFi. With no parameters, `g_serial` is CDC-ACM
    (Linux default; check on the bench).
  - USB GoTo controllers (ServoCAT Gen 3, SiTech, iOptron, Meade) and ScopeDog's TTL-to-USB
    cable: USB serial chips, FTDI, CP210x and PL2303. The Nexus DSC Pro hosts all of these.
- The owner wants the cable that powers an accessory to carry its data too, not WiFi.
- The RP2350 has one USB controller. It serves the front port as a USB device for wired BBox
  (F10) and for flashing with the box closed (F17). Making it a host would lose both: the
  bootloader is always a device, and a laptop on a port that presents Rp becomes a device too.
- TinyGo has no USB host stack. TinyUSB (MIT) has one: CDC-ACM, FTDI, CP210x, CH34x and PL2303,
  hubs, and RP2040 native or PIO-USB host ports
  ([README](https://github.com/hathach/tinyusb)).
- ADR 0002 has no spare GPIO.

## Decision

- **Port A stays TTL serial** for the handset and its dock: a direct UART from the RP2350, with no
  bridge firmware in its path. It is the main control when there is no phone.
- **Ports B and C become USB 2.0 full-speed host ports.** A Raspberry Pi RP2040 runs TinyUSB host
  in C and serves both through a two-port USB hub chip. It passes each attached serial device to
  the RP2350 as a stream.
- **The link is UART1 on GP8/GP9** (port B's UART pins), framed so that both ports' data, attach
  events and bridge status share it.
  - **Default speed: 1 Mbaud**, full duplex. Size it for the busiest direction: the sum of the
    devices' serial rates plus about 25% for framing. Two devices at 115200 need about 260 kbaud,
    so 1 Mbaud leaves about 4× headroom. LX200 itself needs 9600.
  - CDC-ACM gadgets such as the eFinder ignore their baud setting and move data at USB speed, but
    they send little. TinyUSB host fetches data only when it has buffer room, so USB bursts wait
    on the device side; bytes can be lost only on the link.
  - **Hardware flow control into the RP2350: UART1 RTS on GP11** to the RP2040's UART0 CTS
    (its GPIO2). The RP2350's UART deasserts RTS by itself when its receive FIFO fills, and the
    RP2040's UART stops at the next byte. This covers late interrupts and, above all, settings
    writes (F8): a 4 KB sector erase stalls code running from flash for tens of ms. With the
    32-byte FIFO on, the interrupt has about 320 µs at 1 Mbaud before an overrun; without it,
    about 10 µs (87 µs at 115200). To free
    GP11, port B's enable moves to GP10. The other direction has no CTS pin; the RP2040 runs C
    and keeps up with DMA. A 10 kΩ pull-up on the RTS line holds the bridge's data while the
    RP2350 boots or resets, when GP11 floats.
  - **TinyGo 0.45.0's UART needs help** (checked in `src/machine/machine_rp2_uart.go`, 2026-12-07):
    - `UARTConfig.RTS` sets the PL011's RTS-enable bit but configures the pin as a plain GPIO
      output (`PinOutput`), so the UART's RTS never reaches GP11.
    - It never sets `FEN`, so the receive FIFO is off: one holding register, drained per byte by
      the interrupt into a 128-byte ring buffer. Only the receive interrupt (`RXIM`) is enabled,
      not the receive timeout. RTS with a 1-byte register gives almost no protection.
  - **The link adapter** (TinyGo-only, a dozen lines, bench-tested) therefore:
    1. calls `UART1.Configure` at 1 Mbaud with `RTS: GP11`;
    2. sets GP11 again as `PinUART`, so the UART drives RTS;
    3. disables the UART, sets `FEN` in `UARTLCR_H`, and enables it again;
    4. enables the receive-timeout interrupt (`RTIM`) so bytes below the FIFO threshold are
       collected; TinyGo's handler drains to empty, which also clears it;
    5. sets the receive threshold (`UARTIFLS`) so RTS drops with room left for bytes in flight.
    Step 2 is a one-line fix worth offering upstream. The Pico SDK side is `uart_set_hw_flow()`.
  - **RTS guards the FIFO, not the ring buffer.** If the main loop stops reading, TinyGo's
    `Receive` drops bytes without telling anyone (it ignores `Put`'s result). The link framing
    must detect loss (a sequence number and CRC per frame) and recover, for example with
    per-port credits so the bridge never sends more than the RP2350 has room for.
  - **Future, to investigate: DMA reception on the RP2350.** A DMA channel in ring mode into a
    circular buffer would take the interrupt handler out of the receive path and allow a faster
    link. It needs a TinyGo-only adapter (TinyGo's UART has no DMA), a bench test, and a check
    that its channel doesn't clash with the CYW43 driver's. Not needed at 1 Mbaud with RTS.
- **The RP2350 keeps port power.** Each USB port keeps its TPS2553, enable and fault pin (GP10
  and GP14 for B, GP17 and GP28 for C) and its diode into the fault LED (ADR 0005). Power policy,
  one port at a time (F19), stays in the main firmware.
- **The RP2040 reads CC on ports B and C** (Rp to a 3.3 V supply, read by its GPIO) and reports
  attach over the link, so the RP2350 powers a port only after a device is seen.
- **The RP2350 can flash and reset the RP2040:** SWD on GP5/GP6 and the RP2040's RUN pin on GP7.
  The bridge image travels inside Trunnion's UF2, so one USB update covers both chips (F17). SWD
  and BOOTSEL test pads allow bench recovery.
- **Pins:** GP5, GP6, GP7 move from port C to the bridge. GP10 (was port B CC) takes port B's
  5 V enable, and GP11 becomes link RTS. No GPIO is spare. PIO2 is no longer needed for a port
  UART.
- **Bridge parts:** RP2040 (LQFN-56, LCSC C2040, JLCPCB Extended), 2 MB QSPI flash, 12 MHz
  crystal, its own 3.3 V LDO from `+5V_CORE` so it rides through dips with the core
  (ADR 0003), and the hub chip. ESD at each USB socket. The design doc picks part numbers by
  stock.
- **Hub chip: WCH CH334P** (LCSC C5373042, JLCPCB Extended, 44,114 in stock and $0.40 at 1 on
  2026-12-07), a 4-port USB 2.0 hub in QFN-16 3×3 mm; two downstream ports are unused. From the
  WCH CH334/CH335 datasheet V2.91:
  - Full-speed upstream to the RP2040 is supported (about 20 mA with full-speed devices).
  - V5 and VDD33 tied together on the bridge's 3.3 V supply, as WCH recommends for industrial
    use; 0.1 µF + 10 µF on VDD33 and 1 µF on V5.
  - A 12 MHz crystal on XI/XO (pins 2 and 1), the same part as the RP2040's. The chip has about
    16 pF of load capacitance built in. Its crystal-free mode is off by default on some packages
    and must be confirmed when ordering, so we don't rely on it.
  - Built-in USB pull-ups and pull-downs, LDO, power-on reset and 6 kV ESD on the USB pins. No
    port power switching or overcurrent sensing on the P variant; the TPS2553s cover that.
  - Runner-up: CH334R (C4154405, 27,562 in stock, $0.48). Last resort if no hub is stocked:
    RP2040 native host on port B and PIO-USB host on port C, which needs no hub but uses a core
    and a 120 MHz clock on the RP2040.
- **Bridge firmware** lives in its own top-level folder (`bridge/`), in C on the Pico SDK and
  TinyUSB, under GPL-3.0-or-later. The main firmware stays TinyGo (ADR 0001). The bridge holds
  no logic beyond USB-to-stream: device matching and protocols stay in Go.

Rejected:

- **Native RP2350 USB as host on an accessory port**, with the console moved to a TTL cable: it
  loses F10 and breaks F17 (above).
- **PIO-USB host on the RP2350:** no TinyGo support, and it costs a CPU core and the clock
  headroom the WiFi stack needs.
- **Rewriting the firmware in C:** large churn for something Phase 1 doesn't use.
- **Three USB ports with a USB handset:** the main control would depend on bridge firmware.
- **Two TTL ports and one USB:** no room for an eFinder and a USB GoTo controller together.

## Consequences

- An eFinder, a USB GoTo controller or ScopeDog's cable plugs into B or C with a stock cable and
  gets power and data. A full setup is handset on A, eFinder and GoTo on B and C.
- The ports are no longer alike. Label them on the enclosure: A "HANDSET", B and C "USB".
- Port B's handset role ends: ADR 0002 rule 5 (crossover) applies to port A only, and rule 7
  (port C like A and B) is replaced. PRD F12 needs v0.8.
- About $2.50–3 per board (RP2040, flash, two crystals, LDO, hub) plus about four Extended loading
  fees per order, against N9. The 330 Ω series resistors leave ports B and C.
- A second firmware image, in C, with its own build. CLAUDE.md needs rules for it: thin code,
  host-side tests where it has logic, licensing as for the Go firmware. The RP2350 needs an SWD
  programmer (PIO) and a link driver; both are Go with tests against fakes.
- To answer the eFinder's `:P#` probe, Trunnion has to act like a Nexus DSC Pro, or the eFinder
  firmware (GPL-3.0) gets a Trunnion mode. A firmware question, not a board one.
- A laptop plugged into B or C shows up as a power sink and draws current, but no data passes.
  The firmware can cut power if nothing enumerates within a few seconds.
- Phase 1 firmware doesn't use the ports. The E03 bring-up test needs a minimal bridge image
  and a USB serial adapter looped TX to RX on B and C.
- Revisit if no suitable hub or RP2040 is stocked at JLCPCB, if TinyGo gains USB host, or if the
  bridge proves flaky on the bench.
- Open checks before the schematic: RP2040 and flash stock and price; the eFinder's gadget class
  on the bench; whether TinyUSB can run native and PIO-USB host ports at once (only matters for
  the last-resort design).
