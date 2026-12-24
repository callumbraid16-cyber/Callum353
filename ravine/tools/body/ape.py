"""Builds the apes you and your friends are, and everyone's hands, with Blender: python ape.py [lite]  ->  ape.glb hand.glb (or ape_lite.glb hand_lite.glb), about a minute.
Separate parts, each with its joint at 0,0,0, facing -z. The head is the sandbox monkey's sculpt. The colour picture is the fur and skin; COLOR_0 = shade, its alpha = how much the player's own colour tints it."""
import sys,os,json,struct,io,math,time
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh;bpy.ops.wm.read_factory_settings(use_empty=True)
import multiprocessing as mp
from sculpt import *
from anatomy import _mouthY
from PIL import Image
from scipy.ndimage import distance_transform_edt
LITE='lite' in sys.argv;T0=time.time();OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..');G=np.random.default_rng(7);log=lambda *a:print(f'{time.time()-T0:.0f}s',*a,flush=True)
SC=1.06;HOFF=V(0,HY,HZ);C=lambda *c:np.array(c)[None];lerp=lambda a,b,t:a+(b-a)*np.asarray(t)[:,None]
def strands(P,F,k,step,n=7):
    a=0
    for i in range(-n,n+1):q=P+F*(i*step);a=a+noise(*(q*k).T)+.6*noise(*(q*k*.45+9).T)
    return cl(.5+a/(2*n+1)*2.1)
tuftn=lambda x,y,z:.0055*noise(x*23,y*9,z*23)+.0035*noise(x*52+5,y*17,z*52)
# ---------- shapes ----------
_neck=cap((0,-.05,.09),(0,-.2,.12),.088,.118);_crest=ell((0,.112,.085),(.056,.066,.105));_ruff=both(ell((.07,-.085,.03),(.045,.06,.06)))
def headS(x,y,z):
    d=headF(x/SC,y/SC,z/SC)*SC;d=smin(d,_crest(x,y,z),.045);d=smin(d,_ruff(x,y,z),.03);return smin(d,_neck(x,y,z),.055)
_tor=uni([ell((0,-.12,.02),(.215,.2,.145)),both(ell((.2,-.05,.03),(.092,.1,.092))),ell((0,0,.08),(.16,.12,.1)),ell((0,-.36,-.005),(.185,.2,.155)),ell((0,-.54,.02),(.175,.12,.15))],.09)
_pec=both(turned(ell((.092,-.125,-.095),(.098,.062,.042)),(.092,-.125,-.095),(0,0,1),-.2));_lat=both(ell((.15,-.21,.075),(.075,.17,.08)));_trap=both(cap((.03,.05,.13),(.17,-.0,.08),.055,.05));_scap=both(ell((.09,-.1,.135),(.07,.1,.04)));_belly=ell((0,-.39,-.075),(.135,.14,.09));_glut=both(ell((.085,-.6,.09),(.085,.08,.075)))
def torsoS(x,y,z):
    d=_tor(x,y,z)
    for f,k in((_pec,.055),(_lat,.05),(_trap,.05),(_scap,.035),(_belly,.05),(_glut,.04)):d=smin(d,f(x,y,z),k)
    return d+.006*np.exp(-(x/.012)**2)*ss(-.05,-.1,z)*ss(-.3,-.2,y)
upperS=uni([cap((0,0,0),(0,-.42,0),.07,.05),ell((0,-.02,0),(.09,.092,.09)),ell((0,-.19,-.034),(.052,.115,.044)),ell((.012,-.2,.034),(.05,.13,.042)),ell((-.012,-.3,.03),(.04,.09,.036)),ell((0,-.42,.022),(.036,.036,.034))],.035)
foreS=uni([cap((0,0,0),(0,-.4,0),.052,.036),ell((.02,-.11,-.006),(.05,.12,.052)),ell((-.022,-.13,.006),(.046,.13,.05)),ell((0,-.02,.026),(.034,.04,.03)),cap((.012,-.2,.012),(.014,-.4,.006),.028,.024)],.03)
_toe=[path([V(-.036+i*.024,-.49,-.105+.004*abs(i-1.2)),V(-.04+i*.0265,-.498,-.142+.006*abs(i-1.2))],lambda t:.0152-.001*t) for i in range(4)]
legS=uni([cap((0,0,0),(0,-.46,0),.094,.052),ell((0,-.13,-.04),(.078,.15,.07)),ell((0,-.15,.045),(.07,.14,.055)),ell((0,-.275,-.045),(.042,.045,.032)),ell((0,-.345,.034),(.045,.095,.042)),ell((0,-.478,-.04),(.05,.032,.09)),ell((0,-.48,.04),(.038,.034,.04)),cap((-.045,-.488,-.05),(-.07,-.495,-.105),.018,.0165),*_toe],.022)
def scarfS(x,y,z):
    a=np.arctan2(z-.06,x);r=np.hypot(x*.92,z-.06);dy=y+.07-.035*np.sin(a);t=np.arctan2(dy*.62,r-.142);d=np.hypot(r-.142,dy*.62)-.026-.0050*np.sin(a*3+t*3+2*np.sin(a*2))-.0022*np.sin(a*7-t*4)
    return smin(d,_knot(x,y,z)-.0022*np.sin(x*260+y*30),.012)
_knot=uni([ell((0,-.115,-.105),(.024,.02,.018)),cap((.004,-.12,-.105),(.034,-.205,-.127),.013,.023),cap((-.004,-.12,-.105),(-.025,-.19,-.124),.013,.021)],.01)
# the hand: a right hand, palm down, fingers towards -z: index, middle and thumb. The joints are the game's own numbers
JN=[[0,0,.03]];PA=[-1];CH=[]
def _add(p,q):JN.append([float(v) for v in p]);PA.append(q);return len(JN)-1
for f in range(2):
    a=(-.09,.1)[f];d=V(math.sin(a),0,-math.cos(a));p=[V((-.0245,.0245)[f],.003,-.036-(.002,.004)[f])]
    for L in((.046,.033,.027),(.049,.034,.028))[f]:p.append(p[-1]+d*L)
    n=[]
    for k in range(3):n.append(_add(p[k],n[k-1] if k else 0))
    CH.append((p,n,(.0192,.0208)[f]))
p=[V(-.036,-.006,.026),V(-.066,-.012,-.004),V(-.083,-.013,-.032),V(-.09,-.012,-.056)];n=[]
for k in range(3):n.append(_add(p[k],n[k-1] if k else 0))
CH.append((p,n,.0186))
def fing(c):
    p,_,r=c;bone=uni([cap(p[k],p[k+1],r*(1-.06*k),r*(1-.07*(k+1))) for k in range(3)],.006);kn=[ell(p[k]+V(0,.0022,0),(r*1.02,r*1.03,r*.95)) for k in(1,2)]
    for k in range(3):t=mix(p[k],p[k+1],.72 if k==2 else .5);kn.append(ell(t+V(0,-r*.26,0),(r*.84,r*.76,r*1.12)))
    def g(x,y,z):
        d=bone(x,y,z)
        for q in kn:d=smin(d,q(x,y,z),.006)
        for k in(1,2):
            for o in(-.0072,-.0036,0,.0036,.0072):d=d+np.where(y>p[k][1],.0010*(1-abs(o)*60),0 if o else .0019)*np.exp(-((z-p[k][2]-o-.05*(x-p[k][0]))/.0012)**2)
        t=mix(p[2],p[3],1.02);return cut(d,ell(t+V(0,r*.95,-r*.1),(r*.70,r*.34,r*.95))(x,y,z),.0025)
    return g
FG=[fing(c) for c in CH];NAILS=[ell(mix(c[0][2],c[0][3],1.02)+V(0,c[2]*.50,-c[2]*.12),(c[2]*.66,c[2]*.28,c[2]*.92)) for c in CH];nailS=near(NAILS)
_palm=uni([ell((0,.001,-.004),(.05,.024,.046)),ell((-.031,-.009,.014),(.027,.0225,.035)),ell((.03,-.009,.016),(.021,.0215,.036)),cap((0,.001,.03),(0,.003,.085),.031,.032),*[ell(CH[f][0][0]+V(0,.0035,.006),(.0205,.0215,.022)) for f in(0,1)],*[ell(V(CH[f][0][0][0],-.013,CH[f][0][0][2]+.012),(.019,.0125,.015)) for f in(0,1)]],.015)
def palmS(x,y,z):
    d=_palm(x,y,z);b=y<0
    for a,c,w in((V(-.045,0,-.006),V(.04,0,-.022),.0013),(V(-.04,0,-.002),V(.036,0,.012),.0012),(V(-.03,0,.0),V(-.012,0,.045),.0015)):
        e=c-a;t=cl(((x-a[0])*e[0]+(z-a[2])*e[2])/(e@e));u=np.hypot(x-a[0]-e[0]*t,z-a[2]-e[2]*t-.006*np.sin(t*np.pi));d=d+np.where(b,.0021*np.exp(-(u/w)**2),0)
    for s in(-1,1):d=smin(d,cap((s*.022,.0165,-.024),(s*.009,.0145,.035),.0052,.0034)(x,y,z),.006)
    return d
def handS(x,y,z):
    f=smin(FG[0](x,y,z),FG[1](x,y,z),.0015);f=np.minimum(f,FG[2](x,y,z));return np.minimum(smin(palmS(x,y,z),f,.012),nailS(x,y,z))
_cf=uni([cap((0,.003,.066),(0,.01,.3),.036,.045),ell((0,.008,.21),(.047,.048,.09))],.04)
# ---------- where skin is bare, and which way hair lies ----------
def skinT(P):x,y,z=P.T;return .92*ss(-.10,-.135,z)*ss(.165,.12,np.abs(x)+.02*noise(x*30,y*30,z*30))*ss(-.25,-.21,y+.02*noise(x*40,y*20,7))*ss(-.02,-.05,y)
def skinH(P):x,y,z=P.T;return 1-ss(0,.012,y+.012*noise(x*40,3,z*40))*ss(-.034,-.012,z+.014*noise(x*55,7,z*30))*ss(-.047,-.036,x)
def skinL(P):x,y,z=P.T;return np.maximum(ss(-.505,-.515,y),ss(-.078,-.10,z)*(y<-.43))
Z=lambda P:np.zeros(len(P));down=lambda P:np.tile(unit(V(0,-1,.1)),(len(P),1));back=lambda P:np.tile(unit(V(0,-.05,-1)),(len(P),1))
def headflow(P):return flow(P/SC+HOFF)
PART={}
def part(n,f,lo,hi,S,skin,fl,t,tuft=(0,0),fur=1.):PART[n]=dict(f=f,lo=V(*lo),hi=V(*hi),S=S,skin=skin,flow=fl,t=t[1 if LITE else 0],tuft=tuft[0]*(.4 if LITE else 1),long=tuft[1],fur=fur)
part('head',headS,(-.2,-.34,-.2),(.2,.25,.32),.0042,lambda P:bald(P/SC+HOFF),headflow,(12000,3000),(900,.026))
part('torso',torsoS,(-.36,-.75,-.26),(.36,.17,.29),.0095,skinT,down,(7000,1900),(1500,.052),1.6)
part('upper',upperS,(-.15,-.54,-.15),(.15,.14,.15),.0075,Z,down,(2200,700),(420,.05))
part('fore',foreS,(-.13,-.48,-.13),(.13,.1,.13),.007,lambda P:.9*ss(-.375,-.41,P[:,1]),down,(2400,700),(520,.055))
part('leg',legS,(-.17,-.56,-.21),(.17,.14,.17),.0068,skinL,down,(3000,900),(420,.045))
part('scarf',scarfS,(-.21,-.25,-.17),(.21,.05,.26),.006,None,down,(3200,900))
part('hand',handS,(-.125,-.055,-.18),(.09,.065,.125),.0024,skinH,back,(11000,4200),(900,.017),.35)
part('handfar',handS,(-.125,-.055,-.18),(.09,.065,.125),.0032,skinH,back,(3400,900),(0,0),.35)
part('cuff',lambda x,y,z:_cf(x,y,z),(-.1,-.1,.02),(.1,.12,.4),.0065,Z,lambda P:np.tile(unit(V(0,-.12,1)),(len(P),1)),(2200,900),(1300,.024),.7)
def field(q):
    f,sk,k=q['f'],q['skin'],q['fur']
    if sk is None:return f
    def g(x,y,z):
        d=f(x,y,z);m=np.abs(d)<.03
        if m.any():d=d.copy();P=np.stack([x[m],y[m],z[m]],1);d[m]-=k*(1-cl(sk(P)))*tuftn(*P.T)
        return d
    return g
def g_(n):return lambda x,y,z:PART[n]['F'](*np.broadcast_arrays(np.asarray(x,float),y,z))
for n,q in PART.items():q['F']=field(q)
def paint(n,P):
    """colour, height in metres, how bare"""
    q=PART[n];N=lambda k,o=0:noise(*(P*k+o).T);x,y,z=P.T
    if n=='scarf':
        a=np.arctan2(z-.06,x);w=np.sin(a*430)*np.sin((y+x*.1)*2900);r=.5+.5*np.sin(a*62+y*40);v=.62+.10*w+.12*r+.10*N(24)+.07*N(140);return np.repeat(v[:,None],3,1)*C(1,.98,.95),.0004*w+.0009*r,Z(P)+0.
    b=cl(q['skin'](P));F=q['flow'](P);hk=1.35 if n in('hand','handfar','cuff') else 1.;s=strands(P,F,560*hk,.0016/hk,9);c=strands(P,F,210*hk,.0036/hk,6);big=.5+.5*N(9)
    v=(.34+.52*s)*(.74+.38*c)*(.84+.32*big)
    if n=='torso':v=v*(1+.75*ss(.07,.14,z)*ss(-.12,-.25,y)) # a silver back
    if n in('hand','handfar'):v=v*.8
    fur=C(1,.965,.92)*v[:,None];pore=.5*N(520)+.5*N(260,3);cr=.5*ss(.10,0,np.abs(N(95,40)))+.4*ss(.12,0,np.abs(N(210,4)))
    if n=='head':
        p=P/SC;l=np.abs(p[:,0]);Y=p[:,1];m=np.abs(Y-_mouthY(p[:,0]));sk=C(.40,.315,.275)*(1+.2*pore+.22*N(45)+.18*N(14,8))[:,None];sk=lerp(sk,C(.62,.40,.35),ss(.016,.005,m)*ss(.055,.04,l)*(p[:,2]<-.05)*.8);sk=lerp(sk,C(.19,.135,.12),np.exp(-((l-EYE[0])/.021)**2-((Y-.006)/.013)**2)*.7);sk=lerp(sk,C(.12,.08,.07),np.exp(-(m/.0022)**2)*ss(.056,.046,l)*(p[:,2]<-.05)*.8);h=1.
    elif n in('hand','handfar'):
        up=ss(-.004,.012,y);sk=lerp(C(.66,.50,.43)+0*P,C(.36,.285,.25),up)*(1+.16*pore+.16*N(48)+.14*N(17,8))[:,None];k=np.min([np.hypot(z-c_[0][i][2],(x-c_[0][i][0])*.6) for c_ in CH[:2] for i in(1,2)],0);sk=sk*(1-.35*ss(.013,.003,k)*up)[:,None];pr=np.sin(np.hypot(x*1.0,z*.8+.02*np.sin(x*60))*3600+4*N(30));tip=ss(.004,-.006,y);sk=sk*(1+.07*pr*tip)[:,None];h=1.;cr=cr*(1-.4*tip);pore=pore+pr*tip*.8
    else:sk=C(.42,.335,.295)*(1+.2*pore+.2*N(38)+.2*N(12,8))[:,None];h=1.3
    sk=sk*(1-.36*cr)[:,None];col=lerp(fur,sk,b);ht=(1-b)*(.0010*s+.0013*c)/hk+b*h*(.00010*pore-.00030*cr)
    if n in('hand','handfar'):
        t=nailS(x,y,z)<.0009;t=(t&(y>-.02)).astype(float);rg=N(1,2)*0+noise(x*900,3+0*x,z*60);col=lerp(col,C(.17,.135,.115)*(1+.18*rg+.2*N(60))[:,None],t);ht=ht*(1-t)+t*.00005*rg;b=np.maximum(b,t)
    return col,ht,b
# ---------- low models ----------
OBJ={}
for n,q in PART.items():
    P,F=net(g_(n),q['lo'],q['hi'],q['S']*(1.25 if LITE else 1));o=mesh(n,P,F);bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();OBJ[n]=thin(o,q['t'])
log('models',{n:tris(o) for n,o in OBJ.items()})
def pick(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
SETS=(('ape',('head','torso','upper','fore','leg','scarf'),1024 if LITE else 2048),('hand',('hand','handfar','cuff'),1024))
WEIGHT=dict(head=2.3,torso=1.,upper=1.,fore=1.,leg=1.,scarf=1.1,hand=1.,handfar=.42,cuff=.5)
def raster(uv,N):
    """which triangle and where in it, for every pixel. uv: (tris,3,2) with v down"""
    I=np.full((N,N),-1,np.int32);W=np.zeros((N,N,3),np.float32);p=uv*N-.5
    lo=np.floor(p.min(1)-.6).astype(int).clip(0,N-1);hi=np.ceil(p.max(1)+.6).astype(int).clip(0,N-1);A,B,D=p[:,0],p[:,1],p[:,2];det=(B[:,0]-A[:,0])*(D[:,1]-A[:,1])-(D[:,0]-A[:,0])*(B[:,1]-A[:,1])
    for t in np.nonzero(np.abs(det)>1e-9)[0]:
        x0,y0=lo[t];x1,y1=hi[t];X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));a,b,d=A[t],B[t],D[t];u=((X-a[0])*(d[1]-a[1])-(d[0]-a[0])*(Y-a[1]))/det[t];v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/det[t];e=.02;m=(u>=-e)&(v>=-e)&(u+v<=1+e);s=I[y0:y1+1,x0:x1+1];m&=s<0;s[m]=t;W[y0:y1+1,x0:x1+1][m]=np.stack([1-u-v,u,v],-1)[m]
    return I,W
def work(j):
    n,P,back_=j;f=g_(n);k=PART[n]['S'];Q=P
    for _ in range(2):g=np.stack([f(*(Q+o).T)-f(*(Q-o).T) for o in np.eye(3)*.0012],1);g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9);Q=Q-g*cl(f(*Q.T),-k,k)[:,None]
    g=np.stack([f(*(Q+o).T)-f(*(Q-o).T) for o in np.eye(3)*.0010],1);g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9);c,h,b=paint(n,Q);ao=np.ones(len(Q))
    for d,w in((.012,.35),(.04,.45)):ao*=1-w*(1-cl(f(*(Q+g*d).T)/d))
    return c,h,b,g,ao
def pmap(po,n,P):
    k=max(1,len(P)//20000);r=po.map(work,[(n,P[i::k],0) for i in range(k)],1);O=[np.empty((len(P),)+a.shape[1:]) for a in r[0]]
    for i,q in enumerate(r):
        for a,b in zip(O,q):a[i::k]=b
    return O
def weights_(P,I):
    own=np.full(len(P),-1);d=np.stack([f(*P.T) for f in FG]);b=d.argmin(0);bd=d.min(0);W=np.zeros((len(P),len(JN)));k_=np.arange(len(P))
    for f,(p,n,r) in enumerate(CH):
        m=b==f;D=[unit(p[k+1]-p[k]) for k in range(3)];s=[(P[m]-p[k])@D[k] for k in range(3)];q0=ss(-.012,.010,s[0]) if f<2 else ss(-.016,.014,s[0])*ss(.012,0,bd[m]);q1=ss(-.0075,.0075,s[1]);q2=ss(-.007,.007,s[2]);i=k_[m];W[i,0]=1-q0;W[i,n[0]]=q0*(1-q1);W[i,n[1]]=q0*q1*(1-q2);W[i,n[2]]=q0*q1*q2;own[i]=np.where(s[0]>(.02 if f<2 else .034),f,-1)
    o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);return o.astype(np.uint8),(w/w.sum(1,keepdims=True)).astype(np.float32),own
def eyes():
    P=[];N=[];K=[];I=[];A,B=(9,14) if LITE else (16,28)
    for s in(1,-1):
        b=len(P);c=V(s*EYE[0],EYE[1],EYE[2])*SC;r=ER*SC
        for i in range(A+1):
            for j in range(B+1):
                t=i/A*2.;a=j/B*2*np.pi;n=V(np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),-np.cos(t));f=.75+.25*math.sin(a*11);k=(.004,)*3 if t<.27 else (.30*f,.125*f,.03*f) if t<.6 else (.05,.03,.02) if t<.72 else (.42,.36,.31);P.append(c+n*r);N.append(n);K.append(k)
        for i in range(A):
            for j in range(B):k=b+i*(B+1)+j;I+=[(k,k+1,k+B+1),(k+1,k+B+2,k+B+1)]
    return np.array(P,np.float32),np.array(N,np.float32),np.round(np.c_[np.array(K),np.ones(len(K))]*255).astype(np.uint8),np.array(I)
def write(path,L,pics,extras):
    bin=[];views=[];acc=[];off=0;meshes=[];nodes=[]
    def view(x,st=None):
        nonlocal off;pad=-len(x)%4;bin.append(x+b'\0'*pad);views.append(dict(buffer=0,byteOffset=off,byteLength=len(x),**({'byteStride':st} if st else {})));off+=len(x)+pad;return len(views)-1
    def A(a,ct,ty,st=None,**k):acc.append(dict(bufferView=view(np.ascontiguousarray(a).tobytes(),st),componentType=ct,type=ty,count=len(a) if ty!='SCALAR' else a.size,**k));return len(acc)-1
    for n,q in L.items():
        P=q['P'].astype(np.float32);at=dict(POSITION=A(P,5126,'VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=A(q['N'].astype(np.float32),5126,'VEC3'),COLOR_0=A(q['K'],5121,'VEC4',normalized=True))
        if 'U' in q:at['TEXCOORD_0']=A(q['U'].astype(np.float32),5126,'VEC2')
        if 'J' in q:at['JOINTS_0']=A(q['J'],5121,'VEC4');at['WEIGHTS_0']=A(q['W'],5126,'VEC4')
        i=q['I'].astype(np.uint32 if len(P)>65535 else np.uint16);meshes.append(dict(name=n,primitives=[dict(attributes=at,indices=A(i.ravel(),5125 if len(P)>65535 else 5123,'SCALAR'),material=0 if 'U' in q else 1)]));nodes.append(dict(name=n,mesh=len(meshes)-1))
    im=[dict(bufferView=view(b),mimeType='image/jpeg') for b in pics];js=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' + ravine/tools/body/ape.py'),scene=0,scenes=[dict(nodes=list(range(len(nodes))),extras=extras)],nodes=nodes,meshes=meshes,materials=[dict(name='ape',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1,baseColorTexture=dict(index=0)),normalTexture=dict(index=1)),dict(name='eyes')],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],images=im,samplers=[dict(magFilter=9729,minFilter=9987)],accessors=acc,bufferViews=views,buffers=[dict(byteLength=off)])
    s=json.dumps(js,separators=(',',':')).encode();s+=b' '*(-len(s)%4);open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+off)+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',off,0x004E4942)+b''.join(bin));log('wrote',os.path.basename(path),round(os.path.getsize(path)/1e6,2),'MB',{n:len(q['I']) for n,q in L.items()})
with mp.get_context('fork').Pool(os.cpu_count()) as po:
  for file,names,N_ in SETS:
    os_=[OBJ[n] for n in names]
    for o in os_:
        pick([o]);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(80),island_margin=0,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT');me=o.data;u=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].uv.foreach_get('vector',u);u=u.reshape(-1,2);T=u.reshape(-1,3,2);e,f_=T[:,1]-T[:,0],T[:,2]-T[:,0];a2=np.abs(e[:,0]*f_[:,1]-e[:,1]*f_[:,0]).sum()/2;a3=sum(p.area for p in me.polygons);me.uv_layers[0].uv.foreach_set('vector',(u*WEIGHT[o.name]*math.sqrt(a3/a2)).ravel())
    pick(os_);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.002,shape_method='CONCAVE' if not LITE else 'AABB');bpy.ops.object.mode_set(mode='OBJECT')
    M={};TP=[];TN=[];TU=[];TI=[]
    for k,o in enumerate(os_):
        me=o.data;L=len(me.loops);v=np.empty(L,np.int32);me.loops.foreach_get('vertex_index',v);u=np.empty(L*2,np.float32);me.uv_layers[0].uv.foreach_get('vector',u);u=u.reshape(-1,2).copy();u[:,1]=1-u[:,1];P=pts(o);f=g_(o.name);g=np.stack([f(*(P+e).T)-f(*(P-e).T) for e in np.eye(3)*PART[o.name]['S']*.8],1);g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
        c,h,b,_,ao=pmap(po,o.name,P);M[o.name]=dict(v=v,P=P,N=g,u=u,b=b,ao=ao);TP.append(P[v].reshape(-1,3,3));TN.append(g[v].reshape(-1,3,3));TU.append(u.reshape(-1,3,2));TI.append(np.full(L//3,k))
    TP,TN,TU,TI=[np.concatenate(a) for a in(TP,TN,TU,TI)];I,W=raster(TU,N_);on=I>=0;t=I[on];w=W[on][...,None];P=(TP[t]*w).sum(1);Nm=(TN[t]*w).sum(1);Nm/=np.linalg.norm(Nm,axis=1,keepdims=True);col=np.zeros((len(P),3));ht=np.zeros(len(P));fn=np.zeros((len(P),3))
    for k,n in enumerate(names):m=TI[t]==k;c,h,b,g,ao=pmap(po,n,P[m]);col[m]=c*(.55+.45*ao[:,None]);ht[m]=h;fn[m]=g
    near_=distance_transform_edt(~on,return_distances=False,return_indices=True)
    def full(a):
        q=np.zeros((N_,N_)+a.shape[1:],np.float32);q[on]=a;return q[tuple(near_)]
    H=full(ht);gy,gx=np.gradient(H);e1=TP[:,1]-TP[:,0];e2=TP[:,2]-TP[:,0];d1=TU[:,1]-TU[:,0];d2=TU[:,2]-TU[:,0];r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];r=np.where(np.abs(r)<1e-12,1e-12,r)[:,None];Tu=(e1*d2[:,1:]-e2*d1[:,1:])/r;Tv=(e2*d1[:,:1]-e1*d2[:,:1])/r
    a,b=Tu[t],Tv[t];la,lb=np.linalg.norm(a,axis=1),np.linalg.norm(b,axis=1);a=a/np.maximum(la,1e-9)[:,None];b=b/np.maximum(lb,1e-9)[:,None];q=fn-a*np.clip(gx[on]*N_/np.maximum(la,1e-6),-1.2,1.2)[:,None]-b*np.clip(gy[on]*N_/np.maximum(lb,1e-6),-1.2,1.2)[:,None]
    a=a-Nm*(a*Nm).sum(1,keepdims=True);b=b-Nm*(b*Nm).sum(1,keepdims=True);a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9);b/=np.maximum(np.linalg.norm(b,axis=1,keepdims=True),1e-9);nt=np.stack([(q*a).sum(1),-(q*b).sum(1),np.maximum((q*Nm).sum(1),.15)],1);nt/=np.linalg.norm(nt,axis=1,keepdims=True)
    lin=np.clip(full(col),0,1);sr=np.where(lin<.0031308,lin*12.92,1.055*lin**(1/2.4)-.055);pics=[]
    for x,ql in((sr,88),(full(nt)*.5+.5,86)):b_=io.BytesIO();Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8)).save(b_,'JPEG',quality=ql,subsampling=0 if x is not sr else 1);pics.append(b_.getvalue())
    log(file,'painted',len(P),'pixels',[round(len(p)/1e6,2) for p in pics]);L_={}
    for n,q in M.items():
        key=np.c_[q['v'],np.round(q['u']*8192).astype(np.int64)];_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);v=q['v'][first];Q=dict(P=q['P'][v],N=q['N'][v],U=q['u'][first],K=np.c_[np.repeat(np.clip(.72+.28*q['ao'][v],0,1)[:,None],3,1),1-q['b'][v]],I=inv.reshape(-1,3));k=int(PART[n]['tuft']);F=PART[n]['flow']
        if k: # locks of longer hair that break up the outline
            k*=2;lum=lin[(Q['U'][:,1]*N_).astype(int)%N_,(Q['U'][:,0]*N_).astype(int)%N_].mean(1);want=.40 if n!='cuff' else .36
            ar=np.linalg.norm(np.cross(Q['P'][Q['I'][:,1]]-Q['P'][Q['I'][:,0]],Q['P'][Q['I'][:,2]]-Q['P'][Q['I'][:,0]]),axis=1);t_=G.choice(len(ar),k*2,p=ar/ar.sum());tr=Q['I'][t_];w3=G.dirichlet((1,1,1),len(t_))[:,:,None];i=tr[:,0];ok=(Q['K'][i,3]>.85)&(lum[i]>want*.6);i=i[ok][:k];p=(Q['P'][tr]*w3).sum(1)[ok][:k];nn=Q['N'][i];d=F(p)+G.normal(0,.2,(len(i),3))+nn*.40;d/=np.linalg.norm(d,axis=1,keepdims=True);s=np.cross(d,nn);s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-6);L0=PART[n]['long']*G.uniform(.6,1.4,len(i));wd=(L0*G.uniform(.06,.10,len(i)))[:,None];b0=p-nn*.003;R_=[b0+s*wd,b0-s*wd,b0+nn*wd*1.1,b0+(d+V(0,-.12,0))*L0[:,None]];m=len(i);br=G.uniform(.8,1.2,m)*want/lum[i];o0=len(Q['P']);Q['P']=np.r_[Q['P'],*R_];Q['N']=np.r_[Q['N'],*[nn]*4];Q['U']=np.r_[Q['U'],*[Q['U'][i]]*4];Q['K']=np.r_[Q['K'],*[np.c_[np.repeat(np.clip(br*z_,0,1)[:,None],3,1),np.ones(m)] for z_ in(.7,.7,.8,1.15)]];ix=lambda c:o0+c*m+np.arange(m);Q['I']=np.r_[Q['I'],*[np.stack([ix(a),ix(b),ix(c)],1) for a,b,c in((0,2,3),(2,1,3),(1,0,3))]]
        Q['K']=np.round(np.clip(Q['K'],0,1)*255).astype(np.uint8)
        if n in('hand','handfar'):
            Q['J'],Q['W'],own=weights_(Q['P'],Q['I']);o3=own[Q['I']];bad=[len(set(x[x>=0]))>1 for x in o3];Q['I']=Q['I'][~np.array(bad)]
        L_[n]=Q
    if file=='ape':P,N,K,I=eyes();L_['eyes']=dict(P=P,N=N,K=K,I=I)
    write(os.path.join(OUT,file+('_lite' if LITE else '')+'.glb'),L_,pics,dict(joints=JN,parents=PA,tip=[float(v) for v in CH[0][0][3]]) if file=='hand' else {})
