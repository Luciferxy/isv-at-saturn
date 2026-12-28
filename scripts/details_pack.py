"""python3 details_pack.py IN OUT : puts labels and stencils on the detail sheet and writes it, with the floor, padding and paint surfaces, as pictures for the web"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont; from scipy import ndimage as nd; from atlas import CELL, SIZE, SIGNS, MODELLED
IN, OUT = sys.argv[1:3]; F = lambda s, b=1: ImageFont.truetype('/System/Library/Fonts/Supplemental/' + ('Arial Narrow Bold.ttf' if b else 'Arial Narrow.ttf'), s); R = np.random.default_rng(4)
rd = lambda n: np.asarray(Image.open(f'{IN}/dt_{n}.png')).astype(np.float32); s8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
col, rough, light, ao, nor = [(lambda a: a / (65535. if a.max() > 256 else 255.))(rd(n)) for n in ('colour', 'rough', 'light', 'ao', 'normal')]
srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
A = np.dstack([srgb(col[..., :3] * (.28 + .72 * ao[..., :1])), col[..., 3]]); im = Image.fromarray(s8(A), 'RGBA'); d = ImageDraw.Draw(im)
YE, BK, WH, RD, GY = (222, 160, 30, 255), (24, 24, 26, 255), (214, 212, 204, 255), (176, 34, 26, 255), (70, 72, 76, 255)
def cell(n): x, y, w, h = CELL[n]; return x, y, w, h
def mid(x, y, t, f, c): b = d.textbbox((0, 0), t, font=f); d.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=c)
def lines(x, y, w, n, c, h=5, gap=12): # small print
    for k in range(n):
        q = x
        while q < x + w * (1 if k < n - 1 else .6): l = R.integers(8, 34); d.rectangle((q, y + k * gap, min(q + l, x + w), y + k * gap + h), fill=c); q += l + 6
x, y, w, h = cell('hazard'); d.rectangle((x, y, x + w - 1, y + h - 1), fill=BK); [d.polygon([(x + k * 64, y + h), (x + k * 64 + 32, y + h), (x + k * 64 + 96, y), (x + k * 64 + 64, y)], fill=YE) for k in range(-2, 17)]
def tri(cx, cy, r, bolt=True):
    d.polygon([(cx, cy - r), (cx + r * 1.02, cy + r * .78), (cx - r * 1.02, cy + r * .78)], fill=BK); q = r * .80; d.polygon([(cx, cy - q), (cx + q * 1.0, cy + q * .74), (cx - q * 1.0, cy + q * .74)], fill=YE)
    if bolt: d.polygon([(cx + r * .12, cy - r * .42), (cx - r * .24, cy + r * .16), (cx - r * .02, cy + r * .16), (cx - r * .12, cy + r * .56), (cx + r * .26, cy - r * .04), (cx + r * .03, cy - r * .04)], fill=BK)
    else: d.rectangle((cx - r * .07, cy - r * .32, cx + r * .07, cy + r * .20), fill=BK); d.ellipse((cx - r * .09, cy + r * .30, cx + r * .09, cy + r * .48), fill=BK)
hazard_keep = im.crop((0, 1280, 1024, 1344)); d.rectangle((1024, 1280, 1407, 1407), fill=(0, 0, 0, 0)); x, y, w, h = cell('tri'); tri(x + 64, y + 68, 56)
x, y, w, h = cell('sten'); [d.rectangle((x + 8 + (k % 4) * 30, y + 6 + (k // 4) * 104, x + 26 + (k % 4) * 30, y + 14 + (k // 4) * 104), fill=RD) for k in range(8)]; [d.rectangle((x + 6 + (k // 4) * 106, y + 8 + (k % 4) * 30, x + 14 + (k // 4) * 106, y + 26 + (k % 4) * 30), fill=RD) for k in range(8)]; mid(x + 64, y + 62, 'H', F(96), RD)
x, y, w, h = cell('cross'); d.rounded_rectangle((x + 6, y + 6, x + 121, y + 121), 14, fill=WH); d.rectangle((x + 50, y + 24, x + 78, y + 104), fill=RD); d.rectangle((x + 24, y + 50, x + 104, y + 78), fill=RD)
for k in range(1, 5): x, y, w, h = cell(f'n{k}'); mid(x + 64, y + 64, f'0{k}', F(118), GY); d.rectangle((x + 38, y, x + 42, y + 127), fill=(0, 0, 0, 0)); d.rectangle((x + 88, y, x + 92, y + 127), fill=(0, 0, 0, 0))
x, y, w, h = cell('caution'); d.rounded_rectangle((x + 4, y + 4, x + w - 5, y + h - 5), 12, fill=YE); d.rounded_rectangle((x + 4, y + 4, x + w - 5, y + 78), 12, fill=BK); mid(x + w / 2, y + 41, 'CAUTION', F(62), YE); mid(x + w / 2, y + 108, 'PRESSURE DOOR', F(40), BK); mid(x + w / 2, y + 152, 'CHECK GAUGE BEFORE OPENING', F(27), BK)
x, y, w, h = cell('stop'); d.rounded_rectangle((x + 4, y + 4, x + w - 5, y + h - 5), 8, fill=WH); d.rectangle((x + 4, y + 10, x + w - 5, y + 62), fill=RD); mid(x + w / 2, y + 36, 'WARNING  HIGH VOLTAGE', F(33), WH); tri(x + 62, y + 124, 46); lines(x + 126, y + 82, 232, 7, GY)
x, y, w, h = cell('info'); d.rounded_rectangle((x + 4, y + 4, x + w - 5, y + h - 5), 8, fill=WH, outline=GY, width=3); mid(x + w / 2, y + 32, 'HATCH OPERATION', F(26), GY); lines(x + 22, y + 58, 210, 10, (110, 110, 112, 255), 4, 12)
x, y, w, h = cell('chev'); [d.polygon([(x + 20 + k * 90, y + 14), (x + 66 + k * 90, y + 14), (x + 116 + k * 90, y + 64), (x + 66 + k * 90, y + 113), (x + 20 + k * 90, y + 113), (x + 70 + k * 90, y + 64)], fill=RD) for k in range(4)]
x, y, w, h = cell('flow'); d.polygon([(x + 6, y + 30), (x + 380, y + 30), (x + 380, y + 4), (x + 506, y + 64), (x + 380, y + 123), (x + 380, y + 97), (x + 6, y + 97)], fill=YE); [d.polygon([(x + 24 + k * 44, y + 38), (x + 46 + k * 44, y + 38), (x + 70 + k * 44, y + 64), (x + 46 + k * 44, y + 90), (x + 24 + k * 44, y + 90), (x + 48 + k * 44, y + 64)], fill=BK) for k in range(3)]; mid(x + 280, y + 64, 'FLOW', F(56), BK)
for i, t in enumerate(SIGNS):
    x, y = i % 4 * 512, 1536 + i // 4 * 128; red = t in ('FIRE',); bg = RD if red else (30, 84, 60, 255) if t in ('FIRST AID', 'OXYGEN') else (38, 42, 48, 255); d.rounded_rectangle((x + 6, y + 6, x + 505, y + 121), 12, fill=bg); d.rounded_rectangle((x + 13, y + 13, x + 498, y + 114), 8, outline=WH, width=3); mid(x + 256, y + 63, t, F(66 if len(t) < 13 else 58), WH)
a = np.asarray(im).astype(np.float32) / 255; lab = np.zeros((SIZE, SIZE), bool); lab[1280:] = True; lab[1280:1344, 1408:1536] = False
# worn print: small chips and stains
n = nd.gaussian_filter(R.random((SIZE, SIZE)), 1.4); n = (n - n.mean()) / n.std(); big = nd.gaussian_filter(R.random((SIZE, SIZE)), 24); big = (big - big.mean()) / big.std(); chip = (n + big * .9 > 3.0) & lab; dirt = 1 - .10 * np.clip(big + .4 * n, 0, 2.5)
al = np.where(chip, 0, a[..., 3]); c = a[..., :3] * np.where(lab, dirt, 1)[..., None]
# no dark edges: colours run on under the transparent part
i = nd.distance_transform_edt(al < .5, return_distances=False, return_indices=True); c = np.where((al < .02)[..., None], c[i[0], i[1]], c)
Image.fromarray(s8(np.dstack([c, al])), 'RGBA').save(f'{OUT}/kit_c.avif', quality=88, subsampling='4:4:4', speed=5)
flat = nor[..., 3] < .5; nx = np.where(flat | lab, .5, nor[..., 0]); ny = np.where(flat | lab, .5, nor[..., 1]); ro = np.where(lab, .55, np.where(flat, .6, rough[..., 0])); Image.fromarray(s8(np.dstack([nx, ny, ro]))).save(f'{OUT}/kit_d.avif', quality=88, subsampling='4:4:4', speed=5)
Image.fromarray(s8(np.sqrt(np.where(lab[..., None], 0, light[..., :3])))).resize((1024, 1024), Image.BOX).save(f'{OUT}/kit_e.avif', quality=80, speed=5)
# ---- surfaces that repeat: height -> slope
def slope(H, k): gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k; gy = (np.roll(H, 1, 0) - np.roll(H, -1, 0)) * k; l = np.sqrt(gx * gx + gy * gy + 1); return -gx / l * .5 + .5, -gy / l * .5 + .5
def noise(n, s, seed): r = np.random.default_rng(seed).random((n, n)); q = nd.gaussian_filter(r, s, mode='wrap'); return (q - q.mean()) / q.std()
def save(n, H, k, ro, q=86): x, y = slope(H, k); Image.fromarray(s8(np.dstack([x, y, ro]))).save(f'{OUT}/{n}_d.avif', quality=q, subsampling='4:4:4', speed=5)
N = 512; Y, X = np.mgrid[0:N, 0:N] / N
u = (X * 16) % 1; ridge = np.clip(np.minimum(u, 1 - u) * 5 - .55, 0, 1); H = ridge + noise(N, 1.2, 1) * .03; save('ridge', H, 3.2, np.clip(.62 - .16 * ridge + noise(N, 6, 2) * .05, 0, 1))      # 16 rubber ribs to a tile
H = np.zeros((N, N))
for i in range(8):
    for j in range(8): # diamond plate: little bars, turned one way and the other
        cx, cy = (i + .5) / 8, (j + .5) / 8; dx, dy = (X - cx + .5) % 1 - .5, (Y - cy + .5) % 1 - .5; s = 1 if (i + j) % 2 else -1; p, q = (dx + s * dy) * .7071, (dx - s * dy) * .7071; H = np.maximum(H, np.clip((1 - np.sqrt((p / .052) ** 2 + (q / .017) ** 2)) * 2.2, 0, 1))
save('plate', H + noise(N, 1.5, 3) * .02, 3.5, np.clip(.56 - .18 * H + noise(N, 8, 4) * .05, 0, 1))
N = 1024; w1, w2 = noise(N, 9, 5), noise(N, 22, 6); f1, f2 = (lambda q: (q - q.mean()) / q.std())(nd.gaussian_filter(np.random.default_rng(21).random((N, N)), (9, 60), mode='wrap')), (lambda q: (q - q.mean()) / q.std())(nd.gaussian_filter(np.random.default_rng(22).random((N, N)), (48, 11), mode='wrap')); H = .55 * f1 * np.clip(w2 + .3, 0, 2) + .45 * f2 * np.clip(-w2 + .2, 0, 2) + noise(N, 34, 23) * 1.6 + noise(N, 2, 7) * .03; save('crease', H, 6., np.clip(.72 + noise(N, 5, 8) * .05, 0, 1))      # padding: soft folds
# paint: stains (r), scratches (g), polish (b)
sc = Image.new('L', (N * 2, N * 2), 0); q = ImageDraw.Draw(sc)
for _ in range(150):
    x, y = R.random(2) * N * 2; a = R.normal(.5, .7); l = R.lognormal(4.0, .8)
    for k in range(int(R.integers(1, 4))): o = R.normal(0, 7, 2); q.line((x + o[0], y + o[1], x + o[0] + math.cos(a) * l, y + o[1] + math.sin(a) * l), fill=int(R.integers(60, 230)), width=1)
sc = np.asarray(sc.resize((N, N), Image.LANCZOS)).astype(np.float32) / 255; run = nd.gaussian_filter(R.random((N, N)), (40, 3), mode='wrap'); run = (run - run.mean()) / run.std(); blot = noise(N, 16, 9) + noise(N, 50, 10); speck = noise(N, 1.3, 11) + .8 * noise(N, 12, 12)
stain = np.clip(.13 * np.clip(blot - .6, 0, 4) + .10 * np.clip(run - .5 + .4 * blot, 0, 4) + .5 * np.clip(speck - 3.9, 0, 1), 0, 1); Image.fromarray(s8(np.dstack([stain, sc, np.clip(.5 + .13 * blot + .06 * run, 0, 1)]))).save(f'{OUT}/scuff_d.avif', quality=84, subsampling='4:4:4', speed=5)
print('ok')
