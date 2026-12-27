"""ISV deep-space vessel, 1,200 m long (120 units). Section order follows the side elevation on the blueprint."""
import bpy, math, numpy as np
from meshkit import *
PI = math.pi; TAU = 2 * PI
def pol(x, a, r): return np.array([x, r * math.cos(a), r * math.sin(a)])


def nose():
    m = MB(1); L = m.lathe
    # stepped docking / sensor face
    p = [(5.0, .001), (5.0, .32), (5.35, .42), (5.35, .62), (5.0, .70), (5.0, .92), (5.5, 1.02), (5.5, 1.25), (5.25, 1.32), (5.25, 1.62), (5.85, 1.72), (5.85, 2.0), (5.6, 2.08), (5.6, 2.42), (6.3, 2.52), (6.3, 2.85), (6.05, 2.92), (6.05, 3.2), (6.9, 3.42), (7.3, 3.46)]
    L(p, 96, ['steel', 'dark', 'steel', 'dark', 'hullb', 'dark', 'copper', 'dark', 'hullb', 'dark', 'steel', 'black', 'hullb', 'dark', 'steel', 'black', 'steel', 'hullb', 'hullb'])
    L([(4.4, .001), (4.4, .12), (5.1, .16)], 16, 'glass')
    for k in range(24): a = k / 24 * TAU; m.box(.5, .16, .16, 'steel', frame(pol(6.2, a, 2.7), (-1, 0, 0), pol(0, a, 1)))
    for k in range(12): a = (k + .5) / 12 * TAU; m.box(.34, .22, .14, 'hullb', frame(pol(5.55, a, 1.82), (-1, 0, 0), pol(0, a, 1)))
    for k in range(8): a = k / 8 * TAU; m.pipe([pol(5.4, a, 1.1), pol(5.0, a + .1, 1.35), pol(5.1, a + .2, 1.8), pol(5.8, a + .25, 2.3)], .05, 'copper')
    # ceramic whipple cone + rim
    L([(7.3, 3.46), (7.45, 3.62), (15.2, 6.62)], 128, 'tps', off=(0, 0))
    L([(15.2, 6.62), (15.2, 6.78), (15.45, 6.86), (16.3, 6.86), (16.5, 6.7), (16.5, 6.3), (16.8, 6.2), (17.2, 6.1), (17.3, 5.7), (17.0, 5.4), (16.6, 2.6), (18.6, 2.4)], 128, ['hullb', 'steel', 'hullb', 'steel', 'dark', 'dark', 'hullb', 'dark', 'dark', 'hullb', 'hullb'])
    sl = (6.62 - 3.62) / 7.75
    def cone(x, a, lift=0.): r = 3.62 + (x - 7.45) * sl + lift; return frame(pol(x, a, r), (-sl, math.cos(a), math.sin(a)), (1, sl * math.cos(a), sl * math.sin(a)))
    r = m.r
    for x, a, l, w in [(9.2, 1.9, .9, .8), (13.3, 2.6, 1., 1.), (12.6, 3.4, 1., .9), (9.6, 3.9, .7, .7), (13.4, 4.5, 1., 1.), (10.8, 5.3, .9, .8), (13, .4, 1, 1), (10, 1., .8, .8), (13.6, 1.5, 1., .9), (11.2, 2.9, .8, .7)]:
        m.window(cone(x, a), l, w, 'glass' if r.random() < .6 else 'win', (1, 0), .09)
    for _ in range(46): m.greeble(cone(r.uniform(8, 14.8), r.uniform(0, TAU)), .22, .10)
    m.greeble_cyl(15.4, 16.3, 6.84, 150, .32, .16); m.greeble_cyl(16.7, 17.2, 6.1, 60, .28, .2)
    for k in range(40): a = k / 40 * TAU; m.box(.95, .12, .12, 'steel', cyl(15.85, a, 6.84))
    # back-face ribs
    for k in range(24): a = k / 24 * TAU; m.beam(pol(17.05, a, 5.4), pol(17.6, a, 2.5), .14, .22, 'steel', (1, 0, 0))
    # sensor booms
    m.tag = 'booms'
    m.lathe([(-.6, .001), (-.6, .03), (1.5, .04), (1.5, .07), (3.4, .08), (3.4, .13), (4.6, .15)], 10, 'steel')
    for k, a in enumerate((.35, 1.35, 2.5, 3.6, 4.35, 5.5)):
        L0 = (4.6, 3.4, 5., 3.8, 4.8, 3.5)[k]; p0 = pol(6.8, a, 3.3); p1 = pol(6.8 - L0, a, 3.55); m.rod(p0, p1, .05, 'steel', 8, .018); m.box(.6, .3, .26, 'hullb', cyl(7.1, a, 3.4)); m.ball(p1, .06, 'steel', 8); m.rod(p0 + (p1 - p0) * .4 + pol(0, a, .2), p0 + (p1 - p0) * .4 - pol(0, a, .2), .02, 'steel', 6)
    return m


DISH = {}
def dish(m, base, up, face, R=1.5, mast=1.6):
    """parabolic laser/HGA dish on a gimbal mast"""
    i = len(DISH); old = m.tag; m.tag = 'command'
    base = np.asarray(base, float); up = unit(up); top = base + up * mast; m.rod(base, top, .13, 'steel', 10); m.box(.7, .7, .3, 'hullb', frame(base, up)); m.box(.5, .42, .42, 'hullb', frame(top - up * .2, up))
    for q in (-1, 1): s = unit(np.cross(up, (1, .2, .1))); m.rod(base + s * q * .3, top, .04, 'steel', 6)
    m.tag = f'dish{i}'; DISH[m.tag] = (top.tolist(), unit(face).tolist())
    M = axis_frame(top + unit(face) * .25, face); d = R * .34; n = 14; o = [(d * (i / n) ** 2, R * i / n + 1e-3) for i in range(n + 1)]
    m.lathe([(x - .05, r) for x, r in o] + [(d + .03, R + .04)] + [(x + .02, max(r - .01, 1e-3)) for x, r in o[::-1]], 48, ['hull'] * n + ['steel'] * 2 + ['quilt'] * (n), M)
    for k in range(12): a = k / 12 * TAU; m.base = M; m.pipe([pol(d * t * t - .10, a, R * t) for t in np.linspace(.15, .98, 9)], .035, 'steel', 6); m.base = np.eye(4)
    m.base = M; f = R * .95
    for k in range(3): a = k / 3 * TAU + .4; m.rod(pol(d * .55, a, R * .72), (f, 0, 0), .022, 'steel', 6)
    m.lathe([(f - .12, .001), (f - .12, .16), (f + .1, .10), (f + .1, .001)], 14, 'hullb'); m.lathe([(-.3, .001), (-.3, .28), (0, .34)], 16, 'dark'); m.base = np.eye(4); m.tag = old


def command():
    m = MB(2); r = m.r
    # adapter with struts and spheres
    m.lathe([(17.4, 2.3), (18.2, 2.3), (18.2, 1.9), (20.4, 1.9)], 48, ['hullb', 'dark', 'hullb'])
    for k in range(12):
        a = k / 12 * TAU; m.beam(pol(17.3, a, 3.6), pol(20.3, a + TAU / 24, 3.0), .16, .16, 'steel'); m.beam(pol(17.3, a, 3.6), pol(20.3, a - TAU / 24, 3.0), .16, .16, 'steel')
    for k in range(6): a = (k + .5) / 6 * TAU; m.ball(pol(19, a, 2.45), .52, 'silver' if k % 2 else 'gold', 24)
    # octagonal command block
    o = PI / 8; oct = lambda pr, mt: m.lathe(pr, 8, mt, a0=o, a1=o + TAU)
    oct([(20.2, 2.4), (20.2, 3.5), (20.6, 3.9), (22.6, 3.9), (22.6, 3.72), (22.85, 3.72), (22.85, 3.9), (26.3, 3.9), (26.3, 3.72), (26.55, 3.72), (26.55, 3.9), (28.0, 3.9), (28.7, 3.2), (28.7, 2.3)], ['hullb', 'hullb', 'hull', 'dark', 'dark', 'dark', 'hull', 'dark', 'copper', 'dark', 'hull', 'hullb', 'dark'])
    ap = 3.9 * math.cos(PI / 8)
    for k in range(8):
        a = k * PI / 4; top = k == 2
        for _ in range(26): m.greeble(frame(pol(r.uniform(20.9, 27.8), a, ap) + unit([0, -math.sin(a), math.cos(a)]) * r.uniform(-1.15, 1.15), pol(0, a, 1)), .38, .34)
        M = frame(pol(24.6, a, ap), pol(0, a, 1)); m.box(3., 2.1, .16, 'hull', M)
        if k % 2: # cupola windows
            for u in (-.62, .62): T = np.eye(4); T[:3, 3] = (u, 0, .16); m.window(M @ T, 1.0, 1.15, 'win', (1, 1), .12)
        elif k in (0, 4): pass
        else:
            for u in (-.8, .1, .9): T = np.eye(4); T[:3, 3] = (u, .1, .16); m.window(M @ T, .55, .7, 'win', (0, 0), .08)
        m.rod(pol(20.8, a + PI / 8, 3.95), pol(27.9, a + PI / 8, 3.95), .06, 'steel', 8)
        m.window(frame(pol(21.6, a, ap), pol(0, a, 1)), .7, .32, 'win', (1, 0), .08)
    # side pods (small docked modules) port and starboard
    m.tag = 'pods'
    for s in (-1, 1):
        m.base = axis_frame((24.2, s * 3.7, -.6), (-.42, s, -.12))
        m.lathe([(0, .9), (.5, .9), (.6, 1.15), (1.0, 1.25), (1.0, 1.32), (1.2, 1.32), (1.2, 1.25), (2.2, 1.25), (2.2, 1.3), (2.75, 1.3), (2.75, 1.25), (3.6, 1.25), (4.0, .95), (4.0, .72), (4.35, .72), (4.35, .55), (4.1, .5), (4.1, .001)], 48,
                ['hullb', 'dark', 'hull', 'steel', 'steel', 'steel', 'hull', 'copper', 'gold', 'copper', 'hull', 'hullb', 'dark', 'steel', 'steel', 'dark', 'black'])
        m.greeble_cyl(1.3, 3.5, 1.25, 44, .22, .16)
        for a in (0.3, 1.2, 2.2, 3.6, 5): m.window(cyl(3.2, a, 1.25), .3, .3, 'win', (0, 0), .05)
        m.base = np.eye(4)
    m.tag = 'command'; DISH.clear()
    dish(m, (21.4, 0, ap), (0, 0, 1), (-.75, -.55, .35), 1.75, 2.0); dish(m, (21.6, -.5, -ap), (0, -.1, -1), (-.8, -.5, -.3), 1.35, 1.7)
    dish(m, (27.2, 1.0, ap), (.2, .25, 1), (.3, .6, .75), .85, 1.1); dish(m, (27, ap, 1.), (0, 1, .4), (-.2, .9, .4), .95, 1.2)
    # docked cupola turret on top
    m.lathe([(0, 1.), (.5, 1.), (.7, .8), (.7, .001)], 24, ['hullb', 'steel', 'dark'], axis_frame((25.2, 0, ap + .1), (0, 0, 1), (1, 0, 0)))
    for k in range(5): m.greeble(frame((23 + k * .9, r.uniform(-1, 1), ap + .15), (0, 0, 1)), .6, .7)
    # neck, hubs' static core and aft adapter
    m.tag = 'tunnel'
    m.lathe([(28.6, 2.2), (29.2, 2.2), (29.2, 2.45), (29.6, 2.5), (31.4, 2.5), (31.4, 2.3), (31.7, 2.3), (31.7, 2.6), (32.6, 2.75), (32.6, 2.1), (53.5, 2.1)], 64, ['dark', 'steel', 'hullb', 'hull', 'dark', 'copper', 'steel', 'hullb', 'dark', 'hullb'])
    m.lathe([(38.4, 2.1), (38.4, 2.55), (38.7, 2.62), (40.0, 2.62), (40.0, 2.45), (40.7, 2.45), (40.7, 2.62), (42.0, 2.62), (42.3, 2.55), (42.3, 2.1)], 64, ['dark', 'steel', 'hull', 'copper', 'gold', 'copper', 'hull', 'steel', 'dark'])
    for x in (30.5, 39.4, 41.4):
        for k in range(14): m.window(cyl(x, k / 14 * TAU, 2.5 if x < 32 else 2.62), .62, .5, 'win', (0, 0), .07)
    m.greeble_cyl(29.7, 31.2, 2.5, 70, .26, .2); m.greeble_cyl(38.8, 42, 2.62, 90, .26, .2); m.pipes_cyl(29.3, 32.4, 2.6, 14, .06); m.pipes_cyl(38.5, 42.2, 2.66, 14, .06)
    m.tag = 'node'
    m.lathe([(48.6, 2.1), (48.6, 2.7), (49.0, 2.85), (50.0, 3.3), (52.6, 3.3), (52.6, 3.12), (52.95, 3.12), (52.95, 3.45), (53.6, 3.45), (54.0, 3.1), (54.0, .5)], 64, ['dark', 'steel', 'hull', 'hull', 'dark', 'copper', 'dark', 'hullb', 'steel', 'dark'])
    m.greeble_cyl(50.1, 52.5, 3.3, 150, .34, .26); m.greeble_cyl(53.0, 53.6, 3.45, 60, .26, .2)
    for k in range(18): m.window(cyl(51.3, (k + .5) / 18 * TAU, 3.3), .5, .42, 'win', (0, 0), .08)
    return m


def ring(seed):
    """centrifuge torus R=125 m, 36 pressurised sections, hub at local x=0"""
    m = MB(seed); r = m.r; N = 36; ro, ri, hw = 12.5, 10.05, 1.5
    # cross-section: chamfered with a recessed utility trench round the rim
    P = [(-1.25, ro), (-.62, ro), (-.62, ro - .28), (.62, ro - .28), (.62, ro), (1.25, ro), (hw, ro - .28), (hw, ri + .28), (1.25, ri), (-1.25, ri), (-hw, ri + .28), (-hw, ro - .28)]
    mt = ['hull', 'dark', 'hullb', 'dark', 'hull', 'hullb', 'hull', 'hullb', 'hull', 'hullb', 'hull', 'hullb']
    for i in range(N): # flat-ish sections, each with its own panel offset
        a0, a1 = i / N * TAU, (i + 1) / N * TAU; m.lathe(P, 3, mt, a0=a0, a1=a1, closed=True)
        d = .055; Q = [(x * (1 + d / hw), rr + (d if rr > 11.3 else -d)) for x, rr in P]
        g = .011 if i % 3 else .02; m.lathe(Q, 1, 'steel' if i % 3 else 'hullb', a0=a0 - g, a1=a0 + g, closed=True, caps=True)
        ac = (a0 + a1) / 2
        for sx in (-1, 1): # side faces
            def side(a, rr, lift=0.): return frame(pol(sx * (hw + lift), a, rr), (sx, 0, 0), pol(0, a + PI / 2, 1))
            q = r.random()
            if q < .42:
                k = int(r.integers(1, 3))
                for j in range(k): m.window(side(ac + (j - (k - 1) / 2) * .045, 11.45 + r.choice([0, .0, .3])), .40, .62, 'win' if r.random() < .93 else 'win_cool', (0, 1), .07)
            elif q < .84: m.box(1.35, .9, .10, 'hull', side(ac, 11.35)); m.box(.55, .4, .12, 'hullb', side(ac + .02, 11.35, .08))
            else:
                for j in range(5): m.box(.16, 1.0, .12, 'steel', side(ac + (j - 2) * .022, 11.3))
            for _ in range(5): m.greeble(side(ac + r.uniform(-.075, .075), r.uniform(10.5, 12.1)), .20, .12)
        for _ in range(20): m.greeble(cyl(r.uniform(-.5, .5), ac + r.uniform(-.08, .08), ro - .28), .27, .26)       # trench
        for _ in range(9): m.greeble(cyl(r.choice([-1, 1]) * r.uniform(.72, 1.15), ac + r.uniform(-.08, .08), ro), .19, .10)
        def inner(x, a): return frame(pol(x, a, ri), pol(0, a, -1))
        for x in (-.62, .62):
            if r.random() < .3: m.window(inner(x, ac + r.uniform(-.03, .03)), .5, .8, 'win', (0, 1), .06)
        for _ in range(8): m.greeble(inner(r.uniform(-1.1, 1.1), ac + r.uniform(-.08, .08)), .24, .16)
    for x, rr in ((-.5, ro - .16), (.5, ro - .16), (-1.1, ri - .06), (1.1, ri - .06)): m.torus(x, rr, .055, 'copper' if rr > 11 else 'steel', seg=144, ts=6)
    # hub
    m.lathe([(-2.35, 2.12), (-2.35, 2.75), (-2.05, 2.95), (-1.7, 2.95), (-1.7, 3.35), (-1.45, 3.5), (1.45, 3.5), (1.7, 3.35), (1.7, 2.95), (2.05, 2.95), (2.35, 2.75), (2.35, 2.12)], 72, ['dark', 'steel', 'copper', 'dark', 'hullb', 'hull', 'hullb', 'dark', 'copper', 'steel', 'dark'])
    m.greeble_cyl(-1.4, 1.4, 3.5, 150, .3, .24); m.greeble_cyl(-2.0, -1.75, 2.95, 40, .2, .2); m.greeble_cyl(1.75, 2.0, 2.95, 40, .2, .2)
    for k in range(36): m.box(.2, .16, .16, 'steel', cyl(-1.9, k / 36 * TAU, 2.95)); m.box(.2, .16, .16, 'steel', cyl(1.9, k / 36 * TAU, 2.95))
    # four pressurised spokes with elevator shafts
    for k in range(4):
        a = k * PI / 2 + PI / 4; m.base = axis_frame((0, 0, 0), pol(0, a, 1), (1, 0, 0))
        m.lathe([(3.2, 1.45), (3.75, 1.4), (4.1, 1.0), (4.1, .84), (5.2, .84), (5.2, .93), (5.45, .93), (5.45, .84), (6.7, .84), (6.7, .93), (6.95, .93), (6.95, .84), (8.2, .84), (8.2, .93), (8.45, .93), (8.45, .84), (9.2, .84), (9.4, 1.1), (10.2, 1.25)], 32,
                ['hullb', 'hull', 'steel', 'hull', 'steel', 'copper', 'steel', 'hull', 'steel', 'copper', 'steel', 'hull', 'steel', 'copper', 'steel', 'hull', 'hullb', 'hullb'])
        m.greeble_cyl(4.2, 9.1, .84, 85, .24, .18); m.pipes_cyl(3.8, 9.4, .9, 8, .06)
        for x in (4.7, 6.1, 7.6): m.window(cyl(x, 0, .84), .42, .3, 'win', (0, 0), .06); m.window(cyl(x, PI, .84), .42, .3, 'win', (0, 0), .06)
        for s in (-1, 1): m.rod((3.4, s * 1.0, 1.), (9.9, s * .75, .8), .05, 'steel', 6); m.rod((3.4, s * 1.0, -1.), (9.9, s * .75, -.8), .05, 'steel', 6)
        m.base = np.eye(4)
    for k in range(4): a = k * PI / 2; m.box(.16, .16, .12, 'lamp', cyl(0, a, ro + .02)); m.box(.4, .4, .1, 'dark', cyl(0, a, ro - .08))
    return m


def tank(m, x0, L, a, R, r, mat, strap='steel'):
    """puffy strapped propellant tank on cradle struts, tied back to the truss longerons"""
    c = pol(0, a, R); m.base = axis_frame((x0, c[1], c[2]), (1, 0, 0), pol(0, a, 1)); e = r * .82; n = 4; cap = [(e * (1 - math.cos(t)), max(r * math.sin(t), .02)) for t in np.linspace(0, PI / 2, 12)]
    xs = np.linspace(e, L - e, 34); mid = [(x, r * (1 + .010 * abs(math.sin(PI * n * (x - e) / (L - 2 * e))) ** .5)) for x in xs[1:-1]]
    m.lathe(cap + mid + [(L - x, q) for x, q in cap[::-1]], 56, mat)
    for i in range(n + 1):
        x = e + (L - 2 * e) * i / n; m.lathe([(x - .09, r - .02), (x - .09, r + .055), (x + .09, r + .055), (x + .09, r - .02)], 56, strap)
        for q in range(4): m.box(.3, .34, .12, 'steel', cyl(x, q * PI / 2 + PI / 4, r + .03))
    for q in range(8): # longitudinal straps
        t = q / 8 * TAU; m.box(L - 2 * e, .07, .035, strap, cyl(L / 2, t, r + .015))
    for s, x in ((-1, 0), (1, L)): m.lathe([(0, .55), (.16, .55), (.16, .3), (.5, .3), (.5, .4), (.62, .4), (.62, .001)][::1], 20, ['steel', 'steel', 'dark', 'steel', 'steel', 'steel'], axis_frame((x - s * .08, 0, 0), (s, 0, 0)))
    m.pipe([(-.4, 0, 0), (-.55, 0, -.6), (-.5, 0, -1.4), (-.2, 0, -(R - 1.6))], .09, 'copper'); m.pipe([(L + .4, 0, 0), (L + .55, 0, -.6), (L + .5, 0, -1.4), (L + .2, 0, -(R - 1.6))], .09, 'steel')
    for x in (e, L - e):
        for s in (-1, 1): m.beam((x, s * r * .72, -r * .72), (x + .5, s * 1.55, -(R - 1.75)), .13, .13, 'steel'); m.beam((x, s * r * .72, -r * .72), (x - .5, s * 1.55, -(R - 1.75)), .13, .13, 'steel')
    m.base = np.eye(4)


LAND = {}
def lander(m, o, up):
    m.base = axis_frame(o, up, (1, 0, 0)); L = m.lathe
    L([(0, .001), (0, .62), (.08, .72), (.55, .72), (.62, .6), (.62, .001)], 8, ['gold', 'gold', 'gold', 'gold', 'dark']); L([(.62, .42), (1.0, .46), (1.25, .3), (1.25, .2), (1.4, .2), (1.4, .001)], 10, ['hull', 'hull', 'hullb', 'steel', 'dark']); L([(-.02, .12), (-.3, .26), (-.3, .22), (-.02, .08)], 16, 'nozzle')
    for k in range(4):
        a = k * PI / 2; m.rod(pol(.45, a, .7), pol(-.45, a, 1.15), .035, 'steel', 6); m.rod(pol(.1, a + .4, .68), pol(-.25, a, 1.03), .025, 'steel', 6); m.rod(pol(.1, a - .4, .68), pol(-.25, a, 1.03), .025, 'steel', 6); L([(-.5, .001), (-.5, .17), (-.45, .17), (-.43, .04)], 12, 'steel', np.array([[1, 0, 0, 0], [0, 1, 0, 1.15 * math.cos(a)], [0, 0, 1, 1.15 * math.sin(a)], [0, 0, 0, 1.]]))
    m.greeble_cyl(.12, .5, .7, 16, .16, .1); m.window(cyl(.82, 0, .43), .22, .22, 'win', (0, 0), .03); m.window(cyl(.82, 2.4, .43), .22, .22, 'win', (0, 0), .03); m.base = np.eye(4)


def spine():
    m = MB(5); r = m.r; h = 1.7
    m.truss(53.6, 98.2, h, 16, .26, diag=.13)
    # keel core, inner tanks, cable trays, walkways
    m.lathe([(53.8, .55), (98, .55)], 20, 'hullb');
    for x in np.arange(57, 80, 3.35): m.ball((x, 0, 0), 1.28, 'gold', 28); m.lathe([(x - .07, 1.27), (x - .07, 1.33), (x + .07, 1.33), (x + .07, 1.27)], 32, 'steel')
    for x in np.arange(83, 97, 2.2): m.lathe([(x, .55), (x, .9), (x + 1.2, .9), (x + 1.2, .55)], 20, ['steel', 'silver', 'steel'])
    for k in range(34):
        a = r.uniform(0, TAU); q = r.uniform(1.05, 1.5); xs = np.linspace(53.8, 98, 36); ph = r.uniform(0, 6, 3); y = q * math.cos(a) + .10 * np.sin(xs * .9 + ph[0]) + .06 * np.sin(xs * 2.3 + ph[1]); z = q * math.sin(a) + .10 * np.cos(xs * .8 + ph[2])
        m.pipe(np.stack([xs, y.clip(-1.5, 1.5), z.clip(-1.5, 1.5)], 1), r.uniform(.03, .075), r.choice(['cable', 'cable', 'cable', 'copper', 'hullb']), 6)
    for y, z in ((1.7, 1.7), (-1.7, 1.7), (1.7, -1.7), (-1.7, -1.7)):
        for q in (.24, -.24): m.rod((54, y + q * .6, z + math.copysign(.24, z)), (98, y + q * .6, z + math.copysign(.24, z)), .05, 'copper' if q > 0 else 'steel', 6)
    for f in range(4): # equipment boxes on nodes
        a = f * PI / 2
        for _ in range(44): m.greeble(frame(pol(r.uniform(54.5, 97.5), a, h + .1) + unit([0, -math.sin(a), math.cos(a)]) * r.uniform(-1.5, 1.5), pol(0, a, 1)), .40, .35)
    # propellant: 4 rows x 3 (blueprint), gold MLI and white blanket mixed as in the scene art
    Lk = 7.4; X = [56.0, 64.1, 72.2]; pat = {PI / 2: ('gold', 'quilt', 'gold'), PI: ('quilt', 'gold', 'quilt'), 0: ('quilt', 'gold', 'quilt'), -PI / 2: ('gold', 'gold', 'quilt')}
    for a, ms in pat.items():
        for x, t in zip(X, ms): m.tag = f'tank{sum(str(q).startswith("tank") for q in dict.fromkeys(m.T))}'; tank(m, x, Lk, a, 4.05, 2.0, t, 'steel' if t == 'gold' else 'copper')
    # slim helium-3 bottles in the diagonals of the upper side
    m.tag = 'bottles'
    for a in (PI / 4, 3 * PI / 4):
        for x in (57., 61.4, 65.8, 70.2, 74.6):
            m.lathe([(x, .02), (x + .1, .3), (x + .45, .55), (x + 3.4, .55), (x + 3.75, .3), (x + 3.85, .02)], 24, 'silver' if x > 65 else 'hullb', np.array([[1, 0, 0, 0], [0, 1, 0, 3.35 * math.cos(a)], [0, 0, 1, 3.35 * math.sin(a)], [0, 0, 0, 1.]]))
            for q in (.8, 3.): m.beam(pol(x + q, a, 2.4), pol(x + q, a, 3.), .16, .5, 'steel')
    for a in (-PI / 4, -3 * PI / 4): # exploration landers in clamps
        for x in (60., 67.5, 75.):
            m.tag = None; c = pol(x, a, 3.0); m.box(1.5, 1.5, .3, 'hullb', frame(pol(x, a, 2.4), pol(0, a, 1)))
            for s in (-1, 1): m.beam(pol(x + s * .6, a, 2.6), pol(x + s * .75, a, 3.5), .12, .2, 'orange')
            m.tag = f'lander{sum(str(q).startswith("lander") for q in dict.fromkeys(m.T))}'; LAND[m.tag] = (pol(x, a, 4.4).tolist(), pol(0, a, 1).tolist()); lander(m, pol(x, a, 4.4), pol(0, a, -1))
    # crew / airlock modules docked to the aft adapter
    for a, s in ((PI, 1.), (0, 1.)):
        m.tag = 'airlock0' if a else 'airlock1'
        m.base = axis_frame(pol(51.4, a, 3.0), pol(-.1, a, 1), (1, 0, 0))
        m.lathe([(0, 1.1), (.7, 1.1), (.8, 1.45), (1.2, 1.75), (1.2, 1.84), (1.45, 1.84), (1.45, 1.75), (2.5, 1.75), (2.5, 1.84), (2.7, 1.84), (2.7, 1.78), (3.9, 1.78), (3.9, 1.84), (4.1, 1.84), (4.1, 1.75), (5.4, 1.75), (5.4, 1.84), (5.65, 1.84), (5.65, 1.7), (6.2, 1.25), (6.2, .95), (6.7, .95), (6.7, .72), (6.45, .68), (6.45, .001)], 56,
                ['hullb', 'dark', 'hull', 'steel', 'steel', 'steel', 'hull', 'steel', 'copper', 'steel', 'gold', 'steel', 'copper', 'steel', 'hull', 'steel', 'steel', 'steel', 'hullb', 'dark', 'steel', 'steel', 'dark', 'black'])
        m.greeble_cyl(1.5, 2.4, 1.75, 50, .26, .2); m.greeble_cyl(4.2, 5.3, 1.75, 60, .28, .22); m.greeble_cyl(6.2, 6.6, .95, 20, .2, .2)
        for q in range(7): m.window(cyl(4.75, q / 7 * TAU + .2, 1.75), .42, .42, 'win', (0, 0), .06)
        for q in range(4): t = q * PI / 2 + .6; m.lathe([(0, .10), (.35, .2), (.35, .17), (0, .07)], 12, 'nozzle_in', axis_frame(pol(5.55, t, 2.0), pol(.4, t, 1))); m.box(.5, .4, .3, 'hullb', cyl(5.5, t, 1.8))
        m.box(.2, .2, .2, 'lamp_red' if a else 'lamp_green', cyl(5.9, 1.57, 1.55)); m.base = np.eye(4)
    # observation tower aft-dorsal
    m.tag = 'tower'
    m.base = axis_frame((95.6, 0, 1.7), (0, 0, 1), (1, 0, 0)); m.lathe([(0, 1.1), (2.2, 1.1), (2.2, 1.25), (2.5, 1.25), (2.5, .9), (3.6, .9), (3.8, .7), (3.8, .001)], 32, ['hull', 'steel', 'steel', 'steel', 'hull', 'hullb', 'dark']); m.greeble_cyl(.2, 3.4, 1.05, 70, .26, .2)
    for q in range(8): m.window(cyl(3.05, q / 8 * TAU, .9), .4, .34, 'win', (0, 0), .06)
    for y in (-.6, 0, .6): m.rod((3.7, y, 0), (5.2, y, 0), .045, 'steel', 6); m.box(.5, .35, .35, 'dark', frame((5.2, y, 0), (1, 0, 0)))
    m.base = np.eye(4)
    return m


def vanes():
    """vertical thermal radiators (dark ribbed carbon, blueprint section 4): 4 up, 4 down"""
    m = MB(6)
    for s in (-1, 1):
        for x in (83.1, 86.2, 89.3, 92.4) :
            H = 7.0; z0 = 2.6; w = 2.55; y = 0
            for q, (mat) in ((1, 'radiator'), (-1, 'radiator')):
                V = [(x - w / 2, q * .07, s * z0), (x + w / 2, q * .07, s * z0), (x + w / 2, q * .07, s * (z0 + H)), (x - w / 2, q * .07, s * (z0 + H))]; f = (0, 1, 2, 3) if (q * s) < 0 else (3, 2, 1, 0); uv = [(0, 0), (w, 0), (w, H), (0, H)]
                m.add(V, [f], np.array([[uv[i] for i in f]], float) + (x, 0), mat)
            for dx in (-w / 2, w / 2): m.beam((x + dx, 0, s * z0), (x + dx, 0, s * (z0 + H)), .13, .2, 'steel')
            for k in range(5): m.beam((x - w / 2, 0, s * (z0 + H * k / 4)), (x + w / 2, 0, s * (z0 + H * k / 4)), .12, .22, 'steel')
            for q in (-.13, .13): m.rod((x - .35, q, s * 1.8), (x - .35, q, s * (z0 + H)), .055, 'copper', 6); m.rod((x + .35, q, s * 1.8), (x + .35, q, s * (z0 + H)), .055, 'copper', 6)
            m.box(1.3, .8, .7, 'hullb', frame((x, 0, s * 1.75), (0, 0, s))); m.rod((x - .8, 0, s * 2.5), (x + .8, 0, s * 2.5), .2, 'steel', 14); m.box(w, .06, .05, 'hot', frame((x, 0, s * (z0 + .02)), (0, 0, s)))
    return m


def wing():
    """large deployable wing along +Y (origin at root hinge): box-truss mast + two pleated blankets, solar cells on the back"""
    m = MB(7); r = m.r; L = 30.; y0 = 2.4; hw = .55; cw = 4.0; nx, ny = 24, 180
    m.base = axis_frame((0, 0, 0), (0, 1, 0)); m.truss(0, y0 + L + .3, .34, 34, .1, diag=.055, gusset=False); m.base = np.eye(4)
    m.rod((0, 0, 0), (0, y0 + L, 0), .12, 'copper', 8)
    for s in (-1, 1):
        u = np.linspace(0, 1, nx + 1); v = np.linspace(0, 1, ny + 1); UU, VV = np.meshgrid(u, v, indexing='ij')
        X = s * (hw + UU * cw); Y = y0 + VV * L
        Z = .10 * np.sin(VV * PI * 22 * .5) * np.sin(UU * PI) + .16 * np.sin(VV * 9 + s) * UU + .06 * np.sin(UU * 7 + VV * 23)
        i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); i, j = i.ravel(), j.ravel(); w = ny + 1; q = np.stack([i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1], -1)
        if s < 0: q = q[:, ::-1]
        uv = np.stack([UU * cw, VV * L], -1).reshape(-1, 2); P = np.stack([X, Y, Z], -1).reshape(-1, 3); m.add(P, q, uv[q] + (0, 0), 'wing'); P2 = P - (0, 0, .045); m.add(P2, q[:, ::-1], uv[q[:, ::-1]] * (.94), 'solar')
        def zz(uu, vv): return .10 * math.sin(vv * PI * 11) * math.sin(uu * PI) + .16 * math.sin(vv * 9 + s) * uu + .06 * math.sin(uu * 7 + vv * 23)
        for uu in (0, 1.): m.pipe([(s * (hw + uu * cw), y0 + t * L, zz(uu, t)) for t in np.linspace(0, 1, 60)], .06, 'copper', 6)
        for uu in (1 / 3, 2 / 3): m.pipe([(s * (hw + uu * cw), y0 + t * L, zz(uu, t) + .03) for t in np.linspace(0, 1, 60)], .035, 'orange', 6)
        for k in range(12):
            t = k / 11; m.pipe([(s * (hw + uu * cw), y0 + t * L, zz(uu, t) - .02) for uu in np.linspace(0, 1, 10)], .065, 'steel' if k % 11 else 'dark', 6)
            m.beam((0, y0 + t * L, .3), (s * hw, y0 + t * L, 0), .07, .07, 'steel')
        for yy in (y0 - .16, y0 + L + .16):
            m.beam((s * hw * .5, yy, 0), (s * (hw + cw + .1), yy, 0), .22, .2, 'dark'); m.beam((s * hw, yy, .13), (s * (hw + cw), yy, .13), .07, .05, 'hot')
            for k in range(7): m.box(.3, .3, .3, 'hullb', frame((s * (hw + cw * (k + .5) / 7), yy, -.1), (0, 0, -1)))
    m.box(1.6, 1.6, 1.3, 'hullb', frame((0, .5, -.65), (0, 0, 1))); m.lathe([(-1.2, .55), (1.2, .55)], 20, 'steel', axis_frame((0, 1.5, 0), (1, 0, 0))); m.box(1.1, .8, .9, 'hullb', frame((0, y0 + L + .4, -.45), (0, 0, 1)))
    for _ in range(18): m.greeble(frame((r.uniform(-.8, .8), r.uniform(-.2, 1.3), .65), (0, 0, 1)), .3, .3)
    m.box(.16, .16, .16, 'lamp_red', frame((0, y0 + L + .9, .3), (0, 0, 1)))
    return m


def conduit():
    m = MB(8); r = m.r
    m.lathe([(97.6, .8), (97.6, 2.9), (98.0, 3.15), (99.0, 3.15), (99.0, 2.85), (102.4, 2.85), (102.4, 3.2), (103.4, 3.3), (103.8, 3.3), (104.2, 2.9), (104.2, 1.2), (106, 1.2)], 64, ['dark', 'steel', 'hull', 'dark', 'hullb', 'dark', 'hull', 'steel', 'hullb', 'dark', 'dark'])
    for k in range(12):
        a = k / 12 * TAU; m.box(3.1, .85, .22, 'orange' if k % 2 else 'hull', cyl(100.7, a, 2.83)); m.rod(pol(98.8, a + .26, 3.08), pol(102.6, a + .26, 3.08), .09, 'copper', 8); m.box(.7, .3, .25, 'steel', cyl(103.0, a, 3.24))
    m.greeble_cyl(98.1, 98.9, 3.15, 70, .3, .24); m.greeble_cyl(102.5, 103.7, 3.25, 90, .3, .26); m.greeble_cyl(99.2, 102.2, 3.02, 60, .24, .16)
    # thrust frame
    for k in range(6):
        a = k * PI / 3 + PI / 6; c = pol(106.4, a, 4.75)
        for t, q in ((-.2, .9), (.2, .9), (0, -.9)): m.beam(pol(103.6, a + t, 3.0), c + unit([0, -math.sin(a), math.cos(a)]) * math.copysign(.9, t) * (t != 0) - pol(0, a, .9) * (t == 0), .24, .24, 'steel')
        m.beam(pol(107.6, a, 1.6), pol(107.6, a, 3.2), .5, .35, 'steel', (1, 0, 0)); m.beam(pol(110.6, a, 1.7), pol(110.6, a, 3.1), .4, .3, 'steel', (1, 0, 0))
        b = a + PI / 3; m.beam(pol(107.6, a, 4.75) + unit(pol(0, b, 1) - pol(0, a, 1)) * 1.7, pol(107.6, b, 4.75) - unit(pol(0, b, 1) - pol(0, a, 1)) * 1.7, .3, .4, 'steel', (1, 0, 0))
        m.pipe([pol(103.2, a + .12, 3.2), pol(104.4, a + .1, 3.7), pol(105.4, a + .05, 4.2), pol(106.2, a, 4.4)], .16, 'copper', 10); m.pipe([pol(103.2, a - .14, 3.2), pol(104.4, a - .12, 3.8), pol(105.4, a - .1, 4.5), pol(106.2, a - .06, 5.)], .11, 'cable', 8)
    # RCS quads
    for k in range(4):
        a = k * PI / 2 + PI / 4; M = cyl(98.5, a, 3.15); m.box(1.1, .9, .9, 'hullb', M)
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)):
            D = M[:3, :3] @ np.array(d, float); o = M[:3, 3] + M[:3, 2] * .55 + D * .5; m.lathe([(0, .10), (.45, .24), (.45, .2), (0, .07)], 14, 'nozzle_in', axis_frame(o, D, M[:3, 2]))
    return m


def engine():
    """magnetic-confinement fusion engine, local x 0..14.5"""
    m = MB(9); r = m.r; L = m.lathe
    L([(0, .001), (0, .6), (.35, .75), (.45, 1.05), (.9, 1.45), (1.5, 1.7), (2.0, 1.75), (2.0, 1.86), (2.3, 1.86), (2.3, 1.75), (3.9, 1.75), (3.9, 1.6), (6.5, 1.6), (6.5, 1.8), (6.8, 1.86), (7.2, 1.8), (7.7, 1.45), (8.0, 1.0), (8.6, .82)], 56,
      ['dark', 'steel', 'steel', 'hull', 'hull', 'hull', 'steel', 'orange', 'steel', 'hull', 'dark', 'orange', 'steel', 'steel', 'hullb', 'hullb', 'dark', 'dark'])
    for k in range(9): m.torus(4.15 + k * .27, 1.66, .115, 'copper', seg=56, ts=8)                       # confinement coils
    for k in range(6): a = k / 6 * TAU; m.box(2.9, .42, .34, 'steel', cyl(5.2, a, 1.68)); m.box(1.6, .26, .16, 'hullb', cyl(5.2, a, 2.0))
    m.greeble_cyl(2.4, 3.8, 1.75, 60, .28, .2); m.greeble_cyl(1.2, 1.9, 1.62, 26, .24, .16); m.greeble_cyl(6.6, 7.2, 1.82, 40, .24, .18)
    for k in range(10): # cooling manifold loops at the throat
        a = k / 10 * TAU; m.pipe([pol(7.0, a, 1.85), pol(7.4, a, 2.05), pol(8.0, a + .05, 1.8), pol(8.6, a + .1, 1.35), pol(9.1, a + .12, 1.12)], .075, 'copper' if k % 2 else 'steel', 8)
    m.torus(8.05, 1.3, .13, 'copper', seg=48); m.torus(8.7, 1.05, .11, 'steel', seg=48); m.torus(9.15, 1.08, .09, 'copper', seg=48)
    n = 26; T = np.linspace(0, 1, n); bx = 8.6 + 5.9 * T; br = .82 + 1.23 * (1 - (1 - T) ** 1.9)
    L([(x, q) for x, q in zip(bx, br)] + [(bx[-1], br[-1] - .06)] + [(x, q - .06) for x, q in zip(bx[::-1], br[::-1])][1:], 72, ['nozzle'] * (n - 1) + ['steel'] + ['nozzle_in'] * (n - 1))
    for t in (.12, .3, .5, .7, .88, .985): i = t * (n - 1); q = float(np.interp(i, range(n), br)); x = float(np.interp(i, range(n), bx)); L([(x - .05, q - .01), (x - .05, q + .05), (x + .05, q + .055), (x + .05, q)], 72, 'nozzle')
    L([(9.0, .85), (9.05, .001)], 32, 'throat')
    return m


def shuttle():
    """100 m transport shuttle (blueprint footer): x nose 0 .. 10 tail, z up"""
    m = MB(12); S = [(0, .06, .05, -.30), (.25, .30, .24, -.24), (.7, .56, .46, -.14), (1.3, .74, .68, 0), (2.0, .82, .86, .08), (2.8, .86, .90, .10), (7.6, .86, .90, .10), (8.6, .84, .88, .12), (9.1, .72, .78, .14)]
    k = 40; A = np.linspace(0, TAU, k + 1)[:-1]; ring_ = []
    for x, w, h, z in S:
        c, s = np.cos(A), np.sin(A); e = .72; ring_.append(np.stack([np.full(k, x), w * np.sign(c) * abs(c) ** e, z + h * np.sign(s) * abs(s) ** e * np.where(s < 0, .72, 1)], 1))
    V = np.concatenate(ring_); F = []; UV = []; M = []
    for i in range(len(S) - 1):
        for j in range(k):
            j2 = (j + 1) % k; F.append((i * k + j, i * k + j2, (i + 1) * k + j2, (i + 1) * k + j)); u0, u1 = j * .14, (j + 1) * .14; UV.append([(u0, S[i][0]), (u1, S[i][0]), (u1, S[i + 1][0]), (u0, S[i + 1][0])]); M.append('dark' if math.sin((A[j] + .08)) < -.25 or i < 1 else 'quilt')
    m.add(V, F, np.array(UV, float) * 2.2, M); m.add(ring_[-1], [tuple(range(k))], np.zeros((1, k, 2)), 'dark')
    def slab(P, t, mat, mb, ax=2): # thin prism from polygon
        P = np.array(P, float); d = np.zeros(3); d[ax] = t / 2; n = len(P); q = np.array([list(range(n))]); a = P[:, [0, 1 if ax == 2 else 2]] * 2
        m.add(P + d, q, a[q], mat); m.add(P - d, q[:, ::-1], a[q[:, ::-1]], mb); m.add(np.concatenate([P + d, P - d]), [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], np.zeros((n, 4, 2)), 'dark')
    for s in (-1, 1):
        w = [(3.2, s * .75, -.42), (6.2, s * 1.35, -.42), (8.2, s * 3.1, -.36), (9.0, s * 3.1, -.36), (9.0, s * .75, -.42)]; slab(w if s > 0 else w[::-1], .16, 'quilt', 'dark'); m.lathe([(7.7, .001), (7.8, .24), (8.4, .36), (9.4, .34), (9.6, .22)], 20, 'quilt', np.array([[1, 0, 0, 0], [0, 1, 0, s * .55], [0, 0, 1, .82], [0, 0, 0, 1.]]))
    slab([(7.6, 0, .9), (9.3, 0, 2.9), (10.0, 0, 2.9), (9.35, 0, .9)], .15, 'quilt', 'quilt', 1)
    for y, z in ((-.36, .0), (.36, .0), (0, .55)): m.lathe([(9.0, .16), (9.3, .2), (9.75, .32), (9.75, .28), (9.2, .1)], 24, ['steel', 'nozzle_in', 'steel', 'nozzle_in'], np.array([[1, 0, 0, 0], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]]))
    for q in range(5): a = PI / 2 + (q - 2) * .32; m.window(frame((1.42, .70 * math.cos(a), .0 + .69 * math.sin(a)), (-.55, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))), .19, .16, 'win' if q in (1, 2, 3) else 'glass', (0, 0), .02)
    m.box(4.4, .02, .03, 'dark', frame((5, 0, 1.0), (0, 0, 1)))
    for s in (-1, 1):
        for x in np.arange(3, 7.4, .75): m.box(.03, .5, .02, 'dark', frame((x, s * .4, .93), (0, s * .35, 1)))
        m.box(.1, .1, .08, 'lamp_red' if s > 0 else 'lamp_green', frame((8.6, s * 3.12, -.3), (0, s, 0)))
    return m


def build_ship(mats, scene_coll):
    def coll(n):
        c = bpy.data.collections.new(n); ship.children.link(c); return c
    ship = bpy.data.collections.new('ISV_Ship'); scene_coll.children.link(ship)
    root = bpy.data.objects.new('ISV_ROOT', None); root.empty_display_size = 10; ship.objects.link(root); O = []
    def put(m, name, c, **k): o = m.build(name, c, mats, **k); o.parent = root; O.append(o); return o
    c1 = coll('1_Forward_Deflector_Comms'); put(nose(), 'Forward_Shield_SensorBooms', c1); put(command(), 'Command_Module_Comms', c1)
    c2 = coll('2_Habitation_Centrifuges'); r1 = put(ring(3), 'Centrifuge_Fwd', c2, loc=(35.4, 0, 0)); r2 = put(ring(4), 'Centrifuge_Aft', c2, loc=(45.4, 0, 0)); r1.rotation_euler[0] = .12; r2.rotation_euler[0] = .62
    for o, s in ((r1, 1), (r2, -1)): # counter-rotating at 1 g: w = sqrt(g/R) = 0.28 rad/s, 24 fps
        d = o.driver_add('rotation_euler', 0).driver; d.type = 'SCRIPTED'; d.expression = f'{o.rotation_euler[0]:.3f} + frame * {s * .28 / 24:.6f}'
    c3 = coll('3_Truss_Spine_Tanks'); put(spine(), 'Truss_Spine_Tanks_Modules', c3)
    c4 = coll('4_Thermal_Radiators'); put(vanes(), 'Radiator_Vanes', c4); wp = put(wing(), 'Wing_Port', c4, loc=(88., 1.9, 0)); wp.rotation_euler = (0, math.radians(-24), 0); ws = bpy.data.objects.new('Wing_Starboard', wp.data); c4.objects.link(ws); ws.parent = root; ws.location = (88., -1.9, 0); ws.rotation_euler = (0, math.radians(24), PI)
    c5 = coll('5_Fusion_Propulsion'); put(conduit(), 'Fuel_Transfer_Conduit', c5); e = engine().build('Fusion_Engine', c5, mats); e.parent = root; e.location = (105.6, 0, 0); E = [e]
    for k in range(6):
        a = k * PI / 3 + PI / 6; i = bpy.data.objects.new(f'Fusion_Engine_{k + 1}', e.data); c5.objects.link(i); i.parent = root; i.location = pol(105.6, a, 4.75); i.rotation_euler = (a, 0, 0); E.append(i)
    import materials
    pm = materials.plume('ISV Exhaust Plume'); mats['plume'] = pm; pb = MB(30); MATS.append('plume') if 'plume' not in MATS else None; MI['plume'] = len(MATS) - 1
    T = np.linspace(0, 1, 24); rad = lambda x: min(1.95 if x > 14.5 else .74 + 1.2 * (1 - (1 - (x - 9.2) / 5.4) ** 1.9), 1.95) if x < 14.5 else 1.95 + min(1., (x - 14.5) * .3)
    pb.lathe([(9.2, .001)] + [(9.2 + 22 * t, rad(9.2 + 22 * t)) for t in T] + [(31.2, .001)], 40, 'plume')
    p = pb.build('Exhaust_Plume', c5, mats);
    for i, en in enumerate(E):
        q = p if i == 0 else bpy.data.objects.new(f'Exhaust_Plume_{i}', p.data)
        if i: c5.objects.link(q)
        q.parent = root; q.location = en.location; q.rotation_euler = (i * 1.3, 0, 0); q.visible_shadow = False; q.visible_diffuse = False
    c6 = coll('6_Transport_Shuttle'); sh = shuttle().build('Transport_Shuttle_100m', c6, mats)
    return root, sh
