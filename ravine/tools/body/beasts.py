"""Builds the animals of the endless forest, and what is inside them, with Blender: python beasts.py [lite]  ->  beasts.glb (or beasts_lite.glb), under a minute.
They face +z, 1 unit = 1 metre. COLOR_0's alpha says what a point is: 1 = hide, .5 = the meat under it, .2 = bones and guts, .06 = horn, 0 = eyes. The game cuts the hide open by these, so keep them."""
import sys,os,json,struct,math
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import multiprocessing as mp
from sculpt import *
LITE='lite' in sys.argv;OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..');Q=1.5 if LITE else 1.
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
def grad(f,P,e):return nrm(np.stack([f(*(P+d).T)-f(*(P-d).T) for d in np.eye(3)*e],1))
def lerp(a,b,t):t=np.asarray(t,float);return a+(np.asarray(b,float)-a)*(t[:,None] if t.ndim else t)
col=lambda c,n:np.tile(np.array(c,float),(n,1))
def legs(F,G_,H,I):
    B=[]
    for s,n in((1,'L'),(-1,'R')):
        for k,p,c in(('f',1,F),('g',None,G_),('h',0,H),('i',None,I)):B.append([k+n,p,c[0]*s,c[1],c[2]])
    return B
class Beast:
    def __init__(s,name,k,bones,legs_,**kw):
        s.name=name;s.k=k;s.__dict__.update(kw);s.B=[list(b) for b in bones]
        for b in legs_:s.B.append([b[0],len(s.B)-1 if b[1] is None else b[1],*b[2:]])
        s.id={b[0]:i for i,b in enumerate(s.B)};s.J=np.array([b[2:] for b in s.B],float);s.parts=[];s.cuts=[];s.out=[];s.G=np.random.default_rng(5)
    def add(s,b,f,k=None):s.parts.append((s.id[b],f,k or s.k))
    def two(s,b,f,k=None):
        s.add(b+'L',f,k);s.add(b+'R',lambda x,y,z:f(-x,y,z),k)
    def raw(s,x,y,z):
        d=np.ones(np.broadcast(x,y,z).shape)
        for _,f,k in s.parts:d=smin(d,f(x,y,z),k)
        for f,k in s.cuts:d=cut(d,f(x,y,z),k)
        return d
    def pull(s,P):
        L={}
        for b,f,_ in s.parts:v=f(*P.T);L[b]=np.minimum(L[b],v) if b in L else v
        W=np.full((len(P),len(s.B)),9.)
        for b,v in L.items():W[:,b]=v
        W=np.exp(-(W-W.min(1,keepdims=True))/(s.k*.45));return W
    def put(s,P,N,C,a,F,W=None):
        if callable(W):W=W(P)
        if isinstance(W,str):w=np.zeros((len(P),len(s.B)));w[:,s.id[W]]=1;W=w
        elif W is None:W=s.pull(P)
        o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);w=np.where(w<.02,0,w);w/=w.sum(1,keepdims=True);T_=[]
        for f in F:T_+=[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
        s.out.append((P,N,np.c_[cl(C),np.full(len(P),a) if np.isscalar(a) else a],o,w,np.array(T_)))
    def tube(s,P,w,c,a=.2,h=None,sides=8,bone=None):
        P=np.asarray(P,float);v,F=tube(P,w,h,sides=sides if not LITE else max(5,sides*2//3));F=[f[::-1] for f in F];n=len(v)//len(P);o=np.repeat(P,n,0);s.put(v,nrm(v-o),c(v) if callable(c) else col(c,len(v)),a,F,bone)
    def solid(s,f,lo,hi,S,c,a,bone=None,n=None):
        P,F=net(f,V(*lo),V(*hi),S*Q);o=mesh('x',P,F)
        if n:thin(o,n//(3 if LITE else 1))
        P=pts(o);F=[tuple(p.vertices) for p in o.data.polygons];N=grad(f,P,S*.6);s.put(P,N,c(P,N) if callable(c) else col(c,len(P)),a,F,bone);bpy.data.objects.remove(o)
    def eyes(s,c,r,iris=(.05,.022,.008)):
        c=V(*c)
        for q in(1,-1):
            n=(8,12) if LITE else (14,20);t=np.linspace(0,np.pi,n[0]);a=np.linspace(0,2*np.pi,n[1],endpoint=False);T_,A=np.meshgrid(t,a,indexing='ij');d=np.stack([np.cos(T_)*q,np.sin(T_)*np.sin(A),np.sin(T_)*np.cos(A)],-1).reshape(-1,3);u=T_.ravel();C=lerp(col((.003,.002,.002),len(d)),iris,ss(.42,.5,u)*ss(.95,.8,u));F=[(i*n[1]+j,i*n[1]+(j+1)%n[1],(i+1)*n[1]+(j+1)%n[1],(i+1)*n[1]+j)[::q] for i in range(n[0]-1) for j in range(n[1])];s.put(c*V(q,1,1)+d*r,d,C,0.,F,'head')
    def build(s):
        skin=lambda x,y,z:s.raw(x,y,z)-s.rough*(noise(x*s.nf,y*s.nf,z*s.nf)+.5*noise(x*s.nf*2.7,y*s.nf*2,z*s.nf*2.2)) # hide, in small steps near the face
        P,F=net(skin,V(*s.lo),V(*s.hi),s.grid*(1.25 if LITE else 1));o=mesh('hide',P,F);g=o.vertex_groups.new(name='fine')
        fine=s.keep(pts(o))
        for i in range(11):
            q=np.where((fine*10).round()==i)[0]
            if len(q):g.add(q.tolist(),i/10,'REPLACE')
        n=s.tris//(3 if LITE else 1);apply(o,('DECIMATE',dict(ratio=min(1,n/tris(o)),vertex_group='fine',vertex_group_factor=.35,invert_vertex_group=True)));P=pts(o);F=[tuple(p.vertices) for p in o.data.polygons];N=grad(skin,P,s.grid*.5)
        ao=.42+.58*cl(s.raw(*(P+N*s.h*.07).T)/(s.h*.062));C=s.col(P,N)*ao[:,None];W=s.pull(P);s.put(P,N,C,1.,F,W)
        # fur: tapered locks that lie along the body and break up its outline
        T_=np.array([(f[0],f[i],f[i+1]) for f in F for i in range(1,len(f)-1)]);ar=np.linalg.norm(np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]),axis=1);m=int(s.fur*(.33 if LITE else 1));t=T_[s.G.choice(len(ar),m,p=ar/ar.sum())];w=s.G.dirichlet((1,1,1),m);p=(P[t]*w[...,None]).sum(1);n_=nrm((N[t]*w[...,None]).sum(1));L=s.hair(p,n_)*s.G.uniform(.65,1.35,m);ok=L>.004*s.h
        p,n_,L,t,w=[q[ok] for q in(p,n_,L,t,w)];m=len(p);d=s.lie(p);d=nrm(d-n_*(d*n_).sum(1,keepdims=True)*.95);lf=s.lift(p,n_);e=nrm(d+n_*lf[:,None]+s.G.normal(0,.13,(m,3)));sd=nrm(np.cross(e,n_))*(s.blade*(1.5 if LITE else 1)*s.G.uniform(.7,1.3,m))[:,None];c=(C[t]*w[...,None]).sum(1)*s.G.uniform(.55,1.4,m)[:,None];b=p-n_*s.h*.002;mid=b+e*(L*.55)[:,None]+n_*(L*.06)[:,None];tip=b+e*L[:,None]-n_*(L*.10)[:,None];k=np.arange(m)[:,None]*5;s.put(np.stack([b+sd,b-sd,mid+sd*.7,mid-sd*.7,tip],1).reshape(-1,3),np.repeat(n_,5,0),np.repeat(c,5,0)*np.tile([.7,.7,1.05,1.05,1.45],m)[:,None],1.,np.concatenate([k+[0,1,3],k+[0,3,2],k+[2,3,4]]),np.repeat((W[t]*w[...,None]).sum(1),5,0))
        s.inside();s.extra(s)
        log(s.name,'hide',tris(o),'all',sum(len(q[5]) for q in s.out));bpy.data.objects.remove(o);return s
    def inside(s):
        c,r=V(*s.open['c']),V(*s.open['r']);h=s.h;R=s.ribs;f=60/h**.5
        fib=lambda x,y,z:np.abs(np.sin((y*.75+z*.6+.02*h*noise(x*9/h,y*9/h,z*9/h))*150/h))
        meat=lambda x,y,z:np.maximum(np.maximum(s.raw(x,y,z)+s.thick*(1-.12*fib(x,y,z))-s.thick*.25*noise(x*11/h,y*7/h,z*9/h),np.abs(z-c[2])-r[2]*1.6),c[1]-r[1]*2-y)
        def mc(P,N):
            x,y,z=P.T;q=fib(x,y,z);m=.8+.35*noise(x*f,y*f*.4,z*f);C=np.array([.125,.011,.009])*m[:,None]*(.45+.55*q)[:,None];return lerp(C,(.33,.2,.115),np.maximum(ss(.18,.03,q)*.55,ss(.3,.6,fbm(x*14/h,y*9/h,z*14/h))*.75)) # red bundles with fat between them
        lo=V(*s.lo);hi=V(*s.hi);lo[2]=c[2]-r[2]*1.75;hi[2]=c[2]+r[2]*1.75;lo[1]=c[1]-r[1]*2.2;s.solid(meat,lo,hi,s.grid*1.35,mc,.5,None,s.tris//4)
        def bone(P):x,y,z=P.T;k=.8+.25*noise(x*f*2,y*f*2,z*f*2);return lerp(np.array([.4,.29,.175])*k[:,None],(.15,.016,.012),ss(.1,.5,noise(x*f*.7+3,y*f*.7,z*f*.7))*.85)
        for i in range(R['n']):
            u=i/(R['n']-1);z=mix(R['z0'],R['z1'],u);sh=1-.35*(abs(u-.5)*2)**2;a=np.linspace(0,2.75,8 if LITE else 16)
            for q in(1,-1):s.tube(np.stack([q*np.sin(a)*R['rx']*sh,R['cy']+np.cos(a)*R['ry']*sh,z-.09*R['ry']*a*1.6],1),R['w']*(1.3-.5*a/2.75),bone,h=R['w']*.6*(1-.3*a/2.75))
        zz=np.arange(R['z0']-R['w']*9,R['z1'],R['w']*3.6);y0=R['cy']+R['ry']
        for z in zz:
            s.tube([V(0,y0,z-R['w']*1.4),V(0,y0,z-R['w']),V(0,y0,z+R['w']),V(0,y0,z+R['w']*1.4)],np.array([1.5,1.9,1.9,1.5])*R['w'],bone);s.tube([V(0,y0,z),V(0,y0+R['w']*4.4,z-R['w']*1.6)],np.array([1.,.45])*R['w'],bone,h=np.array([1.5,.8])*R['w'],sides=6)
        g=s.gut;rng=s.G;n=26 # the gut: a long rope folded back and forth, with its frill of fat
        K=[c+V(-c[0]*.55+(1 if i%2 else -1)*r[0]*.33+rng.normal(0,.12)*r[0],-r[1]*.18+math.sin(i*2.1)*r[1]*.30+rng.normal(0,.10)*r[1],-r[2]*.50+i/(n-1)*r[2]*.84+rng.normal(0,.05)*r[2]) for i in range(n)];Pg=spline(K,90 if LITE else 210);u=np.arange(len(Pg))
        def gc(P):x,y,z=P.T;k=.8+.3*noise(x*f,y*f,z*f);v=(1-np.abs(noise(x*f*.6+3,y*f*.6,z*f*.6)))**9;return lerp(np.array([.24,.075,.06])*k[:,None],(.11,.008,.012),v*.8)
        s.tube(Pg,g*(1+.13*np.sin(u*(2.6 if LITE else 1.25))),gc,sides=10)
        org=lambda P,a,v:lerp(np.array(a)*(.75+.4*noise(*(P*f).T))[:,None],v,(1-np.abs(noise(*(P*f*.7+5).T)))**10*.8)
        for q,rr_,cc,vv in((V(-c[0]*.5,r[1]*.18,r[2]*.52),V(.52,.34,.16),(.075,.009,.007),(.12,.015,.01)),(V(-c[0]*.35,r[1]*.05,-r[2]*.02+r[2]*.36),V(.30,.36,.15),(.24,.12,.08),(.2,.03,.02)),(V(-c[0]*.75,r[1]*.1,r[2]*.92),V(.26,.36,.17),(.16,.012,.012),(.3,.12,.06)),(V(-c[0]*.35,r[1]*.45,r[2]*.95),V(.26,.36,.34),(.24,.085,.08),(.09,.01,.014))):
            e=ell(c+q,r*rr_);s.solid(lambda x,y,z:e(x,y,z)-.02*h*noise(x*13/h,y*13/h,z*13/h),c+q-r*rr_*1.5-.02*h,c+q+r*rr_*1.5+.02*h,s.grid*.9,lambda P,N:org(P,cc,vv),.2,None,900)
def lids(s,c,r,ax): # a socket for the eye: a ball of skin with an almond slit
    s.add('head',both(ell(c,(r*1.34,r*1.3,r*1.42))),r*.9);s.cuts.append((both(turned(ell(V(*c)+V(r*1.05,0,r*.12),(r*1.0,r*.66,r*1.12)),c,(1,0,0),ax)),r*.25))
def horn(P,k):x,y,z=P.T;return .75+.3*noise(x*k,y*k*.25,z*k)
# ---------- deer ----------
def deer():
    s=Beast('deer',.075,[['body',-1,0,1.0,-.1],['chest',0,0,1.02,.25],['neck',1,0,1.1,.44],['head',2,0,1.33,.69],['tail',0,0,1.12,-.6]],legs((.1,.86,.36),(.1,.47,.4),(.1,.92,-.42),(.1,.52,-.6)),h=1.,rad=.2,axis=[1.0,-.42,.4],lo=(-.32,-.03,-.82),hi=(.32,1.7,1.24),grid=.0105,tris=27000,rough=.0022,nf=30,fur=6500,blade=.0026,thick=.02,open=dict(c=[.17,.93,.0],r=[.2,.2,.33]),ribs=dict(rx=.135,ry=.165,cy=1.0,z0=-.02,z1=.36,n=9,w=.0085),gut=.024)
    a,t=s.add,s.two
    a('body',ell((0,1.0,-.06),(.165,.215,.40)));a('body',ell((0,.93,.02),(.15,.17,.30)));a('body',ell((0,1.035,-.42),(.15,.175,.22)));a('body',cap((0,1.17,-.5),(0,1.185,.2),.045,.05),.06);a('chest',ell((0,.965,.28),(.155,.225,.25)));a('chest',ell((0,.85,.42),(.07,.10,.12)),.07);a('chest',ell((0,1.16,.28),(.05,.08,.17)))
    a('neck',cap((0,1.05,.40),(0,1.22,.575),.135,.088));a('neck',cap((0,1.2,.56),(0,1.36,.69),.088,.066));a('neck',cap((0,.98,.47),(0,1.3,.72),.045,.034),.06);a('neck',both(cap((.075,1.0,.44),(.04,1.32,.68),.04,.03)),.05)
    a('head',ell((0,1.425,.76),(.056,.064,.10)),.04);a('head',ell((0,1.453,.80),(.042,.032,.06)),.03);a('head',cap((0,1.412,.84),(0,1.354,1.0),.044,.026),.04);a('head',cap((0,1.375,.79),(0,1.327,.965),.032,.017),.03);a('head',both(ell((.036,1.385,.79),(.024,.042,.05))),.025);a('head',ell((0,1.347,1.0),(.029,.025,.024)),.015);a('head',both(cap((.045,1.452,.79),(.052,1.448,.86),.012,.009)),.018)
    lids(s,(.056,1.43,.835),.0165,.2)
    a('head',both(turned(ell((.135,1.495,.69),(.085,.040,.022)),(.135,1.495,.69),(0,0,1),.42)),.014);s.cuts.append((both(turned(ell((.142,1.497,.708),(.070,.028,.017)),(.142,1.497,.708),(0,0,1),.42)),.006))
    s.cuts.append((both(ell((.017,1.357,1.020),(.007,.005,.012))),.004));s.cuts.append((both(ell((.020,1.328,.985),(.02,.0022,.045))),.003))
    t('f',ell((.108,.93,.33),(.05,.17,.095)),.06);t('f',ell((.118,.82,.30),(.040,.10,.075)),.05);t('f',cap((.1,.80,.36),(.1,.5,.395),.047,.025),.04);t('f',ell((.108,.67,.375),(.031,.10,.040)),.03);t('g',ell((.1,.47,.405),(.026,.042,.030)),.02);t('g',cap((.1,.45,.4),(.1,.12,.385),.0185,.0165),.025);t('g',cap((.1,.44,.383),(.1,.13,.368),.008,.008),.012);t('g',ell((.1,.105,.388),(.021,.024,.024)),.015);t('g',cap((.1,.09,.392),(.1,.055,.41),.0175,.0195),.012)
    t('h',ell((.098,.93,-.42),(.066,.19,.145)),.06);t('h',ell((.11,.82,-.35),(.045,.12,.075)),.05);t('h',ell((.095,.84,-.52),(.045,.13,.06)),.05);t('h',cap((.105,.74,-.41),(.1,.55,-.575),.056,.026),.045);t('i',ell((.1,.53,-.6),(.022,.040,.032)),.02);t('i',cap((.1,.60,-.585),(.1,.525,-.628),.011,.013),.015);t('i',cap((.1,.52,-.595),(.1,.12,-.53),.0205,.0175),.025);t('i',ell((.1,.105,-.525),(.021,.024,.024)),.015);t('i',cap((.1,.09,-.523),(.1,.055,-.505),.0175,.0195),.012)
    for n,z in(('g',.425),('i',-.49)):
        t(n,lambda x,y,z_,z=z:np.minimum(*[cut(cap((.1+q*.0105,.055,z-.016),(.1+q*.0125,.014,z+.008),.013,.0165)(x,y,z_),y-.002,.002) for q in(1,-1)]),.005);t(n,ell((.1,.086,z-.047),(.017,.010,.008)),.005)
    a('tail',ell((0,1.06,-.63),(.026,.075,.022)),.025)
    def C(P,n):
        x,y,z=P.T;f=.88+.22*noise(x*9,y*7,z*9)+.12*noise(x*60,y*30,z*24);c=np.array([.070,.033,.0145])*f[:,None];c=lerp(c,(.044,.019,.009),.75*ss(.2,.9,n[:,1])*ss(.95,1.1,y)*ss(.1,.02,np.abs(x)));c=lerp(c,(.058,.034,.02),ss(.55,.40,y)*.7)
        w=np.maximum.reduce([ss(-.15,-.75,n[:,1])*ss(.70,.80,y)*.9,ss(-.5,-.62,z)*ss(.85,1,y)*.9*ss(.12,.05,np.abs(x)),ss(1.33,1.28,y)*ss(1.12,1.23,y)*ss(.63,.69,z)*ss(.05,.02,np.abs(x))*.75,ss(.030,.021,np.hypot((y-1.43),(z-.835)*.8))*ss(.03,.05,np.abs(x))*.55,ss(.09,.10,np.abs(x))*ss(1.44,1.47,y)*ss(.695,.704,z)*.7,ss(1.345,1.335,y)*ss(.86,.92,z)*.8]);c=lerp(c,(.23,.175,.115),w)
        k=np.maximum.reduce([ss(1.004,1.014,z)*ss(1.325,1.335,y),ss(.066,.052,y),ss(.0205,.0165,np.sqrt((np.abs(x)-.058)**2*.3+(y-1.43)**2+(z-.836)**2*.7))*(np.abs(x)>.04),.4*ss(1.36,1.42,y)*ss(.86,.93,z)]);return lerp(c,(.011,.009,.008),k)
    s.col=C;s.keep=lambda P:np.maximum(ss(.62,.74,P[:,2])*ss(1.2,1.3,P[:,1]),.55*ss(.6,.4,P[:,1]))
    s.hair=lambda p,n:np.where(p[:,1]<.09,0,np.where(p[:,1]<.45,.009,np.where((p[:,2]>.76)&(p[:,1]>1.23),np.where(p[:,2]>.98,0,.008),np.where((p[:,2]<-.55)&(p[:,1]>.9),.062,np.where((p[:,2]>.45)&(p[:,1]<1.3)&(n[:,1]<-.1),.048,.026)))))
    def lie(p):
        d=col((0,-.42,-1),len(p));d=np.where(((p[:,1]>1.15)&(p[:,2]>.4))[:,None],V(0,-.7,-.7),d);return np.where((p[:,1]<.75)[:,None],V(0,-1,-.15),d)
    s.lie=lie;s.lift=lambda p,n:np.full(len(p),.16)
    def ex(s):
        s.eyes((.056,1.43,.835),.0165)
        L=[]
        beam=spline([V(.034,1.462,.735),V(.07,1.575,.67),V(.165,1.70,.63),V(.222,1.83,.67),V(.2,1.975,.76)],15);L.append(path(beam,lambda t:mix(.0175,.0045,t**.8),.004))
        for i,d in((1,(.012,.055,.13)),(5,(.03,.12,.085)),(8,(.055,.13,.06)),(11,(.05,.11,-.03))):
            q=beam[i];L.append(path(spline([q,q+V(*d)*V(.45,.25,.62),q+V(*d)],7),lambda t:mix(.0115,.0024,t),.003))
        L.append(ell(beam[0]+V(.002,.008,-.004),(.0255,.011,.0255)));u=uni(L,.012);f=lambda x,y,z:u(np.abs(x),y,z)-.0011*np.sin(np.arctan2(z-.68,np.abs(x)-.13)*26+y*30)-.0016*noise(x*130,y*45,z*130)
        def hc(P,N):x,y,z=P.T;k=horn(P,70);return lerp(np.array([.115,.072,.042])*k[:,None],(.36,.27,.17),ss(1.72,1.98,y)*.65+.2*ss(.8,.88,z))
        s.solid(f,(-.31,1.44,.56),(.31,2.0,.93),.0052,hc,.06,'head',9000)
    s.extra=ex;return s
# ---------- wild boar ----------
def boar():
    s=Beast('boar',.085,[['body',-1,0,.6,-.1],['chest',0,0,.64,.2],['neck',1,0,.66,.42],['head',2,0,.64,.56],['tail',0,0,.7,-.56]],legs((.12,.46,.3),(.12,.24,.33),(.12,.5,-.36),(.12,.27,-.47)),h=.62,rad=.23,axis=[.6,-.36,.36],lo=(-.34,-.03,-.75),hi=(.34,1.12,1.12),grid=.0105,tris=25000,rough=.0035,nf=26,fur=8500,blade=.0025,thick=.022,open=dict(c=[.2,.55,-.02],r=[.22,.21,.31]),ribs=dict(rx=.165,ry=.19,cy=.62,z0=-.04,z1=.32,n=9,w=.0105),gut=.028)
    a,t=s.add,s.two
    a('body',ell((0,.60,-.1),(.19,.225,.39)));a('body',ell((0,.63,-.36),(.165,.19,.21)));a('chest',ell((0,.63,.2),(.185,.255,.27)));a('chest',ell((0,.84,.18),(.055,.10,.25)));a('neck',ell((0,.66,.42),(.145,.195,.20)));a('neck',ell((0,.80,.38),(.05,.08,.16)));a('neck',both(ell((.09,.60,.5),(.06,.10,.09))),.05)
    a('head',cap((0,.655,.55),(0,.56,.78),.115,.068),.07);a('head',cap((0,.56,.78),(0,.500,.97),.060,.043),.05);a('head',cap((0,.53,.64),(0,.448,.90),.062,.028),.04);a('head',both(ell((.066,.565,.66),(.045,.06,.075))),.035);a('head',both(cap((.050,.688,.68),(.060,.660,.77),.017,.011)),.022);a('head',both(ell((.040,.49,.895),(.022,.022,.045))),.02);a('head',ell((0,.487,.992),(.050,.048,.013)),.007)
    lids(s,(.084,.652,.722),.0135,.35)
    s.cuts+=[(both(ell((.019,.490,1.008),(.0105,.0135,.014))),.004),(both(ell((.035,.461,.90),(.045,.003,.09))),.004)]
    a('head',both(turned(ell((.105,.80,.535),(.046,.088,.016)),(.105,.80,.535),(0,0,1),-.42)),.022);s.cuts.append((both(turned(ell((.107,.803,.551),(.034,.070,.015)),(.107,.803,.551),(0,0,1),-.42)),.006))
    t('f',ell((.132,.56,.27),(.062,.17,.11)),.07);t('f',ell((.135,.47,.24),(.048,.09,.08)),.05);t('f',cap((.122,.42,.3),(.12,.25,.325),.056,.035),.04);t('g',ell((.12,.24,.335),(.034,.038,.036)),.025);t('g',cap((.12,.24,.33),(.12,.09,.32),.030,.024),.025);t('g',ell((.12,.082,.325),(.028,.025,.03)),.015)
    t('h',ell((.118,.53,-.36),(.080,.18,.145)),.07);t('h',ell((.128,.42,-.31),(.05,.10,.08)),.05);t('h',cap((.12,.40,-.39),(.12,.28,-.455),.058,.036),.045);t('i',cap((.12,.31,-.475),(.12,.262,-.495),.018,.02),.02);t('i',cap((.12,.27,-.465),(.12,.09,-.42),.031,.024),.025);t('i',ell((.12,.082,-.415),(.028,.025,.03)),.015)
    for n,z in(('g',.345),('i',-.395)):
        t(n,lambda x,y,z_,z=z:np.minimum(*[cap((.12+q*.0135,.06,z-.018),(.12+q*.0155,.017,z+.012),.0165,.0195)(x,y,z_) for q in(1,-1)]),.005);t(n,lambda x,y,z_,z=z:np.minimum(*[ell((.12+q*.02,.062,z-.052),(.009,.017,.010))(x,y,z_) for q in(1,-1)]),.005)
    a('tail',cap((0,.72,-.54),(0,.50,-.62),.017,.009),.025)
    def C(P,n):
        x,y,z=P.T;f=.75+.5*(.5+.5*noise(x*14,y*10,z*14))+.2*noise(x*70,y*40,z*30);c=np.array([.030,.0195,.0125])*f[:,None];c=lerp(c,(.062,.045,.031),ss(.45,.85,z)*.55*ss(.62,.5,y)+.45*ss(.3,.75,noise(x*7+3,y*9,z*7)));c=lerp(c,(.014,.010,.008),ss(.35,.2,y)*.75);sn=ss(.955,.985,z);c=lerp(c,(.085,.036,.030),sn*(.7+.3*noise(x*90,y*90,z*90)));c=lerp(c,(.10,.05,.04),.45*ss(.09,.115,np.abs(x))*ss(.76,.8,y)*ss(.538,.548,z))
        return lerp(c,(.008,.006,.005),np.maximum.reduce([ss(.045,.030,y),ss(.0165,.0125,np.sqrt((np.abs(x)-.086)**2*.3+(y-.652)**2+(z-.722)**2*.7))*(np.abs(x)>.06),ss(.013,.008,np.hypot(np.abs(x)-.019,y-.49))*ss(.985,.995,z)]))
    s.col=C;s.keep=lambda P:np.maximum(ss(.5,.64,P[:,2]),.4*ss(.3,.2,P[:,1]))
    s.hair=lambda p,n:np.where(p[:,1]<.075,0,np.where(p[:,2]>.95,0,np.where(p[:,1]<.25,.018,np.where(p[:,2]>.72,.016,np.where((n[:,1]>.5)&(np.abs(p[:,0])<.075),.105,.046)))))
    s.lie=lambda p:np.where((p[:,1]<.33)[:,None],V(0,-1,-.2),V(0,-.35,-1.));s.lift=lambda p,n:np.where((p[:,1]>.75)&(np.abs(p[:,0])<.075)&(p[:,2]<.5),.8,.24)
    def ex(s):
        s.eyes((.085,.652,.722),.0135,(.045,.018,.008));f=both(path(spline([V(.044,.468,.88),V(.084,.478,.918),V(.104,.535,.932),V(.092,.598,.905)],12),lambda t:.0135*(1-t**1.6)+.0012,.003));u=both(path(spline([V(.046,.492,.86),V(.074,.502,.882),V(.08,.53,.888)],8),lambda t:.0125*(1-t**2)+.001,.003))
        tc=lambda P,N:lerp(np.array([.42,.33,.21])*horn(P,120)[:,None],(.16,.09,.045),ss(.50,.47,P[:,1])*.8)
        s.solid(f,(-.13,.44,.84),(.13,.63,.96),.0034,tc,.06,'head',2400);s.solid(u,(-.1,.47,.84),(.1,.56,.91),.0034,tc,.06,'head',1200)
    s.extra=ex;return s
# ---------- rabbit ----------
def rabbit():
    s=Beast('rabbit',.026,[['body',-1,0,.13,-.05],['chest',0,0,.14,.04],['neck',1,0,.19,.09],['head',2,0,.22,.11],['tail',0,0,.14,-.17]],legs((.03,.1,.075),(.03,.05,.09),(.05,.12,-.09),(.055,.04,-.13)),h=.13,rad=.07,axis=[.13,-.11,.07],lo=(-.12,-.015,-.24),hi=(.12,.42,.24),grid=.0040,tris=15000,rough=.0008,nf=70,fur=4600,blade=.0009,thick=.0065,open=dict(c=[.055,.12,-.03],r=[.062,.062,.09]),ribs=dict(rx=.045,ry=.052,cy=.135,z0=-.02,z1=.075,n=8,w=.0026),gut=.0078)
    a,t=s.add,s.two
    a('body',ell((0,.138,-.075),(.064,.086,.105)));a('body',ell((0,.165,-.05),(.045,.06,.09)));a('chest',ell((0,.135,.035),(.052,.064,.08)));a('chest',ell((0,.12,.085),(.034,.04,.035)));a('neck',cap((0,.165,.075),(0,.215,.115),.040,.031))
    a('head',ell((0,.236,.135),(.0345,.039,.050)),.02);a('head',ell((0,.222,.172),(.0225,.024,.029)),.018);a('head',both(ell((.018,.213,.165),(.016,.017,.022))),.012);a('head',both(ell((.0105,.2155,.193),(.009,.0085,.008))),.006);a('head',ell((0,.2255,.199),(.0055,.0045,.0045)),.004);a('head',ell((0,.203,.18),(.011,.007,.015)),.006)
    lids(s,(.0315,.244,.150),.0088,0)
    s.cuts+=[(both(ell((.0042,.2262,.2035),(.0028,.0012,.003))),.0008),(ell((0,.2175,.203),(.0009,.006,.006)),.001)]
    a('head',both(turned(turned(ell((.026,.327,.092),(.0165,.072,.0095)),(.026,.327,.092),(0,0,1),-.17),(.026,.27,.092),(1,0,0),-.22)),.007);s.cuts.append((both(turned(turned(ell((.027,.330,.1005),(.0115,.060,.0085)),(.027,.330,.1005),(0,0,1),-.17),(.026,.27,.092),(1,0,0),-.22)),.003))
    t('f',ell((.036,.12,.06),(.018,.04,.028)),.02);t('f',cap((.033,.10,.07),(.03,.055,.088),.0155,.0108),.014);t('g',cap((.03,.05,.09),(.03,.014,.104),.0105,.010),.01);t('g',ell((.03,.011,.113),(.0112,.0092,.0165)),.007)
    t('h',ell((.050,.105,-.085),(.030,.062,.064)),.024);t('h',ell((.058,.075,-.055),(.02,.035,.032)),.018);t('i',cap((.056,.035,-.125),(.055,.016,-.09),.015,.012),.012);t('i',cap((.055,.0145,-.10),(.052,.0125,-.012),.0118,.0125),.01)
    for n,x0,z in(('g',.03,.126),('i',.052,.0)):
        for q in(-1,0,1):t(n,ell((x0+q*.0068,.009,z-abs(q)*.003),(.0042,.0052,.0065)),.003)
    a('tail',ell((0,.15,-.182),(.02,.025,.019)),.01)
    def C(P,n):
        x,y,z=P.T;f=.8+.3*noise(x*60,y*60,z*60)+.3*noise(x*230,y*160,z*110);c=np.array([.058,.038,.0225])*f[:,None];c=lerp(c,(.085,.045,.02),ss(.16,.2,y)*ss(.10,.06,z)*ss(.0,.04,z)*.6);w=np.maximum.reduce([ss(-.2,-.75,n[:,1])*.85,ss(-.170,-.186,z)*.95,ss(.0165,.012,np.hypot(y-.244,(z-.150)*.85))*(np.abs(x)>.02)*.55,ss(.213,.205,y)*ss(.14,.16,z)*.8]);c=lerp(c,(.22,.19,.15),w);ear=ss(.29,.30,y);c=lerp(c,(.17,.075,.055),ear*ss(.15,.5,n[:,2])*.75);c=lerp(c,(.018,.012,.009),ss(.375,.392,y)*.8)
        return lerp(c,(.012,.008,.007),np.maximum(ss(.0107,.009,np.sqrt((np.abs(x)-.033)**2*.3+(y-.244)**2+(z-.150)**2*.8))*(np.abs(x)>.024),.0))
    s.col=C;s.keep=lambda P:ss(.10,.13,P[:,2])*ss(.18,.2,P[:,1]);s.hair=lambda p,n:np.where(p[:,2]<-.165,.020,np.where(p[:,1]>.27,.004,np.where(p[:,2]>.185,.0,np.where(p[:,2]>.13,.007,np.where(p[:,1]<.03,.005,.0145)))));s.lie=lambda p:np.where((p[:,1]>.27)[:,None],V(0,1,-.2),V(0,-.3,-1.));s.lift=lambda p,n:np.where(p[:,2]<-.165,.8,.24)
    def ex(s):
        s.eyes((.0315,.244,.150),.0088,(.03,.012,.005))
        for q in(1,-1):
            for i in range(5):s.tube([V(q*.012,.2155+i*.001,.196),V(q*.04,.214+i*.006,.206-i*.004),V(q*.07,.206+i*.0095,.192-i*.008)],np.array([.0004,.0003,.00015]),(.5,.48,.42),0.,sides=4,bone='head')
    s.extra=ex;return s
def job(n):s={'deer':deer,'boar':boar,'rabbit':rabbit}[n]().build();return s.name,s.B,s.J,s.out,dict(open=s.open,rad=s.rad,axis=s.axis,h=s.h)
def write(path,L):
    bin=[];views=[];acc=[];off=0;nodes=[];skins=[];meshes=[];tops=[]
    def A(a,ct,ty,st=None,**k):
        nonlocal off;x=np.ascontiguousarray(a).tobytes();pad=-len(x)%4;bin.append(x+b'\0'*pad);views.append(dict(buffer=0,byteOffset=off,byteLength=len(x),**({'byteStride':st} if st else {})));off+=len(x)+pad;acc.append(dict(bufferView=len(views)-1,componentType=ct,type=ty,count=len(a),**k));return len(acc)-1
    for name,B,J,out,info in L:
        b0=len(nodes);o=0;Ps=[];Is=[]
        for q in out:Ps.append(q[0]);Is.append(q[5]+o);o+=len(q[0])
        P=np.concatenate(Ps).astype(np.float32);I=np.concatenate(Is);N,C,JN,W=[np.concatenate([q[k] for q in out]) for k in(1,2,3,4)]
        for i,b in enumerate(B):
            ch=[b0+k for k,q in enumerate(B) if q[1]==i];nodes.append(dict(name=f'{name}_{b[0]}',translation=(J[i]-(J[b[1]] if b[1]>=0 else 0)).tolist(),**({'children':ch} if ch else {})))
        inv=np.tile(np.eye(4,dtype=np.float32),(len(B),1,1));inv[:,3,:3]=-J;skins.append(dict(joints=[b0+i for i in range(len(B))],skeleton=b0,inverseBindMatrices=A(inv.reshape(-1,16),5126,'MAT4')))
        n8=np.zeros((len(P),4),np.int8);n8[:,:3]=np.round(np.clip(np.nan_to_num(N),-1,1)*127);w=np.round(W*255).astype(int);w[:,0]=255-w[:,1:].sum(1)
        at=dict(POSITION=A(P,5126,'VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=A(n8,5120,'VEC3',4,normalized=True),COLOR_0=A(np.round(np.clip(C,0,1)*255).astype(np.uint8),5121,'VEC4',normalized=True),JOINTS_0=A(JN.astype(np.uint8),5121,'VEC4'),WEIGHTS_0=A(w.astype(np.uint8),5121,'VEC4',normalized=True));big=len(P)>65535
        meshes.append(dict(name=name,primitives=[dict(attributes=at,indices=A(I.ravel().astype(np.uint32 if big else np.uint16),5125 if big else 5123,'SCALAR'),material=0)]));nodes.append(dict(name=name+'_mesh',mesh=len(meshes)-1,skin=len(skins)-1));nodes.append(dict(name=name,children=[b0,len(nodes)-1],extras=info));tops.append(len(nodes)-1);log(name,len(P),'verts',len(I),'tris')
    js=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' + ravine/tools/body/beasts.py'),scene=0,scenes=[dict(name='beasts',nodes=tops)],nodes=nodes,skins=skins,meshes=meshes,materials=[dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.9))],accessors=acc,extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],bufferViews=views,buffers=[dict(byteLength=off)])
    s=json.dumps(js,separators=(',',':')).encode();s+=b' '*(-len(s)%4);open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+off)+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',off,0x004E4942)+b''.join(bin));log('wrote',os.path.basename(path),round(os.path.getsize(path)/1e6,2),'MB')
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with mp.get_context('fork').Pool(3) as po:L=po.map(job,['deer','boar','rabbit'],1)
    write(os.path.join(OUT,'beasts_lite.glb' if LITE else 'beasts.glb'),L)
