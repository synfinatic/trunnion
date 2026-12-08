---
type: epic
title: "Field robustness"
parent: initiative-phase1-wifi-gateway
covers: [E03, CAP-2, CAP-5]
okrs: [OKR-2, OKR-3, OKR-4, OKR-5]
invariants: [INV-1, INV-2, INV-3, INV-4, INV-5, INV-6]
sources:
  - _bmad-output/initiative-phase1-wifi-gateway/initiative-phase1-wifi-gateway.md
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - docs/PRD.md
  - docs/adr/0002-pinout-pico2w-carrier.md
companions: []
after: [epic-walking-skeleton, epic-profiles-settings-web-ui]
refined: false
risk: medium
---

# Field robustness

## Description

Hardens the gateway for a night in the field: several BBox clients (F4), instant reconnect with dead
or half-open slots reclaimed and counts kept, the watchdog (N10), the dimmable status LED (F9), the
power bank keep-alive (F15), and the accessory port bring-up test on the carrier board (F12).

## Outcome

An observer runs a full SkySafari session from a power bank, with phone sleeps and app switches, and
never has to reconnect by hand or reboot the box.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-2 | Boot to ready: power on to AP, DHCP and TCP listener available | — | < 15 s | < 5 s | < 2 s | Device timestamp log plus host polling script, bench | — |
| OKR-3 | SkySafari session with no drop or manual reconnect | — | 6 h | 10 h | 24 h | Field session log | — |
| OKR-4 | `Q` round trip on the AP link | — | < 50 ms | < 25 ms | < 10 ms | TCP ping script, bench | — |
| OKR-5 | Runtime on a 3,000 mAh bank, kept awake, no accessories | — | 9 h (≤ 200 mA) | 12 h (≤ 150 mA) | 18 h (≤ 100 mA) | USB power meter, bench | — |

## Invariants

INV-1 to INV-6 from the [initiative](../../initiative-phase1-wifi-gateway.md#invariants) bind this
epic verbatim.

## Done when

- 50 phone WiFi reconnects cause no reboot and no count loss (N10, INV-6).
- A SkySafari session holds 6 h (OKR-3 Passable).
- A 3,000 mAh bank with the keep-alive running stays on for 9 h at ≤ 200 mA average core draw (OKR-5
  Passable, F15, N6).
- Every fitted accessory port passes the bring-up test: 5 V on, fault flag, CC attach detect,
  TX-to-RX loopback (F12).
- The epic's hardware test plan passes on a physical Pico 2 W (INV-1).

## Boundaries

- Non-goal: accessory port drivers or protocols for handsets or an eFinder (F12 firmware is P2).
- Touch point: carrier board with fitted ports A and B and the GPIO-switched keep-alive load —
  needed for the bring-up test and the 9 h runtime test; owner: hardware track (`hardware/`).
- Touch point: settings store — keep-alive and LED settings; owner: epic-profiles-settings-web-ui.

## References

- parent — _bmad-output/initiative-phase1-wifi-gateway/initiative-phase1-wifi-gateway.md, section
  Capabilities
- prd — _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md,
  section Epic map ("E03" and its "Saved for this epic")
- prd — docs/PRD.md, sections Phase 1 functional requirements (F4, F9, F12, F15), Non-functional
  requirements (N6, N10)
- adr — docs/adr/0002-pinout-pico2w-carrier.md

## Notes

- Waits on the hardware track because: the accessory port bring-up test and the keep-alive runtime
  test need a carrier board with ports and the keep-alive load fitted.
