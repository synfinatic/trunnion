---
title: "Trunnion Phase 1 carrier board"
template: solution-design
version: 1.0.0
status: final
created: "2026-12-06"
updated: "2026-12-07"
parent: initiative-phase1-wifi-gateway
sources:
  - docs/PRD.md
  - docs/adr/0002-pinout-pico2w-carrier.md
  - docs/adr/0003-power-budget.md
  - _bmad-output/initiative-phase1-wifi-gateway/ux-hardware-interface/ux-hardware-interface.md
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - hardware/README.md
  - CLAUDE.md
  - "TI TPS2553 datasheet, SLVS841G"
  - "Raspberry Pi Pico 2 W datasheet, Release 3"
  - "AOS AO4407A datasheet (2024-04-17)"
  - "WCH CH334/CH335 datasheet V2.91"
decisions:
  - docs/adr/0003-power-budget.md
  - docs/adr/0004-pico-castellated-mount.md
  - docs/adr/0005-current-limited-outputs-fault-led.md
  - docs/adr/0006-encoder-interface-rj45-schmitt.md
  - docs/adr/0007-build-model-jlcpcb-smt-builder-fit.md
  - docs/adr/0008-usb-host-ports-rp2040-bridge.md
---

# Trunnion Phase 1 carrier board

## Table of Contents

- [Executive summary](#executive-summary): what the board is and what to sign off
- [Problem and constraints](#problem-and-constraints): requirements, settled inputs, decisions
- [Block diagram and KiCad sheet split](#block-diagram-and-kicad-sheet-split): blocks, power
  tree, budget, sheets
- [Parts by block](#parts-by-block): choice, runner-up, reason, JLCPCB/LCSC
- [Net list by block](#net-list-by-block): nets traced to ADR 0002's GP pins
- [Layout rules that shape the schematic](#layout-rules-that-shape-the-schematic): antenna,
  USB, crossover, edges, heat
- [KiCad library plan](#kicad-library-plan): stock libraries, licence checks
- [Bench checks](#bench-checks): tests against N- and F-requirements
- [Open questions](#open-questions): what still needs the owner or the bench

## Executive summary

The carrier board holds a Raspberry Pi Pico 2 W and connects it to the encoders, the power inputs
and the accessory ports. This design is complete enough to start the KiCad schematic.

- **Pin assignments** follow ADR 0002 exactly, as revised for ADR 0008.
- **Accessory ports** ([ADR 0008](../../../docs/adr/0008-usb-host-ports-rp2040-bridge.md)):
  port A carries TTL serial for the handset. Ports B and C are USB 2.0 full-speed host ports:
  an RP2040 runs TinyUSB host behind a WCH CH334P hub and passes each serial device to the
  RP2350 over UART1. The RP2350 keeps port power, and can flash and reset the RP2040.
- **Power** follows [ADR 0003](../../../docs/adr/0003-power-budget.md):
  - a USB-C input that also carries USB data for flashing and the console;
  - a 7–16 V barrel input through an AO4407A reverse-polarity FET and a TPS54302 buck rated
    for 3 A;
  - a TPS2121 power mux that joins the two into one 5 V rail, prefers the barrel, and
    soft-starts the rail;
  - an LM66100 ideal diode and a hold-up capacitor feeding the core (Pico VSYS and encoder 5 V),
    so an accessory's dip can't reset it.
- **Build model** ([ADR 0007](../../../docs/adr/0007-build-model-jlcpcb-smt-builder-fit.md)):
  JLCPCB places every surface-mount part. The builder solders the Pico 2 W, the RJ-45, the
  barrel jack and the headers with an iron.
- **The Pico 2 W** is soldered by its castellated edge. Plated holes under its USB and BOOTSEL
  pads let the builder solder them from the back of the board. A hot plate is the fallback
  ([ADR 0004](../../../docs/adr/0004-pico-castellated-mount.md)).
- **Every power output** goes through a TPS2553 current-limited switch: ports A, B and C, the
  encoder 5 V and the I2C 3.3 V. Any fault flag lights one dim red fault LED in hardware
  ([ADR 0005](../../../docs/adr/0005-current-limited-outputs-fault-led.md)).
- **The encoders** plug into one RJ-45 with the Nexus DSC pinout. Each line has a pull-up, a
  220 Ω series resistor, ESD protection, a 1 kΩ + 47 pF filter and a 74LVC2G17 Schmitt buffer
  ([ADR 0006](../../../docs/adr/0006-encoder-interface-rj45-schmitt.md)).
- **The keep-alive load** is two 50 Ω resistors behind one MOSFET on the USB input. A shunt
  jumper picks 100 mA or 200 mA.
- **Controls:** two recessed buttons (WiFi reset and BOOTSEL), a status LED, and an unpopulated
  I2C header with both Qwiic and 2.54 mm footprints.

**Trade-offs accepted:**

- The Pico can't be swapped without desoldering.
- Builders need an iron and some care with the Pico's under-pads. JLCPCB's assembly fees
  apply to about 25 Extended part types.
- About $1.15 of load switches, about $2–3 of power-input parts and about $2.50–3 for the USB
  bridge, plus a second firmware image in C for the RP2040.
- Two more panel holes: the fault LED and the BOOTSEL button.

**Sign-off requested from the owner:** ADRs 0004–0008, the parts table, and the PRD and
hardware-spec follow-ups under [Open questions](#open-questions).

## Problem and constraints

Phase 1 needs a carrier PCB under `hardware/` (CERN-OHL-S-2.0) that turns a Pico 2 W into the
Trunnion core. The board is built for every phase at once, so later handsets, an eFinder and a
GoTo unit need no new board (D8). The E03 accessory port bring-up test needs this board.

### Binding requirements

| ID | What it asks of the board |
| --- | --- |
| F1, N1, N2 | Two A/B quadrature encoders into PIO1 on GP18–21, zero lost counts at edge rates up to 1 MHz |
| F9 | One status LED with PWM dimming (GP16) |
| F10, F17 | USB data for the console and flashing, plus BOOTSEL, reachable without opening the box |
| F12 | Three fitted USB-C ports: A TTL serial, B and C USB 2.0 host through the RP2040 bridge (ADR 0008). Each with about 1 A of switched 5 V, a CC detect line and its own fault flag |
| F15 | Keep-alive load on the USB input, switched by GP22 |
| F18 | Recessed WiFi reset button (GP15). No power switch |
| F19 | Firmware enables ports one at a time and warns from the CC reading. Barrel only (no CC voltage) counts as 3 A |
| N5 | All port enables, and the bridge's RUN pin, are held low by hardware until firmware runs |
| N6 | The core draws ≤ 200 mA average at 5 V, including encoders and keep-alive. Accessories are counted separately |
| N7 | USB 5 V or 7–16 V through a buck rated for 3 A. From 12 V, every port holds ≥ 4.75 V at 2 A total accessory load |
| N8 | Works from −10 °C to +40 °C with dew present |
| N9 | Phase 1 BOM under $30 (estimate) |
| N10 | No reboot and no count loss from WiFi drops, rail dips, or a short on any output |

**Settled inputs (not reopened):**

- the ADR 0002 pinout and its eight board rules;
- the ADR 0003 power budget;
- three fitted USB-C ports (port C fitted since PRD v0.7); port A TTL serial, ports B and C USB
  host through an RP2040 bridge and CH334P hub (ADR 0008, PRD v0.8);
- no power switch;
- no GPS on the core;
- a Pico 2 W module, not a bare RP2350 (the module carries the RF design and its certification).

### Owner decisions made in this design session (2026-12-06 and 2026-12-07)

| Topic | Decision | Recorded in |
| --- | --- | --- |
| Build model | JLCPCB places all SMT; the builder fits the Pico and the through-hole parts | ADR 0007 |
| Module mount | Castellated, iron-soldered. Plated holes under TP1/TP2/TP3/TP6; hot plate as fallback; no pogo pins | ADR 0004 |
| 5 V join | TPS2121 power mux, barrel first | this doc (implements ADR 0003) |
| Buck | TPS54302 | this doc (implements ADR 0003) |
| Reverse polarity | AO4407A P-FET, chosen for low loss and no hot spot | this doc |
| Barrel jack | Standard (non-locking) 5.5 × 2.1 mm, centre positive | this doc |
| Output protection | A TPS2553 on every power output | ADR 0005 |
| Fault indication | One shared dim red fault LED, driven by the fault flags in hardware | ADR 0005 |
| Encoder jack and inputs | One RJ-45, Nexus pinout; 74LVC2G17 Schmitt buffer plus RC | ADR 0006 |
| BOOTSEL | A second recessed button | this doc |
| I2C header | Qwiic and 2.54 mm 1×4 footprints, unpopulated; pull-up pads not fitted | this doc |
| Keep-alive | Two 50 Ω 2512 resistors with a shunt jumper: 100 mA off, 200 mA on | this doc |
| Heat | The box runs warm from its own losses; no hot spots and no added heater in Phase 1 | this doc |
| USB host ports | Port A TTL; ports B and C USB host through an RP2040 and a CH334P hub | ADR 0008 |

**Non-goals:** KiCad files (next step), enclosure CAD, USB PD, a battery-backed clock, GPS, a
dew heater, and any Phase 2 handset hardware.

## Block diagram and KiCad sheet split

```mermaid
flowchart LR
    subgraph PIN[power_input.kicad_sch]
        J1[USB-C power + data] --> VUSB[VBUS_USB<br/>TVS]
        J1 -- CC1/CC2 --> RD[Rd 5.1k ×2, 1k + 10nF]
        VUSB --> KA[Keep-alive<br/>2× 50 Ω, JP1, Q1]
        J3[Barrel 7–16 V] --> RP[AO4407A + TVS]
    end
    subgraph PRL[power_rails.kicad_sch]
        RP --> BK[TPS54302 buck<br/>5.15 V, 3 A]
        BK -- IN1, priority --> MUX[TPS2121 mux<br/>soft-start]
        VUSB -- IN2 --> MUX
        MUX --> RAIL[+5V_RAIL]
        RAIL --> ID[LM66100 + hold-up C]
        ID --> CORE[+5V_CORE]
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
        LDO[3.3 V LDO] --> RP[RP2040 + flash<br/>TinyUSB host]
        RP -- USB FS --> HUB[CH334P hub]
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
    CCU -- CC sense --> RP
    VUSB -- VBUS sense --> U1
    J1 -- D+/D− to TP3/TP2 --> U1
    RD -- GP26/GP27 --> U1
    KA -- GP22 --> U1
    BUF -- GP18–21 --> U1
    UART -- GP0/1 --> U1
    CCD -- GP2 --> U1
    U1 -- link UART1 GP8/9, RTS GP11 --> RP
    U1 -- SWD GP5/6, RUN GP7 --> RP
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

*Blocks by sheet. Both inputs meet at the TPS2121. The core and the USB bridge sit behind the
LM66100 and its hold-up capacitor.*

### Power tree

| Rail | Source | Feeds | Notes |
| --- | --- | --- | --- |
| `VBUS_USB` | J1 VBUS, after the SMF5.0A TVS | TPS2121 IN2, keep-alive load, Pico VBUS pin 40 | Keep-alive must load the power bank, so it sits before the mux. Pin 40 gives the module's VBUS sense (WL_GPIO2); its own Schottky D1 into VSYS is harmless |
| `VIN_BARREL` | J3, after AO4407A and the SMBJ18A TVS | TPS54302 | 7–16 V |
| `+5V_BUCK` | TPS54302 | TPS2121 IN1 | Set to 5.15 V nominal (ADR 0003: 5.1–5.2 V) |
| `+5V_RAIL` | TPS2121 OUT | ports A/B/C TPS2553, LM66100 | Barrel has priority when present. No diode drop on either path. Soft-start limits inrush into the hold-up capacitor |
| `+5V_CORE` | LM66100 | Pico VSYS pin 39, encoder TPS2553, bridge LDO | Hold-up capacitor here (~2 mF, sized from the measured dip). LM66100 rated 1.5 A; core peak plus a shorted encoder is under 0.85 A |
| `+3V3` | Pico RT6154 (pin 36) | buffers, pull-ups, LEDs, I2C TPS2553 | Keep under 300 mA (Pico datasheet) |
| `+3V3_BRG` | Bridge LDO from `+5V_CORE` | RP2040, its flash, CH334P (V5 and VDD33), CC pull-ups on ports B and C | Its own LDO keeps the bridge off the Pico's 300 mA budget and rides through dips with the core (ADR 0008) |

**Power budget on this board.** ADR 0003 sets the device budgets (core 0.5 A, handset 0.3 A,
eFinder 1.0 A, GoTo logic 0.2 A). This table shows where those currents flow on the board.

| Load | Rail | Board limit | Normal worst case |
| --- | --- | --- | --- |
| Pico 2 W + radio | `+5V_CORE` | none | ~150 mA in TX bursts [ASSUMPTION: E01 measures it] |
| Encoders (2 × 85 mA max, owner) | `+5V_CORE` | TPS2553, 272–347 mA | 170 mA |
| USB bridge (RP2040, flash, CH334P) | `+5V_CORE` via `+3V3_BRG` | LDO | ~50 mA running [ASSUMPTION: RP2040 ~25 mA, hub ~20 mA at full speed]; near zero held in reset |
| I2C device | `+3V3` | TPS2553, 100–137 mA at 3.3 V | ~100 mA at 5 V |
| Keep-alive pulse | `VBUS_USB` | resistors: 100 / 200 mA | 200 mA, USB input only |
| Port A, B, C | `+5V_RAIL` | TPS2553, 1.20–1.375 A each | handset ~0.3 A, eFinder ~1 A |
| **Core block (N6)** | | | ≤ 200 mA average with the bridge in reset (Phase 1); ~675 mA peak |
| **Core + handset + eFinder** | | | ~1.8 A: needs a 3 A source or the barrel |
| **All three ports at their limit (fault)** | | | ~4.8 A asked for the retry time only; the buck's limit (above 3 A) caps it and the core rides through on its hold-up |

On a laptop's USB 2.0 port (500 mA) the core's peak can pass the limit when a keep-alive pulse
lines up with a WiFi burst. Firmware can skip keep-alive pulses when CC reads default USB power,
since a laptop doesn't switch off. That's a firmware note for F15, not a board change.

On the 3.3 V rail, the carrier's own loads reach about 140 mA (I2C at its limit, LEDs, buffers,
pull-ups). That's about half of the 300 mA guidance, before the RP2350 and radio's own draw,
which the datasheet doesn't separate.

**Heat and dew.** The box runs warm from its own losses: the core (~0.5–1 W), keep-alive pulses
and the buck (~10 % of what it delivers). A small ABS box in still air rises roughly 20–40 °C per
watt [ASSUMPTION: estimate; N8 bench check measures it], so the inside should stay above the dew
point. Parts are chosen to avoid hot spots (AO4407A over AO3401A, keep-alive resistors on
copper away from the module), since N8 also asks for +40 °C ambient and the Pico is rated to
70 °C. A firmware "dew mode" that uses the keep-alive resistors as a heater is a Phase 2 idea;
the board needs nothing for it.

**KiCad sheet split.** The root sheet `trunnion.kicad_sch` holds only the sheet symbols, the
title block and the board notes.

| Sheet | Contents | ADR 0002 pins |
| --- | --- | --- |
| `pico.kicad_sch` | U1 Pico 2 W, decoupling, BOOTSEL button SW2, RUN and VSYS test pads | all GP pins, as hierarchical labels |
| `power_input.kicad_sch` | J1 USB-C, its TVS and ESD, CC read network, keep-alive load; J3 barrel, AO4407A, gate zener, SMBJ18A | GP22, GP26, GP27, TP1–TP3 |
| `power_rails.kicad_sch` | TPS54302 buck and inductor, TPS2121 mux, LM66100, hold-up capacitor, rail test pads | none |
| `encoders.kicad_sch` | RJ-45 J2, encoder 5 V switch U4, pull-ups, ESD, RC, two 74LVC2G17 | GP18–GP21 |
| `accessory_port.kicad_sch` | Port A (TTL serial): USB-C, TPS2553, ESD, series resistors, CC pull-up, EN pull-down, FAULT pull-up, fault diode | GP0–GP4 |
| `usb_port.kicad_sch` | One USB host port: USB-C, TPS2553, ESD on D+/D−/CC, CC pull-up to `+3V3_BRG`, EN pull-down, FAULT pull-up, fault diode. Used twice (B, C) | per instance, below |
| `usb_bridge.kicad_sch` | RP2040, QSPI flash, two 12 MHz crystals, bridge LDO, CH334P hub, SWD and BOOTSEL test pads, RUN pull-down | GP5–GP9, GP11 |
| `panel_io.kicad_sch` | Status LED, fault LED and diode-OR, WiFi reset button SW1, I2C headers and their TPS2553, test-pad block | GP12, GP13, GP15, GP16 |

Both `usb_port` instances are fitted, so one sheet file serves them with no per-instance DNP.
Port B's enable is on GP10 and link RTS on GP11 (ADR 0008).

## Parts by block

"Ext" and "Basic" are JLCPCB library types. LCSC numbers and stock come from a 2026-12-06
snapshot of jlcpcb.com/parts and lcsc.com. Recheck them when ordering. "Unverified" means the
type or stock wasn't shown. **Who fits it:** "JLC" means JLCPCB places it; "builder" means the
builder solders it by hand (ADR 0007).

| Block | Choice | Runner-up | Why | JLCPCB / LCSC | Fits |
| --- | --- | --- | --- | --- | --- |
| Module | Raspberry Pi Pico 2 W, castellated | Same module on two 1×20 sockets | Owner. Pads plus plated holes reach TP1–TP3 and TP6. Nothing to work loose in the cold | Bought separately (C42394205 exists, Ext) | builder |
| USB-C receptacles (J1 and ports) | HRO TYPE-C-31-M-12, 16-pin USB 2.0 | GCT USB4105-GF-A | Stocked in depth. Stock KiCad footprint. One part for all four | C165948, Ext, ~125k. USB4105: C3020560, 0 stock | JLC |
| Bridge MCU | Raspberry Pi RP2040, LQFN-56 (ADR 0008) | none (a hub-free design with PIO-USB on the same chip is the last resort) | TinyUSB host for CDC-ACM, FTDI, CP210x, CH34x and PL2303; same vendor and tools as the RP2350 | C2040, Ext | JLC |
| Bridge flash | 2 MB QSPI NOR, W25Q16JV class [ASSUMPTION: part and LCSC number picked at the schematic] | any RP2040-qualified QSPI flash | Holds the bridge image; RP2040 has no internal flash | unverified | JLC |
| USB hub | WCH CH334P, QFN-16 3×3, 4-port USB 2.0, MTT (ADR 0008) | WCH CH334R (C4154405, Ext, ~27.5k) | Full-speed upstream supported; internal LDO, pull-ups and 6 kV ESD; 3.3 V supply | C5373042, Ext, ~44k, $0.40 | JLC |
| 12 MHz crystals (×2: RP2040, hub) | 12 MHz, 3225 SMD [ASSUMPTION: one part for both; load capacitance chosen at the schematic, the hub has ~16 pF built in] | — | One part type serves both chips | unverified | JLC |
| Bridge LDO | 3.3 V, ≥ 150 mA, SOT-23-5 [ASSUMPTION: AP2112K-3.3 class] | any 3.3 V LDO with 5.5 V input | Keeps the bridge off the Pico's 3.3 V rail | unverified | JLC |
| USB input TVS | SMF5.0A, SOD-123F | SMBJ5.0A | Clamps hot-plug and ESD on `VBUS_USB` | C3035812 or C284108, Ext | JLC |
| Barrel jack J3 | XKB DC-005-5A-2.0, through-hole, 5 A / 24 V | Würth 694106106102 | Owner: standard non-locking jack. 2.0 mm pin takes 5.5 × 2.1 mm plugs | C381116, Ext, ~5k | builder |
| Reverse-polarity FET | AOS AO4407A, SOP-8, −30 V, ~9.5 mΩ, VGS ±25 V | AO3401A (Basic, but ~0.3 W hot spot at 7 V in) | Owner: low loss, no hot spot. ~60 mW at worst case (7 V in, 3 A out) | C16072, Ext, ~5.8k, ~$0.08 | JLC |
| FET gate clamp | 15 V zener + 100 kΩ gate resistor | none | Some second-source AO4407A parts rate the gate at ±20 V, and a spike the TVS clamps at up to 29 V would exceed either rating | [ASSUMPTION: Basic BZT52C15 class] | JLC |
| Barrel TVS | SMBJ18A, SMB | SMAJ18A | 18 V standoff above the 16 V maximum; clamps at ~29 V, under the FET's and the buck's 30 V and 28 V ratings | C353379, Ext, ~40k | JLC |
| Buck | TI TPS54302DDCR, 4.5–28 V, 3 A, 400 kHz, TSOT-23-6 | Diodes AP62300 (18 V max, no margin) | Owner. 28 V rating gives margin over 16 V plus spikes | C311983, Ext, ~$0.11–0.24 | JLC |
| Buck inductor | Shielded, 6.8–10 µH, Isat ≥ 4.5 A [ASSUMPTION: value from the TPS54302 datasheet's design steps] | Chilisin SLF1045T series | Ripple at 400 kHz and 16 V in needs more than 4.7 µH; Isat must cover 3 A plus ripple | SLF1045T-4R7M-N C329810 shows the family; pick the 6.8 or 10 µH part | JLC |
| 5 V mux | TI TPS2121RUXR, 4.5 A, 56 mΩ, priority, soft-start | Schottky on the buck + P-FET ideal diode on USB | Owner. No drop on either path; barrel priority; soft-start limits hold-up inrush | C485916, Ext, ~2.3k, ~$0.60–1.00 | JLC |
| Core ideal diode | TI LM66100DCKR, 1.5 A, 79 mΩ, SC-70-6 | TPS2116 | Named in ADR 0003. Core load is well under 1.5 A | C2869734, type unverified, ~$0.10–0.21 | JLC |
| Hold-up capacitor | ~2 mF total, polymer, ≥ 10 V [ASSUMPTION: sized at layout from the measured dip, ADR 0003] | Aluminium electrolytic | Polymer keeps its ESR and capacitance at −10 °C (N8) | unverified | JLC |
| ESD arrays (input data/CC, each port, encoders) | SRV05-4, SOT-23-6 | ST USBLC6-2SC6 | One part per 4-signal group. On ports B and C it guards D+, D− and CC | C384887, Ext. Confirm ≤ 5 pF (USB full speed) | JLC |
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
| Passives | 0402/0603 resistors and MLCCs; 1 % on every ILIM and feedback resistor | — | Basic parts | Basic | JLC |

### Values that fall out of the datasheets

TPS2553 limits use the datasheet equations, I_OS,min = 25230 / R^1.016 and
I_OS,max = 22980 / R^0.94 (mA, R in kΩ).

| Output | R_ILIM (1 %, E96) | Limit, min–max |
| --- | --- | --- |
| Ports A/B/C | 20.0 kΩ | 1.20–1.375 A (datasheet table) |
| Encoder 5 V | 86.6 kΩ | ≈ 272–347 mA |
| I2C 3.3 V | 232 kΩ (top of range) | ≈ 100–137 mA |

These are computed from the TPS54302 and TPS2121 datasheets while drawing the schematic, then
noted on the sheet:

- the buck feedback divider for 5.15 V, the inductor, and the input and output capacitors;
- the TPS2121 priority threshold (PR1 divider on IN1, so the buck wins above about 4.6 V), its
  current limit (above 3 A), and its soft-start capacitor (inrush into ~2 mF under about 1 A).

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
| 40 VBUS | `VBUS_USB` | Review (open question 12). VBUS sense only; the module's own Schottky D1 feeds VSYS from it as a backup path |
| 39 VSYS | `+5V_CORE` | Main supply, from the LM66100 and hold-up capacitor (ADR 0003) |
| 37 3V3_EN | NC | Module pulls it up |
| 36 3V3 | `+3V3` | Keep the load under 300 mA |
| 35 ADC_VREF | NC | |
| 33 AGND | `GND` | |
| 30 RUN | `RUN` | Test pad for bench-harness reset. Internal ~50 kΩ pull-up |
| 3, 8, 13, 18, 23, 28, 38 | `GND` | |
| TP1 pad | `GND` | USB ground. Plated hole |
| TP2 pad | `USB_DM` | → J1 A7/B7. Plated hole |
| TP3 pad | `USB_DP` | → J1 A6/B6. Plated hole |
| TP6 pad | `BOOTSEL` | → 1 kΩ → SW2 → GND. Plated hole [ASSUMPTION: 1 kΩ series; check against the Pico 2 W schematic] |
| TP4, TP5 | no pad, copper voided | Datasheet: TP4 "do not use", TP5 "not recommended" |

**`power_input.kicad_sch`: USB input, barrel input and keep-alive**

| Part | Pin | Net | Notes |
| --- | --- | --- | --- |
| J1 USB-C | A4/A9/B4/B9 VBUS | `VBUS_USB` | SMF5.0A to GND; 10 µF + 100 nF (USB inrush rule: ≤ 10 µF before the mux) |
| J1 | A6/B6 D+ | `USB_DP` | 90 Ω differential pair to TP3 |
| J1 | A7/B7 D− | `USB_DM` | to TP2 (the 27 Ω series resistors are on the module) |
| J1 | A5 CC1 | `CC1_IN` | 5.1 kΩ to GND (Rd); 1 kΩ to `CC1_ADC`; 10 nF from `CC1_ADC` to GND |
| J1 | B5 CC2 | `CC2_IN` | same, to `CC2_ADC` |
| — | `CC1_ADC` / `CC2_ADC` | **GP26 / GP27** (pins 31/32) | ADC0/ADC1. Barrel only reads 0 V on both, which F19 treats as 3 A |
| U2 SRV05-4 | I/O ×4, VDD | `USB_DP`, `USB_DM`, `CC1_IN`, `CC2_IN`; rail `VBUS_USB` | at J1 |
| R_KA1 50 Ω 2512 | 1–2 | `VBUS_USB` → `KA_D` | always in circuit |
| R_KA2 50 Ω 2512 | 1–2 | `VBUS_USB` → `KA_J` | |
| JP1 1×2 header | 1–2 | `KA_J` – `KA_D` | Shunt on: 200 mA. Off: 100 mA |
| Q1 AO3400A | D / S / G | `KA_D` / `GND` / `KA_G` | |
| — | `KA_EN` | **GP22** (pin 29) | 100 Ω `KA_EN`→`KA_G`; 4.7 kΩ `KA_EN`→GND (E9: ≤ 8.2 kΩ, off at boot) |
| J3 barrel | centre / sleeve | `VIN_JACK` / `GND` | Centre positive |
| Q2 AO4407A | D / S / G | `VIN_JACK` / `VIN_BARREL` / `Q2_G` | Body diode conducts first, then the gate turns it fully on. Reversed input leaves it off |
| R_G2 100 kΩ | | `Q2_G` → `GND` | |
| D_Z2 15 V zener | | cathode `VIN_BARREL`, anode `Q2_G` | Holds VGS ≤ 15 V |
| D_TVS2 SMBJ18A | | `VIN_BARREL` → `GND` | |

**`power_rails.kicad_sch`**

| Part | Pin | Net | Notes |
| --- | --- | --- | --- |
| U3 TPS54302 | VIN / EN / SW / BOOT / FB | `VIN_BARREL` / pulled up from VIN / `BUCK_SW` / 100 nF to SW / divider | Input ceramics on `VIN_BARREL` |
| L1 | | `BUCK_SW` → `+5V_BUCK` | |
| — | `+5V_BUCK` | output ceramics; feedback divider for 5.15 V | Test pad |
| U9 TPS2121 | IN1 / IN2 / OUT | `+5V_BUCK` / `VBUS_USB` / `+5V_RAIL` | PR1 divider from IN1 gives it priority; ILM sets > 3 A; SS sets the soft-start |
| U9 | ST (status, open drain) | `MUX_ST`: 10 kΩ to `+3V3`, test pad | No spare GPIO. Firmware uses the CC reading; the pad lets the bench harness see which input the mux picked |
| — | `+5V_RAIL` | 22 µF + 100 nF; test pad | Feeds the three port switches |
| U10 LM66100 | VIN / VOUT / CE | `+5V_RAIL` / `+5V_CORE` / GND (always on) | |
| C_HOLD | | `+5V_CORE` → `GND`, ~2 mF | Test pad on `+5V_CORE` |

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
| U11 | RUN | `BRG_RUN` ← **GP7** (pin 10) | 4.7 kΩ to GND (E9): the bridge stays in reset until firmware drives GP7 high |
| U11 | GPIO6 / GPIO7 | `PB_CC` / `PC_CC` | Attach detect, read as digital (5.1 kΩ Rd reads under 0.4 V) |
| U11 | USB_DP / USB_DM | 27 Ω each → `HUB_UDP` / `HUB_UDM` | 90 Ω pair to the hub's upstream port |
| U11 | QSPI_SS | `BRG_QSPI_SS`; 1 kΩ to a BOOTSEL test pad | Bench recovery: ground the pad at power-up for the RP2040 UF2 drive |
| U11 | XIN / XOUT | 12 MHz crystal Y1 | Load capacitors and 1 kΩ XOUT resistor per the RP2040 hardware design guide |
| U11 | IOVDD, USB_VDD, ADC_AVDD, VREG_VIN | `+3V3_BRG` | 100 nF per pin |
| U11 | VREG_VOUT, DVDD | `BRG_1V1` | Internal 1.1 V regulator; 1 µF + 100 nF per the design guide |
| U12 flash | CS / CLK / IO0–3 | QSPI bus to U11 | 2 MB, `+3V3_BRG` |
| U13 CH334P | DPU / DMU (pins 12/11) | `HUB_UDP` / `HUB_UDM` | |
| U13 | DP1/DM1, DP2/DM2 | `PB_DP`/`PB_DM`, `PC_DP`/`PC_DM` | 90 Ω pairs to the B and C sockets |
| U13 | DP3/DM3, DP4/DM4 | NC | Unused ports |
| U13 | XI / XO (pins 2/1) | 12 MHz crystal Y2 | ~16 pF built in on each pin; no external capacitors |
| U13 | V5, VDD33 | `+3V3_BRG` | Tied, as WCH advises; 1 µF on V5, 100 nF + 10 µF on VDD33 |
| U13 | RESET#/CDP, LED | NC | Datasheet: leave RESET# floating when not used |
| U13 | exposed pad | `GND` | |
| U14 LDO | IN / OUT / EN | `+5V_CORE` / `+3V3_BRG` / IN | 1 µF in, 1 µF + 10 µF out |

Check the CH334P pin numbers against datasheet figure 1-1 when drawing the symbol.

**`panel_io.kicad_sch`**

| Function | Net | GPIO | Circuit |
| --- | --- | --- | --- |
| Status LED (F9) | `LED_STATUS` | **GP16** (pin 21) | GP16 → 1 kΩ → red LED → GND. About 1.3 mA at full on; PWM dims it |
| WiFi reset (F18) | `BTN_WIFI` | **GP15** (pin 20) | SW1 to GND; 10 kΩ to `+3V3`. Active low |
| I2C SDA / SCL | `I2C_SDA` / `I2C_SCL` | **GP12 / GP13** (pins 16/17) | To both headers. 4.7 kΩ pull-ups to `+3V3_I2C`, DNP |
| I2C power | `+3V3_I2C` | — | U8 TPS2553: IN `+3V3`, EN tied to `+3V3`, ILIM 232 kΩ, FAULT `FLT_I2C` |
| Qwiic J4 | 1 GND, 2 `+3V3_I2C`, 3 SDA, 4 SCL | | Qwiic pin order |
| 2.54 mm J5 | 1 GND, 2 `+3V3_I2C`, 3 SDA, 4 SCL | | Same order as Qwiic |
| Fault LED | `FLT_ANY` | none | `+3V3` → 4.7 kΩ → red LED → `FLT_ANY`. One BAT54 anode on `FLT_ANY` per flag, cathode to `PA_FLT`, `PB_FLT`, `PC_FLT`, `FLT_ENC`, `FLT_I2C`. Any flag low lights it |

**Test pads** (1.0 mm, bottom side; names in silkscreen):

- rails: `VBUS_USB`, `VIN_BARREL`, `+5V_BUCK`, `+5V_RAIL`, `+5V_CORE`, `+3V3`, `GND` ×2,
  `+5V_ENC`, `+5V_PA`, `+5V_PB`, `+5V_PC`, `+3V3_I2C`;
- signals: `RUN`, `AZ_A`, `AZ_B`, `ALT_A`, `ALT_B` (buffered), `PA_TX`, `PA_RX`, `BRG_TX`,
  `BRG_RX`, `BRG_RUN`, `BRG_RTS`, `BRG_SWCLK`, `BRG_SWDIO`, `FLT_ANY`, `KA_D`, `MUX_ST`;
- the RP2040 BOOTSEL pad, and `+3V3_BRG` with the rails.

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
3. **Single-sided SMT** (ADR 0007): every JLCPCB-placed part on the top side, so one assembly
   pass covers the board. The bottom holds only test pads and the back of through-hole parts.
4. **USB at the module's USB end** (ADR 0002 rule 2):
   - J1 sits at the module's USB end.
   - `USB_DP` and `USB_DM` run as a short 90 Ω differential pair over solid ground, with TP1
     stitched to the plane. The plated holes in TP2/TP3 add a short stub, which is fine at
     12 Mbit/s.
   - The enclosure covers the module's micro-USB.
5. **Power input at the USB end, next to J1:**
   - J3, Q2, the TVS, the buck and the mux group together on the power edge.
   - Buck: follow the TPS54302 layout guide. Tight input-capacitor loop, short `BUCK_SW` node,
     feedback away from the inductor. Keep the switch node away from the antenna and the encoder
     inputs.
   - `+5V_RAIL` and `VIN_BARREL` carry up to about 3 A: use pours, not traces.
   - The hold-up capacitor sits next to Pico VSYS (pin 39).
6. **Accessory ports on the left edge** (module pins 1–20):
   - Port A next to GP0–GP4. The bridge next to GP5–GP9, with ports B and C beside it.
   - USB pairs (RP2040 to hub, hub to each socket) run as short 90 Ω differential pairs over
     solid ground; keep the hub between the RP2040 and the sockets. Crystals next to their
     chips, away from the antenna end.
   - Each load switch sits next to its receptacle, with the ILIM resistor within a few mm of the
     pin (datasheet).
   - ESD parts sit right at the receptacle pins.
7. **Crossover (port A only):** tie both receptacle rows (A6+B6, A7+B7) on every port.
   Silkscreen "TX→D+ / RX←D−" beside port A, for whoever writes the handset link spec.
8. **Encoders on the right edge:** the RJ-45 sits near GP18–21 but outside the antenna end. The
   220 Ω resistors and ESD at the jack; the RC network and buffer next to the module.
9. **Heat:**
   - The keep-alive 2512 resistors go near J1 with copper for heat, away from the module and the
     buffers. JP1 must be reachable with the lid off.
   - Give Q2 and the TPS2121 the copper their datasheets ask for. No part should run hot.
10. **Panel side:** the two buttons and the two LEDs share one edge that faces the enclosure's
    panel, not inside the keep-out. Space the WiFi reset and BOOTSEL holes visibly apart and
    label them.
11. **Ports B and C:** USB host ports, fitted. One enclosure with three port openings labelled
    A "HANDSET", B "USB", C "USB" (ADR 0002 rule 7, ADR 0008).
12. **Silkscreen (CERN-OHL-S §4):**
    - the source location `https://github.com/synfinatic/trunnion`,
    - "CERN-OHL-S-2.0",
    - the board revision,
    - port labels A "HANDSET", B "USB", C "USB",
    - SWD and BOOTSEL pad names for the bridge,
    - the RJ-45 pin map,
    - "7–16 V, centre +" at J3,
    - JP1 "KA 100/200 mA".

    The enclosure also shows the source location.

## KiCad library plan

- **KiCad version:** pin **KiCad 9.0 or later**. The Pico footprints and symbols first appear in
  9.0.0. Record the version in `hardware/README.md` when the project is created.
- **Stock libraries first.** KiCad's own symbols, footprints and 3D models are CC-BY-SA 4.0 with
  a design exception, which CLAUDE.md allows for CERN-OHL-S work. Planned stock items:
  - Module symbol: `MCU_Module:RaspberryPi_Pico_W_Extensive` (check that it exposes the TP pins;
    otherwise draw a project symbol). There is no symbol named Pico 2 W; the 40-pin pinout is the
    same.
  - USB-C: `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12`
  - Barrel: `Connector_BarrelJack:BarrelJack_Horizontal`. Check its pads against the XKB
    DC-005-5A-2.0 drawing.
  - Qwiic: `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`. Header:
    `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical`
  - Buttons: `Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A`
  - Packages: `Package_TO_SOT_SMD:SOT-23-6` (TPS2553, TPS54302, SRV05-4), `SOT-23` (AO3400A),
    `SOT-363_SC-70-6` (74LVC2G17GW, LM66100), `SOT-323_SC-70` (BAT54AW),
    `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` (AO4407A). TPS2121's VQFN-HR-12 has no known stock
    footprint: draw it from the TI drawing.
  - RP2040: `MCU_RaspberryPi:RP2040` and `Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm`.
    CH334P: no stock symbol is known; draw it in the project library from the WCH datasheet,
    with the stock `Package_DFN_QFN:QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm` footprint if its pad
    matches [ASSUMPTION: check the exposed pad size].
  - Test points: `TestPoint:TestPoint_Pad_D1.0mm`
  - RJ-45: no stock footprint is known to match the LCSC jacks. Pick a jack that matches a stock
    `Connector_RJ:RJ45_*` footprint, or draw our own.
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
FY6600 signal generator, Rigol DS1104Z, USB power meter, bench supply, electronic load.

| Check | Requirement | Method | Pass |
| --- | --- | --- | --- |
| Count integrity through the buffer and RC with the real harness | N1, INV-2 | 1,000 rotations per axis from the encoder simulator through the RJ-45 and the StarMaster cable | 0 lost counts |
| Edge rate through the input filter | N2 | FY6600 quadrature sweep into J2, push-pull 5 V | Counts exact at ≥ 1 MHz per channel |
| Stray RS-232 cable in the encoder jack | ADR 0002 rule 9 | Plug a 6P4C cable from a MAX3232-class driver into J2 for 10 min | No damage; counts work after unplugging; the encoder 5 V rail stays below 5.5 V |
| Encoder 5 V short | N10, ADR 0005 | Short `+5V_ENC` while counting | No reset; fault LED within ~11 ms; counts resume |
| I2C 3.3 V short | N10, ADR 0005 | Short `+3V3_I2C` | No reset (scope `+3V3`); fault LED on |
| Port short and fault flag | F12, E03 | Enable a port, load it at 1.5 A, then short it | Px_FLT low; fault LED on; other port and core unaffected |
| Port A bring-up | F12, E03 | Harness enables port A, checks CC attach (5.1 kΩ Rd plug), loops TX→RX | Passes |
| Ports B and C bring-up | F12, E03, ADR 0008 | Minimal bridge image; a USB serial adapter (FTDI, CP210x, PL2303, CH340) with TX looped to RX on each port; the harness sends bytes over the link | Attach reported, bytes come back on B and C, with both adapters in at once |
| Bridge flashing and reset | F17, ADR 0008 | RP2350 flashes the bridge image over SWD from its UF2, then toggles RUN | Bridge runs the new image; it stays in reset from power-up until released |
| eFinder on a USB port | F12, D7 | eFinder Lite mk2 on port B; check its gadget class and its `:P#` probe | It enumerates through the bridge as CDC-ACM; the probe reaches the RP2350 |
| Laptop on a USB port | ADR 0008 | Plug a laptop into port B | No damage, no back-feed into `+5V_RAIL`; firmware cuts the port's power when nothing enumerates |
| Handset in a USB port | F12, D4, ADR 0008 | Plug a handset (or a TTL dummy with 330 Ω series resistors and a 5.1 kΩ Rd) into port B; scope D− and the dummy's TX current during the hub's resets | Current under ~10 mA; nothing enumerates; firmware cuts the port's power within a few seconds and shows the wrong-port pattern |
| USB device in port A | F12, ADR 0008 | Plug the eFinder or a USB serial adapter into port A. Before starting UART0, firmware reads GP0 with a weak pull-down | GP0 reads high (the device's 1.5 kΩ D+ pull-up); firmware reports a USB device on port A and shows the wrong-port pattern. A handset on port A reads low |
| Back-feed into a disabled port | ADR 0002, ADR 0005 | Powered hub into a disabled port | No current into `+5V_RAIL`. Record whether FAULT asserts while EN is low |
| Port enables low from power-up | N5, E9 | Scope GP3/GP10/GP17, `BRG_RUN` and each `+5V_Px` from plug-in | No port 5 V and no bridge activity until firmware enables them |
| Core ride-through | N10, ADR 0003 | Step a port from 0 to 1 A and short it, from USB and from 12 V; scope `+5V_RAIL` and `+5V_CORE` | No reset, no lost counts. Size C_HOLD from the measured dip |
| Port voltage under load | N7, ADR 0003 | 12 V in, 2 A total across the ports | Every port ≥ 4.75 V |
| Same from USB | ADR 0003 | 3 A USB-C source, 2 A load | Record port voltages; encoders ≥ 4.5 V |
| Source changeover | ADR 0003 | Plug and unplug the barrel with USB present, under load; watch `MUX_ST` | No reset; rail stays above Pico VSYS minimum; `MUX_ST` follows the barrel |
| Hot-plug inrush | ADR 0003, USB | Scope `VBUS_USB` current on plug-in from a power bank | Bank doesn't trip; inrush within TPS2121 soft-start setting |
| Reverse polarity | N7 | Reversed 12 V at J3 | No current, no damage |
| Buck and FET temperature | N8 | 7 V and 16 V in, 3 A out, 30 min, thermocouple | No part above ~70 °C at 25 °C ambient |
| Keep-alive currents | F15, N6 | USB meter, shunt off and on | 100 mA ±10 % and 200 mA ±10 % peaks |
| Core draw | N6, OKR-5 | USB meter, AP up, encoders on, keep-alive running, no accessories, bridge in reset; then again with the bridge running | ≤ 200 mA average with the bridge in reset; record the bridge's draw |
| Input CC read | F19 | Sources advertising default, 1.5 A and 3 A; barrel only | GP26/GP27 readings land in the right bands; 0 V on barrel only |
| USB through the TP pads | F10, F17 | Console and UF2 flashing through J1 only | Works with the enclosure closed |
| TP pad solder fill | ADR 0004 | Iron-solder five boards from the back; X-ray or cut one | USB enumerates on all five; holes filled |
| BOOTSEL button | F17 | Hold SW2 and plug in | Enumerates as a UF2 drive |
| WiFi reset button | F18 | Hold SW1 for the E02 hold time | WiFi settings reset; a phone joins the AP |
| Fault LED brightness | F9 | Dark room | Visible but not glaring. Tune the 4.7 kΩ |
| Cold, dew and warm-box rise | N8 | Freezer at −10 °C, then condensation; log inside vs outside temperature | All checks pass; inside stays above the dew point |
| BOM cost | N9 | JLCPCB quote at 5 and 20 boards, plus Pico and builder-fit parts | Under the $30 estimate |

## Open questions

| # | Question | Owner | Needed by |
| --- | --- | --- | --- |
| 1 | Does the StarMaster harness's rocker-box RJ-45 carry only the eight Nexus encoder pins, or also the serial lines the Astro Devices cable splits out? | Owner, at the scope | Before routing J2 |
| 2 | PRD updates: the hardware table rows for Encoder connectors (RJ-45, Nexus), Input protection (74LVC2G17 buffer), Indicator (fault LED) and Controls (BOOTSEL button); the build model (ADR 0007) | John (PM) / owner | Before E03 |
| 3 | Hardware interaction spec inventory: add the fault LED and the BOOTSEL button | Sally (UX) / owner | Before E03 |
| 4 | Hold-up capacitor part and size, from the measured dip (ADR 0003) | Schematic author, after the bench | Before layout |
| 5 | Resolved (PRD v0.7): port C is fitted, so no part differs between sheet instances | — | — |
| 6 | Check the TP6 series resistor and the TP pad positions against the Pico 2 W schematic and Fig. 5; pick the plated-hole size | Schematic author | Before layout |
| 7 | Board size and mounting holes come from the enclosure, which isn't designed yet | Owner | Before layout |
| 8 | Open-collector encoders with 10 kΩ pull-ups on 1–2 m of cable limit edges to about 100 kHz. Confirm the StarMaster encoders are push-pull | Owner | Before N1/N2 bench |
| 9 | Firmware note for F15: skip keep-alive pulses when CC reads default USB power (a laptop doesn't switch off) | Firmware | With the F15 driver |
| 10 | Phase 2 hooks, not built: a "dew mode" that uses the keep-alive resistors as a heater; conformal coating for dew | Owner | Phase 2 |
| 11 | Review the buck inductor value (6.8–10 µH assumed, not 4.7 µH) against the TPS54302 datasheet design steps: ripple at 16 V in, Isat ≥ 3 A plus ripple | Schematic author | Before layout |
| 12 | Review Pico pin 40 (VBUS) on `VBUS_USB`: it gives USB sense but adds a second path into VSYS through the module's D1, beside the mux path. Confirm the mux path carries the load | Schematic author, bench | Before layout |
| 13 | **Settled (ADR 0008):** port B's enable moved to GP10 and GP11 carries UART1 RTS to the RP2040's CTS. Left open: DMA reception on the RP2350 as a future option for a faster link | Owner, with the link protocol design | Before the schematic |
| 14 | Bridge flash, crystal and LDO part numbers and JLCPCB stock; RP2040 stock and price | Schematic author | Before the schematic |
| 15 | The bridge draws ~50 mA when running, against N6's 200 mA core average. When B or C is in use, can the RP2040 sleep (dormant, woken by a CC edge) while nothing is attached? | Firmware, bench | With the bridge firmware |
| 16 | CH334P pins 13–16 and the exposed pad size, from datasheet figure 1-1 and the package drawing | Schematic author | Before the schematic |
| 17 | Wrong-port indication with no phone: the fault LED is driven by hardware only, so the status LED (GP16) needs a distinct pattern for "wrong port". Which pattern, and does it name the port? | Sally (UX) / owner | With the firmware |
