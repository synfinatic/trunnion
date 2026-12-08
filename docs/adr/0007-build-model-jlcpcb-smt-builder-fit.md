# 0007. Build model: JLCPCB places the SMT parts, the builder fits the rest

- Status: proposed
- Date: 2026-12-06
- Requirements: N9, D8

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
- Part choices no longer need to be hand-solderable, but every placed part must be stocked at
  LCSC. Recheck stock before each order.
