# 0002. Pinout: Pico 2 W on the carrier board

- Status: accepted; checked against the RP2350 datasheet (Release 9) and Pico 2 W datasheet
  (Release 3) on 2026-12-06
- Date: 2026-12-06
- Requirements: D8, D11, D13, OQ-2, OQ-6, OQ-1, F1, F9, F10, F12, F13, F15, F17, F18, F19, N6, N7,
  U4, D7
- Revised 2026-12-06 (before first commit): third accessory port, unpopulated; every spare pin used.
- Revised 2026-12-06 after the datasheet check: PIO block placement, E9 resistor values, TP2/TP3 order,
  antenna keep-out size, 5 V input rule. No pin moved.
- ADR 0003 settles the power budget and replaces the statement below that power capacity is
  unknown on the 12 V barrel input. No pin moved.
- Revised 2026-12-06 for PRD v0.5: port C gets a second, alternate footprint, a 6P4C RS-232 jack
  for GoTo controllers such as ServoCAT, with an Argo Navis-compatible pinout (D13). Port C's CC,
  enable and fault pins take new roles on that footprint. No pin moved.
- Revised 2026-12-07 for PRD v0.6: the 6P4C RS-232 footprint on port C is removed (owner).
  Port C is USB-C only again. An RS-232 device, if it ever matters, uses a MAX3232 dongle on a
  USB-C port (D13). No pin moved.
- Revised 2026-12-07 for PRD v0.7: port C is fitted on every board (owner), since JLCPCB places
  all SMT parts (ADR 0007). Rule 7 changes; no pin moved.
- Revised 2026-12-07 for ADR 0008 and PRD v0.8: ports B and C become USB host ports, served by
  an RP2040 bridge. GP5–GP7 move from port C to the bridge (SWD and RUN), GP8/GP9 become the
  bridge link. Port B's 5 V enable moves from GP11 to GP10 so that GP11 can be UART1 RTS for the
  link (hardware flow control into the RP2350). Rules 5, 6, 7 and 8 change.
- Revised 2026-12-07 for ADR 0009 and PRD v0.11: power moves to a separate USB-C "POWER" port
  with a PD trigger on I2C0. The Pico's USB goes to its own "USB/DATA" port. GP26/GP27 no
  longer read CC and become spare. Rules 2, 4 and 7 change.
- Revised 2026-12-07 for ADR 0009 decision 8 and PRD v0.13: GP26/GP27 carry a TTL serial link
  on the POWER port's D+/D− for the D14 hub, as a PIO UART in PIO2. Rules 5 and 6 change; no
  spare GPIO again.
- Revised 2026-12-07 for ADR 0010: two INA226s on I2C0 read the barrel and the 5 V rail.
- Revised 2026-12-08 for ADR 0011 and PRD v0.14: the RP2040 bridge and port C are removed. Port
  B becomes "GOTO", a TTL serial port like port A, on a PIO2 UART (GP5/GP6) with CC on GP7. A
  Raspberry Pi Zero 2 W bay takes UART1 (GP8/GP9), its 5 V enable (GP11), a shutdown request
  (GP17) and a running line (GP28). Rules 5–8 change and rule 10 is new; still no spare GPIO.
- Revised 2026-12-08 (carrier design v1.2, open question 26): GP17's series resistor is 100 Ω,
  not 1 kΩ, because the Pi's GPIO3 has a fixed 1.8 kΩ pull-up. No pin moved.

## Context

D8 says the pinout comes from a hardware interface inventory that covers all phases, so the carrier
board needs
no respin later. That inventory is in the hardware interaction spec
(`_bmad-output/initiative-phase1-wifi-gateway/ux-hardware-interface/ux-hardware-interface.md`),
which resolves
OQ-6. Its owner decisions that shape the pins:

- The physical UI is modular. Displays, knobs, keypads and the audio buzzer live on optional smart handsets,
  not on the core, so the core needs no pins for them.
- Accessory ports (ADR 0011 since 2026-12-08, replacing ADR 0008): port A ("HANDSET") and port B
  ("GOTO") both carry 3.3 V TTL serial on their data pins, A for the handset and its dock, B for an
  open GoTo controller (ScopeDog, OnStepX). Each port has a switched, current-limited 5 V output
  sized for about 1 A, a CC detect line and its own fault flag.
- The eFinder is a Raspberry Pi Zero 2 W in a bay on the board, with a USB camera on the Pi's USB
  port. It talks LX200 to the core over a UART (ADR 0011), as the
  [eFinder Lite mk2](https://github.com/AstroKeith/eFinder_Lite_mk2) does over USB today.
- A handset on A, a GoTo controller on B and an eFinder in the bay make three accessories. Port C,
  fitted since PRD v0.7 for that third accessory, gives way to the bay (ADR 0011).
- GoTo controllers and DSCs already in the field (ServoCAT, Argo Navis, Sky Commander) use RS-232
  on a 6P4C modular jack (`docs/reference/serial-pinouts.md`). The board doesn't support them:
  those controllers are no longer sold, and newer ones are USB first. If one ever matters, a
  MAX3232 dongle on port A or B serves it (PRD D13).
- Every accessory port keeps its own fault pin (owner). A shared pin was rejected: finding the
  overloaded port would mean cutting power to healthy accessories. That uses every spare pin;
  the owner prefers that to idle pins.
- The core has a WiFi reset button and no power switch.
- The core learns what the power source offers, so it can warn when a power bank cannot feed an
  eFinder. Since ADR 0009 a PD trigger on I2C0 reports it; before, GP26/GP27 read CC.
- **No GPS on the core.** The GPS moves to the handset, so its cost lands only on observers who use
  a feature
  that needs it. The core keeps time and site as a service that any connected source can set:
  - SkySafari's "Set Time and Location" on connect, which sends the LX200 set commands;
  - a handset with its own GPS;
  - an eFinder, which has its own GPS dongle and can send the LX200 set commands;
  - the phone web page.
  SkySafari can drive a multi-star alignment without a handset: on LX200 or Alpaca, its Align button
  sends a
  sync, and the core records each sync as an alignment point.

Constraints:

- The Pico 2 W (RP2350A) exposes about 26 usable GPIO. GP23–25 and GP29 serve the CYW43439 and VSYS
  sensing.
- The RP2350 has two hardware UARTs: UART0 serves port A and UART1 the Pi bay (ADR 0011). Port
  B and the POWER port's link use PIO UARTs. There are 12 PIO state machines.
- A Pi Zero 2 W is 3.3 V logic with no 5 V tolerance. An unpowered Pi has its 3.3 V rail down,
  so any core pin driven high into it feeds that rail through the Pi's protection diodes.
- GP0–25 tolerate 5.5 V only while the 3.3 V I/O supply is up; unpowered, the limit is 3.63 V. The
  ADC pins
  (GP26–29) are not 5 V tolerant (RP2350 datasheet, Tables 1673, 1674, 1680).
- The ADC range is 0 V to about 3.3 V, with about 100 kΩ input impedance (Table 1685).
- RS-232 swings to about ±5–15 V, so it must never reach a GPIO. On the ServoCAT jack, positions 1
  (reset) and 6 (firmware loading) must stay unconnected. The pinout notes do not cover ServoCAT's
  DSC-side port; copying the Argo Navis jack makes that unnecessary to know.
- Erratum RP2350-E9 (A2 stepping, fixed in A3/A4): an input pin can leak about 120 µA and float to
  about 2.2 V.
  The internal pull-down cannot hold it low; an external pull-down of 8.2 kΩ or less can. Pull-ups
  are not
  affected. The Pico 2 W datasheet does not name the stepping fitted, so the board assumes A2
  (Appendix D.5.1).
- The module's PCB antenna keep-out is 14 mm × 9 mm at the end opposite the micro-USB, between the
  pin rows. It
  runs along module pins 18–23 and its top edge reaches pins 17 and 24 (GP13, GP18) (Pico 2 W
  datasheet §2.2.1,
  Fig. 7). Place the module at the board edge and never enclose it in metal.
- On the module's underside at the USB end: TP1 is USB ground, TP2 is D−, TP3 is D+, TP6 is BOOTSEL
  (§2.1).
- The TinyGo CYW43 driver (soypat/cyw43439) uses one state machine on PIO0, plus DMA. Raspberry Pi's
  quadrature encoder program is 24 instructions and must load at address 0, so it cannot share PIO0
  with it.

TinyGo 0.45.0 sets the UART function on whatever pins it is given and does not check them. The table
below is
checked against the RP2350 function table (§9.4, Table 677).

## Decision

Assign GPIO by board edge:

- power at the USB end,
- encoders on the right edge,
- accessory ports on the left edge,
- only slow on/off signals at the antenna end.

Port A gets UART0 and the Pi bay UART1. Port B ("GOTO") is a PIO UART in PIO2, beside the POWER
port's link; at LX200's 9600 baud it needs no hardware FIFO. All three reach the rest of the
firmware through the same port interface. The core has no GPS.

| GPIO | Module pin | Function | Notes |
| --- | --- | --- | --- |
| GP0 / GP1 | 1 / 2 | Port A TX / RX | UART0 |
| GP2 | 4 | Port A CC detect | CC1 and CC2 tied, one 33–47 kΩ pull-up to 3.3 V, so a 5.1 kΩ Rd reads well under 0.8 V; low means a device is attached |
| GP3 | 5 | Port A 5 V enable | load switch; external pull-down of 8.2 kΩ or less (E9), so the port is off at boot and in reset |
| GP4 | 6 | Port A fault | load switch fault output, open drain, pull-up |
| GP5 / GP6 | 7 / 9 | Port B (GOTO) TX / RX | PIO2 UART (ADR 0011); series resistors of 220 Ω or more ahead of the ESD clamps, so a stray RS-232 cable does no harm |
| GP7 | 10 | Port B CC detect | as port A |
| GP8 / GP9 | 11 / 12 | Pi bay TX / RX | UART1, to the Pi's RXD (GPIO15, header pin 10) and TXD (GPIO14, header pin 8); 1 kΩ series resistors; GP8 stays an input until the Pi's 5 V is on (rule 10) |
| GP10 | 14 | Port B 5 V enable | as port A, with its own pull-down of 8.2 kΩ or less |
| GP11 | 15 | Pi bay 5 V enable | load switch (ADR 0005); external pull-down of 8.2 kΩ or less, so a fitted Pi stays off until the firmware turns it on |
| GP12 / GP13 | 16 / 17 | I2C0 SDA / SCL: PD trigger, voltage sense and expansion header | the POWER port's PD trigger (ADR 0009) and two INA226s (ADR 0010) are on this bus, so pull-ups are fitted; GP13 is at the keep-out edge, route inward |
| GP14 | 19 | Port B fault | antenna end: slow signal, route inward |
| GP15 | 20 | WiFi reset button | antenna end; pull-up, active low |
| GP16 | 21 | Status LED | antenna end; PWM (F9) |
| GP17 | 22 | Pi shutdown request | antenna end: slow signal, route inward. To the Pi's GPIO3 (header pin 5, `gpio-shutdown` overlay, active low) through 100 Ω, not 1 kΩ: the Pi's fixed 1.8 kΩ pull-up on GPIO3 would hold a 1 kΩ path at about 1.2 V, too high to read low; open drain only: driven low or left an input, never driven high (rule 10) |
| GP18 / GP19 | 24 / 25 | Azimuth encoder A / B | PIO1, consecutive pair (F1); GP18 is at the keep-out edge, route inward |
| GP20 / GP21 | 26 / 27 | Altitude encoder A / B | PIO1, consecutive pair (F1) |
| GP22 | 29 | Power-bank keep-alive MOSFET | near the 5 V input (F15) |
| GP26 / GP27 | 31 / 32 | POWER port link TX (D+) / RX (D−) | PIO2 UART for the D14 hub (ADR 0009 decision 8); not 5 V tolerant, so series resistors and ESD clamps; GP26 stays an input until a hub says hello |
| GP28 | 34 | Pi running | digital input from the Pi's GPIO26 (header pin 37, `gpio-poweroff` overlay with `active_low`, so high while the Pi runs, low once it halts) through 1 kΩ; external pull-down of 8.2 kΩ or less, so an absent or unpowered Pi reads low |
| GP23–25, GP29 | — | not available | CYW43439 and VSYS sensing |

PIO use, by block, because instruction memory is the limit, not state machines:

- PIO0: the CYW43 driver (1 state machine), alone.
- PIO1: both encoders (2 state machines, one shared 24-instruction program).
- PIO2: port B's UART (2 state machines, ADR 0011) and the POWER port's UART for the D14 hub
  (2 state machines, ADR 0009). Both use the same TX and RX programs, loaded once.

That is 5 of 12 state machines in normal running, or 7 with the hub link.

Carrier board rules that come with this pinout:

1. Keep copper and parts out of the 14 mm × 9 mm keep-out at the antenna end, and put the module at
   the board
   edge. No metal around the antenna. Encoder jacks and cables stay on the right edge, away from
   that end.
2. Route USB D− from TP2, D+ from TP3 and USB ground from TP1, and BOOTSEL from TP6, to the box's
   "USB/DATA" USB-C port at the USB end. Power comes in on a separate "POWER" USB-C port
   (ADR 0009); USB/DATA VBUS also feeds the 5 V rail through an ideal diode.
   Flashing and the USB console (F10, F17) then work without opening the enclosure, while
   another source powers the box.
3. No 5 V signal may reach any GPIO directly. The 5 V tolerance of GP0–25 holds only while 3.3 V is
   up, and
   GP26–29 have none. Encoder lines get a level shifter, or series resistors with clamps to 3.3 V,
   plus the RC
   filter; the PRD's hardware table describes the input protection.
4. The POWER port's CC lines belong to the PD trigger alone: no ADC, resistor or capacitor on
   them, since PD signals over CC (ADR 0009). USB/DATA carries 5.1 kΩ Rd on each CC line.
5. Port A gets a USB-C crossover rule: the core transmits on D+ and receives on D-. A handset
   receives on D+ and transmits on D-. The handset link spec must state this. Port B (GOTO,
   GP5 on D+, GP6 on D-) and the POWER port's data pins (GP26 on D+, GP27 on D-) follow the same
   rule (ADR 0009, ADR 0011). The manual gives the GoTo cable wiring.
6. Ports A and B and the POWER port's data pins have series resistors and ESD protection on TX
   and RX; port B's are 220 Ω or more, like the encoder inputs (rule 9). Both accessory ports
   and the Pi bay have a current-limited load switch on 5 V (ADR 0005).
7. Both ports are fitted; the Pi bay's 2×20 header is fitted by the builder (ADR 0007). Each 5 V
   enable has a pull-down, so an idle port or bay is off. One enclosure, with port openings
   labelled A "HANDSET" and B "GOTO" (ADR 0011), "POWER" and "USB/DATA" at the USB end
   (ADR 0009), and an opening for the camera cable to the Pi's USB port.
8. Every pull-down that must hold a pin low is external and 8.2 kΩ or less (E9). The firmware drives
   every port
   enable low early in boot, before it enables any input on those pins. The Pi running input
   (GP28) has one too, so an absent Pi reads as stopped.
9. The encoder jacks are 8P8C (owner). A 6P4C phone-style plug fits an 8P8C jack and touches
   contacts 2–7, so label the jacks on the enclosure. Each encoder line has a 220 Ω series
   resistor ahead of its ESD clamp, so a stray RS-232 cable there does no harm (ADR 0006).
10. The Pi bay (ADR 0011): a 2×20 female header for a Pi Zero 2 W or 2 WH, mounted face down,
    outside the antenna keep-out, with the Pi's micro-USB OTG port toward the enclosure wall.
    The core feeds header pins 2 and 4 from the bay's load switch and grounds every ground pin.
    The Pi's 3.3 V pins (1, 17) stay unconnected: the two 3.3 V rails are never joined. No core
    pin may drive high into an unpowered Pi: GP8, GP9 and GP28 have 1 kΩ series resistors, GP8
    stays an input until the Pi's 5 V is on, and GP17 is open drain through 100 Ω, using the
    Pi's own 1.8 kΩ pull-up on GPIO3 (1 kΩ there would leave GPIO3 at about 1.2 V when pulled
    low). The firmware asks the Pi to shut down, waits for GP28 to fall (or a timeout), and
    only then turns the bay's 5 V off.

## Consequences

- No pins are needed for any display, knob, keypad or buzzer. Later phases add handsets, not board revisions.
- There are no spare GPIO. GP26 and GP27, freed by ADR 0009, carry the POWER port's hub link.
  The eight pins the bridge and port C freed (GP5–GP9, GP11, GP17, GP28) serve port B's UART and
  CC and the Pi bay (ADR 0011). The Pi bay's fault flag has no pin; it lights the fault LED only,
  and the firmware sees a Pi that never raises GP28. A new input means a
  revision of this ADR, sharing a fault pin (and accepting the power cycling), or an I2C
  expander on the expansion header. Analog readings go the same way: the barrel input voltage
  and the 5 V rail are read by two INA226s on I2C0 (ADR 0010), not by ADC pins. I2C0 carries
  the PD trigger and both INA226s on the board, so header sensors must avoid their addresses.
- Removing the bridge and port C saves about $4.05 a board and four Extended loading fees
  (ADR 0011). A Phase 1 box has two unused ports and an empty bay.
- A GoTo accessory brings its own motor power. It never draws motor current through a port, and may
  power the
  core through the 12 V input.
- RS-232 controllers (ServoCAT, Argo Navis, Sky Commander) are not supported. A MAX3232 dongle
  on port A or B is the fallback for that corner case (PRD D13); it needs no pin and no board
  change.
- The core has no battery-backed clock or GPS, so it starts every session without time or site.
  Anything that
  needs them waits for a source, and the status LED and web page say so. F13 (GPS) moves from the
  core to the
  handset; John records it.
- LX200 becomes a key protocol: the eFinder speaks it, and so does SkySafari for handset-less
  alignment and for
  time and site. John weighs this against Alpaca-first (OQ-1).
- Bench checks before relying on SkySafari for alignment:
  1. SkySafari may also apply its own local offset within 10° of the last align target, which would
     correct
     twice;
  2. a sync carries no "start new alignment" signal, so the core needs a rule, for example the first
     sync after
     power-up starts a new alignment and the core keeps the last N points;
  3. whether SkySafari's native Alpaca connection writes site and time as its LX200 connection does.
- The power budget changes. An eFinder draws about 1 A, which breaks N6's 200 mA average on its own.
  N6 must
  become the core's own draw, with accessory power counted separately. On the 12 V barrel input (N7)
  there is no
  CC line to read, so the core reports the power bank's capacity as unknown.
- The PRD's single 4-pin latching accessory port (F12, hardware table), its GPS module, and the line
  "D8
  confirms the allocation" are superseded by the two USB-C ports and the handset GPS. John records
  that in the
  PRDs.
- Revisit this ADR if any of these happen:
  - TinyGo's CYW43 driver needs more PIO or pins;
  - any new pin is needed;
  - GoTo is taken up, and the accessory's link needs more than a serial port;
  - the integrated eFinder needs more Pi signals than the UART, shutdown and running lines.
