---
title: "Trunnion Phase 1 carrier board"
template: solution-design
version: 1.2.9
status: final
created: "2026-12-06"
updated: "2026-12-13"
parent: initiative-phase1-wifi-gateway
sources:
  - "docs/PRD.md (v0.18)"
  - docs/adr/0002-pinout-pico2w-carrier.md
  - docs/adr/0003-power-budget.md
  - docs/adr/0007-build-model-jlcpcb-smt-builder-fit.md
  - docs/adr/0009-usb-pd-power-port.md
  - docs/adr/0010-voltage-sense-ina226.md
  - docs/adr/0012-battery-types-low-battery-cutoff.md
  - docs/adr/0011-pi-bay-and-ttl-goto-port.md
  - docs/reference/serial-pinouts.md
  - _bmad-output/initiative-phase1-wifi-gateway/ux-hardware-interface/ux-hardware-interface.md
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - hardware/README.md
  - CLAUDE.md
  - "TI TPS2552D/TPS2553D datasheet, SLVSDL7"
  - "TI TPS2121 datasheet, SLVSEA3F"
  - "TI TPS54302 datasheet, SLVSDG6C"
  - "TI LM73100 datasheet, SNOSDC0A"
  - "TI INA226 datasheet, SBOS547C"
  - "TI TVS1800 datasheet, SLVSED4A"
  - "TI TVS2200 datasheet, SLVSED5C (runner-up check)"
  - "Vishay SMBJ series datasheet, doc 88392"
  - "US Digital S2, S6, H6, EM1 and EM2 product pages"
  - "Broadcom HEDS-9040/9140 datasheet, AV02-1132EN"
  - "Hynetek HUSB238 datasheet Rev 2.0 and Rev 2.5; HUSB238 register description Rev 1.1"
  - "Diodes AP33772S datasheet, DS46176"
  - "Raspberry Pi Pico 2 W datasheet, Release 3, and the Pico 2 W schematic"
  - "PROD PSPMAA1040H series and HRO TYPE-C-31-M-12 datasheets"
  - "AOS AO4407A datasheet, Rev 11.1 (2024); AO4407C datasheet, Rev 1.0 (2019, Preliminary)"
  - "USB Power Delivery Specification, Revision 3.3, Version 1.0 (2026-10)"
  - "JLCPCB PCB assembly price guide (updated 2026-10-22) and capabilities page"
  - "JLCPCB parts API, queried 2026-12-07 to 2026-12-10"
decisions:
  - docs/adr/0003-power-budget.md
  - docs/adr/0004-pico-castellated-mount.md
  - docs/adr/0005-current-limited-outputs-fault-led.md
  - docs/adr/0006-encoder-interface-rj45-schmitt.md
  - docs/adr/0007-build-model-jlcpcb-smt-builder-fit.md
  - docs/adr/0009-usb-pd-power-port.md
  - docs/adr/0010-voltage-sense-ina226.md
  - docs/adr/0012-battery-types-low-battery-cutoff.md
  - docs/adr/0011-pi-bay-and-ttl-goto-port.md
  - "docs/PRD.md v0.14 (D7, D11, D12, D14)"
---

# Trunnion Phase 1 carrier board

## Table of Contents

- [Executive summary](#executive-summary): what the board is, what changed in v1.2, sign-off
- [Problem and constraints](#problem-and-constraints): requirements, settled inputs, decisions
- [Block diagram and KiCad sheet split](#block-diagram-and-kicad-sheet-split): blocks, power
  tree, source cases, budget, sheets
- [Parts by block](#parts-by-block): choice, runner-up, reason, JLCPCB/LCSC
- [Net list by block](#net-list-by-block): nets traced to ADR 0002's GP pins
- [Layout rules that shape the schematic](#layout-rules-that-shape-the-schematic): antenna,
  USB, crossover, edges, Pi bay, heat, four openings
- [KiCad library plan](#kicad-library-plan): stock libraries, licence checks
- [Bench checks](#bench-checks): tests against N- and F-requirements
- [Open questions](#open-questions): what still needs the owner, a vendor or the bench

## Executive summary

The carrier board holds a Raspberry Pi Pico 2 W and connects it to the encoders, the power inputs
and the accessory ports. This design is complete enough to start the KiCad schematic.

- **Pin assignments** follow ADR 0002 exactly, as revised for ADRs 0009, 0010 and 0011.
- **Accessory ports** ([ADR 0011](../../../docs/adr/0011-pi-bay-and-ttl-goto-port.md)):
  port A "HANDSET" and port B "GOTO" both carry 3.3 V TTL serial on USB-C D+/D−, each with
  switched 5 V, CC detect and a fault flag. One sheet serves both. Their 330 Ω series resistors
  let a stray RS-232 cable do no harm. ADR 0008's RP2040 bridge, CH334P hub and port C are gone.
- **Pi bay** (ADR 0011): a 2×20 female header, fitted by the builder, takes a Raspberry Pi
  Zero 2 W face down with its radio off, for an integrated eFinder with a USB camera on the Pi's
  OTG port. UART1 (GP8/GP9) links it to the RP2350; a TPS2553 enabled by GP11 feeds its 5 V;
  GP17 asks it to shut down and GP28 reads that it is running.
- **Power** follows [ADR 0003](../../../docs/adr/0003-power-budget.md) as amended by
  [ADR 0009](../../../docs/adr/0009-usb-pd-power-port.md):
  - a **"POWER"** USB-C port with a HUSB238 PD trigger that asks for 9 V by resistor, with no
    firmware, and reports the source on I2C0;
  - a 7–16 V barrel input through an AO4407A reverse-polarity FET and a TVS1800 flat-clamp TVS;
  - a **TPS2121 priority switch at the buck input**: POWER wins when it carries 9 V PD
    (threshold about 6.5 V), otherwise the barrel; no back-feed either way;
  - a TPS54302 buck rated for 3 A that makes the 5 V rail;
  - two more feeds into the 5 V rail, each through an LM73100 ideal diode: POWER's 5 V when a
    bank has no PD (with over-voltage cut-off near 6 V), and **"USB/DATA"** VBUS (a laptop);
  - a third LM73100 and a hold-up capacitor feeding the core (Pico VSYS and encoder 5 V), so
    an accessory's dip can't reset it. Its soft-start limits inrush from any source.
- **USB/DATA** is the Pico's own USB (flashing, console, wired BBox) with plain 5.1 kΩ Rd on CC.
- **POWER's D+/D−** carry a TTL serial link to GP26/GP27 for a future D14 hub: 330 Ω series
  resistors and an ESD clamp, fitted now; firmware comes with D14.
- **Voltage sense** ([ADR 0010](../../../docs/adr/0010-voltage-sense-ina226.md)): two INA226s
  on I2C0, voltage only, read the barrel (F20) and the 5 V rail (F19).
- **Build model** ([ADR 0007](../../../docs/adr/0007-build-model-jlcpcb-smt-builder-fit.md)):
  JLCPCB places every surface-mount part in Economic PCBA. The builder solders the Pico 2 W, the
  RJ-45, the barrel jack, the Pi bay header and the other headers with an iron.
- **The Pico 2 W** is soldered by its castellated edge. Plated holes under its USB and BOOTSEL
  pads let the builder solder them from the back of the board. A hot plate is the fallback
  ([ADR 0004](../../../docs/adr/0004-pico-castellated-mount.md)).
- **Every power output** goes through a TPS2553 current-limited switch: ports A and B, the Pi
  bay, the encoder 5 V and the I2C 3.3 V. Any fault flag lights one dim red fault LED in hardware
  ([ADR 0005](../../../docs/adr/0005-current-limited-outputs-fault-led.md)).
- **The encoders** plug into one RJ-45 with the Nexus DSC pinout. Each line has a pull-up, a
  220 Ω series resistor, ESD protection, a 1 kΩ + 47 pF filter and a 74LVC2G17 Schmitt buffer
  ([ADR 0006](../../../docs/adr/0006-encoder-interface-rj45-schmitt.md)).
- **The keep-alive load** is two 50 Ω resistor groups behind one MOSFET on the 5 V rail. A shunt
  jumper picks 100 mA or 200 mA. Firmware pulses it only while POWER is attached.
- **Controls:** two recessed buttons (WiFi reset and BOOTSEL), a status LED, and an unpopulated
  I2C header with both Qwiic and 2.54 mm footprints. The I2C0 pull-ups are fitted on `+3V3`.

**What changed in v1.2.9** (HUSB238 answer, open question 23, owner 2026-12-13). Two Basic
0 Ω resistors; no GPIO change:

| Item | v1.2.8 | v1.2.9 | Reason |
| --- | --- | --- | --- |
| U15 HUSB238 SDA / SCL | Straight to `I2C_SDA` / `I2C_SCL` | Through two 0 Ω 0805 links, nets `PD_SDA` / `PD_SCL` | Hynetek didn't say whether an unpowered HUSB238 loads I2C0. If the bench check shows it does, removing the links frees the bus for U18/U19 and the header. The 9 V request needs no I2C (N5) |
| U15 D+ / D− | Open, `[ASSUMPTION]` | Open, confirmed by Hynetek | "DPDM can be suspended without affecting PD" |

**What changed in v1.2.8** (low-battery cutoff, ADR 0012, owner 2026-12-11). One net and one
resistor; no new part number and no GPIO change:

| Item | v1.2.7 | v1.2.8 | Reason |
| --- | --- | --- | --- |
| U18 INA226 (barrel) ALERT | Not connected | Net `ENC_EN` to U4 EN | The firmware turns the encoders off at the cutoff with no spare GPIO (F20, ADR 0012) |
| U4 TPS2553 (encoder) EN | Tied to `+5V_CORE` | `ENC_EN`, 100 kΩ pull-up to `+3V3` | ALERT is open-drain and released at power-on, so the encoders still start on |

**What changed in v1.2.7** (passive sizes, owner 2026-12-10). No block, net, value or GPIO changes:

| Item | v1.2.6 | v1.2.7 | Reason |
| --- | --- | --- | --- |
| Resistors and ceramic capacitors | 0402/0603 | 0805 or larger; 0603 as the alternate | Can be probed and reworked by hand (ADR 0007) |
| Port CC pull-ups (×2) | 39 kΩ, size not set | 39 kΩ, 0603 | Not a Basic part in 0805 |
| 100 nF capacitors | 0402: 16 V on the 3.3 V and 5 V rails, 50 V on the 9–16 V nets | One 50 V 0805 type, C49678 | One part number everywhere |
| LEDs | Red 0603 | Red 0805, C84256 | Same rule; still a Basic part |

**What changed in v1.2.6** (open questions 2, 4, 6, 11, 17, 27 and 29, owner 2026-12-10). No block or
GPIO changes:

| Item | v1.2.5 | v1.2.6 | Reason |
| --- | --- | --- | --- |
| Buck inductor | 6.8–10 µH, not chosen | 10 µH, C705343 | Keeps the peak current under the buck's lowest current limit at 3 A |
| Hold-up capacitor | ~2 mF, not chosen | Two 1500 µF 10 V polymers, C22395161 | At least 5 ms of ride-through for the core, even at −20 % tolerance |
| U10 dVdt | 22 nF | 100 nF (Basic) | Keeps worst-case inrush into the two capacitors at about 150 mA |
| BOOTSEL series resistor | 1 kΩ | None | The module already has one |
| Pico footprint | Hole size open | 0.9 mm holes, plus four clearance slots | The module sits flat over its USB shell's solder bumps (ADR 0004) |
| Pi bay | Socket height open | 8.5 mm socket, two 11 mm standoffs, parts ≤ 5 mm beneath | About 11 mm between the board and the Pi |
| USB-C shell tabs | Builder checks and tops up | Builder solders all four from the back | Paste fills only about 10 % of a slot |
| Wrong device in port A or B | Pattern open | Status LED: two flashes, pause, repeat | Readable with no phone (F9) |

The inductor, hold-up and paste figures are calculated from datasheets, not measured.

**What changed in v1.2.5** (input capacitors and source switchover, questions 22 and 28, owner
2026-12-09). No block or GPIO changes:

| Item | v1.2.4 | v1.2.5 | Reason |
| --- | --- | --- | --- |
| Capacitor at J6 and J1 | 10 µF + 100 nF | 4.7 µF + 100 nF | USB allows 10 µF at attach, and a 10 µF part can be over that with its tolerance |
| `VIN_BUCK` capacitors | ~47–100 µF, not chosen | 47 µF polymer + 2 × 10 µF ceramic | At most ~86 µF with tolerances and J6's own, under USB PD's 100 µF |
| U9 switchover | Normal, 100 µs typical | Fast, 5 µs typical | The bulk that USB PD allows can't carry a 2 A load for 100 µs |
| U9 CP2 | To GND | 12 kΩ from `+3V3` over 10 kΩ to GND | Turns fast switchover on |
| U9 PR1 | 51 kΩ + 5.1 kΩ over 10 kΩ, ~7.0 V | 33 kΩ over 10 kΩ, ~6.45 V | PR1 is now compared with CP2's 1.5 V |
| U10 dVdt | Not set | 22 nF + 100 Ω in series | Keeps the hold-up's charging current inside USB PD's 500 mA standby limit |
| Q2 | AO4407C open as a cheaper option | AO4407A stays | The only AO4407C datasheet found is marked Preliminary |

Firmware gets one rule with this (F19): the ports, the Pi bay and the keep-alive stay off until the
PD contract has settled. The bench checks now need only common instruments.

The USB-C socket strength rules (layout rule 12, owner 2026-12-09) come from a separate change.
Their open question is number 29 here.

**What changed in v1.2.4** (board outline, owner 2026-12-09): the board is a rectangle, target
100 × 100 mm or less, and the 3D-printed enclosure is designed around it. The ports are grouped by
edge (layout rule 0). No part, net or GPIO changes.

**What changed in v1.2.3** (encoder signal margin, owner 2026-12-09):

| Item | v1.2.2 | v1.2.3 | Reason |
| --- | --- | --- | --- |
| Encoder pull-ups (×4) | 10 kΩ | 2.7 kΩ, 0805 | US Digital guarantees a high of only 2.0 V at full load, about the buffer's highest threshold. A stiffer pull-up adds margin |
| Encoder 5 V at J2 | No capacitor listed | 22 µF + 100 nF | The encoders want under 100 mV of ripple, and in a flat cable +5 V is the shield between A and B |
| Supported encoders | S2 | S2, and S6/H6 with S or D outputs | Owner (ADR 0006) |

**What changed in v1.2.2** (review of v1.2.1, owner 2026-12-09):

| Item | v1.2.1 | v1.2.2 | Reason |
| --- | --- | --- | --- |
| Pico pin 40 (VBUS) | On `VBUS_DATA` | Not connected | The module's D1 would charge the hold-up capacitor straight from a laptop, around U17 and U10's soft-start. No requirement needs the VBUS sense |
| OVLO dividers (U16, U17) | 33 kΩ + 4.7 kΩ over 10 kΩ | 20 kΩ + 20 kΩ over 10 kΩ | After a trip, v1.2.1 was sure to close again only below 5.05 V, so a plug-in spike could leave a normal 5 V source switched off. Now 5.29 V. All Basic values |

**What changed in v1.2.1** (cost and stock review, owner 2026-12-09). No block, net or GPIO
changes; only parts and values:

| Part | v1.2 | v1.2.1 | Reason |
| --- | --- | --- | --- |
| Voltage sense U18, U19 | INA226AIDGST, pre-order | INA226AIDGSR, from stock | Same chip and package (ADR 0010) |
| Current-limited switches ×5 | TPS2553DBVR | TPS2553DDBVR | Same pinout and limit equations, about $1.24 a board cheaper at 5 boards |
| OVLO dividers (U16, U17) | 37.9 kΩ over 10 kΩ | 33 kΩ + 4.7 kΩ over 10 kΩ | 37.9 kΩ is not stocked |
| Q2 gate network | 15 V zener + 100 kΩ | 100 kΩ over 10 kΩ divider | No zener. Needs a FET rated ±25 V on the gate |
| Encoder / I2C current limits | 86.6 kΩ / 232 kΩ | 100 kΩ / 200 kΩ | Basic values |
| PR1, ILM, VSET, ISET | Single E96/E192 values, ISET not yet chosen | Series pairs of Basic values | No loading fees |
| Fault-LED diodes | BAT54AW ×3 | BAT54C ×5 | Preferred Extended: no loading fee |
| Keep-alive resistors | 50 Ω 2512 ×2 | 300 Ω 1206 ×12, six in parallel per 50 Ω | Basic, and it spreads the heat |
| 100 nF capacitors | one 50 V type | 16 V on the 3.3 V and 5 V rails, 50 V on the 9–16 V nets | Cheaper |

The manual recommends a PD bank of 20 W or more, and the PD bench checks are cut to three ordinary
sources (ADR 0009).

**What changed in v1.2** (ADR 0011, PRD v0.14, owner 2026-12-08):

| Area | v1.1 | v1.2 |
| --- | --- | --- |
| Port B | USB host through the RP2040 bridge | "GOTO": TTL serial on a PIO2 UART (GP5/GP6), CC on GP7, enable GP10, fault GP14 |
| Port C | USB host, enable GP17, fault GP28 | Removed |
| Bridge | RP2040, flash, CH334P hub, two crystals, XC6206 LDO, `+3V3_BRG` | Removed |
| Pi bay | — | 2×20 header J7, U21 TPS2553 on GP11, UART1 on GP8/GP9, shutdown GP17, running GP28 |
| Sheets | `accessory_port` (A), `usb_port` ×2, `usb_bridge` | `accessory_port` ×2 (A, B), `pi_bay` |
| TPS2553 count | 5 | 5 (port C's moves to the Pi bay) |
| Openings | Five USB-C | Four USB-C, plus one for the Pi's camera cable |
| Extended part types | About 27 | About 23 [ASSUMPTION: ADR 0007's count] |

**What changed in v1.1** (ADR 0009, ADR 0010, PRD v0.13, owner 2026-12-08):

| Area | v1.0 | v1.1 |
| --- | --- | --- |
| Power inputs | One USB-C (power + data), barrel | POWER (9 V PD), USB/DATA (5 V + data), barrel |
| TPS2121 | Joins buck and USB into the 5 V rail | Picks POWER or barrel at the buck input |
| 5 V rail feeds | TPS2121 output | Buck direct; POWER 5 V and USB/DATA each through an LM73100 |
| Core diode | LM66100 | LM73100 (also owns inrush into the hold-up) |
| Barrel TVS | SMBJ18A (clamps to 29.2 V) | TVS1800 (23.4 V max at 27 °C), also on POWER VBUS |
| Source capacity (F19) | ADC reads J1 CC on GP26/GP27 | HUSB238 over I2C; GP26/GP27 carry the POWER link |
| Keep-alive | On USB VBUS | On the 5 V rail |
| I2C0 | Pull-ups DNP | Pull-ups fitted on `+3V3`; HUSB238 0x08, INA226 0x4E/0x4F |
| Q14, Q16 | Open | Closed: flash, crystal, LDO chosen; CH334P pins and pad confirmed |
| Openings | Three USB-C | Five USB-C |

**Trade-offs accepted:**

- The Pico can't be swapped without desoldering.
- Builders need an iron and some care with the Pico's under-pads.
- JLCPCB loading fees: $3.07 per Extended part type per order in Economic PCBA (price guide,
  2026-10-22). The v1.2.1 BOM has 15 such types among the parts JLCPCB places (24 before the
  review): about $46 an order, $9.20 a board at 5 boards, $3.07 at 15.
- Estimated cost of an assembled board with its builder-fit parts: about $25 at 5 boards and $16
  at 15 (about $33 and $20 before the review), ±30 %. That includes an estimate for the bare PCB
  but not the Pico, enclosure, shipping or duty.
- About $1.00 of load switches, about $2–3 of v1.0 power-input parts, and about $0.50–1 for the
  Pi bay's header and passives [ASSUMPTION: prices not yet looked up]. Dropping the bridge
  (ADR 0011) saves about $4.05 a board and the second firmware image in C.
- Nothing USB plugs into the core except a laptop on USB/DATA. The board and enclosure grow to
  hold a 65 × 30 mm Pi away from the antenna keep-out.
- ADR 0009/0010 add about $6.20 a board at JLCPCB's qty-1 prices (2026-12-08): HUSB238 $0.59,
  TPS2121 already counted, three LM73100 $3.24 (less the LM66100's ~$0.20), two INA226 $1.33,
  TVS1800 ×2 $1.02 (less the SMBJ18A), a fifth USB-C socket and a third SRV05-4. The LM73100 is
  the dearest choice; see [Open questions](#open-questions) 21.
- Four USB-C openings, the camera-cable opening, and the fault LED and BOOTSEL holes. POWER
  and USB/DATA are easy to mix up; the labels and manual must make the difference obvious (ADR 0009).

**Sign-off requested from the owner:** the v1.2 Pi bay and GOTO port, the v1.1 power section,
the three part choices made on 2026-12-08 (TVS1800, HUSB238 with D± unconnected, LM73100 in three
places), the parts table, and the open questions still marked for the owner.

## Problem and constraints

Phase 1 needs a carrier PCB under `hardware/` (CERN-OHL-S-2.0) that turns a Pico 2 W into the
Trunnion core. The board is built for every phase at once, so later handsets, an eFinder, a
GoTo unit and a D14 hub need no new board (D8). The E03 accessory port bring-up test needs this
board. The board gets **one spin** (owner): no respin, no calibration by users, and every value
rests on guaranteed datasheet figures, not typical ones.

### Binding requirements

| ID | What it asks of the board |
| --- | --- |
| F1, N1, N2 | Two A/B quadrature encoders into PIO1 on GP18–21, zero lost counts at edge rates up to 1 MHz |
| F9 | One status LED with PWM dimming (GP16). Two flashes, pause, repeat = wrong device in port A or B |
| F10, F17 | USB data for the console and flashing on "USB/DATA", plus BOOTSEL, reachable without opening the box |
| F12 | Two fitted USB-C TTL serial ports: A "HANDSET" (UART0) and B "GOTO" (PIO2 UART), ADR 0011. Each with about 1 A of switched 5 V, a CC detect line and its own fault flag |
| D7 | A Pi Zero 2 W bay for an integrated eFinder: UART1, about 1 A of switched 5 V, a shutdown request and a running line (ADR 0011) |
| F15 | Keep-alive load on the 5 V rail, switched by GP22; pulses only while POWER is attached (ADR 0009) |
| F18 | Recessed WiFi reset button (GP15). No power switch |
| F19 | Firmware enables ports one at a time and warns when the sum exceeds what the source offers: PD contract or Type-C current from the PD trigger over I2C, barrel presence from the F20 reading, and a measured rail sag below about 4.8 V. At power-up, and whenever POWER is plugged in, ports A and B, the Pi bay and the keep-alive stay off until U15 reports a settled contract or no PD: a sink may draw only 500 mA while the source moves from 5 V to 9 V (USB PD R3.3 iSnkStdby) |
| F20 | An INA226 reads the barrel voltage (voltage only) for a low-battery warning; a reading above about 6 V means the barrel is present |
| U8 | A Mac on USB/DATA runs SkySafari over wired BBox while a bank on POWER runs the box and its accessories |
| D14 | Deferred hub: POWER's D+/D− carry 3.3 V TTL serial to GP26/GP27 (series resistors, ESD, port A's crossover); hardware fitted now |
| N5 | All port enables and the Pi bay's 5 V enable are held low by hardware until firmware runs. The PD trigger works with no firmware |
| N6 | The core draws ≤ 200 mA average at 5 V, including encoders and keep-alive. Accessories are counted separately |
| N7 | 9 V USB PD, 7–16 V barrel, or USB 5 V (a bank without PD on POWER, or a laptop on USB/DATA). From 12 V or 9 V PD, every port holds ≥ 4.75 V at 2 A total accessory load |
| N8 | Works from −10 °C to +40 °C with dew present |
| N9 | Phase 1 BOM under $30 (estimate) |
| N10 | No reboot and no count loss from WiFi drops, rail dips, source changeover, or a short on any output |

**Settled inputs (not reopened):**

- the ADR 0002 pinout and its board rules, as revised for ADRs 0009–0011;
- the ADR 0003 power budget, as amended by ADR 0009 (PD power port, priority switch at the buck
  input, 5 V fallback, keep-alive on the rail, hub link on POWER's D±);
- ADR 0010: two INA226AIDGSR voltmeters on I2C0, one on the barrel, one on the 5 V rail;
- two fitted TTL serial accessory ports (A "HANDSET", B "GOTO") and the Pi bay (ADR 0011, which
  replaces ADR 0008's bridge), plus POWER and USB/DATA: four USB-C openings;
- no power switch;
- no GPS on the core;
- a Pico 2 W module, not a bare RP2350 (the module carries the RF design and its certification).

### Owner decisions made in this design session (2026-12-06 to 2026-12-08)

| Topic | Decision | Recorded in |
| --- | --- | --- |
| Build model | JLCPCB places all SMT; the builder fits the Pico and the through-hole parts | ADR 0007 |
| Passive and LED size | 0805 or larger by default; 0603 as the alternate, with the reason in the BOM (owner, 2026-12-10) | ADR 0007 |
| Module mount | Castellated, iron-soldered. Plated holes under TP1/TP2/TP3/TP6; hot plate as fallback; no pogo pins | ADR 0004 |
| Power port | Separate POWER USB-C with a fixed 9 V PD request; USB/DATA keeps the Pico's USB | ADR 0009 |
| Source priority | TPS2121 at the buck input, POWER first above about 6.5 V, barrel otherwise | ADR 0009 (implemented here) |
| Buck | TPS54302 | this doc (implements ADR 0003) |
| Voltage sense | Two INA226s, voltage only, barrel and rail | ADR 0010 |
| Reverse polarity | AO4407A P-FET, chosen for low loss and no hot spot | this doc |
| Barrel jack | Standard (non-locking) 5.5 × 2.1 mm, centre positive | this doc |
| Barrel and POWER TVS | TI TVS1800 flat-clamp in place of the SMBJ18A, whose 29.2 V clamp exceeds the TPS2121's 24 V (owner, 2026-12-08) | this doc |
| PD trigger | HUSB238_002DD; its D+/D− pins left unconnected so POWER's D± belong to the hub link (owner, 2026-12-08) | this doc |
| Ideal diodes | LM73100 in three places (POWER 5 V with OVP, USB/DATA, core); replaces the LM66100 (owner, 2026-12-08) | this doc |
| I2C0 pull-ups | 4.7 kΩ on `+3V3`, fitted | this doc (ADR 0009 asked for fitted) |
| Assembly service | JLCPCB Economic PCBA: single-sided, 2/4 layers, ≤ 50 boards, finest pitch 0.4 mm | this doc |
| Output protection | A TPS2553 on every power output | ADR 0005 |
| Fault indication | One shared dim red fault LED, driven by the fault flags in hardware | ADR 0005 |
| Encoder jack and inputs | One RJ-45, Nexus pinout; 74LVC2G17 Schmitt buffer plus RC | ADR 0006 |
| BOOTSEL | A second recessed button | this doc |
| I2C header | Qwiic and 2.54 mm 1×4 footprints, unpopulated | this doc |
| Keep-alive | Two 50 Ω loads (each six 300 Ω 1206 in parallel) with a shunt jumper: 100 mA off, 200 mA on | this doc |
| Heat | The box runs warm from its own losses; no hot spots and no added heater in Phase 1 | this doc |
| Accessory ports and eFinder | Ports A and B both TTL serial; a Pi Zero 2 W bay on UART1; no USB host and no port C (2026-12-08) | ADR 0011 (supersedes ADR 0008) |

**Non-goals:** KiCad files (next step), enclosure CAD, a firmware PD power manager (the trigger
asks for one fixed voltage, and firmware never changes it), the D14 hub and its
firmware, the Pi's software and the eFinder firmware (Phase 3), a battery-backed clock, GPS, a
dew heater, and any Phase 2 handset hardware.

## Block diagram and KiCad sheet split

```mermaid
flowchart LR
    subgraph PIN[power_input.kicad_sch]
        J6[USB-C POWER] --> VPWR[VBUS_PWR<br/>TVS1800]
        J6 -- CC1/CC2 --> PD[HUSB238<br/>9 V, I2C 0x08]
        J6 -- D+/D− via 330 Ω, ESD --> LNK[PWR_TX/PWR_RX]
        J1[USB-C USB/DATA] --> VDAT[VBUS_DATA<br/>SMF5.0A]
        J1 -- CC1/CC2 --> RD[Rd 5.1k ×2]
        J3[Barrel 7–16 V] --> RPF[AO4407A + TVS1800]
        RPF --> VBAR[VIN_BARREL]
        VBAR --> INB[INA226 0x4E]
    end
    subgraph PRL[power_rails.kicad_sch]
        VPWR -- IN1, priority above ~6.5 V --> PRI[TPS2121]
        VBAR -- IN2 --> PRI
        PRI --> VBK[VIN_BUCK]
        VBK --> BK[TPS54302 buck<br/>5.15 V, 3 A]
        BK --> RAIL[+5V_RAIL]
        VPWR --> OVP[LM73100<br/>OVLO 6.0 V]
        OVP --> RAIL
        VDAT --> IDD[LM73100]
        IDD --> RAIL
        RAIL --> KA[Keep-alive<br/>2× 50 Ω, JP1, Q1]
        RAIL --> INR[INA226 0x4F]
        RAIL --> IDC[LM73100 + hold-up C]
        IDC --> CORE[+5V_CORE]
    end
    subgraph MOD[pico.kicad_sch]
        U1[Pico 2 W]
        SWB[BOOTSEL button]
    end
    subgraph ENC[encoders.kicad_sch]
        SWE[TPS2553 300 mA] --> RJ[RJ-45, Nexus pinout]
        RJ --> EP[ESD, pull-ups, 1k + 47pF] --> BUF[74LVC2G17 ×2]
    end
    subgraph ACC[accessory_port.kicad_sch ×2: A, B]
        LS[TPS2553 ~1.2 A] --> JC[USB-C serial port]
        JC -- D+/D− via 330 Ω, ESD --> UART[TX/RX]
        JC -- CC1+CC2 --> CCD[39k pull-up]
    end
    subgraph PIB[pi_bay.kicad_sch]
        LSP[TPS2553 ~1.2 A] --> HDR[2×20 header J7<br/>Pi Zero 2 W]
        HDR -- GPIO14/15 via 1 kΩ --> PUART[PI_TX/PI_RX]
    end
    subgraph UI[panel_io.kicad_sch]
        FLED[Fault LED, diode-OR]
        LED[Status LED]
        SWR[WiFi reset button]
        I2C[I2C headers<br/>TPS2553 100 mA]
    end
    CORE -- VSYS --> U1
    CORE --> SWE
    RAIL --> LS
    RAIL --> LSP
    J1 -- D+/D− to TP3/TP2 --> U1
    LNK -- GP26/GP27 --> U1
    PD -- I2C0 GP12/13 --> U1
    INB -- I2C0 --> U1
    INR -- I2C0 --> U1
    KA -- GP22 --> U1
    BUF -- GP18–21 --> U1
    UART -- A GP0/1, B GP5/6 --> U1
    CCD -- A GP2, B GP7 --> U1
    PUART -- UART1 GP8/9 --> U1
    U1 -- shutdown GP17 --> HDR
    HDR -- running GP28 --> U1
    U1 -- EN A GP3, B GP10 --> LS
    U1 -- EN GP11 --> LSP
    LS -- FAULT A GP4, B GP14 --> U1
    LS -- FAULT --> FLED
    LSP -- FAULT --> FLED
    SWE -- FAULT --> FLED
    I2C -- FAULT --> FLED
    U1 -- +3V3, GP12/13 --> I2C
    U1 -- GP15, GP16 --> UI
    SWB -- TP6 --> U1
```

*Blocks by sheet. POWER and the barrel meet at the TPS2121 ahead of the buck. The buck, POWER's
5 V fallback and USB/DATA meet on `+5V_RAIL`. The core sits behind the core LM73100 and its
hold-up capacitor; ports A and B and the Pi bay draw from `+5V_RAIL` through their own TPS2553s.*

### Power tree

| Rail | Source | Feeds | Notes |
| --- | --- | --- | --- |
| `VBUS_PWR` | J6 POWER VBUS, after a TVS1800 | HUSB238 VIN, TPS2121 IN1 (with PR1 divider), U16 LM73100 IN | 5 V at attach, 9 V once the PD contract forms, 5 V for a bank without PD. The PR1 divider draws ~209 µA at 9 V. 4.7 µF here (USB allows 10 µF at attach) |
| `VBUS_DATA` | J1 USB/DATA VBUS, after the SMF5.0A TVS | U17 LM73100 IN | 4.7 µF here (USB allows 10 µF at attach). Not wired to Pico pin 40 (see `pico.kicad_sch`) |
| `VIN_BARREL` | J3, after AO4407A and a TVS1800 | TPS2121 IN2, U18 INA226 (barrel sense) | 7–16 V. The INA226 reads here, ahead of the switch, so it sees a battery whichever source runs the buck |
| `VIN_BUCK` | TPS2121 OUT | TPS54302 VIN | 9 V PD, barrel, or POWER's 5 V passed through (TPS2121 Table 9-3). 47 µF + 2 × 10 µF carry the buck through U9's fast switchover (5 µs typical) |
| `+5V_RAIL` | TPS54302 output (5.15 V), U16 out, U17 out | ports A/B and Pi bay TPS2553s, keep-alive load, U10 LM73100, U19 INA226 (rail sense) | Buck output is the rail; no diode on it (ADR 0009). Each LM73100 blocks back-feed into its source |
| `+5V_CORE` | U10 LM73100 | Pico VSYS pin 39, encoder TPS2553 | Hold-up capacitors here (2 × 1500 µF, 3.0 mF). U10's soft-start limits inrush into it from any source |
| `+3V3` | Pico RT6154 (pin 36) | buffers, pull-ups (incl. I2C0), LEDs, I2C TPS2553, INA226 VS ×2, POWER link ESD rail | Keep under 300 mA (Pico datasheet) |
| `+5V_PI` | U21 TPS2553 (Pi bay) from `+5V_RAIL` | Pi header J7 pins 2 and 4 | Off until GP11 goes high. The Pi's 3.3 V pins 1 and 17 stay unconnected: the two 3.3 V rails never join (ADR 0002 rule 10) |

**Who feeds the rail.** The firmware learns the case from the HUSB238 (attached, contract) and
the barrel INA226 (ADR 0009, ADR 0010).

| Plugged in | `VIN_BUCK` from | `+5V_RAIL` fed by | Keep-alive |
| --- | --- | --- | --- |
| 9 V PD bank on POWER | POWER, 9 V | buck | pulses |
| 9 V PD bank + barrel | POWER (wins above ~6.5 V); battery only watched | buck | pulses |
| 5 V on POWER: no PD, or no 9 V offer at 2 A | POWER's 5 V passed through; buck in dropout | U16 fallback, buck adds little | pulses |
| 5 V on POWER + barrel | barrel (POWER below threshold) | buck at 5.15 V; U16 reverse-biased | pulses (bank supplies ~0) |
| Barrel only | barrel | buck | off |
| Laptop on USB/DATA only | nothing; `VIN_BUCK` back-fed through the buck's high-side body diode [ASSUMPTION: bench check] | U17 | off |
| Laptop + any of the above | as above | buck (5.15 V beats the laptop's 5 V); U17 reverse-biased | as above |

**Power budget on this board.** ADR 0003 sets the device budgets (core 0.5 A, handset 0.3 A,
eFinder 1.0 A, GoTo logic 0.2 A). This table shows where those currents flow on the board.

| Load | Rail | Board limit | Normal worst case |
| --- | --- | --- | --- |
| Pico 2 W + radio | `+5V_CORE` | none | ~150 mA in TX bursts [ASSUMPTION: E01 measures it] |
| Encoders (2 × 88 mA max, S6/H6 D option; S2 is 85 mA) and their pull-ups (8 mA) | `+5V_CORE` | TPS2553, 234–303 mA | 184 mA |
| I2C device | `+3V3` | TPS2553, 116–158 mA at 3.3 V | ~100 mA at 5 V |
| HUSB238, INA226 ×2, I2C pull-ups | `VBUS_PWR`, `+3V3` | none | ~2 mA [ASSUMPTION: HUSB238 supply current from its datasheet] |
| Keep-alive pulse | `+5V_RAIL` | resistors: 100 / 200 mA | 200 mA, only while POWER is attached |
| Port A, B | `+5V_RAIL` | TPS2553, 1.20–1.375 A each | handset ~0.3 A, GoTo logic ~0.2 A |
| Pi bay (Pi Zero 2 W + USB camera) | `+5V_RAIL` | TPS2553, 1.20–1.375 A | ~1.0 A, the eFinder budget [ASSUMPTION: ADR 0011's open check measures it]; zero with GP11 low |
| **Core block (N6)** | | | ≤ 200 mA average (Phase 1); ~625 mA peak |
| **Core + handset + Pi eFinder + GoTo logic** | | | ~2.0 A: needs 9 V PD, a 3 A source or the barrel |
| **Ports A and B and the Pi bay at their limit (fault)** | | | ~4.8 A asked for the retry time only; the buck's limit (above 3 A) caps it on PD or barrel, and the core rides through on its hold-up |

The buck draws about 1.9 A from 9 V and about 2.45 A from 7 V at 3 A out (90 % efficiency,
*estimate*). Both sit inside the TPS2121's 3–4 A current limit and an 18 W (9 V / 2 A) bank.

On a laptop's USB 2.0 port (500 mA) the core peaks at about 320 mA (radio, encoders):
keep-alive no longer runs on a laptop (F15), so v1.0's note about pulses lining up with WiFi
bursts is closed.

On the 3.3 V rail, the carrier's own loads reach about 165 mA (I2C at its limit, LEDs, buffers,
pull-ups, two INA226s). That's just over half of the 300 mA guidance, before the RP2350 and radio's
own draw, which the datasheet doesn't separate.

**Heat and dew.** The box runs warm from its own losses: the core (~0.5–1 W), keep-alive pulses,
the buck (~10 % of what it delivers) and the TPS2121 (up to 0.63 W at 2.5 A, from its 100 mΩ
maximum on-resistance at 125 °C, about +45 °C over the board). A small ABS box in still air
rises roughly 20–40 °C per watt [ASSUMPTION: estimate; N8 bench check measures it], so the
inside should stay above the dew point. Parts are chosen to avoid hot spots (AO4407A over
AO3401A, keep-alive resistors on copper away from the module), since N8 also asks for +40 °C
ambient and the Pico is rated to 70 °C. A firmware "dew mode" that uses the keep-alive resistors
as a heater is a Phase 2 idea; the board needs nothing for it.

**KiCad sheet split.** The root sheet `trunnion.kicad_sch` holds only the sheet symbols, the
title block and the board notes.

| Sheet | Contents | ADR 0002 pins |
| --- | --- | --- |
| `pico.kicad_sch` | U1 Pico 2 W, decoupling, BOOTSEL button SW2, RUN and VSYS test pads, I2C0 pull-ups | all GP pins, as hierarchical labels |
| `power_input.kicad_sch` | J6 POWER USB-C, its TVS1800, U15 HUSB238 and its VSET/ISET resistors, POWER D± series resistors and U20 SRV05-4; J1 USB/DATA USB-C, its SMF5.0A, Rd, U2 SRV05-4; J3 barrel, AO4407A, gate divider, TVS1800; U18 INA226 (barrel) | GP12, GP13, GP26, GP27, TP1–TP3 |
| `power_rails.kicad_sch` | U9 TPS2121 and its PR1/CP2/ILM/SS parts, `VIN_BUCK` bulk, TPS54302 buck and inductor, U16/U17 LM73100 (5 V feeds), U10 LM73100 (core), hold-up capacitor, keep-alive load, U19 INA226 (rail), rail test pads | GP12, GP13, GP22 |
| `encoders.kicad_sch` | RJ-45 J2, encoder 5 V switch U4, pull-ups, ESD, RC, two 74LVC2G17 | GP18–GP21 |
| `accessory_port.kicad_sch` | One TTL serial port: USB-C, TPS2553, ESD, 330 Ω series resistors, CC pull-up, EN pull-down, FAULT pull-up, fault diode. Used twice: A "HANDSET", B "GOTO" | A: GP0–GP4; B: GP5–GP7, GP10, GP14 |
| `pi_bay.kicad_sch` | J7 2×20 female header, U21 TPS2553 with its ILIM, EN pull-down, FAULT pull-up and fault diode, series resistors on the four Pi lines, GP28 pull-down | GP8, GP9, GP11, GP17, GP28 |
| `panel_io.kicad_sch` | Status LED, fault LED and diode-OR, WiFi reset button SW1, I2C headers and their TPS2553, test-pad block | GP12, GP13, GP15, GP16 |

I2C0 (`I2C_SDA`, `I2C_SCL`) reaches `power_input`, `power_rails` and `panel_io` as hierarchical
labels; its pull-ups live once, on `pico.kicad_sch`. Both `accessory_port` instances are fitted
and carry the same values, so one sheet file serves them with no per-instance DNP or value change.
Port B keeps its enable on GP10 and its fault on GP14 (ADR 0002).

## Parts by block

"Ext" and "Basic" are JLCPCB library types. LCSC numbers and stock come from 2026-12-06 to
2026-12-09 snapshots of jlcpcb.com/parts, the JLCPCB parts API and lcsc.com; prices are at qty 1.
The 0805 and 0603 passives and the LED were checked on 2026-12-10.
"Preferred" means Preferred Extended: no loading fee in Economic PCBA. Only the BAT54C is one on
2026-12-09. Recheck when ordering. "Unverified" means the type or stock wasn't shown. **Who fits
it:** "JLC" means JLCPCB places it; "builder" means the builder solders it by hand (ADR 0007).

| Block | Choice | Runner-up | Why | JLCPCB / LCSC | Fits |
| --- | --- | --- | --- | --- | --- |
| Module | Raspberry Pi Pico 2 W, castellated | Same module on two 1×20 sockets | Owner. Pads plus plated holes reach TP1–TP3 and TP6. Nothing to work loose in the cold | Bought separately (C42394205 exists, Ext) | builder |
| USB-C receptacles (J1, J6 and ports A/B) | HRO TYPE-C-31-M-12, 16-pin USB 2.0 | GCT USB4105-GF-A | Stocked in depth. Stock KiCad footprint. One part for all four. SMT signal pins with through-board shell tabs. **Any substitute must have through-board shell tabs and a rating of ≥ 10,000 mating cycles** (layout rule 12) | C165948, Ext, ~125k. USB4105: C3020560, 0 stock | JLC |
| PD trigger (U15) | Hynetek HUSB238_002DD, DFN-10. 9 V by a 6.03 kΩ VSET, 2 A by a 10.5 kΩ ISET; I2C 0x08; falls back to the next lower PDO when 9 V at 2 A isn't offered. D+/D− (pins 2/3) left unconnected | Diodes AP33772SDKZ-13-FA02 (I2C 0x52, VSEL 82 kΩ): **0 in stock** | Resistor-set voltage that works with no firmware (N5) and an I2C report of the contract and Type-C current (F19). VIN 30 V, CC 25 V absolute max. CH224Q rejected: drives QC voltages on D±. HUSB238A rejected: no resistor-set voltage in I2C mode | C7471904, Ext, 9,816, $0.588 | JLC |
| Priority switch (U9) | TI TPS2121RUXR, VQFN-HR-12, 4.5 A, priority via PR1 | LTC4417-class 36 V switch with external FETs (~$4–5 more) | ADR 0009 decision 2. Reverse blocking both ways, current limit, ST pin. IN1/IN2/OUT 24 V absolute max, so the barrel TVS must clamp below 24 V | C485916, Ext, 18,078, $0.852 | JLC |
| Ideal diodes (U10 core, U16 POWER 5 V with OVP, U17 USB/DATA) | TI LM73100RPWR, 5.5 A, 28 V absolute max, OVLO pin (1.183–1.223 V), dVdt soft-start, reverse block in ≤ 1 µs, RON ≤ 44.85 mΩ | U16: TPS259470A (C3662799, Ext, ~$1.3) or AW32901 (fixed 5.83–6.07 V trip, no reverse block, C407920). U10/U17: none: LM66200 (C3235556) and TPS2116 (C3235557) are 6 V absolute max, below U16's 6.21 V worst-case trip | One part does over-voltage cut-off, ideal diode and soft-start, so ADR 0009's "OVP switch then ideal diode" is one package and the hold-up keeps an inrush limit. One type in three places. The LM66100 (1.5 A absolute max) can't carry the 2–3 A POWER fallback. The OVLO pin at 9 V is settled in open question 18 | C3210761, Ext, 13,155, $1.079 | JLC |
| Voltage sense (U18 barrel, U19 rail) | TI INA226AIDGSR, VSSOP-10, voltage only | INA226AIDGST (C2653870, same footprint, 0 in stock) | Bus 0–36 V, 40 V absolute max; 0.1 % gain error max; no calibration. FINA226M clone not chosen; INA219AIDCNR (C87469) is the fallback, different footprint | C49851, Ext, 31,525, $0.664 ($0.551 from 10), Economic PCBA (2026-12-09) | JLC |
| Pi bay header J7 | 2×20 female socket, 2.54 mm, through-hole, 8.5 mm tall. About 11 mm from the board to the Pi with the header's plastic | Two 1×20 female sockets | Takes a Pi Zero 2 W or 2 WH face down (ADR 0011). Builder fit keeps it off the loading-fee count | C25503128, 3,746, $0.138. Second source C5124634, also 8.5 mm | builder |
| Pi bay standoffs | Two M2.5 × 11 mm, at the Pi's free edge | — | Hold the edge opposite J7, so the camera plug can't lever the Pi out | Any supplier; not on the JLCPCB order | builder |
| USB/DATA VBUS TVS | SMF5.0A, SOD-123F | SMBJ5.0A | Clamps hot-plug and ESD on `VBUS_DATA` (5 V only: no PD on this port) | C3035812 or C284108, Ext | JLC |
| Barrel and POWER VBUS TVS (×2) | TI TVS1800DRVR, WSON-6 2 × 2, flat clamp. VRWM 18 V; VBR 19.5–23.8 V; clamp ≤ 23.4 V at 40 A 8/20 µs, 27 °C | none found: TVS2200 clamps to 27.7 V; TVS1801 to 28.8 V; Semtech TDS has nothing between 14 and 22 V; SMBJ16A clamps ~26 V | Keeps the TPS2121's IN pins under 24 V where the SMBJ18A (29.2 V) can't. One part on both 9–16 V inputs. **Thin margin:** 24.7 V max at 35 A, 125 °C, from VRWM (open question 20) | C2649846, Ext, 5,317, $0.508 (C56260692 is a clone; don't use) | JLC |
| Barrel jack J3 | XKB DC-005-5A-2.0, through-hole, 5 A / 24 V | Würth 694106106102 | Owner: standard non-locking jack. 2.0 mm pin takes 5.5 × 2.1 mm plugs | C381116, Ext, ~5k | builder |
| Reverse-polarity FET | AOS AO4407A, SOP-8, −30 V, VGS ±25 V; RDS(on) ≤ 13 mΩ at −10 V, ≤ 17 mΩ at −6 V (25 °C) | AOS AO4407C (C469397, 43,837, $0.143): about $0.20 a board cheaper, but the only datasheet found (Rev 1.0, 2019) is marked Preliminary, so its figures aren't guaranteed (question 28). AO3401A (Basic, but ~0.3 W hot spot at 7 V in) | Owner: low loss, no hot spot. ≤ 0.1 W at worst case (7 V in, 3 A out). Buy the AOS part only: clones may rate the gate at ±20 V | C16072, Ext, 13,294, $0.340 | JLC |
| FET gate divider | 100 kΩ gate to source, 10 kΩ gate to GND | 15 V zener + 100 kΩ, needed if Q2 ever becomes a ±20 V part | Puts 91 % of the input on the gate: 6.4 V at 7 V in, 14.5 V at 16 V, ≤ 22.5 V at the TVS1800's 24.7 V worst case, inside the FET's ±25 V | C25741, C25744, **Basic** | JLC |
| Buck | TI TPS54302DDCR, 4.5–28 V, 3 A, 400 kHz, TSOT-23-6 | Diodes AP62300 (18 V max, no margin) | Owner. 28 V recommended max covers the TVS clamp. EN at its default so it runs through the 5 → 9 V change | C311983, Ext, ~$0.11–0.24 | JLC |
| Buck inductor | 10 µH shielded, Isat 9 A, Irms 6 A, DCR ≤ 40 mΩ, ≤ 4.0 mm tall (PROD PSPMAA1040H-100M-ANP) | SOREDE SRYH.1040C.YF100MT00 (C5123009, 606): compare the pads first | At 16 V in, 3 A, −20 % inductance and 290 kHz the peak is 3.75 A, under the TPS54302's 4 A minimum limit. 6.8 µH would reach 4.11 A | C705343, Ext, 18,897, $0.23 | JLC |
| `VIN_BUCK` bulk | 47 µF ±20 %, 35 V polymer, 6.3 × 6 mm, −55 to +105 °C (AISHI SVZ1VM470E06E00RAXXX) | KNSCHA 47 µF 35 V electrolytic (C2836440, Ext, 275,822, $0.033): cheaper, but its ESR rises in the cold. No Basic 47 µF part is rated above 10 V | Carries the buck through U9's fast switchover. Polymer keeps its ESR at −10 °C (N8). With the ceramics and J6's 4.7 µF, POWER sees at most ~86 µF, under USB PD's 100 µF (question 22) | C721322, Ext, 40,230, $0.075 | JLC |
| `VIN_BUCK` ceramics (×2) | 10 µF 50 V X5R, 1206 | — | The buck's input ceramics | C13585, **Basic**, $0.073 | JLC |
| VBUS capacitor at J6 and J1 | 4.7 µF 50 V X7R, 1206 | 10 µF: over USB's 10 µF attach limit with its tolerance | Local bypass within the attach limit | C29823, **Basic**, $0.056 | JLC |
| Hold-up capacitors (×2) | 1500 µF ±20 %, 10 V polymer, 10 mm can, 12.5 mm tall at most, 10 mΩ (Yunxing SPT1AM152G12TRVZC) | Two 1000 µF 10 V polymers (C54321570, 1,731): 4.4 ms. No datasheet found, so compare the pads first | 3.0 mF holds the core for ~6.7 ms at 450 mA with 1 V of droop, 5.3 ms at −20 %. Two surface-mount cans cost less than five 470 µF ones, and JLCPCB places them (owner). Polymer keeps its ESR and capacitance at −10 °C (N8). Leakage ≤ 3 mA each | C22395161, Ext, 608, $0.22 each | JLC |
| ESD arrays (J1 data/CC, POWER D±, each port, encoders) | SRV05-4, SOT-23-6 | ST USBLC6-2SC6 | One part per 4-signal group. On ports A and B it guards TX, RX and CC. On POWER it guards the two link lines, rail on `+3V3` | C384887, Ext. Confirm ≤ 5 pF (USB full speed) | JLC |
| Current-limited switch (×5) | TI TPS2553DDBVR, called TPS2553 in this document; 2.7–6.5 V, 7 V absolute max, ≤ 135 mΩ over temperature | TI TPS2553DBVR (C55266, $0.540) | Adjustable limit, open-drain FAULT, active-high EN, reverse blocking. Holds a constant current in overload | C521201, Ext, 13,301, $0.197 | JLC |
| HUSB238 I2C links (×2) | 0 Ω jumper, 0805, between U15 SDA/SCL and `I2C_SDA`/`I2C_SCL` | Direct traces | Lets the builder cut U15 off I2C0 with a soldering iron if its pins load the bus while POWER is unplugged (open question 23). Without them U15 can't report the contract (F19); everything else works | C17477, **Basic** [ASSUMPTION: confirm at order] | JLC |
| Port series resistors (×4) | 330 Ω, 0805, on both ports | 220 Ω | Meets ADR 0002 rule 6's 220 Ω minimum on GOTO: a ±12 V RS-232 line puts under 35 mA into the clamp. One value on both ports keeps the two sheet instances identical. 0805 as for the encoders | Basic | JLC |
| Pi bay series resistors | 1 kΩ ×3 (GP8, GP9, GP28), 100 Ω ×1 (GP17), 0805 | — | ADR 0002 rule 10: limit current into an unpowered Pi. GP17 is 100 Ω because of the Pi's own GPIO3 pull-up (net list, open question 26) | C17513 (1 kΩ), C17408 (100 Ω), **Basic** | JLC |
| Encoder series resistor (×4) | 220 Ω, 0805 | 100 Ω | Limits current into the ESD array from a stray RS-232 cable (±12 V → under 40 mA) and from ESD. 0805 so a strike can't arc across it | Basic | JLC |
| Encoder pull-up (×4) | 2.7 kΩ ±1 %, 0805 | 2.2 kΩ | Broadcom requires this value on its HEDS-9040/9140 modules, the family US Digital's EM1 replaces; US Digital gives no value for the EM2. ≤ 2.1 mA into an output rated 5 mA. 0805 because a stray −12 V RS-232 line puts about 107 mW in it, over an 0603's 100 mW | C17530, **Basic** | JLC |
| Encoder buffer (×2) | Nexperia 74LVC2G17GW, SOT-363 | TI SN74LVC2G17DBVR (clone Ioff unverified) | Inputs tolerate 5.5 V even unpowered | C80500, ~$0.05 | JLC |
| Encoder connector | RJ-45 8P8C through-hole, no magnetics | — | Owner. Nexus pinout | C2683357 or C7205133, unverified | builder |
| Keep-alive FET | AO3400A, SOT-23 | DMG3404L | Logic-level gate. Basic part | C20917, **Basic** | JLC |
| Keep-alive resistors (×12) | 300 Ω ±1 %, 1206: six in parallel make each 50 Ω load | One 49.9 Ω 2512 per load (Extended) | 100 mA and 0.5 W per load during a pulse, under 0.09 W in each resistor. Takes more board area than two 2512s | C17887, **Basic**, $0.004 | JLC |
| Keep-alive jumper | 1×2 2.54 mm header + shunt | Solder jumper | Owner: no tools to change it | C492403-class | builder |
| Fault-LED diodes | BAT54C ×5, SOT-23, one per flag, both anodes tied | BAT54AW ×3 | Schottky drop leaves room for a red LED from 3.3 V. One per flag fits the per-port sheets | C37704, Preferred, 452k, $0.014 | JLC |
| LEDs (status, fault) | Red 0805 (NCD0805R1) | KT-0603R (C2286, Basic), 0603 | Dark-safe colour | C84256, **Basic**, $0.013 | JLC |
| Buttons (×2) | XKB TS-1187A-B-A-B, SMD | Any 3 × 4 mm SMD tact switch | Basic part, stock footprint | C318884, **Basic** | JLC |
| I2C headers | JST SM04B-SRSS-TB (Qwiic) + 1×4 2.54 mm, both unpopulated | BM04B-SRSS-TB (vertical) | Owner: both | C160404, Ext. Header C492403 | builder (optional) |
| Port CC pull-up (×2) | 39 kΩ ±1 %, 0603 | 33 kΩ + 5.6 kΩ, 0805 in series | 0603 because 39 kΩ isn't a Basic part in 0805 (ADR 0007) | C23153, **Basic** | JLC |
| Passives | 0805 resistors and MLCCs unless a row here says otherwise; 1 % on every ILIM, feedback, PR1, CP2, OVLO and VSET resistor | 0603, only for the reasons in ADR 0007 | Every resistor is a Basic value; odd values are made from two or three in series. 100 nF: one 50 V X7R type (C49678) on every net. 22 µF: 25 V X5R (C45783). 47 pF: C0G (C14857) | Basic | JLC |

### Values that fall out of the datasheets

TPS2553D limits use the datasheet equations (SLVSDL7), I_OS,min = 25230 / R^1.016 and
I_OS,max = 22980 / R^0.94 (mA, R in kΩ).

| Output | R_ILIM (1 %) | Limit, min–max |
| --- | --- | --- |
| Ports A/B, Pi bay | 20.0 kΩ | 1.20–1.375 A (datasheet table) |
| Encoder 5 V | 100 kΩ | ≈ 234–303 mA; load ≤ 184 mA |
| I2C 3.3 V | 200 kΩ (range 15–232 kΩ) | ≈ 116–158 mA |

**Power path** (worst case from guaranteed figures and 1 % resistors):

| Part | Setting | Value | Result | Source |
| --- | --- | --- | --- | --- |
| TPS2121 U9 | PR1 divider from IN1 (`VBUS_PWR`) | 33 kΩ over 10 kΩ, 1 % (C17633, C17414) | PR1 above CP2 gives POWER priority: about 6.45 V nominal, 5.97–7.13 V over tolerance (`+3V3` ±5 %, 1 % resistors, 5–40 mV comparator offset). 5.5 V USB loses. A 9 V contract wins: 8.55 V min less ~0.5 V of cable drop at 2 A leaves ~8.05 V. At the TVS1800's 24.7 V worst case PR1 reaches at most 5.83 V, under its 6 V absolute maximum | SLVSEA3F Table 9-3, VOFST |
| TPS2121 U9 | CP2 divider from `+3V3` | 12 kΩ over 10 kΩ, 1 % (C17444, C17414) | 1.5 V nominal, ≥ 1.41 V: above VREF's 1.10 V maximum, which turns on fast switchover, 5 µs typical (no maximum given; bench check). Until `+3V3` is up, CP2 is low and the threshold is 4.2–4.8 V, so a 5 V bank may run the buck for a moment before the barrel takes over; harmless | SLVSEA3F tFSW, VREF, Table 9-3 |
| `VIN_BUCK` | Capacitance seen from POWER after the contract | 47 µF ±20 % + 2 × 10 µF + J6's 4.7 µF | ≤ ~86 µF. The rail's and the core's capacitors sit behind U16 and U10, which limit their charging current. Calculated dip below the switchover threshold at a 2 A load: ~0.2 V | USB PD R3.3 cSnkBulkPd: 100 µF max |
| TPS2121 U9 | OV1, OV2 | to GND | Over-voltage inputs unused | SLVSEA3F |
| TPS2121 U9 | ILM | 20 kΩ + 10 kΩ = 30 kΩ | 3–4 A less about 0.6 %; covers ~2.45 A from 7 V | SLVSEA3F (ILM = 65.2 / R^0.861 is guaranteed only at table points; the nearest is 29.8 kΩ, 3–4 A) |
| TPS2121 U9 | SS | 100 nF [ASSUMPTION] | ~780–880 V/s, **typical only** (Table 9-1). About 50–75 mA into `VIN_BUCK`'s 67–86 µF. The guaranteed inrush bound is ILM, not SS | SLVSEA3F |
| TPS2121 U9 | IN1/IN2 rating against the TVS | 24 V absolute max | TVS1800 ≤ 23.4 V at 27 °C, 40 A 8/20 µs: OK. 24.7 V at 125 °C from VRWM: over, accepted at +40 °C maximum ambient (question 20). SMBJ18A's 29.2 V: rejected | SLVSEA3F §7.1; SLVSED4A §7.6; Vishay 88392 |
| TPS2121 U9 | Only IN1 present, below threshold | — | OUT = IN1: a bank without PD runs `VIN_BUCK` at 5 V | SLVSEA3F Table 9-3 |
| LM73100 U16 (POWER 5 V) | OVLO divider from `VBUS_PWR` | 20 kΩ + 20 kΩ over 10 kΩ, 1 % | Opens at 5.82–6.21 V: above vSafe5V's 5.5 V, below the TPS2553's 6.5 V recommended maximum. Closes again at 5.29–5.67 V, so a source at 5.25 V or less always reconnects after a spike | SNOSDC0A, OVLO rising 1.183–1.223 V, falling 1.076–1.116 V |
| LM73100 U17 (USB/DATA) | OVLO divider from `VBUS_DATA` | same as U16 | Protects the rail from a non-compliant source above 5.82–6.21 V | SNOSDC0A |
| LM73100 U10 (core) | OVLO | to GND | Ideal diode and soft-start only; 0 V never reaches the cut-off threshold | SNOSDC0A Figure 8-10 ties OVLO to GND the same way |
| LM73100 U10 | dVdt capacitor | 100 nF 50 V X7R (C49678, Basic) in series with 100 Ω (C17408) | ~60 mA typical into 3.0 mF; ~150 mA worst case with the capacitors at +20 %; ramp up to ~520 ms. Leaves room for the core inside USB PD's 500 mA standby limit | SNOSDC0A §7.3.4.1 (100 Ω advised above 10 nF) |
| LM73100 U16, U17 | dVdt capacitor | from the datasheet equation at the schematic | Rail ramp within a bank's or laptop's inrush tolerance | SNOSDC0A |
| HUSB238 U15 | VSET | 4.7 kΩ + 1 kΩ + 330 Ω = 6.03 kΩ | 9 V request | HUSB238 Table 5 (6.04 kΩ = 9 V) |
| HUSB238 U15 | ISET | 10 kΩ + 510 Ω = 10.51 kΩ | 2 A. Covers the buck's ~1.9 A at 9 V; an 18 W (9 V / 2 A) bank qualifies. The chip skips a 9 V offer below 2 A (such as 9 V / 1.67 A) and the box runs at 5 V (ADR 0009 decision 1) | HUSB238 Table 6 (10.5 kΩ = 2 A); "RDO determination" |
| INA226 U18, U19 | A1 / A0 | U18: SCL / SDA; U19: SCL / SCL | U18 at 0x4E (barrel), U19 at 0x4F (rail). No clash with 0x08 (HUSB238), 0x40, 0x44, 0x45 | SBOS547C Table 6-2 |
| I2C0 pull-ups | `I2C_SDA`, `I2C_SCL` to `+3V3` | 4.7 kΩ, fitted | 0.7 mA sink; 100 kHz bus. On `+3V3`, not `+3V3_I2C`: the INA226's SCL is rated to VS + 0.3 V with VS on `+3V3`, and the board's own parts must stay readable when U8 cuts the header | SBOS547C §5.1 |

Notes on the power path:

- **During the 5 → 9 V change**, U16 passes up to its trip voltage (≤ 6.21 V) onto
  `+5V_RAIL` for a few tens of µs. The TPS2553s (6.5 V) and U10 (28 V) tolerate it; the 3.0 mF hold-up
  behind U10 keeps `+5V_CORE`, and so Pico VSYS (5.5 V max), near 5.2 V. PD slews at ≤ 30
  mV/µs (USB PD R3.0). At that rate the rail spends about 25 µs above 5.5 V, including U16's
  1.1 µs response; a slower source takes longer. Bench check below.
- **Plug-in spikes.** Cable inductance can ring VBUS past the trip voltage at plug-in. U16 and U17
  then open, and close again by themselves once VBUS falls below 5.29–5.67 V. A source that sits
  between 5.29 V and 5.5 V is in spec but might stay switched off until it is replugged. Bench
  check below.
- **Buck back-feed.** With only a laptop on USB/DATA, `+5V_RAIL` reaches `VIN_BUCK` through
  the TPS54302's high-side body diode at about 4.3 V, which may exceed its 3.8–4.4 V UVLO. The
  datasheet doesn't cover this. The TPS2121 blocks it from reaching POWER or the barrel. Bench
  check below.
- **Buck EN** stays at its default (pulled up from VIN), so the buck runs through the 5 → 9 V
  change and U16 hands over to it without a gap.

These are computed from the TPS54302 datasheet while drawing the schematic, then noted on the
sheet: the buck feedback divider for 5.15 V, and the input and output capacitors. The inductor is
10 µH (see [Parts by block](#parts-by-block)).

The encoder input filter is 1 kΩ in series and 47 pF to GND at the buffer: τ = 47 ns, corner
≈ 3.4 MHz, above N2's 1 MHz. The pull-ups are 2.7 kΩ to `+5V_ENC`. They lift the high
level of the encoders' 5 V TTL outputs, let open-collector encoders work, and make an unplugged
jack read idle high.

Each line also has 220 Ω in series between the pull-up node and the ESD array (ADR 0002 rule 9).
The pull-up sits on the jack side, so the resistor forms no divider with it. Only the clamp's few
pF follow it, so it doesn't slow N2's edges.

## Net list by block

Module pin numbers come from ADR 0002. Net names are the ones to use in KiCad. "DNP" marks parts
not fitted at assembly.

**`pico.kicad_sch`: U1 Pico 2 W**

| U1 pin | Net | Notes |
| --- | --- | --- |
| 40 VBUS | NC | Leave open. Wired to `VBUS_DATA`, the module's Schottky D1 would feed VSYS and the hold-up capacitor around U17's over-voltage cut-off and U10's soft-start, breaking the USB inrush limit. Firmware must not use the VBUS sense (WL_GPIO2): D1's reverse leakage can make it read high. USB data works without it |
| 39 VSYS | `+5V_CORE` | Main supply, from U10 and the hold-up capacitor (ADR 0003) |
| 37 3V3_EN | NC | Module pulls it up |
| 36 3V3 | `+3V3` | Keep the load under 300 mA |
| 35 ADC_VREF | NC | |
| 33 AGND | `GND` | |
| 31 / 32 GP26 / GP27 | `PWR_TX` / `PWR_RX` | POWER link (ADR 0009 decision 8); see `power_input` |
| 16 / 17 GP12 / GP13 | `I2C_SDA` / `I2C_SCL` | 4.7 kΩ to `+3V3` each, fitted, on this sheet |
| 30 RUN | `RUN` | Test pad for bench-harness reset. Internal ~50 kΩ pull-up |
| 3, 8, 13, 18, 23, 28, 38 | `GND` | |
| TP1 pad | `GND` | USB ground. Plated hole |
| TP2 pad | `USB_DM` | → J1 A7/B7. Plated hole |
| TP3 pad | `USB_DP` | → J1 A6/B6. Plated hole |
| TP6 pad | `BOOTSEL` | → SW2 → GND. Plated hole. No series resistor: the module has 1 kΩ (R11) between TP6 and the chip |
| TP4, TP5 | no pad, copper voided | Datasheet: TP4 "do not use", TP5 "not recommended" |

**`power_input.kicad_sch`: POWER, USB/DATA, barrel and barrel sense**

| Part | Pin | Net | Notes |
| --- | --- | --- | --- |
| J6 USB-C "POWER" | A4/A9/B4/B9 VBUS | `VBUS_PWR` | D_TVS3 TVS1800 to GND; 4.7 µF + 100 nF |
| J6 | A5 CC1 / B5 CC2 | `PWR_CC1` / `PWR_CC2` | To U15 only: no ADC, resistor or capacitor (ADR 0002 rule 4) |
| J6 | A6/B6 D+ (rows tied) | `PWR_DP` → 330 Ω → `PWR_TX` | **GP26** (pin 31). Core transmits on D+ (ADR 0002 rule 5) |
| J6 | A7/B7 D− (rows tied) | `PWR_DM` → 330 Ω → `PWR_RX` | **GP27** (pin 32). Core receives on D− |
| U20 SRV05-4 | I/O ×2, VDD | `PWR_TX`, `PWR_RX` (GPIO side of the resistors); rail `+3V3`; other two I/O NC | A charger's 5 V on D± puts ≤ ~3 mA into the clamp through 330 Ω. GP26 stays an input until a hub says hello (firmware) |
| J6 | SBU1/SBU2 | NC | |
| U15 HUSB238 | VIN | `VBUS_PWR` | Decoupling per datasheet [ASSUMPTION: value at the schematic] |
| U15 | CC1 / CC2 | `PWR_CC1` / `PWR_CC2` | |
| U15 | D+ / D− (pins 2/3) | NC, no trace | Owner, 2026-12-08: keeps the trigger off the hub link. Hynetek (#15): D± may be left open without affecting PD (open question 23) |
| U15 | VSET / ISET | 4.7 kΩ + 1 kΩ + 330 Ω to GND / 10 kΩ + 510 Ω to GND | 9 V / 2 A, per the values table |
| U15 | SDA / SCL | `PD_SDA` / `PD_SCL` → 0 Ω each → `I2C_SDA` / `I2C_SCL` | Address 0x08. Powered from `VBUS_PWR` only, so it answers only while POWER is attached. Hynetek didn't say whether its pins load the bus when unpowered; the 0 Ω links let the builder remove it from I2C0 if the bench check fails (open question 23). Place the links next to U15 |
| U15 | GATE | NC | Not used: the TPS2121 does the switching |
| U15 | exposed pad | `GND` | |
| J1 USB-C "USB/DATA" | A4/A9/B4/B9 VBUS | `VBUS_DATA` | SMF5.0A to GND; 4.7 µF + 100 nF (USB inrush rule: ≤ 10 µF) |
| J1 | A6/B6 D+ | `USB_DP` | 90 Ω differential pair to TP3 |
| J1 | A7/B7 D− | `USB_DM` | to TP2 (the 27 Ω series resistors are on the module) |
| J1 | A5 CC1 / B5 CC2 | `DATA_CC1` / `DATA_CC2` | 5.1 kΩ to GND each (Rd), nothing else |
| U2 SRV05-4 | I/O ×4, VDD | `USB_DP`, `USB_DM`, `DATA_CC1`, `DATA_CC2`; rail `VBUS_DATA` | at J1 |
| J3 barrel | centre / sleeve | `VIN_JACK` / `GND` | Centre positive |
| Q2 AO4407A | D / S / G | `VIN_JACK` / `VIN_BARREL` / `Q2_G` | Body diode conducts first, then the gate turns it fully on. Reversed input leaves it off |
| R_G1 100 kΩ | | `Q2_G` → `VIN_BARREL` | Gate to source |
| R_G2 10 kΩ | | `Q2_G` → `GND` | With R_G1, VGS is 91 % of the input: ≤ 22.5 V in a surge. Draws 0.15 mA at 16 V |
| D_TVS2 TVS1800 | | `VIN_BARREL` → `GND` | At Q2's source, ahead of everything else on `VIN_BARREL` |
| U18 INA226 (barrel) | VBUS, IN+, IN− | `VIN_BARREL` (all three tied) | Voltage only, no shunt (ADR 0010) |
| U18 | A1 / A0 | `I2C_SCL` / `I2C_SDA` | 0x4E |
| U18 | SDA / SCL, VS, GND | I2C0, `+3V3` with 100 nF, `GND` | |
| U18 | ALERT | `ENC_EN` (to U4 EN, 100 kΩ pull-up to `+3V3`) | Forced alert turns the encoders off at the low-battery cutoff (ADR 0012) |

**`power_rails.kicad_sch`**

| Part | Pin | Net | Notes |
| --- | --- | --- | --- |
| U9 TPS2121 | IN1 / IN2 / OUT | `VBUS_PWR` / `VIN_BARREL` / `VIN_BUCK` | IN1 has priority above the PR1 threshold |
| U9 | PR1 | divider `VBUS_PWR` → 33 kΩ → PR1 → 10 kΩ → GND | ~6.45 V threshold, against CP2 |
| U9 | CP2 | divider `+3V3` → 12 kΩ → CP2 → 10 kΩ → GND | 1.5 V; turns on fast switchover |
| U9 | OV1 / OV2 | `GND` | |
| U9 | ILM / SS | 20 kΩ + 10 kΩ to GND / 100 nF to GND | |
| U9 | ST (status, open drain) | `PRI_ST`: 10 kΩ to `+3V3`, test pad | High = IN1 (POWER). No spare GPIO; firmware infers the source from U15 and U18; the pad lets the bench harness see it. Pin rated 6 V |
| — | `VIN_BUCK` | 47 µF bulk + 2 × 10 µF + 100 nF; test pad | |
| U3 TPS54302 | VIN / EN / SW / BOOT / FB | `VIN_BUCK` / default (pulled up from VIN) / `BUCK_SW` / 100 nF to SW / divider | The 2 × 10 µF and 100 nF on `VIN_BUCK` go next to the VIN pin |
| L1 | | `BUCK_SW` → `+5V_RAIL` | Buck output is the rail; feedback divider for 5.15 V senses `+5V_RAIL` |
| U16 LM73100 (POWER 5 V) | IN / OUT | `VBUS_PWR` / `+5V_RAIL` | OVLO (20 kΩ + 20 kΩ) / 10 kΩ from `VBUS_PWR`; dVdt capacitor |
| U17 LM73100 (USB/DATA) | IN / OUT | `VBUS_DATA` / `+5V_RAIL` | Same OVLO divider from `VBUS_DATA`; dVdt capacitor |
| — | `+5V_RAIL` | 22 µF + 100 nF; test pad | Feeds the three port switches, keep-alive, U10, U19 |
| R_KA1a–f, 300 Ω 1206 ×6 in parallel | 1–2 | `+5V_RAIL` → `KA_D` | 50 Ω, always in circuit |
| R_KA2a–f, 300 Ω 1206 ×6 in parallel | 1–2 | `+5V_RAIL` → `KA_J` | 50 Ω |
| JP1 1×2 header | 1–2 | `KA_J` – `KA_D` | Shunt on: 200 mA. Off: 100 mA |
| Q1 AO3400A | D / S / G | `KA_D` / `GND` / `KA_G` | |
| — | `KA_EN` | **GP22** (pin 29) | 100 Ω `KA_EN`→`KA_G`; 4.7 kΩ `KA_EN`→GND (E9: ≤ 8.2 kΩ, off at boot) |
| U19 INA226 (rail) | VBUS, IN+, IN− | `+5V_RAIL`, tapped at the node feeding the port switches | Voltage only (ADR 0010) |
| U19 | A1 / A0 | `I2C_SCL` / `I2C_SCL` | 0x4F |
| U19 | SDA / SCL, VS, GND, ALERT | I2C0, `+3V3` with 100 nF, `GND`, NC | |
| U10 LM73100 (core) | IN / OUT / OVLO | `+5V_RAIL` / `+5V_CORE` / GND | dVdt: 100 nF in series with 100 Ω to GND; sets inrush into the hold-up |
| C_HOLD1–2 | | `+5V_CORE` → `GND`, 1500 µF each | Test pad on `+5V_CORE` |

Pin names for the LM73100 (EN/UVLO, OVLO, dVdt, and any status pin) follow SNOSDC0A when the
symbol is drawn [ASSUMPTION: EN/UVLO tied to IN for always-on].

**`encoders.kicad_sch`: RJ-45 J2 (Nexus DSC pinout)**

| J2 pin | Raw net | Path | Buffered net | GPIO |
| --- | --- | --- | --- | --- |
| 1 | `AZ_B_RAW` | 2.7 kΩ to `+5V_ENC`, 220 Ω, SRV05-4, 1 kΩ, 47 pF, U5 B | `AZ_B` | **GP19** (pin 25) |
| 2 | `+5V_ENC` | — | — | — |
| 3 | `AZ_A_RAW` | same, U5 A | `AZ_A` | **GP18** (pin 24) |
| 4 | `GND` | — | — | — |
| 5 | `ALT_B_RAW` | same, U6 B | `ALT_B` | **GP21** (pin 27) |
| 6 | `+5V_ENC` | — | — | — |
| 7 | `ALT_A_RAW` | same, U6 A | `ALT_A` | **GP20** (pin 26) |
| 8 | `GND` | — | — | — |

- **U4 TPS2553 (encoder supply):** IN `+5V_CORE`, OUT `+5V_ENC`, EN on `ENC_EN` (U18 ALERT, 100 kΩ
  pull-up to `+3V3`, ADR 0012), ILIM 100 kΩ, FAULT `FLT_ENC` to the fault-LED diode only (no GPIO).
- **`+5V_ENC`:** 22 µF + 100 nF, placed at J2 pins 2 and 6.
- **U5, U6 74LVC2G17:** VCC `+3V3` with 100 nF.
- **U7 SRV05-4:** the four raw lines, with its rail pin on `+5V_ENC`.

**`accessory_port.kicad_sch`, per instance (port A "HANDSET", port B "GOTO")**

| Element | Net (instance x) | Port A | Port B |
| --- | --- | --- | --- |
| Core TX → 330 Ω → receptacle D+ (A6/B6) | `Px_TX` | **GP0** (pin 1), UART0 | **GP5** (pin 7), PIO2 |
| Receptacle D− (A7/B7) → 330 Ω → core RX | `Px_RX` | **GP1** (pin 2), UART0 | **GP6** (pin 9), PIO2 |
| CC1 (A5) + CC2 (B5) tied → 39 kΩ to `+3V3`; 1 kΩ to GPIO | `Px_CC` | **GP2** (pin 4) | **GP7** (pin 10) |
| TPS2553 EN; 4.7 kΩ to GND (E9) | `Px_EN` | **GP3** (pin 5) | **GP10** (pin 14) |
| TPS2553 FAULT; 10 kΩ to `+3V3`; fault-LED diode | `Px_FLT` | **GP4** (pin 6) | **GP14** (pin 19) |
| TPS2553 IN / OUT | `+5V_RAIL` / `+5V_Px` | | |
| Receptacle VBUS A4/A9/B4/B9 | `+5V_Px`; 22 µF + 100 nF | | |
| SRV05-4 | `Px_TX`, `Px_RX`, `Px_CC` after the series resistors; rail `+5V_Px` | | |
| ILIM | 20.0 kΩ 1 % | | |
| SBU1/SBU2 | NC | | |

The crossover rule (ADR 0002 rule 5) holds on both ports: the core transmits on D+ and receives
on D−. 330 Ω on both meets rule 6's 220 Ω minimum for GOTO, so the instances are identical.

**`pi_bay.kicad_sch`: Pi Zero 2 W bay (ADR 0011, ADR 0002 rule 10)**

| Part | Pin | Net | Notes |
| --- | --- | --- | --- |
| J7 2×20 header | 2, 4 (5 V) | `+5V_PI` | From U21 |
| J7 | 6, 9, 14, 20, 25, 30, 34, 39 (GND) | `GND` | Every ground pin |
| J7 | 1, 17 (3.3 V) | NC | The two 3.3 V rails never join |
| J7 | 10 (GPIO15, RXD) | `PI_RXD` → 1 kΩ → `PI_TX` | **GP8** (pin 11), UART1 TX. An input until the Pi's 5 V is on |
| J7 | 8 (GPIO14, TXD) | `PI_TXD` → 1 kΩ → `PI_RX` | **GP9** (pin 12), UART1 RX. Firmware ignores it until GP28 is high |
| J7 | 5 (GPIO3) | `PI_GPIO3` → 100 Ω → `PI_SHDN` | **GP17** (pin 22). `gpio-shutdown`, active low. Open drain in firmware: driven low or left an input, never high. Pulled up by the Pi itself |
| J7 | 37 (GPIO26) | `PI_GPIO26` → 1 kΩ → `PI_RUN`; 4.7 kΩ `PI_RUN` → GND (E9) | **GP28** (pin 34). `gpio-poweroff` with `active_low`: high while the Pi runs; low when it is absent, unpowered or halted (2.7 V high through the divider) |
| J7 | every other pin | NC | ADR 0011 open check: whether the bay needs any other Pi signal |
| U21 TPS2553 (Pi bay) | IN / OUT | `+5V_RAIL` / `+5V_PI` | 22 µF + 100 nF on `+5V_PI` [ASSUMPTION: as the ports; check against the Pi's inrush] |
| U21 | EN | `PI_EN` ← **GP11** (pin 15); 4.7 kΩ to GND (E9) | A fitted Pi stays off until firmware turns it on |
| U21 | FAULT | `PI_FLT`: 10 kΩ to `+3V3`; fault-LED diode | No GPIO (ADR 0002 consequences); firmware sees a Pi that never raises GP28 |
| U21 | ILIM | 20.0 kΩ 1 % | 1.20–1.375 A |

GP17's series resistor is 100 Ω, not 1 kΩ (ADR 0002 rule 10). The Pi has a fixed 1.8 kΩ
pull-up on GPIO3 (Raspberry Pi's GPIO documentation; R23/R24 on the Zero 2 W schematic), so
1 kΩ would leave GPIO3 at about 1.2 V with GP17 low, above the Pi's input-low limit. 100 Ω gives
about 0.17 V and 1.7 mA (open question 26). The header is inside
the box, so the Pi lines get no ESD array. The firmware asks the Pi to shut down, waits for GP28
to fall (or a timeout), and only then drives GP11 low.

**`panel_io.kicad_sch`**

| Function | Net | GPIO | Circuit |
| --- | --- | --- | --- |
| Status LED (F9) | `LED_STATUS` | **GP16** (pin 21) | GP16 → 1 kΩ → red LED → GND. About 1.3 mA at full on; PWM dims it. Patterns: hardware interaction spec |
| WiFi reset (F18) | `BTN_WIFI` | **GP15** (pin 20) | SW1 to GND; 10 kΩ to `+3V3`. Active low |
| I2C SDA / SCL | `I2C_SDA` / `I2C_SCL` | **GP12 / GP13** (pins 16/17) | To both headers. Pull-ups are on `pico.kicad_sch`, to `+3V3`, fitted |
| I2C power | `+3V3_I2C` | — | U8 TPS2553: IN `+3V3`, EN tied to `+3V3`, ILIM 200 kΩ, FAULT `FLT_I2C` |
| Qwiic J4 | 1 GND, 2 `+3V3_I2C`, 3 SDA, 4 SCL | | Qwiic pin order |
| 2.54 mm J5 | 1 GND, 2 `+3V3_I2C`, 3 SDA, 4 SCL | | Same order as Qwiic |
| Fault LED | `FLT_ANY` | none | `+3V3` → 4.7 kΩ → red LED → `FLT_ANY`. One BAT54C per flag: both anodes on `FLT_ANY`, common cathode to `PA_FLT`, `PB_FLT`, `PI_FLT`, `FLT_ENC`, `FLT_I2C`. Any flag low lights it |

A sensor on the header that U8 has cut off can clamp I2C0 through its own ESD diodes and stop
the board's readings too (ADR 0010). The firmware times out and recovers; the board can't
prevent it.

**Test pads** (1.0 mm, bottom side; names in silkscreen):

- rails: `VBUS_PWR`, `VBUS_DATA`, `VIN_BARREL`, `VIN_BUCK`, `+5V_RAIL`, `+5V_CORE`, `+3V3`,
  `GND` ×2, `+5V_ENC`, `+5V_PA`, `+5V_PB`, `+5V_PI`, `+3V3_I2C`;
- signals: `RUN`, `AZ_A`, `AZ_B`, `ALT_A`, `ALT_B` (buffered), `PA_TX`, `PA_RX`, `PB_TX`,
  `PB_RX`, `PWR_TX`, `PWR_RX`, `I2C_SDA`, `I2C_SCL`, `PI_TX`, `PI_RX`, `PI_SHDN`, `PI_RUN`,
  `FLT_ANY`, `KA_D`, `PRI_ST`.

## Layout rules that shape the schematic

0. **Outline and port edges** (owner, 2026-12-09):
   - The board is a rectangle, and the enclosure is designed around it. Target 100 × 100 mm or
     less. JLCPCB's Economic PCBA limit for a single board, 470 × 500 mm, never binds; its low
     2-layer board price stops at 100 × 100 mm. Get a quote for 4 layers.
   - If it doesn't fit, make the board longer. Don't crowd the antenna or the power parts.

   | Edge | What sits there |
   | --- | --- |
   | Rear, at the Pico's USB end | Barrel, "POWER", "USB/DATA" |
   | Left, beside module pins 1–20 | A "HANDSET", B "GOTO" |
   | Right | The Pi's 65 mm USB side (camera port) towards the rear, the encoder RJ-45 towards the front |
   | Front, at the Pico's antenna end | Antenna, both LEDs, both buttons. No cables, and no metal connector in front of the antenna |

   - Four M3 mounting holes, one near each corner and clear of the antenna keep-out.
   - The right edge is the tightest: the Pi and the RJ-45 take about 81 of the 100 mm before holes
     and clearances [ASSUMPTION: estimate, until the footprints are placed].
1. **Antenna keep-out** (ADR 0002 rule 1; Pico 2 W datasheet §2.2.1):
   - Put the module at a board edge, with its 14 × 9 mm antenna keep-out at the end opposite the
     USB end.
   - Keep copper on every layer, parts and the silkscreen logo out of that area. Ideally the
     antenna end overhangs the board edge.
   - Plastic enclosure only, with no metal near the antenna.
   - GP13, GP18 and the antenna-end pins (GP14–GP17) route inward, away from the keep-out.
2. **Pico footprint** (ADR 0004):
   - Castellated pads, plus 1.5 × 1.5 mm TP1/TP2/TP3/TP6 pads that each carry a 0.9 mm plated hole.
     The builder solders the castellations from the top, then fills the TP pads from the back.
   - Remove or void the TP4 and TP5 pads.
   - Four unplated clearance slots for the solder bumps of the module's USB shell (positions and
     sizes in ADR 0004). Don't copy KiCad's 2.2 mm round holes: they cut the TP2 and TP3 pads.
     Route `USB_DP` and `USB_DM` clear of the slots.
   - No vias, traces or silkscreen under the module except the TP pads and their escapes. No
     parts under or within an iron's reach of the castellations.
   - Check pad positions against Pico 2 W datasheet Fig. 5 before release.
3. **Single-sided SMT, Economic PCBA** (ADR 0007): every JLCPCB-placed part on the top side, so
   one assembly pass covers the board. The bottom holds only test pads and the back of
   through-hole parts. 2 or 4 layers, 1.6 mm thick (rule 12), ≤ 50 boards an order. No part finer than
   0.4 mm pitch and nothing smaller than 0402, or the order moves to Standard PCBA ($1.53 on
   every part type, $25.56 setup, $8.21 stencil). Our own limit for passives is stricter
   (ADR 0007):
   - 0805 or larger by default. Use 0603 where an 0805 would loosen a layout the datasheet asks
     for, such as a bypass capacitor at its pin or the buck's input loop, or doesn't fit. Note the
     reason in the BOM.
   - Keep ceramic capacitors away from board edges and mounting holes, where flexing cracks them.
     One that must sit at a connector goes parallel to the board edge.
4. **USB/DATA and POWER at the module's USB end** (ADR 0002 rule 2):
   - J1 "USB/DATA" and J6 "POWER" both sit at the USB end, far enough apart that their labels
     read clearly.
   - `USB_DP` and `USB_DM` run as a short 90 Ω differential pair over solid ground, with TP1
     stitched to the plane. The plated holes in TP2/TP3 add a short stub, which is fine at
     12 Mbit/s.
   - POWER's `PWR_DP`/`PWR_DM` run to GP26/GP27 (pins 31/32), with the 330 Ω resistors and U20
     at J6.
   - J6's CC lines run short and direct to U15, with nothing else on them.
   - The enclosure covers the module's micro-USB.
5. **Power input at the USB end, next to J6 and J1:**
   - J3, Q2, both TVS1800s, U15, U9, the buck, U16 and U17 group together on the power edge.
     Each TVS1800 sits at its connector, with a short, wide path to ground.
   - Buck: follow the TPS54302 layout guide. Tight input-capacitor loop, short `BUCK_SW` node,
     feedback away from the inductor. Keep the switch node away from the antenna and the encoder
     inputs.
   - `VBUS_PWR`, `VIN_BARREL`, `VIN_BUCK` and `+5V_RAIL` carry up to about 3 A: use pours, not
     traces.
   - U19 taps `+5V_RAIL` at the node feeding the port switches; U18 taps `VIN_BARREL` at Q2.
   - U10 and the hold-up capacitor sit next to Pico VSYS (pin 39).
6. **Accessory ports on the left edge** (module pins 1–20):
   - Port A next to GP0–GP4; port B "GOTO" beside it, near GP5–GP7 and GP10, with GP14 routed
     inward from the antenna end.
   - Each load switch sits next to its receptacle, with the ILIM resistor within a few mm of the
     pin (datasheet).
   - ESD parts sit right at the receptacle pins.
7. **Pi bay** (ADR 0002 rule 10, ADR 0011):
   - J7 holds a 65 × 30 mm Pi Zero 2 W face down, outside the antenna keep-out and clear of the
     module's antenna end.
   - Face down mirrors the Pi's pin map: check pin 1 and the odd/even rows of J7 against the
     Pi's mechanical drawing before release.
   - Turn the Pi so its micro-USB OTG port faces the enclosure wall, at the camera-cable
     opening.
   - Parts within the Pi's outline are at most 5 mm tall, so no hold-up capacitors there. The gap
     is about 11 mm, and the Pi's own parts take up to 5.2 mm of it (distributor figure).
   - Two M2.5 holes for 11 mm standoffs at the Pi's free edge, opposite J7.
   - U21 next to J7 with a short pour to pins 2/4; the series resistors at J7.
8. **Crossover (ports A and B and POWER's data pins):** tie both receptacle rows (A6+B6, A7+B7)
   on every port. Silkscreen "TX→D+ / RX←D−" beside ports A and B and beside POWER, for whoever
   writes the handset and hub link specs and the GoTo cable wiring.
9. **Encoders on the right edge:** the RJ-45 sits near GP18–21 but outside the antenna end. The
   220 Ω resistors and ESD at the jack; the RC network and buffer next to the module.
10. **Heat:**
    - The twelve keep-alive resistors go on copper for heat, away from the module and the
      buffers. JP1 must be reachable with the lid off.
    - Give Q2, the TPS2121 (up to 0.63 W) and the LM73100s the copper their datasheets ask for.
      No part should run hot. Keep the Pi's own heat (it runs warm when solving) away from the
      Pico.
11. **Panel side:** the two buttons and the two LEDs share the front edge, beside the antenna
    keep-out but not inside it. Space the WiFi reset and BOOTSEL holes visibly apart and
    label them.
12. **Four USB-C openings** (ADR 0002 rule 7, ADR 0009, ADR 0011): A "HANDSET" and B "GOTO" on
    the left edge; "POWER" and "USB/DATA" at the USB end; plus an opening for the camera cable to
    the Pi's OTG port. The sockets get plugged in the dark with gloves on, so (owner, 2026-12-09):
    - **Solder the shell tabs.** All four through-board tabs on each socket must be soldered; they
      carry the plugging and side loads. Add solder-paste openings for the tab slots to the
      footprint, but they fill only about 10 % of a slot (estimate). The builder solders all four
      tabs from the back with an iron.
    - **Board 1.6 mm thick.** The tabs reach 1.01 mm below the top surface, so they end inside the
      slot and the solder has to flow in to meet them.
    - **The enclosure takes the side load.** Each opening fits closely around the plug body, with
      a chamfered lead-in to guide it, and a support holds the board right behind each socket.
    - **No weaker substitutes.** A replacement socket has through-board shell tabs and a rating
      of at least 10,000 mating cycles. Never fit a fully surface-mount socket.
13. **Silkscreen (CERN-OHL-S §4):**
    - the source location `https://github.com/synfinatic/trunnion`,
    - "CERN-OHL-S-2.0",
    - the board revision,
    - port labels A "HANDSET", B "GOTO", "POWER" (with "9 V PD"), "USB/DATA",
    - the Pi bay outline, pin 1 of J7 and "Pi Zero 2 W, face down",
    - the RJ-45 pin map,
    - "7–16 V, centre +" at J3,
    - JP1 "KA 100/200 mA".

    The enclosure also shows the source location and the four port labels.

## KiCad library plan

- **KiCad version:** pin **KiCad 9.0 or later**. The Pico footprints and symbols first appear in
  9.0.0. Record the version in `hardware/README.md` when the project is created.
- **Stock libraries first.** KiCad's own symbols, footprints and 3D models are CC-BY-SA 4.0 with
  a design exception, which CLAUDE.md allows for CERN-OHL-S work. Planned stock items:
  - Module symbol: `MCU_Module:RaspberryPi_Pico_W_Extensive` (check that it exposes the TP pins;
    otherwise draw a project symbol). There is no symbol named Pico 2 W; the 40-pin pinout is the
    same.
  - USB-C: `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` (four uses). Its shell
    slots have no solder-paste openings, so use a project copy that adds them (layout rule 12).
  - Barrel: `Connector_BarrelJack:BarrelJack_Horizontal`. Check its pads against the XKB
    DC-005-5A-2.0 drawing.
  - Qwiic: `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`. Header:
    `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical`
  - Buttons: `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A`
  - Packages: `Package_TO_SOT_SMD:SOT-23-6` (TPS2553, TPS54302, SRV05-4), `SOT-23` (AO3400A, BAT54C),
    `SOT-363_SC-70-6` (74LVC2G17GW), `Resistor_SMD:R_1206_3216Metric` (keep-alive),
    `Resistor_SMD:R_0805_2012Metric`, `Capacitor_SMD:C_0805_2012Metric`,
    `LED_SMD:LED_0805_2012Metric`, `Resistor_SMD:R_0603_1608Metric` (CC pull-ups),
    `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` (AO4407A) and `Package_SO:VSSOP-10_3x3mm_P0.5mm`
    (INA226).
  - Symbols: `Analog_ADC:INA226` [ASSUMPTION: name as in KiCad 9; check when drawing].
  - Pi bay: `Connector_PinSocket_2.54mm:PinSocket_2x20_P2.54mm_Vertical` with a
    `Connector_Generic:Conn_02x20_Odd_Even` symbol, pins mapped for the face-down Pi
    [ASSUMPTION: names as in KiCad 9].
  - Test points: `TestPoint:TestPoint_Pad_D1.0mm`
  - RJ-45: no stock footprint is known to match the LCSC jacks. Pick a jack that matches a stock
    `Connector_RJ:RJ45_*` footprint, or draw our own.
- **Drawn from manufacturer drawings** into the project library: TPS2121 (VQFN-HR-12),
  LM73100 (RPW), TVS1800 (WSON-6 DRV), HUSB238 (DFN-10) symbols and footprints, unless a stock
  footprint matches the drawing exactly.
- **Pico footprint with plated TP holes: draw our own** from Pico 2 W datasheet Fig. 5, in the
  project library, under CERN-OHL-S-2.0. A modified copy of `Module:RaspberryPi_Pico_W_SMD` would
  be adapted CC-BY-SA material, whose licence in a CERN-OHL-S library is not clear. Drawing from
  the datasheet avoids that question. Use the stock footprint only to cross-check.
- **Project library** `hardware/kicad/trunnion.kicad_sym` and `trunnion.pretty/`: anything we draw
  from manufacturer datasheet dimensions, licensed CERN-OHL-S-2.0 with the rest of `hardware/`.
  Record each entry's source datasheet in `hardware/kicad/LIBRARIES.md`.
- **Outside sources:**
  - **EasyEDA / LCSC through easyeda2kicad: not allowed without asking.** The tool is AGPL-3.0
    and EasyEDA's terms grant only a personal, revocable licence.
  - **SnapEDA/SnapMagic:** CC-BY-SA 4.0 with Design Exception 1.0. Compatible, but ask first and
    record the source and licence in `LIBRARIES.md`.
  - **Ultra Librarian:** terms unverified. Not cleared.
  - **Raspberry Pi's own Pico 2 W design files:** an ISC-style permission, but the antenna is
    excluded. We don't need them.
  - **A Pico 2 W 3D model (STEP)** from anyone: licence unknown. Ask before adding one.
- **SPDX:** the schematic title block comment on every sheet carries
  `SPDX-License-Identifier: CERN-OHL-S-2.0` and the source location.

## Bench checks

Each check is scripted under `tools/` where the bench harness can drive it (INV-1). Instruments:
FY6600 signal generator, Rigol DS1104Z, bench supply, digital multimeter (DMM), an inline USB-C
meter that shows volts and amps, and a thermocouple thermometer with a small K-type bead probe.

- **Loads:** a battery discharger with an adjustable constant current for steady loads (at least
  1 A at 5 V, with a cutoff voltage of 4 V or less), and two 5 Ω 25 W resistors, one per port, for
  fast steps. Firmware switches the resistors with the port enables. Two USB-C breakout boards
  with 5.1 kΩ from CC to GND connect the loads to the ports.
- **Current on the scope:** a 1 Ω 1 % 2 W resistor, scope across it, so 100 mA reads 100 mV.
- **Three USB sources:** a USB-C PD bank or charger of 20 W or more that offers 9 V at 2 A ("PD
  source"), a plain 5 V USB source without PD ("5 V source"), and a Mac. No PD analyzer is needed
  (ADR 0009).

| Check | Requirement | Method | Pass |
| --- | --- | --- | --- |
| Count integrity through the buffer and RC with the real harness | N1, INV-2 | 1,000 rotations per axis from the encoder simulator through the RJ-45 and the StarMaster cable | 0 lost counts |
| Encoder signal levels | N1, ADR 0006 | Two S2 encoders on 2 m of flat 4-conductor cable, WiFi active; scope the buffer inputs, and +5 V to ground at the encoder end | High ≥ 2.5 V, low ≤ 0.6 V at the buffers; +5 V ≥ 4.5 V with under 100 mV p-p ripple at the encoder |
| Edge rate through the input filter | N2 | FY6600 quadrature sweep into J2, push-pull 5 V | Counts exact at ≥ 1 MHz per channel |
| Stray RS-232 cable in the encoder jack | ADR 0002 rule 9 | Plug a 6P4C cable from a MAX3232-class driver into J2 for 10 min | No damage; counts work after unplugging; the encoder 5 V rail stays below 5.5 V |
| Encoder 5 V short | N10, ADR 0005 | Short `+5V_ENC` while counting | No reset; fault LED within ~11 ms; counts resume |
| I2C 3.3 V short | N10, ADR 0005 | Short `+3V3_I2C` | No reset (scope `+3V3`); fault LED on; record whether I2C0 still reads U15/U18/U19 |
| Port short and fault flag | F12, E03 | Enable a port, load it at 1.5 A, then short it; repeat on `+5V_PI` | Px_FLT (or `PI_FLT`) low; fault LED on; the other outputs and the core unaffected |
| Port A bring-up | F12, E03 | Harness enables port A, checks CC attach (5.1 kΩ Rd plug), loops TX→RX | Passes |
| Port B (GOTO) bring-up | F12, E03, ADR 0011 | Harness enables port B, checks CC attach, loops TX→RX through the PIO2 UART at 9600 | Passes |
| RS-232 cable in GOTO | ADR 0002 rule 6, ADR 0011 | A MAX3232-class driver (or ScopeDog's RS-232 side) into port B for 10 min | No damage; port B loops TX→RX afterwards |
| Pi bay power and shutdown | D7, N5, ADR 0002 rule 10 | Pi Zero 2 W with the documented image: enable GP11, wait for GP28 high, pull GP17 low, wait for GP28 low, drive GP11 low; scope `+5V_PI`, GP8, `PI_GPIO3`, GP28 | GP28 rises after boot and falls after shutdown; `PI_GPIO3` below 0.4 V with GP17 low; no core pin high while `+5V_PI` is off |
| eFinder in the Pi bay | D7, F19, ADR 0011 | ASI120MM-S on the Pi's OTG port, solving; bytes both ways on UART1 at 115200; meter `+5V_PI` | No lost bytes; record the Pi + camera current against F19's 1.0 A |
| Pi's own power socket | ADR 0011 | Power the Pi from its micro-USB PWR jack, board off, then board on | No current into `+5V_RAIL` (U21 blocks it); the core boots normally |
| USB device in port A or B | F9, F12, ADR 0011 | Plug a USB serial adapter into each port. Before starting the UART, firmware reads the TX pin (GP0, GP5) with a weak pull-down; then unplug the adapter | The pin reads high (the device's 1.5 kΩ D+ pull-up); firmware turns that port's 5 V off and the status LED shows two flashes, pause, repeat, until the unplug. A handset or GoTo controller reads low |
| Back-feed into a disabled port | ADR 0002, ADR 0005 | Powered hub into a disabled port | No current into `+5V_RAIL`. Record whether FAULT asserts while EN is low |
| Port enables low from power-up | N5, F19, E9 | Scope `VBUS_PWR` with GP3/GP10/GP11, then with GP22, `+5V_PA`, `+5V_PB` and `+5V_PI`, from plug-in, on each source | No port or Pi 5 V until firmware enables them. On the PD source, no port, Pi or keep-alive current until `VBUS_PWR` has settled at 9 V |
| PD contract and source read | F19, ADR 0009 decisions 1 and 8 | PD source, then 5 V source, on POWER for > 5 s each; read U15 over I2C | PD source: 9 V contract. 5 V source: 5 V, and U15 reports its Type-C current or default USB power. Both still read after the 1.5 s BC1.2 window, with nothing driven on `PWR_DP`/`PWR_DM` (pins 2/3 open) |
| I2C0 with POWER detached | F19, F20, question 23 | Unplug POWER with barrel or USB/DATA power. DMM on `I2C_SDA` and `I2C_SCL` at idle; scan I2C0 and read U18 and U19 100 times. Plug POWER in and repeat | Both lines idle within 0.1 V of `+3V3`; U18 and U19 answer every read; U15 answers only with POWER in. On a fail, remove the two 0 Ω links at U15, record it on the board, and repeat: U15 then never answers |
| I2C address map | ADR 0010 | Scan with a 0x40 (HTU21D) and a 0x44 (SHT4x) sensor on the header | 0x08, 0x4E, 0x4F, 0x40, 0x44 all answer; no clash |
| Over-voltage switch U16 | ADR 0009 | Plug and unplug the PD source on POWER 20 times; scope `VBUS_PWR`, `+5V_RAIL`, `+5V_CORE` | U16 opens as the source goes from 5 V to 9 V; `+5V_RAIL` peak ≤ 6.3 V; `+5V_CORE` ≤ 5.5 V. With USB/DATA also connected, no reset. With 9 V held, U16's OVLO pin reads 1.7–2.0 V (no unexpected pin leakage) |
| Reconnect after a plug-in spike | F10, N7, ADR 0009 | Hot-plug 20 times each, with no other source: the 5 V source on POWER, then a laptop on USB/DATA. Use a 2 m cable; scope the port's VBUS and `+5V_RAIL` | The board starts every time. If U16 or U17 opens on a spike, it closes again without a replug. Record the VBUS peak and settled voltage |
| Priority switch with a battery | F20, ADR 0009 | 12 V on the barrel; plug in the PD source, unplug it, then the 5 V source; watch `PRI_ST` | PD source takes over (`PRI_ST` high), 5 V source doesn't; unplugging moves to the barrel with no reset and no lost counts |
| Switchover under load | N10, ADR 0009 | 12 V on the barrel, PD source on POWER, 5 Ω on each port (2 A in total), encoders counting; unplug POWER 20 times. Scope `VIN_BUCK` and `+5V_RAIL`, trigger on `VBUS_PWR` falling | `VIN_BUCK` follows POWER down to the switchover threshold (6.0–7.1 V), dips about 0.2 V more, then rises to the barrel voltage; it never goes below 5.5 V; `+5V_RAIL` holds; no reset and no lost counts. Proves the fast switchover, whose time is only typical in the datasheet |
| Bank without PD alone | N7, ADR 0009 | 5 V source on POWER, nothing else, 1 A port load; probe `VIN_BUCK`, `+5V_RAIL` | Rail runs from U16 (and the buck in dropout); record rail voltage |
| No back-feed | ADR 0009 | Barrel at 16 V with a bank on POWER and a laptop on USB/DATA, then each alone; meter current into each source's VBUS | No current into a bank or laptop; no 12 V on `VBUS_PWR` |
| Buck back-feed from USB/DATA | ADR 0009 | Laptop alone on USB/DATA; probe `VIN_BUCK` and `BUCK_SW` | Record `VIN_BUCK` and whether the buck switches; nothing reaches `VBUS_PWR` or `VIN_BARREL` |
| POWER link with chargers | D14, ADR 0009 decision 8 | On POWER: the PD source, the 5 V source, the Mac; scope GP26/GP27 | GP26 stays an input; no false hub link; current into GP26/GP27 within the 330 Ω limit |
| Barrel voltage reading | F20, ADR 0010 | Barrel 7 V to 16 V in 1 V steps against the DMM | U18 agrees within the DMM's stated accuracy plus the INA226's ±0.1 % + 7.5 mV |
| Rail voltage reading | F19, ADR 0010 | PD source, then 5 V source, up to 2 A port load within the source's rating; compare U19 with a meter at the port switches | Within the INA226's limits; rail sag shows on the reading |
| Barrel hot-plug spike | N7, TPS2121 rating | Plug a 16 V supply through 2 m of lead into J3; scope `VIN_BARREL` at U9 | Peak below 24 V |
| Core ride-through | N10, ADR 0003 | Step a port from 0 to 1 A and short it, from each source; scope `+5V_RAIL` and `+5V_CORE` | No reset, no lost counts, and the buck doesn't ring. The measured dip decides only whether smaller hold-up capacitors are enough |
| Port voltage under load | N7, ADR 0003, ADR 0009 | 12 V in, then a 9 V PD bank; 2 A total across the ports | Every port ≥ 4.75 V |
| Same from a bank without PD | ADR 0003 | 5 V source on POWER, up to 2 A load within its rating | Record port voltages; encoders ≥ 4.5 V |
| Hot-plug inrush | ADR 0009, USB | Bank on POWER, then laptop on USB/DATA, each with the 1 Ω resistor in its ground lead; scope across it. The source must float: a battery bank, or a laptop on its battery with nothing else attached | Bank doesn't trip; laptop doesn't flag over-current. After the first spike into the 4.7 µF, current stays under 500 mA until the firmware enables a load |
| Reverse polarity | N7 | Reversed 12 V at J3 | No current, no damage |
| Buck, FET and switch temperature | N8 | 7 V and 16 V in, then 9 V PD; 3 A out, 30 min, K-type bead on U3, Q2, U9 | No part above ~70 °C at 25 °C ambient |
| Keep-alive currents | F15, N6 | Scope across the 1 Ω resistor in the POWER ground lead (a USB meter is too slow for the pulses), 5 V source, shunt off and on. Then the bank alone, with no meter or resistor in line, for an hour | 100 mA ±10 % and 200 mA ±10 % peaks; pulses stop when POWER is unplugged. The bank stays on |
| Core draw | N6, OKR-5 | USB meter averaged over a minute, AP up, encoders on, keep-alive running, no accessories, Pi bay off. Repeat with the DMM in series if the result is near the limit | ≤ 200 mA average |
| USB through the TP pads | F10, F17 | Console and UF2 flashing through USB/DATA only | Works with the enclosure closed |
| TP pad solder fill | ADR 0004 | Iron-solder five boards from the back; X-ray or cut one | USB enumerates on all five; holes filled |
| BOOTSEL button | F17 | Hold SW2 and plug in | Enumerates as a UF2 drive |
| WiFi reset button | F18 | Hold SW1 for the E02 hold time | WiFi settings reset; a phone joins the AP |
| Fault LED brightness | F9 | Dark room | Visible but not glaring. Tune the 4.7 kΩ |
| Cold, dew and warm-box rise | N8 | Freezer at −10 °C, then condensation; log inside vs outside temperature | All checks pass; inside stays above the dew point |
| BOM cost | N9 | JLCPCB Economic PCBA quote at 5 and 15 boards, plus Pico and builder-fit parts, with loading fees shown | Under the $30 estimate |

## Open questions

| # | Question | Owner | Needed by |
| --- | --- | --- | --- |
| 1 | **Closed (owner, 2026-12-09):** the StarMaster's RJ-45 carries only the eight Nexus encoder pins, no serial lines | — | — |
| 2 | **Closed (owner, 2026-12-10):** PRD v0.17 updates the hardware table (encoder connector, input protection, 5 V on GPIO, controls, indicators) and adds the build model | — | — |
| 3 | **Closed (2026-12-08):** the hardware interaction spec now lists the fault LED, the BOOTSEL button, the POWER, USB/DATA, HANDSET and GOTO labels, and the Pi bay's camera opening | — | — |
| 4 | **Closed (owner, 2026-12-10):** two 1500 µF 10 V polymers (C22395161), 3.0 mF, and 100 nF on U10's dVdt pin. The ride-through bench check decides only whether less is enough. Only 608 were in stock, so recheck before layout | — | — |
| 5 | Resolved (PRD v0.7; port C since removed by ADR 0011): no part differs between sheet instances | — | — |
| 6 | **Closed (owner, 2026-12-10):** the Pico 2 W schematic has 1 kΩ (R11) between TP6 and the chip, so ours is removed. The TP positions match Fig. 5. Plated holes are 0.9 mm, and four clearance slots are added for the USB shell (ADR 0004) | — | — |
| 7 | **Closed (owner, 2026-12-09):** the enclosure is designed around the board, not the other way round. The board is a rectangle, target 100 × 100 mm or less, with the ports grouped by edge and four M3 corner holes (layout rule 0) | — | — |
| 8 | **Closed (2026-12-09):** the encoders are US Digital S2-10000-250-IE-N-D. At 10,000 CPR their outputs drive both ways (±5 mA, 50 ns rise and fall; US Digital S2 and EM2 pages), so the open-collector edge limit doesn't apply. The pull-ups stay, at 2.7 kΩ since v1.2.3: the guaranteed high level is only 2.0 V at −5 mA (3.5 V typical unloaded), about the buffer's highest switching threshold, and here the pull-up lifts the line instead of loading it. Bench check added | — | — |
| 9 | **Settled (ADR 0009 decision 5):** keep-alive pulses only while POWER is attached, never on a laptop | — | — |
| 10 | Phase 2 hooks, not built: a "dew mode" that uses the keep-alive resistors as a heater; conformal coating for dew | Owner | Phase 2 |
| 11 | **Closed (owner, 2026-12-10):** 10 µH, C705343. Calculated peak at 16 V in and 3 A is 3.75 A, against a 4 A minimum current limit; 6.8 µH would reach 4.11 A | — | — |
| 12 | **Closed (v1.2.2, replaces the v1.1 answer):** pin 40 is left open. On `VBUS_DATA`, D1 would charge the hold-up capacitor around U17 and U10. F19 infers USB/DATA when there is no POWER and no barrel reading | — | — |
| 13 | **Superseded (ADR 0011):** GP11 enables the Pi bay and no UART has flow control. ADR 0001 gate 6 measures lost bytes on UART1 and GOTO during flash saves | Firmware, bench | With ADR 0001 gate 6 |
| 14 | **Closed (v1.1), moot since ADR 0011:** W25Q16JVSSIQ (C131025), ABM8-272-T3 ×2 (C20625731), XC6206P332MR-G (C5446, Basic); RP2040 C2040, 72,645 in stock, $1.09 | — | — |
| 15 | **Moot (ADR 0011):** no bridge. The Pi bay is off (GP11 low) unless the eFinder is in use, and its draw counts against F19, not N6 | — | — |
| 16 | **Closed (v1.1), moot since ADR 0011:** CH334P pin 13 RESET#/CDP, 14 PGANG, 15 V5, 16 VDD33; no LED pin; exposed pad GND, 1.75 ± 0.2 mm (WCH V2.4) | — | — |
| 17 | **Closed (owner, 2026-12-10):** two flashes, pause, repeat on the status LED until the device is unplugged, with that port's 5 V off. It doesn't name the port; the web page does. It shows at the dimmest level even with the LED set to off (PRD F9, hardware interaction spec) | — | — |
| 18 | **Closed (2026-12-09): accepted, no part change.** At 9 V, U16's OVLO pin sits at about 1.8 V (≤ 1.92 V at 9.45 V), above the 0.5–1.5 V recommended range. TI support says the 1.5 V limit is there only to keep pin leakage low for resistor dividers, and that the pin works up to 5 V with the over-voltage function unaffected ([TI E2E, TPS25947](https://e2echina.ti.com/support/machine-translation/mt-power-management/f/mt-power-management-forum/851616/tps25947-ovlo/3125089), machine translation, read by the owner; same pin ratings and thresholds as the LM73100). Leakage can't matter here: U16 is meant to be open, and about 70 µA into the pin would be needed to close it. TI's Figure 8-10 holds OVLO high to keep a path off, and its note asks only that the absolute maximum (6.5 V) is respected; the pin sees ≤ 5.02 V at the TVS1800's 24.7 V worst case. The TPS259470A has the same pin limits, so it would change nothing. | — | — |
| 19 | **Moot (ADR 0011):** no CH334P | — | — |
| 20 | **Closed (owner, 2026-12-09): accepted.** The TVS1800 can reach 24.7 V, over the TPS2121's 24 V, only with a 35 A surge at 125 °C starting from VRWM. The maximum ambient is +40 °C (N8), and a 12 V battery lead rarely delivers such a surge | — | — |
| 21 | **Closed (owner, 2026-12-09):** keep three LM73100s (~$3.24); no better part found. LM66200/TPS2116 would save ~$1.50 on U10 and U17, but they are 6 V absolute max, below U16's 6.21 V worst-case trip (v1.2.2), and lose U10's soft-start into the hold-up | — | — |
| 22 | **Closed (owner, 2026-12-09):** USB PD R3.3 allows 100 µF after the contract (cSnkBulkPd), 10 µF at attach, and 500 mA while the voltage rises (iSnkStdby). J6 gets 4.7 µF and `VIN_BUCK` 47 µF + 2 × 10 µF, at most ~86 µF in total. That can't carry the buck for 100 µs, so U9 uses fast switchover (v1.2.5). U10's dVdt and the F19 power-up rule keep the load under 500 mA | — | — |
| 23 | **Closed (owner, 2026-12-13; [#15](https://github.com/synfinatic/trunnion/issues/15)).** Hynetek: D+/D− "can be suspended without affecting PD", so pins 2/3 stay open. On SDA/SCL with VIN absent they said only that different addresses don't clash, which doesn't answer the question. Handled in v1.2.9: two 0 Ω links between U15 and I2C0, and the "I2C0 with POWER detached" bench check. Earlier, from the Rev 2.0 datasheet: ISET is 10.5 kΩ for 2 A, and a 9 V PDO below 2 A is skipped for the next lower voltage | — | — |
| 24 | **Closed (owner, 2026-12-08):** ADR 0009 decision 8 now says the HUSB238's D± pins are left unconnected; ADRs 0009/0010 name the TVS1800 in place of the SMBJ18A; ADR 0007 gives the $3.07 Economic PCBA fee | — | — |
| 25 | ADR 0007 task, **done in v1.2.1:** 15 Extended types with a loading fee among the JLCPCB-placed parts, $9.20 a board at 5 boards and $3.07 at 15. The owner's target is zero, which isn't reachable (2026-12-09), so the rule is as few as the guaranteed specs allow. Still to do: recheck stock at order time | Schematic author | At order time |
| 26 | **Closed (2026-12-08):** GP17's series resistor is 100 Ω because of the Pi's fixed 1.8 kΩ GPIO3 pull-up (Raspberry Pi docs; R23/R24 on the Zero 2 W schematic). ADR 0002's pin table and rule 10 amended | — | — |
| 27 | **Closed (owner, 2026-12-10):** yes. The 8.5 mm socket gives about 11 mm, leaving at least 5.8 mm below the Pi's own parts, so parts beneath stay at or under 5 mm. Two 11 mm standoffs hold the free edge. The camera-cable opening goes to the enclosure design | — | — |
| 28 | **Closed (owner, 2026-12-09): keep the AO4407A.** On paper the AO4407C has the ±25 V gate rating and the same pinout, but the only datasheet found (Rev 1.0, 2019) is marked Preliminary. Saving about $0.20 a board isn't worth figures that aren't guaranteed | — | — |
| 29 | **Closed (owner, 2026-12-10):** the datasheet gives 1.01 mm of tab below the board surface and 10,000 cycles, but no side-load strength or board thickness. Paste would fill only about 10 % of a slot (estimate), so the builder solders all four tabs from the back, and JLCPCB needn't be asked. The board stays 1.6 mm and the enclosure takes the side load | — | — |
