"""Shapes, 3D letters, light baking (Blender's Cycles) and the file writer for the sandbox maps. Game space: metres, y up, -z is north."""
import bpy,math,random,json,struct,os,time
import numpy as np
from mathutils import Vector as BV
R=random.Random(7);rr=lambda a=0.,b=1.:a+(b-a)*R.random();pick=lambda L:L[int(R.random()*len(L))]
HERE=os.path.dirname(os.path.abspath(__file__));TEX=os.path.join(HERE,'..','tex');T0=time.time()
log=lambda *a:print('%.0fs'%(time.time()-T0),*a,flush=True)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
V=lambda *a:np.array(a,float)
def nrm(v):
    l=math.sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]) or 1;return v/l
cross=lambda a,b:V(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def rot(rx=0,ry=0,rz=0):
    c,s=math.cos,math.sin;X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]);return Y@X@Z
# ---------- plain materials: colour, roughness, metal ----------
C={'white':(0xe4e6e3,.55),'fin':(0xeceeec,.4),'dark':(0x2b2d31,.6),'frame':(0x2c3034,.4,.4),'steel':(0x8d959b,.35,.8),'roof':(0xa3a8ab,.8),'cap':(0xb4bcc2,.4,.5),'tilef':(0xbdb6a8,.45),'woodf':(0x8a6242,.5),'wood':(0x96683f,.7),'plank':(0x7c5a3e,.75),'navy':(0x1a2946,.6),'maroon':(0x5a1820,.95),'carpet':(0x41203a,1),'mann':(0xd9d2c6,.35),'soil':(0x35261a,1),'birch':(0xb9b3a4,.95),'trunk':(0x5c4a3a,.95),'kerb':(0x9a9890,.9),'black':(0x17181a,.5),'red':(0xb3201c,.6),'blue':(0x24509c,.6),'cream':(0xdedede,.6),'green':(0x2f7a3c,.6),'yellow':(0xe0b020,.6),'pink':(0xd0648c,.6),'teal':(0x1f8a8a,.6),'brown':(0x6a4326,.95),'hazard':(0xe2a01c,.6),'signp':(0xd9c9c8,.6),'towerb':(0x1d86c8,.45),'toweri':(0x1a3f8f,.45),'towery':(0xe6dc4a,.5),'oak':(0xb9632f,.65),'oakd':(0x8f4720,.7),'house':(0xb9a184,.9),'house2':(0xd3cabb,.9),'hroof':(0x7a4233,.9),'hroof2':(0x5a4a45,.9),'water':(0x2a3a3c,.05,.1),'win':(0x39434c,.2),'softline':(0xd8d8d2,.8),'softyellow':(0xd9a62c,.8),'softblue':(0x3f8fd0,.85),'cone':(0xd8521c,.6)}
# photo surfaces: colour picture, how it bounces light
TX={'asphalt':0x4a4a4c,'pave':0xa8967a,'redpath':0x7a4a42,'grass':0x5f6b34,'clad':0x9d9fa2,'zinc':0x9aa0a4,'louvre':0x8794a0,'stone':0xb79a6c,'timber':0x94663f,'brick':0x8a5b46,'concrete':0x8f8d88,'leaves':0x3d5a22}
class Mesh:
    def __init__(s):s.P=[];s.N=[];s.U=[];s.K=[];s.I=[]
M={};mat=lambda n:M.setdefault(n,Mesh())
def ink(h,r=.5,m=0.):
    n='#%06x'%h
    if n not in C:C[n]=(h,r,m)
    return n
def vtx(m,p,n,u=0.,v=0.,k=1.):
    m.P.append((float(p[0]),float(p[1]),float(p[2])));m.N.append((float(n[0]),float(n[1]),float(n[2])));m.U.append((u,v));m.K.append(k);return len(m.P)-1
def quad(name,a,b,c,d,s=2.,k=1.,uv=None):
    m=mat(name);n=nrm(cross(c-a,d-b));lu=np.linalg.norm(b-a);lv=np.linalg.norm(d-a);uv=uv or[(0,0),(lu/s,0),(lu/s,lv/s),(0,lv/s)]
    i=[vtx(m,p,n,*q,k) for p,q in zip((a,b,c,d),uv)];m.I+=[(i[0],i[1],i[2]),(i[0],i[2],i[3])]
_bev={}
class F:
    """a place to build in: x runs along the front, z points out of the front door"""
    def __init__(s,p,yaw):s.p=V(*p);s.yaw=yaw;s.R=rot(0,yaw)
    def at(s,x,y,z):return s.R@V(x,y,z)+s.p
    def d(s,x,y,z):return s.R@V(x,y,z)
    def sub(s,x,z,ry=0,y=0):f=F(s.at(x,y,z),s.yaw+ry);return f
    def b(s,m,x,y,z,a,h,c,ry=0,rx=0,rz=0,k=1.,bev=0,skip=''):
        Q=s.R@rot(rx,ry,rz) if(rx or ry or rz) else s.R;o=s.at(x,y,z);A,H,D=a/2,h/2,c/2;G=mat(m)
        if bev:
            for ax in range(3):
                for sg in(-1,1):
                    e=[A,H,D];i,j=(ax+1)%3,(ax+2)%3;pts=[]
                    for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):
                        p=[0,0,0];p[ax]=sg*e[ax];p[i]=u*(e[i]-bev);p[j]=v*(e[j]-bev);pts.append(Q@V(*p)+o)
                    quad(m,*(pts if sg>0 else pts[::-1]),k=k)
            for ax in range(3):
                e=[A,H,D];i,j=(ax+1)%3,(ax+2)%3
                for u in(-1,1):
                    for v in(-1,1):
                        q=[]
                        for w,c1 in((-1,0),(1,0),(1,1),(-1,1)):
                            p=[0,0,0];p[ax]=w*(e[ax]-bev);p[i]=u*(e[i]-(bev if c1 else 0));p[j]=v*(e[j]-(0 if c1 else bev));q.append(Q@V(*p)+o)
                        n=Q@V(*[0 if t==ax else u if t==i else v for t in range(3)])
                        if np.dot(cross(q[2]-q[0],q[3]-q[1]),n)<0:q=q[::-1]
                        quad(m,*q,k=k)
            return
        for t,n,q in(('f',(0,0,1),((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))),('k',(0,0,-1),((1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1))),('r',(1,0,0),((1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1))),('l',(-1,0,0),((-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1))),('t',(0,1,0),((-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1))),('b',(0,-1,0),((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)))):
            if t in skip:continue
            N=Q@V(*n);i=[]
            for X,Y,Z in q:
                l=(X*A,Y*H,Z*D);w={'f':(l[0],l[1]),'k':(-l[0],l[1]),'r':(-l[2],l[1]),'l':(l[2],l[1]),'t':(l[0],-l[2]),'b':(l[0],l[2])}[t];i.append(vtx(G,Q@V(*l)+o,N,w[0]/2,w[1]/2,k))
            G.I+=[(i[0],i[1],i[2]),(i[0],i[2],i[3])]
    def s(s,m,o,u,v,sc=2.,step=1.5,k=1.):
        """a big flat piece cut into squares, so the baked shadows in its corners look right"""
        O=s.at(*o);U=s.d(*u);W=s.d(*v);n=nrm(cross(U,W));lu,lv=np.linalg.norm(U),np.linalg.norm(W);a=max(1,round(lu/step));b=max(1,round(lv/step));G=mat(m);base=len(G.P)
        for j in range(b+1):
            for i in range(a+1):vtx(G,O+U*(i/a)+W*(j/b),n,i/a*lu/sc,j/b*lv/sc,k)
        for j in range(b):
            for i in range(a):q=base+j*(a+1)+i;G.I+=[(q,q+1,q+a+2),(q,q+a+2,q+a+1)]
    def tube(s,m,pts,r,n=8,k=1.,cap=True):tube(m,[s.at(*p) for p in pts],r,n,k,cap)
    def lamp(s,x,y,z,g=0,w=100):LAMPS.append((*s.at(x,y,z),g,w))
    def text(s,t,x,y,z,w,h,col,font='sans',deep=.05,flip=False,res=2,grp=None):
        """real letters made by Blender. w, h: the room there is"""
        if col[0]=='#':ink(int(col[1:],16))
        if h>1.2 and res==2:res=3
        L=letters(t,font,res,deep>0);W,H=L['w'],L['h'];q=min(w/W,h/H) if W else 1;sx=-1 if flip else 1;Rm=s.R@rot(0,math.pi) if flip else s.R;o=s.at(x,y,z);G=mat(col+'!')
        P=L['P']*np.array([q,q,1])-np.array([W*q/2,H*q/2,0]);P[:,2]=np.where(P[:,2]>.5,deep,0);P=P@Rm.T+o;N=L['N']@Rm.T;b=len(G.P)
        G.P+=[tuple(p) for p in P.tolist()];G.N+=[tuple(p) for p in N.tolist()];G.U+=[(0,0)]*len(P);G.K+=[1.]*len(P);G.I+=[tuple(i+b for i in t) for t in L['I']]
LAMPS=[]
FONT={'sans':'/usr/share/fonts/opentype/inter/Inter-Bold.otf','heavy':'/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf','thin':'/usr/share/fonts/opentype/inter/Inter-Medium.otf','serif':'/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf','serifb':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf','soft':'/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'}
_L={};_F={}
def letters(t,font,res,deep):
    key=(t,font,res,deep)
    if key in _L:return _L[key]
    if font not in _F:_F[font]=bpy.data.fonts.load(FONT[font])
    c=bpy.data.curves.new('t','FONT');c.body=t;c.font=_F[font];c.size=1;c.resolution_u=res;c.fill_mode='FRONT';c.extrude=.5 if deep else 0;c.fill_mode='FRONT'
    o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles()
    co=np.array([v.co[:] for v in m.vertices]).reshape(-1,3);P=[];N=[];I=[]
    for q in m.loop_triangles:
        n=q.normal
        if n.z<-.5:continue
        b=len(P)
        for v in q.vertices:P.append(co[v]);N.append(n[:])
        I.append((b,b+1,b+2))
    P=np.array(P).reshape(-1,3);N=np.array(N).reshape(-1,3)
    if deep:P[:,2]=np.where(P[:,2]>0,1,0)
    else:P[:,2]=1
    lo=P.min(0);hi=P.max(0);P[:,:2]-=lo[:2];e.to_mesh_clear();bpy.data.objects.remove(o);_L[key]={'P':P,'N':N,'I':I,'w':hi[0]-lo[0],'h':hi[1]-lo[1]};return _L[key]
def tube(m,path,r,n=8,k=1.,cap=True):
    G=mat(m);L=len(path);r=r if isinstance(r,(list,tuple)) else[r]*L;up=None;rows=[];ln=0
    for i,p in enumerate(path):
        t=nrm(path[min(L-1,i+1)]-path[max(0,i-1)])
        if up is None:up=V(1,0,0) if abs(t[1])>.9 else V(0,1,0)
        b=nrm(cross(t,up));a=cross(b,t);up=a;ln+=np.linalg.norm(p-path[i-1]) if i else 0;row=[]
        dr=(r[min(L-1,i+1)]-r[max(0,i-1)])/(np.linalg.norm(path[min(L-1,i+1)]-path[max(0,i-1)]) or 1)
        for s in range(n+1):
            w=s%n/n*2*math.pi;d=a*math.cos(w)+b*math.sin(w);row.append(vtx(G,p+d*r[i],nrm(d-t*dr),s/n,ln/1.6,k))
        rows.append(row)
    for i in range(L-1):
        for s in range(n):a,b,c,d=rows[i][s],rows[i][s+1],rows[i+1][s+1],rows[i+1][s];G.I+=[(a,b,c),(a,c,d)]
    if cap:
        for e,sg in((0,-1),(L-1,1)):
            t=nrm(path[1]-path[0]) if e==0 else nrm(path[-1]-path[-2]);c=vtx(G,path[e],t*sg,0,0,k);q=[vtx(G,G.P[j],t*sg,0,0,k) for j in rows[e][:n]]
            for s in range(n):G.I.append((c,q[s],q[(s+1)%n]) if sg>0 else(c,q[(s+1)%n],q[s]))
def blob(m,c,s,A=10,B=7,k=1.,Q=None):
    G=mat(m);id=[];Q=np.eye(3) if Q is None else Q
    for i in range(B+1):
        for j in range(A+1):p=i/B*math.pi;a=j/A*2*math.pi;u=V(math.sin(p)*math.cos(a),math.cos(p),math.sin(p)*math.sin(a));id.append(vtx(G,Q@(u*V(*s))+c,Q@nrm(u/V(*s)),0,0,k))
    for i in range(B):
        for j in range(A):a=i*(A+1)+j;G.I+=[(id[a],id[a+1],id[a+A+2]),(id[a],id[a+A+2],id[a+A+1])]
def clump(p,d,s,n=4):
    G=mat('leaves');t=rr(.7,1.12)
    for _ in range(n):
        D=nrm(d*.9+V(rr(-1,1),rr(-.45,.7),rr(-1,1)));S=nrm(cross(D,V(rr(-.5,.5),1,rr(-.5,.5))));N=nrm(cross(S,D));N=-N if N[1]<0 else N;L=s*rr(.85,1.25);o=p-D*.12*L;i=[]
        for q in(0,.5,1):
            for u in(-.5,.5):i.append(vtx(G,o+D*L*q+S*u*L+V(0,-.22*L*q*q,0),nrm(N*.6+V(0,.5,0)+D*.35*q+S*u*.5),u+.5,1-q,t*(.55+.45*q)))
        G.I+=[(i[0],i[1],i[3]),(i[0],i[3],i[2]),(i[2],i[3],i[5]),(i[2],i[5],i[4])]
# ---------- light: every point gets a tiny probe triangle, and Cycles bakes the light onto the probes ----------
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
hexrgb=lambda h:lin(np.array([h>>16&255,h>>8&255,h&255])/255)
base=lambda n:n.rstrip('!')
def colour(n):return hexrgb(TX[n]) if n in TX else hexrgb(C[base(n)][0]) if base(n) in C else hexrgb(0xffffff)
def bake(samples=48,occl=()):
    toB=lambda P:np.stack([P[:,0],-P[:,2],P[:,1]],1);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples;sc.cycles.use_adaptive_sampling=False;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=3;sc.cycles.use_denoising=False;sc.render.threads_mode='AUTO'
    skip=('glass','canopy','glow','soft','carhit');P=[];I=[];A=[];n=0
    for k,m in M.items():
        if k.startswith(skip) or k.endswith('!') or not m.I:continue
        p=np.array(m.P);i=np.array(m.I)
        if k=='leaves':i=i[np.repeat(np.random.default_rng(1).random(len(i)//4)<.4,4)]
        P.append(p);I.append(i+n);A.append(np.repeat(colour(k)[None],len(p),0));n+=len(p)
    for p,i in occl:P.append(p);I.append(i+n);A.append(np.full((len(p),3),.12));n+=len(p)
    def obj(name,P,I):
        me=bpy.data.meshes.new(name);me.vertices.add(len(P));me.vertices.foreach_set('co',toB(P).ravel());me.loops.add(I.size);me.loops.foreach_set('vertex_index',I.ravel());me.polygons.add(len(I));me.polygons.foreach_set('loop_start',np.arange(len(I))*3);me.update();me.validate(verbose=False);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
    P=np.concatenate(P);A=np.concatenate(A);S=obj('scene',P,np.concatenate(I));at=S.data.color_attributes.new('alb','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.concatenate([A,np.ones((len(A),1))],1).ravel())
    mt=bpy.data.materials.new('alb');mt.use_nodes=True;nt=mt.node_tree;nt.nodes.clear();a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='alb';d=nt.nodes.new('ShaderNodeBsdfDiffuse');out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(a.outputs['Color'],d.inputs['Color']);nt.links.new(d.outputs[0],out.inputs[0]);S.data.materials.append(mt)
    # probes
    pp=[];nn=[];keys=[];cen=[]
    for k,m in M.items():
        if k.startswith('glow') or not m.P:continue
        p=np.array(m.P);i=np.array(m.I);c=np.zeros_like(p);w=np.zeros(len(p));q=p[i].mean(1)
        for j in range(3):np.add.at(c,i[:,j],q);np.add.at(w,i[:,j],1)
        c/=np.maximum(w,1)[:,None];v=c-p;l=np.linalg.norm(v,axis=1,keepdims=True);v=v/np.maximum(l,1e-6)*np.minimum(l*.25,.12);N=np.array(m.N);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6);pp.append(p+v+N*.02);nn.append(N);keys.append((k,len(p)))
    pp=np.concatenate(pp);nn=np.concatenate(nn);h=np.where(np.abs(nn[:,1:2])>.9,np.array([[1.,0,0]]),np.array([[0,1.,0]]));t=np.cross(h,nn);t/=np.linalg.norm(t,axis=1,keepdims=True);b=np.cross(nn,t);e=.002
    T=np.stack([pp+t*e,pp-t*e*.5+b*e*.87,pp-t*e*.5-b*e*.87],1).reshape(-1,3);B=obj('probes',T,np.arange(len(T)).reshape(-1,3));mp=bpy.data.materials.new('w');mp.use_nodes=True;mp.node_tree.nodes.clear();d=mp.node_tree.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);o=mp.node_tree.nodes.new('ShaderNodeOutputMaterial');mp.node_tree.links.new(d.outputs[0],o.inputs[0]);B.data.materials.append(mp)
    for x in('visible_diffuse','visible_glossy','visible_shadow','visible_transmission'):setattr(B,x,False)
    ca=B.data.color_attributes.new('light','FLOAT_COLOR','CORNER');B.data.color_attributes.active_color=ca;B.data.color_attributes.render_color_index=0
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,1,1,1);bpy.ops.object.select_all(action='DESELECT');B.select_set(True);bpy.context.view_layer.objects.active=B
    bg.inputs[1].default_value=1;bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS',use_clear=True);a=np.empty(len(T)*4,np.float32);B.data.color_attributes['light'].data.foreach_get('color',a);sky=a.reshape(-1,3,4)[:,:,:3].mean((1,2));log('baked sky','mean %.3f'%sky.mean());out=[sky,*lamps(pp,nn,P,np.concatenate(I))]
    r={};o=0
    for k,n in keys:r[k]=[a[o:o+n] for a in out];o+=n
    return r
_g=None
def _lamp(q):
    """one lamp: light on every point it can see, by Blender's ray tester, and a little that bounces round the room"""
    T,pp,nn=_g;x,y,z,g,w=q;l=np.array([x,y,z]);k=w/(4*math.pi**2);R_=min(34,math.sqrt(k/.006));v=l-pp;d2=(v*v).sum(1);i=np.nonzero(d2<R_*R_)[0];v=v[i];d2=d2[i];d=np.sqrt(d2);c=(v*nn[i]).sum(1)/np.maximum(d,1e-6);aim=pp[i]+nn[i]*np.where(c>0,0,.3)[:,None];e=aim-l;L=np.linalg.norm(e,axis=1);e/=np.maximum(L,1e-6)[:,None];o=BV(l);see=np.fromiter((T.ray_cast(o,BV(b),m)[0] is None for b,m in zip(e.tolist(),(L-.03).tolist())),bool,len(i));fade=np.clip(1-(d/R_)**2,0,1);return g,i[see],((np.maximum(c,0)*k/(d2+.12)+.3*k/(d2+4))*fade)[see].astype(np.float32)
def lamps(pp,nn,P,I):
    global _g
    import multiprocessing as mp
    from mathutils.bvhtree import BVHTree
    _g=(BVHTree.FromPolygons(P.tolist(),I.tolist()),pp,nn);o=[np.zeros(len(pp),np.float32) for _ in(0,1)]
    with mp.get_context('fork').Pool(4) as p:
        for g,i,v in p.imap_unordered(_lamp,LAMPS,4):o[g][i]+=v
    log('lamps','shops %.3f street %.3f'%(o[0].mean(),o[1].mean()));return o
# ---------- the file: plain colours merged, cut into tiles, small whole numbers ----------
IMG={'asphalt':'f_asphalt','pave':'f_pave','redpath':'f_path','grass':'f_grass','clad':'f_clad','zinc':'f_shell','louvre':'f_louvre','stone':'f_stone','timber':'f_timber','brick':'f_brick','concrete':'concrete','leaves':'leaves'}
def write(path,title,extras,light,shapes=()):
    G={}
    for n,m in M.items():
        if not m.I:continue
        P=np.array(m.P);N=np.array(m.N);U=np.array(m.U);K=np.array(m.K);I=np.array(m.I);l=light.get(n) or[np.ones(len(P)),np.zeros(len(P)),np.zeros(len(P))];sky=l[0]
        c=C.get(base(n));col=hexrgb(c[0]) if c else np.ones(3);dim=.62+.38*np.minimum(1,np.maximum(0,sky)*1.7);col=np.sqrt(np.clip(col[None]*(K*dim)[:,None],0,1))
        g=np.stack([np.sqrt(np.clip(l[1]/1.1,0,1)),np.sqrt(np.clip(l[2]/1.1,0,1)),np.full(len(P),c[1] if c else .9),np.full(len(P),c[2] if c and len(c)>2 else 0)],1);X=np.concatenate([col,np.clip(sky*1.12,0,1)[:,None]],1)
        T=P[I];cen=T.mean(1);size=np.max([np.linalg.norm(T[:,a]-T[:,(a+1)%3],axis=1) for a in range(3)],axis=0);step=46 if c else 96;tile=np.floor(cen[:,[0,2]]/step).astype(int)
        soft=n.startswith('soft');kind=np.array(['softtext' if n.endswith('!') else 'softline' if soft else 'plain']*len(I),object)
        if kind[0]=='plain' and c:kind=np.where(size<1.7,'small','big').astype(object)
        elif not c:kind[:]=n
        flat=soft or n in('carhit','glass','canopy') or n.startswith('glow');keys=[k+'@'+('' if flat else '%d_%d'%tuple(t)) for k,t in zip(kind,tile)];keys=np.array(keys)
        for k in np.unique(keys):
            i=I[keys==k];u,inv=np.unique(i,return_inverse=True);q=G.setdefault(k,dict(P=[],N=[],U=[],K=[],G=[],I=[],n=0,tex=not c,mat=n));q['P'].append(P[u]);q['N'].append(N[u]);q['U'].append(U[u]);q['K'].append(X[u]);q['G'].append(g[u]);q['I'].append(inv.reshape(-1,3)+q['n']);q['n']+=len(u)
    bin=[];views=[];acc=[];off=[0]
    def view(b,target=None,stride=None):
        v=dict(buffer=0,byteOffset=off[0],byteLength=len(b));target and v.update(target=target);stride and v.update(byteStride=stride);p=(4-len(b)%4)%4;bin.append(b+b'\0'*p);off[0]+=len(b)+p;views.append(v);return len(views)-1
    def A(a,ct,ty,target,stride=None,**k):acc.append(dict(bufferView=view(a.tobytes(),target,stride),componentType=ct,type=ty,count=k.pop('count',len(a)),**k));return len(acc)-1
    imgs=[];tex=[];mats=[];mi={};meshes=[];nodes=[];tv=tt=0
    def img(f):
        imgs.append(dict(bufferView=view(open(os.path.join(TEX,f),'rb').read()),mimeType='image/png' if f.endswith('png') else 'image/jpeg',name=f));tex.append(dict(source=len(imgs)-1,sampler=0));return dict(index=len(tex)-1)
    for k,q in G.items():
        P,N,U,K,g,I=[np.concatenate(q[x]) for x in('P','N','U','K','G','I')];lo=P.min(0);sc=np.maximum(P.max(0)-lo,.001);p=np.zeros((len(P),4),np.uint16);p[:,:3]=np.round((P-lo)/sc*65535);n=N*sc;n=n/np.maximum(np.abs(n).max(1,keepdims=True),1e-9)*127;nn=np.zeros((len(P),4),np.int8);nn[:,:3]=np.round(n)
        b=k.split('@')[0];mk=q['mat'] if q['tex'] else b
        if mk not in mi:
            mi[mk]=len(mats);z=dict(name=mk,pbrMetallicRoughness=dict(metallicFactor=0 if q['tex'] else 1,roughnessFactor=.95 if q['tex'] else 1))
            if mk=='leaves':z['pbrMetallicRoughness']['baseColorTexture']=img('leaves.png');z.update(alphaMode='MASK',alphaCutoff=.4,doubleSided=True)
            elif mk in IMG:z['pbrMetallicRoughness']['baseColorTexture']=img(IMG[mk]+'.jpg');z['normalTexture']=img(IMG[mk]+'_n.jpg')
            mats.append(z)
        at=dict(POSITION=A(p,5123,'VEC3',34962,8,normalized=True,min=p[:,:3].min(0).tolist(),max=p[:,:3].max(0).tolist()),NORMAL=A(nn,5120,'VEC3',34962,4,normalized=True),COLOR_0=A(np.round(K*255).astype(np.uint8),5121,'VEC4',34962,normalized=True),_GLOW=A(np.round(g*255).astype(np.uint8),5121,'VEC4',34962,normalized=True))
        if q['tex']:at['TEXCOORD_0']=A(U.astype(np.float32),5126,'VEC2',34962)
        i=I.ravel();ix=A(i.astype(np.uint16 if len(P)<65536 else np.uint32),5123 if len(P)<65536 else 5125,'SCALAR',34963);meshes.append(dict(name=k,primitives=[dict(attributes=at,indices=ix,material=mi[mk])]));nodes.append(dict(name=k,mesh=len(meshes)-1,translation=lo.tolist(),scale=sc.tolist()));tv+=len(P);tt+=len(I)
    for name,P,N,K,I in shapes:   # cars and other things the game draws many times: plain numbers, no tiles
        at=dict(POSITION=A(P.astype(np.float32),5126,'VEC3',34962,min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=A(np.concatenate([np.round(N*127),np.zeros((len(N),1))],1).astype(np.int8),5120,'VEC3',34962,4,normalized=True),COLOR_0=A(np.concatenate([np.round(np.sqrt(np.clip(K[:,:3],0,1))*255),np.round(K[:,3:]*255) if K.shape[1]>3 else np.full((len(K),1),255)],1).astype(np.uint8),5121,'VEC4',34962,normalized=True));mi.setdefault('shape',len(mats)) if 'shape' in mi else(mi.update(shape=len(mats)),mats.append(dict(name='shape')))
        meshes.append(dict(name=name,primitives=[dict(attributes=at,indices=A(I.ravel().astype(np.uint16),5123,'SCALAR',34963),material=mi['shape'])]));nodes.append(dict(name=name,mesh=len(meshes)-1))
    js=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' + ravine/tools/fort'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(name=title,extras=extras,nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,textures=tex,images=imgs,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],accessors=acc,bufferViews=views,buffers=[dict(byteLength=off[0])])
    s=json.dumps(js,separators=(',',':')).encode();s+=b' '*((4-len(s)%4)%4);open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+off[0])+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',off[0],0x004E4942)+b''.join(bin));log('wrote',path,'meshes',len(meshes),'verts',tv,'tris',tt,'%.1f MB'%((28+len(s)+off[0])/1e6))
