# 0013. Accessory protocol: framing, sessions and the shape of v1

- Status: proposed
- Date: 2026-12-12
- Requirements: D4, D9, D14, F5, F6, F7, F9, F10, F12, F13, F19, F20, F21, N4, N10, N11
- Spec: `docs/accessory-protocol.md`

## Context

D4 decided that a handset with its own MCU talks to the core over port A (TTL serial on USB-C).
D14 deferred the power and dew hub until this protocol exists; it powers the core over POWER and
talks on that port's D+/D− (ADR 0009 decision 8). The hub has no display or controls, so the
handset must draw its screens from a description the hub sends. F20 needs a low-battery shutdown
notice to reach the handset. The firmware is TinyGo (ADR 0001): no reflection, no allocation
after init, bounded buffers, and a fuzz test on every parser of external bytes.

The owner and a design round table worked through the options on 2026-12-12. Their decisions
are below; the spec holds the detail.

## Decision

1. **Topology is fixed (owner).** One core, never two. One hub, on POWER only: more outputs means
   a bigger hub, never a second one. One handset on port A. The link a frame arrives on is its
   source address.
2. **Link:** 115200 8N1 on every link, no negotiation, no flow control, ±2% clock tolerance. The
   core reads both links by DMA into ring buffers of at least 1 KB, proven in the E01 spike under
   WiFi load. Any passive data-carrying USB-C cable up to 4 m.
3. **Framing:** COBS with a `0x00` before and after each frame; at most 256 bytes before COBS; a
   5-byte header (flags with a direction bit, 16-bit message ID, seq, session byte); CRC-16/IBM-3740.
   The session byte is in every frame (owner), so stale requests after a core reboot are refused
   and traces show which session each frame belongs to. Hard limits (owner): 256-byte frames,
   64 descriptors and 16 active alerts per device, 4 outstanding requests per link,
   12-character names and 24-character alert text, changed only by a new major version; the
   core supports the current major version and the one before it.
4. **Payload:** the protobuf wire format, limited to varints and length-delimited fields, encoded
   by hand; a `.proto` file is the schema.
5. **Sessions:** the accessory always speaks first; the core is silent until a valid `HELLO`.
   Heartbeats about once a second; three missed means the peer is gone. What a device does then
   is its own design, not the protocol's (owner).
6. **v1 includes position (owner)**, as raw counts and resolution from the shared snapshot, with
   field numbers reserved for angles and push-to offsets, which the core computes.
7. **Controls and sensors (owner's names)** described by descriptors, at most 64 per device; a hub
   has at most 12 heater outputs and 4 fan headers (owner). The core caches the hub's list and
   forwards writes; it publishes its own controls and sensors the same way.
8. **One alert message type**; alerts are a table of state, not a stream. Shutdown is the one
   required code (owner), and the list of required codes is closed in v1.
9. **Serial only in v1.** SkySafari and phone apps stay on BBox and LX200. A TCP binding comes
   later for a wireless handset or a community app. The web page reads the core's tables
   directly and is read-only in Phase 1; controls in the web page come later (owner).
10. **Finding the core in station mode (D9):** an mDNS responder for the core's own name, with a
    unique default name such as `trunnion-a1b2` (owner), pending the spike's multicast check.
    Access point or station, never both at once (owner).
11. **Field debugging:** a dashboard, a RAM event history and a raw-byte trace on USB/DATA. Trace
    stays in release builds, off by default (owner).
12. **Phase 1 hook (owner):** the core's warnings become an alert table that the web page, the USB
    console and the status LED read.

## Consequences

- Easier: one decoder for every link and the later TCP binding; a handset can drive a hub or a
  core feature it was not written for; the web page, LED and handset can never disagree about
  what is wrong; a user can send a trace from a release build.
- Harder: the E01 spike carries three more gates (DMA drain, trace cost, multicast). The core
  holds the hub's descriptor cache (about 3 KB at 64 descriptors).
- Changes made with this ADR:
  - `CLAUDE.md`: logging stays compiled out of release builds; a new line says trace is not
    logging and stays in release.
  - PRD v0.19: a new D16 row for this protocol; D9 answered by mDNS; F7, F9, F19 and F20 updated
    for the alert table; D14 updated for 12 heater outputs plus separate fan headers.
  - The hub's forge record: the same change replaces "5 identical ports, each a strap or a fan".
- Revisit if the spike shows DMA can't drain the links under WiFi load, or the WiFi driver can't
  receive multicast (then D9 falls back to the router list and the USB console, or a host tool);
  or if a required action other than shutdown ever appears (major version 2).
