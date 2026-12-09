# CLAUDE.md

Trunnion: open-source digital setting circles firmware for the Raspberry Pi Pico 2 W
(RP2350 + CYW43439), written in Go and built with TinyGo. Phase 1 is a WiFi encoder
gateway: two quadrature encoders → BBox/Tangent protocol over TCP → SkySafari.
A second, small image in C runs on the carrier board's RP2040 USB bridge (`bridge/`,
ADR 0008).

Requirements live in `docs/PRD.md`. Cite IDs (F1–F18, A1–A7, N1–N10, D1–D11) in commits,
tests and comments when work traces to a requirement. Don't restate the PRD here.

## Rule: always use test-driven development

Every change to behavior follows red → green → refactor. No exceptions without the
user's explicit OK for that specific change.

1. **Red.** Write a failing test first that states the behavior. Run it and confirm
   it fails for the expected reason (not a compile error or typo).
2. **Green.** Write the smallest code that makes it pass. Run the tests.
3. **Refactor.** Clean up with all tests green. Run them again.

- One behavior per cycle. Commit tests with the code they drive.
- Bug fix = first a test that reproduces the bug, then the fix.
- Never weaken, skip or delete a test to make it pass. If a test is wrong, say so
  and get agreement before changing it.
- Prefer table-driven tests with `t.Run`. Use the standard `testing` package only.
- Show the failing and passing test output in your reply; don't just claim it.

## Architecture rules that make TDD possible

- **Keep hardware code thin.** All logic (protocol parsing, count math, settings
  encoding, direction/resolution scaling, state machines) goes in plain Go packages
  under `internal/` with **no** `machine`, `device/*` or CYW43 imports. They must
  pass `go test` on macOS with no board attached.
- **Hardware behind interfaces.** Code that touches PIO, flash, WiFi, LED or UART
  goes in small adapters that implement interfaces defined by the consumer. Tests
  use fakes for those interfaces.
- Files that need TinyGo-only packages carry `//go:build tinygo` (or a target tag)
  so `go test ./...` and `go vet ./...` stay green on the host.
- `cmd/trunnion/` only wires things together; it holds no logic worth testing.
- Encoder counting is done in PIO (F1), never in interrupts or polling. Every
  protocol reads the same position snapshot; new protocols are plug-ins that
  don't touch the counting path.
- Hardware-only behavior that can't be unit tested (PIO timing, RF, flash wear)
  gets a bench test procedure noted against its N-requirement instead.

## Commands

```sh
make test      # go test -race ./internal/...  (the TDD loop; run constantly)
make check     # vet + lint + test (same as the pre-commit hook)
make mdlint    # markdownlint-cli2 on all Markdown (also run by make lint)
make fuzz      # run every Fuzz* target for FUZZTIME (default 10s)
make fmt       # gofmt -s -w .
make build     # tinygo build -target=pico2-w -> build/trunnion.uf2
make size      # fail if flash/RAM exceed FLASH_BUDGET / RAM_BUDGET
make allocs    # list heap allocations in our packages
make flash     # flash a board held in BOOTSEL
make monitor   # USB serial console
make hooks     # install git hooks from scripts/hooks (once per clone)
```

Before saying work is done: `make fmt` and `make check` clean; `make build` and
`make size` pass if TinyGo is installed (say so if it isn't). CI
(`.github/workflows/ci.yml`) runs all of these plus a fuzz smoke test.

## Embedded rules

- **No allocation after init.** Buffers, connections and parsers are created once
  at boot and reused. Check with `make allocs`; any allocation in a request path
  (`Q` must answer in < 5 ms, N4) is a bug.
- **No `panic` in firmware paths.** Return errors and recover. Enable the RP2350
  watchdog (`machine/watchdog`) and feed it only from the healthy main loop (N10).
- **Bound everything.** Fixed-size buffers, a maximum number of clients (F4), read
  deadlines on every socket, a length limit on every incoming command. One stuck
  client must never block another.
- **Read shared counts in one safe step.** Values shared between contexts use
  `sync/atomic` or a sequence-counter snapshot. Never read a 64-bit value as two
  separate 32-bit loads.
- **Power-loss-safe flash.** Settings carry a schema version and CRC and are
  written to the next slot of a ring (F8) at a fixed address at the end of flash,
  never directly after the firmware image, so they survive USB flashing.
  Migrations from old versions are plain Go with tests. Firmware is updated over
  USB only; there is no OTA (F17).
- **Flash wear.** The Pico is soldered, so worn flash ends the board (N11). Save
  settings only on an observer change, never from runtime state (position, syncs).
  User files go in the reserved user-file region (F21), never written while a
  pointing client is connected.
- **One place for hardware facts.** Pin assignments, PIO programs and clock setup
  each live in a single file. No pin numbers in logic code.
- **Logging.** Leveled, over USB CDC, compiled out of release builds. Never log from
  the counting path or per-`Q` request.
- **Watch the size.** Budgets are in the `Makefile`; don't raise one without asking.

## Go rules

- Small single-purpose packages; no `util`/`common`. Interfaces are declared by the
  package that uses them and kept small.
- Errors: wrap with `%w` and check with `errors.Is`/`As`. Use sentinel `errors.New`
  values for conditions callers act on, and on hot paths (`fmt.Errorf` is costly
  under TinyGo). Never drop an error silently; `//nolint` needs a reason.
- Every parser of external bytes (BBox, Alpaca, LX200, settings blobs) has a fuzz
  test (`func FuzzXxx`) alongside its unit tests.
- Wire formats get golden-file tests in `testdata/`, including recorded SkySafari
  sessions (e.g. the `Q` wake-up burst, F3).
- Lint config is `.golangci.yml` (golangci-lint v2). Fix findings; don't disable
  linters to get green.

## Go / TinyGo constraints

- Module: `github.com/synfinatic/trunnion`. TinyGo is pinned in `.tinygo-version`
  (0.45.0, supports Go 1.26–1.27). The `go` line in `go.mod` must stay in that
  range; don't bump it to match the host Go. Upgrade TinyGo deliberately: update
  `.tinygo-version`, `go.mod` and the ADR together.
- TinyGo has limited reflection: avoid `encoding/json` struct tags,
  `fmt`-heavy code and large dependencies in firmware paths. Check that a package
  compiles under TinyGo before relying on it.
- No new third-party dependencies without asking. Expected ones: `tinygo.org/x/drivers`,
  `github.com/soypat/cyw43439`, `github.com/soypat/seqs`.

## Bridge firmware (`bridge/`, C)

The RP2040 on the carrier board is the USB host for ports B and C (ADR 0008). Its
firmware is the only C in the project.

- C on the Pico SDK (BSD-3-Clause) and TinyUSB (MIT); no other dependencies without
  asking. The main firmware stays TinyGo (ADR 0001).
- Keep it thin: USB host to framed byte streams on the link, attach events and status.
  Device matching and every protocol stay in Go on the RP2350.
- The link framing is plain C with no SDK includes, tested on the host with a standard
  C compiler, red → green → refactor like the Go code. It has a fuzz target too. The Go
  side of the link gets Go tests and a fuzz test against fakes.
- Embedded rules apply: no allocation after init, bounded buffers, a watchdog, no
  logging from the data path. Pin numbers live in one header file.
- The bridge image ships inside Trunnion's UF2; the RP2350 flashes it over SWD (F17).

## Licensing

Two licenses, split by directory:

- **Everything outside `hardware/`** (firmware, tools, docs) is GPL-3.0-or-later
  (`LICENSE.md`).
- **`hardware/`** (KiCad schematics and PCBs, enclosure CAD, BOMs) is
  CERN-OHL-S-2.0 (`hardware/LICENSE.md`). Don't put firmware code there or
  hardware design files elsewhere. KiCad symbols, footprints and 3D models pulled
  into the design must allow use in CERN-OHL-S work (KiCad's own libraries do:
  CC-BY-SA 4.0 with a design exception); check anything else and ask if unsure.
  Hardware source files that hold text comments (e.g. the schematic title block,
  OpenSCAD/CadQuery scripts) carry `SPDX-License-Identifier: CERN-OHL-S-2.0` and
  the source location `https://github.com/synfinatic/trunnion`; the PCB silkscreen
  and enclosure show the source location (CERN-OHL-S section 4).

For the firmware, only import code whose license is compatible with GPLv3, and
that includes indirect dependencies and vendored or copied code.

- **OK:** MIT, BSD-2/3-Clause, ISC, Apache-2.0, zlib, MPL-2.0, Unlicense/CC0,
  LGPL-2.1-or-later, LGPL-3.0, GPL-2.0-or-later, GPL-3.0.
- **Not OK:** GPL-2.0-only, LGPL-2.1-only, CDDL, EPL-1.0, SSPL, BUSL, "non-commercial"
  or custom licenses, and code with no license at all.
- **Unsure?** Stop and ask; don't guess.
- Before proposing a dependency, check the license of the module and of everything
  it pulls in (`go mod graph`, then each module's LICENSE file), and state the
  licenses in your proposal.
- Binary blobs carry their own terms. `soypat/cyw43439` is MIT, but the CYW43439
  WiFi firmware files it embeds (`firmware/*.bin`) are under Infineon's Permissive
  Binary License 1.0: binary redistribution allowed, unmodified, with its notice
  and disclaimer reproduced in our docs; no reverse engineering. It is not
  GPL-compatible on its own; shipping it inside our image relies on the GPLv3
  section 7 permission in `LICENSE-EXCEPTION.md`, and binary releases must ship
  `NOTICE.md`. Any other blob needs the same check, and a new exception from the
  owner, before use. Keep `LICENSE.md` verbatim: never edit the GPL text.
- **License tag on every firmware source file.** Line 1 of each `.go` file is
  `// SPDX-License-Identifier: GPL-3.0-or-later` followed by a blank line (so it
  is not read as the package doc). Scripts, `Makefile` and YAML put
  `# SPDX-License-Identifier: GPL-3.0-or-later` on line 1 (line 2 after a `#!`).
  The `goheader` linter enforces it for Go. C and header files in `bridge/` put
  `// SPDX-License-Identifier: GPL-3.0-or-later` on line 1. Code copied from elsewhere
  keeps its original tag and copyright too.
- Don't paste code from Stack Overflow (CC BY-SA), forums or datasheets' example
  code without confirming its license and keeping its attribution.

## Process

- **Commits:** Conventional Commits, with PRD IDs where relevant, e.g.
  `feat(bbox): answer Q with both axis counts [F3]`. The `commit-msg` hook enforces
  the format.
- **Decisions:** record each significant decision (D1–D7 and anything like them) as
  an ADR in `docs/adr/` from `0000-template.md`.
- **Markdown:** keep every line of a `.md` file at 100 characters or fewer (tables
  excepted, since a row can't wrap); wrap prose by hand. `make mdlint` and CI enforce
  this and the other markdownlint rules (`.markdownlint-cli2.yaml`). Fix findings;
  don't disable rules to get green.
- **File paths in replies:** whenever you mention a file in the workspace to the user, give its
  full absolute path (e.g. `/Users/.../trunnion/docs/PRD.md`), not a path relative to the repo
  or the working directory.
- **Bench tests:** N-requirements that need hardware (N1, N4, N10) get repeatable
  scripts or host-side Go tools under `tools/`, not manual procedures.

## Scope

Phase 1 only unless told otherwise. Out of scope: on-device alignment, catalogs,
displays, buttons, plate solving, motor control, equatorial mounts, Bluetooth.
Leave hooks (settings schema version, accessory UART, settings-change notice) but don't build
Phase 2+ features.
