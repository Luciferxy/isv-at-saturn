"""The rooms of the ship, in metres, put together from kit.py. Used by 5_inside.py (checks them, bakes the light, writes Web/raw/inside.*)."""
from kit import *; import kit
W2, H2 = 2.7, 2.85      # the corridor: half its width, and its height
KL, SL = math.hypot(.5, .42), math.hypot(.85, .70)
def prof(l, r, H): return [(-(l - .5), 0), (-l, .42), (-l, H - .70), (-(l - .85), H), (r - .85, H), (r, H - .70), (r, .42), (r - .5, 0)]
FS = lambda s, x, z, W, d=0.: frame((x, s * (W - d), z), (0, -s, 0), (s, 0, 0))                                    # on the wall
KF = lambda s, x, W: frame((x, s * (W - .25), .21), (0, -s * .42, .5), (s, 0, 0))                                    # on the slope at the foot
TF = lambda s, x, W, H: frame((x, s * (W - .425), H - .35), (0, -s * .70, -.85), (s, 0, 0))                          # on the slope under the ceiling
CF = lambda x, y, H: frame((x, y, H), (0, 0, -1), (1, 0, 0)); GF = lambda x, y, z=0.: frame((x, y, z), (0, 0, 1), (1, 0, 0))   # ceiling, floor
def PM(s, x, W): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (-s, 0, 0), (0, -s, 0), (0, 0, 1), (x, s * W, 0); return M     # outlines: Y into the room, Z up
def PF(M, p, q, x=0., f=.5): d = unit(np.subtract(q, p)); o = np.add(p, np.subtract(q, p) * f); return M @ frame((-x, *o), (0, d[1], -d[0]), (-1, 0, 0))      # on the edge p-q of an outline
spots = {}
def spot(m, x, y, h, d, text='Sit down', reach=.17, z=0., act=None): m.spots = getattr(m, 'spots', []); m.spots.append(dict(p=(x, y, z), h=h, d=d, text=text, reach=reach, **(dict(act=act) if act else {})))   # floor below the eyes, height of the eyes, where they look

# ------------------------------------------------------------------ what a bay of wall can hold. x: its middle, s: side, c: free width. They return what they replace
def rest(m, x, s, W, z, zt, c, mat='wall'):
    """plates above a fitting, up to the slope"""
    if zt - z < .12: return
    for e in (-1, 1): m.panel(FS(s, x + e * c / 4, (z + zt) / 2, W), c / 2, zt - z, mat)
    if zt - z > .4: m.q(FS(s, x - s * c * .25, (z + zt) / 2, W, .05), .40, .30, m.r.choice(['hatch', 'grille'])); m.q(FS(s, x + s * c * .30, zt - .16, W, .05), .14, .07, 'stop')
def plain(m, x, s, W, zt, c):
    g = m.r; z = .42
    for r0, r1 in ((.42, 1.18), (1.18, zt)):
        for e in (-1, 1): m.panel(FS(s, x + e * c / 4, (r0 + r1) / 2, W), c / 2, r1 - r0, 'wall' if r0 > 1 else g.choice(['wall', 'wallb']))
    M = FS(s, x, 0, W, .05); m.q(M @ T4(-c / 4, .80), .56, .42, 'hatch'); m.q(M @ T4(c / 4, .80), .50, .10, 'port'); m.q(M @ T4(c / 4, 1.62), .44, .33, 'grille'); m.q(M @ T4(-c / 4 + .2, 1.45), .20, .10, 'stop'); m.q(M @ T4(-c / 4 - .25, 1.75), .16, .16, g.choice(['n1', 'n2', 'n3', 'n4']))
def lockers(m, x, s, W, zt, c):
    g = m.r; n = 3; w = c / n; top = min(zt, 2.15)
    for i in range(n):
        M = FS(s, x + (i - 1) * w, (.42 + top) / 2, W); h = top - .42; m.box(w - .012, h - .012, .02, 'i_gasket', M, inset=.004); m.box(w - .05, h - .05, .045, 'i_wall', M @ T4(0, 0, .02), inset=.012); D = M @ T4(0, 0, .065); m.q(D @ T4(0, h / 2 - .24), .20, .30, 'slats'); m.q(D @ T4(w / 2 - .13, -.02), .10, .15, 'latch'); m.q(D @ T4(-.10, .16), .15, .15, ['n1', 'n2', 'n3'][i]); m.q(D @ T4(-.12, -h / 2 + .22), .22, .11, g.choice(['stop', 'caution', 'info'])); m.screws(D, w - .05, h - .05, .04, 2, 3, 0, r=.024)
        for z in (-.55, .55): m.box(.035, .11, .03, 'i_steel', M @ T4(-w / 2 + .035, z, .035), inset=.008)
    rest(m, x, s, W, top, zt, c)
def bunks(m, x, s, W, zt, c):
    """two sleeping berths, one over the other, with sliding doors"""
    g = m.r; a = .56; lh = .865
    for lv in range(2):
        zc = .42 + lh * (lv + .5); M = FS(s, x, zc, W); m.holed(M @ T4(a / 2, 0), rect(c - a - .012, lh - .012), .105, .13, 'wall', .06, .055, 'gasket', 5, .05); N = M @ T4(0, 0, -.05); m.niche(N, c - .05, .80, 1.05, 'beige')
        B = N @ frame((0, -.40, -.52), (0, 1, 0), (1, 0, 0)); m.box(c - .10, .98, .08, 'i_beige', B, inset=.012); m.puff(B @ T4(0, 0, .08), c - .14, .92, .13, 'clothw', 8, 5, 6., False); q = 1 if (lv + (s > 0)) % 2 else -1; m.puff(B @ T4(q * (c / 2 - .36), 0, .185), .46, .62, .13, 'clothw', 6, 6, 3., False); m.puff(B @ T4(-q * .34, 0, .165), 1.42, .95, .075, ['clothb', 'gasket'][(lv + int(x > 0)) % 2], 8, 6, 7., False)
        m.box(1.10, .085, .02, 'i_light', N @ frame((.2, .395, -.30), (0, -1, 0), (1, 0, 0)), inset=.004); m.box(1.20, .14, .012, 'i_wallb', N @ frame((.2, .398, -.30), (0, -1, 0), (1, 0, 0)), inset=.004)
        m.box(.95, .16, .02, 'i_beige', N @ frame((.35, .12, -.96), (0, 1, 0), (1, 0, 0)), inset=.004, bottom=True); u = -.05
        while u < .74: w = g.uniform(.025, .06); m.box(w, .11, g.uniform(.10, .19), 'i_' + g.choice(['clothb', 'white', 'wallb', 'clotho', 'gasket']), N @ frame((u, .14, -.96), (0, 1, 0), (1, 0, 0)), inset=.004); u += w + g.choice([.004, .03, .10])
        m.mfd(N @ T4(-.45, .13, -1.04), .30, .19, int(g.integers(0, 8)), False); m.q(N @ T4(-.45, -.10, -1.045), .24, .06, 'port')
        D = M @ T4(a / 2 + c * .21, 0, -.035); m.box(.56, .70, .03, 'i_wall', D, inset=.008); m.q(D @ T4(-.19, 0, .03), .09, .135, 'latch'); m.q(M @ T4(a / 2 - .48, -lh / 2 + .055, .05), .12, .06, 'stop')
        spot(m, x + s * (-q * .1), s * (W + .50), zc - .02, (0, -s), 'Lie down', .20)
    M = FS(s, x, .42 + lh, W) @ T4(-c / 2 + a / 2, 0); m.panel(M @ T4(0, lh / 2), a, lh, 'wall'); m.panel(M @ T4(0, -lh / 2), a, lh, 'wall'); m.q(M @ T4(0, lh / 2 + .14, .05), .22, .33, 'slats'); m.q(M @ T4(.12, lh / 2 - .27, .05), .10, .15, 'latch'); m.q(M @ T4(-.10, lh / 2 - .27, .05), .15, .15, 'n2' if x > 0 else 'n1'); m.q(M @ T4(0, -lh / 2 + .15, .05), .36, .27, 'hatch'); m.q(M @ T4(0, -lh / 2 - .20, .05), .30, .06, 'port')
    m.grab(FS(s, x, 1.285, W, .05)[:3, 3] + np.array((-.55 * s * s + .28 * s, 0, 0)), FS(s, x, 1.285, W, .05)[:3, 3] + np.array((.85 + .28 * s, 0, 0)), (0, -s, 0), .06, .014); rest(m, x, s, W, .42 + 2 * lh, zt, c)
DESK = [(0, 0), (.30, 0), (.30, .64), (.60, .72), (.60, .785), (.26, .895), (.15, 1.36), (.33, 1.95), (.30, 2.0), (0, 2.0)]
def console(m, x, s, W, zt, c, chair=True):
    """a work station: sloping desk, switches, two rows of displays"""
    g = m.r; w = c - .06; M = PM(s, x, W); m.prism(M, DESK, w, 'desk'); k = int(g.integers(0, 8)); P = DESK
    for i, u in enumerate((-w / 3, 0, w / 3)): m.mfd(PF(M, P[6], P[7], u, .50) @ T4(0, 0, .0), w / 3 - .13, .40, [k, 3, k + 2][i] % 8 if i != 1 else (k + 4) % 8)
    m.mfd(PF(M, P[5], P[6], -w * .32, .52), .46, .29, (k + 5) % 8); m.mfd(PF(M, P[5], P[6], w * .32, .52), .46, .29, (k + 1) % 8); m.q(PF(M, P[5], P[6], 0, .5), .60, .40, 'sw2')
    m.q(PF(M, P[4], P[5], -w * .30, .5), .56, .28, 'btn'); m.q(PF(M, P[4], P[5], w * .04, .5), .64, .256, 'kbd'); m.q(PF(M, P[4], P[5], w * .33, .5), .28, .28, 'stick'); A = PF(M, P[4], P[5], w * .33, .5); m.cyl((A @ (0, 0, .01, 1))[:3], (A @ (0, .02, .10, 1))[:3], .012, 'dark', 12); m.puff(A @ T4(0, .02, .08), .045, .055, .08, 'dark', 5, 5, 3., False)
    for u in (-w * .30, w * .30): m.q(PF(M, P[1], P[2], u, .52), .62, .465, 'grille' if u < 0 else 'hatch')
    m.q(PF(M, P[1], P[2], 0, .6), .14, .14, 'tri'); m.box(w * .9, .02, .006, 'i_yellow', PF(M, P[3], P[4], 0, .5), inset=.001)
    if chair: y = s * (W - 1.02); m.seat(frame((x, y, 0), (0, 0, 1), (s, 0, 0)), 'cushd', False, False); spot(m, x, y, 1.20, (0, s))
    rest(m, x, s, W, 2.0, zt, c); return {'kick'}
def door(m, x, s, W, zt, c):
    m.hatch(FS(s, x, 1.075, W), 1.12, 1.86, 'caution', m.r.choice(['n1', 'n2', 'n3', 'n4']))
    w = (c - 1.56) / 2
    for e in (-1, 1): m.panel(FS(s, x + e * (c / 2 - w / 2), 1.07, W), w, 2.13, 'wall')
    A = FS(s, x, 0, W, .05) @ T4(c / 2 - w / 2, 0); m.q(A @ T4(0, 1.25), .27, .27, 'unit'); m.q(A @ T4(0, .92), .26, .13, 'stop'); m.q(A @ T4(0, .45), .24, .36, 'slats'); A = FS(s, x, 0, W, .05) @ T4(-c / 2 + w / 2, 0); m.q(A @ T4(0, 1.45), .26, .26, 'fan'); m.q(A @ T4(0, 1.10), .20, .15, 'info'); m.q(A @ T4(0, .60), .28, .06, 'port')
    m.strip(GF(x, s * (W - .52)), 1.40, .10); rest(m, x, s, W, 2.16, zt, c); return {'kick', 'top'} if zt < 2.3 else {'kick'}
def fire(m, x, s, W, zt, c):
    """extinguishers, first aid, oxygen"""
    a = .80; lh = .865
    for lv in range(2):
        zc = .42 + lh * (lv + .5); M = FS(s, x, zc, W) @ T4(-c / 2 + a / 2, 0); m.holed(M, rect(a - .012, lh - .012), .13, .10, 'wall', .05, .04, 'gasket', 4, .05); m.niche(M @ T4(0, 0, -.04), a - .10, lh - .16, .22, 'gasket'); o = (M @ T4(0, 0, -.13))[:3, 3]; m.extinguisher((o[0], o[1], zc - .28)); m.box(.17, .035, .15, 'i_steel', M @ T4(0, -.02, -.23), inset=.004); m.screws(M, a, lh, .06, 2, 2, .05)
    M = FS(s, x, 0, W) @ T4(a / 2, 0); w = c - a; m.panel(M @ T4(0, 1.72), w, .86, 'wall'); m.panel(M @ T4(0, .855), w, .87, 'wall'); m.q(M @ T4(.0, 2.03, .05), .56, .14, 's_fire'); m.box(.62, .50, .13, 'i_white', M @ T4(-.28, 1.62, .05), inset=.03); m.q(M @ T4(-.28, 1.65, .18), .22, .22, 'cross'); m.q(M @ T4(-.28, 1.45, .18), .40, .10, 's_first_aid'); m.q(M @ T4(.42, 1.62, .05), .36, .36, 'unit')
    m.box(.70, .46, .11, 'i_wallb', M @ T4(-.25, .82, .05), inset=.02); m.q(M @ T4(-.25, .93, .16), .48, .12, 's_oxygen'); m.q(M @ T4(-.05, .74, .16), .09, .135, 'latch'); m.q(M @ T4(.42, .80, .05), .32, .32, 'breaker'); rest(m, x, s, W, .42 + 2 * lh, zt, c)
def pipes(m, x, s, W, zt, c):
    """what keeps the ship alive runs up the wall here"""
    g = m.r; top = min(zt, 2.15); m.panel(FS(s, x, (.42 + top) / 2, W), c, top - .42, 'wallb'); N = np.array((0, -s, 0)); at = lambda u, z, d: np.array((x + s * u, s * (W - d), z))
    for i, (u, r, mt) in enumerate(((-1.0, .055, 'steel'), (-.82, .040, 'cabb'), (-.70, .040, 'cabr'), (-.52, .065, 'gasket'), (.98, .045, 'copper'), (.86, .030, 'caby'))):
        m.tube([at(u, .40, .13), at(u, top * .5, .13), at(u, top + .06, .13)], r, mt, 12); [m.lat([(-.03, r * 1.0), (-.03, r * 1.35), (.03, r * 1.35), (.03, r * 1.0)], 16, 'steel', axis_frame(at(u, z, .13), (0, 0, 1), (1, 0, 0)), closed=True) for z in (.62, 1.30, 1.95)]; [m.box(r * 2.6, .05, .09, 'i_steel', FS(s, x + s * u, z, W, .045), inset=.01) for z in (.62, 1.95)]
        if i in (0, 3, 4): o = at(u, 1.02 + .2 * (i == 3), .13); m.cyl(o, o + N * .13, .018, 'steel', 10); m.torus(0, .085, .013, 'i_' + ('redp' if i == 0 else 'yellow'), axis_frame(o + N * .14, N), 26, 8); [m.cyl(o + N * .14, o + N * .14 + .08 * np.array((math.cos(a), 0, math.sin(a))), .008, 'steel', 6) for a in (0, 2.09, 4.19)]
    M = FS(s, x, 0, W, .05) @ T4(.18, 0); m.box(.66, .66, .10, 'i_desk', M @ T4(0, 1.70), inset=.02); m.q(M @ T4(0, 1.70, .10), .54, .54, 'breaker'); m.box(.66, .56, .08, 'i_desk', M @ T4(0, 1.02), inset=.02); m.mfd(M @ T4(0, 1.12, .08), .36, .20, int(g.integers(0, 8)), False); m.q(M @ T4(0, .87, .08), .50, .10, 'port'); m.q(M @ T4(0, .58), .40, .10, 'flow'); m.q(M @ T4(-.93, 1.62, .001), .13, .13, 'tri'); rest(m, x, s, W, top, zt, c)
def rack(m, x, s, W, zt, c):
    """equipment racks behind a frame"""
    g = m.r; top = min(zt, 2.15); M = FS(s, x, (.42 + top) / 2, W); h = top - .42; m.holed(M, rect(c - .01, h - .01), .085, .09, 'wall', .05, .035, 'gasket', 4, .05); m.niche(M @ T4(0, 0, -.045), c - .10, h - .10, .20, 'dark'); w = (c - .22) / 3
    for i in range(3):
        z = -h / 2 + .10
        while z < h / 2 - .20:
            u = g.choice([.13, .20, .26], p=[.4, .35, .25]); u = min(u, h / 2 - .10 - z); q = M @ T4((i - 1) * w, z + u / 2, -.17); m.box(w - .02, u - .010, .13, 'i_' + g.choice(['desk', 'frame', 'gasket'], p=[.4, .35, .25]), q, inset=.006); D = q @ T4(0, 0, .13); a = u * .82
            if u < .15: m.q(D, min(w * .9, a * 5), a * min(1, w * .9 / (a * 5)), 'port')
            elif u < .22: m.q(D @ T4(-w * .22), a * 1.5, a, 'sw1'); m.q(D @ T4(w * .30), a, a, 'fan')
            else: m.q(D @ T4(-w * .18), a * 1.5, a, g.choice(['sw2', 'sw1'])); m.q(D @ T4(w * .32), a, a, g.choice(['breaker', 'fan', 'unit']))
            [m.box(.018, .02, u * .6, 'i_steel', D @ T4(e * (w / 2 - .022), 0) @ np.array([[1, 0, 0, 0], [0, 0, -1, u * .3], [0, 1, 0, 0], [0, 0, 0, 1.]]), inset=.004) for e in (-1, 1)] if False else None; z += u
    rest(m, x, s, W, top, zt, c)
def window(m, x, s, W, zt, c, z0=.42):
    """a pane with round corners in a deep frame"""
    M = FS(s, x, (z0 + zt) / 2, W); I_ = m.holed(M, rect(c - .01, zt - z0 - .01), .15, .24, 'wall', .62, .07, 'gasket', 6, .05); h = zt - z0; [m.q(M @ T4(u * (c / 2 - .055), v * (h / 2 - .055), .03), .032, .032, 'bolt') for u, v in {(round(p, 3), round(q, 3)) for t in np.linspace(-1, 1, 6) for p, q in ((t, -1), (t, 1), (-1, t), (1, t))}]; lo, hi = I_.min(0), I_.max(0); V = (np.column_stack([I_, np.full(len(I_), -.42), np.ones(len(I_))]) @ M.T)[:, :3]; m.add(V, [tuple(range(len(I_)))], (I_ * 1.)[None], 'i_glass'); m.ring(M @ T4(0, 0, -.40), round_(shrink(rect(hi[0] - lo[0], hi[1] - lo[1]), .012), .22, 6) + (hi + lo) / 2, .02, .05, .03, 'steel') if False else None
    m.grab(FS(s, x, z0 + .10, W, .05)[:3, 3] - (.7, 0, 0), FS(s, x, z0 + .10, W, .05)[:3, 3] + (.7, 0, 0), (0, -s, 0), .07, .016); return {'hole'}
def pads(m, x, s, W, zt, c):
    n = 2 if zt - .42 < 2 else 3; h = (zt - .42) / n; [m.cushion(FS(s, x + e * c / 4, .42 + h * (k + .5), W), c / 2, h) for e in (-1, 1) for k in range(n)]
def board(m, x, s, W, zt, c, k=0):
    """a big display"""
    m.panel(FS(s, x, (.42 + zt) / 2, W), c, zt - .42, 'wallb'); m.mfd(FS(s, x, 1.62, W, .05), c - .35, 1.05, k, False); m.q(FS(s, x, .78, W, .05), .60, .30, 'btn'); m.q(FS(s, x - s * .75, .78, W, .05), .42, .28, 'sw1'); m.q(FS(s, x + s * .75, .78, W, .05), .50, .10, 'port')
def shelf(m, x, s, W, zt, c):
    """books"""
    top = min(zt, 2.4); M = FS(s, x, (.42 + top) / 2, W); h = top - .42; m.holed(M, rect(c - .01, h - .01), .07, .06, 'wall', .04, .03, 'gasket', 3, .05); m.niche(M @ T4(0, 0, -.03), c - .06, h - .06, .34, 'wood'); [m.person_shelf(x, s * (W + .20), z, c - .10, -s) for z in np.arange(.52, top - .25, .36)]; rest(m, x, s, W, top, zt, c)

# ------------------------------------------------------------------ the shell round it
def side(m, x, s, W, H, F, c, i=0, kind='light', wall='wallb'):
    """a bay of side wall: the fitting, the padded slope at the foot, padding and light under the ceiling"""
    g = m.r; F, kw = F if isinstance(F, tuple) else (F, {}); off = F(m, x, s, W, H - .70, c, **kw) or set()
    if 'kick' not in off:
        M = KF(s, x, W); m.box(c, KL, .02, 'i_gasket', M, inset=.004); [m.cushion(M @ T4(e * c / 3, .02, .02), c / 3, KL - .05) for e in (-1, 0, 1)]
        if i % 2: m.box(.34, .045, .012, 'i_light', M @ T4(0, -KL / 2 + .028, .085), inset=.003); m.box(.40, .07, .066, 'i_gasket', M @ T4(0, -KL / 2 + .028, .02), inset=.006)
    M = TF(s, x, W, H); m.box(c, SL, .015, 'i_gasket', M, inset=.004)
    for e in (-1, 1): m.cushion(M @ T4(e * c / 4, -.17, .015), c / 2, SL - .36)
    m.q(M @ T4(c * .30 * g.choice([-1, 1]), -.36, .087), .17, .085, g.choice(['stop', 'caution', 'info'], p=[.5, .3, .2]))
    m.box(c - .02, .32, .10, 'i_' + wall, M @ T4(0, SL / 2 - .17), inset=.03); m.box(c * .68, .17, .012, 'i_gasket', M @ T4(0, SL / 2 - .17, .10), inset=.004); m.box(c * .66, .13, .012, 'i_' + kind, M @ T4(0, SL / 2 - .17, .112), inset=.004); [m.q(M @ T4(e * (c / 2 - .19), SL / 2 - .17, .10), .15, .20, 'slats') for e in (-1, 1)]
    return off
def post(m, q, s, W, H):
    """bolts, sleeve, handrail and sign on the side of a rib"""
    A = FS(s, q, 0, W, .11); zt = H - .70; [m.screws(A @ T4(0, z), .24, .10, .032, 2, 1, .0, 'bolt', .036) for z in (.62, .74, zt - .10, zt - .22)]; m.box(.252, .56, .014, 'i_gasket', A @ T4(0, 1.24), inset=.004); m.grab((q, s * (W - .124), .95), (q, s * (W - .124), 1.55), (0, -s, 0), .09, .021); m.q(A @ T4(0, 1.72), .14, .14, 'tri'); m.screws(TF(s, q, W, H), .24, .7, .032, 2, 2, .11, 'bolt', .036)
def shell(m, l, r, H, left, right, sign=None, ends=True, kind='light', wood=False, strips=True, hatches=True, no_floor=None):
    g = m.r; c = BAY - .24; zt = H - .70; X0 = -L / 2; P = prof(l, r, H); hole = {-1: [], 1: []}
    for i in range(BAYS):
        x = X0 + BAY * (i + .5)
        for s, W, F in ((-1, l, left[i]), (1, r, right[i])):
            if 'hole' in side(m, x, s, W, H, F, c, i, kind): hole[s].append(i)
        # ceiling: a plate in the middle, cable trays beside it
        M = CF(x, 0, H); m.box(c, 1.26, .05, 'i_ceil', M, inset=.015); m.screws(M, c, 1.26, .06, 4, 2, .05)
        if i % 3 == 0: m.q(M @ T4(0, 0, .05), 1.10, .825, 'grille')
        elif i % 3 == 1: m.ring(M @ T4(0, 0, .05), round_(rect(1.05, .46), .10), .05, .035, .0, 'gasket'); m.box(1.05, .46, .012, 'i_' + kind, M @ T4(0, 0, .05), inset=.004)
        else: m.q(M @ T4(-.4, 0, .05), .72, .54, 'hatch'); m.q(M @ T4(.55, 0, .05), .42, .42, 'fan')
        for s, W in ((-1, l), (1, r)):
            m.box(BAY, .84, .02, 'i_dark', CF(x, s * 1.05, H + .30), inset=0); [m.box(BAY, .36, .03, 'i_gasket', frame((x, s * y, H + .14), (0, q * s, 0), (1, 0, 0)), inset=.004) for y, q in ((.62, 1), (1.49, -1))]
            for k in range(3): q = x + BAY * ((k + .5) / 3 - .5); m.cyl((q, s * .66, H - .03), (q, s * 1.45, H - .03), .016, 'steel', 8); [m.cyl((q, s * y, H - .03), (q, s * y, H + .14), .014, 'steel', 8) for y in (.68, 1.43)]
            a, b = 1.47, W - .85; n = max(1, round((b - a) / 1.15)); w = (b - a) / n
            for k in range(n):
                M = CF(x, s * (a + w * (k + .5)), H); lit = strips and n > 1 and k % 2 == 1; m.box(c, w - .012, .05, 'i_' + ('wallb' if n == 1 else 'ceil'), M, inset=.012); m.screws(M, c, w, .055, 3, 2, .05)
                if n == 1: [m.q(M @ T4(e * .62, 0, .05), .17, .34, 'slats', turn=1) for e in (-1, 1)] if False else [m.q(M @ T4(e * .62, 0, .05), .36, .27, 'grille') for e in (-1, 1)]
                elif lit: m.box(c * .82, .22, .03, 'i_gasket', M @ T4(0, 0, .05), inset=.008); m.box(c * .80, .15, .012, 'i_' + kind, M @ T4(0, 0, .08), inset=.003)
                elif (i + k) % 3 == 0: m.q(M @ T4(0, 0, .05), .60, .45, g.choice(['grille', 'hatch']))
        # floor
        if not (no_floor and i in no_floor): m.b(x, 0, -.06, BAY - .02, 2.42, .06, 'ridge', .006); m.screws(GF(x, 0), BAY - .02, 2.42, .07, 2, 2, r=.034)
        for s, W in ((-1, l), (1, r)):
            m.b(x, s * 1.255, -.02, BAY, .075, .026, 'yellow', .002); a, b = 1.30, W - .5; n = max(1, round((b - a) / 1.3)); w = (b - a) / n
            for k in range(n):
                y = s * (a + w * (k + .5))
                if no_floor and (i, s) in no_floor: continue
                m.b(x, y, -.06, BAY - .02, w - .012, .06, 'wood' if wood else 'plate' if n == 1 or (k + i) % 2 else 'floor', .006); m.screws(GF(x, y), BAY - .02, w, .07, 2, 2, r=.030) if not wood else None
            m.b(x, s * (W - .25), -.07, BAY, .54, .05, 'gasket', 0)
        if hatches and i % 4 == 2: I_ = round_(rect(.72, .46), .05, 3); m.ring(GF(x - .3, -.45), I_, .024, .008, 0., 'gasket'); m.q(GF(x - .3, -.45), .30, .225, 'hatch') if False else m.screws(GF(x - .3, -.45), .72, .46, .06)
        # the rib, its bolts, handrails and warning signs
        q = X0 + BAY * i + (.18 if ends and i == 0 else 0); m.rib(q, P); m.b(q, 0, -.03, .26, l + r - 1.0, .042, 'frame', .008); [m.screws(GF(q, y, .012), .26, .30, .06, 2, 1, r=.036) for y in np.arange(-(l - .8), r - .7, .9)]
        for s, W in ((-1, l), (1, r)):
            post(m, q, s, W, H)
        m.screws(CF(q, 0, H), .24, 1.0, .032, 2, 2, .11, 'bolt', .036)
    X = np.linspace(X0, -X0, BAYS * 2 + 1)
    for s in (-1, 1): # pipes and cables in the trays
        for y, z, rr, mt in ((.76, .10, .050, 'steel'), (.88, .08, .036, 'steel'), (.97, .06, .022, 'cabb'), (1.02, .09, .022, 'cabr'), (1.075, .055, .024, 'gasket'), (1.13, .085, .020, 'caby'), (1.18, .05, .022, 'copper'), (1.25, .08, .030, 'cabb'), (1.36, .11, .055, 'gasket')): m.tube([(x, s * (y + .006 * math.sin(x * 1.3 + y * 40)), H + z) for x in X], rr, mt, 8 if rr < .04 else 12)
    # the hull round it: sunlight only comes in through the windows
    W1 = max(l, r) + 1.35; m.b(0, 0, H + .34, L, 2 * W1, .2, 'outer', 0); 
    if not no_floor: m.b(0, 0, -.35, L, 2 * W1, .25, 'outer', 0)
    for s, W in ((-1, l), (1, r)):
        for i in range(BAYS):
            x = X0 + BAY * (i + .5)
            if i in hole[s]: [m.b(x, s * (W + .52), a, BAY, .18, b - a, 'outer', 0) for a, b in ((-.3, .55), (zt - .13, H + .5))]; [m.b(x + e * (BAY / 2 - .13), s * (W + .52), .5, .26, .18, zt - .5, 'outer', 0) for e in (-1, 1)]
            else: m.b(x, s * (W + 1.25), -.3, BAY, .18, H + .8, 'outer', 0)
    if ends:
        C = prof(W2, W2, H2)
        for e in (-1, 1):
            x = e * (L / 2 - .10); n = -e
            for i in range(7): # the end wall, open like the corridor
                q = np.array([(x, *P[i]), (x, *P[i + 1]), (x, *C[i + 1]), (x, *C[i])]); q = q[::-1] if e < 0 else q; m.add(q, [(0, 1, 2, 3)], q[:, 1:][None], 'i_wallb')
            for s, W in ((-1, l), (1, r)):
                a, b = W2 + .30, W - .12; k = max(1, round((b - a) / 1.0)); w = (b - a) / k
                for j in range(k):
                    y = s * (a + w * (j + .5)); F = lambda z: frame((x, y, z), (n, 0, 0), (0, n, 0)); m.panel(F(.86), w, .86, 'wall'); m.cushion(F(1.70), w, .80); m.panel(F((2.12 + zt + .1) / 2), w, zt + .1 - 2.12, 'wall') if zt > 2.4 else None
                    m.q(F(.86) @ T4(0, 0, .05), min(.6, w * .7), min(.45, w * .52), ['hatch', 'breaker', 'grille'][j % 3] if j % 3 != 1 else 'hatch')
            m.rib(x + n * .10, C, .34, .16); m.rib(x + n * .05, P, .24, .16, step=False, out=.095) if e > 0 else None     # the room's own rib closes the corner; at the other end the first bay has one
            if sign: # over the way out, readable from both sides
                m.b(x + n * .02, 0, H2 - .34, .05, 1.36, .36, 'gasket', .008, bottom=True); [m.q(frame((x + n * .02 + d * .025, 0, H2 - .16), (d, 0, 0), (0, d, 0)), 1.24, .31, 's_quarters' if False else sign) for d in (-1, 1)]
    return zt

def lobby():
    m = K(11); w, p, b = window, plain, board; l = r = 5.6; H = 3.4
    shell(m, l, r, H, [lockers, w, w, p, fire, (b, dict(k=6)), (b, dict(k=0)), pads, p, w, w, lockers], [console, rack, pads, fire, plain, plain, plain, plain, lockers, pads, rack, console], 's_lift'); cy = 3.6; R = 1.75; g = .52; Z = axis_frame((0, cy, 0), (0, 0, 1), (0, -1, 0)); a0, a1 = g, 2 * PI - g
    # lift shaft with an opening to -Y
    m.lat([(0, R), (.92, R), (.92, R - .012), (.935, R - .012), (.935, R), (2.0, R), (2.0, R - .012), (2.015, R - .012), (2.015, R), (H + .1, R), (H + .1, R - .22), (0, R - .22)], 60, 'wall', Z, a0=a0 + PI / 2, a1=a1 + PI / 2, closed=True, caps=True)
    m.lat([(2.5, R + .012), (H + .1, R + .012), (H + .1, R - .22), (2.5, R - .22)], 20, 'wallb', Z, a0=PI / 2 - g - .02, a1=PI / 2 + g + .02, closed=True, caps=True)
    for s in (-1, 1): a = -PI / 2 + s * (g + .02); m.b(math.cos(a) * (R - .06), cy + math.sin(a) * (R - .06), 0, .22, .30, 2.6, 'frame', .03, a=a)
    m.lat([(2.46, R + .05), (2.62, R + .05), (2.62, R - .2), (2.46, R - .2)], 24, 'frame', Z, a0=PI / 2 - g - .05, a1=PI / 2 + g + .05, closed=True); m.lat([(2.68, R + .04), (2.72, R + .055), (2.76, R + .04)], 40, 'light', Z, a0=PI / 2 - g, a1=PI / 2 + g)
    for z in (0., H - .22): m.lat([(z, R), (z, R + .07), (z + .14, R + .07), (z + .14, R)], 60, 'frame', Z, a0=a0 + PI / 2, a1=a1 + PI / 2)
    for q in range(5): a = PI / 2 * -1 + (q - 2) * .0 + [1.05, 1.85, 2.9, 4.25, 5.1][q]; F = frame((math.cos(a) * (R + .004), cy + math.sin(a) * (R + .004), 1.45), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)); m.q(F, .40, .40, ['unit', 'breaker', 'fan', 'breaker', 'unit'][q], .02); m.box(.44, .44, .02, 'i_gasket', F @ T4(0, 0, -.004), inset=.004)
    m.strip(GF(0, cy - R - .28), 1.7, .11); a = -PI / 2 + .85; m.mfd(frame((math.cos(a) * (R + .0), cy + math.sin(a) * R, 1.45), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)), .34, .24, 5, False)
    for s in (-1, 1): # places to wait
        x = s * 8.0; m.b(x, -4.55, 0, 4.4, .50, .12, 'frame', .03); m.b(x, -4.55, .12, 4.2, .40, .20, 'gasket', .02); [m.puff(GF(x + k * 1.05, -4.55, .32), 1.03, .56, .13, 'cushd', 6, 5, 5.) for k in (-1.5, -.5, .5, 1.5)]; [spot(m, x + k, -4.45, 1.12, (0, -1)) for k in (-1, 1)]
        m.pot(s * 4.9, -4.4, .30, .46, 1.2, 60); m.pot(s * 3.0, 4.55, .28, .42, 1.1, 50, 'leafb')
    return m
def cabins():
    m = K(23); d, b, k, f, p, r, a, n = door, bunks, console, fire, pipes, rack, lockers, plain
    shell(m, W2, W2, H2, [a, b, b, k, d, f, b, b, p, r, d, n], [d, k, f, b, b, n, a, k, d, p, b, b], None, False); return m
def lounge():
    m = K(37); w = window; l, r, H = 6.4, 5.8, 3.7; shell(m, l, r, H, [lockers] + [w] * 10 + [lockers], [pads, w, w, fire, shelf, shelf, shelf, shelf, console, w, w, pads], 's_lounge', wood=True)
    for x in (-7.98, 0, 7.98): # sofas that look at Saturn
        M = frame((x, -2.75, 0), (0, 0, 1), (-1, 0, 0)); n = 4; w1 = .80; o = m.base; m.base = o @ M; m.b(0, 0, .0, n * w1 + .2, .74, .16, 'frame', .03); m.b(0, -.02, .16, n * w1 + .12, .80, .10, 'desk', .02); m.box(n * w1 + .12, .60, .12, 'i_desk', T4(0, -.42, .26) @ stand(.16) @ T4(0, .28, -.10), inset=.03, bottom=True)
        for q in range(n): u = (q - (n - 1) / 2) * w1; m.puff(T4(u, .04, .26), w1 - .01, .76, .19, 'clotho' if x == 0 else 'clothb', 7, 6, 5.); m.puff(T4(u, -.30, .40) @ stand(.20) @ T4(0, .20, 0), w1 - .01, .50, .20, 'clotho' if x == 0 else 'clothb', 7, 5, 4.)
        for e in (-1, 1): m.puff(T4(e * (n * w1 / 2 + .02), -.02, .30) @ T4(0, 0, 0), .16, .80, .34, 'desk', 4, 6, 6., False)
        m.base = o; [spot(m, x + q, -2.80, 1.14, (0, -1)) for q in (-1.2, -.4, .4, 1.2)]
        m.lat([(0, .30), (.02, .30), (.03, .04), (.36, .04), (.37, .46), (.40, .48), (.42, .46), (.42, .001)], 40, 'wood', axis_frame((x, -4.35, 0), (0, 0, 1), (1, 0, 0))); m.lat([(0, .035), (.09, .042), (.09, .036), (.02, .03), (.02, .001)], 18, 'white', axis_frame((x + .15, -4.3, .42), (0, 0, 1), (1, 0, 0)))
    for x in (-4, 4): m.pot(x, -2.9, .36, .55, 1.5, 70)
    for s in (-1, 1): # round corners to sit in
        for k in range(5): q = PI * (.10 + k * .20); M = frame((s * 9.2 + 1.75 * math.cos(q), 3.0 + 1.55 * math.sin(q), .012 * (k % 2)), (0, 0, 1), (-math.sin(q), math.cos(q), 0)); o = m.base; m.base = o @ M; m.b(0, 0, 0, .92, .70, .26, 'gasket', .03); m.puff(T4(0, .04, .26), .98, .76, .18, 'clothw', 6, 6, 5.); m.puff(T4(0, -.32, .36) @ stand(.18) @ T4(0, .20, 0), .98, .52, .19, 'clothw', 6, 5, 4.); m.box(1.0, .62, .05, 'i_desk', T4(0, -.32, .30) @ stand(.18) @ T4(0, .20, -.05), inset=.02, bottom=True); m.base = o
        m.lat([(0, .5), (.03, .5), (.04, .07), (.34, .07), (.35, .62), (.39, .64), (.41, .62), (.41, .001)], 44, 'wood', axis_frame((s * 9.2, 3.05, 0), (0, 0, 1), (1, 0, 0))); m.lamp(s * 9.2, 3.05, H, 2.05, .30); m.pot(s * 13.6, -5.2, .34, .5, 1.5, 70, 'leafb'); m.pot(s * 13.8, 4.7, .30, .48, 1.3, 60)
        m.lat([(0, 2.35), (.012, 2.35), (.014, 2.28), (.014, .001)], 60, 'clothb', axis_frame((s * 9.2, 3.05, .001), (0, 0, 1), (1, 0, 0)))
    m.b(0, 3.7, 0, 2.6, .8, .10, 'frame', .02); m.b(0, 3.7, .10, 2.5, .72, .34, 'wood', .03); return m
def garden():
    m = K(41); w, p = window, pads; l = r = 6.4; H = 3.8; shell(m, l, r, H, [rack, w, w, w, p, fire, pipes, p, w, w, w, rack], [pipes, p, w, w, p, console, lockers, p, w, w, p, pipes], 's_garden', kind='grow'); g = m.r
    for s in (-1, 1):
        for x0, x1 in ((-14.4, -8.6), (-7.6, -1.9), (1.9, 7.6), (8.6, 14.4)):
            for y0, y1 in ((1.62, 3.25), (4.15, 5.75)):
                x, y, a, b = (x0 + x1) / 2, s * (y0 + y1) / 2, x1 - x0, y1 - y0
                for e in (-1, 1): m.b(x, y + e * (b / 2 - .06), 0, a, .12, .58, 'wall', .03); m.b(x + e * (a / 2 - .07), y, 0, .12, b - .24, .57, 'wall', .03); F = frame((x, y + e * b / 2, .30), (0, e, 0), (-e, 0, 0)); [m.q(F @ T4(q * a * .32), .36, .27, 'grille') for q in (-1, 1)]; m.screws(F, a, .5, .07, 6, 2, r=.028); m.box(a - .06, .035, .012, 'i_yellow', F @ T4(0, .20), inset=.002)
                m.q(frame((x, y - s * b / 2, .30), (0, -s, 0), (s, 0, 0)), .50, .125, 'flow'); m.tube([(x0 + .1, y, .64), (x1 - .1, y, .64)], .022, 'cabb', 10); [m.cyl((q, y, .44), (q, y, .64), .012, 'steel', 8) for q in np.linspace(x0 + .3, x1 - .3, 5)]
                m.b(x, y, .02, a - .25, b - .24, .44, 'soil', .01); kind = int(g.integers(0, 4)); nx, ny = int(a / .62), int(b / .56)
                for i in range(nx):
                    for j in range(ny):
                        px, py = x - a / 2 + .4 + (a - .8) * i / max(1, nx - 1) + g.uniform(-.06, .06), y - b / 2 + .36 + (b - .72) * j / max(1, ny - 1) + g.uniform(-.05, .05)
                        if kind == 0: m.plant(px, py, .45, .30, .42 * g.uniform(.8, 1.2), 14, 'leafb', .9)
                        elif kind == 1: m.plant(px, py, .45, .24, .95 * g.uniform(.8, 1.2), 15, 'leaf', .35)
                        elif kind == 2: m.plant(px, py, .45, .34, .60 * g.uniform(.8, 1.2), 15, 'leaf', .6); [m.ball((px + g.uniform(-.2, .2), py + g.uniform(-.2, .2), .70 + g.uniform(0, .25)), .035, 'i_clotho', 8) for _ in range(2)]
                        else: m.plant(px, py, .45, .30, .28, 16, 'leafb', 1.4)
    for x, y in ((0, 3.9), (0, -3.9)): # two small trees
        m.lat([(0, 1.3), (.5, 1.35), (.5, 1.2), (.42, 1.2), (.42, .001)], 44, 'wall', axis_frame((x, y, 0), (0, 0, 1), (1, 0, 0))); m.tube([(x, y, .4), (x + .05, y, 1.1), (x - .04, y + .05, 1.7), (x + .06, y, 2.3)], .085, 'wood', 14)
        for k in range(15): q = k * 2.4; R = .25 + .05 * k; c = (x + R * math.cos(q), y + R * math.sin(q), 2.55 - .05 * k + .30 * math.sin(k * 1.7)); m.tube([(x, y, 1.8 + .04 * k), ((x + c[0]) / 2, (y + c[1]) / 2, c[2] - .15), c], .020, 'wood', 7); m.plant(*c, .55, .38, 34, 'leaf' if k % 3 else 'leafb', .8)
    for x in (-8.1, 8.1):
        for s in (-1, 1): m.b(x, s * 2.45, .40, .55, 1.6, .06, 'wood', .015); [m.b(x, s * 2.45 + q, 0, .45, .08, .40, 'frame', .01) for q in (-.6, .6)]; spot(m, x, s * 2.4, 1.16, (0, -s))
    return m
def table(m, x, y, l, w, mat='desk', h=.74):
    m.b(x, y, h - .05, w, l, .05, mat, .015, bottom=True); m.b(x, y, h - .075, w + .03, l + .03, .025, 'gasket', .004, bottom=True); [m.b(x, y + q, 0, w * .55, .10, h - .07, 'frame', .02) for q in (-l * .36, l * .36)]; [m.b(x, y + q, 0, w * .8, .30, .03, 'frame', .008) for q in (-l * .36, l * .36)]
def mess():
    m = K(53); w = window; l, r, H = 6.0, 6.0, 3.5; shell(m, l, r, H, [fire, w, w, pads, w, w, w, w, pads, w, w, lockers], [(board, dict(k=4)), console, lockers, plain, plain, plain, plain, plain, plain, lockers, rack, (board, dict(k=2))], 's_mess'); g = m.r
    for x in (-9.3, -4.0, 4.0, 9.3):
        table(m, x, -3.5, 3.4, .95)
        for s in (-1, 1):
            m.b(x + s * .92, -3.5, 0, .10, 2.4, .36, 'frame', .02); m.b(x + s * .92, -3.5, .36, .36, 3.3, .05, 'desk', .012, bottom=True); [m.puff(GF(x + s * .92, -3.5 + q, .41), .37, .80, .07, 'cushd', 4, 6, 6.) for q in (-1.23, -.41, .41, 1.23)]; [spot(m, x + s * .92, -3.5 + q, 1.17, (-s, 0)) for q in (-.8, .8)]
        [m.lamp(x, -3.5 + q, H, 1.95, .15) for q in (-1.0, 1.0)]
        for q in np.arange(-1.3, 1.4, .8):
            for s in (-1, 1):
                if g.random() < .6: m.lat([(0, .06), (.012, .12), (.014, .115), (.005, .001)], 26, 'white', axis_frame((x + s * .25, -3.5 + q, .74), (0, 0, 1), (1, 0, 0))); m.lat([(0, .034), (.09, .04), (.09, .034), (.012, .03), (.012, .001)], 18, 'clotho' if g.random() < .5 else 'white', axis_frame((x + s * .15, -3.5 + q + .22, .74), (0, 0, 1), (1, 0, 0)))
    for i in range(12): # galley
        x = -5.5 + i; M = frame((x, 5.02, .47), (0, -1, 0), (1, 0, 0)); m.b(x, 5.45, 0, .985, .84, .88, 'desk', .02); m.q(M, .60, .45, 'hatch') if i % 3 else m.q(M, .52, .39, 'grille'); m.q(M @ T4(.36, .28), .08, .12, 'latch')
        if i not in (4, 5, 6, 7): m.b(x, 5.62, 1.62, .985, .50, .72, 'wall', .02); N = frame((x, 5.37, 1.98), (0, -1, 0), (1, 0, 0)); m.q(N @ T4(.33, -.18), .09, .135, 'latch'); m.q(N @ T4(-.2, .15), .24, .12, 'info' if i % 2 else 'stop')
    m.b(0, 5.42, .88, 12.1, .92, .05, 'steel', .012); [m.box(3.6, .03, .02, 'i_light', frame((x, 5.62, 1.615), (0, 0, -1)), inset=.004) for x in (-4., 4.)]; m.mfd(frame((0, 5.93, 1.98), (0, -1, 0), (1, 0, 0)), 2.6, .85, 4, False)
    m.b(-2.4, 5.5, .93, .52, .45, .50, 'gasket', .04); m.q(frame((-2.4, 5.275, 1.2), (0, -1, 0), (1, 0, 0)), .28, .28, 'unit'); m.b(2.4, 5.5, .93, .62, .46, .40, 'frame', .03); m.q(frame((2.4, 5.27, 1.13), (0, -1, 0), (1, 0, 0)), .45, .30, 'sw1'); [m.lat([(0, .034), (.09, .04), (.09, .034), (.012, .03), (.012, .001)], 18, ['white', 'clotho', 'clothb'][k % 3], axis_frame((-1.7 + k * .11, 5.4, .93), (0, 0, 1), (1, 0, 0))) for k in range(7)]
    m.b(0, 3.0, 0, 6.2, .70, .90, 'desk', .04); m.b(0, 3.0, .90, 6.5, .95, .06, 'wood', .02); m.strip(frame((0, 2.65, .10), (0, -1, 0), (1, 0, 0)), 6.0, .09) if False else [m.q(frame((q, 2.65, .5), (0, -1, 0), (1, 0, 0)), .6, .45, 'grille') for q in (-2.2, 0, 2.2)]; [m.stool(x, 2.2, .0, 'cushd') for x in np.linspace(-2.6, 2.6, 6)]; [m.lamp(x, 3.0, H, 2.0, .18) for x in (-2.2, 0, 2.2)]
    for k, x in enumerate((-2.2, 0, 2.2)): m.lat([(0, .10), (.03, .20), (.07, .24), (.075, .23), (.035, .18), (.02, .001)], 30, 'copper' if k == 1 else 'white', axis_frame((x, 3.05, .96), (0, 0, 1), (1, 0, 0))); [m.ball((x + .10 * math.cos(q), 3.05 + .10 * math.sin(q), 1.04), .05, 'i_clotho' if k != 2 else 'i_leafb', 12) for q in np.arange(0, 6.2, 1.25)]
    for s in (-1, 1): m.pot(s * 13.8, -4.9, .32, .5, 1.3, 60)
    return m
def lab():
    m = K(91); w = window; l = r = 5.5; H = 3.4; shell(m, l, r, H, [rack, console, w, w, fire, (board, dict(k=3)), console, rack, w, w, lockers, pipes], [pipes, lockers, console, rack, w, w, (board, dict(k=2)), console, rack, fire, w, w], 's_laboratory', kind='lightc'); g = m.r
    for x in (-10.6, -5.3, 5.3, 10.6):
        for s in (-1, 1):
            y = s * 2.75; m.b(x, y, 0, 3.4, .95, .84, 'desk', .02); m.b(x, y, .84, 3.6, 1.15, .05, 'white', .012); m.b(x, y, .89, 3.3, .10, .50, 'frame', .01); m.b(x, y, 1.38, 3.4, .42, .035, 'wallb', .008); m.box(3.1, .05, .02, 'i_lightc', frame((x, y, 1.38), (0, 0, -1)), inset=.004)
            for e in (-1, 1):
                F = frame((x, y + e * .475, .44), (0, e, 0), (-e, 0, 0)); [m.q(F @ T4(q), .56, .42, 'hatch') for q in (-1.1, 0, 1.1)]; [m.q(F @ T4(q + .20, .26), .08, .12, 'latch') for q in (-1.1, 0, 1.1)]; m.q(frame((x + .6, y + e * .05, 1.12), (0, e, 0), (-e, 0, 0)), .60, .12, 'port'); m.q(frame((x - .9, y + e * .05, 1.12), (0, e, 0), (-e, 0, 0)), .42, .28, 'sw1')
                for k in range(3):
                    px, py = x - 1.1 + k * 1.1 + g.uniform(-.12, .12), y + e * .33; q = g.random()
                    if q < .25: m.b(px, py, .89, .22, .16, .03, 'dark', .01); m.b(px, py + .05, .92, .05, .05, .26, 'white', .012); m.cyl((px, py - .02, 1.0), (px, py + .05, 1.23), .028, 'dark', 14); m.lat([(0, .05), (.015, .05), (.015, .001)], 18, 'steel', axis_frame((px, py - .03, .95), (0, 0, 1), (1, 0, 0)))
                    elif q < .5: [m.lat([(0, .035), (.10, .035), (.14, .016), (.18, .016), (.18, .001)], 16, g.choice(['orange', 'clothb', 'leafb', 'copper']), axis_frame((px + j * .10, py, .89), (0, 0, 1), (1, 0, 0))) for j in range(-1, 3)]
                    elif q < .75: m.b(px, py, .89, .46, .32, .32, 'desk', .03); m.mfd(frame((px - e * .07, py + e * .16, 1.07), (0, e, 0), (-e, 0, 0)), .22, .15, int(g.integers(1, 5)), False); m.q(frame((px + e * .15, py + e * .16, 1.06), (0, e, 0), (-e, 0, 0)), .12, .12, 'unit')
                    else: m.mfd(frame((px, py - e * .10, 1.12), (0, e, .12), (-e, 0, 0)), .42, .27, int(g.integers(0, 8)))
                m.stool(x - .6, y + e * .90, 0, 'cushd'); m.stool(x + .7, y + e * .95, 0, 'cushd')
    m.lat([(0, 1.05), (.10, 1.05), (.16, .95), (.16, .80), (.72, .70), (.80, 1.0), (.88, 1.0), (.88, .001)], 8, 'desk', axis_frame((0, -3.1, 0), (0, 0, 1), (1, 0, 0))); m.mfd(frame((0, -3.1, .875), (0, 0, 1), (1, 0, 0)), 1.25, .80, 0, False); m.q(frame((0, -2.42, .885), (0, 0, 1), (1, 0, 0)), .44, .22, 'btn'); return m
def gym():
    m = K(97); w = window; l = r = 6.0; H = 3.6; shell(m, l, r, H, [lockers, w, w, w, w, fire, pads, w, w, w, w, lockers], [pads, w, w, pads, plain, plain, pads, plain, plain, w, w, pads], 's_gym'); g = m.r
    for i in range(5):
        x = -8.8 + i * 4.4; o = m.base; m.base = o @ frame((x, -4.0, 0), (0, 0, 1), (-1, 0, 0)); m.b(0, 0, 0, .85, 1.9, .16, 'frame', .04); m.b(0, -.05, .16, .60, 1.6, .02, 'ridge', .004); [m.tube([(s * .38, .55, .12), (s * .38, .78, .7), (s * .38, .72, 1.12), (s * .34, .30, 1.08)], .024, 'steel', 10) for s in (-1, 1)]; m.b(0, .76, 1.05, .82, .10, .14, 'desk', .02); m.mfd(frame((0, .70, 1.34), (0, -1, .3), (1, 0, 0)), .50, .30, 3); m.q(frame((0, .705, 1.12), (0, -1, 0), (1, 0, 0)), .30, .06, 'port'); [m.strip(T4(s * .355, 0, .16) @ spin(PI / 2), 1.7, .07) for s in (-1, 1)]; m.base = o
    for x in (-7.2, 7.2): [m.puff(GF(x + q, 3.6, .0), 1.18, 2.2, .06, 'clothb' if x < 0 else 'clotho', 6, 8, 12., False) for q in (-.6, .6)]
    m.b(0, 5.55, 0, 7.6, .55, .12, 'frame', .02); [m.b(x, 5.55, 0, .08, .46, 1.05, 'frame', .01) for x in (-3.6, -1.2, 1.2, 3.6)]
    for z in (.45, .95): m.b(0, 5.55, z, 7.4, .5, .05, 'gasket', .01); [(m.cyl((x - .14, 5.52, z + .13), (x + .14, 5.52, z + .13), .02, 'steel', 12), [m.lat([(0, .001), (0, .075), (.07, .075), (.07, .001)], 6, 'dark', axis_frame((x + e * .13 - .035, 5.52, z + .13), (1, 0, 0))) for e in (-1, 1)]) for x in np.linspace(-3.3, 3.3, 11)]
    for x in (-4.6, 4.6): m.cyl((x, 3.9, H), (x, 3.9, 2.2), .012, 'steel', 8); m.lat([(0, .001), (0, .16), (.08, .19), (1.0, .19), (1.08, .16), (1.08, .001)], 30, 'redp', axis_frame((x, 3.9, 1.1), (0, 0, 1), (1, 0, 0))); m.lat([(.45, .198), (.60, .198)], 30, 'white', axis_frame((x, 3.9, 1.1), (0, 0, 1), (1, 0, 0)))
    for s in (-1, 1): x = s * 10.6; m.b(x, 4.6, 0, 1.3, .5, .36, 'frame', .02); m.puff(GF(x, 4.6, .36), 1.3, .5, .10, 'cushd', 7, 5, 5.); spot(m, x, 4.55, 1.14, (0, -1))
    return m
def medbay():
    m = K(101); w = window; l = r = 5.5; H = 3.4; shell(m, l, r, H, [rack, pads, w, pads, fire, w, w, console, pads, w, pads, rack], [lockers, w, w, console, (board, dict(k=3)), lockers, lockers, (board, dict(k=6)), console, w, w, pipes], 's_medical', kind='lightc')
    for x in (-11.9, -7.4, 7.4, 11.9):
        y = -3.85; o = m.base; m.base = o @ frame((x, y, 0), (0, 0, 1), (1, 0, 0)); m.b(0, 0, 0, .56, 1.5, .10, 'frame', .03); m.b(0, 0, .10, .40, .60, .34, 'gasket', .06); m.b(0, 0, .44, .96, 2.1, .09, 'desk', .03, bottom=True); m.puff(T4(0, 0, .53), .90, 2.04, .15, 'clothw', 6, 9, 7., False); m.puff(T4(0, .22, .60), .93, 1.35, .10, 'leafb', 6, 7, 8., False); m.puff(T4(0, -.80, .66), .62, .34, .12, 'clothw', 6, 5, 3., False); [m.tube([(s * .50, -.7, .52), (s * .52, -.6, .82), (s * .52, .1, .82), (s * .50, .2, .52)], .014, 'steel', 8) for s in (-1, 1)]; m.base = o
        m.mfd(frame((x - .75, -5.38, 1.72), (.15, 1, 0), (-1, 0, 0)), .62, .42, 3); m.b(x + .85, -4.75, 0, .5, .5, .80, 'desk', .03); m.q(frame((x + .85, -4.50, .45), (0, 1, 0), (-1, 0, 0)), .40, .30, 'hatch'); m.q(GF(x + .85, -4.75, .80), .40, .30, 'breaker') if False else m.q(GF(x + .85, -4.75, .80), .36, .24, 'sw2'); m.cyl((x + .55, -4.9, 0), (x + .55, -4.9, 1.9), .014, 'steel', 10); m.lat([(0, .001), (0, .05), (.16, .055), (.18, .02), (.18, .001)], 16, 'white', axis_frame((x + .55, -4.80, 1.60), (0, 0, 1), (1, 0, 0))); spot(m, x, -3.6, 1.05, (0, 1), 'Lie down', .16)
        m.tube([(x - 1.9, -2.3, 2.3), (x - 1.9, -5.3, 2.3)], .018, 'steel', 10); [m.cyl((x - 1.9, q, 2.3), (x - 1.9, q, H), .012, 'steel', 8) for q in (-2.4, -3.8)]; n = 26; P = [(x - 1.9 + .05 * math.sin(i * 1.9), -2.35 - 1.25 * i / n, .25) for i in range(n + 1)]; [m.add((np.array([P[i], P[i + 1], (P[i + 1][0], P[i + 1][1], 2.28), (P[i][0], P[i][1], 2.28)]) + np.array((-o_ * .010, 0, 0)))[::o_], [(0, 1, 2, 3)], np.array([[(0, 0), (.1, 0), (.1, 2), (0, 2)]]), 'i_clothw') for i in range(n) for o_ in (1, -1)]
    A = axis_frame((0, 3.2, 1.15), (1, 0, 0), (0, 0, 1)); m.lat([(-.45, .95), (-.52, 1.07), (-.45, 1.45), (.45, 1.45), (.52, 1.07), (.45, .95)], 64, 'white', A, closed=True); m.lat([(-.02, .945), (.02, .945)], 64, 'lightc', A); m.lat([(-.10, 1.452), (-.10, 1.47), (.10, 1.47), (.10, 1.452)], 64, 'gasket', A); m.b(0, 3.2, 0, 1.3, 1.6, .20, 'frame', .03); m.b(1.7, 3.2, .0, 2.0, .5, .62, 'desk', .04); m.b(.9, 3.2, .72, 3.9, .72, .06, 'desk', .02, bottom=True); m.puff(GF(.9, 3.2, .78), 3.8, .68, .09, 'clothb', 12, 5, 8., False); [m.q(frame((e * .455, 3.2, 2.42), (e, 0, 0), (0, e, 0)), .30, .15, 'stop') for e in (-1, 1)]; [m.q(frame((e * .455, 3.2 - .0, .32), (e, 0, 0), (0, e, 0)), .40, .20, 'btn') for e in (-1, 1)]
    m.b(-5.6, 3.6, .72, 2.0, .8, .05, 'white', .01, bottom=True); [m.b(-5.6 + s * .9, 3.6, 0, .06, .7, .72, 'frame', .01) for s in (-1, 1)]; m.mfd(frame((-5.6, 3.75, 1.06), (0, -1, .1), (1, 0, 0)), .56, .36, 4); m.q(GF(-5.6, 3.42, .77), .48, .19, 'kbd'); m.stool(-5.6, 2.85, 0, 'cushd'); return m

# ------------------------------------------------------------------ weightless parts: axis = X, eight flat sides
OCT = lambda r: [(r * 1.0824 * math.cos((k + .5) * PI / 4), r * 1.0824 * math.sin((k + .5) * PI / 4)) for k in range(8)]
def octo(m, x0, x1, r, skip=(), mats=('cush', 'wall', 'wallb', 'wall'), t=.06, seg=1, fit=True):
    """eight flat sides: padding, or plates with hardware on them"""
    w = 2 * r * math.tan(PI / 8); g = m.r
    for k in range(8):
        a = k * PI / 4; n = np.array((0, math.cos(a), math.sin(a))); l = (x1 - x0) / seg; mt = mats[k % len(mats)]
        if k in skip: continue
        for i in range(seg):
            M = frame(np.array((x0 + l * (i + .5), 0, 0)) + n * (r + t), -n, (1, 0, 0)); u = l - .14; v = w - .22; m.box(l, w, .015, 'i_gasket', M, inset=.003)
            if mt == 'cush': q = max(1, round(v / 1.1)); [m.cushion(M @ T4(e * u / 4, v * ((j + .5) / q - .5), .01), u / 2, v / q) for e in (-1, 1) for j in range(q)]
            else:
                m.panel(M @ T4(0, 0, .01), u, v, mt)
                if fit:
                    q = g.random(); D = M @ T4(0, 0, .06); h = min(.42, v * .5)
                    if q < .22: m.q(D @ T4(-u * .2), h * 1.333, h, 'grille'); m.q(D @ T4(u * .28), .36, .072, 'port')
                    elif q < .44: m.q(D @ T4(u * .16), h * 1.333, h, 'hatch'); m.q(D @ T4(-u * .30), h * .7, h * .7, 'fan')
                    elif q < .62: m.box(.50, h + .05, .06, 'i_desk', D @ T4(-u * .15), inset=.012); m.q(D @ T4(-u * .15, 0, .06), h, h, 'breaker'); m.q(D @ T4(u * .28), .28, .14, 'stop')
                    elif q < .80: m.box(.70, h + .04, .06, 'i_desk', D, inset=.012); m.q(D @ T4(0, 0, .06), h * 1.5, h, g.choice(['sw1', 'sw2']))
                    else: m.q(D @ T4(-u * .25), .36, .36, g.choice(['n1', 'n2', 'n3', 'n4'])); m.q(D @ T4(u * .2), .52, .13, 'flow')
    for k in range(8): b = (k + .5) * PI / 4; n = np.array((0, math.cos(b), math.sin(b))); m.box(x1 - x0, .30, .10, 'i_gun', frame(np.array(((x0 + x1) / 2, 0, 0)) + n * (r * 1.0824 + .10), -n, (1, 0, 0)), inset=.02)   # covers the corner
    return w
def corners(m, x0, x1, r, lit=(1, 3, 5, 7), kind='light', gaps=()):
    """lights and cable runs in the corners"""
    X = np.linspace(x0, x1, 5)
    for k in range(8):
        a = (k + .5) * PI / 4; n = np.array((0, math.cos(a), math.sin(a))); u = np.cross(n, (1, 0, 0)); R = r * 1.0824; c = np.array(((x0 + x1) / 2, 0, 0)); l = x1 - x0
        if k in lit: m.box(l - .5, .24, .12, 'i_wallb', frame(c + n * (R + .02), -n, (1, 0, 0)), inset=.04); m.box(l - .8, .13, .012, 'i_gasket', frame(c + n * (R - .10), -n, (1, 0, 0)), inset=.003); m.box(l - .84, .09, .012, 'i_' + kind, frame(c + n * (R - .112), -n, (1, 0, 0)), inset=.003)
        else:
            for q, d, rr, mt in ((-.10, .02, .030, 'cabb'), (-.045, .035, .022, 'caby'), (.005, .03, .024, 'cabr'), (.055, .035, .022, 'gasket'), (.11, .02, .032, 'steel')): p = n * (R - d) + u * q; m.tube([(x0, p[1], p[2]), (x1, p[1], p[2])], rr, mt, 8)
            for x in np.arange(x0 + .5, x1 - .2, 1.0): m.box(.05, .34, .035, 'i_steel', frame(np.array((x, 0, 0)) + n * (R - .055), -n, (1, 0, 0)), inset=.01)
            p = n * (R - .27); m.grab((x0 + .35, p[1] * 1.10, p[2] * 1.10), (x1 - .35, p[1] * 1.10, p[2] * 1.10), -n, .05, .021, 'yellow', .12)
def ribs8(m, X, r, w=.20): [m.rib(x, OCT(r), w, .16, 'frame', .22, True, 4, False, .10) for x in X]
def case8(m, x0, x1, r): X8 = axis_frame((0, 0, 0), (1, 0, 0), (0, math.cos(PI / 8), math.sin(PI / 8))); m.lat([(x0, r * 1.09 + .12), (x1, r * 1.09 + .12), (x1, r * 1.09 + .3), (x0, r * 1.09 + .3)], 8, 'outer', X8, closed=True)
def tube():
    m = K(61); Lt = 8.; r = 2.1; octo(m, -Lt / 2, Lt / 2, r, seg=3); case8(m, -Lt / 2, Lt / 2, r); corners(m, -Lt / 2, Lt / 2, r); ribs8(m, (-Lt / 2, -Lt / 6, Lt / 6), r); g = m.r
    for k, x in ((0, -2.67), (4, 0.), (2, 2.67), (6, -.0)): # things strapped to the padding
        a = k * PI / 4; n = np.array((0, math.cos(a), math.sin(a))); M = frame(np.array((x, 0, 0)) + n * (r + .0), -n, (1, 0, 0)); c = g.choice(['wallb', 'clothw', 'clothb', 'gun']); m.box(1.15, .78, .34, 'i_' + c, M, inset=.06 if c in ('wallb', 'gun') else .11); [m.box(.05, .795, .352, 'i_gasket', M @ T4(d), inset=.018) for d in (-.32, .32)]; m.q(M @ T4(0, .12, .34), .30, .15, g.choice(['info', 'stop'])); m.q(M @ T4(0, -.16, .34), .20, .20, g.choice(['n1', 'n2', 'n3', 'n4'])); m.q(M @ T4(.46, 0, .34) if c in ('wallb', 'gun') else M @ T4(.40, 0, .34), .08, .12, 'latch')
    return m
def node(both=True):
    """where side passages meet the tunnel (X): a round room, open to -Y, and to +Y as well if both. Room and passages share their edge, so there is no gap"""
    m = K(67); r, h, X1, Ye = 3.1, 2.1, 2.3, 3.9; F = axis_frame((0, 0, 0), (1, 0, 0), (0, 1, 0)); N = 72; ph = np.linspace(0, 2 * PI, N + 1)
    def grid(rows, mat):
        n = len(rows); V = np.concatenate(rows); i, j = np.meshgrid(np.arange(n - 1), np.arange(N), indexing='ij'); i, j = i.ravel(), j.ravel(); f = np.stack([i * (N + 1) + j, i * (N + 1) + j + 1, (i + 1) * (N + 1) + j + 1, (i + 1) * (N + 1) + j], -1)
        uv = np.stack([V[:, 0], V[:, 2] + V[:, 1]], -1); m.tag = 'round'; m.add(V, f, uv[f], 'i_' + mat); m.tag = None
    for e in (-1, 1):
        opened = both or e < 0
        for q, mat in ((0., 'wall'), (.25, 'outer')):
            R, hh = r + q, h + q
            if opened:
                a = np.stack([hh * np.cos(ph), np.arcsin(hh * np.sin(ph) / R)], -1); s = 1 / np.maximum(abs(np.cos(ph)), abs(np.sin(ph))); b = np.stack([(X1 + q * .8) * s * np.cos(ph), PI / 2 * s * np.sin(ph)], -1); rows = []
                for t in np.linspace(0, 1, 8): c = a + (b - a) * t; rows.append(np.stack([c[:, 0], e * R * np.cos(c[:, 1]), R * np.sin(c[:, 1])], -1))
                grid(rows, mat); edge = rows[0]; grid([edge + (np.stack([hh * np.cos(ph), np.full(N + 1, e * Ye), hh * np.sin(ph)], -1) - edge) * t for t in (0, .5, 1)], 'wallb' if mat == 'wall' else mat)
            else: grid([np.stack([np.full(N + 1, x), R * np.sin(ph / 2), R * np.cos(ph / 2)], -1) for x in np.linspace(-X1 - q * .8, X1 + q * .8, 5)], mat)
        if opened:
            c = np.stack([(h - .02) * np.cos(ph), e * (np.sqrt(r * r - (h * np.sin(ph)) ** 2) - .02), (h - .02) * np.sin(ph)], -1); m.tube(c, .055, 'frame', 12); [m.q(frame((x, e * (r * math.cos(1.02) - .06), z * r * math.sin(1.02) * .985), (0, -e * math.cos(1.02), -z * math.sin(1.02)), (1, 0, 0)), .90, .225, 's_airlock' if x < 5 else '') for x in (0,) for z in (-1, 1)]; [m.box(1.0, .30, .05, 'i_gasket', frame((0, e * (r * math.cos(1.02) - .02), z * r * math.sin(1.02) * 1.0), (0, -e * math.cos(1.02), -z * math.sin(1.02)), (1, 0, 0)), inset=.01) for z in (-1, 1)] if False else None
            m.lat([(3.55, h + .01), (3.50, h - .07), (3.62, h - .07), (3.67, h + .01)], 60, 'light', axis_frame((0, 0, 0), (0, e, 0), (0, 0, 1)))
        else:
            m.box(2.4, 1.5, .10, 'i_wallb', frame((0, r + .02, 0), (0, -1, 0), (1, 0, 0)), inset=.04); m.screen(frame((0, r - .08, .05), (0, -1, 0), (1, 0, 0)), 1.7, .95, 2); [m.box(.10, 1.9, .04, 'i_light', frame((x, r * .985, 0), (0, -1, 0), (1, 0, 0)), inset=.01) for x in (-1.7, 1.7)]
    for s in (-1, 1):
        A = axis_frame((0, 0, 0), (s, 0, 0), (0, 1, 0)); m.lat([(X1 - .02, r + .01), (2.75, 2.88), (3.2, 2.34), (3.62, 2.2)], 64, 'wall', A); m.lat([(X1 + .2, r + .25), (2.9, 3.13), (3.4, 2.6), (3.62, 2.5)], 48, 'outer', A); m.lat([(X1 - .10, r + .02), (X1 - .10, r - .07), (X1 - .08, r - .09), (X1 + .08, r - .13), (X1 + .12, r - .06)], 72, 'frame', A); [(m.box(.42, .24 if i % 2 else .42, .12, 'i_wallb', (F2 := frame((s * (X1 + .30), 2.72 * math.cos(q), 2.72 * math.sin(q)), (-s * .43, -.90 * math.cos(q), -.90 * math.sin(q)), (0, -math.sin(q), math.cos(q)))) @ T4(0, 0, -.06), inset=.015), m.q(F2 @ T4(0, 0, .06), .34, .17 if i % 2 else .34, ['tri', 'stop', 'n2', 'caution', 'unit', 'info', 'fan', 'stop'][i])) for i, q in enumerate(np.arange(0, 6.2, PI / 4) + .39)]
        m.box(3.4, .16, .05, 'i_light', frame((0, 0, s * (r - .0)), (0, 0, -s), (1, 0, 0)), inset=.012); [m.box(3.6, .06, .08, 'i_dark', frame((0, y, s * (r - .0)), (0, 0, -s), (1, 0, 0)), inset=.015) for y in (-.14, .14)]
        for y in (-.55, .55): z = s * (math.sqrt(r * r - y * y) - .22); m.tube([(-1.7, y, z), (1.7, y, z)], .024, 'yellow', 12); [m.cyl((x, y, z), (x, y * 1.05, z + s * .2), .015, 'steel', 8) for x in (-1.5, 0, 1.5)]
    return m
def hub():
    """the turning collar in the tunnel: four lift doors"""
    m = K(71); r = 2.35; hw = 1.7
    for k in range(4):
        a = k * PI / 2; n = np.array((0, math.cos(a), math.sin(a))); t = np.cross(n, (1, 0, 0)); M = lambda x, u, d: frame(np.array((x, 0, 0)) + t * u + n * (r + d), -n, (1, 0, 0)); w = 2 * r * math.tan(PI / 4) * .72
        for x, l in ((-1.32, .72), (1.32, .72)): m.box(l, w, .12, 'i_wall', M(x, 0, .12), inset=.02)
        for u in (-1, 1): m.box(1.92, w / 2 - .82, .12, 'i_wallb', M(0, u * (w / 4 + .41), .12), inset=.02); m.box(1.9, .10, .22, 'i_steel', M(0, u * .82, .12), inset=.02); m.box(.10, 1.64, .22, 'i_steel', M(u * .95, 0, .12), inset=.02); m.box(1.5, .05, .02, 'i_light', M(0, u * .95, .0), inset=.004)
        [m.box(.93, 1.62, .06, 'i_steel', M(u * .47, 0, .20), inset=.02) for u in (-1, 1)]; [m.box(.05, 1.3, .02, 'i_dark', M(u * .06, 0, .14), inset=.006) for u in (-1, 1)]; m.box(.24, .24, .02, 'i_screen', M(0, .0, .139), inset=.004) if False else None; [(m.strip(M(u * .47, .60, .14), .80, .09, 'hazard', .004), m.strip(M(u * .47, -.60, .14), .80, .09, 'hazard', .004)) for u in (-1, 1)]; m.q(M(0, .82 + .30, 0) @ T4(0, 0, .003), .72, .18, 's_lift'); m.q(M(-1.32, .3, 0), .30, .30, 'unit'); m.q(M(1.32, .3, 0), .28, .14, 'stop'); m.q(M(1.32, -.3, 0), .36, .27, 'grille'); m.q(M(-1.32, -.35, 0), .28, .28, 'breaker'); m.screws(M(-1.32, 0, 0), .72, w, .05, 2, 4); m.screws(M(1.32, 0, 0), .72, w, .05, 2, 4)
        b = a + PI / 4; n2 = np.array((0, math.cos(b), math.sin(b))); m.box(3.3, 1.15, .06, 'i_gasket', frame(n2 * (r * 1.20 + .1), -n2, (1, 0, 0)), inset=.01); [m.cushion(frame(n2 * (r * 1.20 + .04) + np.array((d, 0, 0)), -n2, (1, 0, 0)), 1.08, 1.10) for d in (-1.09, 0, 1.09)]; m.tube([(-1.3, *(n2 * (r * 1.2 - .22))[1:]), (1.3, *(n2 * (r * 1.2 - .22))[1:])], .024, 'yellow', 12); [m.cyl((x, *(n2 * (r * 1.2 - .22))[1:]), (x, *(n2 * r * 1.2)[1:]), .015, 'steel', 8) for x in (-1.1, 0, 1.1)]
    for s in (-1, 1): m.lat([(s * hw, 1.9), (s * hw, 3.1), (s * (hw + .14), 3.1), (s * (hw + .14), 1.9)][::s], 60, 'gun', axis_frame((0, 0, 0), (1, 0, 0)), closed=True); m.lat([(s * (hw - .01), 1.92), (s * (hw - .03), 1.98), (s * (hw - .01), 2.04)], 60, 'light', axis_frame((0, 0, 0), (1, 0, 0)))
    m.lat([(-hw - .1, 3.05), (hw + .1, 3.05), (hw + .1, 3.25), (-hw - .1, 3.25)], 48, 'outer', axis_frame((0, 0, 0), (1, 0, 0)), closed=True); return m
def airlock():
    m = K(73); Lt = 8.; r = 2.3; octo(m, -Lt / 2, Lt / 2, r, mats=('wall', 'wall', 'cush', 'wallb'), seg=3); case8(m, -Lt / 2, Lt / 2, r); corners(m, -Lt / 2 + .1, Lt / 2 - .1, r, (0, 3, 4, 7), 'lightc'); ribs8(m, (-Lt / 2 + .12, -Lt / 6, Lt / 6, Lt / 2 - .12), r)
    # outer hatch (+X), shut: braces, wheel, window, locking pins, hazard marks
    H2 = axis_frame((Lt / 2, 0, 0), (-1, 0, 0), (0, 0, 1)); F = frame((Lt / 2, 0, 0), (-1, 0, 0), (0, -1, 0)); m.lat([(-.3, .001), (-.3, 2.7), (0, 2.7), (0, 1.62), (.12, 1.58), (.16, 1.45), (.16, .001)], 60, 'wall', H2); m.lat([(0, 1.64), (.10, 1.66), (.10, 1.78), (0, 1.80)], 60, 'gasket', H2)
    for q in np.arange(PI / 4, 6.28, PI / 2): m.box(.92, .22, .06, 'i_wall', F @ spin(q) @ T4(.90, 0, .155), inset=.03)
    m.lat([(.16, .42), (.22, .38), (.24, .32), (.24, .001)], 40, 'wall', H2); m.lat([(.23, .07), (.42, .06), (.42, .001)], 20, 'gasket', H2); m.torus(.42, .30, .026, 'i_dark', H2, 44, 10); [m.cyl((Lt / 2 - .41, .04 * math.cos(q), .04 * math.sin(q)), (Lt / 2 - .43, .29 * math.cos(q), .29 * math.sin(q)), .016, 'dark', 10) for q in (.5, .5 + 2 * PI / 3, .5 + 4 * PI / 3)]
    m.lat([(.16, .24), (.21, .23), (.21, .17), (.15, .16)], 32, 'gasket', F @ T4(0, .98) @ axis_frame((0, 0, 0), (0, 0, 1), (1, 0, 0))); m.lat([(.175, .165), (.175, .001)], 32, 'dark', F @ T4(0, .98) @ axis_frame((0, 0, 0), (0, 0, 1), (1, 0, 0)))
    m.strip(F @ T4(0, -.95, .16), .80, .09); m.q(F @ T4(0, -.72, .16), .36, .18, 'caution'); m.q(F @ T4(-.95, 0, .16), .24, .18, 'info'); m.q(F @ T4(.95, 0, .16), .24, .24, 'n1')
    for q in np.arange(PI / 12, 6.28, PI / 6): c, s = math.cos(q), math.sin(q); m.box(.30, .16, .14, 'i_gasket', frame((Lt / 2 - .10, 1.62 * c, 1.62 * s), (-1, 0, 0), (0, c, s)), inset=.02); m.cyl((Lt / 2 - .20, 1.50 * c, 1.50 * s), (Lt / 2 - .20, 1.74 * c, 1.74 * s), .035, 'steel', 12)
    m.q(frame((Lt / 2 - .001, 0, 2.0), (-1, 0, 0), (0, -1, 0)), 1.0, .25, 's_airlock')
    for x, c in ((2.0, 'red'), (-2.0, 'red')): m.lat([(0, .11), (.08, .11), (.14, .06), (.14, .001)], 24, c, axis_frame((x, 0, r - .06), (0, 0, -1), (1, 0, 0))); m.lat([(0, .15), (.03, .15), (.03, .10)], 24, 'steel', axis_frame((x, 0, r - .06), (0, 0, -1), (1, 0, 0)))
    for s in (-1, 1): # lockers for the suits, gauges, oxygen
        for i, x in enumerate((-2.67, 0)):
            for e in (-1, 1): M = frame((x + e * .60, s * (r + .02), 0), (0, -s, 0), (s, 0, 0)); m.box(1.12, 1.5, .40, 'i_wall', M, inset=.03); D = M @ T4(0, 0, .40); m.q(D @ T4(0, .48), .30, .40, 'slats'); m.q(D @ T4(.38, -.05), .12, .18, 'latch'); m.q(D @ T4(-.12, .02), .26, .26, ['n1', 'n2', 'n3', 'n4'][i * 2 + (e > 0)]); m.q(D @ T4(0, -.45), .36, .18, 'info' if e > 0 else 'stop'); m.screws(D, 1.12, 1.5, .07, 2, 3)
        M = frame((2.67, s * (r + .0), 0), (0, -s, 0), (s, 0, 0)); m.box(1.7, 1.2, .12, 'i_desk', M, inset=.02); D = M @ T4(0, 0, .12); m.mfd(D @ T4(-.42, .22), .66, .44, 1 if s > 0 else 3); m.q(D @ T4(.42, .22), .52, .52, 'unit'); m.q(D @ T4(-.42, -.32), .62, .31, 'btn'); m.q(D @ T4(.42, -.32), .60, .15, 's_oxygen'); m.tube([(1.75, s * 1.9, 1.35), (2.1, s * 1.65, 1.15), (2.67, s * 1.6, 1.0), (3.2, s * 1.65, 1.15), (3.5, s * 1.9, 1.35)], .035, 'caby', 12)
    for y in (-.45, .45): m.strip(GF(2.67, y, -r + .02), 1.8, .10)
    return m
def lift():
    """the cabin: round, padded, a window at the back, open towards -Y (doors are separate)"""
    m = K(79); R = 1.45; h = 2.45; Z = axis_frame((0, 0, 0), (0, 0, 1), (0, -1, 0)); g = .56; wg = .42
    for a0, a1 in ((PI / 2 + g, 3 * PI / 2 - wg), (3 * PI / 2 + wg, 5 * PI / 2 - g)): m.lat([(0, R), (.9, R), (.9, R - .02), (.92, R - .02), (.92, R), (h, R), (h, R + .1), (0, R + .1)], 30, 'wall', Z, a0=a0, a1=a1, closed=True, caps=True)
    for z0, z1 in ((0, .85), (2.05, h)): m.lat([(z0, R), (z1, R), (z1, R + .1), (z0, R + .1)], 14, 'wallb', Z, a0=3 * PI / 2 - wg, a1=3 * PI / 2 + wg, closed=True, caps=True)
    m.lat([(.85, R + .06), (2.05, R + .06)], 14, 'glass', Z, a0=3 * PI / 2 - wg, a1=3 * PI / 2 + wg)
    m.lat([(0, .001), (0, R + .1), (-.06, R + .1), (-.06, .001)], 48, 'floor', Z, closed=True); m.lat([(h, R + .1), (h, 1.05), (h + .05, 1.05), (h + .05, .001), (h + .1, .001), (h + .1, R + .1)], 48, 'ceil', Z, closed=True); m.lat([(h + .012, .98), (h - .012, .92), (h + .012, .86)], 48, 'light', Z); m.lat([(1.0, R - .02), (1.02, R - .06), (1.04, R - .02)], 30, 'copper', Z, a0=PI / 2 + g + .1, a1=3 * PI / 2 - wg - .05); m.lat([(1.0, R - .02), (1.02, R - .06), (1.04, R - .02)], 30, 'copper', Z, a0=3 * PI / 2 + wg + .05, a1=5 * PI / 2 - g - .1)
    a = -PI / 2 + g + .32; m.screen(frame((math.cos(a) * (R - .02), math.sin(a) * (R - .02), 1.45), (-math.cos(a), -math.sin(a), 0), (-math.sin(a), math.cos(a), 0)), .28, .40, 5); a2 = -PI / 2 - g - .32; m.q(frame((math.cos(a2) * (R - .05), math.sin(a2) * (R - .05), 1.40), (-math.cos(a2), -math.sin(a2), 0), (-math.sin(a2), math.cos(a2), 0)), .30, .30, 'unit'); m.q(GF(0, -.95), .60, .15, 's_lift'); return m
LOW = [(0, 0), (.34, 0), (.34, .60), (.72, .68), (.72, .745), (.38, .855), (.27, 1.11), (0, 1.13)]     # a desk that lets you look out over it
def quadframe(p):
    """four corners in space (against the clock, seen from inside) -> a frame in their middle and the corners in it"""
    p = np.asarray(p, float); o = p.mean(0); n = unit(np.cross(p[2] - p[0], p[3] - p[1])); M = frame(o, n, p[1] - p[0]); return M, (p - o) @ M[:3, :2]
def bridge():
    """flight deck. Weightless, but everything has a floor. The front is -X, the way in is behind"""
    m = K(83); fl = -2.1; W, H = 4.6, 3.1; X0, X1 = 1.2, 7.8; g = m.r; m.base = T4(0, 0, fl); b = (X1 - X0) / 3; c = b - .24; P = prof(W, W, H)
    A = [(X0, W), (-1.0, 3.7), (-2.3, 1.5)]; lv = dict(f=(0., A), s=(.85, A), h=(H - .70, [(X0, W), (-.95, 3.65), (-2.2, 1.47)]), t=(H, [(X0, W - .85), (-.15, 2.75), (-1.0, 1.1)]))
    ring = lambda k: [np.array((x, y, lv[k][0])) for x, y in lv[k][1]] + [np.array((x, -y, lv[k][0])) for x, y in lv[k][1][::-1]]; f, sl, hd, tp = (ring(k) for k in 'fsht')
    for i in range(5): # five faces: wall below, big pane, sloping pane above
        a, d = i + 1, i; M, O = quadframe([f[a], f[d], sl[d], sl[a]][::1] if False else [f[d], f[a], sl[a], sl[d]]); k = 1 if M[:3, 2] @ (np.array((2., 0, 1.)) - M[:3, 3]) > 0 else -1; flip = lambda q: q if k > 0 else [q[1], q[0], q[3], q[2]]
        M, O = quadframe(flip([f[d], f[a], sl[a], sl[d]])); m.holed(M, O, .10, .05, 'gun', .02, 0); m.niche(M @ T4(0, 0, -.015), O[:, 0].max() * 2 - .16, O[:, 1].max() * 2 - .16, .02, 'gasket')
        for lo, hi, mg in ((sl, hd, .15), (hd, tp, .13)):
            M, O = quadframe(flip([lo[d], lo[a], hi[a], hi[d]])); I_ = m.holed(M, O, mg, .17, 'gun', .40, .075, 'gasket', 5, .05); V = (np.column_stack([I_, np.full(len(I_), -.26), np.ones(len(I_))]) @ M.T)[:, :3]; m.add(V, [tuple(range(len(I_)))], (I_ * 1.)[None], 'i_glass')
            e = shrink(O, .055); [m.q(M @ T4(*(e[q] + (e[(q + 1) % 4] - e[q]) * t), .05), .032, .032, 'bolt') for q in range(4) for t in np.arange(0, 1, .14)]
            if lo is sl: # a bar beside each pane
                p, q = (I_[I_[:, 0] > 0].mean(0)[0] * 0 + O[1] * .5 + O[2] * .5), 0; q = shrink(O, .07); u = (q[1] + q[2]) / 2; v = unit(q[2] - q[1]); m.grab((M @ (*(u - v * .22), .05, 1))[:3], (M @ (*(u + v * .22), .05, 1))[:3], M[:3, 2], .06, .014, 'orange', .04)
    for i in range(6): # struts between the faces
        pts = [f[i], sl[i], hd[i], tp[i]]; [m.beam(p, q, .17, .20, 'i_frame', (np.array((2.5, 0, p[2])) - p) * (1, 1, .3)) for p, q in zip(pts, pts[1:])]
    [m.beam(p, q, .13, .15, 'i_frame', (0, 0, 1)) for r in (sl, hd, tp) for p, q in zip(r, r[1:])]
    m.add(np.array([(x, y, H) for x, y in lv['t'][1]] + [(x, -y, H) for x, y in lv['t'][1][::-1]]), [tuple(range(6))[::-1]], np.zeros((1, 6, 2)), 'i_gun'); m.add(np.array([(x, y, -.012) for x, y in A] + [(x, -y, -.012) for x, y in A[::-1]]), [tuple(range(6))], np.array([[(x, y) for x, y in A] + [(x, -y) for x, y in A[::-1]]]), 'i_floor')
    # behind the panes: ribs, padding, racks, stations on both sides
    for i in range(3):
        x = X0 + b * (i + .5)
        for s in (-1, 1): side(m, x, s, W, H, [(console, dict(chair=False)), [fire, rack][s > 0], pads][i], c, i, 'light', 'gun')
        for y in np.arange(-3, 3.1, 1.24): m.panel(CF(x, y, H), c, 1.22, 'gun'); m.q(CF(x, y, H - .05), .52, .39, g.choice(['grille', 'hatch'])) if abs(y) < 2 and g.random() < .7 else None
        for s in (-1, 1): m.box(1.55, .16, .05, 'i_gasket', CF(x, s * 1.86, H - .05), inset=.012); m.box(1.45, .10, .012, 'i_light', CF(x, s * 1.86, H - .10), inset=.003)
        for k in range(7): y = -3.6 + 1.2 * k; m.b(x, y, -.06, b - .012, 1.188, .06, 'plate' if (k + i) % 2 else 'floor', .006); m.screws(GF(x, y), b, 1.19, .07, r=.034)
    for i in range(4):
        q = X0 + b * i; q -= .14 * (i == 3); m.rib(q, P, .26); m.b(q, 0, -.04, .28, 2 * W - 1., .052, 'frame', .008)
        for s in (-1, 1): post(m, q, s, W, H)
    for s in (-1, 1): # pipes and ducts under the ceiling
        for y, z, rr, mt in ((2.75, .20, .105, 'steel'), (3.02, .16, .045, 'copper'), (3.14, .15, .035, 'steel'), (3.25, .17, .040, 'gasket'), (.95, .14, .05, 'steel'), (.82, .12, .026, 'cabr'), (.75, .12, .024, 'caby'), (.68, .12, .024, 'cabb')): m.tube([(x, s * y, H - z) for x in np.linspace(X0 - .9 if y < 1 else X0 + .1, X1 - .1, 6)], rr, mt, 16 if rr > .06 else 8)
        for x in np.arange(X0 + .4, X1, .22): m.lat([(-.02, .105), (-.012, .118), (.012, .118), (.02, .105)], 20, 'steel', axis_frame((x, s * 2.75, H - .20), (1, 0, 0)))
        for x in np.arange(X0 + .5, X1, 1.1): m.box(.05, .62, .02, 'i_frame', CF(x, s * 3.08, H - .27), inset=.004); m.box(.05, .42, .02, 'i_frame', CF(x, s * .81, H - .20), inset=.004)
        m.grab((X0 + .5, s * 1.45, H - .05), (X0 + 2.3, s * 1.45, H - .05), (0, 0, -1), .16, .026, 'steel', .12); m.grab((X0 + 3.2, s * 1.45, H - .05), (X0 + 5.6, s * 1.45, H - .05), (0, 0, -1), .16, .026, 'steel', .12)
        for x in (X0 + 1.13,): F = frame((x, s * 3.15, H - .62), (0, -s * .75, -.70), (s, 0, 0)); m.box(1.9, .74, .12, 'i_gun', F @ T4(0, 0, -.12), inset=.03, bottom=True); [m.q(F @ T4(q), .92, .613, ['sw1', 'sw2'][q > 0]) for q in (-.47, .47)]
    # switches over the pilots
    F = frame((.55, 0, H - .42), (.45, 0, -1), (0, 1, 0)); m.box(2.9, .78, .30, 'i_gun', F @ T4(0, 0, -.30), inset=.06, bottom=True); [m.q(F @ T4(q), .90, .60, n) for q, n in ((-.94, 'sw1'), (0, 'sw2'), (.94, 'sw1'))]; F = frame((-.35, 0, H - .56), (.9, 0, -.45), (0, 1, 0)); m.box(1.7, .40, .22, 'i_gun', F @ T4(0, 0, -.22), inset=.04, bottom=True); m.q(F @ T4(-.55), .32, .32, 'breaker'); m.q(F @ T4(.55), .32, .32, 'unit'); m.mfd(F, .52, .26, 5, False)
    # desks along the panes
    for i in (0, 1, 2, 3, 4):
        p, q = f[i], f[i + 1]; o = (p + q) / 2; n = unit(np.cross((0, 0, 1), q - p)); n = n if n @ (np.array((2., 0, 0)) - o) > 0 else -n; l = np.linalg.norm(q - p) - (.52 if i in (0, 4) else .62); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(n, (0, 0, 1)), n, (0, 0, 1), o + n * .06; m.prism(M, LOW, l, 'desk'); S_ = PF(M, LOW[5], LOW[6]); T_ = PF(M, LOW[4], LOW[5]); B_ = PF(M, LOW[1], LOW[2])
        k = max(2, round(l / .62)); [m.mfd(S_ @ T4(l * ((j + .5) / k - .5)), l / k - .14, .20, int((i * 3 + j * 2) % 8), False) if (j + i) % 3 != 2 or k < 3 else m.q(S_ @ T4(l * ((j + .5) / k - .5)), .33, .22, 'sw1') for j in range(k)]
        k = max(2, round(l / .60)); [m.q(T_ @ T4(l * ((j + .5) / k - .5)), *[(.50, .25), (.60, .24), (.26, .26), (.42, .28)][(j + i) % 4], ['btn', 'kbd', 'stick', 'sw2'][(j + i) % 4]) for j in range(k)]; [m.q(B_ @ T4(l * u), .52, .39, n) for u, n in ((-.25, 'grille'), (.25, 'hatch'))]
        for j in range(k):
            if (j + i) % 4 == 2: Q = T_ @ T4(l * ((j + .5) / k - .5)); m.cyl((Q @ (0, 0, .01, 1))[:3], (Q @ (0, .02, .11, 1))[:3], .012, 'dark', 12); m.puff(Q @ T4(0, .02, .09), .05, .06, .09, 'dark', 5, 5, 3., False)
    SE = lambda x, y, d: frame((x, y, 0), (0, 0, 1), np.cross((d[0], d[1], 0), (0, 0, 1)))   # a seat at x, y that looks along d
    for y in (-1.05, 1.05): m.seat(SE(-.62, y, (-1, 0))); spot(m, -.62, y, 1.22, (-1, 0), 'Take the seat', .16, fl)
    m.prism(np.array([[0, -1, 0, -1.12], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]) @ np.array([[0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]), [(-.55, 0), (.55, 0), (.55, .58), (.10, .66), (-.35, .82), (-.55, .82)], .46, 'desk') if False else None
    m.b(-.95, 0, 0, 1.0, .46, .62, 'desk', .05); m.q(GF(-.72, 0, .62), .40, .20, 'btn', turn=1) if False else m.q(frame((-.72, 0, .62), (0, 0, 1), (0, 1, 0)), .40, .20, 'btn'); m.q(frame((-1.05, 0, .62), (0, 0, 1), (0, 1, 0)), .40, .267, 'sw2'); [m.q(frame((-.95, e * .23, .32), (0, e, 0), (-e, 0, 0)), .50, .375, 'hatch') for e in (-1, 1)]
    for s in (-1, 1): m.seat(SE(X0 + 1.13, s * 3.2, (0, s))); spot(m, X0 + 1.13, s * 3.2, 1.22, (0, s), 'Take the seat', .16, fl); m.seat(SE(.15, s * 2.65, (-.62, s * .78))); spot(m, .15, s * 2.65, 1.22, (-.62, s * .78), 'Take the seat', .16, fl)
    for x, y in [(-.62, -1.05), (-.62, 1.05), (X0 + 1.13, 3.2), (X0 + 1.13, -3.2)]: # mats and yellow lines on the floor
        m.b(x, y, 0, 1.5, 1.5, .012, 'ridge', .004); [m.b(x + q * .82, y, 0, .05, 1.69, .012, 'yellow', .002) for q in (-1, 1)]; [m.b(x, y + q * .82, 0, 1.58, .05, .012, 'yellow', .002) for q in (-1, 1)]
    # the plotting table
    tx = 4.75; V = np.array([[0, 1, 0, tx], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.]]); oct_ = lambda l, w, k: [(-l + k, -w), (l - k, -w), (l, -w + k), (l, w - k), (l - k, w), (-l + k, w), (-l, w - k), (-l, -w + k)]
    m.prism(V @ np.array([[1, 0, 0, .06], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]), oct_(.72, .52, .18), .12, 'frame'); m.prism(V @ T4(.42), oct_(.64, .44, .16), .62, 'gun'); m.prism(V @ T4(.80), oct_(.92, .70, .24), .15, 'desk'); m.mfd(frame((tx, 0, .875), (0, 0, 1), (0, 1, 0)), .92, 1.10, 0, False); [m.q(frame((tx + e * .76, 0, .875), (0, 0, 1), (0, 1, 0)), .44, .22, n) for e, n in ((-1, 'btn'), (1, 'sw2'))]
    for e in (-1, 1): m.q(frame((tx, e * .44, .42), (0, e, 0), (-e, 0, 0)), .60, .45, 'grille' if e > 0 else 'hatch'); m.q(frame((tx + e * .64, 0, .42), (e, 0, 0), (0, e, 0)), .48, .36, 'hatch'); m.grab((tx - .5, e * .70, .80), (tx + .5, e * .70, .80), (0, e, 0), .07, .017)
    # the wall behind, with the way in
    O = np.array([(-1.75, 0), (1.75, 0), (1.75, H), (-1.75, H)]); I0 = np.array([(-1.02, .20), (1.02, .20), (1.02, 2.92), (-1.02, 2.92)]); M = frame((X1, 0, 0), (-1, 0, 0), (0, -1, 0)); m.holed(M, O, 0, .32, 'gun', .10, .09, 'gasket', 6, .06, hole=I0); M2 = frame((X1 + .12, 0, 0), (1, 0, 0), (0, 1, 0)); m.holed(M2, [(-2.6, -.6), (2.6, -.6), (2.6, 4.8), (-2.6, 4.8)], 0, .32, 'wall', .015, .09, 'gasket', 6, .03, hole=I0); m.q(M2 @ T4(0, 3.25, .03), 1.0, .25, 's_flight'); m.strip(M2 @ T4(0, .06, .03), 1.6, .10); [m.q(M2 @ T4(e * 1.40, 1.7, .03), .34, .34, 'unit' if e > 0 else 'n1') for e in (-1, 1)]   # the last one is what the junction sees
    m.screws(M, 0, 0, 0, 1, 1) if False else None
    for s in (-1, 1):
        for z0, z1, w1 in ((0, .95, W - .45), (.95, 1.75, W), (1.75, 2.42, W), (2.42, H, W - .75)): w = w1 - 1.75; F = frame((X1, s * (1.75 + w / 2), (z0 + z1) / 2), (-1, 0, 0), (0, -1, 0)); m.cushion(F, w, z1 - z0) if z0 == .95 else m.panel(F, w, z1 - z0, 'gun')
        F = lambda y, z: frame((X1 - .05, s * y, z), (-1, 0, 0), (0, -1, 0)); m.q(F(2.6, .5), .62, .465, 'hatch'); m.q(F(3.5, .5), .46, .46, 'breaker'); m.q(F(2.6, 2.08), .78, .52, 'sw1'); m.q(F(3.6, 2.08), .46, .46, 'unit'); m.q(F(2.1, 2.08), .20, .20, 'tri'); m.grab((X1 - .06, s * 1.28, 1.0), (X1 - .06, s * 1.28, 1.8), (-1, 0, 0), .09, .02, 'yellow')
    m.q(frame((X1 - .06, 0, 3.01), (-1, 0, 0), (0, -1, 0)), .60, .15, 's_flight'); m.strip(GF(X1 - .5, 0), 2.0, .12) if False else m.strip(frame((X1 - .42, 0, 0), (0, 0, 1), (0, 1, 0)), 2.0, .12)
    for s in (-1, 1): # papers in holders on the side walls
        for q in range(3): m.box(.22, .30, .012, 'i_white', frame((X0 + b * 2.5 + (q - 1) * .30, s * (W - .115), 1.50), (0, -s, .12), (s, 0, 0)), inset=.002); m.box(.10, .035, .02, 'i_steel', frame((X0 + b * 2.5 + (q - 1) * .30, s * (W - .125), 1.64), (0, -s, .12), (s, 0, 0)), inset=.004)
    m.b((X0 + X1) / 2, 0, H + .02, X1 - X0 + .2, 2 * W + .8, .2, 'outer', 0, bottom=True); m.b((X0 + X1) / 2, 0, -.40, X1 - X0 + .2, 2 * W + .8, .2, 'outer', 0, bottom=True); [m.b((X0 + X1) / 2, s * (W + .75), -.2, X1 - X0 + .2, .2, H + .4, 'outer', 0, bottom=True) for s in (-1, 1)]
    for x, y, t in ((-.9, 0, 'engines'), (.0, 3.2, 'lights'), (.0, -3.2, 'wings'), (4.75, 0, 'spin')): spot(m, x, y, 1.1, (-1, 0), '', .19 if t != 'spin' else .16, fl, t)
    m.base = np.eye(4); return m

# ---- more weightless rooms
def view():
    """a tunnel piece with four long windows"""
    m = K(103); Lt = 8.; r = 2.1; w = 2 * r * math.tan(PI / 8); m.r.random(3); octo(m, -Lt / 2, Lt / 2, r, skip=(0, 2, 4, 6), mats=('pad', 'wall', 'wallb', 'wall'), seg=4); F = lambda k, x, u, d: (lambda n: frame(np.array((x, 0, 0)) + np.cross(n, (1, 0, 0)) * u + n * (r + d), -n, (1, 0, 0)))(np.array((0, math.cos(k * PI / 4), math.sin(k * PI / 4))))
    for k in (0, 2, 4, 6):
        for x in (-3.72, 3.72): m.box(.55, w, .30, 'i_wallb', F(k, x, 0, .30), inset=.02, bottom=True)
        for u in (-1, 1): m.box(6.9, .20, .30, 'i_steel', F(k, 0, u * (w / 2 - .10), .30), inset=.02, bottom=True)
        for x in (-1.15, 1.15): m.box(.10, w - .3, .24, 'i_steel', F(k, x, 0, .30), inset=.02, bottom=True)
        P = [(M := F(k, x, u, .22))[:3, 3] for x, u in ((-3.45, -w / 2 + .2), (3.45, -w / 2 + .2), (3.45, w / 2 - .2), (-3.45, w / 2 - .2))]; m.pane(P, 'glass')
    for k in range(8):
        a = (k + .5) * PI / 4; n = np.array((0, math.cos(a), math.sin(a))); R = r / math.cos(PI / 8); m.box(Lt - 1.2, .08, .03, 'i_light', frame(n * (R - .10), -n, (1, 0, 0)), inset=.006) if k % 2 else m.tube([(-Lt / 2 + .5, *(n * (R - .30))[1:]), (Lt / 2 - .5, *(n * (R - .30))[1:])], .022, 'copper', 12)
    X8 = axis_frame((0, 0, 0), (1, 0, 0), (0, math.cos(PI / 8), math.sin(PI / 8)))
    for x in (-Lt / 2, Lt / 2 - .001): m.lat([(x - .10, r * 1.082 + .02), (x - .08, r * 1.082 - .14), (x + .08, r * 1.082 - .14), (x + .10, r * 1.082 + .02)], 8, 'steel', X8)
    for k in (1, 3, 5, 7): a = k * PI / 4; n = np.array((0, math.cos(a), math.sin(a))); m.box(Lt, w + .1, .2, 'i_outer', frame(n * (r + .36), -n, (1, 0, 0)), inset=0, bottom=True)
    return m
def cargo():
    m = K(107); Lt = 16.; r = 4.4; w = 2 * r * math.tan(PI / 8); octo(m, -Lt / 2, Lt / 2, r, mats=('wallb', 'wall', 'wallb', 'wall'), seg=6); X8 = axis_frame((0, 0, 0), (1, 0, 0), (0, math.cos(PI / 8), math.sin(PI / 8))); m.lat([(-Lt / 2, r * 1.09 + .12), (Lt / 2, r * 1.09 + .12), (Lt / 2, r * 1.09 + .3), (-Lt / 2, r * 1.09 + .3)], 8, 'outer', X8, closed=True); g = m.r
    for e in (-1, 1): X = axis_frame((e * Lt / 2, 0, 0), (-e, 0, 0), (0, math.cos(PI / 8), math.sin(PI / 8))); m.lat([(.02, 2.28), (.02, r * 1.12), (.30, r * 1.09), (.30, 2.9), (.40, 2.75), (.40, 2.35), (.34, 2.25)], 8, 'wall', X, closed=True); m.lat([(.38, 2.42), (.46, 2.50), (.38, 2.58)], 8, 'orange', X)   # nothing may stick out: two holds stand end to end
    for k in range(8):
        a = k * PI / 4; n = np.array((0, math.cos(a), math.sin(a))); b = a + PI / 8; n2 = np.array((0, math.cos(b), math.sin(b))); m.box(Lt - 1.5, .10, .03, 'i_light', frame(n2 * (r / math.cos(PI / 8) - .12), -n2, (1, 0, 0)), inset=.006) if k % 2 else None
        x = -Lt / 2 + .9
        while x < Lt / 2 - 1.2:
            l = g.uniform(1.0, 2.1); h = g.uniform(.7, 1.5); ww = g.uniform(1.7, w - .7); c = g.choice(['clothb', 'orange', 'wall', 'desk', 'wallb', 'gun'], p=[.12, .10, .24, .20, .20, .14]); M = frame(np.array((x + l / 2, 0, 0)) + n * r, -n, (1, 0, 0)); m.box(l - .08, ww, h, 'i_' + c, M, inset=.05); T = lambda dx, dy, dz: M @ np.array([[1, 0, 0, dx], [0, 1, 0, dy], [0, 0, 1, dz], [0, 0, 0, 1.]])
            [m.box(.06, ww + .05, h + .03, 'i_dark', T(d * l * .28, 0, 0), inset=.014) for d in (-1, 1)]; [m.box(.12, .10, .10, 'i_steel', T(e * (l / 2 - .10), f * (ww / 2 - .08), h - .07), inset=.02) for e in (-1, 1) for f in (-1, 1)]; m.q(T(0, 0, h), .26, .26, g.choice(['n1', 'n2', 'n3', 'n4'])); m.q(T(0, -ww * .30, h), .30, .15, g.choice(['stop', 'caution', 'info'])); m.q(T(0, ww * .24, h), .24, .18, 'info'); x += l + g.uniform(.05, .5)
    for a in (0, PI / 2, PI, 1.5 * PI): n = np.array((0, math.cos(a + .39), math.sin(a + .39))) * 2.15; m.tube([(-Lt / 2 + .4, *n[1:]), (Lt / 2 - .4, *n[1:])], .026, 'copper', 12); [m.cyl((x, *n[1:]), (x, *(n * 2.05)[1:]), .02, 'steel', 8) for x in (-6, 0, 6)]
    return m
def reactor():
    """the engine room. The core hangs in the middle, the engines are behind the far wall"""
    m = K(109); r = 12.; x0, x1 = -14., 14.; w = 2 * r * math.tan(PI / 8); g = m.r; X8 = axis_frame((0, 0, 0), (1, 0, 0), (0, math.cos(PI / 8), math.sin(PI / 8))); octo(m, x0, x1, r, mats=('wallb', 'wall', 'wallb', 'dark'), t=.18, seg=10); m.lat([(x0 - .5, r * 1.1 + .2), (x1 + .5, r * 1.1 + .2), (x1 + .5, r * 1.1 + .5), (x0 - .5, r * 1.1 + .5)], 8, 'outer', X8, closed=True)
    A = axis_frame((x0, 0, 0), (1, 0, 0), (0, math.cos(PI / 8), math.sin(PI / 8))); m.lat([(-.5, 2.28), (-.5, r * 1.12), (0, r * 1.1), (0, 7.), (.25, 6.8), (.25, 3.0), (.10, 2.3)], 8, 'wallb', A); m.lat([(.26, 2.9), (.36, 3.0), (.26, 3.1)], 8, 'orange', A); m.lat([(-.52, r * 1.12), (-.52, 2.45)], 8, 'outer', A)
    B = axis_frame((x1, 0, 0), (-1, 0, 0), (0, math.cos(PI / 8), math.sin(PI / 8))); m.lat([(-.5, .001), (-.5, r * 1.12), (0, r * 1.1), (0, .001)], 8, 'dark', B)
    for k in range(7): # the seven engines end here: chambers with a glowing window
        a = (k - 1) * PI / 3 + PI / 6; c = np.array((x1, 0, 0)) + (np.array((0, math.cos(a), math.sin(a))) * 7.2 if k else 0); C = axis_frame(c, (-1, 0, 0), (0, 0, 1)); m.lat([(0, 3.1), (1.2, 3.1), (1.6, 2.7), (2.6, 2.3), (3.2, 1.5), (3.3, .9), (3.1, .8), (3.0, .8), (2.4, 2.1), (0, 2.6)], 44, 'steel', C, closed=True); m.lat([(3.1, .82), (3.12, .001)], 30, 'lightc', C); [m.lat([(d, 3.12 - e), (d + .09, 3.24 - e), (d + .18, 3.12 - e)], 44, 'copper', C) for d, e in ((.2, 0), (.6, 0), (1.0, 0))]
        for q in np.arange(0, 6.2, PI / 4): m.b(0, 0, 0, .01, .01, .01, 'dark') if False else m.cyl(c + np.array((-1.4, 2.95 * math.cos(q), 2.95 * math.sin(q))), c + np.array((-.02, 3.4 * math.cos(q), 3.4 * math.sin(q))), .07, 'steel', 10)
    O = axis_frame((0, 0, 0), (1, 0, 0)); m.lat([(-7.2, .001), (-7.2, .7), (-6.8, .85), (6.8, .85), (7.2, .7), (7.2, .001)], 40, 'lightc', O)       # core: light in a cage of coils
    for x in np.linspace(-6.6, 6.6, 12): m.lat([(x - .26, 1.75), (x - .26, 2.35), (x + .26, 2.35), (x + .26, 1.75)], 56, 'copper', O, closed=True); m.lat([(x - .32, 2.36), (x - .32, 2.52), (x + .32, 2.52), (x + .32, 2.36)], 56, 'dark', O, closed=True)
    for q in np.arange(0, 6.2, PI / 4): c, s = math.cos(q), math.sin(q); m.beam((-7.6, c * 2.68, s * 2.68), (7.6, c * 2.68, s * 2.68), .26, .30, 'i_steel', (0, c, s)); [m.beam((e * 7.4, c * 2.7, s * 2.7), (e * 9.2, c * r * .98, s * r * .98), .30, .34, 'i_wallb', (1, 0, 0)) for e in (-1, 1)]
    for e in (-1, 1): m.lat([(e * 7.2, .9), (e * 7.2, 2.8), (e * 7.9, 2.8), (e * 8.3, 1.8), (e * 8.3, .9)], 48, 'wallb', O, closed=True); m.lat([(e * 8.31, 1.0), (e * 8.36, 1.3), (e * 8.31, 1.6)], 48, 'orange', O); m.lat([(e * 8.3, .001), (e * 8.9, .5), (e * 8.3, .9)][::e], 40, 'steel', O)
    for q in np.arange(PI / 8, 6.28, PI / 4): # pipes from the front wall to the engines, lights and handrails between them
        c, s = math.cos(q), math.sin(q); n = np.array((0, c, s)); t = np.cross(n, (1, 0, 0)); [m.tube([x0 * np.array((1, 0, 0)) + n * (r * 1.0 - .4 - d * .35) + t * (d - 1) * .75, np.array((4, 0, 0)) + n * (r * 1.0 - .4 - d * .35) + t * (d - 1) * .75, np.array((9, 0, 0)) + n * (r * .85) + t * (d - 1) * .6, np.array((13.4, 0, 0)) + n * 8.6 + t * (d - 1) * .6], (.26, .18, .12)[d], ('wallb', 'copper', 'orange')[d], 18) for d in range(3)]
        m.box(11, .22, .06, 'i_lightc', frame(np.array((-6.5, 0, 0)) + n * (r * 1.06) + t * 1.7, -n, (1, 0, 0)), inset=.01); m.tube([(-12.5, *(n * 5.2)[1:]), (11, *(n * 5.2)[1:])], .035, 'copper', 12); [m.cyl((x, *(n * 5.2)[1:]), (x, *(n * (2.8 if abs(x) < 7 else 11.6))[1:]), .03, 'steel', 8) for x in (-11.5, -6, 0, 6, 10)]
    for k in range(8): # control desks around the hatch
        a = k * PI / 4 + PI / 8; n = np.array((0, math.cos(a), math.sin(a))); M = frame(np.array((x0 + .25, 0, 0)) + n * 5.0, (1, 0, 0), np.cross((1, 0, 0), n)); m.box(2.6, 1.5, .5, 'i_wallb', M, inset=.08); [m.screen(M @ np.array([[1, 0, 0, d], [0, 1, 0, .1], [0, 0, 1, .5], [0, 0, 0, 1.]]), .74, .5, int(g.integers(0, 8)), .03) for d in (-.82, 0, .82)]
    return m
def pod():
    """a lookout: half a ball of glass. The way in is -X, the view +X"""
    m = K(113); R = 3.0; O = axis_frame((0, 0, 0), (1, 0, 0)); N = 10; th = [math.radians(q) for q in (90, 62, 36, 12)]
    m.lat([(-2.6, 2.1), (-2.4, 2.25), (-1.4, 2.85), (-.15, R), (.0, R - .02), (.0, R - .16), (-.2, R - .16), (-1.4, 2.7)], 60, 'wall', O) if False else m.lat([(-2.6, 2.1), (-2.3, 2.2), (-1.4, 2.75), (-.2, R - .06), (.0, R - .06)], 60, 'wall', O); m.lat([(-2.7, 2.4), (-2.3, 2.5), (-1.4, 3.0), (-.2, R + .2), (.0, R + .2)], 48, 'outer', O); m.lat([(-.12, R - .10), (-.12, R - .30), (.10, R - .30), (.10, R + .2), (-.12, R + .2)], 60, 'steel', O, closed=True); m.lat([(-.20, R - .32), (-.14, R - .34), (-.14, R - .30)], 60, 'light', O)
    P = lambda t, a, q=R: np.array((q * math.cos(t), q * math.sin(t) * math.cos(a), q * math.sin(t) * math.sin(a)))
    for i in range(3):
        m.lat([(R * math.cos(th[i + 1]) + d, R * math.sin(th[i + 1]) + e) for d, e in ((-.05, .05), (.05, .05), (.05, -.06), (-.05, -.06))], 60, 'steel', O, closed=True)
        for k in range(N):
            a, b = 2 * PI * k / N, 2 * PI * (k + 1) / N; m.beam(P(th[i], a), P(th[i + 1], a), .07, .10, 'i_steel', P(th[i], a)); m.pane([P(th[i], a, R + .02), P(th[i + 1], a, R + .02), P(th[i + 1], b, R + .02), P(th[i], b, R + .02)], 'glass')
    m.lat([(R * math.cos(th[3]) + .02, R * math.sin(th[3])), (R * 1.0 + .02, .001)], 40, 'glass', O)
    for a in np.arange(.4, 6.2, 1.256): c, s = math.cos(a), math.sin(a); m.tube([(-1.7, c * 2.3, s * 2.3), (-.4, c * 2.62, s * 2.62)], .022, 'copper', 12); m.box(.9, .10, .025, 'i_light', frame((-1.9, c * 2.42, s * 2.42), (.55, -c, -s), (1, 0, 0)), inset=.005)
    m.cyl((-1.2, 0, -2.6), (-1.0, 0, -1.4), .06, 'steel', 16); m.lat([(-.55, .001), (-.55, .10), (-.2, .12), (.2, .15), (.75, .17), (.8, .19), (.8, .15)], 32, 'white', axis_frame((-.9, 0, -1.25), (1, 0, .35))); m.lat([(-.72, .05), (-.55, .05)], 18, 'dark', axis_frame((-.9, 0, -1.25), (1, 0, .35))); return m
def cockpit():
    """the shuttle's flight deck, front = -X"""
    m = K(127); f = -1.05
    for s in (-1, 1): m.box(3.2, 1.05, .10, 'i_wallb', frame((.6, s * 1.62, -.55), (0, -s, 0), (1, 0, 0)), inset=.03); m.box(3.2, .52, .10, 'i_wall', frame((.6, s * 1.45, 1.02), (0, -s, -.75), (1, 0, 0)), inset=.03); m.box(2.2, .9, .10, 'i_wall', frame((1.1, s * 1.62, .42), (0, -s, 0), (1, 0, 0)), inset=.03)
    m.b(.6, 0, f - .1, 3.2, 3.3, .1, 'floor', .02); m.box(3.2, 1.7, .10, 'i_ceil', frame((.6, 0, 1.28), (0, 0, -1), (1, 0, 0)), inset=.03); m.box(2.3, 3.3, .12, 'i_wall', frame((2.2, 0, .1), (-1, 0, 0), (0, 0, 1)), inset=.03); m.box(1.7, .9, .05, 'i_wallb', frame((2.08, 0, -.1), (-1, 0, 0), (0, 0, 1)), inset=.03)
    for y0, y1 in ((-1.52, -.80), (-.74, -.03), (.03, .74), (.80, 1.52)): # windscreen
        P = [(-1.32 + .10 * abs(y0), y0, .02), (-1.32 + .10 * abs(y1), y1, .02), (-.92 + .08 * abs(y1), y1 * .94, .92), (-.92 + .08 * abs(y0), y0 * .94, .92)]; m.pane(P[::-1], 'glass')
        for p, q in ((P[0], P[3]), (P[1], P[2])): m.beam(p, q, .07, .10, 'i_dark', (1, 0, 0))
    m.beam((-1.18, -1.62, -.02), (-1.34, 0, -.02), .10, .10, 'i_dark'); m.beam((-1.34, 0, -.02), (-1.18, 1.62, -.02), .10, .10, 'i_dark'); m.beam((-.80, -1.5, .97), (-.94, 0, .97), .12, .12, 'i_dark'); m.beam((-.94, 0, .97), (-.80, 1.5, .97), .12, .12, 'i_dark')
    for s in (-1, 1): P = [(-1.12, s * 1.63, .02), (-.02, s * 1.63, .02), (-.02, s * 1.60, .85), (-.80, s * 1.52, .85)]; m.pane(P if s > 0 else P[::-1], 'glass'); m.beam((-.02, s * 1.62, -.03), (-.02, s * 1.6, .95), .08, .10, 'i_dark', (0, s, 0))
    m.box(3.1, .62, .10, 'i_dark', frame((-1.02, 0, -.30), (.9, 0, .45), (0, 1, 0)), inset=.03); [m.screen(frame((-.93, y, -.27), (.9, 0, .45), (0, 1, 0)), .50, .34, k, .03) for y, k in ((-1.15, 3), (-.58, 0), (0, 2), (.58, 7), (1.15, 1))]; m.box(3.1, .50, .16, 'i_dark', frame((-1.20, 0, .02), (0, 0, 1), (0, 1, 0)), inset=.05); m.b(-1.0, 0, f, .5, 3.1, .62, 'wallb', .04); m.b(-.35, 0, f, .9, .42, .62, 'wallb', .04); [m.box(.05, .05, .02, 'i_' + c, frame((-.62 + i * .10, y, f + .62), (0, 0, 1)), inset=.008) for i in range(6) for y, c in ((-.1, 'glow'), (0, 'red'), (.1, 'lightc'))]
    for s in (-1, 1): y = s * .78; m.seat(frame((.18, y, f), (0, 0, 1), (0, 1, 0))); m.cyl((-.42, y, f + .35), (-.48, y, f + .78), .022, 'steel', 12); m.puff(frame((-.48, y, f + .76), (0, 0, 1), (0, 1, 0)), .07, .07, .10, 'dark', 5, 5, 3., False)
    [m.q(frame((-.62 + .3, 0, f + .625), (0, 0, 1), (0, 1, 0)), .36, .24, 'btn') if False else None]; [m.q(frame((.35, e * .55, 1.275), (0, 0, -1), (0, -1, 0)), .60, .40, 'sw1') if False else None for e in (-1, 1)]; [m.q(frame((.75 + q * .62, s * 1.52, -.42), (0, -s, 0), (s, 0, 0)), .46, .345, n) for s in (-1, 1) for q, n in ((0, 'breaker'), (1, 'hatch'))]
    for y in (-.55, .55): m.box(1.5, .06, .03, 'i_light', frame((.9, y, 1.27), (0, 0, -1), (1, 0, 0)), inset=.006)
    [m.box(.20, .10, .02, 'i_' + ('dark' if (i + j) % 3 else 'wallb'), frame((-.45 + i * .24, -.36 + j * .18, 1.28), (0, 0, -1), (1, 0, 0)), inset=.008) for i in range(3) for j in range(5)]; m.b(.6, 0, 1.32, 3.6, 4.0, .1, 'outer', 0); return m

ROOMS = dict(lobby=(lobby, 1, 2048), cabins=(cabins, 1, 2048), lounge=(lounge, 1, 2048), garden=(garden, 1, 2048), mess=(mess, 1, 2048), tube=(tube, 0, 1024), node=(node, 0, 1024), hub=(hub, 0, 1024), airlock=(airlock, 0, 1024), lift=(lift, 0, 512), bridge=(bridge, 0, 2048), lab=(lab, 1, 2048), gym=(gym, 1, 2048), medbay=(medbay, 1, 2048), view=(view, 0, 1024), cargo=(cargo, 0, 1024), reactor=(reactor, 0, 2048), pod=(pod, 0, 512), cockpit=(cockpit, 0, 1024))
