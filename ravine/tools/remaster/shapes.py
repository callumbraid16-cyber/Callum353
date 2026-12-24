"""Shapes to model maps with in Blender. Everything is kept as polygons per material, then finish() smooths what is round, keeps what is sharp, and writes a plain file for remaster.py to round off, light and shade.
Game space: metres, y up. A material whose name starts with 'soft' has no collision, for small details hands should not catch on."""
import bpy,bmesh,math,json,struct,os,random
import numpy as np
TEX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tex')
R=random.Random(5);rr=lambda a,b:a+(b-a)*R.random();V=lambda *a:np.array(a,float);unit=lambda v:v/(np.linalg.norm(v) or 1);I3=np.eye(3)
def rot(ry=0,rx=0,rz=0):
    c,s=math.cos,math.sin;return np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]])@np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]])@np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]])
def basis(d,up=None):
    """turns +y to point along d"""
    d=unit(np.asarray(d,float));a=np.array(up,float) if up is not None else (V(1,0,0) if abs(d[0])<.9 else V(0,0,1));x=unit(a-d*(a@d));return np.stack([x,d,np.cross(x,d)],1)
S={};LAMPS=[]
def add(m,P,F,U=None,tint=1.,s=1.4,off=None):
    """P points, F polygons (point numbers, seen from the front anticlockwise), U a list of uv per polygon corner, or None to lay the picture on from the nearest side"""
    q=S.setdefault(m,dict(P=[],F=[],U=[],K=[],n=0));P=np.asarray(P,float);off=off if off is not None else (R.random(),R.random());q['P'].append(P);tint=np.broadcast_to(np.asarray(tint,float),len(P))
    for k,f in enumerate(F):
        if U is None:
            p=P[list(f)];n=np.abs(np.cross(p[1]-p[0],p[2]-p[0]));a=int(n.argmax());i,j=((2,1),(0,2),(0,1))[a];q['U'].append(np.stack([p[:,i]/s+off[0],-p[:,j]/s+off[1]],1))
        else:q['U'].append(np.asarray(U[k],float))
        q['F'].append([i+q['n'] for i in f])
    q['K'].append(tint);q['n']+=len(P)
def box(m,c,s,r=I3,tint=1.,su=1.4,grain=None,step=.38):
    """long ones are cut into sections, so light and shade have points to land on between the ends"""
    s=np.asarray(s,float);g=int(np.argmax(s)) if grain is None else grain;l=int(np.argmax(s));a,b=(l+1)%3,(l+2)%3;n=1 if m.startswith(('soft','glow')) or s[l]>6 or s[l]<.3 else max(2,round(s[l]/step));P=np.zeros(((n+1)*4,3))
    for i in range(n+1):
        for k,(u,v) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):P[i*4+k,l]=(i/n-.5)*s[l];P[i*4+k,a]=u*s[a]/2;P[i*4+k,b]=v*s[b]/2
    F=[(i*4+k,i*4+(k+1)%4,i*4+4+(k+1)%4,i*4+4+k) for k in range(4) for i in range(n)]+[(3,2,1,0),tuple(n*4+k for k in range(4))];D=[b if k%2==0 else a for k in range(4) for i in range(n)]+[l,l];o=(R.random(),R.random());U=[]
    for f,d in zip(F,D):ax=sorted([q for q in range(3) if q!=d],key=lambda q:q!=g);p=P[list(f)];U.append(np.stack([p[:,ax[0]]/su+o[0],p[:,ax[1]]/su+o[1]],1))
    add(m,P@np.asarray(r).T+np.asarray(c,float),F,U,tint)
def beam(m,a,b,h,w=None,tint=1.):
    a,b=np.asarray(a,float),np.asarray(b,float);box(m,(a+b)/2,(h,np.linalg.norm(b-a),w or h),basis(b-a),tint)
def lathe(m,prof,o=(0,0,0),r=I3,n=20,tint=1.,cap=True,a0=0,a1=2*math.pi):
    """prof: (radius, height) from the bottom up, turned round the y axis"""
    full=abs(a1-a0-2*math.pi)<1e-6;k=n if full else n+1;a=a0+np.arange(k)/n*(a1-a0);P=np.concatenate([np.stack([q*np.sin(a),np.full(k,y),q*np.cos(a)],1) for q,y in prof]);F=[]
    for i in range(len(prof)-1):
        for j in range(n):F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    if cap and full:
        if prof[0][0]>1e-4:F.append(tuple(range(k))[::-1])
        if prof[-1][0]>1e-4:F.append(tuple((len(prof)-1)*k+j for j in range(k)))
    add(m,P@np.asarray(r).T+np.asarray(o,float),F,None,tint)
def cyl(m,a,b,r,n=12,tint=1.,r2=None):
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);q=r if r2 is None else r2;k=1 if m.startswith(('soft','glow')) else max(1,round(L/.6));lathe(m,[(r+(q-r)*i/k,L*i/k) for i in range(k+1)],a,basis(b-a),n,tint)
def bolt(m,p,d,r=.012,tint=1.):
    a=np.arange(5)/5*2*math.pi;q=np.stack([np.sin(a)*r,a*0,np.cos(a)*r],1);P=np.concatenate([q,q*.72+[0,r*.75,0]]);add(m,P@basis(d).T+np.asarray(p,float),[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)]+[(5,6,7,8,9)],None,tint)
def curve(pts,n):
    p=np.asarray(pts,float);p=np.r_[[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]];o=[]
    for t in np.linspace(0,len(pts)-1-1e-9,n):
        i=int(t);f=t-i;a,b,c,d=p[i:i+4];o.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return np.array(o)
def sweep(m,path,prof,tint=1.,closed=False,up=(0,1,0),cap=True):
    """a flat outline (x sideways, y up; anticlockwise) pulled along a path. prof can be a list of outlines, one for each point"""
    p=np.asarray(path,float);n=len(p);many=np.ndim(prof[0])==2;k=len(prof[0]) if many else len(prof);P=[];u=np.array(up,float)
    for i in range(n):
        t=unit(p[(i+1)%n]-p[i-1]) if closed else unit(p[min(i+1,n-1)]-p[max(i-1,0)]);w=u-t*(u@t);u=unit(w) if np.linalg.norm(w)>1e-4 else unit(np.cross(t,V(1,.1,0)));x=np.cross(t,u);q=np.asarray(prof[i] if many else prof,float);P.append(p[i]+q[:,:1]*x+q[:,1:]*u)
    F=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n if closed else n-1) for j in range(k)]
    if cap and not closed:F+=[tuple(range(k)),tuple((n-1)*k+j for j in range(k))[::-1]]
    add(m,np.concatenate(P),F,None,tint)
def circ(r,k):a=np.arange(k)/k*2*math.pi;return np.stack([np.cos(a)*r,np.sin(a)*r],1)
def tube(m,pts,r,k=8,n=None,tint=1.,closed=False,cap=True):p=curve(pts,n) if n else pts;sweep(m,p,circ(r,k) if np.isscalar(r) else [circ(q,k) for q in r],tint,closed,cap=cap)
def ibeam(m,a,b,w,h,t=.02,tint=1.):
    x,y=w/2,h/2;g=t/2;o=[(-x,-y),(x,-y),(x,-y+t),(g,-y+t),(g,y-t),(x,y-t),(x,y),(-x,y),(-x,y-t),(-g,y-t),(-g,-y+t),(-x,-y+t)];a,b=np.asarray(a,float),np.asarray(b,float);n=max(2,int(np.linalg.norm(b-a)/.7)+1);p=[a+(b-a)*i/(n-1) for i in range(n)]
    # the ends are cut into three boxes, a many-sided end does not fill well
    sweep(m,p,o,tint,cap=False)
def sheet(m,o,u,v,s=2.,step=.3,tint=None,uv0=(0,0),flip=False):
    """a big flat piece cut into squares, so the baked light has somewhere to land. It faces u x v"""
    o,u,v=[np.asarray(q,float) for q in(o,u,v)];lu,lv=np.linalg.norm(u),np.linalg.norm(v);a=max(1,round(lu/step));b=max(1,round(lv/step));P=np.array([o+u*i/a+v*j/b for j in range(b+1) for i in range(a+1)]);uv=np.array([(uv0[0]+i/a*lu/s,uv0[1]+j/b*lv/s) for j in range(b+1) for i in range(a+1)]);F=[(j*(a+1)+i,j*(a+1)+i+1,(j+1)*(a+1)+i+1,(j+1)*(a+1)+i) for j in range(b) for i in range(a)]
    add(m,P,F,[uv[list(f)] for f in F],1. if tint is None else [tint(p) for p in P])
def plate(m,o,u,v,t=.03,bev=.012,s=2.2,step=.3,uv0=(0,0),tint=None):
    """a sheet standing off the wall by t, with sloping edges"""
    o,u,v=[np.asarray(q,float) for q in(o,u,v)];n=unit(np.cross(u,v));eu,ev=unit(u),unit(v);lu,lv=np.linalg.norm(u),np.linalg.norm(v);k=tint or(lambda p:1.)
    sheet(m,o+eu*bev+ev*bev+n*t,eu*(lu-2*bev),ev*(lv-2*bev),s,step,k,(uv0[0]+bev/s,uv0[1]+bev/s))
    c=[o,o+u,o+u+v,o+v];i=[o+eu*bev+ev*bev,o+u-eu*bev+ev*bev,o+u+v-eu*bev-ev*bev,o+v+eu*bev-ev*bev]
    for a in range(4):b=(a+1)%4;Q=[c[a],c[b],c[b]+n*(t-bev),c[a]+n*(t-bev)];W=[c[a]+n*(t-bev),c[b]+n*(t-bev),i[b]+n*t,i[a]+n*t];add(m,Q,[(0,1,2,3)],None,.7*k(c[a]),s);add(m,W,[(0,1,2,3)],None,1.1*k(c[a]),s)
def blob(m,c,s,r=I3,a=14,b=9,tint=1.,pw=1.,f=None):
    P=[];F=[]
    for i in range(b+1):
        for j in range(a):
            t=i/b*math.pi;h=j/a*2*math.pi;d=V(math.sin(t)*math.cos(h),math.cos(t),math.sin(t)*math.sin(h));P.append(np.sign(d)*np.abs(d)**pw*(f(d) if f else 1))
    for i in range(b):
        for j in range(a):k=(j+1)%a;F.append((i*a+j,i*a+k,(i+1)*a+k,(i+1)*a+j))
    add(m,np.array(P)*np.asarray(s,float)@np.asarray(r).T+np.asarray(c,float),F,None,tint)
def sign(m,c,n,cell,w):
    r=np.cross(V(0,1,0),n);u0=cell%2*.5;v0=(cell>>1)*.5;q=((-1,-1),(1,-1),(1,1),(-1,1));add(m,[np.asarray(c)+r*i*w/2+V(0,j*w/2,0) for i,j in q],[(0,1,2,3)],[[(u0+(i+1)/4,v0+(1-j)/4) for i,j in q]])
lamp=lambda p,g,i:LAMPS.append(dict(p=[float(x) for x in p],g=g,i=i,h=0))
# colour, picture, roughness and metal of the materials a file can hold
COL=dict(metal=(.05,.045,.04),rope=(.2,.15,.09),cloth=(.13,.15,.1),glass=(.5,.8,.7),steel=(.2,.22,.24),paint=(.55,.56,.53),hazard=(.7,.38,.03),wax=(.62,.54,.4),iron=(.07,.055,.045))
PIC={k:(k+'.jpg',k+'_n.jpg') for k in('tile','panel','concrete','wood','rock','ground','bark','heart','rings')};PIC['labsigns']=('labsigns.jpg',None)
def finish(path,title,extras,sharp=34):
    bpy.ops.wm.read_factory_settings(use_empty=True);bin=[];views=[];acc=[];off=0;meshes=[];nodes=[];mats=[];imgs=[];tex=[];tt=0
    def view(x,tg=None):
        nonlocal off;pad=-len(x)%4;bin.append(x+b'\0'*pad);views.append(dict(buffer=0,byteOffset=off,byteLength=len(x),**({'target':tg} if tg else {})));off+=len(x)+pad;return len(views)-1
    def A(a,ct,ty,tg=34962,**k):acc.append(dict(bufferView=view(a.tobytes(),tg),componentType=ct,type=ty,count=len(a),**k));return len(acc)-1
    def img(f):imgs.append(dict(bufferView=view(open(os.path.join(TEX,f),'rb').read()),mimeType='image/jpeg',name=f));tex.append(dict(source=len(imgs)-1,sampler=0));return dict(index=len(tex)-1)
    for n,q in S.items():
        P=np.concatenate(q['P']);K=np.concatenate(q['K']);me=bpy.data.meshes.new(n);me.from_pydata(P.tolist(),[],q['F']);uv=me.uv_layers.new(name='uv');uv.uv.foreach_set('vector',np.concatenate(q['U']).astype(np.float32).ravel());bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free();me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(sharp));me.calc_loop_triangles()
        L=len(me.loops);vi=np.empty(L,np.int32);me.loops.foreach_get('vertex_index',vi);N=np.empty(L*3,np.float32);me.corner_normals.foreach_get('vector',N);u=np.empty(L*2,np.float32);me.uv_layers['uv'].uv.foreach_get('vector',u);T=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',T);p=P[vi].astype(np.float32);c=np.round(np.clip(K[vi],0,1.6)/1.6*255).astype(np.uint8);tt+=len(T)//3;b=n[4:] if n.startswith('soft') and n[4:] in COL else n;g=n.startswith('glow')
        z=dict(name=n,pbrMetallicRoughness=dict(metallicFactor=.6 if b=='metal' else 0,roughnessFactor=.55 if b=='metal' else .82 if b=='wood' else .95))
        if b in PIC:
            z['pbrMetallicRoughness']['baseColorTexture']=img(PIC[b][0])
            if PIC[b][1]:z['normalTexture']=img(PIC[b][1])
        if b in COL:z['pbrMetallicRoughness']['baseColorFactor']=[*COL[b],1]
        if g:z['emissiveFactor']=[1,.62,.25];z['pbrMetallicRoughness']['baseColorFactor']=[1,.7,.35,1]
        at=dict(POSITION=A(p,5126,'VEC3',min=p.min(0).tolist(),max=p.max(0).tolist()),NORMAL=A(N.reshape(-1,3),5126,'VEC3'),TEXCOORD_0=A(u.reshape(-1,2),5126,'VEC2'),COLOR_0=A(np.repeat(c[:,None],4,1),5121,'VEC4',normalized=True));mats.append(z);meshes.append(dict(name=n,primitives=[dict(attributes=at,indices=A(T.astype(np.uint32),5125,'SCALAR',34963),material=len(mats)-1)]));nodes.append(dict(name=n,mesh=len(meshes)-1))
    js=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' + ravine/tools/remaster',raw=1),scene=0,scenes=[dict(name=title,nodes=list(range(len(nodes))),extras={**extras,'lanterns':LAMPS})],nodes=nodes,meshes=meshes,materials=mats,textures=tex,images=imgs,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],accessors=acc,bufferViews=views,buffers=[dict(byteLength=off)])
    s=json.dumps(js,separators=(',',':')).encode();s+=b' '*(-len(s)%4);open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+off)+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',off,0x004E4942)+b''.join(bin));print('modelled',path,tt,'tris',{k:sum(len(f)-2 for f in q['F']) for k,q in S.items()},flush=True)
