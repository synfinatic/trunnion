# 0003. Power budget: 3 A at 5 V, a 3 A buck for more, no USB PD

- Status: accepted
- Date: 2026-12-06
- Requirements: D12, F12, F15, F19, N6, N7, N10, D11
- Superseded in part by ADR 0009 (2026-12-07): a separate USB-C power port asks for 9 V over USB
  PD, and the source capacity comes from the PD trigger over I2C, not from CC readings. The
  hold-up, the 3 A buck and the port warnings below still stand.
- Changed 2026-12-11 by ADR 0012: below the low-battery cutoff the firmware turns the ports off.

## Context

The core and its accessories share one 5 V supply. ADR 0002 gave each accessory port a switched,
current-limited 5 V output sized for about 1 A, and the core reads the power input's CC lines to
learn what a power bank can supply. It left open how the loads share the input.

Estimated draw at 5 V. None of this is measured; the eFinder figure matters most and is measured
before the schematic (issue #19).

| Load | Typical | Peak | Notes |
| --- | --- | --- | --- |
| Core: Pico 2 W, two encoders, keep-alive (F15) | ≤ 200 mA (N6) | ~450 mA | WiFi transmit bursts plus a keep-alive pulse |
| Handset: MCU, dim display, GPS, buzzer | 100–150 mA | ~300 mA | GPS draws more while it acquires a fix |
| eFinder: Pi Zero 2 W and camera, solving | 500–700 mA | ~1 A | Highest at boot and while solving |
| GoTo accessory, logic only (D11) | ~100 mA | ~200 mA | Motor power never goes through a port (ADR 0002) |
| **Total** | **~1.0–1.2 A** | **~2.0 A** | |

All of it fits in 3 A at 5 V. Current is not the main risk; voltage is. At 2 A, about 0.4 V can be
lost between a 5.0 V bank and the eFinder (cable from the bank, input protection, the port's load
switch, the accessory cable). That leaves about 4.6 V. The Pi Zero 2 W warns of under-voltage at
about 4.63 V.

A sag on the shared rail is worse for the core than for an accessory. Counts live in PIO, so a core
reset loses them and SkySafari's alignment with them (N10).

Options considered:

1. **Every port up to 1 A on one rail, and the user debugs brownouts.** Simplest. But an
   accessory's inrush or a weak bank can reset the core, and nothing tells the user why.
2. **A dedicated handset port with a lower current limit.** Breaks the owner rule that either port
   takes either device (ADR 0002). There are no spare pins to switch current limits.
3. **USB PD at 9 V into the buck, plus a firmware power manager** (admission control, load
   shedding, power requests in the handset protocol). Solves the voltage drop and leaves headroom,
   but adds a PD controller, its layout and a lot of firmware for a problem a 12 V battery already
   solves.
4. **Option 1, plus three small changes** (the decision below).

## Decision

Keep two identical 1 A ports on a shared 5 V rail with no USB PD and no power manager. Make three
changes:

1. **Hold-up for the core.** The core's supply (Pico VSYS and the encoder 5 V) is fed from the rail
   through an ideal diode (LM66100 class, ~$0.30, tens of mV drop), with a bulk capacitor after
   it. Not a Schottky: see the encoder margin under Consequences. A short dip on the rail (an
   accessory's inrush, a load switch tripping) does not reset the core. As an
   estimate, riding through about 5 ms at 450 mA with 1 V of droop needs about 2 mF. **Sized
   2026-12-10 (owner):** two 1500 µF polymer capacitors, 3.0 mF, which give about 6.7 ms, or
   5.3 ms at −20 % tolerance. The measured dip decides only whether less is enough.
2. **Size the 7–16 V buck (N7) for 3 A out.** Use a synchronous buck chip rated for at least 18 V
   in (TPS54302, AP62300 or MP2315 class), with an inductor rated for 3 A or more, set for
   5.1–5.2 V out. The buck's output and USB 5 V are joined by a diode-OR. A 12 V scope battery is
   the answer for anyone who needs more power, such as eFinder users: it gives a regulated rail
   with no cable-drop worry. Do not use MP1584 modules: they are sold as 3 A but manage about 2 A
   continuous. Estimated cost (small quantity, not quoted): buck ~$0.50–1.00; jack,
   reverse-polarity MOSFET and TVS ~$0.40–0.80; diode-OR ~$0.10–0.50. Sizing for 3 A instead of
   1 A adds about $0.10–0.30.
3. **Firmware enables ports one at a time and warns when power may be short (F19).** It adds up a
   fixed budget for each attached device, compares the sum with what the source advertises, and
   warns in the web page (F7) and on the USB console (F10). It never turns a port off for budget
   reasons; only a wrong device (F12) or the low-battery cutoff (F20, ADR 0012) does. The load
   switches' own current limits and fault flags still protect against shorts.

Budgets used by the warning rule (estimates, replaced by measurements):

| Device | Budget |
| --- | --- |
| Core | 0.5 A |
| Handset | 0.3 A |
| eFinder | 1.0 A |
| GoTo logic | 0.2 A |

Source capacity used by the warning rule:

| What the core sees on the power input | Capacity |
| --- | --- |
| CC advertises 3 A | 3.0 A |
| CC advertises 1.5 A | 1.5 A |
| CC advertises default USB power (includes USB-A to C cables) | Unknown: warn only when an eFinder is attached |
| No voltage on either CC line (barrel input only) | 3.0 A (the buck's rating) |

When USB and the barrel are both connected, the core uses the USB figure, which is the lower and
safer of the two. This replaces ADR 0002's statement that capacity is unknown on the barrel input.

## Consequences

- With a strong bank or a 12 V battery, the core, a handset, an eFinder and GoTo logic all run
  together with margin.
- With a weak bank, accessories can still brown out. The core rides through short dips and keeps
  its counts, and the user is told the likely cause. A sustained overload still sags the whole rail,
  and some banks shut off entirely when overloaded; the hold-up does not cover that.
- The warning rule is plain Go with table-driven tests (`internal/power`), with no hardware imports.
- The encoders need at least 4.5 V. From a bank under 2 A of load the rail can sag to about
  4.8 V; a Schottky (0.3–0.4 V) would leave about 4.45 V, below that minimum. The ideal diode keeps
  the encoders at about 4.75 V or more. From the 12 V input the rail sits at 5.1–5.2 V.
- Before the schematic: measure the eFinder's real draw, boot and solving (issue #19).
- Bench checks on the first assembled boards (issue #21): the rail voltage at each port at 2 A from
  USB and from 12 V, and the dip when a port turns on.
- Revisit and add USB PD if measured draw exceeds 3 A, a later accessory needs more, or users
  report brownouts that a 12 V battery does not fix. That would be a board revision.
