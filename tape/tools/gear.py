"""Everything you carry, wear, film or run from, apart from the maps. +y is forwards, and you hold things at 0,0,0."""
from kit import *
import kit
OBJS = []
MATS['fur'] = (None, (.15, .07, .03), .95, 0, 1); MATS['skin'] = (None, (.52, .33, .21), .7, 0, 1)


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
# ---------- more gear ----------
# grapple gun: +y is where it points
box('dark', (0, -.03, .02), (.05, .2, .06), bev=.012); box('rubber', (0, -.09, -.055), (.036, .05, .11), rx=-.25, bev=.012); cyl('steel', (0, .05, .03), (0, .21, .03), .026, 14); cyl('black', (0, .2, .03), (0, .225, .03), .031, 14); cyl('yellow', (-.045, -.03, .025), (.045, -.03, .025), .052, 18); cyl('black', (-.05, -.03, .025), (.05, -.03, .025), .038, 16); tube('rope', [(0, -.03 + math.cos(a) * .054, .025 + math.sin(a) * .054) for a in np.linspace(0, 2 * PI, 17)], .007, 5, cap=False)
box('red', (0, -.035, -.035), (.01, .012, .03), bev=.003); tube('steel', [(0, -.055, -.02), (0, -.02, -.06), (0, .015, -.02)], .004, 5)
thing('grapple')
cyl('steel', (0, .0, 0), (0, .09, 0), .008, 8)
for k in range(4): a = k * PI / 2 + .78; c, s = math.cos(a), math.sin(a); tube('steel', [(0, .09, 0), (c * .02, .12, s * .02), (c * .055, .11, s * .055), (c * .075, .065, s * .075)], [.008, .008, .006, .001], 6)
thing('hook')
# motion tracker: a fat handheld with a round screen that faces you (-y, tipped up)
box('dark', (0, 0, 0), (.16, .05, .13), bev=.014); box('yellow', (0, .004, .058), (.164, .05, .02), bev=.006); box('yellow', (0, .004, -.058), (.164, .05, .02), bev=.006); box('rubber', (0, .005, -.12), (.045, .042, .13), bev=.014); tube('black', [(math.cos(a) * .052, -.026, .004 + math.sin(a) * .052) for a in np.linspace(0, 2 * PI, 25)], .006, 6, cap=False)
for s in (-1, 1): cyl('black', (s * .055, .01, .06), (s * .075, .03, .16), .008, 8, .005); tube('steel', [(s * .072, -.01, -.03), (s * .09, -.03, 0), (s * .072, -.01, .03)], .005, 5)
box('red', (.066, -.026, -.036), (.012, .006, .012), bev=.002)
thing('tracker')
# bear trap. The base lies flat; one jaw is hinged along x at 0,0,0 and used twice
tube('steel', [(math.cos(a) * .2, math.sin(a) * .2, .012) for a in np.linspace(0, 2 * PI, 29)], .012, 7, cap=False, rough=.25); box('rust', (0, 0, .012), (.5, .05, .014), bev=.004); cyl('rust', (0, 0, .015), (0, 0, .035), .07, 18, .064)
for s in (-1, 1): box('rust', (s * .235, 0, .035), (.06, .075, .05), bev=.01); tube('steel', [(s * .26 + math.cos(a) * .012 * 0, math.cos(a) * .028, .05 + math.sin(a) * .028) for a in np.linspace(0, 4 * PI, 33)], .006, 5, cap=False)
for k in range(9): tube('steel', [(.3 + k * .036 + math.cos(a) * .02, math.sin(a) * (.013 if k % 2 else .002), .012 + math.sin(a) * (.002 if k % 2 else .013)) for a in np.linspace(0, 2 * PI, 9)], .0045, 5, cap=False)
thing('trap')
tube('rust', [(-math.cos(a) * .2, math.sin(a) * .2, 0) for a in np.linspace(0, PI, 17)], .013, 7, rough=.3)
for k in range(9): a = (k + .8) / 9.6 * PI; c, s = -math.cos(a) * .2, math.sin(a) * .2; cyl('steel', (c, s, 0), (c * .93, s * .93, .058), .015, 6, .0012)
thing('trapjaw')
# the wind-up monkey: claps, screams, and draws a crowd. +y is its front
ball('fur', (0, 0, .11), (.062, .055, .075), 3, .12, 2); ball('fur', (0, .005, .215), (.052, .05, .05), 3, .1, 3); ball('skin', (0, .042, .2), (.034, .022, .026), 2); box('red', (0, .012, .12), (.108, .1, .055), bev=.02); [ball('yellow', (0, .066, .105 + k * .02), .005, 1) for k in range(2)]
for s in (-1, 1):
    ball('skin', (s * .052, 0, .22), (.012, .02, .022), 2); ball('white', (s * .019, .046, .227), .0135, 2); ball('black', (s * .019, .0585, .227), .0055, 1); tube('fur', [(s * .055, .01, .145), (s * .095, .05, .13), (s * .065, .1, .125)], [.02, .017, .014], 8); cyl('yellow', (s * .052, .1, .125), (s * .044, .1, .125), .042, 20, .03); tube('fur', [(s * .035, .02, .055), (s * .045, .08, .035), (s * .045, .13, .03)], [.026, .022, .02], 8); ball('skin', (s * .045, .145, .035), (.02, .025, .024), 2)
tube('black', [(-.02, .06, .195), (0, .066, .184), (.02, .06, .195)], .0035, 5); [box('white', ((k - 2.5) * .0065, .066, .191), (.005, .003, .007)) for k in range(6)]; cyl('red', (0, 0, .255), (0, 0, .29), .026, 14, .02); cyl('red', (0, 0, .253), (0, 0, .258), .04, 16); cyl('steel', (0, -.05, .12), (0, -.09, .12), .005, 6); [ball('steel', (s * .018, -.095, .12), (.018, .005, .013), 1) for s in (-1, 1)]
thing('decoy')
# glow stick, defibrillator, energy drink, work light
cyl('~glowgreen', (0, -.085, 0), (0, .075, 0), .0125, 12); ball('~glowgreen', (0, -.085, 0), .0125, 1); cyl('white', (0, .072, 0), (0, .1, 0), .015, 12); tube('white', ring(.012, .108, 0, n=11), .003, 5, cap=False)
thing('glow')
box('red', (0, 0, 0), (.25, .09, .19), bev=.022); box('white', (0, .047, .005), (.1, .004, .034)); box('white', (0, .047, .005), (.034, .004, .1)); tube('black', [(-.06, 0, .09), (-.055, 0, .135), (.055, 0, .135), (.06, 0, .09)], .011, 8); box('black', (0, 0, 0), (.255, .012, .195), bev=.004); box('~glowgreen', (.085, .0475, .06), (.028, .003, .014))
for s in (-1, 1): box('dark', (s * .145, 0, -.01), (.035, .07, .11), bev=.01); box('steel', (s * .1645, 0, -.025), (.004, .055, .065), bev=.001); tube('black', [(s * .15, .03, .04), (s * .16, .055, .075), (s * .1, .05, .1), (s * .07, .03, .08)], .005, 6)
thing('medkit')
cyl('yellow', (0, 0, -.06), (0, 0, .05), .032, 20); cyl('steel', (0, 0, .05), (0, 0, .062), .032, 20, .027); cyl('steel', (0, 0, -.068), (0, 0, -.06), .026, 20, .032); cyl('black', (0, 0, -.03), (0, 0, .018), .0325, 20); text('yellow', 'OOK', (0, .0335, -.006), .026, rz=PI, deep=.0006); box('steel', (0, .006, .064), (.011, .02, .002))
thing('drink')
box('yellow', (0, 0, .01), (.2, .1, .15), bev=.018); box('black', (0, .052, .012), (.17, .006, .115), bev=.003); [box('~glowwarm', ((k - 1) * .052, .0565, .012), (.044, .003, .095)) for k in range(3)]; tube('black', [(-.112, 0, .02), (-.112, -.01, .13), (.112, -.01, .13), (.112, 0, .02)], .009, 7); [box('rubber', (s * .075, 0, -.075), (.03, .13, .02), bev=.006) for s in (-1, 1)]; [box('dark', (0, -.054, -.03 + k * .022), (.15, .014, .007)) for k in range(5)]
thing('lamp')
# ---------- the free table ----------
# firecrackers: a red bundle with one fuse
for x, z in ((-.022, -.013), (.022, -.013), (0, .024), (-.044, .024), (.044, .024), (0, -.05)): cyl('red', (x, -.07, z), (x, .06, z), .021, 12); cyl('paper', (x, .058, z), (x, .064, z), .017, 10); cyl('yellow', (x, -.03, z), (x, -.015, z), .0216, 12, cap=False)
tube('rope', [(0, .06, .01), (.01, .1, .02), (-.01, .13, .05), (.015, .15, .06)], .004, 5); tube('rope', [(math.cos(a) * .072, -.005, -.004 + math.sin(a) * .06) for a in np.linspace(0, 2 * PI, 19)], .004, 5, cap=False)
thing('bangers')
# sky rocket
cyl('wood', (.028, -.3, 0), (.028, .16, 0), .006, 6); cyl('red', (0, -.02, 0), (0, .17, 0), .028, 16); cyl('white', (0, .03, 0), (0, .06, 0), .0285, 16, cap=False); cyl('white', (0, .09, 0), (0, .12, 0), .0285, 16, cap=False); cyl('yellow', (0, .17, 0), (0, .25, 0), .036, 16, .001); cyl('dark', (0, -.035, 0), (0, -.02, 0), .02, 12); tube('rope', [(0, -.035, 0), (-.01, -.07, .01), (.005, -.09, 0)], .003, 5)
for k in range(3): a = k * 2 * PI / 3 + .5; box('yellow', (math.cos(a) * .04, .0, math.sin(a) * .04), (.034, .05, .004), ry=-a, bev=.001)
thing('rocket')
# banana peel, lying flat, inside showing
for k in range(5):
    a = k * 2 * PI / 5 + .3; c, s = math.cos(a), math.sin(a); L = .15 + .03 * (k % 2)
    tube('yellow', [(0, 0, .034), (c * .04, s * .04, .038), (c * .09, s * .09, .022), (c * L, s * L, .008)], [.02, .024, .02, .005], 8, .06, k); tube('paper', [(c * .03, s * .03, .05), (c * .07, s * .07, .042), (c * .115, s * .115, .026)], [.011, .013, .006], 6, .05, k)
cyl('yellow', (0, 0, .04), (.012, .006, .1), .013, 8, .008); cyl('dark', (.012, .006, .1), (.014, .007, .112), .009, 8)
thing('peel')
# salt, and the ring it pours
cyl('white', (0, 0, 0), (0, 0, .2), .055, 24); cyl('teal', (0, 0, .03), (0, 0, .15), .0555, 24, cap=False); cyl('steel', (0, 0, .2), (0, 0, .207), .056, 24); box('steel', (.02, 0, .214), (.03, .022, .012), bev=.002); text('white', 'SALT', (0, -.0565, .092), .038, rz=0, deep=.0008); text('white', 'SALT', (0, .0565, .092), .038, rz=PI, deep=.0008)
thing('salt')
for k in range(150): a = k / 150 * 2 * PI; r = 1.6 + rr(-.045, .045); ball('white', (math.cos(a) * r, math.sin(a) * r, .006), (rr(.03, .06), rr(.03, .06), rr(.008, .02)), 1, .2, k)
thing('saltring')
# spring pad
cyl('black', (0, 0, 0), (0, 0, .035), .3, 28, .28); tube('steel', [(math.cos(a) * .17, math.sin(a) * .17, .035 + a / (8 * PI) * .15) for a in np.linspace(0, 8 * PI, 90)], .014, 7); cyl('red', (0, 0, .185), (0, 0, .225), .28, 28); tube('black', [(math.cos(a) * .28, math.sin(a) * .28, .205) for a in np.linspace(0, 2 * PI, 33)], .016, 7, cap=False); cyl('yellow', (0, 0, .224), (0, 0, .229), .17, 24); cyl('red', (0, 0, .228), (0, 0, .232), .11, 24); cyl('yellow', (0, 0, .231), (0, 0, .235), .05, 18)
thing('spring')
# umbrella: the stick, then the top open and shut
cyl('steel', (0, 0, -.12), (0, 0, .8), .007, 8); cyl('wood', (0, 0, -.16), (0, 0, .06), .016, 10); tube('wood', [(0, 0, -.16), (0, -.01, -.21), (0, -.045, -.235), (0, -.08, -.21), (0, -.085, -.18)], .016, 9); cyl('steel', (0, 0, .8), (0, 0, .85), .006, 6, .001)
thing('umbrella')
pts = [(.62, .56), (.7, .44), (.765, .26), (.8, .012)]
for k in range(8):
    a, b = k * PI / 4, (k + 1) * PI / 4; m = 'red' if k % 2 else 'white'
    for (z0, r0), (z1, r1) in zip(pts, pts[1:]):
        P_ = [(math.cos(a) * r0, math.sin(a) * r0, z0), (math.cos(b) * r0, math.sin(b) * r0, z0), (math.cos(b) * r1, math.sin(b) * r1, z1), (math.cos(a) * r1, math.sin(a) * r1, z1)]
        quad(m, *P_); quad(m, *[(x, y, z - .004) for x, y, z in P_[::-1]], .55)
    tube('dark', [(0, 0, .56), (math.cos(a) * .25, math.sin(a) * .25, .755)], .003, 4); tube('dark', [(math.cos(a) * r, math.sin(a) * r, z - .006) for z, r in pts], .003, 4)
thing('umbopen')
cyl('red', (0, 0, .2), (0, 0, .3), .022, 12, .04); cyl('red', (0, 0, .3), (0, 0, .8), .04, 12, .009); cyl('white', (0, 0, .34), (0, 0, .37), .041, 12, .039)
thing('umbshut')
# air horn. +y is where it blows
cyl('teal', (0, 0, -.13), (0, 0, .03), .036, 20); cyl('white', (0, 0, -.09), (0, 0, -.02), .0365, 20, cap=False); cyl('steel', (0, 0, .03), (0, 0, .045), .034, 20, .022); box('red', (0, 0, .06), (.05, .06, .035), bev=.008); box('red', (0, -.03, .082), (.026, .045, .012), bev=.004); cyl('red', (0, .02, .062), (0, .09, .062), .013, 14, .022); cyl('red', (0, .09, .062), (0, .17, .062), .022, 20, .062, cap=False); cyl('black', (0, .13, .062), (0, .131, .062), .038, 18)
thing('horn')
# a cardboard box with a slot to look out of. 0,0,0 is where your eyes are. Seen from inside it is only dark
for m, nm in (('boards', 'box'), ('boards', 'boxin')):
    for x in (-1, 1): box(m, (x * .34, 0, -.2), (.016, .68, .68))
    box(m, (0, -.34, -.2), (.68, .016, .68)); box(m, (0, 0, .14), (.69, .69, .014)); box(m, (0, .34, .115), (.68, .016, .05)); box(m, (0, .34, -.315), (.68, .016, .45)); [box(m, (x * .305, .34, 0), (.07, .016, .19)) for x in (-1, 1)]
    if nm == 'box': box('yellow', (0, 0, .149), (.07, .69, .003)); box('yellow', (0, .35, -.24), (.07, .003, .3)); text('black', 'NOT AN APE', (0, .35, -.36), .085, rz=PI, deep=.001); text('red', 'FRAGILE', (0, -.35, -.2), .1, rz=0, deep=.001)
    thing(nm)
# ---------- tripod, picks ----------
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
