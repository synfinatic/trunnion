# 0007. Build model: JLCPCB places the SMT parts, the builder fits the rest

- Status: proposed
- Date: 2026-12-06
- Requirements: N9, D8
- Revised 2026-12-07 for ADR 0010: task to count and cut Extended part types.
- Revised 2026-12-08: the loading fee is $3.07 per Extended type in Economic PCBA (was "about
  $3"); the carrier design estimates about 27 types.

## Context

The owner wants the board to suit DIY builders, but hasn't decided whether to sell boards. A
board that is fully hand-solderable would need four USB-C sockets at 0.5 mm pitch, SOT-363
buffers and no QFN parts. The sockets are the most common failure in DIY USB-C boards, and
avoiding QFN would rule out the TPS2121 mux, which costs eFinder voltage margin (ADR 0003).
Having JLCPCB build the whole board removes the DIY step and adds X-ray placement for the
Pico.

## Decision

- **JLCPCB places every surface-mount part** on the top side in one pass: USB-C sockets, chips,
  passives, buttons and LEDs. Parts are chosen by LCSC stock, preferring Basic parts to keep
  loading fees down.
- **The builder solders** the Pico 2 W (ADR 0004), the RJ-45, the barrel jack, the keep-alive
  jumper header and, optionally, the I2C headers.
- Release files for each board revision include the Gerbers, the BOM and the placement (CPL)
  files in JLCPCB's format.

Rejected:

- fully hand-soldered, because of the 0.5 mm-pitch USB-C sockets and the parts it rules out;
- fully JLCPCB-built, because it removes the DIY step and needs X-ray placement for the Pico.

## Consequences

- A builder needs an iron and some care with the Pico's under-pads. A hot plate is the fallback.
- Anyone can order assembled boards in small batches. The owner can later sell kits or boards
  without a redesign.
- JLCPCB charges a loading fee for each Extended part type (about 20 on this board). That counts
  against N9.
- **Task before layout: count and cut the Extended part types** (owner, 2026-12-07). The fee is
  per type per order ($3.07 in Economic PCBA, JLCPCB price guide updated 2026-10-22; Basic
  parts are free), so in a 5-board run 25–30 types add about $15–18 a
  board, more than any single part choice. The carrier design (written before ADRs 0009 and
  0010) says about 25. From the full BOM:
  1. Count the Extended types and record the total here and in the carrier design.
  2. For each, look for a Basic or Promotional Extended part with no loading fee (check JLCPCB's
     current terms) that meets the same guaranteed specs (one spin, no bench-validated
     substitutes).
  3. Reuse one part number in several places where the ratings allow, for example one
     Schottky, one TVS or one ESD array across ports.
  4. Report the loading-fee cost per board at 5 and 15 boards next to the parts cost, so builders
     see the whole price.

  Target: zero (owner, 2026-12-09). The guaranteed specs make that impossible, so the rule is as
  few types as they allow. The carrier design v1.2.1 is at 15. If it turns up a Basic or
  fee-free precision reference, revisit ADR 0010's rail sense (the bridge ADC instead of the
  second INA226).
- Part choices no longer need to be hand-solderable, but every placed part must be stocked at
  LCSC. Recheck stock before each order.
