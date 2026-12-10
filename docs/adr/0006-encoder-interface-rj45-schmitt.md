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
- **Input chain, per line:** a 10 kΩ pull-up to `+5V_ENC` at the jack, 220 Ω (0805) in series,
  an SRV05-4 ESD array, then 1 kΩ in series and 47 pF to GND (corner ≈ 3.4 MHz), then a
  Nexperia 74LVC2G17GW Schmitt buffer at 3.3 V into the GPIO. Its inputs tolerate 5.5 V,
  including when unpowered. Runner-up: series resistor plus clamp diodes straight into the GPIO.
- **Supply:** `+5V_ENC` comes from a TPS2553 limited to about 300 mA (ADR 0005).

## Consequences

- Existing Nexus/StarMaster cables plug straight in. The StarMaster rocker-box jack carries only
  the eight encoder pins, no serial (owner, 2026-12-09).
- The GPIO never sees 5 V, and the Schmitt inputs clean up slow edges on long cables (N1).
- The filter keeps margin above N2's 1 MHz. Open-collector encoders with 10 kΩ pull-ups will be
  slower. The reference scope's US Digital S2 encoders drive both ways, so this doesn't apply to
  them.
- The 220 Ω resistor limits current into the ESD array from a 6P4C RS-232 cable pushed into the
  8P8C jack by mistake (ADR 0002 rule 9): under about 40 mA at ±12 V, which the array and the
  encoder rail absorb indefinitely. It also limits ESD surge current. With the pull-up on the
  jack side it forms no divider with open-collector encoders.
- Two SOT-363 buffers, one ESD array and four resistors, about $0.15.
