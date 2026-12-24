"""Builds the sandbox's monkeys with Blender: python body.py  ->  ../../body.glb and body_lite.glb   (pip install bpy==5.3.1 scipy pillow; about four minutes)
Vertex COLOR_0: red = bare skin (not tinted by the fur colour), alpha = layer: 1 outside, .875 fat, .75 muscle, .5 bone, .25 organ, 0 never holed (eyes, stumps).
_SEG = body part, what it is (0 fur 1 shirt 2 shorts 3 hair tuft), how far it hangs (0-255 = 0-.4 m), which torn end it belongs to (0 none; 1-18 two a joint; 19 spilled guts)."""
import sys,os,pickle,subprocess,json,struct,io
sys.dont_write_bytecode=True;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);TMP=os.environ.get('BODY_TMP','/tmp/ravine_body');os.makedirs(TMP,exist_ok=True)
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
from sculpt import *
from scipy.spatial import cKDTree
QUICK='quick' in sys.argv
def dump(o):
    me=o.data;return pts(o),[tuple(p.vertices) for p in me.polygons]
def save(n,d):pickle.dump(d,open(f'{TMP}/{n}.pkl','wb'),-1)
def load(n):return pickle.load(open(f'{TMP}/{n}.pkl','rb'))
LO,HI=V(-.9,-.02,-.24),V(.9,1.5,.28)
# ========== part 1: sculpting, in three processes ==========
def part_skin():
    P,F=net(body,LO,HI,.0042);t,s=clothes();save('skin',dict(skin=(P,F.tolist()),shirt=dump(t),shorts=dump(s)))
def tuck(P,k):
    d=body(*P.T);b=d>-k;P=P.copy();P[b]=onto(P[b],body,-k,4);return P # nothing may poke out through thin skin, such as the ears
def part_muscle():
    o,K=flesh();P,F=net(lambda x,y,z:body(x,y,z)+.0062,LO,HI,.0105);P=tuck(P,.0045);m=dump(o);save('muscle',dict(muscle=(tuck(m[0],.0085),m[1]),fat=(P,F.tolist()),K=K))
def part_inside():
    B=[];O=[]
    for n,f,b,S,k in skeleton():P,F=net(f,*b,S);B.append((n,P,F.tolist(),k))
    for n,f,b,S,k in organs():P,F=net(f,*b,S);O.append((n,P,F.tolist(),k))
    P,F=net(shift(brainF,HO),V(-.08,HY-.04,HZ-.04),V(.08,HY+.15,HZ+.18),.0040);O.append(('brain',P,F.tolist(),2))
    v,f=tube(spline(gutpath(),760),.0108,sides=9);O.append(('gut',v,f,0));c=spline(COLON,110);w=.0178+.0034*np.abs(np.sin(np.linspace(0,46,110)));v,f=tube(c,w,sides=12);O.append(('colon',v,f,0));save('inside',(B,O))
if len(sys.argv)>1 and sys.argv[1].startswith('part_'):globals()[sys.argv[1]]();log(sys.argv[1]);sys.exit()
if 'keep' not in sys.argv:
    W=[subprocess.Popen([sys.executable,__file__,p]) for p in('part_skin','part_muscle','part_inside')]
    assert not any([w.wait() for w in W])
D=load('skin');M=load('muscle');BN,OG=load('inside');log('sculpted')
OB=[];HIGH={}
def item(o,group,layer,near_,lite,**k):
    o['g']=0;OB.append(dict(o=o,group=group,layer=layer,near=near_,lite=lite,seg=None,kind=0,cut=None,scale=1.,ao=None,**{}));OB[-1].update(k);return OB[-1]
# ---------- outside ----------
hs=mesh('skin_hi',*D['skin']);HIGH['skin']=hs;ls=thin(copy(hs,'skin'),17000);P=pts(ls)
def under(P):return np.maximum(shirtK(*P.T)+.035,-9)<0
kill=under(P)&(P[:,1]>.6)|((shortsK(*P.T)<-.035)&(P[:,1]<.62)&(np.abs(P[:,0])<.3))|((P[:,1]>.55)&(P[:,1]<.65)&(np.abs(P[:,0])<.25));bm=bmesh.new();bm.from_mesh(ls.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(kill)[0]],context='VERTS');bm.to_mesh(ls.data);bm.free();ls.data.update();log('skin tris',tris(ls))
item(ls,'out',1,None,.33)
for n,a,b,k in(('shirt',5200,.34,1),('shorts',2400,.36,2)):HIGH[n]=mesh(n+'_hi',*D[n]);item(thin(copy(HIGH[n],n),a),'out',1,None,b,kind=k)
rims={n:None for n in('shirt','shorts')}
for n in rims:
    P,F=D[n];e=np.sort(np.array([(f[a],f[(a+1)%4]) for f in F for a in range(4)]),1);q,c=np.unique(e,axis=0,return_counts=True);rims[n]=cKDTree(P[np.unique(q[c==1])])
eP=[];eF=[]
for s in(1,-1):
    A,B_=9,16;b=len(eP);c=V(s*EYE[0],HY+EYE[1],HZ+EYE[2])
    for i in range(A+1):
        for j in range(B_):t=i/A*2.3+1e-3;a=j/B_*2*np.pi;eP.append(c+ER*V(np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),-np.cos(t)))
    for i in range(A):
        for j in range(B_):k=(j+1)%B_;eF.append((b+i*B_+k,b+(i+1)*B_+k,b+(i+1)*B_+j,b+i*B_+j))
item(mesh('eyes',np.array(eP),eF),'out',0,None,.4,seg=2,scale=2.4)
# ---------- inside ----------
item(thin(mesh('fat',*M['fat']),4200),'in',.875,None,.4,scale=.62);HIGH['muscle']=mesh('muscle_hi',*M['muscle']);item(thin(copy(HIGH['muscle'],'muscle'),21000),'in',.75,None,.34)
bt=sum(len(f) for _,_,f,_ in BN);ot=sum(len(f) for _,_,f,_ in OG)
for n,p,f,k in BN:
    o=mesh('b_'+n,p,f);r=dict(skull=2600,teeth=900,ribs=3300,girdle=1100,spineA=750,spineB=1500,pelvis=800,forearm=1150,shin=1000).get(n,420);item(thin(o,r),'in',.5,None,.36,seg=k,scale=1.35 if n in('skull','teeth') else .95)
for n,p,f,k in OG:
    o=mesh('o_'+n,p,f);r=dict(gut=4600,brain=2000,colon=1300,heart=1300,lungL=850,lungR=850,liver=800,aorta=620,vein=620,trachea=420).get(n,300);item(thin(o,r),'in',.25,None,.36,seg=k,scale=1.2)
# ---------- torn ends: what you see where a limb came off, on the body and on the limb ----------
CUTS={2:('head',1,2,V(0,1,-.12)),3:('uaL',1,3,AD),4:('faL',3,4,AD),5:('uaR',1,5,mir(AD)),6:('faR',5,6,mir(AD)),7:('thL',0,7,V(.05,-1,0)),8:('shL',7,8,V(0,-1,.02)),9:('thR',0,9,V(-.05,-1,0)),10:('shR',9,10,V(0,-1,.02))};CAPS=[]
def torn(g,side):
    b,pa,ch,u=CUTS[g];u=unit(u);c=J[b]+(u*.045 if g in(3,5) else u*.012 if g in(7,9) else u*.0);seg=(pa,ch)[side];d=u if side==0 else -u;e=unit(np.cross(d,V(0,0,1) if abs(d[2])<.8 else V(1,0,0)));h=np.cross(d,e);n=26;a=np.arange(n)/n*2*np.pi;di=np.cos(a)[:,None]*e+np.sin(a)[:,None]*h;R=np.zeros(n)
    for r in np.arange(.01,.14,.0025):R=np.where((R==0)&(body(*(c+di*r).T)>-.004),r,R)
    R=np.where(R==0,.075,R);R=np.minimum(R,np.median(R)*1.35);R=(np.roll(R,1)+np.roll(R,-1)+2*R)/4;rb={2:.021,3:.016,5:.016,7:.02,9:.02,8:.0165,10:.0165}.get(g,.0125);bz=V(0,0,0) if g!=2 else V(0,0,.028);rg=np.random.default_rng(g*2+side);jag=np.convolve(np.r_[*[rg.random(n)]*3],[.25,.5,.25],'same')[n:2*n]
    rings=[(0,.016),(.55*rb,.0155),(rb,.021+.006*jag),(rb*1.08,-.002)];Q=[]
    for i,(r,z) in enumerate(rings):Q.append(c+bz+di*r+d*np.broadcast_to(z,n)[:,None])
    for k,f in enumerate((.42,.56,.7,.82,.9,.96,1.0)):
        w=rg.random(n)-.5;z=(.004+.012*np.sin(k*1.4+1)*.6+w*.010) if k<4 else (.003+w*.004 if k<6 else .006*jag-.002);r=np.maximum(R*f,rb*1.25+.002*k);Q.append(c+bz*max(0,1-f)+di*r[:,None]+d*np.broadcast_to(z,n)[:,None])
    Q=np.concatenate(Q);F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(Q)//n-1) for j in range(n)]
    nm=np.cross(Q[F[-n][1]]-Q[F[-n][0]],Q[F[-n][3]]-Q[F[-n][0]])
    if nm@d<0:F=[f[::-1] for f in F]
    o=mesh('cap',Q,F);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(o.data);bm.free();CAPS.append((c,d,e,h,R,rb,bz,g));it=item(o,'in',0,None,.42,seg=seg,cut=(g-2)*2+1+side,scale=.95);it['cap']=len(CAPS)-1
for g in CUTS:
    for s in(0,1):torn(g,s)
# ---------- guts hanging out of an open belly ----------
sp=[];r=np.random.default_rng(5)
for k,(x0,x1,dr) in enumerate(((-.045,.03,.17),(.0,.06,.26),(-.06,.0,.31),(-.02,.045,.10),(-.05,.05,.055))):
    t=np.linspace(0,1,46);arc=np.sin(t*np.pi)**.8;sp.append((np.stack([mix(x0,x1,t)+.012*np.sin(t*17+k)*arc,np.full(46,.655-.012*k),-.108-.024*arc-.011*(k%3)+.009*np.cos(t*21+k)*arc],1),dr*arc))
SPV=[];SPF=[];SPD=[];n=0
for c,dr in sp:
    q=c.copy();q[:,1]-=dr;v,f=tube(q,.0106+.0009*np.sin(np.arange(46)*1.9),sides=8);SPV.append(v);SPD.append(np.repeat(dr,8));SPF+=[tuple(i+n for i in x) for x in f];n+=len(v)
SPV=np.concatenate(SPV);SPD=cKDTree(SPV),np.concatenate(SPD);item(mesh('spill',SPV,SPF),'in',0,None,.42,seg=0,cut=19,scale=1.1)
# ---------- chunks ----------
def lump(o,f):P,F=net(f,V(-.05,-.05,-.05),V(.05,.05,.05),.0045);return mesh(o,P+V(0,3,0),F)
it=item(thin(lump('bit0',lambda x,y,z:ell((0,0,0),(.03,.018,.021))(x,y,z)-.009*fbm(x*45,y*18,z*45)),190),'in',0,None,.6);it['bit']=0
it=item(thin(lump('bit1',lambda x,y,z:np.maximum(uni([cap((-.03,0,0),(.03,.004,0),.0085,.007),ell((-.032,0,0),(.0125,.012,.011))],.006)(x,y,z),x*.8+y-.022+.006*noise(x*200,y*200,z*200))),150),'in',0,None,.6);it['bit']=1
v,f=tube(spline([V(-.04,3,0),V(-.018,3.018,.01),V(.0,3.0,-.012),V(.012,2.984,.008),V(.036,3.002,0)],26),.0105,sides=8);it=item(mesh('bit2',v,f),'in',0,None,.6);it['bit']=2
log('low models','out',sum(tris(i['o']) for i in OB if i['group']=='out'),'in',sum(tris(i['o']) for i in OB if i['group']=='in'))
# ========== part 2: unwrap ==========
from bpy_extras.mesh_utils import mesh_linked_uv_islands
def pick(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
STRIP=.94
for grp in('out','in'):
    L=[i for i in OB if i['group']==grp]
    for i in L:
        o=i['o'];pick([o]);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(84),island_margin=0,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT');me=o.data;uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].uv.foreach_get('vector',uv);uv=uv.reshape(-1,2);P=pts(o)
        for isl in mesh_linked_uv_islands(me):
            l=[k for p in isl for k in me.polygons[p].loop_indices];a3=sum(me.polygons[p].area for p in isl);a2=0
            for p in isl:
                q=uv[list(me.polygons[p].loop_indices)];x,y=q.T;a2+=abs((x*np.roll(y,-1)-y*np.roll(x,-1)).sum())/2
            c=P[[me.loops[k].vertex_index for k in l]].mean(0);s=i['scale'];
            if o.name.startswith('skin'):s*=1.75 if c[1]>1.12 else 1.15 if abs(c[0])>.62 else 1
            uv[l]*=s*math.sqrt(a3/max(a2,1e-12))
        me.uv_layers[0].uv.foreach_set('vector',uv.ravel())
    pick([i['o'] for i in L]);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0014,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
    if grp=='out':
        for i in L:u=i['o'].data.uv_layers[0].uv;q=np.empty(len(u)*2,np.float32);u.foreach_get('vector',q);q[1::2]*=STRIP;u.foreach_set('vector',q)
log('unwrapped')
# ========== part 3: bake shape, shade and fine surface; then paint every pixel by where it is on the body ==========
N_=1024 if QUICK else 2048;sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=6 if QUICK else 24;sc.cycles.use_denoising=False;sc.render.bake.margin=0;w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.05
im=bpy.data.images.new('b',N_,N_,float_buffer=True,is_data=True);mt=bpy.data.materials.new('m');mt.use_nodes=True;nd=mt.node_tree.nodes.new('ShaderNodeTexImage');nd.image=im;mt.node_tree.nodes.active=nd
for i in OB:i['o'].data.materials.clear();i['o'].data.materials.append(mt)
def grab():
    a=np.empty(N_*N_*4,np.float32);im.pixels.foreach_get(a);return a.reshape(N_,N_,4)
def show(L):
    S=set(o.name for o in L)
    for o in bpy.context.scene.objects:o.hide_render=o.name not in S
SMP=sc.cycles.samples
def bake(ty,**k):sc.cycles.samples=SMP if ty=='AO' else 1;bpy.ops.object.bake(type=ty,use_clear=True,margin=0,**k) # Blender adds positions up over the samples, so one only
VOR=np.random.default_rng(11)
def cells(P,s):
    """distance to the edge between random cells of size s, 0 at the edge"""
    lo=P.min(0)-s;n=int(np.prod((P.max(0)-lo)/s+2)*1.2);pt=lo+VOR.random((min(n,900000),3))*(P.max(0)-lo+s);d,_=cKDTree(pt).query(P,2,workers=-1);return (d[:,1]-d[:,0])/s
def strands(P,F,k=420,step=.0011,n=9):
    a=0
    for i in range(-n,n+1):q=P+F*(i*step);a=a+noise(*(q*k).T)+.6*noise(*(q*k*.45+9).T)
    return cl(.5+a/(2*n+1)*2.1)
def veins(P,s,w=.10):
    q=P*s;o=.35*np.stack([noise(*(q*1.3+k).T) for k in(0,31,77)],1);a=np.abs(noise(*(q+o).T));b=np.abs(noise(*((q+o)*2.6+5).T));return np.maximum(ss(w,w*.25,a),.6*ss(w*1.4,w*.3,b)*ss(.5,.1,a))
def C(*c):return np.array(c)[None]
def lerp(a,b,t):return a+(b-a)*t[:,None]
KT=cKDTree(M['K'][:,:3])
def paint(i,P):
    """colour (0-1, light) and height in metres for points on part i"""
    n=i['o'].name;N=lambda k,o=0:noise(*(P*k+o).T)
    if n=='skin':
        b=bald(P);s=strands(P,flow(P));clump=strands(P,flow(P),130,.0025,7);y=P[:,1]-HY;z=P[:,2]-HZ;l=np.abs(P[:,0]);face=(P[:,1]>1.1);m=np.abs(y-_mY(P[:,0]))
        fur=C(1,.97,.93)*((.26+.50*s**1.2)*(.62+.6*clump))[:,None];pore=N(520)*.5+N(260,3)*.5;sk=C(.118,.080,.064)*(1+.22*pore+.25*N(45)+.2*N(14,8))[:,None];sk=lerp(sk,C(.185,.098,.082),face*ss(.016,.005,m)*ss(.055,.04,l)*(z<-.05)*.8);sk=lerp(sk,C(.055,.037,.031),face*np.exp(-((l-EYE[0])/.021)**2-((y-.006)/.013)**2)*.65);pal=(P[:,1]<1.0)*b;sk=lerp(sk,C(.150,.102,.083),pal*.7);cr=ss(.10,.0,np.abs(N(95,40)))*.5+ss(.12,0,np.abs(N(210,4)))*.4;sk=sk*(1-.38*cr*(1-.4*face))[:,None]
        return lerp(fur,sk,b),(1-b)*(.0011*s+.0016*clump)+b*(.00010*pore-.00032*cr)
    if n in('shirt','shorts'):
        d=rims[n].query(P,workers=-1)[0];st=np.exp(-((d-.0135)/.0011)**2)+(np.exp(-((d-.0165)/.0011)**2) if n=='shirt' else 0);hem=ss(.0155,.0145,d);f=N(700)*.5+N(300,2)*.5;w=N(22)*.5+N(60,7)*.5;v=.80+.07*f+.10*w-.34*st-.05*hem
        if n=='shorts':v=v*(.92+.10*np.sign(np.sin((P[:,0]+P[:,1]*.6+P[:,2])*2600)))-.25*np.exp(-((np.abs(P[:,0])-.0)/.0015)**2)*(P[:,2]<0)
        return np.repeat(v[:,None],3,1)*C(1,.995,.985),.00055*hem-.0006*st+.00012*f
    if n=='eyes':
        c=np.where(P[:,:1]>0,1,-1)*C(EYE[0],0,0)+C(0,HY+EYE[1],HZ+EYE[2]);q=(P-c)/ER;a=np.arccos(cl(-q[:,2],-1,1));th=np.arctan2(q[:,1],q[:,0]);f=.5+.5*np.sin(th*46+3*np.sin(th*9));o=lerp(C(.62,.55,.47)*np.ones((len(P),1)),C(.5,.14,.09),veins(P,260)*ss(.8,1.4,a)*.7);o=lerp(o,C(.27,.115,.03)*(.7+.9*f)[:,None],ss(.74,.70,a));o=lerp(o,C(.05,.025,.012)+0*o,ss(.6,.70,a)*ss(.78,.72,a)*.9);return lerp(o,C(.004,.003,.003)+0*o,ss(.33,.29,a)),0*a
    if n=='fat':v=cells(P,.0062);f=N(60);c=C(.46,.25,.105)*(.72+.42*ss(0,.35,v)+.12*f)[:,None];return lerp(c,C(.40,.04,.025),cl(veins(P,48)*.75+ss(.1,.7,N(30,5))*.55)),.0011*ss(0,.5,v)
    if n=='muscle':
        d,k=KT.query(P,workers=-1);T=M['K'][k,3:6];ten=M['K'][k,7]*ss(.02,.012,d);s=strands(P,T,520,.0012,8);b=strands(P,T,170,.003,6);c=lerp(C(.215,.018,.014)+0*P,C(.56,.10,.07),s*.65+b*.35);c=lerp(c,C(.72,.52,.42),ss(.72,.95,s*b*1.5)*.45);c=lerp(c,C(.70,.57,.45)*(.75+.4*s)[:,None],cl(ten+.0));fa=ss(.017,.026,d);c=lerp(c,C(.42,.13,.10)*(1+.3*N(80))[:,None],fa*.8);c=lerp(c,C(.10,.015,.05),veins(P,30,.05)*.55);return c,.0011*s+.0011*b
    if n.startswith('b_'):
        f=N(38)*.5+N(110,5)*.5;p=ss(.35,.62,N(330))*ss(-.1,.3,N(40,9));c=C(.80,.69,.49)*(1+.13*f)[:,None];c=lerp(c,C(.50,.32,.17),ss(.15,.75,N(26,3))*.5);c=lerp(c,C(.16,.07,.04),p*.7);w=0
        if n=='b_ribs':w=ss(-.012,-.03,P[:,2])
        if n in('b_humerus','b_femur','b_forearm','b_shin'):
            j=np.stack([*J.values(),WR,mir(WR),AN,mir(AN)]);w=ss(.034,.022,cKDTree(j).query(P)[0])*.8
        if n[:7]=='b_spine':w=ss(.4,.9,np.sin((P[:,1]-.555)/.0322*2*np.pi+np.pi))*(P[:,2]<.09+0*P[:,2])*.8
        c=lerp(c,C(.62,.56,.45)*(1+.08*f)[:,None],w*np.ones(len(P)))
        if n=='b_teeth':c=C(.80,.72,.52)*(1+.1*f)[:,None];c=lerp(c,C(.36,.19,.07),ss(.0,.5,N(140))*.6)
        return c,.0002*f-.0009*p
    g=n[2:] if n[:2]=='o_' else n
    if n[:3]=='cap':
        c,d,e,h,R,rb,bz,gg=CAPS[i['cap']];q=P-c;x,y,z=q@e,q@h,q@d;a=np.arctan2(y,x)%(2*np.pi);Ra=np.interp(a,np.arange(27)/26*2*np.pi,np.r_[R,R[0]]);r=np.hypot(x,y)/Ra;x2,y2=(q-bz)@e,(q-bz)@h;rr=np.hypot(x2,y2);v=cells(np.stack([x,y,0*x],1),.013);fi=cells(np.stack([x,y,0*x],1),.0032);co=lerp(C(.24,.018,.014)+0*P,C(.60,.105,.075),fi*.8+.2*N(60));co=lerp(co,C(.70,.46,.36),ss(.10,.02,v)*.75);co=lerp(co,C(.46,.26,.11)*(1+.2*N(150))[:,None],ss(.80,.86,r));co=lerp(co,C(.30,.10,.07),ss(.95,.985,r));bo=ss(rb*1.16,rb*1.06,rr);co=lerp(co,C(.80,.70,.50)*(1+.1*N(200))[:,None],bo);ma=ss(rb*.74,rb*.62,rr);co=lerp(co,C(.42,.06,.035)*(1+.5*N(420))[:,None],ma)
        ves=[(.42,.5,.0045,0),(.42,-.45,.0052,1),(-.5,.2,.003,0)]+([(0,0,0,0)] if gg!=2 else []);
        for vx,vy,vr,bl in ves:
            if not vr:continue
            k=np.hypot(x-vx*np.median(R),y-vy*np.median(R));co=lerp(co,C(.30,.05,.10) if bl else C(.66,.20,.15),ss(vr*1.25,vr*1.05,k));co=lerp(co,C(.03,.002,.002),ss(vr*.7,vr*.5,k))
        if gg==2:
            co=lerp(co,C(.78,.74,.62),ss(rb*.42,rb*.36,rr));tq=c+V(0,0,-.03);k=np.hypot((P-tq)@e,(P-tq)@h);co=lerp(co,C(.70,.62,.58),ss(.0155,.014,k));co=lerp(co,C(.05,.006,.005),ss(.0105,.009,k))
        return co,.0016*ss(0,.4,v)*(1-bo)+.0006*fi
    base=dict(lungL=(.66,.29,.27),lungR=(.66,.29,.27),heart=(.40,.035,.028),aorta=(.62,.12,.085),vein=(.17,.06,.13),trachea=(.72,.56,.50),liver=(.215,.034,.024),gall=(.16,.21,.035),stomach=(.72,.37,.28),spleen=(.21,.03,.06),kidneys=(.30,.055,.04),bladder=(.72,.47,.36),brain=(.68,.44,.38),gut=(.74,.375,.285),colon=(.63,.30,.21),spill=(.74,.36,.27),bit0=(.34,.035,.026),bit1=(.80,.69,.49),bit2=(.72,.35,.27))[g]
    f=N(34)*.5+N(120,3)*.5;c=C(*base)*(1+.20*f)[:,None];h=.00022*f
    if g[:4]=='lung':v=cells(P,.0088);c=lerp(c,C(.24,.10,.11),ss(.09,.0,v)*.6);c=lerp(c,C(.40,.10,.09),ss(.1,.8,N(22,6))*.6);h=h+.0006*ss(0,.4,v)
    elif g=='heart':w=cl(ss(.12,.5,N(42,8))*.75);c=lerp(c,C(.78,.56,.24),w);c=lerp(c,C(.60,.10,.07),veins(P,62)*.8);h=h+.0007*w
    elif g=='brain':
        q=(P-V(*HO)).T;w=3.2*fbm(*(q*26),2);s=np.exp(-(np.sin(q[0]*95+w*2.2)*np.sin(q[1]*85+q[2]*70+w*2.4)/.34)**2);c=lerp(c,C(.36,.10,.09),s*.85);c=lerp(c,C(.50,.04,.04),veins(P,55)*.8);h=h-.0008*s
    elif g in('gut','spill','bit2','stomach','colon','bladder'):
        v=veins(P,58 if g!='stomach' else 34,.13);c=lerp(c,C(.50,.055,.05),v*.72);c=lerp(c,C(.85,.60,.34),ss(.25,.7,N(30,12))*.55);c=lerp(c,C(.45,.12,.12),ss(.2,.8,N(17,2))*.45);h=h+.0004*v
    elif g in('liver','spleen','kidneys'):c=c*(1+.18*N(420))[:,None];c=lerp(c,C(.36,.09,.06),ss(.3,.8,N(18))*.4);h=h+.0001*N(300)
    elif g=='bit0':s=noise(P[:,0]*60,P[:,1]*520,P[:,2]*520);c=lerp(c,C(.60,.13,.09),cl(s*.8+.2));c=lerp(c,C(.80,.55,.25),ss(.25,.55,N(55,4))*.8);h=h+.0010*s
    elif g=='bit1':c=lerp(c,C(.42,.05,.03),ss(.0,.5,N(48,4))*.8)
    elif g=='trachea':c=lerp(c,C(.50,.16,.14),ss(-.2,-.8,np.sin(P[:,1]*850))*.8)
    else:c=lerp(c,C(.75,.45,.25),ss(.3,.7,N(60))*.4)
    return c,h
_mY=lambda x:-.0615-.0035*cl(np.abs(x)/.045)**2+.0022*np.cos(x*70)
from scipy.ndimage import distance_transform_edt,gaussian_filter
sheets=[]
for grp in('out','in'):
    L=[i for i in OB if i['group']==grp];col=np.zeros((N_,N_,3),np.float32);nor=np.zeros((N_,N_,3),np.float32);nor[...,2]=1;done=np.zeros((N_,N_),bool)
    # the shade in the folds: outside parts shade each other; bones and organs only themselves
    ao=np.ones((N_,N_),np.float32)
    for S in([L] if grp=='out' else [[i for i in L if i['o'].name=='muscle'],[i for i in L if i['layer'] in(.5,.25) and i['o'].name!='o_brain'],[i for i in L if i['layer']==0 or i['o'].name in('fat','o_brain')]]):
        show([i['o'] for i in S]);pick([i['o'] for i in S]);bake('AO');a=grab();k=a[...,3]>.5;ao[k]=a[...,0][k]
    log(grp,'shade')
    for i in L:
        o=i['o'];show([o]);pick([o]);bake('POSITION');a=grab();k=a[...,3]>.5
        if not k.any():log('EMPTY',o.name);continue
        pos=a[...,:3].astype(float);p=pos[k]
        q=pts(o);assert (np.abs(p.min(0)-q.min(0))<.03).all() and (np.abs(p.max(0)-q.max(0))<.03).all(),'positions are off: '+o.name
        if o.name in HIGH:
            hi=HIGH[o.name];show([o,hi]);pick([o]);hi.select_set(True);bpy.context.view_layer.objects.active=o;bake('NORMAL',use_selected_to_active=True,cage_extrusion=.006,max_ray_distance=.014);b=grab();q=b[...,:3]*2-1;ok=k&(b[...,3]>.5)&(q[...,2]>.2);nor[ok]=q[ok]
        c,h=paint(i,p);H=np.zeros((N_,N_));H[k]=h;kk=k&np.roll(k,-1,1)&np.roll(k,1,1)&np.roll(k,-1,0)&np.roll(k,1,0)
        du=np.linalg.norm(np.roll(pos,-1,1)-np.roll(pos,1,1),axis=2)+1e-5;dv=np.linalg.norm(np.roll(pos,-1,0)-np.roll(pos,1,0),axis=2)+1e-5;gx=np.where(kk,(np.roll(H,-1,1)-np.roll(H,1,1))/du,0);gy=np.where(kk,(np.roll(H,-1,0)-np.roll(H,1,0))/dv,0);nor[...,0]-=np.clip(gx,-1.6,1.6);nor[...,1]-=np.clip(gy,-1.6,1.6)
        s=ao[k];s=mix(.30 if i['layer']==1 else .42,1,cl(s*1.08)**1.15);col[k]=np.clip(c,0,1)*s[:,None]*(C(1,1,1) if i['layer']==1 or n=='' else C(1,.94+0,.94));done|=k
    if grp=='out': # hair tufts along the top strip: hair runs to the right, black is see-through
        y0=int(N_*STRIP)+2;hh=N_-y0;ww=N_//8;rg=np.random.default_rng(2);T_=np.zeros((hh,N_),np.float32)
        for c in range(8):
            for _ in range(44+c*4):
                r0=rg.uniform(.22,.78);r1=r0+rg.normal(0,.10);b=rg.normal(0,.12);ln=rg.uniform(.55,.97);t=np.linspace(0,1,ww*2);yy=(mix(r0,r1,t)+b*t*t)*hh;xx=(t*ln*ww*.98).astype(int)+c*ww;wd=(1-t)**.6*hh*.018+.55;v=rg.uniform(.45,1)*(.45+.6*t)
                for o_ in range(-3,4):
                    yi=(yy+o_).astype(int);g=(np.abs(o_)<=wd)&(yi>=1)&(yi<hh-1);T_[yi[g],xx[g]]=np.maximum(T_[yi[g],xx[g]],v[g]*(1-.12*abs(o_)))
        col[y0:]=(T_*.46+(T_>0)*.17)[...,None]*[1,.97,.93];nor[y0:]=[0,0,1];done[y0-2:]=True
    j=distance_transform_edt(~done,return_distances=False,return_indices=True);col=col[j[0],j[1]];nor=nor[j[0],j[1]];nor/=np.linalg.norm(nor,axis=2,keepdims=True);sheets.append((col,nor));log(grp,'painted, used',done.mean().round(2))
srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
from PIL import Image
COL=np.concatenate([s[0] for s in sheets],1)[::-1];NOR=np.concatenate([s[1] for s in sheets],1)[::-1]
def jpg(a,q,size):b=io.BytesIO();Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).resize(size,Image.LANCZOS).save(b,'JPEG',quality=q,subsampling=0 if q>88 else 2);return b.getvalue()
# ========== part 4: hair tufts, bones for movement, and the file ==========
def cards(n,segs,seed=4):
    me=ls.data;me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);P=pts(ls);a=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1);cc=P[T].mean(1);a=a*(1-bald(cc)>.6)*np.where(cc[:,1]>1.1,1.9,1.0)*np.where((shirtK(*cc.T)<.016)&(cc[:,1]>.55)&(np.abs(cc[:,0])<.42)|(shortsK(*cc.T)<.012)&(np.abs(cc[:,0])<.3),0,1);r=np.random.default_rng(seed);t=r.choice(len(T),n,p=a/a.sum());u=np.sort(r.random((n,2)),1);w=np.c_[u[:,0],u[:,1]-u[:,0],1-u[:,1]];p=(P[T[t]]*w[...,None]).sum(1);N=grad(body,p,.004);F=flow(p);F+=r.normal(0,.22,F.shape);F-=N*(F*N).sum(1,keepdims=True);F/=np.linalg.norm(F,axis=1,keepdims=True);S=np.cross(F,N);hd=p[:,1]>1.1;ln=r.uniform(.8,1.25,n)*np.where(hd,.027,.034);wd=ln*r.uniform(.38,.5,n)*(1.0 if segs>1 else 1.45);wd=wd*(1.25 if segs==1 else 1);lift=r.uniform(.18,.46,n);cell=r.integers(0,8,n);X=[];U=[];Q=[];NN=[]
    for k in range(segs+1):
        t_=k/segs
        for s in(-1,1):X.append(p-N*.0015+F*(ln*t_)[:,None]+N*(ln*lift*(t_-.45*t_*t_))[:,None]+S*(wd*s)[:,None]);U.append(np.stack([(cell+.01+.98*t_)/8,np.full(n,STRIP+.004+(.052 if s>0 else .0))],1));NN.append(N)
    m=2*(segs+1);X=np.stack(X,1).reshape(-1,3);U=np.stack(U,1).reshape(-1,2);NN=np.stack(NN,1).reshape(-1,3);Q=np.concatenate([np.arange(n)[:,None]*m+np.array([[2*k,2*k+1,2*k+3],[2*k,2*k+3,2*k+2]])[j][None] for k in range(segs) for j in(0,1)]);return X,NN,U,Q,np.repeat(p,m,0)
def gather(o):
    me=o.data;me.calc_loop_triangles();n=len(me.loops);vi=np.empty(n,int);me.loops.foreach_get('vertex_index',vi);uv=np.empty(n*2,np.float32);me.uv_layers[0].uv.foreach_get('vector',uv);uv=uv.reshape(-1,2);P=pts(o);N=np.empty(len(P)*3,np.float32);me.vertices.foreach_get('normal',N);T=np.array([t.loops[:] for t in me.loop_triangles]);k=np.c_[vi,np.round(uv*8192)].astype(np.int64);u,f,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();return P[vi[f]],N.reshape(-1,3)[vi[f]],uv[f],inv[T]
def write(path,lite):
    Ps,Ns,Us,Cs,Js,Ws,Gs,Is=[[] for _ in range(8)];n=0;outer=0;extra=[]
    def add(P,N,U,T,i,at_=None):
        nonlocal n
        q=P if at_ is None else at_;w=weights(q);dom=w.argmax(1);drop=np.zeros(len(P))
        if i['seg'] is not None:w=np.zeros_like(w);w[:,i['seg']]=1;dom=np.full(len(P),i['seg'])
        if i['o'] is not None and i['o'].name=='spill':drop=SPD[1][SPD[0].query(P)[1]];P=P.copy();P[:,1]+=drop
        k=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,k,1);ww/=ww.sum(1,keepdims=True);b=bald(P) if i['kind']==0 and i['layer']==1 else np.zeros(len(P));Ps.append(P);Ns.append(N);Us.append(U);Cs.append(np.c_[b,b*0,b*0,np.full(len(P),i['layer'])]);Js.append(k);Ws.append(ww);Gs.append(np.c_[dom,np.full(len(P),i['kind']),np.round(drop/.4*255),np.full(len(P),i['cut'] or 0)]);Is.append(T+n);n+=len(P)
    for grp in('out','in'):
        for i in OB:
            if i['group']!=grp:continue
            o=i['o']
            if lite:o=copy(o,'l');apply(o,('DECIMATE',dict(ratio=i['lite'])))
            P,N,U,T=gather(o);U=np.c_[(U[:,0]+(grp=='in'))*.5,1-U[:,1]]
            if lite:bpy.data.objects.remove(o)
            if 'bit' in i:extra.append((i['bit'],P-V(0,3,0),N,U,T));continue
            add(P,N,U,T,i)
        if grp=='out':X,N,U,T,at_=cards(900 if lite else 3800,1 if lite else 2);add(X,N,np.c_[U[:,0]*.5,1-U[:,1]],T,dict(o=None,seg=None,kind=3,layer=1,cut=None),at_);outer=sum(t.size for t in Is)
    P,N,U,K,Jn,W,G=[np.concatenate(q) for q in(Ps,Ns,Us,Cs,Js,Ws,Gs)];I=np.concatenate(Is);bin=[];views=[];acc=[];off=[0]
    def view(b,tg=None,st=None):v=dict(buffer=0,byteOffset=off[0],byteLength=len(b));tg and v.update(target=tg);st and v.update(byteStride=st);p=-len(b)%4;bin.append(b+b'\0'*p);off[0]+=len(b)+p;views.append(v);return len(views)-1
    def A(a,ct,ty,tg=34962,st=None,cnt=None,**k):acc.append(dict(bufferView=view(a.tobytes(),tg,st),componentType=ct,type=ty,count=cnt or len(a),**k));return len(acc)-1
    n8=lambda N:np.c_[np.round(np.clip(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9),-1,1)*127),np.zeros(len(N))].astype(np.int8);u16=lambda U:np.round(np.clip(U,0,1)*65535).astype(np.uint16);f3=lambda P:dict(min=P.astype(np.float32).min(0).tolist(),max=P.astype(np.float32).max(0).tolist())
    w=np.round(W*255).astype(int);w[:,0]+=255-w.sum(1);prim=lambda P,N,U:dict(POSITION=A(P.astype(np.float32),5126,'VEC3',**f3(P)),NORMAL=A(n8(N),5120,'VEC3',st=4,normalized=True),TEXCOORD_0=A(u16(U),5123,'VEC2',normalized=True))
    at_=prim(P,N,U);at_.update(COLOR_0=A(np.round(K*255).astype(np.uint8),5121,'VEC4',normalized=True),JOINTS_0=A(Jn.astype(np.uint8),5121,'VEC4'),WEIGHTS_0=A(w.astype(np.uint8),5121,'VEC4',normalized=True),_SEG=A(G.astype(np.uint8),5121,'VEC4'));ix=lambda I:A(I.astype(np.uint32).ravel(),5125,'SCALAR',34963)
    ibm=np.tile(np.eye(4,dtype=np.float32),(11,1,1));
    for q,k in enumerate(NAMES):ibm[q,3,:3]=-J[k]
    meshes=[dict(name='body',primitives=[dict(attributes=at_,indices=ix(I),material=0)])];nodes=[dict(name='body',mesh=0,skin=0)]+[dict(name=k,translation=(J[k]-(J[NAMES[PAR[q]]] if PAR[q]>=0 else 0)).tolist(),**({'children':[c+1 for c,p in enumerate(PAR) if p==q]} if q in PAR else {})) for q,k in enumerate(NAMES)];roots=[0,1]
    for b,P2,N2,U2,T2 in extra:meshes.append(dict(name='bit%d'%b,primitives=[dict(attributes=prim(P2,N2,U2),indices=ix(T2),material=0)]));nodes.append(dict(name='bit%d'%b,mesh=len(meshes)-1));roots.append(len(nodes)-1)
    ibmA=A(ibm,5126,'MAT4',None,cnt=11);S=(2048,1024) if lite else (2*N_,N_);imgs=[dict(bufferView=view(jpg(srgb(COL),86,S)),mimeType='image/jpeg'),dict(bufferView=view(jpg(NOR*.5+.5,88 if lite else 90,S)),mimeType='image/jpeg')]
    js=dict(asset=dict(version='2.0',generator='ravine tools/body'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=roots,extras=dict(joints={k:J[k].tolist() for k in NAMES},names=NAMES,parents=PAR,wrist=WR.tolist(),ankle=AN.tolist(),eye=[0,HY,HZ-.06],outer=int(outer)))],nodes=nodes,meshes=meshes,skins=[dict(joints=list(range(1,12)),inverseBindMatrices=ibmA)],images=imgs,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(source=0,sampler=0),dict(source=1,sampler=0)],materials=[dict(name='body',normalTexture=dict(index=1),pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.9))],accessors=acc,bufferViews=views,buffers=[dict(byteLength=off[0])]);b=json.dumps(js,separators=(',',':')).encode();b+=b' '*(-len(b)%4);tot=28+len(b)+off[0];open(path,'wb').write(struct.pack('<III',0x46546C67,2,tot)+struct.pack('<II',len(b),0x4E4F534A)+b+struct.pack('<II',off[0],0x004E4942)+b''.join(bin));log('wrote',os.path.basename(path),'verts',len(P),'outer tris',outer//3,'all',I.size//3,'%.1f MB'%(tot/1e6))
write(os.path.join(HERE,'..','..','body.glb'),False);write(os.path.join(HERE,'..','..','body_lite.glb'),True)
Image.fromarray((np.clip(srgb(COL),0,1)*255).astype(np.uint8)).resize((2048,1024)).save(TMP+'/atlas.jpg')
