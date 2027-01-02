"""Paint the clothes and pack the male dancer for the app.
python man_pack.py <folder with the Rocketbox .tga files> <work folder> <public/still-dancing/dancer folder>

man.webp: body on the left half, head on the right. man.json + man.bin: shape, bones, blink and smile.
The clothes are painted by where a point sits on his body, so their edges run straight round him.
"""
import sys, os
import numpy as np, cv2
from PIL import Image
from body_pack import pack
SRC, IN, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); n = 2048
load = lambda k: np.array(Image.open(f'{SRC}/m021_{k}_color.tga').convert('RGB')).astype('f') / 255
blur = lambda m, s: cv2.GaussianBlur(np.asarray(m, 'f'), (0, 0), s)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
d = np.load(f'{IN}/mesh.npz'); HEMZ = float(d['hemz']); HEM = HEMZ + .010                # where the top ends; what hides under it has its colour
head = dict(zip(d['bones'], d['heads'])); names = list(d['names'])
armw = sum(d['w'][:, j] for j, k in enumerate(names) if any(x in k for x in ('UpperArm', 'Forearm', 'Hand', 'Finger')))


def where(mat):
    """For every point of the picture: where it sits on his body, and how much it belongs to an arm."""
    P = np.zeros((n, n, 4), 'f'); hit = np.zeros((n, n), bool); val = np.c_[d['pos'], armw]
    for t, u in zip(d['tri'][d['mat'] == mat], d['uv'][d['mat'] == mat]):
        q = np.c_[u[:, 0], 1 - u[:, 1]] * n - .5; a = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); b = np.minimum(np.ceil(q.max(0)).astype(int) + 2, n)
        if (b <= a).any(): continue
        x, y = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1])); e, f = q[1] - q[0], q[2] - q[0]; D = e[0] * f[1] - e[1] * f[0]
        if abs(D) < 1e-9: continue
        X, Y = x - q[0][0], y - q[0][1]; v = (X * f[1] - Y * f[0]) / D; w = (e[0] * Y - e[1] * X) / D; m = (v > -.02) & (w > -.02) & (v + w < 1.02)
        P[y[m], x[m]] = val[t[0]] + v[m][:, None] * (val[t[1]] - val[t[0]]) + w[m][:, None] * (val[t[2]] - val[t[0]]); hit[y[m], x[m]] = True
    miss = (~hit).astype('u1'); _, lab = cv2.distanceTransformWithLabels(miss, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yx = np.argwhere(hit); look = np.zeros((lab.max() + 1, 2), int); look[lab[hit]] = yx; return P[look[lab][..., 0], look[lab][..., 1]], hit


def dress(C, mat):
    P, hit = where(mat); x, y, z, arm = (P[..., i] for i in range(4)); ax = abs(x); C = C.copy()
    a, b = head['L UpperArm'], head['L Forearm']; along = ((np.stack([ax, y, z], -1) - a) @ (b - a)) / ((b - a) @ (b - a)); onarm = arm > .5
    collar = 1.552 + .42 * (y + .01) + .30 * np.maximum(ax - .05, 0)                            # a round neck, lower in front
    edge = np.minimum(z - HEM, np.where(onarm, (.60 - along) * .28, 9)); edge = np.minimum(edge, np.where(ax < .15, collar - z, 9))
    top = ss(-.0012, .0012, edge)[..., None]; leg = ~onarm & (z < HEM); cuff = .122
    wide = np.sin(x * 31 + z * 9) * np.sin(z * 23 - y * 17)
    cloth = np.array([.172, .176, .205], 'f') * (1 + .05 * wide)[..., None]; cloth = cloth * (1 - .45 * ss(.006, .0035, abs(edge - .004)))[..., None]     # hems
    side = ss(.006, .002, abs(y - .012)) * (z > .16) * (ax > .11) * leg
    gather = np.sin(np.arctan2(ax - .117, -(y - .015)) * 15 + 2 * np.sin(z * 90)) * ss(.24, .135, z) * ss(.118, .13, z)
    tro = np.array([.445, .44, .50], 'f') * (1 - .10 * ss(.94, .70, z) * ss(.055, .0, ax) + .055 * gather - .16 * side - .38 * ss(HEMZ - .05, HEMZ + .01, z) - .32 * ss(.004, .002, abs(z - cuff - .006)))[..., None]
    shoe = np.array([.70, .685, .74], 'f') * (1 - .42 * ss(.007, .003, z) - .25 * ss(.0035, .0015, abs(z - .100) ))[..., None]
    low = np.where((z > cuff)[..., None], tro, shoe); C = np.where(leg[..., None], low, C); return C * (1 - top) + cloth * top, P, hit


body, _, _ = dress(load('body'), 0)
u, v, a, b = d['hem'] * n; u0, u1, v0, v1 = (int(round(k)) for k in (u - 6, u + a + 6, n - v - b - 6, n - v + 6))           # the hanging hem has the colour of the top, with a seam near its edge
body[v0:v1, u0:u1] = np.array([.172, .176, .205], 'f'); k = np.linspace(0, 1, v1 - v0)[::-1]; body[v0:v1, u0:u1] *= (1 - .4 * ss(.035, .015, abs(k - .27)))[:, None, None]

# ---- head: no goatee, darker hair
H = load('head'); poly = lambda *p: cv2.fillPoly(np.zeros((n, n), 'u1'), [np.array(p, 'i4')], 1)
beard = poly((812, 820), (880, 765), (950, 741), (1022, 747), (1095, 741), (1160, 772), (1215, 830), (1235, 880), (1360, 900), (1375, 1010), (1290, 1110), (1180, 1185), (1020, 1195), (880, 1190), (740, 1110), (655, 1010), (690, 920), (800, 890))
lips = poly((896, 824), (940, 800), (985, 790), (1022, 796), (1060, 790), (1105, 801), (1150, 826), (1100, 852), (1022, 864), (950, 855))
m = beard & ~lips; wide = cv2.dilate(m, np.ones((17, 17))); s = 8; small = cv2.resize(H, (n // s, n // s), interpolation=cv2.INTER_AREA); nose = poly((955, 700), (1095, 700), (1105, 760), (945, 760)); hole = (cv2.resize((wide | nose | cv2.dilate(lips, np.ones((25, 25)))).astype('f'), (n // s, n // s), interpolation=cv2.INTER_AREA) > .02).astype('u1')
fill = cv2.inpaint((small * 255).astype('u1'), hole, 12, cv2.INPAINT_NS).astype('f') / 255; fill = cv2.resize(blur(fill, 2.5), (n, n), interpolation=cv2.INTER_CUBIC)
pores = H[330:450, 860:1180]; pores = pores - blur(pores, 7); grain = np.hstack([pores, pores[:, ::-1]]); grain = np.tile(np.vstack([grain, grain[::-1]]), (n // 240 + 1, n // 640 + 1, 1))[:n, :n]
k = blur(m, 5)[..., None] * (1 - blur(lips, 2.2)[..., None]); was = H - blur(H, 14)
H = H * (1 - k) + k * (fill * np.array([.985, .965, .955], 'f') + grain * .8 + was * .10)
H, P, hit = dress(H, 1); x, y, z = P[..., 0], P[..., 1], P[..., 2]; l = H @ np.array([.3, .6, .1], 'f'); inside = poly((0, 1250), (160, 1250), (560, 1500), (760, 1760), (760, 2047), (0, 2047)) > 0
hair = ss(.50, .40, blur(l, 7)) * (z > 1.60) * ~inside * (1 - blur(poly((770, 470), (1290, 470), (1290, 1100), (770, 1100)), 12)) * (1 - blur(poly((430, 600), (560, 600), (560, 870), (430, 870)) | poly((1490, 600), (1630, 600), (1630, 870), (1490, 870)), 6)); hair = blur(hair, 3)[..., None]
L = (H @ np.array([.3, .6, .1], 'f'))[..., None]; H = H * (1 - hair) + hair * np.clip(L * .62 - .03, .02, 1) * np.array([1.05, .92, .86], 'f')
half = lambda x: cv2.resize(x, (1024, 1024), interpolation=cv2.INTER_AREA)
img = np.hstack([half(body), half(H)]); Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('u1')).save(f'{OUT}/man.webp', quality=86, method=6)
pack(d, OUT, 'man', man=1)
