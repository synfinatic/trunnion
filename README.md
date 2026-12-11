# Trunnion

## Purpose

A simple and cost effective digital setting circles WiFi adapter for SkySafari/etc.

## Building

Firmware is written in Go and built with [TinyGo](https://tinygo.org) for the
Pico 2 W (RP2350 + CYW43439).

```sh
brew tap tinygo-org/tools && brew install tinygo   # macOS; version in .tinygo-version
make hooks     # once per clone: pre-commit and commit-msg hooks
make build     # -> build/trunnion.uf2
make flash     # hold BOOTSEL while plugging in the board
make monitor   # USB serial console
make test      # host-side unit tests, no hardware needed
make check     # vet + lint + test
make help      # everything else
```

See [docs/PRD.md](docs/PRD.md) for requirements and [docs/manual.md](docs/manual.md) for the user
manual.

## Layout

- `cmd/trunnion/` — firmware entry point (TinyGo only)
- `internal/` — hardware-independent packages, testable with `go test`
- `scripts/` — build helpers and git hooks
- `docs/adr/` — architecture decision records
- `hardware/` — carrier PCB and enclosure (KiCad, CAD); separately licensed

## License

Trunnion uses a different license for each component:

| Component | Files | License |
| --- | --- | --- |
| Firmware and software | everything outside `hardware/` | GPL-3.0-or-later ([LICENSE.md](LICENSE.md)) |
| Hardware designs | `hardware/` | CERN-OHL-S-2.0 ([hardware/LICENSE.md](hardware/LICENSE.md)) |

Copyright (C) 2026 Aaron Turner

**Firmware.** Trunnion firmware is free software: you can redistribute it and/or
modify it under the terms of the GNU General Public License as published by the
Free Software Foundation, either version 3 of the License, or (at your option)
any later version. As an additional permission under GPLv3 section 7, firmware
builds may include the CYW43439 radio firmware under its own license; see
[LICENSE-EXCEPTION.md](LICENSE-EXCEPTION.md). Third-party notices that binary
releases must carry are in [NOTICE.md](NOTICE.md).

**Hardware.** The hardware designs are licensed under the CERN Open Hardware
Licence Version 2 - Strongly Reciprocal. If you make products from them, keep
the source location (<https://github.com/synfinatic/trunnion>) visible on the case
where practicable; see [hardware/README.md](hardware/README.md).
