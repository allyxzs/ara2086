#!/usr/bin/env python3
"""Generate print.png and demo.gif (PIL only, offline, deterministic)."""
import math, os
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
ACCENT="#f87171"; ACCENT2="#4ade80"; TITLE="ARA 2086 · Biodiversity Tech Notebook"; SUB="Sensor canopy"; HERO="canopy"
CARDS=[('SITES', '4'), ('DETECTIONS', '60'), ('RICHNESS', '8')]
def font(s,b=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()
def hx(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def frame(t=0.0):
    W,H=1200,750; img=Image.new("RGB",(W,H),(7,11,20)); d=ImageDraw.Draw(img,"RGBA")
    for y in range(H): d.line([(0,y),(W,y)],fill=(7+8*y//H,11+12*y//H,20+18*y//H))
    d.ellipse([-180,-220,420,320],fill=hx(ACCENT)+(52,)); d.ellipse([820,420,1360,900],fill=hx(ACCENT2)+(42,))
    d.rounded_rectangle([48,36,620,92],28,fill=(255,255,255,18),outline=(255,255,255,45))
    d.text((72,50),TITLE,font=font(25,True),fill=(241,245,249))
    for i,lab in enumerate(["EN","PT","ES"]):
        x=930+i*72; d.rounded_rectangle([x,36,x+60,92],28,fill=hx(ACCENT) if i==0 else (255,255,255,20))
        d.text((x+15,52),lab,font=font(20,True),fill=(7,11,20) if i==0 else (226,232,240))
    d.text((52,118),SUB,font=font(29,True),fill=(248,250,252))
    d.rounded_rectangle([48,180,700,690],32,fill=(255,255,255,16),outline=(255,255,255,50),width=2)
    if HERO=="canopy":
        for k,col in enumerate([hx(ACCENT2),hx(ACCENT)]):
            pts=[(80+i*8,300-k*55-70*math.sin(i/9)) for i in range(72)]; d.line(pts,fill=col+(190,),width=15-k*4,joint="curve")
        for i,(x,y) in enumerate([(150,430),(290,350),(430,470),(570,360)]):
            yy=y+int(10*math.sin(t*6+i)); d.line([(x,250),(x,yy)],fill=(255,255,255,130),width=3)
            d.ellipse([x-24,yy-24,x+24,yy+24],fill=hx(ACCENT),outline=(255,255,255),width=3)
            d.text((x-42,yy+36),["RIDGE","RIVER","PLOT","EDGE"][i],font=font(18,True),fill=(226,232,240))
    elif HERO=="meadow":
        d.ellipse([520,215,620,315],fill=hx(ACCENT)+(215,))
        d.ellipse([-60,470,520,760],fill=hx(ACCENT2)+(95,)); d.ellipse([300,500,820,790],fill=hx(ACCENT)+(90,))
        for i,(x,y) in enumerate([(150,520),(300,455),(455,540),(585,470)]):
            yy=y-int(8*t) if i%2 else y; d.ellipse([x-18,yy-42,x+18,yy-6],fill=(248,250,252))
            d.rounded_rectangle([x-42,yy-8,x+42,yy+28],18,fill=(248,250,252,225))
            d.text((x-48,yy+42),["MAMMOTH","PIGEON","THYLACINE","HEN"][i],font=font(17,True),fill=(226,232,240))
    else:
        for pts in [[(100,280),(300,280),(300,430),(560,430)],[(100,590),(240,590),(240,380),(620,380)],[(170,230),(170,560),(470,560),(470,640)]]:
            d.line(pts,fill=hx(ACCENT)+(190,),width=7,joint="curve")
        for i,(x,y) in enumerate([(100,280),(560,430),(620,380),(470,640),(300,430)]):
            r=17+int(4*t); d.ellipse([x-r,y-r,x+r,y+r],fill=hx(ACCENT2),outline=(255,255,255),width=3)
        d.rounded_rectangle([320,455,450,575],18,outline=(248,250,252),width=5)
        d.text((348,500),"DNA",font=font(34,True),fill=(248,250,252))
    for i,(lab,val) in enumerate(CARDS):
        y=180+i*132; d.rounded_rectangle([732,y,1152,y+112],28,fill=(255,255,255,18),outline=(255,255,255,45))
        d.text((762,y+18),lab,font=font(19,True),fill=hx(ACCENT)); d.text((762,y+48),val,font=font(37,True),fill=(255,255,255))
    return img
def main():
    os.makedirs(os.path.join(ROOT,"assets"),exist_ok=True)
    frame(0.35).save(os.path.join(ROOT,"assets","print.png"))
    frames=[frame(i/11) for i in range(12)]
    frames[0].save(os.path.join(ROOT,"assets","demo.gif"),save_all=True,append_images=frames[1:],duration=140,loop=0)
    print("assets ok")
if __name__=="__main__": main()
