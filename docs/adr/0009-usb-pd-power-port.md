# 0009. A separate USB-C power port with a fixed 9 V PD request

- Status: accepted
- Date: 2026-12-07
- Requirements: D12, D14, F10, F12, F15, F17, F19, N6, N7, N9, U8
- Supersedes in part: ADR 0003 (its "no USB PD" and its CC-reading source table). ADR 0003's
  hold-up for the core, 3 A buck and port warnings stay.
- Changes: ADR 0002 (rules 2, 4, 5, 6 and 7, GP26/GP27, the I2C bus, PIO2).
- Changed 2026-12-11 by ADR 0012: a battery on the barrel has a low-battery cutoff; with a 9 V
  PD bank running the core, the battery is only watched.
- Revised 2026-12-07 for PRD v0.13: the POWER port's D+/D− carry a 3.3 V TTL serial link to
  GP26/GP27, so the D14 power and dew hub can power the core and talk to it over one USB-C cable
  (decision 8). GP26/GP27 are no longer spare.
- Revised 2026-12-07 for PRD v0.13: the ideal-diode OR at the buck input becomes a priority
  power switch that prefers POWER at 9 V over the barrel (decision 2), so a bank runs the core
  while a battery on the barrel is only watched (ADR 0010).
- Revised 2026-12-08 with the carrier design v1.1 (owner): the barrel TVS is a TI TVS1800 (the
  SMBJ18A's 29.2 V clamp exceeds the TPS2121's 24 V), and decision 8 now says how the HUSB238
  is kept off D+/D−.
- Revised 2026-12-09 (owner): the trigger's current setting is 2 A, so POWER has two outcomes, 9 V
  or 5 V, and firmware never changes the choice. The manual recommends a PD bank of 20 W or more,
  and the bench checks need three ordinary sources.
- Revised 2026-12-09 with the carrier design v1.2.5 (owner): POWER's priority threshold is about
  6.5 V, was about 7 V (decision 2).

## Context

The box has one USB-C port that is both the power input and the Pico's USB data port (ADR 0002,
rule 2). A power bank in that port leaves no way to plug in a laptop, so wired BBox and the
debug console (F10) need the 12 V barrel. We don't know how many observers carry a 12 V
battery.

Wired BBox is no longer a corner case. SkySafari 7 runs on Apple Silicon Macs at no extra cost
(owner), so a Mac on a USB cable at the eyepiece will be a normal setup (U8). The same cable is
used for bench work, flashing (F17) and the console. A Mac can power the board by itself, but then
it feeds the core and any eFinder from its own battery, in the cold, all night.

ADR 0003 also left a voltage problem: from a 5 V bank under 2 A of accessory load, about 4.6 V
reaches an eFinder, close to the Pi Zero 2 W's under-voltage warning at about 4.63 V. Only the
12 V input solved it.

ADR 0003 rejected USB PD as "a PD controller, its layout and a lot of firmware". That option came
with a firmware power manager. A fixed PD trigger needs neither: a small chip asks the source for
one voltage, set by a resistor, with no firmware involved.

Options considered:

1. **Keep one port and document it.** The laptop powers the board when wired; eFinder users use
   12 V. Costs nothing; the Mac-plus-bank setup stays impossible.
2. **A second, power-only USB-C port at 5 V.** Solves the port conflict. The 5 V cable-drop
   problem stays.
3. **A second, power-only USB-C port with a fixed 9 V PD request into the existing 7–16 V buck**
   (the decision below). Solves the port conflict and the voltage problem for any bank that
   offers PD at 9 V.
4. **Option 3 with a CC-only trigger (CH224K or IP2721 class, no I2C).** Cheaper by a few cents,
   but the firmware can no longer learn what the source offers: PD signals on the CC lines, so
   the ADC reading ADR 0002 rule 4 relies on would load the line and has to go. F19 would lose its
   source capacity.

A later question shaped the POWER port's data pins. The D14 power and dew hub (deferred, PRD)
holds the 12 V battery and is meant to feed the core, and it needs a data link to the core for
its readings and settings. A 12 V barrel lead carries no data, so a hub on the barrel needs a
second cable. Options for the hub link:

- **The hub on USB/DATA (5 V, with the hub as USB host).** One cable, but it takes the port this
  ADR frees for the Mac, and the core's one USB device port would need several channels.
- **The hub on POWER for power, plus WiFi for data.** One cable, but the link fails with WiFi,
  and the hub needs a radio.
- **The hub on POWER, with TTL serial on POWER's D+/D−** (decision 8). One stock C-to-C cable
  carries 9 V PD and data, the way port A carries 5 V and serial to the handset.

A third question shaped the buck's input. An ideal-diode OR lets the higher voltage win, so with
both connected a 12–13 V battery on the barrel feeds the core and a 9 V PD bank sits idle. An
observer who brings a bank for the core and a battery for the heaters wants the opposite: the
bank runs the core, and the core only watches the battery (ADR 0010). Options for choosing the
source:

- **Ideal-diode OR (the first version of this ADR).** No parts to choose; the battery always
  wins.
- **A physical source switch.** It must break before it makes, or it ties 12 V into the bank's
  VBUS, so the core loses power for a few ms on every change and may reset and lose its counts.
  One position leaves the box dead when only the other source is plugged in, which the "no power
  switch" decision (F18) avoided. It adds an opening for dew, needs a through-hole part rated for
  2 A at 16 V, and still needs back-feed protection. Rejected.
- **A priority power switch** (decision 2). Hardware prefers POWER at 9 V and falls back to the
  barrel on its own, with no setting and no opening.

## Decision

Add a power-only USB-C port, "POWER", with a PD sink trigger that asks for 9 V and reports over
I2C what the source offers. The existing USB-C port becomes data first, "USB/DATA", and still
powers the board when nothing else does.

1. **PD trigger.** A HUSB238-class sink controller on the POWER port's CC lines. A resistor sets
   the 9 V request, so it works before and without firmware. It sits on I2C0 (GP12/GP13, the
   expansion header's bus) and reports the negotiated PD contract or, without PD, the Type-C
   current the source advertises (check both in the datasheet at layout). Its I2C address must
   not clash with the sensors planned for the header.
   - **Two outcomes.** The resistors ask for 9 V at 2 A. A source that offers 9 V at 2 A or more
     (normally any of 18 W or larger) gives 9 V. Anything else gives 5 V (decision 3), including
     the few that offer 9 V at less than 2 A (HUSB238 Rev 2.0, "RDO determination").
   - **Firmware only reads the result.** It could request a weaker 9 V offer over I2C, but that
     helps few sources, the datasheet doesn't say what current is requested that way, and a source
     that answers with a hard reset could reboot the box. Rejected (owner): simple and predictable
     wins.
2. **9 V path and source priority.** A priority power switch (TPS2121 class, the part the
   carrier design already uses on the 5 V rail) feeds the buck's input. Its first input is POWER
   VBUS; its second is the 12 V barrel after its reverse-polarity protection.
   - **POWER wins only at PD voltage.** The priority threshold (a divider on the first input) is
     set at about 6.5 V. A 9 V PD contract wins even though the battery's voltage is higher; a bank
     at 5 V (no PD, decision 3) does not, so the barrel keeps the buck running.
   - **Automatic fallback.** If the bank dies or is unplugged, the switch moves to the barrel. The
     core rides through the change on its hold-up (ADR 0003). When a bank is plugged in, VBUS
     starts at 5 V and the switch moves to POWER once PD reaches 9 V.
   - **No back-feed.** The switch blocks reverse current, so neither source drives the other: no
     12 V out of the USB-C socket into a bank. It replaces the ideal diode on this path.
   - Its input rating must cover the barrel's surge clamp. The TPS2121's inputs are rated to
     24 V, so the carrier uses a TI TVS1800 flat-clamp TVS (≤ 23.4 V at 27 °C), not the
     SMBJ18A (29.2 V). The TVS1800's margin at high temperature is an open question in the
     carrier design.

   The buck (ADR 0003: ≥ 18 V in,
   3 A out, 5.1–5.2 V) makes the 5 V rail. 9 V is chosen over 12 V because nearly every PD bank
   offers 9 V and fewer offer 12 V. At 3 A out the buck draws about 1.9 A at 9 V, inside an 18 W
   bank's 9 V / 2 A contract.
3. **5 V fallback.** A bank without PD, or a charger that refuses 9 V, leaves VBUS at 5 V. The
   buck cannot make 5.1 V from 5 V, so POWER VBUS also reaches the 5 V rail through a load switch
   with over-voltage cut-off near 6 V (5.8–6.2 V over tolerance), followed by an ideal diode. At
   9 V the switch stays open. The rail then behaves as ADR 0003 describes for a bank.
4. **Data port power.** USB/DATA VBUS reaches the 5 V rail through its own ideal diode, so a laptop
   alone runs the board on the bench, as today. Its CC lines carry 5.1 kΩ Rd so a USB-C laptop
   turns VBUS on. The diodes stop the rail from feeding back into the laptop. When the buck is
   running, its 5.1–5.2 V wins over the laptop's 5 V and the laptop supplies almost nothing.
5. **Keep-alive (F15)** moves from the USB input to the 5 V rail, so its pulses draw the same
   power from any source. The firmware sends pulses only when POWER is attached: not on the
   barrel, which doesn't sleep, and not on a laptop.
6. **Source capacity for F19** comes from the PD trigger over I2C, not from ADC readings of CC
   (table below).
7. **GP26/GP27** no longer read CC (ADR 0002 rule 4 goes). They carry the POWER port's serial
   link (decision 8).
8. **Hub link on POWER's data pins (D14).** POWER's D+ and D− carry 3.3 V TTL serial, with the
   same crossover rule as port A: the core transmits on D+ (GP26) and receives on D− (GP27); a
   hub transmits on D− and receives on D+. Each line has a series resistor and an ESD clamp at the
   socket, as on port A. GP26/GP27 are not 5 V tolerant, so these are required.
   - **A PIO UART.** Both hardware UARTs are taken (port A, bridge link). The UART loads into
     PIO2 after the bridge is flashed, so the encoders' block (PIO1, F1) is untouched. Flashing
     the bridge again stops the link for that time.
   - **The hub speaks first.** GP26 stays an input (high impedance) until the core receives a
     valid hello from a hub on GP27. Only then does it drive D+. Until then the core sends
     nothing, so a charger that shorts D+ to D− (USB BC 1.2), a charger that holds them at
     2.0–2.7 V, or a laptop's USB signals cause no echo, no false link and no damage.
   - **The PD trigger must leave D+/D− alone.** The HUSB238 has D+/D− pins for BC 1.2 and Apple
     detection; the carrier leaves them unconnected, so only its CC pins reach the port. A
     trigger that drives voltages on D+/D− (QC modes, such as the CH224Q) is ruled out. Hynetek
     to confirm the open pins are allowed (carrier design, open question 23).
   - **The hub is a PD source offering 9 V.** Without PD the core still runs from its 5 V, with
     ADR 0003's headroom.
   - The link uses the accessory protocol designed with the handset (D14 needs self-describing
     channels anyway), at port A's rate and framing. Detection and framing are plain Go in
     `internal/` with fakes; the PIO program is a thin adapter.
   - Phase 1 fits the resistors, clamps and routing. The firmware comes with D14.

Source capacity used by the F19 warning rule:

| What the core reads | Capacity on the 5 V rail |
| --- | --- |
| PD contract at 9 V (POWER feeds the buck, barrel or not) | 3.0 A (the trigger takes 9 V only at 2 A or more: 9 V × 2 A × 0.85 ÷ 5.1 V) |
| PD contract at 5 V (no 9 V offer at 2 A or more) | min(3.0 A, the listed 5 V current) |
| No PD, Type-C current 3 A | 3.0 A |
| No PD, Type-C current 1.5 A | 1.5 A |
| No PD, default USB power | Unknown: warn only when an eFinder is attached |
| No 9 V PD contract, barrel present (barrel feeds the buck) | 3.0 A (the buck's rating) |
| Only USB/DATA (a laptop) | Unknown: warn only when an eFinder is attached |

Since ADR 0010 the firmware knows the barrel is present from an INA226's reading of
`VIN_BARREL`. With POWER detached and no barrel reading, USB/DATA is the only source left, so the
capacity is unknown (the table's last row). This replaces ADR 0003's 3 A for no voltage on CC,
which meant the barrel. With both connected, the priority switch makes the source
known: a 9 V PD contract means POWER feeds the buck; anything else with a barrel reading means the
barrel does, whatever 5 V a bank on POWER adds. So with the barrel present, its row applies
instead of the 5 V contract and Type-C rows. The 5 V contract row uses the listed current because
the trigger may request less than the source offers (its setting is 2 A). A second INA226 reads
the 5 V rail itself (ADR 0010), so a sustained sag below about 4.8 V warns whatever the table
says. The rule is plain Go with table-driven tests (`internal/power`).

Estimated added cost (small quantity, not quoted): USB-C socket ~$0.15–0.30, PD trigger
~$0.40–0.70, OVP load switch ~$0.20–0.40, priority power switch ~$0.80–1.20, one ideal diode
~$0.30, series resistors and ESD on POWER's D+/D− ~$0.05–0.10. About $1.90–3.00 a board,
inside the N9 margin (*estimate*). Check JLCPCB stock for each part before layout (ADR 0007).

## Consequences

- An observer can run SkySafari 7 on a Mac over the USB/DATA cable while a power bank powers the
  box, accessories included (U8).
- With a PD bank, the 5 V rail is regulated by the buck, as from a 12 V battery. The cable-drop
  worry from ADR 0003 goes away, and an eFinder runs from a bank.
- With a bank that doesn't do PD, nothing is worse than ADR 0003. The core still rides through
  dips on the hold-up and warns.
- The manual recommends a PD bank rated 20 W or more, above all with the Pi fitted. A bank that
  offers only 5 V at 3 A has about the same power, but the rail is not regulated and sags to about
  4.6 V at 2 A (ADR 0003). The F19 rail warning covers anyone who uses one.
- The box has five USB-C openings: A "HANDSET", B "USB", C "USB", "POWER" and "USB/DATA".
  Plugging a bank into USB/DATA still works (option 1's behaviour), and plugging a laptop into
  POWER is harmless: it gives no data link, but does no damage. The labels and the manual have to
  make the difference obvious. This is the main risk to ease of use.
- The firmware gains one I2C driver behind an interface, read at boot and on attach, never per
  `Q`. The I2C0 bus now has a part on the board, so its pull-ups are fitted on the carrier.
- GP26/GP27 go to the hub link, so ADR 0002's "no spare GPIO" holds again. Voltage readings
  come over I2C0 instead: two INA226s read the barrel and the 5 V rail (ADR 0010).
- A D14 hub powers the core and talks to it over one stock USB-C cable. USB/DATA stays free for
  the Mac, and the link doesn't depend on WiFi.
- With a PD bank on POWER and a 12 V battery on the barrel, the bank runs the core and the
  battery is saved for other loads, such as heaters. The core reports the battery's voltage
  (F20) and warns, but never sheds load for it (ADR 0012); the battery takes over on its own if
  the bank dies, and the cutoff then applies. Someone who wants the
  battery to run the core unplugs the bank.
- Normal running uses 3 of 12 PIO state machines; with the hub link, 5 (PIO2 transmit and
  receive).
- Before layout: confirm that the PD source used for the bench checks offers 9 V at 2 A or more
  (issue #20).
- Bench checks on the first assembled boards (issue #21):
  - Three sources are enough: a USB-C PD bank or charger of 20 W or more, a plain 5 V USB source
    without PD, and a Mac. This doesn't prove every bank works; the manual names the one tested.
  - **PD source on POWER:** the contract is 9 V; every port holds its voltage at 2 A of accessory
    load; the over-voltage switch opens at 9 V with no glitch on the rail as the source is plugged
    in and out; a bank stays on with the keep-alive.
  - **PD source with a battery or bench supply on the barrel:** POWER takes over, and unplugging it
    moves to the barrel with no core reset and no lost counts.
  - **Plain 5 V source on POWER:** alone, it runs the rail through the fallback path (decision 3),
    and the rail does not back-feed through the unpowered buck into anything on its input node.
    With the barrel connected, the barrel keeps feeding the buck.
  - **Mac:** it runs the box from USB/DATA. On POWER it does no harm.
  - **All three:** no current back into the source from the barrel or the buck; on POWER, GP26
    stays an input, with no false hub link.
- Revisit if banks commonly refuse 9 V, if an accessory needs more than the 3 A buck gives, or if
  users mix up POWER and USB/DATA often enough to matter.
