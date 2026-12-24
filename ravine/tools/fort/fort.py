"""Glasgow Fort for the sandbox, built with Blender: python fort.py [quick]  ->  ../../fort.glb   (needs: pip install bpy==5.3.1 shapely)
The outlines are read off the centre's own site map, so points are in map pixels: .16 m each."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.')
from shops import *
import cars
if 'carsonly' in sys.argv:cars.allcars and write(sys.argv[-1],'cars',dict(names=[],cars=[[i*3-6,0,j*6,.0 if j else 3.1416,(i*3+j)%10,[0,2,1,0,2][i]] for i in range(5) for j in(0,1)]),{},cars.allcars());sys.exit()
import shapely as sh
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
from mathutils.geometry import delaunay_2d_cdt
bpy.ops.wm.read_factory_settings(use_empty=True)
S=.16;w2=lambda q:((q[0]-850)*S,(q[1]-661)*S);v3=lambda q,y=0:V(q[0],y,q[1]);HUB=(0,75)
W_,K_,R_,G_,N_,Y_='fin','black',0xc41230,0x1f6b3a,0x10294f,0xf2c230
B=lambda c,i='fin',f='sans':(c,i,f)
FOOT=[];ENTER=[]      # building outlines
def seg(p0,p1,depth,units,h,style,**o):
    """a straight run of shops. p0 -> p1 has the street on its right"""
    a,b=np.array(w2(p0)),np.array(w2(p1));L=np.linalg.norm(b-a);t=(b-a)/L;out=np.array([-t[1],t[0]]);yaw=math.atan2(out[0],out[1]);tot=sum(u[0] for u in units);q=0;d=depth*S
    FOOT.append(Polygon([a,b,b-out*d,a-out*d]))
    for i,u in enumerate(units):
        w=u[0]/tot*L;m=a+t*(q+w/2);q+=w
        if u[1] is None:continue
        k=dict(u[3]) if len(u)>3 else {};hh=k.pop('h',h)+(i%2)*.012;f=F((m[0],0,m[1]),yaw);shop(f,w,d,hh,u[1],style,u[2],**{**o,**k})
    return a,b,a-out*d,b-out*d,h
def wedge(c,p,q,h):
    """fills the gap behind a bend"""
    m=mat('clad');c,p,q=v3(c,h-.3),v3(p,h-.3),v3(q,h-.3)
    if cross(p-c,q-c)[1]<0:p,q=q,p
    i=[vtx(m,x,(0,1,0),x[0]/3,x[2]/3) for x in(c,p,q)];m.I.append(tuple(i));d=V(0,h-.3,0);quad('clad',q-d,p-d,p,q);quad('clad',p-d,q-d,q,p);FOOT.append(Polygon([(x[0],x[2]) for x in(c,p,q)]).buffer(.05))
# ---------- the outer row, clockwise from the bottom left ----------
o1=seg((180,925),(200,752),122,[(45,'MAMAS &/PAPAS',B(0x16181b)),(43,'FATFACE',B(0x1c2733)),(39,'WATERSTONES',B(0x111214,W_,'serif')),(25,'QUIZ',B(0x1b1b1d)),(32,'FOOTASYLUM',B(0x0f1012))],9.5,'glass')
o2=seg((200,750),(256,490),150,[(100,'NEW LOOK',B(0x141416),dict(enter='clothes')),(30,'SCHUH',B(0x17301a)),(50,'H&M',B(0xf0f0ee,'#c8102e','serifb')),(45,'SCHUH KIDS',B(0x17301a)),(35,'MANGO',B(0x111111,W_,'serif'))],9.5,'glass')
o3=seg((256,490),(338,322),135,[(1,'BOOTS',B(0x0a2f7a,W_,'serifb'),dict(enter='aisles',sw=8))],10,'glass')
o4=seg((340,300),(663,162),150,[(115,'ZARA',B(0x121212,W_,'serif'),dict(sw=8)),(80,'NEXT',B(0x111113,W_,'thin'),dict(sw=7)),(70,'SUPERDRY',B(0x1a1a1c),dict(enter='clothes')),(63,'RIVER ISLAND',B(0x202226))],10.5,'glass')
o5=seg((672,170),(885,215),130,[(25,'TIMBERLAND',B(0x3a2c1c)),(36,'DEICHMANN',B(0x1c8a4c)),(37,'SUPERDRUG',B(0xd4147a)),(36,'CLINTONS',B(0x4a2a68,W_,'serif')),(70,'JD',B(0x0e0e10,W_,'heavy'),dict(enter='clothes'))],10,'glass')
o6=seg((885,215),(1122,342),140,[(37,'FOOT LOCKER',B(0x1a1a1c)),(32,'SKECHERS',B(0x1c3f8c)),(37,'CLARKS',B(0xf0efea,K_,'serif')),(66,'ARGOS',B(0xcf1b2b),dict(sw=7)),(55,'POUNDLAND',B(0x0f7a72),dict(sw=7))],10.5,'stone')
o7=seg((1122,342),(1350,577),150,[(128,'DW SPORTS',B(0x1b1b1e),dict(sw=8)),(60,'HOBBYCRAFT',B(0x5a1030)),(130,'TK MAXX',B(R_),dict(enter='aisles',sw=9))],11,'stone')
o8=seg((1352,580),(1476,908),150,[(30,'TUI',B(0x3f9fd8)),(98,'SCS',B(0xd01f2e),dict(sw=7)),(134,'ASDA/LIVING',B(0x1c1d1f),dict(sw=7)),(88,'SMYTHS TOYS',B(0x1d4fa8,'#ffd23c','soft'),dict(enter='toys',sw=8))],11,'stone')
for a,b in((o1,o2),(o2,o3),(o5,o6),(o6,o7),(o7,o8),(o3,o4)):wedge((a[1]+b[0])/2,a[3],b[2],min(a[4],b[4])-.05)
# ---------- the inner row: its fronts look at the outer row, its backs at the car park ----------
def inset(L,d):
    """the same bent line, d map pixels nearer the car park"""
    A=[np.array(p,float) for p in L];n=[(lambda t:np.array([-t[1],t[0]])/np.linalg.norm(t))(b-a) for a,b in zip(A,A[1:])];o=[]
    for i,p in enumerate(A):
        u,v=n[max(0,i-1)],n[min(len(n)-1,i)];m=u+v;o.append(tuple(p+m*d*2/np.dot(m,m)))
    return o
low=lambda p0,p1,depth,units,h=5.6:seg(p1,p0,depth,units[::-1],h,'low',small=True);f_=dict(kind='food');b_=dict(kind='box')
low((274,917),(268,878),58,[(1,'HEAVENLY/DESSERTS',B(0x6a2a5a),f_)])
low((268,858),(264,712),60,[(44,'TONY MACARONI',B(0x1f5a34),f_),(52,'WAGAMAMA',B(0xb8201f),dict(kind='food',h=6)),(49,'NANDO’S',B(0x2a1a14),f_)])
q0,q1,q2,q3=inset(((260,650),(290,512),(386,346),(484,304)),24)
i1=low(q0,q1,64,[(28,'COSTA',B(0x6b1530),f_),(28,'PANDORA',B(0xf0ece8,K_)),(28,'SMIGGLE',B(0x2f8fd0),b_),(27,'JACK & JONES',B(0x17181b)),(27,'CLAIRE’S',B(0x6a3fa0),b_)])
i2=low(q1,q2,62,[(33,'HOLLAND &/BARRETT',B(0x14563a),b_),(32,'VISION EXPRESS',B(0x1c2f66),b_),(32,'RITUALS',B(0xe9e4da,K_,'serif'),b_),(32,'SWAROVSKI',B(0x1a1a22,W_,'serif'),b_),(32,'MENKIND',B(0x20262c),b_),(30,'CARD FACTORY',B(0xc02638),b_)])
i3=low(q2,q3,58,[(36,'OFFICE',B(0x101012)),(34,'MILLIE’S',B(0x7a1f2c),f_),(36,'H SAMUEL',B(0x1b2a52,W_,'serif'),b_)])
q4,q5,q6,q7=inset(((560,271),(664,224),(878,270),(1000,336)),18)
i4=low(q4,q5,62,[(38,'FIVE GUYS',B(0xc8202a),dict(kind='food',enter='diner')),(38,'BEAVERBROOKS',B(0x20242e,W_,'serif'),b_),(38,'HOTEL/CHOCOLAT',B(0x1c1412,W_,'serif'),b_)])
i5=low(q5,q6,62,[(36,'THE PERFUME/SHOP',B(0x35205a),b_),(36,'VODAFONE',B(0xd0101c),b_),(36,'THE BODY SHOP',B(0x0f4a3a),b_),(37,'O2',B(0x10307a),b_),(37,'WARREN JAMES',B(0x202024,W_,'serif'),b_),(37,'SPECSAVERS',B(0x0f7a45),b_)])
i6=low(q6,q7,62,[(34,'LUSH',B(0x111111),b_),(35,'EE',B(0x0f8a92),b_),(34,'PROCOOK',B(0x23262a),b_),(35,'GREGGS',B(0x0b2c5c),f_)])
# ---------- M&S ----------
def marks():
    a,b=np.array(w2((226,1175))),np.array(w2((180,930)));L=np.linalg.norm(b-a);t=(b-a)/L;out=np.array([-t[1],t[0]]);m=(a+b)/2;f=F((m[0],0,m[1]),math.atan2(out[0],out[1]));w=L;d=23;h=13;H=7.2;gw=26;gx=-(w-gw)/2+4;FOOT.append(Polygon([a,b,b-out*d,a-out*d]))
    f.s('zinc',(w/2,0,0),(0,0,-d),(0,h,0),4.8);f.s('zinc',(-w/2,0,-d),(0,0,d),(0,h,0),4.8);f.s('clad',(w/2,0,-d),(-w,0,0),(0,h,0));f.s('clad',(-w/2,h-.3,0),(w,0,0),(0,0,-d),3,3);coping(f,w,d,h);x0,x1=gx-gw/2,gx+gw/2;f.s('zinc',(-w/2,0,0),(x0+w/2,0,0),(0,h,0),4.8);f.s('zinc',(x1,0,0),(w/2-x1,0,0),(0,h,0),4.8);f.s('zinc',(x0,H+1.1,0),(gw,0,0),(0,h-H-1.1,0),4.8);f.b('dark',gx,H+.55,.15,gw+.8,1.1,.6);f.b('dark',x1+.2,H/2,.15,.4,H,.6);f.b('dark',x0-.2,H/2,.15,.4,H,.6)
    g=f.sub(gx,0);glazing(g,gw,H,3,tr=3.1);room(g,gw-.3,3.4,d-1);g.b('white',0,3.55,-1.6,gw-.2,.3,2.9);room(g.sub(0,0,0,3.7),gw-.3,H-3.7,1.0,'white','woodf');z=-3
    while z>-d+2:
        for i in range(5):x=(i-2)*5.1;g.b('glow0',x,3.35,z,1.8,.05,.3,skip='tlrkf');g.lamp(x,3.0,z,0,130)
        z-=4.4
    clothes(g,gw-1,d)
    for i in range(6):x=(i-2.5)*4.2;g.b('glow0',x,H-.06,-.6,2,.05,.16,skip='tlrkf');g.lamp(x,H-.5,-.5,0,120);mannequin(g.sub(0,0,0,3.68),x+1,-.62) if i!=2 else None
    DOOR.append([g.at(0,0,1.8),g.at(0,0,-2.2),g.at(0,0,-6)])
    for i in range(10):x=-gw/2+(i+.5)*gw/10;g.b('fin',x,3.72,1.2,.5,.12,2.6,rx=.06,bev=.03);g.b('glow1',x,3.64,1.4,.12,.04,1.9,skip='tlrkf');g.lamp(x,3.3,1.5,0,45)
    quad('canopy',g.at(-gw/2,3.86,2.5),g.at(gw/2,3.86,2.5),g.at(gw/2,3.92,.05),g.at(-gw/2,3.92,.05));g.text('MARKS & SPENCER',-3,4.9,.05,9,.62,'fin','thin',.12)
    f.b('signp',x0+4,h-2.7,.55,8.6,6.6,.7,bev=.06);f.text('M&S',x0+4,h-2.4,.9,6.6,2.6,'black','thin',.12,res=5);k=F(f.at(-w/2,0,-d/2),f.yaw-math.pi/2);k.text('M&S',0,h-3,.05,7,2.6,'fin','thin',.1,res=4)
    bf=f.sub(w/2-5.6,.18);butterfly(bf)
def butterfly(f):
    for s in(-1,1):blob('red',f.at(s*.55,1.75,0),(.6,.62,.05),12,8);blob('red',f.at(s*.42,.95,0),(.42,.5,.05),12,8);blob('cream',f.at(s*.6,1.8,.04),(.2,.22,.03),8,6)
    f.tube('black',[(0,.4,.03),(0,2.2,.03)],.06,6)
marks()
# ---------- restaurants, with the timber-clad multi-storey car park over and behind them ----------
DECK=None
def deck():
    global DECK
    a,b=np.array(w2((1488,930))),np.array(w2((1512,1156)));L=np.linalg.norm(b-a);t=(b-a)/L;out=np.array([-t[1],t[0]]);m=(a+b)/2;f=F((m[0],0,m[1]),math.atan2(out[0],out[1]));w=L;d0=9;D=31;h=3;FOOT.append(Polygon([a,b,b-out*(D+d0),a-out*(D+d0)]));DECK=f
    n=4;q=w/n
    for i,(t_,s) in enumerate((('BREAD MEATS BREAD',B(0x8a3a24)),('LEOPARDO PIZZA',B(0x2a2320)),('FRANKIE & BENNY’S',B(0x7a1420,W_,'soft')),('STARBUCKS',B(0x0f5a3c)))):
        g=f.sub(-w/2+q*(i+.5),0);glazing(g,q-1,3.6);display(g,q-.6,3.6,'food',4.5);g.b('brick',0,4.4,.12,q,1.6,.5);g.text(t_,0,4.4,.38,q-2,.62,'fin',s[2],.08);g.b('brick',q/2,1.8,.12,1,3.6,.5,skip='b')
        # an arch of brick over the window
        for k in range(14):A=math.pi*(k+.5)/14;x=math.cos(A)*(q/2-.4);y=2.4+math.sin(A)*1.5;g.b('brick',x,max(y,2.4)+.28,.3,.34,.7,.3,rz=A-math.pi/2) if 0 else None
        for z in(2.2,):table(g,-1.6,z,0,'black');table(g,1.6,z,0,'black')
    f.b('brick',-w/2,1.8,.12,1,3.6,.5,skip='b');c=f.sub(0,-d0-D/2);W=w;X0=3.2
    f.s('concrete',(-w/2,0,-d0),(w,0,0),(0,3,0));f.s('clad',(-w/2,0,-d0),(0,0,d0),(0,5.2,0));f.s('clad',(w/2,0,0),(0,0,-d0),(0,5.2,0));f.b('concrete',0,5.35,-d0/2,w,.3,d0)
    c.s('asphalt',(-W/2-.5,.0,D/2+.5),(W+1,0,0),(0,0,-D-6),5,3)
    for k in range(1,5):
        y=k*h;s=1 if k%2 else -1;c.b('concrete',-3.2,y-.15,0,W-6.4,.3,D,skip='tb');c.s('concrete',(-W/2,y,D/2),(W-6.4,0,0),(0,0,-D),3.4,2.6);c.s('concrete',(-W/2,y-.3,-D/2),(W-6.4,0,0),(0,0,D),3.4,2.6);[quad('softline',*(c.at(X+a,y+.012,Z) for a,Z in((-.05,z1),(.05,z1),(.05,z0),(-.05,z0)))) for i in range(int((W-8)/2.7)+1) for X in(-W/2+.65+i*2.7,) for z0,z1 in((-D/2+.3,-D/2+5.2),(D/2-5.2,D/2-.3))];c.b('concrete',W/2-3.2,y-.15,-D/2+2.2,6.4,.3,4.4);c.b('concrete',W/2-3.2,y-.15,D/2-2.2,6.4,.3,4.4)
        for x,z,A,C_ in((0,-D/2,W,.18),(0,D/2,W,.18),(W/2,0,.18,D),(-W/2,0,.18,D)):c.b('concrete',x,y+.45,z,A,.9,C_);c.b('hazard',x,y+.93,z,A+.02,.06,C_+.04)
        run=D-8.8;p=c.at(W/2-3.2,(k-1)*h-.15,s*run/2);e=c.at(W/2-3.2,y-.15,-s*run/2);l=np.linalg.norm(e-p);c.b('concrete',W/2-3.2,y-h/2-.15,0,6.2,.3,l+.3,rx=s*math.asin(h/l))
        c.b('hazard',W/2-6.35,y+.5,0,.1,.12,run-.4);c.b('concrete',W/2-6.35,y+.24,0,.12,.44,run-.4)
        for i in range(int((W-8)/2.7)):
            for z,v in((D/2-2.8,math.pi),(-D/2+2.8,0)):
                if R.random()<(.55 if k<4 else .3):x=-W/2+2+i*2.7;car(*c.at(x,y+.0,z),c.yaw+v)
        for z in(-9,0,9):
            for x in(-W/4-2,W/4-4):c.b('glow0',x,y-.33,z,2.4,.06,.14,skip='tlrkf');c.lamp(x,y-.6,z,0,430)
    for i in range(5):
        for j in range(4):c.b('concrete',-W/2+.3+i*(W-7)/4,6,-D/2+.3+j*(D-.6)/3,.5,12,.5,skip='tb')
    # the screen: slats of orange timber with a wavy foot, higher at one end
    def slats(g,W,y0,y1,z):
        n=int(W/.55)
        for i in range(n):x=-W/2+(i+.5)*W/n;u=i/n;lo=y0+.5*math.sin(u*7);hi=y1+.5*math.sin(u*4+1);g.b(pick(['oak','oak','oakd']),x,(lo+hi)/2,z+rr(-.05,.05),.3,hi-lo,.12,k=rr(.8,1.12),skip='tk')
    slats(f,w,5.6,14.2,.4);slats(F(c.at(W/2+.25,0,d0/2),c.yaw+math.pi/2),D+d0,3.4,14.2,.1);slats(F(c.at(-W/2-.25,0,d0/2),c.yaw-math.pi/2),D+d0,3.4,14.2,.1);slats(F(c.at(0,0,-D/2-.25),c.yaw+math.pi),W,3.4,14.2,.1)
    return c
CARS=[]
def car(x,y,z,yaw,van=0):
    van=van or(2 if R.random()<.36 else 0);f=F((x,y,z),yaw);CARS.append([round(float(x),2),round(float(y),2),round(float(z),2),round(float(yaw),3),int(R.random()*10),van])
    if van==1:f.b('carhit',0,1.12,-.7,1.84,1.66,3.5);f.b('carhit',0,.7,1.75,1.8,.86,1.4)
    elif van:f.b('carhit',0,.66,0,1.82,.74,4.4);f.b('carhit',0,1.32,-.5,1.4,.66,2.2)
    else:f.b('carhit',0,.6,0,1.76,.7,4.1);f.b('carhit',0,1.15,-.35,1.36,.6,1.9)
dk=deck()
# ---------- Vue: a dark tower, a silver front with a wave ----------
def vue():
    a,b=np.array(w2((1524,1172))),np.array(w2((1412,1366)));L=np.linalg.norm(b-a);t=(b-a)/L;out=np.array([-t[1],t[0]]);m=(a+b)/2;f=F((m[0],0,m[1]),math.atan2(out[0],out[1]));w=L;d=25;h=12.5;H0=4.6;x=w/2;TW=10;FOOT.append(Polygon([a,b,b-out*d,a-out*d]));T=14.5
    for o,u,v in(((-x,H0,.5),(TW,0,0),(0,T-H0,0)),((-x+TW,0,.5),(0,0,-6),(0,T,0)),((-x,0,-5.5),(0,0,6),(0,T,0)),((-x+TW,h-1,-5.5),(-TW,0,0),(0,T-h+1,0))):f.s('vuet',o,u,v)
    f.s('roof',(-x,T-.05,.5),(TW,0,0),(0,0,-6),3);n=40;wv=lambda q:h-1.8-1.6*math.sin(q*6.2-.6)
    for i in range(n):
        A=-x+TW+(w-TW)*i/n;E=A+(w-TW)/n;ya,yb=wv(i/n),wv((i+1)/n);u=4.8;quad('zinc',f.at(A,H0,0),f.at(E,H0,0),f.at(E,yb,0),f.at(A,ya,0),uv=[(A/u,H0/u),(E/u,H0/u),(E/u,yb/u),(A/u,ya/u)]);quad('cap',f.at(A,ya,.14),f.at(E,yb,.14),f.at(E,h,.14),f.at(A,h,.14));quad('cap',f.at(A,ya,0),f.at(E,yb,0),f.at(E,yb,.14),f.at(A,ya,.14))
    f.s('zinc',(x,0,0),(0,0,-d),(0,h,0),4.8);f.s('zinc',(x,0,-d),(-w,0,0),(0,h,0),4.8);f.s('zinc',(-x,0,-d),(0,0,d-5.5),(0,h,0),4.8);f.s('clad',(-x,h-.3,0),(w,0,0),(0,0,-d),3,3);f.text('vue',-x+TW/2,12,.55,6.4,2.6,'#ff5a1f','heavy',.25,res=5)
    for i in range(4):
        for j in range(5):f.b('win',-x+2.2+i*1.85,5.4+j*1.1,.53,1.65,.96,.06)
    q=(w-TW)/4
    for i,(t_,s) in enumerate((('TGI FRIDAYS',B(0xb01c24,W_,'soft')),('STACK & STILL',B(0x1d2a30)),('CHIQUITO',B(0xc46a1c,W_,'soft')),('PIZZA HUT',B(0xc01c24,W_,'soft')))):
        g=f.sub(-x+TW+q*(i+.5),0);glazing(g,q,3.7);display(g,q,3.7,'food',4);g.b(ink(s[0]),0,4.15,.06,q,.9,.2);g.text(t_,0,4.15,.17,q-1.4,.5,'fin',s[2],.05);sign(g,t_,0,6.9,.3,min(5,q-1.2),1.7,s[0],'fin',s[2],frame=False);table(g,1.4,1.6,0,'black');table(g,-1.6,1.6,0,'black')
    canopy(f,w,4.75,2.7,.1,gap=2.3);FD,FH,xw,cz=17,4.2,TW/2-.15,-.14;g=f.sub(-x+TW/2,.5);glazing(g,TW,FH,3)
    g.s('maroon',(-xw,0,cz-FD),(2*xw,0,0),(0,FH,0));g.s('maroon',(-xw,0,cz),(0,0,-FD),(0,FH,0));g.s('carpet',(-xw,.02,cz),(2*xw,0,0),(0,0,-FD));g.s('white',(-xw,FH,cz-FD),(2*xw,0,0),(0,0,FD),step=2)
    for A,E in((0,-12),(-15,-FD)):g.s('maroon',(xw,0,cz+E),(0,0,A-E),(0,FH,0))
    g.s('maroon',(xw,2.8,cz-15),(0,0,3),(0,FH-2.8,0));g.b('hazard',xw,2.86,cz-13.5,.2,.12,3.2);g.text('SCREEN 1',2.6,3.5,cz-FD+.02,3,.45,'yellow',deep=.03);counter(g,-2,-8.6,5,'red')
    for i in range(4):g.b('red',-3.8+i*1.2,1.2,-8.6,.26,.36,.26);g.b('yellow',-3.8+i*1.2,1.42,-8.6,.24,.1,.24)
    g.b('black',-2,3,-9,5,.8,.08);g.text('POPCORN 5.99',-2,3,-8.95,3.4,.4,'yellow',deep=0)
    for z in(-3,-8,-13):g.b('glow0',0,FH-.05,z,3,.05,.3,skip='tlrkf');g.lamp(0,FH-.4,z,0,170)
    hx0,hx1,z0,z1,hh=xw+.05,w-TW/2-.6,-5.2,-24.4,9.5;hw,hd=hx1-hx0,z0-z1;zc=(z0+z1)/2;g.s('maroon',(hx0,0,z1),(hw,0,0),(0,hh,0),step=2);g.s('maroon',(hx1,0,z0),(-hw,0,0),(0,hh,0),step=2);g.s('maroon',(hx1,0,z1),(0,0,hd),(0,hh,0),step=2);g.s('dark',(hx0,hh,z1),(hw,0,0),(0,0,hd),step=3);g.s('carpet',(hx0,.02,z0),(hw,0,0),(0,0,-hd),step=2)
    for A,E,y in((z0,cz-12,0),(cz-15,z1,0),(cz-12,cz-15,2.8)):g.s('maroon',(hx0,y,A),(0,0,E-A),(0,hh-y,0))
    g.b('glow2',hx1-.15,5,zc,.1,6,13);g.b('black',hx1-.08,5,zc,.06,6.4,13.4)
    for i in range(4):g.lamp(hx1-2,5,z1+3+i*4.4,0,1300);g.lamp(hx0+2.6,hh-1,z1+3+i*4.4,0,420)
    q=g.at(hx1-.35,5,zc);d_=g.d(-1,0,0);TVAT[:]=[round(float(v),2) for v in q]+[round(math.atan2(d_[0],d_[2]),4)]
    st=(hw-9)/2.9
    for i in range(int(st)):
        X=hx0+5.5+i*2.9;y=.32*(int(st)-i);g.b('carpet',X,y/2,zc,2.9,y,hd-5);z=z1+3.4
        while z<z0-2.8:
            if abs(z-zc)>.8:g.b('red',X,y+.28,z,.6,.46,.8);g.b('red',X-.36,y+.6,z,.16,1,.8)
            z+=.95
    k=int(st);y=.32*k
    for i in range(1,k+1):g.b('carpet',hx0+4.05-(k-i)*.0-(i-1)*.34,y*(k+1-i)/(k+1)/2,zc,.36,y*(k+1-i)/(k+1),3)
    DOOR.append([g.at(0,0,1.8),g.at(0,0,-2.4),g.at(1.2,0,-8),g.at(3,0,cz-13.5),g.at(hx0+1.2,0,cz-13.5)])
    for i in range(10):
        if i not in(1,2):bollard(f.at(-x+1+i*(w-2)/9,-.02,6.4))
    for i in range(7):
        a,b=f.at(-x+TW/2-1.7,0,9.2+i*1.05),f.at(-x+TW/2+1.7,0,9.2+i*1.05);ZEB.append(((a[0],a[2]),(b[0],b[2])))
    return f
ZEB=[];TVAT=[];C['vuet']=(0x46525d,.5)
vf=vue()
# ---------- where people walk: the street down the middle, the way through the car park, the gate ----------
NAV=[];EDGE=[]
def node(p,*to):NAV.append([round(float(p[0]),2),round(float(p[1]),2),[int(i) for i in to]]);EDGE.extend(LineString([NAV[-1][:2],NAV[i][:2]]) for i in to);return len(NAV)-1
def near(p,o=None):return min((i for i in range(len(NAV)) if not o or o(i)),key=lambda i:(NAV[i][0]-p[0])**2+(NAV[i][1]-p[1])**2)
def path(L,start=None,step=5.5):
    last=start;prev=None;ids=[]
    for q in L:
        q=np.array(q)
        if prev is None:last=node(q,*([start] if start is not None else []));ids.append(last)
        else:
            n=max(1,round(np.linalg.norm(q-prev)/step))
            for i in range(1,n+1):last=node(prev+(q-prev)*i/n,last);ids.append(last)
        prev=q
    return ids
STREET=[w2(q) for q in((262,1150),(214,935),(217,860),(218,740),(240,655),(270,502),(356,332),(500,266),(668,192),(880,241),(1010,308),(1086,356),(1140,402),(1326,597),(1446,908),(1462,950),(1484,1150),(1440,1205),(1352,1330))]
def middle(L):
    """keeps the way down the street as far from both sides as it can be"""
    l=LineString(L);n=round(l.length/5.2);A=[np.array(l.interpolate(i/n,normalized=True).coords[0]) for i in range(n+1)];sh.prepare(FU)
    for _ in range(3):
        o=[A[0]]
        for i in range(1,n):
            t=A[i+1]-A[i-1];m=np.array([-t[1],t[0]])/np.linalg.norm(t);o.append(max((A[i]+m*k for k in np.arange(-5,5.1,.25)),key=lambda p:min(8,FU.distance(Point(p)))-.02*np.linalg.norm(p-A[i])))
        o.append(A[n]);A=[o[0]]+[(o[i-1]+o[i]*2+o[i+1])/4 for i in range(1,n)]+[o[n]]
    return A
FU=unary_union(FOOT);STREET=middle(STREET);st=[node(p,*([i-1] if i else [])) for i,p in enumerate(STREET)];nst=len(NAV)
ring=lambda c,r,n,a0=0:[(c[0]+math.cos(a0+i*2*math.pi/n)*r,c[1]+math.sin(a0+i*2*math.pi/n)*r) for i in range(n)]
RB=w2((822,890));RB2=w2((1238,1068));rb=[]
for i,q in enumerate(ring(RB,10.6,10,-math.pi/2)):rb.append(node(q,*([rb[-1]] if rb else []),*([rb[0]] if i==9 else [])))
WALK=[w2(q) for q in((826,820),(850,720),(905,600),(985,470),(1062,372))];wk=path(WALK,rb[0]);node(w2((1078,352)),wk[-1],near(w2((1078,352)),lambda i:i<nst))
gate=path([(0,45),(0,56),(0,62.4),(0,72)],rb[4 if RB[0]<0 else 6]);PLAZA=[w2(q) for q in((522,268),(531,345),(548,450))];pz=path(PLAZA,near(w2((522,262)),lambda i:i<nst));pz2=path([w2((640,560)),w2((740,740))],pz[-1]);node(w2((770,810)),pz2[-1],rb[8])
wx=path([w2(q) for q in((700,868),(560,842),(400,722),(338,692),(300,690),(232,690))],rb[7]);node(w2((222,692)),wx[-1],near(w2((222,692)),lambda i:i<nst));ex=path([w2(q) for q in((905,872),(1040,890),(1160,975),(1238,1000),(1350,960),(1440,926))],rb[2]);node(w2((1452,924)),ex[-1],near(w2((1452,924)),lambda i:i<nst))
for d in DOOR:
    e=near((d[0][0],d[0][2]),lambda i:i<nst)
    for p in d:e=node((p[0],p[2]),e)
NL=unary_union(EDGE);clear=lambda x,z,r:NL.distance(Point(x,z))>r
# ---------- the ground ----------
P=lambda *q:Polygon([w2(p) for p in q])
LOT=P((414,515),(785,372),(1010,455),(1095,440),(1312,604),(1432,900),(1290,975),(1170,960),(1050,880),(900,838),(860,790),(800,815),(745,828),(590,798),(385,708));LOT2=P((372,754),(545,800),(545,858),(705,892),(738,955),(690,1130),(330,1130),(292,968),(335,948));LOT3=P((1318,1040),(1455,972),(1478,1150),(1398,1290),(1310,1130))
road=lambda L,w:LineString([w2(q) for q in L]).buffer(w/2,cap_style='flat',join_style='round')
RO=[([(822,890),(850,720)],7.5),([(822,890),(690,862),(545,832),(385,730),(300,692)],7),([(822,890),(935,878),(1060,910),(1150,985),(1238,1068)],8.5),([(822,890),(740,990),(700,1130),(640,1290),(560,1420),(420,1560)],9),([(1238,1068),(1330,1005),(1440,945)],7.5),([(1238,1068),(1270,1180),(1350,1330),(1440,1430),(1600,1500),(1800,1500)],9),([(640,1290),(800,1420),(1050,1450),(1270,1400),(1350,1330)],8),([(1470,918),(1560,905),(1700,850)],6),([(560,-160),(1000,-130),(1300,130),(1560,390),(1780,650),(1850,900),(1760,1300),(1600,1500)],9),([(-160,1500),(-140,900),(-90,400),(60,60),(300,-110),(560,-160)],9),([(-160,1500),(200,1490),(420,1560)],9)]
ROADS=unary_union([road(*q) for q in RO]);RND=unary_union([Point(RB).buffer(12.4),Point(RB2).buffer(9.5)]);ISL=unary_union([Point(RB).buffer(6.4),Point(RB2).buffer(4.2)])
FOOT_=unary_union(FOOT);TAR=unary_union([LOT,LOT2,LOT3,ROADS,RND]).difference(ISL)
HUBP=Polygon([(-15,60.2),(15,60.2),(15,85.4),(-15,85.4)]);WALKP=LineString([RB,*WALK]).buffer(2.8,cap_style='flat').difference(Point(RB).buffer(12.4))
SQ=unary_union([Point(w2(q)).buffer(r) for q,r in(((1070,385),12),((540,350),13),((262,690),9),((250,960),12),((1450,1150),7))])
YARD=FOOT_.buffer(9).difference(unary_union([LineString(STREET).buffer(16)]));PAVE=unary_union([LineString(STREET).buffer(9.5),FOOT_.buffer(3),SQ,Polygon(HUBP),LineString([(0,61),(0,42),(RB[0]+3,RB[1]+11.5)]).buffer(2.6)]).difference(TAR)
PAVE=unary_union([PAVE,WALKP,NL.buffer(1.7).difference(TAR)]);TAR=unary_union([TAR.difference(WALKP),YARD.difference(PAVE)]);HUB_IN=Polygon([(-13,66),(13,66),(13,84),(-13,84)])
pth=np.array([w2(q) for q in((250,1160),(212,1000),(205,870),(214,750),(236,655),(262,505),(300,430),(352,334),(420,292),(500,258),(600,216),(668,190),(780,216),(880,236),(1000,303),(1080,352),(1120,388),(1220,490),(1318,596),(1390,760),(1438,900))]);tt=np.linspace(0,len(pth)-1,160);sm=np.stack([np.interp(tt,range(len(pth)),pth[:,k]) for k in(0,1)],1)
for _ in range(6):sm[1:-1]=(sm[:-2]+sm[1:-1]*2+sm[2:])/4
dd=np.gradient(sm,axis=0);dd/=np.linalg.norm(dd,axis=1,keepdims=True);sm+=np.stack([-dd[:,1],dd[:,0]],1)*(1.5*np.sin(np.arange(160)*.23))[:,None];RED=LineString(sm).buffer(.9,cap_style='flat')
WOOD=P((900,1010),(1050,965),(1150,1040),(1215,1130),(1240,1210),(1300,1350),(1180,1390),(1030,1400),(860,1340),(1020,1240),(1010,1100));POND=Polygon([(p[0]*1.35+w2((1110,1230))[0]-0,p[1]*.8+w2((1110,1230))[1]) for p in ring((0,0),8,24)])
def ground():
    pts=[];edges=[]
    def ring_(c):
        c=np.array(c.coords)[:-1];n=len(c)
        if n<3:return
        b=len(pts);pts.extend(map(tuple,c));edges.extend((b+i,b+(i+1)%n) for i in range(n))
    for g in(TAR,PAVE,FOOT_,RED.intersection(PAVE),HUB_IN,POND):
        for q in(g.geoms if hasattr(g,'geoms') else[g]):
            if q.geom_type!='Polygon' or q.area<.05:continue
            q=q.simplify(.03).segmentize(3.2)
            for r in(q.exterior,*q.interiors):ring_(r)
    for d,s in((.35,1.6),(1.1,2),(2.6,2.4)):
        g=FOOT_.buffer(d,join_style='mitre')
        for q in(g.geoms if hasattr(g,'geoms') else[g]):
            for r in(q.exterior,*q.interiors):L=r.length;pts.extend((p.x,p.y) for p in(r.interpolate(i*s) for i in range(int(L/s))))
    rn=np.random.default_rng(3);core=unary_union([PAVE,TAR]).buffer(3);sh.prepare(core)
    for s,lo,hi in((2.4,0,1),(7.5,1,2)):
        x,z=np.meshgrid(np.arange(-270,270,s),np.arange(-270,270,s));x=x.ravel()+rn.uniform(-.25,.25,x.size)*s;z=z.ravel()+rn.uniform(-.25,.25,z.size)*s;i=sh.contains_xy(core,x,z);k=(i if lo==0 else ~i)&(np.hypot(x,z)<262);pts.extend(zip(x[k],z[k]))
    from mathutils import Vector as V2
    r=delaunay_2d_cdt([V2(p) for p in pts],edges,[],0,.004);co=np.array([v[:] for v in r[0]]);tri=np.array([f for f in r[2] if len(f)==3]);c=co[tri].mean(1)
    a=co[tri];ar=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);tri[ar>0]=tri[ar>0][:,::-1];ok=np.abs(ar)>1e-4;tri=tri[ok];c=c[ok]
    inn=lambda g:(sh.prepare(g),sh.contains_xy(g,c[:,0],c[:,1]))[1]
    hole=inn(FOOT_)|inn(HUB_IN);red=inn(RED);pv=inn(PAVE);ta=inn(TAR);wt=inn(POND);kind=np.where(hole,'',np.where(ta,'asphalt',np.where(pv&red,'redpath',np.where(pv,'pave',np.where(wt,'water','grass')))))
    H=heights(co);Hs=np.stack([heights(co+np.array(o)) for o in((.8,0),(-.8,0),(0,.8),(0,-.8))]);Ng=np.stack([(Hs[1]-Hs[0]),np.full(len(co),1.6),(Hs[3]-Hs[2])],1);Ng/=np.linalg.norm(Ng,axis=1,keepdims=True)
    yo={'asphalt':-.12,'pave':0,'redpath':0,'water':-.35};idx={}
    for t,k in zip(tri,kind):
        if not k:continue
        G=mat(k);q=[]
        for i in t:
            e=idx.get((k,i))
            if e is None:u=5 if k=='asphalt' else 2.6 if k=='pave' else 2.4 if k=='redpath' else 4;y=H[i] if k=='grass' else yo[k];e=idx[k,i]=vtx(G,(co[i][0],y,co[i][1]),Ng[i] if k=='grass' else(0,1,0),co[i][0]/u,co[i][1]/u)
            q.append(e)
        G.I.append(tuple(q))
    ed={}
    for n,t in enumerate(tri):
        for i in range(3):ed.setdefault(frozenset((t[i],t[(i+1)%3])),[]).append((n,t[i],t[(i+1)%3]))
    low=np.isin(kind,('asphalt','water'))
    for e in ed.values():
        if len(e)==2 and low[e[0][0]]!=low[e[1][0]] and kind[e[0][0]] and kind[e[1][0]]:
            n,i,j=e[0] if not low[e[0][0]] else e[1];y=yo[kind[e[0][0] if low[e[0][0]] else e[1][0]]];p,q=co[i],co[j];quad('kerb',V(p[0],y-.02,p[1]),V(q[0],y-.02,q[1]),V(q[0],0,q[1]),V(p[0],0,p[1]))
    log('ground',{k:int((kind==k).sum()) for k in set(kind)})
def noise(x,z):
    s=lambda a:np.sin(a);return .5+.25*s(x*.043+1.3)*s(z*.051)+.25*s(x*.019-z*.027+2)
FLAT=unary_union([PAVE,TAR,FOOT_])
def heights(co):
    sh.prepare(FLAT);d=sh.distance(FLAT,sh.points(co[:,0],co[:,1]));d2=sh.distance(ISL.buffer(-.3),sh.points(co[:,0],co[:,1]));s=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));r=np.hypot(co[:,0],co[:,1]);h=s(.4,14,d)*(.5+2.6*noise(co[:,0],co[:,1]))+s(190,260,r)*(8+9*noise(co[:,0]*.6,co[:,1]*.6));h=np.where(d2<=0,.0+.7*np.clip(sh.distance(ISL.boundary,sh.points(co[:,0],co[:,1]))/4,0,1),h);wp=sh.distance(POND,sh.points(co[:,0],co[:,1]));return h*s(0,6,wp)*1.
ground()
ht=lambda x,z:float(heights(np.array([[x,z]]))[0])
# ---------- road paint, cars in curved rows ----------
def line(p,q,w=.1,m='softline',y=-.108):
    a,b=V(p[0],y,p[1]),V(q[0],y,q[1]);d=nrm(b-a);r=V(-d[2],0,d[0])*w/2;G=mat(m);i=[vtx(G,x,(0,1,0)) for x in(a+r,b+r,b-r,a-r)];G.I+=[(i[0],i[1],i[2]),(i[0],i[2],i[3])]
def dash(L,w=.12,on=1.6,gap=1.5,m='softline',cut=None):
    l=LineString(L);t=0
    while t+on<l.length:
        p,q=l.interpolate(t),l.interpolate(t+on)
        if not cut or not cut.intersects(LineString([p,q])):line((p.x,p.y),(q.x,q.y),w,m)
        t+=on+gap
CUT=unary_union([RND,LOT,LOT2,LOT3,WALKP,PAVE])
for L,w in RO:dash([w2(q) for q in L],cut=CUT)
for c,r in((RB,12.1),(RB2,9.2)):dash(ring(c,r,48)+[ring(c,r,48)[0]],on=.8,gap=.8)
for i in range(8):x,z=w2((834,798));line((x-2.4+i*.68,z-1.4),(x-2.4+i*.68,z+1.6),.36,'softyellow')
for a,b in ZEB:line(a,b,.55,'softyellow')
for g in(PAVE,):
    for q in g.geoms if hasattr(g,'geoms') else[g]:
        e=q.exterior.intersection(TAR.buffer(.1)).intersection(unary_union([LineString(STREET).buffer(14)]))
        for l in(e.geoms if hasattr(e,'geoms') else[e]):
            if l.length>4 and l.geom_type=='LineString':
                for o in(.35,.6):
                    k=l.buffer(o).boundary.intersection(TAR)
                    for u in(k.geoms if hasattr(k,'geoms') else[k]):
                        c=list(u.simplify(.1).coords) if u.geom_type=='LineString' else[]
                        for a,b in zip(c,c[1:]):line(a,b,.08,'softyellow')
LAMP=[];SHEL=[];ISLE=[];stalls=0;cx,cz=RB
for r in(21,36.2,51.4,66.6,81.8):
    for deg in range(0,360,24 if r<50 else 18):
        a=math.radians(deg+(r*3)%11);p=(cx+math.cos(a)*r,cz+math.sin(a)*r)
        if any(l.buffer(-2.5).contains(Point(p)) for l in(LOT,LOT2)) and clear(*p,3.4):(LAMP if deg%36==0 else ISLE if (deg//18+int(r))%4<2 else SHEL).append((r,a,p))
SHEL=SHEL[:7];BLUE=[w2((300,1040)),w2((1452,1120)),w2((1420,860))]
KIO=P((735,625),(830,625),(830,690),(735,690)).buffer(2)
def stall(px,pz,ha,L_,occ):
    """one space: middle, the way it points, the car park it must fit in"""
    global stalls
    f=F((px,-.12,pz),ha);q=Polygon([(f.at(x,0,z)[0],f.at(x,0,z)[2]) for x,z in((-1.3,-2.5),(1.3,-2.5),(1.3,2.5),(-1.3,2.5))])
    if not L_.buffer(-.4).contains(q) or NL.distance(q)<2.6 or KIO.intersects(q) or WALKP.buffer(1).intersects(q):return False
    for S_,m in((LAMP,.9),(SHEL,3.4),(ISLE,1.2)):
        if any(q.distance(Point(p[2]))<m for p in S_):return False
    stalls+=1;blue=any(math.dist((px,pz),b)<15 for b in BLUE);m='softblue' if blue else 'softline'
    for s in(-1.3,1.3):a,b=f.at(s,0,-2.5),f.at(s,0,2.5);line((a[0],a[2]),(b[0],b[2]),.5 if blue else .1,m,-.107)
    a,b=f.at(-1.3,0,-2.5),f.at(1.3,0,-2.5);line((a[0],a[2]),(b[0],b[2]),.6 if blue else .1,m,-.106)
    if R.random()<occ:c=f.at(rr(-.12,.12),0,rr(-.1,.2));car(c[0],-.12,c[2],ha+(math.pi if R.random()<.35 else 0)+rr(-.03,.03),1 if R.random()<.06 else 0)
    return True
for r in(21,36.2,51.4,66.6,81.8):
    for s in(-1,1):
        rc=r+s*2.55;n=int(2*math.pi*rc/2.64)
        for i in range(n):
            a=i*2*math.pi/n;px,pz=cx+math.cos(a)*rc,cz+math.sin(a)*rc;ha=math.atan2(math.cos(a)*s,math.sin(a)*s)
            for l,o in((LOT,.86),(LOT2,.8)):stall(px,pz,ha,l,o)
a0,b0=np.array(w2((1398,1290))),np.array(w2((1478,1150)));tx=(a0-b0)/np.linalg.norm(a0-b0);ox=np.array([-tx[1],tx[0]]);ox=ox if np.dot(ox,np.array(w2((1310,1130)))-b0)>0 else -ox
for k in(3.2,14.2,19.4):
    for i in range(-8,16):
        c=b0+tx*(i*2.64)+ox*k;stall(c[0],c[1],math.atan2(*(-ox if k!=14.2 else ox)),LOT3,.8)
for r,a,p in LAMP:lampPost((p[0],0,p[1]),9,2,a,1700)
for r,a,p in SHEL:shelter(F((p[0],-.12,p[1]),math.atan2(math.cos(a),math.sin(a))+math.pi/2))
for r,a,p in ISLE:
    f=F((p[0],0,p[1]),math.atan2(math.cos(a),math.sin(a)));f.b('kerb',0,-.02,0,2,.2,8.4,bev=.04);f.b('soil',0,.09,0,1.7,.04,8.1);birch(*[f.at(0,0,rr(-1,1))[i] for i in(0,2)],rr(4.4,5.8),.1)
    for i in range(7):q=f.at(rr(-.4,.4),0,-3.6+i*1.2);bush(q[0],q[2],.12,rr(.45,.65))
# ---------- hedges round the car parks ----------
def hedge(L,h=.95):
    l=LineString([w2(q) for q in L]);t=0
    while t<l.length:
        p,q=l.interpolate(t),l.interpolate(t+.1);d=V(q.x-p.x,0,q.y-p.y);t+=.8
        if not clear(p.x,p.y,1.7) or any(math.dist((p.x,p.y),(c[0],c[2]))<2.6 for c in CARS) or ROADS.contains(p):continue
        f=F((p.x,-.12,p.y),math.atan2(d[0],d[2])-math.pi/2);f.b('leafbox',0,h*.42,0,.86,h*.8,.8,skip='b',k=.8)
        for x in(-.2,.2):clump(f.at(x,h*.55,.32),f.d(0,.5,1),.5,2);clump(f.at(x,h*.55,-.32),f.d(0,.5,-1),.5,2)
        clump(f.at(0,h*.8,0),V(0,1,0),.5,3)
C['leafbox']=(0x24361a,1)
for L in(((800,822),(748,835),(592,806),(400,735)),((905,846),(1052,888),(1166,968),(1285,982)),((560,866),(700,898),(730,955),(694,1100)),((1322,1050),(1316,1130),(1392,1280)),((1080,430),(1006,462),(905,428))):hedge(L)
# ---------- the street ----------
SL=LineString(STREET);sp=[]
for q in((236,1100),(222,1080),(232,1010),(236,955),(228,890),(226,820),(228,765),(240,700),(258,640),(272,585),(290,500),(318,425),(360,340),(440,302),(520,262),(610,232),(690,205),(770,224),(850,240),(930,276),(1000,310)):
    p=w2(q);best=None
    for dx in np.arange(-5,5.1,.5):
        for dz in np.arange(-5,5.1,.5):
            c=(p[0]+dx,p[1]+dz)
            if FOOT_.distance(Point(c))>2.7 and clear(*c,2.25) and not TAR.buffer(1.5).contains(Point(c)) and(best is None or math.hypot(dx,dz)<best[0]):best=(math.hypot(dx,dz),c)
    if best and all(math.dist(best[1],a)>5 for a in sp):planter((best[1][0],0,best[1][1]),1.15,R.random()*6);sp.append(best[1])
log('planters',len(sp))
def free(x,z,r=1.,wall=.5):return clear(x,z,r) and FOOT_.distance(Point(x,z))>wall and not TAR.buffer(.3).contains(Point(x,z)) and all(math.dist((x,z),p)>2.6 for p in sp)
t=4;i=0
while t<SL.length:
    p,q=SL.interpolate(t),SL.interpolate(t+.5);d=np.array([q.x-p.x,q.y-p.y]);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])
    for o in((1.6,-1.6,2.4,-2.4,3.2,-3.2) if i%2 else(-1.6,1.6,-2.4,2.4,-3.2,3.2)):
        c=np.array([p.x,p.y])+n*o
        if free(*c,1.4,1.8):
            if i%4==0:lampPost((c[0],0,c[1]),5.6,2,math.atan2(n[1],n[0]),300)
            elif i%4==1:bin_((c[0],0,c[1]))
            elif i%4==2:
                f=F((c[0],0,c[1]),math.atan2(n[0],n[1]));f.b('wood',0,.45,0,1.8,.07,.45,bev=.015)
                for s in(-.7,.7):f.b('steel',s,.21,0,.06,.42,.4)
            sp.append(tuple(c)) if i%4!=3 else None;break
    t+=5.2;i+=1
for q,ch in(((238,870),'red'),((240,905),'red'),((262,560),'red'),((280,520),'black'),((420,320),'red'),((760,232),'black'),((240,735),'red'),((238,785),'black'),((240,840),'red'),((548,250),'black'),((585,245),'red'),((640,212),'red'),((1035,330),'black'),((1050,352),'red')):
    for k in range(9):
        x,z=w2(q);x+=rr(-3.6,3.6);z+=rr(-3.6,3.6)
        if free(x,z,1.45,1.25):table(F((x,0,z),0),0,0,R.random()*3,ch);sp.append((x,z))
for q,t_ in(((250,640),'FRESH SOUP'),((300,440),'HAPPY BIRTHDAY'),((700,205),'2 FOR 1'),((1000,316),'SALE NOW ON')):
    x,z=w2(q)
    if free(x,z,1,1):
        f=F((x,0,z),R.random()*6)
        for s in(-1,1):f.b('black',0,.5,s*.16,.62,1,.03,rx=-s*.2)
        f.text(t_,0,.62,.17,.54,.12,'cream','soft',.0)
# bollards along the edge of the street by the right-hand shops
e=PAVE.intersection(TAR.buffer(.2)).buffer(.05);l=LineString([w2(q) for q in((1150,440),(1300,612),(1424,905))]);t=0
while t<l.length:
    p=l.interpolate(t);t+=2.6
    if clear(p.x,p.y,1.2) and not LOT.buffer(.2).contains(p):bollard((p.x,0,p.y))
for i in range(9):p=w2((1406-i*14,890-i*2+0));
x,z=w2((330,1010));f=F((x,0,z),0)
# ---------- the sign tower, two steel masts, the kiosks ----------
def tower(x,z,yaw,L,h=16.5):
    f=F((x,0,z),yaw);f.b('kerb',0,.12,0,3.6,.36,1.9,bev=.05);f.b('steel',0,2.1,0,2.2,3.9,.7);y1=4.0;n=len(L);top=5;p=(h-y1-.9)/n;ys=[]
    for i in range(n):ys.append(h-(i+.5)*p-(.9 if i>=top else 0))
    f.b('steel',0,h-top*p-.45,0,2.4,1,.7)
    for a,b in((h,h-top*p),(h-top*p-.9,y1)):f.b('towerb',0,(a+b)/2,0,3.0,a-b,1.0,bev=.12)
    for s in(1,-1):
        g=f if s>0 else F(f.p,f.yaw+math.pi)
        for (t,bg,col,fo),y in zip(L,ys):g.b(ink(bg),-.42*s,y,.52,1.9,p-.1,.1,bev=.04);k=t.split('/');[g.text(q,-.42*s,y+(p-.5)*((len(k)-1)/2-j)/len(k),.575,1.6,min(.62,(p-.4)/len(k)*.8),col,fo,.02) for j,q in enumerate(k)]
        X=1.0*s
        def poly(P_,m,z=.507):G=mat(m);i=[vtx(G,g.at(X+a,b,z),g.d(0,0,1)) for a,b in P_];G.I+=[(i[0],i[j],i[j+1]) for j in range(1,len(i)-1)]
        a,b=h-top*p,h;poly([(-.48,a+.1),(.48,a+.1),(.48,a+2.6),(-.48,a+3.6)],'toweri');poly([(-.48,a+.1),(.48,a+.1),(-.1,a+.9)],'towery',.511);poly([(-.48,y1+.1),(.48,y1+.1),(.2,ys[-1]+p*.7),(-.48,h-top*p-1)],'towery')
        for j,c in enumerate('GLASGOW FORT'):
            if c!=' ':g.text(c,X,h-.75-j*(top*p-1.1)/11.6,.52,.62,.6,'fin','heavy',.03)
tower(*w2((1012,392)),-.15,[('next',0x111113,'fin','thin'),('schuh',0xf2f2ee,'black','sans'),('BOOTS',0xf2f2ee,'blue','serifb'),('ZARA',0xf2f2ee,'black','serif'),('vue',0xf2f2ee,'#e8501c','heavy'),('JACK &/JONES',0x17181a,'fin','sans'),('RIVER/ISLAND',0xf2f2ee,'black','sans')])
for q in((575,335),(592,344)):
    x,z=w2(q);f=F((x,0,z),.3);h=21
    for a in(-.7,.7):
        for b in(-.45,.45):f.tube('steel',[(a,0,b),(a,h,b)],.06,5)
    y=.6
    while y<h:
        for b in(-.45,.45):f.b('steel',0,y,b,1.4,.05,.05);f.b('steel',0,y+.7,b,1.9,.04,.04,rz=.78)
        y+=1.4
def kiosk(p,yaw,w,d,h,name,bg,col='fin',m='oak'):
    f=F((*[p[0],0,p[1]],),yaw)
    for x,z,a,c in((0,-d/2,w,.12),(-w/2,0,.12,d),(w/2,0,.12,d)):f.b(m,x,h/2,z,a,h,c)
    f.b(m,0,.55,d/2,w,1.1,.12);f.b('white',0,1.12,d/2+.05,w,.06,.5);f.b('dark',0,h+.1,0,w+.9,.22,d+1.2,bev=.03);f.b(ink(bg),0,h-.4,d/2+.1,w,.8,.12);f.text(name,0,h-.4,d/2+.17,w-.5,.45,col,'sans',.03);f.b('glow0',0,h-.05,0,1.6,.05,.3,skip='tlrkf');f.lamp(0,h-.4,0,0,90);f.b('steel',-w/4,1.5,-d/2+.5,w/2-.4,.7,.6)
for q,yaw,w,n,bg in(((1050,418),.9,4.6,'KRISPY KREME',0x1c6b3a),((560,392),0,4.2,'FUEL JUICE BAR',0xd87a1c),((262,686),1.57,3,'SUBWAY',0x147a3c)):
    p=w2(q);c=min(((dx,dz) for dx in np.arange(-6,6.1,1) for dz in np.arange(-6,6.1,1) if clear(p[0]+dx,p[1]+dz,w/2+1.4) and FOOT_.distance(Point(p[0]+dx,p[1]+dz))>w/2+1.6 and all(math.dist((p[0]+dx,p[1]+dz),s)>w/2+1.8 for s in sp)),key=lambda c:math.hypot(*c),default=None);log(n,c)
    if c:kiosk((p[0]+c[0],p[1]+c[1]),yaw,w,2.6,2.9,n,bg);sp.append((p[0]+c[0],p[1]+c[1]))
# the car wash in the middle of the car park
p=w2((782,657));f=F((p[0],-.12,p[1]),0)
for x in(-6,0,6):
    for z in(-2.4,2.4):f.tube('fin',[(x,0,z),(x,3,z)],.07,8)
f.b('cap',0,3.1,0,13,.2,6,bev=.04);f.b(ink(0x1d5fb0),0,3.4,3,13,.8,.16);f.text('THE CARWASH COMPANY',0,3.4,3.09,11,.5,'fin','sans',.03);f.b('white',4.6,1.2,-1.6,2.6,2.4,2.2);car(*f.at(-3,0,0),1.57)
# the walkway to the shops: low planters and trees
WL=LineString(WALK);t=3.5;i=0
while t<WL.length-4:
    p,q=WL.interpolate(t),WL.interpolate(t+.3);yaw=math.atan2(q.x-p.x,q.y-p.y);f=F((p.x,0,p.y),yaw)
    for s in(-1,1):
        g=f.sub(s*2.15,0);
        if clear(g.p[0],g.p[2],1.5) and not ROADS.buffer(.5).contains(Point(g.p[0],g.p[2])):
            g.b('plank',0,.22,0,.8,.46,1.7,bev=.02);birch(g.p[0],g.p[2],rr(4.2,5.4),.4,11)
            for k in range(3):bush(g.at(0,0,-.5+k*.5)[0],g.at(0,0,-.5+k*.5)[2],.4,.38)
    t+=7
for i in range(6):a=i*1.05;birch(RB[0]+math.cos(a)*2.8,RB[1]+math.sin(a)*2.8,rr(5,6.6),.5)
for c,r,n in((RB,5.2,26),(RB2,3.4,14)):
    for i in range(n):a=R.random()*6.28;k=rr(.5,r);bush(c[0]+math.cos(a)*k,c[1]+math.sin(a)*k,.45,.55,i%2==0)
# ---------- the yard outside the gate, where you choose ----------
def hub():
    g=F((0,0,66),math.pi);W,Dp,H=26,18,5;x=W/2;g.s('tilef',(-x,.05,0),(W,0,0),(0,0,-Dp));g.s('white',(-x,H,-Dp),(W,0,0),(0,0,Dp));g.s('dark',(-x,0,-Dp),(W,0,0),(0,H,0));g.s('dark',(-x,0,0),(0,0,-Dp),(0,H,0));g.s('dark',(x,0,-Dp),(0,0,Dp),(0,H,0));w=W+.4;h=H+1.4
    for o,u in(((w/2,0,0),(0,0,-Dp-.2)),((w/2,0,-Dp-.2),(-w,0,0)),((-w/2,0,-Dp-.2),(0,0,Dp+.2))):g.s('zinc',o,u,(0,h,0),4.8)
    g.s('clad',(-w/2,h,0),(w,0,0),(0,0,-Dp-.2),3,3);g.s('zinc',(-w/2,H,.02),(w,0,0),(0,1.4,0),4.8);g.text('SANDBOX',0,H+.7,.05,6,.9,'#ffb84a','heavy',.1);canopy(g,W,H-.25,2.6,.1,False)
    for s in(-1,1):g.b('frame',s*(x+.1),H/2,-.1,.35,H,.35);g.b('frame',s*4.6,H/2,-.1,.24,H,.24)
    g.b('hazard',0,.05,-.1,W,.06,.3)
    for i in range(4):
        for j in range(3):X=(i-1.5)*6.2;Z=-3-j*5.6;g.b('glow0',X,H-.05,Z,2.6,.06,.3,skip='tlrkf');g.lamp(X,H-.4,Z,0,260)
    for i in range(3):p=g.at(-x+3,.03,-3.6-i*5);tube('frame',[p,p+V(0,.21,0),p+V(0,.23,0)],[1.55,1.55,1.48],32);tube('hazard',[p+V(0,.205,0),p+V(0,.245,0)],1.5,32,cap=False)
    g.b('wood',x-.12,1.55,-9,.1,2.7,15.2);g.b('frame',x-.5,.42,-9,.9,.84,15.2);g.b('wood',x-.5,.86,-9,1,.06,15.4);q=F((0,0,62.4),math.pi)
    for s in(-1,1):
        q.b('fin',s*4.4,2.4,0,.4,4.8,.4,bev=.03);[q.b('frame',s*(5.4+i*1.25),.6,0,.06,1.2,.06) for i in range(8)]
        for y in(1.18,.4):q.b('frame',s*9.8,y,0,10.4,.07,.07)
    q.b('fin',0,4.7,0,9.2,.5,.4);q.b('towerb',0,5.8,0,8.8,1.7,.3,bev=.05)
    for k in(q,F((0,0,62.4),0)):k.text('GLASGOW FORT',0,5.8,.155,7.6,.95,'fin','heavy',.05)
hub()
# ---------- trees, houses ----------
def tree(x,z,h,n,w0=.38):
    y=ht(x,z)-.1;tube('trunk',[V(x,y,z),V(x+rr(-.2,.2),y+h*.5,z),V(x,y+h,z)],[.17,.1,.02],5)
    for i in range(n):t=.2+.8*i/(n-1);w=(1.12-t)*h*w0;b=i*2.4;clump(V(x+math.cos(b)*w*.6,y+h*t,z+math.sin(b)*w*.6),V(math.cos(b),.25,math.sin(b)),h*(.4 if n<14 else .3),3 if n<14 else 4)
TR=[];NO=unary_union([FLAT.buffer(2.4),POND.buffer(2),Polygon([(-17,58),(17,58),(17,90),(-17,90)])]);sh.prepare(NO);HR=[]
def tfree(x,z,d):return not NO.contains(Point(x,z)) and all((x-a)**2+(z-b)**2>d*d for a,b in TR)
k=0
while k<2600 and len(TR)<150:
    k+=1;a,b,c,d=WOOD.bounds;x,z=rr(a,c),rr(b,d)
    if WOOD.contains(Point(x,z)) and tfree(x,z,3.7):TR.append((x,z));tree(x,z,rr(6,11),12)
k=0
while k<6000 and len(TR)<430:
    k+=1;a=R.random()*6.28;r=rr(60,215);x,z=math.cos(a)*r,math.sin(a)*r
    if tfree(x,z,5.5) and not WOOD.contains(Point(x,z)):TR.append((x,z));tree(x,z,rr(5.5,11),9 if r>120 else 13)
def house(x,z,yaw):
    y=ht(x,z)-.4;f=F((x,y,z),yaw);w=rr(7,9.5);d=6.5;h=rr(4.6,5.4);m=pick(['house','house','house2']);f.b(m,0,h/2,0,w,h,d,skip='b');r=pick(['hroof','hroof','hroof2']);A=[f.at(*q) for q in((-w/2-.3,h-.1,d/2+.4),(w/2+.3,h-.1,d/2+.4),(w/2+.3,h+2.3,0),(-w/2-.3,h+2.3,0),(-w/2-.3,h-.1,-d/2-.4),(w/2+.3,h-.1,-d/2-.4))];quad(r,A[0],A[1],A[2],A[3]);quad(r,A[5],A[4],A[3],A[2])
    for s in(-1,1):G=mat(m);v=[vtx(G,f.at(s*w/2,b,c),f.d(s,0,0)) for b,c in((h-.1,d/2),(h-.1,-d/2),(h+2.1,0))];G.I.append((v[0],v[1],v[2]) if s>0 else(v[1],v[0],v[2]))
    f.b(m,w*.3,h+2.2,0,.7,1.1,.7)
    for X in(-w*.28,w*.28):
        for e in(1.4,3.6):f.b('white',X,e,d/2,1.65,1.35,.06,skip='k');f.b('win',X,e,d/2+.02,1.45,1.15,.06,skip='k')
    f.b('white',0,1,d/2,.95,2,.08,skip='k')
rs=0
for off in(11,26,39,54):
    l=LineString([w2(q) for q in((760,-150),(1000,-130),(1300,130),(1560,390),(1780,650),(1850,900))]).parallel_offset(off,'right');t=4
    while t<l.length:
        p,q=l.interpolate(t),l.interpolate(t+.4);t+=rr(11,14)
        if R.random()<.12 or math.hypot(p.x,p.y)>225:continue
        if not FLAT.buffer(5).contains(p) and all(math.dist((p.x,p.y),a)>6 for a in TR):n=(-(q.y-p.y),q.x-p.x);house(p.x,p.y,math.atan2(n[0],n[1])+(0 if l.project(p)>=0 else 0));rs+=1
log('trees',len(TR),'houses',rs,'cars',len(CARS),'stalls',stalls,'lamps',len(LAMPS),'nav',len(NAV))
# ---------- is every step of the walking path free? ----------
from mathutils.bvhtree import BVHTree
def check():
    A=[];I=[];n=0
    for k,m in M.items():
        if k.startswith(('soft','glow','canopy','leaves')) or k.endswith('!'):continue
        A+=[BV(p) for p in m.P];I+=[tuple(i+n for i in t) for t in m.I];n+=len(m.P)
    T=BVHTree.FromPolygons(A,I);bad={}
    for i,(x,z,to) in enumerate(NAV):
        for j in to:
            a,b=np.array([x,z]),np.array(NAV[j][:2]);L=np.linalg.norm(b-a);d=(b-a)/max(L,1e-6);n=np.array([-d[1],d[0]])
            for o in(-.4,0,.4):
                for y in(.45,1.2):
                    q=a+n*o;h=T.ray_cast(BV((q[0],y,q[1])),BV((d[0],0,d[1])),L)
                    if h[0]:bad[i,j]=tuple(round(v,1) for v in h[0])
    log('blocked steps',len(bad),bad)
check()
print({k:len(m.I) for k,m in sorted(M.items(),key=lambda q:-len(q[1].I))[:26]},'total',sum(len(m.I) for m in M.values()))
# ---------- light and file ----------
quick='quick' in sys.argv;occ=[]
for x,y,z,a,c,v in CARS:
    f=F((x,y,z),a);t=Mesh();w,h,l=(1.8,1.5,4.8) if v==1 else(1.72,.9,4)
    p=np.array([f.at(i*w/2,.24+(j>0)*h,k*l/2) for j in(-1,1) for i,k in((-1,-1),(1,-1),(1,1),(-1,1))]);occ.append((p,np.array([(0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,4,5),(0,5,1),(1,5,6),(1,6,2),(2,6,7),(2,7,3),(3,7,4),(3,4,0)])))
light={} if 'nolight' in sys.argv else bake(12 if quick else 40,occ)
write(os.path.join(HERE,'..','..','fort.glb'),'Glasgow Fort',dict(names=[],nav=NAV,spawn=[0,.05,76.5],look=[0,0,-1],hub=list(HUB),cars=CARS,edge=178,tv=TVAT,lamps=[[round(float(a),1) for a in q[:3]]+[q[3],int(q[4])] for q in LAMPS]),light,[])
if 'blend' in sys.argv:bpy.data.objects.remove(bpy.data.objects['probes']) if 'probes' in bpy.data.objects else None;bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
