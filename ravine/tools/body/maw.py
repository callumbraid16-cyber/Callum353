"""Builds the Maw, the blind thing in the water of Sector 5, with Blender: python maw.py [lite]  ->  maw.glb (or maw_lite.glb), under a minute.
A long pale worm with people's arms. Its head is four jaws that peel open. It faces +z, and every piece of its back is its own bone (the game's own skeleton). COLOR_0's alpha is the same as in monster.py."""
import sys,os,math
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import monster as mo
from monster import *
R=np.random.default_rng(4417);rr=lambda a,b:float(R.uniform(a,b));TAU=2*np.pi;SEG=16;GAP=.5;ARMS=[1,2,4,6,8,10]
def rad(d):d=np.asarray(d,float);return np.where(d<.3,mix(.36,.40,d/.3),np.where(d<1.6,mix(.40,.45,ss(.3,1.6,d)),.45*cl(1-(d-1.6)/6.3)**.72+.012))
B=[['s%d'%i,-1,0,0,-i*GAP] for i in range(SEG)];rf=lambda d:float(rad(d))
for k in range(4):A=(k+.5)*TAU/4;B.append(['jaw%d'%k,0,math.cos(A)*.27,math.sin(A)*.27,.34])
for i in ARMS:
    for q in(1,-1):n=('L' if q>0 else 'R')+str(i);b=len(B);B+=[['arm'+n,i,q*rf(i*GAP)*.86,-.05,-i*GAP],['fore'+n,b,q*(rf(i*GAP)*.86+.42),.12,-i*GAP+.1]]
for q in(1,-1):n='L' if q>0 else 'R';b=len(B);B+=[['reach'+n,0,q*.085,-.02,-.95],['grasp'+n,b,q*.085,-.02,-.33]]
M=Beast('maw',.05,B,[],h=1.,grid=.0135);id_=M.id;J=lambda n:M.J[id_[n]];mo.M=M;mo.id_=id_;mo.B=B
def back(P,extra=0):
    q=np.clip(-P[:,2]/GAP,0,SEG-1);i=np.minimum(SEG-2,q.astype(int));t=ss(.1,.9,q-i);W=np.zeros((len(P),len(B)));k=np.arange(len(P));W[k,i]=1-t+1e-3;W[k,i+1]=t+1e-3;return W
# ---------- whoever it ate is still in there, pushing at the skin ----------
_f=uni([ell((0,0,-.03),(.098,.135,.085)),both(cap((.012,.045,.052),(.070,.045,.026),.013,.012)),both(ell((.056,-.012,.034),(.025,.021,.021))),cap((0,.045,.052),(0,-.006,.079),.009,.0125),ell((0,-.108,.036),(.032,.021,.023))],.022);FACES=[]
for d0,an,k in((.76,.95,1.15),(1.5,.75,1.05),(2.5,1.05,1.),(3.5,.8,.92),(4.45,1.1,.8)):
    for q in(1,-1):
        A=an if q>0 else np.pi-an+.12;d=d0+(0 if q>0 else -.16);r=rf(d);n=V(math.cos(A),math.sin(A)*.96,0);n/=np.linalg.norm(n);tl=rr(-.5,.5);u=V(0,0,1)*math.sin(tl)+np.cross(V(0,0,1),n)*q*math.cos(tl);u=u*(1 if u[1]>0 or abs(u[1])<.2 else -1);u/=np.linalg.norm(u);FACES.append((V(math.cos(A)*r*1.02,math.sin(A)*r*.95,-d),np.stack([np.cross(u,n),u,n]),k*1.5,rr(.8,1.3)))
def loc(f,x,y,z):c,m,k,g=f;p=[(m[i,0]*(x-c[0])+m[i,1]*(y-c[1])+m[i,2]*(z-c[2]))/k for i in range(3)];return p[0],p[1],p[2]-.018
def pits(x,y,z,g):return np.minimum(both(ell((.036,.019,.052),(.0215,.0165,.040)))(x,y,z),ell((0,-.062,.052),(.0205,.034*g,.055))(x,y,z))
_sp=uni([ell((0,0,0),(.1,.1,.1))],.1)
SH=[(J('arm'+n+str(i)),J('fore'+n+str(i))) for i in ARMS for n in'LR']
def wormF(x,y,z):
    d_=-z;A=np.arctan2(y,x);c,s=np.cos(A),np.sin(A);r0=np.where(d_<0,mix(.33,.36,cl(1+d_/.32)),rad(cl(d_,0,7.9)));fold=(.5+.5*np.sin(d_*19+1.5*noise(c*1.4,s*1.4,d_*2)+.5*np.sin(A*3)))
    r=r0*(1+.050*fold**2.2-.045*(1-fold)**7+.030*noise(c*2.2,s*2.2,d_*2.1)+.012*noise(c*7,s*7,d_*7));ri=ss(.3,.8,np.abs(c))*ss(.6,1.2,d_)*ss(4.8,3.2,d_);r=r+r0*.045*(.5+.5*np.sin(d_*25+np.abs(c)*2.5))**3*ri
    sy=np.where(y<0,.83,.96);rho=np.sqrt((x/1.04)**2+(y/sy)**2);e=(rho-r)*.86;e=np.maximum(e,np.maximum(z-.325,-z-7.74))
    q=(d_%.25)-.125;kn=np.sqrt((x/.55)**2+(y-r0*.93)**2+(q*.72)**2)-.055*cl(r0/.45,.2,1);e=smin(e,np.where((d_>.05)&(d_<7.2),kn,1.),.045) # the bones of its back
    for S_,E_ in SH:
        if np.any(np.abs(z-S_[2])<.3):e=smin(e,cap(S_*V(.9,1,1),S_*.72+E_*.28,.083,.062)(x,y,z),.07)
    for f in FACES:
        m=np.abs(z-f[0][2])<.32
        if m.any():
            m&=(x-f[0][0])**2+(y-f[0][1])**2<.14
            if not m.any():continue
            X=[np.broadcast_to(v,e.shape)[m] for v in(x,y,z)];a,b,c_=loc(f,*X);v=smin(e[m],_f(a,b,c_)*f[2],.055);v=cut(v,pits(a,b,c_,f[3])*f[2],.012);w=np.hypot(a,b*.8);v=v-.0035*(.5+.5*np.sin(np.arctan2(b,a)*17+5*noise(a*20,b*20,1)))**3*ss(.10,.13,w)*ss(.20,.15,w);e[m]=v
    ve=(1-np.abs(noise(x*7+3,y*7,z*5)+.3*noise(x*19,y*19,z*15)))**12;return e-.0035*ve-.0018*noise(x*38,y*38,z*30)
def skinC(P,wet=.68):
    x,y,z=P.T;b=ss(-.5,.6,fbm(x*5,y*5,z*3.4)*1.6);c=lerp(col((.50,.40,.355),len(P)),(.33,.225,.215),b);c=lerp(c,(.175,.15,.165),ss(-.15,.4,y)*.6);c=lerp(c,(.13,.035,.075),VN(P,7)*.85);c=lerp(c,(.27,.065,.055),.5*ss(.2,.6,noise(x*13+5,y*13,z*10)));return c*(.88+.18*noise(x*70,y*70,z*70))[:,None],np.full(len(P),wet)
def wormC(P,N):
    c,A=skinC(P);l=ss(.18,.32,P[:,2]);c=lerp(c,(.17,.022,.022),l*.85);A=mix(A,.4,l)
    for f in FACES:
        a,b,g=loc(f,*P.T);near_=(a*a+b*b+g*g)<.05
        if near_.any():
            p=pits(a,b,g,f[3]);k=np.where(near_,ss(.006,-.012,p),0);w=np.where(near_,ss(.030,.004,p),0);c=lerp(c,(.17,.03,.03),w*.65);c=lerp(c,(.012,.004,.005),k);A=mix(A,.4,np.maximum(w*.6,k));s=np.where(near_,ss(.085,.05,np.hypot(a,b*.8)),0);c=lerp(c,(.55,.45,.39),s*.35*(1-k)*(1-w))
    return c,A
def sheet(nu,nv,f,colr,W,flip=False):
    u,v=[g.ravel() for g in np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='xy')];P=f(u,v);e=.002;N=nrm(np.cross(f(u+e,v)-f(u-e,v),f(u,np.minimum(1,v+e))-f(u,np.maximum(0,v-e))))*(-1 if flip else 1);c,A=colr(P,u,v);F=[(b,b+1,b+nu+2,b+nu+1)[::-1 if flip else 1] for i in range(nv) for j in range(nu) for b in(i*(nu+1)+j,)];M.put(P,N,c,A,F,W(P) if callable(W) else W)
q_=lambda k,m=5:max(m,round(k*(.6 if LITE else 1)));meatC=lambda P,k=1.:lerp(np.array([.25,.028,.030])*((.7+.45*noise(*(P*24).T))*k)[:,None],(.40,.12,.09),(1-np.abs(noise(*(P*17+3).T)))**11*.55*(k if np.ndim(k)==0 else 1))
def fang(p,d,L,r,b):
    d=d/np.linalg.norm(d);bend=V(rr(-.1,.1),rr(-.1,.1),-.38)*L*.5;K=spline([p-d*L*.1,p+d*L*.35,p+d*L*.72+bend*.4,p+d*L+bend],4 if LITE else 8);t=np.linspace(0,1,len(K));M.tube(K,r*np.maximum(0,1-t**1.7)**.75+.0004,lambda P:lerp(np.array([.44,.35,.21])*(.8+.3*noise(*(P*90).T))[:,None],(.13,.022,.018),ss(L*.35,0,np.linalg.norm(P-p,axis=1))),.05,sides=7,bone=b)
def hand(W,d,side,q,b,wetk=0.):
    d=d/np.linalg.norm(d);up=np.cross(d,side)*(1);up/=np.linalg.norm(up);up=up*(1 if up[1]>0 else -1);L=[cap(W-d*.05,W+d*.02,.026,.027),*[cap(W+d*.015+side*(k-1.5)*.010,W+d*.105+side*(k-1.5)*.0245,.017,.0165) for k in range(4)]];cl_=[]
    for k in range(5):
        th=k==4;o=W+d*(.03 if th else .108)+side*(-q*.034 if th else (k-1.5)*.0245);l=.105 if th else(.155,.185,.175,.135)[k];e=nrm((-side*q*.62+d*.6-up*.25 if th else d+side*(k-1.5)*.15)[None])[0];K=np.array([o,o+e*l*.42+up*.026,o+e*l*.76+up*.010,o+e*l-up*.030]);L.append(path(K,lambda u:.0125-.0028*u,.003));L+=[ell(j,(.0142,.0142,.0142)) for j in K[1:3]];cl_.append(path(spline([K[3]*.9+K[2]*.1,K[3]+e*l*.10-up*.016,K[3]+e*l*.20-up*.045],6),lambda u:.0086*(1-u**1.4)+.0008,.002))
        if not th:L.append(cap(W+side*(k-1.5)*.007+up*.022,K[0]+up*.009,.0045,.0055))
    u,cw=uni(L,.011),near(cl_);f=lambda x,y,z:np.minimum(u(x,y,z)-.0010*noise(x*75,y*75,z*75)+.0012*(1-np.abs(noise(x*60,y*60,z*60)))**5,cw(x,y,z))
    def hc(P,N):k=ss(.002,-.002,cw(*P.T)-u(*P.T));c,_=skinC(P*2.2);dk=ss(0,.17,(P-W)@d)*.75+.12;c=lerp(c,(.085,.055,.060),dk);c=lerp(c,(.21,.04,.04),wetk);return lerp(c,(.030,.022,.017),k),.75-.6*k
    c=W+d*.12;surf(f,c-.24,c+.24,.0052 if not LITE else .0062,hc,2700 if not LITE else 2200,b)
def main():
    surf(wormF,(-.62,-.62,-7.8),(.62,.72,.345),M.grid,wormC,52000 if not LITE else 40000,back,lambda P:np.clip(.25+ss(-1,-.2,P[:,1])*0+sum(np.exp(-((P-f[0])**2).sum(1)/.02) for f in FACES),0,1))
    q=M.out[-1];K=(q[0][:,2]>.27)&(np.hypot(q[0][:,0],q[0][:,1])<.335);F=q[5];o=q[3] if np.isscalar(q[3]) else 0;Fo=F-F.min();M.out[-1]=(*q[:5],F[~K[Fo].all(1)]);log('worm, throat open',int(K.sum())) # it has no face, only a hole
    ci=lambda a,r,z,k=.94:np.stack([np.cos(a)*r,np.sin(a)*r*k,z],-1)
    sheet(q_(44),q_(34),lambda u,v:ci(-u*TAU,mix(.325,.10,cl(v)**.8)*(1+.13*(.5+.5*np.sin(v*34))**2+.05*noise(np.cos(u*TAU)*3,np.sin(u*TAU)*3,v*6)),mix(.325,-.75,v)),lambda P,u,v:(meatC(P,mix(1.,.10,v)),np.full(len(P),.3)),back,True)
    sheet(q_(30),4,lambda u,v:ci(-u*TAU,.115*(1-v)+.0005,-.74-.10*v),lambda P,u,v:(np.tile(V(.010,.002,.003),(len(P),1)),np.full(len(P),.4)),back,True) # and the dark at the end of it
    for k in range(5):
        n=q_(23-k*2)
        for i in range(n):
            A=(i+rr(.2,.8))/n*TAU;r=mix(.315,.18,k/5)
            if R.random()>.1:fang(V(math.cos(A)*r,math.sin(A)*r*.94,.25-k*.13),V(-math.cos(A),-math.sin(A),-.5),rr(.05,.115),rr(.006,.0095),'s0')
    for k in range(4): # four jaws, folded shut into a blunt bud
        mid=(k+.5)*TAU/4;b='jaw%d'%k
        def sh(u,v,inn):
            s=u*2-1;h=TAU/8*(.985-.25*v**3);a=mid+s*h;R0=.36*np.maximum(.002,1-cl(v)**2.3)**.62;th=inn*(.060*(1-.55*v))*(1-np.abs(s)**6*.9);out=1-inn
            r=np.maximum(.004,R0*(1+.05*noise(np.cos(a)*4,np.sin(a)*4,v*5+k*7)+out*(.045*(.5+.5*np.sin(v*30+s*3+noise(s*3,v*4,k)))**2.5-.03*(1-np.abs(noise(s*5,v*9,k*3.)))**7+.02*(1-np.abs(noise(s*4+k,v*5,2.)))**12))+out*.040*np.exp(-s*s*22)*np.sin(np.minimum(1,v*1.4)*3.14)*(1+.35*np.cos(v*52))-th);return np.stack([np.cos(a)*r,np.sin(a)*r*.96,.31+v*.92],-1)
        def oc(P,u,v):c,A=skinC(P);m=np.maximum(ss(.36,.5,np.abs(u-.5))*.88,ss(.8,1,v)*.7);return lerp(c,(.20,.024,.024),m),mix(A,.35,m)
        sheet(q_(38),q_(60),lambda u,v:sh(1-u,v,0.),oc,b,True);sheet(q_(26),q_(44),lambda u,v:sh(1-u,v,1.),lambda P,u,v:(meatC(P,.85+.18*np.sin(v*44+3*noise(u*5,v*5,k))),np.full(len(P),.3)),b)
        g=lambda u,v,i:sh(np.array([u]),np.array([v]),i)[0]
        for e in(.03,.97):
            n=q_(20,12)
            for i in range(n):
                v=mix(.05,.96,(i+rr(.1,.9))/n);p=g(e,v,.5)
                if R.random()>.08:fang(p,V(-p[0],-p[1],0)/np.hypot(p[0],p[1])+V(-math.sin(mid),math.cos(mid),0)*(.55 if e<.5 else -.55)+V(0,0,-.15),rr(.07,.16)*(1-.35*v),rr(.008,.0125),b)
        for r in range(6):
            for e in(.27,.42,.58,.73):
                if R.random()>.15:p=g(e+rr(-.04,.04),.1+r*.14+rr(-.02,.02),1.02);fang(p,V(-p[0],-p[1],-.12),rr(.03,.08),rr(.006,.0095),b)
        for i in range(5):p=g(rr(.02,.98),rr(.1,.8),.4);M.tube([p,p*V(.72,.72,1)+V(0,-.05,rr(-.04,.04)),p*V(.62,.62,1)+V(0,-.15,rr(-.04,.04))],np.array([.0035,.0014,.0022]),(.50,.38,.35),.1,sides=5,bone=b)
    log('jaws')
    for q in(1,-1): # red gills and feelers
        for i in range(3):
            A=.75-i*.55;o=V(q*math.cos(A)*.37,math.sin(A)*.35,-.12-i*.1);L=.66-.1*i;d=nrm(V(q*math.cos(A)*.75,math.sin(A)*.6+.25,-.75)[None])[0];st=spline([o,o+d*L*.5+V(0,.05,0),o+d*L+V(0,-.05,0)],24);M.tube(st,.025*(1-.8*np.linspace(0,1,24))+.002,lambda P:meatC(P),.3,sides=10,bone='s0')
            for w in range(q_(64,20)):
                t=rr(.02,.99);p=st[int(t*23)];g=nrm(V(rr(-.7,.7),rr(-1,.4),rr(-.7,.7))[None])[0];l=rr(.07,.17)*(1-.5*t);K=[p,p+g*l*.55,p+g*l+V(0,-l*.45,0)];M.tube(K,np.array([.0065,.0042,.0008]),(.40,.028,.042),.3,h=np.array([.002,.0016,.0006]),sides=4,bone='s0')
        for y,l in((.1,.95),(-.2,.7)):K=spline([V(q*.33,y,.24),V(q*.55,y+.1,.6),V(q*(.6+.1*l),y-.1,.6+l*.6),V(q*.66,y-.28,.5+l)],q_(34));t=np.linspace(0,1,len(K));M.tube(K,(.0145*(1-.9*t)+.0015)*(1+.10*np.sin(t*120)),lambda P:skinC(P)[0]*.85,.6,sides=8,bone='s0')
    for i in ARMS: # arms: they belonged to people. Elbow up, hands flat, pulling itself along
        for q in(1,-1):
            n=('L' if q>0 else 'R')+str(i);S_,E_=J('arm'+n),J('fore'+n);H=E_+V(q*.16,-.56,.3);D1=E_-S_;D2=H-E_;at=lambda a,b,t,o:a+(b-a)*t+V(q*o[0],o[1],o[2]);L=[cap(S_-D1*.18,E_,.058,.033),ell(at(S_,E_,.30,(0,.026,.0)),(.105,.042,.045)),ell(at(S_,E_,.55,(0,-.026,.008)),(.115,.036,.038)),ell(at(S_,E_,.5,(0,.0,-.030)),(.11,.033,.030)),ell(E_+V(q*.006,.022,-.012),(.030,.026,.030)),ell(E_+V(0,-.004,.026),(.026,.028,.022)),cap(E_,H,.035,.0215),cap(at(E_,H,.06,(.010,0,.014)),at(E_,H,.45,(.008,0,.016)),.032,.019),cap(at(E_,H,.06,(-.008,0,-.012)),at(E_,H,.5,(-.006,0,-.012)),.033,.018),*[cap(at(E_,H,.40,(o,0,.014)),at(E_,H,.98,(o*.6,0,.016)),.0075,.0055) for o in(-.012,.002,.015)],ell(H+V(q*.014,.012,-.012),(.017,.018,.017))];u=uni(L,.030);f=lambda x,y,z:u(x,y,z)-.0022*noise(x*24,y*24,z*24)-.0026*(1-np.abs(noise(x*16+3,y*9,z*16)))**10+.0018*(1-np.abs(noise(x*30,y*55,z*30)))**6
            def ac(P,N):c,A=skinC(P*2.2,.75);t=cl((P-E_)@D2/(D2@D2));return lerp(c,(.10,.066,.070),ss(.35,1,t)*.75),A
            def aw(P):t=ss(-.045,.045,(P-E_)@nrm((D2/np.linalg.norm(D2)+D1/np.linalg.norm(D1))[None])[0]);W=np.zeros((len(P),len(B)));W[:,id_['arm'+n]]=1-t+1e-3;W[:,id_['fore'+n]]=t+1e-3;return W
            lo=np.minimum(np.minimum(S_-D1*.2,E_),H)-.09;hi=np.maximum(np.maximum(S_-D1*.2,E_),H)+.09;surf(f,lo,hi,.0078,ac,3000,aw);hand(H,V(q*.12,-.42,.9),V(1,0,-q*.1),q,'fore'+n)
    log('arms')
    for q in(1,-1): # two more, inside its throat
        n='L' if q>0 else 'R';S_=J('reach'+n)+V(0,0,-.1);H=J('grasp'+n);K=spline([S_,S_*.55+H*.45+V(q*.03,.02,0),H],9);L=[path(K,lambda t:.039-.012*t,.01),ell(K[2]+V(0,.012,0),(.036,.030,.12)),ell(K[4],(.034,.036,.045)),ell(K[5]+V(q*.006,0,.02),(.030,.030,.10))];u=uni(L,.02);surf(lambda x,y,z:u(x,y,z)-.0026*noise(x*24,y*24,z*14)-.002*(1-np.abs(noise(x*26,y*26,z*7)))**6,S_+V(-.12,-.1,-.06),H+V(.12,.12,.05),.0078,lambda P,N:(lerp(meatC(P),skinC(P*2.2)[0],np.full(len(P),.42)),np.full(len(P),.45)),2800,'reach'+n);hand(H,V(q*.05,.05,1),V(1,0,0),q,'grasp'+n,.55)
    for up in(1,-1): # a fin down the tail, thin enough to be torn
        def fin(u,v,o=0):d=mix(4.2,7.7,v);h=.21*np.sin(cl(v)*np.pi)*(.62+.38*np.abs(np.sin(v*40+noise(v*20,1.,2.)*3)))*(1-.35*(noise(v*60,3.,1.)>.45));return np.stack([.004*np.sin(u*9+v*60)*u+up*.003,up*(rad(d)*.8+u*h),-d],-1)
        for s_ in(False,True):sheet(q_(4,3),q_(130),fin,lambda P,u,v:(lerp(lerp(col((.33,.11,.11),len(P)),(.46,.22,.19),u),(.16,.02,.03),(.5+.5*np.sin(v*210))**6*.7),np.full(len(P),.4)),back,s_)
    log('all',sum(len(q[5]) for q in M.out),'tris')
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);main();save(os.path.join(OUT,'maw_lite.glb' if LITE else 'maw.glb'),M,['flesh','skin'])
