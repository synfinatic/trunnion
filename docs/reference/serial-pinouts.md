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
controller asks, the simplest answer since ADR 0008 is a stock USB-to-RS-232 adapter (FTDI or
PL2303) on port B or C, with a 6P4C cable wired to the Argo Navis pinout below. A home-made
dongle on port A, the TTL port, would also work:

- USB-C plug carrying port A's 3.3 V TTL TX/RX on D+/D− (ADR 0002 rule 5), with a 5.1 kΩ Rd
  on CC so the port detects it.
- MAX3232 transceiver in SOIC-16 (hand-solderable), run at 3.3 V from a small regulator on the
  port's switched 5 V. At 5 V its receiver output would put 5 V on the core's RX pin (ADR 0002
  rule 3). Only one of its two driver/receiver pairs is used.
- 6P4C jack with the Argo Navis pinout: 2 TD, 3 RD, 4 GND; 1, 5 and 6 not connected.
- Firmware runs the port at 9600 baud, 8N1 or 8N2 to match the device.

Dongles are easy to lose and break, which is why this stays a corner case.

## USB-first devices: eFinder Lite mk2 and ScopeDog

Researched 2026-12-07 from the authors' READMEs. The manuals (PDF) were not read. Both are
AstroKeith projects built on a Raspberry Pi, and both link to a Nexus DSC Pro, which acts as the
**USB host**. The Nexus host supports USB serial chips CP210x (iOptron), FT232x (ServoCAT Gen 3,
SiTech) and PL2303 (iOptron, Meade). So the newer devices expect a USB host on the DSC side.
When this was written, Trunnion's accessory ports carried only 3.3 V TTL serial, and the RP2350's
one USB controller serves the console port (ADR 0002 rule 2). ADR 0008 answers this below.

**eFinder Lite mk2** ([repo](https://github.com/AstroKeith/eFinder_Lite_mk2),
[product page](https://astrokeith.com/equipment/efinder/efinder-lite)):

- Pi Zero 2 W. A USB cable runs from the Nexus DSC Pro's USB port to the Pi's OTG port; the Pi is
  the USB device. The mk1's USB/UART HAT is "not required" with recent Nexus DSC Pro firmware.
- LX200 at 9600 8N1. "Will only work with a Nexus DSC Pro" (firmware later than 1.4.12).
- Powered by the DSC over that cable, or from any 5 V USB supply. Current not stated.
- With no Nexus found at boot it runs as "eFinder Live": plate-solves and sends the position to
  SkySafari over WiFi (needs a GPS module). With a ServoCAT it reaches the Nexus DSC Pro over
  WiFi; the docs give no port or protocol for that link.

**ScopeDog** ([repo](https://github.com/AstroKeith/ScopeDog64),
[system page](https://astrokeith.com/equipment/scopedog/), not read):

- A DIY GoTo and tracking system for Dobsonians: Pi 4 or 5, stepper motors, an ASI camera for
  plate solving. Not a commercial push-to product.
- Encoders come from a Nexus DSC, "connected with a ttl to USB cable from TXD0 & RXD0" (UART3
  since September 2024). The Pi's own GPIO UART drives a USB serial cable into the DSC's host port.
- Its hand box is a Raspberry Pi Pico on USB to the Pi.
- Power input not stated.

**What this means for Trunnion** (decided in ADR 0008, 2026-12-07):

- Ports B and C are USB 2.0 host ports, served by an RP2040 bridge running TinyUSB behind a
  CH334P hub. The eFinder plugs in with its stock cable, gets 5 V and data on one cable, and
  needs no move to its Pi UART. ScopeDog's TTL-to-USB cable plugs in the same way.
- The eFinder still probes for a Nexus DSC Pro (`:P#`). Trunnion acts like one, or the eFinder
  firmware gets a Trunnion mode. That is firmware work, not a board change.
- WiFi stays a fallback the eFinder already has, not the plan: the owner wants data on the
  cable that powers the accessory.
- Port A stays TTL serial, for the handset and its dock.

## Open questions

- ServoCAT's DSC-side port (the cable to Argo Navis/Sky Commander): pinout not in these docs.
- Gen 3 ServoCAT: not covered.
- Which device a Trunnion jack should imitate: Argo Navis, so a ServoCAT owner's Argo Navis
  cable fits (chosen in PRD v0.5; kept for the dongle in v0.6).
