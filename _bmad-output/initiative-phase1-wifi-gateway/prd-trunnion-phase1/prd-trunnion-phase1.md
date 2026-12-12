---
title: "Trunnion Phase 1: WiFi encoder gateway"
template: prd
label: "Initiative PRD"
version: 1.10.0
status: final
created: "2026-12-04"
updated: "2026-12-11"
sources:
  - docs/PRD.md
  - CLAUDE.md
  - docs/adr/0001-firmware-stack-tinygo.md
  - _bmad-output/initiative-phase1-wifi-gateway/ux-hardware-interface/ux-hardware-interface.md
  - docs/adr/0002-pinout-pico2w-carrier.md
  - docs/adr/0011-pi-bay-and-ttl-goto-port.md
---

# Trunnion Phase 1: WiFi encoder gateway

## Table of Contents

- [Problem and users](#problem-and-users) — who has the problem, reference user and scope
- [OKRs](#okrs) — how the Phase 1 delivery is graded
- [Scope and non-goals](#scope-and-non-goals) — in now, later, never
- [Invariants](#invariants) — rules every epic inherits
- [Shared nouns and seams](#shared-nouns-and-seams) — position snapshot, settings, carrier board seam
- [Journeys](#journeys) — connect SkySafari, update in the field
- [Capabilities Matrix](#capabilities-matrix) — CAP to epic to OKR
- [Epic map](#epic-map) — E01 walking skeleton onward
- [Deferred decisions and risks](#deferred-decisions-and-risks) — open questions, risks

## Problem and users

Readers: the owner as builder, and coding agents working under [CLAUDE.md](../../../CLAUDE.md). This
document reshapes the full-product [PRD](../../../docs/PRD.md) into the Phase 1 initiative. The
source PRD keeps the requirement ids (F1–F18, A1–A7, N1–N10, D1–D11) and the later-phase roadmap.

**Problem.** Commercial digital setting circle (DSC) gateways cost far more than their parts.
Earlier DIY builds (Arduino, ESP8266) worked but had flaws.

**What this is.** Trunnion Phase 1 is a Nexus-II-class WiFi encoder gateway on a Raspberry Pi Pico 2
W. The gateway reads two quadrature encoders and serves counts to SkySafari over BBox/Tangent. Phase
1 is a new product: only a project scaffold exists.

**Who it serves.** A visual observer with a push-to Dobsonian that already has encoders. Reference
scope: StarMaster 12.5" ELT, two 10K encoders, moderate-to-high light pollution, often near the
zenith. The observer's job: power on, join WiFi, connect SkySafari, push to targets, with no laptop
at the field.

**Non-users.** Owners of GoTo, motorized or equatorial mounts.

**Later users, same box.** Observers who want to work with no phone at all add an optional handset
in Phase 2, and the eFinder (Phase 3) is a Pi Zero 2 W in the box's Pi bay. The Phase 1 board
already has the ports and the bay (ADR 0002, ADR 0011), so Phase 1 buyers never need a new board.

## OKRs

Judge: the owner, at the eyepiece of the reference scope.

The owner set or accepted every band.

**Objective 1 — At the eyepiece, Trunnion is as good as a commercial gateway.**

| ID | Measure | Today | Passable | Good | Excellent | How measured, when | Epics |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | **Pointing parity:** targets out of 10 that land in a 1° field after a two-star SkySafari alignment | — | 8/10 | 10/10 | 10/10 in a 0.5° field | Field session, side by side with a known-good gateway | E01, E02 |
| OKR-2 | **Boot to ready:** power on to access point, DHCP and TCP listener all available (the manual WiFi join and SkySafari connect are outside the device's control) | — | < 15 s | < 5 s | < 2 s | Device timestamp log plus a host script that polls DHCP and the TCP port, bench | E01, E03 |
| OKR-3 | **Session stability:** SkySafari session with no drop or manual reconnect | — | 6 h | 10 h | 24 h | Field session log | E02, E03 |
| OKR-4 | **Responsiveness:** `Q` round trip on the access point link | — | < 50 ms | < 25 ms | < 10 ms | TCP ping script on the bench | E01, E03 |
| OKR-5 | **Runtime:** hours on a 3,000 mAh USB bank, with the bank kept awake and no accessories attached (core draw only, OQ-8). Bands sized from average draw at 5 V: ≤ 200 mA ≈ 9 h [ASSUMPTION: 3.7 V cells, 85 % conversion, ≈ 1,890 mAh usable at 5 V] | — | 9 h (≤ 200 mA) | 12 h (≤ 150 mA) | 18 h (≤ 100 mA) | USB power meter, bench | E03 |

### Counter-metrics

- Flash and RAM budgets in the `Makefile` keep OKR-4 and feature growth honest.
- LED brightness at the darkest setting keeps OKR-2 and OKR-3 from costing dark adaptation.
- Power bank keep-alive load keeps OKR-5 honest: runtime counts with the keep-alive running.

## Scope and non-goals

### In now

- Encoder counting in PIO, BBox/Tangent over TCP, WiFi access point, persistent settings, status
  LED, WiFi reset button (F18; no power switch).
- BBox and a debug console over USB serial (both in E01).
- Phone web UI for status, settings and profile selection (P1 in the source PRD).
- Firmware updates over USB only (F17).
- Firmware hooks for later phases: the accessory port interface and pins in the hardware facts,
  versioned settings schema, and the settings-change and low-battery shutdown notices (F20), which
  handsets can later subscribe to.
  Full port drivers come with the first accessory (Phase 1.5).
- Accessory port bring-up test (owner, E03): proves the carrier board's ports work before any
  accessory exists.
- Carrier board hardware for every phase, per ADR 0002 and ADR 0011: two USB-C accessory ports,
  both TTL serial (F12; port A "HANDSET", port B "GOTO"), the Pi bay for the eFinder, the POWER
  port's PD trigger, I2C header. Pull-downs keep every port and the bay off until the firmware
  turns them on.
- A fixed flash layout: firmware image, a reserved user-file region (F21, Phase 2) and the
  settings ring at the end of flash (F8).
- Compute and RAM benchmark in the E01 spike, so later phases (alignment fit, catalog filters,
  several clients) are known to fit before we build on TinyGo.

### Later

- Phase 1.5, settled by the owner: ASCOM Alpaca and an LX200 subset (F11), the multi-point alignment
  model (A1–A7), the time and site service (F13) and refraction correction (F14). Comes in when
  Phase 1 ships. SkySafari can align with no handset: each Align tap over LX200 or Alpaca adds an
  alignment point. LX200 comes first, then Alpaca (OQ-1, owner).
- Optional smart handsets (Phase 2): own MCU, versioned handset protocol, docked or on a USB-C
  cable; they carry the display, controls, audio and the GPS. On-device lookup by catalog number or
  common name, filters, imported lists, sites, horizon and cloud masks, all usable with no phone.
  Phone apps may use the handset protocol over WiFi.
- eFinder over LX200 on the Pi bay's UART: a Pi Zero 2 W, radio off, with a USB camera (Phase 3,
  ADR 0011). An external eFinder Lite mk2 connects over WiFi.
- User files (Phase 2, F21): observing lists, comets and custom objects uploaded from the web page
  into the reserved flash region; a requirements spike at Phase 2 start sets the storage design
  and library (D15).
- Carrier board and enclosure: a separate hardware track under `hardware/`. Can start now that the
  pinout is chosen (ADR 0002), after the datasheet check. Goal: no board respin for later phases.

- Station (client) mode WiFi (F6): Phase 1.5 or 2, decided when Phase 1 ships (D9). Phase 1 is
  access-point only.

### Never in Phase 1

- On-device alignment, catalogs, handsets (and their displays and buttons), plate solving: later
  phases, not Phase 1.
- Bluetooth: deferred until people ask for it. SkySafari does not use it.
- GoTo: deferred (owner). If taken up, an accessory with its own MCU and motor power on the
  third port (C); never motors on the core.
- Never at all: equatorial mounts, IMUs, GPS on the core, firmware update over WiFi (OTA: dropped by
  the owner as risky and not worth the effort; USB flashing is enough).

## Invariants

- **INV-1 — Proven on hardware:** Every epic shall pass its hardware test plan on a physical Pico 2
  W before the epic is done.
  - Each epic shall write its test plan at epic inception.
  - The plan shall state how the firmware builds, runs and behaves on the board.
  - The plan shall automate every step that the bench harness can drive.
- **INV-2 — Zero lost counts:** The firmware shall count every encoder edge on both axes at any edge
  rate up to 1 MHz per channel (N1, N2).
- **INV-3 — One position snapshot:** Every protocol server shall read axis counts only from the
  position snapshot.
  - No protocol server shall touch the counting path.
- **INV-4 — No allocation after init:** IF code on a request path allocates heap memory after init,
  THEN the firmware build shall fail review (`make allocs`).
- **INV-5 — No panic, guarded by watchdog:** Firmware paths shall return errors instead of panicking.
  - Only the healthy main loop shall feed the watchdog (N10).
- **INV-6 — Bounded resources:** Every socket shall have a read deadline.
  - Every incoming command shall have a length limit.
  - The server shall have a client limit (F4).
  - IF one client stalls, THEN the firmware shall keep serving every other client.
- **INV-7 — Power-loss-safe settings:** The settings store shall write a schema version and CRC to
  the next slot of a ring of flash slots (F8).
  - IF power fails during a write, THEN the firmware shall boot from the last valid slot (F8).
  - The firmware shall save only when the observer changes a setting, never from runtime state,
    and shall combine changes that come close together.
  - No flash sector shall reach 100,000 erases within 20 years of heavy use (N11): the Pico is
    soldered, so worn flash ends the board.

## Shared nouns and seams

| Noun | What it is | Major states | Record held by |
| --- | --- | --- | --- |
| **Position snapshot** | Both axis counts read in one safe step | — (read-only to consumers) | PIO counters, read by the position service |
| **Settings record** | Versioned, CRC-checked settings blob (F8, INV-7) | valid, corrupt, migrated | Flash, ring of slots; the highest valid sequence number is current |
| **Client session** | One connected BBox client, TCP or USB (F3, F4, F10) | connected, idle, timed out, closed | Protocol server, RAM |
| **Telescope profile** | One named scope: its axis config (counts per rev and direction per axis, F2) plus reserved space for Phase 1.5 structural alignment terms (A4). Up to 4 stored (F16); the user picks the connected scope in the web UI or USB console | stored, active | Settings record |
| **Device settings** | Settings of the box, not the scope: WiFi, TCP port, LED brightness, keep-alive, battery type with its warning and cutoff voltages, active profile | default, user-set | Settings record |
| **WiFi mode** | How the radio joins a network (F5, F6) | AP only in Phase 1; station and fallback later (F6) | Network service; choice in Device settings |
| **Device status** | What the LED and web page show (F9) | booting, AP up, client connected, fault, low-battery cutoff | Status service |
| **Settings change** | Notice that the configuration changed: the active profile or any saved device setting. Every client session drops on it (owner: one rule for every change, simple and safe); counts are kept, so SkySafari reconnects with its alignment intact. The LED, WiFi and keep-alive re-read their settings. Phase 2 may add other notice kinds | profile switched, device setting saved | Settings store (E02), RAM |
| **Hardware facts** | Pin assignments (ADR 0002), PIO programs, clocks (D8) | — | One source file per kind |
| **Accessory port** | One of the two USB-C ports (F12), both TTL serial: A "HANDSET" on UART0, B "GOTO" on a PIO UART (ADR 0011). Each has switched 5 V, CC detect and a fault flag. The Pi bay is the third accessory: UART1, switched 5 V, shutdown and running lines | empty, attached, powered, fault | Port driver, RAM. Phase 1 keeps both ports and the bay unpowered unless a later phase enables them |
| **Handset** *(Phase 2)* | Optional smart controller with its own MCU, on a port or over WiFi | — | Handset protocol (to be specified) |
| **Time and site** *(Phase 1.5)* | UTC time, latitude, longitude, elevation, with the source that set it (F13) | unknown, set | Time and site service, RAM; last site in the settings record |
| **Alignment point** *(Phase 1.5)* | One sync: encoder counts plus the true sky position | added, flagged, deleted | Alignment model, RAM; structural terms per telescope profile |

### Seams

| Outside system | What crosses | Owner of the other side |
| --- | --- | --- |
| SkySafari (iOS/Android) | BBox/Tangent over TCP | Simulation Curriculum |
| USB host (laptop) | BBox, debug console and firmware flashing over USB | Any BBox app / developer |
| Phone browser | Web UI (E02) | User's browser |
| Carrier board track | Pinout (ADR 0002), keep-alive load, power stage, accessory ports | Owner, `hardware/` |
| eFinder *(Phase 3)* | LX200 over the Pi bay's UART, ≈ 1 A at 5 V; an external eFinder over WiFi TCP 4060 | eFinder Lite mk2 project (answer its Nexus probe, or a Trunnion mode) |
| Handsets *(Phase 2)* | Handset protocol over an accessory port or WiFi | This project, or third parties |
| Bench harness | Flash/reset, simulated encoder edges, BBox queries, scope readings | This initiative, `tools/` |
| CYW43 driver and TCP/IP stack | WiFi, DHCP, sockets | `soypat/cyw43439`, `soypat/seqs` |

```mermaid
flowchart LR
    Enc[Encoders] -->|A/B edges| T[Trunnion firmware]
    T <-->|BBox over TCP| SS[SkySafari]
    T <-->|BBox + console over USB| USB[USB host]
    T <-->|HTTP| Br[Phone browser]
    HB[Bench harness] -->|edges, reset, flash| T
    T -->|GPIO, current| Scope[Rigol scope] --> HB
    T --- HW[Carrier board track]
```

## Journeys

- **UJ-1 — Push-to with SkySafari:** The observer powers on the box (E01), joins its access point
  (E01), opens SkySafari and connects as a Basic Encoder System (E01), aligns in SkySafari and
  pushes to targets. When the phone sleeps or switches apps, SkySafari reconnects; the box accepts
  the reconnect at once and keeps its counts, so the SkySafari alignment still holds (E03).
- **UJ-2 — Field settings:** The observer opens the web page from a phone and changes settings, with
  no laptop or USB cable (E02). Firmware updates happen at home over USB (E01).
- **UJ-3 — Move to another scope:** The observer moves the box to a different scope, picks that
  scope's profile in the web UI or USB console, and reconnects SkySafari.

## Capabilities Matrix

| ID | Capability | Owning Epics | OKRs Moved |
| --- | --- | --- | --- |
| CAP-1 | **Encoder counting:** PIO quadrature decode into the position snapshot | E01 | OKR-1 |
| CAP-2 | **BBox service:** BBox/Tangent over TCP and USB CDC | E01 (MVP), E03 (multi-client hardening) | OKR-1, OKR-4 |
| CAP-3 | **WiFi access point:** AP, DHCP, fixed IP | E01 | OKR-2, OKR-4 |
| CAP-4 | **Persistent settings and telescope profiles:** ring-of-slots store, 4 profiles, device settings | E02 | OKR-1 |
| CAP-5 | **Field resilience:** reconnect, watchdog, status LED, power bank keep-alive | E03 | OKR-3, OKR-5 |
| CAP-6 | **Phone web UI:** status, live counts, settings, profile selection | E02 | OKR-1, OKR-3 |
| CAP-7 | **Bench harness:** automated hardware-in-the-loop tests (INV-1) | E01 (core), every epic extends | all |

## Epic map

Provisional split, agreed in outline. The gate before any code, the long-term hardware UI/UX (OQ-6)
and the pinout (OQ-2), is passed: see the hardware interaction spec and ADR 0002. First epic: E01,
because it is the TinyGo spike (D1) and every other epic builds on it.

### E01: Walking skeleton

Owns CAP-1, CAP-3, CAP-7 (core), CAP-2 (MVP). SkySafari pushes to targets over the access point: PIO
counting, a BBox TCP server, BBox and a debug console over USB serial, reboot-to-bootloader for USB
flashing (F17), and the bench harness core. Doubles as the TinyGo spike (D1).
Done when: SkySafari as a Basic Encoder System tracks both axes on the bench, the harness proves
zero lost counts (INV-2), every spike gate in ADR 0001 has run, and gates 1–8 pass (gate 9 records
numbers only). Moves OKR-1, OKR-2, OKR-4. Needs ADR 0002; nothing from other epics.

Saved for this epic:

- Spike gates: ADR 0001 holds the full list, ranked by risk, with pass thresholds and the fallback
  rule (OQ-5). Run the first three first, because they are where TinyGo is least proven: access
  point with DHCP; phone reconnects, silent drops and a 6 h soak; `Q` latency with 4 clients. The
  reconnect test is pulled forward from E03 so the go/no-go rests on it. Results go in
  `docs/spike-d1.md`.
- PIO quadrature decoding is proven (owner); E01 tests our TinyGo implementation, not PIO's ability.
  The spike's unknowns are TinyGo loading PIO programs next to the CYW43 driver, and reading each
  count in one safe step.
- No breadboard prototype (owner): the Pico 2 W hardware is not in question, only the firmware
  stack. E01 runs on a bare Pico 2 W wired to the encoder simulator and the signal generator at
  3.3 V logic levels. Real 5 V encoders wait for the carrier board's input protection.
- Bench harness core arrives here: flash and reset control, an encoder simulator (second Pico with
  PIO, exact step counts), a host BBox client under `tools/`. Later epics add their own bench tests
  (INV-1).
- Compute, RAM and power numbers (owner decision): ADR 0001 gate 9. TinyGo 0.45.0 does not use
  the FPU, so `float64` and `float32` are both timed; the numbers feed the Phase 2 plan, and the
  radio's draw feeds E03's keep-alive sizing.
- Bench instruments on hand: FeelTech FY6600-30M 2-channel USB signal generator (quadrature,
  edge-rate sweeps, noise) and Rigol DS1104Z USB/network scope (latency, boot time, PWM, keep-alive
  pulses).

### E02: Profiles, settings and phone web UI

Owns CAP-4, CAP-6. Telescope profiles (counts per rev, direction), device settings, a ring-of-slots
store with schema version, CRC and a sequence number, and the phone web page that shows status and
live counts and edits them. Settings and the page that edits them ship together (E04 merged in by
the owner). The WiFi reset button (F18) ships here too, since it resets settings this epic owns.
Done when: a phone browser and the USB console each switch between two profiles, and the settings
survive 20 power cycles and a USB flash of a larger firmware image. Moves OKR-1, OKR-3. Needs E01's
position snapshot and USB console.

Saved for this epic:

- Up to 4 named telescope profiles (F16), each holding its axis config; the box is easy to move
  between scopes.
- Select the active profile over the USB console as well as the web UI, so a laptop alone can switch
  scopes.
- Battery type (F20, ADR 0012): lead-acid, LiFePO4, Li-ion or custom, each with editable warning
  and cutoff voltages; "not set" in a fresh record. The page refuses a warning at or below the
  cutoff and values outside 7–16 V. The WiFi reset keeps it.
- Any saved configuration change (profile switch or device setting) drops every connected client;
  counts are kept.
- Settings survive USB flashing: fixed address at the end of flash, not TinyGo's default data area
  directly after the image (a larger image would overwrite it). The user never has to download and
  re-upload settings.
- Flash wear (N11): a host test replays the heavy-use profile against a fake flash that counts
  erases per sector; saves happen only on an observer change, with a minimum gap between them.

### E03: Field robustness

Owns CAP-5, CAP-2 (hardening). Multiple clients, reconnect survival, watchdog, dimmable status LED,
power bank keep-alive.
Done when: 50 WiFi reconnects with no reboot or count loss (first proven in the E01 spike, rerun on
the finished firmware), a 3,000 mAh bank stays on for 9 h, and
every fitted accessory port passes the bring-up test. Moves OKR-2, OKR-3, OKR-4, OKR-5. Needs E01;
keep-alive settings need E02.

Saved for this epic:

- Reconnect is the client's job, but the box must accept a reconnect at once: reclaim client slots
  held by dead or half-open TCP sessions (INV-6), and never reset counts on reconnect, so
  SkySafari's alignment survives.
- Accessory port bring-up test (owner): on the carrier board, the bench harness powers each
  port, checks the fault flag and attach detection (CC), and loops the serial TX back to RX:
  on ports A and B with a looped cable, and on the Pi bay's UART with a loopback jumper on the
  header (ADR 0011). The bay test also checks the shutdown and running lines.
  Needs a carrier board from the hardware track; runs on the bench, not in the field.
- Power bank keep-alive (F15): we draw so little that a USB power bank may not see us and turn off;
  the device must signal or load USB so the bank stays on and keeps delivering power.
- Low-battery cutoff (F20, ADR 0012, owner): below the cutoff for about 30 s (*estimate*) while
  the barrel runs the core, turn the encoders off through the barrel INA226's forced alert, turn
  the radio off, idle in a low-power state (target under 10 mA, *estimate*) and show the
  low-battery LED pattern. The Pi and port steps follow with the F12 firmware. A non-blocking state
  machine keeps the watchdog fed; a failed reading never triggers a cutoff. Recovery needs the
  battery unplugged and plugged in again, reading above the warning voltage. The shed state is
  never saved to flash. Bench test scripts under `tools/` on the bench supply: post-cutoff draw,
  encoders off across a watchdog reset, cutoff on a falling supply but not on a 1 s dip.

## Deferred decisions and risks

| ID | Decision or question | Owner | Needed by |
| --- | --- | --- | --- |
| OQ-1 | **Phase 1.5 protocol (D10): decided, LX200 first,** then Alpaca. LX200 serves the eFinder, handset-less SkySafari alignment and time and site. BBox stays for Phase 1 | Owner | Decided |
| OQ-2 | **Pinout (D8): decided** in ADR 0002, from the hardware interaction spec's inventory, and checked against the RP2350 and Pico 2 W datasheets | Owner | Decided |
| OQ-3 | **Station mode phase (D9):** Phase 1.5 or 2 | Owner | Phase 1 ship |
| OQ-4 | **Counts per rev (D2):** measure 10,000 vs 40,000 on the reference scope | Owner | Before E01 bench test |
| OQ-5 | **TinyGo spike (D1):** if an E01 spike gate (ADR 0001) fails and its fix inside TinyGo, `cyw43439` or `seqs` takes more than a week (owner), switch to the Pico SDK in C (owner; MicroPython ruled out by its garbage collector). The Pico 2 W hardware is not in question | E01 | End of E01 spike |
| OQ-6 | **Long-term hardware UI/UX: resolved** by the hardware interaction spec: modular optional handsets, two TTL USB-C accessory ports and a Pi bay (ADR 0011, PRD v0.14; B and C were USB host in v0.8), WiFi reset button, no GPS on the core | Owner | Resolved |
| OQ-7 | **SkySafari alignment bench checks:** does SkySafari add its own local offset on top of a sync; what rule starts a new alignment; does its Alpaca connection send time and site like LX200 | Owner, at the bench | Before Phase 1.5 alignment work |
| OQ-8 | **Decided — N6 split:** N6 covers the core's own draw; accessory power (eFinder ≈ 1 A) is counted separately; OKR-5 runtime is measured with no accessories | Owner | Decided |

### Risks to the whole initiative

| Risk | Mitigation |
| --- | --- |
| Phones leave or bypass an access point with no internet, and Phase 1 is AP only | Document the phone setting; test on iOS and Android in E01 |
| The CYW43 radio running an AP alone exceeds the 200 mA budget (OKR-5) | Measure draw in the E01 spike (ADR 0001, gate 9) before E03 sizes the keep-alive |
| TinyGo's WiFi stack (`cyw43439` AP mode, `seqs`) hangs or drops phones under reconnects | Spike gates 1–3 in E01, run first (ADR 0001); plain-C fallback (OQ-5) |
| TinyGo lacks the CPU or RAM headroom for later phases | Compute and RAM benchmark in E01; plain-C fallback (OQ-5) |
| SkySafari Basic Encoder misbehaves on port 4030 | Configurable port (F4); test 4030 and an alternate in E01 |
| Encoder noise on long cables gives phantom counts | Harness tests with the real harness cable (INV-1, INV-2); RC and Schmitt inputs on the carrier board |
