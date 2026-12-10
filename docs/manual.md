# Trunnion user manual

This manual is a work in progress. Sections are added as the hardware is settled.

## Operating temperature

| Limit | Air temperature around the box |
| --- | --- |
| Minimum | −10 °C (14 °F) |
| Maximum | +40 °C (104 °F) |

Trunnion is designed to work in this range with dew present (PRD N8). Inside the box it is warmer
than the air around it, so keep it out of direct sun.

## Encoders

Trunnion works with these US Digital incremental encoders:

| Series | Output option | Supported |
| --- | --- | --- |
| S2 | Single-ended, 5-pin connector | Yes |
| S6, H6 | S: single-ended, 5-pin connector | Yes |
| S6, H6 | D: differential, 10-pin connector | Yes, using only the A+ and B+ outputs |
| S6, H6 | H: high voltage | No. It needs 7.5–30 V and the encoder jack supplies 5 V |

Other output options have not been checked. The jack powers both encoders, up to 88 mA each.

### Encoder cable

The encoder jack is an RJ-45 (8P8C) with the Nexus DSC pinout. The usual cable is two flat
4-conductor cables crimped into one RJ-45 plug: pins 1–4 go to the azimuth encoder and pins 5–8 to
the altitude encoder. Keep each run to 2 m or less.

| Signal | Azimuth, RJ-45 pin | Altitude, RJ-45 pin | 5-pin encoder pin | 10-pin (D) encoder pin |
| --- | --- | --- | --- | --- |
| B | 1 | 5 | 5 | 10 (B+) |
| +5 V | 2 | 6 | 4 | 7 or 8 |
| A | 3 | 7 | 3 | 6 (A+) |
| Ground | 4 | 8 | 1 | 1 or 2 |

Leave the other encoder pins unconnected: the index outputs, and A− and B− on the 10-pin version.
Never connect A− or B− to ground.

Check every wire with a meter before you plug the cable in. A flat cable is easy to crimp in
reverse, and that swaps power with a signal.
