"""Paints the wall atlas (fronts of buildings) and shrinks the ground scans. Run: python textures.py <scan folder> <out folder>
Photo scans: Poly Haven (CC0)."""
import sys,random
from PIL import Image,ImageDraw,ImageEnhance,ImageFilter,ImageChops
src,out=sys.argv[1:3]; C=512; W=C*4; H=C*6
L=lambda n:Image.open(f'{src}/{n}.jpg').convert('RGB')
def lum(im,k,sat=1,tint=None):
    im=ImageEnhance.Color(im).enhance(sat); im=ImageEnhance.Brightness(im).enhance(k)
    return ImageChops.multiply(im,Image.new('RGB',im.size,tint)) if tint else im
def flat(im):  # take out big light/dark blotches so tiles repeat quietly
    b=im.filter(ImageFilter.GaussianBlur(70)); m=im.resize((1,1),Image.BOX).getpixel((0,0))
    return ImageChops.add(ImageChops.subtract(im,b,1,128),Image.new('RGB',im.size,m),1,-128)
import numpy as np
rng=np.random.default_rng(3)
def noise(n,blur):
    a=np.asarray(Image.fromarray((rng.random((n,n))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(blur)),float); return (a-a.mean())/(a.std()+1e-6)
def bricks(cols,mortar):   # 14 bricks by 37 courses on 3.2 x 2.8 m: true UK size
    g=noise(C,1); big=noise(C,25); yy,xx=np.mgrid[0:C,0:C]; row=(yy*37/C).astype(int); fx=xx*14/C+.5*(row%2); col=fx.astype(int)%14
    pick=rng.integers(0,len(cols),(37,14)); sh=rng.normal(1,.09,(37,14)); im=np.array(cols,float)[pick[row,col]]*sh[row,col][...,None]
    im[((yy*37/C)%1<.16)|((fx%1)<.055)]=mortar
    return Image.fromarray(np.clip(im*(1+.05*g+.03*big)[...,None],0,255).astype('uint8'))
def harl(col):             # roughcast: small stones thrown at wet render
    k=1+.055*noise(C,1.1)+.03*noise(C,3)+.018*noise(C,40); return Image.fromarray(np.clip(np.array(col,float)*k[...,None],0,255).astype('uint8'))
base={0:bricks([(150,76,58),(138,68,54),(162,88,66),(124,62,52)],(176,166,152)),1:bricks([(196,168,128),(184,154,116),(206,182,142),(172,142,108)],(196,188,174)),
 2:harl((222,210,184)),3:harl((186,184,178)),5:lum(flat(L('beige_wall_001')),1.05,.7,(250,235,212))}
at=Image.new('RGB',(W,H)); rough=Image.new('L',(W,H),235); lit=Image.new('RGB',(W,H))
def cell(r,c,im): at.paste(im.resize((C,C)),(c*C,r*C))
def pane(x0,y0,x1,y1,frame=(238,238,236),bars=1,curtain=True,glow=(255,190,110)):
    d=ImageDraw.Draw(at); 
    d.rectangle((x0-9,y0-9,x1+9,y1+9),fill=(70,66,62)); d.rectangle((x0-6,y0-6,x1+6,y1+6),fill=frame)
    n=bars+1; w=(x1-x0)/n
    for i in range(n):
        a,b=int(x0+i*w+(5 if i else 0)),int(x0+(i+1)*w-(5 if i<n-1 else 0))
        for y in range(y0,y1):
            t=(y-y0)/(y1-y0); d.line((a,y,b,y),fill=(int(96-52*t),int(112-58*t),int(126-62*t)))
        if curtain:
            for s in(0,1):
                if (i==0 and s==0) or (i==n-1 and s==1):
                    e=(b-a)//3
                    for k in range(e):
                        x=a+k if s==0 else b-k; v=150+18*((k//5)%2)-k//3; d.line((x,y0,x,y1),fill=(v,v-6,v-16))
        ImageDraw.Draw(rough).rectangle((a,y0,b,y1),fill=25)
        ImageDraw.Draw(lit).rectangle((a,y0,b,y1),fill=glow)
    d.rectangle((x0-16,y1+8,x1+16,y1+20),fill=(176,172,164)); d.rectangle((x0-14,y1+20,x1+14,y1+25),fill=(92,86,80))
def door(x0,y0,x1,y1,col):
    d=ImageDraw.Draw(at); d.rectangle((x0-10,y0-10,x1+10,y1),fill=(236,236,234)); d.rectangle((x0,y0,x1,y1),fill=col)
    k=tuple(int(v*.72) for v in col)
    for r in((.12,.5),(.58,.92)):
        for a in((.12,.45),(.55,.88)):
            d.rectangle((x0+(x1-x0)*a[0],y0+(y1-y0)*r[0],x0+(x1-x0)*a[1],y0+(y1-y0)*r[1]),outline=k,width=4)
    d.rectangle((x0+18,y0+20,x1-18,y0+70),fill=(80,92,104)); ImageDraw.Draw(lit).rectangle((x0+18,y0+20,x1-18,y0+70),fill=(255,200,130))
    d.ellipse((x1-22,(y0+y1)//2,x1-12,(y0+y1)//2+10),fill=(214,196,130))
doors=[(120,28,30),(26,52,92),(236,236,234),(30,74,52)]
for r in(0,1,2,3):
    b=base[r]
    for c in range(4): cell(r,c,b)
    y=r*C
    pane(C+130,y+130,C+382,y+345)            # wide window
    door(C*2+175,y+92,C*2+340,y+C-1,doors[r]) # front door
    pane(C*3+185,y+140,C*3+327,y+320,bars=0)  # small window
# metal cladding, cladding with a high window, shop front, roller door
d=ImageDraw.Draw(at); y=4*C
for x in range(0,W):
    v=196+int(16*((x%32)/32))-(46 if x%32<3 else 0); d.line((x,y,x,y+C),fill=(v,v+3,v+6))
pane(C+20,y+110,C+492,y+230,(70,74,80),3,False,(210,225,255))
d.rectangle((C*2,y,C*3,y+C),fill=(58,62,68)); d.rectangle((C*2,y,C*3,y+120),fill=(84,92,104)); pane(C*2+16,y+150,C*2+496,y+C-40,(50,54,60),2,False,(255,236,205))
d.rectangle((C*3+30,y+60,C*3+482,y+C),fill=(150,154,158))
for k in range(y+60,y+C,18): d.line((C*3+30,k,C*3+482,k),fill=(112,116,120),width=3)
# sandstone, church window, concrete, glass wall
y=5*C; cell(5,0,base[5]); cell(5,1,base[5]); d=ImageDraw.Draw(at)
for c in(0,1):
    for j in range(5):
        d.line((c*C,y+j*102,c*C+C,y+j*102),fill=(120,104,84),width=3)
        for i in range(4): x=c*C+i*170+(85 if j%2 else 0); d.line((x,y+j*102,x,y+j*102+102),fill=(120,104,84),width=3)
d.pieslice((C+170,y+60,C+342,y+260),180,360,fill=(60,56,70)); d.rectangle((C+170,y+160,C+342,y+440),fill=(60,56,70)); ImageDraw.Draw(lit).rectangle((C+175,y+160,C+337,y+435),fill=(200,130,70))
for k in range(5): d.line((C+170+k*43,y+80,C+170+k*43,y+440),fill=(30,28,30),width=4)
cell(5,2,lum(flat(L('concrete_pavement')),1.1,.3))
for j in range(2):
    for i in range(3): pane(C*3+12+i*170,y+16+j*256,C*3+158+i*170,y+225+j*256,(64,70,78),0,False,(225,232,255))
at.save(f'{out}/walls.jpg',quality=86); rough.convert('RGB').resize((W//2,H//2)).save(f'{out}/walls_r.jpg',quality=80); lit.resize((W//4,H//4)).save(f'{out}/walls_lit.jpg',quality=80)
for n,(s,k,sat,t) in {'grass':('leafy_grass',1.0,.6,(222,248,190)),'forest':('forrest_ground_01',.9,.9,None),'asphalt':('clean_asphalt',1.4,.25,None),'paving':('concrete_pavement',1.0,.5,None),'tiles':('roof_tiles_14',1.15,.7,(255,232,222)),'slate':('grey_roof_01',.9,.35,None)}.items():
    lum(flat(L(s)),k,sat,t).resize((1024,1024)).save(f'{out}/{n}.jpg',quality=82)
# a sprig of leaves with see-through gaps
S=512; lf=Image.new('RGBA',(S,S),(70,96,40,0)); d=ImageDraw.Draw(lf); random.seed(5); import math
for i in range(230):
    a=random.random()*6.283; r=235*math.sqrt(random.random())*(.75+.25*math.sin(a*5)); x,y=S/2+r*math.cos(a),S/2+r*math.sin(a); t=random.random()*6.283; L=random.uniform(17,30); q=L*.42; k=random.uniform(.6,1.2); c=(int(84*k),int(118*k),int(48*k),255)
    ca,sa=math.cos(t),math.sin(t); p=[(-L,0),(-L*.4,q),(L*.35,q*.8),(L,0),(L*.35,-q*.8),(-L*.4,-q)]; d.polygon([(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in p],fill=c); d.line((x-L*ca,y-L*sa,x+L*ca,y+L*sa),fill=(int(110*k),int(140*k),int(70*k),255),width=2)
lf.save(f'{out}/leaves.png',optimize=True)
