"""Builds the monster of the endless forest and its skeleton with Blender: python monster.py [lite]  ->  monster.glb (or monster_lite.glb), under a minute.
It faces +z, 1 unit = 1 metre. The skeleton is the game's own, so every move still fits. COLOR_0's alpha says how the point looks: 1 = dry skin, .3 = raw muscle, .12 = organ, .05 = bone, teeth and eyes."""
import sys,os,json,struct,math
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from beasts import *
from scipy.spatial import cKDTree
R=np.random.default_rng(666);rr=lambda a,b:float(R.uniform(a,b));HERE=os.path.dirname(os.path.abspath(__file__))
B=[['hips',-1,0,1.25,0],['spine',0,0,1.46,-.02],['chest',1,0,1.74,-.05],['neck',2,0,2.12,.02],['head',3,0,2.28,.1],['jaw',4,0,2.31,.13]]
for q,n in((1,'L'),(-1,'R')):b=len(B);B+=[['arm'+n,2,q*.25,2.03,-.03],['fore'+n,b,q*.4,1.36,-.07],['hand'+n,b+1,q*.44,.64,.02],['thigh'+n,0,q*.12,1.2,0],['shin'+n,b+3,q*.17,.66,.06],['foot'+n,b+4,q*.17,.09,-.03]]
B+=[['heart',2,.022,1.765,.055],['gut',0,0,1.42,.06]]
M=Beast('monster',.0444,B,[],h=1.,grid=.0072);id_=M.id;J=lambda n:M.J[id_[n]];a=M.add;t=lambda b,f,k=None:M.two(b,f,k) if b+'L' in id_ else M.add(b,both(f),k)
# ---------- the body, a muscle at a time ----------
a('chest',ell((0,1.86,-.045),(.165,.275,.125)),.05);a('chest',ell((0,2.0,-.07),(.17,.10,.095)),.06);a('spine',cap((0,1.70,-.07),(0,1.38,-.045),.075,.066),.09);a('spine',ell((0,1.52,-.02),(.085,.15,.062)),.06);a('hips',ell((0,1.24,-.015),(.12,.085,.085)),.06)
t('hips',cap((.050,1.285,-.070),(.108,1.290,.005),.020,.017),.045);t('hips',cap((.108,1.290,.005),(.080,1.250,.044),.017,.012),.045);a('hips',ell((0,1.20,.035),(.045,.04,.04)),.04);t('hips',ell((.075,1.21,-.075),(.055,.075,.05)),.05)
for i in range(17):y=1.27+i*.0505;z=-.115-.062*math.sin(i/16*3.0)-.012*(i>13);a('hips' if i<3 else 'spine' if i<8 else 'chest',ell((0,y,z),(.0125,.0145,.026)),.016) # knobs of the spine
t('spine',cap((.035,1.36,-.095),(.04,1.66,-.125),.022,.026),.035);t('chest',cap((.04,1.66,-.125),(.035,2.02,-.125),.025,.02),.04)
t('chest',cap((.014,2.055,.072),(.10,2.075,.088),.0135,.0115),.016);t('chest',cap((.10,2.075,.088),(.225,2.082,-.01),.0115,.0135),.016) # collar bones
t('chest',ell((.105,1.955,.030),(.085,.060,.030)),.05);t('chest',ell((.13,1.78,-.075),(.045,.15,.055)),.05)
t('chest',cap((.075,2.035,-.150),(.205,2.045,-.105),.012,.012),.02);t('chest',cap((.075,2.035,-.150),(.105,1.85,-.158),.010,.013),.02);t('chest',ell((.115,1.96,-.138),(.055,.085,.018)),.03);t('neck',cap((.045,2.19,-.02),(.15,2.075,-.075),.024,.018),.04)
a('neck',cap((0,2.04,-.035),(0,2.3,.075),.043,.036),.045);t('neck',cap((.018,2.06,.082),(.058,2.31,.065),.0095,.0125),.016);t('neck',cap((.032,2.10,.045),(.036,2.27,.095),.010,.010),.02);a('neck',cap((0,2.08,.062),(0,2.24,.125),.0165,.0155),.014)
for i in range(6):a('neck',ell((0,2.095+i*.024,.073+i*.0105),(.0165,.0052,.010)),.006)
Lp=lambda n,m,k,o=(0,0,0):J(n+'L')*(1-k)+J(m+'L')*k+V(*o)
t('arm',ell((.247,2.035,-.03),(.055,.06,.055)),.04);t('arm',cap((.24,2.03,-.03),Lp('arm','fore',1),.028,.024),.03);t('arm',ell(Lp('arm','fore',.17,(.022,0,0)),(.034,.11,.043)),.03);t('arm',ell(Lp('arm','fore',.52,(-.004,0,.021)),(.026,.15,.026)),.022);t('arm',ell(Lp('arm','fore',.50,(.008,0,-.022)),(.027,.17,.025)),.022)
t('arm',ell(J('foreL')+V(-.004,.055,-.002),(.030,.085,.026)),.04);t('fore',ell(J('foreL')+V(-.004,.01,-.02),(.020,.032,.022)),.018);t('fore',ell(J('foreL')+V(.021,.0,.0),(.013,.030,.017)),.03);t('fore',ell(J('foreL')+V(-.024,.0,.0),(.013,.028,.017)),.03);t('fore',cap(J('foreL'),J('handL'),.025,.017),.028);t('fore',ell(Lp('fore','hand',.22,(.014,0,.012)),(.024,.15,.028)),.024);t('fore',ell(Lp('fore','hand',.24,(-.014,0,.004)),(.021,.16,.026)),.024);t('fore',cap(Lp('fore','hand',.3,(.018,0,.012)),Lp('fore','hand',.98,(.012,0,.008)),.010,.008),.014);t('fore',cap(Lp('fore','hand',.35,(-.013,0,.015)),Lp('fore','hand',.98,(-.009,0,.013)),.007,.006),.010)
t('hand',cap(J('handL')+V(0,.02,0),J('handL')+V(.008,-.09,.018),.021,.026),.03)
t('thigh',ell((.115,1.19,-.005),(.058,.07,.062)),.05);t('thigh',cap((.12,1.2,0),Lp('thigh','shin',1),.042,.032),.045);t('thigh',ell(Lp('thigh','shin',.36,(.0,0,.033)),(.036,.19,.034)),.03);t('thigh',ell(Lp('thigh','shin',.55,(.028,0,.018)),(.024,.15,.030)),.022);t('thigh',ell(Lp('thigh','shin',.66,(-.024,0,.020)),(.022,.10,.027)),.022);t('thigh',ell(Lp('thigh','shin',.42,(-.012,0,-.030)),(.036,.18,.030)),.03);t('thigh',cap((.045,1.22,.03),Lp('thigh','shin',.75,(-.026,0,.0)),.013,.012),.03)
t('thigh',ell(J('shinL')+V(0,.070,.008),(.039,.10,.040)),.045);t('shin',ell(J('shinL')+V(0,.018,.032),(.024,.031,.018)),.022);t('shin',ell(J('shinL')+V(.020,.0,.0),(.019,.040,.030)),.034);t('shin',ell(J('shinL')+V(-.020,.0,.0),(.019,.040,.030)),.034);t('shin',cap(J('shinL'),J('footL'),.027,.018),.03);t('shin',cap(J('shinL')+V(0,-.04,.030),J('footL')+V(0,.06,.026),.0105,.0085),.012);t('shin',ell(Lp('shin','foot',.26,(.012,0,-.030)),(.026,.13,.029)),.024);t('shin',ell(Lp('shin','foot',.23,(-.013,0,-.028)),(.024,.115,.027)),.024);t('shin',cap(Lp('shin','foot',.45,(0,0,-.034)),J('footL')+V(0,-.02,-.045),.010,.009),.02)
for q in(.026,-.026):t('foot',ell(J('footL')+V(q,.005,.004),(.0125,.017,.016)),.014)
t('foot',ell(J('footL')+V(0,-.045,-.045),(.024,.032,.030)),.02);t('foot',cap(J('footL')+V(0,-.01,.01),J('footL')+V(.006,-.052,.15),.027,.026),.025)
RIB=[]
for i in range(11): # ribs you can count through the skin
    y=2.025-i*.0445;sh=.78+.22*math.sin(min(1,(i+1)/5)*1.57)-.075*max(0,i-6);A=np.linspace(-1.35,1.15 if i<8 else .8-.35*(i-8),9);RIB.append(np.stack([np.cos(A)*.166*sh,y-.052*np.sin((A+1.35)*.95),-.045+np.sin(A)*.128*sh],1))
ribN=near([both(path(q,.0088,.004)) for q in RIB])
def fibre(x,y,z,f=62):return (1-np.abs(noise(x*f,y*f*.11,z*f)))**3
def wrink(x,y,z):
    j=0
    for n,r in(('foreL',.05),('handL',.045),('shinL',.06),('footL',.05)):c=J(n);j=j+np.exp(-((np.abs(x)-c[0])**2+(y-c[1])**2+(z-c[2])**2)/r**2)
    return j
def skinB(x,y,z):
    limb=cl(ss(.2,.27,np.abs(x))+ss(1.12,1.0,y)*.8);w=wrink(x,y,z)
    return .0035*noise(x*13,y*13,z*13)+.0016*noise(x*41,y*33,z*41)+.0030*limb*(1-np.abs(noise(x*34+3,y*4,z*34)))**6-.0022*w*(1-np.abs(noise(x*9,y*62+2*noise(x*20,y*8,z*20),z*9)))**4-.0020*(1-limb)*(1-np.abs(noise(x*6,y*40,z*8)))**7*ss(1.72,1.5,y)*ss(1.2,1.3,y)+.0016*(1-np.abs(noise(x*15+9,y*7,z*15)))**11
def closed0(x,y,z):
    d=np.ones(np.broadcast(x,y,z).shape)
    for _,f,k in M.parts:d=smin(d,f(x,y,z),k)
    m=(y>1.42)&(y<2.12);r=np.where(m,ribN(x,y,z),1.);d=smin(d,r+.0015,.014)
    return cut(d,ell((0,1.50,.085),(.095,.12,.048))(x,y,z),.06)
closed=lambda x,y,z:closed0(x,y,z)-skinB(x,y,z)
FL=lambda k,o:Lp('fore','hand',k,o);TR=lambda k,o:(Lp('thigh','shin',k,o))*V(-1,1,1)
HO=[ell((.012,1.745,.115),(.125,.225,.14)),ell((0,1.45,.075),(.074,.17,.08)),cap((0,1.44,-.175),(0,1.96,-.205),.036,.044),cap(FL(.2,(.012,0,.048)),FL(.8,(.008,0,.036)),.034,.025),cap(TR(.22,(.02,0,.082)),TR(.8,(.008,0,.058)),.046,.034)];hole0=near(HO)
hole=lambda x,y,z:hole0(x,y,z)+.017*noise(x*17+2,y*17,z*17)+.009*noise(x*48,y*48,z*48)
def patch(x,y,z): # flayed: the skin is gone and the muscle under it shows
    g=lambda cx,cy,cz,r:1-np.sqrt((x-cx)**2+((y-cy)*.62)**2+(z-cz)**2)/r
    m=np.maximum.reduce([g(.25,1.98,.02,.13),g(-.4,1.12,0,.1),g(.17,.52,.05,.1),g(-.1,2.02,.06,.075),g(.13,1.02,.05,.09),g(-.12,1.9,-.16,.09)]);return ss(-.03,.05,m+.28*noise(x*15,y*15,z*15)+.1*noise(x*44,y*44,z*44))
def bodyF(x,y,z):
    d=closed(x,y,z);q=np.where(np.abs(d)<.03,patch(x,y,z),0);return cut(d+q*(.0085-.0045*fibre(x,y,z)),hole(x,y,z),.007)
def muscleC(P,k=1.):x,y,z=P.T;f=fibre(x,y,z);m=.55+.35*noise(x*30,y*12,z*30);fat=ss(.45,.75,fbm(x*20,y*12,z*20));return lerp(np.stack([mix(.19*m,.32,f*.45),mix(.013*m,.125,f*.4),mix(.011*m,.09,f*.4)],1)*np.broadcast_to(k,len(P))[:,None],(.33,.21,.12),fat*.55)
VN=lambda P,f=11:(1-np.abs(noise(P[:,0]*f+3,P[:,1]*f*.6,P[:,2]*f)+.35*noise(*(P*f*2.7).T)))**14
def pale(P,f): # skin of something long dead: blotched, thin, with dark veins under it
    x,y,z=P.T;b=ss(-.5,.7,fbm(x*6,y*5,z*6)*1.6);c=lerp(col((.40,.385,.355),len(P)),(.235,.20,.215),b);c=lerp(c,(.30,.26,.165),.5*ss(.1,.6,noise(x*5+9,y*3,z*5)));c=lerp(c,(.085,.055,.10),VN(P)*.75);c=lerp(c,(.17,.05,.045),.6*ss(.35,.7,noise(x*17,y*15,z*17+4)));return c*(.86+.2*noise(x*90,y*90,z*90))[:,None]
def bodyC(P,N):
    x,y,z=P.T;c=pale(P,closed);A=np.ones(len(P));lim=np.maximum(ss(1.45,.8,y+.12*noise(x*9,y*5,z*9))*ss(.3,.4,np.abs(x))*.93,ss(.3,.05,y)*.75);c=lerp(c,(.045,.026,.024),lim);A-=.35*lim
    o=hole(x,y,z);cd=closed(x,y,z);q=patch(x,y,z);red=np.maximum(ss(.05,.004,o+.02*noise(x*30,y*11,z*30)),ss(.02,.6,q)*.9);c=lerp(c,(.13,.012,.01),red*.92);A=mix(A,.42,red);m=ss(.45,.8,q);c=c+(muscleC(P)-c)*m[:,None];A=mix(A,.3,m)
    run=ss(.2,.6,.5+.5*noise(x*44,y*1.6,z*44))*ss(.5,1.35,y)*ss(.2,.12,np.abs(x))*ss(1.5,1.3,y)*ss(-.02,.05,z);c=lerp(c,(.10,.008,.007),run*.85);A=mix(A,.45,run*.85)
    deep=(o<.006)&(cd<-.0055);k=mix(1,.42,cl(-cd/.09));rim=ss(-.016,-.007,cd);mc=lerp(muscleC(P,k),(.30,.215,.13),rim*.7);c=np.where(deep[:,None],mc,c);A=np.where(deep,.3,A);return c,A
# ---------- the head: a dead man's face pulled too long, and a mouth torn back to the ears ----------
EY=V(.0455,2.413,.2125);ER_=.0225
_h1=uni([ell((0,2.487,.085),(.083,.108,.118)),ell((0,2.445,.165),(.072,.088,.072)),ell((0,2.345,.205),(.040,.045,.058)),both(cap((.014,2.452,.245),(.076,2.452,.200),.0125,.012)),both(cap((.040,2.366,.232),(.080,2.388,.182),.0125,.012)),both(cap((.080,2.388,.182),(.091,2.402,.105),.012,.010)),both(cap((.078,2.38,.12),(.066,2.30,.115),.016,.014)),cap((0,2.442,.246),(0,2.392,.270),.0085,.0105)],.022)
_nk=cap((0,2.06,-.04),(0,2.33,.07),.042,.040);_ear=both(turned(ell((.094,2.418,.085),(.009,.032,.018)),(.094,2.418,.085),(0,0,1),-.15));_wing=both(ell((.0125,2.378,.262),(.0085,.010,.012)))
_mouth=near([ell((0,2.290,.225),(.078,.040,.105)),both(cap((.060,2.302,.225),(.088,2.348,.150),.017,.004))])
def bare(x,y,z): # where the skin has come away from the skull
    g=lambda cx,cy,cz,r:1-np.sqrt((x-cx)**2+((y-cy)*.9)**2+(z-cz)**2)/r;m=np.maximum.reduce([g(.088,2.51,.17,.090),g(.080,2.39,.195,.062),g(-.06,2.57,.1,.05)]);return ss(-.02,.05,m+.2*noise(x*24,y*24,z*24)+.08*noise(x*66,y*66,z*66))
def headF_(x,y,z):
    ax=np.abs(x);d=_h1(x,y,z);d=smin(d,_nk(x,y,z),.045)
    for f,k in((ell((.081,2.468,.165),(.013,.040,.045)),.03),(ell((.079,2.332,.178),(.022,.042,.048)),.028),(ell((EY[0],EY[1]-.001,.257),(.034,.031,.040)),.014)):d=cut(d,f(ax,y,z),k)
    d=smin(d,_ear(x,y,z),.008);d=cut(d,both(ell((.104,2.42,.092),(.006,.02,.010)))(x,y,z),.004);d=smin(d,_wing(x,y,z),.007);d=smin(d,np.sqrt((ax-EY[0])**2+(y-EY[1])**2+(z-EY[2])**2)-ER_*1.17,.012)
    s=ell((EY[0]+.001,EY[1]+.0015,EY[2]+.021),(.0205,.0105,.019));d=cut(d,s(ax,y-.10*(ax-EY[0]),z),.003) # eyelids that can't close any more
    d=cut(d,both(ell((.0085,2.366,.272),(.0048,.0095,.014)))(x,y,z),.004);d=cut(d,_mouth(x,y,z),.006)
    r=np.hypot(ax-EY[0],(y-EY[1])*1.25);bag=(.5+.5*np.sin(r*560))**3*ss(.050,.030,r)*ss(.021,.026,r);mm=np.hypot(x*.8,y-2.300);lip=(.5+.5*np.sin(np.arctan2(y-2.300,x)*46+3*noise(x*40,y*40,z*40)))**2*ss(.095,.055,mm)*ss(.034,.045,mm)*ss(.12,.17,z);br=(1-np.abs(noise(x*14+7,y*62,z*14)))**6*ss(2.465,2.49,y)*ss(.12,.17,z);b=bare(x,y,z)
    return d-.0016*noise(x*28,y*28,z*28)-.0011*noise(x*80,y*70,z*80)+.0016*bag+.0026*lip+.0022*br-.0016*(1-np.abs(noise(x*11+4,y*11,z*11)))**12*ss(2.45,2.5,y)+.0050*b+.0035*b*(1-np.abs(noise(x*14+9,y*14,z*14)))**22
_jw=uni([both(cap((.069,2.292,.118),(.062,2.232,.145),.0155,.0145)),both(cap((.062,2.232,.145),(.022,2.192,.262),.014,.0155)),cap((-.022,2.192,.262),(.022,2.192,.262),.0165,.0165),ell((0,2.182,.264),(.021,.013,.014)),ell((0,2.216,.17),(.045,.016,.07))],.018)
jawF=lambda x,y,z:_jw(x,y,z)-.0016*noise(x*30,y*30,z*30)-.0012*noise(x*85,y*85,z*85)-.0016*(1-np.abs(noise(x*50,y*9,z*50)))**5
def tears(P):x,y,z=P.T;return ss(.013,.003,np.abs(np.abs(x)-EY[0]-.010*noise(y*30,np.sign(x)*2,2)))*ss(2.405,2.385,y)*ss(2.17,2.3,y)*ss(.12,.17,z)
def headC(P,N):
    x,y,z=P.T;c=pale(P,headF_);A=np.ones(len(P));r=np.sqrt((np.abs(x)-EY[0])**2+(y-EY[1])**2*1.1+((z-.235)*.6)**2);e=ss(.047,.024,r);c=lerp(c,(.05,.012,.016),e*.92);A-=.45*e
    mm=np.sqrt((x*.72)**2+(y-2.296)**2+((z-.225)*.6)**2);m=np.maximum(ss(.072,.040,mm),ss(.012,.002,_mouth(x,y,z)));c=lerp(c,(.095,.010,.010),m);A=mix(A,.32,m);tr=tears(P)*.9;c=lerp(c,(.020,.008,.008),tr);A=mix(A,.5,tr);n_=ss(.020,.008,np.hypot(np.abs(x)-.0085,y-2.366))*(z>.24);c=lerp(c,(.02,.008,.008),n_*.9)
    w=bare(x,y,z);c=lerp(c,(.16,.013,.01),ss(.02,.35,w));A=mix(A,.35,ss(.02,.35,w));k=.62+.4*noise(x*17,y*17,z*17);bo=np.array([.42,.33,.205])*k[:,None];bo=lerp(bo,(.13,.012,.009),ss(.05,.5,noise(x*21+5,y*9,z*21))*.75);bo=lerp(bo,(.012,.008,.006),(1-np.abs(noise(x*14+9,y*14,z*14)))**18*.9);w2=ss(.55,.95,w);c=c+(bo-c)*w2[:,None];return c,mix(A,.28,w2)
def jawC(P,N):x,y,z=P.T;c=pale(P,jawF);m=np.maximum(ss(2.218,2.236,y)*.95,.55*ss(.0,.6,noise(x*30,y*9,z*30)));return lerp(c,(.10,.011,.010),m),1-.68*m
# ---------- helpers ----------
def surf(f,lo,hi,S,colr,n,W,fine=None):
    P,F=net(f,V(*lo),V(*hi),S*(1.35 if LITE else 1));o=mesh('x',P,F);n=n//(2 if LITE else 1)
    if fine:
        g=o.vertex_groups.new(name='f');q=fine(pts(o))
        for i in range(11):
            j=np.where((q*10).round()==i)[0]
            if len(j):g.add(j.tolist(),i/10,'REPLACE')
        apply(o,('DECIMATE',dict(ratio=min(1,n/tris(o)),vertex_group='f',vertex_group_factor=.4,invert_vertex_group=True)))
    else:thin(o,n)
    P=pts(o);F=[tuple(p.vertices) for p in o.data.polygons];N=grad(f,P,S*.45);c,A=colr(P,N);M.put(P,N,c,A,F,W);bpy.data.objects.remove(o)
def two_(b1,b2,w):
    def f(P):q=np.clip(w(P),0,1);W=np.zeros((len(P),len(B)));W[:,id_[b1]]=1-q+1e-3;W[:,id_[b2]]=q+1e-3;return W
    return f
wetC=lambda a,v,f=30:lambda P:lerp(np.array(a)*(.72+.45*noise(*(P*f).T))[:,None],v,(1-np.abs(noise(*(P*38+7).T)))**9*.85)
def boneC(P):x,y,z=P.T;k=.8+.25*noise(x*50,y*50,z*50);return lerp(np.array([.40,.30,.185])*k[:,None],(.15,.014,.011),ss(.05,.5,noise(x*26+3,y*26,z*26))*.85)
def main():
    surf(bodyF,(-.62,-.03,-.32),(.62,2.24,.32),M.grid,bodyC,48000,None,lambda P:np.clip(ss(1.25,1.5,P[:,1])*ss(.3,.2,np.abs(P[:,0]))+.5*patch(*P.T),0,1));log('body')
    M.parts,P0=[(id_['head'],_h1,0),(id_['neck'],_nk,0)],M.parts;surf(headF_,(-.15,2.1,-.09),(.15,2.63,.34),.0036,headC,31000,None,lambda P:ss(.12,.2,P[:,2]));M.parts=P0
    surf(jawF,(-.12,2.14,.07),(.12,2.33,.31),.0038,jawC,8000,'jaw');log('head')
    # hands: far too long, and black from the wrist down
    for q,n in((1,'L'),(-1,'R')):
        W=J('hand'+n)+V(q*.01,-.10,.02);L=[ell(W+V(0,.02,0),(.022,.055,.034))];cl_=[]
        for f in range(4):
            o=(f-1.5)*.025;l=(.38,.46,.44,.34)[f];K=np.array([W+V(q*(k[0]*.6+.006),-.015+k[1]*l,o*(1-k[1])+k[2]*.55) for k in((0,.08,0),(.012,-.34,.02),(.02,-.66,.035),(.005,-.86,.1),(-.012,-1.04,.17))]);L.append(path(K[:4],lambda u:.0118-.0025*u,.004));L+=[ell(k,(.0142,.018,.0142)) for k in K[1:3]];L.append(cap(W+V(q*.012,.06,o*.5),K[0],.006,.0085));cl_.append(path(spline([K[3]+(K[2]-K[3])*.12,K[3]*.5+K[4]*.5+V(q*.006,-.006,-.008),K[4]],7),lambda u:.0082*(1-u**1.4)+.0009,.002))
        K=np.array([W+V(-q*.01,.05,.025),W+V(-q*.035,-.03,.07),W+V(-q*.045,-.11,.095)]);L.append(path(K,lambda u:.0145-.004*u,.005));L.append(ell(K[1],(.0155,.018,.0155)));cl_.append(path([K[2],K[2]+V(q*.004,-.035,.012),K[2]+V(q*.014,-.07,.034)],lambda u:.0085*(1-u**1.4)+.0009,.002))
        u,cw=uni(L,.010),near(cl_);f=lambda x,y,z:np.minimum(u(x,y,z)-.0011*noise(x*70,y*24,z*70)+.0013*(1-np.abs(noise(x*14,y*110,z*14)))**5,cw(x,y,z))
        def hc(P,N):k=ss(.002,-.002,cw(*P.T)-u(*P.T));x,y,z=P.T;c=np.array([.105,.066,.058])*(.75+.4*noise(x*40,y*20,z*40))[:,None];return lerp(c,(.022,.016,.012),k),.85-.7*k
        surf(f,W+V(-.12,-.52,-.12),W+V(.12,.10,.22),.0044,hc,6500,'hand'+n)
        F_=J('foot'+n);L=[ell(F_+V(q*.006,-.05,.14),(.036,.020,.04))];cl_=[]
        for k in range(4):b=F_+V(q*.012+(k-1.5)*.020,-.048,.15);e=b+V((k-1.5)*.010,-.012,.075);L.append(path(spline([b,b*.5+e*.5+V(0,.017,0),e],6),.0115,.004));cl_.append(path([e,e+V(0,.004,.022),e+V(0,-.02,.052)],lambda u:.0085*(1-u**1.4)+.0009,.002))
        u2,cw2=uni(L,.012),near(cl_);f=lambda x,y,z:np.minimum(u2(x,y,z)-.0012*noise(x*60,y*60,z*30),cw2(x,y,z))
        def fc(P,N):k=ss(.002,-.002,cw2(*P.T)-u2(*P.T));x,y,z=P.T;c=np.array([.12,.085,.075])*(.75+.4*noise(x*40,y*30,z*30))[:,None];return lerp(c,(.022,.016,.012),k),.85-.7*k
        surf(f,F_+V(-.09,-.12,.06),F_+V(.09,.03,.31),.0046,fc,3000,'foot'+n)
    log('hands and feet');inside();face();log('all',sum(len(q[5]) for q in M.out),'tris')
def inside():
    T_=M.tube;sp=lambda K,n:spline(K,max(4,n//2 if LITE else n));_rs=np.arange(.03,.3,.004)
    def wall(x,y,d,z0=-.045):v=closed0(x*_rs,np.full(len(_rs),y),z0+d*_rs)>-.010;return _rs[v.argmax()] if v.any() else .15
    for i in range(13): # backbone
        y=1.40+i*.048;z=-.118-.028*math.sin(i/12*3.1);b='spine' if i<5 else 'chest';T_([V(0,y-.021,z),V(0,y-.014,z),V(0,y,z),V(0,y+.014,z),V(0,y+.021,z)],np.array([.026,.033,.027,.033,.026]),boneC,.05,sides=12,bone=b);T_([V(0,y,z-.02),V(0,y-.012,z-.05),V(0,y-.030,z-.078)],np.array([.006,.0055,.004]),boneC,.05,h=np.array([.014,.013,.008]),sides=8,bone=b)
        for q in(1,-1):T_([V(q*.02,y,z-.01),V(q*.055,y+.006,z-.030)],np.array([.009,.006]),boneC,.05,sides=6,bone=b)
        T_([V(0,y+.018,z),V(0,y+.030,z)],np.array([.026,.026]),wetC((.30,.25,.21),(.2,.03,.02)),.12,sides=10,bone=b)
    E=((1.36,1.34,.7,1.33,1.30,.45,1.2,1.0),(1.36,1.33,1.34,.55,1.31,1.22,.8,1.05)) # ribs: some snapped, some bent outwards like fingers
    for h,q in enumerate((1,-1)):
        for i in range(8):
            y=1.985-i*.0475;end=E[h][i];snap=end<1;bent=(.05+.03*(i%2)) if snap else 0;n=9 if LITE else 20;K=[]
            for u in np.linspace(0,1,n):
                A=mix(-1.3,end,u);Y=y-.052*math.sin((A+1.3)*1.0);r=wall(q*math.cos(A),Y,math.sin(A));o=bent*float(ss(.5,1,u));K.append(V(q*math.cos(A)*(r+o*.6),Y+.0*o,-.045+math.sin(A)*r+o))
            u=np.linspace(0,1,n);w=.0072*(1+.15*np.sin(u*9))*np.where(snap&(u>.93),.45,1);K=spline(K,n);T_(K,w,(lambda P,K=K,s=snap:lerp(boneC(P),(.17,.018,.013),s*ss(.05,.0,np.linalg.norm(P-K[-1],axis=1)))),.05,h=w*1.55,sides=9,bone='chest' if i<6 else 'spine')
            if not snap:T_([K[-1],K[-1]*.4+V(q*.012,y-.012,.112)*.6,V(q*.010,y+.004,.112)],np.array([.0085,.0075,.0075]),wetC((.40,.33,.27),(.22,.05,.03)),.12,sides=7,bone='chest' if i<6 else 'spine')
            if i<7 and not LITE: # rags of muscle still strung between the ribs
                for k in range(3):j=R.integers(2,n-5);p=K[j];g=p+V(rr(-.01,.01),-rr(.02,.044),rr(-.006,.004));T_([p,(p+g)/2+V(0,0,-.004),g],np.array([.005,.0022,.0035])*rr(.7,1.5),wetC((.17,.018,.014),(.3,.16,.1)),.25,sides=5,bone='chest')
    sw=np.array([.020,.021,.0135,.0145,.013,.0145,.012,.008]);T_(sp([V(0,2.015,.098),V(0,1.985,.108),V(.003,1.945,.114),V(-.002,1.905,.119),V(.002,1.865,.121),V(.002,1.825,.120),V(.003,1.79,.117),V(.003,1.755,.112)],16),np.interp(np.linspace(0,7,len(sp([V(0,0,0),V(0,1,0),V(0,2,0)],16))),range(8),sw),boneC,.05,h=.0075,sides=10,bone='chest')
    org=lambda f,lo,hi,c,b,n,S=.0052:M.solid(f,lo,hi,S,lambda P,N:c(P),.12,b,n)
    lung=uni([ell((.066,1.90,-.005),(.046,.070,.055)),ell((.074,1.80,-.005),(.052,.075,.062))],.012)
    for q in(1,-1):org(lambda x,y,z,q=q:lung(x*q,y,z)-.0032*noise(x*60,y*60,z*60)-.0016*noise(x*140,y*140,z*140)+.006*np.exp(-((y-1.848-.3*z)/.004)**2),(-.14,1.70,-.09) if q<0 else (.005,1.70,-.09),(-.005,1.99,.075) if q<0 else (.14,1.99,.075),wetC((.21,.075,.070),(.05,.008,.012),55),'chest',4500)
    ht=uni([ell((.018,1.780,.052),(.040,.040,.036)),ell((.034,1.748,.062),(.030,.038,.030)),ell((-.008,1.800,.046),(.024,.022,.024))],.016);vs=near([path(spline([V(.018,1.79,.066),V(.030,1.765,.088),V(.040,1.725,.082)],8),.0026,0),path(spline([V(.010,1.79,.080),V(.006,1.765,.080),V(.022,1.735,.088)],8),.0022,0)])
    org(lambda x,y,z:np.minimum(ht(x,y,z)-.0015*noise(x*60,y*60,z*60),vs(x,y,z)),(-.045,1.70,-.0),(.085,1.835,.112),lambda P:lerp(wetC((.21,.011,.012),(.34,.17,.08))(P),(.34,.20,.09),np.maximum(ss(.35,.65,noise(*(P*45).T))*.6*ss(1.755,1.79,P[:,1]),ss(.0022,0,vs(*P.T))*.0)),'heart',5000,.0036)
    for K,w,c in(([V(.008,1.805,.05),V(.006,1.85,.052),V(.022,1.885,.030),V(.040,1.875,-.02),V(.030,1.80,-.075)],.0135,(.24,.035,.03)),([V(-.012,1.805,.05),V(-.020,1.86,.045),V(-.016,1.93,.03)],.0105,(.075,.018,.05)),([V(.022,1.80,.058),V(.034,1.835,.056),V(.066,1.855,.03)],.0095,(.10,.02,.05)),([V(.010,1.875,.045),V(.022,1.93,.04),V(.036,2.02,.045)],.006,(.24,.035,.03))):
        K=sp(K,16);T_(K,w,wetC(c,(.3,.1,.06)),.12,sides=11,bone=two_('heart','chest',lambda P:ss(1.80,1.87,P[:,1])))
    org(lambda x,y,z:uni([ell((-.040,1.638,.015),(.068,.040,.058)),ell((.028,1.655,.030),(.050,.024,.040))],.03)(x,y,z)-.0022*noise(x*30,y*30,z*30),(-.125,1.58,-.06),(.095,1.70,.09),wetC((.105,.013,.010),(.19,.03,.02)),'spine',3000);org(lambda x,y,z:path(spline([V(.035,1.68,.0),V(.066,1.645,.028),V(.052,1.605,.050),V(.005,1.598,.056)],9),lambda u:.031-.017*u,.01)(x,y,z)-.0012*noise(x*70,y*20,z*70),(-.03,1.55,-.05),(.12,1.73,.10),wetC((.28,.125,.085),(.2,.03,.02)),'spine',2600)
    # guts: folded into the belly, with loops hanging out over one hip on their sheet of fat
    def low(P):y=P[:,1];g=ss(1.45,1.28,y);W=np.zeros((len(P),len(B)));W[:,id_['gut']]=g+1e-3;W[:,id_['spine']]=(1-g)*ss(1.40,1.55,y)+1e-3;W[:,id_['hips']]=(1-g)*ss(1.55,1.40,y)+1e-3;return W
    gc=lambda P:lerp(np.array([.30,.105,.080])*(.72+.4*noise(*(P*42).T))[:,None],(.13,.010,.020),np.maximum((1-np.abs(noise(*(P*34+5).T)))**9*.9,ss(.3,.7,noise(*(P*11).T))*.45))
    def coil(K,r,n):
        Pg=sp(K,n);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Pg,axis=0),axis=1))];T_(Pg,r*(1+.10*np.sin(s*210+3*np.sin(s*31)))*(1-.30*(np.abs(np.sin(s*47+2))<.10))*np.where((s<.004)|(s>s[-1]-.004),.55,1),gc,.12,sides=11,bone=low);return Pg
    n=30;coil([V((1 if i%2 else -1)*(.040*rr(.35,1.3)),1.588-.0083*i+rr(-.020,.020),.040+.026*math.sin(i*1.9)+rr(-.012,.014)) for i in range(n)],.0158,300)
    for K,r,n in(([V(-.02,1.40,.07),V(-.07,1.36,.115),V(-.125,1.25,.122),V(-.148,1.08,.12),V(-.118,.98,.128),V(-.088,1.07,.138),V(-.080,1.22,.135),V(-.03,1.37,.09)],.0165,110),([V(-.03,1.42,.07),V(-.095,1.38,.10),V(-.165,1.26,.092),V(-.186,1.0,.085),V(-.166,.77,.10),V(-.132,.70,.115),V(-.112,.82,.128),V(-.116,1.10,.138),V(-.075,1.33,.12),V(-.02,1.41,.08)],.0152,150),([V(0,1.39,.08),V(-.03,1.33,.125),V(-.072,1.27,.150),V(-.098,1.17,.152),V(-.066,1.125,.155),V(-.045,1.22,.150),V(0,1.33,.12),V(.02,1.40,.07)],.0145,80)):
        Pg=coil(K,r,n);m=len(Pg)//2;a_=Pg[:m][::3 if not LITE else 6];b_=Pg[::-1][:m][::3 if not LITE else 6];k=len(a_);S_=np.stack([a_,(a_*2+b_)/3+V(0,-.004,.004),(a_+b_*2)/3+V(0,-.004,-.004),b_],1).reshape(-1,3);F=[(i*4+j,i*4+j+1,i*4+j+5,i*4+j+4) for i in range(k-1) for j in range(3) if noise(i*.8+r*900,j*.7,1.)<.25];nn=nrm(np.cross(b_-a_,np.gradient(a_,axis=0)));N_=np.repeat(nn,4,0);cc=wetC((.27,.15,.085),(.20,.012,.02))(S_)
        for q in(1,-1):M.put(S_+N_*q*.0008,N_*q,cc,.12,[f[::q] for f in F],low)
    for x,z,w in((-.012,.008,.0088),(.014,-.002,.0072)):T_([FL(k,(x,0,z+.006)) for k in(0,.06,.14,.5,.88,1)],np.array([1.7,1.6,1.05,.9,1.1,1.5])*w,boneC,.05,sides=10,bone='foreL')
    T_([TR(k,(.004,0,.018)) for k in(0,.10,.2,.5,.84,.94,1)],np.array([.026,.024,.0155,.0145,.0165,.027,.029]),boneC,.05,sides=12,bone='thighR')
    for (k0,k1,L_,b,o,cnt) in((.16,.84,FL,'foreL',(.010,0,.026),5),(.18,.84,TR,'thighR',(.008,0,.046),5)): # cords of sinew over the open arm and leg
        for i in range(cnt):e=V((i-(cnt-1)/2)*.009,0,-abs(i-(cnt-1)/2)*.004);T_(sp([L_(k0,o)+e*1.3,L_(.5,o)+e*.8+V(0,0,rr(-.004,.004)),L_(k1,o)+e*.6],12),rr(.0026,.0046),wetC((.24,.03,.024) if i%2 else (.36,.26,.19),(.12,.01,.01)),.2,sides=6,bone=b)
    for i in range(14 if LITE else 34): # rags of skin round the wound
        A=rr(0,6.283);c=V(.012+math.cos(A)*.118,1.735+math.sin(A)*.222);zs=np.arange(.2,-.05,-.005);v=closed0(np.full(len(zs),c[0]),np.full(len(zs),c[1]),zs)<0;z=zs[v.argmax()] if v.any() else None
        if z is None:continue
        L=rr(.02,.10);w=rr(.004,.013);o=V(math.cos(A),0,.6);K=[V(c[0],c[1],z-.004),V(c[0],c[1]-L*.35,z+.010)+o*.004,V(c[0]+rr(-.006,.006),c[1]-L*.8,z+.006),V(c[0]+rr(-.01,.01),c[1]-L,z+.002)];T_(sp(K,8),w*np.interp(np.linspace(0,1,len(sp(K,8))),(0,.5,1),(1,.8,.12)),(lambda P:lerp(pale(P,None),(.14,.012,.01),.35+.5*ss(-.3,.3,noise(*(P*60).T)))) if i%2 else wetC((.15,.014,.012),(.3,.2,.12)),.4,h=.0012,sides=6,bone='chest' if c[1]>1.62 else 'spine')
def face():
    T_=M.tube;tc=lambda root,c0=(.40,.315,.185):(lambda P:lerp(np.array(c0)*(.85+.25*noise(*(P*120).T))[:,None],(.10,.022,.015),ss(.016,.002,np.linalg.norm(P-root,axis=1))*.85+.25*ss(.1,.6,noise(*(P*70).T))))
    for up,n in((1,24),(0,22)): # long uneven teeth, most of them broken or crowded
        for i in range(n):
            u=(i+.5)/n*2-1;A=u*1.28;p=V(math.sin(A)*.0545,2.330-.006*abs(u)+.012*u*u if up else 2.226+.034*u*u,.168+math.cos(A)*.094-(0 if up else .006))
            if R.random()<.06:continue
            L=(rr(.012,.022) if R.random()<.16 else rr(.026,.056))*(1-.35*abs(u))*(-1 if up else 1);k=rr(.85,1.2);br=R.random()<.2;out=V(math.sin(A),0,math.cos(A));K=[p-V(0,L*.15,0),p+V(0,L*.3,0)+out*.0025,p+V(0,L*.7,0)+out*.002,p+V(rr(-.003,.003),L,rr(-.003,.002))-out*.003];w=np.array([.0042,.0047,.0034,.0018 if br else .0004])*k;T_(spline(K,5 if LITE else 9),np.interp(np.linspace(0,3,5 if LITE else 9),range(4),w),tc(p),.05,h=np.interp(np.linspace(0,3,5 if LITE else 9),range(4),w)*.8,sides=7,bone='head' if up else 'jaw')
        A=np.linspace(-1.36,1.36,12 if LITE else 34);K=np.stack([np.sin(A)*.0555,(2.3345-.006*np.abs(A/1.3)+.012*(A/1.3)**2) if up else 2.222+.034*(A/1.3)**2,.168+np.cos(A)*.094-(0 if up else .008)],1);T_(K,.0056+.0012*np.sin(A*38),wetC((.115,.020,.022),(.05,.006,.010)),.14,sides=9,bone='head' if up else 'jaw')
    K=[V(0,2.246,.10),V(0,2.256,.14),V(.003,2.257,.18),V(.006,2.250,.215),V(.011,2.236,.246),V(.016,2.205,.272),V(.018,2.165,.282)];k=8 if LITE else 22;w=np.interp(np.linspace(0,1,k),(0,.3,.7,.92,1),(.027,.030,.023,.013,.004));M.tube(spline(K,k),w,lambda P:lerp(np.array([.135,.026,.032])*(.6+.7*noise(*(P*190).T))[:,None],(.035,.008,.012),ss(.010,.0,np.abs(P[:,0]-.006))*.6),.2,h=w*.45,sides=12,bone='jaw')
    jw=two_('head','jaw',lambda P:ss(2.35,2.24,P[:,1]))
    for q in(1,-1): # the torn cheeks: cords that stretch when the jaw drops
        for i in range(5 if LITE else 11):z=.118+i*(.018 if LITE else .0085)+rr(-.003,.003);x=q*(.0745-.0016*max(0,(z-.17)*100)*.8);g=rr(-.010,.010);K=spline([V(x,2.352,z),V(x*.955,2.32,z+g*.3),V(x*.95,2.275,z+g*.7),V(x*.90,2.232,z+g)],4 if LITE else 8);T_(K,(.0012+.0030*np.abs(np.linspace(-1,1,len(K)))**2.5)*rr(.7,1.6),wetC((.19,.020,.018),(.32,.20,.15)),.3,h=.0011,sides=5,bone=jw)
    for i in range(9): # spit
        A=rr(-1.1,1.1);x=math.sin(A)*.054;z=.168+math.cos(A)*.093;full=i<4;T_([V(x,2.31,z),V(x,2.29,z),V(x,2.27,z),V(x,2.245 if full else rr(2.255,2.27),z)],np.array([.0016,.0007,.0006,.0016]),(.46,.42,.37),.04,sides=5,bone=jw if full else 'head')
    for q in(1,-1): # eyes: black and wet, with a pinprick of light
        c=EY*V(q,1,1);n=(16,20) if LITE else (26,36);t=(np.linspace(0,1,n[0])**1.3)*2.2;A=np.linspace(0,2*np.pi,n[1],endpoint=False);T0,A0=[g.ravel() for g in np.meshgrid(t,A,indexing='ij')];fw=unit(V(-q*.06,-.03,1));ri=unit(np.cross(V(0,1,0),fw));u=np.cross(fw,ri);d=np.cos(T0)[:,None]*fw+np.sin(T0)[:,None]*(np.cos(A0)[:,None]*ri+np.sin(A0)[:,None]*u);v=(1-np.abs(noise(A0*2.6+q*9,T0*1.6,3)))**9*ss(.35,.9,T0)
        C=lerp(lerp(col((.40,.34,.25),len(d)),(.26,.03,.02),np.maximum(v*.95,ss(.6,1.2,T0)*.8)),(.02,.018,.018),ss(.62,.52,T0));C=C*np.where(T0>.52,.35,1)[:,None];C=np.where((T0<.075)[:,None],V(.95,.97,1),lerp(C,(.95,.97,1),ss(.13,.075,T0)));F=[(i*n[1]+j,i*n[1]+(j+1)%n[1],(i+1)*n[1]+(j+1)%n[1],(i+1)*n[1]+j)[::-1] for i in range(n[0]-1) for j in range(n[1])];M.put(c+d*(ER_*np.where(T0<.5,1.03,1))[:,None],d,C,0.,F,'head')
    # hair: thin greasy ropes of it, in clumps
    hw=two_('head','neck',lambda P:.35*ss(2.45,2.0,P[:,1]));clump=[]
    for i in range(24 if LITE else 44):A=rr(0,6.283);e=rr(.1,1.25);clump.append(V(math.cos(A)*math.sin(e),math.cos(e),math.sin(A)*math.sin(e)))
    for d in clump:
        if d[2]>.5 and d[1]<.72:continue
        L0=rr(.22,.85)*(.45 if d[2]>-.1 else 1);sw=V(rr(-.03,.03),0,rr(-.03,.02))
        for j in range(5 if LITE else 8):
            e=nrm((d+R.normal(0,.09,3))[None])[0];p=V(0,2.487,.085)+e*V(.083,.108,.118)*.97;o=nrm(V(e[0],.15,e[2]*.8-.25)[None])[0];L=L0*rr(.6,1.1);u=np.linspace(0,1,5 if LITE else 7);K=p+o*(.040*np.sin(np.minimum(1,u*2.2)*1.57))[:,None]+np.stack([sw[0]*u+.005*np.sin(u*7+j),-L*(u*u*.6+.4*u),sw[2]*u+.005*np.cos(u*6+j)],1);T_(K,(.0021*(1-u)+.0004)*rr(.7,1.6),(.020,.016,.014),.12,h=.0009,sides=3,bone=hw)
def ao(P,N,I):
    T_=BVHTree.FromPolygons(P.tolist(),I.tolist());G=np.random.default_rng(1);D=nrm(G.normal(0,1,(12,3)));o=np.zeros(len(P));Pv=[Vector(p) for p in (P+N*.0025).tolist()]
    def run(ix):
        r=[]
        for i in ix:
            h=0.
            for d in D:
                d=d if d@N[i]>0 else -d;d=nrm((d+N[i]*.35)[None])[0];q=T_.ray_cast(Pv[i],Vector(d.tolist()),.16)
                if q[0] is not None:h+=1-q[3]/.16
            r.append(1-h/12)
        return r
    return run
def save(path,s,tex):
    P=np.concatenate([q[0] for q in s.out]);N=nrm(np.concatenate([q[1] for q in s.out]));C=np.concatenate([q[2] for q in s.out]);JN=np.concatenate([q[3] for q in s.out]);W=np.concatenate([q[4] for q in s.out]);I=[];o=0
    for q in s.out:I.append(q[5]+o);o+=len(q[0])
    I=np.concatenate(I);run=ao(P,N,I);global _run;_run=run;ix=np.array_split(np.arange(len(P)),os.cpu_count()*3)
    with mp.get_context('fork').Pool(os.cpu_count()) as po:A_=np.concatenate(po.map(_go,ix,1))
    e=C[:,3]>0;C[:,:3]*=np.where(e,.18+.82*A_**1.5,1)[:,None];log('shaded')
    bin=[];views=[];acc=[];off=0
    def view(x,st=None):
        nonlocal off;pad=-len(x)%4;bin.append(x+b'\0'*pad);views.append(dict(buffer=0,byteOffset=off,byteLength=len(x),**({'byteStride':st} if st else {})));off+=len(x)+pad;return len(views)-1
    def A(a,ct,ty,st=None,**k):acc.append(dict(bufferView=view(np.ascontiguousarray(a).tobytes(),st),componentType=ct,type=ty,count=len(a),**k));return len(acc)-1
    P=P.astype(np.float32);nodes=[]
    for i,b in enumerate(s.B):ch=[k for k,q in enumerate(s.B) if q[1]==i];nodes.append(dict(name=b[0],translation=(s.J[i]-(s.J[b[1]] if b[1]>=0 else 0)).tolist(),**({'children':ch} if ch else {})))
    nodes.append(dict(name='body',mesh=0,skin=0));inv=np.tile(np.eye(4,dtype=np.float32),(len(s.B),1,1));inv[:,3,:3]=-s.J;n8=np.zeros((len(P),4),np.int8);n8[:,:3]=np.round(np.clip(np.nan_to_num(N),-1,1)*127);w=np.round(W*255).astype(int);w[:,0]=255-w[:,1:].sum(1)
    at=dict(POSITION=A(P,5126,'VEC3',min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=A(n8,5120,'VEC3',4,normalized=True),COLOR_0=A(np.round(np.clip(C,0,1)*255).astype(np.uint8),5121,'VEC4',normalized=True),JOINTS_0=A(JN.astype(np.uint8),5121,'VEC4'),WEIGHTS_0=A(w.astype(np.uint8),5121,'VEC4',normalized=True));ind=A(I.ravel().astype(np.uint32),5125,'SCALAR');ib=A(inv.reshape(-1,16),5126,'MAT4')
    im=[dict(mimeType='image/jpeg',bufferView=view(open(os.path.join(HERE,'..','tex',n+'.jpg'),'rb').read()),name=n) for n in tex]
    js=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' + ravine/tools/body/'+s.name+'.py'),scene=0,scenes=[dict(name=s.name,nodes=[i for i,b in enumerate(s.B) if b[1]<0]+[len(s.B)])],nodes=nodes,skins=[dict(joints=list(range(len(s.B))),skeleton=0,inverseBindMatrices=ib)],meshes=[dict(primitives=[dict(attributes=at,indices=ind,material=0)])],materials=[dict(normalTexture=dict(index=1),pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.55))],images=im,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],accessors=acc,extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],bufferViews=views,buffers=[dict(byteLength=off)])
    j=json.dumps(js,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+off)+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',off,0x004E4942)+b''.join(bin));log('wrote',os.path.basename(path),round(os.path.getsize(path)/1e6,2),'MB',len(P),'verts',len(I),'tris')
def _go(ix):return _run(ix)
from mathutils import Vector
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);main();save(os.path.join(OUT,'monster_lite.glb' if LITE else 'monster.glb'),M,['flesh','skin'])
