"""Cuts one calm 59.8 s phrase out of the theme and makes it loop without a seam.
python3 make_loop.py <song file> <out.mp3>     (needs ffmpeg, numpy, scipy)"""
import sys, subprocess, json, os, numpy as np
from scipy.ndimage import uniform_filter1d, gaussian_filter1d
from scipy.signal import fftconvolve
SR = 44100; START, LEN, X = 656.9, 59.8, 3.5           # 10:56.9, one phrase, crossfade
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2); m = x.mean(1)
# exact length of the phrase: slide the later music over the earlier until the note attacks line up
def attacks(a): 
    d = np.diff(np.log1p(400 * np.abs(np.lib.stride_tricks.sliding_window_view(np.pad(a, (0, 1024)), 1024)[::64] @ np.exp(-2j * np.pi * np.outer(np.arange(1024), np.arange(6, 90)) / 1024))), axis=0); return np.maximum(d, 0).sum(1)
s = int(START * SR); w = 8 * SR; pad = int(.12 * SR); a = attacks(m[s:s + w]); b = attacks(m[s + int(LEN * SR) - pad:s + int(LEN * SR) + w + pad]); a = a - a.mean(); b = b - b.mean()
c = [float((a * b[k:k + len(a)]).sum() / np.sqrt((a * a).sum() * (b[k:k + len(a)] ** 2).sum())) for k in range(len(b) - len(a))]; k = int(np.argmax(c)); L = int(LEN * SR) - pad + k * 64
print(f'phrase {L / SR:.3f} s, attacks agree {c[k]:.3f}')
n = int(X * SR); y = x[s:s + L + n].astype(np.float64)
# slow loudness: take the rise out, keep the breathing of the music
env = np.sqrt(uniform_filter1d((y ** 2).mean(1), 9 * SR, mode='nearest')); db = 20 * np.log10(env); g = -(db - db.mean()); g = gaussian_filter1d(g[::441], 300, mode='nearest'); g = np.interp(np.arange(len(y)), np.arange(len(g)) * 441, g); swell = 1.1 * np.sin(2 * np.pi * np.arange(len(y)) / L - np.pi / 2); y *= 10 ** ((g + swell) / 20)[:, None]
r = np.linspace(0, 1, n)[:, None]; rho = float((y[:n] * y[L:]).sum() / np.sqrt((y[:n] ** 2).sum() * (y[L:] ** 2).sum())); fi, fo = np.sin(r * np.pi / 2), np.cos(r * np.pi / 2); norm = np.sqrt(fi ** 2 + fo ** 2 + 2 * max(rho, 0) * fi * fo); z = y[:L].copy(); z[:n] = (y[:n] * fi + y[L:] * fo) / norm
z *= 10 ** (-21 / 20) / np.sqrt((z ** 2).mean()); p = np.abs(z).max(); z = np.tanh(z / .9) * .9 if p > .85 else z
# the file starts and ends inside the loop, so gaps that encoders add never fall on the join
e = SR // 2; out = np.concatenate([z[-e:], z, z[:e]]).astype(np.float32)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '192k', sys.argv[2]], input=out.tobytes(), check=True)
json.dump(dict(length=L / SR, lead=.25), open(os.path.splitext(sys.argv[2])[0] + '.json', 'w'))
# ---- checks on the join
lv = 20 * np.log10(np.sqrt(uniform_filter1d((np.concatenate([z, z]) ** 2).mean(1), SR))); q = lv[SR:-SR]; print('peak %.2f' % np.abs(z).max(), 'loudest-quietest second %.1f dB' % (np.percentile(q, 99) - np.percentile(q, 1)), 'level across join %+.1f dB' % (lv[L + 2 * SR] - lv[L - 2 * SR]))
d = np.abs(np.diff(np.concatenate([z[-SR:], z[:SR]]), axis=0)).max(1); print('step at the join %.4f, usual largest step %.4f' % (d[SR - 1], np.percentile(d, 99)))
