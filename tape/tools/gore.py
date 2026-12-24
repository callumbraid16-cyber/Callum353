"""What hunts you, and what it leaves behind. Flesh is sculpted from lumps and cords, melted together, then coloured vertex by
vertex: dead skin, raw muscle, fat, bruises. +y is forwards. `python3 gore.py` writes ../gore.glb"""
from kit import *
import kit
MATS['flesh'] = (None, (1, 1, 1), .3, 0, 1); MATS['tooth'] = (None, (.60, .50, .30), .28, 0, 1); MATS['hair'] = (None, (.012, .010, .009), .35, 0, 1); MATS['eyeball'] = (None, (.70, .62, .50), .12, 0, 1); MATS['pit'] = (None, (.004, .001, .001), 1, 0, 1)
OBJS = []
mix = lambda a, b, k: tuple(x + (y - x) * max(0, min(1, k)) for x, y in zip(a, b))
PALE, GREY, BRUISE, RAW, MEAT, FAT, CLOT = (.60, .54, .46), (.38, .37, .34), (.36, .25, .32), (.56, .07, .05), (.36, .03, .03), (.80, .62, .42), (.14, .012, .012)


def dead(p, w, r):
    """skin that has been dead for a while, torn open in places"""
    c = mix(PALE, GREY, .5 + w * 1.2); c = mix(c, BRUISE, noise.noise(p * 3 + V((3, 1, 7))) * 1.5)
    c = mix(c, BRUISE, (1 - min(1, r * 9)) * .7)                                      # veins
    t = noise.fractal(p * 5 + V((9, 0, 4)), 1, 2, 4); return mix(c, mix(RAW, CLOT, w + .4), (t - .12) * 7)


def raw(p, w, r):
    """muscle: long wet fibres with fat between them"""
    c = mix(RAW, MEAT, .5 + w); c = mix(c, FAT, (1 - min(1, r * 6)) * .55); return mix(c, CLOT, noise.noise(p * 7) * 1.5)


def gut(p, w, r): return mix(mix((.66, .30, .26), (.50, .16, .15), .5 + w), CLOT, (1 - min(1, r * 6)) * .6 + max(0, noise.noise(p * 6)) * .9)


def flesh(name, voxel=.012, skin=dead, keep=.4, lump=1., stretch=7, smooth=4):
    """melt everything in the 'bone' pile into one body, then rough it up and colour it"""
    bm = B.pop('bone'); bm.normal_update(); o = obj('m', bm, None)
    for kind, k in (('REMESH', dict(mode='VOXEL', voxel_size=voxel)), ('SMOOTH', dict(factor=.6, iterations=smooth))):
        q = o.modifiers.new('m', kind); [setattr(q, a, b) for a, b in k.items()]
    dg = lambda: bpy.context.evaluated_depsgraph_get()
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg())); bpy.data.objects.remove(o)
    t = bmesh.new(); t.from_mesh(me); t.normal_update()
    c = t.loops.layers.color.get('Col') or t.loops.layers.color.new('Col'); t.loops.layers.uv.get('UVMap') or t.loops.layers.uv.new('UVMap')
    col = {}
    for v in t.verts:
        w = noise.fractal(v.co * 9, 1, 2, 4); r = abs(noise.noise(V((v.co.x * 28, v.co.y * 28, v.co.z * stretch))))
        q = skin(v.co, w, r); k = .72 + .5 * min(1, r * 4); col[v] = tuple(max(0, min(1, x * k)) for x in q)
    off = {v: v.normal * lump * (.009 * noise.fractal(v.co * 12, 1, 2, 3) + .008 * abs(noise.noise(V((v.co.x * 28, v.co.y * 28, v.co.z * stretch))))) for v in t.verts}
    for v, d in off.items(): v.co += d
    for f in t.faces:
        f.smooth = True
        for l in f.loops: l[c] = (*col[l.vert], 1)
    d = obj('d', t, None); q = d.modifiers.new('d', 'DECIMATE'); q.ratio = keep; bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(d.evaluated_get(dg())); bpy.data.objects.remove(d)
    o = bpy.data.objects.new(name + '-flesh', me); me.materials.clear(); me.materials.append(material('flesh')); COL.objects.link(o); OBJS.append(o); log(name, len(me.polygons))


def thing(name):
    for m, bm in list(B.items()):
        q = m.lstrip('~'); bm.normal_update(); OBJS.append(obj('%s-%s' % (name, q), bm, material(q)))
    B.clear()


S = 'bone'
sin, cos = math.sin, math.cos


def tooth(p, d, l, r=.006, bend=.25):
    p, d = V(p), V(d).normalized(); s = V((rr(-1, 1), rr(-1, 1), rr(-1, 1))) * bend * l
    tube('tooth', [p - d * .012, p + d * l * .5 + s * .3, p + d * l + s], [r, r * .72, r * .06], 5, shade=rr(.6, 1.05))


def guts(a, b, n, r, wob, seed):
    a, b = V(a), V(b); pts = []
    for i in range(n * 4 + 1):
        k = i / (n * 4); q = a.lerp(b, k); pts.append(q + V((sin(k * n * 5.3 + seed) * wob, cos(k * n * 4.1 + seed * 2) * wob, sin(k * n * 7 + seed) * wob * .5)))
    tube(S, pts, [r * (.78 + .3 * abs(sin(i * 1.3 + seed))) for i in range(len(pts))], 8)


# ---------- the Shutter-Stalker's head. Its face is a camera shutter: seven blades of skin that open on rings of teeth ----------
ball(S, (0, -.07, .13), (.115, .135, .165), 3); ball(S, (0, -.05, .24), (.09, .11, .09), 2)
tube(S, [(0, -.06, -.16), (0, -.04, -.06), (0, -.03, .03)], [.055, .06, .08], 10)
for k in range(5): a = k * 1.3; tube(S, [(cos(a) * .05, -.05 + sin(a) * .05, -.17), (cos(a) * .07, -.03 + sin(a) * .06, -.03), (cos(a) * .085, sin(a) * .05, .06)], .014, 6)
RING = [(cos(a) * .125, .075 + .012 * sin(a * 3), .1 + sin(a) * .15) for a in np.linspace(0, 2 * PI, 25)]
tube(S, RING, .03, 8, cap=False)
for k in range(14): a = k / 14 * 2 * PI; tube(S, [(cos(a) * .13, .07, .1 + sin(a) * .155), (cos(a) * .115, -.03, .12 + sin(a) * .16)], .012, 5)      # skin pulled tight
for s in (-1, 1): ball(S, (s * .10, .03, .2), (.04, .05, .035), 2)
flesh('stalk_head', .0095, dead, .42)
cyl('pit', (0, .062, .1), (0, .07, .1), .118, 18, .118)
for row, (rad, y, l, n) in enumerate(((.112, .075, .062, 26), (.083, .068, .05, 19), (.052, .066, .04, 13))):
    for k in range(n): a = (k + row * .5) / n * 2 * PI; c, s = cos(a), sin(a); tooth((c * rad, y, .1 + s * rad * 1.2), (-c * .55, 1, -s * .55), l * rr(.7, 1.25), .0062)
thing('stalk_head')
# one blade. The hinge is at 0,0,0 and it reaches down over the middle of the face. +y is the outside
for i in np.linspace(0, 6, 16):
    z = -i / 6 * .165; w = .068 * (1 - (i / 6) ** 1.7) + .004
    tube(S, [(-w, -.004, z), (-w * .4, .012, z), (w * .4, .012, z), (w, -.004, z)], .0095, 6)
tube(S, [(0, .012, .012), (0, .02, -.08), (.004, .01, -.165)], [.012, .011, .005], 6); tube(S, [(-.062, 0, .01), (0, .012, .02), (.062, 0, .01)], .015, 6)
flesh('stalk_blade', .0062, lambda p, w, r: mix(dead(p, w, r), RAW, .85 if p.y < 0 else .15 + max(0, abs(p.x) - .025) * 12), .5, .55)
for k in range(9):
    for s in (-1, 1): z = -.02 - k * .0165; w = .06 * (1 - (k / 9) ** 1.7) + .006; tooth((s * w, -.006, z), (-s * .15, -1, -.35), rr(.018, .034), .0038)
thing('stalk_blade')
# its chest, burst open from inside. Goes on the chest bone (0 = the bone, 1.74 up)
for k in range(5):
    z = .16 - k * .085; r = .2 - abs(k - 1.5) * .012
    for s in (-1, 1): tube(S, [(s * .05, -.02, z), (s * r * .85, .02, z + .01), (s * (r + .05), .13, z - .01), (s * (r + .02 - k * .008), .27 + .02 * (k % 2), z - .03), (s * (r - .05), .34 + .02 * (k % 2), z - .06)], [.022, .02, .017, .012, .002], 7)
tube(S, [(-.09, .08, .2), (0, .1, .24), (.09, .08, .2)], .024, 7)
flesh('stalk_ribs', .0085, lambda p, w, r: mix((.72, .62, .44), raw(p, w, r), 1.25 - (p.y + .1) * 4 + w), .4, .6)
ball(S, (0, .035, .02), (.13, .055, .2), 3, .25, 3); [guts((s * .05, .08, -.05 + s * .08), (s * -.04, .09, -.2), 1, .02, .02, s) for s in (-1, 1)]; ball(S, (.03, .1, .06), (.045, .04, .055), 2)
flesh('stalk_wound', .011, raw, .4, 1.4)
# what hangs out of it (goes on the gut bone and swings)
guts((-.05, .03, .04), (-.08, .09, -.62), 3, .023, .035, 1); guts((.05, .04, .04), (.04, .1, -.86), 4, .019, .03, 4); guts((0, .05, .05), (.1, .05, -.42), 2, .026, .04, 7); tube(S, [(-.04, .06, -.2), (.0, .13, -.5), (.05, .09, -.3)], .02, 7); ball(S, (0, .03, .03), (.1, .06, .07), 2)
flesh('stalk_guts', .0098, gut, .36, .8, 20)
# knives for fingers (hand bone, pointing down)
for k in range(4): x = (k - 1.5) * .03; tube(S, [(x, 0, -.06), (x * 1.8, .03, -.2), (x * 2.3, .035, -.36), (x * 2.5, -.01, -.52), (x * 2.5, -.07, -.63)], [.015, .013, .012, .008, .001], 7)
tube(S, [(.05, .01, -.04), (.1, .05, -.14), (.115, .06, -.27), (.1, .02, -.38)], [.015, .013, .009, .001], 7); ball(S, (0, 0, -.05), (.055, .03, .06), 2)
flesh('stalk_claw', .0075, lambda p, w, r: mix(dead(p, w, r), mix((.55, .47, .33), CLOT, (-p.z - .42) * 6 + w), (-p.z - .2) * 6), .45, .45)

# ---------- under the Mimic's face. Sits where an ape's head goes; five petals of face close over it ----------
ball(S, (0, -.05, .0), (.1, .09, .12), 3); tube(S, [(0, -.0, -.3), (0, -.02, -.18), (0, -.03, -.06)], [.075, .065, .08], 10); tube(S, [(cos(a) * .095, .025, sin(a) * .11) for a in np.linspace(0, 2 * PI, 21)], .024, 8, cap=False)
for k in range(8): a = k * .8; tube(S, [(cos(a) * .06, -.02 + sin(a) * .05, -.3), (cos(a) * .08, .0, -.12), (cos(a) * .1, .0, sin(a) * .08)], .012, 6)
flesh('mimic_maw', .0095, raw, .42, 1.2)
cyl('pit', (0, .036, 0), (0, .042, 0), .088, 16, .088)
for rad, l, n in ((.084, .055, 22), (.055, .04, 14)):
    for k in range(n): a = k / n * 2 * PI; tooth((cos(a) * rad, .045, sin(a) * rad * 1.15), (-cos(a) * .5, 1, -sin(a) * .5), l * rr(.7, 1.3), .0055)
thing('mimic_maw')
tube(S, [(0, 0, 0), (.01, .1, .015), (-.01, .2, -.01), (.02, .3, -.06), (0, .37, -.14), (-.02, .4, -.23)], [.03, .027, .022, .017, .011, .003], 8); [tube(S, [(s * .012, .3, -.07), (s * .04, .35, -.16)], [.011, .002], 6) for s in (-1, 1)]
flesh('mimic_tongue', .0065, gut, .4, .5, 20)
for i in np.linspace(0, 7, 21):                                                       # a petal: hinge at 0, reaching forwards
    y = i / 7 * .25; w = .07 * sin(min(1, .35 + i / 7 * .75) * PI) + .006; z = -.05 * (i / 7) ** 2
    tube(S, [(-w, y, z - .01), (-w * .4, y, z + .006), (w * .4, y, z + .006), (w, y, z - .01)], .011, 6)
tube(S, [(-.05, 0, 0), (.05, 0, 0)], .018, 6)
flesh('mimic_petal', .0072, lambda p, w, r: mix((.20, .15, .13), raw(p, w, r), .1 + w if p.z > -.045 * (p.y * 4) ** 2 + .004 else 1), .5, .7)
for k in range(15):
    for s in (-1, 1): q = (k + rr(0, .8)) / 15; y = .02 + q * .22; w = .07 * sin(min(1, .35 + q * .75) * PI) + .002; tooth((s * w, y, -.05 * q * q - .012), (-s * .5, .5, -1), rr(.01, .036), .0036)
thing('mimic_petal')
for k in range(7):                                                                    # its spine, coming out through its back
    z = .02 - k * .09; y = -.17 - .035 * sin(k * .55); ball(S, (0, y, z), (.05, .04, .035), 2, .3, k)
    for s in ((-1, 1) if k % 2 else (0,)): tube(S, [(s * .03, y, z), (s * .1, y - .09, z + .05), (s * .13, y - .2 - .03 * (k % 3), z + .12)], [.02, .013, .001], 6)
flesh('mimic_spines', .009, lambda p, w, r: mix(raw(p, w, r), (.72, .62, .45), (-p.y - .23) * 9 + w), .4, .7)

# ---------- the Canopy Lurker. Hips at the top, for it hangs; pulled out long, flayed down the front, with too much mouth ----------
ball(S, (0, 0, .1), (.13, .1, .12), 2); tube(S, [(0, -.02, .1), (0, .0, -.12), (0, -.02, -.3), (0, -.03, -.55)], [.09, .058, .11, .14], 10)
for k in range(7):
    z = -.27 - k * .052; r = .18 - abs(k - 3) * .012
    for s in (-1, 1): tube(S, [(0, -.12, z + .03), (s * r * .8, -.08, z), (s * r, .04, z - .03), (s * r * .62, .15, z - .05), (s * r * .3, .17, z - .045)], [.017, .016, .015, .013, .008], 6)
for k in range(12): ball(S, (0, -.135 + .015 * sin(k), .14 - k * .072), (.022, .034, .026), 1); tube(S, [(0, -.13, .14 - k * .072), (0, -.19, .125 - k * .072)], [.014, .003], 5)
for s in (-1, 1): ball(S, (s * .19, 0, -.6), (.085, .075, .08), 2); ball(S, (s * .12, 0, .1), (.075, .07, .075), 2); tube(S, [(0, .08, -.62), (s * .19, .02, -.6)], .03, 6)
tube(S, [(0, -.03, -.62), (0, .02, -.74), (0, .06, -.86)], [.07, .045, .05], 9); [tube(S, [(s * .03, .02, -.62), (s * .045, .07, -.74), (s * .05, .08, -.88)], .012, 6) for s in (-1, 1)]
ball(S, (0, .085, -.95), (.088, .13, .125), 3); ball(S, (0, .1, -.875), (.066, .1, .06), 2)
for s in (-1, 1): tube(S, [(s * .02, .235, -.93), (s * .055, .235, -.915), (s * .092, .19, -.94)], .015, 6); tube(S, [(s * .095, .17, -.99), (s * .075, .235, -1.01), (s * .03, .262, -1.02)], .015, 6); tube(S, [(s * .085, .12, -1.0), (s * .09, .13, -1.06)], [.02, .012], 6)
tube(S, [(-.066, .2, -1.045), (-.03, .262, -1.045), (.03, .262, -1.045), (.066, .2, -1.045)], .016, 6)
def lurk(p, w, r):
    c = mix(dead(p, w, r), raw(p, w, r), (1.4 if p.y > .03 else -.3) * (1 if p.z > -.6 else 0) + w)
    if p.z < -.8 and p.y > .08:                                                       # sockets that weep, and a mouth that has been busy
        run = max(0, 1 - abs(abs(p.x + .006 * sin(p.z * 90)) - .047) * 38) * (p.z < -.95); eye = 1.7 - V((abs(p.x) - .047, (p.z + .962) * .9)).length * 26
        c = mix(c, CLOT, max(eye, run * 1.1)); c = mix(c, mix(RAW, CLOT, .5 + w), (-p.z - 1.0) * 26 + w)
    return c


flesh('lurk_body', .0105, lurk, .42)
for s in (-1, 1): ball('pit', (s * .045, .212, -.960), (.027, .0165, .031), 3); ball('~glowred', (s * .043, .2295, -.962), .0024, 1)
for k in range(17): a = (k - 8) * .19; tooth((sin(a) * .068, .185 + cos(a) * .073, -1.052), (sin(a) * .15, .12, -1), rr(.045, .10), .0066)
for k in range(11): a = (k - 5) * .25; tooth((sin(a) * .05, .165 + cos(a) * .055, -1.04), (0, -.15, -1), rr(.025, .05), .005)
for k in range(46): a = rr(2.0, 5.9) - PI / 2; x = cos(a) * .095; y = .08 + sin(a) * .11; l = rr(.35, .8); tube('hair', [(x, y, -.95), (x * 1.35, y - .03, -1.08), (x * 1.4 + rr(-.06, .06), y - .05 + rr(-.06, .06), -1.0 - l * .6), (x * 1.2 + rr(-.09, .09), y + rr(-.08, .08), -1.0 - l)], [.008, .007, .005, .0008], 4)
thing('lurk_body')
tube(S, [(-.085, .11, -1.05), (-.075, .18, -1.2), (-.03, .235, -1.275), (.03, .235, -1.275), (.075, .18, -1.2), (.085, .11, -1.05)], [.018, .02, .024, .024, .02, .018], 8); ball(S, (0, .19, -1.27), (.05, .05, .03), 2)
flesh('lurk_jaw', .0085, lambda p, w, r: mix(dead(p, w, r), mix(RAW, CLOT, .5 + w), .75 + w), .45, .9)
for k in range(15): a = (k - 7) * .2; tooth((sin(a) * .066, .165 + cos(a) * .072, -1.25 + abs(sin(a)) * .06), (sin(a) * .1, .1, 1), rr(.045, .10), .0062)
tube(S, [(0, .1, -1.13), (.01, .2, -1.2), (-.02, .3, -1.23), (.02, .34, -1.36), (0, .33, -1.5)], [.028, .026, .02, .013, .002], 8)
o_ = None; thing('lurk_jaw'); 
tube(S, [(0, .1, -1.13), (.01, .2, -1.2), (-.02, .3, -1.23), (.02, .34, -1.36), (0, .33, -1.5)], [.028, .026, .02, .013, .002], 8); flesh('lurk_jaw', .0075, gut, .4, .5, 20)
tube(S, [(0, 0, .02), (0, .015, -.2), (0, -.01, -.45), (0, 0, -.78)], [.058, .05, .03, .042], 9); tube(S, [(.02, .02, -.05), (.035, .045, -.25), (.01, .01, -.5)], [.02, .028, .01], 6); [tube(S, [(sin(a) * .04, cos(a) * .04, 0), (sin(a + .4) * .035, cos(a + .4) * .035, -.4), (sin(a + 1) * .03, cos(a + 1) * .03, -.76)], .008, 5) for a in (0, 1.6, 3.1, 4.7)]
flesh('lurk_arm', .0105, lambda p, w, r: mix(dead(p, w, r), raw(p, w, r), (p.z + .4) * 5 + w * 2), .4)
tube(S, [(0, 0, .02), (0, -.01, -.25), (0, 0, -.8)], [.042, .034, .022], 9); ball(S, (0, 0, -.84), (.045, .025, .06), 2); tube(S, [(0, -.03, .04), (0, -.09, .14)], [.022, .002], 6)
for k in range(4): x = (k - 1.5) * .028; tube(S, [(x, 0, -.86), (x * 2.1, .04, -1.0), (x * 2.7, .035, -1.14), (x * 2.9, -.02, -1.3)], [.013, .011, .009, .001], 6)
tube(S, [(.04, 0, -.84), (.1, .03, -.92), (.11, .05, -1.05)], [.014, .011, .001], 6); flesh('lurk_fore', .0088, lambda p, w, r: mix(dead(p, w, r), CLOT, (-p.z - .92) * 3.5 + w), .42, .8)
guts((0, .08, -.05), (.05, .22, -.75), 4, .021, .035, 2); guts((.04, .08, -.02), (-.09, .2, -.5), 3, .024, .035, 5); guts((-.04, .08, -.02), (-.02, .24, -1.0), 4, .017, .03, 8); ball(S, (0, .07, -.04), (.08, .06, .06), 2)
flesh('lurk_guts', .0098, gut, .36, .8, 20)

# ---------- the Cold One. 0 is its head. Drowned, unhinged, and there is nothing below the ribs but what trails ----------
ball(S, (0, 0, .03), (.105, .125, .14), 3); tube(S, [(0, -.03, -.05), (0, -.05, -.25)], [.045, .038], 8); tube(S, [(0, -.06, -.3), (0, -.08, -.5), (0, -.05, -.8), (0, .02, -1.1), (.03, -.05, -1.5)], [.09, .1, .035, .025, .006], 9)
for s in (-1, 1): tube(S, [(0, -.05, -.27), (s * .2, -.06, -.3)], [.03, .045], 7); tube(S, [(s * .03, .11, .075), (s * .06, .105, .08), (s * .09, .07, .05)], .013, 6); tube(S, [(s * .085, .08, -.0), (s * .05, .115, -.02), (s * .02, .12, -.03)], .015, 6)
for k in range(6):
    for s in (-1, 1): z = -.35 - k * .06; tube(S, [(0, -.14, z + .02), (s * .15, -.09, z), (s * .155, .03, z - .03), (s * .08, .075, z - .05)], .013, 6)
for k in range(9): a = rr(0, 6.28); x, y = cos(a) * .1, -.05 + sin(a) * .07; tube(S, [(x, y, -.62), (x * 1.3, y - .05, -.95), (x * .9 + rr(-.1, .1), y + rr(-.1, .1), -1.2 - rr(0, .4))], [.018, .012, .002], 5)
flesh('cold_body', .0125, lambda p, w, r: mix((.66, .72, .72), (.22, .26, .28), .4 + w), .38)
for s in (-1, 1): ball('pit', (s * .045, .098, .035), (.03, .022, .034), 2); ball('~glowcold', (s * .045, .117, .035), .0045, 1)
for k in range(13): a = (k - 6) * .22; tooth((sin(a) * .06, .055 + cos(a) * .06, -.045), (0, .05, -1), rr(.018, .032), .0055)
for k in range(56): a = rr(0, 6.28); x, y = cos(a) * .1, -.02 + sin(a) * .1; l = rr(.3, .75); tube('hair', [(x, y, .1), (x * 1.8, y * 1.7, .17), (x * 2.3 + rr(-.1, .1), y * 2.2 + rr(-.1, .1), .1 + l * .5), (x * 2.2 + rr(-.2, .2), y * 2 + rr(-.2, .2), .1 + l)], [.007, .006, .004, .0008], 4)
thing('cold_body')
tube(S, [(-.075, .02, 0), (-.06, .08, -.13), (0, .11, -.18), (.06, .08, -.13), (.075, .02, 0)], [.014, .017, .021, .017, .014], 8); flesh('cold_jaw', .008, lambda p, w, r: mix((.66, .72, .72), (.22, .26, .28), .4 + w), .45, .6)
for k in range(11): a = (k - 5) * .24; tooth((sin(a) * .055, .045 + cos(a) * .06, -.155 + abs(sin(a)) * .05), (0, 0, 1), rr(.018, .03), .0052)
thing('cold_jaw')
tube(S, [(0, 0, 0), (0, .02, -.35), (0, .12, -.72)], [.036, .024, .02], 8)
for k in range(4): x = (k - 1.5) * .022; tube(S, [(x, .12, -.72), (x * 2, .16, -.86), (x * 2.4, .17, -1.0), (x * 2.4, .13, -1.12)], [.011, .009, .007, .001], 6)
flesh('cold_arm', .008, lambda p, w, r: mix((.66, .72, .72), (.16, .19, .2), .3 + w - p.z * .4), .42, .7)

# ---------- leftovers ----------
ball(S, (0, 0, 0), (.07, .07, .028), 2, .4, 2); [tube(S, [(cos(a) * .045, sin(a) * .045, 0), (cos(a) * .06, sin(a) * .06, .035 + .03 * (k % 2)), (cos(a) * .05, sin(a) * .05, .06 + .035 * (k % 3))], [.014, .011, .002], 5) for k, a in enumerate(np.linspace(0, 5.5, 9))]
flesh('stump', .0075, raw, .45, 1.1); tube('tooth', [(0, 0, 0), (.004, 0, .05), (0, .004, .075)], [.022, .019, .023], 7); [tooth((cos(a) * .016, sin(a) * .016, .07), (cos(a) * .2, sin(a) * .2, 1), .024, .006) for a in range(6)]; thing('stump')
# an ape's chest, opened (sits on the front of a torso)
ball(S, (0, .1, -.32), (.15, .05, .24), 3, .2, 4); tube(S, [(cos(a) * .15, .125, -.32 + sin(a) * .24) for a in np.linspace(0, 2 * PI, 19)], .022, 7, rough=.8, cap=False); ball(S, (.04, .15, -.2), (.045, .04, .055), 2); guts((0, .13, -.4), (.05, .16, -.5), 2, .026, .05, 3); guts((-.03, .14, -.42), (.12, .3, -.78), 3, .024, .04, 6)
flesh('wound', .0098, raw, .38, 1.2)
for k in range(5):
    for s in (-1, 1): z = -.15 - k * .07; tube('tooth', [(s * .06, .1, z), (s * .13, .14, z), (s * (.17 + .01 * (k % 2)), .23, z - .01), (s * .13, .3 + .02 * (k % 2), z - .02)], [.011, .011, .009, .002], 6, shade=.9)
thing('wound')
for k in range(6): a = k * 1.05; guts((cos(a) * .05, sin(a) * .05, .04), (cos(a) * rr(.2, .42), sin(a) * rr(.2, .42), .02), 2, .026, .045, k)
ball(S, (0, 0, .03), (.15, .13, .05), 2, .5, 5); ball(S, (.12, -.1, .05), (.07, .05, .045), 2, .3, 2); flesh('guts', .0115, gut, .34, .9, 20)
BONE = (.66, .55, .38)
bone = lambda p, w, r: mix(mix(BONE, (.42, .27, .16), .3 + w), mix(RAW, CLOT, .5 + w), noise.noise(p * 13 + V((2, 5, 1))) * 2.2 + .12)
# a heart that has stopped, a liver, a lung
ball(S, (0, 0, 0), (.044, .038, .058), 3, .15, 3); ball(S, (-.018, .006, .034), (.034, .03, .03), 2); ball(S, (.022, .004, .036), (.026, .026, .024), 2); tube(S, [(.0, 0, .03), (.004, .002, .078), (.03, .0, .092), (.05, -.004, .076)], [.017, .015, .014, .013], 9); tube(S, [(-.02, .01, .04), (-.026, .014, .085)], .011, 8); tube(S, [(.012, .018, .045), (-.008, .024, .082)], .012, 8)
for k in range(5): a = k * 1.25; tube(S, [(cos(a) * .03, sin(a) * .026, .032), (cos(a + .3) * .043, sin(a + .3) * .037, 0), (cos(a + .1) * .026, sin(a + .1) * .023, -.04)], [.004, .0032, .002], 5)
flesh('heart', .0052, lambda p, w, r: mix(mix((.40, .035, .035), (.62, .42, .24), (w + noise.noise(p * 30) * .8 - .1) * 2.2 * (p.z > -.01)), CLOT, w * 1.2), .6, .35)
ball(S, (-.04, 0, 0), (.085, .06, .03), 3, .12, 6); ball(S, (.055, .01, -.004), (.065, .045, .021), 3, .12, 2); tube(S, [(0, .02, .02), (.01, .07, .03), (.03, .11, .012)], [.009, .008, .005], 7); flesh('liver', .0062, lambda p, w, r: mix((.20, .032, .024), (.11, .012, .012), .5 + w), .5, .25)
ball(S, (0, 0, 0), (.052, .034, .095), 3, .18, 4); ball(S, (.02, .004, -.05), (.05, .03, .055), 3, .15, 7); tube(S, [(-.03, 0, .03), (-.06, 0, .075), (-.05, .01, .13)], [.013, .012, .012], 8); flesh('lung', .0062, lambda p, w, r: mix((.55, .25, .23), (.26, .10, .12), .5 + w * 1.8 + (1 - min(1, r * 6)) * .4), .5, .5)
# an ape's skull with some of the ape still on it. 0 is where the head sat
ball(S, (0, -.03, .035), (.098, .118, .092), 3); [tube(S, [(s * .035, .085, .05), (s * .075, .07, .05), (s * .1, .02, .02), (s * .098, -.02, -.02)], [.02, .02, .013, .012], 8) for s in (-1, 1)]; tube(S, [(0, .06, .11), (0, -.03, .135), (0, -.12, .09)], [.006, .014, .006], 6)
tube(S, [(0, .07, .035), (0, .105, -.02), (0, .115, -.05)], [.02, .024, .04], 9); ball(S, (0, .085, -.052), (.056, .06, .034), 3); [ball(S, (s * .062, .045, -.02), (.02, .03, .022), 2) for s in (-1, 1)]
flesh('skull', .0062, lambda p, w, r: mix(bone(p, w, r), raw(p, w, r), (noise.noise(p * 8 + V((0, 0, 6))) + (p.x > .02) * .55 - .18) * 5), .5, .55)
for s in (-1, 1): ball('pit', (s * .038, .078, .012), (.0235, .02, .021), 3)
ball('pit', (0, .118, -.012), (.012, .012, .012), 2); ball('eyeball', (.038, .088, .012), .0195, 3); ball('pit', (.039, .106, .011), .0065, 2); tube('tooth', [(.038, .08, .012), (.038, .07, .01)], .004, 4)
for k in range(9): a = (k - 4) * .3; tooth((sin(a) * .043, .098 + cos(a) * .043, -.076), (0, .12, -1), .042 if abs(k - 4) == 2 else .016, .0075 if abs(k - 4) == 2 else .0068, .05)
thing('skull')
tube(S, [(-.082, -.02, -.03), (-.066, .02, -.115), (-.04, .1, -.135), (0, .128, -.135), (.04, .1, -.135), (.066, .02, -.115), (.082, -.02, -.03)], [.013, .02, .019, .021, .019, .02, .013], 8); flesh('skull', .0062, lambda p, w, r: mix(bone(p, w, r), raw(p, w, r), (noise.noise(p * 9) + .1) * 5), .5, .6)
for k in range(9): a = (k - 4) * .3; tooth((sin(a) * .043, .088 + cos(a) * .043, -.117), (0, .1, 1), .036 if abs(k - 4) == 3 else .015, .0068, .05)
thing('skull')
# a backbone pulled out with what was attached (0 is the top, it trails along -z), and an arm stripped to the bone
P_ = [V((.035 * sin(k * .5), .012 * cos(k * .8), -k * .042)) for k in range(13)]
for k, p in enumerate(P_): ball(S, p, (.021, .02, .0165), 2); tube(S, [p, p + V((0, -.046, -.014))], [.009, .003], 5); [tube(S, [p, p + V((s * .036, -.012, .004))], [.008, .004], 5) for s in (-1, 1)]
for s in (-1, 1): [tube(S, [P_[k], P_[k] + V((s * .07, .02, -.01)), P_[k] + V((s * (.12 + .01 * k), .09, -.03))], [.008, .007, .003], 6) for k in (1, 2, 4)]
flesh('spine', .0058, bone, .5, .6); [tube(S, [P_[i] + V((x, .012, 0)), P_[min(12, i + 4)] + V((-x, .022, 0)), P_[min(12, i + 7)] + V((x * 2, .03, 0))], [.011, .008, .002], 6) for i, x in ((0, .012), (2, -.014), (5, .01), (7, -.012))]; flesh('spine', .0062, raw, .5, .9)
[tube(S, [(s * .016, 0, 0), (s * .02, .012 * s, -.15), (s * .013, 0, -.31)], [.014, .009, .013], 8) for s in (-1, 1)]; ball(S, (0, 0, .004), (.03, .022, .022), 2)
for k in range(5): x = (k - 2) * .013; tube(S, [(x * .8, 0, -.325), (x * 1.5, .012, -.40), (x * 2.1, .02, -.455 + abs(k - 2) * .012), (x * 2.2, -.012, -.50 + abs(k - 2) * .016)], [.009, .0065, .0075, .003], 6)
flesh('bones', .0052, bone, .5, .5); [tube(S, [(x, y, .02), (x * 1.6, y * 1.7, -.10), (x * .6, y, -l)], [.012, .017, .002], 7) for x, y, l in ((.02, .012, .27), (-.022, .01, .2), (.004, -.02, .31))]; flesh('bones', .0068, raw, .5, 1.2)
# somebody skinned and strung up by the feet. 0 is the knot
tube('rope', [(0, 0, .5), (0, 0, 0)], .012, 5); tube('rope', [(-.09, 0, -.12), (0, 0, 0), (.09, 0, -.12)], .012, 5)
for s in (-1, 1): tube(S, [(s * .09, 0, -.1), (s * .085, .02, -.4), (s * .1, 0, -.72)], [.028, .052, .075], 8); tube(S, [(s * .19, 0, -1.28), (s * .27, .03, -1.6), (s * .24, .1, -1.98)], [.06, .045, .03], 8); [tube(S, [(s * .24 + (k - 1.5) * .02, .1, -1.98), (s * .24 + (k - 1.5) * .035, .13, -2.12)], [.012, .006], 5) for k in range(4)]
tube(S, [(0, 0, -.7), (0, .01, -.95), (0, 0, -1.2), (0, 0, -1.36)], [.13, .13, .17, .1], 11); tube(S, [(0, 0, -1.36), (0, .03, -1.46)], .055, 8); ball(S, (0, .06, -1.56), (.085, .1, .12), 3); tube(S, [(-.05, .13, -1.5), (0, .17, -1.47), (.05, .13, -1.5)], .014, 6)
for k in range(5): [tube(S, [(0, -.12, -.98 - k * .065), (s * .16, -.02, -1.0 - k * .065), (s * .09, .13, -1.02 - k * .065)], .013, 6) for s in (-1, 1)]
guts((0, .12, -.9), (.05, .22, -1.7), 4, .024, .035, 3); guts((.03, .12, -.9), (-.12, .2, -1.45), 3, .024, .035, 8)
flesh('carcass', .0145, raw, .36, 1.2)
for s in (-1, 1): ball('eyeball', (s * .038, .145, -1.555), .019, 2); ball('pit', (s * .038, .162, -1.555), .006, 1)
for k in range(9): a = (k - 4) * .25; tooth((sin(a) * .045, .1 + cos(a) * .055, -1.49), (0, .2, -1), .018, .006)
thing('carcass')
kit.log('things', len(OBJS), 'tris', sum(sum(len(f.vertices) - 2 for f in o.data.polygons) for o in OBJS)); kit.save('gore.glb', OBJS)
