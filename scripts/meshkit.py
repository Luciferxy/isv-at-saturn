"""Small numpy mesh kit: everything is accumulated into one MeshBuilder per object.
Ship units: 1 Blender unit = 10 m. Ship axis = X (nose at x=0, engines at x=120), Z = up."""
import bpy, numpy as np, math

MATS = ['hull', 'hullb', 'tps', 'quilt', 'gold', 'silver', 'steel', 'dark', 'copper', 'radiator', 'wing', 'solar',
        'nozzle', 'nozzle_in', 'glass', 'win', 'win_cool', 'hot', 'lamp', 'lamp_red', 'lamp_green', 'orange', 'throat', 'cable', 'black']
MI = {m: i for i, m in enumerate(MATS)}
TILE = {'hull': 12., 'hullb': 9., 'tps': 9.6, 'quilt': 7., 'radiator': 5., 'wing': 8 * 1.333, 'solar': 5.}


WEB = False  # web export: window panes get 0..1 coordinates plus a whole-number seed


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def frame(o, z, x=(1, 0, 0)):
    """4x4 with local Z along z, local X near x."""
    z = unit(z); x = np.asarray(x, float); x = x - z * (x @ z)
    if np.linalg.norm(x) < 1e-6:
        x = np.array([0, 1., 0]) - z * z[1]
    x = unit(x); y = np.cross(z, x); M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o
    return M


def axis_frame(o, d, up=(0, 0, 1)):
    """4x4 with local X along d (for lathes)."""
    x = unit(d); up = np.asarray(up, float)
    if abs(x @ unit(up)) > .99: up = np.array([0, 1., 0])
    z = unit(up - x * (up @ x)); y = np.cross(z, x); M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o
    return M


def cyl(x, a, r):
    """surface frame on a cylinder around X"""
    c, s = math.cos(a), math.sin(a)
    return frame((x, r * c, r * s), (0, c, s))


class MB:
    def __init__(self, seed=0):
        self.V = []; self.L = []; self.S = []; self.U = []; self.M = []; self.n = 0
        self.r = np.random.default_rng(seed); self.base = np.eye(4); self.tag = None; self.T = []

    def add(self, V, F, UV, mat, M=None):
        """V (n,3); F (m,k) int; UV (m,k,2) in world units -> divided by the material's tile"""
        V = np.asarray(V, float); F = np.asarray(F); UV = np.asarray(UV, float)
        B = self.base if M is None else self.base @ M
        V = V @ B[:3, :3].T + B[:3, 3]
        k = F.shape[1]; m = F.shape[0]
        if isinstance(mat, str):
            t = TILE.get(mat, 6.); mi = np.full(m, MI[mat])
        else:
            t = TILE.get(mat[0], 6.); mi = np.array([MI[q] for q in mat])
        self.V.append(V); self.L.append((F + self.n).ravel()); self.S.append(np.full(m, k)); self.U.append((UV / t).reshape(-1, 2)); self.M.append(mi)
        self.n += len(V); self.T += [self.tag] * m

    # ------------------------------------------------ primitives
    def lathe(self, prof, seg, mat, M=None, a0=0., a1=2 * math.pi, closed=False, caps=False, off=None):
        P = np.asarray(prof, float); n = len(P)
        if closed: P = np.vstack([P, P[:1]])
        k = len(P); full = abs(a1 - a0 - 2 * math.pi) < 1e-6
        A = np.linspace(a0, a1, seg + 1); c, s = np.cos(A), np.sin(A)
        V = np.stack([np.repeat(P[:, 0:1], seg + 1, 1), P[:, 1:2] * c, P[:, 1:2] * s], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(k - 1), np.arange(seg), indexing='ij'); i, j = i.ravel(), j.ravel(); w = seg + 1
        F = np.stack([i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j], -1)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; R = np.maximum(P[:-1, 1], P[1:, 1])
        o = self.r.random(2) * 12 if off is None else np.array(off)
        ua, ub = A[j] * R[i], A[j + 1] * R[i]
        UV = np.stack([np.stack([ua, d[i]], -1), np.stack([ub, d[i]], -1), np.stack([ub, d[i + 1]], -1), np.stack([ua, d[i + 1]], -1)], 1) + o
        # weld the seam so smooth shading is continuous
        if full: F = np.where(F % w == seg, F - seg, F)
        mm = mat if isinstance(mat, str) else [mat[q] for q in i]
        self.add(V, F, UV, mm, M)
        if caps and closed:
            for q, a in ((0, a0), (seg, a1)):
                f = np.arange(n) * w + q; f = f if q else f[::-1]
                self.add(V[f], np.arange(n)[None], (P[:n] if q else P[:n][::-1])[None], mm if isinstance(mm, str) else mat[0], M)

    def box(self, l, w, h, mat, M=None, inset=None, z0=0., bottom=False):
        """frustum box: local X length l, Y width w, sits on Z=z0, height h with chamfered top"""
        c = min(l, w, h) * .22 if inset is None else inset
        a, b = l / 2, w / 2; h1 = h - c
        def ring(x, y, z): return [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        V = ring(a, b, z0) + ring(a, b, z0 + h1) + ring(a - c, b - c, z0 + h)
        F = []; UV = []
        for q in (0, 4):
            for i in range(4):
                j = (i + 1) % 4; F.append((q + i, q + j, q + 4 + j, q + 4 + i)); s = l if i % 2 == 0 else w; z = q / 4 * h1; e = h1 if q == 0 else c
                UV.append(((0, z), (s, z), (s, z + e), (0, z + e)))
        F.append((8, 9, 10, 11)); UV.append(((0, 0), (l, 0), (l, w), (0, w)))
        if bottom: F.append((3, 2, 1, 0)); UV.append(((0, 0), (l, 0), (l, w), (0, w)))
        self.add(V, F, np.array(UV, float) + self.r.random(2) * 12, mat, M)

    def beam(self, p0, p1, w, h, mat, up=(0, 0, 1)):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.linalg.norm(p1 - p0)
        x = unit(p1 - p0); up = np.asarray(up, float)
        if abs(x @ unit(up)) > .98: up = np.array([0, 1., 0]) if abs(x[1]) < .9 else np.array([1., 0, 0])
        M = frame((p0 + p1) / 2, up - x * (up @ x), x)
        self.box(L, w, h, mat, M, inset=min(w, h) * .12, z0=-h / 2, bottom=True)

    def rod(self, p0, p1, r, mat, seg=8, r1=None):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.linalg.norm(p1 - p0); r1 = r if r1 is None else r1
        self.lathe([(0, 1e-4), (0, r), (L, r1), (L, 1e-4)], seg, mat, axis_frame(p0, p1 - p0))

    def pipe(self, pts, r, mat, seg=8):
        P = np.asarray(pts, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        N = np.zeros_like(P); a = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([0, 1., 0]); N[0] = unit(a - T[0] * (a @ T[0]))
        for i in range(1, n): N[i] = unit(N[i - 1] - T[i] * (N[i - 1] @ T[i]))
        B = np.cross(T, N); A = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        V = (P[:, None] + r * (np.cos(A)[None, :, None] * N[:, None] + np.sin(A)[None, :, None] * B[:, None])).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % seg
        F = np.stack([i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j], -1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        u = 2 * math.pi * r / seg; UV = np.stack([np.stack([j * u, d[i]], -1), np.stack([(j + 1) * u, d[i]], -1), np.stack([(j + 1) * u, d[i + 1]], -1), np.stack([j * u, d[i + 1]], -1)], 1)
        self.add(V, F, UV, mat)

    def torus(self, x, R, r, mat, M=None, seg=64, ts=10):
        A = np.linspace(0, 2 * math.pi, ts, endpoint=False); self.lathe([(x - r * math.cos(a), R + r * math.sin(a)) for a in A], seg, mat, M, closed=True)

    def ball(self, c, r, mat, seg=20):
        A = np.linspace(0, math.pi, seg // 2 + 1); self.lathe([(-r * math.cos(a), max(1e-4, r * math.sin(a))) for a in A], seg, mat, axis_frame(c, (1, 0, 0)))

    # ------------------------------------------------ kit parts
    def window(self, M, l, w, mat='win', bars=(1, 0), depth=.05):
        """raised dark frame with an inset glowing pane and mullions"""
        f = min(l, w) * .16
        for sx, sy, bl, bw in ((0, w / 2, l + f, f), (0, -w / 2, l + f, f), (l / 2, 0, f, w), (-l / 2, 0, f, w)):
            T = np.eye(4); T[:3, 3] = (sx, sy, 0); self.box(bl, bw, depth, 'hullb', M @ T)
        for q in range(bars[0]):
            T = np.eye(4); T[0, 3] = -l / 2 + l * (q + 1) / (bars[0] + 1); self.box(f * .5, w, depth * .8, 'dark', M @ T)
        for q in range(bars[1]):
            T = np.eye(4); T[1, 3] = -w / 2 + w * (q + 1) / (bars[1] + 1); self.box(l, f * .5, depth * .8, 'dark', M @ T)
        o = self.r.random(2) * 50; z = depth * .3
        self.add([(-l / 2, -w / 2, z), (l / 2, -w / 2, z), (l / 2, w / 2, z), (-l / 2, w / 2, z)], [(0, 1, 2, 3)], np.array([[(0, 0), (l, 0), (l, w), (0, w)]]) + o if not WEB else (np.array([[(.001, .001), (.999, .001), (.999, .999), (.001, .999)]]) + np.floor(o)) * 6., mat, M)

    def greeble(self, M, s, hmax=.25):
        """one random detail in a surface frame"""
        r = self.r; q = r.random(); l, w = s * r.uniform(.4, 1.5), s * r.uniform(.3, .9); h = min(hmax, s * r.uniform(.12, .5))
        if r.random() < .5: l, w = w, l
        m = r.choice(['hull', 'hull', 'hullb', 'hullb', 'steel', 'dark', 'copper'], p=[.36, .20, .16, .10, .09, .05, .04])
        if q < .56:
            self.box(l, w, h, m, M)
            if r.random() < .5:
                T = np.eye(4); T[:3, 3] = (r.uniform(-.2, .2) * l, r.uniform(-.2, .2) * w, h * .98); self.box(l * .5, w * .45, h * .5, r.choice(['hullb', 'dark', 'steel']), M @ T)
        elif q < .70:   # louvre / fin stack
            k = int(r.integers(3, 7)); self.box(l, w, h * .3, 'dark', M)
            for i in range(k):
                T = np.eye(4); T[:3, 3] = (-l / 2 + l * (i + .5) / k, 0, h * .25); self.box(l / k * .45, w * .86, h * .7, m, M @ T, inset=.002)
        elif q < .84:   # canister
            R = M @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); R = M @ axis_frame((-l / 2, 0, h * .5), (1, 0, 0)); a = h * .55
            self.lathe([(0, 1e-4), (0, a * .7), (l * .08, a), (l * .92, a), (l, a * .7), (l, 1e-4)], 10, m, R)
            for t in (.25, .75): self.lathe([(l * t - .015, a), (l * t - .015, a * 1.12), (l * t + .015, a * 1.12), (l * t + .015, a)], 10, 'steel', R)
        elif q < .93:   # stub / turret
            a = min(l, w) * .4; R = M @ axis_frame((0, 0, 0), (0, 0, 1), (1, 0, 0)); self.lathe([(0, a), (h * .6, a), (h * .6, a * .7), (h * 1.3, a * .7), (h * 1.3, 1e-4)], 12, m, R)
        else:           # whip antenna
            R = M @ axis_frame((0, 0, 0), (0, 0, 1), (1, 0, 0)); L = s * r.uniform(1.2, 2.6); self.lathe([(0, .03), (L * .15, .03), (L * .15, .010), (L, .006), (L, 1e-4)], 6, 'steel', R)

    def greeble_cyl(self, x0, x1, r0, n, s=.4, hmax=.25, r1=None, a0=0, a1=2 * math.pi):
        r1 = r0 if r1 is None else r1; sl = (r1 - r0) / (x1 - x0 + 1e-9)
        for _ in range(n):
            t = self.r.random(); a = self.r.uniform(a0, a1); x = x0 + (x1 - x0) * t; rr = r0 + (r1 - r0) * t; c, si = math.cos(a), math.sin(a)
            self.greeble(frame((x, rr * c, rr * si), (-sl, c, si), (1, sl * c, sl * si)), s * self.r.lognormal(0, .45), hmax)

    def pipes_cyl(self, x0, x1, r0, n, pr=.05):
        """conduits that run along the hull with dog-legs"""
        for _ in range(n):
            a = self.r.uniform(0, 6.283); da = self.r.uniform(.05, .3) * self.r.choice([-1, 1]); m = x0 + (x1 - x0) * self.r.uniform(.3, .7); p = pr * self.r.uniform(.5, 1.3); q = r0 + p * .9
            xs = [x0, m - .15, m - .05, m + .05, m + .15, x1]; an = [a, a, a + da * .2, a + da * .8, a + da, a + da]
            self.pipe([(x, q * math.cos(t), q * math.sin(t)) for x, t in zip(xs, an)], p, self.r.choice(['steel', 'dark', 'copper', 'hullb']), 6)

    def truss(self, x0, x1, h, bays, w=.2, faces=4, diag=.11, gusset=True):
        """square lattice girder along X, half-size h"""
        C = [(h, h), (-h, h), (-h, -h), (h, -h)]; X = np.linspace(x0, x1, bays + 1)
        for y, z in C: self.beam((x0, y, z), (x1, y, z), w, w, 'steel')
        for i, x in enumerate(X):
            for k in range(4):
                a, b = C[k], C[(k + 1) % 4]; self.beam((x, *a), (x, *b), w * .7, w * .7, 'steel', (1, 0, 0))
                if gusset:
                    n = np.array([0, a[0] + b[0], a[1] + b[1]]); n = unit(n)
                    self.box(w * 2.6, w * 2.6, w * .25, 'steel', frame(np.array([x, *a]) + n * w * .5, n)); self.box(w * 2.6, w * 2.6, w * .25, 'steel', frame(np.array([x, *b]) + n * w * .5, n))
                if i < bays:
                    x2 = X[i + 1]; self.beam((x, *a), (x2, *b), diag, diag, 'steel'); self.beam((x, *b), (x2, *a), diag, diag, 'steel')
                    if gusset:
                        n = unit([0, a[0] + b[0], a[1] + b[1]]); self.box(w * 1.7, w * 1.7, w * .8, 'steel', frame(np.array([(x + x2) / 2, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) - n * w * .3, n))

    def build(self, name, coll, mats, angle=32, loc=(0, 0, 0), only=None):
        V = np.concatenate(self.V); L = np.concatenate(self.L); S = np.concatenate(self.S); U = np.concatenate(self.U); M = np.concatenate(self.M)
        if only is not None:  # keep just the faces with this tag
            f = np.array([t is None if only is False else t == only for t in self.T]); q = np.repeat(f, S); L = L[q]; U = U[q]; S = S[f]; M = M[f]; k, L = np.unique(L, return_inverse=True); V = V[k]
        me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L.astype(np.int32)); me.polygons.add(len(S))
        me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(S)[:-1]].astype(np.int32))
        used = np.unique(M); remap = np.zeros(len(MATS), int)
        for i, m in enumerate(used): remap[m] = i; me.materials.append(mats[MATS[m]])
        me.polygons.foreach_set('material_index', remap[M].astype(np.int32)); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', U.astype(np.float32).ravel())
        me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(angle))
        o = bpy.data.objects.new(name, me); o.location = loc; coll.objects.link(o); return o
