"""The ground on Enceladus -> Web/public/moon. 1 unit = 10 m, the lander stands at 0,0, the crack with the geysers runs from left to right about 16 units ahead (-z).
near: 120 x 120 units, far: 1400 x 1400. Heights as whole centimetres, light.avif: r = sunlight that gets there, g = open sky, b = tone."""
import numpy as np, os, gzip, json
from scipy import ndimage as nd; from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); O = f'{H}/../Web/public/moon'; os.makedirs(O, exist_ok=True); r = np.random.default_rng(8)
G = 512; T = [nd.gaussian_filter(r.standard_normal((G, G)), 1.2, mode='wrap') for _ in range(6)]; T = [t / t.std() for t in T]
def n(i, x, z): return nd.map_coordinates(T[i], [(z * 4) % G, (x * 4) % G], order=3, mode='grid-wrap', prefilter=True)
def fbm(i, x, z, k, o=5, g=.5): return sum(n((i + j) % 6, x * k * 2 ** j + j * 17.3, z * k * 2 ** j - j * 9.1) * g ** j for j in range(o)) / 1.35
def ridge(i, x, z, k, o=5, g=.5): return sum((1 - np.abs(n((i + j) % 6, x * k * 2 ** j + j * 17.3, z * k * 2 ** j - j * 9.1)) * 1.1) * g ** j for j in range(o)) / 1.9
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def crack(x): return -16. + 2.6 * np.sin(x * .055 + .4) + 1.1 * np.sin(x * .16 + 2.) + .35 * np.sin(x * .47)
def height(x, z, fine):
    d = np.abs(z - crack(x)) * .97; far = ss(25, 420, np.hypot(x, z)); c = crack(x)
    # long ridges side by side with the crack, as in the pictures from Cassini
    zz = z - c + fbm(2, x, z, .012, 3) * 6; h = (ridge(0, x * .22, zz, .010, 4) - .45) * (1.2 + 26 * far) + fbm(1, x, z, .018, 4) * (.25 + 3.5 * far)
    h += 1.15 * np.exp(-((d - 3.4) / 1.7) ** 2) * (1 + .45 * fbm(3, x, z, .10, 3)) + .5 * np.exp(-((d - 8.5) / 2.6) ** 2) * (1 + .6 * fbm(4, x, z, .06, 3))
    e = d + .55 * fbm(5, x, z, .22, 4, .55); w = 1.75 + .5 * np.sin(x * .09 + 1.); h -= 7.5 * ss(w, w * .28, e) * (1 + .12 * fbm(3, x, z, .3, 3)); h -= .9 * ss(w + .9, w, e) * ss(-.4, .7, fbm(0, x, z, .16, 2))
    # the plain around the lander is calm
    calm = ss(9.5, 3., np.hypot(x, z)); h = h * (1 - calm * .93)
    if fine: h += .055 * fbm(1, x, z, .42, 4, .55) * (1 - calm * .6) + .16 * np.maximum(0, ridge(2, x, z, .11, 3) - .93) * 2.2 * (1 - calm); 
    if fine: # long broken fractures in two directions
        for a, i, k, dep, sc in ((.16, 4, .30, .22, .021), (-.62, 5, .22, .13, .030), (.95, 0, .17, .08, .034)):
            u, v = x * np.cos(a) + z * np.sin(a), -x * np.sin(a) + z * np.cos(a); v = v + .55 * fbm(i, x, z, .09, 4); q = np.abs(n(i, u * sc * .22 + 5 * i, v * sc * 3.2)); on = ss(.10, .75, n((i + 2) % 6, u * .035, v * .05)); h -= dep * ss(.10, .0, q) * on * (1 - calm) * ss(3.5, 6., d); h += dep * .25 * ss(.30, .12, q) * on * (1 - calm) * ss(3.5, 6., d)
    if fine: h += .010 * fbm(3, x, z, 1.6, 3, .6)
    return h
L = np.array([-np.sin(np.radians(48)) * np.cos(np.radians(12.5)), np.sin(np.radians(12.5)), -np.cos(np.radians(48)) * np.cos(np.radians(12.5))])
def light(h, cell, steps):
    """march towards the Sun, soft at the edges"""
    N = h.shape[0]; best = np.full(h.shape, 9., np.float32); dx, dz = L[0] / np.hypot(L[0], L[2]), L[2] / np.hypot(L[0], L[2]); t = L[1] / np.hypot(L[0], L[2]); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for s in steps: q = nd.map_coordinates(h, [yy + dz * s, xx + dx * s], order=1, mode='nearest'); best = np.minimum(best, (h + .02 + t * s * cell - q) / (s * cell * .022 + .015))
    sun = ss(-1, 1, best); ao = np.zeros_like(h)
    for q, w in ((2, .2), (6, .3), (18, .3), (50, .2)): b = nd.gaussian_filter(h, q); ao += w * np.clip((h - b) / (q * cell * .55), -1, 1)
    return sun, np.clip(.82 + .55 * ao, .12, 1)
out = {}
for name, S, N, fine in (('near', 120., 2048, True), ('far', 1400., 1024, False)):
    g = ((np.arange(N) + .5) / N - .5) * S; x, z = np.meshgrid(g, g); h = height(x, z, fine).astype(np.float32); base = float(height(np.zeros((1, 1)), np.zeros((1, 1)), True)[0, 0]); h -= base; cell = S / N
    if name == 'far': nearh, ns = keep; m = (np.abs(x) < 50) & (np.abs(z) < 50); h -= .35 * m   # stays just under the finer piece
    keep = (h, S); sun, ao = light(h, cell, [1, 1.7, 2.6, 4, 6, 9, 13, 18, 25, 34, 46, 62, 84, 112, 150, 200] if N == 2048 else [1, 1.6, 2.5, 4, 6, 9, 13, 19, 28, 40]); tone = .5 + .16 * fbm(2, x, z, .05 if fine else .008, 5) + (.05 * fbm(5, x, z, 1.1, 3) if fine else 0); d = np.abs(z - crack(x)); tone -= .30 * np.exp(-((d - 1.6) / 1.6) ** 2)      # bluer, coarser ice by the crack
    U = 1000 if fine else 150; q = np.round(h * U).astype(np.int32); lo = int(q.min()); q = (q - lo).astype(np.uint16) if q.max() - lo < 65535 else None; dl = np.diff(q.astype(np.int32), axis=1, prepend=0).astype(np.int16); dl[:, 0] = np.diff(q[:, 0].astype(np.int32), prepend=0).astype(np.int16); b = dl.astype('<i2').view(np.uint8).reshape(-1, 2); z2 = gzip.compress(np.concatenate([b[:, 0], b[:, 1]]).tobytes(), 9); open(f'{O}/{name}.bin', 'wb').write(z2)
    Image.fromarray((np.stack([sun, ao, np.clip(tone, 0, 1)], -1) * 255 + .5).astype(np.uint8)).save(f'{O}/{name}.avif', quality=84, subsampling='4:4:4', speed=6); out[name] = dict(size=S, n=N, lo=lo / U, unit=1 / U); print(name, 'height %.1f to %.1f' % (h.min(), h.max()), len(z2) // 1000, 'KB', os.path.getsize(f'{O}/{name}.avif') // 1000, 'KB')
    if name == 'near': gy, gx = np.gradient(h, cell); nn = np.stack([-gx, np.ones_like(h), -gy], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); sh = np.clip((nn @ L), 0, 1) * sun * 1.6 + ao * .10; Image.fromarray((np.clip(sh, 0, 1) ** .45 * 255).astype(np.uint8)).resize((1000, 1000)).save('/tmp/enc.png')
out['jets'] = [[round(float(q), 2), round(float(crack(q)), 2), round(float(k), 2)] for q, k in zip(np.sort(r.uniform(-46, 46, 15)), r.uniform(.55, 1.25, 15))]; json.dump(out, open(f'{O}/moon.json', 'w'))
