# 0001. Firmware stack: TinyGo

- Status: accepted
- Date: 2026-12-04 (spike gates refined 2026-12-07)
- Requirements: D1, F1, F3, F4, F5, F8, F10, F12, F15, F16, F17, F20, A7, N1, N4, N5, N6, N10
- Revised 2026-12-11 by ADR 0012: gate 9 also records the low-power state after a
  low-battery cutoff.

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
- **UART.** TinyGo 0.45.0's UART has known gaps (ADR 0008): `UARTConfig.RTS`
  sets the pin as a plain GPIO output, so RTS never reaches it; `FEN` is never
  set, so the 32-byte receive FIFO is off; the receive-timeout interrupt (`RTIM`)
  is not enabled; the 128-byte ring buffer drops bytes silently (`Receive`
  ignores `Put`'s result); and there is no DMA. ADR 0008's link adapter works
  around the first three. Expect a few more such gaps elsewhere, each closed with
  a small TinyGo-only adapter.
- **Flash writes.** On the default scheduler, TinyGo turns interrupts off for the
  whole erase and program (`runtime_rp2_flashsafe_single.go`). Under `cores` it
  parks the other core instead (`runtime_rp2_flashsafe_cores.go`), which is
  different code. Anything interrupt-driven waits out a sector erase: the radio,
  the UART link and `Q` replies.
- **Not in question:** PIO, USB CDC, reboot to bootloader and the watchdog are
  all present in TinyGo 0.45.0. The watchdog is untested here.

lwIP linked into TinyGo through cgo was considered and rejected. It replaces only
the TCP/IP layer, not the Go radio driver where AP-mode risk sits, and its port
layer would be new glue that no one else runs.

## Decision

Use TinyGo, pinned in `.tinygo-version` (0.45.0, requires Go 1.26–1.27). The E01
walking skeleton is the spike. It passes only if every gate below passes on a
bare Pico 2 W, run by scripts under `tools/` (INV-1). Gates 1–3 are the reason
for the spike; run them first. This ADR holds the only full list of gates; other
documents point here.

Every gate runs with the watchdog on (gate 8), and every measured number is
recorded (see Results).

1. **AP and DHCP (F5, N5).** `StartAP` plus the `seqs` DHCP server. An iPhone
   and an Android phone each join, get an address and open the BBox port. Boot
   to ready < 15 s.
2. **Reconnect and soak (N10, INV-6).**
   - 50 phone WiFi toggles, 25 from the iPhone and 25 from the Android phone,
     with private (randomized) MAC addresses on. Record the `seqs` DHCP lease
     pool size; the toggles must outnumber it, so the test proves leases are
     reclaimed, not just reused. No hang, reboot or lost count.
   - 20 drops with no TCP close (phone walks out of range): the slot is
     reclaimed and the phone reconnects at once.
   - A soak of at least 6 h, BBox polled the way SkySafari polls. Sample
     `runtime.ReadMemStats` (`HeapInuse`, `Mallocs`, `NumGC`) every minute: after
     warm-up, `Mallocs` and `HeapInuse` stay flat. No `Q` round trip over
     500 ms; log the maximum. No reboot.
3. **Latency under load (N4, F4).** With 4 clients connected, over 10,000 `Q`s:
   the maximum time from request to reply at the device is < 5 ms, and the p99
   round trip on the AP link is < 50 ms. Log p50, p99 and maximum, and the radio
   power-save mode used. Also measure `Q` during a settings save (gate 6): if it
   breaks 5 ms, record it here as an accepted exception. Saves are rare and
   user-driven, and F16 drops every client on a save anyway.
4. **No allocation on the request path (INV-4).** `make allocs` is clean, and
   gate 2's flat `Mallocs` shows that `seqs` and our servers do not allocate per
   `Q` or per reconnect.
5. **Coexistence (F1, N1, INV-2).** PIO counters and the CYW43 driver (PIO0 plus
   DMA) loaded together. Zero lost counts at 1 MHz edges while gate 3's load runs.
6. **Flash with the radio and UART up (F8, F12, F16).** Save settings 100 times
   while 2 clients are connected, UART1 runs at 115200 with its 32-byte FIFO on
   (TinyGo leaves it off; ADR 0008 gives the register steps), fed by a USB
   serial adapter standing in for the Pi bay, and port B's PIO UART runs at
   9600 (ADR 0011).
   - No crash, no radio fault, no dropped client.
   - Count lost UART bytes per save. These links have no flow control (no spare
     pin, ADR 0002), so a sector erase that stalls the core longer than a full
     FIFO lasts (about 2.8 ms at 115200) can lose bytes. Record the result here;
     if bytes are lost, the eFinder and GoTo links must recover by LX200 retry.
   - Scope a GPIO toggled around each save; log the longest interrupt-off window.
   - A power cut during a write leaves a valid slot.
   - If gate 9 adopts `cores`, rerun this gate under `cores`.
7. **USB alongside WiFi (F10, F17).** BBox and the console over USB CDC while
   gate 3's load runs; reboot to the bootloader on a USB command.
8. **Watchdog (N10, INV-5).** On during every gate, fed only from the main loop,
   with a timeout longer than the maximum (not typical) 4 KB sector erase time in
   the datasheet of the Pico 2 W's flash part. It does not fire during a CYW43
   firmware load, an AP start or a flash erase. A forced hang in the main loop
   reboots the board.
9. **Compute, RAM and power (A7, N6, Phase 2).**
   - A 50-point fit < 100 ms. For both `float64` and `float32`, record alt/az
     transforms per second and one filter pass over ~13,000 objects.
   - Free RAM with WiFi up and 4 clients.
   - Average current at 5 V with the AP idle and with 4 clients (USB power
     meter). E03 sizes the power bank keep-alive (F15) from these numbers.
   - Low-power state (F20, ADR 0012): power the CYW43 down through
     `soypat/cyw43439`, run the system clock from the 12 MHz crystal and idle in
     WFI with the watchdog fed. Record the current at 5 V. This is recorded, not
     a pass bar: a high figure is a risk for F20, not a reason to leave TinyGo.
   - The `cores` scheduler: if it builds and gate 2's soak passes with the
     alignment benchmark on core 1, rerun gates 3, 5 and 6 under `cores` before
     Phase 2 relies on it. Otherwise record "single core" and move on.
   - Optionally, try a custom target with the FPU enabled and record whether it
     builds.

**Fallback.** A gate fails when it misses its bar and the fix, inside TinyGo
(`machine`, `runtime`), `cyw43439`, `seqs` or our own TinyGo-only adapters,
takes more than a week (owner). A local adapter that works around the problem,
like ADR 0008's UART adapter, counts as a fix. A failed gate 1–8 switches the
firmware to the Pico SDK in C. Gate 9 never fails the spike on its own: its
numbers go into the Phase 2 plan.

**Results.** Measured numbers for each gate go into a spike report,
`docs/spike-d1.md`, so Phase 2 planning can cite them. The owner makes the
go/no-go call from that report and records the outcome in this ADR.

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
