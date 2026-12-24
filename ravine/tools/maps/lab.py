"""The lab, where you spawn after the tutorial, modelled in Blender: python lab.py [out.glb], then ../remaster/remaster.py finishes it (npm run lab does both).
Light groups: 0 steady ceiling lights, 1 the broken one, 2 the ring, 3 red alarm lamps, 4 (green) specimen tanks"""
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','remaster'))
from shapes import *
W,E,D,H=8,18,6,4.4;PI=math.pi
X=lambda m,x,y,z,a,b,c,t=1.,r=I3:box(m,(x,y,z),(a,b,c),r,t)
def room(x0,x1,z0,z1,ribs,vents=()):
    """walls of bolted plates on a dark frame, a skirting, a cable tray, and a floor and ceiling"""
    cx,cz,lx,lz=(x0+x1)/2,(z0+z1)/2,x1-x0,z1-z0
    sheet('tile',(x0,0,z1),(lx,0,0),(0,0,-lz),2,.3);sheet('concrete',(x0,H,z0),(lx,0,0),(0,0,lz),2.6,.4,lambda p:.7)
    X('steel',x0-.3,H/2,cz,.56,H+1,lz+1);X('steel',x1+.3,H/2,cz,.56,H+1,lz+1)
    for z in(z0-.3,z1+.3):X('steel',cx,H/2,z,lx+1,H+1,.56)
    X('steel',cx,-.3,cz,lx+1,.56,lz+1);X('steel',cx,H+.3,cz,lx+1,.56,lz+1)
    for w,(o,u,L) in enumerate(((V(x0,0,z0),V(1,0,0),lx),(V(x1,0,z1),V(-1,0,0),lx),(V(x0,0,z1),V(0,0,-1),lz),(V(x1,0,z0),V(0,0,1),lz))):
        n=np.cross(u,V(0,1,0));at=lambda a,y,d:o+u*a+V(0,y,0)+n*d;sheet('metal',o,u*L,V(0,H,0),2,1.1)
        k=max(1,round(L/1.1));pw=L/k
        for i in range(k):
            for j in range(2):
                y0=.2 if j==0 else 2.2;y1=2.2-.012 if j==0 else H-.02;d=.035+R.choice((0,0,0,.004));g=rr(.9,1.06);plate('panel',at(i*pw+.007,y0+.006,0),u*(pw-.014),V(0,y1-y0-.012,0),d,.008,2.2,.275,(i*.5,y0/2.2),lambda p,g=g:g*(.74 if p[1]<.45 else 1))
                for a in(.09,pw-.09):
                    for y in(y0+.09,(y0+y1)/2,y1-.09):bolt('softsteel',at(i*pw+a,y,d),n,.013,rr(.7,1.3))
        k=round(L/2);sw=L/k
        for i in range(k):sweep('steel',[at(i*sw+.004,0,0),at((i+1)*sw-.004,0,0)],[(0,0),(.06,0),(.06,.15),(.045,.185),(0,.185)],rr(.85,1.05))
        # a tray with cables runs round the top
        ty=3.62;q=round(L/.9)
        for s in(0,.17):sweep('softsteel',[at(0,ty+s*0,.05+s),at(L,ty,.05+s)],[(-.008,-.03),(.008,-.03),(.008,.03),(-.008,.03)],.9)
        for i in range(q):a=(i+.5)*L/q;box('softmetal',at(a,ty-.025,.135),np.abs(u)*.03+np.abs(n)*.17+V(0,.012,0));box('softmetal',at(a,ty-.09,.05),np.abs(u)*.03+np.abs(n)*.03+V(0,.13,0))
        for c in range(4):
            pts=[at(L*i/30,ty-.004+.012*(c%2)+rr(0,.012),.085+c*.034+rr(-.006,.006)) for i in range(31)];tube('softrope' if c%3 else 'softmetal',pts,(.014,.010,.017,.009)[c],6,None,(.35,.9,.25,.6)[c])
    for x in ribs:
        ibeam('steel',(x,H-.16,z0),(x,H-.16,z1),.22,.28,.024)
        for z,s in((z0,1),(z1,-1)):
            # a knee where each beam meets the wall
            P=[(x-.012,H-.3,z),(x-.012,H-.3,z+s*.5),(x-.012,H-.9,z+s*.04),(x-.012,H-.9,z)];P+=[(a+.024,b,c) for a,b,c in P];F=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];add('steel',P,F if s>0 else [f[::-1] for f in F]);X('steel',x,H-.62,z+s*.045,.24,.66,.03)
            for y in(H-.88,H-.62,H-.4):
                for a in(-.09,.09):bolt('softsteel',(x+a,y,z+s*.06),(0,0,s),.014,1.2)
        for z in np.arange(z0+.8,z1,1.1):
            for a in(-.075,.075):bolt('softsteel',(x+a,H-.3,z),(0,-1,0),.013,1.1)
def vent(p,u,n,w=.8,h=.42):
    p,u,n=V(*p),V(*u),V(*n);b=np.stack([u,V(0,1,0),n],1);B=lambda m,x,y,z,s,rx=0,t=1:box(m,p+b@V(x,y,z),s,b@rot(0,rx),t);B('metal',0,0,.04,(w-.04,h-.04,.02),0,.35)
    for s in(-1,1):B('steel',s*(w/2-.02),0,.06,(.04,h,.05));B('steel',0,s*(h/2-.02),.06,(w,.04,.05))
    for i in range(int(h/.055)-1):B('softsteel',0,-h/2+.06+i*.055,.065,(w-.08,.045,.006),.7,.8)
    for a in(-1,1):
        for c in(-1,1):bolt('softsteel',p+b@V(a*(w/2-.02),c*(h/2-.02),.085),n,.01,1.3)
def light(x,z,g,i,tilt=0):
    r=rot(0,0,tilt);y=H-.4-abs(tilt)*.9;o=V(x,y,z);at=lambda a,b,c:o+r@V(a,b,c)
    sweep('steel',[at(-.86,.05,0),at(.86,.05,0)],[(.19,-.055),(.2,-.045),(.09,.045),(-.09,.045),(-.2,-.045),(-.19,-.055),(-.085,.02),(.085,.02)][::-1],1,cap=False)
    for s in(-1,1):box('steel',at(s*.865,.03,0),(.02,.1,.3),r)
    for s in(-.075,.075):
        cyl('glow%d'%g,at(-.78,.0,s),at(.78,.0,s),.019,8)
        for a in(-.8,.8):cyl('softmetal',at(a-.03,0,s),at(a+.03,0,s),.024,8)
    for k in range(9):tube('softmetal',[at(-.72+k*.18,.0+.0,-.17),at(-.72+k*.18,-.055,-.1),at(-.72+k*.18,-.055,.1),at(-.72+k*.18,.0,.17)],.0035,4,None,1.4)
    for s in(-.1,.1):tube('softmetal',[at(-.76,-.055,s),at(.76,-.055,s)],.0035,4,None,1.4)
    for s in(-.7,.7):cyl('metal',(x+s,y+.08,z),(x+s,H,z),.008,6)
    for s in(-.55,0,.55):lamp((x+s,y-.12,z),g,i/3)
room(-W,E,-D,D,(-5.4,0,5.4,11,15.4))
# the way through to the hall
for s in(-1,1):
    ibeam('steel',(W,0,s*4.75),(W,H,s*4.75),.42,.46,.035);X('steel',W,H/2,s*4.75,.2,H,.36,.7);X('steel',W,H/2,s*5.62,.2,H,.76)
    X('steel',W,.03,s*4.75,.7,.06,.66)
    for a in(-.28,.28):
        for b in(-.26,.26):bolt('softsteel',(W+a,.06,s*4.75+b),(0,1,0),.022,1.2)
    for k in(.55,1.05):X('hazard',W,k,s*4.75,.5,.16,.5)
    for q in(-1,1):X('glow2',W+q*.246,2.2,s*4.75,.012,2.2,.045);X('softsteel',W+q*.24,2.2,s*4.75,.012,2.3,.09);lamp((W+q*.6,2.2,s*4.4),2,.3)
X('steel',W,H-.42,0,.42,.84,9.2)
for q in(-1,1):
    X('hazard',W+q*.215,H-.82,0,.03,.08,9)
    for i in range(12):bolt('softsteel',(W+q*.21,H-.1,-4.2+i*.76),(q,0,0),.018,1.2)
for s in(-1,1):
    for i in range(14):X('softhazard',5.6+i*.5,.003,s*1.15,.36,.008,.07)
# drains in the floor
for x,z in((2.2,1.4),(-4.6,2.6),(11,.6)):
    for s in(-1,1):X('softsteel',x+s*.27,.004,z,.04,.012,.58);X('softsteel',x,.004,z+s*.27,.58,.012,.04)
    X('softmetal',x,.002,z,.5,.004,.5,.25)
    for i in range(9):X('softsteel',x-.21+i*.0525,.005,z,.022,.012,.5,.9)
# pipes: flanges, hangers, a valve wheel. You can grab them
def pipe(z,y,r,valves=()):
    cyl('steel',(-W,y,z),(W,y,z),r,14)
    for x in np.arange(-7,8,2.):
        for q in(-.02,.02):lathe('steel',((r*1.55,-.014),(r*1.55,.014)),(x+q,y,z),basis((1,0,0)),14,1.05)
        for k in range(6):a=k/6*2*PI;cyl('softsteel',(x-.045,y+math.cos(a)*r*1.32,z+math.sin(a)*r*1.32),(x+.045,y+math.cos(a)*r*1.32,z+math.sin(a)*r*1.32),.008,6,1.2)
    for x in(-6,-2,2,6):cyl('metal',(x,y,z),(x,H,z),.012,6);lathe('metal',((r*1.12,-.02),(r*1.12,.02)),(x,y,z),basis((1,0,0)),14)
    for x in valves:
        lathe('steel',((r*1.5,-.12),(r*1.9,-.06),(r*1.9,.06),(r*1.5,.12)),(x,y,z),basis((1,0,0)),14);cyl('metal',(x,y,z),(x,y-.3,z),.018,8);tube('hazard',[(x+math.cos(a)*.13,y-.3,z+math.sin(a)*.13) for a in np.arange(20)/20*2*PI],.013,6,closed=True)
        for a in(0,PI/2):beam('hazard',(x-math.cos(a)*.13,y-.3,z-math.sin(a)*.13),(x+math.cos(a)*.13,y-.3,z+math.sin(a)*.13),.014)
pipe(-2.1,3.75,.09,(-3.4,));pipe(-1.75,3.78,.06);pipe(2.6,3.7,.11,(4.2,))
# a square air duct, with seams and a grille
for i in range(9):x=9.0+i*1.02;X('steel',x,3.72,.9,1.0,.42,.62,rr(.95,1.2));X('steel',x+.51,3.72,.9,.035,.47,.67,1.1)
for x in(10.5,14.5):vent((x,3.7,1.22),(1,0,0),(0,0,1),.6,.3)
for x in(9.6,12.7,15.8):
    for s in(-1,1):cyl('metal',(x,3.5,.9+s*.33),(x,H,.9+s*.33),.01,6)
    X('metal',x,3.49,.9,.04,.03,.74)
for i in range(5):a=V(-5.4+rr(-.1,.1),H-.33,-4+i*1.9);b=V(0,H-.33,-4.6+i*1.7);s=rr(.1,.3);tube('rope',[a+(b-a)*t-V(0,s*4*t*(1-t),0) for t in np.linspace(0,1,15)],.014,6)
for a,b,s in(((9.2,H-.33,-4.4),(17.6,H-.33,-3.6),.25),((9.4,H-.33,4.2),(17.6,H-.33,4.9),.3)):a,b=V(*a),V(*b);tube('rope',[a+(b-a)*t-V(0,s*4*t*(1-t),0) for t in np.linspace(0,1,17)],.014,6)
tube('rope',[(3.2,H-.02,1.2),(3.3,3.6,1.17),(3.42,3,1.13),(3.5,2.5,1.1)],.012,6,10)
for a in((-2.7,.4,0,2.6),(2.7,-.6,1,2.6,.1),(-5.9,-4.3,0,1.3),(5.6,3.7,0,2.2),(-3.6,4.1,0,1.4),(12,-2.6,0,2.4),(12,2.8,0,2.2),(16.4,-.6,0,2.0,-.08)):light(*a)
for p,g,i in(((-2.7,1.6,.4),0,.5),((3.5,1.7,1.5),0,.45),((0,2.2,3.5),0,.4),((12.5,1.7,0),0,.6),((16,2,4),0,.35)):lamp(p,g,i)
vent((-3.9,3.0,-D),(1,0,0),(0,0,1));vent((5.6,3.0,-D),(1,0,0),(0,0,1));vent((-W,.9,-4.6),(0,0,-1),(1,0,0),.7,.5);vent((3,3.0,D),(-1,0,0),(0,0,-1))
# ---------- the ring ----------
RG=V(0,1.62,-4.1);RR=1.42;cz=-4.1;lathe('steel',((1.98,0),(1.98,.05),(1.93,.075),(1.93,.115),(1.9,.13)),(0,0,cz),I3,56);tube('hazard',[(math.sin(a)*1.955,.045,cz+math.cos(a)*1.955) for a in np.arange(56)/56*2*PI],.028,6,closed=True)
for i in range(24):
    a=i/24*2*PI;box('softsteel',(math.sin(a)*1.6,.134,cz+math.cos(a)*1.6),(.03,.012,.42),rot(a),1.3)
    if i%2:bolt('softsteel',(math.sin(a)*1.85,.13,cz+math.cos(a)*1.85),(0,1,0),.022,1.2)
arc=lambda r,dz=0,k=72,a0=0,a1=2*PI:[(math.sin(a)*r,RG[1]-math.cos(a)*r,RG[2]+dz) for a in np.linspace(a0,a1,k,endpoint=abs(a1-a0-2*PI)>1e-6)]
def hoop(m,prof,k=72,a0=0,a1=2*PI,t=1.):
    """prof: (distance out from the ring, along z), pulled round the ring"""
    full=abs(a1-a0-2*PI)<1e-6;A=np.linspace(a0,a1,k,endpoint=not full);n=len(prof);P=[(math.sin(a)*(RR+q),RG[1]-math.cos(a)*(RR+q),RG[2]+z) for a in A for q,z in prof];F=[(i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j) for i in range(k if full else k-1) for j in range(n)]
    if not full:F+=[tuple(range(n))[::-1],tuple((k-1)*n+j for j in range(n))]
    add(m,P,F,None,t)
hoop('metal',[(.05,-.11),(.05,.11),(.12,.17),(.25,.17),(.30,.12),(.30,-.12),(.25,-.17),(.12,-.17)][::-1],96)
hoop('steel',[(.0,-.06),(.0,.06),(.06,.08),(.06,-.08)][::-1],96,t=1.2)
for z in(-.125,.125):tube('glow2',arc(RR+.045,z,96),.017,6,closed=True)
for i in range(16): # copper-like coils between the housings
    a=(i+.5)/16*2*PI
    if abs(math.cos(a))>.98 and math.cos(a)>0:continue
    for q in range(5):
        b=a+(q-2)*.032;c=V(math.sin(b)*(RR+.175),RG[1]-math.cos(b)*(RR+.175),RG[2]);t=V(math.cos(b),math.sin(b),0);o=V(math.sin(b),-math.cos(b),0);tube('softhazard' if q==2 else 'softrope',[c+o*math.cos(h)*.145+V(0,0,1)*math.sin(h)*.19 for h in np.arange(12)/12*2*PI],.011,5,None,.55,True)
for i in range(1,8):
    a=i/8*2*PI;w=.115;hoop('steel',[(.03,-.2),(.03,.2),(.34,.22),(.42,.14),(.42,-.14),(.34,-.22)][::-1],6,a-w,a+w,1.1);hoop('hazard',[(.415,-.09),(.415,.09),(.44,.08),(.44,-.08)][::-1],5,a-w*.8,a+w*.8)
    for s in(-1,1):
        for q in(-.8,.8):b=a+q*w;bolt('softsteel',(math.sin(b)*(RR+.2),RG[1]-math.cos(b)*(RR+.2),RG[2]+s*.212),(0,0,s),.018,1.4)
        X('glow2',math.sin(a)*(RR+.24),RG[1]-math.cos(a)*(RR+.24),RG[2]+s*.216,.05,.05,.006,1,rot(0,0,a))
for s in(-1,1):
    a,b=V(s*2.12,.02,-4.62),V(s*1.5,2.35,-4.22);sweep('steel',[a,b],[(-.09,-.07),(.09,-.07),(.09,.07),(-.09,.07)],1);X('steel',s*2.12,.02,-4.62,.42,.04,.4)
    for p in(-.15,.15):
        for q in(-.14,.14):bolt('softsteel',(s*2.12+p,.04,-4.62+q),(0,1,0),.02,1.2)
    cyl('steel',(s*2.45,.12,-4.2),(s*2.05,.95,-4.15),.055,12);cyl('softsteel',(s*2.05,.95,-4.15),(s*1.78,1.52,-4.12),.03,12,1.6);X('steel',s*2.47,.06,-4.2,.24,.12,.22)
    X('steel',s*2.35,.5,-5.2,.6,1,.6);X('steel',s*2.35,1.02,-5.2,.66,.05,.66,1.1);X('steel',s*2.35,.03,-5.2,.66,.06,.66,.8);X('softsteel',s*2.35,.5,-4.893,.5,.84,.02,1.15);X('softmetal',s*2.35,.66,-4.882,.42,.28,.012,.5);X('glow2',s*2.35,.72,-4.872,.36,.05,.012);X('glow2',s*2.35,.6,-4.872,.22,.05,.012);X('softmetal',s*2.35+.19,.42,-4.87,.02,.14,.03,1.4)
    for i in range(5):X('softmetal',s*2.35,.14+i*.045,-4.88,.36,.014,.01,.5)
    for k in range(3):tube('rope' if k==1 else 'softmetal',[(s*(2.27+k*.08),1.04,-5.1-k*.06),(s*(2.2+k*.05),1.7,-5.25),(s*(1.78+k*.05),2.3,-4.75),(s*(1.36+k*.05),2.72,-4.25)],.034-.007*k,8,16,.4+.2*k)
    tube('rope',[(s*2.5,.06,-4.9),(s*3.1,.05,-4.2),(s*3.6,.05,-4.9),(s*3.7,.06,-5.9)],.042,8,20,.5);tube('softrope',[(s*2.55,.04,-4.95),(s*3.25,.03,-4.35),(s*3.5,.03,-5.1),(s*3.55,.04,-5.9)],.025,7,18,.3)
for i in range(10):a=i/10*2*PI;lamp((math.sin(a)*RR*.8,max(.4,RG[1]-math.cos(a)*RR*.8),RG[2]+(.35 if i%2 else -.35)),2,.34)
sign('labsigns',(0,H-.62,-D+.28),(0,0,1),3,1.0);X('steel',0,H-.62,-D+.25,1.08,1.08,.04)
# ---------- specimen tanks ----------
TANKS=[]
for z,full in((-2.3,1),(0,0),(2.3,1)):
    x=-6.75;o=V(x,0,z);lathe('steel',((.8,0),(.8,.07),(.74,.1),(.74,.3),(.7,.36),(.63,.38),(.63,.42)),o,I3,36);lathe('metal',((.60,.42),(.6,.47),(.565,.47)),o,I3,36,cap=False);lathe('steel',((.63,2.55),(.63,2.6),(.72,2.64),(.72,2.86),(.62,2.93),(.34,3.0),(.2,3.08)),o,I3,36);lathe('metal',((.565,2.5),(.6,2.5),(.6,2.55)),o,I3,36,cap=False)
    for i in range(12):
        a=i/12*2*PI;d=V(math.sin(a),0,math.cos(a));bolt('softsteel',o+d*.77+V(0,.085,0),(0,1,0),.02,1.3);bolt('softsteel',o+d*.72+V(0,2.75,0),d,.016,1.3)
        if i%3==0:cyl('metal',o+d*.6+V(0,.4,0),o+d*.6+V(0,2.6,0),.014,8)
    tube('steel',[(x,3.05,z),(x,3.45,z),(x-.25,3.85,z),(x-1.25,4,z)],.12,14,18)
    for p,dr in(((x,3.2,z),(0,1,0)),((x-.95,3.98,z),(1,.1,0))):lathe('steel',((.17,-.03),(.17,.03)),p,basis(dr),16,1.1)
    for k,s in enumerate((-1,1)):tube('rope',[(x+.05,2.9,z+s*.4),(x-.3,3.3,z+s*.62),(x-.9,3.3,z+s*.7),(x-1.22,2.9,z+s*.72),(x-1.22,.3,z+s*.75)],.028,7,22,.4+.3*k)
    # a small control post
    b=V(x+.82,0,z+.62);r=rot(.9);X('steel',*(b+V(0,.4,0)),.12,.8,.1);box('steel',b+V(0,.86,0),(.3,.2,.16),r@rot(0,-.5),1.1);box('glow2' if full else 'softmetal',b+r@rot(0,-.5)@V(-.05,.02,.083)+V(0,.86,0),(.14,.09,.006),r@rot(0,-.5))
    for k in range(3):q=b+V(0,.86,0)+r@rot(0,-.5)@V(.07+.03*(k%2),-.05+.04*k,.08);cyl('softhazard',q,q+r@rot(0,-.5)@V(0,0,.014),.011,8)
    TANKS.append([x,.42,z,2.13,full])
    if full:
        lathe('glass',((.56,.42),(.56,1.5),(.56,2.55)),o,I3,36,cap=False)
        for y in(.75,1.5,2.2):
            for a,c in((.75,0),(0,.75),(0,-.75)):lamp((x+a,y,z+c),4,.17)
    else:
        rim=lambda a:.1+1.35*max(0,math.cos(a-2.95))**2;P=lambda a,y:V(x+math.cos(a)*.56,.42+y,z+math.sin(a)*.56);tri=lambda *p:add('glass',p,[(0,1,2)])
        for i in range(30):
            a,b=i/30*2*PI,(i+1)/30*2*PI;h,h2=rim(a)*rr(.55,1),rim(b)*rr(.55,1);tri(P(a,0),P(b,0),P(b,h2*.55));tri(P(a,0),P(b,h2*.55),P(a,h*.55));tri(P(a,h*.55),P(b,h2*.55),P((a+b)/2+rr(-.07,.07),max(h,h2)*rr(1,1.55)))
        for i in range(90):
            q=.8+1.7*R.random()**1.4;a=rr(-1.25,1.25);c=V(x+math.cos(a)*q,.012,z+math.sin(a)*q);k=rr(.02,.13);t=R.random()*6.28;tri(*[c+V(math.cos(t+j*2.1+rr(-.5,.5))*k*rr(.4,1.2),rr(0,.02),math.sin(t+j*2.1+rr(-.5,.5))*k*rr(.4,1.2)) for j in range(3)])
        for i in range(7):
            s=1 if i%2 else -1;px=x+1.1+i*.46;pz=z+s*.13+i*.12;blob('softcloth',(px,.006,pz),(.1,.006,.065),rot(-.25),10,5,.25)
            for t in range(4):blob('softcloth',(px+.12,.006,pz+(t-1.5)*.04),(.035,.005,.014),rot(-.25),8,4,.25)
# ---------- the sector doors ----------
DOORS=[]
for n,x,z,a,g in((2,12,-D,0,4),(7,15.8,-D,0,2),(3,E,-3.7,-PI/2,2),(4,E,1.1,-PI/2,3),(5,12,D,PI,2),(6,15.8,D,PI,2)):
    r=rot(a);at=lambda u,y,d:r@V(u,y,d)+V(x,0,z);B=lambda m,u,y,d,w,h,t,k=1.,q=I3:box(m,at(u,y,d),(w,h,t),r@q,k);gl='glow3' if g==3 else 'glow2'
    # one steel frame, with the inside edge sloping back to the portal
    path=[at(-1.36,0,0),at(-1.36,2.62,0),at(-1.12,2.88,0),at(1.12,2.88,0),at(1.36,2.62,0),at(1.36,0,0)];cn=V(0,1.4,0)
    for i in range(5):
        p,q=path[i],path[i+1];m=(p+q)/2;d=unit(q-p);out=unit((m-at(0,1.4,0))-d*((m-at(0,1.4,0))@d));f=r@V(0,0,1);L=np.linalg.norm(q-p)
        def pr(e,ou,fr):return e+out*ou+f*fr
        O=[(-.12,.0),(-.12,.16),(-.02,.27),(.13,.27),(.17,.2),(.17,0)];P=[pr(e,*o) for e in(p,q) for o in O];k=6;F=[(j,k+j,k+(j+1)%k,(j+1)%k) for j in range(k)]+[tuple(range(k)),tuple(range(k,2*k))[::-1]]
        if np.dot(np.cross(P[k+1]-P[1],P[2]-P[1]),f-out)<0:F=[t[::-1] for t in F]
        add('steel',P,F,None,1.15);c=int(L/.36)
        for j in range(c):
            if L>1 and j%2==0:continue
            e=p+d*(j+.5)*L/c;box('hazard',pr(e,.055,.272),np.array((.13,.17,.012)),np.stack([out,d,np.cross(out,d)],1) if np.cross(out,d)@f>0 else np.stack([-out,d,np.cross(-out,d)],1))
    for s in(-1,1):
        for i in range(3):B('steel',s*1.2,.47+i*.85,.12,.1,.8,.08,rr(.8,1.1));bolt('softsteel',at(s*1.2,.2+i*.85,.16),r@V(0,0,1),.02,1.3)
        B(gl,s*1.245,1.4,.215,.02,2.5,.02);cyl('steel',at(s*1.62,.3,.1),at(s*1.62,1.5,.1),.05,12);cyl('softsteel',at(s*1.62,1.5,.1),at(s*1.62,2.3,.1),.027,10,1.6)
        for y in(.3,1.45,2.3):B('steel',s*1.6,y,.09,.16,.07,.16)
    B('steel',0,3.1,.1,.36,.2,.14);lathe(gl,((.075,0),(.075,.06),(.055,.1),(.0,.115)),at(0,3.08,.17),r@basis((0,0,1)),14)
    for k in range(4):t=k/4*PI;tube('softmetal',[at(math.cos(t)*.09,3.08+math.sin(t)*.09,.17),at(math.cos(t)*.085,3.08+math.sin(t)*.085,.25),at(0,3.08,.3),at(-math.cos(t)*.085,3.08-math.sin(t)*.085,.25),at(-math.cos(t)*.09,3.08-math.sin(t)*.09,.17)],.005,5,9,1.3)
    tube('softmetal',[at(.18,3.12,.08),at(.7,3.12,.05),at(.75,3.5,.06)],.014,6,8,.7)
    for s in(-.8,0,.8):lamp(at(s,1.5,.56),g,.35)
    lamp(at(0,3.05,.5),g,.9 if g==3 else .4);p=at(0,1.4,.16);DOORS.append([n,*[float(v) for v in p],a,2.5,2.76])
HUNT=[E-.12,1.62,4.25,-PI/2,2.3,1.72];X('steel',E-.05,1.62,4.25,.1,1.9,2.48)
for y in(.6,2.62):X('hazard',E-.07,y,4.25,.14,.06,2.48)
for s in(-1,1):
    X('steel',E-.07,1.61,4.25+s*1.22,.15,2.08,.06,1.1)
    for y in(.7,1.6,2.5):bolt('softsteel',(E-.146,y,4.25+s*1.22),(-1,0,0),.014,1.3)
lamp((E-.7,1.7,4.25),0,.5)
# the round table in the hall
o=V(13.4,0,-.1);lathe('steel',((.86,0),(.86,.06),(.8,.1),(.44,.12),(.34,.2),(.3,.5),(.36,.66),(.6,.76),(.66,.78),(.66,.82),(.6,.835)),o,I3,40);lathe('metal',((.6,.836),(.0,.84)),o,I3,40,cap=False);tube('glow2',[o+V(math.sin(a)*.56,.842,math.cos(a)*.56) for a in np.arange(40)/40*2*PI],.012,6,closed=True);lamp((13.4,1.3,-.1),2,.5)
for i in range(6):
    a=i/6*2*PI;d=V(math.sin(a),0,math.cos(a));P=[o+d*.33+V(0,.14,0),o+d*.78+V(0,.1,0),o+d*.34+V(0,.52,0)];s=np.cross(d,V(0,1,0))*.02;Q=[p-s for p in P]+[p+s for p in P];add('steel',Q,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)])
def locker(x,z,s=1):
    t=rr(.85,1.15);X('steel',x,1.0,z,.5,2.0,.5,t*.8);X('steel',x,1.0,z+.256,.46,1.9,.022,t)
    for k in range(5):box('softsteel',(x,1.78-k*.05,z+.27),(.26,.034,.006),rot(0,.6),t*.7);box('softsteel',(x,.36-k*.05,z+.27),(.26,.034,.006),rot(0,.6),t*.7)
    X('metal',x+.17,1.05,z+.285,.03,.16,.03);X('softmetal',x+.17,1.05,z+.27,.07,.22,.008,1.5);X('softpaint',x,1.5,z+.27,.13,.06,.005)
    for y in(.35,1,1.65):cyl('softsteel',(x-.235,y-.05,z+.268),(x-.235,y+.05,z+.268),.012,8,1.2)
for i in range(4):locker(-4.9-i*.52,-5.72)
locker(9.2,-5.45);locker(9.75,-5.5)
# ---------- the catwalk and crates: something to climb ----------
y=2.05
for i in range(7):
    x0=-7.95+i*1.0;X('steel',x0+.5,y,5.1,.98,.02,1.7,.5)
    for k in range(12):X('softsteel',x0+.04+k*.082,y+.018,5.1,.016,.03,1.7,1.1)
    for k in range(5):X('softsteel',x0+.5,y+.02,4.3+k*.4,.98,.02,.012,1.1)
for z in(4.27,5.93):ibeam('steel',(-W,y-.09,z),(-.95,y-.09,z),.09,.15,.014)
for x in(-7.8,-4.6,-1.2):
    ibeam('steel',(x,0,4.3),(x,y-.1,4.3),.11,.12,.014);X('steel',x,.015,4.3,.26,.03,.26);X('steel',x,y-.1,5.1,.07,.1,1.7);beam('steel',(x,y-.6,4.36),(x,y-.14,4.8),.04)
    for a in(-.09,.09):
        for c in(-.09,.09):bolt('softsteel',(x+a,.03,4.3+c),(0,1,0),.014,1.2)
for x in np.linspace(-7.8,-1.2,6):cyl('metal',(x,y,4.28),(x,y+1.02,4.28),.022,10);lathe('metal',((.05,0),(.05,.015),(.025,.03)),(x,y+.015,4.28),I3,10)
for h,q in((1.02,.026),(.55,.018)):tube('metal',[(-7.9+i*.52,y+h,4.28) for i in range(14)],q,10)
X('hazard',-4.45,y+.08,4.26,7,.11,.015)
def crate(x,z,s,y=0,r=0):
    q=rot(r);o=V(x,y,z);h=s/2;at=lambda a,b,c:o+q@V(a,b+h,c);n=max(3,round(s/.17));w=(s-.06)/n;box('wood',at(0,0,0),(s-.07,s-.07,s-.07),q,.3)
    for i in range(n):
        c=-s/2+.03+w*(i+.5)
        for v in(-1,1):box('wood',at(0,c,v*(h-.03)),(s-.05,w-.008,.022),q,rr(.7,1.05));box('wood',at(v*(h-.03),c,0),(.022,w-.008,s-.05),q,rr(.7,1.05),grain=2)
        box('wood',at(0,h-.03,c),(s-.05,.022,w-.008),q,rr(.7,1.05))
    for u in(-1,1):
        for v in(-1,1):
            box('wood',at(0,u*(h-.035),v*h),(s+.02,.07,.028),q,rr(.85,1.1));box('wood',at(v*h,u*(h-.035),0),(.028,.07,s+.02),q,rr(.85,1.1),grain=2);box('wood',at(u*(h-.035),0,v*(h+.001)),(.07,s-.13,.026),q,rr(.85,1.1));box('wood',at(v*(h+.001),0,u*(h-.035)),(.026,s-.13,.07),q,rr(.85,1.1))
            for t in(-1,1):box('metal',at(u*(h-.02),t*(h-.02),v*(h-.02)),(.075,.075,.075),q,1.2);bolt('softmetal',at(u*(h-.05),t*(h-.03),v*(h+.019)),q@V(0,0,v),.008,2)
    for v in(-1,1):beam('wood',at(-h+.08,-h+.08,v*(h-.008)),at(h-.08,h-.08,v*(h-.008)),.06,.02)
for c in((.85,5.2,.62,0,.05),(-.05,5.25,1.05,0,-.04),(-.62,5.3,.5,1.05,.2),(.1,5.25,.45,1.05,.5),(6.9,5.1,.9,0,.2),(6.95,5.15,.55,.9,-.2),(5.9,5.4,.5,0,.4),(9.1,5.2,.95,0,.12),(9.15,5.25,.6,.95,-.3),(9.95,5.4,.5,0,.5)):crate(*c)
# the bed you were put on
x,z=3.6,5.1
for s in(-1,1):
    tube('metal',[(x-1.03,.5,z+s*.4),(x+1.03,.5,z+s*.4)],.022,8);tube('metal',[(x+s*1.04,.06,z-.4),(x+s*1.04,.95,z-.4),(x+s*1.04,1.1,z-.3),(x+s*1.04,1.1,z+.3),(x+s*1.04,.95,z+.4),(x+s*1.04,.06,z+.4)],.02,8,26)
    for k in range(5):cyl('metal',(x+s*1.04,.5,z-.28+k*.14),(x+s*1.04,1.1,z-.28+k*.14),.008,6)
    for a in(-1.04,1.04):lathe('softmetal',((.045,-.02),(.045,.02)),(x+a,.045,z+s*.4),basis((0,0,1)),12,.4)
    tube('softpaint',[(x+s*.4,.56,z-.42),(x+s*.4,.75,z-.3),(x+s*.4+.03,.72,z-.05)],.016,5,10,.35);tube('softpaint',[(x+s*.4,.56,z+.42),(x+s*.4-.05,.40,z+.5),(x+s*.4+.05,.2,z+.47)],.016,5,10,.35) # straps, one hanging loose
X('steel',x,.5,z,2.02,.03,.78)
def soft(p,s,r,m,amp,k,tint=1.):blob(m,p,s,r,30,16,tint,.5,lambda d:1+amp*math.sin(d[0]*k+d[2]*3)*math.sin(d[2]*k*.8+d[0]*2)*max(0,d[1]))
soft((x,.6,z),(.99,.1,.39),I3,'paint',.10,9,.95);soft((x+.72,.73,z),(.23,.075,.29),rot(.1),'paint',.12,7,1.15)
P=[];n1,n2=30,20
for i in range(n1+1):
    for j in range(n2+1):a=x-.95+i/n1*1.15;b=(j/n2-.5)*1.12;f=.035*math.sin(i*.55+b*6)*math.cos(b*9+i*.2)+.02*math.sin(i*1.3);P.append((a,.735+f*.7-max(0,abs(b)-.38)*1.7-(.05 if i==0 else 0),z+max(-.45,min(.45,b))+f*.3))
F=[(i*(n2+1)+j,i*(n2+1)+j+1,(i+1)*(n2+1)+j+1,(i+1)*(n2+1)+j) for i in range(n1) for j in range(n2)];add('softcloth',P,F,None,1.5);add('softcloth',P,[f[::-1] for f in F],None,.8)
# a desk with the big screen above it
x,z=4.3,-5.5;X('steel',x,.77,z,2.4,.045,.8);X('steel',x,.72,z+.37,2.3,.06,.03);X('steel',x-.95,.42,z,.42,.6,.7,.9)
for k in range(3):X('softsteel',x-.95,.22+k*.2,z+.36,.38,.17,.02,1.1);X('softmetal',x-.95,.24+k*.2,z+.385,.14,.02,.03,1.6)
for a in(1.12,):
    for b in(-.32,.32):cyl('metal',(x+a,0,z+b),(x+a,.76,z+b),.022,8)
X('metal',4.3,.812,-5.35,.5,.025,.17)
for i in range(4):
    for j in range(13):X('softsteel',4.08+j*.036,.83,-5.41+i*.036,.029,.012,.029,rr(1.2,1.7))
for i in range(5):box('softpaint',(5.1+rr(-.05,.05),.8+i*.003,-5.4+rr(-.05,.05)),(.21,.002,.29),rot(rr(-.4,.4)),rr(.9,1.2))
lathe('paint',((.036,0),(.042,.01),(.042,.1),(.036,.1),(.034,.02)),(3.5,.793,-5.3),I3,16,1.1);tube('softpaint',[(3.54,.875,-5.3),(3.585,.865,-5.3),(3.585,.82,-5.3),(3.54,.81,-5.3)],.007,6,10)
X('metal',4.3,2.0,-5.92,2.24,1.32,.08);
for s in(-1,1):X('steel',4.3,2.0+s*.64,-5.88,2.3,.06,.08);X('steel',4.3+s*1.1,2.0,-5.88,.06,1.3,.08)
tube('softmetal',[(4.6,1.34,-5.93),(4.65,1.1,-5.95),(4.5,.8,-5.9)],.012,6,10,.6);lamp((4.3,1.9,-5.3),0,.35);sign('labsigns',(-2.9,1.75,-D+.062),(0,0,1),2,1.5);X('softsteel',-2.9,1.75,-D+.045,1.54,1.54,.02)
# ---------- the computer: its keys and screen are made in index.html ----------
PC=[3.4,-1.2,-.427];q=rot(PC[2]);at=lambda x,y,z:q@V(x,y,z)+V(PC[0],0,PC[1])
def B(m,x,y,z,a,c,d,rx=0,t=1.):box(m,at(x,y,z),(a,c,d),q@rot(0,rx),t)
B('steel',0,.05,-.05,.8,.1,.62);B('steel',0,.36,-.1,.62,.58,.42,0,.85);B('hazard',0,.12,.262,.8,.03,.01);B('softsteel',0,.38,.112,.52,.44,.012,0,1.05)
for i in range(6):B('softmetal',0,.24+i*.05,.12,.4,.016,.01)
for s in(-1,1):
    B('steel',s*.33,.36,-.1,.05,.62,.48)
    for y in(.12,.6):bolt('softsteel',at(s*.33,y,.142),q@V(0,0,1),.013,1.3)
B('steel',0,.7,.13,.94,.07,.5,.3);B('steel',0,.72,-.2,.94,.14,.34,0,.9)
for s in(-1,1):B('steel',s*.48,.715,.13,.03,.11,.52,.3,1.15)
B('paint',0,1.13,-.24,.74,.6,.3,-.08,.62);B('paint',0,1.11,-.44,.5,.42,.22,-.08,.5);B('metal',0,.82,-.22,.34,.06,.26);lathe('metal',((.2,0),(.2,.02),(.13,.05)),at(0,.79,-.22),q,20)
for i in range(6):B('softmetal',0,1.0+i*.045,-.552,.36,.014,.012,-.08)
for s in(-1,1):B('paint',s*.35,1.13,-.075,.05,.6,.06,-.08,.7);B('paint',0,1.125+s*.275,-.075-s*.02,.74,.05,.06,-.08,.7);cyl('softhazard' if s>0 else 'softpaint',at(.25+s*.03,.852,-.052),at(.25+s*.03,.852,-.03),.011,10)
tube('rope',[at(.2,.95,-.52),at(.3,.5,-.6),at(.25,.06,-.6),at(.6,.03,-1.3),at(.3,.04,-2.1)],.022,8,26,.5);tube('softrope',[at(-.1,1,-.54),at(-.2,.5,-.63),at(-.1,.04,-.62),at(.4,.03,-1.4),at(.36,.03,-2.1)],.013,6,24,.3);lamp(at(0,1.15,.35),4,.2)
# ---------- the owner's room ----------
O=[10.5,18.5,9,16];a,b,c,d=O;x,z=14.5,12.5;w=b-a;room(a,b,c,d,(12.4,16.6))
for s in(-1,1):X('hazard',x+s*(w/2-.03),.1,z,.075,.2,7);X('hazard',x+s*(w/2-.045),3.45,z,.05,.07,7);X('hazard',x+s*1.32,1.4,c+.1,.2,2.8,.24)
for q in(c+.045,d-.045):X('hazard',x,3.45,q,w,.07,.05)
X('hazard',x,.1,d-.03,w,.2,.075);X('hazard',x,2.86,c+.1,2.84,.2,.24);X('steel',x,1.33,d-.05,3.8,2.2,.1);X('hazard',x,2.46,d-.07,3.8,.07,.16);X('steel',b-.05,1.5,z,.1,2.4,3.3)
o=V(a+1.1,0,z);lathe('steel',((1.17,0),(1.17,.06),(1.12,.09),(1.12,.13),(1.08,.16)),o,I3,40);tube('hazard',[o+V(math.sin(t)*1.145,.075,math.cos(t)*1.145) for t in np.arange(40)/40*2*PI],.024,6,closed=True)
light(x,z-1.2,0,3.2);light(x,z+2,0,2.8)
for p,i in(((a+1.6,2.4,z),1.1),((x,1.8,d-1.2),.8),((b-1,1.8,z),.7),((x,1.5,c+.9),.5)):lamp(p,0,i)
finish(sys.argv[1] if len(sys.argv)>1 else '/tmp/lab_raw.glb','The lab',dict(spawn=[1.4,.02,3.2],look=[-.19,0,-1],ring=RG.tolist(),ringR=RR,screen=[4.3,2.0,-5.87,2.1,1.18],tanks=TANKS,pc=PC,doors=DOORS,hunt=HUNT,box=[-W,E,D],own=dict(box=O,board=[14.5,1.3,15.89,PI,3.6,2.025],sign=[18.39,1.5,12.5,-PI/2,3.1,2.18],throne=[11.6,0,12.5,PI/2],exit=[14.5,1.4,9.1,0]),beam=[W,H-.42,.22]))
