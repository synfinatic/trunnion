---
idea: "Optional smart handset for Trunnion: a Phase 2 accessory with its own MCU on port A that gives full use of the scope with no phone (find, browse, filter, lists, horizon, sites, accessory control)"
goal: "Turn what's settled and what's open into a requirements brief; make it better"
status: hardened
---

# Forge: smart handset

## Locked

- Optional: the phone is never required, and SkySafari-only observers skip the handset
- Link on port A "HANDSET" as designed: 3.3 V TTL serial on USB-C D+/D− (ADR 0002 rule 5), 5 V
  after CC detect, any USB 2.0 C-to-C cable, budget ~0.3 A (ADR 0003). Protocol is ADR 0013 and
  `docs/accessory-protocol.md`, not reopened
- Thin handset: no astronomy data or math. It draws screens from descriptors, reads controls,
  turns the core's offsets into arrows and tone pitch, sends GPS time and site, and keeps only
  its own preferences (last catalog, brightness, WiFi pairing). Catalogs, search, filters,
  lists, sites, alignment and masks stay on the core, so every controller agrees
- MCU: Pico 2 W preferred (same toolchain, Go firmware); ESP32 the fallback
- One form, shaped to be held: on a USB cable to port A, or on its battery over WiFi. Hands-free
  users put it in a 3D-printed cradle (magnets preferred) carrying a 1/4"-20 heat-set insert, on
  a stalk or the scope. The core enclosure has its own 1/4"-20 insert and a fixed mount. Nothing
  designed for tube mounts. Port A needs no core-board change
- Controls: clicking wheel (push = ENTER) plus BACK, ENTER and MODE keys; fixed meanings,
  different by feel. MODE opens a popup of modes in fixed order (DSC, descriptor groups such as
  Dew, Fans, Power, then Handset), cursor on the previous mode, so MODE MODE flips back blind.
  Modes are tasks, not devices; each keeps its place and reopens on the last control touched.
  Guidance and its tone keep running in other modes. Alerts are banners, never stealing focus
  except critical ones (shutdown). BACK never crosses modes. MUTE and DIM live in Handset mode
- Object entry by catalog number (short catalog list, last catalog remembered) and by common
  name (variants, any word); the catalog messages must serve type-ahead (next valid letters)
- Display: emissive OLED class, deep red only, very dim minimum, no bright flash at power-up,
  brightness from the wheel, idle dim, rated −10 to +40 °C (N8), ≥ 4 lines × ~16 characters at
  ~50 cm, recessed hood. Part chosen from D5's two OLED prototypes by dark adaptation
- Horizon capture: START/STOP toggle (not hold-and-sweep), auto-stop at 360°, preview then save
  or discard. The core samples its own position (~1°) and holds the profile, so a dropout leaves
  no gaps. A new trace replaces the old only where it covers. The cloud mask uses the same
  gesture. Changes the UX spec
- GPS backup: CR2032 on the GPS backup pin. No RTC, no rechargeable cell
- Hybrid power and link: wired and powered from port A on a cable; on battery it joins
  the core's AP over WiFi with the same protocol. Batteries are an external pack in a separate
  3D-printed case; the board carries only a battery connector, diodes ORing port A's 5 V and the
  battery onto VSYS (1.8–5.5 V), and an on/off. GP29 gauges the battery. 3×AA or 1×18650 with an
  external charger, chosen by bench test; must last one night at −10 °C
- Pairing: a new minor-version request; the core sends WiFi name and password only on serial,
  never over TCP; stored in the handset's flash. Known gap in the spec: physical access to port
  A is full access
- Port A's 5 V stays on with no hello. One combined hint after 5 s with no WELCOME: "No data
  from core. Use the HANDSET port and a data cable." (small change to the spec's hint)
- MVP (handset v1): wired only; GPS time and site, confirming a saved site at power-up; an
  on-handset alignment flow (pick a bright star, center, ENTER sends a sync, 2+ stars); find by
  number and name; push-to arrows and tone; alerts; the core's controls and sensors from
  descriptors. Without the alignment flow "no phone" fails at the first step
- Later, as firmware on the v1 hardware: battery and WiFi use (TCP binding, pairing), browse
  near the pointing with filters, imported lists, horizon trace and cloud mask, session log
- Handset BOM ceiling $60 with GPS (estimate ~$30–65); past it is the owner's call. Against
  Nexus DSC Pro $399.95 / $439.95 WiFi and Argo Navis ~$458, both plus encoders. PiFinder ($639
  assembled) compares only once the Phase 3 Pi bay exists

## Rejected

- Docking the handset on the core (pogo pins to pads on port A's nets, two core enclosures):
  a handset shaped to hold and one shaped to dock differ; the pads were a one-spin board change
  for a form a cradle on a stalk already covers (owner, 2026-12-13)
- Keypad: keys too small for gloves. Touch screen: fails with gloves and dew
- Soft keys, in any form (a row of shortcuts, replacing BACK/ENTER, two rotate keys, DSC + NEXT):
  the need is switching modes without losing place; cycling overshoots in the dark
- Switching by device: the observer thinks in tasks; the core already proxies the hub
- A mode popup ordered by recent use: breaks muscle memory
- Red LED segments: can't show names or lists. Backlit LCD: light leaks, sluggish cold.
  E-paper: slow below 0 °C
- Charging circuit, rechargeable GPS cell, RTC chip: needless circuits
- 4×AA or 2×18650 in series: over VSYS's 5.5 V. 2×18650 in parallel: loose cells cross-charge
- Core cutting port A's 5 V on no hello: kills the charge-only hint
- Lanyard slot: not needed, weak in a printed case
- Dust caps (loose, tethered or TPU) and a socket door: caps get lost in the dark, a printed door
  breaks and traps dew, and no DSC on the market covers its jacks
- Core cutting 5 V after ~60 s with no hello (MPS's wet-port advice): blinks the charge-only
  hint; the wet-socket risk is accepted instead

## Weak points

- Wet-socket risk accepted (owner, 2026-12-12): no USB-C spec covers condensation (USB-IF uses
  EIA-364-31 cyclic humidity; Amphenol rates 90 % non-condensing). Water on CC can look like a
  handset and switch 5 V on, speeding corrosion (NXP NX20P0477 note); phones add liquid
  detection, port A has none. Expected harm: slow pin corrosion, current-limited and clamped,
  no worse than the powered RJ jacks on Nexus DSC and Argo Navis. No bench test
- Wireless reopens the UX "cable beats wireless" decision; star-party interference stands, and
  the cable is the only answer to it
- Handset current is estimated (~70–140 mA at ~4 V); alkaline AAs at −10 °C may fall short
- A bare 18650 can over-discharge: protected cells or a cutoff needed
- F4 promises only 2 TCP clients; a wireless handset plus SkySafari fills them
- "Unique in the industry" for a wireless DSC handset is unverified

## ADR candidates

1. Thin handset: all astronomy on the core, including the core-sampled horizon trace
2. Hybrid handset: WiFi on battery, cable for crowds (reverses the UX cable-over-wireless call;
   F4 client count)
3. Handset control model: wheel + BACK + ENTER + MODE, MODE MODE flip, no soft keys
4. Horizon capture as a toggle, replacing hold-and-sweep (UX spec change)
5. Handset power: external pack, VSYS diode-OR, no charging, CR2032 GPS backup
6. On-device alignment flow in the handset MVP (the PRD scope lists it as out of Phase 1)
7. Accessory spec changes: pairing request (serial only) and the combined hint

## Hardware-track issue candidates (listed, not created)

1. Bench: handset current (WiFi + dim display + GPS) at 4.5 V and 3.3 V on VSYS
2. Bench: 3×AA vs 1×18650 runtime at −10 °C with the discharger at the measured current
3. Decide: protected 18650 cells or a hardware cutoff
4. Bench: longest reliable cable at 115200 (target ~2 m)
5. Build D5's two OLED prototypes and judge dark adaptation at the eyepiece
6. Print a glove mock-up of the four keys and wheel; set button pitch (~15 mm estimate)
7. Cradle magnet pull force against a cable snag
8. GPS fix time beside the handset's own WiFi radio (antenna placement on the handset)
9. Decide: raise F4's TCP client count for a wireless handset (PRD change, not hardware)
