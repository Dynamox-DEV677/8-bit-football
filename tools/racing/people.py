# People made of smooth stacked rings. Each part is its own group, so the game can give everyone different clothes, skin and hair.
from kit import *
MATS.update({'shirt': ('#ffffff', .85, 0, 'shirt'), 'pants': ('#ffffff', .9, 0, 'pants'), 'skin': ('#ffffff', .6, 0, 'skin'), 'hair': ('#ffffff', .75, 0, 'hair'), 'shoe': ('#e8e4da', .7, 0, 'fix'), 'sole': ('#26262a', .8, 0, 'fix'), 'eye': ('#f2efe8', .3, 0, 'fix'), 'iris': ('#20140e', .2, 0, 'fix'), 'lip': ('#9a4a3c', .6, 0, 'fix'), 'belt': ('#2a1c14', .6, 0, 'fix'), 'bag': ('#2f3f4a', .8, 0, 'fix'), 'gold': ('#d8b25a', .3, .9, 'fix')})
def stack(R, mat, n=12, sub=0, caps=True):                                                            # R: (y, cx, cz, rx, rz)
    V, F = [], []
    for y, cx, cz, rx, rz in R: V += [(cx + sin(2 * pi * i / n) * rx, y, cz + cos(2 * pi * i / n) * rz) for i in range(n)]
    for i in range(len(R) - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    if caps: F += [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))]
    o = fixn(new('s', V, F, mat)); return shade(subsurf(o, sub) if sub else o, 70)
def limb(A, i, uv):                                                                                 # tells the game which vertices are arms and legs
    for o in A[i:]:
        u = o.data.uv_layers.active or o.data.uv_layers.new()
        for d in u.data: d.uv = uv
def head(A, y, woman, n=14):
    A.append(stack([(y - .055, 0, .030, .030, .034), (y - .035, 0, .022, .050, .062), (y, 0, .010, .064, .082), (y + .04, 0, .004, .071, .092), (y + .085, 0, .0, .0745, .096), (y + .125, 0, -.003, .071, .091), (y + .158, 0, -.008, .056, .072), (y + .178, 0, -.012, .030, .040)], 'skin', n))
    A.append(rbox(.026, .052, .034, 'skin', .010, 2, loc=(0, y + .045, .098), taper=lambda a, b, d: (a * (.5 if b > 0 else 1), b, d * (.35 if b > 0 else 1)))); A.append(rbox(.044, .010, .012, 'lip', .004, 1, loc=(0, y - .002, .084)))
    for s in (-1, 1):
        A.append(ball(.0125, 'eye', (s * .031, y + .068, .0835), (1.25, .8, .5), seg=8, rings=6)); A.append(ball(.0066, 'iris', (s * .031, y + .068, .0885), (1, 1, .5), seg=6, rings=4)); A.append(rbox(.034, .007, .010, 'hair', 0, loc=(s * .031, y + .088, .090), rot=(0, 0, s * -.05))); A.append(ball(.02, 'skin', (s * .073, y + .05, -.004), (.45, 1.25, .8), seg=8, rings=6))
def cap_hair(A, y, k):
    o = ball(1, 'hair', seg=18, rings=14); b = bmesh.new(); b.from_mesh(o.data)
    def out(c): x, yy, z = c; line = .25 if z > .25 else (-.35 if k == 0 else -.6) if z < -.1 else .05; return yy < line
    bmesh.ops.delete(b, geom=[f for f in b.faces if out(f.calc_center_median())], context='FACES'); b.to_mesh(o.data); b.free(); A.append(move(o, (0, y + .078, -.006), (0, 0, 0), (.083, .112, .107)))
def legs(A, mat, short=False, woman=False):
    n0 = len(A)
    for s in (-1, 1):
        x = s * .088; w = .92 if woman else 1; R = [(.95, x * .95, 0, .088 * w, .105), (.80, x, .004, .084 * w, .096), (.62, x, .006, .068 * w, .078), (.50, x, .008, .060 * w, .066), (.42, x, -.004, .058 * w, .066), (.30, x, -.010, .056 * w, .063), (.12, x, -.004, .046 * w, .052), (.075, x, 0, .046 * w, .054)]
        if short: A.append(stack(R[:4] + [(.47, x, .008, .072, .078)], mat, 10)); A.append(stack([(.52, x, .008, .050, .056), (.42, x, -.002, .050, .056), (.31, x, -.012, .048, .056), (.14, x, -.004, .034, .040), (.08, x, 0, .034, .04)], 'skin', 10))
        else: A.append(stack(R, mat, 10))
        A.append(rbox(.092, .085, .25, 'shoe', .034, 2, loc=(x, .052, .045), taper=lambda a, b, d: (a * (1 if d > 0 else .85), b * (1 if (b < 0 or d < 0) else .35), d))); A.append(rbox(.098, .024, .265, 'sole', .010, 1, loc=(x, .012, .045)))
    limb(A, n0, (0, 1))
def arms(A, long=True, w=1, y=1.385, x0=.172):
    n0 = len(A)
    for s in (-1, 1):
        A.append(ball(.064 * w, 'shirt', (s * (x0 + .008), y - .035, -.005), (1, 1, 1), seg=10, rings=8)); P = [(s * (x0 + .008), y - .035, -.005), (s * (x0 + .034), y - .09, -.008), (s * (x0 + .058), y - .16, -.012), (s * (x0 + .07), y - .27, -.010), (s * (x0 + .078), y - .40, .018), (s * (x0 + .080), y - .52, .045)]; r = [.060 * w, .062 * w, .050 * w, .045 * w, .040 * w, .034 * w]
        A.append(tube(P[:3] if not long else P, r[:3] if not long else r, 'shirt', 9))
        if not long: A.append(tube([P[2], P[3], P[4], P[5]], [.040 * w, .038 * w, .034 * w, .027 * w], 'skin', 8)); 
        A.append(rbox(.032, .10, .072, 'skin', .015, 2, loc=(s * (x0 + .080), y - .575, .058), rot=(-.2, 0, 0))); A.append(tube([(s * (x0 + .068), y - .545, .078), (s * (x0 + .058), y - .59, .098)], [.012, .010], 'skin', 6))
    limb(A, n0, (1, 0))
def man():
    A = []; legs(A, 'pants'); A.append(stack([(.86, 0, 0, .150, .112), (.93, 0, 0, .163, .114), (.985, 0, 0, .160, .110)], 'pants', 14)); A.append(stack([(.975, 0, 0, .163, .113), (1.0, 0, 0, .162, .112)], 'belt', 14)); A.append(rbox(.04, .028, .012, 'gold', 0, loc=(0, .988, .113)))
    A.append(stack([(.955, 0, 0, .172, .122), (1.03, 0, 0, .166, .120), (1.13, 0, .002, .170, .122), (1.24, 0, .006, .188, .130), (1.33, 0, .004, .196, .124), (1.395, 0, -.002, .182, .104), (1.435, 0, -.006, .124, .080), (1.462, 0, -.004, .070, .066)], 'shirt', 16)); A.append(stack([(1.445, 0, -.004, .066, .066), (1.472, 0, 0, .064, .068)], 'shirt', 12)); A.append(stack([(1.43, 0, -.002, .054, .056), (1.50, 0, .004, .050, .054), (1.56, 0, .008, .050, .058)], 'skin', 10)); arms(A, True)
    head(A, 1.575, False); cap_hair(A, 1.575, 0); return A
def woman():
    A = []; legs(A, 'pants', woman=True); A.append(stack([(.86, 0, -.004, .150, .118), (.93, 0, -.006, .165, .122), (.99, 0, -.002, .146, .108), (1.03, 0, 0, .132, .098)], 'pants', 14))
    A.append(stack([(1.0, 0, 0, .146, .106), (1.07, 0, 0, .128, .096), (1.16, 0, .006, .140, .108), (1.235, 0, .018, .156, .128), (1.31, 0, .010, .160, .112), (1.365, 0, 0, .148, .092), (1.40, 0, -.004, .098, .072), (1.42, 0, -.002, .058, .058)], 'shirt', 16)); A.append(stack([(1.39, 0, -.002, .046, .048), (1.46, 0, .004, .042, .046), (1.52, 0, .008, .043, .05)], 'skin', 10)); arms(A, False, .82, 1.35, .142)
    head(A, 1.53, True); cap_hair(A, 1.53, 1); A.append(stack([(1.66, 0, -.045, .080, .072), (1.60, 0, -.052, .086, .070), (1.52, 0, -.066, .088, .056), (1.43, 0, -.082, .092, .046), (1.34, 0, -.098, .082, .036), (1.29, 0, -.104, .050, .022)], 'hair', 14)); 
    for s in (-1, 1): A.append(ball(.007, 'gold', (s * .078, 1.555, .004), seg=6, rings=4))
    return A
def youth():
    A = []; legs(A, 'pants', short=True); A.append(stack([(.84, 0, 0, .160, .118), (.92, 0, 0, .166, .118), (.99, 0, 0, .158, .110)], 'pants', 14))
    A.append(stack([(.93, 0, 0, .184, .134), (1.02, 0, 0, .180, .132), (1.14, 0, .002, .180, .132), (1.24, 0, .004, .190, .134), (1.32, 0, .002, .192, .126), (1.385, 0, -.004, .176, .108), (1.425, 0, -.01, .124, .088), (1.45, 0, -.012, .082, .078)], 'shirt', 16)); A.append(tube([(cos(a) * .078, 1.445 - .014 * sin(a), -.018 + sin(a) * .078) for a in [2 * pi * i / 14 for i in range(14)]], .024, 'shirt', 7, True)); A.append(stack([(1.42, 0, -.002, .052, .054), (1.55, 0, .008, .048, .056)], 'skin', 10)); arms(A, True, 1.12, 1.375, .168); A.append(rbox(.22, .12, .04, 'shirt', .02, 2, loc=(0, 1.05, .128)))
    head(A, 1.565, False); cap_hair(A, 1.565, 0); o = ball(1, 'bag', seg=16, rings=10); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().y < .1], context='FACES'); b.to_mesh(o.data); b.free(); A.append(move(o, (0, 1.65, -.004), (0, 0, 0), (.088, .110, .112))); A.append(rbox(.13, .012, .10, 'bag', .005, 2, loc=(0, 1.668, .14), rot=(.14, 0, 0), taper=lambda x, y, z: (x * (1 if z < 0 else .72), y, z)))
    A.append(rbox(.27, .36, .14, 'bag', .05, 3, loc=(0, 1.22, -.19))); A.append(rbox(.2, .14, .05, 'bag', .02, 2, loc=(0, 1.13, -.28))); A += [tube([(s * .10, 1.40, -.12), (s * .115, 1.43, -.02), (s * .12, 1.36, .10), (s * .125, 1.2, .135), (s * .13, 1.08, .08), (s * .12, 1.06, -.12)], .013, 'bag', 5) for s in (-1, 1)]; return A
ALL = {'man': man, 'woman': woman, 'youth': youth}
if __name__ == '__main__':
    for m, c in (('shirt', '#3f6c8f'), ('pants', '#2a3446'), ('skin', '#a86f4c'), ('hair', '#21160f')): MATS[m] = (c, *MATS[m][1:])
    for i, k in enumerate(ALL):
        A = ALL[k](); print(k, sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in A)); [move(o, ((i - 1) * .95, 0, 0), (0, 0, 0)) for o in A]
        for o in ALL[k](): move(o, rot=(0, 2.6, 0)); move(o, ((i - 1) * .95 + .45, 0, -.9))
    shot('v-people.png', (.5, 1.45, 3.7), (.12, .92, 0), res=(1000, 700), lens=50, spp=16)
