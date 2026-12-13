# Proposal: make the Pi Zero 2 W required and the RP2350 an I/O coprocessor

- Status: under discussion (party-mode session, 2026-12-13). Nothing here is decided unless it
  says "Aaron ruled".
- Bench measurements: issue #34
- Touches: ADR 0011, ADR 0001, ADR 0004, ADR 0013, F4–F8, F13, F17, F21, N5, N6, N9, N11, D1,
  D9, D15

## The idea

Today the Pico 2 W is the core and runs WiFi, TCP and the web page in TinyGo. A Pi Zero 2 W in
the bay (ADR 0011) is optional, only does the eFinder, and has its radio turned off.

The proposal:

- **Pi Zero 2 W required, and it becomes the core.** Linux, full Go. It runs WiFi, TCP, the web
  UI, BBox/LX200/Alpaca, alignment, catalogs, time and site, the alert table and the accessory
  router.
- **A bare RP2350 on the carrier** (not a Pico module) becomes an I/O coprocessor: PIO encoder
  counting, UARTs to the accessory ports, power sequencing, INA226, keep-alive pulses. Small
  TinyGo firmware that rarely changes.
- One radio in the box.

## Rulings and positions so far

- **Aaron ruled:** a bare RP2350 rather than a Pico 2 module. Module area is a real cost. The
  crystal and flash follow standard reference layouts. The power circuit is the real
  board-spin risk.
- **Aaron ruled:** a fitted Pi must survive having its power cut whether or not it's required.
  So pull-the-cable safety isn't a cost of this plan. It's a problem we have to solve anyway.
- **Aaron ruled:** ADR 0011 must change. We ship a Pi image either way, even if we only
  open-source it. Aaron has Linux image experience, so it's a low risk.
- **Aaron:** counting before the Pi boots is worth nothing to the user. The boot-time cost is
  real.
- **Aaron agreed:** more power and more cost per unit (COGS). One-time development cost and
  per-unit cost are different buckets (Grumbal). The Pi has to pay for itself in features.
- **Aaron:** plate solving is what makes Trunnion interesting, more than encoder-only. The
  roadmap stays incremental.
- **Aaron leaning (not decided):** OTA updates. They looked too risky in TinyGo and look
  straightforward on the Pi.

## What gets easier, or testable for the first time

- **The whole core runs on a laptop.** The same binary builds for `darwin` and `linux/arm64`.
  With a fake RP2350 on a pty or TCP socket, the full Trunnion runs on a Mac with SkySafari,
  the web UI and a simulated handset.
- **Race detector and coverage-guided fuzzing** on the real target architecture. TinyGo has no
  race detector, and the router and alert table are concurrent.
- **Protocol servers on standard `net` and `net/http`.** Alpaca can be checked with ASCOM's
  conformance checker (ConformU) against the laptop build in CI.
- **Accessory router, alert table, session handling:** plain goroutines and channels under
  `go test`, with no fight over allocations.
- **Coordinate math** (F14, the A-series alignment requirements): the same compiler and float
  behaviour on host and device, so a golden test that passes on the Mac passes on the box.
- **WiFi itself:** hostapd, dnsmasq and wpa_supplicant replace our own stack on
  cyw43439/seqs. Biggest N10 win.
- **Field debugging:** ssh, logs, pprof, delve. The ADR 0013 byte trace becomes a downloadable
  file instead of a mode that competes with BBox for USB CDC.
- **Reboots no longer cost an alignment.** The RP2350 counts through anything the Pi does. If
  the daemon crashes, systemd restarts it and it reloads the alignment from tmpfs. If the Pi
  hangs and the RP2350 power-cycles it, the alignment comes back from a RAM slot on the
  RP2350. Only a full power loss drops it.
- **The RP2350 firmware gets small:** PIO, DMA UART rings, power sequencing, INA226 and
  keep-alive.
- **Catalogs and user files never touch the RP2350.** They live on a Pi data partition and
  upload through the web page with no USB. This deletes D15 (littlefs on Pico flash), the F21
  flash region and the file-write half of N11. It also makes an RP2354 (2 MB in-package flash)
  workable.
- **OTA becomes a known pattern:** A/B root partitions, signed images and rollback on a failed
  boot.

## Features that moving the network and web to the Pi unlocks

- **Push-to in the browser.** Search the catalog, tap a target, follow live arrows over a
  WebSocket. A phone with no SkySafari is a complete DSC.
- **eFinder in the same page:** live camera view for focusing, last solve on a chart, offset
  and sync status.
- **Plate solves check the encoders.** Comparing each solve to the encoder position catches a
  wrong counts-per-rev, a slipping axis or dropped counts, with no user calibration.
- **Time from the browser** on page load (F13) without SkySafari. Location needs HTTPS, so it
  isn't available over plain HTTP.
- **Setup without a manual:** captive portal on first join, a QR code on the label, station
  mode (F6, D9) through wpa_supplicant with fallback to AP.
- **Observing log:** targets solved or pushed to, with times, exportable.
- **Support bundle:** logs, settings, alert history and accessory trace in one download.
- **More clients and protocols:** beyond F4's two clients, and INDI if asked for.
- **Settings backup and restore** as a file; profiles (F16) shared between observers.
- **Accessory version alert:** the image bundles the current handset and hub firmware, and
  HELLO reports versions, so the web page flags a mismatch. (Grumbal: this holds without the
  Pi too. Do it in Phase 1 either way.)
- **OTA for the Pi and RP2350.** In AP mode the phone uploads the release through the web page;
  in home-network mode the box fetches it. Both paths check the same signature. Never installs
  while a client is connected.

John's ranking: browser push-to plus solves that check the encoders are the product. The
reliability list comes next. The rest is a nice extra.

## Costs

- **Boot time (N5).** About 1–2 s on the Pico. Stock Pi OS takes about 30 s to bring up an AP.
  A trimmed image is guessed at 8–12 s, which meets the 15 s requirement but misses the 5 s
  target. **Not measured.**
- **Power (N6).** A Zero 2 W running an AP may use most of today's 200 mA core budget by
  itself. Proposed replacement: "a full night on a stated battery". Rough guesses: about
  300 mA at 5 V core idle and about 700 mA while plate-solving, which works out to about a
  5,000 mAh bank (encoders only) and 10,000 mAh (eFinder) for 6 h. **Not measured.**
- **COGS (N9).** About $15–20 more per encoder-only build (Pi plus SD card) than a Pico 2 W.
- **An OS image to build and maintain:** kernel updates, security fixes, image build in CI.
  Aaron says this is owed either way.

## Pull-the-cable safety (needed either way)

- Read-only root filesystem. Logs, solve images and temp files in RAM.
- One small data partition for catalogs and user files. Writes go to a temp file, then fsync,
  then rename, so a cut mid-write leaves the old file.
- Low battery is a planned shutdown: the INA226 path raises SHUTDOWN, signals the Pi's GPIO3
  and waits for "Pi running" to drop. Only a pulled cable is unplanned.
- The RP2350 watches a heartbeat from the Pi and power-cycles it through the bay's TPS2553 if
  the Pi hangs.

## Board changes this implies (one spin, so decide before layout)

- Bare RP2350 (or RP2354) copied from Raspberry Pi's minimal design. Copy the core-regulator
  inductor's part number **and its orientation**.
- Place the MCU, flash and crystal in the clearance under the face-down Pi.
- SWD, UART and core-rail test pads at the board edge, outside the Pi's shadow.
- **Route SWDIO, SWCLK and RUN from the RP2350 to free Pi header GPIOs**, so the Pi can flash or
  recover the RP2350 over SWD (OpenOCD).
- Turn the Pi's radio back on. Remove the `disable-wifi` rule from ADR 0011.

## Open questions

- **Bench afternoon:** boot-to-AP time on a trimmed image, draw with the AP idle, and draw
  while plate-solving. Do this before writing the ADR.
- **Where settings live:** the RP2350 flash ring (Boundary: a dead SD card must not cost the
  telescope's calibration) or the Pi data partition (Winston: one storage path, real Go).
- **Updating RP2350 firmware:** SWD from the Pi (recommended, recovers a bricked RP2350), or
  the RP2350 bootrom's A/B partitions over UART, or both.
- **Pi A/B updates:** does the Zero 2 W's firmware support the try-once boot? If not, would
  gokrazy or another A/B scheme work, and can it run an AP?
- **Accessory firmware updates over serial:** the RP2040 bootrom boots only over USB, so this
  needs a custom serial bootloader. Deferred.
- **F17 (USB-only, no OTA):** rewrite or keep. Aaron is leaning toward OTA.
- **PRD framing:** Phase 1 changes from "encoder gateway" to "eFinder platform whose first
  release only does encoders". The out-of-scope list currently puts plate solving there.
