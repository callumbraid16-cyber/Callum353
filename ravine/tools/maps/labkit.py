"""Walls, vents and ceiling lights in the lab's style, shared by lab.py and hub.py"""
from shapes import *
PI=math.pi;H=4.4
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
