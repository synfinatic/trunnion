# 0005. Current-limited switch on every power output, plus a hardware fault LED

- Status: proposed
- Date: 2026-12-06
- Requirements: F12, N5, N10, F1, F9

## Context

ADR 0002 gives each accessory port a load switch with a fault flag (rule 6). The encoder 5 V and the
I2C header's 3.3 V also leave the box on cables a user can short. An unprotected short on the 5 V
rail would brown out the Pico and lose counts. A short on the Pico's 3V3 pin would pull down the
RP2350's own supply (the module recommends keeping that pin under 300 mA and has no fuse on it).
Users plug in one accessory at a time and need to see when one is at fault, even with no phone
connected.

## Decision

Every power output goes through a TI TPS2553DBVR (adjustable limit, open-drain FAULT, reverse
blocking, auto-retry). Runner-up: TPS2065C, but it has a fixed 1.3 A minimum, which suits the ports
only.

| Output | Fed from | R_ILIM (1 %) | Limit min–max | EN | FAULT to |
| --- | --- | --- | --- | --- | --- |
| Ports A, B, C | `+5V_RAIL` | 20.0 kΩ | 1.20–1.375 A | GP3, GP10, GP17 with 4.7 kΩ pull-down (port B moved from GP11, ADR 0008) | GP4, GP14, GP28 + fault LED |
| Encoder 5 V | `+5V_CORE` (behind the hold-up, ADR 0003) | 86.6 kΩ | ≈ 272–347 mA | tied high | fault LED only |
| I2C 3.3 V | Pico `+3V3` | 232 kΩ | ≈ 100–137 mA | tied high | fault LED only |

One dim red fault LED is lit by any FAULT flag through a Schottky diode-OR (`+3V3` → resistor → LED
→ BAT54 anodes, one cathode per flag). It needs no GPIO and no firmware.

## Consequences

- A short on any output can't reset the core or stop the encoders (N10). The user sees the fault LED
  at once.
- Five TPS2553 at about $0.23 each.
- The encoder and I2C faults have no GPIO, so firmware can't report which output tripped. The fault
  LED plus the port flags narrow it down. The pinout has no spare pins.
- Whether the TPS2553 flags reverse voltage while EN is low isn't in the datasheet. It is a bench
  check.
- The hardware interaction spec's inventory needs the fault LED added. That is for the UX owner.
