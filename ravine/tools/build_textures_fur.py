"""Paints the fur on hides and rugs: hairs that follow a wavy lie, darker down the middle. It tiles. Writes ../mats/fur.jpg and fur_n.jpg"""
import os,numpy as np
from PIL import Image
O=os.path.dirname(os.path.abspath(__file__))+'/../mats/';N=512;r=np.random.default_rng(8)
def soft(s): # tiling smooth noise
    f=np.fft.fftfreq(N)*N;k=np.exp(-(f[:,None]**2+f[None]**2)/(2*s*s));a=np.fft.ifft2(np.fft.fft2(r.normal(size=(N,N)))*k).real;return (a-a.mean())/a.std()
a=1.57+.55*soft(3)+.2*soft(9);dx,dy=np.cos(a),np.sin(a);y,x=np.mgrid[:N,:N].astype(float);w=r.random((N,N))**2
h=np.zeros((N,N));px,py=x.copy(),y.copy()
for i in range(26): # smear dots along the lie of the hair
    X,Y=px.astype(int)%N,py.astype(int)%N;h+=w[Y,X]*(1-i/30);px+=dx[Y,X];py+=dy[Y,X]
h=(h-h.mean())/h.std();c=soft(14);h=h*.75+c*.5
t=np.clip(.5+.2*h,0,1)[...,None];m=np.clip(.5+.35*soft(4),0,1)[...,None]
col=(np.array([38,22,13])*(1-t)+np.array([188,132,82])*t)*(.65+.5*m)
Image.fromarray(np.clip(col,0,255).astype('uint8')).save(O+'fur.jpg',quality=84)
gx,gy=np.roll(h,-1,1)-np.roll(h,1,1),np.roll(h,-1,0)-np.roll(h,1,0);n=np.dstack([-gx*.7,gy*.7,np.ones_like(h)*1.4]);n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(O+'fur_n.jpg',quality=84)
