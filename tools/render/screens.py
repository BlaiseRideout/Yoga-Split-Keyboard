from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, re
import os as _os
REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
W = _os.environ.get('RENDER_WORK', _os.path.join(REPO, 'build', 'render'))

mono=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', s)
sans=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
def wallpaper(w,h):
    y=np.linspace(0,1,h)[:,None]; x=np.linspace(0,1,w)[None,:]
    a=np.array([0.05,0.09,0.12]); b=np.array([0.10,0.30,0.33]); c=np.array([0.55,0.32,0.30])
    t=np.clip(0.6*y+0.4*x,0,1)[...,None]
    img=a*(1-t)+b*t
    blob=np.exp(-(((x-0.78)**2)/0.05+((y-0.25)**2)/0.03))[...,None]
    img=img*(1-0.6*blob)+c*0.6*blob
    return Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8))
def window(im,box,title,lines,fs=22,colors=None):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=box
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rounded_rectangle((x0+6,y0+10,x1+6,y1+10),14,fill=140)
    im.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle(box,12,fill=(22,26,32),outline=(95,180,175),width=3)
    d.text((x0+18,y0+12),title,font=sans(fs-2),fill=(150,160,170))
    f=mono(fs); y=y0+48
    for ln in lines:
        if y>y1-fs-8: break
        col=(200,205,210)
        s=ln.strip()
        if s.startswith('//') or s.startswith('#'): col=(110,125,135)
        elif '&' in s: col=(230,200,140)
        elif s.startswith('$'): col=(120,210,160)
        elif '{' in s or '}' in s: col=(150,180,230)
        d.text((x0+18,y),ln[:int((x1-x0-30)/(fs*0.6))],font=f,fill=col); y+=int(fs*1.35)
def bar(im,h=40):
    d=ImageDraw.Draw(im); w=im.size[0]
    d.rectangle((0,0,w,h),fill=(14,18,22))
    for i,n in enumerate('12345'):
        d.rounded_rectangle((12+i*44,7,48+i*44,h-7),6,fill=(70,160,155) if i==0 else (40,46,54))
        d.text((24+i*44,9),n,font=sans(20),fill=(240,240,240))
    d.text((w/2-60,9),'Sat 28 Nov  14:22',font=sans(20),fill=(220,220,220))
    d.text((w-360,9),'BT  yoga-split  ▮▮▮▯ 82%',font=sans(20),fill=(200,220,215))
km=open(''+REPO+'/config/yoga3_split.keymap').read().splitlines()
start=next(i for i,l in enumerate(km) if 'keymap' in l and '{' in l) if any('keymap' in l for l in km) else 0
up=wallpaper(2560,1600); bar(up)
window(up,(40,70,1560,1560),'nvim  config/yoga3_split.keymap',km[max(0,start-4):],fs=24)
term=['$ west build -b nice_nano_v2 -- -DSHIELD=yoga3_split_left',
      '-- Zephyr version: 3.5.0','-- Board: nice_nano_v2, Shield: yoga3_split_left',
      '[312/312] Linking C executable zephyr/zmk.elf','Memory region   Used Size  Region Size  %age Used',
      '           FLASH:     187412 B       792 KB     23.11%','             RAM:      51872 B       256 KB     19.79%',
      '$ cp build/zephyr/zmk.uf2 /run/media/blaise/NICENANO/','$ ']
window(up,(1600,70,2520,760),'kitty  ~/zmk',term,fs=22)
term2=['$ bluetoothctl info | grep -E "Name|Connected|Battery"','    Name: Yoga Split','    Connected: yes','    Battery Percentage: 0x52 (82)',
       '$ sudo ~/.dotfiles/yoga/kbdock-test.sh watch','BKBD=2  (keyboard on front edge)','BKBD=2','BKBD=2','$ ']
window(up,(1600,800,2520,1560),'kitty  ~',term2,fs=22)
up.save(f'{W}/tex/screen_upper.png')
lo=wallpaper(2560,1600).transpose(Image.FLIP_LEFT_RIGHT)
# top strip (near hinge) visible above the docked keyboard: a media / notes widget row
d=ImageDraw.Draw(lo)
window(lo,(40,30,1260,560),'btop',['cpu  ▁▂▃▂▁▂▅▃▂▁▁▂▃ 11%  1.9 GHz','mem  ████░░░░░░░░ 6.1 / 32 GiB','net  ↓ 1.2 MB/s  ↑ 84 kB/s','bat  ▮▮▮▮▮▮▯▯  74%  4h12m','','  PID  USER    CPU%  COMMAND','  1412 blaise  3.1  Hyprland','  2280 blaise  1.4  kitty','  2391 blaise  0.9  nvim'],fs=24)
window(lo,(1300,30,2520,560),'notes.md',['# yoga split build log','- [x] PCBs from JLC (black, 1.2 mm)','- [x] MJF case halves','- [x] 42x Choc tactile, lubed','- [ ] map dock magnets with film','- [ ] folio fit test'],fs=26)
lo.save(f'{W}/tex/screen_lower.png')
# nice!view content: 160x68 memory LCD (portrait-mounted, we draw landscape 68x160 later rotate)
nv=Image.new('RGB',(320,136),(196,200,190)); d=ImageDraw.Draw(nv)
dk=(38,40,40)
d.rectangle((8,8,44,24),outline=dk,width=3); d.rectangle((44,12,48,20),fill=dk); d.rectangle((11,11,34,21),fill=dk)
d.text((56,4),'82%',font=sans(22),fill=dk)
d.text((8,34),'BT 1',font=sans(26),fill=dk); d.text((100,34),'✓',font=sans(26),fill=dk)
d.text((8,78),'BASE',font=sans(40),fill=dk)
pts=[(170+i*10,60-int(25*abs(np.sin(i*0.7)))) for i in range(15)]
d.line(pts,fill=dk,width=3); d.text((170,66),'WPM 74',font=sans(20),fill=dk)
nv.save(f'{W}/tex/niceview.png')
