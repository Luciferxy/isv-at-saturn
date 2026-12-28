"""The building kit for the inside of the ship, in metres: ribs, padding, panels, doors, bunks, consoles, seats, cable trays. inside.py puts the rooms together from it.
Ring decks: X along the ring, Y across, Z up, bent round the ring by bend(). Weightless parts: X along the tunnel. Small flat hardware and labels come from the detail sheet (atlas.py)."""
import math, numpy as np, meshkit as mk
from meshkit import MB, frame, axis_frame, unit
from atlas import CELL, SIZE
PI = math.pi
# name: colour, roughness, metal, emission strength (light used for baking)
MAT = dict(wall=((.62, .60, .55), .5, 0, 0), wallb=((.40, .405, .40), .5, 0, 0), pad=((.58, .54, .46), .9, 0, 0), cush=((.58, .565, .52), .8, 0, 0), cushd=((.040, .042, .047), .55, 0, 0), frame=((.070, .073, .078), .45, .6, 0), gun=((.135, .14, .145), .5, .3, 0), gasket=((.115, .12, .125), .6, 0, 0), desk=((.40, .405, .39), .5, 0, 0), beige=((.46, .39, .30), .7, 0, 0),
           ridge=((.050, .051, .053), .6, 0, 0), plate=((.080, .083, .087), .5, .3, 0), floor=((.10, .103, .108), .6, 0, 0), wood=((.40, .25, .14), .5, 0, 0), ceil=((.52, .515, .49), .6, 0, 0), yellow=((.60, .38, .03), .5, 0, 0), redp=((.42, .025, .018), .3, 0, 0), cabr=((.33, .05, .035), .5, 0, 0), cabb=((.05, .12, .25), .5, 0, 0), caby=((.50, .31, .05), .5, 0, 0),
           clothb=((.07, .15, .27), .95, 0, 0), clotho=((.52, .19, .065), .95, 0, 0), clothw=((.72, .70, .66), .95, 0, 0), steel=((.42, .43, .44), .38, 1, 0), dark=((.035, .036, .04), .5, 0, 0), copper=((.62, .28, .13), .35, 1, 0),
           leaf=((.09, .22, .045), .6, 0, 0), leafb=((.17, .30, .06), .6, 0, 0), soil=((.06, .04, .028), 1, 0, 0), white=((.74, .73, .70), .3, 0, 0), orange=((.62, .22, .06), .5, 0, 0), glass=((.02, .02, .02), .05, 0, 0),
           light=((1., .90, .74), 1, 0, 9.), lightc=((.80, .90, 1.), 1, 0, 9.), glow=((1., .62, .30), 1, 0, 5.), grow=((1., .80, .85), 1, 0, 11.), screen=((.22, .50, .75), 1, 0, 1.6), red=((1., .10, .04), 1, 0, 2.), outer=((.05, .05, .055), .8, 0, 0))
for k in MAT: mk.MATS.append('i_' + k); mk.MI['i_' + k] = len(mk.MATS) - 1
mk.TILE.update({'i_' + k: v for k, v in dict(wall=2.4, wallb=2.4, pad=.9, cush=1.5, cushd=1.1, frame=1.6, gun=2., gasket=1.2, desk=1.8, beige=1.6, ridge=.5, plate=.42, floor=2., wood=2.2, ceil=2.4, yellow=1.2, redp=1., cabr=1., cabb=1., caby=1., clothb=.5, clotho=.5, clothw=.5, steel=1.4, dark=1.2, copper=1.2, leaf=1., leafb=1., soil=1., white=1.5, orange=1.2, glass=4., outer=6., screen=1., light=1., lightc=1., glow=1., grow=1., red=1.).items()})
R0, ARC, BAYS = 122., math.radians(15), 12; L = R0 * ARC; BAY = L / BAYS; T4 = lambda x=0., y=0., z=0.: np.array([[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]])
def tilt(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.]])     # turns about local X
def spin(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])     # turns about local Z
def stand(a): c, s = math.cos(a), math.sin(a); return np.array([[-1, 0, 0, 0], [0, -s, c, 0], [0, c, s, 0], [0, 0, 0, 1.]])     # a back rest: Y up and leaning back by a, Z to the front
rect = lambda w, h: np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])
def shrink(P, d):
    """a flat shape, corners in order against the clock, made smaller by d on every side"""
    P = np.asarray(P, float); n = len(P); out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = unit(b - a), unit(c - b); nu, nv = np.array((-u[1], u[0])), np.array((-v[1], v[0])); q = nu + nv; out.append(b + q * d / max(.2, 1 + nu @ nv))
    return np.array(out)
def round_(P, r, n=4):
    """the same shape with round corners: n + 1 points at every corner"""
    P = np.asarray(P, float); out = []
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = unit(a - b), unit(c - b); h = math.acos(np.clip(u @ v, -1, 1)) / 2; t = r / math.tan(h); m = b + unit(u + v) * r / math.sin(h); p, q = b + u * t, b + v * t; a0 = math.atan2(*(p - m)[::-1]); da = (math.atan2(*(q - m)[::-1]) - a0 + PI) % (2 * PI) - PI
        out += [m + r * np.array((math.cos(a0 + da * k / n), math.sin(a0 + da * k / n))) for k in range(n + 1)]
    return np.array(out)

TRIM = {"sw1", "sw2", "unit", "btn", "kbd", "port", "stick", "slats", "grille", "hatch", "breaker", "fan", "latch"}
class K(MB):
    """boxes that stand on the floor, walls with openings"""
    def b(s, x, y, z, l, w, h, mat, inset=.02, a=0., bottom=True): s.box(l, w, h, 'i_' + mat, frame((x, y, z), (0, 0, 1), (math.cos(a), math.sin(a), 0)), inset=min(inset, l * .3, w * .3, h * .45), bottom=bottom)
    def cyl(s, p, q, r, mat, seg=20, r1=None): s.rod(p, q, r, 'i_' + mat, seg, r1)
    def lat(s, prof, seg, mat, M, **k): t = s.tag; s.tag = 'solid' if k.get('closed') else 'round'; s.lathe(prof, seg, 'i_' + mat, M, **k); s.tag = t
    def tube(s, pts, r, mat, seg=10): t = s.tag; s.tag = 'round'; s.pipe(pts, r, 'i_' + mat, seg); s.tag = t
    def pane(s, P, mat, uv=None): P = np.asarray(P, float); s.add(P, [(0, 1, 2, 3)], np.array([uv if uv is not None else [(0, 0), (1, 0), (1, 1), (0, 1)]], float) * mk.TILE['i_' + mat], 'i_' + mat)
    def screen(s, M, w, h, seed=0, d=.05):
        """a display: dark case, picture on it (u, v 0..1 plus a whole number that picks the picture)"""
        s.box(w + .08, h + .08, d, 'i_dark', M, inset=.012, bottom=True); z = d + .010; P = np.array([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)]) @ M[:3, :3].T + M[:3, 3]; o = seed * 2; s.pane(P, 'screen', [(o + .002, .002), (o + .998, .002), (o + .998, .998), (o + .002, .998)])
    def wall(s, y, x0, x1, z0, z1, holes=(), side=1, mat='wall', step=2., t=.14):
        """panels along X at y, facing side*Y, with rectangular openings (x0, x1, z0, z1)"""
        hs = sorted(holes); xs = {x0, x1}; [xs.update(h[:2]) for h in hs]; xs = sorted(xs)
        for a, b in zip(xs, xs[1:]):
            h = next((q for q in hs if a >= q[0] - 1e-6 and b <= q[1] + 1e-6), None); zs = [(z0, z1)] if h is None else [(z0, h[2]), (h[3], z1)]
            for p, q in zs:
                if q - p < .02: continue
                n = max(1, round((b - a) / step)); rows = [(p, q)] if q - p < 1.5 else [(p, p + .92), (p + .92, q)] if q - p < 3. else [(p, p + .92), (p + .92, p + 2.7), (p + 2.7, q)]
                for i in range(n):
                    for r0, r1 in rows: l, g = (b - a) / n, .012; s.box(l - g, r1 - r0 - g, t, 'i_' + (mat if r0 > .5 or z0 > .5 else 'wallb'), frame((a + l * (i + .5), y - side * t, (r0 + r1) / 2), (0, side, 0), (1, 0, 0)), inset=.022)
    def rail(s, x0, x1, y, z, side): s.tube([(x0, y, z), (x1, y, z)], .022, 'steel'); [s.cyl((x, y, z), (x, y - side * .09, z), .014, 'steel', 10) for x in np.linspace(x0 + .3, x1 - .3, max(2, int((x1 - x0) / 1.6)))]
    def plant(s, x, y, z, r, h, n=40, mat='leaf', up=.6):
        """a bush of bent leaves"""
        V, F, U = [], [], []; g = s.r
        for _ in range(n):
            a = g.uniform(0, 6.283); el = g.uniform(.15, 1.) ** up; l = h * g.uniform(.55, 1.05); w = l * g.uniform(.10, .20); d = np.array((math.cos(a), math.sin(a), 0)); t = np.array((-d[1], d[0], 0)); b = np.array((x, y, z)) + d * r * .15 * g.random(); k = len(V)
            for q in range(5): f = q / 4; c = b + d * r * f ** 1.2 * (1.2 - el * .5) + np.array((0, 0, 1)) * l * (math.sin(f * PI * .62 * (.7 + el * .5)) * (.45 + el * .75)); wd = w * math.sin(PI * min(.98, f * .86 + .12)); V += [c - t * wd, c + t * wd + np.array((0, 0, .012))]
            for q in range(4): i = k + q * 2; F.append((i, i + 1, i + 3, i + 2)); U.append([(0, q / 4), (1, q / 4), (1, q / 4 + .25), (0, q / 4 + .25)])
        s.add(V, F, np.array(U), 'i_' + mat)
    def pot(s, x, y, r=.28, h=.42, ph=1.1, n=46, mat='leaf', z=0.): s.lat([(0, .001), (0, r * .74), (h, r), (h, r * .88), (h - .06, r * .86), (h - .06, .001)], 28, 'white', axis_frame((x, y, z), (0, 0, 1), (1, 0, 0))); s.lat([(h - .055, r * .86), (h - .05, .001)], 24, 'soil', axis_frame((x, y, z), (0, 0, 1), (1, 0, 0))); s.plant(x, y, z + h - .05, r * 2.1, ph, n, mat)
    def stool(s, x, y, z=0., mat='clotho'): s.cyl((x, y, z), (x, y, z + .42), .035, 'steel', 14); s.lat([(0, .20), (.02, .20), (.025, .001)], 24, 'steel', axis_frame((x, y, z), (0, 0, 1), (1, 0, 0))); s.lat([(.40, .001), (.40, .19), (.44, .205), (.475, .19), (.485, .001)], 28, mat, axis_frame((x, y, z), (0, 0, 1), (1, 0, 0)))
    def sofa(s, x, y, l, a=0., mat='clothb'):
        """seat facing +Y before turning"""
        o = s.base; s.base = o @ frame((x, y, 0), (0, 0, 1), (math.cos(a), math.sin(a), 0)); n = max(1, round(l / .85)); s.b(0, 0, .10, l, .88, .18, 'dark', .02)
        for i in range(n): c = -l / 2 + l * (i + .5) / n; s.b(c, .06, .27, l / n - .015, .74, .17, mat, .05); s.b(c, -.34, .40, l / n - .015, .20, .46, mat, .06)
        for q in (-1, 1): s.b(q * (l / 2 + .07), 0, .10, .16, .90, .50, mat, .05)
        s.base = o
    def person_shelf(s, x, y, z, l, side):
        """a shelf with books and small things"""
        s.b(x, y, z, l, .26, .035, 'wood', .006); g = s.r; q = x - l / 2 + .06
        while q < x + l / 2 - .1:
            t = g.uniform(.022, .06); h = g.uniform(.16, .25)
            if g.random() < .78: s.b(q + t / 2, y + side * .02, z + .035, t, .17, h, g.choice(['clotho', 'clothb', 'white', 'wallb', 'copper', 'leaf', 'dark']), .004)
            q += t + (.004 if g.random() < .8 else g.uniform(.06, .22))
    def lamp(s, x, y, z0, z1, r=.16): s.cyl((x, y, z0), (x, y, z1), .008, 'dark', 8); s.lat([(0, .02), (.03, .05), (.15, r), (.155, r - .008), (.04, .045)], 30, 'copper', axis_frame((x, y, z1 + .17), (0, 0, -1), (1, 0, 0))); s.ball((x, y, z1 + .05), .055, 'i_glow', 18)

    # ------------------------------------------------ flat hardware and labels: they lie on a surface and use its light
    def q(s, M, w, h, n, d=.0035, turn=0):
        """picture n of the detail sheet, w x h, in the plane of M"""
        x, y, a, b = CELL[n]; e = 1.5; u0, u1, v0, v1 = (x + e) / SIZE, (x + a - e) / SIZE, 1 - (y + b - e) / SIZE, 1 - (y + e) / SIZE; P = np.array([(-w / 2, -h / 2, d), (w / 2, -h / 2, d), (w / 2, h / 2, d), (-w / 2, h / 2, d)]); B = s.base @ M; uv = np.roll(np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), turn, 0)
        s.D = getattr(s, 'D', []); s.D.append((P @ B[:3, :3].T + B[:3, 3], uv, 'trim' if n in TRIM else 'decal'))
    def strip(s, M, w, h, n='hazard', d=.0035):
        """a piece of a long picture, as it comes, without stretching"""
        x, y, a, b = CELL[n]; f = min(1., w / h * b / a); u0 = (x + 2) / SIZE; u1 = u0 + (a - 4) * f / SIZE; P = np.array([(-w / 2, -h / 2, d), (w / 2, -h / 2, d), (w / 2, h / 2, d), (-w / 2, h / 2, d)]); B = s.base @ M; v0, v1 = 1 - (y + b - 2) / SIZE, 1 - (y + 2) / SIZE; s.D = getattr(s, 'D', []); s.D.append((P @ B[:3, :3].T + B[:3, 3], np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), 'decal'))
    def screws(s, M, w, h, e=.045, nx=2, ny=2, z=0., n='screw', r=.030): X, Y = np.linspace(-w / 2 + e, w / 2 - e, nx), np.linspace(-h / 2 + e, h / 2 - e, ny); [s.q(M @ T4(x, y, z), r, r, n, .003) for i, x in enumerate(X) for j, y in enumerate(Y) if i in (0, nx - 1) or j in (0, ny - 1)]   # along the rim only, the middle is for labels
    def panel(s, M, w, h, mat='wall', t=.05, sc=True, inset=.010):
        """a plate with its back on the plane of M"""
        s.box(w - .010, h - .010, t, 'i_' + mat, M, inset=inset)
        if sc: s.screws(M, w - .010, h - .010, .05, max(2, round(w / .9) + 1), max(2, round(h / .9) + 1), t)
    def puff(s, M, w, h, t, mat='cush', nx=7, ny=5, e=5., dim=True):
        """a stuffed pad: full in the middle, pinned at the rim and the corners"""
        U, V = np.linspace(-1, 1, nx), np.linspace(-1, 1, ny); U, V = np.sign(U) * abs(U) ** .72, np.sign(V) * abs(V) ** .72; u, v = np.meshgrid(U, V); f = np.sqrt(np.clip(1 - abs(u) ** e, 0, 1) * np.clip(1 - abs(v) ** e, 0, 1)); z = t * (.30 + .70 * f)
        if dim: z -= t * .20 * np.exp(-(((abs(u) - .86) / .16) ** 2 + ((abs(v) - .80) / .20) ** 2))
        P = np.stack([u * w / 2, v * h / 2, z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(ny - 1), np.arange(nx - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); F = np.stack([i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j], -1)
        rim = [k for k in range(nx)] + [k * nx + nx - 1 for k in range(1, ny)] + [(ny - 1) * nx + k for k in range(nx - 2, -1, -1)] + [k * nx for k in range(ny - 2, 0, -1)]; n0 = len(P); B = P[rim].copy(); B[:, 2] = 0; P = np.vstack([P, B]); m = len(rim); G = np.array([(n0 + k, n0 + (k + 1) % m, rim[(k + 1) % m], rim[k]) for k in range(m)]); F = np.vstack([F, G]); uv = P[:, :2] + P[:, 2:] * .7 + s.r.random(2) * 9; s.add(P, F, uv[F], 'i_' + mat, M)
    def cushion(s, M, w, h, mat='cush'): s.puff(M, w - .02, h - .02, .075, mat); s.screws(M, w - .02, h - .02, .085, 2, 2, .048, 'bolt', .040)
    def holed(s, M, O, margin, r, mat='wall', deep=.10, gas=.045, gmat='gasket', n=4, t=.03, hole=None):
        """a plate of any shape (corners O, against the clock) with a round-cornered opening and a rubber frame round it. Returns the opening"""
        O = np.asarray(O, float); I_ = round_(shrink(O, margin) if hole is None else hole, r, n); N = len(I_); k = n + 1; Z = lambda P, z: np.column_stack([P, np.full(len(P), z)])
        V = np.vstack([Z(O, t), Z(I_, t)]); c = len(O); T = [(c + i * k + j, i, c + i * k + j + 1) for i in range(c) for j in range(n)]; Q = [(i, (i + 1) % c, c + ((i + 1) % c) * k, c + i * k + n) for i in range(c)]; T = [(a, b, e) for a, b, e in T]; uv = V[:, :2] + s.r.random(2) * 9
        T, Q = np.array(T), np.array(Q); s.add(V, T, uv[T], 'i_' + mat, M); s.add(V, Q, uv[Q], 'i_' + mat, M); E = np.array([(i, c + 0, 0) for i in range(0)])
        o = np.vstack([Z(O, t), Z(O, 0)]); G = np.array([(i, c + i, c + (i + 1) % c, (i + 1) % c) for i in range(c)]); s.add(o, G, np.zeros((c, 4, 2)), 'i_' + mat, M)
        if gas: s.ring(M, I_, gas, t + .035, deep, gmat)
        else: V = np.vstack([Z(I_, t), Z(I_, -deep)]); G = np.array([(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([I_, I_[:1]]), axis=0), axis=1))]; s.add(V, G, np.array([[(d[i], 0), (d[i + 1], 0), (d[i + 1], deep), (d[i], deep)] for i in range(N)]), 'i_' + mat, M)
        return I_
    def ring(s, M, I_, w, z, deep, mat='gasket'):
        """a frame round an opening I_: w wide, z high, reaching deep into the wall"""
        N = len(I_); C = I_.mean(0); A = np.roll(I_, -1, 0) - np.roll(I_, 1, 0); n = np.column_stack([A[:, 1], -A[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; b = min(.012, w * .3); rows = [(-.012, -deep), (-.012, z - b), (-.012 + b, z), (w - b, z), (w, z - b), (w, 0.)]; V = np.vstack([np.column_stack([I_ + n * a, np.full(N, h)]) for a, h in rows]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([I_, I_[:1]]), axis=0), axis=1))]
        l = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(rows, rows[1:])])]; F, U = [], []
        for r in range(len(rows) - 1):
            for i in range(N): j = (i + 1) % N; F.append((r * N + i, r * N + j, (r + 1) * N + j, (r + 1) * N + i)[::-1]); U.append(((d[i], l[r]), (d[i + 1], l[r]), (d[i + 1], l[r + 1]), (d[i], l[r + 1]))[::-1])
        s.add(V, np.array(F), np.array(U), 'i_' + mat, M)
    def niche(s, M, w, h, deep, mat='beige', back=None):
        """an open box behind the plane of M"""
        for o, z, x, a, b, c in (((0, 0, -deep), (0, 0, 1), (1, 0, 0), w, h, back or mat), ((-w / 2, 0, -deep / 2), (1, 0, 0), (0, 0, 1), deep, h, mat), ((w / 2, 0, -deep / 2), (-1, 0, 0), (0, 0, 1), deep, h, mat), ((0, -h / 2, -deep / 2), (0, 1, 0), (1, 0, 0), w, deep, mat), ((0, h / 2, -deep / 2), (0, -1, 0), (1, 0, 0), w, deep, mat)): F = M @ frame(o, z, x); P = np.array([(-a / 2, -b / 2, 0), (a / 2, -b / 2, 0), (a / 2, b / 2, 0), (-a / 2, b / 2, 0)]); s.add(P, [(0, 1, 2, 3)], (P[:, :2] + s.r.random(2) * 5)[None], 'i_' + c, F)
    def prism(s, M, P, w, mat, caps=True, ends=None):
        """outline P (against the clock, seen from +X) drawn out w along X"""
        P = np.asarray(P, float); n = len(P); V = np.vstack([np.column_stack([np.full(n, x), P]) for x in (-w / 2, w / 2)]); F = np.array([(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]; U = np.array([[(0, d[i]), (0, d[i + 1]), (w, d[i + 1]), (w, d[i])] for i in range(n)]); s.add(V, F, U + s.r.random(2) * 9, 'i_' + mat, M)
        if caps: s.add(V, [tuple(range(n, 2 * n))], P[None], 'i_' + (ends or mat), M); s.add(V, [tuple(range(n))[::-1]], P[::-1][None], 'i_' + (ends or mat), M)
    def rib(s, x, P, w=.24, d=.17, mat='frame', r=.16, closed=False, n=4, step=True, out=.11):
        """a structural rib at x along the inside line P (y, z), corners rounded"""
        P = np.asarray(P, float)
        if closed: Q = round_(P, r, n); Q = np.vstack([Q, Q[:1]]); A = np.vstack([Q[1] - Q[-2], Q[2:] - Q[:-2], Q[1] - Q[-2]])
        else:
            R_ = round_(P, r, n).reshape(len(P), n + 1, 2); Q = np.vstack([P[:1], R_[1:-1].reshape(-1, 2), P[-1:]]); A = np.vstack([Q[1] - Q[0], Q[2:] - Q[:-2], Q[-1] - Q[-2]])
        N = np.column_stack([-A[:, 1], A[:, 0]]); N /= np.linalg.norm(N, axis=1)[:, None]; C = P.mean(0); sg = np.sign(((C - Q) * N).sum()); N *= sg     # N looks into the room
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        for ww, top in (((w, out), (w + .10, out - .075)) if step else ((w, out),)):
            b = .018; rows = [(-ww / 2, -d), (-ww / 2, top - b), (-ww / 2 + b, top)] + ([(-.045, top), (-.035, top - .016), (.035, top - .016), (.045, top)] if ww == w else []) + [(ww / 2 - b, top), (ww / 2, top - b), (ww / 2, -d)]; m = len(Q); V = np.vstack([np.column_stack([np.full(m, x + a), Q + N * h]) for a, h in rows]); F, U = [], []; e = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(rows, rows[1:])])]
            for k in range(len(rows) - 1):
                if ww > w and k == 2 and False: continue
                for i in range(m - 1): f = (k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i); u = ((l[i], e[k]), (l[i + 1], e[k]), (l[i + 1], e[k + 1]), (l[i], e[k + 1])); F.append(f if sg < 0 else f[::-1]); U.append(u if sg < 0 else u[::-1])
            s.add(V, np.array(F), np.array(U) + s.r.random(2) * 9, 'i_' + mat)
    def grab(s, a, b, n, h=.085, r=.019, mat='steel', bend=.07):
        """a handrail from a to b, h off the surface whose normal is n"""
        a, b, n = (np.asarray(v, float) for v in (a, b, n)); t = unit(b - a); p, q = a + n * h, b + n * h; s.tube([a, a + n * h * .55, a + n * h * .92 + t * bend * .30, p + t * bend, q - t * bend, b + n * h * .92 - t * bend * .30, b + n * h * .55, b], r, mat, 10); [s.lat([(0, r * 2.1), (.012, r * 2.1), (.016, r * 1.5), (.016, r)], 14, mat, axis_frame(v, n)) for v in (a, b)]
    def mfd(s, M, w, h, seed, keys=True):
        """a display in a thick frame with keys along it"""
        s.box(w + .07, h + (.085 if keys else .07), .035, 'i_gasket', M @ T4(0, -.008 if keys else 0), inset=.010, bottom=True); z = .044; P = np.array([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)]) @ M[:3, :3].T + M[:3, 3]; o = seed * 2; s.pane(P, 'screen', [(o + .002, .002), (o + .998, .002), (o + .998, .998), (o + .002, .998)])
        if keys: n = max(3, int(w / .055)); [s.box(.026, .014, .010, 'i_' + ('wallb' if (k + seed) % 4 else 'orange'), M @ T4(-w / 2 + w * (k + .5) / n, -h / 2 - .029, .034), inset=.003) for k in range(n)]
    def seat(s, M, col='cushd', harness=True, tracks=True, arms=True, shell='gun'):
        """acceleration seat on tracks. M stands on the floor, the seat looks along its Y"""
        B = s.base; s.base = B @ M; X = (1, 0, 0)
        if tracks: [s.b(x, -.02, 0, .055, 1.15, .026, 'steel', .008) for x in (-.17, .17)]; s.b(0, 0, .026, .50, .52, .07, 'gasket', .015); s.screws(T4(0, 0, .096), .5, .52, .05)
        else: s.lat([(0, .30), (.03, .30), (.05, .08), (.10, .06)], 28, 'gasket', axis_frame((0, 0, 0), (0, 0, 1), X))
        s.box(.36, .40, .16, 'i_frame', T4(0, 0, .09), inset=.05); s.b(0, 0, .24, .20, .22, .14, 'steel', .02); s.b(0, .01, .37, .54, .52, .055, 'desk', .02, bottom=True)
        s.puff(T4(0, .02, .42), .46, .50, .13, col, 7, 7, 4., False); [s.puff(T4(e * .225, .02, .42), .10, .50, .165, col, 4, 6, 4., False) for e in (-1, 1)]
        K_ = T4(0, -.25, .44) @ stand(.17)    # the back: X across, Y up, Z to the front
        s.box(.56, .86, .06, 'i_' + shell, K_ @ T4(0, .40, -.065), inset=.025, bottom=True); G = K_ @ T4(0, .40, -.065) @ np.diag([-1., 1, -1, 1]); s.box(.34, .56, .05, 'i_' + shell, G, inset=.03); s.q(G @ T4(0, .12, .05), .22, .165, 'grille'); s.q(G @ T4(0, -.12, .05), .16, .08, 'info'); s.screws(G, .56, .86, .05, 2, 3); [s.box(.05, .80, .02, 'i_gasket', G @ T4(e * .215), inset=.006) for e in (-1, 1)]; s.puff(K_ @ T4(0, .19, -.005), .40, .36, .10, col, 6, 5, 4., False); s.puff(K_ @ T4(0, .56, -.005), .42, .36, .095, col, 6, 5, 4., False); [s.puff(K_ @ T4(e * .235, .40, -.005), .095, .78, .15, col, 4, 7, 4., False) for e in (-1, 1)]; [s.cyl((K_ @ (e * .09, .80, -.03, 1))[:3], (K_ @ (e * .09, .92, -.03, 1))[:3], .012, 'steel', 10) for e in (-1, 1)]; s.box(.34, .22, .05, 'i_' + shell, K_ @ T4(0, .985, -.05), inset=.02, bottom=True); s.puff(K_ @ T4(0, .985, 0), .32, .21, .10, col, 6, 5, 4., False)
        if harness:
            for e in (-1, 1): s.box(.70, .045, .008, 'i_gasket', K_ @ T4(e * .085, .42, .094) @ spin(PI / 2 + e * .10), inset=.002); s.box(.06, .062, .016, 'i_steel', K_ @ T4(e * .115, .60, .096) @ spin(PI / 2 + e * .10), inset=.004); s.box(.26, .042, .008, 'i_gasket', T4(e * .13, .02, .565) @ spin(e * .35), inset=.002)
            s.lat([(0, .055), (.018, .055), (.026, .040), (.026, .001)], 24, 'steel', K_ @ axis_frame((0, .12, .095), (0, 0, 1), X)); s.lat([(.026, .026), (.032, .024), (.032, .001)], 18, 'gasket', K_ @ axis_frame((0, .12, .095), (0, 0, 1), X))
        if arms:
            for e in (-1, 1): s.lat([(-.022, .001), (-.022, .062), (.022, .062), (.022, .001)], 20, 'desk', axis_frame((e * .305, -.20, .62), (1, 0, 0), (0, 0, 1))); s.box(.40, .055, .035, 'i_desk', frame((e * .305, .0, .60), (0, 0, 1), (0, 1, 0)), inset=.01, bottom=True); s.puff(frame((e * .305, .02, .635), (0, 0, 1), (0, 1, 0)), .34, .07, .035, col, 5, 4, 4., False)
        s.base = B
    def extinguisher(s, o, h=.46, r=.068):
        A = axis_frame(o, (0, 0, 1), (1, 0, 0)); s.lat([(0, .001), (0, r * .9), (.012, r), (h * .80, r), (h * .90, r * .72), (h * .95, r * .32), (h, r * .30), (h, .001)], 24, 'redp', A); o = np.asarray(o, float); s.lat([(h, r * .34), (h + .05, r * .34), (h + .05, .001)], 14, 'steel', A); s.b(o[0], o[1], o[2] + h + .045, .10, .024, .018, 'dark', .005); s.tube([o + (.02, 0, h + .03), o + (.075, 0, h + .02), o + (.088, 0, h * .6), o + (.080, .0, h * .32)], .011, 'dark', 8); s.lat([(h * .30, r * 1.012), (h * .62, r * 1.012)], 24, 'white', A)
    def hatch(s, M, w=1.16, h=1.92, sign='caution', num='n1', lamp=True):
        """pressure door: M at the middle of the door, on the wall. Cross braces, wheel, hinges, hazard marks, window"""
        O = rect(w + .44, h + .30); s.holed(M, O, .16, .24, 'wall', .03, .07, 'gasket', 5, .05); s.panel(M @ T4(0, 0, -.03), w + .16, h + .02, 'wall', .05, False, .02); hx, hy = w / 2 - .10, h / 2 - .14
        for a in (-1, 1):
            for b in (-1, 1): p, q = np.array((a * .13, b * .15)), np.array((a * hx, b * hy)); d = q - p; l = np.linalg.norm(d); s.box(l, .15, .05, 'i_wall', M @ T4(*((p + q) / 2), .018) @ spin(math.atan2(d[1], d[0])), inset=.028)
        s.lat([(0, .235), (.052, .20), (.062, .17), (.062, .001)], 36, 'wall', M @ axis_frame((0, 0, .02), (0, 0, 1), (1, 0, 0))); s.lat([(.06, .045), (.13, .04), (.13, .001)], 20, 'gasket', M @ axis_frame((0, 0, .02), (0, 0, 1), (1, 0, 0))); s.torus(.155, .185, .018, 'i_dark', M @ axis_frame((0, 0, 0), (0, 0, 1), (1, 0, 0)), 40, 10)
        for a in (.4, .4 + 2 * PI / 3, .4 + 4 * PI / 3): c, e = math.cos(a), math.sin(a); s.cyl((M @ (c * .03, e * .03, .135, 1))[:3], (M @ (c * .18, e * .18, .155, 1))[:3], .012, 'dark', 10)
        s.box(.27, .20, .02, 'i_gasket', M @ T4(0, h * .33, .02), inset=.006); s.pane([(M @ (x, h * .33 + y, .042, 1))[:3] for x, y in ((-.105, -.07), (.105, -.07), (.105, .07), (-.105, .07))], 'dark')
        s.strip(M @ T4(0, h / 2 - .085, .02), .50, .055); s.strip(M @ T4(0, -h / 2 + .085, .02), .50, .055); s.q(M @ T4(0, -h * .28, .02), .24, .12, sign); s.q(M @ T4(hx - .02, -.36, .02), .10, .10, num); s.q(M @ T4(-hx + .06, .02, .02), .12, .09, 'info')
        for b in (-1, 1): s.box(.20, .15, .07, 'i_gasket', M @ T4(-w / 2 - .02, b * h * .31, .02), inset=.015); s.cyl((M @ (-w / 2 - .05, b * h * .31 - .09, .085, 1))[:3], (M @ (-w / 2 - .05, b * h * .31 + .09, .085, 1))[:3], .026, 'steel', 14); s.screws(M @ T4(-w / 2 - .02, b * h * .31), .20, .15, .03, 2, 2, .09)
        s.grab((M @ (w / 2 - .05, -.32, .02, 1))[:3], (M @ (w / 2 - .05, .32, .02, 1))[:3], M[:3, 2], .07, .015, 'yellow', .05); s.screws(M, w + .44, h + .30, .06, 3, 5, .05, 'bolt', .036)
        if lamp: s.box(.52, .085, .05, 'i_wallb', M @ T4(0, h / 2 + .245, .05), inset=.012); s.box(.42, .05, .012, 'i_light', M @ T4(0, h / 2 + .245, .10), inset=.004)

def bend(V):
    """flat deck -> round the ring"""
    V = np.asarray(V, float); a = V[:, 0] / R0; r = R0 - V[:, 2]; return np.stack([np.sin(a) * r, V[:, 1], R0 - np.cos(a) * r], 1)
