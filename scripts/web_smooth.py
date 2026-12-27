"""Takes the grain out of the baked shade and lamp light in Web/raw (run after web_export.py, before `npm run pack`).
Corners that share a point and a direction get one value, then values relax along the surface; sharp edges keep their own."""
import json, os, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Web', 'raw'); J = json.load(open(f'{R}/ship.json')); B = bytearray(open(f'{R}/ship.bin', 'rb').read())
if J.get('smoothed'): raise SystemExit('already smoothed')
T = np.dtype([('p', '<i2', 4), ('n', '<i2', 4), ('u', '<f4', 2), ('c', 'u1', 4), ('l', 'u1', 4)]); before = after = 0.
for p in J['parts']:
    G = p['groups']; V = [np.frombuffer(B, T, g['verts'], g['v']).copy() for g in G]; I = []; o = 0
    for g, v in zip(G, V): I.append(np.frombuffer(B, '<u4', g['tris'] * 3, g['i']).reshape(-1, 3) + o); o += len(v)
    A = np.concatenate(V); F = np.concatenate(I); key = np.concatenate([A['p'][:, :3].astype(np.int32), np.round(A['n'][:, :3] / 2600.).astype(np.int32)], 1); _, k = np.unique(key, axis=0, return_inverse=True); k = k.ravel(); n = k.max() + 1; c = np.bincount(k, minlength=n)
    # work in real light: shade is stored directly, lamps as a square root
    X = np.concatenate([A['c'][:, 3:4] / 255., (A['l'] / 255.) ** 2], 1); m = np.stack([np.bincount(k, X[:, i], n) / c for i in range(5)], 1)
    E = np.unique(np.sort(k[np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])], 1), axis=0); E = E[E[:, 0] != E[:, 1]]; d0 = np.abs(m[E[:, 0], 0] - m[E[:, 1], 0]).mean()
    deg = np.bincount(E.ravel(), minlength=n); st = np.array([.62, .42, .42, .42, .5])
    for _ in range(4 if not p['name'].startswith('man_') else 2):
        s = np.stack([np.bincount(E[:, 0], m[E[:, 1], i], n) + np.bincount(E[:, 1], m[E[:, 0], i], n) for i in range(5)], 1) / np.maximum(deg, 1)[:, None]; m = np.where(deg[:, None] > 0, m + (s - m) * st, m)
    d1 = np.abs(m[E[:, 0], 0] - m[E[:, 1], 0]).mean(); before += d0; after += d1; Y = m[k]; A['c'][:, 3] = np.round(np.clip(Y[:, 0], 0, 1) * 255); A['l'] = np.round(np.sqrt(np.clip(Y[:, 1:], 0, 1)) * 255); o = 0
    for g, v in zip(G, V): B[g['v']:g['v'] + len(v) * 32] = A[o:o + len(v)].tobytes(); o += len(v)
J['smoothed'] = 1; open(f'{R}/ship.bin', 'wb').write(B); json.dump(J, open(f'{R}/ship.json', 'w')); print('step between neighbours %.4f -> %.4f' % (before / len(J['parts']), after / len(J['parts'])))
