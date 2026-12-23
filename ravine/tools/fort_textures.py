"""Photo-scanned surfaces for the sandbox's shopping centre, from Poly Haven (CC0): python3 -I fort_textures.py"""
import io,os,urllib.request as u,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
SET=dict(f_asphalt=('asphalt_02',.4,.27,(1,1,1.02),1024),f_pave=('concrete_pavement',.45,.6,(1.08,1,.86),1024),f_stone=('sandstone_blocks_05',.7,.60,(1.08,1,.82),512),f_path=('brick_pavement_02',.8,.40,(1.16,.92,.86),512),f_clad=('box_profile_metal_sheet',0,.62,(.99,1,1.03),512),f_timber=('exterior_wall_cladding',.9,.42,(1.2,.96,.74),512),f_grass=('leafy_grass',.95,.33,(.95,1.06,.8),1024),f_brick=('brick_wall_006',.75,.42,(1.06,.98,.92),512))
ALT=dict(f_stone=['sandstone_blocks_04','sandstone_blocks_08','sandstone_brick_wall_01','medieval_blocks_02'],f_path=['brick_pavement_03','brick_pavement'],f_pave=['large_grey_tiles','patterned_concrete_pavers','concrete_floor_02'],f_brick=['brick_wall_001'])
def get(n,k,s):
    r=u.Request(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{n}/{n}_{k}_1k.jpg',headers={'User-Agent':'texture-fetch/1.0'})
    return np.asarray(Image.open(io.BytesIO(u.urlopen(r,timeout=30).read())).convert('RGB').resize((s,s),Image.LANCZOS),float)/255
def one(k):
    n,sat,lum,tint,s=SET[k]
    for q in [n]+ALT.get(k,[]):
        try: c,m=get(q,'diff',s),get(q,'nor_gl',s);break
        except Exception as e: print(k,q,e)
    g=c.mean(-1,keepdims=True); c=(g+(c-g)*sat)*tint; c=c*lum/c.mean()
    for a,x in((c,''),(m,'_n')): Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(f'{OUT}/{k}{x}.jpg',quality=80)
    return k+'='+q
with ThreadPoolExecutor(6) as p: print(*p.map(one,SET))

# zinc tiles laid in diamonds: every tile laps over the one below and catches the light its own way
N=512;K=4;rng=np.random.default_rng(5);y,x=np.mgrid[0:N,0:N]/N*K;a,b=x+y,x-y;i,j=np.floor(a).astype(int),np.floor(b).astype(int);u,v=a-i,b-j;L=2*K
def cell(t): return t[(i+j)%(2*K)//1%t.shape[0],(i-j)%(2*K)%t.shape[1]]
# the pattern has to repeat: name a tile by its middle, wrapped
mx,my=((i+j+1)/2)%K,((i-j)/2)%K;key=(np.round(mx*2)*31+np.round(my*2)*7).astype(int)%97;T=rng.random(97);A=rng.normal(0,.055,(97,2))
e=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v));h=.55+.16*(T[key]-.5)-.32*np.exp(-(e/.022)**2);n=rng.normal(0,.012,(N,N));c=np.stack([h*.97+n,h+n,h*1.03+n],-1)
nx=A[key,0]+.35*(np.exp(-(u/.03)**2)-np.exp(-((1-v)/.03)**2));ny=A[key,1]+.35*(np.exp(-(u/.03)**2)+np.exp(-((1-v)/.03)**2));nz=np.ones_like(nx);l=np.sqrt(nx**2+ny**2+1);m=np.stack([nx/l,ny/l,nz/l],-1)*.5+.5
for q,k in((c,''),(m,'_n')): Image.fromarray((np.clip(q,0,1)*255).astype('uint8')).save(f'{OUT}/f_zinc{k}.jpg',quality=86)
