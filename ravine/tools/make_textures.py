"""Paints every surface texture for The Ravine (they all tile seamlessly).
Needs numpy, scipy, pillow. Run: python3 make_textures.py [names...]"""
import numpy as np, os, sys, zlib
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex'); rng=np.random.default_rng(7)
def nz(n,m,beta=2.,sx=1.,sy=1.,lo=0):
    "tileable noise; bigger sx stretches it along x"
    fy=np.fft.fftfreq(n)[:,None]*n*sy; fx=np.fft.fftfreq(m)[None]*m*sx
    f=np.hypot(fx,fy); f[0,0]=1; a=f**(-beta/2); a[f<lo]=0; a[0,0]=0
    v=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,m)))*a).real
    return v/v.std()
def n01(a,lo=1,hi=99): p,q=np.percentile(a,[lo,hi]); return np.clip((a-p)/(q-p),0,1)
def worley(n,m,cnt,warp=None,ax=1,ay=1):
    P=rng.random((cnt,2))*[n*ay,m*ax]; t=cKDTree(P,boxsize=[n*ay,m*ax])
    Y,X=np.mgrid[0:n,0:m].astype(float)
    if warp is not None: Y=Y+warp[0]; X=X+warp[1]
    q=np.stack([(Y%n)*ay,(X%m)*ax],-1).reshape(-1,2)%[n*ay,m*ax]
    d,i=t.query(q,k=2); s=np.sqrt(n*ay*m*ax/cnt)
    return (d[:,0]/s).reshape(n,m),(d[:,1]/s).reshape(n,m),i[:,0].reshape(n,m)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*np.asarray(t)[...,None]
C=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255
def save(name,col,h,strength,q=84):
    n,m=h.shape
    Image.fromarray((np.clip(col,0,1)*255).astype('uint8')).save(f'{OUT}/{name}.jpg',quality=q)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength*m/2; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength*n/2
    N=np.stack([-dx,dy,np.ones_like(h)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    Image.fromarray(((N*.5+.5)*255).astype('uint8')).save(f'{OUT}/{name}_n.jpg',quality=q)

def rock(n=1024):
    w=[nz(n,n,3.2)*26,nz(n,n,3.2)*26]; h=np.zeros((n,n)); crack=np.ones((n,n)); tone=np.zeros((n,n))
    for cnt,a in((14,1.),(60,.5),(260,.22)):
        d1,d2,i=worley(n,n,cnt,w); e=d2-d1; tilt=rng.random(cnt)[i]
        h+=a*(ss(0,.35,e)*.7+tilt*.6); crack*=.35+.65*ss(0,.09 if cnt<200 else .05,e); tone+=a*(rng.random(cnt)[i]-.5)
    f=nz(n,n,2.0,lo=4); g=nz(n,n,1.1,lo=30); h=h+f*.10+g*.035
    b=n01(nz(n,n,3)); t=n01(tone+f*.35+g*.2)
    col=mix(C('6b6761'),C('b0a596'),t); col=mix(col,C('7f8590'),ss(.45,.9,b)*.6); col=mix(col,C('8a7358'),ss(.6,1,n01(nz(n,n,2.4)))*.45)
    cav=n01(h-gaussian_filter(h,9,mode='wrap')); col*=(.45+.75*cav)[...,None]*(.35+.65*crack)[...,None]
    li=ss(.72,.86,n01(nz(n,n,1.9,lo=5))); col=mix(col,C('9aa08a'),li*.35); save('rock',col,h,.035)

def ground(n=1024):
    base=nz(n,n,2.2,lo=2); h=n01(base)*.4+n01(nz(n,n,1.2,lo=20))*.2
    col=mix(C('2e251b'),C('5b4a35'),n01(nz(n,n,1.6,lo=4))); moss=ss(.38,.62,n01(nz(n,n,2.1,lo=3)))
    S=2; N=n*S; im=Image.fromarray((col*255).astype('uint8')).resize((N,N)); hm=Image.fromarray((h*110).astype('uint8')).resize((N,N)); D=ImageDraw.Draw(im); H=ImageDraw.Draw(hm)
    def wrap(pts,c,hv,w=0):
        a=np.array(pts); lo=a.min(0); hi=a.max(0)
        for ox in([0]+([N] if lo[0]<0 else[])+([-N] if hi[0]>N else[])):
            for oy in([0]+([N] if lo[1]<0 else[])+([-N] if hi[1]>N else[])):
                q=[(x+ox,y+oy) for x,y in pts]
                if w: D.line(q,fill=c,width=w); H.line(q,fill=hv,width=w)
                else: D.polygon(q,fill=c); H.polygon(q,fill=hv)
    for _ in range(1500): # pebbles
        x,y=rng.random(2)*N; r=rng.gamma(2,4)+3; a=np.sort(rng.random(9))*6.28; v=rng.integers(70,135)
        wrap([(x+np.cos(t)*r*1.2,y+np.sin(t)*r) for t in a],(int(v),int(v*.95),int(v*.86)),int(min(150,95+r)))
        wrap([(x-r*.2+np.cos(t)*r*.7,y-r*.25+np.sin(t)*r*.55) for t in a],(int(v*1.15),int(v*1.1),int(v)),int(min(170,110+r)))
    for _ in range(2600): # dead leaves
        x,y=rng.random(2)*N; L=rng.uniform(9,26); a=rng.random()*6.28; c,s=np.cos(a),np.sin(a); k=rng.uniform(.5,1.1)
        P=[(x+(u*c-v*s)*L,y+(u*s+v*c)*L) for u,v in((-1,0),(-.4,.34),(.2,.3),(1,0),(.2,-.3),(-.4,-.34))]
        cc=np.array([[104,74,42],[82,58,36],[120,92,54],[64,50,34]][rng.integers(4)])*k; wrap(P,tuple(int(q) for q in cc),int(rng.integers(100,150))); wrap([P[0],P[3]],tuple(int(q*.6) for q in cc),120,2)
    M=np.array(Image.fromarray((moss*255).astype('uint8')).resize((N,N)))/255.
    XY=rng.random((90000,2))*N; XY=XY[rng.random(90000)<M[XY[:,1].astype(int),XY[:,0].astype(int)]*.95+.03]
    for x,y in XY.tolist(): # moss and grass blades
        L=rng.uniform(6,22); a=rng.random()*6.28; k=rng.uniform(.45,1.15); cc=((74,92,40),(96,106,50),(58,78,38),(112,112,62))[int(rng.random()*4)]
        b=a+rng.uniform(-.6,.6); mx,my=x+np.cos(a)*L*.5,y+np.sin(a)*L*.5
        wrap([(x,y),(mx,my),(mx+np.cos(b)*L*.5,my+np.sin(b)*L*.5)],tuple(int(q*k) for q in cc),int(110+k*90),2+int(rng.random()*2))
    col=np.array(im.resize((n,n),Image.LANCZOS))/255.; h=np.array(hm.resize((n,n),Image.LANCZOS))/255.
    col*=(.62+.6*n01(h-gaussian_filter(h,5,mode='wrap')))[...,None]; save('ground',col,h,.02,80)

def bark(n=1024):
    w=[nz(n,n,2.6)*30,nz(n,n,2.8,1,.35)*13]
    d1,d2,i=worley(n,n,150,w,ax=1,ay=.2); e=d2-d1; d1b,d2b,_=worley(n,n,900,w,ax=1,ay=.3); eb=d2b-d1b
    fib=nz(n,n,1.7,1,5,lo=6); h=ss(0,.45,e)*.9+ss(0,.3,eb)*.25+n01(fib)*.3+rng.random(150)[i]*.15
    col=mix(C('1d1610'),C('77634d'),n01(h)); col=mix(col,C('857c70'),ss(.55,1,n01(fib))*.4)
    col=mix(col,C('4d5a34'),ss(.6,.9,n01(nz(n,n,2.4,lo=2)))*.5); col*=(.6+.55*n01(h-gaussian_filter(h,8,mode='wrap')))[...,None]; save('bark',col,h,.03)

def wood(n=1024):
    Y,X=np.mgrid[0:n,0:n]/n; wa=nz(n,n,3.4,3,1)*.012; kn=np.zeros((n,n)); yy=Y+wa
    for _ in range(7):
        kx,ky=rng.random(2); dx=(X-kx+.5)%1-.5; dy=(Y-ky+.5)%1-.5; g=np.exp(-((dx/.05)**2+(dy/.018)**2)); kn=np.maximum(kn,g); yy=yy+dy*g*.8
    rings=.5+.5*np.sin(yy*2*np.pi*46+nz(n,n,3,4,1)*1.2); fib=nz(n,n,1.3,9,1,lo=14); fine=nz(n,n,.8,14,1,lo=60)
    crack=ss(2.1,2.7,nz(n,n,1.9,10,1,lo=8)); h=rings*.25+n01(fib)*.4+n01(fine)*.25-crack*.9
    t=n01(rings*.5+n01(fib)*.9+n01(nz(n,n,2.4,3,1))*.7); col=mix(C('4a3021'),C('a97b57'),t); col=mix(col,C('85796c'),ss(.45,.95,n01(nz(n,n,2.4,2.2,1)))*.55)
    col=mix(col,C('24160e'),np.clip(ss(.35,.9,kn)*.8+crack*.85,0,1)); col=mix(col,C('2f2a20'),ss(.62,1,n01(nz(n,n,2.6)))*.5); save('wood',col,h,.012)

def shingle(n=512):
    Y,X=np.mgrid[0:n,0:n]/n; R=8; h=np.zeros((n,n)); idn=np.zeros((n,n),int); ed=np.zeros((n,n))
    for k in range(R+1,-2,-1): # rows of round-ended slates; upper rows are painted last, over the row below
        u=X*R+.5*(k%2); c=np.floor(u); fx=u-c-.5; v=Y*R-k
        bottom=.95+.42*np.sqrt(np.clip(1-(fx/.5)**2,0,1)); m=(v>=0)&(v<bottom)
        h[m]=(.3+v*.5-ss(bottom-.1,bottom,v)*.25-ss(.4,.5,np.abs(fx))*.2)[m]; idn[m]=((c%R)+(k%R)*R)[m].astype(int); ed[m]=np.minimum(ss(0,.09,bottom-v),ss(0,.05,.5-np.abs(fx)))[m]
    r=rng.random(R*R)[idn]; f=n01(nz(n,n,1.6,lo=4)); col=mix(C('40383a'),C('8d8180'),n01(r*.8+f*.5)); col=mix(col,C('55603c'),ss(.6,.95,n01(nz(n,n,2.3,lo=2)))*.55)
    save('shingle',col*(.25+.75*ed)[...,None],h+f*.08,.03)

def concrete(n=512):
    f=nz(n,n,1.5,lo=3); g=nz(n,n,.7,lo=60); d1,d2,_=worley(n,n,9,[nz(n,n,2.4)*14,nz(n,n,2.4)*14]); cr=1-ss(0,.018,d2-d1)
    col=mix(C('6f6c64'),C('a7a297'),n01(f+g*.4)); col=mix(col,C('474a38'),ss(.55,1,n01(nz(n,n,2.8)))*.6); col*=(1-.6*cr)[...,None]; save('concrete',col,n01(f)*.2+n01(g)*.12-cr*.4,.02)

def leaves(n=1024):
    N=n*2; im=Image.new('RGBA',(N,N),(34,48,22,0)); D=ImageDraw.Draw(im)
    def leaf(x,y,a,L,sh):
        c,s=np.cos(a),np.sin(a); t=np.linspace(0,1,12); w=np.sin(np.pi*t**.8)*.27*L*(1+.12*np.sin(t*40))
        A=[(x+c*L*u-s*v,y+s*L*u+c*v) for u,v in zip(t,w)]; B=[(x+c*L*u+s*v,y+s*L*u-c*v) for u,v in zip(t,w)]; mid=[(x+c*L*u,y+s*L*u) for u in t]
        g=np.array([[52,82,34],[62,92,40],[44,70,34],[78,92,42]][rng.integers(4)])*sh; F=lambda k:tuple(int(q*k) for q in g)+(255,)
        D.polygon(A+mid[::-1],fill=F(1)); D.polygon(B+mid[::-1],fill=F(.78)); D.line(mid,fill=F(1.4),width=3)
        for u in(.3,.45,.6,.75):
            for sg in(-1,1): D.line([(x+c*L*u,y+s*L*u),(x+c*L*(u+.12)-sg*s*L*.15,y+s*L*(u+.12)+sg*c*L*.15)],fill=F(1.15),width=2)
    def twig(x,y,a,L,d):
        st=9; pts=[(x,y)]
        for i in range(st): a+=rng.uniform(-.16,.16); x+=np.cos(a)*L/st; y+=np.sin(a)*L/st; pts.append((x,y))
        D.line(pts,fill=(52,38,24,255),width=int(5+d*5))
        for i,(px,py) in enumerate(pts[2:]):
            if d>0 and i%2==0: twig(px,py,a+rng.choice([-1,1])*rng.uniform(.5,1.05),L*rng.uniform(.38,.6),d-1)
            for sg in(-1,1): leaf(px,py,a+sg*rng.uniform(.5,1.2),rng.uniform(95,170),rng.uniform(.5,1.15))
        leaf(x,y,a,160,1.1)
    twig(N*.5,N*.985,-np.pi/2,N*.7,2); twig(N*.5,N*.9,-np.pi/2-.75,N*.5,1); twig(N*.5,N*.9,-np.pi/2+.75,N*.5,1)
    a=np.array(im.resize((n//2,n//2),Image.LANCZOS)); solid=a[...,3:]/255.
    b=a[...,:3]*solid; k=gaussian_filter(b,(9,9,0)); kw=gaussian_filter(solid,(9,9,0)) # bleed colour outward so edges get no pale halo
    a[...,:3]=np.where(solid>.5,a[...,:3],np.where(kw>.004,k/np.maximum(kw,.004),[34,48,22])); Image.fromarray(a).save(f'{OUT}/leaves.png',optimize=True)

def signs(n=1024):
    base=Image.open(f'{OUT}/wood.jpg').convert('RGB'); im=Image.new('RGB',(n,n))
    fn=next((os.path.join(d,f) for d,_,fs in os.walk('/usr/share/fonts') for f in fs if f.endswith('Sans-Bold.ttf')),None)
    font=lambda s:ImageFont.truetype(fn,s) if fn else ImageFont.load_default(s)
    def cell(ix,iy,draw,paper=None):
        c=base.crop((ix*100,iy*200,ix*100+512,iy*200+512))
        if paper: c=Image.fromarray((np.array(paper)*(.62+.38*n01(nz(512,512,2.2))[...,None])).astype('uint8'))
        l=Image.new('L',(512,512),0); d=ImageDraw.Draw(l); col=draw(d); m=np.array(l.filter(ImageFilter.GaussianBlur(1)))/255.*(.45+.55*n01(nz(512,512,1.2,lo=8)))
        im.paste(Image.fromarray((mix(np.array(c)/255.,np.array(col)/255.,np.clip(m*1.15,0,1))*255).astype('uint8')),(ix*512,iy*512))
    def T(d,lines,s,y):
        for t in lines:
            k=s
            while d.textlength(t,font=font(k))>470: k-=4
            d.text((256-d.textlength(t,font=font(k))/2,y),t,fill=255,font=font(k)); y+=s*1.15
    def a(d): T(d,['RAVINE','CLOSED'],104,70); T(d,['after dark'],62,350); return(228,220,196)
    def b(d): T(d,['STAY OFF','THE','GROUND'],94,80); return(120,22,14)
    def c(d): T(d,['MISSING'],92,24); d.rectangle((126,140,386,380),fill=170); T(d,['last seen at the stump','still climbing'],34,400); return(28,24,22)
    def e(d):
        for g in range(17):
            x=30+(g%6)*80; y=30+(g//6)*160
            for k in range(4): d.line((x+k*14+int(rng.integers(-3,3)),y,x+k*14+int(rng.integers(-3,3)),y+112),fill=255,width=6)
            d.line((x-8,y+95,x+56,y+18),fill=255,width=6)
        return(222,214,196)
    cell(0,0,a);cell(1,0,b);cell(0,1,c,(206,192,160));cell(1,1,e,(66,62,58)); im.save(f'{OUT}/signs.jpg',quality=86)
def heart(n=1024): # carved wood inside the stump: swirling grain
    Y,X=np.mgrid[0:n,0:n]/n; w=nz(n,n,5.5,1,1.5)*.085+nz(n,n,4.5,1,2,lo=3)*.012; u=X+w; fib=nz(n,n,1.5,1,14,lo=16)
    a=.5+.5*np.sin(u*2*np.pi*17); b=.5+.5*np.sin(u*2*np.pi*51+1); h=a**.6*.75+b*.14+n01(fib)*.12; gouge=ss(2,2.7,nz(n,n,2.4,1,9,lo=7)); h-=gouge*.35
    col=mix(C('38281b'),C('7d6149'),n01(h)); col=mix(col,C('54402f'),n01(nz(n,n,2.6))*.5); col=mix(col,C('b58a5c'),ss(.75,1,n01(fib))*.25); col*=(1-.45*gouge)[...,None]; save('heart',col,h,.02)
def rings(n=1024): # one big slice of tree for the floor, not tiled
    Y,X=np.mgrid[0:n,0:n]/n*2-1; X=X+.06; Y=Y-.04; r=np.hypot(X,Y); w=nz(n,n,3.4)*.022+nz(n,n,2.4,lo=3)*.004; q=r*(1+.05*np.sin(np.arctan2(Y,X)*3+1))+w
    v=np.maximum(q,0)**.85*30; a=.5+.5*np.sin(v*2*np.pi); f=nz(n,n,1.1,lo=30); th=np.arctan2(Y,X)/(2*np.pi); cr=np.zeros((n,n))
    for _ in range(15): t=rng.random()-.5; d=(th-t+w*.5+.5)%1-.5; cr=np.maximum(cr,np.exp(-(d*r*2*np.pi/.0045)**2)*ss(rng.uniform(.05,.6),1,r+.2))
    h=a*.5+n01(f)*.25-cr*1.1; wear=n01(nz(n,n,2.8)); col=mix(C('3c2616'),C('a87d50'),n01(a*.6+n01(f)*.35+wear*.5)); col=mix(col,C('2a1c12'),ss(.55,1,wear)*.55); col=mix(col,C('4a2d18'),np.exp(-(r/.16)**2)*.6); col*=(1-.8*cr)[...,None]; save('rings',col,h,.012)
def boards(n=1024):
    base=Image.open(f'{OUT}/wood.jpg').convert('RGB'); im=Image.new('RGB',(n,n)); F=lambda s:ImageFont.truetype(os.path.join(os.path.dirname(OUT),'fonts/CabinSketch-Bold.ttf'),s)
    def cell(ix,iy,draws,paper=None):
        c=np.array(base.crop((ix*200,iy*300,ix*200+512,iy*300+512)))/255.*.42 if paper is None else C(paper)*(.68+.32*n01(nz(512,512,2.2))[...,None])
        for col,draw in draws:
            l=Image.new('L',(512,512),0); draw(ImageDraw.Draw(l)); c=mix(c,C(col),np.clip(np.array(l.filter(ImageFilter.GaussianBlur(.7)))/255.*1.5*(.62+.38*n01(nz(512,512,1.2,lo=8))),0,1))
        im.paste(Image.fromarray((np.clip(c,0,1)*255).astype('uint8')),(ix*512,iy*512))
    def T(d,s,z,y,x=256,an='ma'): d.text((x,y),s,fill=255,font=F(z),anchor=an,stroke_width=1 if z<60 else 3)
    # the map, drawn from the real positions in build_map.mjs
    P=[(-11,-6),(2,2),(14,6),(-9.5,10),(4.5,16),(15.5,-13.5)]; S=(-4,-17); W=lambda x,z:(256+x*7.6,268+z*7.6)
    def ink(d):
        T(d,'THE RAVINE',46,8); e=[W(np.cos(a)*(26+2*np.sin(3*a)+rng.uniform(-.7,.7)),np.sin(a)*(25+2*np.sin(2*a)+rng.uniform(-.7,.7))) for a in np.linspace(0,6.283,60)]; d.line(e+e[:1],fill=255,width=5)
        for i,j in((0,1),(1,2),(1,4),(0,3),(3,4),(2,5)): d.line([W(*P[i]),W(*P[j])],fill=230,width=4)
        d.line([W(*S),W(*P[0])],fill=230,width=4)
        for q in P: x,y=W(*q); d.ellipse((x-9,y-9,x+9,y+9),fill=0,outline=255,width=4)
        x,y=W(*S); d.ellipse((x-19,y-19,x+19,y+19),outline=255,width=5); T(d,'stump',24,y-14,x+26,'la'); x,y=W(11,-7); d.polygon([(x-19,y+4),(x,y-13),(x+19,y+4)],outline=255,width=4); T(d,'shelter',22,y+6,x); x,y=W(-17.5,2); d.polygon([(x-12,y+10),(x,y-10),(x+12,y+10)],outline=255,width=4); T(d,'camp',22,y+12,x+4)
    def red(d): x,y=W(*S); d.line((x-9,y-9,x+9,y+9),fill=255,width=6); d.line((x-9,y+9,x+9,y-9),fill=255,width=6); x,y=W(23,-1); d.ellipse((x-20,y-20,x+20,y+20),outline=255,width=5); T(d,'?',40,y-24,x); T(d,"don't",30,y+24,x-6)
    cell(0,0,[('2b241c',ink),('9c2015',red)],'cdbd97')
    def ch(d):
        T(d,'GETTING AROUND',50,26); d.line((60,90,452,90),fill=200,width=4)
        for i,s in enumerate(['Hands down, push, let go.','Slap a trunk and pull','yourself up to climb.','Trigger is your light.','B or Y brings you back.']): T(d,s,36,118+i*58+(0 if i<1 else 14 if i<3 else 28))
    cell(1,0,[('dfe3d4',ch)],'20302a')
    cell(0,1,[('e0d6b8',lambda d:(T(d,'DAYS SINCE',70,34),T(d,'LAST SEEN',70,110))),('b5301f',lambda d:T(d,'0',250,205))])
    cell(1,1,[('e0d6b8',lambda d:T(d,'CELLAR',104,60)),('b5301f',lambda d:(T(d,'KEEP IT',88,210),T(d,'SHUT',120,310)))]); im.save(f'{OUT}/boards.jpg',quality=88)
ALL=dict(heart=heart,rings=rings,ground=ground,leaves=leaves,rock=rock,bark=bark,wood=wood,shingle=shingle,concrete=concrete)
def run(n):
    global rng; rng=np.random.default_rng(zlib.crc32(n.encode())); dict(ALL,signs=signs,boards=boards)[n](); print(n,flush=True)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); want=sys.argv[1:] or [*ALL,'signs','boards']
    with Pool(4) as p: p.map(run,[n for n in want if n in ALL],1)
    for n in('signs','boards'):
        if n in want: run(n) # painted on the finished wood
    if 'SHEET' in os.environ:
        s=Image.new('RGB',(2048,1024),(90,90,140))
        for i,t in enumerate([*ALL,'signs']):
            p=Image.open(f'{OUT}/{t}.'+('png' if t=='leaves' else 'jpg')).resize((512,512)); s.paste(p,((i%4)*512,i//4*512),p if p.mode=='RGBA' else None)
        s.save(os.environ['SHEET'])
