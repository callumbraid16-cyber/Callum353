"""Finishes a map in Blender: rounds and wears every hard edge and bakes fine contact shadows with its ray tracer. Nothing moves, so floors, walls and grips stay where they were.
python remaster.py <in.glb> <out.glb>   (pip install bpy==5.3.1 scipy). The build_*.mjs files make the layout, this makes the finished file."""
import bpy,sys,json,struct,math,time
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
T0=time.time();log=lambda *a:print('%.0fs'%(time.time()-T0),*a,flush=True)
SRC,DST=sys.argv[1:3];b=open(SRC,'rb').read();n=struct.unpack('<I',b[12:16])[0];js=json.loads(b[20:20+n]);O=28+n
assert 'remaster' not in js['asset'],'this file has been through Blender already: start from the build_*.mjs one'
TY={5120:'i1',5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def get(k):
    a=js['accessors'][k];v=js['bufferViews'][a['bufferView']];c=NC[a['type']];d=np.dtype(TY[a['componentType']]);st=v.get('byteStride',0) or d.itemsize*c;o=O+v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.ndarray((a['count'],c),d,b,o,(st,d.itemsize)).copy()
# how round the edges get (metres) and how much paint has worn off them
ROUND=dict(wood=(.012,1.22),plank=(.010,1.2),shingle=(.007,1.15),steel=(.009,1.4),metal=(.005,1.5),iron=(.005,1.5),frame=(.007,1.35),concrete=(.022,1.15),panel=(.010,1.2),tile=(.004,1.1),hazard=(.010,1.25),paint=(.010,1.25),hull=(.006,1.3),canvas=(.006,1.05),cloth=(.006,1.05),grave=(.012,1.15),softwood=(.012,1.2),softrail=(.006,1.4),stripe=(.005,1.2),bedding=(.012,1.05),seat=(.012,1.05),heart=(.008,1.1),wax=(.004,1.1),logs=(.010,1.1),rug=(.004,1.))
SOFT=('leaves','rope','glass','pane','fungus','ground','signs','boards','labsigns')
sc=bpy.context.scene;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def islands(V_,F):
    e=np.r_[F[:,[0,1]],F[:,[1,2]]];return connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(V_,V_)),directed=False)[1]
def attr(me,n,a):
    at=me.attributes.new(n,'FLOAT_COLOR','CORNER');at.data.foreach_set('color',a.astype(np.float32).ravel())
def build(name,A,F,P,ids):
    """one Blender mesh of triangles F (corner numbers), joined where corners touch"""
    f=F[ids];me=bpy.data.meshes.new(name);u,inv=np.unique(np.round(P[f.ravel()]*20000).astype(np.int64),axis=0,return_inverse=True);inv=inv.ravel();co=np.zeros((len(u),3));co[inv]=P[f.ravel()];g=inv.reshape(-1,3);ok=(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2]);g=g[ok];f=f[ok]
    me.vertices.add(len(co));me.vertices.foreach_set('co',co.ravel());me.loops.add(len(g)*3);me.loops.foreach_set('vertex_index',g.ravel().astype(np.int32));me.polygons.add(len(g));me.polygons.foreach_set('loop_start',np.arange(0,len(g)*3,3,dtype=np.int32));c=f.ravel()
    uv=me.uv_layers.new(name='uv');uv.uv.foreach_set('vector',A['TEXCOORD_0'][c].astype(np.float32).ravel())
    for k in('COLOR_0','_GLOW','_SKY'):
        if k in A:attr(me,k,A[k][c]/255.)
    me.update(calc_edges=True);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o,c
def run(o,ty,**k):
    m=o.modifiers.new('m',ty)
    for a,v in k.items():setattr(m,a,v)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='m')
def read(o,N=None,wear=1):
    me=o.data;me.calc_loop_triangles();L=len(me.loops);vi=np.empty(L,np.int32);me.loops.foreach_get('vertex_index',vi);P=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3)[vi]
    if N is None:N=np.empty(L*3,np.float32);me.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3)
    uv=np.empty(L*2,np.float32);me.uv_layers['uv'].uv.foreach_get('vector',uv);d=dict(POSITION=P,NORMAL=N,TEXCOORD_0=uv.reshape(-1,2))
    for k in('COLOR_0','_GLOW','_SKY'):
        if k in me.attributes:q=np.empty(L*4,np.float32);me.attributes[k].data.foreach_get('color',q);d[k]=q.reshape(-1,4)
    T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T);return d,T.reshape(-1,3)
RAW=js['asset'].get('raw');OUT=[];t0=t1=0
for m in js['meshes']:
    p=m['primitives'][0];A={k:get(v) for k,v in p['attributes'].items()};F=get(p['indices']).reshape(-1,3).astype(np.int64);P=A['POSITION'].astype(float);n=m['name'].split('|')[-1];key=n[2:] if n[:2]=='s_' else n;t0+=len(F);parts=[]
    g=np.unique(np.round(P*20000).astype(np.int64),axis=0,return_inverse=True)[1].ravel();G=g[F];lab=islands(g.max()+1,G)[G[:,0]]
    if n.startswith('glow') or n in SOFT or n[:2]=='s_' or key not in ROUND:parts.append((np.arange(len(F)),0))
    else:
        w,_=ROUND[key];k=lab.max()+1;lo=np.full((k,3),9e9);hi=-lo;Q=P[F].reshape(-1,3);l3=np.repeat(lab,3);np.minimum.at(lo,l3,Q);np.maximum.at(hi,l3,Q)
        fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);ln=np.linalg.norm(fn,axis=1);vol=np.zeros(k);area=np.zeros(k);np.add.at(vol,lab,np.einsum('ij,ij->i',P[F[:,0]]-((lo+hi)/2)[lab],fn)/6);np.add.at(area,lab,ln/2);th=np.abs(vol)/np.maximum(area,1e-9)*2 # about how thick the piece is
        nt=np.bincount(lab,minlength=k);wd=np.where((nt<=700)&(th>.004),np.minimum(w,th*.22),0);wd=np.where(wd>.0008,.0008*2**np.floor(np.log2(np.maximum(wd,1e-6)/.0008)*2)*0+np.exp(np.floor(np.log(np.maximum(wd,1e-6))*3)/3),0)
        for q in np.unique(wd):parts.append((np.nonzero(wd[lab]==q)[0],float(q)))
    D=[];TT=[];off=0
    for ids,wdt in parts:
        if not len(ids):continue
        o,c=build(m['name'],A,F,P,ids)
        if wdt:
            old=len(o.data.polygons);cv=np.empty(len(o.data.loops)*4,np.float32);run(o,'BEVEL',width=wdt,segments=1,limit_method='ANGLE',angle_limit=math.radians(38),harden_normals=False,use_clamp_overlap=True,face_strength_mode='FSTR_AFFECTED',material=-1,loop_slide=True)
            o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));run(o,'WEIGHTED_NORMAL',mode='FACE_AREA',weight=100,keep_sharp=False,use_face_influence=True);d,T=read(o)
            # worn edges: the narrow new faces are lighter
            me=o.data;ar=np.empty(len(me.polygons),np.float32);me.polygons.foreach_get('area',ar);fs=np.empty(len(me.polygons)*3,np.float32);me.polygons.foreach_get('normal',fs);d['EDGE']=None
        else:d,T=read(o,A['NORMAL'][c].astype(np.float32));d['EDGE']=None
        d.pop('EDGE');D.append(d);TT.append(T+off);off+=len(d['POSITION']);bpy.data.objects.remove(o)
    d={k:np.concatenate([q[k] for q in D]) for k in D[0]};T=np.concatenate(TT);OUT.append((m['name'],n,key,d,T));t1+=len(T)
log('rounded',t0,'->',t1,'tris')
# ---------- fine contact shadows: everything that casts a shadow in one scene, checked at every corner of every piece ----------
from mathutils.bvhtree import BVHTree
import os,multiprocessing as mp
def occ(n):return not(n.startswith('glow') or n in SOFT)
par={}
for i,(full,n,key,d,T) in enumerate(OUT):par.setdefault(full.split('|')[0] if '|' in full else '',[]).append(i)
def shade(job):
    P,N,tree,reach=job[0],job[1],TREE,job[2];R_=28;k=np.arange(R_);r=np.sqrt((k+.5)/R_);ph=k*2.39996;z=np.sqrt(1-r*r);out=np.ones(len(P),np.float32)
    for i in range(len(P)):
        q=N[i];a=np.cross(q,(0,1,0) if abs(q[1])<.9 else (1,0,0));a/=np.linalg.norm(a)+1e-9;c=np.cross(q,a);t=ph+(i*.7548%1)*6.2832;D_=(r*np.cos(t))[:,None]*a+(r*np.sin(t))[:,None]*c+z[:,None]*q;o=P[i]+q*.004;s=0
        for e in D_:
            h=tree.ray_cast(o,e,reach)[3];s+=1 if h is None else (h/reach)**.7
        out[i]=s/R_
    return out
for pn,L in par.items():
    B=[OUT[i] for i in L if occ(OUT[i][1])]
    if not B:continue
    vs=[];fs=[];k=0
    for full,n,key,d,T in B:vs.append(d['POSITION']);fs.append(T+k);k+=len(d['POSITION'])
    TREE=BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(fs).tolist(),all_triangles=True)
    for i in L:
        full,n,key,d,T=OUT[i]
        if n.startswith('glow') or n=='leaves':continue
        u,first,inv=np.unique(np.c_[np.round(d['POSITION']*2000),np.round(d['NORMAL']*8)].astype(np.int64),axis=0,return_index=True,return_inverse=True);p=d['POSITION'][first].astype(float);q=d['NORMAL'][first].astype(float);w=os.cpu_count()
        with mp.get_context('fork').Pool(w) as po:s=np.empty(len(p),np.float32);r=po.map(shade,[(p[j::w*4],q[j::w*4],.42) for j in range(w*4)]);[s.__setitem__(slice(j,None,w*4),r[j]) for j in range(w*4)]
        s=s[inv.ravel()];d['AO']=s
log('shaded')
RAW=js['asset'].get('raw')
# ---------- a file straight from shapes.py has no light yet: how much sky and wall each point sees, and every lamp it can see (four groups that flicker on their own, the fifth is green) ----------
def light(job):
    P,N=job;k=np.arange(24);r=np.sqrt((k+.5)/24);ph=k*2.39996;z=np.sqrt(1-r*r);ao=np.ones(len(P));gl=np.zeros((len(P),5))
    for i in range(len(P)):
        q=N[i];a=np.cross(q,(0,1,0) if abs(q[1])<.9 else (1,0,0));a/=np.linalg.norm(a)+1e-9;c=np.cross(q,a);t=ph+(i*.7548%1)*6.2832;o=P[i]+q*.02;s=0
        for e in (r*np.cos(t))[:,None]*a+(r*np.sin(t))[:,None]*c+z[:,None]*q:h=TREE.ray_cast(o,e,2.2)[3];s+=1 if h is None else h/2.2
        ao[i]=s/24;v=LP-o;d=np.linalg.norm(v,axis=1);f=np.maximum(0,1-d/13);b=LJ*f*f/(d*d*.25+1.6)*(.2+.8*ao[i])*(.75+.25*(v@q)/np.maximum(d,1e-6))*BOUNCE
        for j in range(5):gl[i,j]+=b[LG==j].sum() # what comes back off the walls
        c=np.maximum(0,(v@q)/np.maximum(d,1e-6)*.85+.15)
        for j in np.nonzero((d<13)&(c>0))[0]:
            if d[j]>.35 and TREE.ray_cast(o,v[j]/d[j],d[j]-.3)[3] is not None:continue
            f=1-d[j]/13;gl[i,LG[j]]+=LI[j]*c[j]*f*f/(d[j]**2*.55+.35)
    return ao,gl
if RAW:
    L=js['scenes'][0]['extras']['lanterns'];LP=np.array([l['p'] for l in L]);LG=np.array([l['g'] for l in L]);LI=[l['i'] for l in L];LJ=np.array(LI);BOUNCE=js['scenes'][0]['extras'].pop('bounce',.42)
    p=[];q=[];ix=[]
    for full,n,key,d,T in OUT:u,first,inv=np.unique(np.c_[np.round(d['POSITION']*1000),np.round(d['NORMAL']*6)].astype(np.int64),axis=0,return_index=True,return_inverse=True);p.append(d['POSITION'][first].astype(float));q.append(d['NORMAL'][first].astype(float));ix.append(inv.ravel())
    P_=np.concatenate(p);N_=np.concatenate(q);w=os.cpu_count()
    with mp.get_context('fork').Pool(w) as po:r=po.map(light,[(P_[j::w*8],N_[j::w*8]) for j in range(w*8)],1)
    ao=np.empty(len(P_));gl=np.empty((len(P_),5))
    for j in range(w*8):ao[j::w*8],gl[j::w*8]=r[j]
    o=0;g=np.sqrt(gl/6)
    for (full,n,key,d,T),i in zip(OUT,ix):
        a=ao[o:o+i.max()+1][i];G=g[o:o+i.max()+1][i];o+=i.max()+1;d['COLOR_0'][:,:3]*=1.6*(.36+.64*a)[:,None];d['COLOR_0'][:,3]=1;d['_GLOW']=G[:,:4].astype(np.float32);z=np.zeros((len(a),4),np.float32);z[:,1]=G[:,4];z[:,3]=1;d['_SKY']=z
    del js['asset']['raw'];log('lit',len(P_),'points',len(L),'lamps')
for full,n,key,d,T in OUT:
    if 'AO' in d:
        a=d.pop('AO');wear=ROUND.get(key,(0,1.))[1]
        # an open corner that sticks out loses its paint; a corner in a nook gets dirt
        d['COLOR_0'][:,:3]*=((.66+.34*a) if RAW else (.48+.52*np.clip(a*1.06,0,1)**1.2))[:,None]
# ---------- write ----------
bin_=[];views=[];acc=[];off=0
def view(x,tg=None):
    global off;x=bytes(x);pad=-len(x)%4;bin_.append(x+b'\0'*pad);views.append(dict(buffer=0,byteOffset=off,byteLength=len(x),**({'target':tg} if tg else {})));off+=len(x)+pad;return len(views)-1
def A_(a,ct,ty,tg=34962,st=None,**k):
    vw=view(a.tobytes(),tg)
    if st:views[vw]['byteStride']=st
    acc.append(dict(bufferView=vw,componentType=ct,type=ty,count=len(a),**k));return len(acc)-1
for im in js.get('images',[]):v=js['bufferViews'][im['bufferView']];im['bufferView']=view(b[O+v['byteOffset']:O+v['byteOffset']+v['byteLength']])
nv=0
for m,(full,n,key,d,T) in zip(js['meshes'],OUT):
    u8=lambda a:np.round(np.clip(a,0,1)*255).astype(np.uint8);d['NORMAL']=np.nan_to_num(d['NORMAL'],nan=.577);nn=np.round(d['NORMAL']*127).astype(np.int8);K=[np.round(d['POSITION']*1e4),np.round(d['TEXCOORD_0']*2048),nn]+[u8(d[k]) for k in('COLOR_0','_GLOW','_SKY') if k in d]
    _,f,inv=np.unique(np.concatenate([k.astype(np.int32) for k in K],1),axis=0,return_index=True,return_inverse=True);T=inv.ravel()[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];P=d['POSITION'][f].astype(np.float32);nv+=len(P)
    at=dict(POSITION=A_(P,5126,'VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=A_(np.c_[np.round(d['NORMAL'][f]*127),np.zeros(len(f))].astype(np.int8),5120,'VEC3',st=4,normalized=True) if RAW else A_(d['NORMAL'][f].astype(np.float32),5126,'VEC3'),TEXCOORD_0=A_(d['TEXCOORD_0'][f].astype(np.float32),5126,'VEC2'))
    for k in('COLOR_0','_GLOW','_SKY'):
        if k in d:at[k]=A_(u8(d[k])[f],5121,'VEC4',normalized=True)
    m['primitives'][0].update(attributes=at,indices=A_(T.astype(np.uint16 if len(P)<65536 else np.uint32).ravel(),5123 if len(P)<65536 else 5125,'SCALAR',34963))
if RAW:js.update(extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'])
js['asset'].update(remaster='Blender '+bpy.app.version_string);js.update(accessors=acc,bufferViews=views,buffers=[dict(byteLength=off)]);J=json.dumps(js,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
open(DST,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+off)+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',off,0x004E4942)+b''.join(bin_));log('wrote',DST,nv,'verts','%.1f MB'%((28+len(J)+off)/1e6))
