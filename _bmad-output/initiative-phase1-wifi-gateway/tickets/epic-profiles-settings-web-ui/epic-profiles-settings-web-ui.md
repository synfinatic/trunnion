---
type: epic
title: "Profiles, settings and phone web UI"
parent: initiative-phase1-wifi-gateway
covers: [E02, CAP-4, CAP-6]
okrs: [OKR-1, OKR-3]
invariants: [INV-1, INV-3, INV-4, INV-5, INV-6, INV-7]
sources:
  - _bmad-output/initiative-phase1-wifi-gateway/initiative-phase1-wifi-gateway.md
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - docs/PRD.md
companions: []
after: [epic-walking-skeleton]
refined: false
risk: medium
---

# Profiles, settings and phone web UI

## Description

Up to 4 telescope profiles (F2, F16) and device settings in a dual-slot flash store with schema
version and CRC at a fixed address at the end of flash (F8), the phone web page for status, live
counts and settings (F7), profile selection over the USB console, and the WiFi reset button (F18).
Any saved change drops every client and keeps counts (Settings change noun).

## Outcome

An observer moves the box between scopes and changes settings from a phone or a laptop, and never
loses settings to a power cut or a firmware update.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Pointing parity: targets out of 10 in a 1° field after a two-star SkySafari alignment | — | 8/10 | 10/10 | 10/10 in a 0.5° field | Field session beside a known-good gateway | — |
| OKR-3 | SkySafari session with no drop or manual reconnect | — | 6 h | 10 h | 24 h | Field session log | — |

## Invariants

INV-1 and INV-3 to INV-7 from the [initiative](../../initiative-phase1-wifi-gateway.md#invariants)
bind this epic verbatim.

## Done when

- A phone browser and the USB console each switch between two profiles; the axis config changes and
  connected clients drop with counts kept (F16).
- Settings survive 20 power cycles and a USB flash of a larger firmware image (F8, INV-7).
- Holding the WiFi reset button restores default WiFi settings, and a phone joins the access point
  again (F18).
- The epic's hardware test plan passes on a physical Pico 2 W (INV-1).

## Boundaries

- Non-goal: firmware update over WiFi (F17: USB only); station mode (F6).
- Non-goal: Phase 1.5 alignment terms; profiles only reserve space for them (A4).
- Touch point: position snapshot, USB console, BBox TCP server (client drop on settings change),
  access point (web UI) and bench harness core; owner: epic-walking-skeleton.

## References

- parent — _bmad-output/initiative-phase1-wifi-gateway/initiative-phase1-wifi-gateway.md, section
  Capabilities
- prd — _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md,
  sections Epic map ("E02" and its "Saved for this epic"), Shared nouns and seams
- prd — docs/PRD.md, section Phase 1 functional requirements (F2, F7, F8, F16, F18)

## Notes

- Open question: The WiFi reset button's hold time is set in this epic (docs/PRD.md F18). Owner, at
  refinement.
