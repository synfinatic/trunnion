# 0001. Firmware stack: TinyGo

- Status: accepted
- Date: 2026-12-04
- Requirements: D1

## Context

The owner prefers Go. Options were Pico SDK in C, TinyGo, Rust/embassy and
MicroPython. TinyGo supports the Pico 2 W (`pico2-w` target) and the CYW43439
radio through `github.com/soypat/cyw43439`. Its multicore support, flash
settings and OTA story are unproven for this project.

## Decision

Use TinyGo, pinned in `.tinygo-version` (0.45.0, requires Go 1.26–1.27).
Before Phase 1 coding, a one-weekend spike must show: PIO quadrature counting,
AP mode, a TCP BBox server, 50 phone reconnects with no hang or lost count,
flash settings and reboot-to-bootloader over USB.

## Consequences

Logic is plain Go and testable on the host. If the spike fails, switch to
the Pico SDK in C (owner, 2026-12-06; MicroPython ruled out: its garbage collector
conflicts with the < 5 ms Q reply and the no-allocation rule). The Pico 2 W
hardware itself is not in question.
