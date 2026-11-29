#!/usr/bin/env python3
"""One-off patch (kept for the record): move the nice!nano builds' USB-C to the outer edges.

Each half gets a wire-lead USB-C socket in its outer wall and a short USB-C plug pigtail into the
nice!nano; both solder to 4-pad footprints (usb_wire_pads) joined by PCB tracks. That puts USB 5 V on the
PCB, so the charge link carries 5 V (1N5819 out, 1N5819 in, PTC, TVS) instead of tying the cells together.
The nice!nano and nice!view move 9 mm forward to make room for the plug behind the nano's port, and the
status LEDs, their resistors, the battery pads and the reset pads move with them.
Positions were tuned by hand after this ran (battery, charge link, fuse and MX reset pads moved
clear of the shifted controller), so re-running it on an unpatched config is only a starting point.
usage: edge_usb.py   (edits ergogen/, ergogen-mx/, hotswap-smd/ergogen*/ config.yaml in place)"""
import re

def section(s, name):
    i = s.index(f'\n  {name}:\n    template')
    j = s.find('\n  ', i + 5)
    while j != -1 and s[j + 3] == ' ':
        j = s.find('\n  ', j + 1)
    return i, (j if j != -1 else len(s))

def block(sec, name):
    m = re.search(rf'\n      {name}:[^\n]*\n((?:        [^\n]*\n)+)', sec)
    return m

def set_shift(sec, name, x=None, y=None, rot=None):
    m = block(sec, name)
    if not m: return sec
    b = m.group(0)
    def f(mm):
        xs, ys = mm.group(1), mm.group(2)
        return f'shift: [{x if x is not None else xs}, {y if y is not None else ys}]'
    nb = re.sub(r'shift: \[([-\d.]+), ([-\d.]+)\]', f, b, 1)
    return sec.replace(b, nb, 1)

def set_params(sec, name, old, new):
    m = block(sec, name)
    if not m: return sec
    b = m.group(0); assert old in b, (name, old)
    return sec.replace(b, b.replace(old, new), 1)

def drop(sec, name):
    m = block(sec, name)
    return sec.replace(m.group(0), '\n', 1) if m else sec

def add_after(sec, name, text):
    m = block(sec, name); assert m, name
    return sec.replace(m.group(0), m.group(0) + text, 1)

DY = -9
def fmt(v): return f'{v:g}'

def patch(path, cx, smt, ys):
    """ys: new y for led (3 mm LEDs), led resistors, battery pads; reset (x, y) for left and mono"""
    s = open(path).read()
    if 'usb_edge' in s:
        print(path, 'already patched'); return
    m2 = lambda x: round(2 * cx - x, 3)
    for side in ('left', 'right', 'mono'):
        i, j = section(s, side); sec = s[i:j]
        def gx(name):
            return float(re.search(r'shift: \[([-\d.]+),', block(sec, name).group(0)).group(1))
        def gy(name):
            return float(re.search(r'shift: \[[-\d.]+, ([-\d.]+)\]', block(sec, name).group(0)).group(1))
        nx = gx('mcu'); ny = gy('mcu')
        sec = set_shift(sec, 'mcu', y=fmt(ny + DY))
        sec = set_shift(sec, 'display', y=fmt(gy('display') + DY))
        for c in 'rgb':
            sec = set_shift(sec, f'led_{c}', y=fmt(ys['led']))
            sec = set_shift(sec, f'led_{c}_res', y=fmt(ys['res']))
        sec = set_shift(sec, 'battery', y=fmt(ys['bat']))
        if ys.get('reset'):
            rx, ry = ys['reset'][side]
            sec = set_shift(sec, 'reset', x=fmt(rx), y=fmt(ry))
        ex = -1.5 if side != 'right' else m2(-1.5)
        pads = (f'      usb_edge:   # wire-lead USB-C socket in the outer wall\n'
                f'        what: usb_wire_pads\n        adjust: {{shift: [{fmt(ex)}, {ys["edge_y"]}], rotate: 90}}\n'
                f'        params: {{designator: J, label: USB-C}}\n'
                f'      usb_nano:   # USB-C plug pigtail into the nice!nano\n'
                f'        what: usb_wire_pads\n        adjust: {{shift: [{fmt(nx)}, {fmt(ny + DY + 17.5 + ys["plug"])}], rotate: 0}}\n'
                f'        params: {{designator: J, label: nano}}\n')
        if side != 'mono':
            # 5 V charge link: this half's USB 5 V out through one Schottky, the other half's in through another
            fx = gx('chg_res'); fy = gy('chg_res')
            dx = -2.8 if side == 'left' else 2.8
            sec = set_params(sec, 'chg_fuse', 'from: BAT_P, to: LINK_F', 'from: LINK_F, to: LINK_B')
            sec = re.sub(r'PTC MF-R010 0\.1A hold', 'PTC MF-R020 0.2A hold', sec)
            sec = re.sub(r'PTC 0\.1A hold 1206', 'PTC 0.2A hold 1206', sec)
            sec = re.sub(r'P4KE10A TVS, DO-41', 'P4KE6.8A TVS, DO-41', sec)
            sec = sec.replace('(P4KE10A, DO-41, 8.55 V standoff)', '(P4KE6.8A, DO-41, 5.8 V standoff)')
            sec = drop(sec, 'chg_res')
            if smt:
                ds = (f'      chg_dout:   # 5 V out to the link (Schottky, SOD-123, bottom)\n'
                      f'        what: diode_sod123\n        adjust: {{shift: [{fmt(fx)}, {fmt(fy)}], rotate: 90}}\n'
                      f'        params: {{side: B, from: VBUS, to: LINK_F, value: B5819W}}\n'
                      f'      chg_din:    # 5 V in from the link, into the nice!nano through its pigtail\n'
                      f'        what: diode_sod123\n        adjust: {{shift: [{fmt(fx + dx)}, {fmt(fy)}], rotate: 90}}\n'
                      f'        params: {{side: B, from: LINK_F, to: VBUS, value: B5819W}}\n')
            else:
                ds = (f'      chg_dout:   # 5 V out to the link (1N5819 Schottky, DO-41, band to LINK_F)\n'
                      f'        what: tht2\n        adjust: {{shift: [{fmt(fx)}, {fmt(fy)}], rotate: 90}}\n'
                      f'        params: {{designator: D, from: VBUS, to: LINK_F, pitch: 10.16, drill: 1.0, value: "1N5819, DO-41, band to LINK"}}\n'
                      f'      chg_din:    # 5 V in from the link, into the nice!nano through its pigtail (band to VBUS)\n'
                      f'        what: tht2\n        adjust: {{shift: [{fmt(fx + dx)}, {fmt(fy)}], rotate: 90}}\n'
                      f'        params: {{designator: D, from: LINK_F, to: VBUS, pitch: 10.16, drill: 1.0, value: "1N5819, DO-41, band to 5V"}}\n')
            pads += ds
        sec = add_after(sec, 'display', pads)
        s = s[:i] + sec + s[j:]
    open(path, 'w').write(s)
    print(path, 'patched')

CHOC = dict(led=19.8, res=12, bat=26.0, edge_y=-16, plug=4.5,
            reset={'left': (101.5, 28), 'right': (160.5, 28), 'mono': (118, 28)})
MX = dict(led=21.8, res=14, bat=27.4, edge_y=-15.5, plug=4.5, reset=None)
patch('ergogen/config.yaml', 131, False, CHOC)
patch('ergogen-mx/config.yaml', 131.15, False, MX)
patch('hotswap-smd/ergogen/config.yaml', 131, True, CHOC)
patch('hotswap-smd/ergogen-mx/config.yaml', 131.15, True, MX)
