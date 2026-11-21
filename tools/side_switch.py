#!/usr/bin/env python3
"""One-off patch (kept for the record): move the power switch to the outer side edge, beside the
side USB-C socket, so both are reachable while the keyboard is docked. The lever points out of the
outer wall; the left half's (and the mono's) switch is on the left edge, the right half's on the right.
On the Choc boards the front-left mounting hole moves 12 mm inboard to make room.
The switch y was then set by hand so the lever lines up between the THT and SMD boards: Choc -28 on
both halves; MX -26.4 (left, mono) and -24.4 (right), with the MX side USB-C moved to y -14.5.
usage: side_switch.py   (edits ergogen/, ergogen-mx/, hotswap-smd/ergogen*/ config.yaml in place)"""
import re
# (config, centre x, THT?, switch y, PCB outer-edge x)
CFG = [('ergogen/config.yaml', 131, True, -29, -14.15), ('ergogen-mx/config.yaml', 131.15, True, -27.4, -14.0),
       ('hotswap-smd/ergogen/config.yaml', 131, False, -29, -14.15),
       ('hotswap-smd/ergogen-mx/config.yaml', 131.15, False, -27.4, -14.0)]
for path, cx, tht, y, edge in CFG:
    s = open(path).read()
    inset = 5.2 if tht else 4.65          # lever-pin row (THT) / body centre (SMD) from the PCB edge, as on the back edge before
    xl = round(edge + inset, 2); xr = round(2 * cx - xl, 2)
    what = 'slide_switch_tht' if tht else 'power_switch'
    pat = re.compile(rf'(      power:\n        what: {what}\n        adjust: )\{{shift: \[[-\d.]+, [-\d.]+\], rotate: [-\d]+\}}')
    subs = iter([(xl, 90), (xr, -90), (xl, 90)])   # left, right, mono sections in file order
    s, n = pat.subn(lambda m: (lambda x, r: f'{m.group(1)}{{shift: [{x:g}, {y:g}], rotate: {r}}}')(*next(subs)), s)
    assert n == 3, (path, n)
    if cx == 131:   # Choc: front-left hole (-8, -28) is where the switch goes
        s = s.replace('adjust.shift: [-8, -28]}', 'adjust.shift: [4, -28]}').replace('adjust.shift: [270, -28]}', 'adjust.shift: [258, -28]}')
    open(path, 'w').write(s); print(path, 'switch at', xl, '/', xr, y)
