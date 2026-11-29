#!/usr/bin/env python3
"""Simulate JLC's placement from our CPL and check it against our copper.
For every part in a board's CPL it downloads the LCSC part's footprint (the EasyEDA one JLC places with),
puts it where the CPL says (position = the LCSC footprint's origin, rotation counter-clockwise, top side) and
measures how far each of its pads lands from our pad with the same number. A wrong rotation or origin moves
pads by a millimetre or more; a good placement is within about 0.3 mm (land patterns differ slightly).
LEDs: LCSC numbers the cathode differently per part, so pads are matched by polarity (POLARITY below).
usage: python3 tools/check_jlc_placement.py pcb-thin/left/yoga_thin_left.kicad_pcb pcb-thin/fab/yoga_thin_left
(KiCad's python; needs network access to easyeda.com; downloads are cached in /tmp/easyeda-cache)"""
import sys, os, csv, json, math, subprocess, pcbnew

CACHE = '/tmp/easyeda-cache'
# our cathode pad is 2 on SMD_0805_LED; LCSC parts whose cathode is pad 1 get their pads swapped
POLARITY = {'C84256': {'1': '2', '2': '1'}}
# LCSC's MSK-12C02 footprint has its four mounting tabs 0.5 mm off the maker's drawing (ours follows the drawing);
# its three terminals and two pegs agree, so only those are compared
IGNORE = {'C431540': {'4'}}
ALIAS = {'A12B1': 'A1', 'B12A1': 'A1', 'A9B4': 'A4', 'B9A4': 'A4'}

def lcsc_pads(code):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, code + '.json')
    if not os.path.exists(f):
        subprocess.run(['curl', '-s', '-m', '30', '-o', f,
                        f'https://easyeda.com/api/products/{code}/components?version=6.4.19.5'], check=True)
    ds = json.load(open(f))['result']['packageDetail']['dataStr']
    ox, oy = float(ds['head']['x']), float(ds['head']['y'])
    out = []
    for s in ds['shape']:
        if s.startswith('PAD~'):
            p = s.split('~')
            n = POLARITY.get(code, {}).get(p[8], p[8])
            out.append((ALIAS.get(n, n), (float(p[2]) - ox) * 0.254, -(float(p[3]) - oy) * 0.254))   # y up
    return out

board, prefix = sys.argv[1:3]
b = pcbnew.LoadBoard(board)
ours = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNumber():
            q = p.GetPosition()
            ours.setdefault((fp.GetReference(), p.GetNumber()), []).append((pcbnew.ToMM(q.x), -pcbnew.ToMM(q.y)))
lcsc = {}
for row in csv.DictReader(open(prefix + '-bom.csv')):
    for d in row['Designator'].split(','):
        lcsc[d] = row['LCSC Part #'].rstrip('?')
worst_all, bad = 0, []
for row in csv.DictReader(open(prefix + '-cpl.csv')):
    ref = row['Designator']
    x, y, r = float(row['Mid X'][:-2]), float(row['Mid Y'][:-2]), math.radians(float(row['Rotation']))
    worst, n = 0, 0
    for num, px, py in lcsc_pads(lcsc[ref]):
        if (ref, num) not in ours or num in IGNORE.get(lcsc[ref], ()):
            continue
        gx, gy = x + px * math.cos(r) - py * math.sin(r), y + px * math.sin(r) + py * math.cos(r)
        d = min(math.hypot(gx - ox, gy - oy) for ox, oy in ours[(ref, num)])
        worst, n = max(worst, d), n + 1
    if n == 0 or worst > 0.5:
        bad.append(f'{ref} ({lcsc[ref]}): {n} pads matched, worst {worst:.2f} mm')
    worst_all = max(worst_all, worst)
print(f'{prefix}: worst pad offset {worst_all:.2f} mm' + (', PROBLEMS:\n  ' + '\n  '.join(bad) if bad else ', all parts OK'))
sys.exit(1 if bad else 0)
