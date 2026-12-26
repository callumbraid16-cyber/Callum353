"""Glasgow Fort, years after the last shopper left. A horseshoe of big shops, a street, a row of small ones, the car park, and the
cinema at the end, shrunk to about a third of the real size. The shops are the ones on the centre's own map, in plain lettering."""
import kit
from kit import *

CX, CY = 0, -4
RF, DEEP, RI, RO = 42, 12, 28.5, 33.5          # front of the big shops, how deep they go, and the small row's two faces
rad = math.radians
pol = lambda a, r, z=0: (CX + math.cos(rad(a)) * r, CY + math.sin(rad(a)) * r, z)
face = lambda a: rad(a - 90)                    # turn so that +y points away from the middle


def ring(m, r0, r1, a0, a1, z, da=3., shade=None):
    a0, a1 = min(a0, a1), max(a0, a1)                # this way round, or it would face the ground
    n = max(1, round(abs(a1 - a0) / da))
    for i in range(n):
        p, q = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        quad(m, pol(p, r0, z), pol(p, r1, z), pol(q, r1, z), pol(q, r0, z), shade)


def kerb(r, a0, a1, z=.12, w=.14):
    n = round(abs(a1 - a0) / 4)
    for i in range(n):
        p, q = V(pol(a0 + (a1 - a0) * i / n, r)), V(pol(a0 + (a1 - a0) * (i + 1) / n, r)); d = q - p
        box('concrete', ((p + q) / 2) + V((0, 0, z / 2)), (d.length + .02, w, z), rz=math.atan2(d.y, d.x), shade=.9)


# ---------- the ground ----------
for r0, r1 in ((0, 6), (6, 14), (14, 21), (21, 28)): ring('asphalt', r0, r1, 360, 0, 0, 6 if r0 else 15, .7)
ring('paving', 28, 42.2, 201, -15, .12, 3); kerb(28, 201, -15)
ring('asphalt', 28, 54, 345, 201, 0, 4, .75); ring('asphalt', 54, 74, 201, -15, 0, 4, .55); ring('asphalt', 42, 54.2, 201, -15, .0, 4, .4)
ring('ground', 54, 78, 345, 201, .02, 3)
for k in range(60):                                      # the grass coming back through the tarmac
    a, r = rr(0, 360), rr(4, 27)
    for _ in range(5): x, y, _z = pol(a, r); x += rr(-.5, .5); y += rr(-.5, .5); tube('~leaves', [(x, y, 0), (x + rr(-.08, .08), y + rr(-.08, .08), rr(.15, .3)), (x + rr(-.25, .25), y + rr(-.25, .25), rr(.3, .55))], [.018, .012, .002], 3)

def leaves(c, s, n=26, seed=0, shade=1., size=.2):
    """a clump: small loose cards, thicker towards the outside"""
    c = V(c)
    for k in range(n):
        d = V((rr(-1, 1), rr(-1, 1), rr(-1, 1)))
        if d.length < .1: continue
        d = d.normalized() * rr(.45, 1.05); p = c + V((d.x * s[0], d.y * s[1], d.z * s[2])); u = V((rr(-1, 1), rr(-1, 1), rr(-.6, .6))).normalized(); v = d.cross(u)
        if v.length < .1: continue
        v.normalize(); L = size * rr(.6, 1.5); w = L * .5; t = shade * rr(.6, 1.5)
        quad('~leaves', p - u * L, p - v * w, p + u * L, p + v * w, (t * rr(.9, 1.6), t, t * .8))


# ---------- things people left ----------


def mannequin(x, y, a, pose=0, head=True, z=0):
    with at((x, y, z), a):
        P = 'white'; s = rr(.72, .95)
        cyl('steel', (0, 0, 0), (0, 0, .03), .2, 12)
        for k in (-1, 1): tube(P, [(k * .09, 0, .95), (k * .1, .02, .5), (k * .1, -.02 + .1 * (k > 0) * (pose == 2), .04)], [.085, .06, .04], 7, shade=s)
        tube(P, [(0, 0, .88), (0, 0, 1.08), (0, .01, 1.32), (0, 0, 1.48), (0, 0, 1.58)], [.14, .115, .165, .13, .045], 9, shade=s)
        for k in (-1, 1):
            e, h = [((k * .26, .03, 1.18), (k * .25, .1, .92)), ((k * .24, .2, 1.3), (k * .16, .5, 1.42)), ((k * .33, 0, 1.2), (k * .2, .1, .98)), ((k * .3, .05, 1.65), (k * .16, .1, 1.9))][pose % 4]
            if rr() < .86: tube(P, [(k * .17, 0, 1.44), e, h], [.055, .042, .03], 6, shade=s)
        if head: ball(P, (0, .015, 1.72), (.085, .105, .13), 2, shade=s)
        if rr() < .45: tube(R.choice(('cloth', 'red', 'teal', 'dark')), [(0, 0, 1.5), (0, 0, 1.3), (0, 0, 1.02), (0, 0, .8)], [.13, .185, .16, .21], 9, cap=False)


def rail(x, y, a, L=1.8):
    with at((x, y, 0), a):
        for s in (-1, 1): cyl('steel', (s * L / 2, 0, 0), (s * L / 2, 0, 1.45), .02, 5); box('steel', (s * L / 2, 0, .02), (.05, .6, .04))
        cyl('steel', (-L / 2, 0, 1.45), (L / 2, 0, 1.45), .02, 5)
        for k in range(int(L / .13)):
            if rr() < .62: h = rr(.55, .95); box(R.choice(('cloth', 'red', 'teal', 'green', 'dark', 'yellow', 'white')), (-L / 2 + .1 + k * .13, 0, 1.4 - h / 2), (.05, .42, h), rz=rr(-.3, .3), shade=rr(.4, .9), taper=.7)


def shelf(x, y, a, L=2.4, H=2.0, stuff=('boards', 'teal', 'white', 'red', 'yellow'), keep=.5):
    with at((x, y, 0), a):
        box('panel', (0, 0, H / 2), (L, .04, H)); box('steel', (0, 0, .1), (L, .7, .2))
        for z in np.arange(.55, H, .45):
            box('steel', (0, 0, z), (L, .64, .03))
            for s in (-1, 1):
                for k in range(int(L / .22)):
                    if rr() < keep * .5: h = rr(.1, .3); box('~' + R.choice(stuff), (-L / 2 + .15 + k * .22, s * .2, z + .015 + h / 2), (rr(.08, .18), .14, h), rz=rr(-.4, .4), shade=rr(.4, 1))


def trolley(x, y, a, tip=False):
    with at((x, y, .35 if tip else 0), a, PI / 2 if tip else 0):
        for z, w, l in ((.5, .4, .7), (1.0, .55, .95)): tube('steel', [(-w / 2, -l / 2, z), (w / 2, -l / 2, z), (w / 2, l / 2, z), (-w / 2, l / 2, z), (-w / 2, -l / 2, z)], .012, 4)
        for k in range(9): u = k / 8 - .5; tube('~steel', [(u * .4, -.35, .5), (u * .55, -.475, 1)], .006, 3); tube('~steel', [(u * .4, .35, .5), (u * .55, .475, 1)], .006, 3); tube('~steel', [(-.2, u * .7, .5), (-.275, u * .95, 1)], .006, 3); tube('~steel', [(.2, u * .7, .5), (.275, u * .95, 1)], .006, 3); tube('~steel', [(-.2, u * .7, .5), (.2, u * .7, .5)], .006, 3)
        cyl('red', (-.27, -.56, 1.06), (.27, -.56, 1.06), .02, 6)
        for sx in (-1, 1):
            tube('steel', [(sx * .2, -.35, .5), (sx * .2, -.4, .15), (sx * .2, .4, .15)], .014, 4)
            for sy in (-1, 1): cyl('rubber', (sx * .2 - .015, sy * .36, .06), (sx * .2 + .015, sy * .36, .06), .06, 8)


def shell(rows):
    """a skin pulled over ribs. Each rib is the right half of an outline, from the bottom middle to the top middle"""
    t = bmesh.new(); L = []
    for y, half in rows:
        full = list(half) + [(-x, z) for x, z in half[-2:0:-1]]; L.append([t.verts.new((x, y, z)) for x, z in full])
    n = len(L[0])
    for a, b in zip(L, L[1:]):
        for k in range(n): t.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    t.faces.new(L[0][::-1]); t.faces.new(L[-1]); bmesh.ops.recalc_face_normals(t, faces=t.faces)
    return t


def carbody():
    """pressed steel: rounded nose and tail, a crease along the side, and arches cut for the wheels"""
    ribs = []
    for y, lo, sh, top, w in ((-2.1, .42, .66, .72, .7), (-2.06, .32, .78, .9, .79), (-1.9, .27, .82, .97, .84), (-1.2, .24, .84, .98, .865), (-.4, .23, .83, .96, .87), (.5, .23, .82, .95, .87), (.95, .23, .8, .95, .865), (1.3, .24, .77, .9, .86), (1.75, .26, .72, .83, .83), (1.98, .3, .64, .75, .78), (2.08, .36, .56, .66, .7)):
        ribs.append((y, [(0, lo), (w * .84, lo), (w * .97, lo + .09), (w, (lo + sh) / 2), (w * .985, sh - .07), (w * .95, sh), (w * .84, top - .02), (w * .4, top + .015), (0, top + .02)]))
    t = shell(ribs); me = bpy.data.meshes.new('b'); t.to_mesh(me); t.free(); o = bpy.data.objects.new('b', me); kit.COL.objects.link(o)
    t = bmesh.new()
    for y in (1.3, -1.28):
        for sx in (-1, 1): bmesh.ops.create_cone(t, cap_ends=True, segments=20, radius1=.365, radius2=.365, depth=.5, matrix=Matrix.Translation((sx * .86, y, .31)) @ Euler((0, PI / 2, 0)).to_matrix().to_4x4())
    mc = bpy.data.meshes.new('c'); t.to_mesh(mc); t.free(); c = bpy.data.objects.new('c', mc); kit.COL.objects.link(c)
    d = o.modifiers.new('cut', 'BOOLEAN'); d.operation, d.object, d.solver = 'DIFFERENCE', c, 'EXACT'; bpy.context.view_layer.update()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.objects.remove(c)
    return out


CAR = []


def car(x, y, a, m='rust', open_=0, tilt=0):
    """a hatchback, nose to +y, left for years"""
    if not CAR: CAR.append(carbody())
    flat = R.random() < .45
    with at((x, y, tilt * .3 - (.05 if flat else 0)), a, 0, tilt):
        s = rr(.7, 1.1)
        t = bmesh.new(); t.from_mesh(CAR[0]); merge(m, t, s, True)
        # the cabin: glass all round, a roof on top, and pillars between
        cab = lambda k, z0=.93: shell([(y0 * k, [(0, z0), (w0, z0), (w1, z1 - .06), (w1 * .9, z1), (0, z1 + .02)]) for y0, w0, w1, z1 in ((-1.93, .7, .69, 1.0), (-1.55, .74, .62, 1.33), (-1.1, .76, .6, 1.4), (-.3, .77, .6, 1.43), (.25, .77, .59, 1.4), (1.08, .74, .72, .99))])
        merge('glass', cab(1), None, True)
        t = shell([(y0, [(0, z1), (w1, z1 - .055), (w1 * .97, z1), (w1 * .7, z1 + .035), (0, z1 + .045)]) for y0, w1, z1 in ((-1.62, .6, 1.31), (-1.4, .62, 1.37), (-.8, .62, 1.41), (-.2, .61, 1.42), (.2, .6, 1.4), (.36, .57, 1.36))]); merge(m, t, s, True)
        for sx in (-1, 1):
            for p0, p1 in (((.755, 1.1, .94), (.595, .3, 1.36)), ((.785, -.32, .95), (.62, -.36, 1.38)), ((.775, -1.15, .96), (.625, -1.05, 1.37)), ((.725, -1.92, .96), (.61, -1.52, 1.33))): tube(m, [(p0[0] * sx, *p0[1:]), (p1[0] * sx, *p1[1:])], .034, 5, shade=s * .9)
            tube('dark', [(sx * .79, 1.0, .945), (sx * .8, -.3, .955), (sx * .76, -1.8, .97)], .014, 4)                         # window rubber
            for y0 in (.98, -.33, -1.18): box('~black', (sx * .872, y0, .62), (.012, .014, .5), ry=0)                            # door gaps
            for y0 in (.0, -.95): box('~dark', (sx * .876, y0 - .1, .78), (.03, .2, .035), bev=.01)
            box(m, (sx * .93, .84, 1.0), (.2, .1, .13), bev=.04, shade=s); box('~glass', (sx * .93, .787, 1.0), (.16, .01, .09))
            for y0 in (1.3, -1.28):
                r = .29 if flat else .315
                cyl('black', (sx * .5, y0, .32), (sx * .64, y0, .32), .36, 16)
                cyl('rubber', (sx * .66, y0, r), (sx * .85, y0, r), r, 20); cyl('rubber', (sx * .85, y0, r), (sx * .87, y0, r), r, 20, r - .035); cyl('steel', (sx * .855, y0, r), (sx * .872, y0, r), .195, 16, .18, shade=.55)
                for k in range(7): b = k * PI * 2 / 7; box('~black', (sx * .874, y0 + math.cos(b) * .115, r + math.sin(b) * .115), (.008, .06, .06), rx=b)
            ball('~white', (sx * .6, 1.985, .6), (.17, .09, .075), 2, shade=.8); ball('~red', (sx * .7, -2.03, .74), (.09, .07, .13), 2, shade=.7)
            ball('~yellow', (sx * .77, 1.9, .59), (.05, .09, .05), 1, shade=.8)
        box('dark', (0, 2.05, .4), (1.38, .1, .17), bev=.05); box('~black', (0, 2.075, .545), (.62, .05, .09), bev=.02); box('dark', (0, -2.08, .42), (1.4, .1, .18), bev=.05)
        box('~white', (0, 2.11, .4), (.5, .012, .1)); box('~yellow', (0, -2.14, .56), (.5, .012, .1))
        for k in range(9): box('~black', (rr(-.2, .2), 2.105, .52 + k * .005), (.5, .006, .004))
        for q in (-.28, .28): tube('~dark', [(q, 1.13, .965), (q + .28, .86, 1.07)], .009, 4)                                        # wipers
        cyl('dark', (.45, -2.02, .3), (.45, -2.16, .28), .03, 8)
        if open_:
            with at((open_ * .87, .96, 0), open_ * 1.05): box(m, (0, -.62, .62), (.055, 1.22, .55), bev=.02, shade=s); box('glass', (0, -.68, 1.12), (.02, .8, .36)); tube(m, [(0, -.02, .9), (0, -.42, 1.33), (0, -1.15, 1.32), (0, -1.22, .9)], .022, 5, shade=s)


def tree(x, y, h=7, seed=0, leafy=.6):
    P = [V((x, y, -.1)), V((x + rr(-.2, .2), y + rr(-.2, .2), h * .35)), V((x + rr(-.5, .5), y + rr(-.5, .5), h * .7)), V((x + rr(-.7, .7), y + rr(-.7, .7), h))]
    tube('bark', P, [.2, .15, .09, .02], 7, .15, seed)
    for k in range(9):
        a = k * 2.4 + seed; p = P[1].lerp(P[3], k / 10); L = (1 - k / 13) * h * .28; e = p + V((math.cos(a) * L, math.sin(a) * L, L * .75)); tube('bark' if k < 3 else '~bark', [p, p.lerp(e, .5) + V((0, 0, .1)), e], [.07, .045, .01], 5, .1, k)
        if rr() < leafy: leaves(e, (rr(.5, .9), rr(.5, .9), rr(.35, .6)), 24, seed, 1, .15)
        for q in range(3): f = p.lerp(e, .45 + q * .18); tube('~bark', [f, f + V((rr(-.6, .6), rr(-.6, .6), rr(.2, .7))) * (h / 7)], [.022, .004], 3)


def hedge(r, a0, a1, h=1.0, w=1.1):
    n = max(1, round(abs(a1 - a0) * rad(r) / .9))
    for i in range(n): p = pol(a0 + (a1 - a0) * (i + .5) / n, r + rr(-.1, .1), h * .42); ball('leaf', p, (.55, w * .45, h * .5), 1, .4, i * 3.1 + r, .6); leaves(p, (.75, w * .62, h * .66), 34, i, 1, .13)


def lamppost(x, y, h=9, on=False, heads=2, a=0):
    with at((x, y, 0), a):
        cyl('steel', (0, 0, 0), (0, 0, 1.1), .16, 8, .13); cyl('steel', (0, 0, 1), (0, 0, h), .09, 8, .05)
        for s in (-1, 1)[:heads]:
            cyl('steel', (0, 0, h - .1), (s * 1.0, 0, h + .1), .035, 5); box('dark', (s * 1.2, 0, h + .1), (.7, .28, .12), bev=.03)
            if on: box('~glowwarm', (s * 1.2, 0, h + .03), (.55, .2, .02))
        if on: lamp((0, 0, h - .35), on, (1, .68, .36), .3)


def fixture(x, y, z, w, col=(.8, .95, 1), g='glowcold', turn=0, tilt=0):
    with at((x, y, z), turn, 0, tilt): box('white', (0, 0, 0), (1.6, .3, .08)); box('~' + (g if w else 'white'), (0, 0, -.05), (1.5, .16, .02)); [cyl('~dark', (s * .6, 0, .04), (s * .6, 0, .7), .01, 4) for s in (-1, 1)]; lamp((0, 0, -.3), w, col, .4) if w else None


def litter(w, d, n=14):
    for _ in range(n): box('~paper', (rr(-w / 2, w / 2), rr(.5, d), .13), (rr(.15, .3), rr(.2, .4), .003), rz=rr(0, 6), shade=rr(.4, 1))
    for k in range(4): ball('concrete', (rr(-w / 2, w / 2), rr(1, d - 1), .15), (rr(.1, .3), rr(.1, .3), .08), 1, .4, rr(0, 9))


def board(n, c, b, p, w, h, rz=0, tilt=0, deep=.03):
    """a shop name on a board, on two lines if it is long. Faces -y before turning"""
    L = n.split(' ')
    if len(n) > 9 and len(L) > 1:
        k = min(range(1, len(L)), key=lambda k: max(len(' '.join(L[:k])), len(' '.join(L[k:])))); n = ' '.join(L[:k]) + '\n' + ' '.join(L[k:])
    rows = n.split('\n'); q = min(h * (.74 if len(rows) == 1 else .43), (w - .2) / (.68 * max(map(len, rows))))
    with at(p, rz):
        with at((0, 0, 0), 0, 0, tilt): box(b, (0, 0, 0), (w, .16, h), bev=.02, shade=rr(.65, .95)); text(c, n, (0, -.09, 0), q, deep=deep, res=2)


# ---------- a shop. +x runs along the front to the right as you look at it, +y goes in, z up ----------
def shop(a0, a1, sign, H=7.6, inside=None, tint=1., floor='tile', door='wide', two=False):
    am = (a0 + a1) / 2
    w = 2 * RF * math.sin(rad(abs(a0 - a1)) / 2)
    f = RF * math.cos(rad(abs(a0 - a1)) / 2)
    z1 = 5.6 if two else 3.3
    with at(pol(am, f), face(am)):
        D = DEEP
        # shell
        for s in (-1, 1): box('concrete', (s * (w / 2 - .02), D / 2, H / 2), (.2, D, H), shade=.8); box('stone', (s * (w / 2 - .3), -.12, z1 / 2), (.8, .5, z1), shade=(1.3, 1.1, .85))
        box('concrete', (-w / 4 - .55, D, H / 2), (w / 2 - 1.1, .2, H), shade=.7); box('concrete', (w / 4 + .55, D, H / 2), (w / 2 - 1.1, .2, H), shade=.7); box('concrete', (0, D, H / 2 + 1.2), (2.3, .2, H - 2.4), shade=.7)    # with a way out at the back
        box('dark', (0, D / 2, H - .1), (w, D + .4, .22)); box('dark', (0, -.1, H + .15), (w, .5, .5))
        quad(floor, (-w / 2, 0, .125), (w / 2, 0, .125), (w / 2, D, .125), (-w / 2, D, .125), .75)
        ceil = H - .4 if two else 3.9
        if not two: quad('panel', (-w / 2, D, ceil), (w / 2, D, ceil), (w / 2, 0, ceil), (-w / 2, 0, ceil), .5)
        # metal skin with slanted seams above the glass
        box('skin', (0, -.1, (z1 + H) / 2), (w, .24, H - z1), shade=tint)
        n = int(w / 1.5)
        for k in range(-2, n + 1):
            for s in (-1, 1):
                x0 = -w / 2 + k * 1.5 + (0 if s > 0 else 2.0); pts = [(x0, z1 + .1), (x0 + s * (H - z1) * .62, H - .1)]
                pts = [(min(w / 2, max(-w / 2, x)), z) for x, z in pts]
                if abs(pts[1][0] - pts[0][0]) > .8 and (abs(abs(pts[0][0]) - w / 2) > .01 and abs(abs(pts[1][0]) - w / 2) > .01): cyl('~dark', (pts[0][0], -.225, pts[0][1]), (pts[1][0], -.225, pts[1][1]), .014, 3)
        # glass front: some whole, some boarded, some gone
        mid = 1.6 if inside else 0; e = w / 2 - .7; m_ = max(1, round((e - mid) / 1.5)); xs = [*np.linspace(-e, -mid, m_ + 1), *np.linspace(mid, e, m_ + 1)[0 if inside else 1:]]
        for i in range(len(xs)): cyl('dark', (xs[i], 0, .1), (xs[i], 0, z1), .045, 5)
        for x0, x1 in zip(xs, xs[1:]):
            c, ww = (x0 + x1) / 2, x1 - x0
            if abs(c) < mid:
                box('glass', (c, 0, 2.95), (ww, .05, .7)) if not two else None; continue
            for z in ((1.75, 4.45) if two else (1.75,)):
                hh = 3.1 if z < 3 else 2.2; r = rr()
                if not inside or r < .4: box('glass', (c, 0, z), (ww, .04, hh))
                elif r < .62: [box('boards', (c, -.05, z - hh / 2 + .2 + k * .42), (ww + .1, .04, .36), ry=rr(-.05, .05), shade=rr(.6, 1.1)) for k in range(int(hh / .42))]
                else:                                      # teeth of glass left in the frame
                    for k in range(5): u = x0 + ww * (k + .5) / 5; quad('~glass', (u - ww / 10, 0, z - hh / 2), (u + ww / 10, 0, z - hh / 2), (u + rr(-.1, .1), 0, z - hh / 2 + rr(.1, .6)), (u - .01, 0, z - hh / 2 + .05)); quad('~glass', (u + ww / 10, 0, z + hh / 2), (u - ww / 10, 0, z + hh / 2), (u - .02, 0, z + hh / 2 - rr(.1, .5)), (u, 0, z + hh / 2 - rr(.1, .5)))
                    box('dark', (c, 0, .2), (ww, .08, .16))
            box('dark', (c, 0, 3.25), (ww, .1, .1)); box('dark', (c, 0, z1), (ww, .14, .12))
        if inside: [(tube('dark', [(s * (mid - .05), .35, .12), (s * (mid - .05), .35, 1.6), (s * (mid - .05), .85, 1.6), (s * (mid - .05), .85, .12)], .035, 5), box('~white', (s * (mid - .05), .6, .95), (.02, .4, 1.1), shade=.5)) for s in (-1, 1)]
        # canopy: white poles leaning out, and what is left of the glass on them
        for k in range(int(w / 2.1)):
            x = -w / 2 + 1.0 + k * 2.1; cyl('white', (x, -.1, 3.75), (x, -3.1, 4.15), .09, 8, shade=.8); cyl('steel', (x, -.2, 5.2 if not two else 5.5), (x, -2.4, 4.12), .018, 4)
            if rr() < .7: box('glass', (x + 1.05, -1.6, 4.0), (2.0, 2.8, .05), rx=-.133)
        # the sign
        if sign:
            sw = (w - 1.2) / len(sign)
            for k, (n, c, b) in enumerate(sign):
                L = min(sw - .3, max(3.6, len(n) * 1.0 + 1)); board(n, c, b, (-w / 2 + .6 + sw * (k + .5), -.36, z1 + (H - z1) * .56 + .2), L, 1.75, tilt=rr(-.16, .16) if rr() < .3 else 0, deep=.05)
        litter(w, D, 16)
        if inside: inside(w, D, H)
        elif rr() < .8: [box('steel', (0, -.12, .3 + k * .22), (w - 1.6, .05, .19), rx=.2, shade=.7) for k in range(13)]


def ms(w, D, H):
    # a floor upstairs along the back, dead escalators up to it, and a crowd of shop dummies that all face the door
    box('concrete', (0, D - 2.6, 3.55), (w - .4, 5.0, .2), shade=.8); [cyl('steel', (x, D - 5.0, .1), (x, D - 5.0, 3.5), .12, 8) for x in (-5, 0, 5)]
    for k in range(int(w / 1.2)): x = -w / 2 + .6 + k * 1.2; cyl('steel', (x, D - 5.05, 3.6), (x, D - 5.05, 4.6), .02, 4) if not -4.6 < x < -1.6 else None
    for x0, x1 in ((-w / 2 + .3, -4.4), (-1.9, w / 2 - .3)): cyl('steel', (x0, D - 5.05, 4.6), (x1, D - 5.05, 4.6), .03, 5)
    for i in range(17): box('steel', (-3.15, 1.5 + i * .33, .2 + i * .205), (2.3, .34, .22), shade=.6)
    for s in (-1, 1): tube('black', [(-3.15 + s * 1.2, 1.2, 1.0), (-3.15 + s * 1.2, 1.6, 1.15), (-3.15 + s * 1.2, 7.0, 4.6), (-3.15 + s * 1.2, 7.5, 4.6)], .06, 6); box('steel', (-3.15 + s * 1.2, 4.2, 2.25), (.06, 6.4, .7), rx=.555, shade=.8)
    for k in range(13): mannequin(rr(2.2, w / 2 - 1), rr(3.2, 6.4), PI + rr(-.2, .2), R.randrange(4), rr() < .8)
    for k in range(4): rail(2.4 + (k % 2) * 2.4, 8.2 + (k // 2) * 1.5, rr(-.2, .2))
    for k in range(5): mannequin(-w / 2 + 1.5 + k * 2.7, D - 1.2, PI, 0, k != 2, 3.65)
    fixture(3, 5, 6.6, 34, (.75, .9, 1)); fixture(-4, 9, 3.2, 0); spot('dark0', (w / 2 - 1.2, D - 1.2, 0), 0); spot('perch0', (0, 4, 6.9)); spot('anom0', (-w / 2 + 1.5, 9, 1.4)); spot('tri0', (0, D - 4.4, 3.68))


def clothes(w, D, H, ringed=False):
    for x in (-w / 2 + 1.0, -2.2, 2.2, w / 2 - 1.0):         # a clear way up the middle, so nothing gets stuck in here. Not you, not them
        for y in (3.4, 5.9, 8.4):
            if rr() < .75 and not (x < 0 and y > 8 and ringed): rail(x, y, PI / 2 + rr(-.12, .12))
    box('white', (w / 2 - 1.6, 9.8, .55), (2.4, .8, 1.0), bev=.03, shade=.6); box('black', (w / 2 - 1.8, 9.8, 1.2), (.4, .3, .3), bev=.02)
    if ringed:
        for k in range(7): a = k / 7 * 2 * PI; mannequin(-3.1 + math.cos(a) * 1.3, 9.2 + math.sin(a) * 1.3, a + PI / 2, 1, k != 3)
    else: [mannequin(q * rr(2.4, w / 2 - 1), 1.4, PI + rr(-.4, .4), R.randrange(4), rr() < .7) for q in (-1, 1, 1)]


def hm(w, D, H): clothes(w, D, H, True); fixture(0, 6, 3.7, 12, (1, .3, .2), 'glowred'); spot('anom1', (-3.1, 9.2, 1.5)); spot('mon0', (2, 10.6, .1)); spot('dark1', (-w / 2 + 1, D - 1, 0))
def chemist(w, D, H):
    for i, x in enumerate((-3.6, -1.9, 1.9, 3.6)): shelf(x, 5.8, PI / 2 + (.12 if i == 1 else 0), 5.0, 1.9, ('white', 'teal', 'white', 'yellow'), .8)
    box('white', (-1.6, 10.9, .6), (w - 5, .7, 1.1), bev=.02, shade=.7); text('green', '+', (0, 11.82, 2.6), 1.4, deep=.04); [cyl('~yellow', (rr(-3, 3), rr(9, 10), .13), (rr(-3, 3), rr(9, 10), .15), .03, 6) for _ in range(5)]
    fixture(1.5, 6, 3.7, 16, (.6, 1, .8)); fixture(-3, 3, 3.5, 0, tilt=.4); spot('dark2', (w / 2 - 1, 11.2, 0)); spot('perch1', (0, 6.5, 3.8))
def cafe(w, D, H):
    for k in range(6):
        x, y = (-2.8, 2.8)[k % 2], 2.4 + (k // 2) * 2.5; cyl('dark', (x, y, .12), (x, y, .85), .04, 6); cyl('wood', (x, y, .85), (x, y, .89), .45, 14); cyl('dark', (x, y, .12), (x, y, .16), .3, 10)
        for q in range(2):
            with at((x + (1 if q else -1) * .8, y + rr(-.2, .2), 0 if rr() < .7 else .25), rr(0, 6), 0 if rr() < .7 else 1.4): box('wood', (0, 0, .5), (.42, .42, .05)); box('wood', (0, .2, .8), (.42, .04, .55)); [cyl('dark', (sx * .17, sy * .17, .1), (sx * .17, sy * .17, .5), .015, 4) for sx in (-1, 1) for sy in (-1, 1)]
        cyl('~white', (x + .1, y, .89), (x + .1, y, .98), .04, 8)
    box('wood', (1.9, 9.9, .65), (4, .8, 1.1), bev=.03, shade=.6); box('steel', (1.4, 10, 1.45), (1.0, .55, .5), bev=.04); box('black', (0, 11.85, 2.7), (5, .06, 1.2)); text('white', 'SORRY WE ARE CLOSED', (0, 11.8, 2.7), .38)
    fixture(0, 5, 3.4, 14, (1, .75, .45), 'glowwarm'); spot('anom2', (w / 2 - 1.2, 11, 1.4)); spot('dark3', (-w / 2 + 1, 11, 0))
def jackets(w, D, H): clothes(w, D, H); fixture(-2, 7, 3.7, 0, tilt=.3); spot('mon1', (0, 10.5, .1)); spot('dark4', (0, 10.8, 0)); spot('perch2', (1, 5, 3.8))
def home(w, D, H):
    for k in range(3):
        with at((-w / 2 + 2.2 + k * 3.6, 9, .12), rr(-.1, .1)): box('wood', (0, 0, .3), (1.6, 2.1, .35), bev=.03); box('cloth', (0, 0, .58), (1.55, 2.0, .24), bev=.06, shade=3); box('wood', (0, 1.05, .7), (1.6, .08, 1.1)); [box('white', (s * .38, .7, .75), (.55, .35, .14), bev=.05, shade=.7) for s in (-1, 1)]
    ball('cloth', (-w / 2 + 5.8, 8.9, .95), (.35, .85, .22), 2, .3, 4, 2.2)       # somebody is under that one
    for k in range(2): sofa(-3.4 + k * 6.8, 4, PI + rr(-.4, .4))
    lamp((3, 9.8, 1.4), 9, (1, .6, .3)); ball('~glowwarm', (3, 10.4, 1.4), .11, 2); cyl('steel', (3, 10.4, .1), (3, 10.4, 1.3), .02, 5); spot('dark5', (w / 2 - 1, 11, 0)); spot('anom3', (0, 6.4, 1.5))
def sofa(x, y, a, m='cloth'):
    with at((x, y, .12), a): s = rr(1, 2.4); box(m, (0, 0, .25), (2.1, .9, .35), bev=.06, shade=s); box(m, (0, .38, .6), (2.1, .25, .65), bev=.08, shade=s); [box(m, (k * 1.0, 0, .42), (.22, .9, .5), bev=.07, shade=s) for k in (-1, 1)]; [box(m, (k * .45, -.05, .5), (.85, .68, .16), bev=.05, shade=s * 1.1) for k in (-1, 1)]
def argos(w, D, H):
    for x in (-3.9, -2.4, 2.4, 3.9): box('white', (x, 2.4, .6), (1.1, .6, 1.0), bev=.02, shade=.6); box('~paper', (x, 2.35, 1.16), (.5, .32, .09), rx=.1); box('blue' if 0 else 'bluepaint', (x, 2.09, .6), (1.1, .02, .3))
    box('bluepaint', (0, 5.2, .6), (w - 5.4, .6, 1.1), bev=.02); text('red', 'COLLECT HERE', (0, 5.5, 3.2), .55)
    for i in range(3):
        with at((-w / 2 + 2 + i * 3.1, 8.9, 0)):
            for sx in (-1, 1): [box('stripe', (sx * 1.2, sy * .35, 1.75), (.06, .06, 3.4)) for sy in (-1, 1)]
            for z in (.4, 1.4, 2.4, 3.2): box('steel', (0, 0, z), (2.4, .75, .05)); [box('boards', (-.9 + q * .6, 0, z + .05 + .2), (rr(.3, .5), rr(.4, .6), .4), rz=rr(-.2, .2), shade=rr(.6, 1.1)) for q in range(4) if rr() < .6]
    fixture(0, 7, 3.6, 12, (1, .8, .5), 'glowwarm'); spot('mon2', (0, 10.8, .1)); spot('dark6', (-w / 2 + .8, 10.8, 0)); spot('perch3', (2, 6.6, 3.8))
def bargain(w, D, H):
    clothes(w, D, H); box('red', (0, 11.8, 2.7), (6, .06, .9)); text('white', 'EVERYTHING MUST GO', (0, 11.75, 2.7), .5); fixture(2, 8, 3.7, 9, (1, .2, .12), 'glowred'); spot('anom4', (w / 2 - 1.3, 9, 1.4)); spot('dark7', (0, 10.8, 0))
def sofas(w, D, H): [sofa(-w / 2 + 2 + (k % 3) * 2.6, 3 + (k // 3) * 3, rr(-.5, .5) + PI * (k % 2)) for k in range(8)]; mannequin(-w / 2 + 2, 5.2, PI, 1, False); fixture(0, 6, 3.7, 0); spot('dark8', (0, 11, 0))
def living(w, D, H):
    for x in (-4, -2, 2, 4): shelf(x, 5.6, PI / 2, 5.4, 2.4)
    [trolley((-1, 1, 1)[k] * rr(2.6, w / 2 - 1), rr(1.2, 2.5), rr(0, 6), k == 1) for k in range(3)]; fixture(-2, 6, 3.7, 14, (.7, 1, .8), 'glowgreen'); spot('mon3', (w / 2 - 1.5, 10.8, .1)); spot('perch4', (0, 4, 3.8))
def toys(w, D, H):
    for i, x in enumerate((-4.2, -2.1, 2.3)): shelf(x, 5.8, PI / 2 + (.12 if i == 2 else 0), 5.2, 2.2, ('red', 'yellow', 'teal', 'green', 'stripe'), .9)
    for k in range(9): ball(R.choice(('red', 'yellow', 'teal', 'stripe')), (rr(-w / 2 + 1, w / 2 - 1), rr(1, 11), .3), rr(.12, .2), 2, shade=rr(.5, 1))
    for x, y, s, a in ((0, 10.4, 1.9, PI), (w / 2 - 1.4, 3, .8, 2.4), (-w / 2 + 1, 2.2, .7, 3.6)):          # bears. One of them is very big
        with at((x, y, .12), a, scale=s):
            ball('copper', (0, 0, .34), (.27, .24, .33), 2, .08); ball('copper', (0, .02, .82), (.22, .2, .2), 2, .08); ball('wood', (0, .2, .77), (.1, .09, .08), 2)
            for q in (-1, 1): ball('copper', (q * .16, 0, 1.0), .075, 1); ball('copper', (q * .27, .14, .45), (.09, .2, .09), 2); ball('copper', (q * .17, .3, .12), (.11, .22, .11), 2); ball('black', (q * .08, .2, .87), .024, 1)
    fixture(0, 5, 3.7, 12, (1, .55, .8), 'glowwarm'); spot('anom5', (0, 8.2, 1.5)); spot('dark9', (w / 2 - 1, 11, 0)); spot('perch5', (-2, 7, 3.8))


W_, K_ = 'white', 'black'
SHOPS = [(200, 180, [('M&S', W_, 'dark')], 9.4, ms, True), (179, 166, [('H&M', 'red', W_)], 7.6, hm, 0), (165, 152, [('BOOTS', W_, 'bluepaint')], 7.6, chemist, 0), (151, 142, [('PRIMARK', 'teal', W_), ('NEW LOOK', W_, K_)], 7.4, None, 0),
         (141, 129, [('COSTA', W_, 'red')], 7.6, cafe, 0), (128, 113, [('SUPERDRY', 'stripe', K_), ('SKECHERS', W_, 'bluepaint')], 8.2, jackets, 0), (105, 89, [('NEXT', W_, K_)], 8.2, home, 0), (88, 73, [('ZARA', K_, W_), ('RIVER ISLAND', W_, K_), ('WATERSTONES', W_, K_)], 8.2, None, 0),
         (72, 58, [('ARGOS', W_, 'red')], 7.6, argos, 0), (57, 48, [('HOBBYCRAFT', W_, 'red'), ('POUNDLAND', W_, 'teal')], 7.4, None, 0), (47, 33, [('TK MAXX', W_, 'red')], 7.8, bargain, 0), (32, 22, [('SCS', W_, 'red')], 7.4, sofas, 0), (21, 7, [('ASDA LIVING', W_, 'green')], 8.0, living, 0), (6, -10, [('SMYTHS TOYS', 'yellow', 'bluepaint')], 7.6, toys, 0)]
for a0, a1, sign, H, ins, two in SHOPS: shop(a0, a1, sign, H, ins, tint=rr(.8, 1.1), two=bool(two), floor=R.choice(('tile', 'concrete', 'boards')))
# the way through to the yard behind, between two of them
with at(pol(109, 48), face(109)): box('steel', (-1.6, -3, 1.2), (.08, 2, 2.4), rz=.6); text('yellow', 'STAFF ONLY', (0, -5.6, 3.6), .4); box('steel', (0, -5.5, 3.6), (4, .08, .7)); [box('green', (1.9, y, .75), (1.2, 1.9, 1.3), bev=.04, shade=.8) for y in (0, 2.6)]

# ---------- the small row, open to the street and to the car park ----------
KI = [(196, 187), (184, 175), (170, 161), (158, 149), (146, 137), (134, 125), (77, 68), (65, 56), (53, 44), (38, 29), (26, 17), (13, 4)]
# four names each: two over the street, two over the car park
KN = [n.split(', ') for n in '''CLAIRE'S, CLINTONS, THREE, ANN SUMMERS
BARRHEAD TRAVEL, BEAVERBROOKS, BLUE LAGOON, CARD FACTORY
CHISHOLM HUNTER, EE, FOOTASYLUM, FOOT LOCKER
BREAD MEATS BREAD, FUEL JUICE BAR, FORT NEWS, SUBWAY
GREGGS, GUY & BEARD, H.SAMUEL, HEAVENLY DESSERTS
HOLLAND & BARRETT, HOTEL CHOCOLAT, JD, LUSH
MAMAS & PAPAS, MANGO, MENKIND, MILLIE'S COOKIES
O2, OFFICE, PANDORA, PROCOOK
QUIZ, RITUALS, SCHUH KIDS, SMIGGLE
SPECSAVERS, STARBUCKS, SWAROVSKI, THE BODY SHOP
THE FRAGRANCE SHOP, THE PERFUME SHOP, TIMPSON, TUI
VICTORIA'S SECRET, VISION EXPRESS, VODAFONE, WARREN JAMES'''.split('\n')]
LOOK = {'CLAIRE\'S': (W_, 'teal'), 'EE': ('yellow', 'teal'), 'THREE': (W_, K_), 'SUBWAY': ('yellow', 'green'), 'GREGGS': (W_, 'bluepaint'), 'JD': (W_, K_), 'STARBUCKS': (W_, 'green'), 'SPECSAVERS': (W_, 'green'), 'VODAFONE': (W_, 'red'), 'CARD FACTORY': (W_, 'bluepaint'), 'HOLLAND & BARRETT': (W_, 'green'), 'O2': (W_, 'bluepaint'), 'FOOT LOCKER': (W_, 'red'), 'TUI': ('red', W_), 'TIMPSON': (W_, 'red'), 'THE BODY SHOP': (W_, 'green'), 'LUSH': (W_, K_), 'VISION EXPRESS': (W_, 'bluepaint'), 'MILLIE\'S COOKIES': (W_, 'red'), 'MENKIND': (W_, 'stripe')}
for (a0, a1), nm in zip(KI, KN):
    am = (a0 + a1) / 2; w = 2 * RI * math.sin(rad(a0 - a1) / 2); D = RO - RI; op = rr() < .62
    with at(pol(am, RI), face(am)):
        wood = rr() < .5
        for s in (-1, 1): box('copper' if wood else 'brick', (s * w / 2, D / 2, 1.8), (.2, D, 3.4))
        box('dark', (0, D / 2, 3.55), (w + 1.0, D + 1.4, .22)); quad('panel', (-w / 2, D, 3.4), (w / 2, D, 3.4), (w / 2, 0, 3.4), (-w / 2, 0, 3.4), .5); quad('concrete', (-w / 2, 0, .13), (w / 2, 0, .13), (w / 2, D, .13), (-w / 2, D, .13), .7)
        for y, out in ((0, -1), (D, 1)):
            box('skin' if not wood else 'copper', (0, y, 3.1), (w, .16, .7))
            if op:
                for s in (-1, 1): box('copper' if wood else 'brick', (s * (w / 2 - .5), y, .5), (.8, .14, .9)); box('glass', (s * (w / 2 - .5), y, 1.85), (.8, .04, 1.8)) if rr() < .6 else None
            else: [box('steel', (0, y, .25 + k * .24), (w - .3, .05, .21), rx=.2 * out, shade=rr(.55, .8)) for k in range(11)]
        for q, n in enumerate(nm):
            out = q < 2; c, b = LOOK.get(n, R.choice(((W_, K_), (K_, W_), (W_, 'dark'), ('bluepaint', W_))))
            board(n, c, b, ((-1, 1)[q % 2] * w * .25, D + .74 if out else -.74, 3.86), w / 2 - .08, .98, PI if out else 0, rr(-.13, .13) if rr() < .25 else 0)
        if op: box('wood', (w / 2 - 1.1, D / 2, .6), (.6, D - 2.2, .95), bev=.02, shade=.7); litter(w - 1, D, 5)
        if op and rr() < .5: fixture(-.3, D / 2, 3.2, 7, R.choice(((1, .7, .4), (1, .25, .15), (.6, .9, 1))), 'glowwarm')

# ---------- the street: trees in boxes, benches, bins, bollards, dummies that got out ----------
for i, a in enumerate(range(190, -10, -14)):
    if 104 < a < 114: continue
    x, y, _ = pol(a, 38); box('stone', (x, y, .4), (1.7, 1.7, .6), rz=face(a), bev=.05, shade=(1.2, 1.05, .85)); leaves((x, y, .8), (.75, .75, .35), 34, i, 1, .15); tree(x, y, rr(4.5, 6.5), i, .45)
    if i % 2: 
        with at(pol(a - 5, 36.6, .12), face(a - 5)): [box('wood', (0, -.16 + k * .16, .45), (1.9, .12, .05)) for k in range(3)]; [box('steel', (s * .7, 0, .22), (.08, .45, .44)) for s in (-1, 1)]
    else: x, y, _ = pol(a - 6, 40.2); cyl('dark', (x, y, .12), (x, y, 1.05), .27, 12); tube('dark', [(x + math.cos(q) * .27, y + math.sin(q) * .27, 1.05) for q in np.linspace(0, 2 * PI, 13)], .03, 5, cap=False)
for a in np.arange(122, 80, -2.2): x, y, _ = pol(a, 28.8); cyl('steel', (x, y, .1), (x, y, 1.05), .06, 8); ball('steel', (x, y, 1.05), .065, 1)
for a, r, t in ((155, 36, 0), (152, 37, 2), (62, 36.5, 1), (20, 37, 3), (99, 33, 0), (96, 34.5, 2), (102, 35, 1)): x, y, _ = pol(a, r); mannequin(x, y, rr(0, 6), t, rr() < .8, .12)
for a, r in ((178, 36), (133, 37.2), (84, 31), (50, 37), (10, 36), (70, 39)): x, y, _ = pol(a, r); trolley(x, y, rr(0, 6), rr() < .5)
for i, a in enumerate((187, 168, 147, 128, 100, 81, 60, 41, 23, 3)):          # lamps on wires over the street. Not many still work
    p, q = V(pol(a, 34.2, 3.9)), V(pol(a, 41.6, 4.6)); L = sag(p, q, .35, 8); tube('~black', L, .012, 3); m = L[4]; cyl('dark', m, m - V((0, 0, .3)), .2, 8, .05); on = i in (1, 3, 4, 6, 8)
    ball('~glowwarm' if on else '~white', m - V((0, 0, .34)), .085, 1); lamp(m - V((0, 0, .5)), (26, 34, 18, 30, 24)[(1, 3, 4, 6, 8).index(i)], (1, .66, .34), .2) if on else None
# the open square in the middle, and a ride for little ones that still has a light on
with at(pol(92, 31, .12)):
    cyl('stone', (0, 2.6, 0), (0, 2.6, .5), 2.0, 20, shade=(1.2, 1.05, .85)); cyl('water', (0, 2.6, .5), (0, 2.6, .52), 1.8, 20); cyl('stone', (0, 2.6, .5), (0, 2.6, 1.5), .3, 10, .2)
    with at((5, 2, 0), .6): box('red', (0, 0, .2), (1.1, 1.5, .4), bev=.08); box('yellow', (0, .1, .8), (.7, 1.3, .7), bev=.15); ball('yellow', (0, .75, 1.35), .3, 2); [ball('black', (s * .12, 1.0, 1.42), .05, 1) for s in (-1, 1)]; [ball('red', (s * .22, .7, 1.65), .1, 1) for s in (-1, 1)]; box('~glowred', (0, -.77, .25), (.6, .02, .12)); lamp((0, -1.1, .5), 5, (1, .15, .08))
spot('anom6', pol(92, 33.6, 2.3)); spot('tri1', pol(84, 34, 1.2))


# ---------- the sign tower ----------
def tower(x, y, a, names):
    with at((x, y, 0), a):
        box('steel', (0, 0, 7), (1.0, .5, 14)); T = 13.6
        for i, (n, c, b) in enumerate(names):
            z = T - .75 - i * 1.55 - (1.0 if i > 4 else 0)
            for s in (-1, 1):
                board(n, c, b, (.45, s * .34, z), 1.75, 1.42, 0 if s < 0 else PI, deep=.015)
            box('bluepaint' if i != 5 and i != 6 else 'yellow', (-.85, 0, z), (.85, .84, 1.54), bev=.03, shade=1.3)
        for i, ch in enumerate('GLASGOW'): [text('white', ch, (-.85, s * .43, 13.2 - i * .69), .64, rz=0 if s < 0 else PI, deep=.012, res=2) for s in (-1, 1)]
        for i, ch in enumerate('FORT'): [text('white', ch, (-.85, s * .43, 8.3 - i * .69), .64, rz=0 if s < 0 else PI, deep=.012, res=2) for s in (-1, 1)]
        box('concrete', (0, 0, .25), (2.6, 1.5, .5), bev=.05); lamp((0, -2.2, .5), 26, (.6, .8, 1), .3); lamp((0, 2.2, .5), 16, (.6, .8, 1), .3)
NM = [('BOOTS', 'bluepaint', W_), ('PRET', W_, 'red'), ('ZARA', K_, W_), ('DEICHMANN', W_, 'green'), ('GAME', 'red', W_), ('JACK & JONES', W_, K_), ('VUE', 'stripe', W_)]
NM2 = [('SCHUH', 'yellow', K_), ('TOPMAN', K_, W_), ('CLARKS', K_, W_), ('VUE', 'stripe', W_), ('SUPERDRUG', W_, K_), ('NEXT', W_, K_), ('POUNDLAND', W_, 'teal')]
tower(*pol(122, 25.5)[:2], face(122), NM); tower(*pol(38, 25.5)[:2], face(38), NM2); spot('perch6', pol(122, 25.5, 14.2))

# ---------- the car park ----------
PAINTS = ('rust', 'teal', 'red', 'white', 'dark', 'vanpaint', 'steel', 'bluepaint')
for r in (11.5, 20.5):
    n = round(PI * r / 2.7)
    for i in range(n + 1):
        a = 190 - i * 200 / n
        if 84 < a < 97: continue
        p, q = V(pol(a, r - 2.3, .006)), V(pol(a, r + 2.3, .006)); d = (q - p).normalized(); s = V((-d.y, d.x, 0)) * .05
        blue = r > 15 and 60 < a < 84
        quad('~bluepaint' if blue else '~white', p - s, q - s, q + s, p + s, .8)
        b = a - 100 / n
        if b < -8 or 82 < b < 99: continue
        if blue and i % 2: x, y, _ = pol(b, r); quad('~bluepaint', *[pol(b + u * 85 / n, r + v, .005) for u, v in ((-1, -2.2), (1, -2.2), (1, 2.2), (-1, 2.2))][::-1])
        if rr() < (.3 if r < 15 else .36): x, y, _ = pol(b, r); car(x, y, face(b) + (PI if rr() < .5 else 0) + rr(-.12, .12), R.choice(PAINTS), R.choice((0, 0, 1, -1)))
for x, y, a, m, t in ((5, -13.5, 1.2, 'red', 0), (-7, -19, .5, 'rust', 0), (9, -24, 2.2, 'white', 0), (-14, -30, 1.7, 'dark', 0)): car(x, y, a, m, R.choice((1, -1)), t)
for a, on in ((165, 0), (120, 0), (62, 150), (15, 0)): x, y, _ = pol(a, 16); lamppost(x, y, 9, on, 2, face(a)); kx = [tube('concrete', [(x + math.cos(q) * .5, y + math.sin(q) * .5, .1) for q in np.linspace(0, 2 * PI, 9)], .12, 5, cap=False)]
lamppost(-13, -17, 9, 90, 2, .4); [hedge(16, a, a - 12, .9) for a in (158, 113, 55, 8)]; [hedge(26.3, a, a - 20, 1.0, .9) for a in (196, 165, 60, 25)]
for k, (x, y) in enumerate(((-3, 6), (12, 3), (-17, 1))):              # places to leave a trolley
    with at((x, y, 0), rr(0, 3)): [tube('steel', [(s * .9, -2, 0), (s * .9, -2, 1.1), (s * .9, 2, 1.1), (s * .9, 2, 0)], .03, 5) for s in (-1, 1)]; box('glass', (0, 0, 2.2), (2.2, 4.2, .05)); [cyl('steel', (sx * 1, sy * 2, 0), (sx * 1, sy * 2, 2.2), .035, 5) for sx in (-1, 1) for sy in (-1, 1)]; [trolley(0, -1.2 + q * .45, 0) for q in range(3)]
spot('perch7', (-3, 6, 2.1))
for k in range(9): x, y, _ = pol(rr(0, 180), rr(6, 26)); cyl('stripe', (x, y, .03), (x, y, .6), .14, 8, .03); box('stripe', (x, y, .02), (.36, .36, .04)); cyl('~white', (x, y, .3), (x, y, .42), .095, 8, .07)

ring('brick', 35.2, 36.1, 200, -14, .126, 3, (.8, .6, .55))

# ---------- the multi-storey, wrapped in planks ----------
with at((-40.5, -33.5, 0)):
    W, D = 14, 12
    for z in (3.0, 6.0):
        box('concrete', (0, -1.7, z), (W, D - 3.4, .25), shade=.7); box('concrete', (5.9, D / 2 - 1.7, z), (2.2, 3.4, .25), shade=.7)
    for x in (-6.7, -2.2, 2.2, 6.7):
        for y in (-5.7, -.2, 5.7): box('concrete', (x, y, 3), (.4, .4, 6), shade=.8)
    n = 11
    for i in range(n): u = (i + .5) / n; box('concrete', (-6.8 + u * 11.6, D / 2 - 1.7, u * 3.02 - .08), (11.6 / n + .1, 3.0, .2), ry=-math.atan2(3.0, 11.6), shade=.75)
    for z0 in (3.1, 6.1):
        for x in np.arange(-6.8, 7, .62): box('copper', (x, -6.1, z0 + .75), (.42, .07, rr(1.4, 2.3)), rz=rr(-.05, .05), ry=rr(-.02, .02) if rr() < .9 else .3, shade=rr(.5, 1.1))
        for y in np.arange(-5.8, 6, .62):
            for sx in (-1, 1): box('copper', (sx * 7.1, y, z0 + .75), (.07, .42, rr(1.4, 2.3)), shade=rr(.5, 1.1)) if rr() < .93 else None
        for x in np.arange(-6.8, 7, .62): box('copper', (x, 6.1, z0 + .75), (.42, .07, rr(1.4, 2.3)), shade=rr(.5, 1.1)) if rr() < .9 else None
    car(-3.5, -3.4, .1, 'teal', 1); car(3.8, -3.6, PI + .1, 'rust', 0)
    with at((0, 0, 3.13)): car(1.2, -3.5, 1.4, 'dark', -1); mannequin(-4.6, -3.6, 1.2, 1, True)
    box('bluepaint', (7.16, 0, 2.3), (.06, 4.6, .8)); text('white', 'P  LEVEL 1', (7.2, 0, 2.3), .6, rz=PI / 2)
    for x, y, z, w in ((0, -1, 2.6, 12), (-3, -2, 5.6, 9)): fixture(x, y, z + .1, w, (.75, .95, .85))
    spot('perch10', (3, -1.5, 2.75)); spot('dark12', (-5.8, -5, 0), PI)

# ---------- the road, the roundabout, the bus that never left ----------
cyl('concrete', (0, -40, 0), (0, -40, .16), 4.4, 28); cyl('ground', (0, -40, .16), (0, -40, .3), 4.1, 28, 3.6); tree(0, -40, 7.5, 40, .7); [leaves((math.cos(k) * 2.4, -40 + math.sin(k) * 2.4, .5), (.9, .8, .5), 30, k, 1, .15) for k in range(7)]
for k in range(22):
    a = 204 + k * 6.6; p, q = pol(a, 47, .007), pol(a + 2.6, 47, .007); d = (V(q) - V(p)).normalized(); s = V((-d.y, d.x, 0)) * .07
    if abs(a - 270) > 12: quad('~white', V(p) - s, V(q) - s, V(q) + s, V(p) + s, .8)
with at((-15, -36.5, .008), .28): text('white', 'BUS', (0, .9, 0), 1.6, rx=0, deep=.002); text('white', 'ONLY', (0, -.9, 0), 1.6, rx=0, deep=.002)
with at((-24, -38, 0), 1.05):       # a double decker, on its side of the road for good
    box('red', (0, 0, 2.25), (2.4, 9.6, 3.8), bev=.12, shade=.8); box('dark', (0, 0, .45), (2.3, 9.2, .4))
    for z in (1.75, 3.25):
        for s in (-1, 1): box('glass', (s * 1.2, -.2, z), (.05, 8.4, .8))
        box('glass', (0, 4.8, z), (2.1, .05, .95)); box('glass', (0, -4.8, z), (1.8, .05, .7))
    for s in (-1, 1): [(cyl('rubber', (s * .9, y, .5), (s * 1.24, y, .5), .5, 14), cyl('steel', (s * 1.2, y, .5), (s * 1.26, y, .5), .25, 8)) for y in (-3, 3)]
    box('black', (0, 4.84, 2.55), (1.8, .05, .4)); text('yellow', 'NOT IN SERVICE', (0, 4.88, 2.55), .22, rz=PI); box('white', (.8, 4.84, .9), (.3, .05, .2)); box('~glowwarm', (-.8, 4.84, .9), (.3, .05, .2)); lamp((-.8, 5.8, .9), 14, (1, .8, .5))
with at((-29.5, -31, 0), 1.0): [cyl('steel', (x, 0, 0), (x, 0, 2.4), .05, 6) for x in (-1.8, 1.8)]; box('glass', (0, .5, 2.45), (4.2, 1.6, .06)); box('glass', (0, 1.1, 1.3), (3.8, .04, 1.7)); box('wood', (0, .8, .5), (3, .35, .06)); mannequin(.6, .55, PI, 0, True)
with at((7, -33.5, 0), -.3): [cyl('steel', (s * .8, 0, 0), (s * .8, 0, 1.6), .04, 6) for s in (-1, 1)]; box('white', (0, 0, 1.4), (2, .05, .7)); text('black', 'EXIT', (0, -.04, 1.4), .5)
for k in range(4): 
    with at((-4.5 + k * 3, -49.6, 0), rr(-.15, .15)): [box('red' if q % 2 else 'white', (-1 + q * .5, 0, .85), (.5, .05, .3)) for q in range(5)]; [box('steel', (s * 1, 0, .5), (.06, .5, 1.0)) for s in (-1, 1)]
text('red', 'ROAD CLOSED', (0, -49.8, 1.7), .7, rz=PI); box('white', (0, -49.72, 1.7), (5.4, .05, .9)); [cyl('steel', (s * 2.4, -49.7, 0), (s * 2.4, -49.7, 2.1), .04, 5) for s in (-1, 1)]
with at((0, -27.5, 0), PI): van()
spot('spawn', (0, -22.4, 0), 0); lamppost(3.6, -26, 7, 70, 1, 0)

# ---------- the cinema ----------
VA = -39
with at(pol(VA, 36), face(VA)):
    W, D, H = 25, 19, 12.5
    quad('paving', (-W / 2, -6, .1), (W / 2, -6, .1), (W / 2, 0, .1), (-W / 2, 0, .1)); quad('cloth', (-W / 2, 0, .12), (W / 2, 0, .12), (W / 2, D, .12), (-W / 2, D, .12), (2.4, .7, .7))
    for s in (-1, 1): box('skin', (s * W / 2, D / 2, H / 2), (.3, D, H), shade=.7)
    box('skin', (-W / 4 - .7, D, H / 2), (W / 2 - 1.4, .3, H), shade=.6); box('skin', (W / 4 + .7, D, H / 2), (W / 2 - 1.4, .3, H), shade=.6); box('skin', (0, D, H / 2 + 1.3), (3, .3, H - 2.6), shade=.6); box('dark', (0, D / 2, H), (W + .4, D + .4, .3))
    box('skin', (3, -.05, 7.9), (W - 6, .3, H - 3.6), shade=1.35); box('dark', (-9.4, -.25, 8.75), (6.4, .7, 8.7), bev=.03)
    for k in range(9): box('~steel', (-12 + k * .65, -.62, 6.9), (.03, .02, 4.2)); box('~steel', (-9.4, -.62, 4.9 + k * .5), (5.4, .02, .03))
    for s in range(2): tube('~steel', [(-6 + i * 1.85, -.22, 9.8 - s * .35 + math.sin(i * .55) * .8) for i in range(11)], .05, 4)
    for i, (n, c) in enumerate((('VUE', 'stripe'),)): text(c, n, (-9.4, -.66, 10.6), 2.6, deep=.12, res=3)
    for i, (n, c, b) in enumerate((('TGI FRIDAYS', W_, 'red'), ('PIZZA HUT', W_, 'red'), ('TONY MACARONI', W_, K_), ('STACK & STILL', K_, W_), ('MONTEREY JACKS', 'yellow', 'dark'))): board(n, c, b, (-4.3 + i * 3.7, -.35, 6.0), 3.4, 1.35, tilt=.13 if i == 1 else 0)
    for i, (n, c, b) in enumerate((("NANDO'S", 'red', K_), ('FIVE GUYS', 'red', W_), ('WAGAMAMA', W_, 'red'), ("FRANKIE & BENNY'S", W_, 'bluepaint'))): board(n, c, b, (-2.4 + i * 3.7, -.35, 7.75), 3.4, 1.25, tilt=-.1 if i == 3 else 0)
    for k in range(17):                                  # glass along the ground, with a wide hole where the doors were
        x = -W / 2 + .75 + k * 1.47
        if abs(x + 9.4) < 1.6: continue
        box('glass', (x, 0, 2.1), (1.4, .05, 4.0)) if rr() < .6 or k > 13 else [box('boards', (x, -.04, .4 + q * .45), (1.5, .04, .38), ry=rr(-.05, .05)) for q in range(9)]
        cyl('dark', (x + .73, 0, 0), (x + .73, 0, 4.1), .05, 5)
    for k in range(9): cyl('white', (-W / 2 + 1.5 + k * 2.7, -.1, 4.3), (-W / 2 + 1.5 + k * 2.7, -3, 4.5), .08, 7); box('glass', (-W / 2 + 2.85 + k * 2.7, -1.6, 4.42), (2.6, 2.7, .05), rx=-.07) if rr() < .75 else None
    # foyer
    quad('panel', (-W / 2, 6, 4.4), (W / 2, 6, 4.4), (W / 2, 0, 4.4), (-W / 2, 0, 4.4), .4); box('wood', (3, 3.6, .65), (8, .9, 1.1), bev=.03, shade=.6); box('red', (1, 3.6, 1.6), (1.1, .8, .8), bev=.03); box('glass', (1, 3.18, 1.6), (.9, .03, .6)); text('yellow', 'POPCORN', (3, 5.8, 3.4), .8, deep=.04)
    for k in range(5): cyl('steel', (-6 + k * 1.3, 3.6, .1), (-6 + k * 1.3, 3.6, 1.05), .03, 6); tube('red', sag((-6 + k * 1.3, 3.6, 1), (-4.7 + k * 1.3, 3.6, 1), .22, 6), .025, 5) if k < 4 else None
    for x0, x1 in ((-W / 2, -10.6), (-8.4, W / 2)): box('dark', ((x0 + x1) / 2, 6, H / 2), (x1 - x0, .25, H))
    box('dark', (-9.5, 6, 7.3), (2.4, .25, 9.6)); text('~glowred'[1:], 'SCREEN 1', (-9.5, 5.84, 2.8), .4)
    # the big room: steps of seats, and a screen that is still on
    for r in range(6):
        y = 9.2 + r * 1.35; box('concrete', (1.5, y + .0, .12 + r * .2), (17, 1.35, .24 + r * .4), shade=.5)
        for k in range(15):
            if rr() < .82 and k != 7:
                with at((-5.6 + k * 1.0, y, .24 + r * .4)): box('red', (0, 0, .4), (.62, .5, .14), bev=.04, shade=.6); box('red', (0, .28, .75), (.62, .14, .8), bev=.05, shade=.6); box('dark', (.4, 0, .45), (.1, .5, .5))
    for r, k in ((1, 4), (2, 9), (2, 10), (4, 2), (5, 12)):         # some of the audience stayed
        mannequin(-5.6 + k, 9.2 + r * 1.35 - .15, PI, 0, True, r * .4 - .1)
    box('~glowcold', (2, 6.2, 5.6), (13, .04, 5.6))
    # what is on: somebody very tall, standing in a car park, looking out
    for z, w, h in ((3.3, .3, .8), (4.3, .36, .9), (5.4, .46, .9), (6.1, .6, .45), (7.15, .3, .44), (6.6, .13, .4)): ball('~black', (3 + .02 * z, 6.24, z), (w, .05, h), 2)
    for q in (-1, 1): ball('~black', (3.1 + q * .68, 6.24, 5.4), (.11, .05, .95), 2); ball('~black', (3.1 + q * .74, 6.24, 3.9), (.09, .05, .95), 2); ball('~glowcold', (3.14 + q * .11, 6.3, 7.2), .045, 1)
    for q in range(5): box('~dark', (-3.6 + q * 1.1, 6.23, 3.1 + q * .05), (.8, .03, .35 - q * .04))
    box('~dark', (2, 6.225, 2.85), (13, .02, .1)); box('black', (2, 6.17, 5.6), (13.6, .05, 6.2)); lamp((2, 7.6, 5.4), 85, (.55, .75, 1), 1.6)
    fixture(-4, 3, 4.1, 14, (1, .3, .2), 'glowred'); lamp((-9.4, -2.5, 9), 60, (1, .45, .15), .4)
    spot('mon4', (-10, 15, .1)); spot('dark10', (-11.2, D - 1.2, 0)); spot('dark11', (W / 2 - 1.2, 4.6, 0)); spot('perch8', (2, 12, 11.6)); spot('anom7', (9.5, 4.8, 1.5)); spot('perch9', (-3, 3, 4.2))

# ---------- the edges: yard walls, woods, a fence nobody finished ----------
for i in range(44):
    a = 203 - i * 5.05
    p, q = V(pol(a, 61.5)), V(pol(a - 5.05, 61.5)); d = q - p; box('concrete', (p + q) / 2 + V((0, 0, 1.4)), (d.length + .1, .25, 2.8), rz=math.atan2(d.y, d.x), shade=.6)
for a in (172, 146, 96, 66, 40, 14):
    with at(pol(a, 57.4), face(a)): [box('green', (k * 1.6, 1.6, .75), (1.4, 1.1, 1.3), bev=.05, shade=rr(.6, 1.1)) for k in range(2)]; [box('boards', (rr(-3, 3), rr(-1, 1), .1 + k * .14), (1.2, 1, .12), rz=rr(0, 1)) for k in range(4)]
for a, w in ((160, 10), (80, 9), (27, 9)): x, y, _ = pol(a, 56.2, 0); box('~glowred', (x, y, 3.4), (.2, .2, .2)); lamp(pol(a, 56.6, 3.2), w, (1, .25, .12))
for k in range(34):
    a = 206 + k * 4.1; r = rr(57, 64)
    x, y, _ = pol(a, r)
    if abs(x) > 5 and not (x > 18 and a > 310): tree(x, y, rr(6, 10), k + 60, .75); leaves((x + 1, y + 1, .5), (1.4, 1.2, .8), 30, k, 1, .22)
finish('fort.glb', sky=(.016, .024, .037), sun=((.4, -.45, .75), .5, (.6, .76, 1)), fine=2.0, cell=46, samples=40, sizes={'asphalt': 2.6, 'ground': 4, 'concrete': 2.2, 'dark': 3, 'white': 3, 'steel': 4}, nav=(-64, -64, 128, 128, lambda x, y: 0 if math.hypot(x, y) < 60 and y > -52 else None))
