"""Three cars modelled in Blender: a smooth body from a simple cage, wheel arches cut out, then windows, lamps, plates and door lines cut into the skin"""
import bpy,bmesh
from kit import *
from mathutils.bvhtree import BVHTree
RGB=dict(paint=(1,1,1),black=(.004,.004,.005),glass=(.0035,.006,.008),lamp=(.62,.70,.78),tail=(.33,.004,.006),plate=(.75,.6,.08),platef=(.82,.82,.78),tyre=(.007,.007,.007),rim=(.32,.34,.36),grey=(.03,.03,.033))
KEYS=list(RGB)
# stations from the nose to the tail: z, then (x,y) from the sill up and over to the middle of the roof
def cage(k):
    if k=='hatch':W,b,rf,L=.87,.90,1.45,2.0
    elif k=='suv':W,b,rf,L=.92,1.02,1.66,2.2
    else:W,b,rf,L=.94,1.10,1.95,2.45
    lo=.22 if k=='hatch' else .3
    S=[];side=lambda w,top:[(W*w*.93,lo),(W*w*.985,lo+.14),(W*w,b*.62),(W*w*.985,b*.84),(W*w*.92,top)]
    hood=lambda z,w,y,c:S.append((z,side(w,y-.045)+[(W*w*.74,y),(W*w*.42,y+c*.7),(0,y+c)]))
    def roof(z,y,x,w=1):S.append((z,side(w,b)+[(W*x,y-.07),(W*x*.66,y-.012),(0,y)]))
    def nose(z,w,y0,y1):h=y1-y0;S.append((z,[(W*w*.86,y0),(W*w*.95,y0+h*.22),(W*w,y0+h*.45),(W*w*.97,y0+h*.7),(W*w*.86,y0+h*.92),(W*w*.62,y1),(W*w*.34,y1+.015),(0,y1+.02)]))
    if k!='van':
        nose(L,.80,lo+.06,b*.72);nose(L-.10,.93,lo-.01,b*.80);hood(L-.45,.985,b*.89,.03);hood(L-.95,1,b*.96,.035);hood(1.0 if k=='hatch' else 1.12,1,b+.02,.03);f=.18 if k=='hatch' else .34
        roof(f,rf-.03,.69);roof(f-.09,rf-.012,.70);roof(-.36,rf,.71);roof(-.44,rf,.71);e=-1.42 if k=='hatch' else -1.62;roof(-1.12 if k=='hatch' else -1.28,rf-.03,.70);roof(-1.2 if k=='hatch' else -1.36,rf-.035,.70);roof(e,rf-.075,.685,.99)
        t=-L+.08;S.append((t+.12,side(.97,b+.02)+[(W*.80,b+.07),(W*.5,b+.08),(0,b+.085)]));nose(t,.93,lo+.02,b*.98);nose(t-.06,.86,lo+.1,b*.80)
    else:
        nose(L,.80,lo+.04,b*.74);nose(L-.1,.93,lo,b*.84);hood(L-.4,.98,b*.95,.03);hood(L-.68,1,b+.03,.03);roof(1.02,rf-.1,.76);roof(.9,rf-.05,.78);roof(.12,rf,.82);roof(.02,rf,.82);roof(-1.2,rf,.83);roof(-L+.14,rf-.02,.83);S.append((-L+.05,side(.985,b)+[(W*.80,rf-.14),(W*.5,rf-.09),(0,rf-.08)]));S.append((-L,[(W*.86,lo+.1),(W*.93,lo+.2),(W*.95,b*.62),(W*.95,b*.84),(W*.93,b),(W*.76,rf-.22),(W*.5,rf-.2),(0,rf-.2)]))
    return S,dict(W=W,b=b,rf=rf,L=L,lo=lo)
def build(kind,lod):
    S,I=cage(kind);W,b,rf,L,lo=(I[q] for q in('W','b','rf','L','lo'));bm=bmesh.new();n=8;V_=[]
    for z,r in S:V_.append([(bm.verts.new((x,y,z)),bm.verts.new((-x,y,z)) if x else None) for x,y in r]);
    for r in V_:r[7]=(r[7][0],r[7][0])
    ns=len(S);van=kind=='van';ws=4 if not van else 3   # the station where the windscreen starts
    def face(a,m):
        a=list(dict.fromkeys(a));f=bm.faces.new(a);f.material_index=KEYS.index(m);f.smooth=True
    rear=ns-3 if not van else ns-2
    for i in range(ns-1):
        for j in range(7):
            m='paint'
            for s in(0,1):q=[V_[i][j][s],V_[i+1][j][s],V_[i+1][j+1][s],V_[i][j+1][s]];face(q if s==0 else q[::-1],m)
    for i,fl in((0,0),(ns-1,1)):
        for j in range(7):q=[V_[i][j][0],V_[i][j+1][0],V_[i][j+1][1],V_[i][j][1]];face(q if not fl else q[::-1],'paint')
    cr=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        ma={f.material_index for f in e.link_faces}
        if len(ma)>1:e[cr]=.55
        ys=[v.co.y for v in e.verts];zs=[v.co.z for v in e.verts]
        if abs(ys[0]-b*.62)<.002*0+.001 and abs(ys[1]-b*.62)<.001:e[cr]=.35
    me=bpy.data.meshes.new('car');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('car',me);bpy.context.scene.collection.objects.link(o)
    def sub(l):
        for m in list(o.modifiers):o.modifiers.remove(m)
        if l:m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=l
        bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());b_=bmesh.new();b_.from_mesh(e.to_mesh());e.to_mesh_clear();return b_
    fine=sub(3);bmesh.ops.recalc_face_normals(fine,faces=fine.faces);bmesh.ops.triangulate(fine,faces=fine.faces);fine.verts.index_update();co=[v.co.copy() for v in fine.verts];fn=[v.normal.copy() for v in fine.verts];tr=[[v.index for v in f.verts] for f in fine.faces];T=BVHTree.FromPolygons(co,tr);fine.free()
    if lod<0:   # far away: about a hundred triangles
        bpy.data.objects.remove(o);out=[[],[]];ST=[1,2,4,5,ns-4,ns-2] if not van else[1,2,3,4,ns-3,ns-2];RW=[0,3,5,7];rs=[V(*(0,0,0))]
        def add(q,m):
            for t in((0,1,2),(0,2,3)):
                p=[V(*q[i]) for i in t];n=[V(*fn[tr[T.find_nearest(BV(x))[2]][0]]) for x in p]
                if np.linalg.norm(cross(p[1]-p[0],p[2]-p[0]))<1e-6:continue
                if np.dot(cross(p[1]-p[0],p[2]-p[0]),sum(n))<0:p=p[::-1];n=n[::-1]
                out[m!='paint']+=[(*x,*y,*RGB[m]) for x,y in zip(p,n)]
        at=lambda i,j,s:(S[ST[i]][1][RW[j]][0]*s,S[ST[i]][1][RW[j]][1],S[ST[i]][0])
        for i in range(5):
            for j in range(3):
                g=(j==1 and i in(2,3)) or (j==2 and i==2) or(j==2 and i==4 and not van)
                if van and j==1 and i==3:g=False
                for s_ in(-1,1):add([at(i,j,s_),at(i+1,j,s_),at(i+1,j+1,s_),at(i,j+1,s_)],'glass' if g else 'paint')
        for i in(0,5):
            for j in range(3):add([at(i,j,1),at(i,j,-1),at(i,j+1,-1),at(i,j+1,1)],'paint')
        for z in(L-.82,-L+(.95 if van else .8)):
            for s_ in(-1,1):x=s_*(W+.01);add([(x,.02,z-.24),(x,.02,z+.24),(x,.6,z+.24),(x,.6,z-.24)],'tyre')
        return{k:(np.array(q)[:,:3],np.array(q)[:,3:6],np.array(q)[:,6:],np.arange(len(q)).reshape(-1,3)) for k,q in zip(('paint','trim'),out)}
    bm=sub([0,1,2][lod]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bpy.data.objects.remove(o)
    r=.345 if kind=='hatch' else .385;zf=L-.82;zr=-L+.80 if not van else -L+.95;out=dict(P=[],N=[],C=[],M=[],I=[])
    def cut(P0,P1,m,crisp=True,only=None):
        """everything inside this box becomes another colour, with clean edges"""
        P0,P1=BV(P0),BV(P1)
        for ax in range(3):
            for v in(P0[ax],P1[ax]):
                if abs(v)>5:continue
                near=[f for f in bm.faces if all(min(q.co[a] for q in f.verts)<P1[a]+1e-4 and max(q.co[a] for q in f.verts)>P0[a]-1e-4 for a in range(3)) and (only is None or f.material_index in only)]
                g=set(near)|{e for f in near for e in f.edges}|{q for f in near for q in f.verts};no=BV((0,0,0));no[ax]=1;pt=BV((0,0,0));pt[ax]=v
                bmesh.ops.bisect_plane(bm,geom=list(g),dist=1e-4,plane_co=pt,plane_no=no)
        for f in bm.faces:
            c=f.calc_center_median()
            if all(P0[a]<c[a]<P1[a] for a in range(3)) and (only is None or f.material_index in only):f.material_index=KEYS.index(m)
    G,Pn=KEYS.index('glass'),KEYS.index('paint');big=9
    def pane(H,m='glass'):
        """a window: every flat edge of it is a plane (point, way out)"""
        H=[(BV(p),BV(q).normalized()) for p,q in H]
        for p,q in H:
            near=[f for f in bm.faces if all(any((v.co-a).dot(c)<1e-4 for v in f.verts) for a,c in H)];bmesh.ops.bisect_plane(bm,geom=list(set(near)|{x for f in near for x in f.edges}|{x for f in near for x in f.verts}),dist=1e-4,plane_co=p,plane_no=q)
        for f in bm.faces:
            c=f.calc_center_median()
            if all((c-a).dot(q)<0 for a,q in H):f.material_index=KEYS.index(m)
    def edge(a,b_,out):   # a slanted edge through two (z,y) points
        d=(b_[0]-a[0],b_[1]-a[1]);q=(-d[1],d[0]);q=q if q[0]*out[0]+q[1]*out[1]>0 else(d[1],-d[0]);return((0,a[1],a[0]),(0,q[1],q[0]))
    if not van:
        cw,fr,re,rt=(1.0,.18,-1.42,-L+.2) if kind=='hatch' else(1.12,.34,-1.62,-L+.2);y0,y1=b+.035,rf-.115;zA=lambda y:cw+(fr-cw)*(y-b)/(rf-b)-.10;D=[(zA,-.35),(-.44,-1.14 if kind=='hatch' else -1.26)]
        sides=[[edge((zA(y0),y0),(zA(y1),y1),(1,0)),((0,0,-.35),(0,0,-1))],[((0,0,-.44),(0,0,1)),edge((-1.30,y0),(-1.12,y1),(-1,0)) if kind=='hatch' else((0,0,-1.24),(0,0,-1))]]+([[((0,0,-1.34),(0,0,1)),edge((-1.86,y0),(-1.62,y1),(-1,0))]] if kind=='suv' else [])
        ends=[(1,fr+.03,b+.075,rf-.075,.735,.60),(-1,re+.1,b+.16,rf-.10,.70,.60)]
    else:
        y0,y1=b+.05,rf-.33;zA=lambda y:L-.68+(1.02-L+.68)*(y-b)/(rf-.1-b)-.10;sides=[[edge((zA(y0),y0),(zA(y1),y1),(1,0)),((0,0,.16),(0,0,-1))]];ends=[(1,1.1,b+.08,rf-.18,.80,.68)]
    for q in sides:
        for s in(-1,1):pane(q+[((0,y0,0),(0,-1,0)),((0,y1,0),(0,1,0)),((s*W*.45,0,0),(-s,0,0))])
    for s,z,a,c,x0,x1 in ends:
        n=lambda t:((t*W*x0,a,0),(t*(c-a),W*(x0-x1),0));pane([((0,a,0),(0,-1,0)),((0,c,0),(0,1,0)),((0,0,z if s>0 else z),(0,0,-s)),n(1),n(-1)])
    if lod:
        # arches
        for z in(zf,zr):
            n=[12,20,28][lod];R_=r+.055
            for s in(-1,1):
                keep=[f for f in bm.faces if f.calc_center_median().x*s>.35 and abs(f.calc_center_median().z-z)<R_+.35 and f.calc_center_median().y<r+R_+.3]
                HP=[]
                for k in range(n//2+1):
                    a=math.pi*k/(n//2);nn=BV((0,math.sin(a),math.cos(a)));p=BV((0,r+.01,z))+nn*R_;HP.append((p,nn));keep=[f for f in keep if f.is_valid]
                    keep=[f for f in bm.faces if f.calc_center_median().x*s>.35 and any((v.co-p).dot(nn)<0 for v in f.verts) and abs(f.calc_center_median().z-z)<R_+.4 and f.calc_center_median().y<r+R_+.25]
                    g=set(keep)|{e for f in keep for e in f.edges}|{q for f in keep for q in f.verts};bmesh.ops.bisect_plane(bm,geom=list(g),dist=1e-4,plane_co=p,plane_no=nn)
                dead=[f for f in bm.faces if f.calc_center_median().x*s>.45 and all((f.calc_center_median()-p).dot(q)<0 for p,q in HP)];bmesh.ops.delete(bm,geom=dead,context='FACES')
        fh=(b*.60,b*.74) if not van else(b*.62,b*.82)
        for s in(-1,1):
            x=lambda a,c:(min(s*a,s*c),max(s*a,s*c));X=x(W*.56,2);cut((X[0],fh[0],L-.42),(X[1],fh[1],big),'lamp');X=x(W*.60,2);cut((X[0],b*(.70 if not van else .62),-big),(X[1],b*(.93 if not van else 1.05),-L+.26),'tail')
        cut((-W*.5,b*.60,L-.3),(W*.5,b*.70,big),'black');cut((-W*.62,lo+.05,L-.3),(W*.62,lo+.17,big),'black');cut((-big,-1,-big),(big,lo+.075,big),'grey',only=(Pn,));cut((-W*.7,-1,-big),(W*.7,lo+.17,-L+.4),'grey',only=(Pn,))
        if lod==2:
            for z in((.86,-.40,-1.22) if kind=='hatch' else(1.0,-.40,-1.32) if kind=='suv' else(1.28,.07,-1.1)):
                for s in(-1,1):X=(.5,2) if s>0 else(-2,-.5);cut((X[0],lo+.13,z-.005),(X[1],b-.01,z+.005),'black',only=(Pn,))
            for s in(-1,1):X=(W*.86,2) if s>0 else(-2,-W*.86);cut((X[0],b*.985,-L+.5),(X[1],b+.016,zA(b)),'black',only=(Pn,G))
    bmesh.ops.triangulate(bm,faces=bm.faces);bm.verts.index_update()
    def tri(p,n,m):
        i=len(out['P']);out['P']+=[tuple(q) for q in p];out['N']+=[tuple(q) for q in n];out['C']+=[RGB[m]]*3;out['M']+=[m in('paint',)]
    for f in bm.faces:
        m=KEYS[f.material_index];ps=[v.co for v in f.verts];ns_=[]
        for p in ps:
            h=T.find_nearest(p);t=tr[h[2]];a,b0,c=(co[q] for q in t);v0,v1,v2=b0-a,c-a,h[0]-a;d00,d01,d11,d20,d21=v0.dot(v0),v0.dot(v1),v1.dot(v1),v2.dot(v0),v2.dot(v1);dn=(d00*d11-d01*d01) or 1;vv=(d11*d20-d01*d21)/dn;ww=(d00*d21-d01*d20)/dn;q=fn[t[0]]*(1-vv-ww)+fn[t[1]]*vv+fn[t[2]]*ww;ns_.append(q.normalized())
        tri(ps,ns_,m)
    bm.free()
    # parts made of simple pieces
    global M;import kit;old=dict(kit.M);kit.M.clear();f=F((0,0,0),0)
    for k in RGB:C[k+'~']=(0,1)
    if lod==2:
        for s in(-1,1):
            0 and f.tube('paint~',[(s*(W*.735),b+.015,(1.0 if kind=='hatch' else 1.12) if not van else L-.68),(s*W*(.70 if not van else .76),rf-(.10 if not van else .19),(.18 if kind=='hatch' else .34) if not van else 1.02)],[.032,.028],6) if 1 else 0
            z=.74 if kind=='hatch' else .9 if kind=='suv' else 1.2;f.b('paint~',s*(W+.09),b+.075,z,.19,.13,.10,bev=.03);f.b('black~',s*(W+.09),b+.075,z-.052,.15,.09,.01);f.b('black~',s*(W-.0),b+.03,z,.1,.03,.06)
            for z in((.0,-.98) if not van else(.35,)):f.b('paint~',s*(W*.99),b*.80,z,.035,.028,.15,bev=.008)
    if lod:f.b('platef~',0,lo+.23,L+.006,.5,.105,.014);f.b('plate~',0,b*(.62 if not van else .52),-L-.004 if not van else -L-.006,.5,.105,.02)
    if lod:
        for z in(zf,zr):f.b('black~',0,r+.02,z,W*1.55,.56,r*2+.1)
        f.b('black~',0,lo+.06,0,W*1.5,.1,L*1.6)
    for z in(zf,zr):
        for s in(-1,1):
            x=s*(W-.035);g=F((x,r,z),0 if s>0 else math.pi);n=[8,14,26][lod];d=lambda m,R0,x0,R1,x1,n=n:[quad(m+'~',*(g.at(X,math.sin(a)*R,math.cos(a)*R) for X,R,a in((x0,R0,k*2*math.pi/n),(x1,R1,k*2*math.pi/n),(x1,R1,(k+1)*2*math.pi/n),(x0,R0,(k+1)*2*math.pi/n)))) for k in range(n)]
            if lod==0:d('tyre',r,0,r*.62,.004);d('rim',r*.62,.004,.001,.004);continue
            d('tyre',r,-.2,r,-.025);d('tyre',r,-.025,r*.94,0);d('tyre',r*.94,0,r*.68,0);d('rim',r*.68,.002,r*.63,.004);d('rim',r*.63,.004,r*.60,-.03);d('black',r*.60,-.045,.001,-.045);d('rim',r*.17,-.004,.001,.004)
            for k in range(5):
                a=k*2*math.pi/5+.3
                for e in((-.17,.17) if lod==2 else(0,)):p=lambda R_,w:g.at(-.008,math.sin(a+e*(R_/r)*.9+w)*R_,math.cos(a+e*(R_/r)*.9+w)*R_);w=.07 if lod==2 else .16;quad('rim~',p(r*.12,-w*2.2),p(r*.62,-w),p(r*.62,w),p(r*.12,w*2.2))
    for k,m in kit.M.items():
        c=k.rstrip('~')
        for t in m.I:
            n=[m.N[i] for i in t];p=[m.P[i] for i in t]
            if np.dot(cross(V(*p[1])-V(*p[0]),V(*p[2])-V(*p[0])),V(*n[0]))<0:p=p[::-1];n=n[::-1]
            tri(p,n,c)
    kit.M.clear();kit.M.update(old);P=np.array(out['P']);N=np.array(out['N']);K=np.array(out['C']);pm=np.repeat(np.array(out['M']),3);r_={}
    for nm,q in(('paint',pm),('trim',~pm)):
        A=np.concatenate([np.round(P[q],4),np.round(N[q],2),K[q]],1);u,i=np.unique(A,axis=0,return_inverse=True);r_[nm]=(u[:,:3],u[:,3:6],u[:,6:],i.reshape(-1,3))
    return r_
def allcars():
    o=[]
    for t,k in enumerate(('hatch','van','suv')):
        for l in(2,1,0,-1):
            q=build(k,l)
            for nm in q:o.append((f'car_{t}_{l}_{nm}',*q[nm]))
            log(k,l,{a:len(b[3]) for a,b in q.items()})
    return o
if __name__=='__main__':allcars()
