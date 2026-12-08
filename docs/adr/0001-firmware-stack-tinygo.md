# 0001. Firmware stack: TinyGo

- Status: accepted
- Date: 2026-12-04 (spike gates refined 2026-12-07)
- Requirements: D1, F1, F3, F4, F5, F8, F10, F16, F17, A7, N1, N4, N5, N10

## Context

The owner prefers Go. Options were Pico SDK in C, TinyGo, Rust/embassy and
MicroPython. TinyGo supports the Pico 2 W (`pico2-w` target) and the CYW43439
radio through `github.com/soypat/cyw43439`, with `github.com/soypat/seqs` as the
TCP/IP stack.

Both TinyGo and C can build this product. TinyGo makes the logic layer cheaper:
protocol parsers, the alignment model, settings and their tests, fuzzing and
bounds checks. C has the better-trodden platform layer: `pico_cyw43_arch` with
lwIP, vendor examples, and hardware floating point. Since no firmware exists yet,
switching costs little now and more with every epic. The spike therefore targets
the places where TinyGo is least proven, in this order of risk.

Checked on 2026-12-07 against TinyGo 0.45.0 and `cyw43439` v0.2.0:

- **WiFi access point.** `Device.StartAP` exists (`wifi.go`), but no upstream
  example uses it and the README does not mention AP mode or the Pico 2 W. `seqs`
  has a DHCP server (`stacks/dhcp_server.go`). Nobody upstream is known to run
  this combination for hours with phones joining and leaving.
- **Floating point.** `targets/cortex-m33.json` builds with `+soft-float` and
  `-fpregs`: TinyGo does not use the RP2350 FPU, not even for `float32`. The C
  SDK uses it. A7 (50-point fit < 100 ms) should still pass; Phase 2's catalog
  filter is the exposed workload.
- **Second core.** TinyGo has a `cores` scheduler (`runtime_rp2_cores.go`), but
  `rp2350.json` defaults to the cooperative `tasks` scheduler. Untested here.
- **Peripherals.** The UART has no DMA (ADR 0008). Expect a few such gaps, each
  closed with a small TinyGo-only adapter.
- **Not in question:** PIO, flash, USB CDC, reboot to bootloader and the
  watchdog are all present in TinyGo 0.45.0.

lwIP linked into TinyGo through cgo was considered and rejected. It replaces only
the TCP/IP layer, not the Go radio driver where AP-mode risk sits, and its port
layer would be new glue that no one else runs.

## Decision

Use TinyGo, pinned in `.tinygo-version` (0.45.0, requires Go 1.26–1.27). The E01
walking skeleton is the spike. It passes only if every gate below passes on a
bare Pico 2 W, run by scripts under `tools/` (INV-1). Gates 1–3 are the reason
for the spike; run them first.

1. **AP and DHCP (F5, N5).** `StartAP` plus the `seqs` DHCP server. An iPhone
   and an Android phone each join, get an address and open the BBox port. Boot
   to ready < 15 s.
2. **Reconnect and soak (N10, INV-6).** 50 phone WiFi toggles with no hang,
   reboot or lost count. Also 20 drops with no TCP close (phone walks out of
   range); the slot is reclaimed and the phone reconnects at once. Then a soak of
   at least 6 h, BBox polled the way SkySafari polls, with no reboot, no stall
   and no growth in heap use.
3. **Latency under load (N4, F4).** With 4 clients connected: `Q` answered in
   < 5 ms at the device, round trip < 50 ms on the AP link. Record the radio
   power-save mode used, since it changes the round trip.
4. **No allocation on the request path (INV-4).** `make allocs` and a heap
   counter across the soak show that `seqs` and our servers do not allocate per
   `Q` or per reconnect.
5. **Coexistence (F1, N1, INV-2).** PIO counters and the CYW43 driver (PIO0 plus
   DMA) loaded together. Zero lost counts at 1 MHz edges while gate 3's load runs.
6. **Flash with the radio up (F8, F16).** Save settings 100 times while 2
   clients are connected. No crash, no radio fault, and a valid slot after a power
   cut during a write.
7. **USB alongside WiFi (F10, F17).** BBox and the console over USB CDC while
   gate 3's load runs; reboot to the bootloader on a USB command.
8. **Compute and RAM (A7, Phase 2).** A 50-point fit < 100 ms. Record, for both
   `float64` and `float32`: alt/az transforms per second and one filter pass over
   ~13,000 objects. Record free RAM with WiFi up and 4 clients. Try the `cores`
   scheduler with WiFi on core 0. Optionally try a custom target with the FPU
   enabled and record whether it builds.

**Fallback.** If gate 1, 2 or 3 fails and the fix needs changes inside
`cyw43439` or `seqs` that the owner cannot land within a week, switch to
the Pico SDK in C. Gates 4–7 failing get the same budget. Gate 8 never fails the
spike on its own: its numbers go into the Phase 2 plan.

## Consequences

Logic is plain Go and testable on the host. If the spike fails, switch to
the Pico SDK in C (owner, 2026-12-06; MicroPython ruled out: its garbage collector
conflicts with the < 5 ms Q reply and the no-allocation rule). The Pico 2 W
hardware itself is not in question. A C build takes `cyw43-driver` v2.0.0 or later,
the first MIT release (pico-sdk 2.3.1 still pins v1.1.1, under its earlier
licenses), and takes the CYW43439 firmware from a copy that states the Permissive
Binary License 1.0 (`LICENSE-EXCEPTION.md`).

Moving the reconnect and soak tests into E01 makes E01 longer than a weekend,
but the go/no-go now rests on the riskiest part, not on the easy parts. E03 still
owns multi-client hardening and the field-length session (OKR-3).

Revisit if TinyGo gains hardware floating point on the RP2350, or if Phase 2's
catalog filter misses its budget on soft float.
