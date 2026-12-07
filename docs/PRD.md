# Trunnion — Product Requirements Document

Dec 6, 2026 · @Aaron · Status: Draft v0.5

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
- Two identical USB-C serial accessory ports replace the single 4-pin port (F12). The board also has
  room for a third, unpopulated port (no socket or parts fitted), kept for a possible GoTo
  accessory.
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

Near-zenith use matters: alt-az DSC alignment is weakest there, and it is where this user observes
most. That makes U4 more valuable than it would be for a typical user.

## Phased roadmap

Trunnion ships in four steps on one board. Phase 1.5 moves the alignment model onto the device,
which Phase 2's display cannot work without.

&#91;embedded content: Trunnion roadmap · 4 phases, 3 gates\]

Later phases add hardware only as accessories (handsets, an eFinder, perhaps a GoTo unit), which
plug into the accessory ports the Phase 1 board already has (F12): two fitted, and room for a third.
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
| F7 | Web page (phone browser) for status, live counts, encoder settings, WiFi settings and telescope profile selection. No firmware update over WiFi: firmware is flashed over USB (F17) | P1 |
| F8 | Settings persist in flash across power cycles and across USB firmware updates (F17). Settings live at a fixed address at the end of flash, outside any firmware image, never directly after the image; a schema version drives migrations between firmware versions | P0 |
| F9 | Status LED shows power, WiFi up, and client connected; dimmable or off for dark sites | P0 |
| F10 | USB CDC serial exposes the same BBox protocol and a debug console | P0 |
| F11 | ASCOM Alpaca Telescope device (HTTP/JSON + UDP discovery): report RA/Dec and Alt/Az, take `SlewToCoordinatesAsync` as the push-to target (completes instantly, never slews), `SyncToCoordinates` as "add alignment point" (A2). Time and site come from the time and site service (F13). An LX200 subset serves the eFinder and SkySafari: position, sync (`:CM#`) as "add alignment point", and the site and time set commands. Which protocol leads in Phase 1.5 is D10 | P2 — Phase 1.5, needed by Phase 2 |
| F12 | Two identical USB-C serial accessory ports, plus a third (port C) laid out on the board but unpopulated: its parts are left off at assembly and can be fitted later for GoTo. Ports A and B carry serial, not USB: 5 V, GND, and UART TX and RX on the data pins, over any USB 2.0 C-to-C cable. Each has a switched, current-limited 5 V output sized for about 1 A, a CC line to detect an attached device, and its own fault flag. Either port takes a handset or an eFinder; the firmware tells them apart from the first bytes received. A docked handset uses the same signals on pogo pins (ADR 0002). Port C has two footprints on the same PIO UART, and only one is fitted: (a) a USB-C socket that works like ports A and B (3.3 V TTL, switched 5 V); or (b) a 6P4C modular jack with RS-232 levels through a 3.3 V RS-232 transceiver, for a GoTo controller such as ServoCAT (`docs/reference/serial-pinouts.md`). The 6P4C jack carries GND, TX and RX only: no 5 V, and positions 1 and 6 are not connected. Its pinout copies the Argo Navis serial port, so a ServoCAT owner's Argo Navis cable fits (D13). The pinout is printed on the board and published with a wiring table for other devices, so users can make their own cables. The encoder jacks are 8P8C, which a 6P4C plug fits, so the jacks are labelled and placed apart and the encoder inputs survive RS-232 levels. Port C is set to 9600 baud, with 8N1 or 8N2 to match the device | P0 hardware, P2 firmware |
| F13 | Time and site service: UTC time, latitude, longitude and elevation, set by whichever source is connected. Sources: SkySafari's "Set Time and Location" on connect (LX200 set commands), a handset's GPS, an eFinder, or the web UI. The core has no GPS and no battery-backed clock, so it starts each session without time and says so. The last site is saved in flash | Firmware Phase 1.5; GPS hardware on handsets |
| F14 | Atmospheric refraction correction from a standard formula (Bennett/Saemundsson class), scaled by pressure estimated from the site elevation and a default temperature editable in the web UI; no weather sensor | P0 for 1.5 |
| F15 | Power bank keep-alive: a GPIO-switched load draws short current pulses on the USB supply so a power bank does not turn off under Trunnion's low draw. Pulse current, length and interval are settings; the pulses count toward the N6 average | P0 (hardware and firmware) |
| F16 | Up to 4 named telescope profiles, each holding its axis config (F2) and reserved space for Phase 1.5 structural alignment terms (A4). The active profile is chosen in the web UI (F7) or over the USB console (F10) and persists across power cycles. Changing the active profile, or saving any other setting, drops every connected client; counts are kept so SkySafari's alignment survives the reconnect | P0 |
| F18 | A recessed WiFi reset button on the box restores the WiFi settings to their defaults when held, so an observer locked out of the access point can recover with no laptop. There is no power switch: the observer unplugs the power | P0 (owner: F7 lets the user change WiFi settings, so recovery is required; hold time set in E02) |
| F17 | Firmware is updated over USB only. The firmware reboots into the RP2350 bootloader on a USB command, so a laptop can flash it without opening the enclosure; BOOTSEL stays reachable for recovery. No over-the-air (WiFi) update | P0 |
| F19 | Accessory power: the firmware enables accessory ports one at a time, never together. It adds a fixed budget for each attached device (core 0.5 A, handset 0.3 A, eFinder 1.0 A, GoTo logic 0.2 A on a USB-C port C and nothing on the 6P4C jack, since a GoTo controller there has its own power; estimates until measured) and warns in the web page (F7) and on the USB console (F10) when the sum exceeds what the source advertises on CC. Default USB power counts as unknown and warns only when an eFinder is attached; barrel power counts as 3 A. It never turns a port off for budget reasons (ADR 0003) | P2 (with the F12 firmware) |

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
design*). In TinyGo, double-precision maths runs in software on the RP2350; at 50 points that is
still well within A7 (*inference — benchmark in the spike*).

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
| N7 | Supply range | Run from USB 5 V or a 7–16 V scope battery via an on-board buck rated for 3 A at 5 V. From 12 V, every accessory port holds ≥ 4.75 V with 2 A total accessory load (ADR 0003) | Bench supply sweep; electronic load on the ports |
| N8 | Temperature | Function from −10 °C to +40 °C with dew present | Freezer and field test |
| N9 | Phase 1 BOM | < $30 for board, connectors, PCB share and enclosure (*estimate*); Pico 2 W lists at $7 | BOM spreadsheet |
| N10 | Reliability | Survive WiFi client drop and reconnect with no count loss or reboot; hold a SkySafari session ≥ 6 h | Toggle phone WiFi 50 times; field session log |

**Accuracy note.** Encoder resolution is not the accuracy bottleneck. Real DSC pointing error comes
from mount non-perpendicularity, level, encoder coupling slop, and the alignment model. That error
is typically far larger than 32 arcsec (*inference, not measured on this scope*). Phase 1 owns count
integrity; pointing accuracy is owned by whoever runs the alignment model — SkySafari in Phase 1,
Trunnion from Phase 1.5.

## Hardware architecture

Phase 1 is a Pico 2 W on a small carrier PCB with encoder connectors, input protection, a power
stage, two USB-C accessory ports (room for a third, unpopulated: USB-C or a 6P4C RS-232 jack), a
WiFi reset button and an I2C
expansion header. Pin assignments are in ADR 0002. The Pico 2 W is socketed or castellated, not
redesigned around a bare RP2350, so the RF section stays pre-certified.

| Block | Choice | Rationale |
| --- | --- | --- |
| MCU + radio | Raspberry Pi Pico 2 W: RP2350, CYW43439 (2.4 GHz 802.11n, Bluetooth 5.2), 4 MB flash, $7 list | 12 PIO state machines for counting; hardware FPU helps Phase 2 trig; $1 more than a Pico W |
| Encoder inputs | 2× A/B quadrature (index unused), 5 V encoder supply | Matches typical DSC encoders; confirm part numbers on the scope |
| Input protection | Series resistor (≈ 1 kΩ) + small RC per line, Schmitt input enabled | ESD and cable noise on 1–2 m runs; RC corner well above max edge rate |
| 5 V on GPIO | Rely on RP2350's 5 V tolerance only with IOVDD powered; series resistors cover power-sequencing faults | Raspberry Pi rates RP2350 GPIO 5 V-tolerant as of the A4 stepping, only while the chip is powered |
| Encoder connectors | Match the existing StarMaster harness: 8P8C modular jack, pinout TBD. A 6P4C plug fits an 8P8C jack, so the encoder input protection must survive an RS-232 cable plugged in by mistake (F12, ADR 0002) | No re-cabling the scope; measure before layout |
| Power | USB-C 5 V in (also USB data for flashing and the console), plus 7–16 V barrel via a 3 A synchronous buck, diode-ORed with USB 5 V; reverse-polarity protection. The core (Pico VSYS, encoder 5 V) is fed through an ideal diode with a hold-up capacitor (encoders need ≥ 4.5 V); Pico VSYS accepts 1.8–5.5 V. The USB-C input's CC lines are read to learn the power bank's advertised current. No USB PD (ADR 0003) | Power bank or scope battery; a 12 V battery covers the core plus all accessories; an accessory's dip cannot reset the core |
| Accessory ports | 2× USB-C carrying serial (F12), each with a load switch (≈ 1 A, fault flag), CC detect, series resistors and ESD protection. A third port (C) is placed and routed but not fitted (do-not-populate), with two alternate footprints: USB-C TTL like A and B, or a 6P4C jack behind a 3.3 V RS-232 transceiver, with no 5 V on the jack | Handsets, an eFinder and a later GoTo unit without a new board; cheap cables everyone owns. The 6P4C option fits the RS-232 jack that ServoCAT, Argo Navis and Sky Commander use, with no USB-to-serial adapter |
| GPS | None on the core; handsets carry one (F13) | The core box sits low on the rocker with a poor sky view, and only handset users need it |
| Controls | Recessed WiFi reset button (F18); no power switch | Recovery without a laptop |
| Expansion header | I2C header (3.3 V, GND, SDA, SCL), unpopulated | A temperature/pressure/humidity sensor can be added later (e.g. dew warning) at near-zero board cost |
| Power bank keep-alive | Resistor load on the 5 V input, switched by a MOSFET from one GPIO (F15) | No standard USB signal keeps a bank awake; most turn off below roughly 50–100 mA (*inference — varies by bank*) |
| Indicator | One red LED with PWM dimming, plus off | Dark adaptation |
| Enclosure | 3D-printed ABS, mounts to the rocker box | Owner prints ABS reliably |

Ports A and B each take one of the RP2350's two hardware UARTs. Port C uses a PIO UART on either
footprint. USB CDC (F10) does not need one.
ADR 0002 gives the full pinout and the carrier board rules (antenna keep-out, USB and BOOTSEL pads,
USB-C crossover).

**RP2350 errata.** The launch A2 stepping has erratum E9 (GPIO input leakage); A3 and later fix it.
Encoder outputs are actively driven, so E9 is low risk here. The board still assumes A2: every
pull-down that must hold a pin low is external and 8.2 kΩ or less (ADR 0002).

## Firmware architecture and extension hooks

Counting lives entirely in PIO, and every protocol reads the same snapshot, so later phases add
consumers without touching the counting path.

&#91;embedded content: Trunnion firmware architecture · Phase 1 core and later consumers\]

- **Core split.** PIO counts without the CPU, so a single core running WiFi, the TCP/IP stack and
  the protocol servers cannot lose counts. Moving the alignment engine to the second core is
  optional and depends on TinyGo's multicore support (unverified).
- **Protocol plug-ins.** Each server implements one interface (parse bytes, read snapshot, reply).
  BBox ships in Phase 1 over TCP and USB CDC; Alpaca and LX200 (Phase 1.5) and the handset protocol
  are added the same way. Alpaca has no raw-encoder mode, so BBox stays for SkySafari-side
  alignment.
- **Hooks built in Phase 1:** accessory port drivers and connectors, a versioned settings schema
  with up to 4 telescope profiles (F16), room for site, time and alignment data (A4, F13), and a
  settings-change notice that handsets can later subscribe to.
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
| D1 | Firmware stack | Pico SDK in plain C; TinyGo; Rust/embassy; MicroPython | TinyGo (decided: owner prefers Go). One-weekend spike first: PIO quadrature counting, AP mode, TCP BBox server, 50 phone reconnects with no hang or lost count; also check flash settings and reboot-to-bootloader over USB. Spike fails → the Pico SDK in C (owner; MicroPython ruled out: its garbage collector conflicts with N4 and the no-allocation rule). The Pico 2 W hardware is not in question | Before Phase 1 coding |
| D2 | Encoder count per rev | 10,000 vs 40,000 | Measure on the scope (see above) | Before Phase 1 bench test |
| D3 | Physical inputs | None (app only); 2 buttons on eyepiece module; joystick; modular handsets | **Decided: modular.** Inputs live on optional handsets the observer chooses (knob, keypad, buttons); the core has only a WiFi reset button (F18). One reference handset first; others can follow from a documented handset protocol | Decided (hardware interaction spec) |
| D4 | Handset link | Wired UART on accessory port; WiFi/BLE remote; I2C over long cable | **Decided:** a smart handset with its own MCU, on a USB-C serial accessory port (F12), docked or on a cable. Phone apps can use the same protocol over WiFi. Bluetooth LE later, only if asked for: the radio supports it, but SkySafari does not use it | Decided (hardware interaction spec) |
| D5 | Display type (per handset) | SSD1306 mono OLED + red filter; colour OLED driven red-only; red LED segments | Prototype two; dark adaptation decides, measured at the eyepiece | Phase 2 prototype |
| D6 | Time and site source | From SkySafari over LX200; GPS module; manual entry in web UI | **Decided (changed in v0.3):** no GPS on the core. Any connected source sets time and site (F13); handsets carry the GPS | Decided |
| D7 | Plate-solver interface | LX200 sync (`:CM#`) over accessory UART or TCP; custom protocol | **eFinder decided:** LX200 over an accessory port. Checked in eFinder Lite mk2 source: it reads site, time and position, and syncs with `:Sr`/`:Sd`/`:CM#`. A small eFinder patch moves it from USB to its Pi UART and pushes its GPS site and time. Other solvers (PiFinder) still to check | Phase 3 start |
| D8 | Pinout | Choose pins ad hoc; derive from an inventory | **Decided: ADR 0002** (`docs/adr/0002-pinout-pico2w-carrier.md`), from the inventory in the hardware interaction spec; pin functions and the antenna keep-out still to check against the Pico 2 W datasheet. Original recommendation: derive from a hardware interface inventory: every component across all phases (encoders, GPS, accessory port, display, buttons, power, keep-alive load, LED, I2C header) and the signals each needs. First revisit the long-term hardware UI/UX (display, buttons, LEDs, connectors, enclosure controls across all phases) so the board needs no respin for later phases. The inventory then drives the KiCad files and the firmware's single hardware-facts file in parallel; record it as an ADR | Before any Phase 1 code and before the carrier board track |
| D9 | Phase for station mode (F6) | Phase 1.5; Phase 2 | AP mode only in Phase 1 (decided). Station mode first needs a way to find the device's IP with no display and no Bluetooth app (owner rule). Candidates: Alpaca UDP discovery (Phase 1.5, F11), mDNS name, USB console, router reservation. Alpaca discovery suggests pairing station mode with Phase 1.5 (*inference*). Pick when Phase 1 ships | Phase 1 ship |
| D10 | Phase 1.5 protocol | Alpaca first; LX200 first; both | **LX200 first, then Alpaca (owner).** LX200 serves the eFinder, handset-less SkySafari alignment and time and site, and lets Trunnion feed ScopeDog (D11). Alpaca follows for discovery and a richer API | Decided |
| D11 | GoTo | Never; accessory with own MCU and motor power; motors on the core | **Deferred (owner).** If taken up, GoTo is an accessory on port C with its own MCU, drivers and motor power; the core sends targets and rates. A second route needs no new hardware of ours: a third-party controller such as ServoCAT on port C's 6P4C RS-232 jack (F12). There, ServoCAT is the "traffic cop": the planetarium app talks to ServoCAT, and ServoCAT asks the DSC (Trunnion) for position. So Trunnion must answer in a DSC protocol that ServoCAT speaks (Argo Navis or Sky Commander class), which needs the Phase 1.5 alignment model. Motors on the core are rejected: power and noise next to the encoder inputs and antenna. Separately, Trunnion can act as the encoder source for ScopeDog (LX200, like a Nexus), which rides on the Phase 1.5 LX200 server | When an owner or user asks for it |
| D12 | Power budget | All ports share the rail and the user debugs brownouts; a lower-current handset port; USB PD at 9 V plus a firmware power manager; shared rail plus core hold-up, a 3 A buck and warnings | **Decided: ADR 0003.** Shared 5 V rail with 1 A per port; the core rides through dips on a diode and hold-up capacitor; the 7–16 V buck is sized for 3 A; the firmware staggers port enables and warns (F19). No USB PD unless measured draw or users' brownouts demand it | Decided; bench-check the eFinder's draw before layout |
| D13 | Port C 6P4C jack pinout | Copy Argo Navis; copy Sky Commander; copy ServoCAT's DSC-side port; Trunnion's own; solder jumpers to choose at assembly | No single jack can match all three devices: GND sits at position 5 on ServoCAT, 4 on Argo Navis and 2 on Sky Commander, and a standard flat phone cord reverses positions (2↔5, 3↔4). **Decided: copy the Argo Navis jack (owner; ADR 0002).** Position 2 TD, 3 RD, 4 GND; 1, 5 and 6 not connected. Trunnion takes the Argo Navis's place behind a ServoCAT, so the ServoCAT-to-Argo Navis cable owners already have fits unchanged, however ServoCAT's DSC-side port is wired | Decided; bench-check with a ServoCAT and its Argo Navis cable before the first board order |

The bias here is to decide D1, D2 and D8 first and defer D3–D7 until Phase 1 hardware works. None of
D4–D7 changes the Phase 1 board, because the two accessory ports (F12) and the expansion header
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
| A power bank ignores the keep-alive pulses and turns off | Medium | High | Pulse current, length and interval are settings (F15); test against several common banks |
| Soft-float maths in TinyGo misses A7 | Low | Medium | Benchmark a 50-point fit in the D1 spike |
| CPU or RAM too small for the core plus several clients (handset, eFinder, apps) | Low | High | D1 spike benchmark: double-precision alt/az transforms per second, a filter pass over ~13,000 objects, free RAM with WiFi and 4 clients, second-core use. Bad numbers trigger the plain-C fallback |
| SkySafari applies its own local offset near the align target on top of Trunnion's sync, correcting twice | Medium | Medium | Bench check before Phase 1.5 alignment work |
| A power bank cannot feed an eFinder (≈ 1 A) on top of the core | Medium | Medium | Read the bank's advertised current on the USB-C CC lines and warn (F19); hold-up keeps the core running through dips; recommend a 12 V battery via the 3 A buck (ADR 0003) |
| Eyepiece display too bright for dark-adapted eyes | Medium | Medium | D5 prototypes before committing |

**Out of scope for Phase 1:** on-device alignment, object catalogs, handsets and their displays and
buttons, plate solving, motor control (GoTo deferred, D11), equatorial mounts, Bluetooth (deferred
until people ask for it).

### Acceptance tests for Phase 1

- [ ] N1 count-integrity test passes on both axes
- [ ] SkySafari connects as Basic Encoder System over AP and holds a session for 6 h (N10)
- [ ] Side-by-side field test against SkySafari's own alignment: targets land in a 1° field after a
      two-star alignment, same as a known-good gateway
- [ ] 50 phone WiFi reconnects with no reboot and no count loss (N10)
- [ ] Boot to ready and query latency meet their required values (N5, N4)
- [ ] Power draw and runtime meet N6
- [ ] From a 12 V supply, every accessory port holds ≥ 4.75 V with 2 A total accessory load (N7)
- [ ] A 3,000 mAh power bank stays on for the full N6 runtime with the keep-alive running (F15)
- [ ] BBox and the debug console work over USB CDC (F10)
- [ ] Settings survive 20 power cycles and a USB flash of a larger firmware image (F8)
- [ ] Switching between two telescope profiles changes the axis config, drops connected clients, and
      persists across a power cycle (F16)
- [ ] Firmware flashes over USB from a laptop without opening the enclosure (F17)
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
