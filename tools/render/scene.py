# Blender 4.2 scene: assembled Yoga split keyboard (3-row, Choc v1, nice!nano + nice!view)
# usage: blender -b -P scene.py -- <shot> <out.png> [samples] [res_x res_y]
import bpy, bmesh, math, re, json, sys, os
from mathutils import Vector, Matrix
import os as _os
REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
W = _os.environ.get('RENDER_WORK', _os.path.join(REPO, 'build', 'render'))


argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['docked', f'{W}/out/test.png']
SHOT = argv[0]; OUT = argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 64
RES = (int(argv[3]), int(argv[4])) if len(argv) > 4 else (1600, 1000)

CX = 131.0
LIGHT_K = float(os.environ.get('LIGHT_K', '0.12'))
WORLD_K = float(os.environ.get('WORLD_K', '0.4'))
BUILD = os.environ.get('BUILD', 'choc')   # 'choc' (default 3-row, Choc v1, nice!nano) | 'thin' (PG1316S)
THIN = BUILD == 'thin'
if THIN:   # case/case_thin.scad stack-up
    PCB_Z, PCB_T = 2.8, 0.8
    PCB_TOP = PCB_Z + PCB_T      # 3.6
    WALL_TOP = 5.3
    FRAME_TOP = 6.1
else:
    PCB_Z, PCB_T = 3.2, 1.2
    PCB_TOP = PCB_Z + PCB_T      # 4.4
    WALL_TOP = 8.8
    FRAME_TOP = 10.0
PRE = 'thin_' if THIN else ''
R = math.radians

# exploded-view offsets (z) per layer, used only for the "exploded" shot
EXP = dict(tray=0, pcb=0, parts=0, sw=0, caps=0, frame=0)
EXPY = dict(tray=0, pcb=0, parts=0, sw=0, caps=0, frame=0)
if SHOT == 'exploded':
    EXP = dict(tray=-50, pcb=-20, parts=-20, sw=-20, caps=44, frame=14)
    EXPY = dict(tray=-40, pcb=-12, parts=-12, sw=-12, caps=62, frame=30)

# ---------------------------------------------------------------- reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
root = bpy.data.objects.new('ROOT', None); scene.collection.objects.link(root)
root.scale = (0.001, 0.001, 0.001)

def link(ob, parent=root):
    scene.collection.objects.link(ob); ob.parent = parent; return ob

# ---------------------------------------------------------------- materials
def mat(name, col, rough=0.5, metal=0.0, coat=0.0, trans=0.0, ior=1.45, emit=None, emit_s=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Transmission Weight'].default_value = trans
    b.inputs['IOR'].default_value = ior
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = emit_s
    return m

def add_bump(m, scale, strength, detail=6.0, dist=0.2):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = dist
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def img_mat(name, path, rough=0.5, emit=0.0, rough_path=None, metal_path=None, h_path=None, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(path)
    tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    def gray(p):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p)
        t.image.colorspace_settings.name = 'Non-Color'; return t
    if rough_path: nt.links.new(gray(rough_path).outputs['Color'], b.inputs['Roughness'])
    if metal_path: nt.links.new(gray(metal_path).outputs['Color'], b.inputs['Metallic'])
    if h_path:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6
        bp.inputs['Distance'].default_value = 0.05
        nt.links.new(gray(h_path).outputs['Color'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if emit:
        nt.links.new(tx.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    return m

M = {}
M['case'] = add_bump(mat('mjf_black', (0.030, 0.030, 0.032), 0.78), 6.0, 0.25, dist=0.08)   # dyed MJF PA12
M['cap_a'] = add_bump(mat('pbt_alpha', (0.80, 0.78, 0.72), 0.62), 9.0, 0.08, dist=0.03)   # PBT, light
M['cap_m'] = add_bump(mat('pbt_mod', (0.085, 0.09, 0.095), 0.6), 9.0, 0.08, dist=0.03)
M['cap_x'] = add_bump(mat('pbt_accent', (0.06, 0.26, 0.27), 0.6), 9.0, 0.08, dist=0.03)
M['housing'] = mat('choc_housing', (0.018, 0.018, 0.02), 0.35)
M['housing_top'] = mat('choc_top', (0.03, 0.03, 0.033), 0.3)
M['stem'] = mat('choc_stem_brown', (0.30, 0.13, 0.05), 0.35)
M['steel'] = mat('steel', (0.75, 0.75, 0.75), 0.22, 1.0)
M['nickel'] = mat('nickel', (0.82, 0.80, 0.76), 0.18, 1.0)
M['gold'] = mat('gold', (1.0, 0.76, 0.35), 0.2, 1.0)
M['blackox'] = mat('black_oxide', (0.04, 0.04, 0.045), 0.35, 1.0)
M['mask'] = mat('blackmask', (0.02, 0.02, 0.022), 0.45, coat=0.3)
M['pcbedge'] = mat('fr4_edge', (0.10, 0.085, 0.055), 0.7)
M['ic'] = mat('ic_black', (0.015, 0.015, 0.015), 0.4)
M['pouch'] = add_bump(mat('lipo_pouch', (0.72, 0.72, 0.74), 0.32, 1.0), 0.6, 0.15, dist=0.3)
M['kapton'] = mat('kapton', (0.75, 0.42, 0.05), 0.25, coat=0.6, trans=0.3)
M['wire_r'] = mat('wire_red', (0.55, 0.03, 0.02), 0.4)
M['wire_k'] = mat('wire_black', (0.02, 0.02, 0.02), 0.4)
M['wire_g'] = mat('wire_green', (0.03, 0.35, 0.08), 0.4)
M['nylon_w'] = mat('nylon_w', (0.85, 0.83, 0.76), 0.5)
M['solder'] = mat('solder', (0.78, 0.78, 0.76), 0.25, 1.0)
M['plug_pcb'] = mat('plug_pcb', (0.02, 0.12, 0.30), 0.4, coat=0.3)
M['wire_w'] = mat('wire_white', (0.75, 0.75, 0.75), 0.4)
M['glass_d'] = mat('diode_glass', (0.9, 0.35, 0.08), 0.05, trans=0.6)
M['lcd_glass'] = mat('lcd_glass', (1, 1, 1), 0.02, trans=1.0, ior=1.5)
M['tealalu'] = add_bump(mat('tidal_teal_alu', (0.075, 0.13, 0.145), 0.32, 1.0), 4.0, 0.05, dist=0.02)
M['bezel'] = mat('screen_black', (0.004, 0.004, 0.005), 0.05, coat=1.0)
M['hingegrill'] = mat('hinge_dark', (0.02, 0.03, 0.035), 0.4, 0.8)
M['ptc'] = mat('ptc_yellow', (0.8, 0.55, 0.05), 0.35)
M['rubber'] = mat('rubber', (0.01, 0.01, 0.01), 0.8)
M['cable'] = mat('cable_braid', (0.05, 0.05, 0.055), 0.55)
M['desk'] = add_bump(mat('desk', (0.42, 0.40, 0.37), 0.7), 0.15, 0.05, dist=1.0)

def set_mat(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(m)

# ---------------------------------------------------------------- mesh helpers
def rrect(w, h, r, n=8):
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3); pts = []
    for cx_, cy_, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n + 1):
            a = R(a0 + 90 * i / n); pts.append((cx_ + r * math.cos(a), cy_ + r * math.sin(a)))
    return pts

def loft(name, rings, m, cap_bottom=True, cap_top=True, smooth=True):
    """rings: list of (pts2d, z). Builds a closed lofted solid."""
    bm = bmesh.new(); vs = []
    for pts, z in rings:
        vs.append([bm.verts.new((x, y, z)) for x, y in pts])
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if cap_bottom: bm.faces.new(list(reversed(vs[0])))
    if cap_top: bm.faces.new(vs[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); set_mat(ob, m)
    return ob

def box(name, sx, sy, sz, m, bevel=0.0, segs=2):
    ob = loft(name, [(rrect(sx, sy, max(bevel, 0.01), 3), 0), (rrect(sx, sy, max(bevel, 0.01), 3), sz)], m)
    for p in ob.data.polygons: p.use_smooth = False
    if bevel > 0:
        md = ob.modifiers.new('bv', 'BEVEL'); md.width = bevel * 0.6; md.segments = segs
        md.limit_method = 'ANGLE'; md.harden_normals = False
    return ob

def cyl(name, d, h, m, n=32):
    pts = [(d/2*math.cos(2*math.pi*i/n), d/2*math.sin(2*math.pi*i/n)) for i in range(n)]
    ob = loft(name, [(pts, 0), (pts, h)], m)
    me = ob.data
    for p in me.polygons: p.use_smooth = abs(p.normal.z) < 0.5
    return ob

def place(ob, x, y, z, rz=0.0, rx=0.0, ry=0.0, parent=None):
    ob.location = (x, y, z); ob.rotation_euler = (R(rx), R(ry), R(rz))
    return link(ob, parent or root)

def group(name, parent=None):
    e = bpy.data.objects.new(name, None); link(e, parent or root); return e

def curve_wire(name, pts, d, m, parent):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.bevel_depth = d / 2; cu.bevel_resolution = 3
    ob = bpy.data.objects.new(name, cu); ob.data.materials.append(m)
    return link(ob, parent)

def import_stl(path, name, m, z=0.0, parent=None, smooth_angle=35):
    bpy.ops.wm.stl_import(filepath=path)
    ob = bpy.context.selected_objects[0]; ob.name = name
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001); bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons: p.use_smooth = True
    ob.data.set_sharp_from_angle(angle=R(smooth_angle))
    set_mat(ob, m); ob.location.z = z
    ob.parent = parent or root
    return ob

# ---------------------------------------------------------------- KiCad footprints
def footprints(side):
    s = open(f'{REPO}/pcb-thin/{side}/yoga_thin_{side}.kicad_pcb' if THIN else f'{REPO}/pcb-3row/{side}/yoga_3row_{side}.kicad_pcb').read()
    out = []
    for m in re.finditer(r'\(footprint "([^"]+)".*?\(layer "([^"]+)"\).*?\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\).*?\(fp_text reference "([^"]*)"', s, re.S):
        name, layer, x, y, rot, ref = m.groups()
        out.append(dict(name=name, layer=layer, x=float(x), y=-float(y), rot=float(rot or 0), ref=ref))
    return out

def points():
    # tiny YAML reader for tools/points-3row.yaml (key: x/y/r and meta width/height)
    pts = {}; cur = None
    for ln in open(f'{REPO}/tools/points-3row.yaml'):
        if re.match(r'^\S.*:\s*$', ln): cur = ln.strip()[:-1]; pts[cur] = {}
        elif cur and re.match(r"^    (x|'y'|r):", ln):
            k, v = ln.strip().split(':', 1); pts[cur][k.strip("'")] = float(v)
        elif cur and re.match(r'^        (width|height):', ln):
            k, v = ln.strip().split(':', 1); pts[cur].setdefault(k, float(v))
    return pts

# ---------------------------------------------------------------- parts
def choc_switch(parent):
    g = group('choc', parent)
    a = loft('choc_bot', [(rrect(13.8, 13.8, 0.6, 2), 0), (rrect(13.8, 13.8, 0.6, 2), 2.2)], M['housing'])
    link(a, g)
    b = loft('choc_flange', [(rrect(15.0, 15.0, 0.5, 2), 2.2), (rrect(15.0, 15.0, 0.5, 2), 2.8)], M['housing'])
    link(b, g)
    c = loft('choc_top', [(rrect(13.6, 13.6, 0.8, 2), 2.8), (rrect(12.6, 12.4, 1.2, 3), 4.3),
                          (rrect(11.4, 11.0, 1.4, 3), 5.0)], M['housing_top'])
    link(c, g)
    for sx in (-2.85, 2.85):   # Choc twin-rail stem
        s = box('stem', 1.2, 3.0, 2.3, M['stem'], 0.15); s.location = (sx, 0, 4.6); link(s, g)
    lt = box('stem_base', 4.6, 1.2, 0.4, M['stem'], 0.15); lt.location = (0, 0, 4.7); link(lt, g)
    return g

def keycap(name, w, h, m, homing=False, H=2.4):
    rings = [(rrect(w, h, 1.6, 6), 0.0), (rrect(w - 0.25, h - 0.25, 1.55, 6), H - 0.7),
             (rrect(w - 0.6, h - 0.6, 1.5, 6), H - 0.25), (rrect(w - 1.05, h - 1.05, 1.3, 6), H - 0.05),
             (rrect(w - 1.5, h - 1.5, 1.1, 6), H)]
    ob = loft(name, rings, m); ob['H'] = H
    if homing:
        hb = loft('homing', [(rrect(4.2, 0.7, 0.34, 3), H - 0.05), (rrect(3.9, 0.45, 0.22, 3), H + 0.32)], m)
        hb.location = (0, -h * 0.28, 0); hb.parent = ob; scene.collection.objects.link(hb)
    return ob

def nice_nano(parent):
    g = group('nice_nano', parent)
    OY = 1.27   # the ProMicro outline runs 15.24 mm forward and 17.78 mm back (USB end) of the footprint origin
    pcb = box('nano_pcb', 18.0, 33.3, 1.0, M['mask'], 0.3); pcb.location = (0, OY, 0); link(pcb, g)
    for i in range(12):
        for sx in (-7.62, 7.62):
            p = cyl('pad', 1.6, 1.02, M['gold'], 16); p.location = (sx, -13.97 + i * 2.54, -0.01); link(p, g)
            pin = cyl('pin', 0.64, 3.2, M['gold'], 8); pin.location = (sx, -13.97 + i * 2.54, -2.6); link(pin, g)
    chip = box('nrf52840', 7.0, 7.0, 0.85, M['ic'], 0.1); chip.location = (0, 2 + OY, 1.0); chip.rotation_euler.z = R(45); link(chip, g)
    ant = box('antenna', 14.0, 3.0, 0.04, M['gold'], 0.0); ant.location = (0, -15.0 + OY, 1.0); link(ant, g)
    usb = loft('nano_usbc', [(rrect(8.94, 3.26, 1.6, 8), 0), (rrect(8.94, 3.26, 1.6, 8), 7.35)], M['steel'])
    usb.rotation_euler.x = R(-90); usb.location = (0, 16.65 - 6.6 + OY, 1.0 + 1.63); link(usb, g)
    for (x, y, s) in ((-4, 9, 1.6), (4, 9, 1.6), (-5, -6, 1.0), (5, -5, 1.0), (0, 10.5, 1.0)):
        c = box('smd', s, s * 0.55, 0.5, M['ic'] if s > 1.2 else M['nickel'], 0.05); c.location = (x, y + OY, 1.0); link(c, g)
    return g

def nice_view(parent, flip):
    g = group('nice_view', parent)
    pcb = box('view_pcb', 14.0, 36.0, 0.8, M['mask'], 0.3); link(pcb, g)
    bez = box('view_frame', 13.4, 33.0, 0.9, M['ic'], 0.2); bez.location = (0, -0.8, 0.8); link(bez, g)
    # memory LCD with status screen texture
    me = bpy.data.meshes.new('lcd'); bm = bmesh.new()
    w, h = 11.3, 26.7
    vv = [bm.verts.new((x, y, 0)) for x, y in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
    f = bm.faces.new(vv); uv = bm.loops.layers.uv.new()
    # image is landscape (long axis = u); map u along +y so it reads from the side, v along -x
    for lp in f.loops:
        x, y, _ = lp.vert.co; u = (y + h/2) / h; v = (-x + w/2) / w
        if flip: u, v = 1 - u, 1 - v
        lp[uv].uv = (u, v)
    bm.to_mesh(me); bm.free()
    lcd = bpy.data.objects.new('lcd', me)
    lcd.data.materials.append(img_mat('lcd_img', f'{W}/tex/niceview.png', rough=0.35))
    lcd.location = (0, 0.4, 1.71); link(lcd, g)
    gl = box('lcd_glass', 12.6, 30.0, 0.35, M['lcd_glass'], 0.1); gl.location = (0, -0.2, 1.72); link(gl, g)
    return g

def battery(parent, w=16.0, l=30.0, th=3.6):
    """Pouch cell along local +y, its protection board folded onto the sealed end (last 4 mm), leads off +y."""
    g = group('battery', parent)
    b = loft('pouch', [(rrect(w, l - 4, 1.2, 4), 0), (rrect(w, l - 4, 1.6, 4), th - 0.6),
                       (rrect(w - 1.0, l - 5.0, 1.8, 4), th)], M['pouch'])
    b.location = (0, -2.0, 0); link(b, g)
    k = box('kapton', w - 0.6, 6.0, 0.06, M['kapton']); k.location = (0, l / 2 - 7.5, th); link(k, g)
    pc = box('prot_pcb', w - 3, 3.6, 0.8, M['wire_g'], 0.2); pc.location = (0, l / 2 - 2.0, 1.0); link(pc, g)
    return g

def picoblade(parent, fp, s):
    """Molex PicoBlade 53048-0210 side-entry header (from its footprint) with the cell's 51021 plug in it."""
    r = R(fp['rot'])
    def W_(lx, ly):   # footprint-local KiCad coords -> ergogen
        return (fp['x'] + lx * math.cos(r) + ly * math.sin(r), fp['y'] - (-lx * math.sin(r) + ly * math.cos(r)))
    g = group('picoblade', parent)
    cx_, cy_ = W_(0.625, 1.7); ang = math.atan2(*reversed([a - b for a, b in zip(W_(0, 1), W_(0, 0))]))
    hd = group('pb_header', g); hd.location = (cx_, cy_, PCB_TOP); hd.rotation_euler.z = ang - R(90)
    # local frame of hd: +y = the plug's insertion direction reversed (towards the mating face), x across the pins
    body = box('pb_body', 4.25, 5.5, 3.5, M['nylon_w'], 0.15); link(body, hd)
    plug = box('pb_plug', 3.6, 4.2, 2.6, M['nylon_w'], 0.2); plug.location = (0, 3.6, 0.45); link(plug, hd)
    return g, hd

def usb_pigtail(parent):
    """Bare solder-type USB-C plug in the nice!nano's port, 4 wires from its solder tab looped back down to the
    usb_nano pads (origin = the pads' centre on the PCB top, +y = back wall)."""
    g = group('pigtail', parent)
    ym = 43.0 + 1.27 + 17.4 - 65.0 - 0.0   # nano receptacle mouth, relative to the pads
    zc = 0.3 + 1.0 + 1.63                  # receptacle centre above the PCB top
    sh = loft('plug_shell', [(rrect(8.25, 2.4, 1.1, 10), 0), (rrect(8.25, 2.4, 1.1, 10), 7.6)], M['steel'])
    sh.rotation_euler.x = R(-90); sh.location = (0, ym - 6.4, zc); link(sh, g)
    ins = loft('plug_body', [(rrect(8.7, 3.1, 1.2, 10), 0), (rrect(8.7, 3.1, 1.2, 10), 1.9)], M['ic'])
    ins.rotation_euler.x = R(-90); ins.location = (0, ym + 1.2, zc); link(ins, g)
    tab = box('plug_tab', 9.0, 4.4, 0.8, M['plug_pcb'], 0.3); tab.location = (0, ym + 3.1 + 2.2, zc - 0.4); link(tab, g)
    for i in range(4):
        pd = box('plug_pad', 1.5, 1.6, 0.05, M['gold'], 0.0); pd.location = (-3.3 + i * 2.2, ym + 5.9, zc + 0.4); link(pd, g)
    for i, mm in enumerate(('wire_r', 'wire_w', 'wire_g', 'wire_k')):
        xt = -3.3 + i * 2.2; xp = -3.81 + i * 2.54; yt = ym + 5.9
        curve_wire('pw', [(xt, yt, zc + 0.85), (xt, yt + 1.6, zc + 0.75), (xt * 0.5 + xp * 0.5, yt + 2.6, zc - 0.6),
                          (xp, yt + 1.8, 0.75), (xp, 1.4, 0.6), (xp, 0.0, 0.15)], 0.85, M[mm], g)
        sj = cyl('solder', 1.5, 0.5, M['solder'], 16); sj.location = (xt, yt + 0.1, zc + 0.4); link(sj, g)
    return g

def usbc_receptacle(parent, name='usbc'):
    """USB-C receptacle along local +z, mouth at z=L: 0.3 mm steel shell with a rolled rim, dark cavity and tongue."""
    g = group(name, parent); L = 7.35; T = 0.3
    bm = bmesh.new()
    def ring(w, h, r, z): return [bm.verts.new((x, y, z)) for x, y in rrect(w, h, r, 10)]
    o0, o1 = ring(3.26, 8.94, 1.6, 0), ring(3.26, 8.94, 1.6, L)
    i1, i0 = ring(3.26 - 2 * T, 8.94 - 2 * T, 1.6 - T, L - 0.05), ring(3.26 - 2 * T, 8.94 - 2 * T, 1.6 - T, 0.6)
    n = len(o0)
    for a, b in ((o0, o1), (o1, i1), (i1, i0)):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(list(reversed(o0)))
    me = bpy.data.meshes.new(name + '_shell'); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    sh = bpy.data.objects.new(name + '_shell', me); set_mat(sh, M['steel']); link(sh, g)
    back = box(name + '_back', 2.6, 8.3, 0.1, M['ic'], 0.0); back.location = (0, 0, 0.6); link(back, g)
    tg = box(name + '_tongue', 0.7, 6.6, 5.6, M['ic'], 0.0); tg.location = (0, 0, 0.6); link(tg, g)
    for zz in (-1, 1):
        c = box(name + '_pins', 0.04, 5.6, 3.2, M['gold'], 0.0); c.location = (zz * 0.37, 0, 2.9); link(c, g)
    return g

def usbc_breakout(parent, s):
    """4-pin USB-C socket breakout glued on the PCB top; receptacle mouth in the outer wall (s=-1 left)."""
    g = group('usb_breakout', parent)
    bd = box('usb_bo_pcb', 11.0, 12.5, 1.0, M['mask'], 0.4); bd.location = (0, 0, 0); link(bd, g)
    rc = usbc_receptacle(g, 'usbc_bo'); rc.rotation_euler.y = R(90 * s); rc.location = (-s * 1.75, 0, 1.0 + 1.63)
    for i, mm in enumerate(('wire_r', 'wire_w', 'wire_g', 'wire_k')):
        # from the breakout's solder pads (inner edge) in a short arch to the usb_edge pads (J1, 8.35 mm inboard)
        y = -3.81 + i * 2.54; x0 = -s * 4.4; x1 = -s * 8.35
        pd = box('bo_pad', 1.4, 1.6, 0.04, M['gold'], 0.0); pd.location = (x0, y, 1.0); link(pd, g)
        sj = cyl('solder', 1.3, 0.45, M['solder'], 16); sj.location = (x0, y, 1.0); link(sj, g)
        curve_wire('usbw', [(x0, y, 1.45), (x0 - s * 1.6, y, 2.1), (x1 + s * 1.4, y, 1.6), (x1, y, 0.15)], 0.85, M[mm], g)
    return g

def power_switch(parent, s):
    g = group('power_switch', parent)
    body = box('ss_body', 4.4, 8.6, 3.5, M['steel'], 0.2); link(body, g)
    base = box('ss_base', 4.6, 8.8, 0.8, M['ic'], 0.1); link(base, g)
    lever = box('ss_lever', 4.6, 1.6, 1.4, M['ic'], 0.25)
    lever.location = (s * 4.4, -0.9, 1.3); link(lever, g)
    return g

def pogo(parent, male, s):
    g = group('pogo', parent)
    body = box('pogo_body', 6.0, 6.2, 3.0, M['ic'], 0.4); link(body, g)
    for dy in (-1.25, 1.25):
        if male:
            p = cyl('pogo_pin', 1.0, 1.0, M['gold'], 16); p.rotation_euler.y = R(90); p.location = (3.0 if s < 0 else -4.0, dy, 1.6); link(p, g)
        else:
            p = cyl('pogo_pad', 1.6, 0.15, M['gold'], 16); p.rotation_euler.y = R(90); p.location = (-3.05 if s > 0 else 3.0, dy, 1.6); link(p, g)
    return g

def diode_do35(parent):
    g = group('d35', parent)
    b = cyl('d35_body', 1.8, 3.8, M['glass_d'], 16); b.rotation_euler.y = R(90); b.location = (-1.9, 0, 0); link(b, g)
    bd = cyl('d35_band', 1.85, 0.6, M['ic'], 16); bd.rotation_euler.y = R(90); bd.location = (1.0, 0, 0); link(bd, g)
    for x0, x1 in ((-3.81, -1.9), (1.9, 3.81)):
        l = cyl('lead', 0.5, abs(x1 - x0), M['steel'], 8); l.rotation_euler.y = R(90); l.location = (x0, 0, 0); link(l, g)
    return g

def diode_do41(parent):
    g = group('d41', parent)
    b = cyl('d41_body', 2.7, 5.0, M['ic'], 20); b.rotation_euler.y = R(90); b.location = (-2.5, 0, 1.35); link(b, g)
    bd = cyl('d41_band', 2.75, 0.7, M['steel'], 20); bd.rotation_euler.y = R(90); bd.location = (1.4, 0, 1.35); link(bd, g)
    return g

# ---------------------------------------------------------------- PCB with KiCad textures
def pcb_board(side, parent):
    ob = import_stl(f'{W}/stl/{PRE}pcb_{side}.stl', f'pcb_{side}', M['mask'], PCB_Z, parent, 20)
    bx, by, bw, bh = json.load(open(f'{W}/tex/{PRE}{side}_bbox.json'))
    T = f'{W}/tex/{PRE}{side}_'
    mt = img_mat(f'pcbtop_{side}', T + 'top_col.png', rough_path=T + 'top_rough.png', metal_path=T + 'top_metal.png', h_path=T + 'top_h.png', coat=0.25)
    mb = img_mat(f'pcbbot_{side}', T + 'bot_col.png', rough_path=T + 'bot_rough.png', metal_path=T + 'bot_metal.png', h_path=T + 'bot_h.png', coat=0.25)
    ob.data.materials.clear()
    for m_ in (mt, mb, M['pcbedge']): ob.data.materials.append(m_)
    me = ob.data; uvl = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.material_index = 0 if p.normal.z > 0.5 else 1 if p.normal.z < -0.5 else 2
        p.use_smooth = False
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = ((co.x - bx) / bw, 1 - ((-co.y) - by) / bh)
    return ob

# ---------------------------------------------------------------- one keyboard half
def half(side, parent):
    s = -1 if side == 'left' else 1
    gH = group(f'half_{side}', parent)
    def L(name, z):
        e = group(name, gH); e.location.z = z; e.location.y = EXPY[name[2:]]; return e
    gT, gP, gC, gS, gK, gF = (L('g_tray', EXP['tray']), L('g_pcb', EXP['pcb']), L('g_parts', EXP['parts']),
                              L('g_sw', EXP['sw']), L('g_caps', EXP['caps']), L('g_frame', EXP['frame']))
    import_stl(f'{REPO}/case/stl-3row/tray_{side}.stl', f'tray_{side}', M['case'], 0, gT)
    import_stl(f'{REPO}/case/stl-3row/frame_{side}.stl', f'frame_{side}', M['case'], WALL_TOP, gF)
    pcb_board(side, gP)
    fps = footprints(side)
    for f in fps:
        x, y, r = f['x'], f['y'], f['rot']
        n = f['name']
        if n == 'PG1350':
            g = choc_switch(gS); g.location = (x, y, PCB_TOP); g.rotation_euler.z = R(r)
        elif n == 'D_DO-35_THT':
            g = diode_do35(gP); g.location = (x, y, PCB_Z - 1.0); g.rotation_euler.z = R(r)
        elif n == 'ProMicro':
            g = nice_nano(gC); g.location = (x, y, PCB_TOP + 0.3)
        elif n == 'nice_view':
            g = nice_view(gC, side == 'right'); g.location = (x, y, FRAME_TOP - 1.95)
        elif n == 'THT2_P10.16':
            g = diode_do41(gC); g.location = (x, y, PCB_TOP); g.rotation_euler.z = R(r)
        elif n == 'THT2_P5.08':
            g = cyl('ptc', 6.0, 1.6, M['ptc'], 24); g.location = (x, y, PCB_TOP + 0.5); link(g, gC)   # radial PTC laid flat under the frame
        elif n == 'SW_OS102011MA1Q_THT':
            g = power_switch(gC, s); g.location = ((-10.4 if s < 0 else 2 * CX + 10.4), y, PCB_TOP)
        elif n == 'USB_Wire_Pads_1x04' and f['ref'] == 'J1':
            g = usbc_breakout(gC, s); g.location = ((-14.15 + 4.3) if s < 0 else (2 * CX + 14.15 - 4.3), y, PCB_TOP)
        elif n.startswith('Pogo'):
            g = pogo(gC, 'male' in n, s); g.location = (CX - 3.0 if s < 0 else CX + 3.0, y, PCB_TOP + 0.1)
        elif n == 'MountingHole_M2':
            g = cyl('screw', 3.8, 1.3, M['blackox'], 24); g.location = (x, y, PCB_TOP); link(g, gC)
            hx = box('hex', 1.5, 1.5, 0.2, M['ic']); hx.location = (0, 0, 1.15); link(hx, g)
        elif n == 'USB_Wire_Pads_1x04' and f['ref'] == 'J2':
            # USB-C plug pigtail: bare solder-type plug in the nano's port, wires looped back under it to the pads
            g = usb_pigtail(gC); g.location = (x, y, PCB_TOP)
    # LiPo (402535 class, 35 x 25 mm) on the PCB in the front-outer corner under the frame, leads into a
    # PicoBlade header beside it (ergogen battery)
    bp = [f for f in fps if f['name'].startswith('Molex_PicoBlade')][0]
    fx = (lambda v: v) if s < 0 else (lambda v: 2 * CX - v)
    g = battery(gC, 25.0, 35.0, 3.8); g.location = (fx(18.5), -9.75, PCB_TOP + 0.05); g.rotation_euler.z = R(-90 * -s)
    pg, hd = picoblade(gC, bp, s)
    # leads: soldered to pads on the protection board at the cell end (top at PCB_TOP + 1.85), up over its
    # edge and into the back of the plug (x 37.1 on the left)
    zt = PCB_TOP + 1.85
    for i, mm in enumerate(('wire_r', 'wire_k')):
        yy = bp['y'] + (0.0 if i == 0 else (-1.25 if s < 0 else 1.25))
        pd = box('bat_pad', 1.4, 1.0, 0.04, M['gold']); pd.location = (fx(33.6), yy, zt); link(pd, gC)
        sj = cyl('solder', 1.0, 0.45, M['solder'], 16); sj.location = (fx(33.4), yy, zt); link(sj, gC)
        curve_wire('batw', [(fx(33.0), yy, zt + 0.3), (fx(34.4), yy, zt + 0.35), (fx(35.6), yy, zt + 0.25),
                            (fx(36.5), yy, PCB_TOP + 1.8), (fx(37.8), yy, PCB_TOP + 1.75)], 0.6, M[mm], gC)
    # dowel pins (glued in the left half) and join magnets
    from_face = -1 if side == 'left' else 1
    for yy in (-24, 66):
        if side == 'left':
            d = cyl('dowel', 3.0, 12.0, M['steel'], 24); d.rotation_euler.y = R(90); d.location = (CX - 6.2, yy, PCB_TOP + 1.9); link(d, gT)
    for yy in (-8, 18, 48):
        mg = cyl('join_mag', 6.0, 3.0, M['nickel'], 32); mg.rotation_euler.y = R(90)
        mg.location = (CX - 3.05 if side == 'left' else CX + 0.05, yy, WALL_TOP / 2); link(mg, gT)
    # keycaps
    P = points()
    for k, v in P.items():
        if (side == 'right') != k.startswith('mirror_'):
            continue
        base = k.replace('mirror_', '')
        w, h = v.get('width', 17.5), v.get('height', 16.5)
        if 'thumb_reachy' in base: h = 25.0
        mod = base.startswith('matrix_outer') or base.startswith('thumb_tucky') or base.startswith('thumb_reachy')
        mm = M['cap_x'] if base.startswith('thumb_home') else M['cap_m'] if mod else M['cap_a']
        c = keycap(k, w, h, mm, homing=(base == 'matrix_index_home'))
        rr = v['r']
        yy = v['y']
        if 'thumb_reachy' in base:   # tall key is shifted a quarter unit along its local y
            pass
        c.location = (v['x'], yy, PCB_TOP + 5.9); c.rotation_euler.z = R(rr); link(c, gK)
        lg = LEG.get((side, base))
        if lg: legend(lg, c, mm is M['cap_a'], h)
    return gH

LEG = {}
for side_, cols in (('left', ['outer', 'pinky', 'ring', 'middle', 'index', 'inner']),
                    ('right', ['inner', 'index', 'middle', 'ring', 'pinky', 'outer'])):
    rows = {'left': {'top': 'Esc Q W E R T', 'home': 'Caps A S D F G', 'bottom': 'Shift Z X C V B'},
            'right': {'top': 'Y U I O P [', 'home': "H J K L ; '", 'bottom': 'N M , . / Shift'}}[side_]
    for rn, txt in rows.items():
        for cn, t in zip(cols, txt.split()):
            LEG[(side_, f'matrix_{cn}_{rn}')] = t
LEG.update({('left', 'thumb_tucky_one'): 'Tab', ('left', 'thumb_home_one'): 'Esc', ('left', 'thumb_reachy_one'): 'Bksp',
            ('right', 'thumb_tucky_one'): 'Del', ('right', 'thumb_home_one'): 'Enter', ('right', 'thumb_reachy_one'): 'Space'})
FONT = None
M['leg_d'] = mat('legend_dark', (0.025, 0.025, 0.028), 0.55)
M['leg_l'] = mat('legend_light', (0.72, 0.72, 0.70), 0.55)
def legend(t, cap, light_cap, h):
    global FONT
    if FONT is None: FONT = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    cu = bpy.data.curves.new('leg', 'FONT'); cu.body = t; cu.font = FONT
    cu.size = 4.6 if len(t) == 1 else 3.0; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new('leg_' + t, cu); ob.data.materials.append(M['leg_d'] if light_cap else M['leg_l'])
    ob.location = (0, 0, cap['H'] + 0.004); ob.parent = cap; scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- thin build (PG1316S, on-board nRF52840)
M['led'] = {c: mat('led_' + n, (1, 1, 1), 0.2, emit=c, emit_s=6.0) for n, c in
            (('r', (1.0, 0.05, 0.02)), ('g', (0.1, 1.0, 0.2)), ('b', (0.1, 0.3, 1.0)))}
M['cer'] = mat('ceramic', (0.55, 0.45, 0.30), 0.4)
M['can'] = add_bump(mat('module_can', (0.78, 0.78, 0.78), 0.3, 1.0), 2.0, 0.05, dist=0.02)

def nearest_point(P, side, x, y):
    best = None
    for k, v in P.items():
        if (side == 'right') != k.startswith('mirror_'): continue
        d = (v['x'] - x) ** 2 + (v['y'] - y) ** 2
        if best is None or d < best[0]: best = (d, k.replace('mirror_', ''))
    return best[1]

def half_thin(side, parent):
    s = -1 if side == 'left' else 1
    gH = group(f'half_{side}', parent)
    def L(name, z):
        e = group(name, gH); e.location.z = z; e.location.y = EXPY[name[2:]]; return e
    gT, gP, gC, gS, gK, gF = (L('g_tray', EXP['tray']), L('g_pcb', EXP['pcb']), L('g_parts', EXP['parts']),
                              L('g_sw', EXP['sw']), L('g_caps', EXP['caps']), L('g_frame', EXP['frame']))
    import_stl(f'{REPO}/case/stl-thin/tray_{side}.stl', f'tray_{side}', M['case'], 0, gT)
    import_stl(f'{REPO}/case/stl-thin/frame_{side}.stl', f'frame_{side}', M['case'], 0, gF)
    pcb_board(side, gP)
    P = points()
    led_cols = [(1.0, 0.05, 0.02), (0.1, 1.0, 0.2), (0.1, 0.3, 1.0)]
    bat_fp = None
    for f in footprints(side):
        x, y, r, n = f['x'], f['y'], f['rot'], f['name']
        if n == 'PG1316S':
            sw = box('pg1316s', 13.6, 13.6, 1.6, M['housing'], 0.4); sw.location = (x, y, PCB_TOP); sw.rotation_euler.z = R(r); link(sw, gS)
            sc = box('scissor', 11.0, 11.0, 1.0, M['housing_top'], 0.3); sc.location = (0, 0, 1.6); sc.parent = sw; scene.collection.objects.link(sc)
            base = nearest_point(P, side, x, y)
            mod = base.startswith('matrix_outer') or base.startswith('thumb_tucky') or base.startswith('thumb_reachy')
            mm = M['cap_x'] if base.startswith('thumb_home') else M['cap_m'] if mod else M['cap_a']
            tall = base.startswith('thumb_reachy')   # 1.5U cap (25.5 mm), switch turned 90 deg
            c = keycap(base, 16.05, 25.5 if tall else 16.25, mm, homing=(base == 'matrix_index_home'), H=1.3)
            c.location = (x, y, 7.8 - 1.3); c.rotation_euler.z = R(P[('mirror_' if s > 0 else '') + base]['r'] if tall else r); link(c, gK)
            lg = LEG.get((side, base))
            if lg: legend(lg, c, mm is M['cap_a'], 16.25)
        elif n == 'D_SOD-123':
            d = box('sod123', 2.7, 1.6, 1.1, M['ic'], 0.15); d.location = (x, y, PCB_TOP); d.rotation_euler.z = R(r); link(d, gC)
            for dx in (-1.7, 1.7):
                l = box('lead', 0.8, 0.6, 0.12, M['steel']); l.location = (dx, 0, 0); l.parent = d; scene.collection.objects.link(l)
        elif n == 'SMD_0805':
            c_ = box('0805', 2.0, 1.25, 0.6, M['cer'] if f['ref'].startswith('C') else M['ic'], 0.1)
            c_.location = (x, y, PCB_TOP); c_.rotation_euler.z = R(r + 90); link(c_, gC)
        elif n == 'SMD_0805_LED':
            i = int(f['ref'][-1]) - 1
            c_ = box('led0805', 2.0, 1.25, 0.8, M['led'][led_cols[i]], 0.1); c_.location = (x, y, PCB_TOP); link(c_, gC)
        elif n in ('SOT-23', 'SOT-23-3'):
            c_ = box('sot23', 2.9, 1.6, 1.0, M['ic'], 0.1); c_.location = (x, y, PCB_TOP); c_.rotation_euler.z = R(r); link(c_, gC)
        elif n == 'Crystal_3215':
            c_ = box('xtal', 3.2, 1.5, 0.8, M['ic'], 0.1); c_.location = (x, y, PCB_TOP); link(c_, gC)
        elif n == 'SMD_1206':
            c_ = box('1206', 3.2, 1.6, 0.9, M['ptc'], 0.1); c_.location = (x, y, PCB_TOP); c_.rotation_euler.z = R(r); link(c_, gC)
        elif n == 'Raytac_MDBT50Q':
            g = group('mdbt50q', gC); g.location = (x, y, PCB_TOP)
            sub = box('mod_pcb', 10.5, 15.5, 0.8, M['mask'], 0.2); link(sub, g)
            can = box('mod_can', 9.6, 11.5, 1.2, M['can'], 0.25); can.location = (0, -1.6, 0.8); link(can, g)
            ant = box('chip_ant', 3.2, 1.6, 0.8, M['cer'], 0.1); ant.location = (0, 6.2, 0.8); link(ant, g)
        elif n == 'USB_C_C168688':
            # mid-mount receptacle: straddles the PCB, its face at the outer edge (notch)
            xo = -14.15 if s < 0 else 2 * CX + 14.15
            rc = usbc_receptacle(gC, 'usbc_mid'); rc.rotation_euler.y = R(90 * s); rc.location = (xo - s * 7.35, 1.8, PCB_TOP - 0.6)
        elif n == 'SW_MSK12C02':
            g = group('msk12c02', gC); g.location = (x, y, PCB_TOP)
            b = box('msk_body', 2.6, 6.7, 1.4, M['steel'], 0.1); link(b, g)
            lv = box('msk_lever', 4.8, 1.4, 1.0, M['ic'], 0.2); lv.location = (s * 3.6, 0, 0.2); link(lv, g)
        elif n.startswith('Pogo'):
            g = pogo(gC, 'male' in n, s); g.location = (CX - 3.0 if s < 0 else CX + 3.0, y, PCB_TOP + 0.0)
            g.scale = (1, 0.8, 0.7)
        elif n == 'MountingHole_M2':
            g = cyl('screw', 3.8, 0.8, M['blackox'], 24); g.location = (x, y, PCB_TOP); link(g, gC)
        elif n == 'JST_ACH_BM02B-ACHSS-GAN-ETF':
            bat_fp = f
    # 403040 cell through the PCB notch, on the 0.6 mm floor (case_thin.scad cell2d); kept with the PCB parts
    # in the exploded view so its lead stays plugged in
    cx_ = 16.0 if s < 0 else 2 * CX - 16.0
    g = group('cell', gC); g.location = (cx_, -19.25, 0.6)
    b = loft('pouch', [(rrect(40.0, 30.0, 1.2, 4), 0), (rrect(40.0, 30.0, 1.6, 4), 3.4), (rrect(39.0, 29.0, 1.8, 4), 4.0)], M['pouch']); link(b, g)
    k = box('kapton', 7.0, 30.4, 0.06, M['kapton']); k.location = (15.5 if s < 0 else -15.5, 0, 4.0); link(k, g)
    # JST ACH header (1.2 mm pitch, its plug drops in from above, wires leave towards the cell) and the
    # cell's lead: two AWG 30 wires out of the sealed end, up over the notch edge (x 36.5), along the PCB into the plug
    fx = (lambda v: v) if s < 0 else (lambda v: 2 * CX - v)
    by = bat_fp['y']; X0 = bat_fp['x'] if s < 0 else 2 * CX - bat_fp['x']   # header centre, left-half x
    hd = box('ach_header', 4.3, 4.2, 0.9, M['nylon_w'], 0.1); hd.location = (fx(X0 - 0.15), by, PCB_TOP); link(hd, gC)
    pl = box('ach_plug', 3.5, 3.4, 0.9, M['nylon_w'], 0.15); pl.location = (fx(X0 - 0.4), by, PCB_TOP + 0.5); link(pl, gC)
    for dy in (-1.75, 1.75):
        t = box('ach_tab', 0.7, 0.8, 0.5, M['steel']); t.location = (fx(X0 - 1.9), by + dy, PCB_TOP); link(t, gC)
    tp = box('lead_tape', 0.15, 4.0, 2.2, M['kapton']); tp.location = (fx(36.03), by, 1.6); link(tp, gC)
    for i, mm in enumerate(('wire_r', 'wire_k')):
        yy = by + (0.6 if (i == 0) == (s < 0) else -0.6)
        curve_wire('batw', [(fx(35.4), yy, 2.6), (fx(36.1), yy, 2.75), (fx(36.6), yy, 4.05), (fx(37.4), yy, PCB_TOP + 0.3),
                            (fx(X0 - 3.0), yy, PCB_TOP + 0.3), (fx(X0 - 1.4), yy, PCB_TOP + 0.9)], 0.5, M[mm], gC)
    for yy in (-24, 66):
        if side == 'left':
            d = cyl('dowel', 2.0, 10.0, M['steel'], 24); d.rotation_euler.y = R(90); d.location = (CX - 5.0, yy, 2.4); link(d, gT)
    for yy in (-12, 8, 42, 56):
        mg = cyl('join_mag', 4.0, 2.0, M['nickel'], 32); mg.rotation_euler.y = R(90)
        mg.location = (CX - 2.05 if side == 'left' else CX + 0.05, yy, 3.0); link(mg, gT)
    return gH

# ---------------------------------------------------------------- Yoga Book 9i (Gen 9)
YB_W, YB_D, YB_T = 299.1, 204.4, 7.95
def yoga_book(parent, front_y, open_deg=113):
    g = group('yogabook', parent)
    cxl = CX
    # lower half: top surface at z = 0
    lo = loft('yb_lower', [(rrect(YB_W, YB_D, 7.0, 8), -YB_T), (rrect(YB_W, YB_D, 7.0, 8), -0.6),
                           (rrect(YB_W - 0.8, YB_D - 0.8, 6.6, 8), -0.05)], M['tealalu'])
    lo.location = (cxl, front_y + YB_D / 2, 0); link(lo, g)
    gl = loft('yb_lower_glass', [(rrect(YB_W - 1.2, YB_D - 1.2, 6.4, 8), -0.06), (rrect(YB_W - 1.2, YB_D - 1.2, 6.4, 8), 0.0)], M['bezel'])
    gl.location = lo.location; link(gl, g)
    def screen(name, img, w, h):
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        vv = [bm.verts.new((x, y, 0)) for x, y in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
        f = bm.faces.new(vv); uv = bm.loops.layers.uv.new()
        for lp, t in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = t
        bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me)
        ob.data.materials.append(img_mat(name + '_m', img, rough=0.05, emit=2.2, coat=1.0)); return ob
    sw, sh = 286.0, 179.0
    s1 = screen('yb_lower_screen', f'{W}/tex/screen_lower.png', sw, sh)
    s1.location = (cxl, front_y + YB_D / 2 + 3.0, 0.005); link(s1, g)
    # hinge (soundbar) along the back edge
    hy = front_y + YB_D + 3.2
    hz = -YB_T / 2
    hg = cyl('yb_hinge', 8.4, YB_W - 20, M['tealalu'], 48); hg.rotation_euler.y = R(90)
    hg.location = (cxl - (YB_W - 20) / 2, hy, hz); link(hg, g)
    for i in range(70):
        gr = cyl('grill', 0.9, 0.3, M['hingegrill'], 8); gr.rotation_euler.x = R(-90 + 35)
        gr.location = (cxl - 120 + i * 3.5, hy - 4.0 * math.sin(R(55)) , hz + 4.0 * math.cos(R(55)) - 0.15); link(gr, g)
    # upper half rotated about the hinge axis
    piv = group('yb_pivot', g); piv.location = (cxl, hy, hz)
    a = 180 - open_deg
    piv.rotation_euler.x = R(a)
    up = loft('yb_upper', [(rrect(YB_W, YB_D, 7.0, 8), -YB_T / 2), (rrect(YB_W, YB_D, 7.0, 8), YB_T / 2 - 0.6),
                           (rrect(YB_W - 0.8, YB_D - 0.8, 6.6, 8), YB_T / 2 - 0.05)], M['tealalu'])
    up.location = (0, 3.2 + YB_D / 2, 0); link(up, piv)
    gu = loft('yb_upper_glass', [(rrect(YB_W - 1.2, YB_D - 1.2, 6.4, 8), YB_T / 2 - 0.06), (rrect(YB_W - 1.2, YB_D - 1.2, 6.4, 8), YB_T / 2)], M['bezel'])
    gu.location = up.location; link(gu, piv)
    s2 = screen('yb_upper_screen', f'{W}/tex/screen_upper.png', sw, sh)
    s2.location = (0, 3.2 + YB_D / 2 - 3.0, YB_T / 2 + 0.005); link(s2, piv)
    cam = cyl('webcam', 2.2, 0.02, M['ic'], 16); cam.location = (0, 3.2 + YB_D - 4.5, YB_T / 2 + 0.01); link(cam, piv)
    return g

# ---------------------------------------------------------------- USB-C cable (closeup)
def usb_cable(parent, side):
    g = group('cable', parent)
    s = -1 if side == 'left' else 1
    x0 = -16.65 + 1.2 if s < 0 else 2 * CX + 16.65 - 1.2
    pl = loft('plug_metal', [(rrect(2.4, 8.3, 1.15, 10), 0), (rrect(2.4, 8.3, 1.15, 10), 6.6)], M['steel'])
    pl.rotation_euler.y = R(-90 * s if s < 0 else 90); pl.location = (x0 + s * 6.2 * -1 if False else x0, -16, PCB_TOP + 2.6)
    link(pl, g)
    om = loft('overmold', [(rrect(6.0, 12.0, 2.6, 10), 0), (rrect(6.0, 12.0, 2.6, 10), 16.0), (rrect(5.0, 6.0, 2.4, 10), 22.0)], M['rubber'])
    om.rotation_euler.y = R(90 * s); om.location = (x0, -16, PCB_TOP + 2.6); link(om, g)
    curve_wire('usbcable', [(x0 + s * 21, -16, PCB_TOP + 2.6), (x0 + s * 45, -22, 2.5), (x0 + s * 70, -60, 1.6),
                            (x0 + s * 80, -140, 1.6)], 3.6, M['cable'], g)
    return g

# ---------------------------------------------------------------- build
kb = group('keyboard')
L_ = (half_thin if THIN else half)('left', kb)
Rh = (half_thin if THIN else half)('right', kb)

def world(strength=0.6, top=(0.85, 0.88, 0.92), bottom=(0.35, 0.33, 0.31)):
    w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; bg.inputs['Strength'].default_value = strength * WORLD_K
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (*top, 1)
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1
    nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
    nt.links.new(tc.outputs['Window'], sep.inputs['Vector']) if False else None
    tc2 = nt.nodes.new('ShaderNodeNewGeometry')
    nt.links.new(tc2.outputs['Incoming'], sep.inputs['Vector'])
    nt.links.new(sep.outputs['Z'], mp.inputs['Value'])
    nt.links.new(mp.outputs['Result'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])

def area(name, loc, target, size, power, color=(1, 1, 1), shape='RECTANGLE', sy=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power * LIGHT_K; ld.size = size; ld.color = color
    if sy: ld.shape = 'RECTANGLE'; ld.size_y = sy
    ob = bpy.data.objects.new(name, ld); scene.collection.objects.link(ob); ob.location = loc
    d = Vector(target) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob

def camera(loc, target, lens=50, fstop=None, focus=None, ortho=None, shift=(0, 0)):
    cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd)
    scene.collection.objects.link(cam); cam.location = loc
    d = Vector(target) - Vector(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.005; cd.clip_end = 50
    cd.shift_x, cd.shift_y = shift
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus if focus else d.length
    scene.camera = cam; return cam

def desk(z=0.0, size=30.0, m=None):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0.131, 0.0, z))
    ob = bpy.context.active_object; set_mat(ob, m or M['desk']); return ob

mm_ = lambda x, y, z: (x * 0.001, y * 0.001, z * 0.001)
KC = (CX, 18.6, 6.0)

if SHOT == 'docked':
    front = -37.9 - 1.5
    yoga_book(root, front)
    desk(-YB_T * 0.001)
    world(0.5)
    area('key', mm_(-250, -420, 520), mm_(131, 60, 0), 0.9, 260, (1.0, 0.96, 0.9))
    area('fill', mm_(650, -250, 300), mm_(131, 60, 0), 1.2, 90, (0.85, 0.9, 1.0))
    area('rim', mm_(131, 600, 450), mm_(131, 0, 0), 1.0, 120)
    camera(mm_(-250, -430, 330), mm_(131, 70, 55), lens=38)
elif SHOT == 'docked_front':
    front = -37.9 - 1.5
    yoga_book(root, front)
    desk(-YB_T * 0.001)
    world(0.5)
    area('key', mm_(-200, -500, 600), mm_(131, 60, 0), 1.0, 300, (1.0, 0.96, 0.9))
    area('fill', mm_(500, -400, 350), mm_(131, 60, 0), 1.2, 110, (0.85, 0.9, 1.0))
    area('rim', mm_(131, 600, 450), mm_(131, 0, 0), 1.0, 100)
    camera(mm_(131, -600, 330), mm_(131, 75, 75), lens=40)
elif SHOT == 'top':
    desk(0.0)
    world(0.6)
    area('key', mm_(131, -200, 700), mm_(131, 18, 0), 1.2, 260)
    area('rim', mm_(-300, 300, 200), mm_(131, 18, 0), 0.8, 80, (0.9, 0.95, 1.0))
    camera(mm_(131, 18.6, 900), mm_(131, 18.6, 0), lens=50, ortho=0.33)
elif SHOT == 'closeup':
    desk(0.0)
    if os.environ.get('CABLE'): usb_cable(root, 'left')
    world(0.4)
    area('key', mm_(-250, -250, 250), mm_(0, 0, 5), 0.5, 60, (1.0, 0.95, 0.88))
    area('fill', mm_(200, -200, 150), mm_(0, 0, 5), 0.5, 18, (0.85, 0.9, 1.0))
    area('rim', mm_(-120, 250, 120), mm_(0, 0, 5), 0.4, 40)
    if THIN: camera(mm_(-100, -62, 32), mm_(-15, -6, 3.5), lens=75)
    else: camera(mm_(-100, -78, 36), mm_(-15, -20, 5), lens=75)
elif SHOT == 'apart':
    for h, sg in ((L_, -1), (Rh, 1)):
        c = Vector((CX + sg * 74, 18.6, 0)); rot = Matrix.Rotation(R(-sg * 14), 3, 'Z')
        h.rotation_euler.z = R(-sg * 14); h.location = c + Vector((sg * 38, 0, 0)) - rot @ c
    desk(0.0)
    world(0.5)
    area('key', mm_(-200, -400, 500), mm_(131, 18, 0), 1.0, 220, (1.0, 0.96, 0.9))
    area('fill', mm_(500, -300, 300), mm_(131, 18, 0), 1.0, 70, (0.85, 0.9, 1.0))
    area('rim', mm_(131, 500, 300), mm_(131, 18, 0), 1.0, 120)
    camera(mm_(131, -330, 290), mm_(131, 12, 0), lens=38)
elif SHOT == 'join':
    L_.location = (-22, 0, 0); Rh.location = (22, 0, 0)
    desk(0.0)
    world(0.45)
    area('key', mm_(60, -300, 300), mm_(131, 20, 5), 0.7, 120, (1.0, 0.96, 0.9))
    area('rim', mm_(300, 300, 200), mm_(131, 20, 5), 0.6, 60)
    area('fill', mm_(-100, 0, 300), mm_(131, 20, 5), 0.6, 40, (0.85, 0.9, 1.0))
    camera(mm_(215, -110, 70), mm_(118, 22, 5), lens=45)
elif SHOT == 'exploded':
    Rh.hide_viewport = True
    for o in Rh.children_recursive: o.hide_render = True
    Rh.hide_render = True
    world(0.6, top=(0.9, 0.9, 0.92), bottom=(0.5, 0.5, 0.52))
    desk(-0.0525)
    area('key', mm_(-200, -350, 400), mm_(60, 18, 10), 1.0, 220, (1.0, 0.96, 0.9))
    area('fill', mm_(400, -250, 200), mm_(60, 18, 10), 1.0, 80, (0.85, 0.9, 1.0))
    area('rim', mm_(60, 400, 300), mm_(60, 18, 10), 1.0, 100)
    camera(mm_(-150, -330, 330), mm_(58, 20, -4), lens=50)

elif SHOT in ('pigtail', 'usb_path', 'battery'):
    # cutaway: top frame (thin: plate) and nice!view lifted off to show the USB-C extension or the cell under them
    def _hidden(o):
        while o:
            if o.name.split('.')[0] in ('g_frame', 'nice_view'): return True
            o = o.parent
    for o in scene.objects:
        if _hidden(o): o.hide_render = True
    desk(0.0)
    world(0.5)
    if SHOT == 'pigtail':
        area('key', mm_(40, -60, 160), mm_(113, 62, 6), 0.35, 40, (1.0, 0.96, 0.9))
        area('fill', mm_(200, 20, 120), mm_(113, 62, 6), 0.3, 14, (0.85, 0.9, 1.0))
        area('rim', mm_(113, 200, 90), mm_(113, 62, 6), 0.3, 22)
        camera(mm_(78, 12, 62), mm_(114, 63, 6), lens=62)
    elif SHOT == 'battery':
        # the cell and its lead plugged into the header, left half's front-outer corner
        area('key', mm_(-40, -120, 160), mm_(30, -14, 3), 0.4, 45, (1.0, 0.96, 0.9))
        area('fill', mm_(160, -60, 110), mm_(30, -14, 3), 0.3, 14, (0.85, 0.9, 1.0))
        area('rim', mm_(30, 120, 90), mm_(30, -14, 3), 0.3, 22)
        if THIN: camera(mm_(80, -46, 34), mm_(36, -13, 3), lens=70)
        else: camera(mm_(72, -70, 52), mm_(31, -12, 3), lens=58)
    else:
        area('key', mm_(-150, -250, 400), mm_(55, 20, 5), 1.0, 180, (1.0, 0.96, 0.9))
        area('fill', mm_(400, -150, 250), mm_(55, 20, 5), 0.8, 50, (0.85, 0.9, 1.0))
        area('rim', mm_(55, 400, 250), mm_(55, 20, 5), 0.8, 80)
        camera(mm_(40, -190, 230), mm_(58, 16, 0), lens=45)

r = scene.render
r.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES; scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.cycles.max_bounces = 8; scene.cycles.transmission_bounces = 6
r.resolution_x, r.resolution_y = RES; r.resolution_percentage = 100
r.film_transparent = False
scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'
r.image_settings.file_format = 'PNG'; r.filepath = OUT
r.threads_mode = 'AUTO'
if os.environ.get('SAVE_BLEND'): bpy.ops.wm.save_as_mainfile(filepath=f'{W}/scene_{SHOT}.blend')
if not os.environ.get('NORENDER'): bpy.ops.render.render(write_still=True)
print('WROTE', OUT)
