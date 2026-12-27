# Paints the two Earths. Run: python3 planet.py out_dir [4096]  (4096 makes orbit.jpg and orbit_d.jpg, the sharper pair you see from space)
# planet.jpg: the colour of the ground and sea. planet_d.jpg: R = height, G = cloud, B = sea (255) or land (0)
import sys,numpy as np
from PIL import Image
W=int(sys.argv[2]) if len(sys.argv)>2 else 2048;H=W//2;N='planet' if W==2048 else 'orbit';rs=np.random.RandomState(9);P=rs.permutation(256);P=np.r_[P,P,P];VAL=rs.rand(256).astype(np.float32)
ph=(np.arange(W)+.5)/W*2*np.pi;th=(np.arange(H)+.5)/H*np.pi;TH,PH=np.meshgrid(th,ph,indexing='ij');X=(-np.cos(PH)*np.sin(TH)).astype(np.float32);Y=np.cos(TH).astype(np.float32);Z=(np.sin(PH)*np.sin(TH)).astype(np.float32)
def n(x,y,z):
    i,j,k=(np.floor(v).astype(int) for v in(x,y,z));f=[v-np.floor(v) for v in(x,y,z)];u,v,w=(t*t*t*(t*(t*6-15)+10) for t in f)
    g=lambda a,b,c:VAL[P[P[P[(i+a)&255]+((j+b)&255)]+((k+c)&255)]];L=lambda a,b,t:a+(b-a)*t
    return L(L(L(g(0,0,0),g(1,0,0),u),L(g(0,1,0),g(1,1,0),u),v),L(L(g(0,0,1),g(1,0,1),u),L(g(0,1,1),g(1,1,1),u),v),w)
def fb(s,o,oc=7,ridge=False,wx=0,wy=0,wz=0):
    r=0;t=0;m=.5
    for q in range(oc):
        f=s*2.03**q;v=n((X+wx)*f+o,(Y+wy)*f+o*1.7,(Z+wz)*f+o*.6);v=1-abs(v*2-1) if ridge else v;r=r+v*m;t+=m;m*=.52
    return r/t
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
wa,wb,wc=(fb(2.2,o,4)-.5 for o in(11,23,37));e=fb(1.35,5,9,False,wa*.7,wb*.7,wc*.7);e=e+.05*(fb(7,71,5)-.5);sea=np.quantile(e,.64);h=e-sea
land=S(h,-.0012,.0012);mt=fb(5,91,7,True)*S(h,.01,.09);lat=np.abs(Y);wet=fb(3,51,6)*.75+.32*np.exp(-(lat/.22)**2)-.25*np.exp(-((lat-.42)/.15)**2)+.1*S(lat,.5,.75)
C=lambda *c:np.array(c,np.float32)
def mix(a,b,t):return a+(b-a)*t[...,None]
desert,dry,green,dark,rock,snow=C(176,138,92),C(140,122,74),C(62,82,40),C(30,54,28),C(98,86,74),C(236,240,246)
G=mix(np.broadcast_to(desert,(H,W,3)),dry,S(wet,.2,.34));G=mix(G,green,S(wet,.33,.48));G=mix(G,dark,S(wet,.5,.72));G=G*(.82+.36*fb(16,17,5))[...,None];G=mix(G,rock,S(mt,.42,.72)*.8);G=mix(G,snow,np.maximum(S(mt+lat*.35,.86,.98),S(lat+(fb(6,61,5)-.5)*.35,.9,.955)))
O=mix(np.broadcast_to(C(5,17,42),(H,W,3)),C(10,48,82),S(h,-.09,-.012));O=mix(O,C(34,104,112),S(h,-.016,-.001)*.8);O=mix(O,snow,S(lat+(fb(6,61,5)-.5)*.35,.95,.98))
A=mix(O,G,land)
# weather: bands bent by slow swirls, with fine torn edges
u=(fb(1.6,131,4)-.5);v=(fb(1.6,151,4)-.5);cl=fb(2.6,171,9,False,u*1.5,v*.5,u*-1.1)*.72+fb(9,181,6,False,u,v,u)*.28;band=.05*np.cos(np.arcsin(np.clip(Y,-1,1))*6);cl=S(cl+band,.47,.7)**1.15
Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save(sys.argv[1]+'/%s.jpg'%N,quality=88 if W==2048 else 80)
hh=np.clip(land*(.18+h*2.2+mt*.75),0,1);Image.fromarray((np.dstack([hh,cl,1-land])*255).astype(np.uint8)).save(sys.argv[1]+'/%s_d.jpg'%N,quality=86 if W==2048 else 78,subsampling=0)
