"""Four more things that hunt you, each cut into jointed parts so js/beasts.js can move them. Same flesh as gore.py: +y is
forwards, and 0 is the joint each part turns on. `python3 beasts.py` writes ../beasts.glb"""
exec(open(__file__.replace('beasts.py', 'gore.py')).read().split('# ---------- the Shutter-Stalker')[0])
MATS['wood2'] = (None, (.10, .055, .03), .8, 0, 1); MATS['iron'] = (None, (.10, .075, .06), .45, .6, 1); MATS['string'] = (None, (.03, .02, .015), .9, 0, 1)
ring = lambda rx, ry, z, y0=0, n=21: [(cos(a) * rx, y0 + sin(a) * ry, z) for a in np.linspace(0, 2 * PI, n)]


def limb(name, L, rs, voxel=.0105, skin=dead, cords=4, end=None, keep=.4):
    """a starved arm or leg from 0 down to -L, with tendons down it"""
    n = len(rs); ball(S, (0, 0, 0), rs[0] * 1.12, 2); ball(S, (0, 0, -L), rs[-1] * 1.2, 2); tube(S, [(0, .012 * sin(i * 2), -L * i / (n - 1)) for i in range(n)], rs, 10)
    for k in range(cords): a = k * 2 * PI / cords; tube(S, [(sin(a) * rs[0] * .85, cos(a) * rs[0] * .85, 0), (sin(a + .4) * rs[n // 2] * .95, cos(a + .4) * rs[n // 2] * .95, -L * .5), (sin(a + .8) * rs[-1] * .8, cos(a + .8) * rs[-1] * .8, -L)], .009, 5)
    if end: end()
    flesh(name, voxel, skin, keep)


def hand(L, n=4, reach=.3, w=.028, r=.012, claw=1.):
    ball(S, (0, 0, -L - .04), (w * 1.9, .026, .065), 2)
    for k in range(n): x = (k - (n - 1) / 2) * w; tube(S, [(x, 0, -L - .06), (x * 1.9, .04, -L - .08 - reach * .35), (x * 2.4, .035, -L - .08 - reach * .7), (x * 2.5, -.03, -L - .08 - reach)], [r, r * .85, r * .75, r * .08 * claw + .001], 6)
    tube(S, [(w * 1.6, 0, -L - .03), (w * 3.4, .04, -L - .11), (w * 3.6, .05, -L - .22)], [r, r * .8, .001], 6)


def foot(L, r=.05): tube(S, [(0, -.05, -L), (0, .06, -L - .01), (0, .17, -L + .0)], [r, r * .9, r * .45], 8); [tube(S, [(x, .15, -L), (x * 1.5, .25, -L - .02)], [.014, .003], 5) for x in (-.035, 0, .035)]


# ---------- the Listener. No eyes: skin has grown over them. Its ears have torn its head open to get bigger ----------
tube(S, [(0, 0, -.06), (0, .02, .12), (0, -.03, .34), (0, -.09, .58), (0, -.05, .78)], [.105, .062, .115, .135, .06], 11)
for k in range(8):
    z = .24 + k * .055; r = .15 - abs(k - 4.5) * .008
    for s in (-1, 1): tube(S, [(0, -.17 - .02 * sin(k * .5), z + .03), (s * r * .85, -.12, z), (s * r, .0, z - .03), (s * r * .55, .1, z - .05), (s * .02, .115, z - .035)], [.015, .014, .013, .012, .008], 6)
for k in range(13): z = -.02 + k * .062; ball(S, (0, -.09 - .10 * sin(min(1, k / 11) * PI * .8), z), (.02, .034, .024), 1)
for s in (-1, 1): ball(S, (s * .19, -.06, .70), (.075, .065, .07), 2); tube(S, [(0, .06, .69), (s * .19, -.03, .73)], .024, 6); ball(S, (s * .09, 0, -.03), (.07, .07, .08), 2)
flesh('lis_torso', .0115, dead, .4)
tube(S, [(0, -.04, -.12), (0, 0, .02), (0, .05, .1)], [.055, .045, .07], 9); ball(S, (0, .06, .17), (.082, .135, .115), 3); ball(S, (0, .15, .10), (.055, .07, .06), 2)
for s in (-1, 1): tube(S, [(s * .02, .19, .20), (s * .05, .165, .215), (s * .075, .11, .2)], .012, 6); [tube(S, [(s * .012, .02 + k * .03, .285), (s * .05, .03 + k * .03, .265), (s * .08, .03 + k * .02, .2)], .006, 5) for k in range(4)]
def nolook(p, w, r):
    c = dead(p, w, r); e = 1.5 - V((abs(p.x) - .042, (p.z - .175) * 1.3)).length * 30
    if p.y > .1: c = mix(c, mix(BRUISE, CLOT, .5 + w), e * .8)
    return mix(c, mix(RAW, CLOT, .5 + w), (abs(p.x) - .072) * 60 if p.y < .1 and p.z > .08 else 0)
flesh('lis_head', .0075, nolook, .5, .7)
tube('pit', ring(.022, .034, 0, 0, 13), .001, 4)
for k in range(13): a = k / 13 * 2 * PI; tooth((sin(a) * .026, .205, .092 + cos(a) * .042), (-sin(a) * .5, .75, -cos(a) * .5), rr(.02, .04), .0045)
ball('pit', (0, .197, .092), (.024, .014, .04), 2)
for s in (-1, 1): [tube('string', [(s * (.022 + k * .012), .19 - k * .008, .19), (s * (.024 + k * .012), .197 - k * .008, .178), (s * (.021 + k * .012), .19 - k * .008, .163)], .0022, 4) for k in range(4)]
thing('lis_head')
# one ear. 0 is where it leaves the skull, it opens out along +x and faces forwards; ribs like a bat's wing with skin between
ribs = [(-.75, .30), (-.35, .40), (.1, .47), (.55, .46), (1.0, .37), (1.45, .24)]; tips = []
for a, l in ribs: q = [V((cos(a) * l * t, .05 * sin(t * 2.6) - .05 * t, sin(a) * l * t)) for t in (0, .33, .66, 1)]; tips.append(q); tube(S, q, [.022, .013, .009, .003], 6)
for q0, q1 in zip(tips, tips[1:]):
    for j in np.linspace(.12, .96, 12):
        f = lambda q, t: q[int(min(2, t * 3))].lerp(q[int(min(2, t * 3)) + 1], t * 3 - int(min(2, t * 3))); m = (f(q0, j) + f(q1, j)) / 2 + V((0, -.02, 0)); tube(S, [f(q0, j), m * (.97 if j < .9 else .9), f(q1, j)], .0095, 5)
tube(S, [(-.03, 0, -.07), (.02, .02, 0), (-.02, .01, .09)], [.03, .035, .02], 7)
flesh('lis_ear', .0082, lambda p, w, r: mix(mix(PALE, (.62, .22, .18), .75 + w), CLOT, (.14 - V(p).length) * 9 + (1 - min(1, r * 7)) * .5), .42, .35)
limb('lis_arm', .62, [.05, .042, .028, .034]); limb('lis_fore', .62, [.036, .03, .022, .024], .0095, lambda p, w, r: mix(dead(p, w, r), CLOT, (-p.z - .72) * 3.5 + w), end=lambda: hand(.62, 5, .46, .022, .0105))
limb('lis_thigh', .60, [.075, .062, .038, .046]); limb('lis_shin', .55, [.044, .04, .024, .028], end=lambda: foot(.55, .032))

# ---------- the Butcher. Too much of him, sewn together out of other people, in a bag made of somebody's face ----------
tube(S, [(0, .0, -.12), (0, .10, .10), (0, .13, .34), (0, .04, .62), (0, -.04, .84)], [.25, .36, .36, .32, .17], 16)
ball(S, (0, .22, .14), (.33, .25, .27), 3, .1, 3); ball(S, (0, -.2, .74), (.26, .18, .2), 2, .2, 5)
for s in (-1, 1): ball(S, (s * .36, -.03, .72), (.17, .17, .17), 3, .1, s + 4); ball(S, (s * .17, .2, .6), (.17, .1, .13), 2); ball(S, (s * .16, 0, -.1), (.15, .15, .14), 2); [tube(S, [(s * .05, -.33 + k * .02, .8 - k * .1), (s * .25, -.26, .75 - k * .13), (s * .36, -.08, .6 - k * .12)], .016, 6) for k in range(4)]
seam = [(-.10, .455, -.06), (-.03, .478, .1), (.05, .478, .26), (.0, .44, .42), (.06, .33, .56)]
def butch(p, w, r):
    c = mix(mix((.56, .44, .38), GREY, .4 + w), BRUISE, noise.noise(p * 2.4 + V((1, 1, 1))) * 1.6); c = mix(c, (.50, .30, .26), (noise.noise(p * 1.7 + V((7, 2, 0))) > .1) * .6)     # patches of different people
    d = min((p - (V(a).lerp(V(b), t / 5))).length for a, b in zip(seam, seam[1:]) for t in range(6)) if p.y > .2 else 1
    return mix(mix(c, CLOT, (1 - min(1, r * 9)) * .4 + max(0, noise.fractal(p * 4 + V((5, 5, 5)), 1, 2, 4) - .12) * 5), mix(RAW, CLOT, .4 + w), 1.5 - d * 26)
flesh('but_torso', .0165, butch, .4, 1.2)
for a, b in zip(seam, seam[1:]):
    for t in (0, .33, .66): q = V(a).lerp(V(b), t); tube('string', [q + V((-.05, -.012, .012)), q + V((0, .022, 0)), q + V((.05, -.012, -.012))], .005, 5)
for s, x in ((1, .23), (-1, -.2)): tube('iron', [(x, -.18, .80), (x * 1.2, -.36, .92), (x * 1.3, -.42, 1.02), (x * 1.32, -.36, 1.12)], [.016, .015, .013, .004], 7)          # meat hooks, still in him
for k in range(9): tube('iron', [(-.36 + k * .09, .24 + .2 * sin(k * .39), -.08), (-.31 + k * .09, .26 + .2 * sin(k * .39 + .2), -.10)], .013, 6)
thing('but_torso')
ball(S, (0, .05, .13), (.15, .165, .18), 3, .08, 2); tube(S, [(0, -.04, -.12), (0, .02, .04)], [.15, .12], 10); tube(S, ring(.125, .125, -.03, .02), .022, 6, cap=False)
for k in range(9): a = k * .7; tube(S, [(cos(a) * .09, .04 + sin(a) * .1, .27), (cos(a + .2) * .148, .05 + sin(a + .2) * .16, .13), (cos(a + .1) * .12, .02 + sin(a + .1) * .12, -.03)], .010, 5)
tube(S, [(0, .02, .29), (.01, 0, .36), (.05, -.03, .40)], [.05, .028, .04], 8)
def sack(p, w, r):
    c = mix((.52, .40, .29), (.30, .20, .15), .5 + w + (1 - min(1, r * 6)) * .5)
    return mix(c, mix(RAW, CLOT, .6 + w), max(1.5 - V((p.x - .056, (p.z - .165))).length * 26, 1.9 - V((p.x * .55, (p.z - .055) * 1.4)).length * 26, (-p.z + .01) * 14) if p.y > .05 else 0)
flesh('but_head', .0088, sack, .45, .8)
ball('pit', (.056, .198, .165), (.034, .022, .03), 2); ball('eyeball', (.056, .204, .165), .0195, 3); ball('pit', (.056, .222, .164), .0065, 2)
for k in range(5): a = k * 1.25 + .5; tube('string', [(-.056 + cos(a) * .034, .196, .165 + sin(a) * .034), (-.056, .213, .165), (-.056 - cos(a) * .034, .196, .165 - sin(a) * .034)], .0036, 4)
ball('pit', (0, .197, .055), (.075, .022, .026), 2)
for k in range(12): x = -.068 + k * .0124; tooth((x, .206, .078), (0, .3, -1), rr(.014, .03), .0062); tooth((x + .005, .204, .034), (0, .3, 1), rr(.012, .026), .006)
thing('but_head')
limb('but_arm', .52, [.15, .135, .10, .10], .014, butch, 5); limb('but_thigh', .46, [.17, .16, .12, .12], .014, butch, 5); limb('but_shin', .44, [.125, .12, .08, .085], .013, butch, 5, lambda: foot(.44, .085))
limb('but_fore', .46, [.105, .115, .08, .07], .0125, butch, 5, lambda: hand(.46, 4, .24, .042, .03, 6))
limb('but_forer', .40, [.105, .115, .085, .075], .0125, lambda p, w, r: mix(butch(p, w, r), mix(RAW, CLOT, .5 + w), (-p.z - .28) * 9 + w), 5)      # it ends in a cleaver, pushed up the bone
[tube('tooth', [(s * .03, 0, -.34), (s * .026, .005, -.52)], [.022, .017], 7, shade=.9) for s in (-1, 1)]; blade = [(-.012, -.42), (-.02, -.96)]
t = bmesh.new(); pr = [(-.07, -.47), (.20, -.45), (.235, -.60), (.23, -.98), (.15, -1.03), (-.085, -.99)]; lo = [t.verts.new((-.011, y, z)) for y, z in pr]; hi = [t.verts.new((.011, y, z)) for y, z in pr]; ed = 2
for v in (*lo, *hi): v.co.x *= .12 if v.co.y > .19 else 1
t.faces.new(lo[::-1]); t.faces.new(hi); [t.faces.new((lo[i], lo[(i + 1) % 6], hi[(i + 1) % 6], hi[i])) for i in range(6)]; bmesh.ops.recalc_face_normals(t, faces=t.faces); merge('iron', t, None, False)
[tube('string', ring(.052 + .004 * sin(k), .04, -.40 - k * .02, 0, 13), .007, 5) for k in range(6)]; thing('but_forer')

# ---------- the Weeper. She was waiting for somebody. Hair to her waist, a dress that was white ----------
dress = lambda p, w, r: mix(mix((.58, .55, .47), (.22, .19, .15), .35 + w * 1.4 + max(0, -p.z - .45) * 1.1), (.16, .06, .035), noise.fractal(p * 3.2 + V((4, 4, 1)), 1, 2, 4) * 4 - .5 + max(0, p.y) * .8)
for k in range(30):
    a = k / 30 * 2 * PI; f = 1 + .12 * sin(k * 2.7); l = 1.02 - .13 * abs(sin(k * 1.7)); c, s = cos(a), sin(a)
    tube(S, [(c * .10, s * .08, .05), (c * .15 * f, s * .13 * f, -.2), (c * .23 * f, s * .21 * f, -.6), (c * (.31 + .02 * sin(k)) * f, s * .29 * f, -l)], [.024, .028, .035, .022], 6)
    tube(S, [(cos(a + .1) * .10, sin(a + .1) * .08, .05), (cos(a + .1) * .15, sin(a + .1) * .13, -.2), (cos(a + .1) * .225, sin(a + .1) * .205, -.6), (cos(a + .1) * .285, sin(a + .1) * .265, -.86)], .022, 5)
flesh('wee_gown', .0135, dress, .36, .5)
tube(S, [(0, 0, -.06), (0, .01, .1), (0, -.01, .28), (0, -.03, .44)], [.10, .085, .115, .06], 12); [ball(S, (s * .145, -.02, .39), (.055, .05, .055), 2) for s in (-1, 1)]; tube(S, [(-.15, -.02, .4), (0, .03, .42), (.15, -.02, .4)], .026, 7)
for k in range(9): a = k * .7; tube(S, [(cos(a) * .10, sin(a) * .085, -.04), (cos(a + .15) * .09, .01 + sin(a + .15) * .08, .1), (cos(a) * .12, sin(a) * .1, .3)], .012, 5)
flesh('wee_torso', .0095, lambda p, w, r: mix(dress(p, w, r), mix((.62, .60, .58), BRUISE, .3 + w), (p.z - .34) * 20), .42, .5)
drown = lambda p, w, r: mix(mix((.62, .60, .58), (.34, .36, .40), .4 + w), BRUISE, (1 - min(1, r * 9)) * .8)
tube(S, [(0, -.03, -.12), (0, -.01, .02)], [.04, .045], 8); ball(S, (0, 0, .11), (.078, .098, .108), 3); ball(S, (0, .055, .05), (.052, .05, .05), 2)
for s in (-1, 1): tube(S, [(s * .01, .092, .13), (s * .035, .092, .142), (s * .066, .06, .125)], .009, 6); ball(S, (s * .05, .06, .065), (.018, .02, .02), 2)
def tears(p, w, r):
    run = max(0, 1 - abs(abs(p.x + .004 * sin(p.z * 120)) - .034) * 70) * (p.y > .03) * (p.z < .115); return mix(drown(p, w, r), (.03, .012, .012), max(run, 1.6 - V((abs(p.x) - .034, p.z - .112)).length * 40 if p.y > .04 else 0))
flesh('wee_head', .0062, tears, .5, .45)
for s in (-1, 1): ball('pit', (s * .034, .091, .110), (.021, .015, .017), 2); ball('~glowcold', (s * .034, .103, .110), .0028, 1)
for k in range(11): a = (k - 5) * .23; tooth((sin(a) * .036, .068 + cos(a) * .03, .036), (0, .12, -1), rr(.012, .022), .0042)
for k in range(150):                                                                  # hair: behind and at the sides, and some across the face
    a = rr(0, 2 * PI); fr = sin(a) > .35; x, y = cos(a) * .082, sin(a) * .098
    if fr and (abs(cos(a)) < .42 or rr() < .4): continue
    l = rr(.45, .8) if not fr else rr(.16, .42); tube('hair', [(x * .35, y * .35, .222), (x * .95, y * .95, .175), (x * 1.18, y * 1.12, .07), (x * 1.35 + rr(-.03, .03), y * 1.18 + rr(-.03, .03), .07 - l * .5), (x * 1.3 + rr(-.05, .05), y * 1.1 + rr(-.04, .04), .07 - l)], [.007, .009, .008, .006, .0008], 4)
thing('wee_head')
tube(S, [(-.05, .015, .015), (-.042, .06, -.03), (0, .085, -.042), (.042, .06, -.03), (.05, .015, .015)], [.011, .013, .016, .013, .011], 8); flesh('wee_jaw', .0055, lambda p, w, r: mix(drown(p, w, r), CLOT, .3 + w), .5, .4); [tooth((sin(a) * .036, .03 + cos(a) * .042, -.028), (0, .1, 1), rr(.012, .02), .004) for a in np.linspace(-1.1, 1.1, 10)]; thing('wee_jaw')
limb('wee_arm', .33, [.036, .032, .022, .025], .0082, drown); limb('wee_fore', .33, [.026, .024, .016, .018], .0072, lambda p, w, r: mix(drown(p, w, r), CLOT, (-p.z - .42) * 6 + w), end=lambda: hand(.33, 4, .24, .017, .0078))

# ---------- the Angler. A lamp somebody left on, and what is holding it. 0 is the floor under its middle ----------
ball(S, (0, -.25, .62), (.42, .52, .40), 3, .25, 9); ball(S, (0, .06, .66), (.40, .26, .34), 3, .1, 2); ball(S, (0, -.72, .48), (.22, .3, .2), 2, .3, 3)
UP_ = [(cos(a) * .40, .27 + .02 * sin(a * 3), .62 + sin(a) * .33) for a in np.linspace(-.12, PI + .12, 17)]; tube(S, UP_, .048, 8)
for k in range(12): a = k / 11 * PI; tube(S, [(cos(a) * .41, .26, .62 + sin(a) * .34), (cos(a) * .44, -.1, .62 + sin(a) * .40), (cos(a) * .3, -.6, .55 + sin(a) * .25)], [.018, .024, .01], 6)
for k in range(10): y = .1 - k * .11; tube(S, [(0, y, .98 - .035 * k), (rr(-.03, .03), y - .07, 1.12 - .05 * k + rr(0, .07))], [.026, .003], 6)
for k in range(5): guts((rr(-.2, .2), -.5 + rr(-.2, .2), .34), (rr(-.3, .3), -.6 + rr(-.3, .3), .06), 2, .028, .04, k)
fish = lambda p, w, r: mix(mix(mix((.17, .18, .15), (.06, .06, .055), .5 + w), (.13, .09, .11), noise.noise(p * 3) * 1.5), mix(RAW, CLOT, .5 + w), (p.y - .285) * 16 + w * .8)
flesh('ang_body', .0175, fish, .36, 1.4)
ball('pit', (0, .24, .60), (.36, .125, .30), 3)
for k in range(21): a = k / 20 * PI; tooth((cos(a) * .375, .30, .62 + sin(a) * .30), (-cos(a) * .25, .55, -.55 - sin(a) * .5), rr(.10, .26), .0125, .15)
for k in range(15): a = (k + .5) / 15 * PI; tooth((cos(a) * .31, .25, .62 + sin(a) * .24), (-cos(a) * .3, .5, -.9), rr(.06, .13), .0095, .15)
for s in (-1, 1): ball('pit', (s * .25, .23, .95), .03, 3); ball('~glowwarm', (s * .252, .258, .955), .0032, 1)
thing('ang_body')
LO_ = [(cos(a) * .40, .30 + sin(a) * .12, -.02 - sin(a) * .10) for a in np.linspace(0, PI, 15)]; tube(S, LO_, .05, 8); [tube(S, [(cos(a) * .39, .0, .0), (cos(a) * .37, .16, -.10), (cos(a) * .38, .32 + sin(a) * .1, -.02 - sin(a) * .1)], .05, 7) for a in np.linspace(.05, PI - .05, 11)]; ball(S, (0, .12, -.10), (.34, .22, .06), 2); [tube(S, [(s * .42, .02, .34), (s * .43, .06, .16), (s * .40, .12, -.02)], [.05, .06, .05], 8) for s in (-1, 1)]; [tube(S, [(s * .41, .12, .30), (s * .42, .17, .14), (s * .39, .2, -.02)], .022, 6) for s in (-1, 1)]
flesh('ang_jaw', .0155, fish, .38, 1.1)                                               # 0 is the hinge
for k in range(19): a = k / 18 * PI; tooth((cos(a) * .375, .31 + sin(a) * .11, .0 - sin(a) * .09), (-cos(a) * .2, .25, 1), rr(.10, .30), .0125, .15)
thing('ang_jaw')
tube(S, [(0, 0, 0), (.02, .02, .28), (-.02, .16, .56), (.01, .42, .72), (0, .68, .66), (0, .80, .48)], [.05, .036, .026, .02, .014, .012], 8); ball(S, (0, .80, .46), (.03, .03, .03), 2)
flesh('ang_rod', .0085, fish, .42, .6)
tube('iron', [(0, .80, .45), (0, .80, .38)], .012, 6); tube('iron', ring(.05, .05, .375, .8, 13), .008, 5); tube('iron', ring(.06, .06, .17, .8, 13), .012, 5); [tube('iron', [(cos(a) * .05, .8 + sin(a) * .05, .375), (cos(a) * .072, .8 + sin(a) * .072, .27), (cos(a) * .06, .8 + sin(a) * .06, .17)], .0045, 4) for a in np.linspace(0, 5.2, 6)]; ball('~glowwarm', (0, .80, .27), (.045, .045, .07), 3)
thing('ang_rod')
limb('ang_leg', .52, [.075, .06, .045, .05], .0115, fish); tube(S, [(0, 0, .02), (0, .04, -.3), (0, .0, -.62)], [.052, .036, .008], 8); ball(S, (0, 0, 0), .058, 2); flesh('ang_claw', .0105, fish, .42)

log('faces', sum(len(o.data.polygons) for o in OBJS)); kit.save('beasts.glb', OBJS)
