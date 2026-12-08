# 0010. Read the barrel input voltage with an INA219 on I2C0

- Status: proposed
- Date: 2026-12-07
- Requirements: F7, F10, F19, F20, N7, N9, D12, D14
- Changes: ADR 0009 (the firmware can now tell that the barrel is present), ADR 0002 (a second
  part on I2C0)

## Context

Observers who power the box from a 12 V scope battery on the barrel input (N7) get no warning
before the battery runs flat. Running a lead-acid or AGM battery too low damages it. The D14 power
and dew hub will meter the whole kit, but it is deferred, and many observers will never buy one.

The core has no spare GPIO or ADC pin: GP26/GP27 carry the POWER port's hub link (ADR 0009
decision 8). A reading therefore has to come over I2C0, which already carries the PD trigger.

The core's own current is not useful (owner): it is a small part of a kit's draw and says nothing
about the battery. The battery's voltage is what matters to an observer on 12 V.

ADR 0009 also left a gap: the firmware can't tell that the barrel is present, so F19 assumes 3 A
whenever POWER is detached.

Options considered:

1. **Nothing on the core; leave it to the D14 hub.** No cost; users without a hub get no warning.
2. **A divider into an I2C ADC (MCP3221 or ADS1015 class).** About $0.80–1.80 at volume
   (*estimate*), plus a divider that draws current from the battery all the time.
3. **An INA219 reading the barrel node directly, with no shunt** (the decision below). It measures
   up to 26 V on its bus input with no divider, for about $0.40–0.80 at volume (*estimate*).
4. **An INA226** (36 V bus input). Same idea with more headroom and accuracy, about $1.00–1.50.
5. **An unpopulated footprint for option 3.** Costs nothing by default, but builders on 12 V would
   hand-fit a small part, and most would not.

## Decision

Fit an INA219 on every board (JLCPCB places it, ADR 0007), reading `VIN_BARREL` as a voltmeter on
I2C0.

1. **Voltage only.** Its shunt inputs are tied together to `VIN_BARREL`, after the reverse-polarity
   FET and TVS. No shunt resistor is fitted; the core's current is not measured.
2. **Surge margin.** The INA219's absolute maximum on its inputs is 26 V, below the SMBJ18A's
   peak clamp of about 29 V. At layout, either add a series resistor and a clamp ahead of the
   INA219's inputs, sized against its input bias current so the reading error stays small, or
   switch to the INA226 (option 4). Check both against the datasheets.
3. **Address.** Strap it to an I2C address that no planned header sensor uses. Avoid 0x40
   (HTU21D, Si7021, HDC1080) and 0x44/0x45 (SHT3x, SHT4x); 0x4F (A0 and A1 to SCL) is a
   candidate. The PD trigger's address must not clash either.
4. **Firmware (F20).** Read the voltage every few seconds, never per `Q` (N4). Show it in the web
   page (F7) and on the console (F10). Warn below a threshold the observer sets for their battery
   (default 11.8 V for 12 V lead-acid or AGM, *estimate*; LiFePO4 users can lower it or turn it
   off, since their packs cut off on their own). The core warns; it never turns anything off.
5. **Barrel detection (F19).** A reading above about 6 V means the barrel is connected. The
   firmware uses that in ADR 0009's source-capacity table instead of assuming it.
6. The threshold rule, barrel detection and unit scaling are plain Go in `internal/` with
   table-driven tests. The INA219 driver is an adapter behind an interface; tests use a fake.

## Consequences

- An observer on a 12 V battery sees its voltage and gets a low-battery warning, with or without
  a D14 hub. With a hub, the hub's metering is the better figure; the core's reading backs it up.
- The INA219 reads `VIN_BARREL` ahead of the priority switch (ADR 0009 decision 2), so it sees
  the battery whichever source runs the core. With a 9 V PD bank on POWER, the bank runs the core
  and a battery on the barrel is only watched, drawing tens of µA for the reading.
- F19 knows whether the barrel is present.
- About $0.40–0.80 a board (*estimate*), inside the N9 margin. Check JLCPCB stock before layout.
- I2C0 carries two parts on the board (PD trigger, INA219) plus whatever sits on the header. A
  short on the header cable can hang the bus and stop both readings; the firmware must time out
  and recover I2C transfers, not block on them.
- The reading is the voltage under the kit's load, not the battery's resting voltage. The default
  threshold allows for that; it is a warning, not a state-of-charge figure.
- Bench checks before layout: reading accuracy from 7 V to 16 V against a meter; the surge path
  with a 16 V input and a transient at the TVS; no I2C address clash with the PD trigger and the
  header sensors planned so far.
- Revisit if the INA226's headroom proves cheaper than the INA219's protection parts, or if D14
  lands and makes the core's reading redundant.
