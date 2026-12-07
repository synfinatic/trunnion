# Serial port pinouts: ServoCAT, Argo Navis, Sky Commander / SkyTracker

Source: two SkyFi app notes (SkyFi-ServoCAT-ArgoNavis.pdf, SkyFi-SkyTracker.pdf), supplied by
Aaron 2026-12-06. Pin numbers and colors follow each document's own convention. Check jack
orientation against a physical part before laying out a PCB.

## Connector: 6P4C

- All three devices use a **6P4C** modular connector: 6-position housing, only the middle 4
  contacts (positions 2–5) used. It's commonly called "RJ11"; strictly, 6P4C is RJ14, which is
  what the ServoCAT doc calls it.
- **Trunnion's serial jack: 6P4C.** Positions 1 and 6 are unloaded or unrouted.
- Do **not** use 4P4C (RJ9/RJ22, handset size). It's physically narrower and won't mate, even
  though the Sky Commander doc calls its port "4-pin".
- Cables: 6P4C (standard 4-wire phone cord). Avoid 6P6C cords. On a ServoCAT, position 1 is
  RESET.

## Unified view (6P4C, positions numbered 1–6: 1 Wh, 2 Bk, 3 Rd, 4 Gr, 5 Yl, 6 Bl)

The Sky Commander's "4-pin" numbering 1–4 maps to positions 2–5 here (the colors match).

| Pos | Color | ServoCAT PC port | Argo Navis | Sky Commander / SkyTracker AUX2 |
| --- | --- | --- | --- | --- |
| 1 | Wh | **no contact (RESET on ServoCAT: must be NC)** | — | — |
| 2 | Bk | RX | TD | GND |
| 3 | Rd | TX | RD | NC |
| 4 | Gr | NC | GND | TD |
| 5 | Yl | GND | — | RD |
| 6 | Bl | **no contact (firmware on ServoCAT: must be NC)** | — | — |

Directions are from each device's own point of view.

## Electrical level

- Not stated outright in either doc.
- Strong inference: RS-232. ServoCAT ships a passive RJ11-to-DB9 "ServoCAT Serial Adapter" for
  PC COM ports, and SkyFi uses its DB9 RS-232 port. Aaron confirmed Argo Navis and Sky Commander
  are RS-232.

## ServoCAT PC port (Gen 1/2; Gen 3 not covered), 6P4C

| Pos | Color | Function (ServoCAT side) | DB9 on adapter |
| --- | --- | --- | --- |
| 1 | Wh | **Firmware/RESET: must be NC** | NC |
| 2 | Bk | RX (receives PC TD) | 3 (TD) |
| 3 | Rd | TX (drives PC RD) | 2 (RD) |
| 4 | Gr | NC | NC |
| 5 | Yl | GND | 5 |
| 6 | Bl | **Firmware: must be NC** | NC |

- 9600 8N1. The doc recommends a readout rate of 2/s max.
- For full GoTo, the ServoCAT acts as "traffic cop": the planetarium connects to ServoCAT, and
  ServoCAT talks to the DSC.

## Argo Navis serial, 6P4C

| Pos | Color | Function |
| --- | --- | --- |
| 2 | Bk | TD |
| 3 | Rd | RD |
| 4 | Gr | GND |

## Sky Commander computer port = SkyTracker AUX2, 6P4C

The doc calls it a "4-pin RJ11" and numbers the pins left to right, facing the port.

| Pin (doc) | 6P4C pos | Color | Function |
| --- | --- | --- | --- |
| 1 | 2 | Bk | GND |
| 2 | 3 | Rd | NC |
| 3 | 4 | Gr | TD |
| 4 | 5 | Yl | RD |

- SkyTracker: 9600 8N**2**.

## Open questions

- ServoCAT's DSC-side port (the cable to Argo Navis/Sky Commander): pinout not in these docs.
- Gen 3 ServoCAT: not covered.
- Which device Trunnion's serial jack should imitate: **decided, Argo Navis** (PRD D13, ADR 0002).
