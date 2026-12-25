# Paints the city's walls (colour, bump, and shine) on top of CC0 photo scans from Poly Haven.
# Usage: python3 walls.py <folder with the 1k scans and sky.jpg> <output folder>
import sys,os
import numpy as np
from PIL import Image,ImageFilter
SRC,OUT=sys.argv[1:3];N=1024;Image.MAX_IMAGE_PIXELS=None
R=np.random.default_rng(7)
def scan(n,rep=1,gray=0,tint=(1,1,1),flat=0):
    im=Image.open(f'{SRC}/{n}.jpg').convert('RGB').resize((N//rep,N//rep),Image.LANCZOS);a=np.tile(np.asarray(im,np.float32)/255,(rep,rep,1))
    g=a.mean(2,keepdims=True);a=a*(1-gray)+g*gray;a=a*(1-flat)+a.mean((0,1))*flat;return np.clip(a/a.mean()*np.array(tint,np.float32),0,1)
class Wall:
    def __init__(s,base,rough=.85,bump=.25):
        s.c=base.copy();g=base.mean(2);s.h=(g-g.mean())*bump;s.r=np.full((N,N),rough,np.float32);s.m=np.zeros((N,N),np.float32);s.nx=np.zeros((N,N),np.float32);s.ny=np.zeros((N,N),np.float32)
    def box(s,x,y,w,h,col=None,hgt=None,rough=None,metal=None,tex=None,shade=None):
        x0,y0,x1,y1=[int(round(v)) for v in(x,y,x+w,y+h)];S=np.s_[max(0,y0):min(N,y1),max(0,x0):min(N,x1)]
        if S[0].stop<=S[0].start or S[1].stop<=S[1].start:return S
        if tex is not None:s.c[S]=tex[S]
        if col is not None:s.c[S]=np.array(col)
        if shade is not None:s.c[S]*=shade
        if hgt is not None:s.h[S]=hgt+(s.h[S]*.3 if tex is not None else 0)
        if rough is not None:s.r[S]=rough
        if metal is not None:s.m[S]=metal
        return S
    # a pane of glass: mirrors the sky, tilted a hair so that every window catches it differently
    def glass(s,x,y,w,h,tone=(.16,.21,.25),blind=.35,tilt=.05,depth=-1.2):
        S=s.box(x,y,w,h,tone,depth,.08,.82);hh,ww=s.c[S].shape[:2]
        if not hh or not ww:return
        s.c[S]*=np.linspace(1.15,.8,hh)[:,None,None];s.nx[S]=R.normal(0,tilt);s.ny[S]=R.normal(0,tilt)
        k=R.random()
        if k<blind:
            b=int(hh*R.uniform(.2,.75));q=s.c[S];q[:b]=np.array([.62,.6,.55])*(.8+.2*(np.arange(b)%7>1))[:,None,None]*.8;s.r[S][:b]=.3;s.m[S][:b]=.25
    def save(s,name):
        # corners and ledges gather dirt
        H=Image.fromarray(np.uint8(np.clip(s.h*40+128,0,255)));bl=np.asarray(H.filter(ImageFilter.GaussianBlur(9)),np.float32);ao=np.clip(1-(bl-np.asarray(H,np.float32))/110,.45,1.06);c=s.c*ao[...,None]
        dx=(np.roll(s.h,-1,1)-np.roll(s.h,1,1))*.9;dy=(np.roll(s.h,-1,0)-np.roll(s.h,1,0))*.9;n=np.stack([-dx+s.nx,dy+s.ny,np.ones_like(dx)],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
        J=lambda a,f,z=N,q=86:Image.fromarray(np.uint8(np.clip(a,0,1)*255)).resize((z,z),Image.LANCZOS).save(f'{OUT}/{f}.jpg',quality=q)
        J(c,name);J(n*.5+.5,name+'_n',N,84);J(np.stack([np.ones_like(s.r),s.r,s.m],2),name+'_r',512,86)
B=N/4                                                     # one bay is a window: 3 m wide and 3.5 m high
stone=scan('plastered_wall_04',1,.2,(.74,.69,.6));conc=scan('concrete_floor_02',1,.7,(.6,.6,.58),.55)
def bays():
    for j in range(4):
        for i in range(4):yield i*B,j*B
def brick():
    w=Wall(scan('brick_wall_006',4,.12,(.52,.27,.2)),.9,2)
    for x,y in bays():
        w.box(x+58,y+38,140,16,tex=stone,hgt=2.4);w.box(x+50,y+196,156,13,tex=stone,hgt=3.4);w.box(x+66,y+54,124,142,(.8,.78,.72),-1,.5)
        for a in(0,1):w.glass(x+73,y+61+a*66,110,62)
        w.box(x+126,y+61,4,128,(.78,.76,.7),-.4,.5)
    for j in(0,2):w.box(0,j*B+226,N,11,tex=stone,hgt=2)
    w.save('brick')
def deco():
    w=Wall(stone,.75,.8)
    for i in range(4):
        w.box(i*B-20,0,40,N,shade=1.1,hgt=4);w.box(i*B-6,0,12,N,shade=1.08,hgt=6)
        w.box(i*B+124,0,8,N,shade=1.02,hgt=2)
    for x,y in bays():
        w.box(x+42,y+170,172,72,(.27,.3,.29),.2,.5,.5)
        for a in range(5):w.box(x+52+a*32,y+178,18,56,(.38,.4,.36),1,.45,.6)
        w.glass(x+42,y+18,78,150);w.glass(x+136,y+18,78,150);w.box(x+42,y+90,172,5,(.25,.26,.25),0,.5,.5)
    w.save('deco')
def glass():
    w=Wall(np.full((N,N,3),.3,np.float32),.35,0);w.m[:]=.8
    for x,y in bays():
        for a in(0,1):
            w.glass(x+a*128+4,y+4,120,186,(.17,.27,.32),.16,.022,-.5);w.glass(x+a*128+4,y+196,120,56,(.11,.17,.2),0,.012,-.5)
    w.save('glass')
def grid():
    w=Wall(conc,.85,.7)
    for x,y in bays():
        w.box(x+20,y+20,216,196,(.2,.2,.2),-3,.6);w.glass(x+26,y+34,130,176,depth=-2.6);w.glass(x+162,y+34,68,176,depth=-2.6);w.box(x+20,y+20,216,16,shade=.4)
        w.box(x+8,y+212,240,9,shade=1.2,hgt=1.5)
    for i in range(5):w.box(i*B-2,0,4,N,shade=.6,hgt=-1)
    w.save('grid')
def shops():                                               # one floor high: four shops, 24 m long and 4.6 m tall
    w=Wall(stone*.8,.7,.6);cols=[(.45,.1,.09),(.06,.3,.29),(.78,.5,.12),(.12,.16,.3)]
    for i in range(4):
        x=i*B;w.box(x+10,40,236,150,(.1,.1,.1),1,.5,.3);w.box(x+14,46,228,138,cols[i],2.5,.45)
        # lettering that is only suggested, so it never says anything odd
        q=x+44
        while q<x+200:
            ww=R.integers(9,20);w.box(q,92,ww,46,(.93,.89,.78),3.5,.5);w.box(q+4,102,max(1,ww-8),10,cols[i],2.5,.5);q+=ww+6
        for a in range(8):w.box(x+8+a*30,196,30,86,((.9,.87,.78) if a%2 else cols[i]),5-a%2*.3,.85);
        w.box(x+8,276,240,8,shade=.7)
        w.box(x+12,290,232,734,(.08,.08,.08),-1,.5,.4);w.glass(x+18,296,140,590,(.2,.22,.21),0,.02,-2);w.glass(x+168,296,70,700,(.17,.19,.19),0,.02,-2);w.box(x+18,892,140,132,cols[i],1,.5);w.box(x+226,620,6,120,(.7,.62,.4),1,.25,1)
        for a in range(9):                                  # things in the window
            v=R.uniform(.2,.75,3);h=R.integers(60,230);w.box(x+26+a*14,884-h,11,h,v*.7,-2,.4,.1)
    w.save('shops')
brick();deco();glass();grid();shops()
Image.open(f'{SRC}/asphalt_02.jpg').save(f'{OUT}/road.jpg',quality=84)
P=scan('concrete_pavers',1,.75,(.5,.49,.47),.2);Image.fromarray(np.uint8(P*255)).save(f'{OUT}/pave.jpg',quality=82)
G=scan('gravel_floor',2,.7,(.42,.41,.39),.4);Image.fromarray(np.uint8(G*255)).resize((512,512)).save(f'{OUT}/roof.jpg',quality=80)
Image.open(f'{SRC}/sky.jpg').convert('RGB').resize((4096,2048),Image.LANCZOS).save(f'{OUT}/sky.jpg',quality=86)
Image.open(f'{SRC}/sky.jpg').convert('RGB').resize((1024,512),Image.LANCZOS).save(f'{OUT}/sky_s.jpg',quality=88)
