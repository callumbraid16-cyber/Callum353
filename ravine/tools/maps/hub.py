"""The room behind the sandbox door, where you pick a map and a mode: python hub.py [out.glb], then ../remaster/remaster.py (npm run hub does both).
Light groups: 0 steady, 1 orange trim (the start gate), 2 cyan trim, 3 red lamps"""
import sys,os
sys.dont_write_bytecode=True;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','remaster'),os.path.dirname(os.path.abspath(__file__))]
from shapes import *
from labkit import *
W,D=7,6
room(-W,W,-D,D,(-4.4,0,4.4))
for x,z in((-3,-2.4),(3,-2.4),(-3,2.6),(3,2.6)):light(x,z,0,2.0)
for p,i in(((-4.6,1.8,-1),.5),((4.6,1.8,-1),.5),((0,1.7,1),.5),((0,2,4.4),.35)):lamp(p,0,i)
vent((-5.4,3.0,D),(-1,0,0),(0,0,-1));vent((5.4,3.0,D),(-1,0,0),(0,0,-1));vent((-W,3.0,3.6),(0,0,-1),(1,0,0));vent((W,3.0,3.6),(0,0,1),(-1,0,0))
def gate(z,s,w,h,g,step=True):
    """a heavy frame round a portal in the wall at z; s is the way it faces"""
    for q in(-1,1):
        ibeam('steel',(q*(w/2+.22),0,z+s*.2),(q*(w/2+.22),h+.36,z+s*.2),.34,.4,.03);X('steel',q*(w/2+.06),h/2,z+s*.17,.1,h,.3)
        X('glow%d'%g,q*(w/2+.012),h/2,z+s*.3,.02,h-.1,.04)
        for y in np.arange(.3,h,.42):bolt('softsteel',(q*(w/2+.32),y,z+s*.402),(0,0,s),.02,1.3)
        for y in(.62,1.3):X('hazard',q*(w/2+.22),y,z+s*.21,.37,.15,.43)
        X('steel',q*(w/2+.22),.05,z+s*.22,.62,.1,.6);lamp((q*(w/2-.1),h*.55,z+s*.7),g,.5)
    X('steel',0,h+.2,z+s*.2,w+.9,.36,.44);X('hazard',0,h+.05,z+s*.43,w+.4,.07,.02);X('glow%d'%g,0,h-.012,z+s*.3,w-.1,.02,.04)
    for i in range(9):bolt('softsteel',(-w/2+i*w/8,h+.28,z+s*.422),(0,0,s),.018,1.2)
    if step:
        X('steel',0,.035,z+s*.75,w+.7,.07,1.1)
        for i in range(12):X('softsteel',-w/2+.05+i*(w-.1)/11,.074,z+s*.75,.03,.012,.96,1.3)
        X('hazard',0,.036,z+s*1.31,w+.7,.075,.03)
gate(-D,1,2.6,2.75,1);gate(D,-1,2.2,2.6,2,False)
def screen(c,a,w,h):
    """a big screen on two posts, with a hood, cables and a lit edge; the picture itself is made by the game"""
    r=rot(a);at=lambda x,y,z:V(*c)+r@V(x,y,z);B=lambda m,x,y,z,s,t=1.:box(m,at(x,y,z),s,r,t)
    B('steel',0,0,-.075,(w+.2,h+.2,.13));B('metal',0,0,-.17,(w*.8,h*.7,.1),.6)
    for q in(-1,1):
        B('steel',q*(w/2+.07),0,.0,(.07,h+.2,.05),1.2);B('steel',0,q*(h/2+.07),.0,(w+.2,.07,.05),1.2);B('steel',q*w*.32,-h/2-(c[1]-h/2)/2,-.14,(.12,c[1]-h/2,.12));box('steel',at(q*w*.32,.03-c[1],-.1),(.4,.06,.6),r);B('hazard',q*w*.32,.3-c[1],-.14,(.128,.14,.128))
        for z in(-.3,.1):bolt('softsteel',at(q*w*.32+.13,.06-c[1],z),(0,1,0),.018,1.2)
        for y in(-1,1):bolt('softsteel',at(q*(w/2+.07),y*(h/2+.07),.026),r@V(0,0,1),.016,1.3)
    B('steel',0,h/2+.13,.1,(w+.2,.03,.26));B('glow2',0,h/2+.108,.12,(w-.2,.012,.03));lamp(at(0,0,.8),2,.35)
    tube('rope',[at(w*.2,-h*.3,-.2),at(w*.24,-c[1]*.7,-.32),at(w*.2,.03-c[1],-.4),at(-.1,.03-c[1],-.7)],.018,7,18,.5)
    for i in range(7):B('softmetal',0,-.2+i*.06,-.225,(w*.4,.018,.012))
SC=[[-4.35,1.72,-3.05,.72,3.5,2.3],[4.35,1.72,-3.05,-.72,3.5,2.3]]
for x,y,z,a,w,h in SC:screen((x,y,z),a,w,h)
# a round table in the middle, where the chosen map floats
o=V(0,0,.1);lathe('steel',((.72,0),(.72,.06),(.6,.1),(.3,.14),(.24,.24),(.24,.56),(.34,.66),(.92,.74),(1.0,.77),(1.0,.84),(.96,.86),(.88,.86),(.86,.835)),o,I3,44);lathe('metal',((.86,.836),(.0,.84)),o,I3,44,cap=False)
tube('glow2',[o+V(math.sin(a)*.925,.866,math.cos(a)*.925) for a in np.arange(44)/44*2*PI],.012,6,closed=True);tube('hazard',[o+V(math.sin(a)*1.005,.805,math.cos(a)*1.005) for a in np.arange(44)/44*2*PI],.014,6,closed=True);lamp((0,1.3,.1),2,.35)
for i in range(8):a=i/8*2*PI;bolt('softsteel',o+V(math.sin(a)*.66,.07,math.cos(a)*.66),(0,1,0),.02,1.2)
for i in range(4):a=i/4*2*PI+.4;tube('rope',[o+V(math.sin(a)*.24,.2,math.cos(a)*.24),o+V(math.sin(a)*.5,.16,math.cos(a)*.5),o+V(math.sin(a)*.8,.02,math.cos(a)*.8),o+V(math.sin(a+.2)*1.5,.018,math.cos(a+.2)*1.5)],.016,6,12,.5)
# weapons on the right wall, a bench, a cage on the left with something in it
RK=[W-.09,1.75,1.7]
X('steel',W-.06,1.75,1.7,.08,1.7,2.9);X('steel',W-.1,2.63,1.7,.18,.07,3.0);X('steel',W-.1,.87,1.7,.18,.07,3.0)
for i in range(9):
    for j in range(5):cyl('softsteel',(W-.1,1.05+j*.34,.45+i*.31),(W-.125,1.05+j*.34,.45+i*.31),.008,6,.5)
X('steel',W-.42,.86,1.7,.8,.07,3.0);X('metal',W-.42,.9,1.7,.76,.015,2.94)
for z in(.35,3.05):X('steel',W-.42,.42,z,.66,.84,.06,.9)
X('steel',W-.42,.3,1.7,.66,.04,2.7,.8)
X('steel',W-.3,2.74,1.7,.42,.05,2.9);X('glow0',W-.4,2.71,1.7,.05,.02,2.7)
for z in(.7,1.7,2.7):lamp((W-.8,2.3,z),0,.3)
CG=[-W+1.15,.16,1.7,1.12];x,y,z,r0=CG
lathe('steel',((r0+.14,0),(r0+.14,.08),(r0+.06,.14),(0,.15)),(x,0,z),I3,36);tube('hazard',[(x+math.sin(a)*(r0+.13),.045,z+math.cos(a)*(r0+.13)) for a in np.arange(36)/36*2*PI],.02,6,closed=True)
lathe('steel',((0,3.86),(r0+.06,3.86),(r0+.12,3.92),(r0+.12,4.0),(r0*.5,4.1),(r0*.5,4.4)),(x,0,z),I3,36)
for i in range(22):a=i/22*2*PI;cyl('metal',(x+math.sin(a)*r0,.12,z+math.cos(a)*r0),(x+math.sin(a)*r0,3.9,z+math.cos(a)*r0),.024,8,.7)
for yy in(1.35,2.6):tube('metal',[(x+math.sin(a)*r0,yy,z+math.cos(a)*r0) for a in np.arange(40)/40*2*PI],.03,6,closed=True,tint=.8)
tube('glow3',[(x+math.sin(a)*(r0-.2),3.85,z+math.cos(a)*(r0-.2)) for a in np.arange(30)/30*2*PI],.018,6,closed=True);lamp((x+.6,3.2,z),3,.9);lamp((x+1.5,1.4,z),3,.35)
# footsteps of tape on the floor, from the way in to the way out
for s in(-1,1):
    for i in range(11):X('softhazard',s*1.55,.003,-4.4+i*.86,.07,.008,.42)
for x,z in((-1.9,-3.4),(2.2,3.3)):
    for s in(-1,1):X('softsteel',x+s*.27,.004,z,.04,.012,.58);X('softsteel',x,.004,z+s*.27,.58,.012,.04)
    for i in range(9):X('softsteel',x-.21+i*.0525,.005,z,.022,.012,.5,.9)
finish(sys.argv[1] if len(sys.argv)>1 else '/tmp/hub_raw.glb','The map room',dict(spawn=[0,.02,3.6],look=[0,-.02,-1],screens=SC,start=[0,1.375,-D+.12,2.6,2.75],back=[0,1.3,D-.12,2.2,2.6],table=[0,.84,.1,.8],rack=RK,cage=CG,box=[W,D]))
