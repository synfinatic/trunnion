---
idea: "Microprocessor-controlled dew heater as a Trunnion accessory: own MCU and 12 V supply, controlled from the single handset via the core"
goal: "Test whether it holds up, and make it better"
status: hardened
---

# Forge: dew heater and power hub accessory

## Locked

- Customer: an existing Trunnion user who won't pay $225 for a DewMaster2. Price well under that
- Promise: set it and forget it. Clear optics until dawn, and a straight answer on battery time
- Why it's needed: on a frosty night the owner had no idea of energy used, throttled down to save
  battery, fell behind, and a cold 2" EP can't be recovered once fogged. So: a trustworthy energy
  figure, and heating early from dew-point margin rather than after fogging
- Positioning: a Celestron Smart DewHeater and Power Controller for non-Celestron scopes, aimed at
  the original Pegasus DewMaster's visual niche (DewMaster2 went the imaging route)
- It is the kit's 12 V power hub: battery in; heater/fan ports and a feed to the core out (9 V PD
  on USB-C since PRD v0.13); all metered, so battery used and time left cover the whole kit
- Up to 12 heater outputs, each its own MOSFET with PWM, every one rated for a 2" EP strap, and up
  to 4 separate, cheaper PC-fan headers (3- or 4-pin: GND, +12 V, tach, 25 kHz PWM) for cooling
  fans (visual Dobs and SCTs use fans). A fan is one speed control and one RPM sensor; the hub
  raises a stall alert. Replaces "5 identical ports, each a strap or a fan" (owner, 2026-12-12,
  ADR 0013)
- One hub per core, on the POWER port only: a user who needs more buys or builds a bigger hub
  (owner, 2026-12-12)
- One ambient temperature/humidity sensor; 2 temperature-probe ports (no strap with a built-in
  sensor is on the market)
- Automatic mode with low/med/high override; pre-heat at power-up
- Battery: show time left at the current draw; the observer decides
- No display or controls on the box. The handset is the universal control for every accessory,
  including heater and fan setup, which needs self-describing controls and sensors (ASCOM Switch /
  ObservingConditions semantics; ADR 0013) so the handset can draw menus for accessories it
  wasn't written for
- Comes after the handset (Phase 2+); without one it has no way to be configured or to alert

## Rejected

- Alpaca exposure: Trunnion is for visual observers, and their apps don't drive dew heaters
- Dew-only box metering only heaters: the battery figure would be a guess, which caused save mode
- Automatic power rationing to reach dawn: the observer makes the call
- Own display, LED or buzzer: cost; the handset does it

## Weak points

- Hammer bias (owner's words): integrated partly because Trunnion exists
- Battery monitoring's value to visual users is only "might be useful"
- Pegasus moved its dew line toward imagers; the visual-only niche may be small
- With no handset, a "battery won't make dawn" warning reaches no one

## Settled after hardening (2026-12-07, PRD v0.13)

- Hub-to-core link: one stock USB-C cable into the core's POWER port. The hub is a PD source
  offering 9 V; data is 3.3 V TTL serial on D+/D−, with port A's crossover rule (ADR 0009
  decision 8). The hub speaks first; the core stays silent until it hears a valid hello. The
  core fits the resistors, clamps and routing in Phase 1; the firmware comes with this hub
- Rejected for the link: WiFi (the link would fail with WiFi, and the hub would need a radio);
  port B or C (they push 5 V out, the wrong way for a hub that powers the core); USB/DATA with
  the hub as USB host (takes the Mac's port, ADR 0009)
- Metering: an INA228-class monitor with a shunt on the battery input, using its hardware
  charge and energy counters. Voltage alone can't show a LiFePO4's state of charge (flat at
  about 13.0–13.3 V for most of it). The INA260 (built-in shunt, ~$5–9) was the starting idea;
  the INA228 is cheaper, and JLCPCB places it, so its 0.5 mm pitch doesn't matter (ADR 0007)
- The core's feed is its own switched, metered output. Heaters are cut before the core: losing
  the core loses the encoder counts and the alignment; a fogged EP can wait
- A hard low-voltage floor (about 10.5–11 V, for lead-acid and AGM) is battery protection, not
  rationing: above it the hub only warns; at it, the hub cuts the heaters, then the core.
  LiFePO4 packs have their own battery management cutoff

## Parked (technical, for design)

- Ground path for heater PWM current inside the hub, self-powered port class, running the last
  settings with the core absent, sensor placement
- Build order against the eFinder: doesn't change the design
