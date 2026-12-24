"""Shop fronts, furniture and street things for the Fort"""
from kit import *
COL=['red','blue','cream','black','green','yellow','pink','teal'];DOOR=[]
def mannequin(f,x,z,ry=0):
    c,d=pick(COL),pick(COL);g=f.sub(x,z,ry,.05);blob('mann',g.at(0,1.62,0),(.085,.12,.1),8,6);g.tube('mann',[(0,1.5,0),(0,1.4,0)],[.045,.05],6);g.tube(c,[(0,.82,0),(0,1,0),(0,1.25,.01),(0,1.42,0)],[.15,.14,.18,.1],8)
    for s in(-1,1):g.tube(d,[(s*.08,.86,0),(s*.09,.5,.01),(s*.1,.03,0)],[.088,.07,.055],6);g.tube(c,[(s*.17,1.38,0),(s*.24,1.12,.03)],[.06,.05],6);g.tube('mann',[(s*.24,1.12,.03),(s*.25,.84,.1)],[.036,.03],5)
def rail(f,x,z,ry=0,n=9):
    g=f.sub(x,z,ry)
    for s in(-.75,.75):g.tube('steel',[(s,.03,0),(s,1.45,0)],.018,5);g.b('steel',s,.03,0,.05,.04,.5)
    g.tube('steel',[(-.75,1.45,0),(.75,1.45,0)],.018,5);c,e=pick(COL),pick(COL)
    for i in range(n):g.b(c if i%3 else e,-.62+i*1.24/(n-1),1.02,0,.06,rr(.68,.8),rr(.38,.46),ry=rr(-.12,.12),k=rr(.7,1),skip='b')
def shelf(f,x,z,w,ry=0,h=1.9,cols=COL):
    g=f.sub(x,z,ry);g.b('white',0,h/2,-.2,w,h,.05)
    for s in(-1,1):g.b('white',s*w/2,h/2,0,.05,h,.44)
    y=.12
    while y<h-.1:
        g.b('white',0,y,0,w,.04,.42);a=-w/2+.2
        while a<w/2-.12:
            k=rr(.14,.34)
            if R.random()<.9:q=rr(.16,.32);g.b(pick(cols),a+k/2,y+.02+q/2,rr(-.02,.06),k-.03,q,.24,k=rr(.7,1),skip='bk')
            a+=k+.02
        y+=.45
def table(f,x,z,ry=0,ch='red'):
    g=f.sub(x,z,ry);g.tube('white',[(0,.7,0),(0,.735,0)],.38,14);g.tube('steel',[(0,.02,0),(0,.7,0)],.03,6);g.tube('steel',[(0,.01,0),(0,.04,0)],.22,10)
    for s in(-1,1):
        a=s*.72;g.b(ch,a,.44,0,.4,.035,.4);g.b(ch,a+s*.19,.68,0,.03,.34,.38)
        for i in(-.16,.16):
            for j in(-.16,.16):g.b('steel',a+i,.22,j,.025,.44,.025,skip='tb')
def counter(f,x,z,w,m='black',ry=0):g=f.sub(x,z,ry);g.b(m,0,.48,0,w,.96,.62,bev=.02);g.b('white',0,.98,0,w+.08,.05,.72);g.b('black',w*.25,1.2,0,.36,.3,.05,rx=-.2);g.b('black',w*.25,1.04,-.02,.3,.08,.3)
def birch(x,z,h=5.2,y=.45,n=15,big=.82):
    top=V(x+rr(-.3,.3),y+h,z+rr(-.3,.3));p=lambda k:V(x+(top[0]-x)*k+math.sin(k*5+x)*.07,y+h*k,z+(top[2]-z)*k);tube('birch',[p(k) for k in(0,.3,.6,.85,1)],[.085,.065,.045,.025,.01],7)
    for i in range(n):
        k=.3+.7*i/(n-1);a=i*2.4;l=((1.15-k)*1.25+.15)*big;b=p(k);e=b+V(math.cos(a)*l,.35*l,math.sin(a)*l);tube('birch',[b,e],[.018,.006],4,cap=False);clump(e,V(math.cos(a),.2,math.sin(a)),.85*big)
        if i%2:clump((b+e)/2,V(-math.sin(a),.4,math.cos(a)),.7*big)
    clump(top,V(0,1,0),.8*big)
def bush(x,z,y,s=.5,fl=False,n=3):
    for _ in range(n):clump(V(x+rr(-.2,.2),y+rr(0,.15),z+rr(-.2,.2)),V(rr(-1,1),.9,rr(-1,1)),s)
    if fl:
        for _ in range(4):blob('yellow',V(x+rr(-.35,.35),y+s*rr(.5,.9),z+rr(-.35,.35)),(.035,.035,.035),5,3)
def planter(p,r=1.5,yaw=0,tree=True):
    """a big round planter of rusty steel with a wooden bench round half of it"""
    n=26
    for i in range(n):a=i/n*2*math.pi;F((p[0]+math.cos(a)*r,0,p[2]+math.sin(a)*r),-a).b('plank',0,.26,0,.12,.52,r*2*math.pi/n+.02,k=rr(.8,1.05))
    tube('soil',[V(p[0],.3,p[2]),V(p[0],.45,p[2])],r-.05,18)
    for i in range(15):
        a=yaw+(i-7)*.21;g=F((p[0]+math.cos(a)*(r+.36),0,p[2]+math.sin(a)*(r+.36)),-a);g.b('wood',0,.46,0,.5,.06,.36,k=rr(.8,1.05),bev=.01)
        if i%5==2:g.b('steel',0,.22,0,.36,.44,.05)
    if tree:birch(p[0]+rr(-.2,.2),p[2]+rr(-.2,.2),rr(4.6,6))
    for i in range(8):a=R.random()*6.28;k=rr(.5,r-.35);bush(p[0]+math.cos(a)*k,p[2]+math.sin(a)*k,.45,rr(.35,.55),i%3==0)
def lampPost(p,h=6,arms=1,yaw=0,w=900):
    tube('steel',[V(p[0],0,p[2]),V(p[0],h,p[2])],[.08,.045],8)
    for i in range(arms):
        a=yaw+i*math.pi;d=V(math.cos(a),0,math.sin(a));t=V(p[0],h,p[2]);tube('steel',[t-V(0,.05,0),t+d],.03,6);g=F(t+d*1.05,-a);g.b('black',0,.03,0,.62,.08,.24);g.b('glow1',0,-.02,0,.52,.02,.18);LAMPS.append((*(t+d*1.05-V(0,.25,0)),1,w))
def bin_(p):tube('steel',[V(p[0],0,p[2]),V(p[0],.95,p[2])],.22,12);tube('black',[V(p[0],.95,p[2]),V(p[0],1.05,p[2])],.235,12)
def bollard(p):tube('steel',[V(p[0],p[1]-.1,p[2]),V(p[0],p[1]+.93,p[2]),V(p[0],p[1]+.98,p[2])],[.055,.055,.035],8)
def shelter(f):
    """a trolley shelter: a half barrel of clear plastic"""
    for x in(-2.2,0,2.2):f.tube('fin',[(x,0,-1.2),(x,1.5,-1.2),(x,2.1,-.8),(x,2.35,0),(x,2.1,.8),(x,1.5,1.2),(x,0,1.2)],.035,6)
    L=[(1.5,-1.2),(2.1,-.8),(2.35,0),(2.1,.8),(1.5,1.2)]
    for(a,b),(c,d) in zip(L,L[1:]):quad('canopy',f.at(-2.3,c,d),f.at(2.3,c,d),f.at(2.3,a,b),f.at(-2.3,a,b))
    for i in range(6):
        x=-1.5+i*.4
        for q in(-.62,.1):
            g=f.sub(x+.4,q+.28);g.b('steel',0,.75,0,.8,.04,.5);g.b('steel',0,.5,0,.75,.03,.45);g.b('red',-.42,.95,0,.05,.05,.5)
            for s in(-1,1):g.b('steel',0,.62,s*.25,.8,.28,.02)
def fin(f,x,y,l=4.3,up=.2):f.tube('fin',[(x,y,0),(x,y+up*l*.5,l*.5),(x,y+up*l,l),(x,y+up*(l+.06),l+.06)],[.125,.115,.095,.05],8)
def canopy(f,w,y,l=3.6,up=.2,post=True,gap=2.1):
    n=max(2,round(w/gap));Y=lambda z:y+z*up+.13
    for i in range(n):
        x=-w/2+(i+.5)*w/n;fin(f,x,y,l+.7,up)
        if post and i%3==1:f.tube('fin',[(x,0,l-.55),(x,y+(l-.55)*up,l-.55)],[.08,.07],10)
        f.b('frame',x+w/n/2,Y(l/2)+.02,l/2,.04,.05,l,rx=-math.atan(up),skip='kb')
    for z in(.35,l*.5,l-.02):f.b('steel',0,Y(z)+.01,z,w,.05,.07,skip='lr')
    quad('canopy',f.at(-w/2,Y(l)+.05,l),f.at(w/2,Y(l)+.05,l),f.at(w/2,Y(0)+.05,.02),f.at(-w/2,Y(0)+.05,.02))
def sign(f,t,x,y,z,w,h,bg,col,font='sans',deep=.06,frame=True,pad=.2,d=.28):
    """a box sign with letters that stick out, on a steel frame"""
    f.b(ink(bg),x,y,z,w,h,d,bev=.03);L=t.split('/');n=len(L)
    for i,q in enumerate(L):f.text(q,x,y+(h-2*pad)*((n-1)/2-i)/n,z+d/2,w-2*pad,(h-2*pad)/n*(.86 if n>1 else 1),col,font,deep)
    if frame:
        for s in(-1,1):
            X=x+s*(w/2+.18);f.b('frame',X,y+.25,z-.25,.09,h+.9,.09);f.b('frame',X,y+.25,z-.75,.09,h+.9,.09)
            for k in range(3):f.b('frame',X,y-h*.45+k*h*.45,z-.5,.06,.06,.5,rx=.5)
def glazing(f,w,H,door=0,z=-.08,tr=2.7,cols=None):
    n=max(2,round(w/2));p=w/n;f.b('frame',0,.06,z,w,.12,.16);f.b('frame',0,H,z,w,.14,.16)
    for i in range(n+1):
        x=-w/2+i*p
        if door and abs(x)<door/2-.05:continue
        f.b('frame',x,H/2,z,.07,H,.13,skip='tb')
    g=lambda a,b,y0,y1:b-a>.05 and quad('glass',f.at(a,y0,z),f.at(b,y0,z),f.at(b,y1,z),f.at(a,y1,z))
    if door:
        g(-w/2,-door/2,.1,H);g(door/2,w/2,.1,H);g(-door/2,door/2,tr,H);f.b('frame',0,tr,z,door,.12,.16)
        for s in(-1,1):f.b('frame',s*door/2,tr/2,z,.09,tr,.16)
    else:g(-w/2,w/2,.1,H)
    y=tr
    while y<H-.5:f.b('frame',0,y,z+.005,w,.05,.1);y+=2.2
def room(f,w,H,d,wall='white',floor='tilef',z=-.16):
    x=w/2;f.s(wall,(-x,0,z-d),(w,0,0),(0,H,0));f.s(wall,(-x,0,z),(0,0,-d),(0,H,0));f.s(wall,(x,0,z-d),(0,0,d),(0,H,0));f.s(floor,(-x,.02,z),(w,0,0),(0,0,-d));f.s('white',(-x,H,z-d),(w,0,0),(0,0,d),step=2)
def display(f,w,H,kind,deep):
    """what you see through the window of a shop you cannot go into"""
    wall=pick(['white','white','woodf','dark','navy','cream']);room(f,w-.2,H,deep,wall,pick(['tilef','woodf']));n=max(1,round(w/3.4))
    for i in range(n):x=(i+.5)*w/n-w/2;f.b('glow0',x,H-.04,-1.1,min(1.8,w/n-.4),.05,.14,skip='tlrkf');f.lamp(x,H-.3,-1.0,0,95)
    x=-w/2+.9
    while x<w/2-.6:
        if kind=='food':
            table(f,x,-deep*.55,rr(-.3,.3),pick(['red','black','brown','teal']));x+=2
        elif kind=='box':
            s=rr(.3,.6);f.b('white',x,s/2+.03,-.95,.7,s,.6);q=rr(.3,.6);f.b(pick(COL),x,s+.03+q/2,-.95,rr(.25,.5),q,.3,ry=rr(-.5,.5));x+=rr(1,1.5)
        else:mannequin(f,x,-rr(.7,1.1),rr(-.4,.4));x+=rr(1.1,1.8)
    if kind=='food':f.b('woodf',0,.55,-deep-.02,w-1,1.1,.3);f.b('black',0,H-.75,-deep+.05,w-1.2,.7,.06)
    else:
        x=-w/2+1.2
        while x<w/2-.9:
            for y in(1.1,1.7,2.3):
                f.b('white',x,y,-deep,1.7,.04,.34);k=-.7
                while k<.75:q=rr(.16,.32);f.b(pick(COL),x+k,y+.02+q/2,-deep+.02,.14,q,.18,k=rr(.7,1),skip='bk');k+=rr(.18,.34)
            x+=2.1
def clothes(f,w,d):
    z=-3.6
    while z>-d+4:
        x=-w/2+2
        while x<w/2-1.2:
            if abs(x)>1.4:rail(f,x,z,1.57 if R.random()<.3 else 0) if R.random()<.78 else mannequin(f,x,z,rr(-1,1))
            x+=2.7
        z-=2.8
    x=-w/2+1.4
    while x<w/2-1:shelf(f,x,-d+1.4,2.3);x+=2.5
    counter(f,0,-d+3.4,3)
    for s in(-1,1):mannequin(f,s*3,-1.2,s*-.3)
def aisles(f,w,d,m='red'):
    x=-w/2+2.6
    while x<w/2-2:
        if abs(x)>1.3:
            for s in(-1,1):
                z=-6.6
                while z>-d+3:shelf(f,x+s*.24,z,2.5,s*1.5708,1.8);z-=2.6
        x+=2.9
    for x in(-w/3,w/3):counter(f,x,-3.2,1.9,m,1.57)
    x=-w/2+1.5
    while x<w/2-1:shelf(f,x,-d+1.4,2.4,0,2.2);x+=2.5
def toys(f,w,d):
    x=-w/2+1.4
    while x<w/2-1:shelf(f,x,-d+1.4,2.4,0,2.6);x+=2.5
    for s in(-1,1):
        z=-4
        while z>-d+4:shelf(f,s*(w/2-.55),z,2.4,-s*1.5708,2.2);z-=2.6
    counter(f,w/4,-d+5,2.4,'yellow')
    for _ in range(7):
        x=rr(-w/2+2.4,w/2-2.4);r=rr(.18,.42)
        if abs(x)>1.1:blob(pick(COL),f.at(x,r+.02,rr(-d+5,-3)),(r,r,r),14,10)
    g=f.sub(-w/4,-6);g.b('brown',0,.55,0,.8,.9,.6,bev=.1);blob('brown',g.at(0,1.35,0),(.38,.36,.34),12,9)
    for s in(-1,1):blob('brown',g.at(s*.3,1.66,0),(.13,.13,.07),8,6);blob('brown',g.at(s*.5,.75,.15),(.16,.36,.16),8,6);blob('black',g.at(s*.13,1.42,.31),(.04,.05,.03),6,5)
def diner(f,w,d,m='red'):
    z=-3
    while z>-d+5.5:
        for x in((-w/2+1.6,w/2-1.6) if w>8 else(-w/2+1.15,)):table(f,x,z,0,m)
        z-=2.4
    counter(f,0,-d+3.6,w-3,m);f.b('black',0,3,-d+.6,w-2,.9,.08)
    for i,t in enumerate(('CHICKEN 6.50','FRIES 2.99','WRAP 5.99')):f.text(t,(i-1)*(w-2.4)/3,3,-d+.66,(w-2.4)/3-.3,.3,'cream',deep=0)
    f.b('steel',0,2.2,-d+.9,w-3,.5,.9)
INSIDE={'clothes':clothes,'aisles':aisles,'toys':toys,'diner':diner}
def coping(f,w,d,h):
    for x,z,a,c in((0,-.09,w+.1,.3),(0,-d+.09,w+.1,.3),(-w/2+.1,-d/2,.3,d-.5),(w/2-.1,-d/2,.3,d-.5)):f.b('cap',x,h-.06+(.012 if a<1 else 0),z,a,.4,c)
def shop(f,w,d,h,name,style,sg,kind='clothes',enter=None,back=True,small=False,sw=None,wing=None):
    """one unit. style: stone (right side of the Fort), glass (left side), low (the inner row)"""
    bg,col,font=(sg+('sans',))[:3];BW='clad' if not small else 'stone';H={'stone':3.7,'glass':5.7,'low':3.1}[style];dw=2.6 if enter else 0
    f.s(BW,(w/2,0,0),(0,0,-d),(0,h,0));f.s(BW,(-w/2,0,-d),(0,0,d),(0,h,0));f.s('clad',(-w/2,h-.3,0),(w,0,0),(0,0,-d),3,3);coping(f,w,d,h)
    if small:f.s('stone',(w/2,0,-d),(-w,0,0),(0,2.9,0),1.6);f.s('zinc',(w/2,2.9,-d),(-w,0,0),(0,h-2.9,0),4.8);f.b('cap',0,2.9,-d-.04,w,.14,.14)
    else:f.s('clad',(w/2,0,-d),(-w,0,0),(0,h,0))
    for i in range(int(w/9)):f.b('cap',rr(-w/2+1.5,w/2-1.5),h+.2,rr(-d+3,-4),rr(1.4,2.4),1.1,rr(1.2,1.8))
    if small:deep=1.9
    else:deep=2.4
    if enter:
        room(f,w-.3,H,d-1);z=-3
        while z>-d+2:
            n=max(1,round(w/5))
            for i in range(n):x=(i+.5)*w/n-w/2;f.b('glow0',x,H-.05,z,1.5,.05,.3,skip='tlrkf');f.lamp(x,H-.35,z,0,130)
            z-=4.4
        INSIDE[enter](f,w,d);DOOR.append([f.at(0,0,1.6),f.at(0,0,-2.2),f.at(0,0,-5)])
    else:display(f,w,H,kind,deep)
    glazing(f,w,H,dw)
    if style=='stone':
        # sandstone below, slatted panels between posts, slanted metal above
        for s in(-1,1):f.b('stone',s*(w/2-.4),2.1,.2,.82,4.2,.5,skip='b')
        n=round(w/7)
        for i in range(1,n):
            x=-w/2+i*w/n
            if abs(x)>1.6:f.b('stone',x,2.1,.2,.9,4.2,.5,skip='b')
        f.s('stone',(-w/2,H,.1),(w,0,0),(0,.55,0),1.6);f.b(ink(bg),0,H-.32,.16,min(w-2.2,5.2),.62,.1);f.text(name.replace('/',' '),0,H-.32,.21,min(w-2.6,4.6),.36,col,font,.02)
        f.s('louvre',(-w/2,H+.55,.02),(w,0,0),(0,2.7,0),2.4);n=max(2,round(w/2.5))
        for i in range(n+1):f.b('fin',-w/2+.06+i*(w-.12)/n,H+1.9,.08,.16,2.75,.2,skip='tb')
        y=H+3.25;f.b('cap',0,y,.08,w,.18,.26);f.s('zinc',(-w/2,y,.05),(w,0,0),(0,h-y,0),4.8);canopy(f,w,H+.75)
        a=sw or min(w-2,6.4);b=a*.5;sign(f,name,(wing or 0),h-b*.28,.75,a,b,bg,col,font)
    elif style=='glass':
        f.b('dark',0,H+.35,.05,w,.7,.3)
        for s in(-1,1):f.b('dark',s*(w/2-.12),H/2,.05,.26,H,.3,skip='tb')
        f.s('zinc',(-w/2,H+.7,.02),(w,0,0),(0,h-H-.7,0),4.8);canopy(f,w,H+.25,3.9)
        f.text(name.replace('/',' '),w*.16 if w>8 else 0,4.1,.02,min(4.4,w*.5),.62,'fin',font,.05);a=sw or min(w-1.6,6);b=a*.46;sign(f,name,(wing or 0),h-b*.25,.7,a,b,bg,col,font);f.b(ink(bg),w/2-.5,3.6,.75,.09,1.1,.9);f.b('frame',w/2-.5,4.1,.4,.05,.05,.8)
    else:
        for s in(-1,1):f.b('stone',s*(w/2-.27),H/2+.05,.16,.55,H+.1,.42,skip='b')
        f.b('fin',0,H+.18,.05,w,.26,.3);f.b(ink(bg),0,H+1.0,.06,w-.5,1.15,.2);f.text(name.replace('/',' '),0,H+1.0,.16,min(w-1,4.2),.6,col,font,.04)
        f.s('zinc',(-w/2,H+.3,.0),(w,0,0),(0,h-H-.3,0),4.8);canopy(f,w,H+.2,2.6,.16,gap=1.8)
        g=F(f.at(0,0,-d),f.yaw+math.pi)
        if back:
            g.b(ink(bg),0,3.9,.08,min(w-1,3.8),1.2,.14);g.text(name.replace('/',' '),0,3.9,.15,min(w-1.5,3.3),.6,col,font,.04)
            for i in range(max(1,round(w/3.4))):x=(i+.5)*w/max(1,round(w/3.4))-w/2;g.b('frame',x,1.35,.03,1.9,2.5,.08);g.b(pick(['win','win',ink(bg),'white']),x,1.35,.08,1.74,2.34,.02)
