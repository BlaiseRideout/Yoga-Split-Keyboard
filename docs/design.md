# Design notes

## Target envelope

| | Value | Source |
|---|---|---|
| Stock keyboard ("Yoga Book 9 Bluetooth KB") | **295.3 × 113 × 7.8 mm**, 850 mAh, USB-C charging, Bluetooth 5.2 | Lenovo *User Guide Yoga Book 9i (13", 9)*, model 13IMU9, p. 10 (same figures in the Gen 8 / 13IRU8 guide) |
| Laptop body | 299.1 × 203.9 × 15.95 mm | Lenovo spec page for 13IMU9 |
| Lower display | 13.3" 16:10, 2880 × 1800; active area ≈ 286.5 × 179.1 mm (calculated) | Lenovo PSREF |
| Docking behaviour | On the upper part of the bottom screen, a virtual touchpad appears below the keyboard. On the lower part, a widget bar appears above it. | User guide p. 23 |
| Hall sensors | "Hall sensor: 4" in the system sensor table; what they detect is not stated | User guide p. 9, PSREF |

This design matches the **295.3 × 113 mm footprint** exactly (6 mm corner radius, which is assumed).
The outer edges are rounded as well: 1 mm on the bottom edge and 2 mm on the top edge of the frame.
The split faces stay flat, so the halves still mate flush (`edge_r_bottom`, `edge_r_top` in `case/case.scad`).

![rounded edge](img/case_edge.png)
It does **not** match the 7.8 mm thickness. Choc switches with hotswap sockets and a 3D-printed case
come out at about **10 mm to the frame top and ~13 mm to the keycap tops**. See *Stack-up* below.

## Fit study: 4 rows fit

![fit study](img/fit_study.png)

The layout per half is 6 columns × 4 rows, plus a 3-key thumb arc (10° splay per key). It uses Kailh
Choc spacing (18 × 17 mm) with Voyager-like column stagger (ring +6, middle +3, index −3, inner
−3 mm relative to the neighbouring column).

* Key block depth including thumbs: **99.2 mm**, against 113 mm available, leaving ~7 mm of border
  front and back.
* Width: outer edges sit 7.9 mm inside the envelope. The **centre gap between the two inner columns
  is 64.5 mm**. Each half uses its 32 mm of that gap for a nice!nano with a nice!view stacked on
  top, a 20 × 30 mm LiPo, the reset button and the join wall.
* **19.05 mm (MX-style) spacing also fits** with a few changes. See the next section.

## MX-spaced variant (`ergogen-mx/`, `pcb-mx/`, `case/*-mx`)

![MX-spaced split case](img/case_mx_split.png)

The same 6 × 4 + 3 layout at 19.05 × 19.05 mm, for Kailh Choc v2 or Gateron KS-33 low-profile
switches with MX-stem keycaps. An earlier estimate here said this wouldn't fit. That estimate kept
the Choc thumb arc, and a flatter arc fixes it:

| | Choc (18 × 17) | MX (19.05) |
|---|---|---|
| Thumb arc | 10° per key | 6° per key, tucked 0.5 mm closer to the matrix |
| Ring finger stagger | +6 mm | +5 mm |
| Key block depth incl. thumbs | 99.2 mm | **104 mm** (≈ 4.5 mm front/back border inside the 113 mm envelope) |
| Side border | 7.9 mm | **3 mm** (keycap edge ~1 mm from the inner wall face) |
| Centre gap between inner columns | 64.5 mm | **62.8 mm** |
| Stack-up to frame top / keycap tops | 10.0 / ~12.7 mm | 10.0 / ~13.3 mm (Choc v2 is ~0.6 mm taller) |

The screens didn't have to shrink: each half's 31 mm share of the gap still holds the nice!nano,
a nice!view on top, the 20 × 30 mm LiPo and the reset button. What it costs is thinner outer borders,
a flatter thumb arc and a slightly taller board.

The matrix, pins and nets are identical to the Choc boards, so the **same ZMK shields and firmware**
run both. Only the physical layout ZMK Studio draws is the Choc one. The Choc hotswap socket
(CPG135001S30) fits Choc v2 too.

## Thumb keys

Three thumb keys per half. The innermost one takes a **vertical 1.5u cap**, like the Corne's, on
every layout (4-row and 3-row, Choc and MX, THT and SMT):

* **Position:** its switch sits a quarter unit (4.25 mm Choc, 4.76 mm MX) further up along the key's
  own axis, so the cap grows toward the key block. Its outer corner stays where the 1u key's was,
  so it clears the board edge, the controller area and the neighbouring thumb key.
* **Choc v1 (the Choc boards):** the switch is turned 90° under the cap, because a Choc v1 stem only
  takes a cap one way round. The Corne Chocolate does the same.
* **MX spacing (Choc v2, MX stem):** the cross stem takes a cap either way, so the switch isn't turned.
* **Case and firmware:** the frame opening is 1.5u to match, and the ZMK physical layout marks the key
  1.5u tall, so keymap editors draw it correctly. The keymap positions don't change.
* **Caps:** two 1.5u caps per keyboard in place of two 1u caps (MBK and Corne-style sets include them).
* **Source:** `tools/tall_thumb.py` applied it to each ergogen config; the 3-row config inherits it.

## Thin build (PG1316S)

A 6.4 mm version of the 3-row split with Kailh PG1316S switches: see [thin.md](thin.md).

## 3-row variant: angled key blocks (`ergogen-3row/`, `pcb-3row/`)

**This is the default layout** (blaise's choice, Nov 2026). The 4-row sections above remain as an option.

![3-row split with angled key blocks](img/case_3row.png)

3 × 6 keys plus 3 thumb keys per half (42 keys, the Corne layout), with each half's key block
rotated **10° inward** so the column tops lean toward the centre, the way your hands sit when
your elbows are relaxed. Choc spacing.

* **1.5u inner thumb key,** like the Corne, as on every layout ([details](#thumb-keys)).
* **Generated, not hand-edited:** `tools/make_3row.py [angle] [x] [y]` writes
  `ergogen-3row/config.yaml` from the 4-row config. It drops the number row, renumbers the rows,
  rotates the key block and keeps the mirror axis on the split line. Try another angle by
  re-running it with a different number (the PCB, case outlines and firmware then need
  regenerating).
* **Unchanged:** the centre area (nice!nano, nice!view or status LEDs, charge link, reset,
  power switch), the mounting holes, the join faces and the docking magnet sites. The envelope is
  the same 295.3 × 113 mm, so it docks the same way.
* **Matrix:** split halves use 4 rows × 6 columns (rows on D4–D7). The mono uses 6 rows × 7
  columns: left rows 0–2, right rows 3–5, and the six thumb keys in column 7. Still one diode per
  key, so full NKRO.
* **Firmware:** shields `yoga3_split_left`, `yoga3_split_right` and `yoga3_mono`. The keymaps come
  from the 4-row ones minus the number row (`tools/port_3row_keymap.py`). Nothing is lost except
  the base layer's number row, because the NUM layer already has the digits on the home row and the
  symbols above them. The GAME layer loses its 1–5 keys.
* **Space:** rotating the blocks leaves an empty triangle in front of the outer columns. The case
  still covers the full footprint, so it docks and fills the folio the same way. The LiPo now lives
  there (see below).
* **Battery in the front-outer corner (2026-12-03):** the cell lies on the PCB top under the frame's
  solid border, between the side USB-C socket and the bottom row. The clear area is about 36 × 28 mm
  (x 1–37, y −25 to +3 on the left half; mirrored on the right; the mono uses the left corner),
  with 4.4 mm up to the frame. That takes a **35 × 25 mm cell up to 4.0 mm thick** with its
  protection board folded on the end: a 402535 (about 300–400 mAh) or, for more height margin, a
  302535 (about 250 mAh). The old spot by the controller only took about 16 × 30 mm. The leads go
  into a **Molex PicoBlade 53048-0210** 2-pin side-entry header (1.25 mm pitch, 3.5 mm tall,
  through-hole) beside the cell, which takes the "JST 1.25" / Molex 51021 plug many small cells
  ship with. A standard JST-PH side-entry header is 4.8 mm tall and doesn't fit under the frame.
  Sellers wire these plugs both ways round, so check the cell's red lead goes to the `+` pad
  before plugging in, or re-pin the plug. The header is `BT1` (`picoblade_2p` footprint) at
  (44.5, −9). The nice!nano's default charge current is about 100 mA, so a 400 mAh cell takes
  about 4–5 hours to charge from empty. Stick the cell down with thin double-sided tape and put
  Kapton over any exposed vias under it.
* **Case:** `-D 'rows=3'` (`case/stl-3row/`), with the same tray features and frame options.

## Stack-up (z from the laptop screen up)

| Layer | Thickness | Top at |
|---|---|---|
| Case floor (docking magnets sit in blind pockets with a 0.4 mm skin) | 1.0 | 1.0 |
| Air gap for the THT diode bodies (1.9 mm), or the hotswap sockets (1.85 mm) on the SMT build | 2.2 | 3.2 |
| PCB (order at 1.2 mm) | 1.2 | 4.4 |
| Controller, battery and nice!view under the top frame | 4.4 | 8.8 |
| Top frame | 1.2 | **10.0** |
| Choc v1 switch + low-profile keycap above the PCB | ~8.3 | **~12.7** |

Ways to get thinner, roughly in order of payoff:
1. The SMT build with SMD diodes and the switches soldered in instead of the sockets: −1.2 mm (gap shrinks to ~1 mm).
2. Kailh PG1316S ultra-low-profile switches (solder-only, own keycaps): roughly −3 mm. This
   needs a new footprint and isn't designed here.
3. Mount the nice!nano face-down without sockets and use a 1 mm FR4 frame instead of print: −1 mm.

## Docking

### What the laptop actually detects (from blaise's dotfiles)

blaise runs Linux on this Yoga Book and has written up how it detects the keyboard
([dotfiles `docs/yoga-book/kbdock.md`, `hardware.md`, `yoga/kbdock-dkms/lenovo-yb9-kbdock.c`](https://github.com/BlaiseRideout/dotfiles)):

* **Detection is done by the laptop's embedded controller, not over Bluetooth.** The EC keeps a 2-bit
  field `BKBD` and raises WMI event `0xEB` (GUIDs `806BD2A2-…` and `E7F300FA-…`) when it changes.
  The keyboard itself is a plain Bluetooth HID device (`17ef:616a`), and its USB-C port only charges.
  Nothing in that chain checks the keyboard's identity, so a third-party keyboard that reproduces the
  magnetic field gets the same docking behaviour on Windows and Linux.
* **There are two docked positions, and the EC tells them apart:** `1` = near the hinge, `2` = at
  the front edge, `0` = away. Sliding between the two reads `0` for about a second on the way. So
  the keyboard's magnets have to trigger a different sensor (or set of sensors) in each position.
* **Footprint check:** in the touchpad write-up, the keyboard's edge sits at **0.63 of the bottom
  screen's height** when it's docked near the hinge. 0.63 × 179.1 mm ≈ 113 mm, which matches the
  113 mm depth this design uses.
* The hinge sensor's `keyboard` channel always reads 0, and one hall sensor is the lid sensor. That
  leaves the others as the likely dock sensors. Their positions under the panel are still not published.

### So the magnets matter, and their positions are still an assumption

The case has **13 candidate docking-magnet pockets per half** (26 total), each 6.2 mm in diameter
and 1.6 mm deep, for 6 × 1.5 mm N52 discs. They sit along the back edge, the front edge and the
outer edge, plus two in the controller area near the centre line. They're opened from the inside,
so the bottom face stays smooth on the glass.

### Mapping the real positions

**Option A: magnetic viewing film (≈10 minutes, no laptop needed).**
1. Lay magnetic viewing film on the underside of the stock keyboard and trace the dark spots
   (pole boundaries) onto paper at 1:1.
2. Hold a compass over each spot and note N/S.
3. Overlay the tracing on `docs/img/case_bottom.png` (or print `case/outlines/envelope.dxf` 1:1)
   and fill the pockets that line up. If a spot falls between pockets, add its position to
   `dock_left` in `case/case.scad` and re-export.

**Option B: let the laptop tell you (most reliable).** On Linux with the dotfiles' `lenovo-yb9-kbdock`
module loaded, run `sudo ~/.dotfiles/yoga/kbdock-test.sh watch`. It prints every change of
`keyboard_position`.
1. With the stock keyboard away, slide a single 6 × 1.5 mm magnet (taped to a card) slowly over
   the bottom screen. Try both faces. Mark every spot where the reading flips to 1 or 2. Those are
   the dock sensors and the polarity they want.
2. Check the result with the printed case: populate the matching pockets and confirm it reads `1`
   near the hinge, `2` at the front edge, and `0` when lifted.

### Software side

* The dotfiles' dock handling (`yoga-posture`, the virtual touchpad, the on-screen keyboard) reads
  the EC's `keyboard_position`. It doesn't care which keyboard is docked, so it works with this one
  unchanged.
* The dotfiles' keyd home-row-mod config matches only the stock keyboard (`[ids] 17ef:616a`), so it
  won't touch this board. This board runs the same home row mods in firmware: `config/*.keymap` is
  the Cannonkeys Link keymap ported by `tools/port_link_keymap.py`.

Whichever way you map them, **match the polarity**. A hall switch that's set off by a south pole
ignores a north pole.

## Split joining

![Join faces of the two halves](img/case_join.png)

Each half's inner wall is 5 mm thick. It carries:
* 3 × **6 × 3 mm N52** magnets, axis across the split, at y = −8, 18 and 48 mm (MX: −5, 20, 50).
  Glue them in with **opposite poles facing out** on the two halves.
* 2 × **3 × 12 mm steel dowel pins** (MX: 3 × 10 mm), one at each end of the join (y = −24 and
  66 mm; MX −20 and 70). Each pin is glued 6 mm into the left half and slides 6 mm into the right
  half, so it takes the shear and twist when you type and carry the board.

How the pins are set up, and why:
* **Spread to the ends.** The two pins are 90 mm apart, nearly the whole join. Twisting the halves
  against each other (picking the board up by one end, or typing hard on a corner) is resisted with
  that much leverage, about twice what pins near the middle would give.
* **6 mm deep on each side**, two pin diameters. That's the usual rule of thumb for a pin that
  doesn't rock loose in plastic. The wall is only 5 mm, so a small printed boss behind each pin
  closes in the last millimetre of the pocket. The bosses sit above the PCB edge, beside the
  nice!nano, and the frame's locating rim is cut back over them.
* **Above the PCB.** The pin axis is 1.9 mm above the PCB's top face (z = 6.3 mm), so the pocket can
  run past the wall without hitting the board. The magnets stay at PCB level.
* **Lead-in chamfer.** Each pocket has a 0.5 mm chamfer at its mouth so the pin finds the hole when
  you bring the halves together.
* **Fit.** Pockets are printed at 3.1 mm. Run a 3 mm drill through each one by hand before gluing.
  On the left, glue the pin in with epoxy or CA, using the right half to hold it square while the
  glue sets (wax the right half's pocket first). On the right the pin should slide in without play.
* **MX:** the nice!nano sits 1.6 mm from the join wall on the MX boards, so the pockets there are
  5.6 mm deep and the pins are 3 × 10 mm.

Dowel pins (ISO 8734 / DIN 6325, hardened) cost about $8 for a pack of 50 from McMaster-Carr or
Amazon, so the longer pins add about $2 to a build.

That gives the UHK / Dygma-style "click together" join. A mechanical alternative is a sliding
dovetail key printed separately. It's not modelled here, but it would replace the dowel holes.

## USB-C on the outer side edges

![USB-C socket in the left half's outer wall (3-row case)](img/case_usb_side.png)

When the halves are docked on the lower screen, the back edge sits against the hinge, so each half's
USB-C socket is in its **outer side wall** instead: the left half's on its left edge, the right half's
on its right edge (the mono has one, on its left edge). The nice!nano's own port still faces the back, so the socket is
an extension:

```
 side wall                           PCB tracks                           nice!nano
 USB-C socket ─ 4 wires ─ [usb_edge pads: 5V D- D+ GND] ═══════ [usb_nano pads] ─ 4 wires ─ USB-C plug ─┘
 (4-pin breakout)                                                                (short pigtail)
```

* **Parts per half:** a 4-pin USB-C socket breakout (receptacle on a ~10 mm board, pads for VBUS,
  D−, D+ and GND, **with 5.1 kΩ CC resistors on the board**, or a USB-C charger won't give it 5 V),
  and a USB-C plug with four solder wires (a bare solder-type plug, not an overmolded cable). Both are
  through-hole wire joints, no SMD soldering.
* **Where:** the breakout lies on the PCB top in the empty corner in front of the outer column, its
  receptacle through a 9.4 × 3.7 mm slot in the wall, with a 12.5 mm × 1.2 mm deep recess outside so a
  cable's overmold can seat the plug. Glue it down. The `usb_edge` pads are just inboard of it. The
  `usb_nano` pads sit behind the nice!nano, under its plug.
* **Power switch beside it:** the slide switch moved from the back edge to the same outer wall, just in
  front of the socket (toward the front edge), lever out through a slot, so both are reachable while
  docked. On the Choc boards the front-outer mounting hole moved 12 mm inboard to make room.
* **Controller moved:** the nice!nano and nice!view sit **9 mm further forward** than before, so the plug
  and its wires fit between the nano's port and the back wall. The status LEDs, battery pads, charge
  link and reset pads moved with them (see the configs).
* **USB signal quality:** the extension adds about 130 mm of D+/D− track and wire. That's fine for
  full-speed USB (12 Mbit/s, which is all the nRF52840 does): its edges are slow enough that the run
  is electrically short, and no impedance control is needed. Keep the wires short and twisted together.
* **Routing:** on the 3-row boards the D+/D−/5V run is laid in first, locked, up the outer edge and
  along the back behind the top row (`tools/prep_dsn.py`), because the autorouter couldn't fit it
  across the key field and still finish the rows.

## Charging both halves from one cable (split only)

Because USB 5 V is now on each PCB, the charge link carries **5 V**, not the battery rail. When the
halves are joined, a 2-pin magnetic pogo connector in the join wall links them, so plugging USB into
**either** half charges **both**, each with its own nice!nano charger.

```
 left half                                                           right half
 5V ─┬─▶|─┬─ PTC 0.2 A ─┬──────┐  pogo  ┌──────┬─ PTC 0.2 A ─┬─|◀─┬─ 5V
     └─|◀─┘   (1N5819)  TVS    │        │     TVS            └─▶|─┘
 GND ───────────────────┴──────┴(2 pins)┴──────┴──────────────────── GND
```

* **How it works:** each half has a Schottky diode out to the link and one back in. The plugged-in half
  drives the link through its "out" diode; the other half takes it through its "in" diode, so its
  nice!nano sees about 4.5 V on VBUS and charges its own cell as if it were plugged in. Each cell is
  charged by its own charger, at its own rate, and the two cells are never connected to each other.
* **Both plugged in:** the two diode drops in each direction make a ~0.6 V dead band, so two chargers
  at slightly different voltages don't push current into each other.
* **Unplugged:** the link is dead (0 V), so nothing drains either battery and the contacts are safe.
  This replaces the earlier battery-rail link, which splitkb's FAQ warns against.
* **Protection:** each PTC (0.2 A hold) trips if the exposed contacts get shorted, for example by a stray
  magnet or a paperclip, and resets once the short is removed.
* **ESD:** the pogo contacts are exposed whenever the halves are apart, so each half has a
  **P4KE6.8A TVS diode** (through-hole, DO-41) from the contact to GND. Its 5.8 V standoff sits above USB's
  5.25 V maximum, so it doesn't conduct in normal use. Fit it flat on the top side, band toward the pogo
  contact (the round pad, net LINK_B).
* **Power switches:** the link is on the USB side, so it charges a half whatever its power switch says,
  the same as plugging that half in.
* **Apart, on the desk:** each half charges from its own side socket.
* **Parts:** a generic 2-pin right-angle magnetic pogo pair (spring pins on the left, flat targets on
  the right; through-hole on every build), plus per half two Schottky diodes, a 0.2 A PTC and a
  P4KE6.8A TVS diode. On the THT build these are 1N5819 (DO-41) and a radial Bourns MF-R020, bent flat.
  On the SMT build they're B5819W (SOD-123) and a 1206 PTC placed by JLC.
  Pogo modules vary by vendor, so check the `chg_link` land pattern against the one you buy.
  The case has a 6.6 mm wide slot in each join wall for it, open at the top so the PCB drops in.

## Wired (USB) mode

* **Works out of the box.** ZMK enables USB HID on the central (the left half, or the mono), and the
  nice!nano's USB-C carries keyboard data as well as charge. When a USB host is connected, ZMK sends
  over USB; otherwise it uses Bluetooth. `&out OUT_TOG` on the BOARD layer (the key next to
  `BT_SEL 4`) switches between them by hand, for example to stay on Bluetooth while charging from a
  laptop port. NKRO works over USB too.
* **Port access:** the USB-C socket is in the **outer side wall** of each half (the left wall on the
  mono), so a cable fits while the board is docked (see "USB-C on the outer side edges" above).
* **Split caveat:** in stock ZMK only the left half talks USB. The right half still reaches the left
  over Bluetooth, even when the left is wired. So a wired split still needs the right half charged.
  Joined, the charge link keeps both halves topped up from the one cable. The mono has no such caveat.
* Plug the cable into the **left** half for wired typing. Plugging it into the right half only charges.

## Status LEDs instead of screens

![Status LEDs in the top frame](img/case_leds.png)

Each half can take **three 3 mm LEDs (red, green, blue) instead of the nice!view**. The THT boards
(`pcb/`, `pcb-mx/`) have pads for both. The SMT boards in `hotswap-smd/` don't have the LED
pads yet. **Fit one or the other on a half, never both,** because the LEDs share the display's pins.

* **Wiring:** the LEDs' cathodes go to GND, and each anode goes through a resistor to one display
  pin: red from CS (D1), green from MOSI (D2), blue from SCK (D3). Resistors: 680 Ω for red, 150 Ω
  for green and blue (axial DIN0204, mounted on the bottom like the diodes). The nRF52840's pins
  only source a few mA, so buy high-brightness diffused LEDs. Raise the values if they're too bright.
* **Fitting:** the LEDs sit just in front of the nice!view header. Seat them flat on the
  PCB. At 5.3 mm tall, their domes sit in 3.3 mm holes in the top frame, 0.3 mm under the top.
  Print the frame with `display = "leds"` (the `*_leds.stl` files) for the three holes instead of
  the window.
* **Firmware:** [zmk-rgbled-widget](https://github.com/caksoylar/zmk-rgbled-widget) (added to
  `config/west.yml`, `v0.3` branch to match ZMK). Add the `yoga_status_leds` shield, as the
  `*_leds` builds in `build.yaml` do. It blinks:
  * **Battery** at power-on: green (above 80%), yellow, red (below 20%), and red again when
    critical.
  * **Connection** at power-on and on each profile change: blue when connected, yellow when
    advertising, red when disconnected. On the right half, blue or red for the link to the left.
  * Optional: the active layer (cyan blinks, or a colour per layer) on the left half or the mono.
    Set `CONFIG_RGBLED_WIDGET_SHOW_LAYER_CHANGE` or `..._SHOW_LAYER_COLORS` in the `.conf`.
* **What you lose:** the always-on readout. The LEDs blink on events and stay dark otherwise, which
  saves power but means you don't see the layer or battery at a glance. A screen on the left and
  LEDs on the right also works: build `yoga_split_left` with `nice_view` and `yoga_split_right_leds`.
* **Cost:** about $1 of parts per half instead of a $17 nice!view.

## Electrical

* MCU: nice!nano v2 (or any Pro Micro-footprint nRF52840). Battery → MSK-12C02 switch → RAW.
  On the split boards, USB 5 V also goes to the charge link (above).
* Display: nice!view on the standard ZMK pins (CS = D1, MOSI = D2, SCK = D3), header order
  MOSI, SCK, VCC, GND, CS. Or, instead of the screen, three status LEDs on the same three pins
  (see above).
* **N-key rollover:** one diode per key, thumbs included, anode to the switch and cathode to the
  row (`col2row`), with no shared diodes and no shared matrix positions. `tools/check_matrix.py`
  checks every board, and the firmware sends NKRO HID reports.
* Matrix, split: rows D4–D8 (num, top, home, bottom, thumb), columns D21, D20, D19, D18, D15, D14
  (outer → inner), diodes col2row. The right half lists its columns inner → outer in firmware so
  matrix columns read left to right across the board.
* Matrix, monolithic: 54 keys packed into **6 rows (D4–D9) × 9 columns (D21, D20, D19, D18, D15,
  D14, D16, D10, D0)**. Left-half key *i* (row-major over 4 × 6, thumbs 24–26) goes to
  (i ÷ 9, i mod 9). The right half is the same, shifted down 3 rows. That uses all 18 Pro Micro
  GPIOs, with nothing spare.
