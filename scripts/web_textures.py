"""Browser versions of the texture maps (AVIF). _c = colour, _d = normal x, normal y, roughness, _m = metalness (small)."""
import numpy as np, os, sys
from PIL import Image
from scipy import ndimage as nd
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); T = f'{H}/../textures'; O = f'{H}/../Web/public/tex'
SETS = dict(hull=(12., .05, 4096), hullb=(9., .05, 2048), tps=(9.6, .06, 4096), quilt=(7., .16, 2048), radiator=(5., .07, 2048), wing=(8 * 1.333, .07, 2048), solar=(5., .02, 1024))
def out(a, name, q): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/{name}.avif', quality=q, subsampling='4:4:4', speed=6)
def normal(h, d, tile):
    N = h.shape[0]; k = d * N / tile; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; l = 1 / np.sqrt(gx * gx + gy * gy + 1); return -gx * l, gy * l
def one(n):
    if n == 'saturn':
        Image.open(f'{T}/saturn_albedo.png').save(f'{O}/saturn.avif', quality=78, subsampling='4:4:4', speed=6); Image.open(f'{T}/rings.png').crop((0, 0, 8192, 1)).save(f'{O}/rings.png', optimize=True); return n
    if n == 'foil':   # crumpled sheet: facets at three sizes, tileable
        N = 1024; r = np.random.default_rng(3); yy, xx = np.mgrid[0:N, 0:N] / N; h = np.zeros((N, N)); wx, wy = [nd.gaussian_filter(r.standard_normal((N, N)), 36, mode='wrap') for _ in range(2)]; wx /= wx.std(); wy /= wy.std(); nx = np.zeros((N, N)); ny = np.zeros((N, N))
        from scipy.spatial import cKDTree
        for c, k, w in ((12, .30, .018), (30, .34, .008), (72, .20, .003)):
            p = r.random((c * c, 2)); P = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); q = np.stack([(xx + wx * w) % 1, (yy + wy * w) % 1], -1).reshape(-1, 2); i = cKDTree(P).query(q)[1] % (c * c); g = r.uniform(-1, 1, (c * c, 2)) * k; nx += g[i, 0].reshape(N, N); ny += g[i, 1].reshape(N, N)
        nx = nd.gaussian_filter(nx, .9, mode='wrap'); ny = nd.gaussian_filter(ny, .9, mode='wrap'); l = np.maximum(1, np.hypot(nx, ny) / .92); ro = nd.gaussian_filter(r.standard_normal((N, N)), 20, mode='wrap'); ro = .20 + .05 * ro / ro.std(); out(np.stack([nx / l * .5 + .5, ny / l * .5 + .5, ro], -1), 'foil_d', 86); return n
    if n == 'gas':    # black hole: glowing gas, angle to the right (wraps), distance downwards. r = wide streaks, g = thin threads, b = knots
        W, H = 2048, 1024; r = np.random.default_rng(41)
        def f(sy, sx, wind=0.):
            q = nd.gaussian_filter(r.standard_normal((H, W)), (sy, sx), mode=('reflect', 'wrap')); q /= q.std()
            if wind: q = np.stack([np.roll(q[y], int(wind * y)) for y in range(H)])      # trailing spiral
            return q
        def u(q, a=1.5, b=98.5): lo, hi = np.percentile(q, [a, b]); return np.clip((q - lo) / (hi - lo), 0, 1)
        wide = u(.9 * f(26, 300, .5) + .8 * f(11, 210, .8) + .7 * f(5, 150, 1.1) + .45 * f(2.4, 110, 1.3)); thread = (1 - np.abs(f(3.0, 170, 1.0)) * .62).clip(0, 1) ** 3 * .55 + (1 - np.abs(f(1.5, 120, 1.4)) * .62).clip(0, 1) ** 4 * .55 + .25 * u(f(1.1, 75, 1.2)); knot = u(f(8, 34, .9) + .7 * f(3.5, 17, 1.2)) ** 1.6
        out(np.stack([wide, u(thread), knot], -1), 'gas', 80); return n
    if n == 'deep':   # the sky behind the black hole: our galaxy as a band, dust in front of it, faint clouds. Seamless round the globe
        W, H, G = 4096, 2048, 128; r = np.random.default_rng(12); lo = (np.arange(W) + .5) / W * 2 * np.pi; la = np.pi / 2 - (np.arange(H) + .5) / H * np.pi; LA, LO = np.meshgrid(la, lo, indexing='ij'); P = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], 0).astype(np.float32)
        vol = [nd.gaussian_filter(r.standard_normal((G, G, G)).astype(np.float32), 1.1, mode='wrap') for _ in range(3)]; vol = [v / v.std() for v in vol]
        def f(i, k, o=0., sq=1.): q = P * np.array([1, 1, sq], np.float32)[:, None, None]; return nd.map_coordinates(vol[i], [((q[j] * k * .5 + o + j * 3.1) * G / 6.) % G for j in range(3)], order=1, mode='grid-wrap')
        def fbm(i, k, n=6, o=0., sq=1., g=.55): return sum(f(i, k * 2 ** j, o + j * 1.7, sq) * g ** j for j in range(n)) / sum(g ** (2 * j) for j in range(n)) ** .5
        lon = (LO % (2 * np.pi)) - np.pi; lat = LA + .050 * fbm(0, 1.6, 3); x = np.sin(lon) * np.cos(LA); near = np.clip(np.cos(lon) * np.cos(LA), 0, 1) ** .5; core = np.exp(-(x / .50) ** 2 - (lat / .27) ** 2) * near; wid = .080 + .070 * np.exp(-(x / .6) ** 2) * near; band = np.exp(-(np.abs(lat) / wid) ** 1.2) * (.34 + .30 * np.exp(-(x / .9) ** 2) * near + .10 * np.cos(lon * 2 + .7)) + .72 * core ** 1.3; cloud = np.clip(1 + .20 * fbm(1, 3., 5, 0., 2.4, .45), .4, 2)
        lane = np.exp(-(np.abs(lat - .012 + .034 * fbm(2, 1.7, 4)) / (.036 + .016 * core)) ** 1.6); wisps = np.clip(.80 + .50 * fbm(2, 1.7, 7, .7, 4.6, .60), 0, 1.8); arms = np.clip(fbm(0, 2.0, 7, 1.3, 4.2, .60) * .8 - .12, 0, 1.6) * np.exp(-(np.abs(lat) / (wid * 1.5)) ** 2); dust = np.exp(-2.5 * lane * wisps - 1.05 * arms)
        g = band * cloud * dust; warm = np.array([1., .77, .54]); cool = np.array([.62, .76, 1.]); mixc = np.clip(core * 1.15 + .60 * lane * wisps + .25 * arms + .18, 0, 1)[..., None]; c = g[..., None] * (cool * (1 - mixc) + warm * mixc); veil = np.clip(.42 + .40 * fbm(2, 1.7, 6, .2, 1., .5), 0, 1.4)[..., None]; hue = np.clip(.5 + .55 * fbm(1, 1.1, 3, .9), 0, 1)[..., None]; c += veil ** 2 * (np.array([.16, .27, .46]) * (1 - hue) + np.array([.42, .24, .13]) * hue) * .13
        c = np.clip(c * .60, 0, 1); s = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055); Image.fromarray((s * 255 + r.random(s.shape) * .9).clip(0, 255).astype(np.uint8)).save(f'{O}/deep.avif', quality=62, subsampling='4:2:0', speed=6); return n
    if n == 'suit':   # spacesuit cloth, 1 m of it: folds that run round the limb, seams, fine weave
        N = 1024; r = np.random.default_rng(23); f = lambda sy, sx: (lambda a: a / a.std())(nd.gaussian_filter(r.standard_normal((N, N)), (sy, sx), mode='wrap')); y, x = np.mgrid[0:N, 0:N] / N
        w = f(60, 60) * .010; v = (y + w + .012 * f(26, 90)); fold = np.abs(((v * 15) % 1) - .5) * 2; fold = fold ** 1.7; amp = np.clip(.5 + .35 * f(70, 50), .05, 1.1); h = .0105 * fold * amp + .0034 * f(9, 30) + .0018 * f(5, 9) + .0006 * f(2.2, 2.2)
        for k in (.0, .5): h -= .006 * np.exp(-((((x - k + .5) % 1) - .5) * N / 2.4) ** 2)
        h += .00016 * np.sin(x * N * np.pi / 2) * np.sin(y * N * np.pi / 2); nx, ny = normal(h.astype(np.float32), 1., 1.); m = np.maximum(1, np.hypot(nx, ny) / .85); cav = nd.gaussian_filter(h, 2, mode='wrap') - nd.gaussian_filter(h, 14, mode='wrap'); out(np.stack([nx / m * .5 + .5, ny / m * .5 + .5, np.clip(.62 + cav / cav.std() * .11 + .03 * f(40, 40), 0, 1)], -1), 'suit_d', 84); return n
    if n == 'grunge': # fine metal grain used by plain metals and as the close-up layer
        N = 1024; r = np.random.default_rng(9); f = lambda s: (lambda a: a / a.std())(nd.gaussian_filter(r.standard_normal((N, N)), s, mode='wrap')); h = .10 * f(1.2) + .16 * f(4) + .7 * f(18); a = .5 + .11 * (f(60) + .7 * f(16) + .5 * f(3)); x = np.zeros((N, N))
        for _ in range(420):
            px, py = r.random(2) * N; an = r.random() * 6.28; L = int(r.exponential(60) + 10); t = np.arange(L); x[(py + np.sin(an) * t).astype(int) % N, (px + np.cos(an) * t).astype(int) % N] = r.uniform(.3, 1)
        nx, ny = normal(h * .010 - nd.gaussian_filter(x, .6, mode='wrap') * .035, .9, 6.); out(np.stack([nx * .5 + .5, ny * .5 + .5, a + .3 * nd.gaussian_filter(x, .6, mode='wrap')], -1), 'grunge_d', 82); return n
    if n == 'rock':   # regolith: craters of every size, boulders, grit
        N = 2048; r = np.random.default_rng(17); f = lambda q: (lambda a: a / a.std())(nd.gaussian_filter(r.standard_normal((N, N)), q, mode='wrap')); h = .0140 * f(110) + .0050 * f(46) + .0020 * f(20) + .0007 * f(8) + .00022 * f(3) + .00007 * f(1.2)
        for q in range(2600):
            R = float(np.clip(5 * (1 - r.random()) ** -.62, 5, 230)); k = int(R * 1.7) + 1; cx, cy = r.integers(0, N, 2); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; u = np.hypot(xx, yy) / R * (1 + .10 * np.sin(np.arctan2(yy, xx) * 3 + q)); depth = R / N * r.uniform(.22, .50) * (.45 + .55 * r.random()); p = np.where(u < 1, (u ** 2.2 - 1) * depth, 0) + .30 * depth * np.exp(-((u - 1.04) / .16) ** 2); h[np.ix_((np.arange(-k, k + 1) + cy) % N, (np.arange(-k, k + 1) + cx) % N)] += p
        for q in range(5200):
            R = int(np.clip(1.6 * (1 - r.random()) ** -.7, 2, 15)); cx, cy = r.integers(0, N, 2); yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; u = np.hypot(xx * r.uniform(.8, 1.2), yy) / R; h[np.ix_((np.arange(-R, R + 1) + cy) % N, (np.arange(-R, R + 1) + cx) % N)] += np.sqrt(np.clip(1 - u * u, 0, 1)) * R / N * .8
        lap = nd.gaussian_filter(h, 2, mode='wrap') - nd.gaussian_filter(h, 16, mode='wrap'); cav = np.clip(.5 + lap / lap.std() * .16, 0, 1); a = np.clip(.5 + .10 * f(70) + .07 * f(14) + .05 * f(2) + (cav - .5) * .75, 0, 1); nx, ny = normal(h.astype(np.float32), 1., 1.); m = np.maximum(1, np.hypot(nx, ny) / .9); out(np.stack([nx / m * .5 + .5, ny / m * .5 + .5, a], -1), 'rock_d', 74); return n
    tile, d, s = SETS[n]; c = Image.open(f'{T}/{n}_albedo.png'); h = np.asarray(Image.open(f'{T}/{n}_height.png'), np.float32) / 65535; m = Image.open(f'{T}/{n}_roughmetal.png')
    if s < 4096: c = c.resize((s, s), Image.LANCZOS); h = np.asarray(Image.fromarray(h).resize((s, s), Image.BOX)); m = m.resize((s, s), Image.LANCZOS)
    c.save(f'{O}/{n}_c.avif', quality=68, subsampling='4:4:4', speed=6); m = np.asarray(m, np.float32) / 255; nx, ny = normal(h, d, tile); out(np.stack([nx * .5 + .5, ny * .5 + .5, m[..., 1]], -1), f'{n}_d', 72); out(np.asarray(Image.fromarray(m[..., 2]).resize((512, 512), Image.BOX)), f'{n}_m', 80); return n
if __name__ == '__main__':
    with Pool(4) as p:
        for n in p.imap_unordered(one, sys.argv[1:] or ['saturn', 'hull', 'tps', *[k for k in SETS if k not in ('hull', 'tps')], 'foil', 'grunge', 'rock', 'suit', 'gas', 'deep']): print(n, flush=True)
