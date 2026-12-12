---
type: ux-spec
title: "Trunnion hardware interaction spec"
status: draft
parent: initiative-phase1-wifi-gateway
resolves: OQ-6
feeds: OQ-2 (pinout, D8)
sources:
  - docs/PRD.md
  - _bmad-output/initiative-phase1-wifi-gateway/prd-trunnion-phase1/prd-trunnion-phase1.md
  - docs/adr/0002-pinout-pico2w-carrier.md
  - docs/adr/0011-pi-bay-and-ttl-goto-port.md
---

# Trunnion hardware interaction spec

How the observer uses the box and its controls across **all** phases. The pinout (OQ-2, D8) is
derived from the
inventory at the end, so the carrier board does not need a respin for later phases. Phase 1 builds
none of the
Phase 2+ controls; it only reserves pins and connectors for them.

## Observers and situations
<!-- open -->

- **Planner.** Builds a list before dark and works through it.
- **Explorer.** Wants to know what is good near where the scope points, or up right now.
- **Plans change.** Clouds take half the sky, so the observer makes the best of the clear part.
- Conditions: dark-adapted eyes, cold, gloves, eye at the eyepiece (up to ~1.5 m above the rocker box).

## Principles
<!-- open -->

0. **The physical UI is modular (owner).** Commercial DSCs force one UI on everyone at a high price.
   Trunnion keeps one
   core (counting, catalogs, search, filters, lists, sites, horizon, guidance) and lets the observer
   pick the
   controls that suit them: knob, keypad, buttons, or none (SkySafari only). Each UI is more code,
   but the core
   stays the same. How the modules attach and where UI code runs is open (see Controls).
1. **The phone is optional.** Every task at the scope (find an object by catalog number, browse,
   filter, follow
   a list, learn the horizon, pick a site) works from the device's own controls with no phone. The
   phone is one
   option, never a requirement. (Owner, stated.)
2. **Import plans, do not build a planner.** Planning tools already exist; Trunnion reads their
   lists. Import is
   an optional extra for planners, done from any browser before the session.
3. **The telescope is the pointer.** Browsing can use the scope's own position, not only menus.
4. **Dark-safe.** Nothing on the box or eyepiece unit ruins dark adaptation.

## Decided so far

| Topic | Decision | Phase |
| --- | --- | --- |
| Object lookup | On the device: by catalog number, by browsing, by filter, or from an imported list. No phone needed for any of them | 2 |
| Import formats (optional) | SkySafari `.skylist`, CSV, OpenAstronomyLog (OAL) target lists, uploaded through the web UI from a phone or laptop. The browser parses and name-matches, shows unmatched names, and sends the device compact catalog IDs; the Pico never parses XML | 2 |
| Browse by pointing | Point the scope at a region; the device lists the best objects near there that pass the filters. Also covers "only this part of the sky is clear" | 2 |
| Filters | Minimum altitude, magnitude, surface brightness, size against the eyepiece field, object type, visible for at least N more hours, not yet observed. Objects with missing data are never hidden silently (Argo Navis lesson) | 2 |
| Horizon mask | Learn the real horizon by tracing it with the scope through 360°. Capture is **hold a button and sweep** (continuous sampling, ~1° azimuth steps). A partial trace is allowed; untraced azimuths use the flat minimum-altitude setting | 1.5 at the earliest (needs the alignment model), 2 natural |
| Cloud mask | Same gesture, marked temporary: "cloudy tonight", cleared by the observer | 2 |
| Sites | A **site** holds GPS location and horizon mask, separate from telescope profiles. Saved ("my backyard") or ad hoc ("tonight only", can be promoted to saved). At power-up, saved sites near the current GPS position are offered and the observer confirms which to load; it never loads one silently | 1.5 / 2 |
| Audio guidance | Adopted (owner likes it): a tone that rises in pitch as the scope nears the target and a click when on target, so the eye stays at the eyepiece. Needs a small speaker or buzzer on one PWM pin, on whichever unit is chosen; volume and mute to be designed | 2 |
| Smart handset | **Optional.** A handset with its own MCU runs its own UI and talks to the core over a versioned handset protocol. Observers who drive from SkySafari skip it. Dedicated phone apps can use the same protocol over WiFi (owner) | 2 |
| Handset attachment | Either **docks directly onto the core unit** (board-to-board, "like Lego") to form one Nexus/Argo Navis-style unit for a stalk, which saves the handset's own enclosure, power and cable (lower COGS), or **connects by cable** for remote mounting (owner) | 2 |
| eFinder | Trunnion talks to several devices at once (handset, eFinder, phone apps, SkySafari). Port count and processing budget must cover this. **Integrated: a Pi Zero 2 W in a bay inside the box (ADR 0011)**; an external eFinder Lite still works over WiFi (LX200 on TCP 4060). The eFinder is open source, so adding Trunnion support there may be practical (owner) | 3 |
| Links to handsets and apps | **WiFi plus a wired connection now; Bluetooth LE later, only if people ask.** The CYW43439 supports BLE, so no hardware change is needed to add it. Reasons: SkySafari and similar apps do not talk BLE; crowded star parties risk WiFi/BLE interference; when a device needs a power bank anyway, a cable carrying power and reliable comms beats wireless (owner) | 2 |
| Wired handset link | **USB-C socket carrying serial, not USB (owner).** 4 lines over any USB 2.0 C-to-C cable: 5 V, GND, UART TX and RX on the data pins. Cheap socket and cable, glove-friendly, reversible, handset firmware can stay in Go. A wrong plug must be harmless: the core enables 5 V only after it detects a handset through the CC resistor, and blocks back-feed from a power bank. A charge-only cable (no data wires) gives a clear "no data link" on the handset, never silence. Docking carries the same 4 signals on pogo pins. Socket placement is decided by wiring and routing, not confusion: insertion is once per session (owner). **Wrong port (ADR 0011):** both ports carry TTL serial, so a handset in GOTO or a GoTo controller in HANDSET is electrically harmless; the firmware sees the wrong protocol and shows a wrong-port pattern on the status LED [ASSUMPTION: protocol detection is firmware's to design]. A USB device in port A or B is detected by its D+ pull-up before the UART starts, and gets the same pattern | 2 |
| eFinder link | **Inside the box, in the Pi bay (owner, 2026-12-08; ADR 0011).** A Raspberry Pi Zero 2 W, radio off, sits face down on a 2×20 header and talks to the core over 3.3 V TTL serial. A USB camera the observer may already own, such as a ZWO ASI120MM-S or Mini, plugs into the Pi and runs up to the tube; only the camera cable is long. This saves the eFinder's own box, display, controls and power supply. The bay's 5 V is switched and current-limited (~1.2 A) [ASSUMPTION: Pi plus camera ~1 A; measure], and the core asks the Pi to shut down before it cuts power. Trunnion speaks LX200 as one more protocol plug-in. An external eFinder Lite mk2 connects over WiFi (10.0.0.1:4060). Superseded: ADR 0008's USB host port (2026-12-07) and the earlier Pi UART patch on an accessory port | 3 |
| Accessory ports | **Two USB-C accessory ports, both TTL serial (owner; ADR 0011).** Port A "HANDSET" for a handset; a docked handset uses its signals on pogo pins. Port B "GOTO" for an open GoTo controller: ScopeDog mk3 wired from its Pi UART, or OnStepX on a spare `SERIAL_x` port, LX200 at 9600. SiTech and ServoCAT are not supported. Each port has its own switched, current-limited 5 V output sized for ~1 A, CC detect and a fault flag. An RS-232 device uses a MAX3232 dongle (D13). The power input must cover the core, both ports and the Pi bay [ASSUMPTION: ~2 A in the worst case, so 9 V PD, a 3 A bank or the barrel] | 2–3 |
| Time and site | **GPS lives in the handset, not the core (owner)**, so its cost falls only on observers who use features that need it. The core keeps time and site as a service fed by whichever source is connected: SkySafari's "Set Time and Location" on connect (LX200 set commands), the handset's GPS, an eFinder (own GPS dongle, LX200 set commands), or the phone web page. The core has no battery-backed clock, so it starts each session without time and says so | 1.5 / 2 |
| Alignment without a handset | SkySafari on LX200 or Alpaca sends a sync when the observer taps Align; the core records each sync as an alignment point and fits its own model. Nexus DSC users align this way today | 1.5 |
| Session log | Later: export what was observed as OAL (DeepSkyLog, SkySafari) | 2+ |

## Controls and where they live
<!-- open -->

Not yet decided. The controls must support **catalog-number entry on the device** (phone optional),
as well as
browsing, filters, list stepping and the hold-and-sweep horizon capture.

- [ ] Object entry: by catalog number **and by common name**. The owner often knows a name but not
      its number
      (e.g. a "Bode's" object), and many objects are like that. Owner leans to a knob with
      type-ahead (3) or
      momentum scrolling (4); a small keypad plus knob (5) is the most flexible but may not be worth
      the effort.
      Name search must tolerate spelling variants (apostrophes, "Bodes" vs "Bode's") and match any
      word of the
      name, ignoring generic words like "nebula" or "galaxy".
      Catalog numbers: **pick the catalog (Messier, NGC, IC, …) from a short list, then enter only
      the number**;
      the observer never spells out "NGC" or "M" (owner).
      The last-used catalog is remembered, so entry starts at the number; going "up" a menu level
      (to change
      catalog) must be fast, one press (owner).

- [ ] Placement (one box or two): **deferred by the owner.** The physical UI is probably the biggest
      part of the
      product, so it gets its own design pass. Constraints the owner named:
      - Weight on the tube upsets balance.
      - Controls near the eyepiece invite bumping the scope off target.
      - Nexus DSC and Argo Navis handsets usually mount on a post, off the tube. PiFinder is one
        unit on the tube,
        likely for cost and simplicity (its camera has to ride on the tube anyway).
      - Placement affects the horizon capture gesture: "hold a button and sweep" assumes a hand free
        to hold the
        button while moving the tube. A post-mounted handset may need a start/stop toggle instead.
- [x] Controls on the main box itself (owner): a **WiFi reset button**; **no power switch**, since
      power comes
      over USB-C and the observer just unplugs it. Plus the status LED (F9) and BOOTSEL reachable
      for recovery
      (F17). [ASSUMPTION: the reset button is recessed and needs a long hold, so a bump in the dark
      cannot wipe
      WiFi settings.]
- [x] Openings and labels on the box (ADR 0002, ADR 0009, ADR 0011): four USB-C sockets labelled
      "HANDSET", "GOTO", "POWER" (9 V PD) and "USB/DATA"; an opening for the Pi bay's camera
      cable; the dim red fault LED beside the status LED; recessed WiFi reset and BOOTSEL buttons,
      spaced apart and labelled. POWER and USB/DATA are easy to mix up, so the labels and manual
      must make the difference obvious.
- [ ] Display type (D5).

## Status LED patterns
<!-- decided: owner, 2026-12-10 -->

One red LED (F9), readable with no phone and no handset.

| Pattern | Meaning | Phase |
| --- | --- | --- |
| Fast, even blink | Starting, or WiFi is not up | 1 |
| Slow, even blink | WiFi is up, no client connected | 1 |
| Steady | Client connected | 1 |
| Two flashes, pause, repeat | Wrong device in HANDSET or GOTO | With the F12 firmware |
| Three fast flashes, two-second pause, repeat | Low-battery cutoff (F20): ports, Pi bay, encoders and radio are off | With the F20 firmware |

- **Wrong device** means a USB device, such as a USB serial adapter. A handset in GOTO does no harm
  and does not trigger it.
- The firmware turns that port's 5 V off. The pattern replaces the others until the CC line shows
  the device is unplugged.
- The pattern does not name the port: the observer has just plugged the cable in. If both ports were
  occupied at power-on, unplug one and see if the flashing stops. The web page names the port.
- With the LED set to off for a dark site, this pattern still shows, at the dimmest level.
- **Low-battery cutoff** (owner, 2026-12-11) replaces every other pattern, including wrong device,
  and shows at the dimmest level even with the LED set to off. With the radio off, the LED and the
  USB console are the only signals; a handset shows "shutting down" only until port A goes off. It
  lasts until the battery is unplugged (ADR 0012).
- Blink rates are set with the firmware. The fault LED is separate and driven by hardware only (ADR
  0005).

## Hardware inventory for the pinout
<!-- open -->

Pin numbers are in the pinout ADR,
[docs/adr/0002-pinout-pico2w-carrier.md](../../../docs/adr/0002-pinout-pico2w-carrier.md) (OQ-2).
Port A gets UART0, the Pi bay UART1, and port B a PIO UART (ADR 0011). The core has no GPS. The
Pico 2 W has about 26 usable GPIO (GP23–25 and GP29 serve the CYW43 radio and VSYS sensing).

| Component | Phase | Signals | GPIO | Lives on |
| --- | --- | --- | --- | --- |
| Azimuth encoder A/B | 1 | PIO input | 2 | Core |
| Altitude encoder A/B | 1 | PIO input | 2 | Core |
| Status LED, dimmable (F9) | 1 | PWM | 1 | Core |
| WiFi reset button | 1 | Input | 1 | Core |
| Power-bank keep-alive load | 1 | Output | 1 | Core |
| BOOTSEL reachable (F17) | 1 | Module's QSPI_SS, not a GPIO | 0 | Core |
| GPS (F13) | 2 | Handset UART | 0 | **Handset**, not the core (owner) |
| Accessory port A "HANDSET" | 2 | UART0 TX/RX, CC detect, 5 V enable, fault flag (owner: the observer is told "port A overloaded") | 5 | Core |
| Accessory port B "GOTO" (ADR 0011) | 2–3 | PIO UART TX/RX, CC detect, 5 V enable, fault flag | 5 | Core |
| Pi bay for the integrated eFinder (ADR 0011) | 3 | UART1 TX/RX, 5 V enable, shutdown request, Pi running. Its fault flag lights the fault LED only | 5 | Core |
| POWER port hub link on D+/D− for the deferred D14 hub (ADR 0009) | later | PIO UART TX/RX | 2 | Core |
| I2C0: the POWER port's PD trigger (the source's contract, to warn when it cannot feed the accessories), two voltage monitors, expansion header | 1 | SDA/SCL | 2 | Core |
| **Total** | | | **26** | No spares. More inputs later: an I2C expander on the header |

Not on the core: display, knob, keypad, buttons, buzzer for audio guidance, GPS. They live on the handset.
Three accessories can run at once: a handset on HANDSET, a GoTo controller on GOTO and the
eFinder in the Pi bay. A GoTo unit brings its own motor power and may power the core through the
barrel input; it never draws motor current from a port.

## Open items
<!-- open -->

| Item | Owner | Notes |
| --- | --- | --- |
| Scope change: on-device catalog, sites, horizon and cloud masks | John (PM) | Source PRD lists catalogs as never on the device and assumes SkySafari picks targets |
| Catalog data license (e.g. OpenNGC) against GPL firmware | Owner | Check before shipping a database |
| Compute and RAM benchmark in the E01 TinyGo spike: double-precision alt/az transforms per second, a filter pass over ~13,000 objects, free RAM with WiFi and 4 clients, second-core use. Bad numbers trigger the plain-C fallback | John (PM) | **Decided by the owner.** John adds it to E01 in the initiative PRD |
| eFinder link. Facts from [eFinder Lite mk2](https://github.com/AstroKeith/eFinder_Lite_mk2) (Python on a Raspberry Pi Zero 2W, not MicroPython): the **Nexus is the USB host and powers the eFinder**; the Pi is a USB serial gadget (`/dev/ttyGS0`, 115200). Protocol is plain LX200: `:P#`/`:U#` precision, `:Gt# :Gg# :GL# :GC# :GG#` site and time, `:GW#` alignment status, `:GR# :GD#` position, `:Sr…# :Sd…# :CM#` sync, `:MS#` goto. WiFi fallback connects to `10.0.0.1:4060`. mk1 used a Pi hardware UART instead of USB. Repo has **no license file** (tetra3 has its own): interoperate, never copy code. Options: (a) WiFi: Trunnion answers LX200 on 10.0.0.1:4060, no eFinder change; (b) wired: Pi UART to the USB-C serial accessory port, small eFinder config change, port must supply ~1 A at 5 V [ASSUMPTION: Pi Zero 2W plus camera draw]; (c) USB host on the Pico, hard: its one USB port is power and flashing, PIO-USB host is C-only | Owner | **Superseded 2026-12-08 by ADR 0011:** the eFinder's Pi moves into a bay inside the box on a TTL UART, with a USB camera; an external eFinder uses (a) WiFi. **Earlier, 2026-12-07, ADR 0008:** a stock USB cable into a USB host port (B or C), no eFinder UART patch. **Earlier decision (owner): (b).** One cable carries power and data, since the eFinder needs ~1 A at 5 V either way; the eFinder side is a small patch to its open-source code. (a) WiFi costs no pins and may come free with LX200 on port 4060; (c) not planned |
| SkySafari alignment bench checks: (1) does SkySafari also apply its own local offset near the align target, correcting twice; (2) the core's rule for starting a new alignment, since a sync has no such signal; (3) does native Alpaca send site and time as LX200 does | Winston / bench | Before Phase 1.5 alignment work |
| LX200 vs Alpaca-first (OQ-1): LX200 now serves the eFinder and handset-less alignment | John (PM) | Reweigh OQ-1 |
| `.skylist` format | Owner | Undocumented; work from real exported files |
| Wrong-port pattern on the status LED | — | **Decided (owner, 2026-12-10):** two flashes, pause, repeat; see [Status LED patterns](#status-led-patterns) |
