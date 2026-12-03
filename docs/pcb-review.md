# PCB review: grounding, clearances, EMI and manufacturability

A check of all twelve boards (THT and SMT, Choc and MX, left, right and mono) against common PCB
problems, done in November 2026 with KiCad 7's DRC and scripted checks. Fixes are in the boards
and Gerbers in this repo.

![Left THT board, front and back copper after the review](img/pcb_left_pour.png)

## What was wrong, and what changed

| Issue | Found | Fix |
|---|---|---|
| **Power traces at signal width** | The 0.4 mm "Power" net class never took effect: ergogen pins every net to the default class, and KiCad 7's Python API can't change the pattern. GND, RAW, BAT_P, VCC and the charge link were routed at 0.25 mm. | `tools/prep_dsn.py` now puts those nets in the Power class in the Freerouting input and the project file. All boards were re-routed: power is 0.4 mm. |
| **No ground plane** | Both layers had only tracks. Signals had no nearby return path, and nothing shielded the matrix lines. | New `tools/add_ground.py`: a GND pour on both layers (0.3 mm clearance, thermal reliefs) and GND stitching vias on a 6 mm grid wherever both pours are solid (about 180–220 per half, 350–430 on a mono). Isolated islands are removed. Applied to all twelve boards. |
| **Copper near the controller's antenna** | Nothing kept copper away from the nice!nano. Nice Keyboards' docs don't say which end its antenna is. | A no-pour area over the whole controller plus 2 mm, on both layers, so the antenna end is clear whichever end it is. The few tracks under the controller are unavoidable (they go to its pins) and are normal for Pro Micro boards. |
| **Dangling track stubs** | Freerouting left short dead-end stubs: 2–3 on some THT boards, 4–13 on the SMT boards. They're harmless, but they're small antennas and DRC warnings. | Removed by `add_ground.py`. |
| **Starved thermal reliefs** | Once poured, one or two GND pads per board (a battery pad, an LED cathode, the display GND or a pogo pin) only got one thermal spoke, because tracks were in the way. | Those pads connect solid to the pour. They're small, so they still solder easily. Every other GND pad keeps its thermal relief. |
| **No ESD protection on the exposed charge contacts** | The pogo contacts on the join face are bare whenever the halves are apart. | A P4KE10A TVS diode (THT, DO-41) from the contact to GND on every split half, THT and SMT (Nov 2026). See [design.md](design.md#charging-both-halves-from-one-cable-split-only). |
| **SMT boards' power traces** | The SMT boards had only been poured, not re-routed, so power stayed at 0.25 mm. | Re-routed with the rest when the 1.5u thumb and TVS were added: power is 0.4 mm on all boards now. |
| **Silkscreen overlap** | The nice!view pin labels overlapped the new status-LED outlines. | Labels moved to the other side of the header. LED labels raised to 0.8 mm text. |

## Checked and fine

* **DRC:** 0 errors and 0 unconnected pads on all twelve boards. The remaining warnings are cosmetic:
  silkscreen over pads (JLC clips it), the five 0.6 mm nice!view pin labels (under JLC's 0.8 mm guideline, but they only need to be roughly legible), and
  "footprint not in a library" (ergogen generates the footprints inline).
* **Clearances (JLC's 2-layer limits in brackets):** track to track 0.2 mm (0.127), pour to
  anything 0.3 mm, copper to board edge 0.5 mm (0.3), hole to hole 0.25 mm. Tracks 0.25 mm signal,
  0.4 mm power (0.127). Vias 0.6 / 0.3 mm, a 0.15 mm ring (0.13 min). THT pads 1.6 / 0.8 mm.
* **Current:** the most current anything carries is about 100 mA, while the controller charges the
  other half over the charge link. Even 0.25 mm of 1 oz copper carries about 0.7 A with a 10 °C rise.
  0.4 mm carries about 1 A. Voltage drop over the longest power track is under 5 mV.
* **EMI:** the board itself carries only slow signals. The key matrix is scanned at a few kHz with
  millisecond edges. USB, the radio and the battery charger all live on the nice!nano. With the
  pours and stitching, every matrix line now runs over or beside ground. There's nothing here
  that needs impedance control or filtering.
* **Decoupling:** none needed on this board. The nice!nano has its own regulator and capacitors, and
  the switches, diodes and LEDs don't need any.
* **Key matrix:** `tools/check_matrix.py` passes on all twelve: one diode per key, col2row, no shared
  positions. That's full n-key rollover.

## Support parts for the nice!nano

Checked against Nice Keyboards' nice!nano docs, splitkb's nice!nano FAQ and pinout, splitkb's
Halcyon battery board, and common open-source nice!nano boards (Corne, Sofle, Lily58 and Sweep
wireless builds). Those boards add only a power switch, a reset button and battery terminals,
because the nice!nano carries the rest.

| Part | On the nice!nano | On this board |
|---|---|---|
| LiPo charger | Yes, about 100 mA (a jumper raises it to about 500 mA for big cells) | — |
| 3.3 V regulator and decoupling | Yes. Its VCC pin supplies 3.3 V, switched off by a MOSFET from firmware | Nothing on VCC except the nice!view, which ZMK powers down |
| USB connector and its ESD protection | Yes | — |
| Power switch between battery and B+ | No, the docs recommend one | Yes (THT slide switch, SMT side switch) |
| Reset button | Pads only | Yes, pads or a tact switch |
| Battery connector | Pads only. The docs prefer a PCB connector with a switch over soldering to the nano | 3-row boards: a Molex PicoBlade 2-pin header in the front-outer corner, behind the switch. Other boards: battery pads |
| RAW pin | Battery input. The FAQ warns against boards that join RAW to VCC | RAW goes only to the power switch. VCC and RAW are separate |
| ESD on extra exposed contacts | — | TVS on the charge link (new) |
| Reverse-polarity protection | No | No. Splitkb's Halcyon battery board has it. Here, use cells with a protection board and check polarity once when soldering |

Nothing else is needed: no bulk capacitor, pull-ups or crystal (all on the nice!nano), and the key
matrix needs only its diodes. The status LEDs run from GPIOs, not VCC, so they don't draw power
when off.

## Known limits (not changed)

* **Battery polarity:** there's no reverse-polarity protection, and the nice!nano has none either.
  The silkscreen marks `+`, and on boards with pads the pouch cell's leads are soldered once. On the
  3-row boards' PicoBlade header, check each cell's plug polarity before plugging it in. Buy cells with a built-in
  protection board (most 402030 cells have one).
* **Antenna end:** unverified. The keep-out covers both ends to be safe. If Nice Keyboards confirms
  the end, the keep-out could shrink to that end only and the pour would grow a little.
* **Not run:** JLC's online DFM check, because quote pages can't be reached from this environment.
  Their Gerber viewer runs the same checks when you upload, so look at its report before paying.

## Re-running

```sh
python3 tools/prep_dsn.py build/ergogen/pcbs/left.kicad_pcb pcb/left/yoga_left.kicad_pcb left.dsn
java -jar freerouting-2.1.0.jar --gui.enabled=false -de left.dsn -do left.ses -mp 200
python3 tools/import_ses.py pcb/left/yoga_left.kicad_pcb left.ses left-drc.txt
python3 tools/add_ground.py pcb/left/yoga_left.kicad_pcb left-drc.txt   # pours, stitching, stubs, DRC
tools/export_gerbers.sh pcb/left/yoga_left.kicad_pcb pcb/gerbers/yoga_left-gerbers.zip
```
