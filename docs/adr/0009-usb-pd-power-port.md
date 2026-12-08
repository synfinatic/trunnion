# 0009. A separate USB-C power port with a fixed 9 V PD request

- Status: proposed
- Date: 2026-12-07
- Requirements: D12, F10, F12, F15, F17, F19, N6, N7, N9, U8
- Supersedes in part: ADR 0003 (its "no USB PD" and its CC-reading source table). ADR 0003's
  hold-up for the core, 3 A buck and port warnings stay.
- Changes: ADR 0002 (rules 2, 4 and 7, GP26/GP27, the I2C bus).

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

## Decision

Add a power-only USB-C port, "POWER", with a PD sink trigger that asks for 9 V and reports over
I2C what the source offers. The existing USB-C port becomes data first, "USB/DATA", and still
powers the board when nothing else does.

1. **PD trigger.** A HUSB238-class sink controller on the POWER port's CC lines. A resistor sets
   the 9 V request, so it works before and without firmware. It sits on I2C0 (GP12/GP13, the
   expansion header's bus) and reports the negotiated PD contract or, without PD, the Type-C
   current the source advertises (check both in the datasheet at layout). Its I2C address must
   not clash with the sensors planned for the header.
2. **9 V path.** POWER VBUS reaches the buck's input through an ideal diode, ORed there with the
   12 V barrel input after its reverse-polarity protection. Neither source can drive current back
   into the other: no 12 V out of the USB-C socket into a bank. The buck (ADR 0003: ≥ 18 V in,
   3 A out, 5.1–5.2 V) makes the 5 V rail. 9 V is chosen over 12 V because nearly every PD bank
   offers 9 V and fewer offer 12 V. At 3 A out the buck draws about 1.9 A at 9 V, inside an 18 W
   bank's 9 V / 2 A contract.
3. **5 V fallback.** A bank without PD, or a charger that refuses 9 V, leaves VBUS at 5 V. The
   buck cannot make 5.1 V from 5 V, so POWER VBUS also reaches the 5 V rail through a load switch
   with over-voltage cut-off near 5.5–6 V, followed by an ideal diode. At 9 V the switch stays
   open. The rail then behaves as ADR 0003 describes for a bank.
4. **Data port power.** USB/DATA VBUS reaches the 5 V rail through its own ideal diode, so a laptop
   alone runs the board on the bench, as today. Its CC lines carry 5.1 kΩ Rd so a USB-C laptop
   turns VBUS on. The diodes stop the rail from feeding back into the laptop. When the buck is
   running, its 5.1–5.2 V wins over the laptop's 5 V and the laptop supplies almost nothing.
5. **Keep-alive (F15)** moves from the USB input to the 5 V rail, so its pulses draw the same
   power from any source. The firmware sends pulses only when POWER is attached: not on the
   barrel, which doesn't sleep, and not on a laptop.
6. **Source capacity for F19** comes from the PD trigger over I2C, not from ADC readings of CC
   (table below).
7. **GP26/GP27** no longer read CC (ADR 0002 rule 4 goes). They become spare ADC-capable pins,
   not 5 V tolerant.

Source capacity used by the F19 warning rule:

| What the core reads | Capacity on the 5 V rail |
| --- | --- |
| PD contract at 9 V | min(3.0 A, 9 V × contract current × 0.85 ÷ 5.1 V) |
| No PD, Type-C current 3 A | 3.0 A |
| No PD, Type-C current 1.5 A | 1.5 A |
| No PD, default USB power | Unknown: warn only when an eFinder is attached |
| POWER not attached, barrel present | 3.0 A (the buck's rating) |
| Only USB/DATA (a laptop) | Unknown: warn only when an eFinder is attached |

The firmware can't tell that the barrel is present without a pin. With POWER detached it
assumes 3 A, as ADR 0003 did when there was no voltage on CC. With POWER and the barrel both
connected, the core uses the POWER figure, the lower and safer of the two, as ADR 0003 did.
The rule is plain Go with table-driven tests (`internal/power`).

Estimated added cost (small quantity, not quoted): USB-C socket ~$0.15–0.30, PD trigger
~$0.40–0.70, OVP load switch ~$0.20–0.40, two ideal diodes ~$0.60. About $1.40–2.00 a board,
inside the N9 margin (*estimate*). Check JLCPCB stock for each part before layout (ADR 0007).

## Consequences

- An observer can run SkySafari 7 on a Mac over the USB/DATA cable while a power bank powers the
  box, accessories included (U8).
- With a PD bank, the 5 V rail is regulated by the buck, as from a 12 V battery. The cable-drop
  worry from ADR 0003 goes away, and an eFinder runs from a bank.
- With a bank that doesn't do PD, nothing is worse than ADR 0003. The core still rides through
  dips on the hold-up and warns.
- The box has five USB-C openings: A "HANDSET", B "USB", C "USB", "POWER" and "USB/DATA".
  Plugging a bank into USB/DATA still works (option 1's behaviour), and plugging a laptop into
  POWER is harmless: it gives no data link, but does no damage. The labels and the manual have to
  make the difference obvious. This is the main risk to ease of use.
- The firmware gains one I2C driver behind an interface, read at boot and on attach, never per
  `Q`. The I2C0 bus now has a part on the board, so its pull-ups are fitted on the carrier.
- Two spare pins (GP26/GP27) return, so ADR 0002's "no spare GPIO" no longer holds.
- Bench checks before layout:
  - several common banks, with and without PD: which voltage they settle on, and whether they
    stay on with the keep-alive on the 5 V rail;
  - the over-voltage switch opens at 9 V and closes at 5 V, with no glitch on the rail when a bank
    renegotiates;
  - no current back into a bank or a laptop from the barrel or the buck;
  - rail voltage at each port with 2 A of accessory load from a 9 V PD bank.
- Revisit if banks commonly refuse 9 V, if an accessory needs more than the 3 A buck gives, or if
  users mix up POWER and USB/DATA often enough to matter.
