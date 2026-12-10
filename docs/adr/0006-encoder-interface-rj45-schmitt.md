# 0006. Encoder interface: RJ-45 with Nexus pinout and Schmitt buffers

- Status: proposed
- Date: 2026-12-06
- Requirements: F1, N1, N2, N8, N10, D8

## Context

Two 5 V quadrature encoders feed PIO1 on GP18–GP21 (ADR 0002). Rule 3 bans 5 V on any GPIO. The
cables run 1–2 m across a telescope in the cold and dew. Users already own Nexus DSC and
StarMaster-style harnesses with Y-cables to the two encoders.

## Decision

- **Connector:** one 8P8C (RJ-45) jack with the Nexus DSC pinout: 1 Az B, 2 +5 V, 3 Az A, 4 GND, 5
  Alt B, 6 +5 V, 7 Alt A, 8 GND. Runner-up: two RJ-11 jacks, one per axis.
- **Input chain, per line:** a 2.7 kΩ (0805) pull-up to `+5V_ENC` at the jack, 220 Ω (0805) in series,
  an SRV05-4 ESD array, then 1 kΩ in series and 47 pF to GND (corner ≈ 3.4 MHz), then a
  Nexperia 74LVC2G17GW Schmitt buffer at 3.3 V into the GPIO. Its inputs tolerate 5.5 V,
  including when unpowered. Runner-up: series resistor plus clamp diodes straight into the GPIO.
- **Supply:** `+5V_ENC` comes from a TPS2553 limited to about 300 mA (ADR 0005),
  with 22 µF + 100 nF at the jack.
- **Supported encoders** (owner, 2026-12-09): US Digital S2, and S6 and H6 with the S
  (single-ended) or D (differential) output. D is wired single-ended: A+ and B+ only, A− and B−
  left open. The H option is not supported, since it needs 7.5–30 V.

## Consequences

- Existing Nexus/StarMaster cables plug straight in. The StarMaster rocker-box jack carries only
  the eight encoder pins, no serial (owner, 2026-12-09).
- The GPIO never sees 5 V, and the Schmitt inputs clean up slow edges on long cables (N1).
- The filter keeps margin above N2's 1 MHz. Open-collector encoders will be slower. The
  supported encoders drive both ways, so this doesn't apply to them.
- The encoders guarantee a high of only 2.0 V at full load (S2, and S6/H6 with S outputs), about
  the buffer's highest threshold. The 2.7 kΩ pull-up adds margin; Broadcom requires the same
  value on its HEDS-9040/9140 modules, the family US Digital's EM1 replaces. US Digital gives no
  value for the EM2 in the 10,000 CPR encoders. Was 10 kΩ until 2026-12-09.
- The usual cable is two flat 4-conductor runs, wired B, +5 V, A, ground. +5 V separates A from
  B, which only helps if it is quiet, hence the capacitors at the jack.
- The 220 Ω resistor limits current into the ESD array from a 6P4C RS-232 cable pushed into the
  8P8C jack by mistake (ADR 0002 rule 9): under about 40 mA at ±12 V, which the array and the
  encoder rail absorb indefinitely. It also limits ESD surge current. With the pull-up on the
  jack side it forms no divider with open-collector encoders.
- Two SOT-363 buffers, one ESD array, twelve resistors and six capacitors, about $0.15.
