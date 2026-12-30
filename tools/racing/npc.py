from kit import *; import props; from props import tint, limb, card, leaves, rq, PINE
MATS.update({'body': ('#ffffff', .28, .25, 'body'), 'shirt': ('#ffffff', .85, 0, 'body'), 'npane': ('#10181d', .08, .3, 'trim'), 'ntyre': ('#131315', .9, 0, 'trim'), 'nrim': ('#a4a6a8', .35, .8, 'trim'), 'nblack': ('#17181a', .6, 0, 'trim'), 'npanel': ('#c9c6bd', .5, .1, 'trim'),
 'nhead': ('#fff2d2', .3, 0, 'glow'), 'ntail': ('#ff1c0c', .3, 0, 'glow'), 'skin': ('#a86f4c', .7, 0, 'trim'), 'jeans': ('#2a3446', .9, 0, 'trim'), 'hair': ('#21160f', .9, 0, 'trim'), 'shoe': ('#d9d4c8', .8, 0, 'trim'), 'green': ('#4f7347', .8, 0, 'trim')})
def loft(S, mat, sub=1, crease=0):                                                               # S: list of (z, [(x, y), ...]) closed rings
    n = len(S[0][1]); V = [(x, y, z) for z, r in S for x, y in r]; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(S) - 1) for j in range(n)] + [tuple(range(n)), tuple(range((len(S) - 1) * n, len(S) * n))]
    o = fixn(new('lo', V, F, mat)); return shade(subsurf(o, sub) if sub else o, 50)
def ring(w, y0, y1, y2, t=.9): return [(-w * .9, y0), (w * .9, y0), (w, y0 + .12), (w, y1), (w * t, y2), (-w * t, y2), (-w, y1), (-w, y0 + .12)]
def wheels(zs, x, r, w=.21):
    A = []
    for z in zs:
        for s in (-1, 1): A.append(lathe([(-w / 2, 0.004), (-w / 2, r * .93), (-w * .3, r), (w * .3, r), (w / 2, r * .93), (w / 2, 0.004)], 16, 'ntyre', loc=(s * x, r, z))); A.append(lathe([(0, 0.004), (0, r * .62), (w * .14, r * .60), (w * .05, r * .5), (w * .12, r * .2), (w * .13, 0.004)] if s > 0 else [(0, 0.004), (0, r * .62), (-w * .14, r * .60), (-w * .05, r * .5), (-w * .12, r * .2), (-w * .13, 0.004)], 12, 'nrim', loc=(s * (x + w * .46), r, z)))
    return A
def arches(zs, x, r): return [tube([(s * x, r + cos(a) * r * 1.13, z + sin(a) * r * 1.13) for a in [(-1.7 + 3.4 * i / 8) for i in range(9)]], .05, 'nblack', 4) for z in zs for s in (-1, 1)]
def cabin(z0, z1, z2, z3, y0, y1, w0, w1, roof=.05):                                             # glass house with a painted roof and pillars
    V = [(-w0, y0, z0), (w0, y0, z0), (w0, y0, z3), (-w0, y0, z3), (-w1, y1, z1), (w1, y1, z1), (w1, y1, z2), (-w1, y1, z2)]; F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (0, 3, 2, 1)]
    A = [fixn(new('gl', V, F, 'npane', smooth=False)), rbox(w1 * 2 + .06, roof, z2 - z1 + .1, 'body', .02, 1, loc=(0, y1 + roof * .3, (z1 + z2) / 2))]
    for a, b in ((0, 4), (1, 5), (2, 6), (3, 7)): A.append(tube([V[a], V[b]], .04, 'body', 4))
    zm = (z1 + z2) / 2 + .05
    for s in (-1, 1): A.append(tube([(s * w0 * 1.0, y0, zm), (s * w1, y1, zm - .05)], .035, 'body', 4))
    return A
def lamps(w, yh, zh, yt, zt, wl=.34, hl=.13):
    A = []
    for s in (-1, 1): A += [rbox(wl, hl, .1, 'nhead', .02, 1, loc=(s * (w - wl * .62), yh, zh), rot=(0, s * .25, 0)), rbox(wl * .8, hl * 1.3, .08, 'ntail', .02, 1, loc=(s * (w - wl * .5), yt, zt), rot=(0, -s * .2, 0))]
    return A
def sedan():
    S = [(-2.12, ring(.74, .32, .62, .80)), (-2.02, ring(.84, .24, .70, .92)), (-1.2, ring(.9, .2, .74, .97)), (.6, ring(.9, .2, .70, .93)), (1.5, ring(.88, .2, .64, .82)), (2.0, ring(.80, .24, .54, .68)), (2.12, ring(.68, .32, .48, .58))]
    return [loft(S, 'body')] + cabin(-1.72, -1.25, .1, .95, .88, 1.40, .76, .60) + wheels((-1.28, 1.32), .82, .33) + arches((-1.28, 1.32), .885, .33) + lamps(.80, .60, 1.99, .78, -2.06) + [rbox(1.3, .16, .06, 'nblack', .02, 1, loc=(0, .40, 2.09)), rbox(1.5, .2, .06, 'nblack', .02, 1, loc=(0, .36, -2.08)), rbox(.5, .11, .02, 'npanel', 0, loc=(0, .62, -2.13))] + [rbox(.2, .13, .1, 'body', .03, 1, loc=(s * .96, .98, .72)) for s in (-1, 1)]
def van():
    S = [(-2.5, ring(.92, .34, 1.5, 2.0, .92)), (-2.42, ring(.97, .26, 1.6, 2.12, .9)), (.7, ring(.97, .24, 1.6, 2.14, .9)), (1.25, ring(.96, .24, 1.3, 2.02, .86)), (1.95, ring(.95, .24, .92, 1.16, .9)), (2.42, ring(.9, .28, .74, .92, .9)), (2.52, ring(.8, .36, .62, .74, .9))]
    A = [loft(S, 'body')] + wheels((-1.55, 1.6), .87, .36, .24) + arches((-1.55, 1.6), .955, .36) + lamps(.86, .74, 2.42, 1.0, -2.47, .26, .22)
    A.append(new('ws', [(-.8, 1.22, 1.98), (.8, 1.22, 1.98), (.72, 1.94, 1.38), (-.72, 1.94, 1.38)], [(0, 1, 2, 3)], 'npane', smooth=False)); A += [new('sw', [(s * .985, 1.12, 1.5), (s * .985, 1.12, .45), (s * .955, 1.72, .45), (s * .95, 1.72, 1.12)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'npane', smooth=False) for s in (-1, 1)]
    return A + [rbox(1.5, .5, .03, 'npane', .02, 1, loc=(0, 1.62, -2.49)), rbox(1.6, .2, .08, 'nblack', .02, 1, loc=(0, .42, 2.47)), rbox(1.7, .2, .1, 'nblack', .02, 1, loc=(0, .4, -2.5))] + [rbox(.14, .3, .12, 'nblack', .03, 1, loc=(s * 1.1, 1.3, 1.5)) for s in (-1, 1)]
def truck():
    S = [(1.55, ring(1.08, .5, 1.9, 2.55, .94)), (1.65, ring(1.12, .42, 2.0, 2.64, .92)), (2.9, ring(1.12, .42, 1.8, 2.6, .9)), (3.45, ring(1.1, .42, 1.3, 1.6, .94)), (3.6, ring(1.02, .5, 1.1, 1.32, .94))]
    A = [loft(S, 'body'), rbox(2.3, 2.5, 5.2, 'npanel', .05, 1, loc=(0, 2.1, -1.35)), rbox(1.0, .2, 7, 'nblack', 0, loc=(0, .68, -.2))] + wheels((-3.0, -2.0, 2.55), .98, .47, .3) + lamps(1.02, .95, 3.55, .95, -3.96, .3, .18)
    A.append(new('ws', [(-.95, 1.64, 3.44), (.95, 1.64, 3.44), (.86, 2.46, 2.98), (-.86, 2.46, 2.98)], [(0, 1, 2, 3)], 'npane', smooth=False)); A += [new('sw', [(s * 1.14, 1.5, 3.1), (s * 1.14, 1.5, 2.0), (s * 1.08, 2.3, 2.0), (s * 1.07, 2.3, 2.75)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'npane', smooth=False) for s in (-1, 1)]
    return A + [rbox(2.1, .3, .12, 'nblack', .02, 1, loc=(0, .6, 3.58)), rbox(2.2, .22, .1, 'nblack', 0, loc=(0, .62, -3.98)), rbox(2.34, .24, 5.24, 'body', 0, loc=(0, 1.3, -1.35))]
def person():
    A = [rbox(.36, .50, .23, 'shirt', .07, 2, loc=(0, 1.17, 0), taper=lambda x, y, z: (x * (1.12 if y > 0 else .84), y, z * (.95 if y > 0 else .85))), rbox(.30, .14, .21, 'jeans', .05, 1, loc=(0, .93, 0)), tube([(0, 1.36, 0), (0, 1.5, .01)], .055, 'skin', 6), ball(.115, 'skin', (0, 1.62, .015), (.88, 1.12, 1), seg=10, rings=7), ball(.122, 'hair', (0, 1.655, -.018), (.9, 1.02, 1), seg=10, rings=6)]
    for s in (-1, 1): A += [tube([(s * .09, .94, 0), (s * .095, .5, .01), (s * .095, .08, 0)], [.095, .075, .055], 'jeans', 6), rbox(.10, .08, .26, 'shoe', .03, 1, loc=(s * .095, .045, .05)), ball(.075, 'shirt', (s * .205, 1.355, 0), seg=8, rings=5), tube([(s * .205, 1.36, 0), (s * .25, 1.17, -.01)], [.068, .058], 'shirt', 7), tube([(s * .26, 1.18, -.01), (s * .275, 1.06, .0), (s * .27, .84, .05)], [.05, .045, .04], 'skin', 5)]
    return A
def fir(low=False):
    C, A = [], [limb([(0, 0, 0), (0, 3, 0), (0, 8, 0)], [.24, .16, .04], 5 if low else 7)]; L = 5 if low else 11
    for i in range(L):
        t = i / (L - 1); y = 1.5 + t * 7.0; r = 2.35 * (1 - t) ** .85 + .25; m = 3 if low else max(4, int(9 * (1 - t) + 3))
        for j in range(m):
            a = j * 2 * pi / m + i * 1.1; q = Euler((0, -a, 0)).to_quaternion() @ Euler((0, 0, -.38 - .1 * (1 - t))).to_quaternion() @ Euler((-pi / 2 + .25 * (1 if j % 2 else -1), 0, 0)).to_quaternion(); sz = (2.9 if low else 1.7) * (1 - t * .55) * (1.0 if not low else 1 - t * .2); p = Vector((cos(a) * r * .6, y - .12 * r, sin(a) * r * .6)); C.append(card(p, sz, q, PINE, Vector((0, y - 1.6, 0)), 1, .38 + .5 * t))
    return A + [leaves(C)]
def cactus():
    def arm(P, r): o = tube(P, r, 'green', 9); return o
    return [arm([(0, 0, 0), (0, 1.6, 0), (.02, 3.4, 0), (0, 4.2, 0), (0, 4.42, 0)], [.24, .28, .26, .2, .06]), arm([(.1, 1.7, 0), (.7, 1.75, .05), (.92, 2.1, .06), (.95, 3.1, .06), (.95, 3.3, .06)], [.13, .16, .17, .14, .04]), arm([(-.1, 2.2, 0), (-.6, 2.2, -.05), (-.8, 2.5, -.06), (-.82, 3.2, -.06), (-.82, 3.38, -.06)], [.12, .14, .15, .12, .04])]
ALL = {'sedan': (sedan, .3), 'van': (van, .3), 'truck': (truck, .35), 'person': (person, .4), 'fir': (fir, 3), 'firL': (lambda: fir(True), 3), 'cactus': (cactus, 1.5)}
if __name__ == '__main__':
    import sys, json
    if sys.argv[1] == 'view':
        for k, p in {'sedan': (-4, 0, 0), 'van': (-1, 0, 0), 'truck': (3, 0, -1), 'person': (-6, 0, 2), 'fir': (8.5, 0, -3), 'cactus': (6.4, 0, 1)}.items():
            for o in ALL[k][0](): move(o, p, rot=(0, .5 if k in ('sedan', 'van', 'truck') else 0, 0)) if 0 else o.data.transform(Matrix.Translation(Vector(p)) @ Euler((0, .6, 0)).to_matrix().to_4x4())
        shot('r-npc.png', (0, 3.2, 15), (0.8, 1.7, 0), lens=36, res=(1400, 640))
    else:
        idx, blob = {}, bytearray()
        for n, (f, d) in ALL.items():
            G = arrays(f()); occlusion(G, rays=28, dist=d, ground=0.0, skip=('head',)); print(n, {g: pack(n, g, v, idx, blob, 8) for g, v in G.items()}); clear()
        json.dump(idx, open('out/npc.json', 'w')); open('out/npc.bin', 'wb').write(blob); print(len(blob) >> 10, 'KB')
