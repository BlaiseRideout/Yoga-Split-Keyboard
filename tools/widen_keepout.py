#!/usr/bin/env python3
"""Widen the MDBT50Q antenna keep-out on routed thin boards to Raytac's guidance: no copper on either layer
for 3.8 mm from the module's antenna end, 15 mm either side of its centre (tools/prep_dsn.py draws the
same area on new boards). Removes the stitching vias and GND track stubs that fall inside, refills the
zones and saves. Refuses if a signal track is in the way (re-route instead).
usage: python3 tools/widen_keepout.py board.kicad_pcb [...]      (KiCad's python)"""
import sys, math, pcbnew

HALF_W, DEPTH = 15.0, 3.8

def local(fp, x, y):
    a = fp.GetOrientation().AsRadians(); c, s = math.cos(a), math.sin(a); p = fp.GetPosition()
    return pcbnew.VECTOR2I(int(p.x + pcbnew.FromMM(x) * c + pcbnew.FromMM(y) * s),
                           int(p.y - pcbnew.FromMM(x) * s + pcbnew.FromMM(y) * c))

for path in sys.argv[1:]:
    b = pcbnew.LoadBoard(path)
    fp = [f for f in b.GetFootprints() if str(f.GetFPID().GetLibItemName()) == 'Raytac_MDBT50Q'][0]
    zone = [z for z in b.Zones() if z.GetIsRuleArea() and z.GetZoneName() == 'antenna_keepout'
            and z.GetLayerSet().Contains(pcbnew.B_Cu)][0]
    o = zone.Outline(); o.RemoveAllContours(); o.NewOutline()
    for x, y in ((-HALF_W, -7.75), (HALF_W, -7.75), (HALF_W, -7.75 + DEPTH), (-HALF_W, -7.75 + DEPTH)):
        q = local(fp, x, y); o.Append(q.x, q.y)
    poly = zone.Outline()
    removed = 0
    for t in list(b.GetTracks()):
        hit = poly.Collide(t.GetStart(), int(t.GetWidth() / 2)) or poly.Collide(t.GetEnd(), int(t.GetWidth() / 2))
        if not hit:
            continue
        if t.GetNetname() != 'GND':
            sys.exit(f'{path}: {t.GetNetname()} track inside the new keep-out, re-route instead')
        b.Remove(t); removed += 1
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(path)
    print(f'{path}: keep-out now {2 * HALF_W:g} x {DEPTH:g} mm, removed {removed} GND vias/tracks, zones refilled')
