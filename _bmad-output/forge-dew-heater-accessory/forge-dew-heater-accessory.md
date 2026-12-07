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
- It is the kit's 12 V power hub: battery in; heater/fan ports and a 12 V feed to the core out; all
  metered, so battery used and time left cover the whole kit
- 5 identical ports, each its own MOSFET with PWM, every one rated for a 2" EP strap; any port is a
  strap or a cooling fan (visual Dobs and SCTs use fans), assigned on the handset
- One ambient temperature/humidity sensor; 2 temperature-probe ports (no strap with a built-in
  sensor is on the market)
- Automatic mode with low/med/high override; pre-heat at power-up
- Battery: show time left at the current draw; the observer decides
- No display or controls on the box. The handset is the universal control for every accessory,
  including channel setup, which needs a self-describing channel model (ASCOM Switch /
  ObservingConditions semantics) so the handset can draw menus for accessories it wasn't written for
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

## Parked (technical, for design)

- Hub-to-core link (WiFi client vs accessory port), ground path for heater PWM current,
  self-powered port class, running the last settings with the core absent, sensor placement
- Build order against the eFinder: doesn't change the design
