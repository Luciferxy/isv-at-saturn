"""Cuts the last minute of the theme for the film: 11:50 to 12:50.2, quiet dip at 0:33, climax at 0:46.
python3 make_film.py <song file> <out.mp3 or out.wav>     (needs ffmpeg, numpy)     Film second 0 = 11:50.0 in the song."""
import sys, subprocess, numpy as np
SR, A, L = 44100, 710.0, 60.2
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2)[int(A * SR):int((A + L) * SR)].astype(np.float64); t = np.arange(len(x)) / SR
x *= (np.clip(t / .5, 0, 1) ** 2 * (.5 + .5 * np.cos(np.pi * np.clip((t - (L - 2.4)) / 2.3, 0, 1))))[:, None]; g = min(.93 / np.abs(x).max(), 1.6); x *= g      # no squeezing: quiet stays quiet, loud stays loud
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-map_metadata', '-1', *([] if sys.argv[2].endswith('.wav') else ['-c:a', 'libmp3lame', '-b:a', '192k']), sys.argv[2]], input=x.astype(np.float32).tobytes(), check=True)
lv = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
print('gain %.2f, start %.0f dB, dip %.1f dB, climax %.1f dB, last .1 s %.0f dB, peak %.2f' % (g, lv(0, .1), lv(33, 39), lv(47, 55), lv(L - .1, L), np.abs(x).max()))
