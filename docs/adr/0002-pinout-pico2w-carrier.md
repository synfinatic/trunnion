# 0002. Pinout: Pico 2 W on the carrier board

- Status: accepted; checked against the RP2350 datasheet (Release 9) and Pico 2 W datasheet
  (Release 3) on 2026-12-06
- Date: 2026-12-06
- Requirements: D8, D11, D13, OQ-2, OQ-6, OQ-1, F1, F9, F10, F12, F13, F15, F17, F18, F19, N6, N7
- Revised 2026-12-06 (before first commit): third accessory port, unpopulated; every spare pin used.
- Revised 2026-12-06 after the datasheet check: PIO block placement, E9 resistor values, TP2/TP3 order,
  antenna keep-out size, 5 V input rule. No pin moved.
- ADR 0003 settles the power budget and replaces the statement below that power capacity is
  unknown on the 12 V barrel input. No pin moved.
- Revised 2026-12-06 for PRD v0.5: port C gets a second, alternate footprint, a 6P4C RS-232 jack
  for GoTo controllers such as ServoCAT, with an Argo Navis-compatible pinout (D13). Port C's CC,
  enable and fault pins take new roles on that footprint. No pin moved.

## Context

D8 says the pinout comes from a hardware interface inventory that covers all phases, so the carrier
board needs
no respin later. That inventory is in the hardware interaction spec
(`_bmad-output/initiative-phase1-wifi-gateway/ux-hardware-interface/ux-hardware-interface.md`),
which resolves
OQ-6. Its owner decisions that shape the pins:

- The physical UI is modular. Displays, knobs, keypads and the audio buzzer live on optional smart handsets,
  not on the core, so the core needs no pins for them.
- Two identical USB-C accessory ports carry serial, not USB: 5 V, GND, TX and RX on the data pins.
  Either port
  takes a handset or an eFinder. Each has a switched, current-limited 5 V output sized for about 1
  A, a CC
  detect line and its own fault flag.
- The eFinder ([eFinder Lite mk2](https://github.com/AstroKeith/eFinder_Lite_mk2)) talks LX200 and connects
  through an accessory port.
- A third accessory port, C, is laid out on the board but left unpopulated: its socket and parts are
  not fitted at
  assembly. It is there for a GoTo motor accessory, which the owner deferred. A handset, an eFinder
  and a GoTo
  unit make three accessories, and adding a port later would mean a new board.
- GoTo controllers and DSCs already in the field (ServoCAT, Argo Navis, Sky Commander) all use
  RS-232 on a 6P4C modular jack (`docs/reference/serial-pinouts.md`). So port C can also be fitted
  with such a jack, letting Trunnion stand in for the DSC behind a ServoCAT (PRD D11) with no
  USB-to-serial adapter. The owner publishes the jack pinout, and users make or buy cables (D13).
- Every port keeps its own fault pin (owner). A shared pin was rejected: finding the overloaded port
  would mean
  cutting power to healthy accessories. That uses every spare pin; the owner prefers that to idle pins.
- The core has a WiFi reset button and no power switch.
- The power input's CC lines are read, so the core can warn when a power bank cannot feed an eFinder.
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
- The RP2350 has two hardware UARTs, one for each of ports A and B. Port C uses a PIO UART. There
  are 12 PIO
  state machines.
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

Ports A and B get hardware UARTs. Port C gets a PIO UART; it behaves the same to the rest of the
firmware, behind
the same port interface. The core has no GPS.

Port C has two alternate footprints on the same pins, and at most one is fitted:

- **USB-C (TTL):** works like ports A and B, with a load switch, CC detect and fault flag.
- **6P4C (RS-232):** a 6P4C jack behind a one-driver, one-receiver 3.3 V RS-232 transceiver with
  auto-shutdown (MAX3221E class: FORCEOFF input, INVALID output, ±15 kV ESD on the RS-232 pins). No
  load switch and no 5 V on the jack.

On the 6P4C footprint, port C's three control pins take new roles. No pin is added:

- GP7 reads the transceiver's INVALID output, which goes high when a powered RS-232 device drives
  the receiver input. That is "device attached", with the opposite polarity to CC detect.
- GP17 drives FORCEOFF (active low). Its 8.2 kΩ pull-down keeps the transceiver off at boot and
  while the port is idle, which saves power (N6).
- GP28 is not used.

The hardware-facts file says which footprint is fitted.

| GPIO | Module pin | Function | Notes |
| --- | --- | --- | --- |
| GP0 / GP1 | 1 / 2 | Port A TX / RX | UART0 |
| GP2 | 4 | Port A CC detect | CC1 and CC2 tied, one 33–47 kΩ pull-up to 3.3 V, so a 5.1 kΩ Rd reads well under 0.8 V; low means a device is attached |
| GP3 | 5 | Port A 5 V enable | load switch; external pull-down of 8.2 kΩ or less (E9), so the port is off at boot and in reset |
| GP4 | 6 | Port A fault | load switch fault output, open drain, pull-up |
| GP5 / GP6 | 7 / 9 | Port C TX / RX (unpopulated) | PIO2 UART; on 6P4C, to the transceiver's driver input and receiver output |
| GP7 | 10 | Port C CC detect (unpopulated) | as port A; on 6P4C, transceiver INVALID (high means attached) |
| GP8 / GP9 | 11 / 12 | Port B TX / RX | UART1 |
| GP10 | 14 | Port B CC detect | as port A |
| GP11 | 15 | Port B 5 V enable | as port A, with its own pull-down of 8.2 kΩ or less |
| GP12 / GP13 | 16 / 17 | I2C expansion header SDA / SCL | I2C0; GP13 is at the keep-out edge, route inward |
| GP14 | 19 | Port B fault | antenna end: slow signal, route inward |
| GP15 | 20 | WiFi reset button | antenna end; pull-up, active low |
| GP16 | 21 | Status LED | antenna end; PWM (F9) |
| GP17 | 22 | Port C 5 V enable (unpopulated) | antenna end: slow signal, route inward; pull-down of 8.2 kΩ or less; on 6P4C, transceiver FORCEOFF |
| GP18 / GP19 | 24 / 25 | Azimuth encoder A / B | PIO1, consecutive pair (F1); GP18 is at the keep-out edge, route inward |
| GP20 / GP21 | 26 / 27 | Altitude encoder A / B | PIO1, consecutive pair (F1) |
| GP22 | 29 | Power-bank keep-alive MOSFET | near the 5 V input (F15) |
| GP26 / GP27 | 31 / 32 | Power input CC1 / CC2 | ADC0 / ADC1; firmware clears input enable on these pads |
| GP28 | 34 | Port C fault (unpopulated) | used as a digital input; open drain, pull-up to 3.3 V; unused on 6P4C |
| GP23–25, GP29 | — | not available | CYW43439 and VSYS sensing |

Port C 6P4C jack pinout (D13), from Trunnion's side, positions numbered as in
`docs/reference/serial-pinouts.md`:

| Pos | Color | Trunnion | Argo Navis |
| --- | --- | --- | --- |
| 1 | Wh | not connected (no contact) | — |
| 2 | Bk | TD (RS-232 output) | TD |
| 3 | Rd | RD (RS-232 input) | RD |
| 4 | Gr | GND | GND |
| 5 | Yl | not connected | — |
| 6 | Bl | not connected (no contact) | — |

The jack copies the Argo Navis serial port exactly (owner). Trunnion takes the DSC's place behind a
ServoCAT, so the ServoCAT-to-Argo Navis cable that owners already have fits Trunnion unchanged.
That holds however ServoCAT's DSC-side port is wired, which the pinout notes do not cover. Other
devices (a Sky Commander's cable, a PC through ServoCAT's serial adapter) get wiring tables in the
published docs.

PIO use, by block, because instruction memory is the limit, not state machines:

- PIO0: the CYW43 driver (1 state machine), alone.
- PIO1: both encoders (2 state machines, one shared 24-instruction program).
- PIO2: the port C UART (TX and RX, 2 state machines), loaded only when port C is enabled in the
  hardware facts. The same program serves both footprints. The RS-232 transceiver inverts levels in
  hardware, so the UART runs at normal polarity.

That is 5 of 12 state machines.

Carrier board rules that come with this pinout:

1. Keep copper and parts out of the 14 mm × 9 mm keep-out at the antenna end, and put the module at
   the board
   edge. No metal around the antenna. Encoder jacks and cables stay on the right edge, away from
   that end.
2. Route USB D− from TP2, D+ from TP3 and USB ground from TP1, and BOOTSEL from TP6, to the box's
   USB-C power
   and data port at the USB end. Flashing and the USB console (F10, F17) then work without opening the
   enclosure.
3. No 5 V signal may reach any GPIO directly. The 5 V tolerance of GP0–25 holds only while 3.3 V is
   up, and
   GP26–29 have none. Encoder lines get a level shifter, or series resistors with clamps to 3.3 V,
   plus the RC
   filter; the PRD's hardware table describes the input protection.
4. Each power input CC line is read through a small series resistor (the ADC input is about 100 kΩ)
   and a small
   capacitor. A power bank holds CC at about 2 V at most, which is inside the ADC range.
5. Each accessory port gets a USB-C crossover rule: the core transmits on D+ and receives on D-. A
   handset or
   eFinder receives on D+ and transmits on D-. The handset link spec must state this.
6. Each accessory port has series resistors and ESD protection on TX and RX, and a current-limited
   load switch
   on 5 V.
7. Port C's socket, load switch, ESD part and resistors are placed and routed but marked
   do-not-populate (DNP).
   Its 5 V enable has a pull-down, so an unfitted or idle port is off. The 6P4C jack, transceiver
   and its four charge-pump capacitors are a second DNP footprint on the same nets. Fit one
   footprint or neither, never both: the transceiver's receiver output and a USB-C device would both
   drive GP6. The enclosure is printed in three versions: no port C opening, a USB-C opening, or a
   6P4C opening.
8. Every pull-down that must hold a pin low is external and 8.2 kΩ or less (E9). The firmware drives
   every port
   enable low early in boot, before it enables any input on those pins.
9. On the 6P4C footprint, only the transceiver touches the jack's RS-232 pins, and the transceiver
   runs from 3.3 V, so no RS-232 or 5 V level reaches a GPIO (rule 3). Jack positions 1 and 6 have
   no contact or are left unrouted, and no power goes to the jack.
10. The 6P4C jack sits on the left edge with ports A and B, away from the encoder jacks on the
    right edge. The encoder jacks are 8P8C (owner). An 8P8C plug cannot enter the 6P4C jack, but a
    6P4C plug fits an 8P8C jack and touches contacts 2–7. So an RS-232 cable pushed into an encoder
    jack can put about ±15 V on encoder lines. The encoder input protection (rule 3) must survive
    that indefinitely: size each series resistor and clamp for a current-limited RS-232 driver. Label
    the jacks on the enclosure.
11. The silkscreen next to the 6P4C jack shows the pinout table above.

## Consequences

- No pins are needed for any display, knob, keypad or buzzer. Later phases add handsets, not board revisions.
- There are no spare GPIO. A new input means a revision of this ADR, sharing a fault pin (and
  accepting the
  power cycling), or an I2C expander on the expansion header.
- Fitting port C later needs soldering of a fine-pitch USB-C socket, or a board ordered with it
  fitted. The
  firmware already knows its pins.
- The 6P4C option is the easy one to fit by hand: a through-hole jack, an SOIC/SSOP transceiver
  and four capacitors.
- A GoTo accessory brings its own motor power. It never draws motor current through a port, and may
  power the
  core through the 12 V input. A ServoCAT on the 6P4C jack draws nothing from the core (F19).
- Before the first board order, bench-check with a ServoCAT and its Argo Navis cable that the link
  works, and that the cable leaves positions 1 and 6 unconnected at both ends.
- The transceiver's FORCEOFF, INVALID and ESD features are typical of MAX3221E-class parts. Check
  them against the chosen part's datasheet before layout.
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
  - a GoTo controller to be supported needs RS-232 handshake lines or power on the 6P4C jack.
