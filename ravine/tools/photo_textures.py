"""Downloads photo-scanned textures from Poly Haven (CC0) and grades them for The Ravine, replacing the painted ones."""
import io,os,urllib.request as u,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
# name: (scan, saturation, average brightness, colour tint, quarter turn so wood grain runs along x)
SET=dict(rock=('rock_face_03',.32,.40,(1,1,1.02),0),ground=('brown_mud_leaves_01',.62,.27,(1,1,.95),0),bark=('bark_brown_02',.8,.30,(1,1,1),0),wood=('rough_wood',1,.40,(1.13,.99,.84),1),concrete=('dirty_concrete',.8,.55,(1,1,.97),0))
def get(n,k):
    r=u.Request(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{n}/{n}_{k}_1k.jpg',headers={'User-Agent':'texture-fetch/1.0'})
    return np.asarray(Image.open(io.BytesIO(u.urlopen(r,timeout=30).read())).convert('RGB').resize((1024,1024)),float)/255
def one(k):
    n,sat,lum,tint,rot=SET[k]; c,m=get(n,'diff'),get(n,'nor_gl')
    if rot: c=np.rot90(c); m=np.rot90(m); m=np.stack([1-m[...,1],m[...,0],m[...,2]],-1) # turn the bump directions too
    g=c.mean(-1,keepdims=True); c=(g+(c-g)*sat)*tint; c=c*lum/c.mean()
    for a,s in((c,''),(m,'_n')): Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(f'{OUT}/{k}{s}.jpg',quality=82)
    return k
with ThreadPoolExecutor(5) as p: print(*p.map(one,SET))
