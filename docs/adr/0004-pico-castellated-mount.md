# 0004. Pico 2 W soldered by its castellated edge, with plated holes under its USB pads

- Status: accepted
- Date: 2026-12-06
- Requirements: D8, F10, F17, N8, N10
- Revised 2026-12-10 (owner): hole size, clearance slots for the module's USB shell, and no series
  resistor on BOOTSEL.

## Context

The carrier holds a Raspberry Pi Pico 2 W, not a bare RP2350 (settled; the module carries the RF
design and its certification). The USB data and BOOTSEL must reach a box-mounted USB-C socket and
button (ADR 0002 rule 2). On the module they are test pads TP2, TP3 and TP6, underneath the
board. Under ADR 0007 the builder, not JLCPCB, solders the module, usually with an iron, and an
iron can't reach pads under a module.

## Decision

Solder the Pico 2 W as a surface-mount module by its castellated edge. Use a project footprint
drawn from the Pico 2 W datasheet (Fig. 5) in which the TP1 (GND), TP2 (D−), TP3 (D+) and TP6
(BOOTSEL) pads each carry a plated hole through the board. The builder solders the castellations
from the top, then fills the TP pads from the back through the holes. TP4 and TP5 get no pad.

- **Holes:** 0.9 mm finished, in 1.5 × 1.5 mm pads.
- **Clearance slots:** the module's micro-USB shell leaves four solder bumps underneath, which would
  hold the module off the board. The footprint has an unplated slot under each, 0.2 mm larger than
  the bump. Positions are from the module's centre, with the USB end at −y:

  | Slots | Centre (mm) | Size (mm) |
  | --- | --- | --- |
  | Rear pair | ±2.725, −24.0 | 1.3 × 2.0 |
  | Front pair | ±2.425, −20.97 | 1.25 × 1.65 |

  KiCad's stock footprint uses 2.2 mm round holes here, which would cut into the TP2 and TP3 pads.
- **BOOTSEL:** TP6 goes straight to SW2 and GND. The module already has 1 kΩ (R11) between TP6 and
  the chip.

- Fallback: reflow the whole module on a hot plate.
- Rejected: two 1×20 sockets with pogo pins or flying leads to the TP pads (owner: no pogo pins).

## Consequences

- USB and BOOTSEL reach J1 and SW2 by copper. Nothing can work loose in the cold or through
  vibration.
- The module can't be swapped without desoldering.
- Iron soldering through the holes needs a bench check that the joints fill (five boards, one
  cut or X-rayed).
- No parts, vias or silkscreen under the module except the TP pads and the clearance slots, and no
  parts within an iron's reach of the castellations. The 14 × 9 mm antenna keep-out sits at a
  board edge.
- We draw the footprint ourselves under CERN-OHL-S-2.0, so we avoid a modified copy of KiCad's
  CC-BY-SA footprint. Check it against the stock `Module:RaspberryPi_Pico_W_SMD` and the
  datasheet before layout.
