#!/bin/bash
# Photoreal renders of the assembled 3-row split keyboard (Blender Cycles).
# usage: tools/render/render.sh [shot ...]     shots: docked docked_front top closeup apart join exploded (cutaways: battery usb_path pigtail)
#        BUILD=thin tools/render/render.sh ...  renders the thin PG1316S build instead (files render_thin_<shot>.png)
# env:   BLENDER=/path/to/blender (4.2 LTS)  SAMPLES=128  RES="1920 1200"  RENDER_WORK=build/render
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$HERE/../.." && pwd)"
W="${RENDER_WORK:-$REPO/build/render}"; export RENDER_WORK="$W"
BLENDER="${BLENDER:-blender}"
mkdir -p "$W/svg" "$W/tex" "$W/stl" "$W/out"
python3 "$HERE/pcbtex.py"            # KiCad layers -> PCB colour/roughness/metal/height textures (needs kicad-cli 7, cairosvg)
python3 "$HERE/screens.py"           # laptop screen and nice!view images
for s in left right; do
  openscad -q -D "side=\"$s\"" -o "$W/stl/pcb_$s.stl" "$HERE/pcb.scad"
  openscad -q -D "side=\"$s\"" -D 'build="thin"' -o "$W/stl/thin_pcb_$s.stl" "$HERE/pcb.scad"
done
for shot in ${@:-docked docked_front top closeup apart join exploded}; do
  LIGHT_K=0.05 WORLD_K=0.12 "$BLENDER" -b -P "$HERE/scene.py" -- "$shot" "$W/out/render_${BUILD:+${BUILD}_}$shot.png" "${SAMPLES:-128}" ${RES:-1920 1200}
done
