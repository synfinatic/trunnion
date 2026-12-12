# Trunnion — Product Requirements Document

Dec 12, 2026 · @Aaron · Status: Draft v0.19

**Changes in v0.19.** The accessory protocol is drafted (D16, ADR 0013,
`docs/accessory-protocol.md`): one protocol for the handset on port A and the hub on POWER, with
self-describing controls and sensors, position and alerts. Phase 1 builds no part of it but gains
one hook: the core's warnings (low battery, 5 V sag, over budget, wrong device) become a core
alert table that the web page, the USB console and the status LED all read (F7, F9, F19, F20).
The low-battery notice to a handset is the protocol's one required alert, shutdown. D9 gets its
answer for finding the core on a home network: a minimal mDNS responder with a unique, renamable
name such as `trunnion-a1b2`, pending an E01 check that the WiFi driver receives multicast; the
core is an access point or joins a network, never both at once. D14's hub now has up to 12 heater
outputs and up to 4 separate PC-fan headers, replacing 5 identical strap-or-fan ports.

**Changes in v0.18.** The barrel input knows the battery type (owner, F20, ADR 0012). The observer
picks lead-acid (deep-cycle, AGM or gel), LiFePO4, Li-ion or custom; each fills in a warning
voltage and a cutoff voltage, both editable. A fresh box starts at "not set", which only warns.
Below the cutoff, while the battery runs the core, the core sheds load: it shuts the eFinder Pi
down cleanly and turns off the accessory ports, the Pi bay, the encoders and the radio, then idles
in a low-power state; the status LED shows a new low-battery pattern (F9). The encoders are turned
off by the barrel INA226's ALERT pin, which now drives their switch's enable: a carrier change
with one resistor and no GPIO. A handset is told the box is shutting down while the Pi shuts
down, until its port goes off; the Phase 1 hooks reserve that notice. Power returns only after
the battery is unplugged and plugged in again, reading above the warning level. The manual covers
car starting batteries, how to have no cutoff, and a battery's voltage climbing back after a
rest. F19's rule that the firmware never turns a port off now has this exception beside F12's.

**Changes in v0.17.** The status LED's patterns are defined, including one for a wrong device in an
accessory port, which needs no phone (owner, F9, F12). The hardware section catches up with decisions
already in the ADRs: the encoder jack and its input protection (ADR 0006), no 5 V on any GPIO (ADR
0002), the fault LED (ADR 0005), the BOOTSEL button, the soldered Pico (ADR 0004) and the build
model (ADR 0007).

**Changes in v0.16.** The power tests need three ordinary USB sources, not several banks (owner,
ADR 0009): a USB-C PD bank or charger of 20 W or more, a plain 5 V source without PD, and a Mac.
The manual recommends a PD bank of 20 W or more and names the one tested. Updates N7's test, D12's
next step and two risks. The hardware table names the supported encoders (ADR 0006).

**Changes in v0.15.** User files live in the Pico 2 W's own flash, with no SD card or flash chip
(owner). Observers upload observing lists, comet orbital elements and custom objects from the web
page, and they survive USB firmware updates (F21). The Pico is soldered (ADR 0004), so worn flash
means a dead board: settings move from two slots to a ring of slots with a save-rate limit and a
sequence number (F8), and a new endurance target, N11, bounds the wear. An SD card would also need
4 GPIO, and ADR 0002 has none spare. Adds F21, N11 and D15; updates F8 and the Phase 1 hooks.
A requirements spike at the start of Phase 2 sizes the user files; the storage design and library
follow from it (D15).

**Changes in v0.14.** A Raspberry Pi Zero 2 W bay replaces the RP2040 USB bridge, and port B
becomes a TTL serial GoTo port (owner, ADR 0011, superseding ADR 0008). The eFinder moves inside
the box: a Pi Zero 2 W on a 2×20 header, linked to the RP2350 over a 3.3 V UART, with a USB
camera (such as a ZWO ASI120MM-S or Mini) on the Pi's USB port. That saves the eFinder's own box
and keeps its power off the long cable. The open GoTo systems on sale, ScopeDog and OnStepX, both
talk 3.3 V TTL serial; ServoCAT is no longer sold, and SiTech depends on end-of-life chips, so
neither is supported. With nothing left for USB host to serve, the RP2040, the CH334P hub and
port C go, saving about $4.87–6.50 a board and the second firmware image. There is no Pi Zero 2
without wireless, so the Pi's radio is turned off and the Pico 2 W stays the only radio. Updates
F12, F19, D4, D7, D11, D13, the roadmap and the hardware table.

**Changes in v0.13.** The POWER port's D+/D− carry a 3.3 V TTL serial link to GP26/GP27, the
way port A does for the handset (owner, ADR 0009 decision 8). A D14 power and dew hub can then
power the core at 9 V PD and talk to it over one stock USB-C cable, leaving USB/DATA for the Mac.
Phase 1 fits only the series resistors, ESD clamps and routing; the firmware (a PIO UART in PIO2)
comes with D14. D14 also gains design notes: an INA228 meters the whole kit, the hub cuts the
heaters before the core, and a hard low-voltage floor protects the battery. Updates the hardware
table and D14.

Also in v0.13: two INA226s on I2C0 read the barrel input voltage and the 5 V rail on every board
(owner, ADR 0010), so an observer on a 12 V battery gets its voltage and a low-battery warning
without a D14 hub (new F20). Voltage only: the core's own current is not useful. The barrel
reading also tells F19 that the barrel is present, and the rail reading lets F19 warn on a
measured sag. The INA226 replaces a first choice of INA219, whose 26 V limit sat below the
barrel's surge clamp; the INA226 is cheaper (owner), factory-trimmed and needs no calibration.

Also in v0.13: the ideal-diode OR at the buck input becomes a priority power switch that prefers
POWER at 9 V PD over the barrel (owner, ADR 0009 decision 2). With the OR, a 12 V battery always
beat a 9 V bank. Now a bank can run the core while the core watches a battery that is kept for
the heaters, and the battery takes over on its own if the bank dies. A physical source switch
was rejected: it drops the core while it moves, and one position leaves the box dead.

**Changes in v0.12.** The pointing acceptance test is set to 8 of 10 targets in a 1° field (the
Phase 1 initiative's OKR-1 Passable bar). D8 records the completed datasheet check.

**Changes in v0.11.** Power moves to its own USB-C port (owner, ADR 0009). The one USB-C port was
both the power input and the Pico's data port, so a power bank there left no way to plug in a
laptop. SkySafari 7 runs on Apple Silicon Macs at no extra cost, so a Mac on a USB cable at the
eyepiece is now an expected setup (U8). The new "POWER" port has a PD trigger that asks for 9 V
and feeds the 3 A buck, so a PD bank gives a regulated rail like a 12 V battery; banks without PD
fall back to 5 V. The old port becomes "USB/DATA" (F10, F17) and still powers the board alone.
The trigger reports the source over I2C, replacing the CC readings, which frees GP26/GP27.
Updates U8, F10, F15, F19, N7, D12, the hardware table, risks and acceptance tests.

**Changes in v0.10.** The D1 spike now tests TinyGo where it is least proven, ranked by risk
(ADR 0001): access-point mode with DHCP, phone reconnects and a 6 h soak, and `Q` latency with 4
clients come first. These used to wait for E03, after the go/no-go. ADR 0001 holds the only full
gate list, with pass thresholds, a watchdog gate, flash writes with the radio and UART link up,
and the radio's power draw. Two facts are corrected, both
checked in TinyGo 0.45.0: TinyGo builds the RP2350 with software floating point, so the FPU helps
only a C build; and TinyGo has a multicore scheduler, still untested here.

**Changes in v0.9.** Adds D14: a dew heater and power hub accessory, deferred until the
core-to-handset protocol is designed. Its record is
`_bmad-output/forge-dew-heater-accessory/forge-dew-heater-accessory.md`.

**Changes in v0.8.** Ports B and C become USB 2.0 host ports (owner, ADR 0008). The devices
people own (eFinder Lite mk2, USB GoTo controllers, ScopeDog's cable) are USB devices that
expect the DSC to be the host, and the owner wants the cable that powers an accessory to carry
its data too, not WiFi. An RP2040 runs TinyUSB host in C behind a WCH CH334P hub and passes
each serial device to the RP2350 over UART1. Port A stays TTL serial for the handset. The
RP2350 keeps its native USB for wired BBox (F10) and flashing (F17), and keeps port power
(F19). The main firmware stays TinyGo (D1); the bridge is a second, small image in C that
ships inside Trunnion's UF2 (F12, F17, D7, D11, D13).

**Changes in v0.7.** Port C is fitted on every board (owner). JLCPCB places all SMT parts
(ADR 0007), so fitting it costs about $0.50 and no new part types, while fitting a 0.5 mm
USB-C socket by hand later is the hardest job on the board. One enclosure, no DNP parts, and
the firmware no longer needs a "port C fitted" flag (F12).

**Changes in v0.6.** Removes the RS-232 option on port C that v0.5 added (owner). ServoCAT and
SkyTracker are no longer sold, newer devices such as ScopeDog are USB first, and push-to
observing needs no serial port. The extra footprint added scope and a third enclosure version
for a corner case.

- Port C is USB-C only, like ports A and B (F12, F19).
- D11 drops the ServoCAT route. D13 records that, if an RS-232 device ever matters, the answer
  is a MAX3232 dongle on a USB-C port with the Argo Navis pinout, not a footprint on the board.
- The serial pinout research stays in `docs/reference/serial-pinouts.md` for that case.

**Changes in v0.5.** Records what the owner found about the serial ports on GoTo controllers and
DSCs (`docs/reference/serial-pinouts.md`): ServoCAT, Argo Navis and Sky Commander all use RS-232 on
a 6P4C modular jack.

- Port C, the third accessory port, can be fitted with a 6P4C RS-232 jack (through an RS-232
  transceiver) or with a USB-C TTL socket like ports A and B. The board has both footprints, and
  only one is fitted (F12).
- The 6P4C jack carries no 5 V. Positions 1 and 6 are not connected, because ServoCAT uses them for
  reset and firmware loading (F12, F19).
- The 6P4C jack copies the Argo Navis pinout, so a ServoCAT owner's Argo Navis cable fits. Wiring
  tables for other devices are published, so users can make their own cables (D13).
- D11 adds a second GoTo route: Trunnion stands in for the DSC behind a ServoCAT-class controller,
  which needs no new hardware of ours.
- D13 (port C jack pinout) is added.

**Changes in v0.4.** Records the power budget, ADR 0003 (`docs/adr/0003-power-budget.md`):

- The 7–16 V buck is sized for 3 A, so a 12 V scope battery is the answer for anyone who needs more
  power, such as eFinder users (N7). No USB PD.
- The core's supply gets an ideal diode and hold-up capacitor, so a dip on the 5 V rail from an accessory
  does not reset it.
- New F19: the firmware enables accessory ports one at a time and warns when the source may be too
  weak for what is attached.
- D12 (power budget) is added and decided.

**Changes in v0.3.** Records the hardware interaction spec
(`_bmad-output/initiative-phase1-wifi-gateway/ux-hardware-interface/ux-hardware-interface.md`) and
the pinout, ADR 0002 (`docs/adr/0002-pinout-pico2w-carrier.md`). These changes follow from them:

- The physical UI becomes modular: optional handsets, each with its own MCU, talk to the core over a
  handset protocol.
- Two identical USB-C serial accessory ports replace the single 4-pin port (F12). v0.7 fits a third,
  identical port (C) on every board, kept for a possible GoTo accessory.
- GoTo moves from "never" to "deferred": a possible later accessory with its own MCU, drivers and
  motor power (D11).
- The eFinder connects over LX200 on an accessory port.
- The GPS moves from the core to the handsets. Time and site become a core service that any
  connected source can set (F13, D6).
- A WiFi reset button is added (F18), with no power switch.
- N6 covers only the core's own draw.
- Bluetooth is deferred: WiFi and wired connections come first.
- On-device lookup, filters, lists, sites and horizon masks are added for Phase 2 handsets.
- D3, D4, D6 and D8 are decided. D10 (Phase 1.5 protocol) is added and decided: LX200 first.

**Changes in v0.2.** Adds the multi-point alignment model (A1–A7), GPS (F13), refraction correction
(F14), power bank keep-alive (F15), multiple telescope profiles (F16), the GPS module and I2C
expansion header, and D6 decided as GPS. Aligns N4, N5, N6 and the Phase 1 acceptance tests with the
bands set in the Phase 1 initiative PRD. Moves F10 to P0 and F6 (station mode) out of Phase 1. Drops
firmware update over WiFi (OTA) in favour of USB flashing (F17). Adds D8 (pinout from a hardware
interface inventory) and records that Alpaca-first was considered and rejected for Phase 1.

## Overview and goals

Trunnion is an open-source digital setting circles (DSC) system built on the Raspberry Pi Pico 2 W.
Phase 1 is a Nexus-II-class WiFi encoder gateway: it reads two quadrature encoders and serves counts
to SkySafari and similar apps. Later phases add an on-device alignment model, optional handsets (an
eyepiece push-to display, a knob or keypad unit, or whatever the observer prefers) and plate-solver
integration on the same core.

**Problem.** Commercial DSC gateways cost far more than the parts inside them. Phones at the
eyepiece hurt dark adaptation. Previous DIY builds (Arduino, ESP8266) worked but were imperfect.

**Primary goals, in priority order:**

1. **Accuracy** — zero lost encoder counts at any slew speed; pointing error limited by the mount
   and alignment, never by the electronics.
2. **Performance** — encoder-to-app latency below what a human can perceive at the eyepiece.
3. **Ease of use** — power on, join WiFi, connect SkySafari; no laptop, no per-session configuration.
4. **Low cost** — Phase 1 BOM well under the price of a commercial gateway.

**Non-goals.** No IMUs: the 10K encoders already give zero-lag, drift-free position. No motor
control, no GoTo drive, no equatorial-specific features in Phase 1. GoTo is deferred, not ruled out:
if it comes, it comes as an accessory (D11).

## Users and use cases

The reference user is a visual observer with a push-to Dobsonian already fitted with encoders. The
reference scope is a StarMaster 12.5" ELT with two 10K encoders, observed mostly from
moderate-to-high light pollution, often near the zenith.

| # | Use case | Phase |
| --- | --- | --- |
| U1 | Connect SkySafari (iOS/Android) over WiFi as a "Basic Encoder System" and push to targets using the app's own alignment | 1 |
| U2 | Reuse the same box with any app that speaks BBox/Tangent over TCP | 1 |
| U3 | Pick a target in SkySafari or on an optional handset, put the phone away, and follow arrows, offsets and audio guidance from the handset | 2 |
| U6 | Find objects with no phone: look up by catalog number or common name, browse near where the scope points, filter, follow an imported observing list. Sites and a traced horizon mask hide what is not visible | 2 |
| U7 | Align from SkySafari without any handset: each tap on Align over LX200 or Alpaca adds a point to Trunnion's alignment model | 1.5 |
| U4 | Correct pointing with a plate-solving camera (eFinder or PiFinder-class) so near-zenith and faint targets land in a high-power field | 3 |
| U5 | Change settings and pick the telescope profile from a phone browser, with no laptop or USB cable at the field. Firmware updates go over USB | 1 |
| U8 | Run SkySafari 7 on a Mac at the scope over a USB cable (wired BBox, F10) while a power bank on the POWER port runs the box and its accessories, so the Mac's battery is spared | 1 |

Near-zenith use matters: alt-az DSC alignment is weakest there, and it is where this user observes
most. That makes U4 more valuable than it would be for a typical user.

**U4 camera and lens (note, not a requirement).** The reference camera is a ZWO ASI224MC (IMX224,
4.9 × 3.7 mm, 3.75 µm pixels) with a 25 mm f/1.2–f/1.4 CS-mount lens, the class the eFinder uses
(Arducam 25 mm f/1.2) and the one PiFinder-class finders use. That gives about 11° × 8° at 31″ per
pixel, inside the 10–20° field tetra3/Cedar-class solvers like, with 15–30 stars to about mag 7.
16 mm (17° × 13°) is the wider fallback; 35 mm and longer are too narrow for sparse fields. A
machine-vision 25 mm with focus lock screws (Computar or Fujinon class) holds focus better than a
CCTV lens; avoid varifocal zooms. The 224MC takes CS lenses through ZWO's T2-to-CS adapter; a
C-mount lens needs a 5 mm spacer. Expected exposures are 0.1–0.5 s; reading RAW8 and binning 2×2
in software (no debayer) recovers most of the Bayer loss and cuts centroiding time on the Pi Zero
2 W. Frame rate matters little here: the encoders track motion and the camera only corrects
pointing once the scope stops. An ASI120MM-mini (same pixel size, so same lenses) is not an
upgrade: its higher read noise offsets its mono gain. A real step up is a low-read-noise mono
sensor (IMX296, mono IMX462/IMX290), which takes the same lenses.

## Phased roadmap

Trunnion ships in four steps on one board. Phase 1.5 moves the alignment model onto the device,
which Phase 2's display cannot work without.

&#91;embedded content: Trunnion roadmap · 4 phases, 3 gates\]

Later phases add hardware only as accessories (handsets, an eFinder, perhaps a GoTo unit or a dew
heater and power hub, D14), which plug into the accessory ports and the Pi bay the Phase 1 board
already has (F12): port A for a handset, port B for a GoTo controller, and the Pi bay for an
eFinder.
The core has no GPS; handsets carry one (F13).

The carrier board and enclosure are a separate hardware track under `hardware/`. That track starts
once the pinout is chosen (D8).

## Phase 1 functional requirements

Phase 1 ships when SkySafari pushes to targets through Trunnion as well as through a commercial BBox
gateway. Priority: **P0** = required to ship Phase 1, **P1** = Phase 1 if cheap, **P2** = designed
for, built later.

| ID | Requirement | Priority |
| --- | --- | --- |
| F1 | Decode two quadrature encoders (A/B, x4) in PIO hardware, never in interrupts or polling loops | P0 |
| F2 | Counts per revolution configurable per axis, default 40,000; axis direction reversible per axis; stored per telescope profile (F16) | P0 |
| F3 | BBox/Tangent protocol over TCP: `Q` returns `+AAAAA\t+BBBBB\r`; `R` sets resolution; tolerate SkySafari's burst of `Q` wake-up commands on connect | P0 |
| F4 | TCP listener on a configurable port, default 4030; support at least 2 simultaneous clients | P0 |
| F5 | WiFi access-point mode by default with a fixed SSID suffix from the board ID and a fixed IP (e.g. 10.0.0.1) | P0 |
| F6 | Optional station mode to join a home or star-party network, falling back to AP if it fails within 15 s | P2 — Phase 1.5 or 2 (D9) |
| F7 | Web page (phone browser) for status, live counts, encoder settings, WiFi settings and telescope profile selection. It shows the core's active alerts (ADR 0013) and, read-only, each accessory link's status and a short event history kept in RAM. No firmware update over WiFi: firmware is flashed over USB (F17) | P1 |
| F8 | Settings persist in flash across power cycles and across USB firmware updates (F17). Settings live at a fixed address at the end of flash, outside any firmware image, never directly after the image; a schema version drives migrations between firmware versions. Each save writes the next slot of a ring of N slots (N ≥ 16 sectors, *estimate*), so a power cut mid-write keeps the previous settings. Saves happen only when the observer changes a setting, never from runtime state (position, syncs, a horizon sweep in progress); changes close together are combined, with a minimum gap between saves. Each slot header carries a 32-bit settings sequence number, one more than the slot it replaces: at boot the valid slot (CRC correct) with the highest sequence number is the current one, and the sequence number divided by N is the erases each settings sector has taken. It is shown in the web page (F7) and on the USB console (F10). A WiFi reset (F18), a profile change or a settings migration carries it forward; nothing sets it back to zero. Endurance target: N11 | P0 |
| F9 | Status LED shows power, WiFi up, and client connected; dimmable or off for dark sites. Patterns: fast even blink = starting, or WiFi not up; slow even blink = WiFi up, no client; steady = client connected. Two flashes, a pause, repeat = wrong device in port A or B (F12): it replaces the other patterns until the device is unplugged, and shows at the dimmest level even when the LED is set to off. It does not name the port; the web page (F7) does. The warning patterns follow the core's alert table (ADR 0013): the most severe active alert wins, then a fixed order (low battery before wrong device). Three fast flashes, a two-second pause, repeat = low-battery cutoff (F20): the ports, Pi bay, encoders and radio are off. It replaces every other pattern, including wrong device, and shows at the dimmest level even when the LED is set to off | P0; the wrong-device pattern comes with the F12 firmware (P2), the low-battery pattern with the F20 firmware (P1) |
| F10 | USB CDC serial on the "USB/DATA" port exposes the same BBox protocol and a debug console. It works while a separate source powers the box on the POWER port or the barrel (ADR 0009) | P0 |
| F11 | ASCOM Alpaca Telescope device (HTTP/JSON + UDP discovery): report RA/Dec and Alt/Az, take `SlewToCoordinatesAsync` as the push-to target (completes instantly, never slews), `SyncToCoordinates` as "add alignment point" (A2). Time and site come from the time and site service (F13). An LX200 subset serves the eFinder and SkySafari: position, sync (`:CM#`) as "add alignment point", and the site and time set commands. Which protocol leads in Phase 1.5 is D10 | P2 — Phase 1.5, needed by Phase 2 |
| F12 | Two USB-C accessory ports and a Pi bay, all fitted (ADR 0011). **Port A** ("HANDSET") carries 3.3 V TTL serial: 5 V, GND, and UART TX and RX on the data pins, over any USB 2.0 C-to-C cable; a docked handset uses the same signals on pogo pins (ADR 0002). **Port B** ("GOTO") carries the same 3.3 V TTL serial for a GoTo controller such as ScopeDog (its Pi UART, wired before its MAX3232) or OnStepX (a spare `SERIAL_x` port), on a cable the builder makes; its series resistors survive a stray RS-232 cable. Each port has a switched, current-limited 5 V output sized for about 1 A, a CC line to detect an attached device, and its own fault flag. If a USB device is plugged into either port, the firmware turns that port's 5 V off and shows the wrong-device pattern (F9) until it is unplugged. The **Pi bay** is a 2×20 header that the builder fits, taking a Raspberry Pi Zero 2 W with its radio turned off: a UART to the core, switched 5 V (about 1.2 A limit, fault flag), and shutdown and running lines; the eFinder's USB camera plugs into the Pi. No USB host port: an RS-232 device would use the MAX3232 dongle on port A or B (D13) | P0 hardware, P2 firmware |
| F13 | Time and site service: UTC time, latitude, longitude and elevation, set by whichever source is connected. Sources: SkySafari's "Set Time and Location" on connect (LX200 set commands), a handset's GPS, an eFinder, or the web UI. The core has no GPS and no battery-backed clock, so it starts each session without time and says so. The last site is saved in flash | Firmware Phase 1.5; GPS hardware on handsets |
| F14 | Atmospheric refraction correction from a standard formula (Bennett/Saemundsson class), scaled by pressure estimated from the site elevation and a default temperature editable in the web UI; no weather sensor | P0 for 1.5 |
| F15 | Power bank keep-alive: a GPIO-switched load on the 5 V rail draws short current pulses so a power bank on the POWER port does not turn off under Trunnion's low draw. Pulses run only while the POWER port is attached. Pulse current, length and interval are settings; the pulses count toward the N6 average (ADR 0009) | P0 (hardware and firmware) |
| F16 | Up to 4 named telescope profiles, each holding its axis config (F2) and reserved space for Phase 1.5 structural alignment terms (A4). The active profile is chosen in the web UI (F7) or over the USB console (F10) and persists across power cycles. Changing the active profile, or saving any other setting, drops every connected client; counts are kept so SkySafari's alignment survives the reconnect | P0 |
| F18 | A recessed WiFi reset button on the box restores the WiFi settings to their defaults when held, so an observer locked out of the access point can recover with no laptop. There is no power switch: the observer unplugs the power | P0 (owner: F7 lets the user change WiFi settings, so recovery is required; hold time set in E02) |
| F17 | Firmware is updated over USB only. The firmware reboots into the RP2350 bootloader on a USB command, so a laptop can flash it without opening the enclosure; BOOTSEL stays reachable for recovery. No over-the-air (WiFi) update | P0 |
| F19 | Accessory power: the firmware enables accessory ports and the Pi bay one at a time, never together. It adds a fixed budget for each attached device (core 0.5 A, handset 0.3 A, eFinder 1.0 A for the Pi and its camera, GoTo logic 0.2 A; estimates until measured) and raises an alert in the core's alert table (ADR 0013), shown in the web page (F7) and on the USB console (F10), when the sum exceeds what the source offers, as the POWER port's PD trigger reports it over I2C. A 9 V PD contract counts as up to 3 A (the buck's rating); default USB power and a laptop on USB/DATA count as unknown and warn only when an eFinder is attached; barrel power, detected by the F20 reading, counts as 3 A. An INA226 also reads the 5 V rail, and a sustained sag below about 4.8 V (*estimate*) warns whatever the budget says. It never turns a port off for budget reasons; only a wrong device (F12) or the low-battery cutoff (F20) does (ADR 0003, ADR 0009, ADR 0012) | P2 (with the F12 firmware) |
| F21 | User files in flash: observing lists, comet orbital elements and custom objects are stored in the Pico 2 W's own flash, between the firmware image (≤ the `FLASH_BUDGET`, 1.5 MB) and the settings ring (F8), about 2.4 MB. The observer uploads, replaces and deletes them from the web page (F7) with no firmware update, and they survive USB firmware updates (F17). Each 4 KB erase runs with interrupts off for tens to hundreds of milliseconds, stalling WiFi and USB CDC (PIO keeps counting), so uploads are refused while any pointing client is connected: SkySafari or any BBox, LX200 or Alpaca client, over WiFi or USB (N4). The filesystem sits at a fixed flash address through its own adapter, never on TinyGo's `machine.Flash` region, which starts right after the image and moves when the image grows. The Phase 1 flash layout reserves the region; no SD card and no flash chip (D15). **Requirements spike at Phase 2 start:** the largest and typical size of each kind of file (a list, the comet set, custom objects, a catalog if one goes here), how many are stored and how many open at once, how often each changes and whether a change replaces or appends, who writes it (web upload, or a handset marking objects observed), whole-file or random-access reads, and the RAM left for caches beside WiFi and four clients. Its numbers set the storage design (a filesystem or a plain record store), the library, erase management, and the file-write figures in N11 | P2 — Phase 2 (U6); region reserved in Phase 1 |
| F20 | Battery voltage and low-battery cutoff: an INA226 on I2C0 reads the barrel input voltage (voltage only, no shunt). The core shows it in the web page (F7) and on the USB console (F10). The observer picks the battery type in the web page: lead-acid (deep-cycle, AGM or gel), LiFePO4 (4S), Li-ion (3S, such as 18650 packs) or custom. The type fills in a warning voltage and a cutoff voltage, both editable (defaults, *estimates*: lead-acid 11.8 V and 11.5 V; LiFePO4 12.4 V and 12.0 V; Li-ion 10.5 V and 9.9 V; custom starts from the lead-acid values). The web page refuses a warning at or below the cutoff and values outside 7–16 V, and asks before a new type overwrites edited values. A fresh settings record holds "not set": it warns at 11.8 V (*estimate*) and never cuts off. The type is saved only when the observer changes it (N11); the WiFi reset (F18) keeps it. There is no switch to turn the cutoff off: custom with low values (for example 9 V) does that. The manual says not to use a car starting battery, or to use custom with about 12.4 V and 12.2 V. Read every few seconds, never per `Q`. Below the warning voltage it warns. Below the cutoff for about 30 s (*estimate*), so a short dip under load does not count, and only while the barrel runs the core, the core sheds load: it asks the eFinder Pi to shut down and waits for its running line to drop (about 30 s at most, *estimate*; no wait with no Pi), turns off both accessory ports and the Pi bay, turns off the encoders through the barrel INA226's ALERT pin, which drives their switch's enable, and turns off the radio, then idles in a low-power state (target under 10 mA from the battery, *estimate*, measured on the bench). The steps run as a non-blocking state machine, so the watchdog is still fed (N10). A failed or stale reading never triggers a cutoff and never counts as a PD bank running the core. From the shutdown request until port A goes off, a handset on port A is told the box is shutting down for low battery and shows it; the accessory protocol carries this notice as its required shutdown alert (ADR 0013). The status LED shows the low-battery pattern (F9). Nothing comes back on until the observer unplugs the battery, plugs it in again, and the barrel then reads above the warning voltage; a box that starts below it keeps WiFi up but leaves the ports, Pi bay and encoders off. The INA226 holds the encoders off across a watchdog or USB reboot, and the shed state is never saved to flash. Resting lets a lead-acid or LiFePO4 battery's voltage climb back, so one that passes this check may still be nearly flat; the manual says to charge it before using it again. A reading above about 6 V tells F19 the barrel is present. With a 9 V PD bank on POWER as well, the bank runs the core and the battery is only watched: it warns but never sheds; if the bank dies, the battery takes over without a reset and the cutoff applies (ADR 0009, ADR 0010, ADR 0012) | P0 hardware (ALERT to the encoder switch); P1 firmware for the types, warning, encoder and radio cutoff, low-power state and LED; the Pi and port steps come with the F12 firmware (P2), the handset notice with Phase 2 |

F3's wire format and the wake-up burst come from published BBox/Tangent descriptions and SkySafari
support posts, listed in Sources. Whether port 4030 works for Basic Encoder mode is unverified: one
community thread reports needing a different port. F4 makes the port configurable so this is a test
result, not a blocker.

**Alpaca-first was considered and rejected for Phase 1.** Alpaca has no raw-count mode, so it needs
the on-device alignment model, time and site before it can report a position. BBox keeps Phase 1
small and keeps the side-by-side test against a commercial gateway possible. Phase 1.5 builds LX200
first, then Alpaca (D10, owner): the eFinder speaks LX200, and so does SkySafari for alignment syncs
and for sending time and site.

## Alignment and pointing model (Phase 1.5)

Trunnion fits a multi-point mount-error model, not just a two-star rotation. Every alignment point
from any source — a SkySafari sync (its Align button over LX200 or Alpaca), a handset, or an eFinder
solve — refines the same model, so pointing improves across the sky instead of only near the last
sync.

| Term | What it corrects | Min. points | Kept between sessions? |
| --- | --- | --- | --- |
| IA, IE | Azimuth and altitude encoder zero offsets | 2 | No — new each setup |
| AN, AW | Azimuth axis not level (north/west tilt) | 2 | No — new each setup |
| CA | Optical axis not perpendicular to the altitude axis (cone error) | 3–4, spread in azimuth | Yes — property of the scope |
| NPAE | Altitude axis not perpendicular to the azimuth axis | 3–4, including high altitude | Yes |
| TF | Tube flexure (droop with altitude) | 6+ | Yes, optional |
| Harmonics | Encoder eccentricity or coupling error (sin/cos of axis angle) | 10+ | Yes, optional |

Two stars give the rigid-rotation terms (IA, IE, AN, AW): the minimum that works. The structural
terms are fixed properties of the telescope, so once learned they carry over. A returning user then
needs only two stars to get the full model back.

| ID | Requirement | Priority |
| --- | --- | --- |
| A1 | Two-star alignment works as the minimum, with no prior data | P0 for 1.5 |
| A2 | Each new point is added to the model, never replaces it; refit by least squares on every point. Alpaca `SyncToCoordinates` and LX200 `:CM#` mean "add point". A sync carries no "start new alignment" signal, so the core needs a rule, e.g. the first sync after power-on starts a new alignment | P0 for 1.5 |
| A3 | A term is enabled only when there are at least 2× as many points as unknowns and the points are spread enough (e.g. > 90° in azimuth, at least one above 60° altitude); otherwise it holds its last saved value | P0 for 1.5 |
| A4 | Structural terms (CA, NPAE, TF, harmonics) saved per telescope profile; setup terms reset at each power-on | P0 for 1.5 |
| A5 | Web UI lists every point with its residual in arcmin, plus model RMS; user can delete a point; points beyond 3σ are flagged | P1 |
| A6 | Phase 3: every eFinder solve is added as a point automatically; a local offset from the latest solve applies on top for the current field | P2 |
| A7 | Fit runs in < 100 ms for 50 points on the RP2350 | P0 for 1.5 |

**Targets to confirm by measurement:** RMS residual ≤ 10 arcmin with 6+ well-spread points on the
reference scope (*estimate*). Pointing near the zenith stays weak for any alt-az model, because
small sky moves need large azimuth turns there; that remains a job for the eFinder.

The model follows the TPOINT-style term set used in professional pointing analysis, applied to an
alt-az Dobsonian (*approach from general knowledge; exact term set to be fixed during Phase 1.5
design*). TinyGo 0.45.0 runs all floating-point maths in software on the RP2350, `float32`
included: it does not use the FPU (ADR 0001). At 50 points that is still well within A7
(*inference — benchmark in the spike*).

## Non-functional requirements

Every target below is measurable on the bench. Values marked *estimate* are engineering guesses to
be replaced by measurements. Where a row gives a required value and a target, the required value is
the floor to ship Phase 1 and the target is the goal; the Phase 1 initiative PRD grades them as OKR
bands.

| ID | Attribute | Target | How measured |
| --- | --- | --- | --- |
| N1 | Count integrity | 0 lost counts over 1,000 full rotations per axis, including a fast hand slew | Drive encoder with a stepper or signal generator; compare count to commanded steps |
| N2 | Max edge rate | ≥ 1 MHz per channel (orders of magnitude above any hand slew) | Signal generator sweep |
| N3 | Resolution | 40,000 counts/rev = 32.4 arcsec per count; 10,000 counts/rev would be 2.16 arcmin | Calculated from F2 |
| N4 | Query latency | `Q` response < 5 ms at the device. Round trip on the AP link: < 50 ms required, < 25 ms target | Timestamp on device; TCP ping script from a laptop on the AP |
| N5 | Boot to ready | Power on to AP, DHCP and TCP port all available: < 15 s required, < 5 s target | Device timestamp log; host script polling DHCP and the port |
| N6 | Power | Average draw of the core ≤ 200 mA at 5 V, including two encoders and the power bank keep-alive. Accessory power (handsets, an eFinder at about 1 A) is counted separately and is not part of N6. Runtime on a 3,000 mAh USB bank: ≥ 9 h required (≈ 200 mA), ≥ 12 h target (≈ 150 mA) (*estimate: 3.7 V cells, 85 % conversion*) | USB power meter |
| N7 | Supply range | Run from a USB PD source at 9 V or a 7–16 V scope battery via an on-board buck rated for 3 A at 5 V, or from USB 5 V (a bank without PD on POWER, or a laptop on USB/DATA). From 12 V or 9 V PD, every accessory port holds ≥ 4.75 V with 2 A total accessory load (ADR 0003, ADR 0009) | Bench supply sweep; one PD source of 20 W or more, one plain 5 V source and a Mac (ADR 0009); electronic load on the ports |
| N8 | Temperature | Function from −10 °C to +40 °C with dew present | Freezer and field test |
| N9 | Phase 1 BOM | < $30 for board, connectors, PCB share and enclosure (*estimate*); Pico 2 W lists at $7 | BOM spreadsheet |
| N10 | Reliability | Survive WiFi client drop and reconnect with no count loss or reboot; hold a SkySafari session ≥ 6 h | Toggle phone WiFi 50 times; field session log |
| N11 | Flash endurance | No flash sector reaches its rated 100,000 erases within 20 years of heavy use: 300 sessions a year, each with 50 settings changes and 20 file writes (*estimate*; the file figure is replaced by the F21 requirements spike). The Pico is soldered (ADR 0004), so wear-out ends the board | Host test: a fake flash counts erases per sector while the settings ring (F8) and the filesystem (F21) replay the usage profile; the F8 settings sequence number on a field unit |

**Accuracy note.** Encoder resolution is not the accuracy bottleneck. Real DSC pointing error comes
from mount non-perpendicularity, level, encoder coupling slop, and the alignment model. That error
is typically far larger than 32 arcsec (*inference, not measured on this scope*). Phase 1 owns count
integrity; pointing accuracy is owned by whoever runs the alignment model — SkySafari in Phase 1,
Trunnion from Phase 1.5.

## Hardware architecture

Phase 1 is a Pico 2 W on a small carrier PCB with encoder connectors, input protection, a power
stage with its own USB-C power port, a USB-C data port, two USB-C TTL serial accessory ports,
a Raspberry Pi Zero 2 W bay for an eFinder, WiFi reset and BOOTSEL buttons and an I2C expansion
header. Pin assignments are in ADR 0002. The Pico 2 W is soldered by its castellated edge (ADR
0004), not redesigned around a bare RP2350, so the RF section stays pre-certified.

| Block | Choice | Rationale |
| --- | --- | --- |
| MCU + radio | Raspberry Pi Pico 2 W: RP2350, CYW43439 (2.4 GHz 802.11n, Bluetooth 5.2), 4 MB flash, $7 list | 12 PIO state machines for counting; hardware FPU helps Phase 2 trig in a C build; TinyGo 0.45.0 does not use it (ADR 0001); $1 more than a Pico W |
| Encoder inputs | 2× A/B quadrature (index unused), 5 V encoder supply | Matches typical DSC encoders. Supported: US Digital S2, and S6/H6 with S or D outputs (ADR 0006) |
| Input protection | Per line: 2.7 kΩ pull-up to the encoder 5 V, 220 Ω in series, an ESD array, 1 kΩ + 47 pF, then a 74LVC2G17 Schmitt buffer at 3.3 V (ADR 0006) | ESD and cable noise on 1–2 m runs; the ≈ 3.4 MHz corner is well above the N2 edge rate |
| 5 V on GPIO | None: no 5 V signal reaches a GPIO (ADR 0002 rule 3). The encoder buffer takes the 5 V, and its inputs tolerate 5.5 V even when unpowered (ADR 0006) | The RP2350's 5 V tolerance holds only while the chip is powered, and not on GP26–29 |
| Encoder connector | One RJ-45 (8P8C) jack with the Nexus DSC pinout (ADR 0006). A 6P4C phone-style plug fits it, so label the jack (ADR 0002) | Existing Nexus and StarMaster cables plug straight in |
| Power | "POWER" USB-C port with a PD sink trigger (HUSB238 class) that asks for 9 V and reports the source over I2C0. A priority power switch (TPS2121 class) feeds a 3 A synchronous buck from POWER when it carries 9 V PD, and otherwise from the 7–16 V barrel (reverse-polarity protected), with no back-feed either way; a bank runs the core while a battery on the barrel is only watched (F20). Without PD, POWER's 5 V reaches the rail through an over-voltage-cut-off switch. "USB/DATA" USB-C (flashing, console, wired BBox) feeds the rail through an ideal diode too. POWER's D+/D− carry 3.3 V TTL serial to GP26/GP27 (series resistors, ESD; port A's crossover rule) for a D14 hub; the core stays silent until a hub says hello, so a charger there does no harm. The core (Pico VSYS, encoder 5 V) is fed through an ideal diode with a hold-up capacitor (encoders need ≥ 4.5 V); Pico VSYS accepts 1.8–5.5 V (ADR 0003, ADR 0009) | A PD bank or a 12 V battery covers the core plus all accessories; wired BBox works on battery power; an accessory's dip cannot reset the core |
| Accessory ports | 2× USB-C, both fitted (F12): port A ("HANDSET") and port B ("GOTO"), 3.3 V TTL serial with series resistors and port A's crossover rule. Each with a load switch (≈ 1 A, fault flag), CC detect and ESD protection (ADR 0011) | A handset and an open GoTo controller (ScopeDog, OnStepX) without a new board; no second firmware image |
| eFinder bay | 2×20 header for a Raspberry Pi Zero 2 W (builder fits), radio turned off: UART to the core, 5 V through a load switch (≈ 1.2 A, fault flag), shutdown request and running lines. USB camera on the Pi's USB port through the enclosure; the Pi image runs a read-only root filesystem, since there is no power switch (ADR 0011) | An integrated eFinder with no second box or supply, and only the camera on a long cable |
| GPS | None on the core; handsets carry one (F13) | The core box sits low on the rocker with a poor sky view, and only handset users need it |
| Controls | Two recessed, labelled buttons: WiFi reset (F18) and BOOTSEL (F17); no power switch | Recovery without opening the box; WiFi recovery without a laptop |
| Voltage sense | Two INA226s on I2C0, voltage only, no shunt: one reads `VIN_BARREL` after the reverse-polarity FET and TVS (F20), one reads the shared 5 V rail (F19). The barrel INA226's ALERT pin drives the encoder switch's enable, so the low-battery cutoff can turn the encoders off with no GPIO (ADR 0012). The 36 V bus input covers the TVS's ~29 V clamp; 0.1% maximum gain error, so no calibration (ADR 0010) | An observer on a 12 V battery gets a low-battery warning without a D14 hub, and a weak source shows up as a measured rail sag |
| Expansion header | I2C header (3.3 V, GND, SDA, SCL), unpopulated; shares I2C0 with the PD trigger, so its pull-ups are on the board | A temperature/pressure/humidity sensor can be added later (e.g. dew warning) at near-zero board cost |
| Power bank keep-alive | Resistor load on the 5 V rail, switched by a MOSFET from one GPIO (F15); same draw from a 9 V or 5 V bank | No standard USB signal keeps a bank awake; most turn off below roughly 50–100 mA (*inference — varies by bank*) |
| Indicators | Red status LED with PWM dimming, plus off (F9). Beside it, a dim red fault LED, driven by hardware alone, lights when any power output trips (ADR 0005) | Dark adaptation; a short shows with no phone and no firmware |
| Build model | JLCPCB places every surface-mount part; the builder solders the Pico 2 W and the through-hole parts (ADR 0007) | DIY friendly without hand-soldering 0.5 mm-pitch USB-C sockets |
| Enclosure | 3D-printed ABS, mounts to the rocker box | Owner prints ABS reliably |

Port A takes UART0. The Pi bay and port B share UART1 and a PIO UART; ADR 0011 proposes the
split and ADR 0002 records it. USB CDC (F10) does not need one. ADR 0002 gives the full
pinout and the carrier board rules (antenna keep-out, USB and BOOTSEL pads, USB-C crossover).

**RP2350 errata.** The launch A2 stepping has erratum E9 (GPIO input leakage); A3 and later fix it.
Encoder outputs are actively driven, so E9 is low risk here. The board still assumes A2: every
pull-down that must hold a pin low is external and 8.2 kΩ or less (ADR 0002).

## Firmware architecture and extension hooks

Counting lives entirely in PIO, and every protocol reads the same snapshot, so later phases add
consumers without touching the counting path.

&#91;embedded content: Trunnion firmware architecture · Phase 1 core and later consumers\]

- **Core split.** PIO counts without the CPU, so a single core running WiFi, the TCP/IP stack and
  the protocol servers cannot lose counts. Moving the alignment engine to the second core is
  optional. TinyGo 0.45.0 has a `cores` scheduler, but the RP2350 default is single-core
  cooperative; the D1 spike tries it with WiFi running.
- **Protocol plug-ins.** Each server implements one interface (parse bytes, read snapshot, reply).
  BBox ships in Phase 1 over TCP and USB CDC; Alpaca and LX200 (Phase 1.5) and the handset protocol
  are added the same way. Alpaca has no raw-encoder mode, so BBox stays for SkySafari-side
  alignment.
- **Hooks built in Phase 1:** accessory port drivers and connectors, a versioned settings schema
  with up to 4 telescope profiles (F16), room for site, time and alignment data (A4, F13), a
  settings-change notice and a low-battery shutdown notice (F20) that handsets can later subscribe
  to, a core alert table that the web page, USB console and status LED read (ADR 0013), and a
  fixed flash layout: firmware image, user-file region (F21), settings ring (F8).
- **Testability.** The position service, protocol parsers and alignment model are plain Go packages,
  so they run under go test on a desktop with no hardware.

## Open decisions and challenged assumptions

The most important finding: an eyepiece push-to display forces Trunnion to own the alignment model.
In BBox mode SkySafari only polls raw counts and never tells the device what the target is — users
have asked SkySafari for a BBox GoTo command and it does not exist. So Phase 2 is not "a gateway
plus a screen"; it is a Nexus DSC Pro-class computer without a main display.

### Challenged assumptions

- **"40K after quadrature."** DSC vendors usually quote "10,000-step" encoders as counts *after* x4
  decoding (2,500 lines). If so, the scope gives 10,000 counts/rev, not 40,000 (*inference — not
  verified for this scope*). Check: rotate the azimuth one full turn and read the count. It changes
  N3 from 32 arcsec to 2.2 arcmin, still adequate for DSC use.
- **"Gateway first validates the core."** True for counting, WiFi and protocol. It does not validate
  the hard part of Phase 2: alignment math, time and location, and target handling. Plan an Alpaca +
  alignment firmware milestone (Phase 1.5) on the same hardware before building any display.
- **"SkySafari picks the target, the OLED shows the way."** This works only if SkySafari connects as
  a GoTo-capable mount (ASCOM Alpaca in SkySafari 7+) and sends a GoTo. In that mode SkySafari stops
  doing its own alignment, so both must agree on one model — Trunnion's.

### Decisions

| # | Decision | Options | Recommendation | Decide by |
| --- | --- | --- | --- | --- |
| D1 | Firmware stack | Pico SDK in plain C; TinyGo; Rust/embassy; MicroPython | TinyGo (decided: owner prefers Go). The E01 walking skeleton is the spike; ADR 0001 holds its gates, ranked by risk. The first three: AP mode with DHCP; phone reconnects and a 6 h soak with no hang, reboot or lost count; `Q` latency with 4 clients. A failed gate whose fix inside TinyGo, `cyw43439` or `seqs` takes more than a week (owner) → the Pico SDK in C (owner; MicroPython ruled out: its garbage collector conflicts with N4 and the no-allocation rule). The Pico 2 W hardware is not in question | Before Phase 1 coding |
| D2 | Encoder count per rev | 10,000 vs 40,000 | Measure on the scope (see above) | Before Phase 1 bench test |
| D3 | Physical inputs | None (app only); 2 buttons on eyepiece module; joystick; modular handsets | **Decided: modular.** Inputs live on optional handsets the observer chooses (knob, keypad, buttons); the core has only a WiFi reset button (F18). One reference handset first; others can follow from a documented handset protocol | Decided (hardware interaction spec) |
| D4 | Handset link | Wired UART on accessory port; WiFi/BLE remote; I2C over long cable | **Decided:** a smart handset with its own MCU, on the USB-C serial accessory port, port A (F12), docked or on a cable. The handset puts a series resistor (about 330 Ω) on its TX and RX and no strong pull-up on its RX. Port B (GOTO) carries the same TTL signals, so a handset plugged into it by mistake does no harm; it just finds no handset protocol there (ADR 0011). Phone apps can use the same protocol over WiFi. Bluetooth LE later, only if asked for: the radio supports it, but SkySafari does not use it | Decided (hardware interaction spec) |
| D5 | Display type (per handset) | SSD1306 mono OLED + red filter; colour OLED driven red-only; red LED segments | Prototype two; dark adaptation decides, measured at the eyepiece | Phase 2 prototype |
| D6 | Time and site source | From SkySafari over LX200; GPS module; manual entry in web UI | **Decided (changed in v0.3):** no GPS on the core. Any connected source sets time and site (F13); handsets carry the GPS | Decided |
| D7 | Plate-solver interface | LX200 sync (`:CM#`) over accessory UART or TCP; custom protocol | **eFinder decided:** LX200 over an accessory port. Checked in eFinder Lite mk2 source: it reads site, time and position, and syncs with `:Sr`/`:Sd`/`:CM#`. Since v0.14 the eFinder is a Pi Zero 2 W in the core's Pi bay, on the Pi's UART, with a USB camera (ADR 0011); its software, AstroKeith's changed for the UART or our own, is chosen at Phase 3 start. An external eFinder Lite mk2 can move its Pi into the bay with a USB camera, or connect over WiFi to TCP `10.0.0.1:4060`, which it already tries (F11). To answer its Nexus probe (`:P#`), Trunnion acts like a Nexus DSC Pro, or the eFinder (GPL-3.0) gets a Trunnion mode that also pushes its GPS site and time. Other solvers (PiFinder) still to check | Phase 3 start |
| D8 | Pinout | Choose pins ad hoc; derive from an inventory | **Decided: ADR 0002** (`docs/adr/0002-pinout-pico2w-carrier.md`), from the inventory in the hardware interaction spec; pin functions and the antenna keep-out checked against the RP2350 and Pico 2 W datasheets on 2026-12-06. Original recommendation: derive from a hardware interface inventory: every component across all phases (encoders, GPS, accessory port, display, buttons, power, keep-alive load, LED, I2C header) and the signals each needs. First revisit the long-term hardware UI/UX (display, buttons, LEDs, connectors, enclosure controls across all phases) so the board needs no respin for later phases. The inventory then drives the KiCad files and the firmware's single hardware-facts file in parallel; record it as an ADR | Before any Phase 1 code and before the carrier board track |
| D9 | Phase for station mode (F6) | Phase 1.5; Phase 2 | AP mode only in Phase 1 (decided). Station mode first needs a way to find the device's IP with no display and no Bluetooth app (owner rule). Candidates: Alpaca UDP discovery (Phase 1.5, F11), mDNS name, USB console, router reservation. Alpaca discovery suggests pairing station mode with Phase 1.5 (*inference*). **Finding the IP: decided (owner, ADR 0013):** a minimal mDNS responder that answers only for the core's own name, unique by default (such as `trunnion-a1b2` from the MAC) and renamable; the web page shows `<name>.local` when the user switches to station mode, and the manual says to `ping` it for the IP, or use the router's device list. Pending an E01 check that the WiFi driver receives multicast. The core is an access point or joins a network, never both at once (owner). Phase: pick when Phase 1 ships | Phase 1 ship |
| D10 | Phase 1.5 protocol | Alpaca first; LX200 first; both | **LX200 first, then Alpaca (owner).** LX200 serves the eFinder, handset-less SkySafari alignment and time and site, and lets Trunnion feed ScopeDog (D11). Alpaca follows for discovery and a richer API | Decided |
| D11 | GoTo | Never; accessory with own MCU and motor power; motors on the core | **Deferred (owner).** If taken up, GoTo is an accessory on port B ("GOTO", TTL serial, v0.14) with its own MCU, drivers and motor power; the core sends targets and rates. The open systems on sale both fit: ScopeDog (a Pi 4 or 5; LX200 client at 9600 on its Pi UART, which asks for the target with `:Gr#`/`:Gd#` and alignment with `:GW#`) and OnStepX (Teensy 4.x or ESP32; LX200 server on a spare `SERIAL_x` port, so Trunnion is the client). Autoguiding needs no core hardware and no ST4 jack on the core: guiding software sends pulse-guide commands to Trunnion over WiFi (Alpaca `PulseGuide` or LX200 `:Mg<dir><ms>#`), and Trunnion forwards them on port B as LX200 `:Mg<dir><ms>#`, which OnStepX accepts (ScopeDog support unchecked). This keeps the camera's ground off the core, with no cable and no ground loop. A camera's ST4 output, if used instead, goes straight to the GoTo controller's own ST4 input (OnStepX has one), never to the core. USB GoTo controllers are not supported: ServoCAT is no longer sold, and SiTech depends on end-of-life JR Kerr chips (owner, ADR 0011). Standing in for the DSC behind a ServoCAT-class controller (v0.5) was dropped in v0.6: those controllers are no longer sold, and it would need RS-232 (D13). Motors on the core are rejected: power and noise next to the encoder inputs and antenna. Separately, Trunnion can act as the encoder source for ScopeDog (LX200, like a Nexus), which rides on the Phase 1.5 LX200 server | When an owner or user asks for it |
| D12 | Power budget | All ports share the rail and the user debugs brownouts; a lower-current handset port; USB PD at 9 V plus a firmware power manager; shared rail plus core hold-up, a 3 A buck and warnings; (v0.11) a separate power port at 5 V, or with a fixed 9 V PD request | **Decided: ADR 0003, amended by ADR 0009 (owner, v0.11).** Shared 5 V rail with 1 A per port; the core rides through dips on a diode and hold-up capacitor; the 7–16 V buck is sized for 3 A; the firmware staggers port enables and warns (F19). Power comes in on its own USB-C port with a fixed 9 V PD request into the buck, with no firmware power manager, so wired BBox (F10) and a power bank work together and a PD bank gives a regulated rail | Decided; bench-check the eFinder's draw and the three USB sources in ADR 0009 before layout |
| D13 | RS-232 devices (ServoCAT, Argo Navis, Sky Commander) | 6P4C RS-232 footprint on port C (v0.5); a dongle on a USB-C port; not supported | **Decided v0.6: not supported on the board (owner).** v0.14 removes the USB host ports that v0.8 offered for a stock USB-to-RS-232 adapter, so the MAX3232 dongle below, on port A or B, is the only route (ADR 0011). v0.5's port C footprint is removed: the controllers it served are no longer sold, newer ones are USB first, and visual push-to needs no serial port. If an RS-232 device ever matters, build a dongle that plugs into a USB-C port: a USB-C plug with a 5.1 kΩ Rd on CC so the port detects it, a MAX3232 (SOIC-16, hand-solderable) run at 3.3 V from a small regulator on the port's 5 V so no 5 V reaches the core's RX pin, and a 6P4C jack with the Argo Navis pinout. Copying the Argo Navis jack lets a ServoCAT owner's Argo Navis cable fit; no single jack matches all three devices (`docs/reference/serial-pinouts.md`). Dongles are easy to lose or break, so this is for a corner case only | Only if a user with an RS-232-only controller asks |
| D14 | Dew heater and power hub | None; standalone dew controller; dew-only accessory; power and dew hub accessory | **Deferred (owner).** If taken up: a power and dew hub for Trunnion users who won't pay $225 for a DewMaster2. Promise: set it and forget it, clear optics until dawn and an honest battery figure. 12 V battery in; up to 12 PWM heater outputs, each rated for a 2" eyepiece strap, and up to 4 separate, cheaper PC-fan headers (3- or 4-pin, with tach and PWM) (owner, ADR 0013); one hub per core, on POWER only; an ambient temperature and humidity sensor; 2 temperature-probe ports; pre-heat at power-up; automatic mode with low/med/high override. It feeds the core over one stock USB-C cable into the core's POWER port: 9 V PD for power, TTL serial on D+/D− for data (ADR 0009 decision 8), so the hub needs a PD source controller and no radio. It meters the whole kit with an INA228-class monitor (shunt, hardware charge and energy counting; current integration is the only way to read a LiFePO4's state of charge) and shows time left at the current draw; the observer decides (no automatic rationing). The core's feed is switched and metered on its own: heaters are cut before the core, because losing the core loses the encoder counts and the alignment. A hard low-voltage floor (about 10.5–11 V, for lead-acid and AGM) is protection, not rationing: at the floor the hub cuts the heaters, then the core. No display or controls on the box: the handset is the universal control, so the accessory protocol describes its controls and sensors itself (ASCOM Switch and ObservingConditions semantics; ADR 0013). Comes after the handset. Rejected: Alpaca exposure, a dew-only box, an own display. Rejected for the link: WiFi, a USB serial device on port B or C (power flows the wrong way), and the hub on USB/DATA (takes the Mac's port). One cable settles the hub-to-core ground path; the heater PWM return inside the hub is still open. Record: `_bmad-output/forge-dew-heater-accessory/forge-dew-heater-accessory.md` | Protocol drafted (ADR 0013); hub design: Phase 2 |
| D15 | User file storage | The Pico 2 W's own flash with littlefs; an SD card; an SPI flash chip | **Decided (owner): the Pico's own flash.** About 2.4 MB is free beside a 1.5 MB image, enough for lists, comets, custom objects and a compact catalog (*estimate*: OpenNGC at 30–60 bytes an object, under 1 MB). An SD card needs 4 GPIO and ADR 0002 has none; a flash chip adds cost for space nobody needs yet. Wear is bounded by N11. Storage design and library: **deferred until the F21 requirements spike** at Phase 2 start, since file sizes, counts and write patterns decide whether a filesystem is needed at all. Candidates, behind a small storage interface of our own: `github.com/soypat/lfs` (BSD-3-Clause, no dependencies), a pure-Go port of littlefs 2.11 that claims no heap allocation after mount, with power-cut and C-interop tests, but new (v0.2.2, July 2026, one author, the author of `cyw43439` and `seqs`); `tinygo.org/x/tinyfs` (BSD-3-Clause; littlefs 2.8.1 in C through CGo), which allocates on every file operation, breaking the no-allocation rule, and needs an unreleased `dev` commit for a miscompile fix; a plain-Go record store on the F8 ring design. Whatever is chosen sits at a fixed flash address, never on TinyGo's `machine.Flash` region. Adding a library needs the owner's OK | Storage: decided; design and library: F21 spike, Phase 2 start |
| D16 | Accessory protocol (handset, hub) | Text commands; LX200 extensions; binary frames with a fixed schema; binary frames with self-describing controls | **Drafted (owner and design review, ADR 0013, `docs/accessory-protocol.md`).** 115200 8N1 on port A and POWER, read by DMA; COBS frames of at most 256 bytes with a 5-byte header (session byte in every frame) and CRC-16; payloads in a hand-encoded protobuf wire-format subset. The accessory speaks first. Heartbeats decide liveness. v1 carries position, controls and sensors (descriptors, at most 64 per device) and one alert type with one required code, shutdown. Catalog browsing (paged, from the core) and a TCP binding for a wireless handset are reserved. Raw-byte trace on USB/DATA stays in release builds, off by default. Gates in the E01 spike: DMA drain under WiFi load, trace cost, multicast receive | Accept: after the E01 spike |

The bias here is to decide D1, D2 and D8 first and defer D3–D7 until Phase 1 hardware works. None of
D4–D7 changes the Phase 1 board, because the accessory ports (F12) and the expansion header
already cover them, and the GPS lives on handsets.

## Risks, scope and acceptance

The biggest risk is scope creep from Phase 2 into Phase 1; the accessory port exists so Phase 1 can
ship without solving it.

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| SkySafari Basic Encoder misbehaves on port 4030 | Medium | Low | Configurable port (F4); test 4030 and an alternate |
| Phone drops the Trunnion AP because it has no internet | Medium | Medium | Document the phone setting; station mode (F6) as alternative once it ships |
| Encoder noise on long cables gives phantom counts | Low | High | RC + Schmitt inputs; N1 test with the real harness |
| A2-stepping boards and E9 leakage | Low | Low | Driven inputs; no internal pull-downs; prefer A4 boards |
| Alignment math in Phase 1.5 is harder than expected | Medium | High | Ship two-star (A1) first and add terms only as A3 allows; test against SkySafari on the same counts |
| A power bank ignores the keep-alive pulses and turns off | Medium | High | Pulse current, length and interval are settings (F15); test with one PD bank and name it in the manual; other banks are untested |
| TinyGo's WiFi stack (`cyw43439` AP mode, `seqs`) hangs, drops or leaks under phone reconnects; AP mode has no upstream example | Medium | High | D1 spike gates 1–3 (ADR 0001) run first: AP and DHCP, reconnects, silent drops, 6 h soak, latency with 4 clients. A failed gate past a one-week fix budget → C |
| Soft-float maths in TinyGo misses A7 | Low | Medium | Benchmark a 50-point fit in the D1 spike |
| TinyGo does not use the RP2350 FPU, so Phase 2's catalog filter runs slowly | Medium | Medium | Record `float64` and `float32` filter times in the D1 spike; plan Phase 2 around them (precompute, spatial index), or a C build |
| CPU or RAM too small for the core plus several clients (handset, eFinder, apps) | Low | High | D1 spike benchmark: double-precision alt/az transforms per second, a filter pass over ~13,000 objects, free RAM with WiFi and 4 clients, second-core use. Bad numbers trigger the plain-C fallback |
| SkySafari applies its own local offset near the align target on top of Trunnion's sync, correcting twice | Medium | Medium | Bench check before Phase 1.5 alignment work |
| A power bank cannot feed an eFinder (≈ 1 A) on top of the core | Low with PD, Medium without | Medium | A 9 V PD bank feeds the 3 A buck (ADR 0009); the PD trigger reports what the bank offers and the firmware warns (F19); hold-up keeps the core running through dips; recommend a PD bank or a 12 V battery |
| A bank refuses 9 V, or renegotiates and glitches the rail | Medium | Medium | 5 V fallback through an over-voltage-cut-off switch; hold-up on the core; test one PD source of 20 W or more before layout and recommend that class in the manual (ADR 0009) |
| Users mix up the POWER and USB/DATA ports | Medium | Low | Either works as power, and neither mix-up does damage; clear enclosure labels and manual (ADR 0009) |
| The low-battery cutoff fires early on a cold Li-ion pack, a dew heater on the same battery, or a long thin cable | Medium | Medium | 30 s filter (*estimate*); editable cutoff; the manual explains the causes and the custom setting; bench test on a falling supply (ADR 0012) |
| The CYW43 can't be powered down from TinyGo, or the RP2350 can't drop its clocks, so the draw after a cutoff stays high | Medium | Low | E01 spike gate; the manual says to unplug the battery at once; deep sleep only if the firmware moves to C (ADR 0012) |
| Eyepiece display too bright for dark-adapted eyes | Medium | Medium | D5 prototypes before committing |

**Out of scope for Phase 1:** on-device alignment, object catalogs, handsets and their displays and
buttons, plate solving, motor control (GoTo deferred, D11), equatorial mounts, Bluetooth (deferred
until people ask for it).

### Acceptance tests for Phase 1

- [ ] N1 count-integrity test passes on both axes
- [ ] SkySafari connects as Basic Encoder System over AP and holds a session for 6 h (N10)
- [ ] Side-by-side field test against SkySafari's own alignment: at least 8 of 10 targets
      land in a 1° field after a two-star alignment, beside a known-good gateway (OKR-1)
- [ ] 50 phone WiFi reconnects with no reboot and no count loss (N10)
- [ ] Boot to ready and query latency meet their required values (N5, N4)
- [ ] Power draw and runtime meet N6
- [ ] From a 12 V supply, every accessory port holds ≥ 4.75 V with 2 A total accessory load (N7)
- [ ] From a 9 V PD bank on POWER, the PD contract is 9 V and every accessory port holds ≥ 4.75 V
      with 2 A total accessory load (N7)
- [ ] A bank without PD on POWER runs the core on the 5 V fallback (N7)
- [ ] Wired BBox works over USB/DATA from a Mac running SkySafari 7 while a bank on POWER runs the
      box (U8, F10)
- [ ] A 3,000 mAh power bank stays on for the full N6 runtime with the keep-alive running (F15)
- [ ] BBox and the debug console work over USB CDC (F10)
- [ ] Settings survive 20 power cycles and a USB flash of a larger firmware image (F8)
- [ ] Switching between two telescope profiles changes the axis config, drops connected clients, and
      persists across a power cycle (F16)
- [ ] Firmware flashes over USB from a laptop without opening the enclosure (F17)
- [ ] On the barrel input from 7 V to 16 V, the web page shows the voltage within 0.1 V of a
      meter, and warns once it falls below the set threshold (F20)
- [ ] With a 5 V bank without PD on POWER and enough accessory load to pull the rail below
      4.8 V, the web page warns of the sag (F19)
- [ ] Holding the WiFi reset button restores default WiFi settings, and a phone can join the access
      point again (F18)

### Sources

- [Raspberry Pi Pico 2 W launch post](https://www.raspberrypi.com/news/raspberry-pi-pico-2-w/)
- [RP2350 A4 stepping announcement](https://www.raspberrypi.com/news/rp2350-a4/)
- [CNX Software: RP2350 A4 — E9 fix and 5 V-tolerant GPIO](https://www.cnx-software.com/2025/07/29/raspberry-pi-rp2350-a4-stepping-fixes-e9-gpio-erratum-9-glitching-bugs-introduces-2mb-flash-variants/?amp=1)
- [Project Pluto: Tangent/BBox protocol (Q and R commands)](https://projectpluto.com/encoders.htm)
- [SkySafari support: Q wake-up burst for BBox devices](https://support.simulationcurriculum.com/hc/en-us/community/posts/115007166668/comments/115002983047)
- [SkySafari support: Basic Encoder over a non-default port](https://support.simulationcurriculum.com/hc/en-us/community/posts/1500000755322/comments/11294315372823)
- [SkySafari support: request for a BBox GoTo command](https://support.simulationcurriculum.com/hc/en-us/community/posts/115008035227/comments/115005317047)
- [Nexus-II user manual 1.2 (protocols supported)](https://www.astrodevices.com/resources/Nexus-II_User_Manual_1.2.pdf)
- Serial pinouts for ServoCAT, Argo Navis and Sky Commander, from two SkyFi app notes:
  `docs/reference/serial-pinouts.md`
