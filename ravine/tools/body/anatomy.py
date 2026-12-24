"""The sandbox monkey's shapes, as distance fields: skin, bones and organs. Metres, y up, it faces -z, arms held out and down."""
import numpy as np
def V(*a):return np.array(a,float)
def cl(x,a=0.,b=1.):return np.clip(x,a,b)
def ss(a,b,x):
    t=cl((x-a)/(b-a));return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def unit(v):return v/np.linalg.norm(v)
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def cut(d,c,k):return -smin(-d,c,k)
def cap(a,b,ra,rb=None):
    a,b=V(*a),V(*b);rb=ra if rb is None else rb;e=b-a;L=max(e@e,1e-9)
    def f(x,y,z):
        px,py,pz=x-a[0],y-a[1],z-a[2];t=cl((px*e[0]+py*e[1]+pz*e[2])/L);return np.sqrt((px-e[0]*t)**2+(py-e[1]*t)**2+(pz-e[2]*t)**2)-mix(ra,rb,t)
    return f
def ell(c,r):
    r=np.array(r,float)
    def f(x,y,z):
        a,b,q=(x-c[0])/r[0],(y-c[1])/r[1],(z-c[2])/r[2];k=np.sqrt(a*a+b*b+q*q);g=np.sqrt((a/r[0])**2+(b/r[1])**2+(q/r[2])**2)+1e-6;return k*(k-1)/g
    return f
def turned(f,c,ax,ang):
    """f, turned round axis ax through c"""
    ax=unit(V(*ax));co,s=np.cos(-ang),np.sin(-ang);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);R=np.eye(3)+s*K+(1-co)*K@K
    def g(x,y,z):
        a,b,q=x-c[0],y-c[1],z-c[2];return f(R[0,0]*a+R[0,1]*b+R[0,2]*q+c[0],R[1,0]*a+R[1,1]*b+R[1,2]*q+c[1],R[2,0]*a+R[2,1]*b+R[2,2]*q+c[2])
    return g
def uni(L,k):
    def f(x,y,z):
        d=L[0](x,y,z)
        for q in L[1:]:d=smin(d,q(x,y,z),k)
        return d
    return f
def near(L):
    def f(x,y,z):
        d=L[0](x,y,z)
        for q in L[1:]:d=np.minimum(d,q(x,y,z))
        return d
    return f
def both(f):return lambda x,y,z:f(np.abs(x),y,z)
def path(P,r,k=.004):
    n=len(P)-1;q=r if callable(r) else(lambda t:r);L=[cap(P[i],P[i+1],q(i/n),q((i+1)/n)) for i in range(n)];return uni(L,k) if k else near(L)
def shift(f,o):return lambda x,y,z:f(x-o[0],y-o[1],z-o[2])
def _h(i,j,k):
    n=(i*374761393+j*668265263+k*2147483647%4294967291+k*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
def noise(x,y,z):
    x,y,z=[np.asarray(v,float) for v in np.broadcast_arrays(x,y,z)];i,j,k=[np.floor(v).astype(np.int64) for v in(x,y,z)];a,b,c=x-i,y-j,z-k;a,b,c=[t*t*(3-2*t) for t in(a,b,c)];o=0
    for p in(0,1):
        for q in(0,1):
            for r in(0,1):o=o+_h(i+p,j+q,k+r)*(a if p else 1-a)*(b if q else 1-b)*(c if r else 1-c)
    return o*2-1
def fbm(x,y,z,n=3):
    s=0;a=.5
    for i in range(n):s=s+a*noise(x*2**i+i*7.1,y*2**i,z*2**i);a*=.5
    return s
# ---------- the joints: the game's own numbers, so every hit and fall still fits ----------
SH=V(.185,.985,.03);AD=unit(V(.77,-.64,-.02));EL=SH+AD*.33;WR=EL+AD*.31;HP=V(.1,.53,.01);KN=V(.115,.285,-.005);AN=V(.115,.055,.02);SIDE=unit(V(-AD[1],AD[0],0))
mir=lambda v:V(-v[0],v[1],v[2])
J=dict(hips=V(0,.56,.02),chest=V(0,.72,.03),head=V(0,1.1,.02),uaL=SH,faL=EL,uaR=mir(SH),faR=mir(EL),thL=HP,shL=KN,thR=mir(HP),shR=mir(KN));NAMES=list(J);PAR=[-1,0,1,1,3,1,5,0,7,0,9]
def armT(x,y,z):return(np.abs(x)-SH[0])*AD[0]+(y-SH[1])*AD[1]+(z-SH[2])*AD[2]
def weights(P):
    x,y,z=P.T;w=np.zeros((len(P),11));a=armT(x,y,z);l=np.abs(x);arm=ss(.02,.10,a+np.where(y>1.02,.02,0))*ss(.15,.215,l+(y-.985)*.35+.03);fore=ss(.29,.37,a);R=np.where(x>=0,0,2)
    head=ss(1.075,1.14,y)*(1-ss(.17,.2,l));I=np.arange(len(P));w[I,3+R]=arm*(1-fore);w[I,4+R]=arm*fore;r=1-arm;w[:,2]=r*head;r=r-w[:,2];ch=ss(.66,.78,y);w[:,1]=r*ch;r=r-w[:,1]
    leg=ss(.555,.475,y)*ss(-.01,.045,l);sh=ss(.32,.25,y);w[I,7+R]=r*leg*(1-sh);w[I,8+R]=r*leg*sh;w[:,0]=r*(1-leg);return w
def at(b,t,o=(0,0,0)):return b+AD*t+V(*o)
# ---------- the outside ----------
HY,HZ=1.225,-.03;HO=(0,HY,HZ);EYE=V(.0335,.006,-.056);ER=.0158
_brow=uni([cap((.0,.031,-.066),(.034,.038,-.066),.0135,.0155),cap((.034,.038,-.066),(.074,.018,-.030),.0155,.012)],.012)
_h0=both(uni([ell((0,.044,.064),(.094,.092,.114)),ell((0,.096,.075),(.05,.05,.09)),cap((.05,.045,-.03),(.03,.05,-.04),.03),ell((.064,-.022,-.008),(.034,.045,.05)),ell((0,-.045,-.062),(.056,.041,.06)),ell((0,-.042,-.096),(.043,.029,.037)),ell((0,-.088,-.045),(.041,.027,.045)),ell((.05,-.07,.015),(.036,.045,.05)),ell((0,-.02,.1),(.07,.07,.07))],.04))
_nose=both(uni([ell((.0185,-.017,-.112),(.0185,.0135,.0135)),ell((0,-.008,-.108),(.012,.012,.014)),cap((0,.012,-.078),(0,-.004,-.1),.009,.012)],.012))
_lid=both(ell(EYE,(ER+.0052,ER+.0045,ER+.0045)))
def _mouthY(x):return -.0615-.0035*cl(np.abs(x)/.045)**2+.0022*np.cos(x*70)
_ear=both(turned(ell((.112,.012,.040),(.0105,.036,.026)),(.1,.012,.04),(0,1,0),.5));_ear2=both(turned(ell((.121,.014,.037),(.0095,.024,.0155)),(.1,.012,.04),(0,1,0),.5))
def headF(x,y,z):
    d=_h0(x,y,z);d=smin(d,_brow(np.abs(x),y,z),.018);d=cut(d,both(ell((.033,.007,-.088),(.021,.0135,.026)))(x,y,z),.012);d=smin(d,_lid(x,y,z),.006);a=np.abs(x)
    d=cut(d,both(turned(ell((EYE[0],EYE[1]-.0005,EYE[2]-.02),(.0165,.0066,.022)),EYE,(0,0,1),.12))(x,y,z),.0022);d=smin(d,_nose(x,y,z),.012);d=cut(d,both(turned(ell((.0145,-.0215,-.1235),(.0066,.005,.012)),(.0145,-.0215,-.1235),(0,0,1),.45))(x,y,z),.0035)
    m=np.abs(y-_mouthY(x));f=ss(-.045,-.075,z)*ss(.056,.046,a);d=d-.0036*np.exp(-((m-.0065)/.0048)**2)*f+.0052*np.exp(-(m/.0030)**2)*f
    e=cut(_ear(x,y,z),_ear2(x,y,z),.004);d=smin(d,e,.009);q=ss(-.02,-.055,z)
    d=d+.0014*np.exp(-((np.abs(y+.018+a*.5)-.004)/.0022)**2)*q*ss(.022,.03,a)*ss(.075,.06,a)+.0011*np.sin((y*1.+a*.25)*620)*q*ss(.016,.008,a)*ss(.008,.016,y)*ss(.034,.026,y)
    return d
head=shift(headF,HO);neck=cap((0,.98,.05),(0,1.15,.035),.082,.072)
torso=uni([ell((0,.9,.035),(.172,.15,.125)),both(ell((.072,.925,-.045),(.08,.058,.052))),both(ell((.145,.985,.035),(.085,.07,.075))),ell((0,.985,.075),(.15,.09,.07)),both(ell((.05,.9,.105),(.06,.12,.045))),ell((0,.73,.01),(.142,.15,.12)),ell((0,.7,-.045),(.105,.1,.075)),ell((0,.57,.03),(.147,.085,.115)),both(ell((.072,.53,.082),(.08,.075,.07)))],.06)
_A=lambda t,o,r:ell(at(SH,t,o),r)
arm=both(uni([cap(SH,EL,.058,.042),_A(.03,(.012,.012,0),(.072,.07,.07)),ell(at(SH,.16,SIDE*.004+V(0,0,-.024)),(.056,.056,.036)),ell(at(SH,.18,(0,0,.026)),(.062,.062,.038)),cap(EL,WR,.045,.031),ell(at(EL,.075,(0,0,-.012)),(.058,.056,.044)),ell(at(EL,.09,(0,0,.014)),(.056,.054,.04)),ell(EL+V(0,0,.024),(.03,.03,.026))],.035))
HC=at(WR,.055)
FIN=[]
for i in(-1,0,1,2):
    b=at(WR,.09+(.004 if i in(0,1) else -.004),(0,0,-.027+i*.0205));FIN.append([b,at(b,.036)-SIDE*.007,at(b,.062)-SIDE*.017,at(b,.082)-SIDE*.031])
TH=[at(WR,.03,(0,0,-.03)),at(WR,.055,(0,0,-.058))-SIDE*.008,at(WR,.083,(0,0,-.071))-SIDE*.016]
def _digit(P,r):
    L=[];n=len(P)-1
    for i in range(n):L+=[cap(P[i],P[i+1],r*(1-.1*i),r*(1-.1*(i+1))*.94),ell(P[i],(r*1.09*(1-.08*i),)*3)]
    return uni(L+[ell(P[-1],(r*.86,)*3)],.005)
hand=both(uni([ell(HC,(.046,.044,.043)),cap(at(WR,.02),at(WR,.085,(0,0,.004)),.027,.026),*[_digit(p,.0128-(.0014 if i==3 else 0)) for i,p in enumerate(FIN)],_digit(TH,.0142)],.010))
_H=lambda c,r:ell(c,r)
leg=both(uni([cap(HP,KN,.086,.054),_H((HP[0]+.01,.42,-.03),(.07,.115,.055)),_H((HP[0],.42,.045),(.066,.11,.048)),_H((KN[0],KN[1]+.005,-.034),(.036,.036,.026)),cap(KN,AN,.048,.033),_H((KN[0]-.012,.205,.032),(.034,.07,.036)),_H((KN[0]+.014,.2,.03),(.032,.066,.034)),cap((KN[0],.25,-.028),(AN[0],.09,-.004),.022,.02)],.03))
TOE=[[V(.083+i*.0215,.026,-.098+.004*i*i),V(.081+i*.0245,.0185,-.136+.007*i*i)] for i in range(4)];BIG=[V(.077,.026,-.06),V(.052,.02,-.098),V(.047,.0175,-.118)]
foot=both(uni([ell((.115,.036,-.03),(.046,.032,.088)),ell((.115,.032,.045),(.033,.034,.038)),*[_digit(p,.0142-.0011*i) for i,p in enumerate(TOE)],_digit(BIG,.0168)],.014))
def body(x,y,z,withhead=True):
    d=smin(torso(x,y,z),neck(x,y,z),.05);d=smin(d,arm(x,y,z),.045);d=smin(d,leg(x,y,z),.03);d=smin(d,hand(x,y,z),.012);d=smin(d,foot(x,y,z),.016);return smin(d,head(x,y,z),.03) if withhead else d
def grad(f,P,e=.002):
    g=np.stack([f(*(P+o).T)-f(*(P-o).T) for o in np.eye(3)*e],1);return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
def onto(P,f,off,n=5):
    """slide points onto the surface f=off"""
    P=np.array(P,float)
    for _ in range(n):P=P-grad(f,P)*(f(*P.T)-off)[:,None]
    return P
def bald(P):
    x,y,z=P.T;l=np.abs(x);q=y-HY;w=z-HZ;n_=.10*noise(x*70,y*70,z*70);f=np.maximum(ss(1.12,.86,np.hypot((l-.031)/.040,(q-.012)/.043)+n_),ss(1.12,.88,np.hypot(l/.062,(q+.052)/.056)+n_))*ss(-.004,-.026,w);e=ss(.094,.104,l)*ss(-.034,-.02,q)*ss(.062,.05,q)*ss(.004,.016,w)*ss(.08,.07,w)*(y>1.1)
    a=armT(x,y,z);v=(l-HC[0])*SIDE[0]+(y-HC[1])*SIDE[1];palm=ss(.655,.675,a)*ss(.004,-.012,v)*(l>.5);fing=ss(.745,.765,a)*(l>.5);sole=np.maximum(ss(.022,.012,y),ss(-.088,-.108,z)*(y<.08)*(y>-.1));return np.maximum.reduce([f,e,palm,fing*.85,sole])
def flow(P):
    """which way the hair lies"""
    x,y,z=P.T;s=np.sign(x);a=armT(x,y,z);l=np.abs(x);A=np.stack([s*AD[0],np.full(len(P),AD[1]),np.full(len(P),AD[2])],1);D=np.tile(V(0,-1,.12),(len(P),1));h=np.stack([x*2.2,(y-HY-.0)*1.4+.03,(z-HZ+.07)],1);h[:,1]-=.9*np.maximum(0,z-HZ-.05)+.02;h/=np.linalg.norm(h,axis=1,keepdims=True)+1e-9
    k=(ss(.03,.1,a)*(l>.17))[:,None];o=D*(1-k)+A*k;k=ss(1.08,1.15,y)[:,None]*(l<.2)[:,None];o=o*(1-k)+h*k;return o/np.linalg.norm(o,axis=1,keepdims=True)
# ---------- skeleton: (name, field, box, cell, bone it hangs on) ----------
def box(P,m=.045):
    P=np.array(P);return P.min(0)-m,P.max(0)+m
def rib(k,s):
    y=1.0-k*.041;q=cl((k+1)/8);w=.086+.056*np.sin(q*2.35);d=.068+.028*np.sin(q*2.2);end=1 if k<6 else .62;P=[]
    for i in range(12):a=i/11*np.pi*end;P.append(V(s*np.sin(a)*w,y-.055*np.sin(a*.5)*(.6+k*.06)+(.014*(i/11)**2*(1+k*.25) if k<6 else 0),.035+np.cos(a)*d))
    return P
def flatcap(a,b,r,th,n):
    """a rib is a flat strap: capsule squeezed along n"""
    f=cap(a,b,r);a=V(*a);n=unit(V(*n))
    def g(x,y,z):
        h=(x-a[0])*n[0]+(y-a[1])*n[1]+(z-a[2])*n[2];s=r/th-1;return f(x+n[0]*h*s,y+n[1]*h*s,z+n[2]*h*s)*th/r
    return g
def long(a,b,r,ka=1.8,kb=1.8):
    a,b=V(*a),V(*b);u=unit(b-a);p=unit(np.cross(u,V(0,0,1)));L=np.linalg.norm(b-a);return uni([cap(a,b,r),ell(a+p*r*.7,(r*ka*.86,)*3),ell(a-p*r*.7,(r*ka*.8,)*3),ell(b+p*r*.8,(r*kb*.84,)*3),ell(b-p*r*.8,(r*kb*.84,)*3),cap(a,a+u*.2*L,r*1.45,r*.95),cap(b-u*.2*L,b,r*.95,r*1.45)],.007)
def skeleton():
    B=[]
    R=[]
    for k in range(8):
        for s in(1,-1):
            P=rib(k,s)
            for i in range(len(P)-1):
                m=(P[i]+P[i+1])/2;n=V(m[0]/.14,0,(m[2]-.035)/.1);R.append(flatcap(P[i],P[i+1],.0088,.0046,n))
    B.append(('ribs',near(R),(V(-.18,.6,-.09),V(.18,1.04,.15)),.0046,1))
    st=uni([ell((0,.985,-.045),(.026,.02,.0075)),cap((0,.965,-.05),(0,.845,-.072),.0135),cap((0,.845,-.072),(0,.8,-.066),.006)],.012);clav=both(path([V(.012,.995,-.047),V(.06,1.004,-.045),V(.11,1.012,-.012),V(.155,1.012,.018)],lambda t:.0085-.002*np.sin(t*np.pi)))
    sc=uni([ell((.1,.93,.117),(.046,.066,.0065)),path([V(.062,.985,.128),V(.11,.995,.13),V(.16,1.005,.07)],.0085),ell((.163,.975,.04),(.013,.02,.014))],.012);B.append(('girdle',near([st,clav,both(turned(sc,(.1,.93,.117),(0,1,0),-.35))]),(V(-.2,.78,-.1),V(.2,1.05,.17)),.0048,1))
    def vert(i):
        y=.555+i*.0322;z=.098-.028*np.sin((y-.56)*5.2)*(.4 if y>1 else 1)-((y-1)*.35 if y>1 else 0);w=.021-.0045*ss(.9,1.12,y);c=ell((0,y,z),(w,.0135,w*.85));q=both(cap((.008,y,z+.012),(.036-.012*ss(1,1.1,y),y+.004,z+.02),.0062,.0046));s=cap((0,y,z+.014),(0,y-.014,z+.042),.0066,.0042);return uni([c,cap((0,y-.010,z),(0,y+.010,z),w*.8),q,s],.006)
    B.append(('spineA',near([vert(i) for i in range(5)]),(V(-.06,.52,.03),V(.06,.74,.18)),.0046,0));B.append(('spineB',near([vert(i) for i in range(5,18)]),(V(-.06,.68,0),V(.06,1.16,.18)),.0046,1))
    def pel(x,y,z):
        a=np.abs(x);d=turned(ell((.082,.6,.05),(.05,.052,.011)),(.08,.6,.05),(0,1,0),-.75)(a,y,z);d=smin(d,path([V(.055,.62,.1),V(.09,.648,.06),V(.118,.62,.005)],.009)(a,y,z),.012);d=smin(d,ell((.088,.54,.03),(.028,.028,.028)),.02) if 0 else smin(d,ell((.088,.54,.03),(.028,.028,.028))(a,y,z),.02);d=smin(d,path([V(.085,.53,.015),V(.045,.52,-.03),V(0,.512,-.045)],.0105)(a,y,z),.012);d=smin(d,path([V(.08,.525,.04),V(.055,.49,.03),V(.02,.5,-.03)],.0095)(a,y,z),.01);return smin(d,uni([cap((0,.62,.1),(0,.53,.115),.03,.012)],.01)(x,y,z),.014)
    B.append(('pelvis',pel,(V(-.16,.46,-.08),V(.16,.68,.16)),.0052,0))
    for s,o in((1,0),(-1,2)):
        m=(lambda v:V(*v)) if s>0 else(lambda v:V(-v[0],v[1],v[2]));up,dn=SIDE*.012,-SIDE*.012
        B.append(('humerus',long(m(at(SH,.005)),m(at(SH,.312)),.0125,1.95,1.7),box([m(SH),m(EL)]),.0050,3+o))
        F=[long(m(at(EL,.02)+up),m(at(WR,-.012)+up*.8),.0083),long(m(at(EL,-.012)+dn),m(at(WR,-.012)+dn*.8),.0086,2.1,1.5)]
        for i in range(5):F.append(ell(m(at(WR,.012+.013*(i%2),(0,0,-.024+.012*i))),(.0098,.0092,.0088)))
        for p in FIN+[TH]:
            q=[at(WR,.032,(0,0,(p[0][2]-WR[2])*.75))]+list(p)
            for i in range(len(q)-1):
                u=q[i+1]-q[i];F.append(uni([cap(m(q[i]+u*.09),m(q[i+1]-u*.09),.0048),ell(m(q[i]+u*.08),(.0068,)*3),ell(m(q[i+1]-u*.08),(.0062,)*3)],.004))
        B.append(('forearm',near(F),box([m(EL),m(WR),m(at(WR,.19)),m(at(WR,.1,(0,0,-.09))),m(at(WR,.17)-SIDE*.04)],.035),.0042,4+o))
        fem=uni([long(m((HP[0]+.004,.505,.01)),m((KN[0],.302,-.006)),.0155,1.35,1.75),cap(m((HP[0]+.02,.505,.012)),m((HP[0]-.012,.537,.02)),.0125),ell(m((HP[0]-.014,.541,.021)),(.0205,)*3),ell(m((HP[0]+.03,.515,.018)),(.0165,.02,.016))],.01);B.append(('femur',fem,box([m(HP),m(KN)],.05),.0050,7+o))
        S=[long(m((KN[0]-.004,.268,-.010)),m((AN[0]-.002,.062,.012)),.0125,1.75,1.4),long(m((KN[0]+.024,.252,.012)),m((AN[0]+.02,.06,.022)),.0062),ell(m((KN[0],.292,-.036)),(.0165,.018,.0095)),uni([ell(m((.115,.036,.05)),(.0185,.0185,.028)),ell(m((.115,.043,.012)),(.02,.016,.022))],.008)]
        for i in range(4):
            a,b=TOE[i];S+=[cap(m((.1+i*.0125,.038,-.012)),m(a+V(0,.003,.01)),.0074,.0062),cap(m(a+V(0,.002,-.003)),m(b+V(0,0,.004)),.0058,.0046),ell(m(a+V(0,.003,.005)),(.0078,)*3)]
        S+=[cap(m((.09,.036,-.02)),m(BIG[1]+V(.004,.002,.01)),.0082,.007),cap(m(BIG[1]),m(BIG[2]),.0066,.0055),ell(m(BIG[1]+V(.002,.002,.004)),(.0088,)*3)];B.append(('shin',near(S),box([m(KN),m(AN),m((.16,.02,-.14)),m((.04,.02,-.12)),m((.12,.03,.075))],.03),.0046,8+o))
    def skull(x,y,z):
        a=np.abs(x);d=uni([ell((0,.048,.066),(.082,.088,.105)),cap((0,.034,-.052),(.05,.03,-.044),.0125),cap((.05,.03,-.044),(.071,.008,-.02),.0115,.0085),ell((0,-.032,-.052),(.043,.031,.049)),ell((0,.0,-.034),(.056,.036,.03)),cap((0,.03,-.056),(0,-.006,-.086),.0125,.010),path([V(.045,-.012,-.045),V(.068,-.012,-.018),V(.08,-.004,.03)],.0072),cap((.071,.008,-.02),(.066,-.012,-.018),.007)],.016)(a,y,z)
        d=cut(d,ell((0,.052,.07),(.073,.077,.094))(x,y,z),.003);d=cut(d,ell((EYE[0],.006,-.072),(.0205,.0185,.034))(a,y,z),.006);d=cut(d,ell((.006,-.018,-.095),(.0085,.0145,.02))(a,y,z),.004);d=cut(d,ell((.064,.0,.004),(.0085,.022,.026))(a,y,z),.005)
        s=np.abs(noise(x*60,y*60,z*60)*.004+x);d=d+.0011*np.exp(-(s/.0016)**2)*(y>.1)+.0011*np.exp(-((np.abs(z-.05+.004*np.sin(x*180)))/.0016)**2)*(y>.09)
        jaw=uni([path([V(.069,.0,.036),V(.066,-.035,.034),V(.06,-.078,.024),V(.036,-.094,-.05),V(0,-.096,-.079)],lambda t:.0095+.003*t),ell((.06,-.055,.026),(.0065,.03,.018)),path([V(.045,-.086,-.02),V(.036,-.0865,-.055),V(.02,-.0865,-.078),V(0,-.0865,-.086)],.0078)],.01)(a,y,z);return np.minimum(d,jaw)
    B.append(('skull',shift(skull,HO),(V(-.12,HY-.13,HZ-.13),V(.12,HY+.16,HZ+.2)),.0044,2))
    T=[]
    for i in range(9):
        a=(i-4)*.27;x=np.sin(a)*.037;z=-.058-np.cos(a)*.036;big=abs(i-4)==2;T+=[ell((x,-.0535-(.006 if big else 0),z),(.0056,.0165 if big else .0098,.0056)),ell((x*.96,-.0775+(.003 if big else 0),z+.003),(.0052,.0125 if big else .0085,.0052))]
    B.append(('teeth',shift(near(T),HO),(V(-.055,HY-.1,HZ-.115),V(.055,HY-.03,HZ-.03)),.0030,2));return B
# ---------- organs ----------
def gutpath(n=360,seed=3):
    """one long gut, folded up until it fits the belly: a chain whose loops push each other apart"""
    r=np.random.default_rng(seed);t=np.linspace(0,1,n);C=V(0,.61,-.012);R=V(.095,.088,.064);P=np.stack([np.sin(t*41)*.07,(.5-t)*.12+.03*np.sin(t*67),.03*np.cos(t*53)],1)+C+r.normal(0,.004,(n,3));seg=.0098;D=.0208
    I=np.arange(n);far=np.abs(I[:,None]-I[None])>2
    for k in range(520):
        d=P[:,None]-P[None];q=np.linalg.norm(d,axis=2)+1e-9;f=np.where(far&(q<D),(D-q)*.35,0);P=P+np.clip((d/q[...,None]*f[...,None]).sum(1),-.004,.004)
        for _ in range(3):
            e=P[1:]-P[:-1];l=np.linalg.norm(e,axis=1,keepdims=True)+1e-9;c=e*(1-seg/l)*.5;P[:-1]+=c*.9;P[1:]-=c*.9
        m=P.copy();m[1:-1]=(P[:-2]+P[2:]+2*P[1:-1])/4;P=P*.86+m*.14;q=(P-C)/R;l=np.linalg.norm(q,axis=1,keepdims=True);P=np.where(l>1,C+q/l*R,P)
    return P
def organs():
    O=[];Z=lambda f,k,a:lambda x,y,z:f(x,y,z)-a*noise(x*k,y*k,z*k)
    def lung(s):
        def f(x,y,z):
            x=x*s;d=uni([ell((.074,.92,.05),(.046,.085,.066)),ell((.078,.85,.045),(.055,.06,.075)),ell((.066,.97,.045),(.03,.04,.045))],.03)(x,y,z);d=cut(d,ell((.026 if s>0 else .012,.862,-.012),(.042,.052,.045))(x,y,z),.012);q=(y-.885)-.55*(z-.03);d=d+.0065*np.exp(-(q/.0026)**2)
            if s<0:d=d+.0055*np.exp(-((y-.925+.1*(z+.03))/.0024)**2)*(z<.02)
            return d-.0009*noise(x*110,y*110,z*110)
        return f
    O+=[('lungL',lung(1),(V(.0,.76,-.06),V(.15,1.03,.14)),.0052,1),('lungR',lung(-1),(V(-.15,.76,-.06),V(0,1.03,.14)),.0052,1)]
    cor=path([V(.018,.9,-.043),V(.024,.875,-.051),V(.034,.848,-.05),V(.042,.826,-.04)],.0028,.001);cor2=path([V(.012,.893,-.042),V(-.006,.872,-.043),V(-.004,.85,-.041),V(.015,.835,-.045)],.0026,.001);cor3=path([V(.024,.875,-.051),V(.04,.868,-.043),V(.052,.856,-.03)],.002,.001)
    O.append(('heart',near([uni([ell((.02,.873,-.012),(.037,.04,.034)),ell((.036,.84,-.02),(.021,.027,.022)),ell((-.008,.888,-.008),(.02,.024,.024)),ell((.042,.898,-.004),(.017,.018,.02))],.012),cor,cor2,cor3]),(V(-.045,.8,-.065),V(.08,.93,.04)),.0042,1))
    O.append(('aorta',near([path([V(.012,.9,-.012),V(.008,.935,-.008),V(.014,.955,.012),V(.022,.945,.04),V(.018,.9,.062),V(.012,.8,.068),V(.008,.7,.064),V(0,.62,.066)],lambda t:.0108-.0035*t),path([V(.008,.945,-.002),V(.024,1.0,.0),V(.034,1.08,.0),V(.036,1.15,-.005)],.0055),path([V(.004,.945,0),V(-.02,1.0,.0),V(-.034,1.08,.0),V(-.036,1.15,-.005)],.0055)]),(V(-.06,.6,-.04),V(.06,1.17,.09)),.0044,1))
    O.append(('vein',near([path([V(-.018,.9,-.006),V(-.022,.94,.0),V(-.026,.985,.004),V(-.044,1.08,.004),V(-.046,1.15,0)],.0078),path([V(-.018,.985,.002),V(.02,.99,-.006),V(.045,1.08,.004),V(.047,1.15,0)],.0062),path([V(-.016,.88,.01),V(-.02,.8,.045),V(-.016,.7,.056),V(-.01,.62,.06)],.0092),path([V(.022,.9,-.022),V(.012,.922,-.018),V(-.008,.93,.012),V(-.04,.925,.03)],.0086)]),(V(-.065,.6,-.045),V(.065,1.17,.08)),.0044,1))
    tr=path([V(0,1.15,-.012),V(0,1.05,.008),V(0,.96,.022)],.0115);O.append(('trachea',lambda x,y,z:near([tr,path([V(0,.96,.022),V(.035,.93,.034)],.0085),path([V(0,.96,.022),V(-.035,.93,.034)],.0085)])(x,y,z)-.0011*np.sin(y*850)*(z<.035),(V(-.05,.91,-.035),V(.05,1.17,.05)),.0042,1))
    O.append(('liver',Z(lambda x,y,z:cut(uni([ell((-.05,.765,-.012),(.074,.044,.07)),ell((-.075,.74,.0),(.045,.05,.055)),ell((.022,.775,-.03),(.055,.024,.044))],.025)(x,y,z),cap((-.004,.74,-.1),(-.012,.80,-.075),.0035)(x,y,z),.004),60,.0012),(V(-.14,.68,-.1),V(.09,.83,.08)),.0054,1))
    O.append(('gall',uni([ell((-.036,.722,-.062),(.0115,.019,.0115)),cap((-.036,.735,-.058),(-.028,.75,-.04),.004)],.006),(V(-.055,.695,-.08),V(-.01,.76,-.02)),.0036,1))
    O.append(('stomach',lambda x,y,z:uni([ell((.068,.745,-.01),(.036,.04,.036)),path([V(.07,.735,-.012),V(.05,.708,-.03),V(.015,.7,-.04),V(-.014,.706,-.038)],lambda t:.03-.016*t),path([V(.05,.775,-.0),V(.02,.8,.03)],.0085)],.018)(x,y,z)+.0007*np.sin(x*260+y*120),(V(-.035,.66,-.075),V(.115,.82,.055)),.0048,1))
    O.append(('spleen',Z(ell((.098,.75,.05),(.018,.036,.026)),70,.001),(V(.07,.7,.01),V(.13,.8,.09)),.0050,1))
    kd=both(lambda x,y,z:cut(ell((.062,.722,.073),(.0225,.038,.0195))(x,y,z),ell((.036,.722,.073),(.012,.012,.02))(x,y,z),.01));O.append(('kidneys',near([kd,both(path([V(.045,.716,.07),V(.032,.66,.068),V(.022,.56,.03)],.0028,0))]),(V(-.1,.54,.01),V(.1,.78,.11)),.0046,0))
    O.append(('bladder',ell((0,.545,-.012),(.03,.026,.027)),(V(-.045,.5,-.055),V(.045,.585,.03)),.0050,0));return O
COLON=[V(-.092,.545,.0),V(-.1,.6,-.008),V(-.1,.66,-.016),V(-.088,.692,-.034),V(-.04,.69,-.055),V(.01,.682,-.062),V(.06,.692,-.05),V(.094,.695,-.026),V(.102,.65,-.008),V(.1,.59,.0),V(.085,.55,.012),V(.045,.535,.03),V(.0,.55,.045),V(0,.52,.055)]
def brainF(x,y,z):
    q=lambda a:np.abs(np.sin(a));w=3.2*fbm(x*26,y*26,z*26,2);d=ell((0,.054,.072),(.069,.073,.09))(x,y,z);d=cut(d,lambda_slab(x,y,z),.005);f=np.exp(-(np.sin(x*95+w*2.2)*np.sin(y*85+z*70+w*2.4)/.34)**2);return d+.0042*f
def lambda_slab(x,y,z):return np.where(y>.02,np.abs(x)-.0016,.02)
