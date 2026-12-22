"""Real plants, bark, leaf litter and props for the endless forest, all CC0 scans from Poly Haven.
Run: python3 nature_scans.py <download folder>, then node simplify_scans.mjs <download folder> <meshoptimizer package folder>"""
import io,json,os,sys,urllib.request as u,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/tex';D=sys.argv[1]
def get(x): return u.urlopen(u.Request(x,headers={'User-Agent':'texture-fetch/1.0'}),timeout=60).read()
def files(a):
    p=f'{D}/{a}.json'
    if not os.path.exists(p): open(p,'wb').write(get('https://api.polyhaven.com/files/'+a))
    return json.load(open(p))
def pic(a,k,size='2k'):
    q=files(a)[k][size]; q=q.get('jpg') or q['png']; p=f'{D}/{a}__{k}.{q["url"].split(".")[-1]}'
    if not os.path.exists(p): open(p,'wb').write(get(q['url']))
    return Image.open(p)
def cut(a,ck,ak,box):
    c,m=pic(a,ck).convert('RGB').resize((2048,2048)),pic(a,ak).convert('L').resize((2048,2048)); b=[int(v*2048) for v in box]; c=c.crop(b);c.putalpha(m.crop(b)); return c
# ---- one sheet: a fir bough on the left, three fern fronds and two grass tufts on the right
S=Image.new('RGBA',(1024,1024)); rng=np.random.default_rng(4)
tw=[cut('fir_tree_01','twig_diff','twig_alpha',b) for b in((.30,.395,.645,.78),(.63,.45,.965,.83),(.645,.03,.945,.375),(.19,.04,.43,.315))]
B=Image.new('RGBA',(640,1024))
def stamp(img,h,ang,x,y,dark):
    w=int(img.width*h/img.height); t=img.resize((w,int(h)),Image.LANCZOS); c=Image.new('RGBA',(w*3,int(h)*2+w)); c.paste(t,(w,c.height//2-int(h))); c=c.rotate(ang,Image.BICUBIC,center=(w*1.5,c.height/2))
    a=np.asarray(c).astype(float); a[...,:3]*=dark; c=Image.fromarray(a.clip(0,255).astype('uint8')); B.alpha_composite(c.crop((max(0,int(w*1.5-x)),max(0,int(c.height/2-y)),c.width,c.height)),(max(0,int(x-w*1.5)),max(0,int(y-c.height/2))))
for layer in range(2):
    for i in range(11):
        t=i/10; y=985-t*760; r=1-t**1.6*.62
        for s in(-1,1): stamp(tw[int(rng.integers(0,3))],(330 if layer else 380)*r,-s*(58-16*t+rng.uniform(-9,9)),320+s*4,y+rng.uniform(-14,14),(.62 if not layer else .95)+rng.uniform(-.08,.1))
    for i in range(6): stamp(tw[int(rng.integers(0,4))],300*(1-i*.05),rng.uniform(-14,14),320,960-i*135,.8+.25*layer)
stem=np.asarray(B).copy(); 
for y in range(200,1024):
    w=1+(y-200)/824*6; stem[y,int(320-w):int(320+w)]=[52,38,28,255]
S.paste(Image.fromarray(stem),(0,0))
for i,b in enumerate(((.065,.10,.25,.955),(.30,.01,.46,.775),(.70,.10,.86,.90))): S.paste(cut('fern_02','Diffuse','Alpha',b).resize((122,600),Image.LANCZOS),(646+i*126,4))
for i,b in enumerate(((.19,.755,.51,.885),(.23,.88,.49,.985))): S.paste(cut('grass_medium_01','Diffuse','Alpha',b).resize((372,196),Image.LANCZOS),(646,616+i*204))
a=np.asarray(S).astype(float); al=a[...,3:]/255
def blur(x,r):
    for ax in(0,1):
        p=np.cumsum(np.concatenate([np.zeros_like(x.take([0],ax)),np.pad(x,[(r,r) if k==ax else (0,0) for k in(0,1)])],ax),ax); n=x.shape[ax]; x=(p.take(range(2*r+1,n+2*r+1),ax)-p.take(range(n),ax))/(2*r+1)
    return x
# colour bleeds out under the see-through parts, so edges do not go dark
c=a[...,:3]*al; w=al.copy()
for r in(2,6,18,60):
    f=lambda x:blur(x,r)
    bc=np.stack([f(c[...,k]) for k in range(3)],-1); bw=f(w[...,0])[...,None]; c=np.where(w>.5,c,np.where(bw>1e-3,bc/np.maximum(bw,1e-3),c)); w=np.where(w>.5,w,(bw>1e-3)*1.); 
g=c.mean(-1,keepdims=True); c=(g+(c-g)*.72)*np.array([.86,.92,.86]); Image.fromarray(np.concatenate([c.clip(0,255),a[...,3:]],-1).astype('uint8')).quantize(256,Image.Quantize.FASTOCTREE,dither=Image.Dither.FLOYDSTEINBERG).save(OUT+'/plants.png',optimize=True)
# ---- ground and bark
def surf(name,a,lum,sat,tint=(1,1,1),size=1024):
    c=np.asarray(pic(a,'Diffuse','1k').convert('RGB').resize((size,size)),float)/255; g=c.mean(-1,keepdims=True); c=(g+(c-g)*sat)*tint; c*=lum/c.mean()
    Image.fromarray((c.clip(0,1)*255).astype('uint8')).save(f'{OUT}/{name}.jpg',quality=82); pic(a,'nor_gl','1k').convert('RGB').resize((size,size)).save(f'{OUT}/{name}_n.jpg',quality=82)
surf('litter','forest_leaves_03',.21,.8,(1.04,1,.9)); surf('pine','pine_bark',.24,.5)
# ---- props
P=dict(stump='tree_stump_01',mossrock='rock_moss_set_01',deadlog='dead_tree_trunk_02',stove='barrel_stove',axe='wooden_axe_03',bucket='wooden_bucket_01',barrel='wooden_barrels_01',twigs='dry_branches_medium_01')
def prop(q):
    n,a=q; g=files(a)['gltf']['1k']['gltf']; os.makedirs(f'{D}/m/{a}/textures',exist_ok=True)
    for url,p in[(g['url'],'a.gltf')]+[(v['url'],k) for k,v in g['include'].items() if k.endswith('.bin') or 'diff' in k or 'nor_gl' in k]:
        p=f'{D}/m/{a}/{p}'
        if not os.path.exists(p): open(p,'wb').write(get(url))
    pre='wooden_barrels_01_barrel01' if n=='barrel' else a
    for k,s in(('diff',''),('nor_gl','_n')): Image.open(f'{D}/m/{a}/textures/{pre}_{k}_1k.jpg').convert('RGB').resize((512,512),Image.LANCZOS).save(f'{OUT}/s_{n}{s}.jpg',quality=84)
with ThreadPoolExecutor(8) as p: list(p.map(prop,P.items()))
json.dump(P,open(D+'/props.json','w')); print('ok')
