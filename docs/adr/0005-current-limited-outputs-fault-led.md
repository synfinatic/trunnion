# 0005. Current-limited switch on every power output, plus a hardware fault LED

- Status: accepted
- Date: 2026-12-06
- Requirements: F12, N5, N10, F1, F9
- Revised 2026-12-08 for ADR 0011: port C's switch is gone and the Pi Zero 2 W bay gets one.
  Port B's enable is GP10. Still five switches.
- Revised 2026-12-09 (owner) with the carrier design v1.2.1, to cut cost: the switch is the
  TPS2553DDBVR, the encoder and I2C limit resistors are the Basic values 100 kΩ and 200 kΩ, and
  the fault diodes are BAT54C.
- Revised 2026-12-11 by ADR 0012: the encoder switch's EN is driven by the barrel INA226's ALERT
  pin with a 100 kΩ pull-up to `+3V3`, so the firmware can turn the encoders off at the
  low-battery cutoff.

## Context

ADR 0002 gives each accessory port a load switch with a fault flag (rule 6). The encoder 5 V and the
I2C header's 3.3 V also leave the box on cables a user can short. An unprotected short on the 5 V
rail would brown out the Pico and lose counts. A short on the Pico's 3V3 pin would pull down the
RP2350's own supply (the module recommends keeping that pin under 300 mA and has no fuse on it).
Users plug in one accessory at a time and need to see when one is at fault, even with no phone
connected.

## Decision

Every power output goes through a TI TPS2553DDBVR (LCSC C521201; adjustable limit, open-drain
FAULT, reverse blocking, constant current in overload; SLVSDL7). "TPS2553" below means this part.
Runners-up: the TPS2553DBVR (C55266), with the same pinout and limit equations at more than twice
the price; and the TPS2065C, but it has a fixed 1.3 A minimum, which suits the ports only.

| Output | Fed from | R_ILIM (1 %) | Limit min–max | EN | FAULT to |
| --- | --- | --- | --- | --- | --- |
| Ports A, B | `+5V_RAIL` | 20.0 kΩ | 1.20–1.375 A | GP3, GP10 with 4.7 kΩ pull-down | GP4, GP14 + fault LED |
| Pi bay 5 V (ADR 0011) | `+5V_RAIL` | 20.0 kΩ | 1.20–1.375 A | GP11 with 4.7 kΩ pull-down | fault LED only |
| Encoder 5 V | `+5V_CORE` (behind the hold-up, ADR 0003) | 100 kΩ | ≈ 234–303 mA | barrel INA226 ALERT, 100 kΩ pull-up to `+3V3` (ADR 0012) | fault LED only |
| I2C 3.3 V | Pico `+3V3` | 200 kΩ | ≈ 116–158 mA | tied high | fault LED only |

One dim red fault LED is lit by any FAULT flag through a Schottky diode-OR (`+3V3` → resistor → LED
→ BAT54C anodes, one BAT54C per flag with its common cathode on the flag). It needs no GPIO and no
firmware.

## Consequences

- A short on any output can't reset the core or stop the encoders (N10). The user sees the fault LED
  at once.
- Five TPS2553 at about $0.20 each (JLCPCB, 2026-12-09).
- The encoder limit's 234 mA minimum covers the encoders' 184 mA maximum (2 × 88 mA,
  plus 8 mA in the pull-ups).
- The encoder, I2C and Pi bay faults have no GPIO, so firmware can't report which output tripped.
  The fault LED plus the port flags narrow it down; a Pi bay that trips also never raises its
  running line (ADR 0002, GP28). The pinout has no spare pins.
- The Pi bay's limit (1.20 A minimum) must cover a Pi Zero 2 W, its USB camera and the Pi's
  boot inrush. F19 budgets 1.0 A until measured; a bench check before the schematic.
- The switch's reverse blocking stops a cable in the Pi's own power socket from feeding
  `+5V_RAIL` while the bay is off.
- Whether the TPS2553 flags reverse voltage while EN is low isn't in the datasheet. It is a bench
  check.
- The hardware interaction spec's inventory needs the fault LED added. That is for the UX owner.
