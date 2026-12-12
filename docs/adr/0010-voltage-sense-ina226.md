# 0010. Read the barrel and 5 V rail voltages with two INA226s on I2C0

- Status: accepted
- Date: 2026-12-07 (accepted 2026-12-09)
- Requirements: F7, F10, F19, F20, N7, N9, D12, D14
- Changes: ADR 0009 (the firmware can now tell that the barrel is present, and reads the rail it
  only estimated), ADR 0002 (two more parts on I2C0)
- Revised 2026-12-07 in review: INA226 instead of INA219, and a second INA226 on the 5 V rail.
  The INA219's 26 V limit sat below the barrel's surge clamp, and the owner found the INA226 the
  cheaper part.
- Revised 2026-12-08 with the carrier design v1.1 (owner): the barrel TVS is a TI TVS1800
  (≤ 23.4 V clamp at 27 °C) in place of the SMBJ18A, so the INA226's margin grows.
- Changed 2026-12-11 by ADR 0012 (owner): battery types with a warning and a cutoff replace the
  single threshold in decision 5, the core sheds load at the cutoff, and the barrel INA226's ALERT
  pin now drives the encoder switch's enable.
- Revised 2026-12-08 for ADR 0011: the RP2040 bridge and port C are gone. GP28 is now the Pi
  bay's running input, and the closed bridge-ADC option below has nothing left to reopen.
- Revised 2026-12-09 (owner): the part is the INA226AIDGSR (C49851), bought from stock. An earlier
  revision that day said JLCPCB's assembly library didn't list it and chose a pre-order of the
  INA226AIDGST (C2653870). The library does list it, so there is no pre-order.

## Context

Observers who power the box from a 12 V scope battery on the barrel input (N7) get no warning
before the battery runs flat. Running a lead-acid or AGM battery too low damages it. The D14 power
and dew hub will meter the whole kit, but it is deferred, and many observers will never buy one.

ADR 0009 also left two gaps:

- The firmware can't tell that the barrel is present, so F19 assumes 3 A whenever POWER is
  detached.
- F19 *estimates* what the 5 V rail can carry from the source table. ADR 0003 showed that from a
  5 V bank under 2 A of accessory load the rail can sag to about 4.6 V, below the Pi Zero 2 W's
  under-voltage warning at about 4.63 V, and the encoders need at least 4.5 V. Nothing measures
  the rail, so an under-powered eFinder is a guess, not a reading.

The core's own current is not useful (owner): it is a small part of a kit's draw and says nothing
about the battery. Voltages are what matter.

The carrier board gets one spin (owner): no build-test-respin loop and no per-board calibration
by users. Each reading has to be right from published, guaranteed specs.

Options considered:

1. **Nothing on the core; leave it to the D14 hub.** No cost; users without a hub get no warning,
   and the rail stays unmeasured.
2. **The RP2350's ADC through dividers.** No new parts, but rejected:
   - No free ADC pin. GP26/GP27 carry the POWER port's hub link (ADR 0009 decision 8), GP28 is
     the Pi bay's running input (ADR 0011), and GP29 (VSYS/3 on the Pico 2 W) is the clock pin
     of the CYW43 driver's PIO bus (`soypat/cyw43439` v0.2.0, `bus_pico_pio.go`), which has no
     VSYS support.
   - Its accuracy is not published. The RP2350 datasheet gives ENOB 9–9.5 bits (Table 1685) but
     leaves INL and DNL as "Details to follow" (section 12.4.5). The Pico board's reference is
     its 3.3 V switching regulator through 201 Ω, which Raspberry Pi calls "not great", with an
     offset of about 30 mV from the ADC's own current (Pico 2 datasheet, section 5.3). Worst case
     is about ±0.4 V at 11.8 V: too coarse for a lead-acid warning without calibration, and only
     building boards would show the real figure.
3. **An INA219 on the barrel, no shunt** (the first version of this ADR). Its inputs are rated to
   26 V absolute maximum, below the SMBJ18A's ~29 V peak clamp, so it needs protection parts that
   add their own error and can't be proven before the one spin. Since the TVS1800 replaced the
   SMBJ18A, its 24.7 V worst-case clamp sits 1.3 V under that limit, so the INA219AIDCNR
   (SOT-23-8, C87469, JLCPCB Extended, 8,888 in stock, $1.36 at 1 on 2026-12-09) would now fit
   with no protection parts. Not chosen: the margin is thin, its bus step is 4 mV against
   1.25 mV, and it has no VBUS pin or ID register. It stays the fallback if the INA226 can't be
   sourced; it is not pin- or footprint-compatible, so switching means a board change.
4. **Two INA226s, voltage only: one on the barrel, one on the 5 V rail** (the decision below).
   Bus input 0–36 V in operation and −0.3 to 40 V absolute maximum; bus gain error 0.1% maximum
   (0.02% typical), 50 ppm/°C drift, bus offset ±7.5 mV maximum (TI SBOS547C, August 2026,
   sections 5.1 and 5.5). Trimmed at the factory: no calibration, and it covers the surge clamp
   with no extra parts. The automotive INA226-Q1 adds nothing here at about nine times the price.
5. **An unpopulated footprint.** Builders on 12 V would hand-fit a small part, and most would
   not.

## Decision

Fit two INA226s on every board (JLCPCB places them, ADR 0007), each a voltmeter on I2C0 with no
shunt resistor. The part is the commercial **INA226AIDGSR** (VSSOP-10, LCSC C49851, JLCPCB
Extended, Economic and Standard PCBA). On 2026-12-09 JLCPCB's assembly library had 31,525 in
stock, minimum 1, at $0.664 each, $0.5512 from 10 and $0.4727 from 30 (owner). The INA226AIDGST
(C2653870) is the same die and package on a smaller reel; JLCPCB had none in stock and offered it
only as a pre-order. It fits the same footprint if the AIDGSR ever runs out. Not
the INA226AQDGSRQ1 (C2653835, $5.96 at 1). Nyfea's FINA226M clone (C56445416) is cheaper, but
its specs are not TI's and it would need its own datasheet check; not chosen.

1. **Barrel sense.** One INA226's VBUS pin reads `VIN_BARREL`, after the reverse-polarity FET and
   the TVS, ahead of the priority switch (ADR 0009 decision 2). Its shunt inputs are tied
   together to the same node. The barrel TVS1800's clamp (≤ 24.7 V worst case; the SMBJ18A
   it replaced clamped near 29 V) is inside the 36 V operating range
   and well inside the 40 V absolute maximum on VBUS, IN+ and IN− (SBOS547C, section 5.1).
2. **Rail sense.** The other INA226's VBUS pin reads the shared 5 V rail (ADR 0003) at the node
   that feeds the port load switches, so it sees what every source delivers: the buck, the 5 V
   fallback and USB/DATA. Shunt inputs tied together to that node.
3. **No shunt, no current.** The core's current is not measured (owner). Only the bus-voltage
   register is used.
4. **Addresses.** Strap the two parts (A0/A1) to addresses no planned header sensor uses. Avoid
   0x40 (HTU21D, Si7021, HDC1080) and 0x44/0x45 (SHT3x, SHT4x); 0x4E and 0x4F are candidates.
   The PD trigger's address must not clash either. Confirm the strap table in the datasheet.
5. **Battery warning (F20).** Read the barrel every few seconds, never per `Q` (N4). Show it in the
   web page (F7) and on the console (F10). Warn below a threshold the observer sets for their
   battery. At 11.8 V the INA226's worst-case error is about ±0.02 V (0.1% gain plus 7.5 mV
   offset). *Superseded by ADR 0012:* the observer picks a battery type with a warning and a
   cutoff voltage, and below the cutoff the core sheds load.
6. **Barrel detection (F19).** A barrel reading above about 6 V means the barrel is connected. The
   firmware uses that in ADR 0009's source-capacity table instead of assuming it.
7. **Rail warning (F19).** Read the rail every second or so, never per `Q`. Below about 4.8 V
   (*estimate*), warn that the source can't carry the attached accessories, whatever the source
   table says. 4.8 V leaves room for the drop across a port's load switch at 1 A, so a device on
   the port still sees about 4.7 V, above the Pi Zero 2 W's 4.63 V. Short dips are left to ADR
   0003's hold-up; this warning is for a sustained sag. It warns; it never turns a port off.
8. The threshold rules, barrel detection and unit scaling are plain Go in `internal/` with
   table-driven tests. One INA226 driver, used for both parts, is an adapter behind an interface;
   tests use a fake.

## Consequences

- An observer on a 12 V battery sees its voltage and gets a low-battery warning, with or without
  a D14 hub. With a hub, the hub's metering is the better figure; the core's reading backs it up.
- The barrel INA226 reads `VIN_BARREL` ahead of the priority switch, so it sees the battery
  whichever source runs the core. With a 9 V PD bank on POWER, the bank runs the core and a
  battery on the barrel is only watched, drawing about 14 µA into the VBUS pin (830 kΩ input
  impedance, SBOS547C) for the reading.
- F19 knows whether the barrel is present, and it warns on a measured rail sag, not only on its
  estimate. A weak bank without PD, or a laptop on USB/DATA running an eFinder, now shows up as a
  reading.
- No calibration step for builders or users, and no surge-protection parts for the sense inputs.
- Two INA226AIDGSRs cost about $1.10 a board at 5 boards and $0.95 at 15, inside the N9 margin,
  plus one $3.07 loading fee an order. They come from stock, so they add no sourcing time. Check
  stock again before ordering (ADR 0007).
- I2C0 carries three parts on the board (PD trigger, two INA226s) plus whatever sits on the
  header. A short on the header cable can hang the bus and stop every reading; the firmware must
  time out and recover I2C transfers, not block on them.
- The barrel reading is the voltage under the kit's load, not the battery's resting voltage. The
  default threshold allows for that; it is a warning, not a state-of-charge figure.
- The rail reading is taken at the board, not at the accessory's end of its cable. The 4.8 V
  threshold allows for the load switch, not for a long or thin cable.
- The INA226s' ALERT pins go to no GPIO: there is no spare one (ADR 0002). The firmware polls.
  Since ADR 0012 the barrel INA226's ALERT drives the encoder switch's enable instead.
- Bench checks (confirmation, not design decisions): barrel reading from 7 V to 16 V against a
  meter; rail reading from a 9 V PD bank and from a 5 V bank under 2 A of accessory load; no I2C
  address clash with the PD trigger and the header sensors planned so far.
- Revisit if D14 lands and makes the core's barrel reading redundant.
- **Considered and closed: the bridge RP2040's ADC for the rail** (owner, 2026-12-07). The
  bridge's unassigned ADC pins (GPIO26–29) could read the rail through a divider and send it to
  the RP2350 as a status frame, saving the second INA226. Kept the INA226:
  - The ADC needs a precision reference to fit the 3.5% margin (4.8 V against 4.63 V). The
    bridge's 3.3 V regulator alone, at 1–2%, plus the divider and ADC errors, leaves no proven
    margin for one spin.
  - The candidate references (TL431, LM4040) are JLCPCB Extended parts (owner), so they add a
    loading-fee part type. The second INA226 adds none: it shares the barrel part's number.
  - At 5 boards the two routes cost about the same; at 15 or more the ADC route saves 20–30
    cents a board, not worth a datasheet error budget, bridge C code, a new link frame and a
    reading that depends on the bridge.
  Reopen if ADR 0007's Extended-part count adds a Basic or fee-free precision reference.
  Moot since ADR 0011 removed the bridge (2026-12-08).
