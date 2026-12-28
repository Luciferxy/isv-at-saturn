"""python3 globe.py : all of Enceladus as one picture, seen from above the landing place (Web/public/moon/globe.avif).
Red, green: slope away from the pole and round it. Blue: brightness. The middle of the picture is the landing place, its edge the far side; r = sqrt(angle / 180 degrees), so there is most detail where the lander comes down.
Units: 10 m. The cracks run along x, the crack at the landing place is one of them (scripts/enceladus.py)."""
import numpy as np, os, sys; from PIL import Image; from scipy import ndimage as nd
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Web', 'public', 'moon'); N, RAD = 2048, 25210.; R = np.random.default_rng(12)
g = (np.arange(N) + .5) / N * 2 - 1; U, V = np.meshgrid(g, g); r = np.maximum(np.hypot(U, V), 1e-5); th = np.pi * np.minimum(r, 1.1) ** 2; c, s = U / r, V / r; D = np.stack([np.sin(th) * c, np.cos(th), np.sin(th) * s]).astype(np.float32); x, z = th * RAD * c, th * RAD * s; d0 = th * RAD
B = 64; T = [nd.gaussian_filter(R.standard_normal((B, B, B)).astype(np.float32), .9, mode='wrap') for _ in range(4)]; T = [t / t.std() for t in T]; T2 = [nd.gaussian_filter(R.standard_normal((512, 512)).astype(np.float32), 1.1, mode='wrap') for _ in range(4)]; T2 = [t / t.std() for t in T2]
n3 = lambda i, k: nd.map_coordinates(T[i % 4], [(D[q] * k + 31.7 + 7.3 * i) % B for q in range(3)], order=1, mode='grid-wrap'); f3 = lambda i, k, o=5, h=.5: sum(n3(i + j, k * 2.03 ** j) * h ** j for j in range(o)); n2 = lambda i, a, b: nd.map_coordinates(T2[i % 4], np.broadcast_arrays(a % 512, b % 512), order=1, mode='grid-wrap')
ss = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1))
# young plains round the pole, old cratered land further out
old = ss(.75, 1.35, th + .16 * f3(1, 3.)); h = 46 * f3(0, 2.6) + 24 * f3(2, 14., 4); tone = .90 + .025 * f3(3, 4.) - .05 * old
rid = lambda i, k, o: sum((1 - np.abs(n3(i + j, k * 2.1 ** j)) * 1.05) * .5 ** j for j in range(o)) / 1.75
cr = np.clip(rid(1, 9., 4) - .62, 0, 1) * (1 - old * .7); h -= 120 * cr ** 1.5; tone -= .10 * cr       # broken belts
for _ in range(1150): # craters, softened with age
    q = R.standard_normal(3); q /= np.linalg.norm(q); a = np.arccos(q[1]); rr = np.clip(.0042 * R.random() ** -.62, 0, .075)
    if R.random() > (.05 + .95 * ss(.8, 1.5, a)): continue
    uu, vv = np.sqrt(a / np.pi) * np.array((q[0], q[2])) / np.hypot(q[0], q[2]); w = rr * 2.4 / (2 * np.pi * max(np.sqrt(a / np.pi), .1)) * 1.6; w = max(w, rr * 2.4 / max(np.sin(a), .12) * np.sqrt(a / np.pi) * 1.1); i0, i1, j0, j1 = (int(np.clip((k + 1) / 2 * N, 0, N)) for k in (vv - w, vv + w, uu - w, uu + w))
    if i1 - i0 < 3 or j1 - j0 < 3: continue
    e = np.arccos(np.clip(np.tensordot(q.astype(np.float32), D[:, i0:i1, j0:j1], 1), -1, 1)) / rr; k = rr * RAD * R.uniform(.05, .17); h[i0:i1, j0:j1] += k * (np.where(e < 1, e * e * 1.25 - 1.05, .20 * np.exp(-np.clip(e - 1, 0, 9) * 3.2)) + (.30 * np.exp(-(e / .16) ** 2) if rr > .03 else 0)) * ss(2.4, 1.6, e); tone[i0:i1, j0:j1] += .02 * np.exp(-(e - 1) ** 2 * 6)
# the four long cracks and the wrinkled ice between them
near = ss(400, 760, d0); pol = ss(11500, 6500, d0); wr = n2(0, x * .0011, z * .0135 + .9 * n2(1, x * .0016, z * .0016)); h += 13. * wr * pol * near; h += 5. * n2(2, x * .004, z * .035 + n2(3, x * .003, z * .003)) * pol * near
for k, (zc, half, bend) in enumerate(((-16., 6900, 420), (-3700., 5600, 520), (3450., 6300, 480), (6900., 4300, 600))):
    mid = zc + bend * (np.sin(x * .00052 + k * 1.7) - np.sin(k * 1.7)) + 130 * n2(k, x * .0021, k * 40.) * near; q = np.abs(z - mid); on = ss(half, half * .8, np.abs(x)) * near; h -= 62 * np.exp(-(q / 62) ** 2) * on; h += 17 * np.exp(-((q - 135) / 60) ** 2) * on; tone -= .42 * np.exp(-(q / 85) ** 2) * on + .10 * np.exp(-(q / 300) ** 2) * on
    for m in range(16): # branches at the ends
        sg = R.choice([-1, 1]); xb = sg * half * R.uniform(.35, .98); a = R.uniform(.35, 1.0) * R.choice([-1, 1]); u, v = (x - xb) * np.cos(a) + (z - mid) * np.sin(a), -(x - xb) * np.sin(a) + (z - mid) * np.cos(a); l = R.uniform(700, 2300); e = np.abs(v + 90 * n2(m, u * .004, m * 9.)); o2 = ss(0, 130, u * sg) * ss(l, l * .4, u * sg) * near; h -= 26 * np.exp(-(e / 38) ** 2) * o2; tone -= .16 * np.exp(-(e / 55) ** 2) * o2
h = h.astype(np.float32); gv, gu = np.gradient(h, 2. / N); hr, hp = gu * c + gv * s, -gu * s + gv * c; st = hr / (2 * np.pi * r * RAD); sp_ = hp * r / (RAD * np.maximum(np.sin(th), .02)); lim = lambda q: np.tanh(q * 1.5) / 1.5
Image.fromarray((np.clip(np.dstack([lim(st) * .75 + .5, lim(sp_) * .75 + .5, np.clip(tone, .2, 1)]), 0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/globe.avif', quality=87, subsampling='4:4:4', speed=5); print('globe', os.path.getsize(f'{O}/globe.avif') // 1000, 'KB', 'slopes', np.percentile(np.abs(st), [50, 90, 99]).round(3))
if len(sys.argv) > 1: L = np.array((-.73, .22, -.65)); nn = np.dstack([-st, np.ones_like(st), -sp_]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); Image.fromarray((np.clip((nn @ np.array((-.5, .55, .5))), 0, 1) * tone * 255).astype(np.uint8)).save(sys.argv[1], quality=90)
