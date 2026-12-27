# Models everything out in space in Blender: the station, a satellite, three asteroids and the moon. Run: python3 space.py out.glb [preview.png]
# Metres, in the game's axes (y up). Vertex colour alpha is not used; shade from nearby shapes is baked into the colours.
import bpy,sys,math,random
import numpy as np
from mathutils import Vector as V,Matrix,noise
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True);R=random.Random(5);pi=math.pi;TAU=2*pi
MAT={}
def mat(n):
    if n not in MAT:MAT[n]=bpy.data.materials.new(n)
    return MAT[n]
class M:
    def __init__(s,name):s.n=name;s.v=[];s.f=[]
    def face(s,p,m,c):i=len(s.v);s.v+=p;s.f.append((list(range(i,i+len(p))),m,c))
    # a face with a panel set into it, like hull plates bolted on
    def plate(s,p,m,c,inset=.12,depth=.06,m2=None,c2=None,edge=(.18,.19,.21)):
        p=[V(q) for q in p];o=sum(p,V())/len(p);n=(p[1]-p[0]).cross(p[2]-p[0]).normalized();size=min((p[1]-p[0]).length,(p[2]-p[1]).length);t=min(.4,inset/max(size,.01));q=[a.lerp(o,t)+n*depth for a in p]
        for i in range(len(p)):j=(i+1)%len(p);s.face([p[i],p[j],q[j],q[i]],'dark',edge)
        s.face(q,m2 or m,c2 or c)
    def tube(s,path,prof,m,col,closed=False,plates=True,lit=None,cap=True):
        rings=[]
        for i,(o,x,y) in enumerate(path):rings.append([o+x*a+y*b for a,b in prof])
        n=len(prof);L=len(rings)
        for i in range(L if closed else L-1):
            for j in range(n):
                k=(j+1)%n;p=[rings[i][j],rings[(i+1)%L][j],rings[(i+1)%L][k],rings[i][k]]
                if lit and j in lit and R.random()<.85:  # a wall plate with a row of small windows in it
                    t=R.uniform(.7,.95);cc=tuple(a*t for a in col);s.plate(p,m,cc,.16,.06);A,B_,C_,D_=[V(q) for q in p];nn=(B_-A).cross(C_-A).normalized()*.075;at=lambda u,w:A.lerp(B_,u).lerp(D_.lerp(C_,u),w)+nn;wd=(B_-A).length;k=max(2,int(wd/1.5))
                    for row in((.36,.62),) if (D_-A).length<6.5 else ((.2,.38),(.6,.78)):
                        for q in range(k):
                            if R.random()<.12:continue
                            u0=.1+.8*(q+.2)/k;u1=.1+.8*(q+.8)/k;s.face([at(u0,row[0]),at(u1,row[0]),at(u1,row[1]),at(u0,row[1])],'lit' if R.random()<.68 else 'dark',(1,.95,.85) if R.random()<.8 else (.55,.72,1))
                    continue
                t=R.uniform(.72,1);c=tuple(a*t for a in col)
                if R.random()<.018:c=(.62,.2,.08)
                s.plate(p,'dark' if R.random()<.12 else m,(.2,.21,.23) if False else c,.16,R.choice((.05,.08,.14))) if plates else s.face(p,m,c)
        if cap and not closed:s.face(rings[0][::-1],m,col);s.face(rings[-1],m,col)
    def cyl(s,a,b,r0,r1,m,col,n=16,seg=1,**k):
        a,b=V(a),V(b);d=(b-a).normalized();x=d.orthogonal().normalized();y=d.cross(x);path=[]
        for i in range(seg+1):t=i/seg;r=r0+(r1-r0)*t;path.append((a.lerp(b,t),x*r,y*r))
        s.tube(path,[(math.cos(j/n*TAU),math.sin(j/n*TAU)) for j in range(n)],m,col,**k)
    def box(s,c,d,m,col,rot=None,plates=False):
        c=V(c);h=V(d)/2;Q=rot or Matrix.Identity(3)
        for ax in range(3):
            for sg in(-1,1):
                u,w=[(1,2),(2,0),(0,1)][ax];p=[]
                for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):
                    q=V((0,0,0));q[ax]=sg*h[ax];q[u]=a*h[u];q[w]=b*h[w];p.append(c+Q@q)
                if sg<0:p=p[::-1]
                (s.plate if plates else s.face)(p,m,col)
    def truss(s,a,b,w,m='dark',col=(.55,.56,.58),t=.16,step=None):
        a,b=V(a),V(b);d=(b-a);L=d.length;d.normalize();x=d.orthogonal().normalized();y=d.cross(x);k=max(1,round(L/(step or w*1.4)));cn=[x*w+y*w,x*w-y*w,-x*w-y*w,-x*w+y*w]
        for q in cn:s.cyl(a+q,b+q,t,t,m,col,5,1,plates=False)
        for i in range(k):
            p0=a+d*(L*i/k);p1=a+d*(L*(i+1)/k)
            for j in range(4):s.cyl(p0+cn[j],p1+cn[(j+1)%4],t*.6,t*.6,m,col,4,1,plates=False,cap=False);s.cyl(p1+cn[j],p1+cn[(j+1)%4],t*.6,t*.6,m,col,4,1,plates=False,cap=False)
    def wing(s,o,u,w,L,W,n):  # a solar wing: panels in rows, with a gold edge
        o,u,w=V(o),V(u).normalized(),V(w).normalized();N=u.cross(w)
        for i in range(n):
            for sg in(-1,1):
                a=o+u*(L*(i+.04)/n);b=o+u*(L*(i+.96)/n);p=[a+w*sg*1.1,b+w*sg*1.1,b+w*sg*W,a+w*sg*W];p=p if sg>0 else p[::-1]
                s.face([q+N*.09 for q in p],'solar',(1,1,1));s.face([q-N*.09 for q in p][::-1],'gold',(.75,.72,.68));k=len(p)
                for j in range(k):s.face([p[j]-N*.09,p[(j+1)%k]-N*.09,p[(j+1)%k]+N*.09,p[j]+N*.09],'gold',(1,.85,.6))
        s.cyl(o,o+u*L,.45,.3,'dark',(.6,.6,.62),8,6)
    def build(s,ao=True,smooth=False,reach=14):
        me=bpy.data.meshes.new(s.n);me.from_pydata([tuple(v) for v in s.v],[],[f for f,_,_ in s.f]);ms=sorted({m for _,m,_ in s.f})
        for m in ms:me.materials.append(mat(m))
        for p,(f,m,c) in zip(me.polygons,s.f):p.material_index=ms.index(m)
        me.update();col=me.color_attributes.new('Color','BYTE_COLOR','CORNER');bv=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons]);rs=np.random.RandomState(2);D=rs.normal(size=(18,3));D/=np.linalg.norm(D,axis=1)[:,None];D=[V(d) for d in D]
        uv=me.uv_layers.new(name='UVMap')
        for p,(f,m,c) in zip(me.polygons,s.f):
            n=p.normal;h=t=0
            if ao and m not in('lit','solar'):
                for d in D:
                    if d.dot(n)<.1:continue
                    t+=1
                    if bv.ray_cast(p.center+n*.03,d,reach)[0]:h+=1
            k=1-.75*(h/t if t else 0)
            for a,l in enumerate(p.loop_indices):col.data[l].color=(c[0]*k,c[1]*k,c[2]*k,1);uv.data[l].uv=[(0,0),(1,0),(1,1),(0,1)][a%4]
        o=bpy.data.objects.new(s.n,me);bpy.context.collection.objects.link(o);print(s.n,sum(len(f)-2 for f,_,_ in s.f),'triangles');return o
W=(.82,.82,.8);G=(.42,.44,.47)
# --- the wheel: people live round its rim. It turns about the z axis
w=M('wheel');RR=105;N=72;oct_=[(math.cos((j+.5)/10*TAU)*(7.5 if 1 else 0),math.sin((j+.5)/10*TAU)*9.5) for j in range(10)]
path=[]
for i in range(N):t=i/N*TAU;r=V((math.cos(t),math.sin(t),0));path.append((r*RR,r,V((0,0,1))))
w.tube(path,oct_,'hull',W,closed=True,lit=(0,9,3,5))
for i in range(6):
    t=i/6*TAU;d=V((math.cos(t),math.sin(t),0));e=V((-d.y,d.x,0));w.cyl(d*17,d*(RR-6),2.6,2.2,'hull',W,10,16,cap=False);w.truss(d*18+e*5,d*(RR-7)+e*5,1.1);w.cyl(d*(RR-20),d*(RR-8),4.6,5.4,'hull',G,12,3)
    for s in(-1,1):w.box(d*(RR+8)+e*s*9,(3,3,8),'dark',G,plates=True)
    w.box(d*(RR+9.4),(1,1,1),'red',(1,1,1))
# --- the middle: docks, tanks, labs and the big solar wings. It stays still
c=M('core');c.cyl((0,0,-34),(0,0,34),13,13,'hull',W,20,10,lit=(2,3,12,13));c.cyl((0,0,34),(0,0,44),13,8,'hull',G,20,2,cap=False);c.cyl((0,0,44),(0,0,74),8,8,'hull',W,16,5,lit=(4,));c.cyl((0,0,74),(0,0,80),8,11,'gold',(1,.8,.5),16,1);c.cyl((0,0,80),(0,0,82),11,11,'dark',G,16,1);c.cyl((0,0,82),(0,0,82.4),7,7,'lit',(.6,.8,1),16,1,plates=False)
c.cyl((0,0,-34),(0,0,-44),13,7,'hull',G,20,2,cap=False);c.cyl((0,0,-44),(0,0,-96),4.5,4.5,'dark',G,12,8);c.truss((0,0,-44),(0,0,-120),6.5,t=.3)
for i in range(4):
    t=i/4*TAU+.78;d=V((math.cos(t),math.sin(t),0));c.cyl(d*17+V((0,0,48)),d*17+V((0,0,70)),4.2,4.2,'gold',(1,.78,.45),14,4);c.cyl(d*8+V((0,0,60)),d*14+V((0,0,60)),1.2,1.2,'dark',G,8,1);c.cyl(d*11+V((0,0,-58)),d*11+V((0,0,-80)),4.6,4.6,'hull',W,14,4)
for z in(-70,-112):
    for s in(-1,1):c.truss((s*5,0,z),(s*22,0,z),1.6);c.wing((s*22,0,z),(s,0,0),(0,1,.35) if z>-100 else (0,1,-.35),108,15,12)
for s in(-1,1):  # the arms the ships dock at
    c.cyl((0,s*13,22),(0,s*36,22),3,3,'hull',W,12,5);c.cyl((0,s*36,22),(0,s*39,22),4.5,4.5,'dark',G,12,1);c.cyl((0,s*39,22),(0,s*39.2,22),2.6,2.6,'lit',(1,.8,.5),12,1,plates=False)
    c.box((s*16,s*6,8),(8,5,14),'hull',W,plates=True);c.box((s*15,-s*9,-14),(6,7,12),'hull',G,plates=True)
def dish(m,o,ax,r,mt='hull'):
    o,ax=V(o),V(ax).normalized();x=ax.orthogonal().normalized();y=ax.cross(x);n=20;pr=[]
    for k in range(6):q=k/5;pr.append((o+ax*(q*q*r*.45),q*r+.02))
    for k in range(5):
        for j in range(n):
            a,b=j/n*TAU,(j+1)/n*TAU;p=[pr[k][0]+(x*math.cos(a)+y*math.sin(a))*pr[k][1],pr[k][0]+(x*math.cos(b)+y*math.sin(b))*pr[k][1],pr[k+1][0]+(x*math.cos(b)+y*math.sin(b))*pr[k+1][1],pr[k+1][0]+(x*math.cos(a)+y*math.sin(a))*pr[k+1][1]];m.face(p,mt,W);m.face(p[::-1],mt,(.6,.6,.62))
    for j in range(3):a=j/3*TAU;m.cyl(o+ax*(r*.4)+(x*math.cos(a)+y*math.sin(a))*r*.9,o+ax*r*.95,.05*r**.5,.05*r**.5,'dark',G,4,1,plates=False)
    m.box(o+ax*r*.95,(r*.14,)*3,'gold',(1,.8,.5))
dish(c,(0,20,-50),(.3,1,-.4),9);c.cyl((0,6,-50),(0,20,-50),.6,.6,'dark',G,6,2);dish(c,(0,-19,-52),(-.4,-1,.2),6);c.cyl((0,-6,-52),(0,-19,-52),.6,.6,'dark',G,6,2)
for p in((0,13.4,34),(0,-13.4,-34),(13.4,0,-34),(0,0,-121)):c.box(p,(.9,.9,.9),'red',(1,1,1))
# --- a satellite, about 9 m across
s=M('sat');s.box((0,0,0),(2.2,2.2,2.8),'gold',(1,.8,.5),plates=True);s.box((0,0,1.6),(1.8,1.8,.4),'hull',W,plates=True)
for q in(-1,1):s.wing((q*1.1,0,0),(q,0,0),(0,1,0),6.4,1.35 if 0 else 2.1,4)
dish(s,(0,0,1.8),(0,.2,1),1.5);s.cyl((0,-1.1,-.6),(0,-3.4,-.6),.05,.02,'dark',G,5,1,plates=False);s.box((0,1.3,-.9),(.3,.3,.3),'red',(1,1,1))
for q in(w,c,s):q.build()
# --- rocks and the moon: a ball pushed in and out, with real bowls and rims
def ball(name,sub,r,seed,rough,craters,stretch=(1,1,1),lump=.35):
    import bmesh
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1);rs=np.random.RandomState(seed);P=np.array([v.co for v in b.verts]);P/=np.linalg.norm(P,axis=1)[:,None];h=np.zeros(len(P));sh=np.ones(len(P))
    for i,p in enumerate(P):
        q=V(p)+V((seed*3.1,0,0));h[i]=lump*noise.fractal(q*1.1,1,2,3)+rough*noise.fractal(q*4,.9,2,6)
    for k in range(craters[0]):
        d=rs.normal(size=3);d/=np.linalg.norm(d);z=craters[1]*(rs.rand()**2.6*.92+.08);a=np.arccos(np.clip(P@d,-1,1))/z;m=a<2.2;x=a[m];dep=z*craters[2];bowl=np.where(x<1,(x*x-1)*dep+dep*.28,dep*.28*np.exp(-(x-1)*3.2));pk=np.exp(-(x/.16)**2)*dep*.35*(z>craters[1]*.4);h[m]+=bowl+pk;sh[m]*=1-.16*np.exp(-((x-.55)/.4)**2);fresh=rs.rand()<.12;sh[m]*=1+(.35*np.exp(-x*1.2) if fresh else 0)
    for v,p,k in zip(b.verts,P,h):v.co=V(p*(1+k)*np.array(stretch))*r
    me=bpy.data.meshes.new(name);b.to_mesh(me);b.free();me.materials.append(mat('rock'));me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));col=me.color_attributes.new('Color','BYTE_COLOR','POINT')
    lo,hi=np.percentile(h,[2,98])
    for i,p in enumerate(P):
        sea=noise.fractal(V(p)*1.3+V((9,seed,2)),1,2,4) if name=='moon' else 0;t=.62+.3*(h[i]-lo)/(hi-lo+1e-6);t*=sh[i]*(1-.42*max(0,min(1,sea*3+.25)));col.data[i].color=(min(1,t),min(1,t*.975),min(1,t*.94),1)
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);print(name,len(me.polygons))
ball('rock0',4,1,1,.16,(14,.55,.34),(1.2,.85,.95));ball('rock1',4,1,2,.2,(10,.7,.3),(.8,1.15,.9),.5);ball('rock2',4,1,3,.14,(20,.45,.36),(1,.75,1.25),.45);ball('moon',6,1,4,.0015,(150,.2,.1),(1,1,1),.004)
for o in bpy.data.objects:o.select_set(True)
bpy.ops.export_scene.gltf(filepath=sys.argv[1],export_format='GLB',use_selection=True,export_yup=False,export_vertex_color='ACTIVE',export_materials='EXPORT')
