# Trunnion user manual

This manual is a work in progress. Sections are added as the hardware is settled.

## Operating temperature

| Limit | Air temperature around the box |
| --- | --- |
| Minimum | −10 °C (14 °F) |
| Maximum | +40 °C (104 °F) |

Trunnion is designed to work in this range with dew present (PRD N8). Inside the box it is warmer
than the air around it, so keep it out of direct sun.

## 12 V battery

Trunnion runs from a 7–16 V battery on the barrel input. In the web page, pick your battery type:
lead-acid (deep-cycle, AGM or gel), LiFePO4, Li-ion, or custom. The type sets two voltages, which
you can change; the warning must stay above the cutoff. Picking a new type replaces values you
edited, after asking. Until you pick a type, Trunnion warns at 11.8 V and never cuts off.

- **Warning:** below it, the web page and the USB console warn that the battery is low.
- **Cutoff:** below it for about 30 seconds, Trunnion shuts the eFinder down cleanly, then turns
  off the accessory ports, the encoders and WiFi. The status LED flashes three times fast, pauses
  two seconds and repeats. A handset shows that the box is shutting down until its port turns off.

After a cutoff, unplug the battery. Trunnion still draws a little from it while plugged in. To
start again, charge or swap the battery and plug it back in. If it still reads below the warning
voltage, WiFi comes up so you can see why, but the ports and encoders stay off.

A battery's voltage climbs back after it rests, lead-acid most of all. A nearly flat battery can
read above the warning voltage again, and Trunnion starts when you plug it back in. It will soon
cut off again, and running lead-acid flat shortens its life. Charge the battery before you use it
again.

The cutoff can come early when the voltage at the box sags for other reasons: a cold Li-ion pack,
a dew heater on the same battery, or a long, thin cable. A short dip doesn't count, but a sag that
lasts does. Lower the cutoff a little, or use a thicker or shorter cable.

Don't want a cutoff? There is no off switch: pick "custom" and set both voltages low, for example
a warning of 9.5 V and a cutoff of 9 V. Your battery's own protection is then all that stops it
being drained.

Don't use a car starting battery: it is built for short bursts and is damaged by deep discharge.
If you must, pick "custom" and raise both voltages: a warning of about 12.4 V and a cutoff of
about 12.2 V.

If a 9 V USB-C PD power bank on the POWER port is running Trunnion, the battery is only watched:
you get the warning, but nothing turns off. If the bank runs out, the battery takes over and the
cutoff applies.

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
