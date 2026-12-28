"""Raw light (Web/raw/lm_*.npy) -> Web/public/inside/*.avif. Evened out so every room has a pleasant brightness, grain removed, stored as a square root. Prints the scale each room needs."""
import numpy as np, glob, os, json
from PIL import Image; from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); W = f'{H}/../Web'; T = dict(lobby=.36, cabins=.36, lounge=.32, garden=.40, mess=.34, bridge=.155, tube=.38, node=.38, hub=.38, airlock=.44, lift=.50, lab=.38, gym=.35, medbay=.40, view=.36, cargo=.36, reactor=.30, pod=.16, cockpit=.16); out = {}; D = os.environ.get('OUTD', f'{W}/public/inside')
for f in sorted(glob.glob(f'{W}/raw/lm_*.npy')):
    n = os.path.basename(f)[3:-4]; a = np.load(f).astype(np.float32); m = a.max(2) > 1e-6; md = np.stack([nd.median_filter(a[..., k], 3) for k in range(3)], -1); mm = nd.uniform_filter(m.astype(np.float32), 3) > .99; a = np.where((mm & (a.mean(2) > md.mean(2) * 1.7 + .002))[..., None], md, a); l = a.mean(2); s = T.get(n, .4) / np.percentile(l[m], 62); a *= s
    # edge-keeping smoothing in log space, inside the islands only
    b = np.log(a + .01); c = b.copy(); w = m[..., None].astype(np.float32)
    for r, k in ((1, .35), (2, .22)):
        num = np.zeros_like(c); den = np.zeros(c.shape[:2] + (1,), np.float32)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                q = np.roll(c, (dy * r, dx * r), (0, 1)); g = np.roll(w, (dy * r, dx * r), (0, 1)) * np.exp(-((q - c) ** 2).sum(2, keepdims=True) / (2 * k * k) - (dx * dx + dy * dy) / 5.); num += q * g; den += g
        c = np.where(den > 0, num / np.maximum(den, 1e-6), c)
    a = np.where(m[..., None], np.exp(c) - .01, 0); i = nd.distance_transform_edt(~m, return_distances=False, return_indices=True); a = a[i[0], i[1]]   # colours run out over the gaps
    top = float(np.clip(np.percentile(a[m].max(1), 99.7), 1.5, 8.)); e = np.sqrt(np.clip(a / top, 0, 1)); os.makedirs(D, exist_ok=True); Image.fromarray((e * 255 + .5).astype(np.uint8)).save(f'{D}/{n}.avif', quality=82, subsampling='4:4:4', speed=6); out[n] = round(top, 3); q = np.load(f'{W}/raw/pr_{n}.npy').astype(np.float32) * s; pt = float(np.clip(q.max(), 1., 12.)); Image.fromarray((np.sqrt(np.clip(q / pt, 0, 1)) * 255 + .5).astype(np.uint8)).save(f'{D}/{n}_r.avif', quality=80, subsampling='4:4:4', speed=5); out[n + '_r'] = round(pt, 3); print(n, 'gain %.1f' % s, 'top %.2f' % top, os.path.getsize(f'{D}/{n}.avif') // 1000, 'KB')
json.dump(out, open(f'{D}/light.json', 'w'))
