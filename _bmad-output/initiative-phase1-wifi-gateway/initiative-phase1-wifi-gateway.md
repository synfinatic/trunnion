---
type: initiative
title: "Trunnion Phase 1: WiFi encoder gateway"
okrs: [OKR-1, OKR-2, OKR-3, OKR-4, OKR-5]
sources:
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - docs/PRD.md
  - docs/adr/0002-pinout-pico2w-carrier.md
companions:
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - docs/adr/0002-pinout-pico2w-carrier.md
risk: high
---

# Trunnion Phase 1: WiFi encoder gateway

## Description

Phase 1 delivers a Nexus-II-class WiFi encoder gateway on a Raspberry Pi Pico 2 W: two quadrature
encoders counted in PIO, served to SkySafari over BBox/Tangent on its own access point. It also
proves TinyGo can carry later phases (D1), and it ships on the carrier board that every later phase
reuses (ADR 0002). Full scope, journeys and nouns live in the [initiative
PRD](prd-trunnion-phase1/prd-trunnion-phase1.md); requirement IDs F/A/N/D come from
[docs/PRD.md](../../docs/PRD.md).

## Outcome

A visual observer with an encoder-equipped push-to Dobsonian powers on Trunnion, connects SkySafari
and lands targets as well as with a commercial gateway (OKR-1 ≥ 8/10 in a 1° field).

## OKRs

Judge: the owner, at the eyepiece of the reference scope (StarMaster 12.5" ELT, two 10K encoders).

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Children |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Pointing parity: targets out of 10 in a 1° field after a two-star SkySafari alignment | — | 8/10 | 10/10 | 10/10 in a 0.5° field | Field session, side by side with a known-good gateway | E01, E02 |
| OKR-2 | Boot to ready: power on to AP, DHCP and TCP listener available (N5) | — | < 15 s | < 5 s | < 2 s | Device timestamp log plus host script polling DHCP and the TCP port, bench | E01, E03 |
| OKR-3 | Session stability: SkySafari session with no drop or manual reconnect (N10) | — | 6 h | 10 h | 24 h | Field session log | E02, E03 |
| OKR-4 | Responsiveness: `Q` round trip on the AP link (N4) | — | < 50 ms | < 25 ms | < 10 ms | TCP ping script on the bench | E01, E03 |
| OKR-5 | Runtime on a 3,000 mAh USB bank, kept awake, no accessories (N6, core draw only) | — | 9 h (≤ 200 mA) | 12 h (≤ 150 mA) | 18 h (≤ 100 mA) | USB power meter, bench | E03 |

Counter-metrics: `Makefile` flash and RAM budgets (OKR-4); LED at its darkest setting (OKR-2,
OKR-3); keep-alive load counted in runtime (OKR-5).

## Capabilities

| ID | Capability / Workstream | Owning Children | OKRs Moved |
| --- | --- | --- | --- |
| CAP-1 | Encoder counting: PIO quadrature decode into the position snapshot (F1, F2) | E01 | OKR-1 |
| CAP-2 | BBox service: BBox/Tangent over TCP and USB CDC (F3, F4, F10) | E01 (MVP), E03 (multi-client hardening) | OKR-1, OKR-4 |
| CAP-3 | WiFi access point: AP, DHCP, fixed IP (F5) | E01 | OKR-2, OKR-4 |
| CAP-4 | Persistent settings and telescope profiles: dual-slot store, 4 profiles, device settings (F8, F16) | E02 | OKR-1 |
| CAP-5 | Field resilience: reconnect, watchdog, status LED, power bank keep-alive (F9, F15, N10) | E03 | OKR-3, OKR-5 |
| CAP-6 | Phone web UI: status, live counts, settings, profile selection (F7) | E02 | OKR-1, OKR-3 |
| CAP-7 | Bench harness: automated hardware-in-the-loop tests (INV-1) | E01 (core), every epic extends | all |
| E01 | Walking skeleton and TinyGo spike: SkySafari pushes to targets over the AP; USB BBox and console; reboot-to-bootloader (F17); harness core; compute and RAM benchmark (D1) | E01 | OKR-1, OKR-2, OKR-4 |
| E02 | Profiles, settings and phone web UI, plus the WiFi reset button (F18) | E02 | OKR-1, OKR-3 |
| E03 | Field robustness: multiple clients, reconnect survival, watchdog, dimmable LED, keep-alive, accessory port bring-up test | E03 | OKR-2, OKR-3, OKR-4, OKR-5 |

Build order: E01 → E02 → E03. E01 goes first because it is the TinyGo spike (D1) that every other
epic builds on; E03's keep-alive settings need E02.

## Invariants

Verbatim from the initiative PRD; sub-points belong to their parent ID.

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
- **INV-5 — No panic, guarded by watchdog:** Firmware paths shall return errors instead of
  panicking.
  - Only the healthy main loop shall feed the watchdog (N10).
- **INV-6 — Bounded resources:** Every socket shall have a read deadline.
  - Every incoming command shall have a length limit.
  - The server shall have a client limit (F4).
  - IF one client stalls, THEN the firmware shall keep serving every other client.
- **INV-7 — Power-loss-safe settings:** The settings store shall write a schema version and CRC to
  two alternating flash slots.
  - IF power fails during a write, THEN the firmware shall boot from the last valid slot (F8).

## Done when

- The N1 count-integrity test passes on both axes through the bench harness (INV-2).
- A side-by-side field session lands at least 8 of 10 targets in a 1° field after a two-star
  SkySafari alignment (OKR-1 Passable).
- Bench scripts show boot to ready < 15 s and `Q` round trip < 50 ms on the AP link (OKR-2, OKR-4
  Passable).
- A SkySafari session holds 6 h, and 50 phone WiFi reconnects cause no reboot or count loss (OKR-3
  Passable, N10).
- A 3,000 mAh bank with the keep-alive running stays on for 9 h at ≤ 200 mA average core draw (OKR-5
  Passable, F15).
- Every Phase 1 acceptance test in [docs/PRD.md](../../docs/PRD.md) (section "Acceptance tests for
  Phase 1") passes, each epic having passed its own hardware test plan (INV-1).

## Boundaries

- Non-goal: on-device alignment, catalogs, handsets (displays, buttons, GPS), plate solving: later
  phases.
- Non-goal: LX200, ASCOM Alpaca (F11), time and site (F13), refraction (F14), alignment model
  (A1–A7): Phase 1.5.
- Non-goal: station-mode WiFi (F6); Phase 1 is access-point only.
- Non-goal: accessory port drivers beyond the interface, pins and the E03 bring-up test (F12
  firmware is P2).
- Non-goal, never: OTA firmware update, GPS on the core, IMUs, equatorial mounts, motors on the
  core. Bluetooth and GoTo (D11) are deferred.
- Touch point: carrier board and enclosure — pinout, keep-alive load, power stage, accessory ports,
  N7, N8 and N9; owner: hardware track under `hardware/` (ADR 0002). E03's port bring-up test needs
  a carrier board from it.
- Touch point: CYW43 driver and TCP/IP stack — WiFi, DHCP, sockets; owner: `soypat/cyw43439`,
  `soypat/seqs`.

## References

- prd — _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md,
  sections Capabilities Matrix, Epic map, Shared nouns and seams
- prd — docs/PRD.md, sections Phase 1 functional requirements, Non-functional requirements,
  Acceptance tests for Phase 1
- adr — docs/adr/0002-pinout-pico2w-carrier.md
- adr — docs/adr/0001-firmware-stack-tinygo.md
- ux — _bmad-output/initiative-phase1-wifi-gateway/ux-hardware-interface/ux-hardware-interface.md
  (draft; not adopted)

## Notes

- Decision (2026-12-06, owner): The reference scope's encoders are US Digital S2-10000-250-IE-N-D:
  10,000 cycles per rev, so 40,000 counts per rev after x4 decoding. That matches the F2 default and
  N3 (32.4 arcsec per count), which settles D2 (OQ-4).
- Assumption: E01's bench test confirms the 40,000 counts per rev with one full azimuth turn. The
  S2's index channel stays unused (docs/PRD.md, Encoder inputs).
- Decision (2026-12-07, owner): The 12 V barrel input stays and N7 stays active, as on main
  (docs/PRD.md v0.10, ADR 0003). This reverses the 2026-12-06 decision to retire N7.
- Decision (2026-12-06, owner): OKR-1 Passable (8/10 targets in a 1° field) is the bar that ships
  Phase 1. It replaces "same as a known-good gateway" in docs/PRD.md's acceptance test.
- Open question: Station mode phase (D9, OQ-3): Phase 1.5 or 2? Owner decides at Phase 1 ship.
- Decision (2026-12-06, owner): The hardware track owns N7 (supply range), N8 (−10 °C to +40 °C with
  dew) and N9 (BOM < $30); no Phase 1 firmware epic covers them.
- Decision (2026-12-06, owner): The USB-C power input needs no reverse-polarity protection.
- Decision (2026-12-06, owner): docs/PRD.md D8 now records the completed datasheet check, matching
  ADR 0002 and OQ-2.
- Source conflict: the hardware interaction spec is `status: draft`, yet both PRDs treat its
  decisions as settled (OQ-6 resolved); its open item "Scope change: on-device catalog" is already
  settled in docs/PRD.md v0.3 (U6, Phase 2). Fix: mark the spec final, or ignore.
- Assumption: E01 risk is high (TinyGo PIO next to the CYW43 driver, one-step count reads); a failed
  spike triggers the Pico SDK C fallback (OQ-5, ADR 0001).
- Parked: SkySafari alignment bench checks (OQ-7) are needed before Phase 1.5 alignment work, not in
  Phase 1.
