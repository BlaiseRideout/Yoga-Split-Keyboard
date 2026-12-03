# Renders of the assembled keyboard

Photoreal-style renders of two builds, made in Blender 4.2 (Cycles) by `tools/render/render.sh` from
the real design files rather than drawn by hand:

* **Default build:** the 3-row split, Kailh Choc v1 tactile switches, a nice!nano v2 with a nice!view
  on each half, USB-C and the power switch on the outer side walls. 12.7 mm to the key tops.
* **[Thin build](#thin-build):** the same layout with Kailh PG1316S switches, the nRF52840 module on
  the PCB, status LEDs and a flat top. 7.8 mm to the key tops, the stock keyboard's thickness.

## Default build

![Docked on the Yoga Book 9i](img/render_docked.png)

![Front view, docked](img/render_docked_front.png)

![Top view, halves joined](img/render_top.png)

![Halves apart for desk use](img/render_apart.png)

![Split join: dowel pins, magnets and the pogo charge link](img/render_join.png)

![Outer side wall: USB-C and power switch](img/render_closeup.png)

![Exploded view of the left half](img/render_exploded.png)

![Cutaway with the top frame off: side USB-C socket, its wires to the edge pads, and the nice!nano](img/render_usb_path.png)

![USB-C pigtail: a bare solder-type plug in the nice!nano's port, its four wires looped back under it to the usb_nano pads](img/render_pigtail.png)

![Cutaway of the battery corner: the cell's leads soldered to its protection board and plugged into the PicoBlade header](img/render_battery.png)

## Thin build

![Thin build docked on the Yoga Book 9i](img/render_thin_docked.png)

![Thin build, front view, docked](img/render_thin_docked_front.png)

![Thin build, top view](img/render_thin_top.png)

![Thin build, halves apart](img/render_thin_apart.png)

![Thin build, split join: 4 mm magnets, 2 mm dowels and the pogo pair](img/render_thin_join.png)

![Thin build, outer edge: mid-mount USB-C in its notch and the slide switch](img/render_thin_closeup.png)

![Thin build, exploded: 403040 cell in the PCB notch with its lead plugged in, PCB with the MDBT50Q module, plate, caps](img/render_thin_exploded.png)

![Thin build, cutaway of the battery corner: the cell's lead over the notch edge into the JST ACH header](img/render_thin_battery.png)

## What comes from the design files

The thin build uses the same sources from `case/stl-thin/`, `case/outlines-thin/` and
`pcb-thin/`, with the stack-up from [thin.md](thin.md#stack-up) (PCB top 3.6 mm, plate top 6.1 mm,
key tops 7.8 mm) and the 403040 cell where `case/case_thin.scad` puts it.


| Part | Source |
|---|---|
| Case tray and top frame | `case/stl-3row/tray_*.stl`, `frame_*.stl`, exactly as exported (rounded edges, USB-C and switch slots, join magnets, dowel pockets) |
| PCB outline | `case/outlines-3row/pcb_*.dxf`, extruded to 1.2 mm with the M2 holes |
| PCB surface | Copper, mask and silkscreen of `pcb-3row/*/yoga_3row_*.kicad_pcb`, plotted per layer by `kicad-cli` and turned into colour, roughness, metal and height maps (`tools/render/pcbtex.py`) |
| Switch, diode, controller, display, USB-C breakout, power switch, pogo, screw positions | The footprint positions and rotations in the KiCad boards |
| Keycap positions, sizes and angles | `tools/points-3row.yaml` (ergogen), including the 1.5u vertical inner thumb |
| Legends | The BASE layer of `config/yoga3_split.keymap` |
| Stack-up heights | The stack-up table in [design.md](design.md#stack-up-z-from-the-laptop-screen-up): PCB top 4.4 mm, frame top 10.0 mm, keycap tops ~12.7 mm |

## What is assumed

* **Colours and materials:** dyed-black MJF nylon case, black solder mask, light PBT MBK-style caps with
  dark modifiers and a teal thumb key, Choc tactile (brown-stem) switches. The Yoga Book is a simple
  Tidal Teal model at its published size (299.1 × 204.4 × 7.95 mm per half), not Lenovo's CAD.
* **Component bodies are simplified models** at their datasheet sizes (Choc v1 housing, nice!nano,
  nice!view, 4-pin USB-C breakout, OS102011MA1Q, DO-35/DO-41 diodes, 2-pin magnetic pogo). The
  USB-C pigtail is drawn as a bare solder-type plug with a small solder tab (about 9 × 4.4 mm) and
  26 AWG wires; the radial PTC is drawn bent flat, since standing up it would hit the top frame.
* **Battery:** a 35 × 25 × 3.8 mm pouch cell (402535 class) in the front-outer corner under the
  frame, its leads soldered to the cell's protection board and crimped into a PicoBlade plug in the
  `BT1` header beside it (see [design.md](design.md#3-row-variant-angled-key-blocks-ergogen-3row-pcb-3row)).
  The thin build's 403040 cell has a pre-crimped JST ACH lead spliced on, drawn as two AWG 30 wires
  from its sealed end to the 1.4 mm-tall plug in `BT1` (see [thin.md](thin.md)).
* **Thin build parts** (PG1316S body, caps at 16.05 × 16.25 mm and the 1.5U inner thumb cap at 16.05 × 25.5 mm, MDBT50Q-1MV2, mid-mount USB-C,
  MSK-12C02, SOD-123 and 0805 parts) are simplified bodies at their datasheet sizes. The three status
  LEDs are drawn lit red, green and blue.
* Screen contents are made-up desktop images; the nice!view shows a mock ZMK status screen.

## Re-rendering

```sh
# Blender 4.2 LTS, KiCad 7 (kicad-cli), OpenSCAD, Python 3 with Pillow, numpy and cairosvg
BLENDER=/path/to/blender tools/render/render.sh              # all shots, 1920 x 1200, 128 samples
SAMPLES=32 RES="1200 750" tools/render/render.sh closeup     # one quick preview
```

`BUILD=thin tools/render/render.sh` renders the thin build instead (`render_thin_<shot>.png`).
Output lands in `build/render/out/`. Each shot takes about 5–10 minutes on 4 CPU cores. Shots:
`docked`, `docked_front`, `top`, `closeup`, `apart`, `join`, `exploded`, and the cutaways `battery`
(both builds), `usb_path` and `pigtail` (default build). `CABLE=1` plugs a USB-C
cable into the close-up.
