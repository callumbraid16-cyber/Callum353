# Walls, ground and skies for Ember Mesa and Vesper Port. Uses the Wall painter from walls.py on CC0 scans from Poly Haven.
# Usage: python3 walls2.py <folder with the 1k scans and the two skies> <output folder>
import os,sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'walls.py')).read().split('B=N/4')[0])
B=N/4;rng=R
def bays():
    for j in range(4):
        for i in range(4):yield i*B,j*B
def arch(w,x,y,ww,h,col,hgt,rough=.8):                    # an opening with a round top
    r=ww/2
    for k in range(int(r)):
        o=r-np.sqrt(max(0,r*r-(r-k)**2));w.box(x+o,y+k,ww-2*o,1,col,hgt,rough)
    return w.box(x,y+int(r),ww,h-int(r),col,hgt,rough)
def lit(s=1):return np.array([[1,.72,.36],[1,.8,.5],[1,.62,.28]][rng.integers(3)],np.float32)*s
def adobe():
    base=scan('patterned_clay_plaster',1,0,(.82,.65,.5),.35)
    base*=(.86+.28*np.asarray(Image.fromarray(np.uint8(rng.random((9,9))*255)).resize((N,N),Image.BICUBIC),np.float32)/255)[...,None]
    w=Wall(base,.95,1.4);ks=[(.16,.42,.46),(.5,.2,.12),(.2,.33,.5)]
    for x,y in bays():
        k=rng.random();c=ks[rng.integers(3)]
        if k<.16:continue
        ww=rng.integers(66,104);h=rng.integers(120,160);x0=x+128-ww/2;w.box(x0-14,y+58,ww+28,h+12,shade=1.16,hgt=2)
        arch(w,x0,y+66,ww,h,tuple(lit(.8)) if rng.random()<.35 else (.07,.055,.05),-4)
        if k<.6:                                          # painted shutters
            for sx in(x0-32,x0+ww+8):
                w.box(sx,y+92,24,h-26,c,2.5,.7)
                for a in range(int((h-30)/9)):w.box(sx+3,y+95+a*9,18,3,shade=.6)
        w.box(x0-18,y+66+h,ww+36,9,(.36,.22,.13),4,.8)
    for j in(0,2):                                        # beam ends poke out of the wall
        for i in range(12):w.box(i*N/12+30,j*B+20,17,17,(.33,.2,.12),6,.9);w.box(i*N/12+30,j*B+37,17,14,shade=.6)
    w.save('adobe')
def rock():
    a=scan('cliff_side',1,.5,(.6,.43,.34))
    # make it join up at the sides and at top and bottom
    k=128;f=np.linspace(0,1,k,dtype=np.float32)
    b=a.copy();b[:,:k]=a[:,:k]*f[None,:,None]+np.roll(a,k,1)[:,:k]*(1-f)[None,:,None];a=b;b=a.copy();b[:k]=a[:k]*f[:,None,None]+np.roll(a,k,0)[:k]*(1-f)[:,None,None]
    return np.clip(b*1.08,0,1)
def cliff():
    a=rock();w=Wall(a,.95,14);w.save('cliff');return a
def carve(a):                                             # a city cut into the cliff: 24 m wide, 24 m tall, four floors
    w=Wall(a*.94+.03,.95,7)
    for j in range(4):
        y=j*B;w.box(0,y+226,N,18,shade=1.28,hgt=7);w.box(0,y+244,N,12,shade=.5,hgt=-1)
        for i in range(4):
            x=i*B;q=rng.random()
            if q<.12:continue
            n=1 if q<.45 else 2 if q<.8 else 3;g=200/n
            for m in range(n):
                ww=g-26;x0=x+30+m*g+4;h=rng.integers(120,158);y0=y+222-h
                arch(w,x0-8,y0-9,ww+16,h+9,None,4);w.box(x0-8,y0+12,ww+16,h-12,shade=1.18)
                on=rng.random()<.3;arch(w,x0,y0,ww,h,tuple(lit(.85)) if on else (.075,.04,.03),-8)
                if not on:w.box(x0,y0+h-30,ww,30,(.16,.085,.06),-7)
            if q>.6:                                      # cloth hung over the ledge
                w.box(x+rng.integers(40,150),y+214,56,40,[(.62,.16,.1),(.12,.4,.42),(.8,.55,.16)][rng.integers(3)],8,.9)
    w.save('carve')
def ground():
    s=scan('aerial_sand',1,.5,(.74,.56,.42),.45);Image.fromarray(np.uint8(np.clip(s,0,1)*255)).save(f'{OUT}/sand.jpg',quality=80)
def night(name,flats):                                    # colour, bump, shine, and _e: the light that comes out
    base=np.full((N,N,3),(.15,.17,.23) if not flats else (.22,.185,.21),np.float32);w=Wall(base,.45,0);w.m[:]=.3 if not flats else .1;E=np.zeros((N,N,3),np.float32)
    cool=[(.75,.9,1),(1,.93,.78),(1,.85,.6),(.45,.95,.95)];warm=[(1,.7,.36),(1,.8,.52),(1,.55,.3),(.75,.7,1)]
    def pane(x,y,ww,h,p):
        S=w.box(x,y,ww,h,(.03,.045,.07),-1.6,.1,.8)
        if rng.random()>p:return
        c=np.array((warm if flats else cool)[min(3,int(rng.exponential(1)))],np.float32)*rng.uniform(.4,1);hh,wd=E[S].shape[:2];g=np.linspace(1.1,.55,hh)[:,None,None]
        E[S]=c*g
        for _ in range(rng.integers(0,4)):                # desks, plants and people against the light
            a=rng.integers(0,max(1,wd-12));t=rng.integers(hh//4,hh*2//3);E[S][hh-t:,a:a+rng.integers(8,26)]*=.25
        if flats and rng.random()<.5:E[S][:,:wd//3]*=.45  # a curtain
    for x,y in bays():
        if flats:
            w.box(x+10,y+206,236,14,(.2,.18,.2),5,.6);w.box(x+16,y+160,224,46,(.09,.1,.13),4,.3,.6)
            pane(x+26,y+34,90,172,.3);pane(x+140,y+34,90,172,.3)
        else:
            p=(.78,.3,.1,0)[rng.integers(4)]
            for a in range(4):pane(x+a*64+3,y+26,58,170,p)
            w.box(x,y+204,256,44,(.2,.23,.3),1.5,.4,.45)
    w.save(name);Image.fromarray(np.uint8(np.clip(E,0,1)*255)).save(f'{OUT}/{name}_e.jpg',quality=84)
def sky(src,name,f):
    a=np.asarray(Image.open(f'{SRC}/{src}.jpg').convert('RGB').resize((4096,2048),Image.LANCZOS),np.float32)/255;a=np.clip(f(a),0,1);im=Image.fromarray(np.uint8(a*255));im.save(f'{OUT}/{name}.jpg',quality=80);im.resize((1024,512),Image.LANCZOS).save(f'{OUT}/{name}_s.jpg',quality=88)
el=np.linspace(1,-1,2048,dtype=np.float32)[:,None,None]    # 1 is straight up, 0 the horizon
def dusk(a):
    h=np.exp(-np.maximum(el,0)*5);return a*np.array([1.12,1.04,1.0],np.float32)+h*np.array([.2,.1,.02],np.float32)*(el>-.25)
def dark(a):
    g=a.mean(2,keepdims=True);h=np.exp(-np.abs(el)*5);star=np.clip(g-.4,0,1)*np.clip((el-.05)/.3,0,1)*1.5
    top=np.array([.018,.028,.075],np.float32);glow=np.array([.34,.12,.3],np.float32)
    return top+h*glow*.75+star*np.array([.8,.9,1.15],np.float32)+0*a
adobe();carve(cliff());ground();night('neon',False);night('flats',True)
sky('qwantani_sunset_puresky','sky_ember',dusk);sky('qwantani_night_puresky','sky_vesper',dark)
