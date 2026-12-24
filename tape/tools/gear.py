"""Everything you carry, wear, film or run from, apart from the maps. +y is forwards, and you hold things at 0,0,0."""
from kit import *
import kit
OBJS = []


def thing(name):
    """put what has been made since the last call into the file as one thing"""
    for m, bm in list(B.items()):
        q = m.lstrip('~')
        bm.normal_update(); unwrap(bm, MATS[q][4] * .35)
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .7]
        bmesh.ops.split_edges(bm, edges=sharp); bm.normal_update()
        OBJS.append(obj('%s-%s' % (name, q), bm, material(q)))
    B.clear()


ring = lambda r, y=0, z=0, x=0, n=17: [(x + math.cos(a) * r, y, z + math.sin(a) * r) for a in np.linspace(0, 2 * PI, n)]

# ---------- the camcorder: a big shoulder VHS. The game puts its picture on the flip-out screen ----------
box('dark', (0, .03, .06), (.13, .34, .17), bev=.018); box('black', (0, .03, .02), (.136, .3, .05), bev=.01); box('stripe', (.0665, .03, .075), (.003, .3, .014)); box('steel', (.067, -.02, .11), (.004, .17, .08), bev=.002); text('white', 'VHS', (.0705, .1, .035), .03, rz=PI / 2, deep=.0005)
cyl('black', (0, .2, .07), (0, .33, .07), .058, 18, .064); tube('steel', ring(.066, .33, .07), .006, 6, cap=False); tube('dark', ring(.06, .26, .07), .008, 6, cap=False); ball('glass', (0, .318, .07), (.052, .018, .052), 2)
box('dark', (0, .38, .07), (.13, .012, .1), bev=.004) if False else None
box('dark', (0, .02, .205), (.03, .2, .025), bev=.01); [box('dark', (0, y, .175), (.026, .026, .05)) for y in (-.06, .1)]
cyl('black', (.03, .1, .235), (.03, .26, .235), .014, 9); ball('dark', (.03, .27, .235), (.02, .03, .02), 1)
box('black', (0, .2, .185), (.075, .05, .045), bev=.008); box('~glowcold', (0, .227, .185), (.06, .004, .032))          # its lamp
cyl('black', (-.03, -.13, .13), (-.03, -.2, .135), .022, 10, .03); box('red', (.03, -.144, .1), (.022, .008, .022), bev=.003); box('steel', (-.02, -.145, .06), (.05, .006, .03))
box('black', (.03, -.17, .02), (.08, .07, .1), bev=.01)
box('dark', (-.155, .0, .085), (.17, .014, .13), bev=.006); box('black', (-.155, -.008, .085), (.15, .004, .114)); cyl('steel', (-.069, 0, .03), (-.069, 0, .14), .007, 7)
box('rubber', (0, -.02, -.035), (.05, .1, .03), bev=.01)
thing('cam')
box('black', (0, .355, .07), (.13, .05, .13), bev=.02); ball('green', (0, .385, .07), (.045, .012, .045), 2); [cyl('~glowred', (a, .37, b), (a, .383, b), .006, 6) for a, b in ((.05, .12), (-.05, .12), (.05, .02), (-.05, .02))]
thing('lens')
# ---------- boom mic ----------
cyl('steel', (0, -.35, 0), (0, 1.05, 0), .012, 8); cyl('dark', (0, 1.0, 0), (0, 1.95, 0), .009, 7); box('rubber', (0, 0, 0), (.034, .2, .034), bev=.01); box('rubber', (0, -.28, 0), (.034, .14, .034), bev=.01); cyl('black', (0, 1.93, 0), (0, 1.98, .02), .02, 8)
for k in range(130):
    a, u = rr(0, 6.28), rr(0, 1); r = .055 * math.sin(PI * (.12 + u * .8)) ** .5; c = V((math.cos(a) * r, 1.93 + u * .32, .03 + math.sin(a) * r)); e = c + V((math.cos(a) * .035 + rr(-.012, .012), rr(-.035, .01), math.sin(a) * .035 - .01)); cyl('dark', c, e, .012, 4, .001, shade=rr(2, 5), cap=False)
ball('dark', (0, 2.09, .03), (.055, .17, .055), 2, shade=2.5)
thing('boom')
# ---------- flare, flashgun, motion sensor, tripod, picks ----------
cyl('red', (0, -.1, 0), (0, .1, 0), .017, 12); cyl('white', (0, -.03, 0), (0, .04, 0), .0175, 12); cyl('dark', (0, .1, 0), (0, .125, 0), .014, 10); cyl('black', (0, -.115, 0), (0, -.1, 0), .019, 12)
thing('flare')
box('black', (0, 0, -.03), (.045, .05, .12), bev=.008); box('dark', (0, .02, .07), (.1, .07, .08), bev=.012); cyl('steel', (0, .05, .075), (0, .1, .075), .05, 18, .095, cap=False); ball('~glowcold', (0, .065, .075), .022, 1); box('~glowgreen', (0, -.016, .1), (.03, .003, .008)); box('stripe', (0, .02, .112), (.06, .04, .004))
thing('flash')
cyl('yellow', (0, 0, -.02), (0, 0, .03), .075, 16, .062); ball('dark', (0, 0, .03), (.052, .052, .04), 2); [cyl('steel', (math.cos(a) * .06, math.sin(a) * .06, -.02), (math.cos(a) * .1, math.sin(a) * .1, -.035), .007, 5) for a in (.5, 2.6, 4.7)]; cyl('black', (.03, -.03, .05), (.045, -.045, .17), .004, 5)
thing('sensor')

# ---------- the walkie-talkie. Held upright; its face looks back at you (-y) ----------
box('dark', (0, 0, 0), (.066, .036, .135), bev=.009); box('yellow', (0, 0, -.045), (.069, .039, .03), bev=.008); box('black', (0, -.0185, .036), (.05, .003, .026), bev=.001); box('~glowgreen', (0, -.0202, .036), (.043, .001, .019))
for k in range(5): box('black', (0, -.019, .008 - k * .008), (.044, .003, .0035))
cyl('black', (.02, 0, .066), (.02, 0, .215), .0065, 9, .005); ball('black', (.02, 0, .215), .007, 1); cyl('steel', (-.018, 0, .066), (-.018, 0, .083), .009, 12); cyl('black', (-.018, 0, .083), (-.018, 0, .087), .0065, 12)
box('red', (-.0345, -.002, .012), (.006, .018, .036), bev=.002); box('steel', (0, .022, .015), (.026, .005, .07), bev=.002)
thing('radio')
box('black', (0, 0, 0), (.09, .09, .03), bev=.008); cyl('steel', (0, 0, -.25), (0, 0, 0), .015, 8); cyl('dark', (0, 0, -.3), (0, 0, -.2), .032, 10)
for a in (.5, 2.6, 4.7): cyl('dark', (0, 0, -.24), (math.cos(a) * .24, math.sin(a) * .24, -.62), .013, 7); cyl('steel', (math.cos(a) * .24, math.sin(a) * .24, -.62), (math.cos(a) * .4, math.sin(a) * .4, -.98), .009, 6); ball('rubber', (math.cos(a) * .4, math.sin(a) * .4, -.98), .018, 1)
thing('tripod')
cyl('stripe', (0, 0, -.16), (0, 0, .12), .014, 8); box('steel', (0, .02, .13), (.02, .07, .04), bev=.005); tube('steel', [(0, .05, .135), (0, .13, .12), (0, .19, .07), (0, .21, .03)], [.011, .01, .007, .002], 6); tube('rope', ring(.03, 0, -.19, n=9), .004, 4, cap=False)
thing('picks')
# ---------- hats: 0,0,0 is the middle of a gorilla's head ----------
tube('red', [(math.cos(a) * .128, math.sin(a) * .135 - .02, .105) for a in np.linspace(0, 2 * PI, 21)], .012, 6, cap=False); t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=18, v_segments=10, radius=1); bmesh.ops.delete(t, geom=[v for v in t.verts if v.co.z < -.05], context='VERTS'); [setattr(v, 'co', V((v.co.x * .133, v.co.y * .14 - .02, v.co.z * .115 + .105))) for v in t.verts]; merge('red', t, None, True); box('red', (0, .16, .108), (.17, .13, .01), rx=-.12, bev=.004, shade=.8); ball('white', (0, -.02, .222), .012, 1)
thing('hat_cap')
cyl('stripe', (0, 0, .13), (0, 0, .47), .115, 20, .022); cyl('white', (0, 0, .24), (0, 0, .32), .0835, 20, .0615); box('stripe', (0, 0, .125), (.3, .3, .018), bev=.006)
thing('hat_cone')
t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=20, v_segments=12, radius=1); bmesh.ops.delete(t, geom=[v for v in t.verts if v.co.z < -.1], context='VERTS'); [setattr(v, 'co', V((v.co.x * .14, v.co.y * .145 - .02, v.co.z * .15 + .09))) for v in t.verts]; merge('teal', t, 2.2, True); tube('teal', [(math.cos(a) * .138, math.sin(a) * .143 - .02, .09) for a in np.linspace(0, 2 * PI, 21)], .022, 7, cap=False, shade=1.5); ball('white', (0, -.02, .26), .035, 2, .25)
thing('hat_beanie')
tube('dark', [(math.cos(a) * .14, -.02, .05 + math.sin(a) * .16) for a in np.linspace(0, PI, 11)], .009, 6); [(tube('steel', [(s * .05, -.02, .2), (s * .08, -.02, .3), (s * .11, -.02, .38)], .004, 5), ball('~glowgreen', (s * .11, -.02, .395), .026, 2)) for s in (-1, 1)]
thing('hat_alien')
cyl('cloth', (0, -.02, .115), (0, -.02, .124), .215, 24, shade=1.4); cyl('cloth', (0, -.02, .12), (0, -.02, .245), .135, 22, .118, shade=1.4); cyl('black', (0, -.02, .125), (0, -.02, .155), .1365, 22, .134, cap=False); box('paper', (.1, .062, .175), (.07, .006, .07), rz=-.75, rx=.1); text('black', 'PRESS', (.103, .067, .185), .02, rz=PI - .75, deep=.001)
thing('hat_press')
t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=20, v_segments=12, radius=1); bmesh.ops.delete(t, geom=[v for v in t.verts if v.co.z < -.02], context='VERTS'); [setattr(v, 'co', V((v.co.x * .148, v.co.y * .165 - .02, v.co.z * .15 + .1))) for v in t.verts]; merge('yellow', t, None, True); cyl('yellow', (0, -.01, .095), (0, -.01, .105), .185, 22); box('yellow', (0, -.02, .245), (.03, .27, .02), bev=.008); box('black', (0, .13, .19), (.06, .04, .05), bev=.008); ball('~glowwarm', (0, .152, .19), (.022, .008, .022), 1)
thing('hat_helmet')
# ---------- strange things to film. They hang in the air where the game puts them ----------
for s in (-1, 1): tube('bone', [(s * .03, 0, .5), (s * .16, .03, .68), (s * .33, .02, .78), (s * .42, .08, 1.0)], [.028, .024, .018, .005], 6); tube('bone', [(s * .2, .03, .71), (s * .2, .12, .88)], [.018, .004], 5); tube('bark', [(0, 0, .2), (s * .3, .02, .05), (s * .5, .05, -.25)], [.05, .035, .02], 6, .2, s); tube('bark', [(0, 0, -.35), (s * .15, 0, -.7), (s * .13, .05, -1.1)], [.05, .04, .02], 6, .2, s); ball('black', (s * .055, .095, .47), (.028, .02, .035), 1)
ball('bone', (0, 0, .46), (.11, .1, .13), 2, .1); tube('bone', [(0, .06, .42), (0, .16, .33), (0, .2, .27)], [.075, .055, .035], 8); tube('bark', [(0, 0, .35), (0, 0, 0), (0, 0, -.4)], [.05, .08, .05], 7, .25); [tube('rope', [(math.cos(a) * r, math.sin(a) * r, z) for a in np.linspace(0, 2 * PI, 9)], .012, 5, cap=False) for z, r in ((.25, .06), (.1, .085), (-.05, .09), (-.3, .07))]; tube('rope', [(0, 0, .55), (0, 0, 2.6)], .012, 5)
thing('odd_effigy')
box('wood', (0, 0, 0), (.44, .42, .04), bev=.008); [cyl('wood', (a * .19, b * .18, 0), (a * .2, b * .19, -.46), .02, 7) for a in (-1, 1) for b in (-1, 1)]; [cyl('wood', (a * .19, -.18, 0), (a * .19, -.22, .5), .02, 7) for a in (-1, 1)]; [box('wood', (0, -.2 - k * .008, .16 + k * .14), (.38, .02, .06)) for k in range(3)]
thing('odd_chair')
for x, z, s, a in ((0, -.6, .8, .1), (-.08, 0, .62, -.15), (.1, .48, .5, .2)):
    with at((x, 0, z), a): box('white', (0, 0, 0), (s, s * .8, s * .75), bev=.03, shade=.6); box('black', (0, s * .4, .01), (s * .82, .01, s * .58)); box('~glowcold', (0, s * .408, .01), (s * .74, .006, s * .5)); [tube('dark', [(0, 0, s * .37), (q * s * .4, 0, s * .8)], .005, 4) for q in (-1, 1)]
thing('odd_tvs')
for k in range(11): a = k / 11 * 2 * PI; ball('rock', (math.cos(a) * .62, 0, math.sin(a) * .62), (rr(.07, .15), rr(.07, .12), rr(.07, .15)), 2, .4, k)
ball('~glowcold', (0, 0, 0), .05, 2)
thing('odd_ring')
t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=24, v_segments=16, radius=1); [setattr(v, 'co', V((v.co.x * .19, max(v.co.y, -.05) * .1, v.co.z * .26))) for v in t.verts]; merge('white', t, 1.4, True); [ball('black', (s * .072, .078, .05), (.036, .02, .022), 2) for s in (-1, 1)]; tube('black', [(-.07, .083, -.11), (0, .092, -.145), (.07, .083, -.11)], [.004, .012, .004], 6); tube('red', [(.072, .088, .03), (.075, .09, -.08), (.07, .08, -.16)], [.006, .004, .002], 5)
thing('odd_mask')


kit.log('things', len(OBJS), 'tris', sum(len(o.data.polygons) for o in OBJS))
kit.save('gear.glb', OBJS)
