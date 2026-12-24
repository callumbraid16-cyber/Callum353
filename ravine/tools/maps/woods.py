"""Things in the endless forest, modelled in Blender: python woods.py out.json   (then build_woods.mjs sets them down with the scans and plants and lights them, and ../remaster/remaster.py finishes it: npm run woods)
Each part stands on y=0 at the middle of its own space. Everything you can climb is as big as it always was."""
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
def nail(p,d,r=.007):bolt('softmetal',p,d,r,rr(.8,1.4))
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
# ---------- things you pick up ----------
@part('crate',1)
def _():
    s,h,d=.62,.46,.217
    boards('wood',(-s/2+.03,.03,-d+.02),(0,0,2*d-.04),(s-.06,0,0),(0,1,0),.02,4,t=(.35,.5))
    for v in(-1,1):boards('wood',(-s/2+.02,.035,v*(d-.02)-(0 if v>0 else .0)),(s-.04,0,0),(0,h-.05,0),(0,0,v),.02,3,t=(.55,.85),nails=(.07,.93))
    for u in(-1,1):boards('wood',(u*(s/2-.022),.035,-d+.02),(0,0,2*d-.04),(0,h-.05,0),(u,0,0),.02,3,t=(.5,.8))
    for u in(-1,1):
        for v in(-1,1):X('wood',u*(s/2-.035),h/2,v*(d-.045),.045,h-.03,.045,.55)
        for v in(-1,1):
            X('metal',u*s*.34,h/2,v*(d+.011),.045,h-.012,.006,1.2)
            for y in(.06,.40):bolt('softmetal',(u*s*.34,y,v*(d+.013)),(0,0,v),.009,1.6)
        X('metal',u*s*.34,.008,0,.045,.006,2*d+.02);X('wood',u*(s/2+.012),.31,0,.026,.06,2*d-.05,.8);tube('softrope',[(u*(s/2+.02),.29,-.09),(u*(s/2+.045),.2,-.06),(u*(s/2+.05),.18,0),(u*(s/2+.045),.2,.06),(u*(s/2+.02),.29,.09)],.012,6,9)
    for u in(-1,1):
        for v in(-1,1):
            for y in(.055,h-.045):X('wood',0,y,v*(d+.004),s+.02,.055,.022,rr(.75,1.)) if u>0 else None
@part('lid',2)
def _():
    boards('wood',(-.33,.018,0),(.66,0,0),(0,0,.46),(0,1,0),.026,4,t=(.7,1.),nails=(.16,.84))
    for u in(-1,1):X('wood',u*.235,.005,.23,.05,.025,.4,.5);X('metal',u*.211,.049,.225,.045,.006,.46,1.2);[bolt('softmetal',(u*.211,.052,z),(0,1,0),.009,1.6) for z in(.05,.17,.29,.41)];cyl('softmetal',(u*.211-.03,.03,-.005),(u*.211+.03,.03,-.005),.012,8)
    X('metal',0,.0,.468,.07,.1,.008,1.2);tube('softmetal',[(-.02,-.02,.475),(-.02,-.045,.49),(.02,-.045,.49),(.02,-.02,.475)],.005,5,8)
@part('log',3)
def _():
    for y,z in((.12,-.12),(.12,.12),(.32,0)):skin('bark',line((-.42+rr(-.03,.03),y,z),(.42+rr(-.03,.03),y,z),6,.012),.112,14,1,1.2,rr(.8,1.05),'both',.09,rr(.9,1.15))
    for x in(-.21,.2):
        q=[(x+.012*math.sin(i),.2+math.cos(i/14*2*PI)*(.245 if math.cos(i/14*2*PI)>0 else .205),math.sin(i/14*2*PI)*(.245-.05*max(0,math.cos(i/14*2*PI)))) for i in range(14)];tube('rope',q,.013,6,28,closed=False);tube('rope',[(a+.026,b,c) for a,b,c in q],.013,6,28);blob('softrope',(x+.012,.452,.02),(.032,.02,.026),a=8,b=6);tube('softrope',[(x+.01,.45,.03),(x+.05,.462,.07),(x+.04,.40,.13)],.010,5,7)
@part('can',4)
def _():
    def rnd(w,d,r=.035,k=4):return [(sx*(w/2-r)+r*math.cos(a),sz*(d/2-r)+r*math.sin(a)) for sx,sz,a0 in((1,1,0),(-1,1,PI/2),(-1,-1,PI),(1,-1,1.5*PI)) for a in np.linspace(a0,a0+PI/2,k)]
    ys=((.012,.92),(.03,1),(.36,1),(.385,.95));prof=[[(x*q,z*q) for x,z in rnd(.3,.165)] for y,q in ys];sweep('hazard',[(0,y,0) for y,_ in ys],prof,.95,up=(0,0,1))
    for v in(-1,1):
        z=v*.084
        for a,b in(((-.1,.08),(.1,.31)),((-.1,.31),(.1,.08))):tube('hazard',[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z) for t in(0,.5,1)],.011,8,tint=.9)
        tube('hazard',[(-.115,.055,z),(.115,.055,z),(.115,.335,z),(-.115,.335,z)],.007,6,None,.8,True)
    X('softhazard',0,.2,0,.306,.36,.007,.6)
    for z in(-.045,0,.045):tube('metal',[(-.095,.38,z),(-.09,.435,z),(-.02,.452,z),(.05,.435,z),(.055,.38,z)],.0095,7,11)
    cyl('metal',(.105,.37,0),(.128,.435,0),.024,12);cyl('metal',(.127,.43,0),(.134,.452,0),.031,12);X('softmetal',.12,.45,0,.075,.008,.018,1.3,rot(0,0,-.35))
# ---------- the lookout ----------
@part('tower',5)
def _():
    y,w=6.4,1.75
    for a in(-1,1):
        for b in(-1,1):
            f=rr(0,50);skin('bark',[V(a*(2.1-.45*(i/12*9.1+.3)/9.1*.98),-.3+i/12*9.1,b*(2.1-.45*(i/12*9.1+.3)/9.1*.98)) for i in range(13)],lambda i,t,g:.158-.045*t+(.05*max(0,1-t*9)),14,1,1.4,rr(.85,1.05),'both',.07)
            for k in range(5):q=k*1.26+a+b;rocky('rock',(a*2.1+math.cos(q)*.27,.02,b*2.1+math.sin(q)*.27),(rr(.11,.17),rr(.09,.14),rr(.11,.17)),rot(q),10,7,.8,.2,1.6,rr(.7,1.))
            for h in(1.6,3.9,5.6):
                k=2.1-.45*(h+.3)/9.1;tube('rope',[(a*k+math.cos(q)*.165,h+rr(-.02,.02)+q*.004,b*k+math.sin(q)*.165) for q in np.linspace(0,4*PI,15)],.013,4)
    for h in(1.6,3.9):
        for s in(-1,1):
            k=2.0-.3*h/y
            for A,B in(((-k,h,s*k),(k,h+1.7,s*(k-.1))),((s*k,h+1.7,-k),(s*(k-.1),h,k))):skin('wood',line(A,B,5,.02),.062,9,1,1.6,rr(.75,1.),'both',.06);[bolt('softmetal',V(*q)*V(1.05,1,1.05),V(q[0],0,q[2]),.02,1.4) for q in(A,B)]
    for s in(-1,1):
        for h in(5.95,):skin('wood',line((-1.95,y-.2,s*1.6),(1.95,y-.2,s*1.6),6,.015),.085,10,1,1.6,.75,'both',.05)
    for x in(-1.5,0,1.5):X('wood',x,y-.09,0,.1,.1,3.8,.6)
    boards('wood',(-1.95,y-.035,-1.85),(0,0,3.7),(3.9,0,0),(0,1,0),.068,14,.016,(.62,1.05),(.07,.5,.93))
    for h in(.5,1):
        for s in(-1,1):
            q=lambda A,B:skin('wood',line(A,B,5,.018),.042,9,1,1.6,rr(.7,1.),'both',.07);q((-w,y+h,s*w),(w,y+h,s*w))
            if s<0:q((s*w,y+h,-w),(s*w,y+h,w))
            else:q((w,y+h,-w),(w,y+h,-.5));q((w,y+h,.5),(w,y+h,w))
    for z in(-.5,.5):skin('wood',line((w,y,z),(w,y+1.12,z),3,.01),.05,9,1,1.5,.8,'both',.06)
    for x in(-.6,.6):skin('wood',line((x,y,-w),(x,y+1.06,-w),3,.01),.036,8,1,1.5,.8,'both',.06);skin('wood',line((x,y,w),(x,y+1.06,w),3,.01),.036,8,1,1.5,.8,'both',.06)
    W=2.2;run=2.15;ey=8.544;ry=9.65;shakes('wood',W,run,ey,ry,n=9,sag=.06)
    for s in(-1,1):
        for x in(-1.7,-.57,.57,1.7):beam('wood',(x,ey-.05,s*run*.98),(x,ry-.1,0),.1,.07,.55)
        skin('wood',line((-1.95,8.5,s*1.66),(1.95,8.5,s*1.66),5,.01),.07,9,1,1.5,.65,'both',.05)
        for k in range(4):q=k*.24;X('wood',s*1.72,8.62+q,0,.03,.225,(1-(q+.02)/1.1)*3.1,rr(.5,.8))
    # the ladder
    for z in(-.32,.32):skin('wood',line((2.36,-.2,z),(2.02,y+.95,z),9,.012),.047,9,1,1.6,.85,'both',.05)
    for i in range(22):x=2.345-.29*i/22;skin('wood',line((x,.25+i*.29,-.4),(x,.25+i*.29,.4),2,.008),.033,8,1,1.2,rr(.7,1.1),'both',.06);[tube('softrope',[(x+.05*math.cos(q),.25+i*.29+.045*math.sin(q),s*.32+.035*math.cos(q*.5)) for q in np.linspace(0,2*PI,6)],.009,3) for s in(-1,1)]
    # a table with a map, a mug and a stool
    boards('wood',(-1.6,y+.42,-1.5),(.8,0,0),(0,0,.6),(0,1,0),.035,3,t=(.7,.95),nails=(.1,.9))
    for a in(-.34,.34):
        for b in(-.24,.24):X('wood',-1.2+a,y+.22,-1.2+b,.05,.42,.05,.7)
        X('wood',-1.2+a,y+.38,-1.2,.035,.07,.46,.6)
    X('wax',-1.22,y+.459,-1.2,.46,.003,.34,.55,rot(.12));cyl('softmetal',(-.95,y+.457,-1.36),(-.95,y+.55,-1.36),.036,12);tube('softmetal',[(-.915,y+.53,-1.36),(-.88,y+.52,-1.36),(-.88,y+.48,-1.36),(-.915,y+.47,-1.36)],.005,5,8)
# ---------- the old well ----------
@part('well',6)
def _():
    n=13
    for k in range(4):
        for i in range(n):a=(i+k*.5)/n*2*PI+rr(-.03,.03);r=.92+rr(-.02,.02);rocky('rock',(math.cos(a)*r,-.02+k*.235+rr(-.01,.01),math.sin(a)*r),(.145+rr(-.01,.015),.122,.232+rr(-.012,.012)),rot(-a,rr(-.05,.05),rr(-.05,.05)),12,8,.45,.10,1.7,rr(.6,1.05))
    P=np.array([(math.sin(a)*.8,y,math.cos(a)*.8) for y in(-.1,.35,.78) for a in np.arange(24)/24*2*PI]);add('rock',P,[(i*24+j,(i+1)*24+j,(i+1)*24+(j+1)%24,i*24+(j+1)%24) for i in range(2) for j in range(24)],None,[.08]*24+[.2]*24+[.35]*24);blob('rock',(0,.1,0),(.82,.03,.82),a=20,b=6,tint=.04)
    for s in(-1,1):
        skin('wood',line((s*1.02,-.2,0),(s*.98,2.17,0),6,.01),.082,12,1,1.5,.85,'both',.07)
        for q in(-1,1):skin('wood',line((s*.98,1.72,q*.02),(s*.98,2.1,q*.42),2),.036,8,1,1.2,.8,'both',.05)
        lathe('metal',((.095,-.03),(.1,-.02),(.1,.02),(.095,.03)),(s*.985,1.62,0),basis((1,0,0)),14)
    W=1.4;shakes('wood',W,.84,1.955,2.7,n=6,sag=.03);skin('wood',line((-1.15,1.62,0),(1.15,1.62,0),6,.006),.066,14,1,1.5,.9,'both',.03)
    tube('rope',[(-.34+i*.0065,1.62+math.cos(i*.7)*.08,math.sin(i*.7)*.08) for i in range(92)],.014,5);tube('rope',[(.25,1.56,.075),(.23,1.0,.07),(.2,.3,.05)],.014,6,9)
    tube('metal',[(1.12,1.62,0),(1.27,1.62,0),(1.285,1.6,0),(1.29,1.5,.01),(1.3,1.39,.02),(1.33,1.375,.02),(1.38,1.375,.02)],.015,8,20);cyl('wood',(1.34,1.375,.02),(1.47,1.375,.02),.024,10,.9)
    tube('rope',[(-.5,.94,.6),(-.6,.97,.8),(-.68,.72,.93),(-.72,.1,1.0),(-.5,.02,1.4),(-.05,.02,1.55)],.014,6,26)
    for i in range(3):a=.4+i*.16;rocky('rock',(math.cos(a)*1.5,.0,math.sin(a)*1.5),(.06,.03,.04),rot(a),8,6)
    for i in range(7):a=2.2+i*.62;rocky('rock',(math.cos(a)*rr(1.25,1.6),rr(-.02,.05),math.sin(a)*rr(1.25,1.6)),(rr(.08,.2),rr(.06,.13),rr(.08,.18)),rot(a*3,rr(-.3,.3)),12,8,.8,.22,1.7,rr(.6,1.))
# ---------- the giant stump with the glowing mushrooms ----------
@part('shrooms',7)
def _():
    n=64;K=16;f0=3.3
    def rad(y,a):h=max(0,y);r=1.25*(1+.10*math.sin(a*4)+.05*math.sin(a*9+y))+.62*math.exp(-h/.33)*(.25+.75*(.5+.5*math.sin(a*6+f0))**2);fr=1-abs(noise(math.cos(a)*7+f0,math.sin(a)*7,y*.8));return r*(1-.05*y/2.1)+.07*(fr**5-.5)+.05*noise(math.cos(a)*3,math.sin(a)*3,y*2.5)
    top=lambda a:2.02+.22*noise(math.cos(a)*2.2+9,math.sin(a)*2.2,1)+.12*noise(math.cos(a)*9,math.sin(a)*9,4);P=[];U=[];C=[]
    for i in range(K+1):
        for j in range(n+1):a=j%n/n*2*PI;y=-.25+(top(a)+.25)*(i/K)**1.25;r=rad(y,a);P.append((math.cos(a)*r,y,math.sin(a)*r));U.append((j/n*6,y/1.7));C.append(.55+.45*min(1,max(0,y+.1)/.6))
    F=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(K) for j in range(n)];U=np.array(U);add('bark',P,F,[U[list(f)] for f in F],C)
    # the top has rotted into a shallow bowl
    P=[];U=[];C=[];M_=9
    for i in range(M_+1):
        for j in range(n):a=j/n*2*PI;t=1-i/M_;q=rad(top(a),a)*(t if i else 1);y=top(a) if i==0 else mix(1.99,top(a)-.02,t**6)+.025*noise(math.cos(a)*q*4,math.sin(a)*q*4,2);P.append((math.cos(a)*q,y,math.sin(a)*q));U.append((.5+math.cos(a)*q*.36,.5+math.sin(a)*q*.36));C.append(.5+.4*(1-t)+.25*noise(q*9,1,1))
    U=np.array(U);F=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(M_) for j in range(n)];add('heart',P,F,[U[list(f)] for f in F],np.clip(C,.2,1.2))
    for i in range(7): # roots
        a=(i*1.047+.79-f0/6)%(2*PI) if i<6 else 2.2;d=V(math.cos(a),0,math.sin(a));w=V(-d[2],0,d[0]);b=rr(-.7,.7);L=rr(.9,1.8);skin('bark',[d*(1.45+L*t)+w*b*t*t+V(0,.13-.30*t**1.3+.03*math.sin(t*7),0)-d*.3*(1-t) for t in np.linspace(0,1,9)],lambda i,t,g:.23*(1-t)**.75+.035+.02*math.sin(g*2),11,1,1.2,.75,None,.12)
    def bracket(a,y,s,t):
        d=V(math.cos(a),0,math.sin(a));r=rad(y,a);b=np.stack([V(-d[2],0,d[0]),V(0,1,0),d],1);k=14;P=[];o=rr(0,9)
        rows=[(.0,.42,1.),(.55,.34,1.),(.86,.16,.95),(1.,.0,.8),(.93,-.07,.7),(.5,-.03,.45),(.0,-.10,.4)];C=[]
        for q,h,c in rows:
            for j in range(k+1):g=(j/k-.5)*PI*1.08;e=1+.09*math.sin(g*5+o)+.06*noise(g*3,o,1);P.append(V(*(d*(r-.06)))+V(0,y,0)+b@(V(math.sin(g)*q*e,h*.62+.05*q*math.sin(g*4+o),math.cos(g)*q*e)*s));C.append(c*t)
        add('fungus',P,[(i*(k+1)+j,(i+1)*(k+1)+j,(i+1)*(k+1)+j+1,i*(k+1)+j+1) for i in range(6) for j in range(k)],None,C)
    for k in range(9):
        a=k*.7+rr(-.1,.1);y=rr(.3,.55)
        while y<1.85:bracket(a+rr(-.16,.16),y,rr(.13,.33),rr(.6,.95));y+=rr(.17,.34)
    def shroom(c,h,lean,t):
        c=V(*c);d=V(lean[0],1,lean[1]);p=[c+V(lean[0]*h*t_*t_,h*t_,lean[1]*h*t_*t_) for t_ in np.linspace(0,1,6)];r0=h*.085+.008;sweep('wax',p,[circ(r0*(1.35-.5*t_+.35*max(0,1-t_*5)),9) for t_ in np.linspace(0,1,6)],.85,up=(1,0,0));b=basis(d);R0=h*.42+.01;lathe('fungus',((R0*.16,-.02*h),(R0*.55,-.035*h),(R0*.93,-.05*h),(R0*1.02,.0),(R0*.95,h*.075),(R0*.72,h*.155),(R0*.4,h*.21),(.0005,h*.235)),p[-1],b,18,t,False)
        for j in range(12):g=j/12*2*PI;e=b@V(math.cos(g),0,math.sin(g));w=b@V(-math.sin(g),0,math.cos(g));q=[p[-1]+e*R0*.2+b@V(0,-.03*h,0),p[-1]+e*R0*.95+b@V(0,-.055*h,0),p[-1]+e*R0*.6+b@V(0,-.10*h,0)];add('fungus',q,[(0,1,2),(2,1,0)],None,t*.55)
    for i in range(20):a=rr(0,2*PI);q=rr(2,4.6);h=rr(.12,.52);shroom((math.cos(a)*q,-.02,math.sin(a)*q),h,(rr(-.25,.25),rr(-.25,.25)),rr(.65,.85));[shroom((math.cos(a)*q+rr(-.2,.2),-.02,math.sin(a)*q+rr(-.2,.2)),h*rr(.25,.5),(rr(-.3,.3),rr(-.3,.3)),.7) for _ in range(2)]
# ---------- the standing stones ----------
@part('stones',8)
def _():
    for i in range(9):
        if i==2:continue
        a=i/9*6.283;h=rr(1.8,3);b=rot(-a+rr(-.2,.2),rr(-.1,.1),rr(-.12,.12));c=V(math.cos(a)*4.2,h/2-.25,math.sin(a)*4.2);n=28;K=24;P=[];U=[];C=[];o=i*7.3;tilt=rr(-.28,.28)
        for k in range(K+1):
            y=k/K*2-1
            for j in range(n):
                g=j/n*2*PI;d=V(math.cos(g),0,math.sin(g));q=np.sign(d)*np.abs(d)**.5;w=(1-.20*max(0,y)-.05*abs(y))*(1-max(0,(abs(y)-.88)/.12)**2*.55);st=noise(y*h*3.2+o,2,2)*.05+noise(y*h*9+o,5,1)*.025;m=1+.17*noise(d[0]*1.6+o,y*1.7,d[2]*1.6)+.08*noise(d[0]*4+o,y*5,d[2]*4)+.035*noise(d[0]*11+o,y*13,d[2]*11)+st;ch=1-.16*max(0,noise(d[0]*2.2+o,y*2.6+3,d[2]*2.2)-.22)*3;p=V(q[0]*.235,0,q[2]*.51)*w*m*ch;p[1]=y*h/2*(1+.05*noise(d[0]*2+o,1,d[2]*2))+(p[2]*tilt*max(0,y));P.append(b@p+c);U.append((j/n*1.6,y*h/3));C.append(.72+.3*(m-.95)*3+.1*noise(j*.9,k*.7,o))
        F=[(k*n+j,(k+1)*n+j,(k+1)*n+(j+1)%n,k*n+(j+1)%n) for k in range(K) for j in range(n)]+[tuple(range(n)),tuple(K*n+j for j in range(n))[::-1]];U=np.array(U);UF=[]
        for f in F:
            q=U[list(f)].copy()
            if len(f)==4 and f[0]%n==n-1:q[2:,0]+=1.6
            UF.append(q)
        add('rock',P,F,UF,np.clip(C,.4,1.2))
        # marks somebody cut into the side that faces the middle
        s=-1 if (b@V(1,0,0))@V(math.cos(a),0,math.sin(a))>0 else 1
        for k in range(3):
            y=.1+k*.3;z=rr(-.12,.12);r=.09+.02*k;pt=lambda g,q=1:b@V(s*(.235*1.0),y,z+0)+c+b@V(0,math.cos(g)*r*q,math.sin(g)*r*q)
            if k!=1:tube('softsoil' if False else 'softiron',[pt(g) for g in np.linspace(0,2*PI*.92,16)],.007,4)
            tube('softiron',[pt(.6,.9),pt(.6+PI,.9)],.007,4);tube('softiron',[pt(2.2,.9),pt(2.2+PI,.6)],.007,4)
        for k in range(4):q=rr(0,6.28);rocky('rock',c*V(1,0,1)+V(math.cos(q)*rr(.45,.7),.0,math.sin(q)*rr(.45,.7)),(rr(.07,.17),rr(.05,.1),rr(.07,.15)),rot(q),9,6,.8,.22,1.7,rr(.6,.95))
    # the flat stone in the middle, cracked through
    for s in(-1,1):rocky('rock',(s*.44,.10,0),(.47,.18,.78),rot(.12*s,0,s*-.02),22,10,.42,.09,1.8,.85)
    for i in range(9):
        a=i*.7;x,z=math.cos(a)*1.5,math.sin(a)*1.5;h=rr(.11,.19);lathe('wax',((.052,-.01),(.046,.012),(.031,.022),(.030,h-.02),(.026,h),(.013,h-.008),(.002,h-.012)),(x,0,z),I3,10,rr(.8,1.));cyl('softmetal',(x,h-.01,z),(x,h+.012,z),.0025,4,.4)
        for q in range(3):g=rr(0,6.28);tube('wax',[(x+math.cos(g)*.03,h-.01,z+math.sin(g)*.03),(x+math.cos(g)*.036,h*.6,z+math.sin(g)*.036),(x+math.cos(g)*.036,h*rr(.2,.45),z+math.sin(g)*.036)],.0065,5,5)
# ---------- the lantern post that leads the way ----------
@part('bluelamp',9)
def _():
    skin('bark',line((0,-.3,0),(-.02,2.05,0),10,.03,2),lambda i,t,a:.082-.032*t+.05*max(0,1-t*6),12,1,1.2,.95,'both',.12);skin('wood',line((-.1,1.925,0),(.54,1.97,0),4,.01),.036,9,1,1.2,.85,'both',.06);skin('wood',line((.02,1.58,0),(.33,1.93,0),3),.024,8,1,1.2,.8,None,.05)
    for y in(1.9,1.94,1.98):tube('rope',[(math.cos(a)*.066-.018,y+.01*math.sin(a),math.sin(a)*.066) for a in np.arange(12)/12*2*PI],.009,5,None,1,True)
    tube('softmetal',[(.44+.018*math.sin(a),1.93-.02*math.cos(a),0) for a in np.linspace(0,5.2,9)],.004,5)
    for i in range(6):a=i*1.05;rocky('rock',(math.cos(a)*.21,rr(0,.05),math.sin(a)*.21),(rr(.09,.14),rr(.07,.12),rr(.09,.13)),rot(a*2),11,7,.8,.2,1.7,rr(.65,1.))
    P=[];n=12
    for i in range(n+1):t=i/n;P+=[(.07+.04*math.sin(t*3)+.02*noise(t*4,1,1),1.42-.55*t,.05+.05*t),(.07+.12*(1-.5*t)+.03*math.sin(t*5),1.40-.52*t-.05*math.sin(t*2),.07+.05*math.sin(t*4))]
    add('cloth',P,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(n)]+[(i*2+2,i*2+3,i*2+1,i*2) for i in range(n)],None,.9);tube('cloth',[(math.cos(a)*.078,1.41+.01*math.sin(a*2),math.sin(a)*.078) for a in np.arange(12)/12*2*PI],.014,5,None,.8,True)
# ---------- the bunker's outside ----------
@part('bunker',10)
def _():
    def wall(c,s,su=2):X('concrete',*c,*s,1.,su=su)
    for x in(-1,1):wall((x*1.35,1.1,0),(.5,2.6,3.4));wall((x*.96,1.1,-1.5),(.42,2.6,.4));wall((x*2.0,1.1,-1.6),(1.1,2.6,.4));wall((x*2.4,1.1,-3.95),(.4,2.6,5))
    wall((0,2.27,-1.5),(1.6,.3,.4));wall((0,1.1,-6.35),(5.2,2.6,.4));wall((0,2.5,0),(3.3,.42,3.6));wall((0,2.5,-3.95),(5.3,.42,5.3));wall((0,-.02,-3.9),(4.7,.12,5));wall((0,-.02,.4),(2.4,.12,3.6))
    # it was poured between boards: every sheet left its edge, and the holes where the ties went
    def cast(o,u,v,nu,nv,only=None):
        o,u,v=V(*o),V(*u),V(*v);n=unit(np.cross(u,v))
        for i in range(nu):
            for j in range(nv):
                g=.014;a=o+u*i/nu+v*j/nv+unit(u)*g/2+unit(v)*g/2;plate('concrete',a,u/nu-unit(u)*g,v/nv-unit(v)*g,.012+rr(0,.007),.009,2,.32,(rr(0,1),rr(0,1)),lambda p,k=rr(.82,1.06):k*(.72 if p[1]<.35 else 1))
                for q in(.22,.78):
                    p=o+u*(i+q)/nu+v*(j+.5)/nv+n*.021;lathe('softconcrete',((.034,0),(.028,.002),(.001,-.004)),p,basis(n),7,.3,False)
    for x in(-1,1):
        cast((x*1.6,-.1,(1.7 if x>0 else -1.4)),(0,0,-3.1*x),(0,2.4,0),3,2);cast((x*1.1,.05,(-1.3 if x>0 else 1.7)),(0,0,3.0*x),(0,2.2,0),3,2);cast((x*1.35-.25,-.1,1.7),(.5,0,0),(0,2.4,0),1,2);cast((x*2.6,-.1,(-1.45 if x>0 else -6.5)),(0,0,-5.05*x),(0,2.4,0),4,2)
        cast((1.62 if x>0 else -2.58,-.1,-1.4),(.96,0,0),(0,2.4,0),1,2)
    cast((2.6,-.1,-6.55),(-5.2,0,0),(0,2.4,0),4,2)
    cast((-1.65,2.3,1.8),(3.3,0,0),(0,.4,0),3,1)
    for a,b,c,d in((-1.7,1.7,-1.75,1.85),(-2.7,2.7,-6.65,-1.28)): # a lip round the roof
        for z in(c,d):X('concrete',(a+b)/2,2.74,z,b-a+.12,.1,.16,.8,su=2)
        for x in(a,b):X('concrete',x,2.74,(c+d)/2,.16,.1,d-c,.8,su=2)
    # broken corner, with the bars showing
    for i in range(6):x=1.35+rr(-.2,.25);z=1.74+rr(-.06,.05);tube('softiron',[(x,2.55,z-.1),(x+rr(-.02,.02),2.6+rr(0,.04),z+.08),(x+rr(-.12,.12),2.6+rr(-.1,.12),z+rr(.2,.34))],.011,6,8,1.2)
    for i in range(9):a=rr(0,6.28);rocky('concrete',(1.5+math.cos(a)*rr(.1,.55),.03,2.15+math.sin(a)*rr(.1,.4)),(rr(.05,.16),rr(.04,.1),rr(.05,.14)),rot(a,rr(-.4,.4)),9,6,.5,.2,1.8,rr(.7,1.))
    # a steel frame for the door, the warning over the way in, a lamp cage, a cable
    for x in(-1,1):
        X('steel',x*.775,1.08,-1.27,.05,2.18,.1);[bolt('softmetal',(x*.79,y,-1.215),(0,0,1),.018,1.4) for y in(.25,.8,1.35,1.9)]
    X('steel',0,2.165,-1.27,1.6,.05,.1);X('steel',0,2.5,1.835,2.4,.4,.012,.7)
    for i in range(7):q=V(-.98+i*.33,2.5,1.845);P=[(-.15,-.17),(.0,-.17),(.12,.17),(-.03,.17)];add('hazard',[q+V(a,b,0) for a,b in P],[(0,1,2,3)],None,rr(.7,1.))
    for x in(-1.1,1.1):
        for y in(2.35,2.65):bolt('softmetal',(x,y,1.842),(0,0,1),.02,1.4)
    X('metal',0,2.2,-1.05,.62,.06,.13);[tube('softmetal',[(-.25+i*.1,2.19,-1.1),(-.25+i*.1,2.06,-1.08),(-.25+i*.1,2.06,-1.02),(-.25+i*.1,2.19,-1.0)],.005,4) for i in range(6)];tube('softrope',[(.3,2.22,-1.05),(.7,2.24,-1.1),(1.05,2.18,-1.2),(1.08,1.2,-1.25),(1.07,.1,-1.25)],.012,6,20)
    lathe('steel',((.13,0),(.13,.03),(.105,.05),(.105,.78),(.12,.8),(.12,.84)),(1.2,2.7,-1),I3,16);lathe('steel',((.17,.0),(.2,.02),(.05,.13),(.001,.15)),(1.2,3.6,-1),I3,16,.9)
    for a in range(3):g=a*2.1;cyl('softsteel',(1.2+math.cos(g)*.1,3.5,-1+math.sin(g)*.1),(1.2+math.cos(g)*.13,3.62,-1+math.sin(g)*.13),.009,5)
    # sandbags, slumped with age
    for s in(-1,1):
        for r in range(4):
            for i in range(3-(r>1)):
                if s>0 and r>1:continue
                x=s*2.15+rr(-.03,.03);z=-1.12+i*.42+(r%2)*.2+rr(-.02,.02);o=rr(0,99);blob('cloth',(x,.08+r*.145,z),(.17,.088,.25),rot(rr(-.12,.12),rr(-.05,.05),rr(-.05,.05)),14,9,rr(.75,1.25),.62,lambda d,o=o:1+.10*noise(d[0]*2+o,d[1]*2,d[2]*2)-.10*max(0,abs(d[2])-.8)*4)
# ---------- the way in, hung on its left edge ----------
@part('bunkdoor',11)
def _():
    X('steel',.76,1.06,0,1.5,2.1,.1);plate('steel',(.05,.05,.05),(1.42,0,0),(0,2.02,0),.018,.012);plate('steel',(1.47,.05,-.05),(-1.42,0,0),(0,2.02,0),.018,.012)
    for y in(.45,1.66):sweep('steel',[(.09,y,.066),(1.43,y,.066)],[(.0,-.055),(.0,.055),(-.035,.035),(-.035,-.035)][::-1] if False else [(-.055,0),(.055,0),(.035,.035),(-.035,.035)],1.15,up=(0,0,1))
    for x in(.1,1.42):X('steel',x,1.06,.075,.06,1.94,.02,1.1)
    for x in(.1,1.42):
        for i in range(10):bolt('softmetal',(x,.15+i*.2,.085),(0,0,1),.016,1.5)
    for y in(.12,2.0):
        for i in range(6):bolt('softmetal',(.27+i*.2,y,.069),(0,0,1),.016,1.5)
    c=V(.76,1.05,.17);tube('metal',[c+V(math.sin(a)*.24,-math.cos(a)*.24,0) for a in np.arange(28)/28*2*PI],.021,8,None,1.2,True)
    for a in(0,1.05,2.1):d=V(math.cos(a),math.sin(a),0);tube('metal',[c-d*.24,c-d*.12+V(0,0,.004),c,c+d*.12+V(0,0,.004),c+d*.24],.013,7,None,1.1)
    lathe('metal',((.1,0),(.1,.02),(.06,.035),(.045,.05),(.045,.13),(.055,.135),(.055,.165),(.03,.178),(.001,.18)),(.76,1.05,.06),basis((0,0,1)),18,1.1)
    for s in(-1,1): # bars that slide into the frame
        for y in(.72,1.38):cyl('metal',(.76+s*.12,y,.09),(.76+s*.72,y,.09),.022,10,1.2);[X('steel',.76+s*q,y,.085,.05,.075,.05,1.1) for q in(.3,.6)];beam('metal',(.76+s*.05,1.05+(y-1.05)*.2,.09),(.76+s*.2,y,.09),.02,.02)
    for y in(.4,1.7):
        for k in range(3):cyl('steel',(0,y-.12+k*.082,.03),(0,y-.045+k*.082,.03),.046,14,1+.1*(k%2))
        X('steel',.13,y,.07,.24,.13,.02);[bolt('softmetal',(q,y,.08),(0,0,1),.014,1.5) for q in(.1,.2)]
    plate('hazard',(1.25,1.21,.069),(.16,0,0),(0,.22,0),.008,.004);X('metal',1.33,1.32,.082,.03,.07,.012);bolt('softmetal',(1.33,1.38,.078),(0,0,1),.008)
json.dump(OUTP,open(sys.argv[1],'w'),separators=(',',':'));print('wrote',sys.argv[1],round(os.path.getsize(sys.argv[1])/1e6,1),'MB')
