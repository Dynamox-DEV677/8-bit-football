"""Paint the cracked wet stone for the stage and the square (no photos, all numbers).
python ground.py <work folder>  ->  stage_albedo.png, plaza_albedo.png, *_wet.png (white = puddle)"""
import sys, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, zoom
OUT = sys.argv[1]; rng = np.random.default_rng(5); N = 2048


def fbm(n, cells, octaves=5, gain=.5):
    a = np.zeros((n, n), 'f'); w = 1.; t = 0
    for o in range(octaves):
        c = min(cells * 2 ** o, n // 2); g = rng.random((c + 3, c + 3)).astype('f'); z = zoom(g, n / c, order=3)[:n, :n] if c < 300 else np.asarray(Image.fromarray(g).resize((n, n), Image.BICUBIC))
        a += z * w; t += w; w *= gain
    a /= t; lo, hi = np.percentile(a, [1, 99]); return np.clip((a - lo) / (hi - lo), 0, 1)


def paint(name, radius, slab, wetness):
    """Irregular slabs: every pixel finds its two nearest seeds; the edge between them is the joint."""
    px = 2 * radius / N; y, x = np.mgrid[0:N, 0:N].astype('f'); x = (x - N / 2) * px; y = (N / 2 - y) * px
    bend = (fbm(N, 26, 4) - .5) * slab * .28; r, a = np.hypot(x, y), np.arctan2(x, y); seeds = []
    k = 0; q = slab * .5                         # rings of slabs round the centre, all a little crooked
    while q < radius * 1.5:
        n = max(3, int(2 * np.pi * q / (slab * 1.5))); o = rng.random() * 6.28
        for i in range(n): t = o + (i + rng.uniform(-.2, .2)) / n * 2 * np.pi; z = q + rng.uniform(-.13, .13) * slab; seeds.append((np.sin(t) * z, np.cos(t) * z))
        q += slab * rng.uniform(.85, 1.15)
    S = np.array(seeds); d, i = cKDTree(S).query(np.stack([(x + bend).ravel(), (y - bend).ravel()], 1), k=2, workers=-1)
    d, i = d.reshape(N, N, 2), i.reshape(N, N, 2)[..., 0]; gap = (d[..., 1] - d[..., 0]) / 2; joint = np.clip(gap / (.014 * slab + px), 0, 1); rim = np.clip(gap / (.09 * slab), 0, 1)
    tone = rng.uniform(.72, 1.18, len(S))[i]; c = np.stack([rng.uniform(.96, 1.03, len(S))[i], np.ones((N, N)), rng.uniform(.98, 1.07, len(S))[i]], -1)
    C = rng.uniform(-radius, radius, (int(len(S) * 1.1) + 40, 2)); w2 = (fbm(N, 60, 4) - .5) * slab * .5
    e = cKDTree(C).query(np.stack([(x + w2).ravel(), (y + w2).ravel()], 1), k=2, workers=-1)[0]; crack = (e[:, 1] - e[:, 0]).reshape(N, N)
    crack = np.where(fbm(N, 7, 3) > .6, np.clip(crack / (px * 2.6), 0, 1), 1)
    stain, grain, patch = fbm(N, 9, 6), fbm(N, 300, 3, .7), fbm(N, 5, 4)
    L = .15 * tone * (.62 + .5 * stain) * (.72 + .5 * grain) * (.3 + .7 * joint) * (.82 + .18 * rim) * (.45 + .55 * crack)
    wet = np.clip((patch * .8 + .2 * stain - wetness) * 9, 0, 1) * np.clip(.35 + .65 * joint, 0, 1); damp = np.clip((patch - wetness + .2) * 4, 0, 1)
    moss = (1 - joint * np.clip(rim * 1.5, 0, 1)) * (fbm(N, 12, 4) > .58); L = L * (1 - .45 * damp)
    rgb = L[..., None] * c; rgb = rgb * (1 - moss[..., None] * .7) + np.array([.03, .062, .034]) * moss[..., None] * .7
    srgb = lambda v: np.where(v < .0031308, v * 12.92, 1.055 * np.clip(v, 1e-6, 1) ** (1 / 2.4) - .055)
    Image.fromarray((srgb(np.clip(rgb, 0, 1)) * 255).astype('u1')).save(f'{OUT}/{name}_albedo.png'); Image.fromarray((gaussian_filter(wet, 1) * 255).astype('u1')).save(f'{OUT}/{name}_wet.png')


paint('stage', 7.1, .82, .56); paint('plaza', 40., 1.5, .5); print('ok')
