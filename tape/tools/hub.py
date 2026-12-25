"""The base: a garage under a motorway where the crew keeps the van, the gear and a big TV to watch the footage on."""
from kit import *

X0, X1, Y0, Y1, H = -9, 9, -7, 7, 5.2
box('concrete', (0, 0, -.1), (18.4, 14.4, .2))
box('concrete', (0, 0, H + .1), (18.4, 14.4, .2), shade=.6)
for y in (Y0 - .1, Y1 + .1):
    box('brick', (0, y, H / 2), (18.4, .2, H)); box('plaster', (0, y + (.11 if y < 0 else -.11), .7), (18, .04, 1.4), shade=(.5, .7, .62))
for x in (X0 - .1, X1 + .1): box('brick', (x, 0, H / 2), (.2, 14.4, H)); box('plaster', (x + (.11 if x < 0 else -.11), 0, .7), (.04, 14, 1.4), shade=(.5, .7, .62))
# roller door behind the van
for i in range(26): box('clad', (5.2, Y1 - .06, .1 + i * .15), (4.2, .06, .14), rx=.12, shade=.75)
for x in (3.0, 7.4): box('yellow', (x, Y1 - .1, 2), (.16, .2, 4)); [box('~black', (x, Y1 - .205, .3 + k * .5), (.17, .01, .2), rx=0) for k in range(8)]
box('steel', (5.2, Y1 - .25, 4.25), (4.7, .5, .5), bev=.04)
# beams to climb, posts, pipes
for x in (-6, -1.6, 2.4): box('steel', (x, 0, 4.55), (.22, 14, .06)); box('steel', (x, 0, 4.8), (.04, 14, .5)); box('steel', (x, 0, 5.05), (.22, 14, .06))
for x in (-1.6, 2.4):
    for y in (-3.4, 3.4):
        box('concrete', (x, y, 2.3), (.5, .5, 4.6), bev=.05)
        for k in range(3): box('~yellow' if k % 2 == 0 else '~black', (x, y, .2 + k * .2), (.52, .52, .2))
for z, r in ((3.7, .1), (4.0, .06)): tube('rust', [(X0 + .3, Y0, z), (X0 + .3, Y1 - .4, z), (X0 + .8, Y1 - .3, z), (2, Y1 - .3, z)], r, 8)
for x in (-8, -4, 0): cyl('steel', (x, Y1 - .3, 3.9), (x, Y1 - .3, H), .02, 5)
# the van
with at((5.2, .6, 0)): van()
for y in (-2.1, 3.4): box('~yellow', (3.75, y - .4, .003), (.1, 3, .006)); box('~yellow', (6.65, y - .4, .003), (.1, 3, .006))
# gear wall, north
with at((-4.2, Y1 - .25, 0)):
    box('wood', (0, .1, 1.7), (6.0, .08, 2.3))
    for i in range(30):
        for j in range(3): cyl('~dark', (-2.8 + i * .193, .05, .9 + j * .75), (-2.8 + i * .193, .02, .9 + j * .75), .012, 5)
    for z in (.4, 1.0, 1.75): box('steel', (0, -.15, z), (6, .42, .04)); box('steel', (0, -.35, z + .04), (6, .02, .08))
    for x in (-2.98, 0, 2.98): box('steel', (x, -.15, 1.45), (.04, .42, 2.9))
    text('stripe', 'GEAR', (0, -.02, 2.62), .34)
    for i in range(18): spot('gear%d' % i, (-2.62 + (i % 9) * .655, -.17, 1.03 if i < 9 else 1.78), PI)
    for i in range(6): spot('gear%d' % (18 + i), (-2.5 + i, -.17, .43), PI)
    box('dark', (0, -.3, 2.95), (5.6, .12, .06)); box('~glowwarm', (0, -.3, 2.91), (5.5, .06, .02))
    for x in (-2, 0, 2): lamp((x, -.45, 2.8), 14, (1, .78, .5))
# the free table: right of the gear wall. Small things on the two upper shelves, big things at the bottom
with at((.9, Y1 - .25, 0)):
    for z in (.3, .95, 1.5): box('wood', (0, -.2, z), (3.3, .5, .05), bev=.008); box('stripe', (0, -.452, z), (3.3, .006, .05))
    for x in (-1.62, 1.62): box('steel', (x, -.2, 1.0), (.05, .46, 2.0))
    box('boards', (0, .06, 1.15), (3.2, .04, 1.7)); box('white', (0, -.02, 2.35), (2.5, .05, .55), bev=.02); text('red', 'FREE STUFF', (0, -.05, 2.24), .34)
    for i in range(14): spot('free%d' % i, (-1.38 + (i % 7) * .46, -.2, .985 if i < 7 else 1.535), PI)
    for i in range(4): spot('free%d' % (14 + i), (-1.2 + i * .8, -.2, .335), PI)
    for x in (-.8, .8): lamp((x, -.75, 2.6), 13, (1, .84, .62))
# the TV corner, west
with at((X0 + .1, -.6, 0), -PI / 2):
    box('wood', (0, .3, .35), (3.6, .55, .7), bev=.02)
    box('black', (0, .25, 1.75), (3.1, .3, 1.9), bev=.05)
    box('dark', (0, .42, 1.75), (2.9, .02, 1.7))
    spot('tv', (0, .435, 1.75), 0, 2.72, 1.53)
    for s in (-1, 1):
        box('black', (s * 1.95, .25, .95), (.5, .42, 1.9), bev=.03)
        for z in (.55, 1.15): cyl('dark', (s * 1.95, .46, z), (s * 1.95, .48, z), .19, 16)
    for k in range(9): box('black' if k % 3 else 'red', (-1.2 + k * .04 + (k > 4) * .9, .35, .8), (.03, .19, .11 + .02 * (k % 2)), shade=(.4, .6, .9)[k % 3])
    # couches
    for x, y, a in ((0, 4.1, PI), (2.7, 2.9, PI + 1.2), (-2.7, 2.9, PI - 1.2)):
        with at((x, y, 0), a):
            box('cloth', (0, 0, .3), (1.9, .85, .3), bev=.07); box('cloth', (0, -.4, .65), (1.9, .25, .75), rx=.15, bev=.08, shade=.85)
            for s in (-1, 1): box('cloth', (s * 1.0, 0, .42), (.24, .9, .5), bev=.08, shade=.9); box('cloth', (s * .47, .04, .5), (.88, .75, .16), bev=.06, shade=1.15)
    quad('~red', (-1.6, 1.2, .01), (1.6, 1.2, .01), (1.6, 3.4, .01), (-1.6, 3.4, .01), .5)
    box('wood', (0, 2.35, .3), (1.3, .65, .06), bev=.01); [box('wood', (a * .58, 2.35 + b * .26, .14), (.05, .05, .28)) for a in (-1, 1) for b in (-1, 1)]
    for x, y in ((-.3, 2.3), (.1, 2.5), (.42, 2.25)): cyl('red', (x, y, .33), (x, y, .46), .034, 10)
    text('paper', 'RATE. EAT. SLEEP. SCREAM.', (0, .06, 3.0), .2, rx=PI / 2, rz=PI)
# the board with tonight's target, and the shop screen, south wall
with at((-4.6, Y0 + .1, 0)):
    box('wood', (0, .06, 1.95), (3.3, .1, 1.95)); spot('board', (0, .125, 1.95), 0, 3.05, 1.7)
    box('steel', (0, .15, .93), (3.0, .14, .03))
    lamp((0, 1.0, 3.6), 22, (1, .85, .65)); cyl('dark', (0, .9, 3.8), (0, .9, 3.6), .06, 12, .28); cyl('~glowwarm', (0, .9, 3.6), (0, .9, 3.58), .2, 12); tube('dark', [(0, 0, 3.9), (0, .5, 4.1), (0, .9, 3.8)], .02, 5)
with at((.4, Y0 + .1, 0)):
    box('wood', (0, .45, .5), (3.4, .8, 1.0), bev=.02); box('steel', (0, .45, 1.02), (3.5, .9, .05), bev=.01)
    box('white', (0, .32, 1.7), (2.3, .5, 1.3), bev=.07); box('black', (0, .575, 1.7), (2.12, .02, 1.12)); spot('shop', (0, .59, 1.7), 0, 2.05, 1.06)
    text('stripe', 'BLACK MARKET', (0, .08, 2.75), .3, rz=PI)
    lamp((0, 1.4, 3.4), 26, (.6, 1, .8)); box('~glowgreen', (0, .1, 2.5), (2.9, .04, .04)); lamp((0, .4, 2.45), 5, (.3, 1, .55))
    for k in range(3): box('boards', (-1.35 + k * .1, .75, 1.13 + k * .0), (.5, .35, .16), rz=.2 * k)
# mirror and hats, east end of the south wall
with at((4.9, Y0 + .1, 0)):
    box('wood', (0, .05, 1.5), (3.9, .08, 2.6)); box('steel', (1.05, .1, 1.5), (1.5, .04, 2.2), bev=.01); spot('mirror', (1.05, .125, 1.5), 0, 1.4, 2.1)
    for i in range(6):
        x, z = -1.6 + (i % 3) * .62, 1.95 - (i // 3) * .75
        cyl('steel', (x, .08, z), (x, .3, z), .018, 6); ball('dark', (x, .3, z), .06, 1); spot('hat%d' % i, (x, .34, z), 0)
    for i in range(8): cyl('steel', (-1.75 + i * .24, .08, .72), (-1.75 + i * .24, .16, .72), .085, 12); spot('dye%d' % i, (-1.75 + i * .24, .17, .72))
    text('stripe', 'WARDROBE', (0, .09, 2.98), .26, rz=PI)
    lamp((-.6, 1.4, 3.3), 20, (1, .8, .62)); lamp((1.2, 1.6, 2.8), 14, (1, .9, .8))
# workbench, tyres, boxes, junk to climb
with at((X1 - .5, -4.4, 0), PI / 2):
    box('wood', (0, 0, .85), (2.6, .8, .08), bev=.01); box('steel', (0, .1, .4), (2.4, .5, .06)); [box('steel', (a * 1.2, b * .3, .42), (.07, .07, .84)) for a in (-1, 1) for b in (-1, 1)]
    box('red', (-.7, 0, 1.08), (.7, .4, .36), bev=.03); box('dark', (.55, -.05, .95), (.4, .3, .12), bev=.02)
for k in range(4): 
    a = [(1.0 if k < 3 else .4) * 0 + X1 - .75, 5.9, .13 + k * .24]; tube('rubber', [(a[0] + math.cos(t) * .3, a[1] + math.sin(t) * .3, a[2]) for t in np.linspace(0, 2 * PI, 17)], .12, 8, cap=False)
for x, y, z, s in ((-8.2, -6, .4, .8), (-7.5, -6.2, .3, .6), (-8.1, -6.1, 1.1, .6), (-8.3, 6.0, .35, .7)): box('boards', (x, y, z), (s, s, s), rz=rr(-.2, .2), bev=.01); box('~steel', (x, y, z), (s + .02, .05, s + .02), rz=0)
for i in range(8): box('~paper', (X0 + .125, 2.3 + (i % 4) * .7 + rr(-.1, .1), 2.3 + (i // 4) * .75 + rr(-.1, .1)), (.005, .45, .6), rx=rr(-.08, .08), shade=rr(.6, 1))
for a, b in ((0, 5), (1, 6), (2, 4), (3, 6)): tube('~red', sag((X0 + .14, 2.3 + (a % 4) * .7, 2.4), (X0 + .14, 2.3 + (b % 4) * .7, 3.1), .03, 4), .004, 3)
# ceiling lights
for x, y, w in ((-4, 3.4, 60), (-4.2, -3, 34), (4.8, -3.6, 55), (.4, 4.4, 50), (5.2, 5, 34)):
    box('white', (x, y, 4.35), (1.5, .3, .08), bev=.02)
    for s in (-.07, .07): box('~glowcold', (x, y + s, 4.3), (1.4, .04, .03))
    for s in (-.6, .6): cyl('~dark', (x + s, y, 4.4), (x + s, y, H), .008, 4)
    lamp((x, y, 4.15), w, (.86, .95, 1), .5)
lamp((X0 + 1.6, -.6, 1.8), 10, (.45, .6, 1), .5)
spot('spawn', (-1.2, 1.2, 0), PI)
finish('hub.glb', sky=(.01, .012, .016), fine=.6, cell=9, samples=96)
