"""Skin for the monster. Pores and wrinkles come from a Poly Haven leather scan (CC0); blotches, veins and sores are painted. Both tile."""
import io,os,json,urllib.request as u,numpy as np
from PIL import Image
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex'); N=1024; rng=np.random.default_rng(13)
def get(url): return u.urlopen(u.Request(url,headers={'User-Agent':'texture-fetch/1.0'}),timeout=30).read()
F=json.loads(get('https://api.polyhaven.com/files/brown_leather'))
img=lambda k:np.asarray(Image.open(io.BytesIO(get(F[k]['1k']['jpg']['url']))).convert('RGB').resize((N,N)),float)/255
key=next(k for k in F if k.lower() in('diffuse','diff','col_01','col1','albedo','col_1') or k.lower().startswith(('diff','col'))); n,c=img('nor_gl'),img(key).mean(-1)
c=c/c.mean()*.5; Image.fromarray((np.clip(np.stack([n[...,0],n[...,1],c],-1),0,1)*255).astype('uint8')).save(OUT+'/skin.jpg',quality=88)
# tiling noise by filtering random numbers in frequency space
fx,fy=np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N); f=np.hypot(fx,fy)
def nz(lo,hi,p=1.):
    a=np.fft.ifft2(np.fft.fft2(rng.normal(size=(N,N)))*np.where((f>=lo)&(f<=hi),1/np.maximum(f,1)**p,0)).real; return a/a.std()
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def veins(lo,hi,w): return np.exp(-(nz(lo,hi,1.2)/w)**2)
yy,xx=np.mgrid[:N,:N]
def warp(a,k): dx,dy=nz(2,14)*k,nz(2,14)*k; return a[(yy+dy).astype(int)%N,(xx+dx).astype(int)%N]
big,mid,fine=nz(1,5),nz(4,24),nz(30,220,.6)
base=np.array([.55,.515,.47]); o=np.ones((N,N,3))*base
mixin=lambda o,col,a:o*(1-a[...,None])+np.array(col)*a[...,None]
o=mixin(o,[.50,.36,.33],.75*ss(.1,1.7,big)); o=mixin(o,[.38,.41,.385],.75*ss(.2,1.8,-big+.5*mid)); o=mixin(o,[.62,.59,.54],.5*ss(.5,2,mid))
v=np.maximum(warp(veins(2,7,.045),9)*ss(-.4,.8,nz(1,5)),.75*warp(veins(5,16,.05),7)*ss(0,1.1,nz(2,6))); v=np.asarray(v)
o=mixin(o,[.27,.24,.31],.72*np.clip(v,0,1))
cap=warp(veins(14,60,.07),4)*ss(.3,1.4,nz(2,8)); o=mixin(o,[.46,.16,.14],.5*cap)            # broken capillaries
o=mixin(o,[.22,.15,.12],.55*ss(2.7,3.3,nz(18,60,.8)))                                        # spots
sore=ss(2.5,3.0,nz(3,16,.9)+.12*fine); o=mixin(o,[.46,.17,.13],.8*sore); o=mixin(o,[.17,.05,.045],.9*ss(2.8,3.3,nz(4,18,.9)+.15*fine))
o*=(1+.055*fine+.06*mid)[...,None]; Image.fromarray((np.clip(o,0,1)*255).astype('uint8')).save(OUT+'/flesh.jpg',quality=88); print('skin ok',key)
