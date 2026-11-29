# Build PCB albedo/roughness/height textures from KiCad layer SVGs (raw coords, page mode 0)
import subprocess, re, sys, io, json
import cairosvg
from PIL import Image, ImageChops, ImageFilter, ImageOps
import numpy as np
import os as _os
REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
W = _os.environ.get('RENDER_WORK', _os.path.join(REPO, 'build', 'render'))

PX=24  # px per mm
def bbox(pcb):
    s=open(pcb).read(); xs=[];ys=[]
    for m in re.finditer(r'\((gr_line|gr_arc|gr_circle|gr_poly|gr_rect)(.*?)\(layer "Edge.Cuts"\)',s,re.S):
        for a,b in re.findall(r'\((?:start|end|mid|xy|center) ([-\d.]+) ([-\d.]+)\)',m.group(2)):
            xs.append(float(a));ys.append(float(b))
    m=1.0
    return min(xs)-m,min(ys)-m,max(xs)-min(xs)+2*m,max(ys)-min(ys)+2*m
def layer(pcb,L,bb):
    out=f'{W}/svg/tmp.svg'
    subprocess.run(['kicad-cli','pcb','export','svg','--exclude-drawing-sheet','--page-size-mode','0','-l',L,
        '--black-and-white','--drill-shape-opt','2','-o',out,pcb],check=True,capture_output=True)
    s=open(out).read()
    x,y,w,h=bb
    s=re.sub(r'width="[^"]*" height="[^"]*" viewBox="[^"]*"',f'width="{w}mm" height="{h}mm" viewBox="{x} {y} {w} {h}"',s,count=1)
    png=cairosvg.svg2png(bytestring=s.encode(),output_width=int(w*PX),output_height=int(h*PX),background_color='white')
    im=Image.open(io.BytesIO(png)).convert('L')
    return np.asarray(im).astype(np.float32)/255.0  # 1 = empty, 0 = drawn
BUILDS={'':'pcb-3row/{s}/yoga_3row_{s}.kicad_pcb','thin_':'pcb-thin/{s}/yoga_thin_{s}.kicad_pcb'}
for pre,side in [(p,s) for p in BUILDS for s in ('left','right') if p.startswith(_os.environ.get('ONLY', p))]:
    pcb=f'{REPO}/'+BUILDS[pre].format(s=side)
    bb=bbox(pcb); json.dump(bb,open(f'{W}/tex/{pre}{side}_bbox.json','w'))
    for face,(cu,mk,sk) in {'top':('F.Cu','F.Mask','F.SilkS'),'bot':('B.Cu','B.Mask','B.SilkS')}.items():
        c=1-layer(pcb,cu,bb); m=1-layer(pcb,mk,bb); k=1-layer(pcb,sk,bb)
        # holes: white inside drawn pads -> in copper layer they're 'empty'. Get holes from Edge? use mask layer holes
        mask_base=np.array([0.018,0.019,0.021]); mask_cu=np.array([0.035,0.036,0.04])
        hasl=np.array([0.78,0.78,0.76]); silk=np.array([0.92,0.92,0.9])
        col=mask_base[None,None,:]*(1-c[...,None])+mask_cu[None,None,:]*c[...,None]
        op=(m*c)[...,None]  # opening with copper -> HASL
        col=col*(1-op)+hasl*op
        bare=(m*(1-c))[...,None]  # opening without copper (holes / substrate)
        col=col*(1-bare)+np.array([0.03,0.025,0.015])*bare
        ks=(k*(1-m))[...,None]
        col=col*(1-ks)+silk*ks
        Image.fromarray((np.clip(col,0,1)**(1/2.2)*255).astype(np.uint8)).save(f'{W}/tex/{pre}{side}_{face}_col.png')
        rough=0.55*(1-op[...,0])+0.22*op[...,0]; rough=rough*(1-ks[...,0])+0.75*ks[...,0]
        Image.fromarray((rough*255).astype(np.uint8)).save(f'{W}/tex/{pre}{side}_{face}_rough.png')
        hgt=0.35*c+0.25*op[...,0]+0.5*ks[...,0]
        Image.fromarray((np.clip(hgt,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)).save(f'{W}/tex/{pre}{side}_{face}_h.png')
        mt=op[...,0]
        Image.fromarray((mt*255).astype(np.uint8)).save(f'{W}/tex/{pre}{side}_{face}_metal.png')
    print(side,bb)
