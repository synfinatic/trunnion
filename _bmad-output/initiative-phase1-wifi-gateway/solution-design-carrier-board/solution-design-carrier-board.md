---
title: "Trunnion Phase 1 carrier board"
template: solution-design
version: 1.1.0
status: final
created: "2026-12-06"
updated: "2026-12-08"
parent: initiative-phase1-wifi-gateway
sources:
  - "docs/PRD.md (v0.13)"
  - docs/adr/0002-pinout-pico2w-carrier.md
  - docs/adr/0003-power-budget.md
  - docs/adr/0007-build-model-jlcpcb-smt-builder-fit.md
  - docs/adr/0009-usb-pd-power-port.md
  - docs/adr/0010-voltage-sense-ina226.md
  - _bmad-output/initiative-phase1-wifi-gateway/ux-hardware-interface/ux-hardware-interface.md
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - hardware/README.md
  - CLAUDE.md
  - "TI TPS2553 datasheet, SLVS841G"
  - "TI TPS2121 datasheet, SLVSEA3F"
  - "TI TPS54302 datasheet, SLVSDG6C"
  - "TI LM73100 datasheet, SNOSDC0A"
  - "TI INA226 datasheet, SBOS547C"
  - "TI TVS1800 datasheet, SLVSED4A"
  - "TI TVS2200 datasheet, SLVSED5C (runner-up check)"
  - "Vishay SMBJ series datasheet, doc 88392"
  - "Hynetek HUSB238 datasheet Rev 2.0 and Rev 2.5; HUSB238 register description Rev 1.1"
  - "Diodes AP33772S datasheet, DS46176"
  - "Raspberry Pi Pico 2 W datasheet, Release 3"
  - "Raspberry Pi RP2040 hardware design guide, RP-008279-DS-2"
  - "AOS AO4407A datasheet (2024-04-17)"
  - "WCH CH334/CH335 datasheet V2.91; WCH CH334 datasheet V2.4 (CN)"
  - "Torex XC6206 datasheet, ETR0305_008"
  - "JLCPCB PCB assembly price guide (updated 2026-10-22) and capabilities page"
  - "JLCPCB parts API, queried 2026-12-07 and 2026-12-08"
decisions:
  - docs/adr/0003-power-budget.md
  - docs/adr/0004-pico-castellated-mount.md
  - docs/adr/0005-current-limited-outputs-fault-led.md
  - docs/adr/0006-encoder-interface-rj45-schmitt.md
  - docs/adr/0007-build-model-jlcpcb-smt-builder-fit.md
  - docs/adr/0008-usb-host-ports-rp2040-bridge.md
  - docs/adr/0009-usb-pd-power-port.md
  - docs/adr/0010-voltage-sense-ina226.md
  - "docs/PRD.md v0.13 (D12, D14)"
---

# Trunnion Phase 1 carrier board

## Table of Contents

- [Executive summary](#executive-summary): what the board is, what changed in v1.1, sign-off
- [Problem and constraints](#problem-and-constraints): requirements, settled inputs, decisions
- [Block diagram and KiCad sheet split](#block-diagram-and-kicad-sheet-split): blocks, power
  tree, source cases, budget, sheets
- [Parts by block](#parts-by-block): choice, runner-up, reason, JLCPCB/LCSC
- [Net list by block](#net-list-by-block): nets traced to ADR 0002's GP pins
- [Layout rules that shape the schematic](#layout-rules-that-shape-the-schematic): antenna,
  USB, crossover, edges, heat, five openings
- [KiCad library plan](#kicad-library-plan): stock libraries, licence checks
- [Bench checks](#bench-checks): tests against N- and F-requirements
- [Open questions](#open-questions): what still needs the owner, a vendor or the bench

## Executive summary

The carrier board holds a Raspberry Pi Pico 2 W and connects it to the encoders, the power inputs
and the accessory ports. This design is complete enough to start the KiCad schematic.

- **Pin assignments** follow ADR 0002 exactly, as revised for ADRs 0008, 0009 and 0010.
- **Accessory ports** ([ADR 0008](../../../docs/adr/0008-usb-host-ports-rp2040-bridge.md)):
  port A carries TTL serial for the handset. Ports B and C are USB 2.0 full-speed host ports:
  an RP2040 runs TinyUSB host behind a WCH CH334P hub and passes each serial device to the
  RP2350 over UART1. The RP2350 keeps port power, and can flash and reset the RP2040.
- **Power** follows [ADR 0003](../../../docs/adr/0003-power-budget.md) as amended by
  [ADR 0009](../../../docs/adr/0009-usb-pd-power-port.md):
  - a **"POWER"** USB-C port with a HUSB238 PD trigger that asks for 9 V by resistor, with no
    firmware, and reports the source on I2C0;
  - a 7–16 V barrel input through an AO4407A reverse-polarity FET and a TVS1800 flat-clamp TVS;
  - a **TPS2121 priority switch at the buck input**: POWER wins when it carries 9 V PD
    (threshold about 7 V), otherwise the barrel; no back-feed either way;
  - a TPS54302 buck rated for 3 A that makes the 5 V rail;
  - two more feeds into the 5 V rail, each through an LM73100 ideal diode: POWER's 5 V when a
    bank has no PD (with over-voltage cut-off near 5.75 V), and **"USB/DATA"** VBUS (a laptop);
  - a third LM73100 and a hold-up capacitor feeding the core (Pico VSYS, encoder 5 V and the
    bridge), so an accessory's dip can't reset it. Its soft-start limits inrush from any source.
- **USB/DATA** is the Pico's own USB (flashing, console, wired BBox) with plain 5.1 kΩ Rd on CC.
- **POWER's D+/D−** carry a TTL serial link to GP26/GP27 for a future D14 hub: 330 Ω series
  resistors and an ESD clamp, fitted now; firmware comes with D14.
- **Voltage sense** ([ADR 0010](../../../docs/adr/0010-voltage-sense-ina226.md)): two INA226s
  on I2C0, voltage only, read the barrel (F20) and the 5 V rail (F19).
- **Build model** ([ADR 0007](../../../docs/adr/0007-build-model-jlcpcb-smt-builder-fit.md)):
  JLCPCB places every surface-mount part in Economic PCBA. The builder solders the Pico 2 W, the
  RJ-45, the barrel jack and the headers with an iron.
- **The Pico 2 W** is soldered by its castellated edge. Plated holes under its USB and BOOTSEL
  pads let the builder solder them from the back of the board. A hot plate is the fallback
  ([ADR 0004](../../../docs/adr/0004-pico-castellated-mount.md)).
- **Every power output** goes through a TPS2553 current-limited switch: ports A, B and C, the
  encoder 5 V and the I2C 3.3 V. Any fault flag lights one dim red fault LED in hardware
  ([ADR 0005](../../../docs/adr/0005-current-limited-outputs-fault-led.md)).
- **The encoders** plug into one RJ-45 with the Nexus DSC pinout. Each line has a pull-up, a
  220 Ω series resistor, ESD protection, a 1 kΩ + 47 pF filter and a 74LVC2G17 Schmitt buffer
  ([ADR 0006](../../../docs/adr/0006-encoder-interface-rj45-schmitt.md)).
- **The keep-alive load** is two 50 Ω resistors behind one MOSFET on the 5 V rail. A shunt
  jumper picks 100 mA or 200 mA. Firmware pulses it only while POWER is attached.
- **Controls:** two recessed buttons (WiFi reset and BOOTSEL), a status LED, and an unpopulated
  I2C header with both Qwiic and 2.54 mm footprints. The I2C0 pull-ups are fitted on `+3V3`.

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
  2026-10-22). About 27 types [ASSUMPTION: the exact count is ADR 0007's task] is about
  $83 an order: about $16.60 a board at 5 boards, $5.50 at 15.
- About $1.15 of load switches, about $2–3 of v1.0 power-input parts, about $2.50–3 for the USB
  bridge, plus a second firmware image in C for the RP2040.
- ADR 0009/0010 add about $6.20 a board at JLCPCB's qty-1 prices (2026-12-08): HUSB238 $0.59,
  TPS2121 already counted, three LM73100 $3.24 (less the LM66100's ~$0.20), two INA226 $1.33,
  TVS1800 ×2 $1.02 (less the SMBJ18A), a fifth USB-C socket and a third SRV05-4. The LM73100 is
  the dearest choice; see [Open questions](#open-questions) 21.
- Five USB-C openings plus the fault LED and BOOTSEL holes. POWER and USB/DATA are easy to mix
  up; the labels and manual must make the difference obvious (ADR 0009).

**Sign-off requested from the owner:** the v1.1 power section, the three part choices made on
2026-12-08 (TVS1800, HUSB238 with D± unconnected, LM73100 in three places), the parts table, and
and the open questions still marked for the owner.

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
| F9 | One status LED with PWM dimming (GP16) |
| F10, F17 | USB data for the console and flashing on "USB/DATA", plus BOOTSEL, reachable without opening the box |
| F12 | Three fitted USB-C ports: A TTL serial, B and C USB 2.0 host through the RP2040 bridge (ADR 0008). Each with about 1 A of switched 5 V, a CC detect line and its own fault flag |
| F15 | Keep-alive load on the 5 V rail, switched by GP22; pulses only while POWER is attached (ADR 0009) |
| F18 | Recessed WiFi reset button (GP15). No power switch |
| F19 | Firmware enables ports one at a time and warns when the sum exceeds what the source offers: PD contract or Type-C current from the PD trigger over I2C, barrel presence from the F20 reading, and a measured rail sag below about 4.8 V |
| F20 | An INA226 reads the barrel voltage (voltage only) for a low-battery warning; a reading above about 6 V means the barrel is present |
| U8 | A Mac on USB/DATA runs SkySafari over wired BBox while a bank on POWER runs the box and its accessories |
| D14 | Deferred hub: POWER's D+/D− carry 3.3 V TTL serial to GP26/GP27 (series resistors, ESD, port A's crossover); hardware fitted now |
| N5 | All port enables, and the bridge's RUN pin, are held low by hardware until firmware runs. The PD trigger works with no firmware |
| N6 | The core draws ≤ 200 mA average at 5 V, including encoders and keep-alive. Accessories are counted separately |
| N7 | 9 V USB PD, 7–16 V barrel, or USB 5 V (a bank without PD on POWER, or a laptop on USB/DATA). From 12 V or 9 V PD, every port holds ≥ 4.75 V at 2 A total accessory load |
| N8 | Works from −10 °C to +40 °C with dew present |
| N9 | Phase 1 BOM under $30 (estimate) |
| N10 | No reboot and no count loss from WiFi drops, rail dips, source changeover, or a short on any output |

**Settled inputs (not reopened):**

- the ADR 0002 pinout and its board rules, as revised for ADRs 0008–0010;
- the ADR 0003 power budget, as amended by ADR 0009 (PD power port, priority switch at the buck
  input, 5 V fallback, keep-alive on the rail, hub link on POWER's D±);
- ADR 0010: two INA226AIDGSR voltmeters on I2C0, one on the barrel, one on the 5 V rail;
- three fitted accessory ports (port A TTL serial, ports B and C USB host through an RP2040
  bridge and CH334P hub, ADR 0008), plus POWER and USB/DATA: five USB-C openings;
- no power switch;
- no GPS on the core;
- a Pico 2 W module, not a bare RP2350 (the module carries the RF design and its certification).

### Owner decisions made in this design session (2026-12-06 to 2026-12-08)

| Topic | Decision | Recorded in |
| --- | --- | --- |
| Build model | JLCPCB places all SMT; the builder fits the Pico and the through-hole parts | ADR 0007 |
| Module mount | Castellated, iron-soldered. Plated holes under TP1/TP2/TP3/TP6; hot plate as fallback; no pogo pins | ADR 0004 |
| Power port | Separate POWER USB-C with a fixed 9 V PD request; USB/DATA keeps the Pico's USB | ADR 0009 |
| Source priority | TPS2121 at the buck input, POWER first above about 7 V, barrel otherwise | ADR 0009 (implemented here) |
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
| Keep-alive | Two 50 Ω 2512 resistors with a shunt jumper: 100 mA off, 200 mA on | this doc |
| Heat | The box runs warm from its own losses; no hot spots and no added heater in Phase 1 | this doc |
| USB host ports | Port A TTL; ports B and C USB host through an RP2040 and a CH334P hub | ADR 0008 |

**Non-goals:** KiCad files (next step), enclosure CAD, a firmware PD power manager (the trigger
asks for one fixed voltage), the D14 hub and its firmware, a battery-backed clock, GPS, a dew
heater, and any Phase 2 handset hardware.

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
        VPWR -- IN1, priority above ~7 V --> PRI[TPS2121]
        VBAR -- IN2 --> PRI
        PRI --> VBK[VIN_BUCK]
        VBK --> BK[TPS54302 buck<br/>5.15 V, 3 A]
        BK --> RAIL[+5V_RAIL]
        VPWR --> OVP[LM73100<br/>OVLO 5.75 V]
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
    subgraph ACC[accessory_port.kicad_sch: A]
        LS[TPS2553 ~1.2 A] --> JC[USB-C serial port]
        JC -- D+/D− via 330 Ω, ESD --> UART[TX/RX]
        JC -- CC1+CC2 --> CCD[39k pull-up]
    end
    subgraph USBP[usb_port.kicad_sch ×2: B, C]
        LSU[TPS2553 ~1.2 A] --> JU[USB-C host port]
        JU -- CC1+CC2 --> CCU[39k pull-up]
    end
    subgraph BRG[usb_bridge.kicad_sch]
        LDO[XC6206 3.3 V LDO] --> BRP[RP2040 + flash<br/>TinyUSB host]
        BRP -- USB FS --> HUB[CH334P hub]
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
    RAIL --> LSU
    CORE --> LDO
    HUB -- D+/D−, ESD --> JU
    CCU -- CC sense --> BRP
    VDAT -- VBUS sense, pin 40 --> U1
    J1 -- D+/D− to TP3/TP2 --> U1
    LNK -- GP26/GP27 --> U1
    PD -- I2C0 GP12/13 --> U1
    INB -- I2C0 --> U1
    INR -- I2C0 --> U1
    KA -- GP22 --> U1
    BUF -- GP18–21 --> U1
    UART -- GP0/1 --> U1
    CCD -- GP2 --> U1
    U1 -- link UART1 GP8/9, RTS GP11 --> BRP
    U1 -- SWD GP5/6, RUN GP7 --> BRP
    U1 -- EN GP3 --> LS
    U1 -- EN GP10, GP17 --> LSU
    LS -- FAULT GP4 --> U1
    LSU -- FAULT GP14, GP28 --> U1
    LS -- FAULT --> FLED
    LSU -- FAULT --> FLED
    SWE -- FAULT --> FLED
    I2C -- FAULT --> FLED
    U1 -- +3V3, GP12/13 --> I2C
    U1 -- GP15, GP16 --> UI
    SWB -- TP6 --> U1
```

*Blocks by sheet. POWER and the barrel meet at the TPS2121 ahead of the buck. The buck, POWER's
5 V fallback and USB/DATA meet on `+5V_RAIL`. The core and the USB bridge sit behind the core
LM73100 and its hold-up capacitor.*

### Power tree

| Rail | Source | Feeds | Notes |
| --- | --- | --- | --- |
| `VBUS_PWR` | J6 POWER VBUS, after a TVS1800 | HUSB238 VIN, TPS2121 IN1 (with PR1 divider), U16 LM73100 IN | 5 V at attach, 9 V once the PD contract forms, 5 V for a bank without PD. The PR1 divider draws ~136 µA at 9 V |
| `VBUS_DATA` | J1 USB/DATA VBUS, after the SMF5.0A TVS | U17 LM73100 IN, Pico VBUS pin 40 | ≤ 10 µF here (USB inrush). Pin 40 gives the module's VBUS sense (WL_GPIO2); its Schottky D1 into VSYS only conducts with a laptop as the sole source (harmless) |
| `VIN_BARREL` | J3, after AO4407A and a TVS1800 | TPS2121 IN2, U18 INA226 (barrel sense) | 7–16 V. The INA226 reads here, ahead of the switch, so it sees a battery whichever source runs the buck |
| `VIN_BUCK` | TPS2121 OUT | TPS54302 VIN | 9 V PD, barrel, or POWER's 5 V passed through (TPS2121 Table 9-3). Bulk capacitor carries the buck through the ≤ 100 µs switchover |
| `+5V_RAIL` | TPS54302 output (5.15 V), U16 out, U17 out | ports A/B/C TPS2553, keep-alive load, U10 LM73100, U19 INA226 (rail sense) | Buck output is the rail; no diode on it (ADR 0009). Each LM73100 blocks back-feed into its source |
| `+5V_CORE` | U10 LM73100 | Pico VSYS pin 39, encoder TPS2553, bridge LDO | Hold-up capacitor here (~2 mF, sized from the measured dip). U10's soft-start limits inrush into it from any source |
| `+3V3` | Pico RT6154 (pin 36) | buffers, pull-ups (incl. I2C0), LEDs, I2C TPS2553, INA226 VS ×2, POWER link ESD rail | Keep under 300 mA (Pico datasheet) |
| `+3V3_BRG` | XC6206 LDO from `+5V_CORE` | RP2040, its flash, CH334P (V5 and VDD33), CC pull-ups on ports B and C | Keeps the bridge off the Pico's 300 mA budget and rides through dips with the core (ADR 0008) |

**Who feeds the rail.** The firmware learns the case from the HUSB238 (attached, contract) and
the barrel INA226 (ADR 0009, ADR 0010).

| Plugged in | `VIN_BUCK` from | `+5V_RAIL` fed by | Keep-alive |
| --- | --- | --- | --- |
| 9 V PD bank on POWER | POWER, 9 V | buck | pulses |
| 9 V PD bank + barrel | POWER (wins above ~7 V); battery only watched | buck | pulses |
| Bank without PD on POWER | POWER's 5 V passed through; buck in dropout | U16 fallback, buck adds little | pulses |
| Bank without PD + barrel | barrel (POWER below threshold) | buck at 5.15 V; U16 reverse-biased | pulses (bank supplies ~0) |
| Barrel only | barrel | buck | off |
| Laptop on USB/DATA only | nothing; `VIN_BUCK` back-fed through the buck's high-side body diode [ASSUMPTION: bench check] | U17 | off |
| Laptop + any of the above | as above | buck (5.15 V beats the laptop's 5 V); U17 reverse-biased | as above |

**Power budget on this board.** ADR 0003 sets the device budgets (core 0.5 A, handset 0.3 A,
eFinder 1.0 A, GoTo logic 0.2 A). This table shows where those currents flow on the board.

| Load | Rail | Board limit | Normal worst case |
| --- | --- | --- | --- |
| Pico 2 W + radio | `+5V_CORE` | none | ~150 mA in TX bursts [ASSUMPTION: E01 measures it] |
| Encoders (2 × 85 mA max, owner) | `+5V_CORE` | TPS2553, 272–347 mA | 170 mA |
| USB bridge (RP2040, flash, CH334P) | `+5V_CORE` via `+3V3_BRG` | LDO, 200 mA | ~50 mA running [ASSUMPTION: RP2040 ~25 mA, hub ~20 mA at full speed]; near zero held in reset |
| I2C device | `+3V3` | TPS2553, 100–137 mA at 3.3 V | ~100 mA at 5 V |
| HUSB238, INA226 ×2, I2C pull-ups | `VBUS_PWR`, `+3V3` | none | ~2 mA [ASSUMPTION: HUSB238 supply current from its datasheet] |
| Keep-alive pulse | `+5V_RAIL` | resistors: 100 / 200 mA | 200 mA, only while POWER is attached |
| Port A, B, C | `+5V_RAIL` | TPS2553, 1.20–1.375 A each | handset ~0.3 A, eFinder ~1 A |
| **Core block (N6)** | | | ≤ 200 mA average with the bridge in reset (Phase 1); ~675 mA peak |
| **Core + handset + eFinder** | | | ~1.8 A: needs 9 V PD, a 3 A source or the barrel |
| **All three ports at their limit (fault)** | | | ~4.8 A asked for the retry time only; the buck's limit (above 3 A) caps it on PD or barrel, and the core rides through on its hold-up |

The buck draws about 1.9 A from 9 V and about 2.45 A from 7 V at 3 A out (90 % efficiency,
*estimate*). Both sit inside the TPS2121's 3–4 A current limit and an 18 W (9 V / 2 A) bank.

On a laptop's USB 2.0 port (500 mA) the core peaks at about 370 mA (radio, encoders, bridge):
keep-alive no longer runs on a laptop (F15), so v1.0's note about pulses lining up with WiFi
bursts is closed.

On the 3.3 V rail, the carrier's own loads reach about 145 mA (I2C at its limit, LEDs, buffers,
pull-ups, two INA226s). That's about half of the 300 mA guidance, before the RP2350 and radio's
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
| `power_input.kicad_sch` | J6 POWER USB-C, its TVS1800, U15 HUSB238 and its VSET/ISET resistors, POWER D± series resistors and U20 SRV05-4; J1 USB/DATA USB-C, its SMF5.0A, Rd, U2 SRV05-4; J3 barrel, AO4407A, gate zener, TVS1800; U18 INA226 (barrel) | GP12, GP13, GP26, GP27, TP1–TP3 |
| `power_rails.kicad_sch` | U9 TPS2121 and its PR1/ILM/SS parts, `VIN_BUCK` bulk, TPS54302 buck and inductor, U16/U17 LM73100 (5 V feeds), U10 LM73100 (core), hold-up capacitor, keep-alive load, U19 INA226 (rail), rail test pads | GP12, GP13, GP22 |
| `encoders.kicad_sch` | RJ-45 J2, encoder 5 V switch U4, pull-ups, ESD, RC, two 74LVC2G17 | GP18–GP21 |
| `accessory_port.kicad_sch` | Port A (TTL serial): USB-C, TPS2553, ESD, series resistors, CC pull-up, EN pull-down, FAULT pull-up, fault diode | GP0–GP4 |
| `usb_port.kicad_sch` | One USB host port: USB-C, TPS2553, ESD on D+/D−/CC, CC pull-up to `+3V3_BRG`, EN pull-down, FAULT pull-up, fault diode. Used twice (B, C) | per instance, below |
| `usb_bridge.kicad_sch` | RP2040, W25Q16JV flash, two 12 MHz crystals, XC6206 LDO, CH334P hub, SWD and BOOTSEL test pads, RUN pull-down | GP5–GP9, GP11 |
| `panel_io.kicad_sch` | Status LED, fault LED and diode-OR, WiFi reset button SW1, I2C headers and their TPS2553, test-pad block | GP12, GP13, GP15, GP16 |

I2C0 (`I2C_SDA`, `I2C_SCL`) reaches `power_input`, `power_rails` and `panel_io` as hierarchical
labels; its pull-ups live once, on `pico.kicad_sch`. Both `usb_port` instances are fitted, so
one sheet file serves them with no per-instance DNP. Port B's enable is on GP10 and link RTS on
GP11 (ADR 0008).

## Parts by block

"Ext" and "Basic" are JLCPCB library types. LCSC numbers and stock come from 2026-12-06 to
2026-12-08 snapshots of jlcpcb.com/parts, the JLCPCB parts API and lcsc.com; prices are at qty 1.
None of the new parts is flagged "Preferred Extended" (no loading-fee waiver) in the API on
2026-12-08. Recheck when ordering. "Unverified" means the type or stock wasn't shown. **Who fits
it:** "JLC" means JLCPCB places it; "builder" means the builder solders it by hand (ADR 0007).

| Block | Choice | Runner-up | Why | JLCPCB / LCSC | Fits |
| --- | --- | --- | --- | --- | --- |
| Module | Raspberry Pi Pico 2 W, castellated | Same module on two 1×20 sockets | Owner. Pads plus plated holes reach TP1–TP3 and TP6. Nothing to work loose in the cold | Bought separately (C42394205 exists, Ext) | builder |
| USB-C receptacles (J1, J6 and ports A/B/C) | HRO TYPE-C-31-M-12, 16-pin USB 2.0 | GCT USB4105-GF-A | Stocked in depth. Stock KiCad footprint. One part for all five | C165948, Ext, ~125k. USB4105: C3020560, 0 stock | JLC |
| PD trigger (U15) | Hynetek HUSB238_002DD, DFN-10. 9 V by 6.04 kΩ VSET; I2C 0x08; falls back to the next lower PDO when 9 V isn't offered. D+/D− (pins 2/3) left unconnected | Diodes AP33772SDKZ-13-FA02 (I2C 0x52, VSEL 82 kΩ): **0 in stock** | Resistor-set voltage that works with no firmware (N5) and an I2C report of the contract and Type-C current (F19). VIN 30 V, CC 25 V absolute max. CH224Q rejected: drives QC voltages on D±. HUSB238A rejected: no resistor-set voltage in I2C mode | C7471904, Ext, 9,816, $0.588 | JLC |
| Priority switch (U9) | TI TPS2121RUXR, VQFN-HR-12, 4.5 A, priority via PR1 | LTC4417-class 36 V switch with external FETs (~$4–5 more) | ADR 0009 decision 2. Reverse blocking both ways, current limit, ST pin. IN1/IN2/OUT 24 V absolute max, so the barrel TVS must clamp below 24 V | C485916, Ext, 18,078, $0.852 | JLC |
| Ideal diodes (U10 core, U16 POWER 5 V with OVP, U17 USB/DATA) | TI LM73100RPWR, 5.5 A, 28 V absolute max, OVLO pin (1.183–1.223 V), dVdt soft-start, reverse block in ≤ 1 µs, RON ≤ 44.85 mΩ | U16: TPS259470A (C3662799, Ext, ~$1.3) or AW32901 (fixed 5.83–6.07 V trip, no reverse block, C407920). U10/U17: LM66200 (C3235556) or TPS2116 (C3235557), 2.5 A, 6 V absolute max | One part does over-voltage cut-off, ideal diode and soft-start, so ADR 0009's "OVP switch then ideal diode" is one package and the hold-up keeps an inrush limit. One type in three places. The LM66100 (1.5 A absolute max) can't carry the 2–3 A POWER fallback. See open question 18 on the OVLO pin at 9 V | C3210761, Ext, 13,155, $1.079 | JLC |
| Voltage sense (U18 barrel, U19 rail) | TI INA226AIDGSR, VSSOP-10, voltage only | — (ADR 0010) | Bus 0–36 V, 40 V absolute max; 0.1 % gain error max; no calibration. FINA226M clone not chosen | C49851, Ext, 36,700, $0.665 | JLC |
| Bridge MCU | Raspberry Pi RP2040, QFN-56 0.4 mm (ADR 0008) | none (a hub-free design with PIO-USB on the same chip is the last resort) | TinyUSB host for CDC-ACM, FTDI, CP210x, CH34x and PL2303; same vendor and tools as the RP2350. Its 0.4 mm pitch is Economic PCBA's limit | C2040, Ext, 72,645, $1.087 | JLC |
| Bridge flash (U12) | Winbond W25Q16JVSSIQ, 2 MB, SOIC-8 208 mil | W25Q128JVSIQ (C97521, **Basic**, 76,745, $2.49) | RP2040-qualified QSPI NOR (hardware design guide §2.6). Cheaper all-in at 5 boards: $1.18 + $0.61 fee against $2.49 | C131025, Ext, 7,997, $1.18 | JLC |
| USB hub (U13) | WCH CH334P, QFN-16 3×3, 0.5 mm, EP 1.75 mm, 4-port USB 2.0, MTT (ADR 0008) | WCH CH334R (C4154405, Ext, ~27.5k) | Full-speed upstream supported; internal LDO, pull-ups and 6 kV ESD; 3.3 V supply | C5373042, Ext, 43,867, $0.40 | JLC |
| 12 MHz crystals (Y1 RP2040, Y2 hub) | Abracon ABM8-272-T3, 3.2 × 2.5 mm, CL 10 pF, ESR ≤ 50 Ω | none: the Basic C9002's 80 Ω ESR fails the RP2040's 50 Ω limit | One type for both chips. RP2040 side: 15 pF + 15 pF and 1 kΩ on XOUT (hardware design guide §2.3). Hub side: no external capacitors [ASSUMPTION: CH334P's built-in ~16 pF per pin suits CL 10 pF; open question 19] | C20625731, Ext, 2,559, $0.397 | JLC |
| Bridge LDO (U14) | Torex XC6206P332MR-G, SOT-23, 200 mA | AP2112K-3.3TRG1 (C51118, Ext) | **Basic**. 6 V maximum operating, 7 V absolute max, above `+5V_CORE`. Dropout ≤ 680 mV at 100 mA. No enable pin | C5446, **Basic**, 742,656, $0.13 | JLC |
| USB/DATA VBUS TVS | SMF5.0A, SOD-123F | SMBJ5.0A | Clamps hot-plug and ESD on `VBUS_DATA` (5 V only: no PD on this port) | C3035812 or C284108, Ext | JLC |
| Barrel and POWER VBUS TVS (×2) | TI TVS1800DRVR, WSON-6 2 × 2, flat clamp. VRWM 18 V; VBR 19.5–23.8 V; clamp ≤ 23.4 V at 40 A 8/20 µs, 27 °C | none found: TVS2200 clamps to 27.7 V; TVS1801 to 28.8 V; Semtech TDS has nothing between 14 and 22 V; SMBJ16A clamps ~26 V | Keeps the TPS2121's IN pins under 24 V where the SMBJ18A (29.2 V) can't. One part on both 9–16 V inputs. **Thin margin:** 24.7 V max at 35 A, 125 °C, from VRWM (open question 20) | C2649846, Ext, 5,317, $0.508 (C56260692 is a clone; don't use) | JLC |
| Barrel jack J3 | XKB DC-005-5A-2.0, through-hole, 5 A / 24 V | Würth 694106106102 | Owner: standard non-locking jack. 2.0 mm pin takes 5.5 × 2.1 mm plugs | C381116, Ext, ~5k | builder |
| Reverse-polarity FET | AOS AO4407A, SOP-8, −30 V, ~9.5 mΩ, VGS ±25 V | AO3401A (Basic, but ~0.3 W hot spot at 7 V in) | Owner: low loss, no hot spot. ~60 mW at worst case (7 V in, 3 A out) | C16072, Ext, ~5.8k, ~$0.08 | JLC |
| FET gate clamp | 15 V zener + 100 kΩ gate resistor | none | Some second-source AO4407A parts rate the gate at ±20 V; the TVS1800 can reach ~24 V in a surge | [ASSUMPTION: Basic BZT52C15 class] | JLC |
| Buck | TI TPS54302DDCR, 4.5–28 V, 3 A, 400 kHz, TSOT-23-6 | Diodes AP62300 (18 V max, no margin) | Owner. 28 V recommended max covers the TVS clamp. EN at its default so it runs through the 5 → 9 V change | C311983, Ext, ~$0.11–0.24 | JLC |
| Buck inductor | Shielded, 6.8–10 µH, Isat ≥ 4.5 A [ASSUMPTION: value from the TPS54302 datasheet's design steps] | Chilisin SLF1045T series | Ripple at 400 kHz and 16 V in needs more than 4.7 µH; Isat must cover 3 A plus ripple | SLF1045T-4R7M-N C329810 shows the family; pick the 6.8 or 10 µH part | JLC |
| `VIN_BUCK` bulk | ~47–100 µF, polymer or electrolytic, ≥ 25 V [ASSUMPTION: value set at the schematic] | — | Carries the buck through the TPS2121's ≤ 100 µs switchover; must stay within USB PD's sink bulk-capacitance limit as seen from POWER (open question 22) | unverified | JLC |
| Hold-up capacitor | ~2 mF total, polymer, ≥ 10 V [ASSUMPTION: sized at layout from the measured dip, ADR 0003] | Aluminium electrolytic | Polymer keeps its ESR and capacitance at −10 °C (N8) | unverified | JLC |
| ESD arrays (J1 data/CC, POWER D±, each port, encoders) | SRV05-4, SOT-23-6 | ST USBLC6-2SC6 | One part per 4-signal group. On ports B and C it guards D+, D− and CC. On POWER it guards the two link lines, rail on `+3V3` | C384887, Ext. Confirm ≤ 5 pF (USB full speed) | JLC |
| Current-limited switch (×5) | TI TPS2553DBVR | TI TPS2065CDBVR (fixed 1.3 A min) | Adjustable limit, open-drain FAULT, active-high EN, reverse blocking | C55266, Ext, ~$0.23 | JLC |
| Encoder series resistor (×4) | 220 Ω, 0805 | 100 Ω | Limits current into the ESD array from a stray RS-232 cable (±12 V → under 40 mA) and from ESD. 0805 so a strike can't arc across it | Basic | JLC |
| Encoder buffer (×2) | Nexperia 74LVC2G17GW, SOT-363 | TI SN74LVC2G17DBVR (clone Ioff unverified) | Inputs tolerate 5.5 V even unpowered | C80500, ~$0.05 | JLC |
| Encoder connector | RJ-45 8P8C through-hole, no magnetics | — | Owner. Nexus pinout | C2683357 or C7205133, unverified | builder |
| Keep-alive FET | AO3400A, SOT-23 | DMG3404L | Logic-level gate. Basic part | C20917, **Basic** | JLC |
| Keep-alive resistors (×2) | 50 Ω ±1 %, 2512, ≥ 1 W | 49.9 Ω | 100 mA and 0.5 W each during a pulse | [ASSUMPTION: Basic 2512 exists] | JLC |
| Keep-alive jumper | 1×2 2.54 mm header + shunt | Solder jumper | Owner: no tools to change it | C492403-class | builder |
| Fault-LED diodes | BAT54AW ×3 (5 of 6 diodes used) | 5 × BAT54 | Schottky drop leaves room for a red LED from 3.3 V | unverified | JLC |
| LEDs (status, fault) | Red 0603 | — | Dark-safe colour | [ASSUMPTION: Basic red 0603] | JLC |
| Buttons (×2) | XKB TS-1187A-B-A-B, SMD | Any 3 × 4 mm SMD tact switch | Basic part, stock footprint | C318884, **Basic** | JLC |
| I2C headers | JST SM04B-SRSS-TB (Qwiic) + 1×4 2.54 mm, both unpopulated | BM04B-SRSS-TB (vertical) | Owner: both | C160404, Ext. Header C492403 | builder (optional) |
| Passives | 0402/0603 resistors and MLCCs; 1 % on every ILIM, feedback, PR1, OVLO and VSET resistor | — | Basic where the value exists. 29.8 kΩ and 37.9 kΩ are E192 values [ASSUMPTION: stocked, likely Extended] | Basic | JLC |

### Values that fall out of the datasheets

TPS2553 limits use the datasheet equations, I_OS,min = 25230 / R^1.016 and
I_OS,max = 22980 / R^0.94 (mA, R in kΩ).

| Output | R_ILIM (1 %, E96) | Limit, min–max |
| --- | --- | --- |
| Ports A/B/C | 20.0 kΩ | 1.20–1.375 A (datasheet table) |
| Encoder 5 V | 86.6 kΩ | ≈ 272–347 mA |
| I2C 3.3 V | 232 kΩ (top of range) | ≈ 100–137 mA |

**Power path** (worst case from guaranteed figures and 1 % resistors):

| Part | Setting | Value | Result | Source |
| --- | --- | --- | --- | --- |
| TPS2121 U9 | PR1 divider from IN1 (`VBUS_PWR`) | 56.2 kΩ over 10.0 kΩ | Priority to POWER at 7.02 V nominal; rising 6.57–7.41 V, falling 6.44–7.34 V. A 9 V contract (8.55 V min) wins; 5.5 V USB loses | SLVSEA3F, PR1 reference 1.01–1.10 V rising, 0.99–1.09 V falling |
| TPS2121 U9 | CP2 | to GND | Normal switchover, ≤ 100 µs | SLVSEA3F tSW |
| TPS2121 U9 | OV1, OV2 | to GND | Over-voltage inputs unused | SLVSEA3F |
| TPS2121 U9 | ILM | 29.8 kΩ (E192) | 3–4 A, a datasheet table point; covers ~2.45 A from 7 V | SLVSEA3F (ILM = 65.2 / R^0.861 is guaranteed only at table points) |
| TPS2121 U9 | SS | 100 nF [ASSUMPTION] | ~780–880 V/s, **typical only** (Table 9-1). The guaranteed inrush bound is ILM, not SS | SLVSEA3F |
| TPS2121 U9 | IN1/IN2 rating against the TVS | 24 V absolute max | TVS1800 ≤ 23.4 V at 27 °C, 40 A 8/20 µs: OK. 24.7 V at 125 °C from VRWM: over (open question 20). SMBJ18A's 29.2 V: rejected | SLVSEA3F §7.1; SLVSED4A §7.6; Vishay 88392 |
| TPS2121 U9 | Only IN1 present, below threshold | — | OUT = IN1: a bank without PD runs `VIN_BUCK` at 5 V | SLVSEA3F Table 9-3 |
| LM73100 U16 (POWER 5 V) | OVLO divider from `VBUS_PWR` | 37.9 kΩ (E192) over 10.0 kΩ | Opens at 5.58–5.95 V (5.66–5.87 V with 0.1 % resistors): above vSafe5V's 5.5 V, below the rail parts' 6 V | SNOSDC0A, OVLO 1.183–1.223 V |
| LM73100 U17 (USB/DATA) | OVLO divider from `VBUS_DATA` | same as U16 | Protects the rail from a non-compliant source above ~6 V | SNOSDC0A |
| LM73100 U10 (core) | OVLO | to GND [ASSUMPTION: disables the cut-off; confirm in SNOSDC0A] | Ideal diode and soft-start only | SNOSDC0A |
| LM73100 U10, U16, U17 | dVdt capacitor | from the datasheet equation at the schematic | U10: ≤ 1 A into ~2 mF; U16/U17: rail ramp within a bank's or laptop's inrush tolerance | SNOSDC0A |
| HUSB238 U15 | VSET | 6.04 kΩ 1 % | 9 V request | HUSB238 Rev 2.0/2.5 |
| HUSB238 U15 | ISET | ~2 A step [ASSUMPTION: confirm the ISET table and whether a 9 V PDO with less current than ISET is refused] | Covers the buck's ~1.9 A at 9 V; an 18 W (9 V / 2 A) bank qualifies | HUSB238 Table 6 (22.6 kΩ = 3 A, open = 3.25 A) |
| INA226 U18, U19 | A1 / A0 | U18: SCL / SDA; U19: SCL / SCL | U18 at 0x4E (barrel), U19 at 0x4F (rail). No clash with 0x08 (HUSB238), 0x40, 0x44, 0x45 | SBOS547C Table 6-2 |
| I2C0 pull-ups | `I2C_SDA`, `I2C_SCL` to `+3V3` | 4.7 kΩ, fitted | 0.7 mA sink; 100 kHz bus. On `+3V3`, not `+3V3_I2C`: the INA226's SCL is rated to VS + 0.3 V with VS on `+3V3`, and the board's own parts must stay readable when U8 cuts the header | SBOS547C §5.1 |

Notes on the power path:

- **During the 5 → 9 V change**, U16 passes up to its trip voltage (≤ 5.95 V) onto
  `+5V_RAIL` for a few µs. The TPS2553s (6 V) and U10 (28 V) tolerate it; the 2 mF hold-up
  behind U10 keeps `+5V_CORE`, and so Pico VSYS (5.5 V max), near 5.2 V. PD slews at ≤ 30
  mV/µs (USB PD R3.0), so the excursion lasts about 12 µs at most. Bench check below.
- **Buck back-feed.** With only a laptop on USB/DATA, `+5V_RAIL` reaches `VIN_BUCK` through
  the TPS54302's high-side body diode at about 4.3 V, which may exceed its 3.8–4.4 V UVLO. The
  datasheet doesn't cover this. The TPS2121 blocks it from reaching POWER or the barrel. Bench
  check below.
- **Buck EN** stays at its default (pulled up from VIN), so the buck runs through the 5 → 9 V
  change and U16 hands over to it without a gap.

These are computed from the TPS54302 datasheet while drawing the schematic, then noted on the
sheet: the buck feedback divider for 5.15 V, the inductor, and the input and output capacitors.

**Bridge parts** (closes Q14):

- **Y1 (RP2040):** ABM8-272-T3, CL 10 pF: 15 pF + 15 pF to GND gives 7.5 pF plus ~3 pF stray;
  1 kΩ in series with XOUT (RP2040 hardware design guide §2.3).
- **Y2 (CH334P):** same part, no external capacitors [ASSUMPTION: built-in ~16 pF per pin per
  WCH V2.91; V2.4 gives no value].
- **U12 flash:** W25Q16JVSSIQ on `+3V3_BRG`, 100 nF; QSPI_SS with the 1 kΩ BOOTSEL pad.
- **U14 LDO:** XC6206, 1 µF in, 1 µF out (ceramic). At 50 mA from 5.15 V it dissipates ~90 mW.

The encoder input filter is 1 kΩ in series and 47 pF to GND at the buffer: τ = 47 ns, corner
≈ 3.4 MHz, above N2's 1 MHz. The pull-ups are 10 kΩ to `+5V_ENC`, so open-collector encoders
work and an unplugged jack reads idle high.

Each line also has 220 Ω in series between the pull-up node and the ESD array (ADR 0002 rule 9).
The pull-up sits on the jack side, so the resistor forms no divider with it. Only the clamp's few
pF follow it, so it doesn't slow N2's edges.

## Net list by block

Module pin numbers come from ADR 0002. Net names are the ones to use in KiCad. "DNP" marks parts
not fitted at assembly.

**`pico.kicad_sch`: U1 Pico 2 W**

| U1 pin | Net | Notes |
| --- | --- | --- |
| 40 VBUS | `VBUS_DATA` | VBUS sense for USB/DATA. The module's Schottky D1 into VSYS conducts only when a laptop is the sole source; harmless (closes Q12) |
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
| TP6 pad | `BOOTSEL` | → 1 kΩ → SW2 → GND. Plated hole [ASSUMPTION: 1 kΩ series; check against the Pico 2 W schematic] |
| TP4, TP5 | no pad, copper voided | Datasheet: TP4 "do not use", TP5 "not recommended" |

**`power_input.kicad_sch`: POWER, USB/DATA, barrel and barrel sense**

| Part | Pin | Net | Notes |
| --- | --- | --- | --- |
| J6 USB-C "POWER" | A4/A9/B4/B9 VBUS | `VBUS_PWR` | D_TVS3 TVS1800 to GND; 10 µF + 100 nF [ASSUMPTION: within the PD sink limits, open question 22] |
| J6 | A5 CC1 / B5 CC2 | `PWR_CC1` / `PWR_CC2` | To U15 only: no ADC, resistor or capacitor (ADR 0002 rule 4) |
| J6 | A6/B6 D+ (rows tied) | `PWR_DP` → 330 Ω → `PWR_TX` | **GP26** (pin 31). Core transmits on D+ (ADR 0002 rule 5) |
| J6 | A7/B7 D− (rows tied) | `PWR_DM` → 330 Ω → `PWR_RX` | **GP27** (pin 32). Core receives on D− |
| U20 SRV05-4 | I/O ×2, VDD | `PWR_TX`, `PWR_RX` (GPIO side of the resistors); rail `+3V3`; other two I/O NC | A charger's 5 V on D± puts ≤ ~3 mA into the clamp through 330 Ω. GP26 stays an input until a hub says hello (firmware) |
| J6 | SBU1/SBU2 | NC | |
| U15 HUSB238 | VIN | `VBUS_PWR` | Decoupling per datasheet [ASSUMPTION: value at the schematic] |
| U15 | CC1 / CC2 | `PWR_CC1` / `PWR_CC2` | |
| U15 | D+ / D− (pins 2/3) | NC, no trace | Owner, 2026-12-08: keeps the trigger off the hub link. Its BC1.2/Apple detection after 1.5 s without PD then sees open pins [ASSUMPTION: harmless; open question 23] |
| U15 | VSET / ISET | 6.04 kΩ to GND / ISET resistor to GND | 9 V; ISET per the values table |
| U15 | SDA / SCL | `I2C_SDA` / `I2C_SCL` | Address 0x08. Powered from `VBUS_PWR` only, so it answers only while POWER is attached [ASSUMPTION: its SDA/SCL don't load the bus when unpowered; open question 23] |
| U15 | GATE | NC | Not used: the TPS2121 does the switching |
| U15 | exposed pad | `GND` | |
| J1 USB-C "USB/DATA" | A4/A9/B4/B9 VBUS | `VBUS_DATA` | SMF5.0A to GND; 10 µF + 100 nF (USB inrush rule: ≤ 10 µF) |
| J1 | A6/B6 D+ | `USB_DP` | 90 Ω differential pair to TP3 |
| J1 | A7/B7 D− | `USB_DM` | to TP2 (the 27 Ω series resistors are on the module) |
| J1 | A5 CC1 / B5 CC2 | `DATA_CC1` / `DATA_CC2` | 5.1 kΩ to GND each (Rd), nothing else |
| U2 SRV05-4 | I/O ×4, VDD | `USB_DP`, `USB_DM`, `DATA_CC1`, `DATA_CC2`; rail `VBUS_DATA` | at J1 |
| J3 barrel | centre / sleeve | `VIN_JACK` / `GND` | Centre positive |
| Q2 AO4407A | D / S / G | `VIN_JACK` / `VIN_BARREL` / `Q2_G` | Body diode conducts first, then the gate turns it fully on. Reversed input leaves it off |
| R_G2 100 kΩ | | `Q2_G` → `GND` | |
| D_Z2 15 V zener | | cathode `VIN_BARREL`, anode `Q2_G` | Holds VGS ≤ 15 V |
| D_TVS2 TVS1800 | | `VIN_BARREL` → `GND` | At Q2's source, ahead of everything else on `VIN_BARREL` |
| U18 INA226 (barrel) | VBUS, IN+, IN− | `VIN_BARREL` (all three tied) | Voltage only, no shunt (ADR 0010) |
| U18 | A1 / A0 | `I2C_SCL` / `I2C_SDA` | 0x4E |
| U18 | SDA / SCL, VS, GND | I2C0, `+3V3` with 100 nF, `GND` | |
| U18 | ALERT | NC | No spare GPIO; firmware polls |

**`power_rails.kicad_sch`**

| Part | Pin | Net | Notes |
| --- | --- | --- | --- |
| U9 TPS2121 | IN1 / IN2 / OUT | `VBUS_PWR` / `VIN_BARREL` / `VIN_BUCK` | IN1 has priority above the PR1 threshold |
| U9 | PR1 | divider `VBUS_PWR` → 56.2 kΩ → PR1 → 10.0 kΩ → GND | ~7 V threshold |
| U9 | CP2 / OV1 / OV2 | `GND` | |
| U9 | ILM / SS | 29.8 kΩ to GND / 100 nF to GND | |
| U9 | ST (status, open drain) | `PRI_ST`: 10 kΩ to `+3V3`, test pad | High = IN1 (POWER). No spare GPIO; firmware infers the source from U15 and U18; the pad lets the bench harness see it. Pin rated 6 V |
| — | `VIN_BUCK` | ~47–100 µF bulk + ceramics; test pad | |
| U3 TPS54302 | VIN / EN / SW / BOOT / FB | `VIN_BUCK` / default (pulled up from VIN) / `BUCK_SW` / 100 nF to SW / divider | Input ceramics on `VIN_BUCK` |
| L1 | | `BUCK_SW` → `+5V_RAIL` | Buck output is the rail; feedback divider for 5.15 V senses `+5V_RAIL` |
| U16 LM73100 (POWER 5 V) | IN / OUT | `VBUS_PWR` / `+5V_RAIL` | OVLO 37.9 kΩ / 10.0 kΩ from `VBUS_PWR`; dVdt capacitor |
| U17 LM73100 (USB/DATA) | IN / OUT | `VBUS_DATA` / `+5V_RAIL` | Same OVLO divider from `VBUS_DATA`; dVdt capacitor |
| — | `+5V_RAIL` | 22 µF + 100 nF; test pad | Feeds the three port switches, keep-alive, U10, U19 |
| R_KA1 50 Ω 2512 | 1–2 | `+5V_RAIL` → `KA_D` | always in circuit |
| R_KA2 50 Ω 2512 | 1–2 | `+5V_RAIL` → `KA_J` | |
| JP1 1×2 header | 1–2 | `KA_J` – `KA_D` | Shunt on: 200 mA. Off: 100 mA |
| Q1 AO3400A | D / S / G | `KA_D` / `GND` / `KA_G` | |
| — | `KA_EN` | **GP22** (pin 29) | 100 Ω `KA_EN`→`KA_G`; 4.7 kΩ `KA_EN`→GND (E9: ≤ 8.2 kΩ, off at boot) |
| U19 INA226 (rail) | VBUS, IN+, IN− | `+5V_RAIL`, tapped at the node feeding the port switches | Voltage only (ADR 0010) |
| U19 | A1 / A0 | `I2C_SCL` / `I2C_SCL` | 0x4F |
| U19 | SDA / SCL, VS, GND, ALERT | I2C0, `+3V3` with 100 nF, `GND`, NC | |
| U10 LM73100 (core) | IN / OUT / OVLO | `+5V_RAIL` / `+5V_CORE` / GND | dVdt capacitor sets inrush into the hold-up |
| C_HOLD | | `+5V_CORE` → `GND`, ~2 mF | Test pad on `+5V_CORE` |

Pin names for the LM73100 (EN/UVLO, OVLO, dVdt, and any status pin) follow SNOSDC0A when the
symbol is drawn [ASSUMPTION: EN/UVLO tied to IN for always-on].

**`encoders.kicad_sch`: RJ-45 J2 (Nexus DSC pinout)**

| J2 pin | Raw net | Path | Buffered net | GPIO |
| --- | --- | --- | --- | --- |
| 1 | `AZ_B_RAW` | 10 kΩ to `+5V_ENC`, 220 Ω, SRV05-4, 1 kΩ, 47 pF, U5 B | `AZ_B` | **GP19** (pin 25) |
| 2 | `+5V_ENC` | — | — | — |
| 3 | `AZ_A_RAW` | same, U5 A | `AZ_A` | **GP18** (pin 24) |
| 4 | `GND` | — | — | — |
| 5 | `ALT_B_RAW` | same, U6 B | `ALT_B` | **GP21** (pin 27) |
| 6 | `+5V_ENC` | — | — | — |
| 7 | `ALT_A_RAW` | same, U6 A | `ALT_A` | **GP20** (pin 26) |
| 8 | `GND` | — | — | — |

- **U4 TPS2553 (encoder supply):** IN `+5V_CORE`, OUT `+5V_ENC`, EN tied to `+5V_CORE`, ILIM
  86.6 kΩ, FAULT `FLT_ENC` to the fault-LED diode only (no GPIO).
- **U5, U6 74LVC2G17:** VCC `+3V3` with 100 nF.
- **U7 SRV05-4:** the four raw lines, with its rail pin on `+5V_ENC`.

**`accessory_port.kicad_sch`: port A (TTL serial)**

| Element | Net | GPIO |
| --- | --- | --- |
| Core TX → 330 Ω → receptacle D+ (A6/B6) | `PA_TX` | **GP0** (pin 1) |
| Receptacle D− (A7/B7) → 330 Ω → core RX | `PA_RX` | **GP1** (pin 2) |
| CC1 (A5) + CC2 (B5) tied → 39 kΩ to `+3V3`; 1 kΩ to GPIO | `PA_CC` | **GP2** (pin 4) |
| TPS2553 EN; 4.7 kΩ to GND (E9) | `PA_EN` | **GP3** (pin 5) |
| TPS2553 FAULT; 10 kΩ to `+3V3`; fault-LED diode | `PA_FLT` | **GP4** (pin 6) |
| TPS2553 IN / OUT | `+5V_RAIL` / `+5V_PA` | |
| Receptacle VBUS A4/A9/B4/B9 | `+5V_PA`; 22 µF + 100 nF | |
| SRV05-4 | `PA_TX`, `PA_RX`, `PA_CC` after the series resistors; rail `+5V_PA` | |
| ILIM | 20.0 kΩ 1 % | |
| SBU1/SBU2 | NC | |

The crossover rule (ADR 0002 rule 5): the core transmits on D+ and receives on D−.

**`usb_port.kicad_sch`, per instance (ports B and C)**

| Element | Net (instance x) | Port B | Port C |
| --- | --- | --- | --- |
| Receptacle D+ (A6+B6) ↔ hub downstream D+ | `Px_DP` | CH334P DP1 | CH334P DP2 |
| Receptacle D− (A7+B7) ↔ hub downstream D− | `Px_DM` | CH334P DM1 | CH334P DM2 |
| CC1 (A5) + CC2 (B5) tied → 39 kΩ to `+3V3_BRG`; 1 kΩ to the RP2040 | `Px_CC` | RP2040 GPIO6 | RP2040 GPIO7 |
| TPS2553 EN; 4.7 kΩ to GND (E9) | `Px_EN` | **GP10** (pin 14) | **GP17** (pin 22) |
| TPS2553 FAULT; 10 kΩ to `+3V3`; fault-LED diode | `Px_FLT` | **GP14** (pin 19) | **GP28** (pin 34) |
| TPS2553 IN / OUT | `+5V_RAIL` / `+5V_Px` | | |
| Receptacle VBUS A4/A9/B4/B9 | `+5V_Px`; 22 µF + 100 nF | | |
| SRV05-4 | `Px_DP`, `Px_DM`, `Px_CC`; rail `+5V_Px` | | |
| ILIM | 20.0 kΩ 1 % | | |
| SBU1/SBU2 | NC | | |

No series resistors at the socket and no crossover: the hub has its own downstream
pull-downs. The RP2040 GPIO numbers are a starting point for the bridge firmware's pin file.

**`usb_bridge.kicad_sch`: RP2040 bridge and CH334P hub (ADR 0008)**

| Part | Pin | Net | Notes |
| --- | --- | --- | --- |
| U11 RP2040 | GPIO0 (UART0 TX) | `BRG_RX` → **GP9** (pin 12) | Bridge link, crossed: RP2040 TX to RP2350 UART1 RX |
| U11 | GPIO1 (UART0 RX) | `BRG_TX` ← **GP8** (pin 11) | RP2350 UART1 TX to RP2040 RX |
| U11 | GPIO2 (UART0 CTS) | `BRG_RTS` ← **GP11** (pin 15) | RP2350 UART1 RTS: pauses the bridge when the RP2350's receive FIFO fills. 10 kΩ pull-up to `+3V3`: while the RP2350 boots or resets (watchdog, N10), GP11 floats, RTS reads deasserted and the bridge holds its data instead of losing it |
| U11 | SWCLK / SWDIO | `BRG_SWCLK` / `BRG_SWDIO` ← **GP5 / GP6** (pins 7/9) | Also on test pads for a bench probe |
| U11 | RUN | `BRG_RUN` ← **GP7** (pin 10) | 4.7 kΩ to GND (E9): the bridge stays in reset until firmware drives GP7 high (N5) |
| U11 | GPIO6 / GPIO7 | `PB_CC` / `PC_CC` | Attach detect, read as digital (5.1 kΩ Rd reads under 0.4 V) |
| U11 | USB_DP / USB_DM | 27 Ω each → `HUB_UDP` / `HUB_UDM` | 90 Ω pair to the hub's upstream port |
| U11 | QSPI_SS | `BRG_QSPI_SS`; 1 kΩ to a BOOTSEL test pad | Bench recovery: ground the pad at power-up for the RP2040 UF2 drive |
| U11 | XIN / XOUT | Y1 ABM8-272-T3 | 15 pF + 15 pF to GND; 1 kΩ in series with XOUT |
| U11 | IOVDD, USB_VDD, ADC_AVDD, VREG_VIN | `+3V3_BRG` | 100 nF per pin |
| U11 | VREG_VOUT, DVDD | `BRG_1V1` | Internal 1.1 V regulator; 1 µF + 100 nF per the design guide |
| U12 W25Q16JVSSIQ | CS / CLK / IO0–3 | QSPI bus to U11 | 2 MB, `+3V3_BRG`, 100 nF |
| U13 CH334P | 12 DPU / 11 DMU | `HUB_UDP` / `HUB_UDM` | |
| U13 | 10 DP1 / 9 DM1, 8 DP2 / 7 DM2 | `PB_DP`/`PB_DM`, `PC_DP`/`PC_DM` | 90 Ω pairs to the B and C sockets |
| U13 | 6 DP3 / 5 DM3, 4 DP4 / 3 DM4 | NC | Unused ports |
| U13 | 2 XI / 1 XO | Y2 ABM8-272-T3 | No external capacitors [ASSUMPTION: open question 19] |
| U13 | 15 V5, 16 VDD33 | `+3V3_BRG` | Tied, as WCH advises; 1 µF on V5, 100 nF + 10 µF on VDD33 |
| U13 | 13 RESET#/CDP | NC | Datasheet: leave RESET# floating when not used |
| U13 | 14 PGANG | NC | Sets the over-current mode during reset, then outputs sleep/normal status; floating gives the default mode [ASSUMPTION: confirm default in WCH V2.4 §5.1] |
| U13 | exposed pad (1.75 mm) | `GND` | The chip's only ground connection: solid vias to the plane |
| U14 XC6206 | VIN / VOUT / GND | `+5V_CORE` / `+3V3_BRG` / `GND` | 1 µF in, 1 µF out; no enable pin |

CH334P pins checked against WCH CH334 datasheet V2.4 figure 1-1 and §5.1 (closes Q16). There is
no LED pin; v1.0's "LED NC" was wrong.

**`panel_io.kicad_sch`**

| Function | Net | GPIO | Circuit |
| --- | --- | --- | --- |
| Status LED (F9) | `LED_STATUS` | **GP16** (pin 21) | GP16 → 1 kΩ → red LED → GND. About 1.3 mA at full on; PWM dims it |
| WiFi reset (F18) | `BTN_WIFI` | **GP15** (pin 20) | SW1 to GND; 10 kΩ to `+3V3`. Active low |
| I2C SDA / SCL | `I2C_SDA` / `I2C_SCL` | **GP12 / GP13** (pins 16/17) | To both headers. Pull-ups are on `pico.kicad_sch`, to `+3V3`, fitted |
| I2C power | `+3V3_I2C` | — | U8 TPS2553: IN `+3V3`, EN tied to `+3V3`, ILIM 232 kΩ, FAULT `FLT_I2C` |
| Qwiic J4 | 1 GND, 2 `+3V3_I2C`, 3 SDA, 4 SCL | | Qwiic pin order |
| 2.54 mm J5 | 1 GND, 2 `+3V3_I2C`, 3 SDA, 4 SCL | | Same order as Qwiic |
| Fault LED | `FLT_ANY` | none | `+3V3` → 4.7 kΩ → red LED → `FLT_ANY`. One BAT54 anode on `FLT_ANY` per flag, cathode to `PA_FLT`, `PB_FLT`, `PC_FLT`, `FLT_ENC`, `FLT_I2C`. Any flag low lights it |

A sensor on the header that U8 has cut off can clamp I2C0 through its own ESD diodes and stop
the board's readings too (ADR 0010). The firmware times out and recovers; the board can't
prevent it.

**Test pads** (1.0 mm, bottom side; names in silkscreen):

- rails: `VBUS_PWR`, `VBUS_DATA`, `VIN_BARREL`, `VIN_BUCK`, `+5V_RAIL`, `+5V_CORE`, `+3V3`,
  `GND` ×2, `+5V_ENC`, `+5V_PA`, `+5V_PB`, `+5V_PC`, `+3V3_I2C`, `+3V3_BRG`;
- signals: `RUN`, `AZ_A`, `AZ_B`, `ALT_A`, `ALT_B` (buffered), `PA_TX`, `PA_RX`, `PWR_TX`,
  `PWR_RX`, `I2C_SDA`, `I2C_SCL`, `BRG_TX`, `BRG_RX`, `BRG_RUN`, `BRG_RTS`, `BRG_SWCLK`,
  `BRG_SWDIO`, `FLT_ANY`, `KA_D`, `PRI_ST`;
- the RP2040 BOOTSEL pad.

## Layout rules that shape the schematic

1. **Antenna keep-out** (ADR 0002 rule 1; Pico 2 W datasheet §2.2.1):
   - Put the module at a board edge, with its 14 × 9 mm antenna keep-out at the end opposite the
     USB end.
   - Keep copper on every layer, parts and the silkscreen logo out of that area. Ideally the
     antenna end overhangs the board edge.
   - Plastic enclosure only, with no metal near the antenna.
   - GP13, GP18 and the antenna-end pins (GP14–GP17) route inward, away from the keep-out.
2. **Pico footprint** (ADR 0004):
   - Castellated pads, plus TP1/TP2/TP3/TP6 pads that each carry a plated hole through the board.
     The builder solders the castellations from the top, then fills the TP pads from the back.
   - Remove or void the TP4 and TP5 pads.
   - No vias, traces or silkscreen under the module except the TP pads and their escapes. No
     parts under or within an iron's reach of the castellations.
   - Check pad positions against Pico 2 W datasheet Fig. 5 before release.
3. **Single-sided SMT, Economic PCBA** (ADR 0007): every JLCPCB-placed part on the top side, so
   one assembly pass covers the board. The bottom holds only test pads and the back of
   through-hole parts. 2 or 4 layers, 0.8–1.6 mm, ≤ 50 boards an order. No part finer than
   0.4 mm pitch (the RP2040 is at that limit) and nothing smaller than 0402, or the order moves
   to Standard PCBA ($1.53 on every part type, $25.56 setup, $8.21 stencil).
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
   - Port A next to GP0–GP4. The bridge next to GP5–GP9, with ports B and C beside it.
   - USB pairs (RP2040 to hub, hub to each socket) run as short 90 Ω differential pairs over
     solid ground; keep the hub between the RP2040 and the sockets. Crystals next to their
     chips, away from the antenna end.
   - The CH334P's exposed pad is its only ground: fill it with vias to the plane.
   - Each load switch sits next to its receptacle, with the ILIM resistor within a few mm of the
     pin (datasheet).
   - ESD parts sit right at the receptacle pins.
7. **Crossover (port A and POWER's data pins):** tie both receptacle rows (A6+B6, A7+B7) on
   every port. Silkscreen "TX→D+ / RX←D−" beside port A and beside POWER, for whoever writes the
   handset and hub link specs.
8. **Encoders on the right edge:** the RJ-45 sits near GP18–21 but outside the antenna end. The
   220 Ω resistors and ESD at the jack; the RC network and buffer next to the module.
9. **Heat:**
   - The keep-alive 2512 resistors go on copper for heat, away from the module and the buffers.
     JP1 must be reachable with the lid off.
   - Give Q2, the TPS2121 (up to 0.63 W) and the LM73100s the copper their datasheets ask for.
     No part should run hot.
10. **Panel side:** the two buttons and the two LEDs share one edge that faces the enclosure's
    panel, not inside the keep-out. Space the WiFi reset and BOOTSEL holes visibly apart and
    label them.
11. **Five USB-C openings** (ADR 0002 rule 7, ADR 0008, ADR 0009): A "HANDSET", B "USB",
    C "USB" on the left edge; "POWER" and "USB/DATA" at the USB end.
12. **Silkscreen (CERN-OHL-S §4):**
    - the source location `https://github.com/synfinatic/trunnion`,
    - "CERN-OHL-S-2.0",
    - the board revision,
    - port labels A "HANDSET", B "USB", C "USB", "POWER" (with "9 V PD"), "USB/DATA",
    - SWD and BOOTSEL pad names for the bridge,
    - the RJ-45 pin map,
    - "7–16 V, centre +" at J3,
    - JP1 "KA 100/200 mA".

    The enclosure also shows the source location and the five port labels.

## KiCad library plan

- **KiCad version:** pin **KiCad 9.0 or later**. The Pico footprints and symbols first appear in
  9.0.0. Record the version in `hardware/README.md` when the project is created.
- **Stock libraries first.** KiCad's own symbols, footprints and 3D models are CC-BY-SA 4.0 with
  a design exception, which CLAUDE.md allows for CERN-OHL-S work. Planned stock items:
  - Module symbol: `MCU_Module:RaspberryPi_Pico_W_Extensive` (check that it exposes the TP pins;
    otherwise draw a project symbol). There is no symbol named Pico 2 W; the 40-pin pinout is the
    same.
  - USB-C: `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` (five uses)
  - Barrel: `Connector_BarrelJack:BarrelJack_Horizontal`. Check its pads against the XKB
    DC-005-5A-2.0 drawing.
  - Qwiic: `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`. Header:
    `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical`
  - Buttons: `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A`
  - Packages: `Package_TO_SOT_SMD:SOT-23-6` (TPS2553, TPS54302, SRV05-4), `SOT-23` (AO3400A,
    XC6206), `SOT-363_SC-70-6` (74LVC2G17GW), `SOT-323_SC-70` (BAT54AW),
    `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` (AO4407A), `Package_SO:SOIC-8_5.23x5.23mm_P1.27mm`
    (W25Q16JVSSIQ), `Package_SO:VSSOP-10_3x3mm_P0.5mm` (INA226), and
    `Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm` (ABM8-272-T3).
  - Symbols: `Analog_ADC:INA226`, `Regulator_Linear:XC6206PxxxMR` and a stock W25Q symbol with
    the SOIC-8 pinout [ASSUMPTION: names as in KiCad 9; check when drawing].
  - RP2040: `MCU_RaspberryPi:RP2040` and `Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm`.
  - CH334P: no stock symbol is known; draw it in the project library from WCH V2.4 figure 1-1.
    Footprint `Package_DFN_QFN:QFN-16-1EP_3x3mm_P0.5mm_EP1.75x1.75mm` [ASSUMPTION: present in
    KiCad 9; otherwise draw it from §5.1].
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
FY6600 signal generator, Rigol DS1104Z, USB power meter, bench supply, electronic load, and
several power banks with and without PD.

| Check | Requirement | Method | Pass |
| --- | --- | --- | --- |
| Count integrity through the buffer and RC with the real harness | N1, INV-2 | 1,000 rotations per axis from the encoder simulator through the RJ-45 and the StarMaster cable | 0 lost counts |
| Edge rate through the input filter | N2 | FY6600 quadrature sweep into J2, push-pull 5 V | Counts exact at ≥ 1 MHz per channel |
| Stray RS-232 cable in the encoder jack | ADR 0002 rule 9 | Plug a 6P4C cable from a MAX3232-class driver into J2 for 10 min | No damage; counts work after unplugging; the encoder 5 V rail stays below 5.5 V |
| Encoder 5 V short | N10, ADR 0005 | Short `+5V_ENC` while counting | No reset; fault LED within ~11 ms; counts resume |
| I2C 3.3 V short | N10, ADR 0005 | Short `+3V3_I2C` | No reset (scope `+3V3`); fault LED on; record whether I2C0 still reads U15/U18/U19 |
| Port short and fault flag | F12, E03 | Enable a port, load it at 1.5 A, then short it | Px_FLT low; fault LED on; other port and core unaffected |
| Port A bring-up | F12, E03 | Harness enables port A, checks CC attach (5.1 kΩ Rd plug), loops TX→RX | Passes |
| Ports B and C bring-up | F12, E03, ADR 0008 | Minimal bridge image; a USB serial adapter (FTDI, CP210x, PL2303, CH340) with TX looped to RX on each port; the harness sends bytes over the link | Attach reported, bytes come back on B and C, with both adapters in at once |
| Bridge flashing and reset | F17, ADR 0008 | RP2350 flashes the bridge image over SWD from its UF2, then toggles RUN | Bridge runs the new image; it stays in reset from power-up until released |
| eFinder on a USB port | F12, D7 | eFinder Lite mk2 on port B; check its gadget class and its `:P#` probe | It enumerates through the bridge as CDC-ACM; the probe reaches the RP2350 |
| Laptop on a USB port | ADR 0008 | Plug a laptop into port B | No damage, no back-feed into `+5V_RAIL`; firmware cuts the port's power when nothing enumerates |
| Handset in a USB port | F12, D4, ADR 0008 | Plug a handset (or a TTL dummy with 330 Ω series resistors and a 5.1 kΩ Rd) into port B; scope D− and the dummy's TX current during the hub's resets | Current under ~10 mA; nothing enumerates; firmware cuts the port's power within a few seconds and shows the wrong-port pattern |
| USB device in port A | F12, ADR 0008 | Plug the eFinder or a USB serial adapter into port A. Before starting UART0, firmware reads GP0 with a weak pull-down | GP0 reads high (the device's 1.5 kΩ D+ pull-up); firmware reports a USB device on port A and shows the wrong-port pattern. A handset on port A reads low |
| Back-feed into a disabled port | ADR 0002, ADR 0005 | Powered hub into a disabled port | No current into `+5V_RAIL`. Record whether FAULT asserts while EN is low |
| Port enables low from power-up | N5, E9 | Scope GP3/GP10/GP17, `BRG_RUN` and each `+5V_Px` from plug-in, on each source | No port 5 V and no bridge activity until firmware enables them |
| PD contract and source read | F19, ADR 0009 | Several banks and chargers on POWER: PD with 9 V, PD without 9 V, no PD at 1.5 A / 3 A / default; read U15 over I2C | 9 V where offered; contract or Type-C current reads right; 5 V fallback where 9 V isn't offered; record each bank |
| HUSB238 with D± unconnected | ADR 0009 decision 8 | Non-PD source on POWER for > 5 s; then a PD source | Contract and Type-C current still read after the 1.5 s BC1.2 window; nothing appears on `PWR_DP`/`PWR_DM` |
| I2C0 with POWER detached | F19, F20 | Unplug POWER with barrel or USB/DATA power; scan I2C0 | U18 and U19 answer; U15 doesn't; the bus isn't held low |
| I2C address map | ADR 0010 | Scan with a 0x40 (HTU21D) and a 0x44 (SHT4x) sensor on the header | 0x08, 0x4E, 0x4F, 0x40, 0x44 all answer; no clash |
| Over-voltage switch U16 | ADR 0009 | PD bank on POWER, renegotiate 5 → 9 → 5 V repeatedly; scope `VBUS_PWR`, `+5V_RAIL`, `+5V_CORE` | U16 opens at 9 V and closes at 5 V; `+5V_RAIL` peak ≤ 6.0 V; `+5V_CORE` ≤ 5.5 V; no reset |
| Priority switch with a battery | F20, ADR 0009 | 12 V on the barrel; plug a 9 V PD bank, then a 5 V bank, then unplug; watch `PRI_ST` | 9 V bank takes over (`PRI_ST` high), 5 V bank doesn't; unplugging moves to the barrel with no reset and no lost counts |
| Bank without PD alone | N7, ADR 0009 | 5 V bank on POWER, nothing else, 1 A port load; probe `VIN_BUCK`, `+5V_RAIL` | Rail runs from U16 (and the buck in dropout); keep-alive keeps the bank on; record rail voltage |
| No back-feed | ADR 0009 | Barrel at 16 V with a bank on POWER and a laptop on USB/DATA, then each alone; meter current into each source's VBUS | No current into a bank or laptop; no 12 V on `VBUS_PWR` |
| Buck back-feed from USB/DATA | ADR 0009 | Laptop alone on USB/DATA; probe `VIN_BUCK` and `BUCK_SW` | Record `VIN_BUCK` and whether the buck switches; nothing reaches `VBUS_PWR` or `VIN_BARREL` |
| POWER link with chargers | D14, ADR 0009 decision 8 | On POWER: a charger shorting D+ to D−, an Apple charger, a laptop; scope GP26/GP27 | GP26 stays an input; no false hub link; current into GP26/GP27 within the 330 Ω limit |
| Barrel voltage reading | F20, ADR 0010 | Barrel 7 V to 16 V in 1 V steps against a calibrated meter | U18 within ±0.1 % + 7.5 mV of the meter (plus meter error) |
| Rail voltage reading | F19, ADR 0010 | 9 V PD bank and a 5 V bank, 2 A port load; compare U19 with a meter at the port switches | Within the INA226's limits; rail sag shows on the reading |
| Barrel hot-plug spike | N7, TPS2121 rating | Plug a 16 V supply through 2 m of lead into J3; scope `VIN_BARREL` at U9 | Peak below 24 V |
| Core ride-through | N10, ADR 0003 | Step a port from 0 to 1 A and short it, from each source; scope `+5V_RAIL` and `+5V_CORE` | No reset, no lost counts. Size C_HOLD from the measured dip |
| Port voltage under load | N7, ADR 0003, ADR 0009 | 12 V in, then a 9 V PD bank; 2 A total across the ports | Every port ≥ 4.75 V |
| Same from a bank without PD | ADR 0003 | 3 A 5 V source on POWER, 2 A load | Record port voltages; encoders ≥ 4.5 V |
| Hot-plug inrush | ADR 0009, USB | Scope current on plug-in: bank on POWER, laptop on USB/DATA | Bank doesn't trip; laptop doesn't flag over-current; inrush set by U16/U17/U10 dVdt and U9 ILM |
| Reverse polarity | N7 | Reversed 12 V at J3 | No current, no damage |
| Buck, FET and switch temperature | N8 | 7 V and 16 V in, then 9 V PD; 3 A out, 30 min, thermocouple on U3, Q2, U9 | No part above ~70 °C at 25 °C ambient |
| Keep-alive currents | F15, N6 | USB meter on POWER, shunt off and on | 100 mA ±10 % and 200 mA ±10 % peaks; pulses stop when POWER is unplugged |
| Core draw | N6, OKR-5 | USB meter, AP up, encoders on, keep-alive running, no accessories, bridge in reset; then again with the bridge running | ≤ 200 mA average with the bridge in reset; record the bridge's draw |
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
| 1 | Does the StarMaster harness's rocker-box RJ-45 carry only the eight Nexus encoder pins, or also the serial lines the Astro Devices cable splits out? | Owner, at the scope | Before routing J2 |
| 2 | PRD updates: the hardware table rows for Encoder connectors (RJ-45, Nexus), Input protection (74LVC2G17 buffer), Indicator (fault LED) and Controls (BOOTSEL button); the build model (ADR 0007) | John (PM) / owner | Before E03 |
| 3 | Hardware interaction spec inventory: add the fault LED, the BOOTSEL button and the POWER and USB/DATA labels | Sally (UX) / owner | Before E03 |
| 4 | Hold-up capacitor part and size, from the measured dip (ADR 0003) | Schematic author, after the bench | Before layout |
| 5 | Resolved (PRD v0.7): port C is fitted, so no part differs between sheet instances | — | — |
| 6 | Check the TP6 series resistor and the TP pad positions against the Pico 2 W schematic and Fig. 5; pick the plated-hole size | Schematic author | Before layout |
| 7 | Board size and mounting holes come from the enclosure, which isn't designed yet | Owner | Before layout |
| 8 | Open-collector encoders with 10 kΩ pull-ups on 1–2 m of cable limit edges to about 100 kHz. Confirm the StarMaster encoders are push-pull | Owner | Before N1/N2 bench |
| 9 | **Settled (ADR 0009 decision 5):** keep-alive pulses only while POWER is attached, never on a laptop | — | — |
| 10 | Phase 2 hooks, not built: a "dew mode" that uses the keep-alive resistors as a heater; conformal coating for dew | Owner | Phase 2 |
| 11 | Review the buck inductor value (6.8–10 µH assumed, not 4.7 µH) against the TPS54302 datasheet design steps: ripple at 16 V in, Isat ≥ 3 A plus ripple | Schematic author | Before layout |
| 12 | **Closed (v1.1):** pin 40 moves to `VBUS_DATA`. D1 conducts only when a laptop is the sole source, and then shares the load harmlessly with U17/U10 | — | — |
| 13 | **Settled (ADR 0008):** port B's enable moved to GP10 and GP11 carries UART1 RTS to the RP2040's CTS. Left open: DMA reception on the RP2350 as a future option for a faster link | Owner, with the link protocol design | Before the schematic |
| 14 | **Closed (v1.1):** W25Q16JVSSIQ (C131025), ABM8-272-T3 ×2 (C20625731), XC6206P332MR-G (C5446, Basic); RP2040 C2040, 72,645 in stock, $1.09 | — | — |
| 15 | The bridge draws ~50 mA when running, against N6's 200 mA core average. When B or C is in use, can the RP2040 sleep (dormant, woken by a CC edge) while nothing is attached? | Firmware, bench | With the bridge firmware |
| 16 | **Closed (v1.1):** CH334P pin 13 RESET#/CDP, 14 PGANG, 15 V5, 16 VDD33; no LED pin; exposed pad GND, 1.75 ± 0.2 mm (WCH V2.4) | — | — |
| 17 | Wrong-port indication with no phone: the fault LED is driven by hardware only, so the status LED (GP16) needs a distinct pattern for "wrong port". Which pattern, and does it name the port? | Sally (UX) / owner | With the firmware |
| 18 | LM73100 U16 at 9 V puts ~1.88 V on its OVLO pin, inside its 6.5 V absolute max but above the 0.5–1.5 V recommended range. Ask TI whether that is allowed indefinitely. If not: TPS259470A (check its OVLO pin range) or AW32901 (fixed trip up to 6.07 V, just over the rail parts' 6 V) | Schematic author, TI E2E | Before the schematic is frozen |
| 19 | CH334P built-in crystal load capacitance: V2.91 suggests ~16 pF per pin, V2.4 gives none. Confirm with WCH that a CL 10 pF crystal needs no external capacitors | Schematic author, WCH | Before layout |
| 20 | TVS1800 guarantees ≤ 23.4 V only at 27 °C; at 125 °C, starting from VRWM, 24.7 V max at 35 A, over the TPS2121's 24 V. Accept (a 12 V battery lead rarely delivers a 35 A 8/20 µs surge, and N8 tops out at +40 °C ambient), or add margin (a small series resistance or PTC ahead of U9, or a 36 V-class priority switch)? | Owner | Before the schematic is frozen |
| 21 | LM73100 is $1.08 each at qty 1 on 2026-12-08, not the ~$0.37–0.67 first seen: three cost ~$3.24. U10 and U17 only need an ideal diode; LM66200/TPS2116 (2.5 A, 6 V max) would save ~$1.50 but add a part type ($3.07 an order) and lose U10's soft-start into the hold-up. Keep three LM73100s? | Owner, with ADR 0007's count | Before layout |
| 22 | USB PD sink bulk-capacitance limit (cSnkBulkPd) against `VBUS_PWR`'s 10 µF plus `VIN_BUCK`'s bulk once U9 is on, and against the transient during the 5 → 9 V slew [ASSUMPTION: ≤ 100 µF allowed; confirm in USB PD R3.x] | Schematic author | Before the schematic |
| 23 | HUSB238: Hynetek to confirm that D+/D− may be left open, and that SDA/SCL don't load I2C0 when VIN is absent (POWER unplugged); also the ISET table step for ~2 A and whether a 9 V PDO below ISET is refused | Schematic author, Hynetek | Before the schematic |
| 24 | **Closed (owner, 2026-12-08):** ADR 0009 decision 8 now says the HUSB238's D± pins are left unconnected; ADRs 0009/0010 name the TVS1800 in place of the SMBJ18A; ADR 0007 gives the $3.07 Economic PCBA fee | — | — |
| 25 | ADR 0007 task: count the Extended types from the full BOM (about 27 here, estimate), look for Basic or Preferred Extended substitutes (none of the new parts is Preferred on 2026-12-08), and report loading fees at 5 and 15 boards | Schematic author / owner | Before layout |
