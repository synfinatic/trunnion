# Trunnion — Product Requirements Document

Dec 3, 2026 · @Aaron · Status: Draft v0.1

## Overview and goals

Trunnion is an open-source digital setting circles (DSC) system built on the Raspberry Pi Pico 2 W. Phase 1 is a Nexus-II-class WiFi encoder gateway: it reads two quadrature encoders and serves counts to SkySafari and similar apps. Later phases add an eyepiece push-to display and plate-solver integration on the same core.

**Problem.** Commercial DSC gateways cost far more than the parts inside them. Phones at the eyepiece hurt dark adaptation. Previous DIY builds (Arduino, ESP8266) worked but were imperfect.

**Primary goals, in priority order:**

1. **Accuracy** — zero lost encoder counts at any slew speed; pointing error limited by the mount and alignment, never by the electronics.
2. **Performance** — encoder-to-app latency below what a human can perceive at the eyepiece.
3. **Ease of use** — power on, join WiFi, connect SkySafari; no laptop, no per-session configuration.
4. **Low cost** — Phase 1 BOM well under the price of a commercial gateway.

**Non-goals.** No IMUs: the 10K encoders already give zero-lag, drift-free position. No motor control, no GoTo drive, no equatorial-specific features in Phase 1.

## Users and use cases

The reference user is a visual observer with a push-to Dobsonian already fitted with encoders. The reference scope is a StarMaster 12.5" ELT with two 10K encoders, observed mostly from moderate-to-high light pollution, often near the zenith.

| # | Use case | Phase |
| --- | --- | --- |
| U1 | Connect SkySafari (iOS/Android) over WiFi as a "Basic Encoder System" and push to targets using the app's own alignment | 1 |
| U2 | Reuse the same box with any app that speaks BBox/Tangent over TCP | 1 |
| U3 | Pick a target in SkySafari, put the phone away, and follow arrows and offsets on a small display at the eyepiece | 2 |
| U4 | Correct pointing with a plate-solving camera (eFinder or PiFinder-class) so near-zenith and faint targets land in a high-power field | 3 |
| U5 | Update firmware and settings from a phone browser, with no laptop or USB cable at the field | 1 |

Near-zenith use matters: alt-az DSC alignment is weakest there, and it is where this user observes most. That makes U4 more valuable than it would be for a typical user.

## Phased roadmap

Trunnion ships in four steps on one board. Phase 1.5 is new: it moves the alignment model onto the device, which Phase 2's display cannot work without.

&#91;embedded content: Trunnion roadmap · 4 phases, 3 gates\]

Only Phase 2 adds hardware, and it plugs into the accessory port that Phase 1 already provides.

## Phase 1 functional requirements

Phase 1 ships when SkySafari pushes to targets through Trunnion as well as through a commercial BBox gateway. Priority: **P0** = required to ship Phase 1, **P1** = Phase 1 if cheap, **P2** = designed for, built later.

| ID | Requirement | Priority |
| --- | --- | --- |
| F1 | Decode two quadrature encoders (A/B, x4) in PIO hardware, never in interrupts or polling loops | P0 |
| F2 | Counts per revolution configurable per axis, default 40,000; axis direction reversible per axis | P0 |
| F3 | BBox/Tangent protocol over TCP: `Q` returns `+AAAAA\t+BBBBB\r`; `R` sets resolution; tolerate SkySafari's burst of `Q` wake-up commands on connect | P0 |
| F4 | TCP listener on a configurable port, default 4030; support at least 2 simultaneous clients | P0 |
| F5 | WiFi access-point mode by default with a fixed SSID suffix from the board ID and a fixed IP (e.g. 10.0.0.1) | P0 |
| F6 | Optional station mode to join a home or star-party network, falling back to AP if it fails within 15 s | P1 |
| F7 | Web page (phone browser) for status, live counts, encoder settings, WiFi settings, and OTA firmware update | P1 |
| F8 | Settings persist in flash across power cycles | P0 |
| F9 | Status LED shows power, WiFi up, and client connected; dimmable or off for dark sites | P0 |
| F10 | USB CDC serial exposes the same BBox protocol and a debug console | P1 |
| F11 | ASCOM Alpaca Telescope device (HTTP/JSON + UDP discovery): report RA/Dec and Alt/Az, take `SlewToCoordinatesAsync` as the push-to target (completes instantly, never slews), `SyncToCoordinates` for alignment, site and UTC time from the client. Minimal LX200 subset only where a plate solver or legacy app needs it | P2 — needed by Phase 2 |
| F12 | Accessory port (UART + 5 V + GND) reserved for the eyepiece display or a plate solver | P0 hardware, P2 firmware |

F3's wire format and the wake-up burst come from published BBox/Tangent descriptions and SkySafari support posts, listed in Sources. Whether port 4030 works for Basic Encoder mode is unverified: one community thread reports needing a different port. F4 makes the port configurable so this is a test result, not a blocker.

## Non-functional requirements

Every target below is measurable on the bench. Values marked *estimate* are engineering guesses to be replaced by measurements.

| ID | Attribute | Target | How measured |
| --- | --- | --- | --- |
| N1 | Count integrity | 0 lost counts over 1,000 full rotations per axis, including a fast hand slew | Drive encoder with a stepper or signal generator; compare count to commanded steps |
| N2 | Max edge rate | ≥ 1 MHz per channel (orders of magnitude above any hand slew) | Signal generator sweep |
| N3 | Resolution | 40,000 counts/rev = 32.4 arcsec per count; 10,000 counts/rev would be 2.16 arcmin | Calculated from F2 |
| N4 | Query latency | `Q` response < 5 ms at the device; < 50 ms round trip on the AP link (*estimate*) | Timestamp on device; TCP ping script |
| N5 | Boot to ready | < 5 s from power to AP visible and port open | Stopwatch / log |
| N6 | Power | < 150 mA at 5 V including two encoders (*estimate*); > 24 h on a 10,000 mAh USB bank | USB power meter |
| N7 | Supply range | Run from USB 5 V or a 12 V scope battery via on-board buck | Bench supply sweep |
| N8 | Temperature | Function from −10 °C to +40 °C with dew present | Freezer and field test |
| N9 | Phase 1 BOM | < $30 for board, connectors, PCB share and enclosure (*estimate*); Pico 2 W lists at $7 | BOM spreadsheet |
| N10 | Reliability | Survive WiFi client drop and reconnect with no count loss or reboot | Toggle phone WiFi 50 times |

**Accuracy note.** Encoder resolution is not the accuracy bottleneck. Real DSC pointing error comes from mount non-perpendicularity, level, encoder coupling slop, and the alignment model. That error is typically far larger than 32 arcsec (*inference, not measured on this scope*). Phase 1 owns count integrity; pointing accuracy is owned by whoever runs the alignment model — SkySafari in Phase 1, Trunnion in Phase 2.

## Hardware architecture

Phase 1 is a Pico 2 W on a small carrier PCB with encoder connectors, input protection, a power stage and an accessory port. The Pico 2 W is socketed or castellated, not redesigned around a bare RP2350, so the RF section stays pre-certified.

| Block | Choice | Rationale |
| --- | --- | --- |
| MCU + radio | Raspberry Pi Pico 2 W: RP2350, CYW43439 (2.4 GHz 802.11n, Bluetooth 5.2), 4 MB flash, $7 list | 12 PIO state machines for counting; hardware FPU helps Phase 2 trig; $1 more than a Pico W |
| Encoder inputs | 2× A/B quadrature (index unused), 5 V encoder supply | Matches typical DSC encoders; confirm part numbers on the scope |
| Input protection | Series resistor (≈ 1 kΩ) + small RC per line, Schmitt input enabled | ESD and cable noise on 1–2 m runs; RC corner well above max edge rate |
| 5 V on GPIO | Rely on RP2350's 5 V tolerance only with IOVDD powered; series resistors cover power-sequencing faults | Raspberry Pi rates RP2350 GPIO 5 V-tolerant as of the A4 stepping, only while the chip is powered |
| Encoder connectors | Match the existing StarMaster harness (modular jack, pinout TBD) | No re-cabling the scope; measure before layout |
| Power | USB-C 5 V in, plus 7–16 V barrel via buck; reverse-polarity protection; Pico VSYS accepts 1.8–5.5 V | Power bank or scope battery |
| Accessory port | 4-pin: 5 V, GND, UART TX, UART RX (optional 2 GPIO) on a latching connector | Phase 2 eyepiece display and Phase 3 solver without a new board |
| Indicator | One red LED with PWM dimming, plus off | Dark adaptation |
| Enclosure | 3D-printed ABS, mounts to the rocker box | Owner prints ABS reliably |

**RP2350 errata.** The launch A2 stepping has erratum E9 (GPIO input leakage). The A4 stepping fixes it. Encoder outputs are actively driven, so E9 is low risk here, but avoid relying on internal pull-downs and check the stepping on purchased boards.

## Firmware architecture and extension hooks

Counting lives entirely in PIO, and every protocol reads the same snapshot, so later phases add consumers without touching the counting path.

&#91;embedded content: Trunnion firmware architecture · Phase 1 core and later consumers\]

- **Core split.** PIO counts without the CPU, so a single core running WiFi, the TCP/IP stack and the protocol servers cannot lose counts. Moving the alignment engine to the second core is optional and depends on TinyGo's multicore support (unverified).
- **Protocol plug-ins.** Each server implements one interface (parse bytes, read snapshot, reply). BBox ships in Phase 1; Alpaca (Phase 1.5) and the accessory link are added the same way. Alpaca has no raw-encoder mode, so BBox stays for SkySafari-side alignment.
- **Hooks built in Phase 1:** accessory UART driver and connector, a versioned settings schema with room for site, time and alignment data, and an event bus that a display module can subscribe to.
- **Testability.** The position service and protocol parsers are plain Go packages, so they run under go test on a desktop with no hardware.

## Open decisions and challenged assumptions

The most important finding: an eyepiece push-to display forces Trunnion to own the alignment model. In BBox mode SkySafari only polls raw counts and never tells the device what the target is — users have asked SkySafari for a BBox GoTo command and it does not exist. So Phase 2 is not "a gateway plus a screen"; it is a Nexus DSC Pro-class computer without a main display.

### Challenged assumptions

- **"40K after quadrature."** DSC vendors usually quote "10,000-step" encoders as counts *after* x4 decoding (2,500 lines). If so, the scope gives 10,000 counts/rev, not 40,000 (*inference — not verified for this scope*). Check: rotate the azimuth one full turn and read the count. It changes N3 from 32 arcsec to 2.2 arcmin, still adequate for DSC use.
- **"Gateway first validates the core."** True for counting, WiFi and protocol. It does not validate the hard part of Phase 2: alignment math, time and location, and target handling. Plan an Alpaca + alignment firmware milestone (Phase 1.5) on the same hardware before building any display.
- **"SkySafari picks the target, the OLED shows the way."** This works only if SkySafari connects as a GoTo-capable mount (ASCOM Alpaca in SkySafari 7+) and sends a GoTo. In that mode SkySafari stops doing its own alignment, so both must agree on one model — Trunnion's.

### Decisions

| # | Decision | Options | Recommendation | Decide by |
| --- | --- | --- | --- | --- |
| D1 | Firmware stack | Pico SDK in plain C; TinyGo; Rust/embassy; MicroPython | TinyGo (decided: owner prefers Go). One-weekend spike first: PIO quadrature counting, AP mode, TCP BBox server, 50 phone reconnects with no hang or lost count; also check flash settings and OTA. Spike fails → Pico SDK in plain C, no revisiting | Before Phase 1 coding |
| D2 | Encoder count per rev | 10,000 vs 40,000 | Measure on the scope (see above) | Before Phase 1 bench test |
| D3 | Physical inputs | None (app only); 2 buttons on eyepiece module; joystick | 2 buttons on the eyepiece module only (Sync/Accept, Mode/Next); none on the main box | Phase 2 start |
| D4 | Eyepiece display link | Wired UART on accessory port; WiFi/BLE remote; I2C over long cable | Wired UART to a module with its own small MCU; I2C over 1–2 m is fragile (*inference*) and a wireless module needs its own battery | Phase 2 start |
| D5 | Display type | SSD1306 mono OLED + red filter; colour OLED driven red-only; red LED segments | Prototype two; dark adaptation decides, measured at the eyepiece | Phase 2 prototype |
| D6 | Time and site source | From SkySafari over LX200; GPS module; manual entry in web UI | SkySafari first, web UI fallback; GPS only if SkySafari proves unreliable | Phase 1.5 |
| D7 | Plate-solver interface | LX200 sync (`:CM#`) over accessory UART or TCP; custom protocol | Alpaca SyncToCoordinates where the solver supports it; a minimal LX200 sync otherwise, because PiFinder and eFinder-style devices speak LX200 today (*inference — each solver's protocol must be checked*) | Phase 3 start |

The bias here is to decide D1 and D2 this week and defer D3–D7 until Phase 1 hardware works. None of D3–D7 changes the Phase 1 board, because the accessory port (F12) already covers them.

## Risks, scope and acceptance

The biggest risk is scope creep from Phase 2 into Phase 1; the accessory port exists so Phase 1 can ship without solving it.

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| SkySafari Basic Encoder misbehaves on port 4030 | Medium | Low | Configurable port (F4); test 4030 and an alternate |
| Phone drops the Trunnion AP because it has no internet | Medium | Medium | Document the phone setting; station mode (F6) as alternative |
| Encoder noise on long cables gives phantom counts | Low | High | RC + Schmitt inputs; N1 test with the real harness |
| A2-stepping boards and E9 leakage | Low | Low | Driven inputs; no internal pull-downs; prefer A4 boards |
| Alignment math in Phase 1.5 is harder than expected | Medium | High | Port a known two-star alt-az method; test against SkySafari on the same counts |
| Eyepiece display too bright for dark-adapted eyes | Medium | Medium | D5 prototypes before committing |

**Out of scope for Phase 1:** on-device alignment, object catalogs, displays, buttons, plate solving, motor control, equatorial mounts, Bluetooth.

### Acceptance tests for Phase 1

- [ ] N1 count-integrity test passes on both axes
- [ ] SkySafari connects as Basic Encoder System over AP and holds a session for 3 h
- [ ] Side-by-side field test against SkySafari's own alignment: targets land in a 1° field after a two-star alignment, same as a known-good gateway
- [ ] 50 phone WiFi reconnects with no reboot and no count loss (N10)
- [ ] Power draw and runtime meet N6
- [ ] Settings survive 20 power cycles (F8)
- [ ] OTA update from a phone browser succeeds and rolls back on a bad image (F7)

### Sources

- [Raspberry Pi Pico 2 W launch post](https://www.raspberrypi.com/news/raspberry-pi-pico-2-w/)
- [RP2350 A4 stepping announcement](https://www.raspberrypi.com/news/rp2350-a4/)
- [CNX Software: RP2350 A4 — E9 fix and 5 V-tolerant GPIO](https://www.cnx-software.com/2025/07/29/raspberry-pi-rp2350-a4-stepping-fixes-e9-gpio-erratum-9-glitching-bugs-introduces-2mb-flash-variants/?amp=1)
- [Project Pluto: Tangent/BBox protocol (Q and R commands)](https://projectpluto.com/encoders.htm)
- [SkySafari support: Q wake-up burst for BBox devices](https://support.simulationcurriculum.com/hc/en-us/community/posts/115007166668/comments/115002983047)
- [SkySafari support: Basic Encoder over a non-default port](https://support.simulationcurriculum.com/hc/en-us/community/posts/1500000755322/comments/11294315372823)
- [SkySafari support: request for a BBox GoTo command](https://support.simulationcurriculum.com/hc/en-us/community/posts/115008035227/comments/115005317047)
- [Nexus-II user manual 1.2 (protocols supported)](https://www.astrodevices.com/resources/Nexus-II_User_Manual_1.2.pdf)
