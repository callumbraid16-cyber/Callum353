"""Four parked cars modelled in Blender: a smooth body from a simple cage, then windows, lamps, grilles, door gaps and wheel arches cut into the skin and set in,
with wheels, mirrors, seats and small parts built on top. python cars.py [out.glb]  ->  ../../cars.glb
Colours carry how rough and metallic each part is: alpha = rough/2, plus .5 for metal."""
import bpy,bmesh,sys
from kit import *
import kit
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
# colour (linear), rough, metal
MAT=dict(paint=((1,1,1),.3,0),black=((.006,.006,.007),.45,0),gloss=((.004,.004,.005),.08,0),plastic=((.016,.016,.017),.8,0),gap=((.0015,.0015,.0015),1,0),glass=((.010,.014,.016),.04,0),cover=((.9,.93,.95),.03,0),house=((.42,.43,.45),.22,1),lamp=((.86,.9,.95),.12,1),drl=((1,1,1),.2,0),tail=((.30,.004,.006),.12,0),tail2=((.62,.02,.02),.15,0),amber=((.75,.2,.01),.15,0),plate=((.80,.52,.02),.45,0),platef=((.80,.80,.76),.45,0),ink=((.006,.006,.006),.5,0),tyre=((.012,.012,.012),.9,0),rim=((.50,.52,.54),.28,1),disc=((.24,.23,.22),.4,1),chrome=((.78,.79,.8),.1,1),seat=((.022,.022,.025),.9,0),lining=((.05,.05,.052),.95,0),dash=((.012,.012,.013),.7,0))
KEYS=list(MAT)
def quad(m,*p):
    p=[V(*q) for q in p]
    if np.linalg.norm(cross(p[2]-p[0],p[3]-p[1]))>1e-9:kit.quad(m,*p)
# every station, nose to tail: z, half widths and heights of eight points from the sill up and over to the middle
def cage(k):
    lo=(.72,.79,.82,.82)
    if k=='van':
        S=[(2.45,(.52,.66,.72,.73,.70,.54,.30,0),(.34,.40,.54,.72,.84,.885,.90,.905)),(2.37,(.78,.86,.89,.89,.85,.68,.37,0),(.28,.36,.54,.76,.93,.985,1.01,1.015)),(2.2,(.86,.93,.945,.945,.90,.73,.40,0),(.26,.35,.55,.82,1.0,1.06,1.085,1.09)),(1.95,(.89,.955,.965,.965,.93,.78,.43,0),(.26,.35,.56,.88,1.075,1.13,1.155,1.16)),
           (1.74,(.90,.965,.97,.97,.945,.83,.46,0),(.26,.35,.56,.92,1.13,1.19,1.215,1.22)),(1.0,(.90,.965,.97,.97,.95,.805,.53,0),(.26,.35,.56,.92,1.15,1.80,1.935,1.955)),(.82,(.90,.965,.97,.97,.95,.825,.56,0),(.26,.35,.56,.92,1.15,1.84,1.985,2.01)),(-.2,(.90,.965,.97,.97,.955,.85,.58,0),(.26,.35,.56,.92,1.15,1.86,2.005,2.03)),
           (-1.5,(.90,.965,.97,.97,.955,.85,.58,0),(.26,.35,.56,.92,1.15,1.86,2.005,2.03)),(-2.3,(.89,.955,.96,.96,.945,.84,.57,0),(.27,.36,.56,.92,1.15,1.84,1.98,2.0)),(-2.43,(.86,.93,.94,.94,.925,.82,.55,0),(.30,.38,.56,.92,1.15,1.79,1.92,1.94)),(-2.46,(.80,.88,.90,.90,.885,.77,.5,0),(.36,.43,.58,.92,1.14,1.70,1.83,1.85))]
        return S,dict(W=.97,L=2.45,lo=.27,co=4,wt=5,re=9,tb=10,r=.355,zf=1.60,zr=-1.52,belt=1.15,rail=1.83,roof=2.02)
    S=[(2.11,(.44,.56,.62,.64,.61,.47,.26,0),(.26,.31,.43,.57,.665,.71,.72,.725)),(2.05,(.69,.76,.79,.80,.765,.60,.33,0),(.215,.28,.44,.61,.72,.765,.785,.79)),(1.92,(.79,.85,.873,.875,.845,.68,.38,0),(.195,.28,.46,.66,.785,.825,.845,.85)),(1.62,(.84,.885,.895,.90,.872,.715,.40,0),(.185,.28,.48,.72,.865,.90,.922,.93)),(1.26,(.855,.892,.90,.905,.882,.74,.42,0),(.185,.28,.49,.755,.918,.95,.972,.98)),
       (1.0,(.86,.893,.90,.905,.885,.765,.435,0),(.185,.28,.49,.77,.945,.98,1.005,1.015)),(.20,(.86,.893,.90,.905,.888,.672,.45,0),(.185,.28,.49,.785,.97,1.375,1.437,1.45)),(.06,(.86,.893,.90,.905,.888,.683,.455,0),(.185,.28,.49,.785,.972,1.395,1.462,1.478)),(-.5,(.86,.893,.90,.905,.89,.69,.46,0),(.185,.28,.49,.79,.98,1.405,1.475,1.492)),
       (-1.2,(.86,.893,.90,.905,.89,.675,.45,0),(.185,.28,.49,.80,.995,1.38,1.45,1.467)),(-1.72,(.845,.882,.89,.895,.875,.645,.44,0),(.195,.285,.49,.81,1.005,1.335,1.40,1.415)),(-1.96,(.80,.855,.87,.873,.848,.67,.42,0),(.215,.30,.49,.80,.99,1.035,1.055,1.06)),(-2.06,(.74,.81,.835,.84,.81,.65,.40,0),(.245,.32,.49,.74,.90,.94,.955,.96)),(-2.11,(.56,.68,.74,.76,.73,.56,.32,0),(.30,.35,.49,.66,.78,.82,.83,.835))]
    I=dict(W=.905,L=2.11,lo=.20,co=5,wt=6,re=10,tb=11,r=.335,zf=1.33,zr=-1.33,belt=.975,rail=1.385,roof=1.49)
    if k=='saloon':
        A=S[:9];w=S[9][1];y=S[9][2]
        A=[(z+.13,a,tuple(q-.02 if q>1.2 else q for q in b)) for z,a,b in A]
        A+=[(-.92,(.86,.893,.90,.905,.89,.67,.45,0),(.185,.28,.49,.80,.99,1.35,1.415,1.43)),(-1.68,(.855,.888,.895,.90,.88,.72,.43,0),(.19,.28,.49,.81,1.0,1.045,1.068,1.075)),(-2.0,(.83,.87,.88,.885,.862,.70,.42,0),(.20,.29,.49,.81,1.0,1.04,1.06,1.066)),(-2.17,(.78,.84,.855,.86,.835,.68,.41,0),(.225,.31,.49,.79,.965,1.01,1.03,1.036)),(-2.27,(.72,.79,.82,.825,.795,.64,.39,0),(.25,.33,.49,.72,.86,.90,.91,.915)),(-2.32,(.56,.68,.74,.76,.73,.56,.32,0),(.30,.36,.49,.65,.75,.79,.80,.805))]
        return A,{**I,'L':2.24,'back':2.32,'re':9,'tb':10,'zf':1.45,'zr':-1.36,'roof':1.47,'rail':1.36}
    if k=='suv':
        f=lambda y:y*1.10+.075 if y<1.0 else y*1.095+.08
        S=[(z*1.045+(-.05 if -1.8<z<-1.6 else 0),tuple(q*1.028 for q in a),tuple(f(y) for y in b)) for z,a,b in S]
        return S,dict(W=.93,L=2.205,lo=.295,co=5,wt=6,re=10,tb=11,r=.372,zf=1.38,zr=-1.36,belt=1.148,rail=1.597,roof=1.712)
    return S,I
def build(kind,lod):
    S,I=cage(kind);W,L,lo,r,zf,zr,belt,rail,rf=(I[q] for q in('W','L','lo','r','zf','zr','belt','rail','roof'));Lb=I.get('back',L if kind!='van' else 2.46);van=kind=='van';suv=kind=='suv';sal=kind=='saloon';co,wt,re_,tb=(I[q] for q in('co','wt','re','tb'));ns=len(S)
    bm=bmesh.new();V_=[]
    for z,w,y in S:V_.append([(bm.verts.new((a,b,z)),bm.verts.new((-a,b,z)) if a else None) for a,b in zip(w,y)])
    for q in V_:q[7]=(q[7][0],q[7][0])
    def face(a):f=bm.faces.new(list(dict.fromkeys(a)));f.smooth=True
    for i in range(ns-1):
        for j in range(7):
            for s in(0,1):q=[V_[i][j][s],V_[i+1][j][s],V_[i+1][j+1][s],V_[i][j+1][s]];face(q if s==0 else q[::-1])
    for i,fl in((0,0),(ns-1,1)):
        for j in range(7):q=[V_[i][j][0],V_[i][j+1][0],V_[i][j+1][1],V_[i][j][1]];face(q if not fl else q[::-1])
    cr=bm.edges.layers.float.new('crease_edge');at={}
    for i in range(ns):
        for j in range(8):
            for v in V_[i][j]:at[v]=(i,j)
    for e in bm.edges:
        (i,j),(m,n)=at[e.verts[0]],at[e.verts[1]]
        if j==n and i!=m:   # along the car
            lo_i=min(i,m);cab=co<=lo_i<tb
            e[cr]={1:.35,4:.62 if cab else .5 if 1<lo_i<ns-2 else .25,5:.42 if cab else .34 if lo_i>=1 else .1}.get(j,0)
        elif i==m and j!=n:
            t=min(j,n);e[cr]={co:.8 if t>=5 else 0,wt:.25 if t>=5 else 0,re_:.55 if t>=5 else 0,tb:.6 if t>=5 else 0,1:.18,ns-2:.2}.get(i,0)
            if van and i>=ns-2:e[cr]=.5
            if sal and i==tb+2 and t>=5:e[cr]=.6
    me=bpy.data.meshes.new('car');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('car',me);bpy.context.scene.collection.objects.link(o)
    def sub(l):
        for m in list(o.modifiers):o.modifiers.remove(m)
        if l:m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=l
        bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());b_=bmesh.new();b_.from_mesh(e.to_mesh());e.to_mesh_clear();return b_
    fine=sub(4);bmesh.ops.recalc_face_normals(fine,faces=fine.faces);bmesh.ops.triangulate(fine,faces=fine.faces);fine.verts.index_update();fine.normal_update();co_=[v.co.copy() for v in fine.verts];fn=[v.normal.copy() for v in fine.verts];tr=[[v.index for v in f.verts] for f in fine.faces];T=BVHTree.FromPolygons(co_,tr);fine.free()
    def smooth(p):
        h=T.find_nearest(p);t=tr[h[2]];a,b,c=(co_[q] for q in t);v0,v1,v2=b-a,c-a,h[0]-a;d00,d01,d11,d20,d21=v0.dot(v0),v0.dot(v1),v1.dot(v1),v2.dot(v0),v2.dot(v1);dn=(d00*d11-d01*d01) or 1;vv=(d11*d20-d01*d21)/dn;ww=(d00*d21-d01*d20)/dn;return(fn[t[0]]*(1-vv-ww)+fn[t[1]]*vv+fn[t[2]]*ww).normalized()
    if lod<0:   # far away: about a hundred triangles
        bpy.data.objects.remove(o);out=[[],[]];ST=[1,3,co,wt,re_,tb];RW=[0,3,5,7]
        def add(q,m):
            for t in((0,1,2),(0,2,3)):
                p=[V(*q[i]) for i in t];n=[V(*smooth(BV(x))) for x in p]
                if np.linalg.norm(cross(p[1]-p[0],p[2]-p[0]))<1e-6:continue
                if np.dot(cross(p[1]-p[0],p[2]-p[0]),sum(n))<0:p=p[::-1];n=n[::-1]
                c,ro,mt=MAT[m];out[m!='paint']+=[(*x,*y,*c,ro/2+mt*.5) for x,y in zip(p,n)]
        at_=lambda i,j,s:(S[ST[i]][1][RW[j]]*s*.985,S[ST[i]][2][RW[j]],S[ST[i]][0])
        for i in range(5):
            for j in range(3):
                g=(j==1 and i in(2,3)) or (j==2 and i==2) or(j==2 and i==4 and not van)
                if van and j==1 and i==3:g=False
                for s_ in(-1,1):add([at_(i,j,s_),at_(i+1,j,s_),at_(i+1,j+1,s_),at_(i,j+1,s_)],'glass' if g else 'paint')
        e=[(ns-1,)];ST+=[ns-1]
        for j in range(3):
            for s_ in(-1,1):add([at_(5,j,s_),at_(6,j,s_),at_(6,j+1,s_),at_(5,j+1,s_)],'paint')
        for i in(0,6):
            for j in range(3):add([at_(i,j,1),at_(i,j,-1),at_(i,j+1,-1),at_(i,j+1,1)],'paint')
        for z in(zf,zr):
            for s_ in(-1,1):x=s_*(W+.01);add([(x,.02,z-.24),(x,.02,z+.24),(x,.6,z+.24),(x,.6,z-.24)],'tyre')
        for s_ in(-1,1):add([(s_*W*.55,lo+.36,L+.01),(s_*W*.86,lo+.38,L-.06),(s_*W*.86,lo+.48,L-.06),(s_*W*.55,lo+.46,L+.01)],'drl');add([(s_*W*.62,belt*.74,-Lb-.01),(s_*W*.88,belt*.74,-Lb+.03),(s_*W*.88,belt*.9,-Lb+.03),(s_*W*.62,belt*.9,-Lb-.01)],'tail2')
        return{k:(np.array(q)[:,:3],np.array(q)[:,3:6],np.array(q)[:,6:],np.arange(len(q)).reshape(-1,3)) for k,q in zip(('paint','trim'),out)}
    bm=sub([1,1,2][lod]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bpy.data.objects.remove(o);out=dict(P=[],N=[],M=[]);K=KEYS.index;big=9
    def tri(p,n,m):out['P']+=[tuple(q) for q in p];out['N']+=[tuple(q) for q in n];out['M'].append(K(m))
    def rbox(m,x,y,z,a,h,c,r_):
        """a box with rounded corners and smooth shading"""
        m=m.rstrip('~');E=(a/2,h/2,c/2);r_=min(r_,*E);ks=[-1,-.55,0] if lod==2 else[-1,0];sg=lambda E_:[-E_+r_*(1+k) for k in ks]+[E_-r_*(1+k) for k in ks[::-1]]
        for ax in range(3):
            i,j=(ax+1)%3,(ax+2)%3;U,W_=sg(E[i]),sg(E[j])
            for s in(-1,1):
                def pt(u,w):
                    p=[0,0,0];p[ax]=s*E[ax];p[i]=u;p[j]=w;q=[max(-e_+r_,min(e_-r_,v)) for v,e_ in zip(p,E)];n=BV([a_-b_ for a_,b_ in zip(p,q)]).normalized();return BV(q)+n*r_+BV((x,y,z)),n
                for u0,u1 in zip(U,U[1:]):
                    for w0,w1 in zip(W_,W_[1:]):
                        if u1-u0<1e-6 or w1-w0<1e-6:continue
                        P=[pt(u0,w0),pt(u1,w0),pt(u1,w1),pt(u0,w1)];P=P if s>0 else P[::-1]
                        for t in((0,1,2),(0,2,3)):tri([P[k][0] for k in t],[P[k][1] for k in t],m)
    def inside(H,only):return[f for f in bm.faces if (only is None or KEYS[f.material_index] in only) and all((f.calc_center_median()-a).dot(q)<0 for a,q in H)]
    def pane(H,m,rim=None,w=.012,d=.012,only=('paint',),keep=False):
        """a piece of the skin inside flat edges (point, way out) gets its own colour. With rim it is set in, with a seal round it"""
        H=[(BV(p),BV(q).normalized()) for p,q in H]
        for p,q in H:
            near=[f for f in bm.faces if all(any((v.co-a).dot(c)<1e-4 for v in f.verts) for a,c in H)];bmesh.ops.bisect_plane(bm,geom=list(set(near)|{x for f in near for x in f.edges}|{x for f in near for x in f.verts}),dist=1e-4,plane_co=p,plane_no=q)
        fs=inside(H,only)
        for f in fs:f.material_index=K(m)
        if keep and lod==2:   # a clear cover where the skin was
            for f in fs:
                vs=[v.co.copy() for v in f.verts]
                for i in range(1,len(vs)-1):q=[vs[0],vs[i],vs[i+1]];tri(q,[smooth(x) for x in q],'cover')
        if rim and lod and fs:
            bmesh.ops.remove_doubles(bm,verts=list({v for f in fs for v in f.verts}),dist=.0012);fs=[f for f in inside(H,None) if f.material_index==K(m)]
            def step(w,d):   # set in by w and down by d, without letting any corner shoot off
                nonlocal fs
                vs=list({v for f in fs for v in f.verts});kd=KDTree(len(vs))
                for i,v in enumerate(vs):kd.insert(v.co,i)
                kd.balance();q=bmesh.ops.inset_region(bm,faces=fs,thickness=w,depth=0,use_boundary=True,use_even_offset=True)
                for f in q['faces']:f.material_index=K(rim)
                fs=[f for f in fs if f.is_valid];mv={v:v.normal.copy() for f in fs for v in f.verts};av=sum((f.normal*f.calc_area() for f in fs),BV((0,0,0))).normalized()
                for v in mv:
                    c,_,D=kd.find(v.co)
                    if D>w*1.7:v.co=c+(v.co-c)*(w*1.4/D)
                    v.co-=av*d
            step(w,0);step(.0015,d)
        return fs
    X=lambda s,a:((s*a,0,0),(-s,0,0));Y0=lambda y:((0,y,0),(0,-1,0));Y1=lambda y:((0,y,0),(0,1,0));Z0=lambda z:((0,0,z),(0,0,-1));Z1=lambda z:((0,0,z),(0,0,1))
    def edge(a,b_,out_):d=(b_[0]-a[0],b_[1]-a[1]);q=(-d[1],d[0]);q=q if q[0]*out_[0]+q[1]*out_[1]>0 else(d[1],-d[0]);return((0,a[1],a[0]),(0,q[1],q[0]))   # through two (z,y) points
    def exy(s,a,b_,out_):d=(b_[0]-a[0],b_[1]-a[1]);q=(-d[1],d[0]);q=q if q[0]*out_[0]+q[1]*out_[1]>0 else(d[1],-d[0]);return((s*a[0],a[1],0),(s*q[0],q[1],0))      # through two (x,y) points
    # where the skin is, from the front, the back or the side
    def skin(x,y,z,d):
        h=T.ray_cast(BV((x,y,z))-BV(d)*6,BV(d));return h[0] if h[0] else BV((x,y,z))
    def strip(m,P,d,h,off,back=.02,up=(0,1,0)):
        """a moulding that follows the skin: points on it, seen along d, h high, standing off it"""
        Q=[]
        for p in P:
            hq=T.ray_cast(BV(p)-BV(d)*6,BV(d))[0]
            if hq and (not Q or abs((hq-Q[-1]).dot(BV(d)))<.13):Q.append(hq)
        if len(Q)<2:return
        u=BV(up)*h/2;n=-BV(d);rows=[(q-u+n*(off-back),q-u+n*off,q+u+n*off,q+u+n*(off-back)) for q in Q]
        def q4(a,b,c,e,want):
            f=(b-a).cross(c-a)
            if f.length<1e-9:f=(c-a).cross(e-a)
            if f.length<1e-9:return
            f.normalize();v=[a,b,c,e]
            if f.dot(want)<0:v=v[::-1];f=-f
            tri((v[0],v[1],v[2]),(f,)*3,m);tri((v[0],v[2],v[3]),(f,)*3,m)
        for a,b in zip(rows,rows[1:]):q4(a[1],b[1],b[2],a[2],n);q4(a[0],b[0],b[1],a[1],-u);q4(a[2],b[2],b[3],a[3],u)
        for a,s in((rows[0],Q[0]-Q[-1]),(rows[-1],Q[-1]-Q[0])):q4(*a,s)
    LN=lambda a,b,n:[a+(b-a)*i/n for i in range(n+1)]
    F_,Bk=(0,0,-1),(0,0,1)
    if 1:
        # ---- windows ----
        cz,wz=S[co][0],S[wt][0];cy=S[co][2][7];zA=lambda y:cz+(wz-cz)*(y-cy)/(S[wt][2][7]-cy)-.17
        y0,y1=belt+.022,rail-.045;B0,B1=(-.33,-.43) if not van else(.18,.10)
        for s in(-1,1):
            side=[Y0(y0),Y1(y1),X(s,W*.4)];fr=edge((zA(y0),y0),(zA(y1),y1),(1,0))
            if not van:
                e0,e1=dict(hatch=(-1.36,-1.20),suv=(-1.72,-1.56),saloon=(-1.28,-.98))[kind];rr_=edge((e0,y0),(e1,y1),(-1,0));pane(side+[fr,rr_],'gloss',None);q=('gloss',)
                pane(side+[edge((zA(y0)-.02,y0),(zA(y1)-.02,y1),(1,0)),Z0(B0)],'glass','black',.010,.012,q);sp=-1.02 if not suv else -1.12
                pane(side+[Z1(B1),Z0(sp)],'glass','black',.010,.012,q);pane(side+[Z1(sp-.022),edge((e0+.02,y0),(e1+.02,y1),(-1,0))],'glass','black',.010,.012,q)
            else:pane(side+[fr,Z0(B0)],'glass','black',.014,.012)
        a,c,x0,x1=((cy+.035,S[wt][2][7]-.045,.80,.665) if not van else(cy+.05,S[wt][2][7]-.09,.86,.76));pane([Y0(a),Y1(c),Z0(wz-.02),*[exy(s,(W*x0,a),(W*x1,c),(1,0)) for s in(-1,1)]],'glass','black',.022,.008)
        if not van:
            a,c=((1.075,1.36) if kind=='hatch' else(1.27,1.565) if suv else(1.095,1.375));z=S[re_][0]+(.02 if not sal else .04);pane([Y0(a),Y1(c),Z1(z),*[exy(s,(W*.70,a),(W*.62,c),(1,0)) for s in(-1,1)]],'glass','black',.022,.008)
        else:
            for s in(-1,1):pane([Y0(1.2),Y1(1.68),Z1(-2.3),X(s,.09),exy(s,(.80,1.2),(.73,1.68),(1,0))],'glass','black',.02,.01)
        # ---- lamps ----
        hy=dict(hatch=(.60,.745),saloon=(.60,.735),suv=(.755,.905),van=(.80,1.0))[kind];xi=.50 if not van else .60
        for s in(-1,1):
            H=[exy(s,(W*xi,hy[0]+.035),(W*1.0,hy[0]-.0),(0,-1)),exy(s,(W*xi,hy[1]-.035),(W*1.0,hy[1]+.035),(0,1)),exy(s,(W*xi-.0,hy[0]),(W*(xi+.05),hy[1]),(-1,0)),Z0(L-.40 if not van else L-.36)];pane(H,'house' if lod==2 else 'lamp','gloss',.007,.045 if lod==2 else .004,keep=True)
        if van:
            for s in(-1,1):pane([Y0(.72),Y1(1.16),X(s,.80),Z1(-2.32)],'tail','black',.006,.004)
        else:
            t0,t1=dict(hatch=(.78,.955),saloon=(.80,.945),suv=(.95,1.13))[kind]
            for s in(-1,1):pane([exy(s,(W*.5,t0+.03),(W,t0),(0,-1)),Y1(t1),X(s,W*(.56 if not sal else .52)),Z1(-Lb+.30)],'tail','black',.006,.004)
        # ---- grille, lower intake, bumpers, sills ----
        inner=lod>0
        gy=dict(hatch=(.585,.665),saloon=(.53,.68),suv=(.68,.86),van=(.70,.86))[kind];gx=dict(hatch=.47,saloon=.36,suv=.42,van=.54)[kind];pane([Y0(gy[0]),Y1(gy[1]),Z0(L-.3),*[exy(s,(W*gx*.9,gy[0]),(W*gx,gy[1]),(1,0)) for s in(-1,1)]],'gap','gloss',.01,.03)
        iy=(lo+.075,lo+.205) if not van else(lo+.12,lo+.28);pane([Y0(iy[0]),Y1(iy[1]),Z0(L-.3),*[exy(s,(W*.60,iy[0]),(W*.52,iy[1]),(1,0)) for s in(-1,1)]],'gap','black',.012,.03)
        for s in(-1,1) if inner else():pane([Y0(iy[0]+.02),Y1(iy[1]+.03),Z0(L-.32),exy(s,(W*.68,iy[0]),(W*.64,iy[1]),(-1,0)),X(-s,-W*.83)],'black','black',.008,.018)
        low=lo+.055 if not(suv or van) else lo+.12
        pane([Y1(low)],'plastic')
        pane([Y1(lo+.19 if not van else lo+.30),Z1(-Lb+.32),X(1,-W*.72),X(-1,-W*.72)],'plastic') if inner else None
        if van:pane([Y1(lo+.30),Z0(L-.5)],'plastic')
    if lod:
        # ---- wheel arches ----
        R_=r+(.05 if not(suv or van) else .06);cyw=r+.012;n=[0,20,32][lod]
        for z in(zf,zr):
            for s in(-1,1):
                HP=[]
                for k in range(n//2+1):
                    a=math.pi*k/(n//2);nn=BV((0,math.sin(a),math.cos(a)));p=BV((0,cyw,z))+nn*R_;HP.append((p,nn))
                    kp=[f for f in bm.faces if f.calc_center_median().x*s>.35 and abs(f.calc_center_median().z-z)<R_+.4 and f.calc_center_median().y<cyw+R_+.25 and any((v.co-p).dot(nn)<0 for v in f.verts)]
                    bmesh.ops.bisect_plane(bm,geom=list(set(kp)|{e for f in kp for e in f.edges}|{q for f in kp for q in f.verts}),dist=1e-4,plane_co=p,plane_no=nn)
                bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().x*s>.45 and all((f.calc_center_median()-p).dot(q)<0 for p,q in HP)],context='FACES')
                # a lip round the arch: rolled in, or wide plastic on the SUV
                clad=suv;wd=.055 if clad else .016;of=.014 if clad else .005;ln=[];nk=n if lod==2 else n//2+2
                for k in range(nk+1):
                    a=-.10+(math.pi+.20)*k/nk;c,s_=math.cos(a),math.sin(a);p=lambda q:BV((0,cyw+s_*q,z+c*q));o_=lambda q:skin(0,p(q).y,p(q).z,(-s,0,0)).x*s
                    xa,xb=o_(R_+.004),o_(R_+wd);u=BV((0,s_,c));ln.append([BV((s*xb,0,0))+p(R_+wd),BV((s*(xb+of),0,0))+p(R_+wd-.006),BV((s*(xa+of+.004),0,0))+p(R_+.002),BV((s*(xa-.02),0,0))+p(R_-.012),BV((s*(xa-.24),0,0))+p(R_-.004),u])
                for a,b in zip(ln,ln[1:]):
                    for j,(nx,nu) in enumerate(((.3,1),(1,.25),(.5,-1),(0,-1))):
                        q=[a[j],b[j],b[j+1],a[j+1]];m=('plastic' if clad else 'paint') if j<3 else 'gap';na,nb=((BV((s*nx,0,0))+x[5]*nu).normalized() for x in(a,b))
                        if (q[1]-q[0]).cross(q[2]-q[0]).dot(na)<0:q=q[::-1];nn=[na,nb,nb,na][::-1]
                        else:nn=[na,nb,nb,na]
                        tri((q[0],q[1],q[2]),(nn[0],nn[1],nn[2]),m);tri((q[0],q[2],q[3]),(nn[0],nn[2],nn[3]),m)
        if lod==2:
            # ---- door, bonnet and boot gaps ----
            g=.0045;sk=lo+.10 if not(suv or van) else lo+.13
            def gap(H,only=('paint','plastic')):pane(H,'gap',None,only=only)
            lines=dict(hatch=((.92,.80),(-.38,-.38),(-1.02,-1.16)),saloon=((1.02,.92),(-.38,-.38),(-1.0,-1.14)),suv=((.94,.82),(-.38,-.38),(-1.02,-1.24)),van=((1.32,1.24),(.12,.12),(-.98,-.98)))[kind]
            for s in(-1,1):
                for i,(a,b) in enumerate(lines):   # low end, high end
                    yb=belt+.02 if not(van and i) else rail-.02;d_=(b-a);lo_y=sk if not(i==2 and not van) else zr*0+.60
                    p=lambda e:edge((a+e,sk),(b+e,yb),(1 if e>0 else -1,0));gap([p(g),p(-g),Y0(lo_y),Y1(yb),X(s,W*.5)])
                gap([Y0(sk-g),Y1(sk+g),Z1(lines[0][0]),Z0(lines[1][0] if not van else lines[2][0]),X(s,W*.5)])
                if not van:gap([Y0(sk-g),Y1(sk+g),Z1(lines[1][0]),Z0(zr+R_+.02),X(s,W*.5)])
                else:gap([Y0(rail-.02-g),Y1(rail-.02+g),Z1(.12),Z0(-.98),X(s,W*.5)]);gap([Y0(1.02-g),Y1(1.02+g),Z1(-.98),Z0(-2.2),X(s,W*.5)])
                # bonnet sides
                hx=W*(.80 if not van else .82);gap([((s*(hx+g),0,0),(s,0,0)),((s*(hx-g),0,0),(-s,0,0)),Z0(cz+.02),Z1(L-.16),Y0(hy[1])])
            zz=L-.115 if not van else L-.12;gap([Z1(zz+g),Z0(zz-g),X(1,-W*.8),X(-1,-W*.8),Y0(hy[1]-.02)])
            ty=dict(hatch=.62,suv=.76,saloon=.70,van=.5)[kind];hw=W*(.74 if not van else .84);gap([Y0(ty-g),Y1(ty+g),Z1(-Lb+.3),X(1,-hw),X(-1,-hw)])
            if van:gap([((g,0,0),(1,0,0)),((-g,0,0),(-1,0,0)),Z1(-2.2),Y0(ty),Y1(1.86)])
            else:
                top=belt-.02 if not sal else 1.2
                for s in(-1,1):gap([((s*(hw+g),0,0),(s,0,0)),((s*(hw-g),0,0),(-s,0,0)),Z1(-Lb+.5),Y0(ty),Y1(top)],('paint','tail','plastic'))
                if sal:gap([Z1(S[tb][0]+.03+g),Z0(S[tb][0]+.03-g),X(1,-hw),X(-1,-hw),Y0(.98)])
    glass=[f for f in bm.faces if KEYS[f.material_index]=='glass'] if lod==2 else []
    if lod==2:   # the inside of the shell above the doors, dark, a little way in
        for f in list(bm.faces):
            c=f.calc_center_median()
            if KEYS[f.material_index] in('paint','gloss','black') and c.y>belt-.02 and S[co][0]-.05>c.z>-Lb+.1:
                vs=[v.co-f.normal*.022 for v in f.verts][::-1]
                for i in range(1,len(vs)-1):tri((vs[0],vs[i],vs[i+1]),(-f.normal,)*3,'lining')
    bmesh.ops.triangulate(bm,faces=bm.faces)
    for f in bm.faces:
        ps=[v.co.copy() for v in f.verts];m=KEYS[f.material_index];ns_=[smooth(p) for p in ps]
        if m in('black','gloss','gap') and max(q.dot(f.normal) for q in ns_)<.75:ns_=[f.normal.copy()]*3
        tri(ps,ns_,m)
    bm.free()
    # ---- parts made of simple pieces ----
    old=dict(kit.M);kit.M.clear();f=F((0,0,0),0)
    for k in MAT:C[k+'~']=(0,1)
    if lod:
        ns1=8 if lod==2 else 4
        # grille bars, badge, plates, the bright line in each lamp
        gz=[W*gx*.86*t for t in LN(-1,1,ns1)]
        nb=dict(hatch=1,saloon=5,suv=3,van=3)[kind]
        for i in range(nb):y=gy[0]+(gy[1]-gy[0])*(i+1)/(nb+1);strip('chrome' if kind in('saloon','suv') else 'gloss',[(x,y,0) for x in gz],F_,.012 if nb>1 else .014,-.006,.02)
        if lod==2:
            for i in range(3):strip('black',[(W*.5*t,iy[0]+(iy[1]-iy[0])*(i+1)/4,0) for t in LN(-1,1,6)],F_,.01,-.012,.02)
            if kind!='van':strip('chrome',[(W*gx*.98*t,gy[1]+.004,0) for t in LN(-1,1,8)],F_,.009,.003,.02)
        py=(iy[1]+gy[0])/2 if kind!='saloon' else iy[1]+.05
        if kind=='hatch':py=.47
        def plate(m,y,d,z):
            q=skin(0,y,0,d).z+(-d[2])*z
            for s in(1,):f.b(m+'~',0,y,q,.52,.111,.012);
            if lod==2:F((0,y,q+(-d[2])*.0065),0 if d[2]<0 else math.pi).text(dict(hatch='SK19 RVN',suv='SF22 KMO',saloon='SH17 DWL',van='SD20 TFJ')[kind],0,0,0,.46,.074,'ink~','heavy',.002)
        plate('platef',py,F_,.008);plate('plate',dict(hatch=.70,saloon=.84,suv=.87,van=.62)[kind],Bk,.008)
        by=(gy[0]+gy[1])/2 if kind!='hatch' else .715;bz=T.ray_cast(BV((0,by,9)),BV((0,0,-1)))[0].z;rbox('chrome',0,by,bz+.002,.115,.078,.03,.036);rbox('gloss',0,by,bz+.012,.075,.044,.016,.02)
        if not van:by=dict(hatch=.93,saloon=.955,suv=1.09)[kind];bz=T.ray_cast(BV((0,by,-9)),BV((0,0,1)))[0].z;rbox('chrome',0,by,bz,.10,.066,.02,.03)
        for s in(-1,1):
            yl=lambda t:hy[0]+.03-.022*t
            strip('drl',[(s*W*(xi+.05+.40*t),yl(t)+.018,0) for t in LN(0,1,ns1)],F_,.013,-.012 if lod==2 else .004,.02)
            if lod==2:
                for x,ra in((W*(xi+.17),.043),(W*(xi+.31),.043)):
                    y=(hy[0]+hy[1])/2+.012;q=skin(s*x,y,0,F_);z=q.z-.03;N_=18
                    for R0,z0,R1,z1,m in((ra+.008,.012,ra+.004,.018,'chrome'),(ra+.004,.018,ra-.004,.0,'house'),(ra-.004,.0,ra*.55,.017,'lamp'),(ra*.55,.017,.0005,.023,'lamp')):
                        for k in range(N_):
                            a,b=k*2*math.pi/N_,(k+1)*2*math.pi/N_;P=[(s*x+math.cos(t)*R,y+math.sin(t)*R,z+dz) for R,dz,t in((R0,z0,a),(R1,z1,a),(R1,z1,b),(R0,z0,b))];quad(m+'~',*P)
                q=skin(s*W*.75,iy[0]+.075,0,F_);rbox('lamp~',s*W*.745,iy[0]+.075,q.z-.012,.07,.04,.03,.008)
            # rear lamps: a brighter line, an indicator and a reverse lamp
            if van:
                for y,m in((.80,'drl'),(.93,'amber'),(1.06,'tail2')):strip(m,[(s*x,y,0) for x in(.835,.87,.90)],Bk,.09,.004,.02)
            else:
                xs=[s*W*(.60 if not sal else .56)+s*W*.33*t for t in LN(0,1,5)];strip('tail2',[(x,t1-.035,0) for x in xs],Bk,.018,.004,.02);strip('tail2',[(x,t0+.055,0) for x in xs],Bk,.012,.004,.02);strip('drl',[(x,(t0+t1)/2+.012,0) for x in xs[:3]],Bk,.022,.003,.02)
            strip('tail2',[(s*W*t,lo+.225 if not van else lo+.33,0) for t in(.55,.62,.7,.76)],Bk,.022,.004,.02)
            # mirrors on a proper arm, handles
            mz=dict(hatch=.70,saloon=.82,suv=.74,van=1.17)[kind];my=belt+(.075 if not van else .16);mh=.135 if not van else .26;rbox('black~',s*(W-.005),belt+.022,mz,.15,.035,.07,.01);rbox('paint~' if not van else 'plastic~',s*(W+.115),my,mz+.012,.20,mh,.095,.03);rbox('black~',s*(W+.112),my,mz-.038,.185,mh-.018,.012,.005);f.b('chrome~',s*(W+.112),my,mz-.0455,.165,mh-.036,.004)
            if lod==2:rbox('amber~',s*(W+.20),my-.005,mz+.045,.03,.012,.05,.004)
            for z in((-.20,-.92) if not van else(.30,-.05)):
                y=belt-.085 if not van else belt-.10;q=skin(0,y,z,(-s,0,0));f.b('gap~',q.x-s*.002,y-.002,z,.012,.034,.12);rbox('paint~',q.x+s*.018,y,z,.018,.024,.17,.007)
            if lod==2 and not(van):strip('chrome' if kind in('saloon','suv') else 'black',[(0,belt+.012,z) for z in LN(lines[0][1]-.12,e0+.04,10)],(-s,0,0),.012,.004,.02)
            strip('plastic',[(0,lo+.045 if not(suv or van) else lo+.07,z) for z in LN(zf-R_-.03,zr+R_+.03,6)],(-s,0,0),.05 if not(suv or van) else .11,.012,.05)
            if suv:   # roof rails
                f.tube('chrome~',[(s*W*.70,rf-.085,.0),(s*W*.70,rf-.028,-.1),(s*W*.705,rf-.018,-.7),(s*W*.69,rf-.045,-1.42),(s*W*.69,rf-.11,-1.52)],.014,8 if lod==2 else 5)
        if van:
            for i in range(3):rbox('paint~',0,rf-.02,-.2-i*.75,1.3,.02,.05,.006)
            for s in(-1,1):strip('plastic',[(0,.66,z) for z in LN(1.12,-1.02,5)],(-s,0,0),.11,.014,.04)
        if lod==2:
            # wipers, aerial, exhaust, tow cover, rear wiper
            for x in(-.42,.22):
                pts=[]
                for t in LN(0,1,5):
                    X_=x+.52*t;y=cy+.045+.045*t*(1-t)+.02*t;q=skin(X_,y,0,F_);pts.append((X_,y+.008,q.z+.012))
                f.tube('black~',pts,.008,5);f.tube('black~',[(x-.02,cy+.01,skin(x,cy+.01,0,F_).z+.02),pts[2]],.008,5)
            if not van:
                rbox('gloss~',0,rf-.005,-.98 if not sal else -.62,.045,.05,.13,.018)
                for x in((-.5,) if kind=='hatch' else(-.5,.5)):
                    for k in range(12):a,b=k*math.pi/6,(k+1)*math.pi/6;quad('chrome~',*[(x+math.cos(t)*q,lo+.045+math.sin(t)*q,z) for t,q,z in((a,.036,-Lb+.03),(a,.036,-Lb-.012),(b,.036,-Lb-.012),(b,.036,-Lb+.03))]);quad('gap~',*[(x+math.cos(t)*q,lo+.045+math.sin(t)*q,-Lb-.004) for t,q in((a,.033),(b,.033),(b,.0004),(a,.0004))])
            if kind in('hatch','suv'):
                y=1.095 if kind=='hatch' else 1.29;pts=[(x,y+.02+.05*(x/.34 if x>0 else 0),skin(x,y+.03,0,Bk).z-.012) for x in(-.02,.12,.26,.34)];f.tube('black~',pts,.008,5);rbox('black~',-.02,y-.01,pts[0][2]-.004,.05,.05,.03,.01)
                sz=S[re_][0]-.045;rbox('gloss~',0,(1.375 if kind=='hatch' else 1.59),sz-.012,W*1.18,.02,.10,.008);f.b('tail2~',0,(1.37 if kind=='hatch' else 1.585),sz-.064,.26,.012,.006)
            # inside: dash, wheel, seats
            sy=lo+.22+(.14 if suv or van else 0);sz0=.12 if not van else .74;rbox('dash~',0,belt-.03,cz-.30,W*1.55,.14,.42,.04);f.b('seat~',0,lo+.12,-.2,W*1.6,.05,2.4)
            for s in(-1,1):
                for z in((sz0-.12,sz0-1.0) if not van else(sz0-.2,)):
                    rbox('seat~',s*.36,sy+.10,z-.05,.46,.16,.48,.05);g=F((s*.36,sy+.46,z-.34),0);rbox('seat~',s*.36,sy+.43,z-.32,.46,.60,.13,.05);rbox('seat~',s*.36,sy+.80,z-.34,.26,.17,.10,.04)
                f.b('lining~',s*(W-.075),belt-.16,-.3 if not van else .9,.03,.34,2.2 if not van else .9)
            if van:f.b('lining~',0,1.15,.05,W*1.72,1.5,.03)
            ce=V(.36,belt+.0,cz-.60);ring=[ce+V(math.cos(a)*.18,math.sin(a)*.165,-math.sin(a)*.075) for a in np.arange(17)/16*2*math.pi];f.tube('dash~',[tuple(q) for q in ring],.014,6);f.b('dash~',*ce,.30,.035,.03);rbox('black~',0,rail-.03+(0 if not van else -.02),wz-.02,.22,.06,.03,.012)
    if lod:
        for z in(zf,zr):f.b('gap~',0,r+.06,z,W*1.42,.62,r*2+.08)
        f.b('gap~',0,lo+.05,0,W*1.55,.08,L*1.62)
    # ---- wheels ----
    n=[8,18,36][lod]
    for z in(zf,zr):
        for s in(-1,1):
            x=s*(W-.030);g=F((x,r,z),0 if s>0 else math.pi);sn,cs=math.sin,math.cos
            def lathe(prof,n=n):
                """rings (distance out along the axle, radius, colour of the band up to the next ring), with smooth sides"""
                for (x0,R0,m),(x1,R1,_) in zip(prof,prof[1:]):
                    if m is None:continue
                    nr,nx=(x0-x1),(R1-R0)
                    if abs(nr)+abs(nx)<1e-9:continue
                    w_=BV((-(nx) if False else 0,0,0))
                    # the outside of the band is to the left of its direction
                    ln_=math.hypot(nr,nx);nr/=ln_;nx/=ln_
                    if nx*1+nr*.0<0 and abs(nx)>.3:nx,nr=-nx,-nr
                    elif abs(nx)<=.3 and nr<0 and m=='tyre':nx,nr=-nx,-nr
                    for k in range(n):
                        a,b=k*2*math.pi/n,(k+1)*2*math.pi/n;P=[BV(g.at(X_,sn(t)*R,cs(t)*R)) for X_,R,t in((x0,R0,a),(x1,R1,a),(x1,R1,b),(x0,R0,b))];N_=[(BV(g.at(nx,sn(t)*nr,cs(t)*nr))-BV(g.at(0,0,0))).normalized() for t in(a,a,b,b)]
                        if (P[1]-P[0]).cross(P[2]-P[0]).dot(N_[0])<0:P=P[::-1];N_=N_[::-1]
                        tri((P[0],P[1],P[2]),(N_[0],N_[1],N_[2]),m);tri((P[0],P[2],P[3]),(N_[0],N_[2],N_[3]),m)
            q=r*.70
            if lod==0:lathe([(0,r,'tyre'),(.004,q,'rim'),(.004,.001,None)]);continue
            lathe([(-.20,r-.006,'tyre'),(-.03,r,'tyre'),(-.012,r*.985,'tyre'),(.0,r*.94,'tyre'),(.004,r*.84,'tyre'),(-.004,r*.74,'tyre'),(-.006,q,'rim'),(.002,q-.004,'rim'),(.0,q-.016,'rim'),(-.02,q-.022,'rim'),(-.13,q-.032,None)]);lathe([(-.10,q-.02,'gap'),(-.10,.001,None)])
            if van:   # steel wheels with a trim
                lathe([(-.012,q-.02,'house'),(.006,q*.72,'house'),(-.018,q*.55,'house'),(-.012,q*.30,'black'),(.006,q*.26,'black'),(.008,.001,None)])
            else:
                lathe([(-.085,q*.80,'disc'),(-.085,q*.36,None)]);lathe([(-.03,q*.27,'rim'),(-.012,q*.24,'rim'),(-.008,q*.15,'black'),(-.004,q*.13,'black'),(-.003,.001,None)])
                pr=5;tw=kind!='saloon';off=(0,) if (lod==1 or not tw) else(-.20,.20);num=pr if tw else 10
                for k in range(num):
                    a0=k*2*math.pi/num+.3+z
                    for e in off:
                        def p(R,w,X_):t=a0+e*(R/q)**.7;return g.at(X_,sn(t)*R+cs(t)*w,cs(t)*R-sn(t)*w)
                        w0,w1=((.021,.014) if lod==2 else(.05,.03)) if tw else(.017,.011);R0,R1,R2=q*.2,q*.6,q*.955;xs_=(-.022,-.004,-.010)
                        for (Ra,wa,xa),(Rb,wb,xb) in zip(((R0,w0,xs_[0]),(R1,w1*1.1,xs_[1])),((R1,w1*1.1,xs_[1]),(R2,w1,xs_[2]))):
                            quad('rim~',p(Ra,-wa*.7,xa),p(Rb,-wb*.7,xb),p(Rb,wb*.7,xb),p(Ra,wa*.7,xa))
                            if lod==2:
                                for sg in(-1,1):quad('rim~',p(Ra,sg*wa*.7,xa),p(Rb,sg*wb*.7,xb),p(Rb,sg*wb*1.25,xb-.035),p(Ra,sg*wa*1.25,xa-.035))
                    if lod==2 and k<5:
                        a=a0+math.pi/5*(1 if tw else 0);f.b('gap~',*g.at(-.006,sn(a)*q*.19,cs(a)*q*.19),.004,.014,.014)
    for k,m in kit.M.items():
        c=k.split('~')[0]
        for t in m.I:
            n_=[m.N[i] for i in t];p=[m.P[i] for i in t];cr_=cross(V(*p[1])-V(*p[0]),V(*p[2])-V(*p[0]))
            if c in('rim','lamp','house','chrome') and lod==2 and p[0][1]<2*r and abs(p[0][0])>W-.2 and c=='rim':
                w_=V(1 if p[0][0]>0 else -1,0,0)
                if abs(cr_[0])>.4*np.linalg.norm(cr_) and np.dot(cr_,w_)<0:p=p[::-1];cr_=-cr_
                l=np.linalg.norm(cr_) or 1;n_=[cr_/l]*3
            if np.dot(cr_,V(*n_[0]))<0:p=p[::-1];n_=n_[::-1]
            tri(p,n_,c)
    kit.M.clear();kit.M.update(old);P=np.array(out['P'],float);N=np.array(out['N'],float);mi=np.repeat(np.array(out['M']),3)
    tab=np.array([(*MAT[k][0],MAT[k][1]/2+MAT[k][2]*.5) for k in KEYS]);Cc=tab[mi];dirt=np.clip((P[:,1]-lo+.02)/.22,0,1);pm=mi==K('paint');Cc[pm,:3]*=(.72+.28*dirt[pm])[:,None]
    gl=(mi==K('glass'))|(mi==K('cover'));groups=[('paint',pm),('trim',~pm&~gl if lod==2 else ~pm)]+([('glass',gl)] if lod==2 else []);r_={}
    for nm,q in groups:
        A=np.concatenate([np.round(P[q],4),np.round(N[q],2),Cc[q]],1);u,i=np.unique(A,axis=0,return_inverse=True);t=i.reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])];r_[nm]=(u[:,:3],u[:,3:6],u[:,6:],t)
    return r_
def allcars(only=None):
    o=[]
    for t,k in enumerate(('hatch','van','suv','saloon')):
        if only and k not in only:continue
        for l in(2,1,0,-1):
            q=build(k,l)
            for nm in q:o.append((f'car_{t}_{l}_{nm}',*q[nm]))
            log(k,l,{a:(len(b[3]),len(b[0])) for a,b in q.items()})
    return o
if __name__=='__main__':
    a=sys.argv[1:];write(a[0] if a else os.path.join(HERE,'..','..','cars.glb'),'Parked cars',dict(names=[]),{},allcars(a[1].split(',') if len(a)>1 else None))
