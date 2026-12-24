"""The metal of the Fort's walls: long slanted seams (f_shell) and slatted panels (f_louvre). python3 -I textures.py"""
import os,numpy as np
from PIL import Image
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex');N=1024;rng=np.random.default_rng(4);y,x=np.mgrid[0:N,0:N]/N
def save(n,c,h,k,tilt=None):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
    if tilt is not None:gx=gx+tilt[0];gy=gy+tilt[1]
    m=np.stack([-gx,gy,np.ones_like(gx)],-1);m/=np.linalg.norm(m,axis=-1,keepdims=True)
    for a,s in((c,''),(m*.5+.5,'_n')):Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(f'{O}/{n}{s}.jpg',quality=84)
def noise(f):
    a=rng.random((f,f));i=np.arange(N)/N*f;p=i.astype(int);t=i-p;t=t*t*(3-2*t);q=(p+1)%f;r=a[p][:,p]*(1-t)+a[p][:,q]*t;s=a[q][:,p]*(1-t)+a[q][:,q]*t;return r*(1-t[:,None])+s*t[:,None]
# slanted strips, with cross seams in steps: u runs along a strip, v across it. The picture is 4.8 m wide
K=8;v=(x+y)*K;s=np.floor(v).astype(int)%K;u=(y*2)+np.array([0,.5,.25,.75,.1,.6,.35,.85])[s];t=np.floor(u).astype(int)%2;fv=v-np.floor(v);fu=u-np.floor(u)
T=rng.random((K,2))[s,t];A=rng.normal(0,.035,(K,2,2))[s,t];e=np.minimum(fv,1-fv)*.6;f=np.minimum(fu,1-fu)*2.4;seam=np.maximum(np.exp(-(e/.022)**2),np.exp(-(f/.03)**2)*.8);g=noise(9)*.6+noise(30)*.4
c=.70+.06*(T-.5)-.22*seam+.05*(g-.5);save('f_shell',np.stack([c*.985,c,c*1.02],-1),-seam*.7+.22*np.exp(-((fv-.09)/.03)**2),5,(A[...,0],A[...,1]))
K=16;v=y*K;w=v-np.floor(v);h=np.where(w<.82,w,.82*(1-w)/.18);d=np.exp(-((w-.9)/.08)**2);c=.55+.05*(noise(12)-.5)-.30*d+.05*h;save('f_louvre',np.stack([c*.93,c*.985,c*1.05],-1),h,3)
