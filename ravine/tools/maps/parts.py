"""What woods.py, mine.py and shop.py share: a part is modelled at the middle of its own space, y=0 is the floor"""
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','remaster'))
import shapes
from shapes import *
from mathutils import noise as _n
PI=math.pi;OUTP={};mix=lambda a,b,t:a+(b-a)*t
def noise(x,y=0.,z=0.):return _n.noise((x,y,z))
def part(name,seed):
    def go(f):
        shapes.S.clear();shapes.R.seed(seed);f();o={}
        for m,q in shapes.S.items():
            P=np.concatenate(q['P']);K=np.concatenate(q['K']);me=bpy.data.meshes.new('m');me.from_pydata(P.tolist(),[],q['F']);uv=me.uv_layers.new(name='uv');uv.uv.foreach_set('vector',np.concatenate(q['U']).astype(np.float32).ravel());bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(36));me.calc_loop_triangles()
            L=len(me.loops);vi=np.empty(L,np.int32);me.loops.foreach_get('vertex_index',vi);N=np.empty(L*3,np.float32);me.corner_normals.foreach_get('vector',N);u=np.empty(L*2,np.float32);me.uv_layers['uv'].uv.foreach_get('vector',u);T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T)
            k=np.concatenate([np.round(P[vi]*1e4),np.round(N.reshape(-1,3)*100),np.round(u.reshape(-1,2)*1e3)],1).astype(np.int64);_,a,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);r=lambda v,d:np.round(v.astype(float),d).ravel().tolist()
            o[m]=dict(P=r(P[vi][a],4),N=r(N.reshape(-1,3)[a],3),U=r(u.reshape(-1,2)[a],4),C=r(K[vi][a],3),I=inv.ravel()[T].tolist())
        OUTP[name]=o;print(name,sum(len(q['I'])//3 for q in o.values()),{k:len(q['I'])//3 for k,q in o.items()},flush=True);return f
    return go
X=lambda m,x,y,z,a,b,c,t=1.,r=I3,**k:box(m,(x,y,z),(a,b,c),r,t,**k)
def skin(m,path,rad,n,ur=1,vs=1.5,tint=1.,ends=None,bump=.04,endt=.8):
    """something that grew: a tube whose bark runs along it. rad(i,t,angle); ends: material of the sawn ends"""
    p=np.asarray(path,float);k=len(p);f=rr(0,50);P=[];U=[];K=[];u=V(1,0,0) if abs(unit(p[-1]-p[0])[1])>.8 else V(0,1,0);l=0
    for i in range(k):
        t=unit(p[min(i+1,k-1)]-p[max(i-1,0)]);u=unit(u-t*(u@t));w=np.cross(t,u);l+=np.linalg.norm(p[i]-p[i-1]) if i else 0
        for j in range(n+1):a=j%n/n*2*PI;c,s=math.cos(a),math.sin(a);r=(rad(i,i/(k-1),a) if callable(rad) else rad)*(1+bump*noise(f+c*1.6,s*1.6,l*1.7)+bump*.5*noise(f+c*4,s*4,l*4));P.append(p[i]+(u*c+w*s)*r);U.append((j/n*ur,l/vs))
        K+=[tint]*(n+1)
    F=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1)[::-1] for i in range(k-1) for j in range(n)];U=np.array(U);add(m,P,F,[U[list(q)] for q in F],K)
    if ends:
        for e,b in((0,-1),(k-1,1)):
            if ends is True or ends[1]==e or len(ends)==1 or isinstance(ends,str):
                r=np.array(P[e*(n+1):e*(n+1)+n]);c=r.mean(0);d=unit(p[e]-p[1 if e==0 else k-2]);q=r-c;z=np.linalg.norm(q,axis=1).max();ring=c+q*.93+d*.012;A=np.arange(n)/n*2*PI;UV=lambda s:np.stack([.5+np.cos(A)*.44*s,.5+np.sin(A)*.44*s],1);Q=np.concatenate([r,ring,[c+d*.006]]);uv=np.concatenate([UV(1.),UV(.92),[(.5,.5)]]);G=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[(n+j,n+(j+1)%n,2*n) for j in range(n)];G=G if b>0 else [g[::-1] for g in G];add('heart',Q,G,[uv[list(g)] for g in G],[endt*.6]*n+[endt]*(n+1))
def line(a,b,n,w=.0,f=None):
    f=rr(0,50) if f is None else f;a,b=np.asarray(a,float),np.asarray(b,float);return [a+(b-a)*i/n+V(w*noise(f,i*.6,1),w*noise(f,i*.6,5)*.5,w*noise(f,i*.6,9)) for i in range(n+1)]
def nail(p,d,r=.007):
    """only the head: a flat disc of three triangles"""
    d=unit(V(*d));u=unit(np.cross(d,V(.3,.5,.8)));w=np.cross(d,u);add('softmetal',[V(*p)+d*.0015+(u*math.cos(q)+w*math.sin(q))*r for q in np.arange(5)*2*PI/5],[(0,1,2,3,4)],None,rr(.8,1.4))
def rocky(m,c,s,r=I3,n=16,b=10,pw=.55,am=.12,fr=2.,tint=1.,off=None):
    o=rr(0,90) if off is None else off;blob(m,c,s,r,n,b,tint,pw,lambda d:1+am*noise(d[0]*fr+o,d[1]*fr,d[2]*fr)+am*.45*noise(d[0]*fr*2.7+o,d[1]*fr*2.7,d[2]*fr*2.7))
def boards(m,o,u,v,n,w,k,gap=.006,t=(.7,1.05),nails=None):
    """k boards side by side: o a corner, u along them, v across them, n out of them"""
    o,u,v,n=V(*o),V(*u),V(*v),V(*n);L=np.linalg.norm(v)/k;e=unit(v);b=np.stack([unit(u),e,np.cross(unit(u),e)],1)
    for i in range(k):
        q=(rr(-.004,.004),rr(-.012,.012));c=o+e*(i+.5)*L+u/2+n*(w/2+q[0])+unit(u)*q[1];box(m,c,(np.linalg.norm(u),L-gap,w),b@rot(0,0,rr(-.003,.003)),rr(*t))
        if nails is not None:
            for a in nails:
                for s in(-.27,.27):nail(o+e*(i+.5+s)*L+u*a+n*(w+q[0]),n)
def shakes(m,W,run,ey,ry,z0=0,n=8,tint=(.4,.95),miss=.04,sag=.0):
    """a roof of split shingles, both sides"""
    for s in(-1,1):
        e=unit(V(0,ry-ey,-s*run));N=unit(V(0,run,s*(ry-ey)));L=math.hypot(run,ry-ey);b=np.stack([V(1,0,0)*s,-e*1.,N],1);b=np.stack([V(1,0,0),N,np.cross(V(1,0,0),N)],1);g=lambda x,d,o:V(x,ey,s*run)+e*d+N*o+V(0,-sag*math.cos(x/W*1.57)*d/L,0)
        k=max(3,round(L/.16))
        for j in range(k):box('wood',g(0,(j+.5)*L/k,-.03),(2*W-.06,.024,L/k-.014),b,rr(.4,.7))
        for j in range(n):
            x=-W
            while x<W-.02:
                w=min(rr(.1,.24),W-x);c=x+w/2;x+=w
                if j and rr(0,1)<miss:continue
                slip=rr(.04,.12) if rr(0,1)<.06 else 0;box(m,g(c,(j+.55)*L/n-slip+rr(-.015,.015),.022+rr(0,.012)),(w-.01,.018,L/n*1.65),b@rot(rr(-.03,.03)+slip,s*.07,rr(-.01,.01)),rr(*tint),step=1.)
        for x in(-W,W):beam('wood',(x,ey-.02,s*run),(x,ry+.01,0),.05,.15,.6)
        beam('wood',(-W,ey-.05,s*(run-.02)),(W,ey-.05,s*(run-.02)),.04,.11,.55)
    for i in range(max(3,round(W*2/.5))):
        x=-W+(i+.5)*2*W/max(3,round(W*2/.5))
        for s in(-1,1):box(m,(x,ry+.035-sag*math.cos(x/W*1.57),s*.075),(.6,.02,.17),rot(0,s*.6),rr(.45,.8),step=1.)
def done():json.dump(OUTP,open(sys.argv[1],'w'),separators=(',',':'));print('wrote',sys.argv[1],round(os.path.getsize(sys.argv[1])/1e6,1),'MB')
