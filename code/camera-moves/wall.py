# 墙和墙上的影子先画成两张图：渲染时只当贴图用，不用每一帧重画一面大墙
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ic=Image.open("tb_icon.png").convert("RGBA"); tx=Image.open("tb_text.png").convert("RGBA"); K=.62
ic=ic.resize((round(ic.width*80*K/ic.height),round(80*K)),Image.LANCZOS); tx=tx.resize((round(tx.width*64*K/tx.height),round(64*K)),Image.LANCZOS)
for i in range(6):
    try: f=ImageFont.truetype("/System/Library/Fonts/Supplemental/Didot.ttc",round(96*K),index=i)
    except OSError: break
    if "Bold" in f.getname()[1]: break
g=round(90*K); rw=round(f.getlength("NAME")); lw=ic.width+round(28*K)+tx.width; P=lw+rw+4*g; H0=round(165*K); W,H=2600,3200
m=Image.new("L",(4200,4200),0); d=ImageDraw.Draw(m)
def logo(x,cy):
    for p,q in ((ic,x),(tx,x+ic.width+round(28*K))): m.paste(p.split()[3],(int(q),int(cy-p.height/2)))
for r in range(4200//H0+1):
    cy=r*H0+H0//2; x=-(r%2)*round(180*K)
    while x<4200:
        if r%2==0: logo(x+g,cy); d.text((x+lw+3*g,cy),"NAME",font=f,fill=255,anchor="lm")
        else: d.text((x+g,cy),"NAME",font=f,fill=255,anchor="lm"); logo(x+rw+3*g,cy)
        x+=P
m=m.rotate(12,Image.BICUBIC); a=np.asarray(m.crop(((4200-W)//2,(4200-H)//2,(4200+W)//2,(4200+H)//2)),np.float32)/255
Y,X=np.mgrid[0:H,0:W].astype(np.float32); cx,cy=.45*W,.35*H; r=np.hypot(X-cx,Y-cy)/950
c0,c1,c2=[np.array(c,np.float32) for c in ((44,57,86),(26,35,56),(11,16,27))]
t=np.clip(r/.52,0,1)[...,None]; u=np.clip((r-.52)/.48,0,1)[...,None]; bg=(c0*(1-t)+c1*t)*(1-u)+c2*u
e=np.hypot((X-.5*W)/(.56*W),(Y-.42*H)/(.58*H)); fade=1-np.clip((e-.35)/.63,0,1)
im=bg+(np.array((245,239,227),np.float32)-bg)*(a*.115*fade)[...,None]; im=im*fade[...,None]+c2*(1-fade[...,None])
im+=np.random.default_rng(1).normal(0,.9,(H,W,1)); Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save("wall.png")
s=Image.new("L",(320,340),0); ImageDraw.Draw(s).rounded_rectangle((60,60,260,280),14,fill=184); s=s.filter(ImageFilter.GaussianBlur(12))
Image.merge("RGBA",[Image.new("L",s.size,0)]*3+[s]).save("wsh.png"); print("好了",W,H)
