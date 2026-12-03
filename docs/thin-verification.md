# Thin build: pre-fab verification

Checks run on the thin boards (`pcb-thin/`, PG1316S switches, on-board MDBT50Q-1MV2) before the first order, on
2026-11-29, against the 1.5u inner-thumb version. Everything here can be re-run; the commands are at the end.

## Summary

The boards themselves check out: 0 DRC errors and 0 unconnected pads on left, right and mono, every key
traced from its switch pads to the right place in the firmware's layout, the firmware builds for all three
boards, and the module, charger, ESD clamp, MOSFET, USB-C and slide switch are wired to their datasheet
pinouts. Nothing found would stop a first board from working.

Two things need a decision before ordering, both about parts rather than the design:

1. **JLC/LCSC has no MDBT50Q-1MV2 in stock** (C5118826: 0 on 2026-11-29, also 0 for the PCB-antenna
   MDBT50Q-P1MV2). Options: JLC's global sourcing (they buy it from DigiKey or Mouser, adds about a week
   and a handling fee), or buy two to four modules yourself and consign them to JLC.
2. **PG1316S switches are not stocked either** (C42372112 and the other listings: 0). This was already
   expected; they need consignment.

Fixed in this change: the gate pull-down is now 10 kΩ (was 100 kΩ), the antenna keep-out is wider and
matches Raytac's 3.8 mm, and every LCSC number in the thin BOM is filled in and checked. The JLC placement file
now has corrected rotations and origins for 10 parts (it would have reversed the LEDs and misplaced the
module and USB-C), and the USB-C shell slots match the maker's drawing.

## What was checked

### Design rules and connectivity

KiCad 7 DRC with each board's own rules (`.kicad_dru`): **0 errors, 0 unconnected pads, 0 footprint errors**
on all three boards. The remaining warnings are cosmetic: silkscreen clipped by pads or the board edge,
0.6 mm text below the 0.8 mm text-height setting, and "library not configured" notes on the generated
footprints. JLC ignores silkscreen that overlaps pads.

`tools/check_matrix.py`: one diode per key, anode on the switch, cathode on a row, no shared
positions: 21 / 21 / 42 keys OK.

### Netlist against the firmware (`tools/verify_thin.py`, new)

For every switch it follows: switch pad → column net, and through its own diode → row net → the module pad
on that net → the nRF52840 GPIO behind that pad (from KiCad's MDBT50Q-1MV2 symbol, an independent source)
→ the pro-micro pin `yoga_thin_mcu` maps to that GPIO → the row/column index in the `yoga3_*` shield → the
key in the matrix transform → that key's place in the physical layout. It then fits the PCB key positions
to the layout with one affine map. A swapped pin moves a key by a whole key width (residual about 100); the
boards come out at 2/100 u at worst, so **every key reports as the key it is**. I checked that the script does catch a swapped column
pin.

It also checks the fixed pads: VBUS, VDDH (RAW), VDD, D+/D−, crystal on P0.00/P0.01, SWDIO/SWDCLK, and the
status LEDs on P0.20/P0.22/P0.24, plus the parts each power net must join.

### Firmware build

Built locally with ZMK v0.3 (blaise's caps-word fork, Zephyr SDK 0.16.8): `yoga_thin_left`, `yoga_thin_right`
and `yoga_thin_mono` all build. From the generated devicetree and config:

* The pro-micro remap is applied as intended (rows P0.27/P0.04/P0.06/P0.08, columns P1.10/P1.11/P1.13/P1.15/
  P0.29/P0.31, mono adds P1.09/P0.17/P0.30).
* UART0 (whose default pins are P0.06/P0.08, two of the row pins) stays disabled, so it doesn't fight the matrix.
* **Regulators:** REG1 DC/DC on (`CONFIG_BOARD_ENABLE_DCDC`). Its inductor is inside the module, per the
  Raytac datasheet. REG0 DC/DC off (`CONFIG_BOARD_ENABLE_DCDC_HV` not set). That matters: **the REG0
  inductor (10 µH, DCCH to VDD) is not inside the module**, and this PCB doesn't have one, so REG0 must stay
  in LDO mode. The nice!nano firmware and the nice!nano bootloader both leave it off. Don't turn on
  `CONFIG_BOARD_ENABLE_DCDC_HV` for this board.
* **VDD voltage:** the nice!nano UF2 bootloader sets REGOUT0 to 3.3 V on its first boot (Adafruit bootloader,
  `boards/nice_nano/board.h`), so the status LEDs and GPIOs run at 3.3 V. Until then VDD is the chip's
  default 1.8 V, which is fine for flashing over SWD.
* LF clock: crystal (`K32SRC_XTAL`, 50 ppm), which matches the fitted 32.768 kHz crystal.

### Footprints against datasheets

| Part | Checked | Result |
|---|---|---|
| MDBT50Q-1MV2 | KiCad `RF_Module:Raytac_MDBT50Q` land pattern; every used pad against the KiCad symbol's pin names | OK |
| USB-C C168688 | pad order against the 16-pin USB-C standard (A1/B12, A4/B9 … B4/A9, A12/B1), from the nRFMicro footprint. The shell slots didn't match the maker's drawing (3.8 instead of 4.00 mm apart, 0.6 instead of 0.65 mm wide), so the front slots are now longer and both are 0.65 mm wide | fixed |
| TP4054 (SOT-23-5) | 1 CHRG, 2 GND, 3 BAT, 4 VCC, 5 PROG | OK |
| USBLC6-2SC6 | 1/6 D+, 3/4 D−, 2 GND, 5 VBUS | OK |
| AO3401A | 1 gate = VBUS, 2 source = RAW, 3 drain = switched cell | OK |
| B5819W, 1N4148W, SMF5.0A (SOD-123) | pad 1 = cathode on every diode; TVS cathode on the link | OK |
| MSK-12C02 slide switch | SHOU HAN land drawing: terminals at −2.25 / −0.75 / +2.25 mm, pegs Ø0.75 into 0.9 mm holes, body 1.4 mm high (under the 1.5 mm limit). Rated 50 mA, above the board's draw | OK |
| PTC MF-NSMF020-2 | 1206, 0.85 mm max thickness | OK |
| PG1316S | two open-source footprints agree (see `pg1316s.js`); no maker's drawing could be fetched | not re-checked |

### JLC placement (rotations and origins)

JLC places each part using its own LCSC (EasyEDA) footprint, whose zero rotation and origin don't always match
ours. For every placed part, I downloaded that footprint and fitted our pads to it by pad number. For
polarized parts I checked the polarity on the LCSC symbol: diodes have the cathode on pad 1 on both sides, and
LEDs vary (red C84256 has its cathode on pad 1, green and blue on pad 2, ours on pad 2). The corrections now
live in `tools/gen_fab.py` (`JLC`):

| Part | Rotation correction | Origin |
|---|---|---|
| MDBT50Q-1MV2 | none | **moved 1.70 mm** (LCSC's origin is the centre of the pads, ours the centre of the module) |
| USB-C C168688 | 180° | **moved 1.9 mm** toward the board edge |
| MSK-12C02 slide switch | 180° | — |
| TP4054, USBLC6-2SC6 (SOT-23-5/6) | 90° (LCSC's pins run along x, ours along y) | — |
| AO3401A (SOT-23) | 180° | — |
| LEDs (red, green, blue) | 180° (so the cathode lands on our cathode pad) | — |
| 32.768 kHz crystal | 180° (unpolarized) | — |
| SOD-123 diodes, 0805, 1206, PG1316S | none | — |

Without these, the module would have been placed 1.7 mm off and the USB-C 1.9 mm off and turned round. The
TP4054, USBLC6, AO3401A and switch would have been rotated wrongly, and all three LEDs would have been reversed.

`tools/check_jlc_placement.py` then simulates JLC's placement from the CPL: it puts each LCSC footprint where
the CPL says and measures how far its pads land from ours. All parts on all three boards land within
0.34 mm. The largest offset is the PG1316S contacts, where LCSC's land pattern differs slightly from ours. The
old CPL fails this check by 1.7 to 5.7 mm on ten parts. LCSC's MSK-12C02 footprint has its mounting tabs
0.5 mm off the maker's drawing (ours follows the drawing), so only its terminals are compared.

The same correction regenerated the SMT build's CPLs (`hotswap-smd/`). Their slide switch also needed the 180°.

### Power path (SPICE, `sim/thin_power_path.cir`)

USB plugged in, then pulled, with the cell at 4.2 / 3.7 / 3.3 / 3.0 V and a 6 mA load with 20 mA radio bursts:

* On USB, RAW (VDDH) is 4.81 V and the cell supplies nothing: the MOSFET is off. ✓
* When the cable is pulled, the board briefly runs through the MOSFET's body diode (RAW ≈ cell − 0.6 V) until
  VBUS has decayed far enough to turn the MOSFET on. With the 100 kΩ gate pull-down and the 4.7 µF VBUS
  capacitor, that took **80 to 250 ms or more**, and longer the lower the cell. With 10 kΩ it takes
  **8 to 13 ms**. The board keeps running either way (the nRF52840 runs down to 1.7 V), but a shorter dip is
  better, and the only cost is 0.5 mA from USB while plugged in. **Changed to 10 kΩ.**
* With a nearly flat cell (3.0 V), RAW dips to 2.4 V during that window, just under VDDH's 2.5 V minimum.
  ZMK reports such a cell as empty anyway.

### Charge link (SPICE, `sim/thin_charge_link.cir`)

USB on one half only, both chargers at 100 mA, the second over the pogo link through both PTC fuses:

| VBUS | Other half's charger input (fresh fuses, 0.6 Ω each) | after a recent trip (2.6 Ω each) |
|---|---|---|
| 5.0 V | 4.50 V | 4.10 V |
| 4.75 V (USB minimum) | 4.25 V | 3.85 V |

The TP4054 needs its input about 0.1 V above the cell to charge, so on a normal port the far half charges fully.
On a weak port or long cable it stops around 4.1 V (about 90 %). For an hour after a fuse has tripped it
charges only partly. That's acceptable, and plugging the far half in directly always works. A 0.35 A PTC
(MF-NSMF035, 0.3 Ω) would halve the drop if that ever matters.

### Antenna

The module sits flush with the back edge, antenna outward, with no copper under the antenna on either layer.
Raytac's guidance (datasheet §2.3) is a no-ground strip 3.8 mm deep across the antenna end, "as wide as you
can". The keep-out was 3.55 mm deep and only 1 mm wider than the module on each side. **It's now 3.8 mm deep
and 30 mm wide**: only ground pour and a few stitching vias were in the way, and no tracks.

### BOM and stock (JLC parts search, 2026-11-29)

| Part | LCSC | JLC stock |
|---|---|---|
| MDBT50Q-1MV2 | C5118826 | **0** (global sourcing or consign) |
| PG1316S | C42372112 | **0** (consign) |
| USB-C 16P mid-mount | C168688 | 371 |
| TP4054 | C32574 | 48,850 |
| USBLC6-2SC6 | C7519 | 40,195 |
| AO3401A | C15127 | 291,940 |
| B5819W | C8598 | 892,200 |
| 1N4148W | C81598 | 2.6 M |
| MSK-12C02 | C431540 | 164,780 |
| 32.768 kHz crystal | C32346 | 64,345 |
| SMF5.0A | C193402 | 425,500 |
| PTC 0.2 A 1206 | C185112 | 26,830 |
| JST ACH 2-pin header BM02B-ACHSS-GAN-ETF (added 2026-12-03) | C5118738 | 8,402 (extended) |
| 4.7 µF 0805 25 V X5R | C1779 | basic |
| 20 pF 0805 C0G | C1798 | basic |
| 0805 resistors 5.1k / 10k / 100k / 680R / 150R | C27834 / C17414 / C17407 / C17798 / C17471 | basic |
| 0805 LEDs red / green / blue | C84256 / C2297 / C84259 | in stock |

## Needs your judgment

1. **Module sourcing** (above). Global sourcing is the least work; consignment is cheaper if you're buying
   anyway.
2. **Mounting hole H5 is about 6 mm from the antenna keep-out** (brass heat-set insert plus steel screw). Metal
   that close can detune a chip antenna a little. Moving it 5 to 10 mm further from the module would mean
   changing the case too. I'd leave it for the first build and check the range.
3. **Placement rotations: now checked and corrected** (see *JLC placement* above). JLC's preview is
   still worth a glance when you order, but the CPL no longer relies on their engineers catching anything.
4. **The SWD header's VDD pin** is the regulator's output, not an input. Power the board from its cell or
   USB while flashing, and use the probe's VDD only as a voltage reference. Don't drive 3.3 V into it.
5. **No battery protection on the board.** Buy 403040 cells that have their own protection board (most do),
   and check the polarity of the ACH lead against the `+` mark before plugging in: nothing on the board
   survives a reversed cell.
6. **The 32.768 kHz crystal traces are 10 to 13 mm long**, with the load capacitors about 8 mm from the module.
   That should work, but it's longer than Nordic's layouts. If Bluetooth turns out unreliable on the first board, a
   firmware build with `CONFIG_CLOCK_CONTROL_NRF_K32SRC_RC=y` runs from the internal oscillator instead, so no
   board respin is needed.
7. **USB D+/D− run about 150 to 170 mm** (longer than the 115 mm `thin.md` estimated), with 2 to 6 vias and up to
   3.5 mm of length mismatch. That's still well inside what full-speed USB tolerates.
8. **Status LED brightness**: about 2 to 3 mA each at 3.3 V. Fine for indicator LEDs, but the blue one may be dim if
   its forward voltage is near the top of its range. Swap to 100 Ω if so.

## Re-running

    python3 tools/verify_thin.py                  # KiCad 7's python (pcbnew), plus kicad-symbols
    python3 tools/check_matrix.py pcb-thin/*/yoga_thin_*.kicad_pcb
    python3 tools/check_jlc_placement.py pcb-thin/left/yoga_thin_left.kicad_pcb pcb-thin/fab/yoga_thin_left   # needs easyeda.com
    ngspice -b sim/thin_power_path.cir
    ngspice -b sim/thin_charge_link.cir

DRC: open each board in KiCad 7 and run DRC, or `pcbnew.WriteDRCReport(board, path, pcbnew.EDA_UNITS_MILLIMETRES, True)`.
Firmware: the `yoga_thin_*` entries in `build.yaml` (GitHub Actions builds them on every push to `config/`).
