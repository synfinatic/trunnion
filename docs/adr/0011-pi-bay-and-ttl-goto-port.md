# 0011. Pi Zero 2 W bay and a TTL GoTo port in place of the USB bridge

- Status: accepted
- Date: 2026-12-08 (accepted 2026-12-09)
- Requirements: F12, F19, N6, N7, N9, U4, D7, D11, D13
- Supersedes: ADR 0008
- Changes: ADR 0002 (GP5–GP11, GP17, GP28, PIO2, rules 5–7), ADR 0005 (port C removed),
  PRD v0.14 (F12, F19, D4, D7, D11, D13, hardware table), CLAUDE.md (bridge rules), the
  carrier-board design doc

## Context

- ADR 0008 put an RP2040 and a CH334P hub on the board so ports B and C could host USB serial
  devices. It needed two ports so an eFinder and a USB GoTo controller could be plugged in
  together.
- The eFinder Lite mk2 is a Raspberry Pi Zero 2 W in its own box with its own display and
  controls. Putting the same Pi inside Trunnion's box saves that box and its supply, keeps the
  eFinder's power on a short internal run, and leaves only the camera on a long cable
  (owner, 2026-12-08).
- The Pi's camera ribbon can't reach from the rocker box to the tube, so the integrated eFinder
  uses a USB camera on the Pi's USB port, such as a ZWO ASI120MM-S or ASI120MM Mini, which many
  observers already own. The Pi's only USB controller then belongs to the camera, so the Pi can't
  also host GoTo devices.
- The USB GoTo controllers ADR 0008 served are gone or not worth supporting:
  - ServoCAT is no longer sold (PRD v0.6).
  - SiTech is still sold but depends on end-of-life JR Kerr chips, whose maker has closed; a few
    are left at Jameco on closeout (owner, 2026-12-08).
- The open GoTo systems that are available both talk 3.3 V TTL serial:
  - **ScopeDog mk3** ([AstroKeith/ScopeDog64](https://github.com/AstroKeith/ScopeDog64),
    GPL-3.0) is a Raspberry Pi 4 or 5. `usbAssign.py` opens the Pi's own UART (`/dev/ttyS0` on a
    Pi 4, `/dev/ttyAMA3` otherwise); `Nexus_64.py` talks LX200 at 9600 baud. Its wiring diagram
    shows two links from the Pi's GPIO: a MAX3232 to the Nexus serial port (RS-232) and a
    TTL-to-USB module to the Nexus USB port. A DIY builder leaves the module out and wires the
    3.3 V side to Trunnion. ScopeDog's 6-pin "Nexus Serial port" socket is on the MAX3232 side
    and carries RS-232, so it must not be used. It asks for `:P#`/`:U#`, `:GR#`/`:GD#`, the
    target `:Gr#`/`:Gd#`, `:GW#`, time and site, and sends `:Sr`, `:Sd`, `:MS#` and `:CM#`. With
    no cable it tries TCP `10.0.0.1:4060`, Trunnion's default address (F5).
  - **OnStepX** ([hjd1964/OnStepX](https://github.com/hjd1964/OnStepX), GPL-3.0) runs on a
    Teensy 4.x or an ESP32, both 3.3 V and not 5 V tolerant. `Config.h` has five command ports,
    `SERIAL_A`–`SERIAL_E`, each set to a baud rate or OFF; on MaxPCB4, `SERIAL_C` is Serial1 on
    pins 0/1 and off by default. No flow control. OnStep is the LX200 server, so Trunnion is the
    client.
- The remaining USB host users have another path: Sky-Watcher SynScan kits have WiFi, and an
  external eFinder Lite tries TCP `10.0.0.1:4060` when its USB link fails (ADR 0008).
- There is no Pi Zero 2 without wireless (Raspberry Pi's Zero documentation). The original
  non-W Zero has one ARM11 core, too slow for plate solving.

## Decision

Drop the RP2040, the hub, their crystals and flash, and port C. Fit a Raspberry Pi Zero 2 W bay
on a 2×20 header, linked to the RP2350 by a 3.3 V UART, and turn port B into a TTL serial GoTo
port like port A.

- **Ports.** Port A stays "HANDSET" (TTL, UART0). Port B becomes "GOTO": USB-C carrying 3.3 V
  TTL serial on D+/D−, with port A's crossover rule, series resistors and ESD clamps, CC detect,
  and its switched 5 V and fault flag kept. Port C and its socket, TPS2553 and ESD array go.
  The box has four USB-C openings: POWER, USB/DATA, HANDSET and GOTO.
- **RS-232 guard on GOTO.** A ScopeDog or RS-232 cable in the wrong socket puts ±12 V on a pin.
  GOTO's series resistors are sized like the encoder inputs' 220 Ω, so the clamps survive it.
- **Pi bay.** A 2×20 female header that the builder fits (ADR 0007), taking a Pi Zero 2 W or
  2 WH face down. The Pi gets:
  - UART on its GPIO14/15 (header pins 8/10) to the RP2350;
  - 5 V on header pins 2/4 through a TPS2553 sized for about 1.2 A, with the enable on the
    RP2350 and the fault into the fault LED (ADR 0005), so a fitted Pi draws nothing until the
    firmware turns it on. The TPS2553 blocks reverse current, so a cable in the Pi's own power
    socket can't feed the rail;
  - a shutdown request from the RP2350 to the Pi's GPIO3 (header pin 5, `gpio-shutdown`), and a
    "Pi running" line back (`gpio-poweroff`), so the firmware can stop the Pi cleanly before it
    cuts its power.
- **The Pi's radio is turned off** (`disable-wifi` and `disable-bt` overlays) in the image we
  document. Trunnion's Pico 2 W is the only radio in the box.
- **Camera.** The camera plugs into the Pi's USB OTG port through an opening in the enclosure.
  The Pi is placed so that port faces the enclosure wall.
- **Power.** The Pi and camera count as the eFinder's 1.0 A in F19. The bridge's ~50 mA leaves
  the core's own draw (N6).
- **Pins** (ADR 0002 holds the final table and series resistors; these are the pins the bridge
  and port C free):

  | Pins | Use |
  | --- | --- |
  | GP8 / GP9 | UART1 TX / RX to the Pi (hardware FIFO for the busier link) |
  | GP5 / GP6 | GOTO TX / RX, PIO2 UART alongside the POWER link's (4 state machines) |
  | GP7 | GOTO CC detect |
  | GP10 / GP14 | GOTO 5 V enable / fault (unchanged from port B) |
  | GP11 | Pi 5 V enable, pull-down of 8.2 kΩ or less (E9) |
  | GP17 | Pi shutdown request to GPIO3 (slow signal at the antenna end; 100 Ω series, ADR 0002) |
  | GP28 | Pi running (input; not 5 V tolerant, and the Pi is 3.3 V) |

  [ASSUMPTION: GOTO at 9600 baud fits a PIO UART; which link gets UART1 is the architect's call.]
- **SD card wear.** There is no power switch (F18), so the Pi will lose power without warning.
  The Pi image we document must run with a read-only root filesystem (overlay); the shutdown
  line covers only the times the firmware turns the Pi off.

Rejected:

- **Keep the RP2040 with one USB host port, no hub (option A):** saves only about $1.45–1.86 a
  board, and its one port would serve no GoTo system that is both available and open.
- **The Pi as USB host for the camera and a GoTo port (option B):** makes GoTo depend on a Linux
  box that boots in about 30 s, and keeps the hub.
- **Keep ADR 0008 and add the Pi bay (option C):** the most flexible and the dearest; the second
  USB port would have nothing left to serve.
- **The Pi in USB gadget mode on a hub port, as the eFinder Lite runs today:** the Pi's one USB
  controller is needed as host for the camera.
- **A 6P6C jack for GOTO to match ScopeDog's socket:** that socket carries RS-232, and a
  matching jack invites the wrong cable.

## Consequences

- Saves about $4.05 a board in parts and four Extended loading fees ($12.28 an order): about
  $6.50 a board at 5 boards and $4.87 at 15, before the Pi bay's header, TPS2553 and passives
  (about $0.50–1, [ASSUMPTION: header and passive prices not yet looked up]). The Pi (about $15)
  is the user's purchase.
- No second firmware image: `bridge/`, the RP2040 SWD programmer, the framed link and its fuzz
  target all go, and the CLAUDE.md bridge section is removed.
- Nothing USB can plug into the core except a laptop on USB/DATA. A future USB-only accessory
  needs a dongle or a new board. An RS-232 device uses the D13 MAX3232 dongle on GOTO or HANDSET.
- An eFinder Lite mk2 owner can move its Pi into the bay if they switch to a USB camera, or
  keep it outside on WiFi through an LX200 server on TCP 4060 (F11).
- Integrated eFinder software, either AstroKeith's (GPL-3.0) changed to use the Pi UART or our
  own, is Phase 3 work and not decided here. ADR 0008's note stands: to answer `:P#`, Trunnion
  acts like a Nexus DSC Pro, or the eFinder gets a Trunnion mode.
- No GoTo system has a stock cable. ScopeDog builders wire its Pi UART (before the MAX3232) to a
  USB-C plug; OnStep builders wire a spare `SERIAL_x` port. The manual gives both wirings and
  says never to use ScopeDog's 6-pin socket.
- Trunnion's LX200 server (D10) must include ScopeDog's needs: target `:Gr#`/`:Gd#` and `:GW#`.
- The board and enclosure get bigger to hold a 65 × 30 mm Pi. The Pi sits away from the Pico
  antenna keep-out.
- Revisit if a USB-only GoTo controller people want comes on the market, or if the eFinder needs
  more than a Pi Zero 2 W can give.
- Open checks: the Pi Zero 2 W with an ASI120MM-S and the solver, current at 5 V (F19 assumes
  1.0 A); whether the bay needs any extra Pi signals; which link gets UART1.
