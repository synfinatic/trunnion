---
type: epic
title: "Walking skeleton and TinyGo spike"
parent: initiative-phase1-wifi-gateway
covers: [E01, CAP-1, CAP-2, CAP-3, CAP-7]
okrs: [OKR-1, OKR-2, OKR-4]
invariants: [INV-1, INV-2, INV-3, INV-4, INV-5, INV-6]
sources:
  - _bmad-output/initiative-phase1-wifi-gateway/initiative-phase1-wifi-gateway.md
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - docs/PRD.md
  - docs/adr/0001-firmware-stack-tinygo.md
  - docs/adr/0002-pinout-pico2w-carrier.md
companions: []
after: []
refined: false
risk: high
---

# Walking skeleton and TinyGo spike

## Description

The thinnest end-to-end path: PIO quadrature counting (F1, F2) into the position snapshot, a BBox
TCP server (F3, F4) on the WiFi access point (F5), BBox and a debug console over USB CDC (F10),
reboot-to-bootloader for USB flashing (F17), and the bench harness core (CAP-7). It doubles as the
TinyGo spike (D1, ADR 0001): if TinyGo cannot load PIO programs beside the CYW43 driver or read each
count in one safe step, the project falls back to the Pico SDK in C (OQ-5).

## Outcome

The owner connects SkySafari as a Basic Encoder System to a bare Pico 2 W and watches both axes
track on the bench, with zero lost counts proven by the harness.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Pointing parity: targets out of 10 in a 1° field after a two-star SkySafari alignment | — | 8/10 | 10/10 | 10/10 in a 0.5° field | Field session beside a known-good gateway | — |
| OKR-2 | Boot to ready: power on to AP, DHCP and TCP listener available | — | < 15 s | < 5 s | < 2 s | Device timestamp log plus host polling script, bench | — |
| OKR-4 | `Q` round trip on the AP link | — | < 50 ms | < 25 ms | < 10 ms | TCP ping script, bench | — |

## Invariants

INV-1 to INV-6 from the [initiative](../../initiative-phase1-wifi-gateway.md#invariants) bind this
epic verbatim. INV-7 (settings slots) starts in E02.

## Done when

- SkySafari, as a Basic Encoder System over the access point, tracks both axes on the bench (CAP-1,
  CAP-2, CAP-3).
- The bench harness proves zero lost counts on both axes up to 1 MHz per channel (INV-2, N1, N2).
- One full azimuth turn reads 40,000 counts on the reference encoder (D2).
- Bench scripts report boot to ready and `Q` round trip against the OKR-2 and OKR-4 bands.
- The compute and RAM benchmark has numbers, and the TinyGo-or-C call (OQ-5) is recorded in ADR
  0001.
- Bench numbers record the access point's power draw before E03 sizes the keep-alive (initiative PRD
  risks, OKR-5).
- SkySafari connects from iOS and Android phones on an access point with no internet, on port 4030
  and on an alternate port (initiative PRD risks, F4).
- The epic's hardware test plan passes on a physical Pico 2 W (INV-1).

## Boundaries

- Non-goal: settings persistence, profiles, web UI, WiFi reset button (E02).
- Non-goal: multi-client hardening, reconnect slot reclaim, watchdog tuning, LED dimming, keep-alive
  (E03).
- Non-goal: real 5 V encoders; E01 runs at 3.3 V logic on a bare Pico 2 W until the carrier board's
  input protection exists.
- Touch point: CYW43 driver and TCP/IP stack — WiFi, DHCP, sockets; owner: `soypat/cyw43439`,
  `soypat/seqs`.

## References

- parent — _bmad-output/initiative-phase1-wifi-gateway/initiative-phase1-wifi-gateway.md, section
  Capabilities
- prd — _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md,
  section Epic map, "E01: Walking skeleton" and its "Saved for this epic"
- prd — docs/PRD.md, sections Phase 1 functional requirements (F1–F5, F10, F17), Non-functional
  requirements (N1–N5)
- adr — docs/adr/0001-firmware-stack-tinygo.md
- adr — docs/adr/0002-pinout-pico2w-carrier.md

## Notes

- Assumption: E01 sets the TCP port (F4) as a compile-time default; E02 makes it a saved setting.
- Assumption: The bench harness uses a second Pico as encoder simulator, the FeelTech FY6600 signal
  generator and the Rigol DS1104Z scope (PRD Epic map, saved notes).
