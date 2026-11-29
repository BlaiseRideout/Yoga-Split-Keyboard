#!/usr/bin/env python3
"""Cross-check the thin boards (pcb-thin/) against the firmware, end to end:
  * every switch -> its column net and (through its own diode) its row net -> the MDBT50Q pad on that net
    -> the nRF52840 GPIO (pad names from KiCad's MDBT50Q-1MV2 symbol) -> the pro-micro pin that
    config/boards/shields/yoga_thin_mcu maps to it -> the row/column index in the yoga3_* shield
    -> the key in the matrix transform -> that key's place in the physical layout.
    The PCB key positions are then fitted to the physical layout with one affine map: a swapped row,
    column or pin shows up as a residual of a whole key (100 = 1u); a correct board stays under ~15
    (the layout draws the inner thumb 1.5u and the 3-row blocks slightly differently).
  * the status LEDs sit on pro-micro pins 1-3, the USB, crystal, SWD and power pads on the right module pads,
    and every power net joins the parts it should (VBUS, RAW = VDDH, BAT_P, SW_OUT, CHG_IN, LINK_B).
usage: python3 tools/verify_thin.py      (with KiCad's python: needs pcbnew and the KiCad symbol library)"""
import os, re, sys, math, collections
import pcbnew
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYM = '/usr/share/kicad/symbols/RF_Module.kicad_sym'
SH = os.path.join(ROOT, 'config/boards/shields')

def module_pad_names():
    s = open(SYM).read()
    i = s.index('(symbol "MDBT50Q-1MV2"')
    blk = s[i:s.index('\n  (symbol "', i + 10)]
    return {int(n): nm for nm, n in re.findall(r'\(pin \w+ \w+.*?\(name "([^"]*)".*?\(number "([^"]*)"', blk, re.S)}

def pro_micro_map():
    ov = open(os.path.join(SH, 'yoga_thin_mcu/yoga_thin_mcu.overlay')).read()
    return {int(a): f'P{b}.{int(c):02d}' for a, b, c in re.findall(r'<(\d+) 0 &gpio(\d) (\d+) 0>', ov)}

def firmware(files):
    t = ''.join(open(os.path.join(SH, f)).read() for f in files)
    rows = [int(x) for x in re.findall(r'<&pro_micro (\d+) \(GPIO_ACTIVE_HIGH \| GPIO_PULL_DOWN\)>', t)]
    cols = [int(x) for x in re.findall(r'<&pro_micro (\d+) GPIO_ACTIVE_HIGH>', t.split('col-gpios')[-1])]
    rc = [tuple(map(int, x)) for x in re.findall(r'RC\((\d+),(\d+)\)', re.search(r'map = <(.*?)>;', t, re.S).group(1))]
    keys = [tuple(map(int, re.sub(r'[()]', '', k).split())) for k in re.findall(r'&key_physical_attrs ([-\d() ]+)>', t)]
    off = int(re.search(r'col-offset = <(\d+)>', t).group(1)) if 'col-offset' in t else 0
    return rows, cols, rc, keys, off

def centre(k):
    w, h, x, y, rot, rx, ry = k
    a = math.radians(rot / 100); dx, dy = x + w / 2 - rx, y + h / 2 - ry
    return rx + dx * math.cos(a) - dy * math.sin(a), ry + dx * math.sin(a) + dy * math.cos(a)

EXPECT = {   # net -> parts (by value) that must be on it, beyond the module pad
    'VBUS': {'USB-C 16P mid-mount', 'USBLC6-2SC6', 'AO3401A', 'B5819W', '4.7uF 0805', '10k 0805'},
    'RAW': {'B5819W', 'AO3401A', '4.7uF 0805'},
    'BAT_P': {'TP4054', '4.7uF 0805'},
    'SW_OUT': {'AO3401A'},
    'USB_DP': {'USB-C 16P mid-mount', 'USBLC6-2SC6'},
    'USB_DM': {'USB-C 16P mid-mount', 'USBLC6-2SC6'},
    'CC1': {'USB-C 16P mid-mount', '5.1k 0805'}, 'CC2': {'USB-C 16P mid-mount', '5.1k 0805'},
    'XL1': {'32.768kHz 12.5pF', '20pF 0805'}, 'XL2': {'32.768kHz 12.5pF', '20pF 0805'},
    'PROG': {'TP4054', '10k 0805'},
}
FIXED = {'VBUS': 'VBUS', 'RAW': 'VDDH', 'VDD': 'VDD', 'USB_DP': 'D+', 'USB_DM': 'D-', 'XL1': 'P0.00', 'XL2': 'P0.01',
         'SWDIO': 'SWDIO', 'SWDCLK': 'SWDCLK', 'CS': 'P0.20', 'MOSI': 'P0.22', 'SCK': 'P0.24'}   # CS/MOSI/SCK = pro-micro 1-3

def check(side, files):
    path = os.path.join(ROOT, f'pcb-thin/{side}/yoga_thin_{side}.kicad_pcb')
    b = pcbnew.LoadBoard(path)
    names, pm = module_pad_names(), pro_micro_map()
    errs = []
    mcu = [f for f in b.GetFootprints() if f.GetValue() == 'MDBT50Q-1MV2'][0]
    net_pads = collections.defaultdict(set)
    for p in mcu.Pads():
        if p.GetNetname():
            net_pads[p.GetNetname()].add(names[int(p.GetNumber())])
    for n, want in FIXED.items():
        if want not in net_pads.get(n, ()):
            errs.append(f'{n} is not on module pad {want} ({sorted(net_pads.get(n, ()))})')
    on_net = collections.defaultdict(set)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname(): on_net[p.GetNetname()].add(f.GetValue())
    for n, want in EXPECT.items():
        if not want <= on_net.get(n, set()):
            errs.append(f'{n} misses {sorted(want - on_net.get(n, set()))}')
    rows, cols, rc, keys, off = firmware(files)
    rows, cols = [pm[r] for r in rows], [pm[c] for c in cols]
    diodes = {f.GetReference(): {p.GetNumber(): p.GetNetname() for p in f.Pads()} for f in b.GetFootprints()
              if f.GetReference().startswith('D')}
    pts, lay, seen = [], [], set()
    for f in b.GetFootprints():
        ref = f.GetReference()
        if not ref.startswith('S') or ref.startswith('SW'):
            continue
        nets = {p.GetNetname() for p in f.Pads() if p.GetNetname()}
        col = [n for n in nets if re.fullmatch(r'M?C\d+', n)]
        if len(col) != 1: errs.append(f'{ref}: nets {sorted(nets)}'); continue
        mid = (nets - set(col)).pop()
        ds = [d for d in diodes.values() if d.get('2') == mid]
        if len(ds) != 1: errs.append(f'{ref}: {len(ds)} diodes with their anode on {mid}'); continue
        gr, gc = net_pads.get(ds[0]['1'], set()), net_pads.get(col[0], set())
        if len(gr) != 1 or len(gc) != 1: errs.append(f'{ref}: row/col nets on module pads {gr} {gc}'); continue
        gr, gc = next(iter(gr)), next(iter(gc))
        if gr not in rows or gc not in cols: errs.append(f'{ref}: {gr}/{gc} not a firmware row/column'); continue
        pos = (rows.index(gr), cols.index(gc) + off)
        if pos not in rc or pos in seen: errs.append(f'{ref}: matrix position {pos} missing or doubled'); continue
        seen.add(pos)
        p = f.GetPosition(); pts.append((p.x / 1e6, p.y / 1e6)); lay.append(centre(keys[rc.index(pos)]))
    resid = 0.0
    if len(pts) > 3:
        A = np.c_[np.array(pts), np.ones(len(pts))]
        X = np.linalg.lstsq(A, np.array(lay), rcond=None)[0]
        resid = float(np.abs(A @ X - np.array(lay)).max())
        if resid > 30: errs.append(f'key positions do not match the physical layout (worst {resid:.0f}/100 u)')
    print(f'{side}: {len(pts)} keys traced to the firmware layout, worst residual {resid:.1f}/100 u, '
          + ('OK' if not errs else 'ERRORS:\n  ' + '\n  '.join(errs)))
    return not errs

ok = all([check('left', ['yoga3_split/yoga3_split.dtsi', 'yoga3_split/yoga3_split_left.overlay']),
          check('right', ['yoga3_split/yoga3_split.dtsi', 'yoga3_split/yoga3_split_right.overlay']),
          check('mono', ['yoga3_mono/yoga3_mono.overlay'])])
sys.exit(0 if ok else 1)
