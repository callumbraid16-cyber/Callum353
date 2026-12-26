# Models the city blocks of Ember Mesa and Vesper Port in Blender, and saves them as maps/ember.glb and maps/vesper.glb.
# Usage: python3 maps.py <ember|vesper> <output folder> [preview.png]        (pip install bpy)
# Every block is one object. Its custom properties hold what you can bump into (boxes), the flat roofs, and its height.
# Sizes are metres in the game's own axes: x and z along the ground, y up. A block fits in 76 by 76 (Ember) or 64 by 64 (Vesper).
import bpy,sys,math,json,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
KIT,OUT=sys.argv[1:3];SHOT=sys.argv[3] if len(sys.argv)>3 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(11 if KIT=='ember' else 23);r=R.uniform;pi=math.pi
MATS={}
def mat(n):
    if n not in MATS:MATS[n]=bpy.data.materials.new(n)
    return MATS[n]
def norm(p):
    a,b,c=[Vector(q) for q in p[:3]];n=(b-a).cross(c-a)
    if n.length<1e-9 and len(p)>3:n=(c-a).cross(Vector(p[3])-a)
    return n.normalized() if n.length else Vector((0,1,0))
KITS=[]
class Block:
    def __init__(s,name,**kw):s.name=name;s.f=[];s.box=[];s.roofs=[];s.kw=kw;KITS.append(s)
    # a face: corner points anticlockwise from outside, picture coordinates, material and colour
    def face(s,p,uv,m,c=(1,1,1)):s.f.append((p,uv,m,c))
    def solid(s,x0,x1,y0,y1,z0,z1,tag='wall'):s.box.append([round(v,2) for v in(x0,x1,y0,y1,z0,z1)]+[tag])
    def roof(s,x,z,y,w,d):s.roofs.append([round(v,2) for v in(x,z,y,w,d)])
    # walls between two rings of points (x,z). bw and bh: metres one copy of the picture covers
    def ring(s,a,b,y0,y1,m,bw,bh,c=(1,1,1),u=0,v=0):
        n=len(a);t=u
        for i in range(n):
            p,q=a[i],a[(i+1)%n];P,Q=b[i],b[(i+1)%n];l=math.dist(p,q)
            if l<.01 and math.dist(P,Q)<.01:continue
            s.face([(p[0],y0,p[1]),(q[0],y0,q[1]),(Q[0],y1,Q[1]),(P[0],y1,P[1])],[(t/bw,v),((t+l)/bw,v),((t+l)/bw,v+(y1-y0)/bh),(t/bw,v+(y1-y0)/bh)],m,c);t+=l
    def cap(s,a,y,m,z,c=(1,1,1),down=False):
        a=a[::-1] if down else a;s.face([(x,y,k) for x,k in a],[(x/z,-k/z) for x,k in a],m,c)
    def cuboid(s,x0,x1,y0,y1,z0,z1,m,bw=12,bh=14,c=(1,1,1),top=None,tz=6,tc=None,bottom=False,hit=False,cham=0,v=None):
        a=rect((x0+x1)/2,(z0+z1)/2,x1-x0,z1-z0,cham);s.ring(a,a,y0,y1,m,bw,bh,c,R.randrange(4)/4*bw,R.randrange(4)/4 if v is None else v);s.cap(a,y1,top or m,tz,tc or c)
        if bottom:s.cap(a,y0,top or m,tz,[k*.6 for k in(tc or c)],True)
        if hit:s.solid(x0,x1,y0,y1,z0,z1)
    def rod(s,x,z,y0,y1,r0,r1,m,c=(1,1,1),n=10,bw=6,bh=6,cap=True):
        a=circle(x,z,r0,n);b=circle(x,z,r1,n);s.ring(a,b,y0,y1,m,bw,bh,c)
        if cap:s.cap(b,y1,m,6,c)
    def dome(s,x,z,y,rad,h,m,c=(1,1,1),n=16,k=5):
        for i in range(k):
            a,b=i/k*pi/2,(i+1)/k*pi/2;s.ring(circle(x,z,rad*math.cos(a),n),circle(x,z,max(.02,rad*math.cos(b)),n),y+h*math.sin(a),y+h*math.sin(b),m,6,6,c)
def rect(x,z,w,d,ch=0):                                    # seen from above, so that walls face out
    a,b=w/2,d/2
    if not ch:return[(x-a,z+b),(x+a,z+b),(x+a,z-b),(x-a,z-b)]
    c=ch if isinstance(ch,(list,tuple)) else[ch]*4
    return[(x-a+c[0],z+b),(x+a-c[1],z+b),(x+a,z+b-c[1]),(x+a,z-b+c[2]),(x+a-c[2],z-b),(x-a+c[3],z-b),(x-a,z-b+c[3]),(x-a,z+b-c[0])]
def circle(x,z,rad,n=12,o=0):return[(x+math.sin(o+i/n*2*pi)*rad,z+math.cos(o+i/n*2*pi)*rad) for i in range(n)]

# ---------------------------------------------------------------- Ember Mesa: red rock and mud brick
ROCK=[(1,.86,.76),(1.22,1.16,1.08),(1.05,.8,.66),(.84,.62,.54),(1.3,1.2,1.05),(.98,.72,.6)];SAND=(1,1,1);WOOD=(.3,.17,.1)
CLOTH=[(.62,.13,.08),(.08,.36,.4),(.8,.5,.12),(.82,.74,.6),(.4,.12,.26)]
def split(a,j,k=2):                                       # break long sides up, so that rock is never flat
    o=[]
    for i,p in enumerate(a):
        q=a[(i+1)%len(a)];o.append(p);l=math.dist(p,q)
        if l<9:continue
        nx,nz=(q[1]-p[1])/l,-(q[0]-p[0])/l
        for t in range(1,k+1):
            e=t/(k+1)+r(-.06,.06);d=-r(0,j);o.append((p[0]+(q[0]-p[0])*e-nx*d*-1*-1,p[1]+(q[1]-p[1])*e-nz*d*-1*-1))
    return o
# one step of a mesa, layer on layer. What you bump into is one plain shape a hair outside the rock
def butte(s,x,z,w,d,y0,h,ch,carve=0,roof=True,lean=0):
    y=y0;top=y0+h;n=max(2,round(h/17));H=h/n;v=0
    for i in range(n):
        g=1-lean*(i/n);e=r(0,1.1) if i<n-1 else 0;c=[max(2,k+r(-1.6,1.6)) for k in[ch]*4];flat=carve and 0<i<n-1 and R.random()<carve
        W,D=w*g-e*2,d*g-e*2;col=R.choice(ROCK);lip=1.6
        if flat:
            a=rect(x,z,W-1.2,D-1.2,c);s.ring(a,a,y,y+H,'carve',24,24*H/18,(1,1,1),r(0,1),0)
        else:
            a=split(rect(x,z,W,D,c),1.3);j=[(q[0]+(q[0]-x)*r(-.02,0),q[1]+(q[1]-z)*r(-.02,0)) for q in a];s.ring(a,j,y,y+H-lip,'cliff',30,30,col,r(0,30),v);a=j
        if i:s.cap(rect(x,z,W,D,c),y,'cliff',20,(.42,.34,.32),True)      # underneath, where it sticks out
        # a hard ledge on top of every layer
        l=rect(x,z,W,D,c);y+=H;s.ring(l,l,y-lip,y,'cliff',30,30,[k*1.16 for k in col],0,v+.3);s.cap(l,y,'sand',14,(.97,.9,.85));s.cap(l,y-lip,'cliff',20,(.5,.42,.4),True);v+=H/30
    c=ch;s.solid(x-w/2,x+w/2,y0-1,top,z-d/2+c,z+d/2-c);s.solid(x-w/2+c,x+w/2-c,y0-1,top,z-d/2,z+d/2)
    if roof:s.roof(x,z,top,w-ch*1.2,d-ch*1.2)
    return top
# a mud brick house with beams, a low wall round the roof, and sometimes a dome or an awning
def house(s,x,z,w,d,y,h,dome=False,shade=True):
    c=R.choice([(1,1,1),(1.1,1.02,.94),(.88,.8,.76),(1.12,.98,.82),(.96,.84,.78)]);x0,x1,z0,z1=x-w/2,x+w/2,z-d/2,z+d/2
    s.cuboid(x0,x1,y,y+h,z0,z1,'adobe',12,14,c,'sand',10,(.98,.92,.86),v=0);s.solid(x0,x1,y-.5,y+h,z0,z1)
    for a in((x0,x1,z0,z0+.5),(x0,x1,z1-.5,z1),(x0,x0+.5,z0+.5,z1-.5),(x1-.5,x1,z0+.5,z1-.5)):s.cuboid(a[0],a[1],y+h,y+h+.9,a[2],a[3],'plaster',8,8,[k*1.05 for k in c])
    if dome:s.dome(x,z,y+h,min(w,d)*.34,min(w,d)*.34,'plaster',R.choice([(.2,.62,.66),(1.15,1.08,1),(1.1,.7,.4)]));s.solid(x-min(w,d)*.24,x+min(w,d)*.24,y+h,y+h+min(w,d)*.3,z-min(w,d)*.24,z+min(w,d)*.24,'prop')
    elif w>=10 and d>=10:s.roof(x,z,y+h,w-1,d-1)
    if shade and R.random()<.6:
        q=R.choice(CLOTH);k=R.random()<.5;a=min(w,d)*.6
        if k:awning(s,(x-a/2,x+a/2),z1,y+3.4,2.6,q,1)
        else:awning(s,(x-a/2,x+a/2),z0,y+3.4,2.6,q,-1)
def awning(s,xs,z,y,o,c,sg):
    n=4;w=(xs[1]-xs[0])/n
    for i in range(n):
        a,b=xs[0]+i*w,xs[0]+(i+1)*w;k=c if i%2 else(.86,.78,.64);p=[(a,y-.9,z+sg*o),(b,y-.9,z+sg*o),(b,y,z),(a,y,z)];p=p if sg>0 else p[::-1];uv=[(0,0)]*4;s.face(p,uv,'paint',k);s.face(p[::-1],uv,'paint',[v*.5 for v in k])
    for e in xs:s.rod(e,z+sg*(o-.1),0 if y<5 else y-3,y-.9,.09,.09,'paint',WOOD,5)
def windtower(s,x,z,y,h,w=5):                             # a tower that catches the wind to cool the house below
    s.cuboid(x-w/2,x+w/2,y,y+h,z-w/2,z+w/2,'plaster',8,8,(1.06,.96,.86));s.solid(x-w/2,x+w/2,y,y+h+1,z-w/2,z+w/2)
    for sx in(-1,0,1):
        for sg in(-1,1):s.cuboid(x+sx*w*.27-.45,x+sx*w*.27+.45,y+h-4.5,y+h-.8,z+sg*w/2-.06,z+sg*w/2+.06,'paint',9,9,(.1,.06,.05));s.cuboid(x+sg*w/2-.06,x+sg*w/2+.06,y+h-4.5,y+h-.8,z+sx*w*.27-.45,z+sx*w*.27+.45,'paint',9,9,(.1,.06,.05))
    s.cuboid(x-w/2-.4,x+w/2+.4,y+h,y+h+.7,z-w/2-.4,z+w/2+.4,'plaster',8,8,(1.15,1.05,.95),bottom=True)
def ember():
    for i,(h,w) in enumerate([(236,74),(176,72),(118,70)]):  # big stepped mesas with whole districts carved into them
        s=Block(f'mesa{i}',tall=h,w=3);a=butte(s,0,0,w,w,0,h*.5,11,.55);b=butte(s,r(-4,4),r(-4,4),w*.74,w*.7,a,h*.3,9,.6);butte(s,r(-5,5),r(-5,5),w*.5,w*.46,b,h*.2,7,.3)
        for q in((-1,-1),(1,1),(1,-1),(-1,1)):
            if R.random()<.8:house(s,q[0]*w*.33,q[1]*w*.33,9,9,a,r(5,9),R.random()<.5,False)
    for i,h in enumerate((200,132)):                      # two buttes and the bridges between them
        s=Block(f'twins{i}',tall=h,w=2);butte(s,-21,0,32,68,0,h,8,.5);butte(s,21,r(-6,6),32,56,0,h*.78,8,.5)
        for k,y in enumerate((h*.3,h*.55)):
            z=-12+k*24;s.cuboid(-6,6,y,y+1.6,z-3,z+3,'plaster',8,8,(.9,.72,.6),'sand',8,bottom=True);s.solid(-6,6,y,y+1.6,z-3,z+3)
            for e in(-2.8,2.8):s.cuboid(-6,6,y+1.6,y+2.7,z+e-.2,z+e+.2,'paint',9,9,WOOD)
    for i,h in enumerate((150,104)):                      # a natural arch, wide enough to fly through
        s=Block(f'arch{i}',tall=h,w=2);g=h*.58
        for e in(-1,1):butte(s,e*28,0,18,44,0,g,5,0,False)
        n=10;R0,H0=19,h*.3;pts=[(-math.cos(k/n*pi)*R0,g-H0*.72+math.sin(k/n*pi)*H0*.72) for k in range(n+1)]
        for k in range(n):                                # the curved underside, and the rock face round it
            (xa,ya),(xb,yb)=pts[k],pts[k+1]
            s.face([(xa,ya,-20),(xb,yb,-20),(xb,yb,20),(xa,ya,20)],[(xa/20,0),(xb/20,0),(xb/20,2),(xa/20,2)],'cliff',(.62,.5,.46))
            for z,sg in((20,1),(-20,-1)):
                p=[(xa,ya,z),(xb,yb,z),(xb,g+.5,z),(xa,g+.5,z)];s.face(p if sg>0 else p[::-1],[(q[0]/30,q[1]/30) for q in(p if sg>0 else p[::-1])],'cliff',(.95,.86,.8))
            lo=min(ya,yb)
            if lo<g-1:s.solid(xa,xb,lo,g,-20,20)
        butte(s,0,0,74,46,g,h-g,6,.35);s.cap(rect(0,0,72,44,6),g,'cliff',20,(.5,.4,.37),True)
    for i in range(2):                                    # a hill town: houses piled on houses
        s=Block(f'pueblo{i}',tall=48,w=3);lv=[[r(9,13) for _ in range(5)] for _ in range(5)]
        for a in range(5):
            for b in range(5):
                k=max(abs(a-2),abs(b-2));t=(3-k)*10+r(-2,4)
                if k==2 and R.random()<.16:continue
                house(s,(a-2)*14.6,(b-2)*14.6,r(12.6,14.4),r(12.6,14.4),0,max(6,t),R.random()<.22)
        windtower(s,2,-3,30,r(16,24),5);windtower(s,-29,15,10,r(12,18),4.4)
    s=Block('spires',tall=170,w=2)                        # thin stone pillars with a hard cap on each
    for x,z,w,h in((-22,-20,19,168),(20,-22,17,122),(-20,22,16,96),(22,20,20,142),(0,0,15,72)):
        t=butte(s,x,z,w,w,0,h-7,4,0,False,.06);a=rect(x,z,w+5,w+5,5);b=rect(x,z,w+3,w+3,5);s.cap(a,t,'cliff',20,(.45,.36,.34),True);s.ring(a,b,t,t+7,'cliff',30,30,(1.12,.95,.86));s.cap(b,t+7,'sand',14);s.solid(x-w/2-2,x+w/2+2,t,t+7,z-w/2-2,z+w/2+2);s.roof(x,z,t+7,w,w)
    s=Block('alcove',tall=140,w=2)                        # a town sheltering under a cliff
    butte(s,0,-20,74,34,0,96,6,.25,False);butte(s,0,17,74,40,62,34,6,0,False);butte(s,0,0,74,74,96,44,10,.5);s.cap(rect(0,17,72,38,6),62,'cliff',20,(.42,.33,.31),True)
    for a in range(5):
        for b in range(2):house(s,-28+a*14,8+b*15,r(11,13.4),r(11,13.4),0,(34,15)[b]*r(.7,1.15),a%2==b)
    for e in(-33,33):butte(s,e,30,7,10,0,62,2,0,False)
    for i,h in enumerate((104,78)):                       # tall mud brick towers, close together
        s=Block(f'towers{i}',tall=h,w=2)
        for a in(-1,1):
            for b in(-1,1):
                k=h*r(.55,1);x,z=a*17,b*17;w=r(24,30);house(s,x,z,w,w,0,round(k*.6/3.5)*3.5,False);house(s,x,z,w-7,w-7,round(k*.6/3.5)*3.5,round(k*.4/3.5)*3.5,R.random()<.4,False);windtower(s,x+a*(w/2-3),z+b*(w/2-3),round(k*.6/3.5)*3.5,r(9,15),4)
    s=Block('market',tall=22,w=1)                         # stalls under coloured cloth, round a great dome
    house(s,0,0,26,26,0,11,True,False)
    for q in((-1,-1),(1,1),(1,-1),(-1,1)):windtower(s,q[0]*15.5,q[1]*15.5,0,24,4.4)
    for k in range(18):
        a=k/18*2*pi;x,z=math.sin(a)*31,math.cos(a)*31;c=R.choice(CLOTH);w=3.4;p=[(x-w,3,z+w),(x+w,3,z+w),(x+w,3,z-w),(x-w,3,z-w)]
        for j in range(4):
            t=[p[j],p[(j+1)%4],(x,5,z)];m=c if j%2 else[v*.8 for v in c];s.face(t,[(0,0)]*3,'paint',m);s.face(t[::-1],[(0,0)]*3,'paint',[v*.45 for v in m])
        for q in p[::2]:s.rod(q[0],q[2],0,3,.1,.1,'paint',WOOD,5,cap=False)
        s.cuboid(x-2,x+2,0,1.1,z-1,z+1,'paint',9,9,WOOD,tc=R.choice(CLOTH))
    s=Block('hq',tall=230)                                # home: the highest table in town
    a=butte(s,0,0,76,76,0,96,12,.55);b=butte(s,0,0,60,60,a,80,10,.6);c=butte(s,0,0,40,40,b,50,7,.5,False);s.box[-1][-1]=s.box[-2][-1]='hq';s.roofs=[];s.kw['top']=c
    s=Block('span')                                       # a stone arch over the road, standing on the pavements
    n=12
    for e in(-1,1):butte(s,e*20,0,4.6,11,0,18,1,0,False)
    for k in range(n):
        A,B=k/n*pi,(k+1)/n*pi;f=lambda t,w,h:(-math.cos(t)*w,18+math.sin(t)*h);(a0,b0),(a1,b1),(c1,d1),(c0,d0)=f(A,17.7,13),f(B,17.7,13),f(B,22.3,18),f(A,22.3,18);C=R.choice(ROCK)
        for z,sg in((5.5,1),(-5.5,-1)):
            p=[(a0,b0,z),(a1,b1,z),(c1,d1,z),(c0,d0,z)][::-sg];s.face(p,[(q[0]/24,q[1]/24) for q in p],'cliff',C)
        s.face([(a0,b0,-5.5),(a1,b1,-5.5),(a1,b1,5.5),(a0,b0,5.5)],[(k/8,0),(k/8+.12,0),(k/8+.12,.5),(k/8,.5)],'cliff',(.6,.48,.44));s.face([(c0,d0,5.5),(c1,d1,5.5),(c1,d1,-5.5),(c0,d0,-5.5)],[(k/8,0),(k/8+.12,0),(k/8+.12,.5),(k/8,.5)],'cliff',C)
        s.solid(min(a0,c0,a1,c1),max(a0,c0,a1,c1),min(b0,b1),max(d0,d1)-.8,-5.5,5.5)
    s=Block('tree')                                       # a palm
    for k in range(5):s.ring(circle(k*k*.05,0,.26-k*.025,6),circle((k+1)**2*.05,0,.24-k*.025,6),k*1.3,(k+1)*1.3,'paint',1,1,(.36,.24,.15) if k%2 else(.42,.29,.18))
    for k in range(9):
        a=k/9*2*pi+r(-.15,.15);d=(math.sin(a),math.cos(a));L=r(2.5,3.2);n=4;C=r(.8,1.15);cc=(.2*C,.33*C,.1*C);P=lambda t,e:(1.25+d[0]*L*t-d[1]*e,6.5+1.1*math.sin(t*2.2)-t*t*1.7,d[1]*L*t+d[0]*e)
        for i in range(n):
            t0,t1=i/n,(i+1)/n;w0,w1=[.5*math.sin(min(1,t*1.25+.12)*pi)**.6*(t<.99)+.02 for t in(t0,t1)];p=[P(t0,-w0),P(t1,-w1),P(t1,w1),P(t0,w0)];s.face(p,[(0,0)]*4,'paint',cc);s.face(p[::-1],[(0,0)]*4,'paint',[v*.6 for v in cc])
    s=Block('ring')                                       # the canyon walls far off, all the way round
    n=72;prof=[];rad=[1500+r(0,210)*(1 if i%2 else -.4)+r(0,140) for i in range(n)];hs=[r(170,430) for i in range(n)]
    for lv,(f,g) in enumerate(((0,0),(.42,60),(.46,118),(.8,150),(.84,205),(1,230))):prof.append([(math.sin(i/n*2*pi)*(rad[i]+g),math.cos(i/n*2*pi)*(rad[i]+g),-8+hs[i]*f) for i in range(n)])
    for lv in range(5):
        for i in range(n):
            j=(i+1)%n;a,b,c,d=prof[lv][j],prof[lv][i],prof[lv+1][i],prof[lv+1][j];u=i*2;s.face([(q[0],q[2],q[1]) for q in(a,b,c,d)],[(u+2,a[2]/110),(u,b[2]/110),(u,c[2]/110),(u+2,d[2]/110)],'cliff',[k*(1+.06*(i%3)) for k in ROCK[(0,4,2,1,3)[lv]]])
    for i in range(n):
        j=(i+1)%n;a,b=prof[5][j],prof[5][i];s.face([(a[0],a[2],a[1]),(b[0],b[2],b[1]),(b[0]*1.6,b[2]-40,b[1]*1.6),(a[0]*1.6,a[2]-40,a[1]*1.6)],[(1,0),(0,0),(0,3),(1,3)],'sand',(.9,.8,.75))

# ---------------------------------------------------------------- Vesper Port: dark towers and coloured light
TEAL,PINK,GOLD,BLUE,LIME=(.08,1.5,1.35),(1.9,.16,.85),(1.9,.95,.16),(.18,.55,2.1),(.75,1.7,.2);LIGHT=[TEAL,PINK,GOLD,BLUE];STEEL=(.12,.14,.19);DARK=(.05,.06,.085)
def strip(s,x0,x1,y0,y1,z0,z1,c):s.cuboid(x0,x1,y0,y1,z0,z1,'glow',9,9,c,bottom=y0>.5)
def halo(s,x,z,w,d,y,c,t=.45,ch=0):a=rect(x,z,w+t,d+t,ch);s.ring(a,a,y,y+t*1.3,'glow',9,9,c);s.cap(a,y+t*1.3,'glow',9,c);s.cap(a,y,'glow',9,c,True)
def slab(s,x0,x1,y0,y1,z0,z1,m='neon',c=(1,1,1),ch=0,light=None,roof=True,rail=True):
    w,d,x,z=x1-x0,z1-z0,(x0+x1)/2,(z0+z1)/2;s.cuboid(x0,x1,y0,y1,z0,z1,m,12,14,c,'panel',9,(1,1,1),cham=ch,bottom=y0>1)
    if ch:s.solid(x0,x1,y0,y1,z0+ch,z1-ch);s.solid(x0+ch,x1-ch,y0,y1,z0,z1)
    else:s.solid(x0,x1,y0,y1,z0,z1)
    if light:halo(s,x,z,w,d,y1-1.4,light,.5,ch)
    if rail and not ch:
        for a in((x0,x1,z0,z0+.4),(x0,x1,z1-.4,z1),(x0,x0+.4,z0+.4,z1-.4),(x1-.4,x1,z0+.4,z1-.4)):s.cuboid(a[0],a[1],y1,y1+1,a[2],a[3],'panel',9,9)
    if roof:s.roof(x,z,y1,w-ch-1,d-ch-1)
    return y1
def lobby(s,x0,x1,z0,z1,c,h=6):                           # a bright ground floor behind thin columns
    s.cuboid(x0+1.6,x1-1.6,0,h,z0+1.6,z1-1.6,'shops',24,6,(.9,.9,1),v=0);s.solid(x0,x1,0,h,z0,z1);s.cuboid(x0,x1,h-.9,h,z0,z1,'panel',9,9,bottom=True);halo(s,(x0+x1)/2,(z0+z1)/2,x1-x0,z1-z0,h-.7,c,.3)
    n=5
    for i in range(n+1):
        for z in(z0+.5,z1-.5):s.cuboid(x0+.2+(x1-x0-.8)*i/n,x0+.6+(x1-x0-.8)*i/n,0,h-.9,z-.25,z+.25,'panel',9,9)
def sign(s,x,z,y,h,sg,c,ax='x'):                          # a tall sign that sticks out of a wall, with shapes and no words
    o=sg*2.4;b=(x,x+o,y,y+h,z-.3,z+.3) if ax=='x' else(x-.3,x+.3,y,y+h,z,z+o);b=(min(b[0],b[1]),max(b[0],b[1]),b[2],b[3],min(b[4],b[5]),max(b[4],b[5]));s.cuboid(*b,'panel',9,9,DARK,bottom=True);k=max(3,int(h/2.6))
    for i in range(k):
        yy=y+.5+i*(h-1)/k;hh=(h-1)/k-.5
        for e in(-1,1):
            f=(R.random()<.5);q=.35 if f else .75
            if ax=='x':cx=x+o/2;strip(s,cx-q,cx+q,yy,yy+hh,z+e*.3-.05,z+e*.3+.05,c)
            else:cz=z+o/2;strip(s,x+e*.3-.05,x+e*.3+.05,yy,yy+hh,cz-q,cz+q,c)
def vesper():
    for i,h in enumerate((372,266,180)):                  # towers with a line of light up every corner
        s=Block(f'blade{i}',tall=h,w=3);c=LIGHT[i%4];w=56;lobby(s,-29,29,-29,29,c);y=6
        for k,(f,g) in enumerate(((.5,1),(.3,.78),(.2,.54))):
            q=w*g/2;y1=y+round(h*f/14)*14;slab(s,-q,q,y,y1,-q,q,'neon',light=c)
            for a in(-1,1):
                for b in(-1,1):strip(s,a*q-.32,a*q+.32,y,y1,b*q-.32,b*q+.32,c)
            y=y1
        s.rod(0,0,y,y+42,1.1,.2,'panel',(1,1,1),8);strip(s,-.5,.5,y+42,y+44,-.5,.5,PINK);s.solid(-1,1,y,y+42,-1,1,'prop')
    for i,n in enumerate((8,5)):                          # boxes stacked like blocks somebody pushed out of line
        s=Block(f'stack{i}',tall=n*35+6,w=3);lobby(s,-20,20,-20,20,GOLD);y=6
        for k in range(n):
            h=R.choice((28,35,42));w,d=r(34,48),r(34,48);x,z=[max(-31+t/2,min(31-t/2,r(-11,11))) for t in(w,d)];slab(s,x-w/2,x+w/2,y,y+h-1.4,z-d/2,z+d/2,R.choice(('flats','neon')),light=LIGHT[(k+i)%4] if k%2 else None,roof=k==n-1);
            if k<n-1:s.cuboid(-14,14,y+h-1.4,y+h,-14,14,'panel',9,9);s.solid(-14,14,y+h-1.4,y+h,-14,14)      # the next storey stands on this, so only the top one is a roof
            y+=h
    for i,(o,g) in enumerate(((62,34),(46,24))):          # a building in the shape of a ring, to fly through
        s=Block(f'ring{i}',tall=o*2+10,w=2);n=16;d=13;cy=o+9;c=(TEAL,PINK)[i];rr=(o,o-(o-g))
        P=lambda k,q:(math.sin(k/n*2*pi)*q,cy+math.cos(k/n*2*pi)*q);s.cuboid(-20,20,0,12,-22,22,'shops',24,12,v=0,top='panel',hit=True);halo(s,0,0,40,44,11,c)
        sc=min(1,31/o*1.0)
        for k in range(n):
            a,b,e,f=P(k,o),P(k+1,o),P(k+1,g),P(k,g);sx=lambda p:(p[0]*sc,p[1]);a,b,e,f=map(sx,(a,b,e,f));L=2*pi*o/n
            for z,sg in((d,1),(-d,-1)):
                p=[(a[0],a[1],z),(f[0],f[1],z),(e[0],e[1],z),(b[0],b[1],z)];uv=[(k*L/12,1.7),(k*L/12,0),((k+1)*L/12,0),((k+1)*L/12,1.7)]
                if sg<0:p=p[::-1];uv=uv[::-1]
                s.face(p,uv,'flats')
                m=lambda p,t:(p[0]*t,cy+(p[1]-cy)*t);t=1-1.1/g;fi,ei=m(f,t),m(e,t);p=[(f[0],f[1],z*1.02),(fi[0],fi[1],z*1.02),(ei[0],ei[1],z*1.02),(e[0],e[1],z*1.02)];s.face(p if sg>0 else p[::-1],[(0,0)]*4,'glow',c)
            s.face([(a[0],a[1],d),(b[0],b[1],d),(b[0],b[1],-d),(a[0],a[1],-d)],[(k*L/9,0),((k+1)*L/9,0),((k+1)*L/9,3),(k*L/9,3)],'panel');s.face([(e[0],e[1],d),(f[0],f[1],d),(f[0],f[1],-d),(e[0],e[1],-d)],[(0,0),(1,0),(1,2),(0,2)],'panel')
        st=6;y=cy-o                                       # the same ring as a pile of boxes to bump into
        while y<cy+o-.1:
            m=y+st/2-cy;w=math.sqrt(max(0,o*o-m*m))*sc;q=math.sqrt(max(0,g*g-m*m))*sc if abs(m)<g else 0
            if q>1:s.solid(-w,-q,y,y+st,-d,d);s.solid(q,w,y,y+st,-d,d)
            elif w>1:s.solid(-w,w,y,y+st,-d,d)
            y+=st
        s.roof(0,0,cy+o-4,15,d*2-2) if False else None
    for i in range(2):                                    # a stepped pyramid with a garden on every step
        s=Block(f'steps{i}',tall=(112,70)[i],w=2);n=(8,5)[i];w=62;y=0
        for k in range(n):
            q=w/2-k*w*.052;slab(s,-q,q,y,y+14,-q,q,'neon' if i else 'flats',light=(LIME,BLUE)[i],roof=k==n-1);
            for a in range(6):
                t=-q+2+(2*q-4)*a/5
                for e in(-1,1):
                    if R.random()<.7:s.dome(t,e*(q-1.5),y+14.2,1.3,1.5,'paint',(.06,.17,.09),7,2)
            y+=14
    for i,h in enumerate((236,154)):                      # twin towers and the lit bridges between them
        s=Block(f'pair{i}',tall=h,w=2);c=(PINK,BLUE)[i]
        for e in(-1,1):
            H=round(h*(1 if e<0 else .8)/14)*14;lobby(s,e*19-12,e*19+12,-29,29,c);slab(s,e*19-12,e*19+12,6,H,-28,28,'flats' if i else 'neon',ch=5,light=c)
            for z in(-28,28):strip(s,e*19-.4,e*19+.4,6,H,z-.35,z+.35,c)
        for k,y in enumerate((h*.28,h*.45,h*.62)):
            z=(-14,10,-2)[k];s.cuboid(-7.5,7.5,y,y+6,z-4,z+4,'flats',12,7,bottom=True,top='panel');s.solid(-7.5,7.5,y,y+6,z-4,z+4)
            for q in(-4.1,4.1):strip(s,-7.4,7.4,y+.1,y+.5,z+q-.12,z+q+.12,c)
    s=Block('yard',tall=64,w=2);BOX=[(.5,.1,.06),(.06,.25,.33),(.62,.36,.07),(.2,.24,.3),(.08,.3,.18),(.5,.5,.48)]  # containers, and the crane that lifts them
    for a in range(4):
        for b in range(5):
            n=R.choice((1,2,3,3,4,5));x,z=-24+a*13.4,-26+b*12.4
            if a==1 and b==2:continue
            for k in range(n):
                c=R.choice(BOX);s.cuboid(x-6.1,x+6.1,k*2.7+.05,k*2.7+2.65,z-1.25,z+1.25,'paint',9,9,c)
                for q in range(4):                        # dark ribs, painted just off the side
                    for e in(-1,1):X=x-4.8+q*3.2;p=[(X-.5,k*2.7+.25,z+e*1.28),(X+.5,k*2.7+.25,z+e*1.28),(X+.5,k*2.7+2.45,z+e*1.28),(X-.5,k*2.7+2.45,z+e*1.28)];s.face(p if e>0 else p[::-1],[(0,0)]*4,'paint',[v*.62 for v in c])
            s.solid(x-6.1,x+6.1,0,n*2.7,z-1.25,z+1.25)
    OR=(.75,.24,.05)
    for x in(-29.5,29.5):
        for z in(-9,9):s.cuboid(x-.9,x+.9,0,48,z-.9,z+.9,'paint',9,9,OR,hit=True)
        for y in(16,32,46):s.cuboid(x-.6,x+.6,y,y+1.2,-9,9,'paint',9,9,OR,bottom=True);s.solid(x-.6,x+.6,y,y+1.2,-9,9)
    for z in(-7,7):s.cuboid(-31.5,31.5,48,51,z-1,z+1,'paint',9,9,OR,bottom=True,hit=True);strip(s,-31.5,31.5,47.7,48,z-.2,z+.2,GOLD)
    s.cuboid(4,14,51,56,-8.5,8.5,'neon',12,14,top='panel');s.solid(4,14,48,56,-8.5,8.5);s.roof(9,0,56,10,16);s.cuboid(8,10,24,48,-.12,.12,'paint',9,9,DARK);s.cuboid(3,15,21.3,24,-1.3,1.3,'paint',9,9,BOX[1],bottom=True,hit=True)
    for i in range(2):                                    # a night market: low blocks hung with signs
        s=Block(f'arcade{i}',tall=44,w=3)
        for a in(-1,0,1):
            for b in(-1,0,1):
                if a==0 and b==0:s.dome(0,0,0,6.5,6,'glow',(.22,.7,.85),14,4);s.solid(-5,5,0,5,-5,5);continue
                h=R.choice((14,21,28,35,42));x,z=a*21,b*21;w=r(17,19.5);s.cuboid(x-w/2,x+w/2,0,5,z-w/2,z+w/2,'shops',24,5,v=0,top='panel');s.solid(x-w/2,x+w/2,0,5,z-w/2,z+w/2);slab(s,x-w/2,x+w/2,5,5+h,z-w/2,z+w/2,'flats',R.choice(((1.6,1,1),(1,1.1,1.5),(1.3,1.2,1))));c=R.choice(LIGHT);halo(s,x,z,w,w,4.7,c,.35)
                if a and R.random()<.85:sign(s,x+a*w/2,z+r(-5,5),7,min(h-3,r(9,18)),a,R.choice(LIGHT))
                if b and R.random()<.85:sign(s,x+r(-5,5),z+b*w/2,7,min(h-3,r(9,18)),b,R.choice(LIGHT),'z')
    s=Block('drum',tall=96,w=1)                           # a round concert hall ringed with light
    for k,(q,h) in enumerate(((30,24),(27,24),(23,24),(18,18))):
        y=sum((24,24,24,18)[:k]);a=circle(0,0,q,24);s.ring(a,a,y,y+h,'flats' if k else 'shops',12 if k else 24,14 if k else 24);s.cap(a,y+h,'panel',9);g=circle(0,0,q+.5,24);s.ring(g,g,y+h-1.6,y+h-.8,'glow',9,9,LIGHT[k]);s.cap(g,y+h-.8,'glow',9,LIGHT[k]);s.cap(g,y+h-1.6,'glow',9,LIGHT[k],True)
        for f in(.38,.71,.92):o=math.sqrt(1-f*f);s.solid(-q*f,q*f,y,y+h,-q*o,q*o)
    s.dome(0,0,90,14,9,'glow',(.35,.2,.75),20,4);s.solid(-10,10,90,97,-10,10)
    s=Block('hq',tall=300);lobby(s,-31,31,-31,31,TEAL,8);y=8    # home: a needle with three rings of light round it
    for k,(q,h) in enumerate(((29,112),(22,98),(15,70))):
        slab(s,-q,q,y,y+h,-q,q,'neon',ch=q*.24,light=TEAL,roof=False,rail=False)
        for a in(-1,1):strip(s,a*q-.35,a*q+.35,y,y+h,-.35,.35,TEAL);strip(s,-.35,.35,y,y+h,a*q-.35,a*q+.35,TEAL)
        y+=h
    for k in range(3):
        yy=y-16-k*17;n=32;o,g=25-k*2,23.6-k*2
        for j in range(n):
            a,b=[(math.sin(t/n*2*pi),math.cos(t/n*2*pi)) for t in(j,j+1)];A=lambda p,q,h:(p[0]*q,h,p[1]*q)
            for f in([A(a,o,yy),A(b,o,yy),A(b,o,yy+1),A(a,o,yy+1)],[A(b,g,yy),A(a,g,yy),A(a,g,yy+1),A(b,g,yy+1)],[A(a,o,yy+1),A(b,o,yy+1),A(b,g,yy+1),A(a,g,yy+1)],[A(b,o,yy),A(a,o,yy),A(a,g,yy),A(b,g,yy)]):s.face(f,[(0,0)]*4,'glow',(TEAL,PINK,GOLD)[k])
    s.cuboid(-17,17,y,y+2,-17,17,'panel',9,9,cham=4,bottom=True);s.solid(-17,17,y,y+2,-13,13,'hq');s.solid(-13,13,y,y+2,-17,17,'hq');halo(s,0,0,34,34,y+.4,TEAL,.4,4);s.kw['top']=y+2
    s=Block('span');P=100                                 # one block of the raised railway
    s.cuboid(-1.6,1.6,0,14.5,-1.6,1.6,'panel',9,9);s.solid(-1.6,1.6,0,14.5,-1.6,1.6);s.cuboid(-5,5,12.6,14.5,-1.4,1.4,'panel',9,9,bottom=True)
    s.cuboid(-P/2,P/2,14.5,16.6,-3.4,3.4,'panel',9,9,bottom=True);s.solid(-P/2,P/2,14.5,16.6,-3.4,3.4)
    for z in(-3.45,3.45):strip(s,-P/2,P/2,15.2,15.6,z-.08,z+.08,TEAL)
    for z in(-1.1,1.1):s.cuboid(-P/2,P/2,16.6,16.9,z-.12,z+.12,'paint',9,9,(.4,.43,.5))
    s=Block('train')
    for k in range(3):
        x=(k-1)*17.5;a=rect(x,0,16.6,5,1.2);b=rect(x,0,16.2,4.2,1.2);s.ring(a,a,17.1,18.6,'paint',9,9,(.75,.78,.85));s.ring(a,a,18.6,20.1,'glow',9,9,(1.15,.95,.62));s.ring(a,b,20.1,21,'paint',9,9,(.75,.78,.85));s.cap(b,21,'paint',9,(.5,.53,.6));s.cap(a,17.1,'paint',9,DARK,True);s.solid(x-8.3,x+8.3,17.1,21,-2.5,2.5)
        for q in range(7):
            for e in(-1,1):s.cuboid(x-7+q*2.33-.35,x-7+q*2.33+.35,18.6,20.1,e*2.5-.05,e*2.5+.05,'paint',9,9,(.6,.63,.7))
    s=Block('ring')                                       # the far shore: hills with the lights of other towns
    n=48;rad=[1500+r(0,260) for i in range(n)];hs=[r(60,250) for i in range(n)]
    for i in range(n):
        j=(i+1)%n;a,b=[(math.sin(k/n*2*pi),math.cos(k/n*2*pi)) for k in(j,i)];s.face([(a[0]*rad[j],-8,a[1]*rad[j]),(b[0]*rad[i],-8,b[1]*rad[i]),(b[0]*(rad[i]+230),hs[i],b[1]*(rad[i]+230)),(a[0]*(rad[j]+230),hs[j],a[1]*(rad[j]+230))],[(0,0)]*4,'paint',(.022,.024,.05))
        for k in range(9):
            t,q=R.random(),r(.03,.5);x,z,y=[a[m]*(rad[j]*t+rad[i]*(1-t)+230*q-6)*1 if m<2 else 0 for m in(0,1,1)],0,0
            u=(a[0]*t+b[0]*(1-t),a[1]*t+b[1]*(1-t));l=math.hypot(*u);u=(u[0]/l,u[1]/l);d=(rad[j]*t+rad[i]*(1-t))*l+230*q-9;y=-8+(hs[j]*t+hs[i]*(1-t)+8)*q+3;w=r(1.5,3.4);sx,sz=u[1]*w,-u[0]*w
            s.face([(u[0]*d+-sx,y,u[1]*d-sz),(u[0]*d+sx,y,u[1]*d+sz),(u[0]*d+sx,y+w*1.4,u[1]*d+sz),(u[0]*d-sx,y+w*1.4,u[1]*d-sz)][::-1],[(0,0)]*4,'glow',R.choice(((1.2,.75,.35),(1.1,.9,.6),(.5,.8,1.1))))
(ember if KIT=='ember' else vesper)()

# ---------------------------------------------------------------- make the meshes, with soft shade where things meet
def dirs(n):
    o=[]
    for i in range(n):z=(i+.5)/n;a=i*2.399963;q=math.sqrt(1-z*z);o.append((math.cos(a)*q,math.sin(a)*q,z))
    return o
RAYS=dirs(20);total=0
def to_b(p):return(p[0],-p[2],p[1])
def make(s):
    global total
    vs,fs=[],[]
    for p,uv,m,c in s.f:k=len(vs);vs+=[to_b(q) for q in p];fs.append(tuple(range(k,k+len(p))))
    me=bpy.data.meshes.new(s.name);me.from_pydata(vs,[],fs);names=sorted({f[2] for f in s.f})
    for n in names:me.materials.append(mat(n))
    uvl=me.uv_layers.new(name='UVMap');col=me.color_attributes.new('Color','FLOAT_COLOR','CORNER')
    big=s.name in('ring','tree','train');g=len(vs);tree=None
    if not big:tree=BVHTree.FromPolygons([Vector(v) for v in vs]+[Vector(v) for v in((-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0))],fs+[(g,g+1,g+2,g+3)])
    for f,(p,uv,m,c) in zip(me.polygons,s.f):
        f.material_index=names.index(m);n=Vector(to_b(norm(p)));t=n.orthogonal().normalized();b=n.cross(t);mid=sum((Vector(vs[i]) for i in f.vertices),Vector())/len(p)
        for i,l in enumerate(f.loop_indices):
            uvl.data[l].uv=uv[i];k=1
            if tree and m not in('glow',):
                o=Vector(vs[f.vertices[i]]);o=o+(mid-o)*min(.12,1.2/max(.01,(mid-o).length))+n*.08;hit=0
                for x,y,z in RAYS:
                    h=tree.ray_cast(o,(t*x+b*y+n*z).normalized(),26)
                    if h[0]:hit+=1-h[3]/26
                k=1-.72*hit/len(RAYS)
            col.data[l].color=(c[0]*k,c[1]*k,c[2]*k,1)
    ob=bpy.data.objects.new(s.name,me);bpy.context.scene.collection.objects.link(ob);ob['boxes']=json.dumps(s.box);ob['roofs']=json.dumps(s.roofs)
    for k,v in s.kw.items():ob[k]=v
    tri=sum(len(f[0])-2 for f in s.f);total+=tri;print(f'{s.name:9} {tri:6} triangles {len(s.box):4} boxes {len(s.roofs):3} roofs  height {max(p[1] for f in s.f for p in f[0]):.0f}  half {max(max(abs(p[0]),abs(p[2])) for f in s.f for p in f[0]):.1f}');return ob
obs=[make(s) for s in KITS];print('all',total)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{KIT}.glb',export_format='GLB',export_extras=True,export_yup=True,export_normals=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_materials='EXPORT',export_apply=False)
