# Serial port pinouts: ServoCAT, Argo Navis, Sky Commander / SkyTracker

Source: two SkyFi app notes (SkyFi-ServoCAT-ArgoNavis.pdf, SkyFi-SkyTracker.pdf), supplied by
Aaron 2026-12-06. Pin numbers and colors follow each document's own convention. Check jack
orientation against a physical part before laying out a PCB.

## Connector: 6P4C

- All three devices use a **6P4C** modular connector: 6-position housing, only the middle 4
  contacts (positions 2–5) used. It's commonly called "RJ11"; strictly, 6P4C is RJ14, which is
  what the ServoCAT doc calls it.
- **Trunnion has no RS-232 jack** (PRD v0.6, D13). If one is ever needed, it goes on a dongle
  (below), with positions 1 and 6 unloaded.
- Do **not** use 4P4C (RJ9/RJ22, handset size). It's physically narrower and won't mate, even
  though the Sky Commander doc calls its port "4-pin".
- Cables: 6P4C (standard 4-wire phone cord). Avoid 6P6C cords. On a ServoCAT, position 1 is
  RESET.

## Unified view (6P4C, positions numbered 1–6: 1 Wh, 2 Bk, 3 Rd, 4 Gr, 5 Yl, 6 Bl)

The Sky Commander's "4-pin" numbering 1–4 maps to positions 2–5 here (the colors match).

| Pos | Color | ServoCAT PC port | Argo Navis | Sky Commander / SkyTracker AUX2 |
| --- | --- | --- | --- | --- |
| 1 | Wh | **no contact (RESET on ServoCAT: must be NC)** | — | — |
| 2 | Bk | RX | TD | GND |
| 3 | Rd | TX | RD | NC |
| 4 | Gr | NC | GND | TD |
| 5 | Yl | GND | — | RD |
| 6 | Bl | **no contact (firmware on ServoCAT: must be NC)** | — | — |

Directions are from each device's own point of view.

## Electrical level

- Not stated outright in either doc.
- Strong inference: RS-232. ServoCAT ships a passive RJ11-to-DB9 "ServoCAT Serial Adapter" for
  PC COM ports, and SkyFi uses its DB9 RS-232 port. Aaron confirmed Argo Navis and Sky Commander
  are RS-232.

## ServoCAT PC port (Gen 1/2; Gen 3 not covered), 6P4C

| Pos | Color | Function (ServoCAT side) | DB9 on adapter |
| --- | --- | --- | --- |
| 1 | Wh | **Firmware/RESET: must be NC** | NC |
| 2 | Bk | RX (receives PC TD) | 3 (TD) |
| 3 | Rd | TX (drives PC RD) | 2 (RD) |
| 4 | Gr | NC | NC |
| 5 | Yl | GND | 5 |
| 6 | Bl | **Firmware: must be NC** | NC |

- 9600 8N1. The doc recommends a readout rate of 2/s max.
- For full GoTo, the ServoCAT acts as "traffic cop": the planetarium connects to ServoCAT, and
  ServoCAT talks to the DSC.

## Argo Navis serial, 6P4C

| Pos | Color | Function |
| --- | --- | --- |
| 2 | Bk | TD |
| 3 | Rd | RD |
| 4 | Gr | GND |

## Sky Commander computer port = SkyTracker AUX2, 6P4C

The doc calls it a "4-pin RJ11" and numbers the pins left to right, facing the port.

| Pin (doc) | 6P4C pos | Color | Function |
| --- | --- | --- | --- |
| 1 | 2 | Bk | GND |
| 2 | 3 | Rd | NC |
| 3 | 4 | Gr | TD |
| 4 | 5 | Yl | RD |

- SkyTracker: 9600 8N**2**.

## If RS-232 is ever needed: a dongle

Not built (PRD D13). The carrier board has no RS-232 port. If a user with an RS-232-only
controller asks, the answer is a home-made dongle on port A or B, both TTL ports. (ADR 0008's
USB host ports, which would have taken a stock USB-to-RS-232 adapter, were removed by
ADR 0011.)

- USB-C plug carrying the port's 3.3 V TTL TX/RX on D+/D− (ADR 0002 rule 5), with a 5.1 kΩ Rd
  on CC so the port detects it.
- MAX3232 transceiver in SOIC-16 (hand-solderable), run at 3.3 V from a small regulator on the
  port's switched 5 V. At 5 V its receiver output would put 5 V on the core's RX pin (ADR 0002
  rule 3). Only one of its two driver/receiver pairs is used.
- 6P4C jack with the Argo Navis pinout: 2 TD, 3 RD, 4 GND; 1, 5 and 6 not connected.
- Firmware runs the port at 9600 baud, 8N1 or 8N2 to match the device.

Dongles are easy to lose and break, which is why this stays a corner case.

## eFinder Lite mk2, ScopeDog and OnStepX

Researched 2026-12-07 from the authors' READMEs. The manuals (PDF) were not read. Both are
AstroKeith projects built on a Raspberry Pi, and both link to a Nexus DSC Pro, which acts as the
**USB host**. The Nexus host supports USB serial chips CP210x (iOptron), FT232x (ServoCAT Gen 3,
SiTech) and PL2303 (iOptron, Meade). So the newer devices expect a USB host on the DSC side.
The RP2350's one USB controller serves the console port (ADR 0002 rule 2). ADR 0008 answered
with USB host ports; ADR 0011 replaced them with a Pi bay and a TTL GoTo port (below).

**eFinder Lite mk2** ([repo](https://github.com/AstroKeith/eFinder_Lite_mk2),
[product page](https://astrokeith.com/equipment/efinder/efinder-lite)):

- Pi Zero 2 W. A USB cable runs from the Nexus DSC Pro's USB port to the Pi's OTG port; the Pi is
  the USB device. The mk1's USB/UART HAT is "not required" with recent Nexus DSC Pro firmware.
- LX200 at 9600 8N1. "Will only work with a Nexus DSC Pro" (firmware later than 1.4.12).
- Powered by the DSC over that cable, or from any 5 V USB supply. Current not stated.
- With no Nexus found at boot it runs as "eFinder Live": plate-solves and sends the position to
  SkySafari over WiFi (needs a GPS module). With a ServoCAT it reaches the Nexus DSC Pro over
  WiFi; the docs give no port or protocol for that link.

**ScopeDog mk3** ([repo](https://github.com/AstroKeith/ScopeDog64),
[system page](https://astrokeith.com/equipment/scopedog/); source and manual read 2026-12-08):

- A DIY GoTo and tracking system for Dobsonians: Pi 4 or 5, Phidget stepper drivers, an ASI
  camera for plate solving, 10.5–16 V at 7–10 W. Not a commercial push-to product. Without a DSC
  it runs alone as ScopeDog Lite.
- The DSC link is the Pi's own UART (`/dev/ttyS0` on a Pi 4, `/dev/ttyAMA3` otherwise), opened
  in `Nexus_64.py`: LX200 at 9600 8N1. Its wiring diagram takes that UART either through a
  MAX3232 to the Nexus serial port or through a TTL-to-USB module to the Nexus USB port.
- Its 6-pin "Nexus Serial port" socket (1 GND, 2 RX, 3 TX, 4/5 GND, 6 NC) is on the MAX3232
  side: **RS-232 levels**. A Trunnion cable must take the 3.3 V side, before the MAX3232.
- With no serial link it tries TCP `10.0.0.1:4060` over WiFi.
- Commands it uses: `:P#`, `:U#`, `:GR#`, `:GD#`, target `:Gr#`/`:Gd#`, `:GW#`, `:Gt#`, `:Gg#`,
  `:GL#`, `:GC#`, `:GG#`, `:Sr`, `:Sd`, `:MS#`, `:CM#`.
- Its hand box is a Raspberry Pi Pico on USB to the Pi.

**OnStepX** ([repo](https://github.com/hjd1964/OnStepX), source read 2026-12-08):

- GoTo controller firmware on a Teensy 4.x or an ESP32: 3.3 V logic, not 5 V tolerant.
- An LX200 **server** on up to five command ports, `SERIAL_A`–`SERIAL_E` in `Config.h`, each a
  baud rate or OFF; 9600 by default, no flow control. MaxPCB4: `SERIAL_B` is Serial2 (pins 7/8,
  often the WiFi add-on), `SERIAL_C` is Serial1 (pins 0/1, off by default, shared with
  AUX5/AUX6). MaxESP4: `SERIAL_B` is GPIO16/17.
- So Trunnion is the client on that link, the reverse of ScopeDog.

**What this means for Trunnion** (decided in ADR 0011, 2026-12-08, replacing ADR 0008):

- Port A ("HANDSET") and port B ("GOTO") are 3.3 V TTL serial on USB-C, core TX on D+. Port B
  takes ScopeDog's Pi UART or a spare OnStepX `SERIAL_x` port on a cable the builder makes. Its
  220 Ω series resistors survive a stray RS-232 cable, such as one from ScopeDog's 6-pin socket.
- The eFinder is a Pi Zero 2 W in the core's Pi bay, on UART1, with a USB camera on the Pi's USB
  port. The eFinder Lite mk2's gadget-mode USB link is not used. An external eFinder can reach
  Trunnion over WiFi on TCP `10.0.0.1:4060`, which it already tries.
- The eFinder and ScopeDog still probe for a Nexus DSC Pro (`:P#`). Trunnion acts like one, or
  their firmware (GPL-3.0) gets a Trunnion mode. That is firmware work, not a board change.
- USB GoTo controllers (ServoCAT, SiTech, iOptron, Meade) are not supported.

## Open questions

- ServoCAT's DSC-side port (the cable to Argo Navis/Sky Commander): pinout not in these docs.
- Gen 3 ServoCAT: not covered.
- Which device a Trunnion jack should imitate: Argo Navis, so a ServoCAT owner's Argo Navis
  cable fits (chosen in PRD v0.5; kept for the dongle in v0.6).
