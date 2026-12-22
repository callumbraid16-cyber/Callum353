"""Paints the lab's floor tiles, wall panels and signs. Run: python3 lab_textures.py"""
from make_textures import *
def tile(n=1024):
    k=4; s=n//k; Y,X=np.mgrid[0:n,0:n]; e=np.minimum(np.minimum(X%s,s-X%s),np.minimum(Y%s,s-Y%s)); g=ss(3,8,e); t=rng.random((k,k))[Y//s,X//s]
    d=n01(nz(n,n,2.6)); f=nz(n,n,1.2,lo=20); wear=ss(.5,.95,d); stain=ss(.72,.97,n01(nz(n,n,2.9)))
    col=mix(C('8d948f'),C('a9b0a8'),t*.7+.15); col=mix(col,C('5c5a4c'),wear*.45); col=mix(col,C('3b2a1d'),stain*.55); col*=(1+f*.018)[...,None]; col=mix(C('2a2a26'),col,g)
    save('tile',col,g*.012+t*g*.003+f*.0004,1.)
def panel(n=1024):
    Y,X=np.mgrid[0:n,0:n]; w,h=n//2,n; e=np.minimum(np.minimum(X%w,w-X%w),np.minimum(Y%h,h-Y%h)); g=ss(3,9,e); f=nz(n,n,1.3,lo=20); b=n01(nz(n,n,2.7)); drip=ss(.66,.98,n01(nz(n,n,2.5,sx=9,sy=1)))
    col=mix(C('8b958f'),C('a4aca2'),b); col=mix(col,C('6d4a2c'),drip*.5*ss(.35,.8,b)); band=(np.abs(Y/n-.62)<.035)[...,None]; col=np.where(band,C('4d6a62')*(.8+.3*b[...,None]),col)
    bolts=np.zeros((n,n))
    for cx in(36,w-36,w+36,n-36):
        for cy in(36,n//2,n-36): bolts=np.maximum(bolts,1-ss(7,10,np.hypot(X-cx,Y-cy)))
    col=mix(col,C('55595a'),bolts*.8); col*=(1+f*.015)[...,None]; col=mix(C('1f2221'),col,g); save('panel',col,g*.010+bolts*.004+f*.0003,1.)
def labsigns(n=1024):
    im=Image.new('RGB',(n,n)); fp='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def cell(ix,iy,bg,items,stripe=False):
        c=Image.new('RGB',(512,512),bg); d=ImageDraw.Draw(c)
        if stripe:
            for k in range(-512,1024,72):
                for y0 in(0,452): d.polygon([(k,y0+60),(k+36,y0+60),(k+76,y0),(k+40,y0)],fill=(20,18,14))
        for s,z,y,col in items:
            while d.textlength(s,font=ImageFont.truetype(fp,z))>470: z-=2
            d.text((256,y),s,fill=col,font=ImageFont.truetype(fp,z),anchor='ma')
        a=np.array(c)/255.*(.66+.34*n01(nz(512,512,2.2))[...,None]); a=mix(a,C('2c2219'),ss(.8,1,n01(nz(512,512,1.9)))*.7); im.paste(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')),(ix*512,iy*512))
    Y='#c98a1c'; K='#15130f'; W='#e6e2d2'
    cell(0,0,Y,[('SECTOR 2',84,120,K),('SEALED',104,230,'#7d1410'),('nobody goes in',40,370,K)],True)
    cell(1,0,Y,[('SECTOR 3',84,120,K),('SEALED',104,230,'#7d1410'),('something came out',40,370,K)],True)
    cell(0,1,W,[('NIGHT SHIFT RULES',46,34,'#7d1410'),('1. Keep the fire alive',36,130,K),('2. Sticks are by the tent',36,196,K),('3. No fire? Get up high',36,262,K),('4. Stay until 6 AM',36,328,K),('5. Do not count the tanks',36,414,'#7d1410')])
    cell(1,1,'#12302e',[('THE RAVINE',74,110,'#bff5e6'),('STEP INTO',56,250,W),('THE RING',56,318,W)])
    im.save(f'{OUT}/labsigns.jpg',quality=88)
if __name__=='__main__': tile(); panel(); labsigns()
