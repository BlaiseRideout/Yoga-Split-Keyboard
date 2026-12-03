# Yoga Split Keyboard

A ZMK-powered, low-profile, wireless columnar keyboard that drops onto the lower screen of a
**Lenovo Yoga Book 9i Gen 9 (13IMU9)** in place of the bundled keyboard. It has the same
295.3 × 113 mm footprint and magnet pockets for docking. The Gen 8 (13IRU8) has the same keyboard
outline, and the 14" Gen 10 needs a bigger case ([compatible models](#compatible-models)).

![The assembled 3-row split docked on the Yoga Book 9i](docs/img/render_docked.png)

More renders of the assembled board, including the thin build, are in [docs/renders.md](docs/renders.md).

* **Layout (default):** 3 × 6 columnar keys plus 3 thumb keys per side (42 keys, Corne-style), with
  each half's key block angled 10° inward. Kailh Choc v1 at 18 × 17 mm spacing. Files:
  `ergogen-3row/`, `pcb-3row/`, `case/stl-3row/`, firmware `yoga3_*`
  ([details](docs/design.md#3-row-variant-angled-key-blocks-ergogen-3row-pcb-3row)).
* **4-row option:** the original 6 × 4 grid with a number row (54 keys), in `ergogen/`, `pcb/`,
  `case/stl/` and the `yoga_*` firmware. The [fit study](docs/design.md#fit-study-4-rows-fit) shows
  why it fits. The MX-spaced and SMT (hotswap) boards exist for the 4-row layout only so far.
* **Controller and display:** a nice!nano v2 with a nice!view in the centre gap of each half, or
  three cheap status LEDs instead of the screen ([details](docs/design.md#status-leds-instead-of-screens)).
  The monolithic version has one of each in the middle.
* **Two variants built from one ergogen config:**
  * **Split.** Two halves that join with 6 × 3 mm magnets and steel dowels for docking, or come
    apart for the desk.
  * **Monolithic.** One PCB and one controller, for comparison.
* **MX-spaced variant:** the same layout at 19.05 mm for Choc v2 / KS-33 switches with MX-stem
  keycaps also fits ([details](docs/design.md#mx-spaced-variant-ergogen-mx-pcb-mx-case-mx)). It uses
  the same firmware.
* **Wired or wireless:** USB-C on the left half (or the mono) works as a wired keyboard, with
  Bluetooth otherwise. `&out OUT_TOG` switches by hand ([details](docs/design.md#wired-usb-mode)).
* **One cable charges both halves** while they're joined, through a magnetic pogo link in the join
  wall ([how](docs/design.md#charging-both-halves-from-one-cable-split-only)).
* **Two PCB builds, THT and SMT:** all through-hole (default, no SMD soldering and no JLC assembly) or
  hotswap with JLC assembly (`hotswap-smd/`). Both are fully diode-per-key for n-key rollover.
* **Cost:** see [docs/cost-comparison.md](docs/cost-comparison.md). A first 3-row split build is about
  $300 through-hole, delivered to the US including tariffs ($319 for the 4-row, $400 for the 4-row
  hotswap).

## Compatible models

The keyboard is sized to the stock **Yoga Book 9 Bluetooth KB** and docks with magnets, so it fits a
laptop whose stock keyboard has the same outline and the same magnet positions.

| Model | Verdict | Evidence |
|---|---|---|
| **Yoga Book 9i Gen 9, 13" (13IMU9, type 83FF)** | **Compatible** (design target) | Stock KB 295.3 × 113 × 7.8 mm ([user guide](https://download.lenovo.com/pccbbs/pubs/yogabook_9_13imu9/user_guide/en/index.html)); laptop 299.1 × 203.9 × 15.95 mm ([PSREF](https://psref.lenovo.com/syspool/Sys/PDF/Yoga/Yoga_Book_9_13IMU9/Yoga_Book_9_13IMU9_Spec.PDF)) |
| **Yoga Book 9i Gen 8, 13" (13IRU8, type 82YQ)** | **Very likely compatible.** Same outline; magnet positions not yet checked on a Gen 8 | Stock KB is also 295.3 × 113 × 7.8 mm, 850 mAh, Bluetooth 5.2 (13IRU8 user guide, *Specifications*). Laptop body is the same 299.1 × 203.9 × 15.95 mm ([PSREF](https://psref.lenovo.com/syspool/Sys/PDF/Yoga/Yoga_Book_9_13IRU8/Yoga_Book_9_13IRU8_Spec.pdf)), with the same 13.3" 2.8K lower panel |
| **Yoga Book 9i Gen 10, 14" (14IAH10, type 83KJ)** | **Not a drop-in.** The same PCBs work in a bigger case (see below) | Stock KB is the *Yoga Book 9 14 Bluetooth KB*, **309.7 × 117.2 × 7.8 mm**, 1200 mAh, backlit ([user guide](https://download.lenovo.com/pccbbs/pubs/yoga_book_9_14_iah10/user_guide/en/index.html)); laptop 315.09 × 209.5 × 15.5 mm ([PSREF](https://psref.lenovo.com/syspool/Sys/PDF/Yoga/Yoga_Book_9_14IAH10/Yoga_Book_9_14IAH10_Spec.PDF)) |

There is no 13" Gen 10: Lenovo's Gen 10 Yoga Book 9i is 14" only. The Gen 9 stayed on sale alongside it.

**Gen 8 vs Gen 9 part numbers.** The stock keyboards are *not* the same FRU. The Gen 8 keyboard
is model 8253B, FRUs 5CB1L69921–5CB1L72127 depending on language (US: 5CB1L72119), listed for the
82YQ only ([ASK database](https://sharktastica.co.uk/keyboard-directory/NY1ejkzY)). The Gen 9 US
keyboard is 5CB1N97012, listed for the 83FF only ([parts listing](https://notebookparts.com/products/new-genuine-external-keyboard-for-lenovo-yoga-book-9-5cb1n97012)).
The obvious difference is the Gen 9's Copilot key. Both have the same name and the same published
dimensions, battery and Bluetooth spec, and the chassis is unchanged, so the magnets are probably in
the same places. No shared part number confirms it, though, so treat the Gen 8 as "very likely"
until someone maps a Gen 8 keyboard's magnets (viewing film or `kbdock-test.sh`, see
[docking](docs/design.md#docking)) and they match the Gen 9's.

### Using the 14" Gen 10 with the same PCBs

Yes, this works. The 14" bay is **14.4 mm wider and 4.2 mm deeper** (309.7 × 117.2 against
295.3 × 113 mm). The 13" PCBs and key layout can stay exactly as they are, inside a case grown to the
14" outline:

* **PCBs and firmware:** unchanged. Use the same Gerbers and ZMK shields.
* **Case:** only the outer envelope changes. The case cavity is cut from the PCB outline
  (`case/outlines/pcb_*.dxf`), and the walls are "envelope minus cavity". So the walls grow by about
  7.2 mm at each outer end and 2.1 mm front and back, with the keys still centred. Don't just change
  `board_w`/`board_h` in `ergogen/config.yaml`, because the PCB outline is derived from them and the
  boards would grow too. Instead, export a 309.7 × 117.2 mm (R6) `envelope*.dxf` with the split
  still at the centre, and keep the existing `pcb_*.dxf`. The wider end walls can be hollowed or
  pocketed to save material.
* **Docking magnets:** these must be **re-mapped on a Gen 10 keyboard**. The bay is bigger, the
  keyboard docks in two positions (near the hinge and at the front edge), and the 14" panel is
  taller, so the 13" magnet pockets won't line up. The detection is the same on both laptops
  (embedded-controller field `BKBD` over WMI, no Bluetooth identity check), so once the magnets
  match the stock field, the Gen 10 should treat it as its own keyboard.
* **Spacer or adapter frame around a 13" case:** possible as a test, such as a 7.2 mm printed
  collar that clips around the 13" case, but the docking magnets still have to sit at the Gen 10
  positions. That means pockets in the collar *and* in the case floor, which is more work than
  printing a 14" case. A one-piece 14" case is the better build.
* **Folio pocket:** the 14" stock keyboard is also 7.8 mm thick, so the same thickness limits apply.

## Repository layout

| Path | What |
|---|---|
| `ergogen/config.yaml`, `ergogen/footprints/` | Source of truth for key positions, outlines and all three PCBs (ergogen 4.2.1, KiCad 5 template) |
| `pcb/{left,right,mono}/` | KiCad boards (KiCad 7 format, opens in 7, 8 and 9), placed and autorouted with Freerouting |
| `pcb/gerbers/` | Gerber + drill zips, ready to upload to JLCPCB |
| `ergogen-mx/`, `pcb-mx/` | The MX-spaced (19.05 mm) variant: config, boards, Gerbers. `ergogen-mx/footprints` links to `ergogen/footprints` |
| `ergogen-3row/`, `pcb-3row/`, `case/stl-3row/` | **Default layout.** 3-row: 3 × 6 + 3 per half, key blocks angled 10° inward ([details](docs/design.md#3-row-variant-angled-key-blocks-ergogen-3row-pcb-3row)). Config generated by `tools/make_3row.py`, firmware `yoga3_*` shields |
| `hotswap-smd/` | SMT build: hotswap sockets and SMD parts placed by JLC. Its ergogen configs, KiCad boards, Gerbers, and JLC BOM/CPL (`fab/`), for Choc and MX |
| `ergogen-thin/`, `pcb-thin/`, `case/case_thin.scad`, `case/stl-thin/` | **Thin build**, 7.8 mm to the key tops like the stock keyboard, with a flat top, the caps 1.7 mm proud and the nRF52840 on the PCB instead of a nice!nano: the 3-row layout with Kailh PG1316S scissor-style switches, all parts SMD and machine-assembled, status LEDs instead of the nice!view ([details](docs/thin.md)). Config generated by `tools/make_thin.py` |
| `case/case.scad`, `case/outlines/`, `case/stl/` | Parametric OpenSCAD case, its DXF inputs, and exported STLs (tray and frame for left, right and mono). `-D 'spacing="mx"'` builds the MX variant from `case/outlines-mx/` into `case/stl-mx/` |
| `case/stl*/frame_*_leds.stl` | Top frames with three status-LED holes instead of the nice!view window (`-D 'display="leds"'`) |
| `config/`, `build.yaml` | ZMK user config: shields `yoga_split_left/right` and `yoga_mono`, plus blaise's Cannonkeys Link keymap ported to 54 keys (home row mods, NUM/NAV/FUN/MOUSE/BOARD layers; `tools/port_link_keymap.py`) and build matrix. Builds against the same `caps-word-v0.3` ZMK fork as the Link. `.github/workflows/build-zmk.yml` builds the firmware on push |
| `docs/` | [Design notes and assumptions](docs/design.md), [cost comparison](docs/cost-comparison.md), [PCB review](docs/pcb-review.md), renders |
| `tools/` | Helper scripts: board prep / DSN export, ZMK generation from ergogen points, fab CSVs. `tools/render/` makes the [photoreal renders](docs/renders.md) with Blender |

## Status

| Part | State |
|---|---|
| Fit study and layout | Done |
| PCB schematic / netlist and placement (left, right, mono; Choc and MX) | Done |
| PCB routing | Done with Freerouting 2.1. All six boards are 100% routed with 0 DRC errors (only cosmetic silkscreen warnings). GND pours on both layers with stitching vias, 0.25 mm signal / 0.4 mm power tracks. See the [PCB review](docs/pcb-review.md) |
| Gerbers | Done (`pcb/gerbers/`, `pcb-mx/gerbers/`), untested at a fab |
| Case | Done, but untested on a printer |
| Docking magnet positions | **Assumed.** The laptop's EC detects the keyboard magnetically (two positions, no Bluetooth check), so the magnets have to match the stock ones. Map them with viewing film or the dotfiles' `kbdock-test.sh` (see [docs/design.md](docs/design.md#docking)) |
| ZMK firmware | Written, and built by the workflow in CI |

## Regenerating

```sh
npm i -g ergogen@4.2.1
ergogen ergogen -o build/ergogen -d          # PCBs + outlines + points
cp build/ergogen/points/points.yaml tools/   # then:
python3 tools/gen_zmk.py                     # ZMK shields from the key positions
cp build/ergogen/outlines/*.dxf case/outlines/
openscad -D 'variant="left"' -D 'part="tray"' -o case/stl/tray_left.stl case/case.scad
# KiCad python: upgrade the board, set rules, export a DSN for Freerouting
python3 tools/prep_dsn.py build/ergogen/pcbs/left.kicad_pcb pcb/left/yoga_left.kicad_pcb left.dsn
java -jar freerouting-2.1.0.jar --gui.enabled=false -de left.dsn -do left.ses -mp 200
python3 tools/import_ses.py pcb/left/yoga_left.kicad_pcb left.ses left-drc.txt   # adds tracks, runs DRC
python3 tools/add_ground.py pcb/left/yoga_left.kicad_pcb left-drc.txt        # GND pours, stitching vias, DRC
tools/export_gerbers.sh pcb/left/yoga_left.kicad_pcb pcb/gerbers/yoga_left-gerbers.zip
python3 tools/check_matrix.py pcb/*/*.kicad_pcb                 # one diode per key, col2row (NKRO)
# SMT build only: python3 tools/gen_fab.py hotswap-smd/pcb/left/yoga_left.kicad_pcb hotswap-smd/pcb/fab/yoga_left
# MX variant: same steps with ergogen-mx -> build/ergogen-mx, pcb-mx/, case/outlines-mx, -D 'spacing="mx"'
```

## Build notes

1. Order the PCBs at **1.2 mm** thickness. That's what the case stack-up assumes. For the default
   3-row build, use the Gerbers in `pcb-3row/gerbers/`, print `case/stl-3row/`, and flash the
   `yoga3_split_left` / `yoga3_split_right` (or `yoga3_mono`) firmware.
2. THT (default, all through-hole): fit the 1N4148 diodes first, with their bodies flat on the
   **bottom**, the banded end on the square pad. Solder them from the top and trim the leads flush,
   because the gap under the PCB is 2.2 mm. Then fit the switches from the top and solder them from
   the bottom, trimming their pins too. Bend the PTC flat before you solder it. The controller,
   display, battery connector (PicoBlade, in the front-outer corner on the 3-row boards), power switch, pogo connector, the two 1N5819 diodes and the P4KE6.8A TVS diode
   (all lying flat, TVS band on the round pad) go on the **top**. Wire the side-wall USB-C socket
   breakout and the nice!nano's plug pigtail to their 4-pad footprints (`usb_edge`, `usb_nano`). The 1.5u inner thumb switch sits turned 90° on purpose.
   SMT (`hotswap-smd/`): JLC places the sockets and diodes on the bottom, and the switches
   push in from the top. Solder the TVS diode, pogo pair and USB-C wiring by hand, as on the THT build.
3. Mount the nice!nano with its components facing the PCB, matching the silkscreen labels. Solder
   it directly, without tall sockets, so the nice!view on top sits flush with the top frame.
   For status LEDs instead of a nice!view, fit the three 3 mm LEDs flat on the PCB (flat side and
   short lead on the square pad) and their resistors on the bottom, and leave the display header empty.
4. Press M2 heat-set inserts into the tray standoffs, and screw the PCB down from the top with
   M2 × 4 low-head screws.
5. Fit the magnetic pogo connector on the split edge of each half: spring pins on the left, flat
   targets on the right. Before closing the case, check both pins line up and that GND matches GND.
6. Glue the docking magnets into the pockets you mapped, and the joining magnets into the split
   faces. Ream the dowel pockets with a 3 mm drill, then glue the 3 × 12 mm dowel pins into the left
   half only ([details](docs/design.md#split-joining)).
