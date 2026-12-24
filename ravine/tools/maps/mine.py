"""Things in the drowned mine, modelled in Blender: python mine.py out.json   (build_mine.mjs carves the rock and sets them down: npm run mine)
Everything you can climb or swim round is as big as it always was."""
from parts import *
def rivets(m,a,b,n,d,r=.012,t=1.5):
    a,b=V(*a),V(*b)
    for i in range(n):bolt(m,a+(b-a)*(i+.5)/n,d,r,rr(.9,1)*t)
# ---------- timber ----------
for k in range(3):
    @part('post%d'%k,20+k)
    def _():
        """a pit prop, 2.4 long, hewn from a trunk: the axe has left flats on it"""
        f=rr(0,40);skin('wood',line((0,0,0),(0,2.4,0),5,.022),lambda i,t,a:.108*(1+.05*math.cos(4*a+f)+.03*math.cos(7*a+t*5+f))*(1.05-.08*t),9,1.2,1.4,rr(.6,.8),True,.05,.9)
        for _ in range(3):
            y,a=rr(.3,2.1),rr(0,6.3);d=V(math.cos(a),0,math.sin(a));cyl('wood',d*.09+V(0,y,0),d*rr(.125,.15)+V(0,y+rr(-.02,.03),0),rr(.018,.03),8,.45)
for k in range(2):
    @part('crate%d'%k,30+k)
    def _():
        """1.03 outside, so it can be made any size"""
        h=.475;X('wood',0,.5,0,.93,.93,.93,.3)
        for u in(-1,1):
            boards('wood',(-h,.03,u*h),(2*h,0,0),(0,.94,0),(0,0,u),.018,5,.01,(.45,.8),nails=(.05,2*h-.05))
            boards('wood',(u*h,.03,-h),(0,0,2*h),(0,.94,0),(u,0,0),.018,5,.01,(.45,.8))
        boards('wood',(-h,h*2+.006,-h),(0,0,2*h),(2*h,0,0),(0,1,0),.018,5,.01,(.6,.95),nails=(.05,.9))
        for u in(-1,1):
            for y in(.055,.95):X('wood',0,y,u*.5,1.03,.09,.03,rr(.8,1.));X('wood',u*.5,y,0,.03,.09,1.0,rr(.8,1.))
            for v in(-1,1):X('wood',v*.47,.5,u*.5,.085,.82,.028,rr(.75,.95));X('wood',u*.5,.5,v*.465,.028,.82,.085,rr(.75,.95))
            beam('wood',(-.41,.12,u*.499),(.41,.88,u*.499),.075,.022,.85)
            for v in(-1,1):
                for y in(0,1):
                    X('iron',u*.46,.06+y*.885,v*.517,.12,.1,.005,1.);[bolt('softmetal',(u*q,.06+y*.885+w,v*.52),(0,0,v),.009,1.5) for q,w in((.42,.025),(.49,-.025))]
@part('cart',40)
def _():
    for s in(-1,1):
        X('iron',0,.27,s*.27,1.72,.13,.07);cyl('metal',(s*.5,.17,-.41),(s*.5,.17,.41),.032,12)
        for k in(-1,1): # wheels with a flange and spokes, in their bearings
            x,z=k*.5,s*.36;w=[(.17,-.012),(.185,-.012),(.185,.0),(.165,.004),(.16,.05),(.135,.05),(.135,-.012)];lathe('metal',w,(x,.17,z),rot(0,s*PI/2),22,1.,False);cyl('metal',(x,.17,z-.02*s),(x,.17,z+.065*s),.045,12,1.2)
            for q in range(6):a=q*PI/3+.3*k;beam('metal',(x,.17,z+s*.02),(x+math.cos(a)*.145,.17+math.sin(a)*.145,z+s*.02),.03,.022)
            X('iron',x,.215,s*.29,.15,.11,.085,1.2);bolt('softmetal',(x-.05,.24,s*.335),(0,0,s),.012);bolt('softmetal',(x+.05,.24,s*.335),(0,0,s),.012)
        X('iron',s*.9,.27,0,.1,.13,.34);tube('metal',[(s*.94,.27,-.05),(s*1.02,.27,-.045),(s*1.04,.27,0),(s*1.02,.27,.045),(s*.94,.27,.05)],.017,8,14)
        # the tub: plates that lean out, a rolled lip, ribs and rivets
        n=unit(V(0,-.13,s));X('iron',0,.85,s*.52,1.75,.97,.03,1.,rot(0,s*.13));m=unit(V(s,-.09,0));X('iron',s*.88,.85,0,.03,.97,1.04,1.,rot(0,0,-s*.08))
        for x in(-.62,0,.62):X('iron',x,.84,s*.548,.06,.93,.03,1.25,rot(0,s*.13));rivets('softmetal',(x,.42,s*.51),(x,1.28,s*.622),7,(0,-.13,s),.012)
        for z in(-.27,.27):X('iron',s*.905,.84,z,.03,.93,.055,1.25,rot(0,0,-s*.08))
        tube('metal',[(-.96,1.325,s*.585),(.96,1.325,s*.585)],.034,10);tube('metal',[(s*.95,1.325,-.585),(s*.95,1.325,.585)],.034,10)
        for z in(-1,1):X('iron',s*.905,.85,z*.545,.075,.95,.075,1.1,rot(0,z*.13,-s*.08));rivets('softmetal',(s*.915,.44,z*.55),(s*.97,1.24,z*.62),6,(s,0,0),.011)
    X('iron',0,.36,0,1.7,.05,.84)
    rocky('ore',(0,1.08,0),(.83,.27,.5),I3,26,12,.6,.16,2.4,.75)
    for i in range(26):
        a=rr(0,6.28);q=math.sqrt(rr(0,1));s=rr(.06,.17)*(1.1-.3*q);rocky('ore',(math.cos(a)*q*.7,1.27+(1-q)*.12+rr(-.02,.03),math.sin(a)*q*.4),(s*rr(.8,1.3),s*rr(.6,.9),s),rot(rr(0,6),rr(-.6,.6),rr(-.6,.6)),9,6,.62,.2,1.6,rr(.65,1.2))
@part('barrel',50)
def _():
    lathe('hazard',[(.0,.012),(.262,.012),(.27,.0),(.284,.0),(.284,.02),(.276,.03),(.276,.255),(.29,.27),(.276,.285),(.276,.515),(.29,.53),(.276,.545),(.276,.77),(.284,.78),(.284,.8),(.27,.8),(.262,.785),(0,.785)],n=26,cap=False);cyl('metal',(.13,.78,.08),(.13,.805,.08),.034,10);cyl('metal',(-.15,.78,-.06),(-.15,.798,-.06),.018,8)
# ---------- the generator ----------
@part('gen',60)
def _():
    X('concrete',0,.1,0,4.4,.24,2.)
    for s in(-1,1):ibeam('iron',(-2.05,.3,s*.42),(1.95,.3,s*.42),.12,.17)
    for x in(-1.9,-.6,.1,1.8):X('iron',x,.3,0,.12,.13,.86)
    for x in(-1.95,-.1,1.85):
        for s in(-1,1):X('iron',x,.232,s*.52,.2,.025,.16);bolt('metal',(x,.24,s*.555),(0,1,0),.026,1.6)
    # the dynamo: a barrel of ribs with end bells and a grille
    lathe('steel',[(.2,0),(.5,.02),(.6,.08),(.62,.12),(.62,1.72),(.6,1.76),(.5,1.86),(.45,1.9)],(-1.9,.95,0),rot(0,0,-PI/2),36)
    for i in range(24):lathe('steel',[(.615,-.012),(.655,-.009),(.655,.009),(.615,.012)],(-1.7+i*.066,.95,0),rot(0,0,-PI/2),36,rr(.85,1.05),False)
    for x in(-1.8,-.09):lathe('steel',[(.6,-.03),(.68,-.03),(.68,.03),(.6,.03)],(x,.95,0),rot(0,0,-PI/2),36,1.15,False);[bolt('softmetal',(x+(-.03 if x<-1 else .03),.95+.65*math.cos(a),.65*math.sin(a)),(-1 if x<-1 else 1,0,0),.02,1.6) for a in np.arange(12)*PI/6]
    lathe('hazard',[(.24,0),(.31,0),(.31,.12),(.24,.12)],(-2.03,.95,0),rot(0,0,-PI/2),24,1.,False)
    for i in range(10):a=i*PI/5;beam('metal',(-2.02,.95,0),(-2.02,.95+math.cos(a)*.29,math.sin(a)*.29),.018,.012)
    for q in(.09,.17,.24):tube('metal',[(-2.025,.95+math.cos(a)*q,math.sin(a)*q) for a in np.arange(20)*PI/10],.006,6,24,closed=False)
    X('steel',-1.0,1.62,0,.62,.2,.46);X('steel',-1.,1.73,0,.68,.03,.52,1.1);rivets('softmetal',(-1.3,1.747,.22),(-.7,1.747,.22),5,(0,1,0),.014)
    for s in(-1,1):X('iron',-1.,.42,s*.4,1.5,.16,.12)
    # the engine: a block, six cylinder heads, pipes on both sides, a fan and radiator
    X('iron',.9,.62,0,1.72,.62,.96);X('steel',.9,1.08,0,1.66,.36,.72)
    for i in range(6):
        x=.2+i*.28;X('steel',x,1.33,0,.235,.16,.6,rr(.9,1.1));X('steel',x,1.43,0,.2,.05,.44,1.2)
        for s in(-1,1):bolt('softmetal',(x,1.455,s*.16),(0,1,0),.02,1.6);tube('metal',[(x,1.32,-.3),(x,1.33,-.42),(x,1.27,-.5)],.036,8,7,.8)
        tube('softmetal',[(x,1.4,.24),(x,1.5,.33),(x+.02,1.36,.42),(x+.02,1.1,.42)],.011,6,9)
    tube('metal',[(.1,1.25,-.5),(1.7,1.25,-.5)],.062,12,8,.8);tube('metal',[(.9,1.25,-.5),(1.15,1.36,-.5),(1.3,1.52,-.34),(1.3,1.8,-.2),(1.3,2.6,-.2),(1.32,3.0,-.35),(1.38,3.3,-.8),(1.4,3.4,-2.4)],.1,16,34,.75)
    for y in(1.75,2.55):lathe('metal',[(.1,-.02),(.145,-.02),(.145,.02),(.1,.02)],(1.3,y,-.2),I3,16,1.2,False);[bolt('softmetal',(1.3+.125*math.cos(a),y+.02,-.2+.125*math.sin(a)),(0,1,0),.013) for a in np.arange(6)*PI/3]
    X('iron',1.72,.98,0,.05,1.36,1.18);[X('metal',1.755,.36+i*.063,0,.02,.02,1.08,.8) for i in range(20)]
    tube('rope',[(1.7,1.52,.3),(1.55,1.62,.3),(1.4,1.5,.32),(1.35,1.3,.34)],.034,10,12);cyl('steel',(1.7,1.64,0),(1.7,1.72,0),.07,14,1.2)
    cyl('steel',(.35,.72,-.48),(.35,.72,-.66),.1,16,.9);cyl('hazard',(.75,.62,-.56),(.75,.98,-.56),.075,16);cyl('hazard',(1.,.62,-.56),(1.,.98,-.56),.075,16)
    # the panel the fuses go in
    X('steel',.9,.95,.6,.98,.7,.22,.75);X('hazard',.9,1.33,.62,1.04,.05,.24)
    for s in(-1,1):X('metal',.9+s*.485,.95,.712,.025,.7,.022,1.2);X('metal',.9,.95+s*.34,.712,.98,.025,.022,1.2);[bolt('softmetal',(.9+s*.46,.95+t*.315,.72),(0,0,1),.015,1.6) for t in(-1,1)]
    X('metal',.9,.95,.708,.62,.3,.012,.55)
    for i in range(3):
        cyl('steel',(.62+i*.28,1.19,.7),(.62+i*.28,1.19,.735),.058,18,1.5);cyl('wax',(.62+i*.28,1.19,.733),(.62+i*.28,1.19,.7365),.047,18,.9);a=rr(-1,1);beam('metal',(.62+i*.28,1.185,.739),(.62+i*.28+math.sin(a)*.038,1.185+math.cos(a)*.038,.739),.006,.003)
    for i in range(5):cyl('metal',(.6+i*.15,.695,.7),(.6+i*.15,.695,.74),.018,10,1.4)
    X('steel',1.62,1.58,.2,.16,.06,.16,1.2)
    for s in(-.25,.15):tube('rope',[(.4+s,1.25,.45),(.36+s,1.7,.42),(.3+s,2.4,.3),(-.1+s,2.85,.55),(-.6+s,3.1,1.),(-1.05+s,3.25,1.5),(-1.4+s,3.75,2.)],.03,9,24)
    tube('rope',[(-.8,1.6,.2),(-.5,1.75,.45),(0,1.55,.55),(.4,1.3,.6)],.026,8,14)
@part('fuel',61)
def _():
    """a cabinet for tools beside it"""
    X('iron',0,.48,0,.66,.92,.62);X('iron',0,.985,0,.72,.04,.7,1.2)
    for s in(-1,1):X('steel',s*.168,.5,.32,.315,.84,.025,rr(.9,1.1));cyl('metal',(s*.03,.45,.33),(s*.03,.58,.36),.01,8,1.5);[cyl('softmetal',(s*.33,y-.03,.33),(s*.33,y+.03,.33),.014,8) for y in(.2,.8)];[X('metal',s*.168,.78+q*.03,.334,.2,.01,.004,.5) for q in range(3)]
    for a in(-.28,.28):
        for c in(-.26,.26):X('metal',a,.0,c,.06,.08,.06)
    tube('softrope',[(-.2,1.01,-.1),(0,1.02,-.24),(.2,1.01,-.1),(.05,1.03,.14),(-.15,1.03,.02)],.02,7,26);X('steel',.18,1.03,.18,.22,.05,.06,1.2,rot(.5))
# ---------- where they slept ----------
for k in range(2):
    @part('bunk%d'%k,70+k)
    def _():
        for a in(-.95,.95):
            for c in(-.4,.4):cyl('metal',(a,0,c),(a,1.7,c),.026,12);blob('metal',(a,1.71,c),(.032,.026,.032),I3,12,6);cyl('rope',(a,0,c),(a,.04,c),.034,10)
            for y in(.42,.66,1.35,1.58):cyl('metal',(a,y,-.4),(a,y,.4),.017,10)
        for h in(.42,1.35):
            for c in(-.4,.4):X('iron',0,h,c,1.9,.05,.03)
            for i in range(11):X('softmetal',-.85+i*.17,h-.005,0,.03,.008,.78,.8)
            f=rr(0,40);g=lambda d:1+.05*noise(d[0]*3+f,d[1]*2,d[2]*3)+.03*noise(d[0]*9+f,d[1]*3,d[2]*9)
            blob('cloth',(0,h+.09,0),(.92,.078,.37),I3,44,12,rr(.75,1.1),.32,g)                                                     # the mattress
            blob('cloth',(.7,h+.2,rr(-.03,.03)),(.2,.075,.29),rot(rr(-.15,.15)),24,12,rr(1.3,1.7),.55,lambda d:1+.07*noise(d[0]*4+f,d[1]*3,d[2]*4)) # the pillow
            # a blanket kicked half off: a sheet that lies over the edge and hangs
            nu,nv=26,20;P=[];s=1 if (h<1)==(k==0) else -1
            for i in range(nu+1):
                for j in range(nv+1):
                    x=-.9+1.12*i/nu+.05*noise(j*.2+f,3);z=s*(-.34+1.02*j/nv);y=h+.185+.022*noise(x*6+f,z*5)+.02*math.sin(x*14+z*5+f)*(.3+j/nv);o=s*z-.385
                    if o>0:y=h+.17-o*(.95+.1*noise(x*3+f));z=s*(.385+.035+.03*math.sin(x*16+f)*min(1,o*6));y=max(y,.02)
                    P.append((x,y,z))
            for q in(0,1):
                F=[(i*(nv+1)+j,(i+1)*(nv+1)+j,(i+1)*(nv+1)+j+1,i*(nv+1)+j+1) for i in range(nu) for j in range(nv)];F=[a[::-1] if (s>0)==(q==0) else a for a in F];F=[a[::-1] for a in F];add('cloth',[(x,y-(.012 if q else 0),z) for x,y,z in P],F,None,.62)
        if k==0:tube('softrope',[(-.95,1.6,.42),(-.7,1.5,.44),(-.5,1.46,.44)],.008,6,8)
@part('table',72)
def _():
    boards('wood',(-.75,.985,-.425),(1.5,0,0),(0,0,.85),(0,1,0),.045,5,.008,(.65,1.),nails=(.12,1.38))
    for a in(-.6,.6):
        for b in(-.3,.3):X('wood',a,.65,b,.075,.7,.075,.7)
        X('softwood',a,.96,0,.05,.09,.7,.6);X('softwood',a,.45,0,.04,.07,.6,.6)
    for b in(-.3,.3):X('softwood',0,.96,b,1.2,.09,.035,.6)
    for x,z in((-.4,.12),(-.12,-.1),(.35,.18)):lathe('softmetal',[(.03,.0),(.036,.002),(.04,.09),(.043,.092),(.037,.092),(.033,.01),(0,.01)],(x,1.036,z),I3,16,1.4,False);tube('softmetal',[(x+.038,1.11,z),(x+.07,1.1,z),(x+.068,1.06,z),(x+.038,1.055,z)],.0045,6,9)
    lathe('softmetal',[(.06,.0),(.1,.018),(.105,.02),(.06,.006),(0,.006)],(.08,1.036,.1),I3,22,1.5,False);cyl('softwax',(.55,1.036,-.2),(.55,1.12,-.2),.022,10)
    for i in range(7):X('softwax',-.1+rr(-.05,.05)+.45,1.038+i*.0015,.02+rr(-.05,.05),.063,.001,.088,rr(.8,1.1),rot(rr(0,6)))
@part('helmet',73)
def _():
    P=[];nu,nv=22,9
    for i in range(nv+1):
        p=i/nv*PI/2
        for j in range(nu):b=j/nu*2*PI;x,y,z=math.sin(p)*math.cos(b),math.cos(p),math.sin(p)*math.sin(b);k=1+.05*math.exp(-(x/.12)**2)*(y>.05)+.02*math.exp(-((abs(x)-.4)/.09)**2);P.append((x*.145*k,y*.135*k,z*.175*k))
    F=[(i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j) for i in range(nv) for j in range(nu)];add('hazard',P,F,None,.62)
    P=[];n=26
    for k,(g,y) in enumerate(((1.,.006),(1.0,-.004),(1.18,-.012),(1.18,-.004))):
        for j in range(n):b=j/n*2*PI;q=g+(.14*max(0,-math.sin(b))**3 if k>1 else 0);P.append((math.cos(b)*.145*q,y,math.sin(b)*.175*q))
    F=[(k%4*n+j,k%4*n+(j+1)%n,(k+1)%4*n+(j+1)%n,(k+1)%4*n+j) for k in range(1,4) for j in range(n)];add('hazard',P,F,None,.5)
    X('softmetal',0,.075,-.168,.06,.055,.02,.8);cyl('softmetal',(0,.078,-.17),(0,.083,-.215),.034,14,1.1);cyl('softwax',(0,.0825,-.2145),(0,.083,-.217),.028,14,1.1);tube('softrope',[(0,.1,-.17),(.02,.145,-.05),(.03,.12,.1),(.02,.03,.18)],.005,5,10)
# ---------- the lift ----------
@part('lift',80)
def _():
    y=.36;X('iron',0,y-.09,0,2.3,.12,2.1)
    for i in range(9):
        for j in range(8):beam('softmetal',(-1.+i*.24+(j%2)*.1,y-.027,-.9+j*.25),(-.93+i*.24+(j%2)*.1,y-.027,-.83+j*.25),.006,.02,1.5) # tread plate
    for a in(-1.08,1.08):
        for b in(-.98,.98):
            X('metal',a,1.6,b,.09,2.6,.09)
            for q in(.42,2.8):X('iron',a*.985,q,b,.02,.2,.17);[bolt('softmetal',(a*.985-.012*np.sign(a),q+w,b+v),(-np.sign(a),0,0),.014) for w in(-.06,.06) for v in(-.05,.05)]
        for q in(.95,1.6,2.85):X('metal',a,q,0,.05,.05,2.)
    for q in(1.25,2.85):X('metal',0,q,.98,2.2,.06,.06)
    X('metal',0,2.86,-.98,2.2,.08,.08)
    # mesh: crossed wires
    def wires(o,u,h,n):
        o,u=V(*o),V(*u);L=np.linalg.norm(u);k=int((L+h)/.17)
        for i in range(1,k):
            d=i*.17
            for s in(0,1):
                a,b=(max(0,d-h),min(h,d)),(min(L,d),max(0,d-L));p=lambda x,z:o+unit(u)*(L-x if s else x)+V(0,z,0)+np.array(n)*(.005 if s else -.005);cyl('softmetal',p(*a),p(*b),.0065,5,1.1)
    wires((-1.05,y,.98),(2.1,0,0),2.46,(0,0,1))
    for s in(-1,1):wires((s*1.08,y,-.95),(0,0,1.9),2.46,(1,0,0))
    X('iron',0,2.98,0,2.3,.08,2.1);X('iron',0,3.05,0,.3,.08,2.,1.2);X('iron',0,3.12,0,.5,.16,.3)
    for s in(-.3,.3):tube('rope',[(s*.4,3.18,0),(s*.7,5,0),(s,7.2,0)],.028,9,10);tube('metal',[(s*.4-.05,3.15,0),(s*.4-.04,3.26,0),(s*.4,3.3,0),(s*.4+.04,3.26,0),(s*.4+.05,3.15,0)],.014,8,12)
    X('hazard',0,y,-1.02,2.2,.04,.1);X('hazard',0,2.86,-1.03,2.2,.1,.02)
    X('steel',.86,1.02,.7,.26,.36,.2);X('steel',.86,1.21,.7,.3,.03,.24,1.2);X('metal',.86,.62,.75,.05,.6,.05);[bolt('softmetal',(.86+a,1.02+b,.6),(0,0,-1),.012,1.6) for a in(-.1,.1) for b in(-.15,.15)];tube('rope',[(.93,1.2,.76),(.98,1.6,.86),(1.02,2.4,.9),(.8,2.9,.9)],.013,7,14)
    lathe('steel',[(.02,.2),(.1,.2),(.21,.12),(.22,.07),(.2,.075),(.09,.17)],(0,2.72,0),I3,20,1.,False)
@part('lamp',90)
def _():
    """a pit lamp hanging from y=0: the bulb is at -.16"""
    cyl('steel',(0,-.0,0),(0,-.09,0),.034,14);lathe('steel',[(.034,-.07),(.06,-.085),(.17,-.135),(.176,-.15),(.166,-.147),(.05,-.1)],n=24,cap=False)
    for i in range(6):a=i*PI/3;tube('softmetal',[(.075*math.cos(a),-.1,.075*math.sin(a)),(.085*math.cos(a),-.17,.085*math.sin(a)),(.06*math.cos(a),-.255,.06*math.sin(a)),(0,-.275,0)],.0045,3,5)
    for y,q in((-.15,.084),(-.21,.08)):tube('softmetal',[(q*math.cos(a),y,q*math.sin(a)) for a in np.arange(12)*PI/6],.0045,3,13,closed=False)
done()
