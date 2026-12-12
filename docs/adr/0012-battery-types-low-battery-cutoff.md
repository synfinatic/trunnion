# 0012. Battery types and a low-battery cutoff on the barrel input

- Status: accepted
- Date: 2026-12-11
- Requirements: F9, F12, F19, F20, N6, N7, N10, N11, D12
- Changes: ADR 0010 (the core now sheds load at a cutoff, and the barrel INA226's ALERT pin is
  wired), ADR 0005 (the encoder switch's enable is driven by that ALERT pin, not tied high),
  ADR 0003 and ADR 0009 (a port can now be turned off for low battery)

## Context

ADR 0010 gave the core one low-battery warning with a single threshold (default 11.8 V for
lead-acid). Observers run 12 V lead-acid, LiFePO4 and 3S Li-ion packs, whose safe floors differ by
more than 2 V, and a deeply drained lead-acid battery is damaged. Warning is not enough: an
observer at the eyepiece may not look at the web page. The owner wants the box to protect the
battery by turning loads off.

There is no spare GPIO (ADR 0002). The encoders draw up to 184 mA (ADR 0005), too much to leave on
under a flat battery, and their load switch has its enable tied high. The barrel INA226's ALERT
pin is not wired. The firmware is TinyGo (ADR 0001); deep sleep on the RP2350 is not proven there.

## Decision

1. **Battery types (owner).** The observer picks lead-acid (deep-cycle, AGM or gel, one type),
   LiFePO4 (4S), Li-ion (3S, such as 18650 packs) or custom. The type fills in a warning voltage
   and a cutoff voltage, both editable. Defaults, *estimates* to be checked against makers' data:

   | Type | Warning | Cutoff |
   | --- | --- | --- |
   | Lead-acid | 11.8 V | 11.5 V |
   | LiFePO4 | 12.4 V | 12.0 V |
   | Li-ion 3S | 10.5 V | 9.9 V |
   | Custom | starts from lead-acid | starts from lead-acid |

   Car starting batteries get no type: the manual says not to use one, or to pick custom with
   about 12.4 V and 12.2 V. Picking a type after editing asks before overwriting the edited values.
   The web page refuses a warning at or below the cutoff, and either value outside 7–16 V (N7).
   There is no switch to turn the cutoff off: an observer who wants none picks custom with low
   values (for example 9 V), and the manual says so.
2. **Not set by default.** A fresh settings record (first boot, or a schema migration) holds "not
   set": the core warns at a fixed 11.8 V (*estimate*) and never cuts off. The type is an observer
   setting, saved only when the observer changes it (N11). The WiFi reset (F18) does not clear it.
3. **Cutoff sheds load; it is not a hardware disconnect (owner).** Readings every few seconds,
   never per `Q` (N4). Below the cutoff for about 30 s (*estimate*), and only while the barrel runs
   the core, the firmware sheds load in this order:
   1. asks the eFinder Pi to shut down (GP17) and tells a handset on port A that the box is
      shutting down;
   2. waits for the Pi's running line (GP28) to drop, at most about 30 s (*estimate*); with no Pi
      in the bay it skips the wait;
   3. turns off ports A and B and the Pi bay;
   4. turns off the encoders (decision 5);
   5. turns off the radio (the CYW43: WiFi; Bluetooth is never started) and enters the low-power
      state (decision 6).

   Each step is a state of a non-blocking state machine in `internal/`, so the main loop keeps
   feeding the watchdog (N10). A failed or stale I2C reading never counts as a cutoff, and never
   counts as "a PD bank runs the core". With a 9 V PD bank on POWER the battery is only watched.
4. **Recovery needs a power cycle (owner).** Nothing comes back on until the observer unplugs the
   battery and plugs it in again, and the barrel then reads above the warning voltage. The shed
   state is never saved to flash (N11). A box that starts below the warning voltage keeps WiFi up
   so the observer can see why, but leaves the ports, Pi bay and encoders off.
5. **The barrel INA226's ALERT pin drives the encoder switch's enable.** ALERT is open-drain and
   active-low by default; the encoder TPS2553's EN is active-high (VIH 1.1 V, SLVS841G). Wire
   ALERT to EN with a 100 kΩ pull-up to `+3V3`. At power-on the INA226's Mask/Enable register is
   all zeros (no alert function, SBOS547C table 7-12), so ALERT is released and the encoders run.
   To turn them off, the firmware enables the bus under-voltage alert (BUL) in transparent mode
   with the Alert Limit at full scale (40.96 V): every bus reading is below it, so ALERT holds EN
   low. This "forced" alert does not depend on the battery voltage, which climbs back once the
   load is shed, nor on the latch or on averaging. The INA226 keeps its registers until its own
   power-on reset (VS below 2 V), so the encoders stay off across an RP2350 watchdog or USB reboot.
   At boot the firmware reads the Mask/Enable and Alert Limit registers before writing any
   INA226 register: BUL with a full-scale limit means the box was shed, and it stays shed. The
   INA226 is never armed with the cutoff voltage itself, so a dip under load can't cut the
   encoders off mid-session.
6. **Low-power state, not deep sleep.** After the cutoff the RP2350 turns the CYW43 off, runs from
   the 12 MHz crystal and idles in WFI, waking only to feed the watchdog and blink the LED. Target:
   under 10 mA from the battery (*estimate*), measured on the bench. The buck must be a variant that
   skips pulses at light load (for example TPS54302, not the forced-PWM TPS54308), or its own
   switching loss eats the saving. Deep sleep is deferred; explore it only if the firmware moves to
   C and the Pico SDK (ADR 0001's fallback).
7. **The status LED shows three fast flashes, a two-second pause, repeat (F9).** It replaces every
   other pattern, including wrong device, and shows at the dimmest level even when the LED is set
   to off. With the radio off, the LED and the USB console (F10) are the only signals left.
8. **Phase 1 scope.** The hardware (ALERT to EN) ships on the one board spin. The Phase 1 firmware
   does the types, warning, encoder cutoff, radio off, low-power state and LED. The Pi and port
   steps arrive with the F12 firmware (P2), and the handset notice with the handset protocol
   (Phase 2); the Phase 1 hooks reserve it.
9. Threshold rules, the 30 s filter, the shed state machine, settings validation and the boot-time
   register check are plain Go in `internal/` with table-driven tests against a fake INA226.

## Consequences

- A battery is protected without the observer watching the web page, and the box never runs a
  lead-acid battery flat.
- F19's rule that the firmware never turns a port off for budget reasons gains one exception
  besides F12's wrong device: the low-battery cutoff.
- The box still draws a few milliamps after the cutoff (decision 6), and the INA226s and the
  buck's own quiescent current draw from the battery until it is unplugged. The manual says to
  unplug the battery at once.
- A cold Li-ion pack, a dew heater on the same battery, or a long thin cable can pull the barrel
  below the cutoff early. The 30 s filter covers short dips only; the manual says so.
- A lead-acid or LiFePO4 battery's voltage climbs back after it rests, so one that passes the
  power-on check may still be nearly flat. The manual says to charge before use.
- Carrier change before the one spin: ALERT of the barrel INA226 (U18) to EN of the encoder switch
  (U4), plus a 100 kΩ pull-up; the EN tie to the rail is removed. One resistor, no new part
  number.
- ADR 0001's gate 9 records the low-power state in the E01 spike: `soypat/cyw43439` powers the
  CYW43 down, and TinyGo runs the system clock from the crystal and idles in WFI with the watchdog
  fed. A high figure is a risk for F20, not a reason to leave TinyGo.
- Bench checks, as scripts under `tools/`: draw from the barrel after a cutoff at 12 V on the
  owner's bench supply; the encoders turn off when the forced alert is armed and stay off across
  a watchdog reset; the cutoff fires after the filter time on a falling bench supply, and does
  not fire on a 1 s dip.
- Revisit if the firmware moves to C (deep sleep), or if D14's hub takes over battery metering.
