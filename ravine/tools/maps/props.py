"""Furniture and small things for the stump, the shop and the camps, modelled in Blender: python props.py out.json   (every build_*.mjs takes this file: kit.mjs `blend` sets the parts down)
The shop's dummies are carved after the apes themselves (../ape.glb, ../hand.glb), so what they wear sits as it does on you."""
from parts import *
import json as _j,struct
HERE=os.path.dirname(os.path.abspath(__file__))
def mesh(file,name):
    b=open(os.path.join(HERE,'..','..',file),'rb').read();n=struct.unpack('<I',b[12:16])[0];j=_j.loads(b[20:20+n]);p=next(m for m in j['meshes'] if m['name']==name)['primitives'][0]
    def g(k,c):
        a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];d=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]);return np.ndarray((a['count'],c),d,b,28+n+v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',0) or d.itemsize*c,d.itemsize)).copy()
    return g(p['attributes']['POSITION'],3).astype(float),g(p['indices'],1).reshape(-1,3).astype(int)
def carve(file,name,thin,vox,tris,cut=None,rnd=3):
    """an ape's own shape, planed down a little and cut with a chisel"""
    P,F=mesh(file,name);me=bpy.data.meshes.new('c');me.from_pydata(P.tolist(),[],F.tolist());o=bpy.data.objects.new('c',me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    def mod(ty,**k):
        m=o.modifiers.new('m',ty);[setattr(m,a,v) for a,v in k.items()];bpy.ops.object.modifier_apply(modifier='m')
    mod('REMESH',mode='VOXEL',voxel_size=vox);mod('SMOOTH',factor=.5,iterations=rnd);mod('DISPLACE',strength=-thin,mid_level=0);mod('REMESH',mode='VOXEL',voxel_size=vox)
    if cut:
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=cut[0],plane_no=cut[1],clear_outer=True);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(o.data);bm.free()
    n=len(o.data.polygons);mod('DECIMATE',ratio=min(1,tris/n));P=[tuple(v.co) for v in o.data.vertices];F=[tuple(f.vertices) for f in o.data.polygons];bpy.data.objects.remove(o);return P,F
@part('lantern',1)
def _():
    """hangs from y=.17; the light is at 0"""
    lathe('metal',[(.0,-.15),(.082,-.15),(.088,-.14),(.088,-.118),(.07,-.108),(.05,-.1),(.05,-.085),(.0,-.085)],n=16,cap=False);lathe('metal',[(.05,.1),(.088,.108),(.092,.118),(.07,.135),(.045,.148),(.045,.165),(.03,.172),(0,.172)],n=16,cap=False);lathe('metal',[(0,.099),(.05,.1)],n=16,cap=False)
    for i in range(4):a=i*PI/2+PI/4;c,s=math.cos(a),math.sin(a);cyl('metal',(c*.078,-.125,s*.078),(c*.078,.115,s*.078),.006,6)
    for y in(-.04,.045):tube('softmetal',[(.08*math.cos(a),y,.08*math.sin(a)) for a in np.arange(17)*PI/8],.003,4,17)
    tube('softmetal',[(-.05,.15,0),(-.045,.2,0),(0,.225,0),(.045,.2,0),(.05,.15,0)],.004,5,11);cyl('softmetal',(.085,-.13,0),(.115,-.13,0),.006,6);cyl('softmetal',(.115,-.13,0),(.12,-.13,0),.016,10)
    lathe('glowX',[(.03,-.085),(.045,-.05),(.052,0),(.045,.05),(.032,.098)],n=14,cap=False)
for k in range(2):
    @part('crate%d'%k,30+k)
    def _():
        """1.05 outside: any size"""
        h=.49;X('wood',0,.5,0,.95,.95,.95,.3)
        for u in(-1,1):boards('wood',(-h,.03,u*h),(2*h,0,0),(0,.94,0),(0,0,u),.016,5,.012,(.45,.8),nails=(.05,2*h-.05));boards('wood',(u*h,.03,-h),(0,0,2*h),(0,.94,0),(u,0,0),.016,5,.012,(.45,.8))
        boards('wood',(-h,.98,-h),(0,0,2*h),(2*h,0,0),(0,1,0),.02,5,.012,(.6,.95),nails=(.05,.93))
        for u in(-1,1):
            for y in(.06,.94):X('wood',0,y,u*.515,1.05,.11,.03,rr(.8,1.));X('wood',u*.515,y,0,.03,.11,1.0,rr(.8,1.))
            for v in(-1,1):X('wood',v*.465,.5,u*.515,.1,.78,.028,rr(.75,.95));X('wood',u*.515,.5,v*.46,.028,.78,.1,rr(.75,.95))
            beam('wood',(-.4,.13,u*.512),(.4,.87,u*.512),.09,.022,.85)
@part('desk',3)
def _():
    boards('wood',(-.85,.53,-.34),(1.7,0,0),(0,0,.68),(0,1,0),.055,4,.007,(.75,1.05),nails=(.11,1.59))
    for x in(-.74,.74):
        for z in(-.24,.24):X('wood',x,.27,z,.08,.54,.08,.75);bolt('softmetal',(x+(.041 if x>0 else -.041),.47,z),(np.sign(x),0,0),.012)
        X('wood',x,.46,0,.045,.1,.5,.7);X('softwood',x,.16,0,.035,.06,.44,.6)
    for z in(-.26,.26):X('wood',0,.465,z,1.42,.1,.03,.7)
    for s in(-1,1):X('softwood',.3,.44,s*.279,.44,.12,.012,.95);blob('softmetal',(.3,.44,s*.292),(.018,.012,.01),I3,8,5)
@part('radio',4)
def _():
    """.46 wide, its middle at y=0, the front is +z"""
    X('metal',0,0,0,.44,.25,.18);X('wood',0,.135,0,.48,.03,.22,.75);X('wood',0,-.135,0,.48,.02,.21,.7)
    for s in(-1,1):X('wood',s*.23,0,0,.022,.25,.21,.7)
    X('softmetal',0,0,.093,.43,.24,.006,1.7);X('glow0',.1,.06,.098,.19,.055,.004)
    for u in(-1,1):X('softmetal',.1,.06+u*.032,.099,.21,.008,.012,2.2);X('softmetal',.1+u*.1,.06,.099,.008,.07,.012,2.2)
    for i in range(9):X('softmetal',.02+i*.02,.06+(.012 if i%2 else .008),.1015,.0018,.02 if i%2 else .028,.002,.3)
    X('softhazard',.13,.06,.102,.003,.05,.002)
    for x,r in((.03,.024),(.1,.03),(.18,.024)):lathe('softmetal',[(r,0),(r*.96,.014),(r*.8,.02),(0,.02)],(x,-.045,.096),rot(0,PI/2),16,1.,False);X('wax',x,-.045+r*.6,.1172,.003,r*.6,.001)
    lathe('softmetal',[(.076,0),(.076,.006),(.068,.008),(.066,.002),(0,.002)],(-.115,0,.096),rot(0,PI/2),22,1.3,False)
    for i in range(9):y=-.056+i*.014;q=math.sqrt(max(0,.066**2-y*y));X('softrope',-.115,y,.1,2*q,.005,.004,.7)
    tube('softmetal',[(-.18,.14,-.04),(-.25,.42,-.05),(-.32,.72,-.06)],.0045,6);blob('softmetal',(-.32,.725,-.06),(.009,.009,.009),I3,8,5)
    tube('softrope',[(.2,-.09,.1),(.24,-.13,.14),(.3,-.14,.1),(.31,-.137,.02),(.26,-.135,.03)],.005,5,18)
@part('charger',5)
def _():
    """the walkie-talkies stand in it"""
    X('metal',0,.015,0,.4,.03,.12);X('metal',0,.034,-.045,.4,.05,.02)
    for i in range(5):X('softmetal',-.19+i*.095,.035,.01,.008,.03,.09,1.5)
    for i in range(4):cyl('softmetal',(-.145+i*.0955,.03,.057),(-.145+i*.0955,.03,.063),.006,8,2.4)
@part('mug',6)
def _():lathe('metal',[(.034,0),(.04,.004),(.043,.1),(.046,.104),(.04,.104),(.036,.012),(0,.012)],I3[0]*0,I3,18,1.6,False);tube('metal',[(.042,.085,0),(.072,.08,0),(.074,.04,0),(.041,.025,0)],.0055,6,12,1.6);cyl('softrope',(0,.085,0),(0,.088,0),.038,14,.35)
@part('stool',7)
def _():
    """a cut log: r 1, 1 high"""
    f=rr(0,30);skin('bark',[(0,y,0) for y in(0,.25,.5,.75,1.)],lambda i,t,a:.96*(1+.05*math.sin(a*5+f)+(.09 if i==0 else 0)),20,3,2.2,1.,None,.05)
    n=20;P=[(0,1.01,0)]+[(math.cos(j/n*2*PI)*.9,1.01,math.sin(j/n*2*PI)*.9) for j in range(n)]+[(math.cos(j/n*2*PI)*.97*(1+.05*math.sin(j/n*2*PI*5+f)),.985,math.sin(j/n*2*PI)*.97*(1+.05*math.sin(j/n*2*PI*5+f))) for j in range(n)];uv=lambda q:(.5+q[0]*.5,.5+q[2]*.5);F=[(0,1+(j+1)%n,1+j) for j in range(n)]+[(1+j,1+(j+1)%n,n+1+(j+1)%n,n+1+j) for j in range(n)];add('rings',P,F,[[uv(P[i]) for i in q] for q in F],1.)
@part('bag',8)
def _():
    """a sleeping bag, 1.75 long, quilted, with its top turned down and a pillow"""
    f=rr(0,40)
    def g(u,v):
        a=v*PI;x=-.86+1.45*u;w=.335*(1-.25*max(0,.35-u)/.35)*(1-max(0,.05-u)*8);h=(.125+.03*math.sin(u*3))*(1-max(0,.05-u)*9);q=abs(math.sin((u*7+.15*math.cos(a))*PI))**.45;h*=.72+.28*q;return(x,.008+math.sin(a)**.7*h*(1+.1*noise(u*7+f,v*4)),-math.cos(a)*w*(1+.03*noise(u*9,v*3+f)))
    nu,nv=70,18;P=[g(i/nu,j/nv) for i in range(nu+1) for j in range(nv+1)];add('cloth',P,[(i*(nv+1)+j,i*(nv+1)+j+1,(i+1)*(nv+1)+j+1,(i+1)*(nv+1)+j) for i in range(nu) for j in range(nv)],None,.85)
    P=[];m=10
    for i in range(m+1):
        for j in range(nv+1):
            t=i/m;x,y,z=g(1-.16*t,j/nv);P.append((x+.03*math.sin(t*PI),y+.012+.028*math.sin(t*PI)**.6,z*1.02))
    add('wax',P,[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(m) for j in range(nv)],None,.5)
    tube('softmetal',[g(u/20,.86) for u in range(2,19)],.004,4)
    blob('wax',(.86,.075,0),(.17,.075,.27),rot(.1),26,14,.75,.5,lambda d:1+.08*noise(d[0]*3+f,d[1]*3,d[2]*4))
@part('hatch',9)
def _():
    W=1.12
    boards('wood',(-W/2,.075,-W/2+.01),(W,0,0),(0,0,W-.02),(0,1,0),.055,5,.05,(.6,.85),nails=(.2,.92))
    for s in(-1,1):
        X('wood',0,.07,s*(W/2+.06),W+.26,.13,.12,.8);X('wood',s*(W/2+.06),.07,0,.12,.13,W,.8);X('metal',s*.36,.136,0,.075,.012,W-.06)
        for i in range(5):bolt('softmetal',(s*.36,.142,-.44+i*.22),(0,1,0),.016,1.7)
        cyl('metal',(s*.36-.045,.142,-W/2-.0),(s*.36+.045,.142,-W/2-.0),.02,10)
        tube('metal',[(s*.36+.0,.14,.16),(s*.36,.2,.17),(s*.36,.21,.22),(s*.36,.2,.27),(s*.36,.14,.28)],.011,8,14)
    n=17
    for i in range(n): # the chain: real links, each through the next
        t=(i-8)*.074;c=V(t*.8,.17+.01*math.cos(i*2)+.03*(1-abs(i-8)/8),t*.62);d=unit(V(.8,0,.62));v=V(0,1,0) if i%2 else np.cross(d,V(0,1,0));tube('softmetal',[c+d*math.cos(a)*(.052 if abs(math.cos(a))>.5 else .04)+v*math.sin(a)*.026 for a in np.arange(13)*PI/6],.0085,6,18,1.5)
    X('metal',.02,.225,.05,.12,.045,.1,1.5,rot(.5));tube('softmetal',[(-.02,.23,.0),(-.05,.235,-.07),(-.0,.24,-.1),(.05,.235,-.07),(.06,.23,-.02)],.01,7,14,1.9);cyl('softrope',(.02,.248,.06),(.02,.2495,.06),.012,10,.2)
@part('picnic',10)
def _():
    boards('wood',(-1.05,.755,-.42),(2.1,0,0),(0,0,.84),(0,1,0),.05,5,.012,(.75,1.05),nails=(.25,.33,1.77,1.85))
    for s in(-1,1):
        boards('wood',(-1.05,.425,s*.78-.17),(2.1,0,0),(0,0,.34),(0,1,0),.05,2,.012,(.75,1.05),nails=(.3,1.8))
        for x in(-.75,.75):beam('wood',(x,.755,s*.12),(x,.0,s*.75),.09,.05,.75);bolt('softmetal',(x+.03*np.sign(x),.42,s*.4),(np.sign(x),0,0),.018,1.6);bolt('softmetal',(x+.03*np.sign(x),.69,s*.17),(np.sign(x),0,0),.018,1.6)
    for x in(-.75,.75):X('wood',x-.05*np.sign(x),.4,0,.05,.09,1.78,.75);X('wood',x-.05*np.sign(x),.72,0,.05,.07,.78,.75);beam('wood',(x*.93,.4,0),(x*.35,.735,0),.07,.045,.7)
    for a in range(3):beam('softwood',(.2+a*.05,.8055,-.1),(.23+a*.05,.8055,.06),.006,.002,.25)
@part('step',11)
def _():
    """one tread of the stair up the wall: 1.0 out from the wall (x), .74 along it, its bracket and two irons"""
    boards('wood',(-.5,-.045,-.37),(1.,0,0),(0,0,.74),(0,1,0),.09,2,.01,(.8,1.05),nails=(.2,.8))
    X('softwood',.05,-.075,0,.8,.06,.09,.7)
    for s in(-1,1):tube('softmetal',[(.42,-.05,s*.25),(.2,-.05,s*.25)],.008,6)
# ---------- the shop's dummies ----------
def wooden(P,F,ax=1,tint=.85,s=.8):
    """turned wood: the grain runs along ax and the picture is wrapped round it"""
    P=np.array(P);a,b=[(1,2),(2,0),(0,1)][ax];c=P.mean(0);an=np.arctan2(P[:,b]-c[b],P[:,a]-c[a]);U=[]
    for f in F:
        q=an[list(f)];q=np.where(q-q[0]>PI,q-2*PI,np.where(q-q[0]<-PI,q+2*PI,q));U.append(np.stack([P[list(f),ax]/s,q*.13/s],1))
    add('wood',P,F,U,tint)
@part('bust',20)
def _():
    P,F=carve('ape.glb','head',.012,.009,1700,((0,-.17,0),(0,-1,0)),9);wooden(P,F);lathe('wood',[(.055,-.27),(.05,-.22),(.062,-.165)],(0,0,.07),I3,16,.65,False);lathe('wood',[(.115,-.303),(.118,-.29),(.105,-.278),(.06,-.268),(0,-.268)],(0,0,.07),I3,22,.6,False)
@part('torso',21)
def _():
    P,F=carve('ape.glb','torso',.016,.017,1500,((0,-.6,0),(0,-1,0)),14);wooden(P,F);lathe('wood',[(.05,.03),(.047,.09),(.055,.1),(.035,.125),(0,.13)],(0,0,.03),I3,14,.7,False)
    cyl('metal',(0,-.97,.03),(0,-.58,.03),.02,10);lathe('metal',[(.05,-.61),(.05,-.595),(.02,-.59)],(0,0,.03),I3,14,1.,False);lathe('wood',[(.2,-.98),(.205,-.965),(.19,-.945),(.05,-.93),(0,-.93)],(0,0,.03),I3,24,.65,False);tube('softmetal',[(.02,-.8,.03),(.06,-.8,.03)],.006,6)
@part('palm',22)
def _():
    P,F=carve('hand.glb','hand',.002,.0035,1500,((0,0,.105),(0,0,1)),4);wooden(P,F,2,.85,.5);tube('wood',[(0,-.02,.07),(0,-.12,.07)],.018,10,2,.7)
# ---------- what lies about on the shelves ----------
@part('jar0',30)
def _():lathe('wax',[(.044,0),(.05,.006),(.05,.1),(.04,.118),(.036,.124)],n=16,tint=.55,cap=False);lathe('metal',[(.04,.12),(.041,.14),(.036,.144),(0,.144)],n=16,tint=1.3,cap=False);tube('softrope',[(.052*math.cos(a),.09,.052*math.sin(a)) for a in np.arange(17)*PI/8],.003,4,17)
@part('jar1',31)
def _():
    lathe('metal',[(.045,0),(.049,.004),(.049,.014),(.046,.02),(.046,.045),(.048,.05),(.046,.055),(.046,.1),(.049,.105),(.049,.116),(.043,.112),(0,.112)],n=18,tint=1.4,cap=False);lathe('hazard',[(.0468,.026),(.0468,.088)],n=18,tint=.7,cap=False)
@part('jar2',32)
def _():lathe('wax',[(.033,0),(.036,.005),(.036,.1),(.03,.125),(.013,.15),(.012,.185),(.016,.187),(.016,.197),(.012,.2),(0,.2)],n=14,tint=.35,cap=False);lathe('rope',[(.0125,.198),(.012,.214),(0,.215)],n=10,cap=False);X('softwax',0,.06,-.0355,.045,.05,.003,1.)
@part('books',33)
def _():
    y=0
    for i in range(4):
        h,w,d=rr(.025,.045),rr(.13,.17),rr(.19,.23);r=rot(rr(-.3,.3));c=rr(.4,1.);X('cloth',0,y+.003,0,w,.006,d,c,r);X('cloth',0,y+h-.003,0,w,.006,d,c,r);X('softwax',.004,y+h/2,0,w-.014,h-.012,d-.012,rr(.6,.8),r);box('cloth',V(0,y+h/2,0)+r@V(-w/2+.003,0,0),(.006,h,d),r,c);y+=h
@part('box',34)
def _():
    X('wood',0,.09,0,.22,.18,.18,.4)
    for s in(-1,1):boards('wood',(-.12,.0,s*.09),(.24,0,0),(0,.19,0),(0,0,s),.01,2,.006,(.5,.8));X('wood',s*.115,.095,0,.01,.19,.18,.6);tube('softrope',[(s*.121,.14,-.03),(s*.135,.11,0),(s*.121,.14,.03)],.005,5,8)
    X('softmetal',0,.125,.103,.05,.03,.004,1.8)
done()
