# Tileable PBR surface textures. colour -> *_c.webp ; normal x, normal y and roughness packed in *_n.webp
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
out = sys.argv[1]; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(3)
def fn(n, lo, hi, p=0, sx=1, sy=1):                                                            # band-limited tileable noise, 0..1
    f = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(f * sx, f * sy); r = np.hypot(X, Y); m = ((r >= lo) & (r <= hi)) / np.maximum(r, 1) ** p; a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * m).real; a = (a - a.mean()) / a.std(); return np.clip(a / 5 + .5, 0, 1)
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def cells(n, k, seed=1):                                                                       # tileable distance to nearest and second-nearest point
    r = np.random.default_rng(seed); P = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + r.random((k * k, 2))) / k; Q = np.concatenate([P + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); from scipy.spatial import cKDTree
    g = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1) + .5) / n; d, i = cKDTree(Q).query(g.reshape(-1, 2), k=2); return d[:, 0].reshape(n, n) * k, d[:, 1].reshape(n, n) * k, (i[:, 0] % (k * k)).reshape(n, n)
hexc = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)]) / 255
def mix(a, b, t): a = hexc(a) if isinstance(a, str) else a; b = hexc(b) if isinstance(b, str) else b; return a + (b - a) * t[..., None]
def save(name, c, h, rough, k, q=84):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(gx * gx + gy * gy + 1); N = np.stack([-gx / l * .5 + .5, gy / l * .5 + .5, np.clip(rough, 0, 1)], -1)
    Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).save(f'{out}/{name}_c.webp', quality=q, method=6); Image.fromarray((N * 255).astype('u1')).save(f'{out}/{name}_n.webp', quality=88, method=6)
n = 512
# asphalt: packed stones in bitumen
a, b, i = cells(n, 46, 2); r = np.random.default_rng(1).random(46 * 46)[i]; st = S(.62, .25, a) ; big = fn(n, 1, 9, 1); h = st * (.5 + .5 * r) + .15 * fn(n, 40, 200); c = mix('#2c2b2b', '#55524e', st * (.35 + .65 * r)); c = c * (.86 + .3 * big[..., None]); save('asphalt', c, h, .93 - .22 * st * r - .1 * big, 1.5)
# mud: churned lumps with two smooth wheel ruts running along v
m = 1024; x = np.arange(m) / m; X = np.tile(x, (m, 1)); Y = X.T; wob = (fn(m, 1, 3, 1) - .5) * .05; lum = fn(m, 6, 60, 1.1); fine = fn(m, 60, 300, .6); a, b, i = cells(m, 26, 4); clod = S(.75, .15, a) * np.random.default_rng(5).random(26 * 26)[i]
rut = sum(np.exp(-(((X + wob - c + .5) % 1 - .5) / .055) ** 2) for c in (.17, .36, .64, .83)); tread = (.5 + .5 * np.sin(Y * 2 * np.pi * 64 + np.abs(((X * 4.6) % 1) - .5) * 7)) * rut; h = nd.gaussian_filter(lum * 1.0 + clod * .22, 2.2, mode='wrap') + fine * .05 - rut * .75 + tread * .06; hn = (h - h.min()) / (h.max() - h.min()); wetm = S(.44, .26, hn)
c = mix('#4b3726', '#2e2015', S(.75, .3, hn)); c = mix(c, '#5f4a35', S(.62, .9, hn) * .5); c = c * (.9 + .2 * fine[..., None]); c = mix(c, '#21170f', wetm * .7); save('mud', c, h, .88 - .66 * wetm, 6.5, 82)
# gravel verge
a, b, i = cells(n, 30, 7); r = np.random.default_rng(2).random(900)[i]; st = S(.7, .1, a); fine = fn(n, 60, 220, .4); c = mix('#6f5a41', '#b8a58a', st * (.3 + .7 * r)); c = mix(c, '#7a6146', S(.45, .7, fn(n, 1, 6, 1)) * .6); save('gravel', c * (.85 + .3 * fine[..., None]), st * (.4 + .6 * r) + .12 * fine, .95 - .1 * st, 3.2)
# grass seen from above: thousands of blades
im = Image.new('RGB', (n * 2, n * 2), '#3c421d'); hi = Image.new('L', im.size, 40); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hi)
for k in range(15000):
    x, y = rng.random(2) * n * 2; an = rng.random() * 6.28; L = rng.uniform(10, 34); t = k / 15000; cc = np.array([[92, 104, 45], [120, 124, 58], [150, 140, 76], [72, 88, 38]][rng.integers(4)]) * (.55 + .5 * t)
    for ox in (-n * 2, 0, n * 2):
        for oy in (-n * 2, 0, n * 2):
            if -40 < x + ox < n * 2 + 40 and -40 < y + oy < n * 2 + 40: e = (x + ox, y + oy, x + ox + np.cos(an) * L, y + oy + np.sin(an) * L); d.line(e, tuple(int(v) for v in cc), 3); dh.line(e, int(60 + 180 * t), 3)
c = np.asarray(im.resize((n, n), 3)) / 255; h = np.asarray(hi.resize((n, n), 3)) / 255; save('grass', c * (.8 + .4 * fn(n, 1, 8, 1)[..., None]), h, np.full((n, n), .93), 2.0)
# layered rock
w = fn(n, 1, 6, 1.4); X = np.tile(np.arange(n) / n, (n, 1)); lay = .5 + .5 * np.sin((X.T * 7 + (w - .5) * 3.2) * 2 * np.pi); a, b, i = cells(n, 7, 9); cr = S(.0, .09, b - a); f = fn(n, 8, 200, 1); h = lay * .35 + f * .8 + cr * .35 + w; c = mix('#6b5b4d', '#a8957c', np.clip(lay * .4 + f * .9 - .15, 0, 1)); c = mix('#3d342c', c, .35 + .65 * cr); save('rock', c, h, .92 - .1 * f, 5)
# concrete with form lines and streaks
f = fn(n, 20, 230, .5); s = fn(n, 1, 60, .7, 1, 9); Y = np.tile(np.arange(n) / n, (n, 1)).T; X = Y.T; ln = np.minimum(S(.0, .006, np.abs(((Y * 4) % 1) - .5) / 4), S(0, .006, np.abs(((X * 2) % 1) - .5) / 2)); a, b, i = cells(n, 34, 3); pit = S(.0, .12, a); c = mix('#8f8778', '#cbc1ae', np.clip(.35 * f + .75 * s, 0, 1)) * (.72 + .28 * ln[..., None]) * (.8 + .2 * pit[..., None]); save('concrete', c, .5 * f + .7 * ln + .5 * pit, .84 + .1 * f, 2.2)
# plaster
f = fn(n, 6, 60, .9); g = fn(n, 60, 250, .3); st = fn(n, 1, 40, .9, 1, 7); save('plaster', mix('#cfc7ba', '#ffffff', np.clip(.35 + .5 * st + .3 * f - .1, 0, 1)), f + .35 * g, .88 + .1 * g, 2.4)
# clay barrel tiles
k = 8; Yk = np.tile(np.arange(n) / n, (n, 1)).T; Xk = Yk.T; col = np.floor(Xk * k); row = np.floor(Yk * k); fx = (Xk * k) % 1; fy = (Yk * k) % 1; arc = np.sqrt(np.clip(1 - ((fx - .5) / .5) ** 2, 0, 1)); h = arc * .9 + fy * .32; r = np.random.default_rng(4).random((k, k))[row.astype(int), col.astype(int)]; f = fn(n, 20, 200, .7); c = mix('#8c3f24', '#d07a4a', r * .75 + .25 * f); c = c * (.35 + .65 * S(0, .45, arc))[..., None] * (.55 + .45 * S(0, .12, fy))[..., None]; c = mix(c, '#8d8a63', S(.62, .85, fn(n, 2, 14, .8)) * .45); save('roof', c, h, .86 + .1 * f, 9)
# bark
f = fn(n, 1, 90, .8, 5, 1); a, b, i = cells(n, 11, 6); pl = S(0, .22, b - a); g = fn(n, 40, 220, .5, 2, 1); h = f * .7 + pl * .8 + g * .2; save('bark', mix('#3a271b', '#9a7253', np.clip(pl * .6 + f * .5 - .1, 0, 1)) * (.8 + .4 * g[..., None]), h, .92 + 0 * f, 5)
# foliage atlas: pine clump, broad leaves, palm frond, grass tuft
Z = 2048; A = Image.new('RGBA', (Z, Z), (70, 84, 38, 0)); d = ImageDraw.Draw(A); pick = lambda C, k: tuple(int(v * k) for v in C[rng.integers(len(C))]) + (255,)
PC = np.array([[74, 98, 44], [94, 116, 52], [58, 80, 38], [120, 132, 62]]); cx, cy = 512, 512
for k in range(46):
    t = k / 46; an = rng.random() * 6.28; R0 = 330 * np.sqrt(rng.random()); px, py = cx + np.cos(an) * R0, cy + np.sin(an) * R0
    for j in range(64): q = rng.random() * 6.28; L = rng.uniform(60, 135); d.line((px, py, px + np.cos(q) * L, py + np.sin(q) * L), pick(PC, .5 + .62 * t), 5)
BC = np.array([[96, 112, 50], [124, 132, 64], [74, 94, 44], [142, 142, 80]])
for k in range(420):
    t = k / 420; an = rng.random() * 6.28; R0 = 420 * np.sqrt(rng.random()); px, py = 1536 + np.cos(an) * R0, 512 + np.sin(an) * R0; q = rng.random() * 6.28; L = rng.uniform(34, 66); w = L * .36; ux, uy = np.cos(q), np.sin(q); d.polygon([(px - ux * L, py - uy * L), (px - uy * w - ux * L * .1, py + ux * w - uy * L * .1), (px + ux * L, py + uy * L), (px + uy * w - ux * L * .1, py - ux * w - uy * L * .1)], pick(BC, .5 + .6 * t)); d.line((px - ux * L, py - uy * L, px + ux * L, py + uy * L), pick(BC, .95 + .3 * t), 3)
fx, top, bot = 256, 1032, 2040                                                                   # frond: tip at the top
for y in np.arange(bot - 60, top + 8, -9.5):
    t = (bot - y) / (bot - top); L = 246 * np.sin(np.pi * min(1, t * .8 + .17)) ** .7
    for s in (-1, 1): ex, ey = fx + s * L, y - 60 - 70 * t + rng.uniform(-8, 8); k = rng.uniform(.75, 1.15); C = np.array([[126, 146, 66], [104, 128, 56], [150, 158, 84]]); mxx, my = fx + s * L * .5, y - 48; d.polygon([(fx, y + 5), (mxx, my - 9), (ex, ey), (mxx, my + 9), (fx, y - 6)], pick(C, k))
d.line((fx, bot, fx, top + 6), (186, 180, 112, 255), 11)
GC = np.array([[126, 130, 62], [168, 156, 90], [98, 112, 50], [196, 178, 112]])
for k in range(150):
    x = rng.uniform(1100, 1970); h = rng.uniform(260, 930); l = rng.uniform(-190, 190); w = rng.uniform(5, 11); P = [(x + l * u * u, 2044 - h * u) for u in np.linspace(0, 1, 9)]; c = pick(GC, .62 + .4 * k / 150)
    d.polygon([(p[0] - w * (1 - u), p[1]) for p, u in zip(P, np.linspace(0, 1, 9))] + [(p[0] + w * (1 - u), p[1]) for p, u in zip(P[::-1], np.linspace(1, 0, 9))], c)
A = A.resize((1024, 1024), 3); r = np.asarray(A).astype(float); al = r[..., 3:] / 255; rgb = r[..., :3]; bl = np.stack([nd.gaussian_filter(rgb[..., i] * al[..., 0], 12) for i in range(3)], -1) / np.maximum(nd.gaussian_filter(al[..., 0], 12), .02)[..., None]; rgb = np.where(al > .5, rgb, np.clip(bl, 0, 255)); Image.fromarray(np.concatenate([rgb, r[..., 3:]], -1).astype('u1')).save(f'{out}/leaf.webp', quality=84, method=6, exact=True)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out)) >> 10, 'KB')
