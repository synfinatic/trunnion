# Trunnion accessory protocol

Draft v0.1 · 2026-12-12 · Status: draft for owner review · Decision record: ADR 0013

This is the protocol between the Trunnion core and its accessories: a handset on port A and the
D14 power and dew hub on the POWER port. It is a Phase 2 protocol. Phase 1 builds only the hooks
named in [Phase 1 work](#phase-1-work). Requirements: D4, D14, F9, F10, F12, F13, F19, F20, F21,
N4, N10, N11.

SkySafari and other apps keep using BBox (F3) and, from Phase 1.5, LX200 and Alpaca. Port B
("GOTO") and the Pi bay speak LX200. None of them use this protocol.

## Contents

- [Glossary](#glossary)
- [Topology](#topology)
- [Link layer](#link-layer)
- [Framing](#framing)
- [Payload encoding](#payload-encoding)
- [Sessions](#sessions)
- [Message model](#message-model)
- [Message IDs](#message-ids)
- [Position](#position)
- [Controls and sensors](#controls-and-sensors)
- [Alerts](#alerts)
- [Notices](#notices)
- [Reserved for later](#reserved-for-later)
- [WiFi](#wifi)
- [Debugging in the field](#debugging-in-the-field)
- [Evolution rules](#evolution-rules)
- [Conformance and tests](#conformance-and-tests)
- [Phase 1 work](#phase-1-work)
- [Open questions](#open-questions)

## Glossary

| Term | Meaning |
| --- | --- |
| Core | The Trunnion box: the Pico 2 W carrier with the encoders, WiFi and every port. There is exactly one, and cores never talk to each other |
| Accessory | A device with its own MCU that speaks this protocol: a handset or a hub |
| Handset | The hand controller on port A, cabled or docked. It is the user interface for every accessory |
| Hub | The D14 power and dew hub. It powers the core over POWER and has no display or controls |
| Link | One serial line between the core and one accessory |
| Controller | A device that shows controls and sensors and changes controls: a handset (later, a wireless handset or a community app) |
| Output | A heater output on the hub: a switched, PWM-driven socket for a dew strap |
| Fan header | A PC-fan socket on the hub (3- or 4-pin), separate from the heater outputs |
| Control | A value a controller can set: a heater's power, a fan's speed, the Pi bay's power |
| Sensor | A value a device reports, measured or calculated: humidity, dew point, battery time left, fan RPM |
| Descriptor | The self-description of one control or sensor, from which a controller draws its screen |
| Alert | An active fault or warning condition, held in an alert table |
| Notice | A one-off message that is not a fault, such as "settings changed" |
| Session | One handshake's lifetime on one link, named by a session byte |

"Port" means a socket on the core (port A, port B, POWER, USB/DATA). The hub's sockets are
outputs and fan headers.

## Topology

The topology is fixed. Nothing is discovered beyond the handshake on each link.

| Link | Peer | Core side | Notes |
| --- | --- | --- | --- |
| Port A | Handset | UART0 (hardware) | Cable or dock (pogo pins); both share UART0, so one handset at a time |
| POWER D+/D− | Hub | PIO UART in PIO2 | The hub powers the core at 9 V PD over the same cable (ADR 0009 decision 8) |
| WiFi | Wireless handset or community app | TCP | Not in v1; see [WiFi](#wifi) |

Rules (owner):

- **One core.** There is never a second core and no core-to-core traffic.
- **One hub, on POWER only.** A user who needs more outputs or power buys or builds a bigger hub,
  not a second one. A device that says it is a hub on any other link gets
  `NAK class-not-allowed-here`, and the status LED shows the wrong-device pattern (F9, F12).
- **One handset on port A.** A docked and a cabled handset at once put two transmitters on one
  line; the core counts the frame errors and reports them (see
  [Debugging](#debugging-in-the-field)). The manual says one at a time.

Because each link has one known kind of peer, the link a frame arrived on is its source address.
No frame can claim to come from another device.

## Link layer

- **115200 baud, 8N1, on every link.** No speed negotiation, no flow control (the USB-C data pair
  gives only TX and RX).
- **Clock tolerance:** each end within ±2% of 115200. RP2040, RP2350, ESP32 and STM32 parts meet
  this easily. Accessories are expected to use an RP2040-class MCU.
- **Wiring:** port A and POWER use the crossover rule of ADR 0002 rule 5 and ADR 0009 decision 8:
  the core transmits on D+ and receives on D−; an accessory transmits on D− and receives on D+.
  The accessory puts about 330 Ω in series with its TX and RX and no strong pull-up on its RX
  (D4).
- **Receive path on the core:** both links are read by DMA into a ring buffer of at least 1 KB,
  which gives the CPU about 89 ms to read it at full line rate, however long the WiFi driver holds
  the CPU. The reader detects being lapped and counts an overrun; a cut frame then fails its CRC.
  Proving this under WiFi load is an E01 spike gate (see [Conformance](#conformance-and-tests)).
- **Cables:** any passive USB-C cable that carries data, up to 4 m (the Type-C limit for a USB 2.0
  C-to-C cable). Active cables and extenders do not work: their repeater chips pass only USB
  signalling. A handset must run from 4.0 V to 5.5 V at its own socket, to allow for the drop on a
  long, thin cable.
- **Charge-only cables** have no data wires. A handset with power but no `WELCOME` after 5 s
  shows a hint such as "No data from core. Try another cable: some USB-C cables only charge."

## Framing

Every frame is sent as:

```text
0x00  COBS(header + payload + CRC)  0x00
```

- **COBS** (Consistent Overhead Byte Stuffing) removes every `0x00` from the frame, so `0x00`
  only ever marks a frame boundary. A reader recovers at the next `0x00` after any damage.
- **The leading `0x00`** flushes noise picked up while a cable was being plugged in.
- **Maximum frame:** 256 bytes before COBS (header + payload + CRC). At 115200 baud the longest
  frame takes about 22 ms, which bounds how long an urgent alert can wait behind it. This limit is
  a hard rule, not a default, and is never raised.
- A frame that is too long, fails COBS decoding or fails its CRC is dropped and counted. Nothing
  is sent back.

### Header

Five bytes, fixed, before the payload:

| Offset | Size | Field | Meaning |
| --- | --- | --- | --- |
| 0 | 1 | flags | bit 0: direction (1 = from the core, 0 = to the core); bit 1: response; bits 2–7: reserved, sent as 0 and ignored |
| 1 | 2 | message ID | unsigned, little-endian; see [Message IDs](#message-ids) |
| 3 | 1 | seq | sequence number, matches a response to its request; wraps at 256 |
| 4 | 1 | session | the session byte from `WELCOME`; 0 in `HELLO` and before a session exists |

A receiver drops a frame whose direction bit says it came from its own side. This stops an
accessory from shaking hands with itself through a cable or connector that shorts D+ to D−.

### CRC

CRC-16/IBM-3740 (also called CRC-16/CCITT-FALSE): width 16, polynomial `0x1021`, initial value
`0xFFFF`, no input or output reflection, no final XOR. Check value: `0x29B1` for the ASCII bytes
`123456789`. It covers the header and payload and is sent little-endian after the payload.

## Payload encoding

Payloads use the protobuf wire format, restricted to a subset that is easy to encode and decode
by hand with no reflection (TinyGo) and with nanopb on an accessory.

- **Allowed:** wire type 0 (varint: `uint32`, `sint32` with zigzag, `bool`, `enum`) and wire type
  2 (length-delimited: `string`, `bytes`, nested messages, and non-packed repeated fields).
- **Not allowed:** fixed-width types, floats, groups, packed repeated fields, `oneof`, maps.
  Values with fractions are scaled integers; a descriptor gives the scale.
- **Strings** are printable ASCII, so a handset's font can draw them.
- The schema is a `.proto` file in the repository (proto3 syntax). It is the source of truth for
  field numbers. A lint check rejects anything outside the subset.
- Every field is optional and defaults to zero. A receiver skips fields it does not know.

## Sessions

### Handshake

1. **The accessory speaks first, on every link.** The core sends nothing on a link until it
   receives a valid `HELLO`. So a charger that shorts D+ to D− on POWER, or a stray device, never
   hears anything from the core.
2. The accessory sends `HELLO` every second until it gets `WELCOME`. This also covers the core
   powering ports one at a time (F19) and a core that boots after the hub.
3. `HELLO` carries: protocol major and minor version, device class (handset or hub), vendor ID,
   product ID, firmware version, serial number, and the capability bits it supports.
4. The core answers `WELCOME` with: the protocol version it will use, a new session byte (1–255,
   different from the last one on that link), the core's firmware version, and its capability
   bits. Or it answers `NAK` (unsupported major version, or class not allowed on this link).
5. After `WELCOME`, a hub sends its descriptors. The core sends each controller the full list of
   controls and sensors, the full alert table and the current settings generation.

### Session byte

Every frame after the handshake carries the session byte. A request with the wrong session gets
`NAK stale-session`; an event with the wrong session is dropped. On `NAK stale-session`, or when
the core's heartbeat shows a new session byte, the accessory sends `HELLO` again. This covers a
core that rebooted (watchdog, N10) while the accessory kept running, and makes every frame in a
trace show which session it belongs to.

### Heartbeat

Both sides send `HEARTBEAT` about once a second. **A peer that misses three heartbeats is gone.**
Heartbeats alone decide this, not current draw or any other signal.

What a device does when its peer is gone belongs to that device's own design, not to this
protocol. For example, how the hub runs its heaters without a core is a hub design question.

The core's heartbeat carries its session byte, the alert-table generation and the settings
generation. A controller whose copy has a different generation asks for the full table. So a lost
alert or notice frame costs at most about one second.

## Message model

- **Requests and responses.** A request has the response bit clear; its response has the bit set
  and the same seq. A request that fails gets `NAK` with a reason code. At most 4 requests may be
  outstanding per link in each direction. A sender may retry after 500 ms. Writes are idempotent
  ("set heater 3 to 80%"), so a retry is always safe.
- **Events.** Sent without a response: position, alert raised or cleared, value changed, notices,
  heartbeats. Lost events are recovered through the heartbeat generations, or by the next
  position event.
- **NAK reasons:** unsupported message, bad request, stale session, class not allowed here,
  limit reached, unknown control, unknown cursor, busy. New reasons may be added; an unknown
  reason is treated as "bad request".

## Message IDs

IDs are provisional until the `.proto` file and v1.0 of this spec are published.

| Range | Group | Messages |
| --- | --- | --- |
| `0x0001`–`0x00FF` | Session | `HELLO`, `WELCOME`, `HEARTBEAT`, `NAK`, `GET_TABLE` |
| `0x0100`–`0x01FF` | Position | `POSITION_SUBSCRIBE`, `POSITION` |
| `0x0200`–`0x02FF` | Alerts | `ALERT`, `ALERT_TABLE` |
| `0x0300`–`0x03FF` | Notices | `SETTINGS_CHANGED` |
| `0x0400`–`0x04FF` | Controls and sensors | `DESCRIPTOR`, `SET_CONTROL`, `VALUE` |
| `0x0500`–`0x05FF` | Time and site | reserved (F13) |
| `0x0600`–`0x06FF` | Catalog | reserved (Phase 2) |
| `0x0700`–`0xEFFF` | Unassigned | for later versions of this spec |
| `0xF000`–`0xFFFE` | Vendor and experimental | never assigned by this spec |
| `0x0000`, `0xFFFF` | Invalid | never sent |

## Position

Position is in v1 (owner), because push-to guidance is the handset's reason to exist (U3).

- A controller subscribes with `POSITION_SUBSCRIBE` and a rate. The core sends `POSITION` events
  at that rate, capped at 20 Hz whatever is asked.
- `POSITION` carries, in v1: the snapshot sequence number, the altitude and azimuth counts, and
  each axis's resolution in counts per turn. This is the same information BBox gives SkySafari.
- Both counts come from one read of the same sequence-counter snapshot every protocol uses (F1).
  The event is built in the protocol server, never in the counting path, and does not slow `Q`
  (N4).
- **Reserved field numbers** for alt/az angles, RA/Dec and push-to offsets, filled in once the
  alignment model exists (Phase 1.5 and 2). An older handset skips them; a newer one sees them
  missing and knows there is no alignment yet.
- **Push-to offsets are computed on the core**, never on a controller, so a handset and any other
  controller always show the same arrow.
- v1 has no "position valid" flag (owner: no user value yet). If one is needed later, it is a new
  field.

At a low-battery cutoff the core turns the encoders off just before it enters its low-power state
(F20, ADR 0012), and port A is already off by then. The counts are lost; nothing in this protocol
tries to save them.

## Controls and sensors

ASCOM's meanings are borrowed: a control is like an ASCOM Switch, a sensor like an
ObservingConditions value. The point of the model is that a handset can draw a usable screen for
a hub, or a core feature, that it was not written for.

### Descriptors

Each control and sensor has one descriptor:

| Field | Meaning |
| --- | --- |
| id | Unique within its device for the session |
| kind | Control kinds: heater (power % and mode: auto, low, medium, high), fan (speed %), switch (on/off), choice (a list of named options), range (number with min, max, step). Sensor: a read-only number |
| name | Short name, at most 12 printable ASCII characters ("Dew 3", "Fan 2", "Humidity") |
| group | Heading the controller groups it under ("Dew", "Fans", "Power", "Sensors") |
| order | Sort order within its group |
| home | Flag: show on the controller's home screen |
| unit | %, °C, V, A, Ah, RPM, minutes, and so on |
| scale | Decimal exponent for the integer value (−1 means tenths) |
| min, max, step | For ranges and percentages |
| choices | Option names, for a choice control |

The descriptor list is fixed for a session. A device whose list changes sends `HELLO` again.

### Limits

- At most **64 descriptors** per device.
- A hub has at most **12 heater outputs** and **4 fan headers** (owner). Each fan is one control
  (speed) and one sensor (RPM). A 3-pin fan on a 4-pin header simply reports no RPM.

### Who owns what

- **The core keeps a cached copy** of the hub's descriptors and values. Controllers talk only to
  the core and never address the hub. The core passes a `SET_CONTROL` on to the hub and sends the
  hub's `VALUE` back to every controller.
- **Last write wins.** When two controllers set the same control, every controller sees the final
  value, so a handset can show that someone else changed it.
- **The core publishes its own controls and sensors** the same way: battery voltage (F20), the 5 V
  rail (F19), Pi bay power, and so on. A handset draws the core's settings exactly as it draws the
  hub's.

## Alerts

There is one alert message type. Every alert, now and in the future, fits it.

| Field | Meaning |
| --- | --- |
| source | Which device: core, hub or handset |
| descriptor | Which control or sensor it concerns, if any ("Heater 3", "Fan 2") |
| code | What it is: over-current, over-temperature, fan stalled, probe open, low battery, shutting down, and so on |
| severity | Info, warning or critical |
| text | At most 24 printable ASCII characters, for people: "Heater 3: probe open" |
| active | Raised or cleared |
| count | How many times it has tripped while active |

- **Alerts are state, not a stream.** Each device keeps an alert table of at most 16 active
  alerts. It sends one frame when an alert is raised and one when it is cleared, never repeats. A
  fault that trips again and again stays one alert with a rising count.
- After `WELCOME`, and whenever its generation differs, a controller gets the whole table, so a
  handset plugged in during a fault sees it.
- **Unknown codes are still shown**, with their text and severity. A critical alert with an
  unknown code still gets the critical treatment on screen.
- **Acknowledging is local to the handset.** Pressing OK silences the handset; the alert stays
  active until its source clears it.
- **Required code: shutdown.** The core raises it from the low-battery shutdown request until port
  A turns off (F20). Every handset must act on it: show the shutdown screen, saying that the
  alignment will be lost, and save whatever it needs. **The list of required codes is closed in
  v1:** shutdown is the only one. A new required code would need a new major version, because
  handsets already in the field would ignore it.
- The core and the hub raise alerts for conditions only they can judge. For example, only the hub
  knows the speed it asked a fan for, so only the hub can tell "stalled" from "off".

## Notices

- `SETTINGS_CHANGED`: the core's settings changed (an observer change, F8). It carries the new
  settings generation. It is not an alert: nothing went wrong.

## Reserved for later

- **Time and site (F13).** A handset's GPS sets UTC time and site; the core shares them. Specified
  with the first handset.
- **Catalog (Phase 2).** The catalog and user files stay on the core (F21, D15); the core is the
  only copy. A controller sends a paged query (filter, sort) and gets one page of results per
  frame, five or six objects, plus a cursor for the next page. Cursors stay valid because user
  files are never written while a pointing client is connected (F21). Picking an object sets the
  core's target, and push-to offsets come back in `POSITION`. There is no chunked bulk transfer.

## WiFi

v1 runs over serial only.

- **Phone apps** such as SkySafari use BBox (F3, F4, default port 4030) and later LX200 and
  Alpaca. Trunnion has no first-party phone app; the open spec lets the community write one.
- **Later: a TCP binding** for a wireless handset or a community app. Same frames, same framing,
  one link and one session per TCP connection, within F4's client limit. A small UDP discovery
  exchange (port to be chosen) lets a wireless handset find the core on a home network; on the
  core's own access point its address is fixed (F5).
- **The web page (F7) does not use this protocol.** It reads the core's tables directly: the alert
  table, each link's status (peer, session, frames, CRC failures, overruns), the event history and
  the hub's sensors, drawn from the same descriptors. In Phase 1 it is read-only.
- **Later: controls in the web page** (dew heater, eFinder) for SkySafari users without a handset.
  Before that ships, decide how control over WiFi is protected: the access-point password is the
  only lock, and turning a heater off does more harm than moving a target.

WiFi modes, which this protocol depends on but does not define (F5, F6, F18, D9):

- Access point by default; optionally join a home network (station mode). **Never both at
  once** (owner). If the saved network can't be joined in time, the core comes up as the access
  point, as F6 says. Nothing about that fallback is saved to flash (N11).
- The user sets the network name and password in the web page; the WiFi reset (F18) restores the
  defaults.
- **Finding the core in station mode (answers D9):** a minimal mDNS responder that answers only
  for the core's own name. The default name is unique per box, such as `trunnion-a1b2` from the
  end of the MAC address; the user may rename it (letters, digits and hyphens only). When the
  user switches to station mode, the web page shows the full name, such as `trunnion-a1b2.local`.
  The manual says to open that name in a browser, or `ping` it from a computer to get the IP
  address for SkySafari, and to use the router's device list if that fails. This depends on the
  E01 spike showing that the WiFi driver can receive multicast.

## Debugging in the field

Three layers, from cheapest to most detailed:

1. **Dashboard** (web page): what is wrong now. The alert table and each link's status.
2. **Event history:** what happened recently. A ring of about 64 timestamped events in RAM (alert
   raised or cleared, link up or down, session changed), never written to flash (N11), shown in
   the web page.
3. **Trace:** every byte. A USB console command (such as `trace porta,power` and `trace off`)
   copies the raw received bytes of the chosen links, before decoding, and every frame the core
   sends, to USB/DATA (F10). Each record carries the link, the direction and a timestamp in
   microseconds. The buffer is fixed; when it overflows, records are dropped and the dropped
   count goes into the stream. While trace is on, BBox over USB is paused; BBox over WiFi keeps
   running.

Trace **stays in release builds** (owner) and is off by default. It is not logging: it never
formats text, and when off it costs one flag check per DMA lap, never anything on the counting
path or per `Q`. The leveled text log stays compiled out of release builds.

When the core itself is suspect, use a **passive tap**: a USB-C pass-through breakout that
brings out D+, D− and GND, read by a dual 3.3 V USB serial adapter (one receive line on each data
line) or a logic analyzer. For the hub on POWER the breakout must also pass CC through, or the PD
contract fails. A host tool under `tools/` decodes both the core's trace and a tap capture.

## Evolution rules

- **Major version** changes only for a break, and should almost never happen; major version 1 is
  expected to outlive the hardware. The core supports the current major version and the one
  before it (owner).
- **Minor versions** only add: new messages, new fields, new codes, new descriptor kinds.
- **Message IDs and field numbers are never reused**, even after a message is retired.
- **Every field is optional** with a zero default. Nothing is required.
- **Unknown requests** get `NAK unsupported`. **Unknown events, fields and codes** are ignored, or
  for alerts, shown by their text and severity.
- **Check capability bits, not version numbers**, to decide whether a feature is there.
- **Vendors** use message IDs `0xF000`–`0xFFFE` without asking anyone, and a vendor ID in
  `HELLO`.
- **Hard limits** (owner: 256-byte frame, 64 descriptors, 16 active alerts, 4 outstanding requests,
  12-character names, 24-character alert text) are part of the protocol and change only with a
  major version.

## Conformance and tests

- Encoder and decoder live in plain Go packages under `internal/`, tested on the host first, with
  a fuzz test (`FuzzXxx`) on every parser: COBS, frame, payload, descriptor, discovery and mDNS.
- Golden files in `testdata/` for every message, including the CRC check value.
- A Go accessory emulator under `tools/` (handset and hub) is both the conformance test and the
  bench tool; the same tool decodes traces.
- **E01 spike gates:**
  - DMA drain: the hub emulator sends at full line rate on POWER and port A while SkySafari
    sends `Q` bursts over WiFi. Pass: zero overruns, zero CRC failures, `Q` under 5 ms (N4).
  - Trace cost: with trace off, `Q` latency matches a build without trace.
  - Multicast: the WiFi driver receives an mDNS query from a laptop.
- **Cable bench test:** the cheapest data cable to be found, at 2 m and 4 m, on port A at 5 V and
  on POWER at 9 V PD.

## Phase 1 work

Phase 1 builds no part of this protocol. It builds these hooks:

- **Core alert table** (owner): the core's warnings (low battery, rail sag, wrong device) become
  alerts in a fixed table in a plain Go package. The web page and USB console read it, and the
  status LED shows the highest-severity active alert, with a fixed priority order below severity
  (battery before wrong device). Needs a PRD update to F7, F9, F19 and F20.
- The settings-change notice and low-battery shutdown notice hooks already named in the PRD.
- The core's own sensors (battery voltage, 5 V rail) kept in a form a descriptor can later
  describe.

## Open questions

- Exact message IDs and field numbers, written as the `.proto` file.
- The list of alert codes, and the fixed priority order among same-severity alerts.
- The time and site messages (F13), with the first handset.
- The UDP discovery port and TCP port for the later WiFi binding.
- How control over WiFi is protected, before the web page gets controls.
- Register-level DMA from PIO and UART0 under TinyGo, and multicast receive in the WiFi driver
  (E01 spike).
