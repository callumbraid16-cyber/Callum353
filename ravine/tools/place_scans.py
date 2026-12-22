"""Surfaces and props for the crashed plane, the graves and the tents. Scans are CC0 from Poly Haven; panels, rivets, stains and carved words are painted on top.
Run: python3 place_scans.py <download folder>, then node simplify_scans.mjs <download folder> <meshoptimizer package folder>"""
import json,os,sys,urllib.request as u,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/tex';D=sys.argv[1];os.makedirs(D+'/m',exist_ok=True)
def get(x): return u.urlopen(u.Request(x,headers={'User-Agent':'texture-fetch/1.0'}),timeout=60).read()
def files(a):
    p=f'{D}/{a}.json'
    if not os.path.exists(p): open(p,'wb').write(get('https://api.polyhaven.com/files/'+a))
    return json.load(open(p))
def surf(a,k,n):
    p=f'{D}/{a}__{k}.jpg'
    if not os.path.exists(p): open(p,'wb').write(get(files(a)[k]['1k']['jpg']['url']))
    return np.asarray(Image.open(p).convert('RGB').resize((n,n),Image.LANCZOS),float)/255
rng=np.random.default_rng(7)
def cloud(n,f,o=5):
    """tiling smooth noise, 0..1"""
    r=np.zeros((n,n));a=1
    for i in range(o):
        k=f*2**i
        if k>n//2: break
        g=rng.random((k,k));g=np.pad(g,2,mode='wrap');s=n//k if n%k==0 else n/k
        im=Image.fromarray((g*255).astype('uint8')).resize((int((k+4)*s),)*2,Image.BICUBIC);q=int(2*s);r+=a*np.asarray(im,float)[q:q+n,q:q+n]/255;a*=.55
    return (r-r.min())/(r.max()-r.min())
grey=lambda c:c.mean(-1,keepdims=True)
def height2n(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
    return dx,dy
def normal(base,h,k,keep=1.):
    b=base*2-1;dx,dy=height2n(h,k);v=np.stack([b[...,0]*keep-dx,b[...,1]*keep+dy,np.maximum(b[...,2],.2)],-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);return v*.5+.5
def out(name,c,n=None,q=84):
    Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).save(f'{OUT}/{name}.jpg',quality=q)
    if n is not None: Image.fromarray((np.clip(n,0,1)*255).astype('uint8')).save(f'{OUT}/{name}_n.jpg',quality=q)
def blur(a,r): 
    p=int(r*3)+1;return np.asarray(Image.fromarray((np.pad(np.clip(a,0,1),p,mode='wrap')*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),float)[p:-p,p:-p]/255
# ---- the plane's skin: overlapping sheets, rows of rivets, chalky paint, grime that ran down and rust
N=1024;y,x=np.mgrid[0:N,0:N]
h=np.zeros((N,N));riv=np.zeros((N,N));edge=np.zeros((N,N))
for k in(0,512):
    d=np.abs((x-k+N//2)%N-N//2);edge=np.maximum(edge,np.clip(1-d/2.2,0,1));d=np.abs((y-k-40+N//2)%N-N//2);edge=np.maximum(edge,np.clip(1-d/2.2,0,1))
def rivet(cx,cy):
    dx=(x[:1,:]-cx+N//2)%N-N//2;dy=(y[:,:1]-cy+N//2)%N-N//2;m=np.clip(1-(dx**2+dy**2)/20.,0,1);np.maximum(riv,np.sqrt(m),out=riv)
for k in(0,512):
    for s in(-14,14):
        for t in range(0,N,32): rivet(k+s,t+16);rivet(t+16,k+40+s)
for k in(256,768):
    for t in range(0,N,32): rivet(k,t+16)
c1,c2,c3=cloud(N,4),cloud(N,8),cloud(N,32,4)
run=cloud(N,64,3);run=np.stack([np.roll(run,i,1) for i in range(0,1)],-1)[...,0]
st=np.zeros((N,N));acc=np.zeros(N);src=np.clip((c3-.62)*4,0,1)*.6+riv*(rng.random((N//32,N//32)).repeat(32,0).repeat(32,1)>.6)*.8+edge*.12
# u runs round the hull and v along it, so the grime runs along u, both ways, away from the seams
for i in range(N*2): acc=np.maximum(acc*.985,src[:,i%N]);st[:,i%N]=acc
st=blur(st,1.5)
scr=surf('green_metal_rust','Diffuse',N);scr=grey(scr)[...,0];scr=(scr-blur(scr,20))*2.2
rust=surf('metal_plate_02','Diffuse',N)
paint=np.array([.56,.57,.54])*(.86+.22*c1[...,None])*(1+.10*(c2[...,None]-.5))+scr[...,None]*.5
bare=np.clip((c1*.45+c3*.55-.655)*16,0,1)[...,None]      # paint flaked off to bare, rusting metal
c=paint*(1-bare)+rust*np.array([.95,.8,.68])*bare
c=c*(1-st[...,None]*np.array([.42,.5,.58]))
c*=1-.62*edge[...,None];c*=1-.16*blur(edge,9)[...,None]*2
c=c*(1-.25*riv[...,None]*(c2[...,None]>.5));moss=np.clip((c2*.6+c1*.4-.6)*5,0,1)[...,None]*.5;c=c*(1-moss)+np.array([.15,.18,.08])*moss
h=riv*.9-edge*1.2-bare[...,0]*.5+c2*3+.25*c3
out('hull',c,normal(surf('metal_plate_02','nor_gl',N),h,1.6,.35))
# ---- waxed canvas, mildewed and water stained
N=512;w=surf('hessian_380','Diffuse',N);g=grey(w);g=g/g.mean();a,b,d=cloud(N,2),cloud(N,4),cloud(N,8)
c=np.array([.235,.235,.15])*(.6+.4*g)*(.72+.5*a[...,None]);s=np.clip((b-.55)*3,0,1);ring=np.exp(-((b-.6)/.018)**2)
c=c*(1-.45*s[...,None])*(1-.3*ring[...,None]);m=np.clip((d-.66)*5,0,1)[...,None];c=c*(1-m*.6)+np.array([.05,.06,.035])*m*.6
out('canvas',c,normal(surf('hessian_380','nor_gl',N),d*2.5,2.,.8))
# ---- fresh, wet earth
c=surf('brown_mud_03','Diffuse',N);c=(grey(c)*.4+c*.6)*np.array([.62,.5,.38]);out('soil',c,surf('brown_mud_03','nor_gl',N))
# ---- seat covers
c=grey(surf('brown_leather','Diffuse',N));c=c/c.mean()*np.array([.10,.135,.17])*(.6+.7*cloud(N,4)[...,None]);cr=cloud(N,8);out('seat',c,normal(surf('brown_leather','nor_gl',N),cr*3,2.))
# ---- gravestones: pitted stone with lichen and moss. 'epitaph' is the same stone with four carved fronts (2x2)
N=1024
def stone(n):
    base=grey(surf('rock_pitted_mossy','Diffuse',n));base=base/base.mean();a,b,d,e=cloud(n,3),cloud(n,8),cloud(n,16),cloud(n,64,3)
    c=np.array([.30,.295,.275])*(.45+.55*base)*(.7+.6*a[...,None]);l=np.clip((d*.55+e*.45-.6)*11,0,1)[...,None];c=c*(1-l*.75)+np.array([.46,.47,.38])*l*.75
    o=np.clip((b*.5+e*.5-.68)*12,0,1)[...,None];c=c*(1-o*.6)+np.array([.36,.23,.07])*o*.6;m=np.clip((b*.7+a*.3-.56)*6,0,1)[...,None];c=c*(1-m*.7)+np.array([.10,.125,.04])*(.6+.8*e[...,None])*m*.7
    return c,surf('rock_pitted_mossy','nor_gl',n),b*2+l[...,0]*.5+e*.6
c,n,h=stone(512);out('grave',c,normal(n,h,1.6,.55))
c,n,h=stone(N);im=Image.new('L',(N,N));dr=ImageDraw.Draw(im);F='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
def put(cx,y0,t,s): f=ImageFont.truetype(F,s);dr.text((cx-dr.textlength(t,font=f)/2,y0),t,fill=255,font=f)
def cross(cx,y0,s): dr.rectangle((cx-s*.11,y0,cx+s*.11,y0+s),fill=255);dr.rectangle((cx-s*.34,y0+s*.24,cx+s*.34,y0+s*.45),fill=255)
for i,L in enumerate([('cross',('IN MEMORY OF',30),('AGNES THORNE',47),('1871 - 1903',38),('She heard it',32),('call her name',32)),('ring',('HERE LIES',34),('T. MARLOWE',54),('1866 - 1903',38),('He went back',32),('for the lamp',32)),('cross',('OUR SON',36),('WILLIAM',62),('AGED 9',42),('Lost in the trees',31),('October 1903',31)),('ring',('NO NAME',50),('FOUND BY',34),('THE RIVER',34),('1903',50),('Keep the fire lit',31))]):
    cx,y0=i%2*512+256,i//2*512
    if L[0]=='cross': cross(cx,y0+62,86)
    else: dr.ellipse((cx-42,y0+62,cx+42,y0+146),outline=255,width=9);cross(cx,y0+76,58)
    yy=y0+170
    for t,s in L[1:]: put(cx,yy,t,s);yy+=s+17
# the bottom of every stone is under the ground, so the words sit in the upper part
sq=Image.new('L',(N,N));[sq.paste(im.crop((i%2*512,i//2*512,i%2*512+512,i//2*512+512)).resize((512,376),Image.LANCZOS),(i%2*512,i//2*512)) for i in range(4)];im=sq
cut=np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)),float)/255;wear=np.clip((cloud(N,10)-.2)*3.2,.3,1);cut*=wear
c=c*(1-.6*cut[...,None]);out('epitaph',c,normal(n,h-cut*5,1.6,.55),88)
# ---- the number on the plane, sprayed on and flaking (see-through everywhere else)
im=Image.new('L',(512,128));dr=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',112);t='RV-417';dr.text((256-dr.textlength(t,font=f)/2,2),t,fill=255,font=f)
a=np.asarray(im,float)/255*(cloud(512,24,4)[:128]<.76);Image.fromarray(np.dstack([np.full((128,512),v,'uint8') for v in(26,30,38)]+[(a*255).astype('uint8')])).save(OUT+'/decal.png',optimize=True)
# ---- props: name -> scan, its picture, which pieces to join (none: all)
P=dict(suitcase=('vintage_suitcase','vintage_suitcase_01',[0,1,2,3]),spade=('rusted_spade_01',)*2,lamp=('wooden_lantern_01',)*2,vest=('life_jacket',)*2,statue=('gothic_statue',)*2,pot=('pot_enamel_01',)*2,stool=('folding_wooden_stool',)*2,tin=('can_rusted',)*2,boots=('rubber_boots','rubber_boots_dirty',[2,3]),firepit=('stone_fire_pit',)*2)
BIG=dict(tin=256,pot=256,spade=256,stool=256,lamp=256,boots=256)
def prop(q):
    n,(a,pre,*_)=q;g=files(a)['gltf']['1k']['gltf'];os.makedirs(f'{D}/m/{a}/textures',exist_ok=True)
    for url,p in[(g['url'],'a.gltf')]+[(v['url'],k) for k,v in g['include'].items() if k.endswith('.bin') or 'diff' in k or 'nor_gl' in k]:
        assert '..' not in p; p=f'{D}/m/{a}/{p}'
        if not os.path.exists(p): open(p,'wb').write(get(url))
    s=BIG.get(n,512)
    for k,e in() if n=='statue' else(('diff',''),('nor_gl','_n')):
        i=Image.open(f'{D}/m/{a}/textures/{pre}_{k}_1k.jpg').convert('RGB').resize((s,s),Image.LANCZOS)
        i.save(f'{OUT}/s_{n}{e}.jpg',quality=84)
with ThreadPoolExecutor(8) as p: list(p.map(prop,P.items()))
json.dump({k:[v[0],v[2] if len(v)>2 else 'all'] for k,v in P.items()},open(D+'/props.json','w'));print('ok')
