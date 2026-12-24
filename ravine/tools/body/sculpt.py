"""Turns the shapes of anatomy.py into meshes with Blender: skin, separate muscles, bones, organs, sewn clothes."""
import bpy,bmesh,math,time
import numpy as np
from anatomy import *
from mathutils.bvhtree import BVHTree
T0=time.time();log=lambda *a:print('%.0fs'%(time.time()-T0),*a,flush=True)
def net(f,lo,hi,S):
    """surface of f<0 as neat quads"""
    n=np.ceil((np.array(hi)-lo)/S).astype(int)+1;B=8;D=np.ones(n,np.float32);g=[np.arange(0,k,B) for k in n];I=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3);c=lo+(I+B/2-.5)*S;v=f(*c.T);on=np.abs(v)<B*S*1.55+.006
    for i,s in zip(I[~on],v[~on]):D[i[0]:i[0]+B,i[1]:i[1]+B,i[2]:i[2]+B]=1 if s>0 else -1
    o=np.stack(np.meshgrid(*[np.arange(B)]*3,indexing='ij'),-1).reshape(-1,3);Q=(I[on][:,None]+o[None]).reshape(-1,3);Q=Q[(Q<n).all(1)]
    for k in range(0,len(Q),400000):q=Q[k:k+400000];D[q[:,0],q[:,1],q[:,2]]=f(*(lo+q*S).T)
    s=D<0;m=n-1;cnt=np.zeros(m,np.int8);acc=np.zeros((*m,3),np.float32);ne=np.zeros(m,np.int8)
    C=[(a>>2&1,a>>1&1,a&1) for a in range(8)];sl=lambda c:tuple(slice(c[k],n[k]-1+c[k]) for k in range(3))
    for c in C:
        for ax in range(3):
            if c[ax]:continue
            d=list(c);d[ax]=1;a,b=D[sl(c)],D[sl(d)];x=(a<0)!=(b<0);t=np.where(x,a/np.where(x,a-b,1),0)
            for k in range(3):acc[...,k]+=np.where(x,t if k==ax else c[k],0)
            ne+=x
    on=ne>0;idx=np.full(m,-1,np.int64);W=np.argwhere(on);idx[on]=np.arange(len(W));P=lo+(W+acc[on]/ne[on][:,None])*S;F=[]
    for ax in range(3):
        u,w=[(1,2),(2,0),(0,1)][ax];a=[slice(1,-1)]*3;a[ax]=slice(0,-1);b=list(a);b[ax]=slice(1,None);A,Bb=s[tuple(a)],s[tuple(b)];E=np.argwhere(A!=Bb)
        if not len(E):continue
        fl=A[tuple(E.T)];e=E.copy();e[:,[k for k in range(3) if k!=ax]]+=1
        def g(du,dw):
            q=e.copy();q[:,u]-=du;q[:,w]-=dw;q=np.minimum(q,m-1);return idx[tuple(q.T)]
        f4=np.stack([g(1,1),g(0,1),g(0,0),g(1,0)],1);f4[~fl]=f4[~fl][:,::-1];F.append(f4[(f4>=0).all(1)])
    return P,np.concatenate(F)
def mesh(name,P,F):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(P).tolist(),[],F.tolist() if isinstance(F,np.ndarray) else F);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.shade_smooth();return ob
def pts(o):
    me=o.data;P=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P);return P.reshape(-1,3).astype(float)
def setp(o,P):o.data.vertices.foreach_set('co',np.asarray(P,np.float32).ravel());o.data.update()
def apply(o,*mods):
    bpy.context.view_layer.objects.active=o
    for ty,k in mods:
        m=o.modifiers.new('m',ty)
        for a,b in k.items():setattr(m,a,b)
        bpy.ops.object.modifier_apply(modifier=m.name)
    return o
def copy(o,name):
    q=o.copy();q.data=o.data.copy();q.name=name;bpy.context.collection.objects.link(q);return q
def tris(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def thin(o,n):
    t=tris(o)
    if t>n:apply(o,('DECIMATE',dict(ratio=n/t)))
    return o
def tube(P,w,h=None,N=None,sides=10,cap_=True,twist=None):
    """a tube along P. w half width, h half thickness along N (both may change along it)"""
    P=np.asarray(P,float);n=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    if N is None:
        N=np.zeros((n,3));q=np.cross(T[0],[.3,.8,.5]);N[0]=q/np.linalg.norm(q)
        for i in range(1,n):q=N[i-1]-T[i]*(N[i-1]@T[i]);N[i]=q/np.linalg.norm(q)
    N=N-T*(N*T).sum(1,keepdims=True);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;B=np.cross(T,N);w=np.broadcast_to(w,n);h=w if h is None else np.broadcast_to(h,n);a=np.arange(sides)/sides*2*np.pi
    V_=(P[:,None]+B[:,None]*(np.cos(a)[None]*w[:,None])[...,None]+N[:,None]*(np.sin(a)[None]*h[:,None])[...,None]).reshape(-1,3);F=[]
    for i in range(n-1):
        for j in range(sides):k=(j+1)%sides;F.append((i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j))
    if cap_:F+=[tuple(range(sides))[::-1],tuple((n-1)*sides+j for j in range(sides))]
    return V_,F
def spline(P,n):
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return CubicSpline(d,P)(np.linspace(0,d[-1],n)) if len(P)>2 else P[0]+(P[-1]-P[0])*np.linspace(0,1,n)[:,None]
# ---------- muscles: each one a flat bundle laid on the body under the skin. (name, points it runs through, half width, half thickness) ----------
def muscles():
    L=[]
    def m(n,P,w,t,sides=2,ten=.1,depth=.017):L.append((n,P,w,t,ten,depth));sides==2 and L.append((n,[V(-p[0],p[1],p[2]) for p in P],w,t,ten,depth))
    fan=lambda a,b,c,d,n:[(mix(V(*a),V(*b),i/(n-1)),mix(V(*c),V(*d),i/(n-1))) for i in range(n)]
    A=lambda t,o=(0,0,0):at(SH,t,o)
    for i,(p,q) in enumerate(fan((.012,.985,-.1),(.02,.845,-.12),A(.085,(-.012,.012,-.07)),A(.075,(-.02,-.03,-.06)),6)):m('pec',[p,(p+q)/2+V(0,-.004,-.05),q],.0235,.0125,ten=.07)
    for i in range(5):
        y=.80-i*.05;m('abs',[V(.026,y,-.15),V(.027,y-.024,-.15),V(.026,y-.046,-.15)],.0235,.012,ten=.16)
    for i in range(6):y=.86-i*.043;m('oblique',[V(.16,y+.03,.02),V(.15,y,-.06),V(.066,y-.045,-.13)],.0225,.0095,ten=.14)
    for i,(p,q) in enumerate(fan((.02,.9,.2),(.03,.64,.2),(.17,.93,.08),(.165,.87,.05),7)):m('lat',[p,(p+q)/2+V(.03,-.01,.06),q],.0265,.0105,ten=.16)
    for i,(p,q) in enumerate(fan((.012,1.09,.12),(.014,.86,.18),(.17,1.03,.05),(.13,.97,.15),6)):m('trap',[p,(p+q)/2+V(0,.01,.03),q],.025,.010,ten=.12)
    for i in range(3):m('back',[V(.022+.014*i,.86,.2),V(.024+.014*i,.72,.2),V(.02+.012*i,.58,.2)],.009,.009,ten=.1,depth=.02)
    for i,(o,e) in enumerate([((-.03,.03,-.07),(0,0,-.02)),((0,.06,-.03),(.01,.01,0)),((.0,.06,.04),(.01,.01,.015)),((-.03,.03,.09),(0,0,.03))]):m('delt',[A(-.02,o),A(.055,V(*o)*1.1),A(.15,V(*e)+SIDE*.05)],.0215,.0135,ten=.1,depth=.018)
    for z in(-.02,.004):m('bicep',[A(.055,V(0,0,-.05)),A(.17,V(0,0,-.06+z)-SIDE*.01),A(.30,(0,0,-.05))],.0165,.0165,ten=.17)
    for s in(-1,0,1):m('tricep',[A(.05,V(0,0,.05)+SIDE*.02*s),A(.17,V(0,0,.06)+SIDE*.03*s),A(.315,V(0,0,.045)+SIDE*.008*s)],.0165,.0145,ten=.2)
    for i in range(9):
        a=i/9*2*np.pi;o=SIDE*np.cos(a)*.05+V(0,0,np.sin(a)*.05);m('forearm',[A(.33+.01*(i%2),o),A(.42,o),A(.53,o*.9),A(.625,o*.7)],.0125,.0105,ten=.3,depth=.0135)
    for i in range(3):m('thenar',[A(.655,V(0,0,-.02+.018*i)-SIDE*.03),A(.70,V(0,0,-.02+.018*i)-SIDE*.03)],.0105,.008,ten=.08,depth=.010)
    for i,p in enumerate(FIN):m('fing',[A(.665,V(0,0,p[0][2]*.7)+SIDE*.03),p[0]+SIDE*.02,p[1]+SIDE*.02,p[3]+SIDE*.01],.0042,.0036,ten=.9,depth=.0085)
    H=lambda x,y,z:V(HP[0]+x,y,z)
    for x,z in((-.03,-.05),(.012,-.075),(.055,-.045)):m('quad',[H(x*.6,.52,z-.03),H(x*1.2,.42,z-.05),H(x*.5+.012,.315,z-.02)],.0245,.0165,ten=.13,depth=.018)
    m('sart',[H(.05,.55,-.07),H(-.01,.45,-.1),H(-.055,.35,-.03),H(-.03,.27,.0)],.0105,.008,ten=.06,depth=.012)
    for x in(-.035,.012,.05):m('ham',[H(x*.7,.5,.1),H(x,.42,.12),H(x*.9+.014,.3,.06)],.0215,.0155,ten=.17,depth=.018)
    for i in range(4):m('add',[H(-.06,.50-.018*i,-.01+.018*i),H(-.075,.45-.02*i,0),H(-.05,.38-.02*i,.0)],.0145,.011,ten=.1,depth=.016)
    for i,(p,q) in enumerate(fan((.025,.6,.17),(.03,.52,.17),(.17,.56,.06),(.17,.47,.06),5)):m('glute',[p,(p+q)/2+V(.02,0,.05),q],.0205,.0165,ten=.08,depth=.018)
    K=lambda x,y,z:V(KN[0]+x,y,z)
    for x in(-.028,.026):m('calf',[K(x*.7,.29,.05),K(x,.215,.08),K(x*.35,.12,.06),V(.115,.06,.075)],.0205,.0165,ten=.36,depth=.015)
    for x,z in((-.05,0),(-.022,-.05),(.012,-.05),(.04,-.03),(.055,.01)):m('shin',[K(x,.262,z),K(x,.19,z),K(x*.8,.075,z*.9)],.0125,.0105,ten=.3,depth=.0125)
    for i in range(4):m('toe',[V(.1+i*.012,.09,-.02),V(.092+i*.018,.06,-.07),V(.081+i*.0245,.04,-.13)],.0038,.0034,ten=.9,depth=.008)
    for x,z in((.02,-.05),(.05,-.02),(.055,.03)):m('neck',[V(x*.45+.006,1.0,z*.6-.045),V(x,1.08,z),V(x*1.1,1.15,z)],.018,.0105,ten=.1,depth=.014)
    Q=lambda x,y,z:V(x,y+HY,z+HZ)
    for i in range(4):m('jaw',[Q(.085,.012-.01*i,-.02+.02*i),Q(.085,-.03,-.0+.014*i),Q(.07,-.075,.0+.012*i)],.0092,.009,ten=.12,depth=.0085)
    for i in range(5):a=-.5+i*.42;m('temple',[Q(.09,.02,.0),Q(.11,.06,.0+.03*i-.02),Q(.075,.11-.012*abs(i-2),-.02+.04*i)],.0115,.006,ten=.12,depth=.0075)
    for i in range(4):
        r=.011+i*.0062;a=np.linspace(0,2*np.pi,13);L+=[('eye',[Q(s*EYE[0]+np.cos(t)*r*1.15,EYE[1]+np.sin(t)*r,-.1) for t in a],.0036,.003,0,.006) for s in(1,-1)]
        x=np.linspace(-1,1,9);L.append(('lip',[Q(.05*t,-.052-.0-.008*t*t+.0055*i,-.13) for t in x],.0034,.0034,0,.006));L.append(('lip',[Q(.045*t,-.071-.008*t*t-.0052*i,-.13) for t in x],.0032,.0034,0,.006))
    for i in range(3):m('zyg',[Q(.07,-.0-.006*i,-.03),Q(.055,-.03,-.08),Q(.036,-.05,-.12)],.0054,.0045,ten=.1,depth=.007)
    for i in range(3):m('front',[Q(.014+.018*i,.045,-.1),Q(.014+.02*i,.075,-.06),Q(.015+.02*i,.1,-.01)],.0092,.004,ten=.1,depth=.0065)
    return L
def lay(L,n=17):
    """the middle lines of all muscles, moved onto the body at their depth, and which way is out"""
    q=np.stack([spline(m[1],n) for m in L]);dp=np.repeat([m[5] for m in L],n)
    for _ in range(3):
        q=onto(q.reshape(-1,3),body,-dp,4).reshape(-1,n,3);r=q.copy();r[:,1:-1]=(q[:,:-2]+q[:,2:]+2*q[:,1:-1])/4;q=r
    q=onto(q.reshape(-1,3),body,-dp,2);return q.reshape(-1,n,3),grad(body,q,.004).reshape(-1,n,3)
def flesh():
    """every muscle laid over a dark core, then welded into one skin. Also gives points to colour it by"""
    P=[];F=[];K=[];n=0
    def put(v,f):
        nonlocal n
        P.append(v);F.extend([tuple(i+n for i in q) for q in f]);n+=len(v)
    p,f=net(lambda x,y,z:body(x,y,z)+.0195-.006*ss(1.08,1.13,y)-.0075*ss(.5,.58,np.abs(x))-.0075*ss(.1,.07,y)-.0055*ss(.70,.73,armT(x,y,z)),V(-.9,-.02,-.24),V(.9,1.45,.24),.0085);put(p,f.tolist())
    Ms=muscles();Cs,Ns=lay(Ms)
    for i,(nm,q,w,h,ten,depth) in enumerate(Ms):
        c,N=Cs[i],Ns[i];t=np.linspace(0,1,len(c));e=np.minimum(1,np.minimum(t,1-t)/.32) if ten else np.ones(len(c));s=mix(.34,1,np.sin(e*np.pi/2)**1.3) if ten else e;v,f=tube(c,w*s,h*mix(.5,1,s),N,10);put(v,f)
        tn=np.minimum(t,1-t);k=ss(ten,ten*.35,tn) if 0<ten<.8 else np.full(len(c),1. if ten else 0.);T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);B=np.cross(T,N)
        for u in(-.8,0,.8):K.append(np.c_[c+B*(w*s*u)[:,None],T,np.full(len(c),i),k])
    o=mesh('muscle',np.concatenate(P),F);apply(o,('REMESH',dict(mode='VOXEL',voxel_size=.0036)),('SMOOTH',dict(factor=.5,iterations=2)));return o,np.concatenate(K)
# ---------- clothes ----------
def sheet(f,off,keep,S,lo,hi,name):
    """a piece of cloth: the part of the body's surface where keep<0, with a clean hem"""
    P,F=net(lambda x,y,z:f(x,y,z)-off,lo,hi,S);k=keep(*P.T);F=F[(k[F]<0).any(1)&(k[F]<S*1.2).all(1)];u,i=np.unique(F,return_inverse=True);P=P[u];F=i.reshape(-1,4);k=keep(*P.T);e=np.concatenate([F[:,[a,(a+1)%4]] for a in range(4)]);se=np.sort(e,1);q,c=np.unique(se,axis=0,return_counts=True);rim=np.unique(q[c==1])
    g=grad(lambda x,y,z:keep(x,y,z),P[rim]);P[rim]-=g*np.clip(k[rim],-S,S)[:,None];return mesh(name,P,F),rim
soft=lambda x,y,z:body(x,y,z,False)
def shirtK(x,y,z):
    a=armT(x,y,z);l=np.abs(x);hem=.572+.006*np.sin(x*31+z*20)-y;sleeve=np.where(l>.17,a-.205,-1);col=y-(1.022+.30*(z-.02)+1.1*np.maximum(0,l-.078));return np.maximum.reduce([hem,sleeve,col])
def shortsK(x,y,z):return np.maximum(y-.618,.315+.012*np.sign(x)*0+.08*np.abs(np.abs(x)-.1)-y)
def sew(o,rim,hold,grow,frames,hard):
    """let the cloth fall on the body: a bit too big, so it folds"""
    P=pts(o);g=o.vertex_groups.new(name='pin');h=hold(*P.T)
    for i in np.nonzero(h>0)[0]:g.add([int(i)],float(h[i]),'REPLACE')
    m=o.modifiers.new('c','CLOTH');s=m.settings;s.quality=6;s.mass=.25;s.tension_stiffness=s.compression_stiffness=18;s.shear_stiffness=6;s.bending_stiffness=hard;s.shrink_min=-grow;s.vertex_group_mass='pin';s.effector_weights.gravity=1;c=m.collision_settings;c.distance_min=.004;c.collision_quality=3;c.use_self_collision=True;c.self_distance_min=.003;m.point_cache.frame_end=frames
    sc=bpy.context.scene;sc.gravity=(0,-9.8,0)
    for f in range(1,frames+1):sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg).data;Q=np.empty(len(e.vertices)*3,np.float32);e.vertices.foreach_get('co',Q);o.modifiers.clear();o.vertex_groups.clear();Q=Q.reshape(-1,3).astype(float);sc.frame_set(1);nb=np.unique(np.sort(np.concatenate([[(p.vertices[a],p.vertices[(a+1)%len(p.vertices)]) for a in range(len(p.vertices))] for p in o.data.polygons]),1),axis=0,return_counts=True);E=nb[0][nb[1]==1]
    for _ in range(4):
        S_=np.zeros_like(Q);c_=np.zeros(len(Q))
        for a,b in((0,1),(1,0)):np.add.at(S_,E[:,a],Q[E[:,b]]);np.add.at(c_,E[:,a],1)
        k=c_>0;Q[k]=Q[k]*.5+S_[k]/c_[k][:,None]*.5
    d=soft(*Q.T);low=.0055;b=d<low
    if b.any():Q[b]+=grad(soft,Q[b])*(low-d[b])[:,None]
    setp(o,Q);return o
def clothes():
    lo,hi=V(-.5,.25,-.26),V(.5,1.2,.28);P,F=net(soft,V(-.9,-.02,-.24),V(.9,1.2,.24),.012);b=mesh('dummy',P,F);b.modifiers.new('k','COLLISION');b.collision.thickness_outer=.004;b.collision.cloth_friction=12
    sh,r=sheet(soft,.0075,shortsK,.0095,lo,hi,'shorts');sew(sh,r,lambda x,y,z:ss(.585,.6,y)*1.,.07,26,.6);b2=copy(sh,'k2');b2.modifiers.new('k','COLLISION');b2.collision.thickness_outer=.003
    t,r=sheet(lambda x,y,z:smin(soft(x,y,z),_belt(x,y,z),.03),.0095,shirtK,.0095,lo,hi,'shirt');sew(t,r,lambda x,y,z:np.maximum(ss(.012,.0,np.abs(shirtK(x,y,z)))*(y>.96)*(np.abs(x)<.12),0),.028,30,.35);bpy.data.objects.remove(b);bpy.data.objects.remove(b2)
    for o in(sh,t):apply(o,('SUBSURF',dict(levels=1,render_levels=1)))
    return t,sh
_belt=ell((0,.6,.02),(.165,.09,.135))
