# Buildings you can drive to: a garage you can drive into, a mountain hut, and houses, shops and a fuel station that belong to each map.
from kit import *; import props; from props import boxuv, house
R = random.Random(9)
MATS.update({'log': ('#ffffff', .85, 0, 'bark'), 'snow': ('#eef3f8', .8, 0, 'trim'), 'glow2': ('#ffc070', .5, 0, 'glow'), 'tube2': ('#f4f8ff', .4, 0, 'glow'), 'plank': ('#7a5333', .8, 0, 'trim'), 'plank2': ('#5d3d26', .8, 0, 'trim'), 'tin': ('#8d9698', .45, .7, 'trim'), 'tinr': ('#a5452f', .55, .35, 'trim'), 'yellow': ('#e0a11c', .45, .2, 'trim'), 'rubb': ('#141416', .9, 0, 'trim'), 'toolr': ('#b32a1c', .3, .3, 'trim'), 'bluep': ('#1f5f86', .4, .2, 'trim'), 'flr1': ('#b9b4a8', .35, 0, 'trim'), 'flr2': ('#4a4b4d', .35, 0, 'trim'), 'board': ('#8a6a48', .85, 0, 'trim'), 'canvas': ('#d8cbb0', .9, 0, 'trim'), 'teal': ('#2c7f86', .6, 0, 'trim'), 'awn': ('#c4402c', .8, 0, 'trim'), 'glassd': ('#1a2830', .06, .5, 'trim'), 'shopl': ('#ffd9a0', .5, 0, 'glow')})
B = lambda *a, **k: rbox(*a, **k)
def tyre(x, y, z, rot=(0, 0, 0), r=.34): return lathe([(-.10, r * .6), (-.11, r * .92), (-.07, r), (.07, r), (.11, r * .92), (.10, r * .6)], 14, 'rubb', 'y', loc=(x, y, z), rot=rot)
def drum(x, z, m='bluep', y=0): return lathe([(0, .001), (0, .29), (.02, .30), (.28, .29), (.30, .31), (.32, .29), (.58, .29), (.60, .31), (.62, .29), (.86, .30), (.88, .29), (.86, .27), (.86, .001)], 14, m, 'y', loc=(x, y, z))
def garage():                                                                                        # opening faces +z, floor at y = 0, 15 wide and 12 deep
    A = []; W, D, H = 7.5, 6, 4.6; t = .3; ad = A.append
    ad(B(W * 2 + 1, .5, D * 2 + 5, 'concrete', 0, loc=(0, -.29, 1.6)))
    for i in range(10):
        for j in range(8): ad(new('f', [(x, .005, z) for x, z in ((-W + i * 1.5, -D + j * 1.5), (-W + i * 1.5 + 1.5, -D + j * 1.5), (-W + i * 1.5 + 1.5, -D + j * 1.5 + 1.5), (-W + i * 1.5, -D + j * 1.5 + 1.5))], [(3, 2, 1, 0)], 'flr1' if (i + j) % 2 else 'flr2', smooth=False))
    ad(B(W * 2, H, t, 'wall', .03, 1, loc=(0, H / 2, -D))); 
    for s in (-1, 1): ad(B(t, H, D * 2, 'wall', .03, 1, loc=(s * W, H / 2, 0)))
    for x0, x1 in ((-W, -6.6), (-1.0, 1.0), (6.6, W)): ad(B(x1 - x0, 3.7, t, 'wall', 0, loc=((x0 + x1) / 2, 1.85, D)))
    ad(B(W * 2 - .02, H - 3.7, t, 'wall', 0, loc=(0, (H + 3.7) / 2, D)))
    # one door rolled up, one half open; brick-red frames
    for cx, op in ((-3.8, 1), (3.8, .82)):
        n = int((1 - op) * 3.7 / .28)
        for i in range(n): ad(B(5.5, .26, .06, 'tin', .02, 1, loc=(cx, 3.6 - i * .28, D - .1)))
        ad(lathe([(-2.8, .001), (-2.8, .3), (2.8, .3), (2.8, .001)], 14, 'tin', 'x', loc=(cx, 3.98, D - .5))); [ad(B(.14, 3.7, .16, 'yellow', .02, 1, loc=(cx + s * 2.78, 1.85, D + .12))) for s in (-1, 1)]; ad(B(5.7, .16, .16, 'yellow', .02, 1, loc=(cx, 3.72, D + .12)))
    # curved tin roof on trusses
    n = 16; prof = [(-W - .5 + i * (2 * W + 1) / n, H + .1 + 1.9 * (1 - ((i / n) * 2 - 1) ** 2)) for i in range(n + 1)]; m = 30; V = [(x, y + (.05 if k % 2 else 0), -D - .6 + k * (2 * D + 1.8) / m) for k in range(m + 1) for x, y in prof]; F = [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for k in range(m) for i in range(n)]; r = new('roof', V, F, 'tinr'); 
    if sum(p.normal.y for p in r.data.polygons) < 0: r.data.flip_normals()
    mod(r, 'SOLIDIFY', thickness=.06, offset=-1); apply(r); ad(shade(r, 30))
    for z in (-D + .02, D - .02): ad(fixn(new('gab', [(x, y - .1, z) for x, y in prof] + [(W + .3, H, z), (-W - .3, H, z)], [tuple(range(n + 3))], 'wall', smooth=False)))
    for z in (-3.5, 0, 3.5):
        ad(B(W * 2, .14, .14, 'iron', 0, loc=(0, H - .05, z))); ad(tube([(x, y - .16, z) for x, y in prof[1:-1:2]], .05, 'iron', 5))
        for i in (3, 5, 8, 11, 13): ad(tube([(prof[i][0], H - .05, z), (prof[i][0], prof[i][1] - .16, z)], .03, 'iron', 4))
    for x in (-3.8, 3.8):
        for z in (-3, 1.6): ad(B(.24, .08, 2.2, 'iron', .02, 1, loc=(x, 3.98, z))); ad(B(.12, .05, 2.0, 'tube2', .02, 1, loc=(x, 3.92, z))); ad(tube([(x, 4.0, z), (x, H, z)], .012, 'iron', 4))
    # two-post lift, workbench, tool chests, shelves, tyres, compressor
    for s in (-1, 1): ad(B(.34, 3.4, .42, 'yellow', .03, 2, loc=(3.8 + s * 1.75, 1.7, -1.6))); ad(B(.7, .06, .9, 'iron', .02, 1, loc=(3.8 + s * 1.7, .04, -1.6))); [ad(tube([(3.8 + s * 1.6, .32, -1.6), (3.8 + s * .75, .32, -1.6 + e * 1.1)], .07, 'iron', 6)) for e in (-1, 1)]
    ad(B(3.9, .3, .4, 'yellow', .04, 2, loc=(3.8, 3.45, -1.6)))
    ad(B(5.6, .1, .85, 'plank', .02, 1, loc=(-3.6, .95, -5.4))); [ad(B(.12, .9, .7, 'iron', 0, loc=(x, .46, -5.4))) for x in (-6.2, -3.6, -1.0)]; ad(B(5.4, .05, .7, 'plank2', 0, loc=(-3.6, .35, -5.4))); ad(B(5.4, 1.5, .05, 'board', .01, 1, loc=(-3.6, 2.1, -5.8)))
    for i in range(16): x = -6.0 + i * .32; L = .22 + .22 * R.random(); ad(B(.05, L, .03, 'galv' if i % 3 else 'toolr', .01, 1, loc=(x, 2.35 - L / 2 + .15 * (i % 2), -5.75))); ad(B(.09, .07, .03, 'galv', .01, 1, loc=(x, 2.35 + .15 * (i % 2), -5.75)))
    ad(B(.3, .2, .2, 'bluep', .03, 2, loc=(-5.6, 1.12, -5.2))); ad(B(.5, .34, .4, 'galv', .06, 2, loc=(-2.2, 1.18, -5.4))); ad(B(.42, .3, .24, 'toolr', .03, 2, loc=(-1.4, 1.16, -5.4))); [ad(lathe([(0, .001), (0, .06), (.2, .06), (.24, .03), (.28, .03), (.28, .001)], 8, m2, 'y', loc=(-4.8 + i * .2, 1.0, -5.55))) for i, m2 in enumerate(('yellow', 'red', 'bluep', 'white', 'red'))]
    for x in (.2, 1.05):
        ad(B(.8, 1.05, .5, 'toolr', .03, 2, loc=(x, .62, -5.55))); [ad(B(.7, .13, .02, 'red', .01, 1, loc=(x, .28 + i * .19, -5.29))) for i in range(5)]; [ad(B(.5, .02, .03, 'galv', 0, loc=(x, .32 + i * .19, -5.27))) for i in range(5)]
    for y in (.5, 1.5, 2.5): ad(B(1.0, .06, 4.2, 'plank', 0, loc=(6.8, y, -3.2)))
    for z in (-5.2, -1.2): ad(B(.08, 3, .08, 'iron', 0, loc=(6.35, 1.5, z))); 
    for y in (.5, 1.5, 2.5):
        for j in range(5): ad(tyre(6.85, y + .42, -4.9 + j * .82, (0, 0, pi / 2) if 0 else (pi / 2, 0, 0))) if (j + int(y)) % 4 else ad(B(.6, .5, .6, 'board', .02, 1, loc=(6.8, y + .3, -4.9 + j * .82)))
    [ad(tyre(-6.7, .11 + i * .22, 2.6)) for i in range(5)]; [ad(tyre(-6.75, .11 + i * .22, 3.4)) for i in range(3)]; ad(drum(-6.8, 1.4, 'bluep')); ad(drum(-6.8, .7, 'toolr')); ad(lathe([(-.55, .001), (-.5, .22), (.5, .22), (.55, .001)], 14, 'toolr', 'z', loc=(-6.75, .45, -.7))); ad(B(.3, .3, .4, 'iron', .03, 2, loc=(-6.75, .8, -.7)))
    ad(B(1.9, .55, .8, 'teal', .12, 3, loc=(.0, .38, 3.2))); ad(B(1.9, .6, .22, 'teal', .1, 3, loc=(0, .8, 2.85))) # old sofa between the doors
    ad(lathe([(0, .3), (.03, .3), (.05, .04), (.65, .04), (.66, .34), (.70, .34), (.70, .001)], 14, 'plank', 'y', loc=(0, 0, 4.4))); ad(lathe([(0, .001), (0, .045), (.10, .05), (.10, .001)], 9, 'white', 'y', loc=(.1, .70, 4.35)))
    # outside: windows, lamps over the doors, fuel pump, crates, plants
    for z in (-3.4, .2):
        for s in (-1, 1): ad(B(.08, 1.2, 2.2, 'pane', .02, 1, loc=(s * (W + .14), 2.4, z))); ad(B(.14, .1, 2.4, 'stone', .02, 1, loc=(s * (W + .18), 1.75, z))); [ad(B(.12, 1.2, .06, 'white', 0, loc=(s * (W + .16), 2.4, z + q))) for q in (-1.1, 0, 1.1)]
    for x in (-3.8, 3.8, 0): ad(tube([(x, 4.25, D + .15), (x, 4.6, D + .5), (x, 4.6, D + .8), (x, 4.45, D + .95)], .025, 'iron', 6)); ad(lathe([(0, .26), (.1, .12), (.18, .05)], 12, 'tinr', 'y', loc=(x, 4.3, D + .95))); ad(ball(.08, 'glow2', (x, 4.32, D + .95), seg=8, rings=6))
    ad(B(.62, 1.5, .42, 'red', .1, 3, loc=(8.6, .78, 5.4))); ad(B(.46, .4, .04, 'white', .02, 1, loc=(8.6, 1.12, 5.63))); ad(lathe([(-.05, .001), (-.05, .24), (.05, .24), (.05, .001)], 18, 'glow2', 'z', loc=(8.6, 1.78, 5.4))); ad(tube([(8.92, 1.2, 5.4), (9.1, .9, 5.45), (9.05, .4, 5.5), (8.95, .7, 5.5), (8.93, 1.0, 5.5)], .022, 'rubb', 6)); ad(B(1.2, .16, 1.0, 'concrete', .04, 1, loc=(8.6, .02, 5.4)))
    [ad(tyre(-8.4, .11 + i * .22, 5.2)) for i in range(4)]; ad(drum(-8.5, 4.2, 'bluep')); ad(B(.9, .8, .9, 'board', .02, 1, loc=(-8.5, .4, 3.0))); ad(B(.6, .55, .6, 'board', .02, 1, loc=(-8.45, 1.08, 3.0)))
    ad(B(7.2, 1.15, .16, 'iron', .03, 1, loc=(0, 5.45, D + .3))); return A
def hut(lo=False):                                                                                   # log hut with a stone base, snowy roof, porch and chimney; front faces +z
    A = []; ad = A.append; W, D, H = 4.6, 3.6, 3.0; r = .17; n = int(H / (r * 1.8))
    ad(B(W * 2 + .5, 1.6, D * 2 + .5, 'rock', .1, 2, loc=(0, -.35, 0))); ad(B(W * 2 + .4, .16, 2.6, 'plank', .02, 1, loc=(0, .42, D + 1.5)))
    for i in range(n):
        y = .62 + i * r * 1.8
        for s in (-1, 1): 
            if i < 6 and s > 0: ad(tube([(-W - .35, y, D), (-.6, y, D)], r, 'log', 7)); ad(tube([(.6, y, D), (W + .35, y, D)], r, 'log', 7))
            else: ad(tube([(-W - .35, y, s * D), (W + .35, y, s * D)], r, 'log', 7))
            ad(tube([(s * W, y + r * .9, -D - .35), (s * W, y + r * .9, D + .35)], r, 'log', 7))
    y0 = .55 + H; rh = 3.3; X, Z = W + .9, D + 1.0; inner = B(W * 2, H, D * 2, 'plank2', 0, loc=(0, .5 + H / 2, 0)); ad(inner)
    for s in (-1, 1): ad(fixn(new('gb', [(s * W, y0 - .1, -D), (s * W, y0 - .1, D), (s * W, y0 + rh * .86, 0), (s * (W - .15), y0 - .1, -D), (s * (W - .15), y0 - .1, D), (s * (W - .15), y0 + rh * .86, 0)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], 'plank', smooth=False))); [ad(B(.05, .1 + (rh * .84) * (1 - abs(q) / D), .07, 'plank2', 0, loc=(s * (W + .02), y0 + (rh * .84) * (1 - abs(q) / D) / 2, q))) for q in [-3 + .6 * i for i in range(11)]]
    for s in (-1, 1):
        ZZ = Z + (2.0 if s > 0 else 0); yy = y0 - .32 - (0 if s < 0 else .75); V = [(-X, yy, s * ZZ), (X, yy, s * ZZ), (X, y0 + rh, 0), (-X, y0 + rh, 0)]; o = new('rf', V, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 'plank2', smooth=False); mod(o, 'SOLIDIFY', thickness=.16, offset=-1); apply(o); ad(o)
        m, k = 16, 6; V = []; 
        for i in range(m + 1):
            for j in range(k + 1):
                u, v = i / m, j / k; e = min(1, 5 * min(u, 1 - u), 6 * (1 - v) + .35 if v > .5 else 1); th = (.42 + .12 * noise.noise(Vector((u * 6, v * 3, s * 5)))) * min(1, e) + .02; V.append(((u - .5) * 2 * (X + .05), y0 + rh + (yy - y0 - rh) * v + th, s * ZZ * v * 1.01))
        V += [((u / m - .5) * 2 * (X + .05), yy + .02 - (.18 if u % 3 == 0 else .05), s * ZZ * 1.012) for u in range(m + 1)]
        F = [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(m) for j in range(k)] + [(i * (k + 1) + k, (m + 1) * (k + 1) + i, (m + 1) * (k + 1) + i + 1, (i + 1) * (k + 1) + k) for i in range(m)]; o = new('sn', V, F, 'snow')
        if sum(p.normal.y for p in o.data.polygons) < 0: o.data.flip_normals()
        ad(shade(o, 60))
        for i in range(0 if lo else 14): x = -X + .3 + i * (2 * X - .6) / 13; l = .18 + .4 * R.random(); ad(lathe([(0, .035), (-l, .001)], 5, 'cable', 'y', loc=(x, yy + .0, s * ZZ * 1.0)))
    ad(B(.95, 3.6, .95, 'rock', .08, 2, loc=(2.4, y0 + 2.1, -1.1))); ad(B(1.15, .18, 1.15, 'stone', .04, 1, loc=(2.4, y0 + 3.95, -1.1))); ad(B(1.0, .2, 1.0, 'snow', .08, 2, loc=(2.4, y0 + 4.1, -1.1)))
    ad(B(1.15, 2.1, .12, 'plank', .02, 1, loc=(0, 1.55, D + .02))); [ad(B(.06, 2.0, .04, 'plank2', 0, loc=(q, 1.55, D + .09))) for q in (-.35, 0, .35)]; ad(ball(.05, 'galv', (.42, 1.5, D + .12), seg=8, rings=6))
    for x in (-2.7, 2.7): ad(B(1.45, 1.05, .1, 'glow2', .01, 1, loc=(x, 1.95, D + .14))); [ad(B(.07, 1.1, .12, 'white', 0, loc=(x + q, 1.95, D + .17))) for q in (-.72, 0, .72)]; [ad(B(1.5, .07, .12, 'white', 0, loc=(x, 1.95 + q, D + .17))) for q in (-.52, 0, .52)]; [ad(B(.5, 1.2, .07, 'teal', .01, 1, loc=(x + q, 1.95, D + .2))) for q in (-1.05, 1.05)]; ad(B(1.6, .16, .24, 'snow', .06, 2, loc=(x, 1.42, D + .24)))
    for s in (-1, 1): ad(B(.1, .9, 1.2, 'glow2', .01, 1, loc=(s * (W + .15), 1.95, .4))); [ad(B(.14, .95, .06, 'white', 0, loc=(s * (W + .17), 1.95, .4 + q))) for q in (-.6, 0, .6)]
    for x in (-W, -1.0, 1.0, W): ad(tube([(x, .4, D + 2.6), (x, .8, D + 2.6), (x, 2.2, D + 2.6), (x, 2.72, D + 2.6)], .11, 'log', 7))
    for a, b in ((-W, -1.0), (1.0, W)): ad(tube([(a, 1.35, D + 2.6), (b, 1.35, D + 2.6)], .06, 'log', 6)); [ad(tube([(a + (b - a) * (i + .5) / 7, .5, D + 2.6), (a + (b - a) * (i + .5) / 7, 1.35, D + 2.6)], .035, 'log', 5)) for i in range(7)]
    for i in range(3): ad(B(1.9, .16, .4, 'plank', .02, 1, loc=(0, .30 - i * .16, D + 3.0 + i * .36)))
    if not lo:
        for i in range(6):
            for j in range(9): ad(tube([(-W - 1.15, .62 + i * .24, -2.6 + j * .25 + (i % 2) * .12), (-W - .4, .62 + i * .24, -2.6 + j * .25 + (i % 2) * .12)], .115, 'log', 6))
        ad(B(1.1, .14, 2.6, 'snow', .06, 2, loc=(-W - .8, 2.12, -1.6))); ad(lathe([(0, .16), (.12, .20), (.16, .05), (.24, .02)], 10, 'iron', 'y', loc=(.95, 2.6, D + .5))); ad(ball(.09, 'glow2', (.95, 2.6, D + .5), seg=8, rings=6)); ad(B(1.8, .1, .5, 'plank', .02, 1, loc=(-2.8, .95, D + .8))); [ad(B(.1, .5, .4, 'plank2', 0, loc=(-2.8 + q, .7, D + .8))) for q in (-.7, .7)]
        for q in (0, .22): ad(tube([(3.6 + q, .5, D + .35), (3.62 + q, 2.2, D + .18), (3.62 + q, 2.4, D + .26)], .035, 'red', 5))
        ad(B(2.4, .5, .1, 'plank', .03, 2, loc=(0, 2.22, D + 3.06)))
    return A
def adobe(k, lo=False):                                                                              # flat-roofed desert houses with stepped rooms and wooden beams
    A = []; ad = A.append; sets = [[(0, 0, 9, 3.4, 7), (1.6, -.8, 5, 6.2, 4.6)], [(0, 0, 7, 3.2, 6.5), (-4.2, 1, 4, 2.6, 4.4), (.6, -1, 4.6, 5.8, 4)], [(0, 0, 11, 3.0, 5.6)]][k]
    for i, (x, z, w, h, d) in enumerate(sets):
        b = fixn(new('b', [(sx * w / 2 * (1 if y < 0 else .97) + x, y, sz * d / 2 * (1 if y < 0 else .97) + z) for sx in (-1, 1) for y in (-2.5, h) for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], 'wall')); mod(b, 'BEVEL', width=.28, segments=1 if lo else 3); apply(b); ad(shade(b, 50)); base = sets[0][3] if i and y_over(sets, i) else 0
        c = B(w * .97 - .7, .5, d * .97 - .7, 'dark', 0, loc=(x, h + .02, z)); cut(b, fixn(c))
        n = int(w / 1.1)
        if not lo: [ad(tube([(x - w / 2 + (j + .5) * w / n, h - .55, z + d / 2 - .2), (x - w / 2 + (j + .5) * w / n, h - .57, z + d / 2 + .5)], .085, 'plank2', 6)) for j in range(n)]
        yb = base + 1.55; m = max(1, int(w / 3))
        for j in range(m):
            xx = x - w / 2 + (j + .5) * w / m; door = i == 0 and j == 0; q = z + d / 2 - .02
            if door: ad(B(1.15, 2.2, .14, 'teal', .03, 1, loc=(xx, 1.1, q))); ad(B(1.5, .2, .3, 'plank2', .03, 1, loc=(xx, 2.3, q)))
            else: ad(B(.9, .95, .1, 'glow2' if (j + k) % 3 == 0 else 'pane', .02, 1, loc=(xx, yb + .2, q))); lo or ad(B(1.2, .16, .26, 'plank2', .03, 1, loc=(xx, yb + .76, q))); lo or [ad(B(.04, .95, .12, 'plank', 0, loc=(xx + u, yb + .2, q))) for u in (-.15, .15)]
        for s in (-1, 1): ad(B(.1, .8, .8, 'pane', .02, 1, loc=(x + s * (w / 2 - .03), yb + .2, z)))
    if not lo: x, z = -3.2 if k == 0 else 2.9, sets[0][4] / 2 + .35; [ad(tube([(x + s * .25, 0, z + .55), (x + s * .22, sets[0][3] + .9, z - .15)], .045, 'plank', 5)) for s in (-1, 1)]; [ad(tube([(x - .24, .5 + i * .45, z + .46 - i * .08), (x + .24, .5 + i * .45, z + .46 - i * .08)], .03, 'plank', 4)) for i in range(8)]; ad(lathe([(0, .16), (.2, .30), (.45, .30), (.62, .16), (.7, .19)], 12, 'tinr', 'y', loc=(-x * .8, 0, z + .3)))
    return A
def y_over(S, i): return S[i][3] > S[0][3]
def chalet(k, lo=False):                                                                             # wooden alpine house on a white ground floor, wide snowy roof
    A = []; ad = A.append; w, d, h = [(8.5, 8, 5.4), (7, 7.4, 5.2), (10, 7, 3.4)][k]; g = 2.7 if k < 2 else 1.2; b = B(w, g + 2.5, d, 'stone', 0, loc=(0, g / 2 - 1.25, 0)); b.data.materials[0] = bmat('white'); ad(b); ad(B(w + .5, h - g, d + .3, 'wall', .02, 1, loc=(0, (h + g) / 2, .1)))
    if not lo: [ad(B(w + .54, .035, d + .34, 'plank2', 0, loc=(0, g + .35 * i + .3, .1))) for i in range(int((h - g) / .35))]
    rh = w * .30; X, Z = w / 2 + 1.1, d / 2 + 1.2
    for s in (-1, 1): ad(fixn(new('g', [(-w / 2 - .25, h, s * (d / 2 + .1)), (w / 2 + .25, h, s * (d / 2 + .1)), (0, h + rh, s * (d / 2 + .1))], [(0, 1, 2)], 'wall', smooth=False)))
    for s in (-1, 1):
        dn = .25 * 1.1; V = [(s * X, h - .34, -Z), (s * X, h - .34, Z), (0, h + rh + .04, Z), (0, h + rh + .04, -Z)]; o = new('r', V, [(0, 1, 2, 3)], 'plank2', smooth=False)
        if o.data.polygons[0].normal.y < 0: o.data.flip_normals()
        mod(o, 'SOLIDIFY', thickness=.14, offset=-1); apply(o); ad(o); o = fixn(B(1, .4, Z * 2 - .1, 'snow', 0)); o.data.transform(Matrix(((X * s * .985, 0, 0, X * s * .4925), (-(rh + .38) * s * s * .985, 1, 0, h + rh + .22 - (rh + .38) * .4925), (0, 0, 1, 0), (0, 0, 0, 1)))); fixn(o); mod(o, 'BEVEL', width=.14, segments=1 if lo else 3); apply(o); ad(shade(o, 50))
    n = 3 if w > 7.5 else 2
    for f in range(2 if k < 2 else 1):
        for i in range(n):
            x = (i + .5) / n * w - w / 2; y = 1.5 if f == 0 else g + 1.25; z = d / 2 + (.02 if f == 0 else .27)
            if f == 0 and i == n // 2: ad(B(1.05, 2.1, .1, 'plank', .02, 1, loc=(x, 1.05, z))); continue
            ad(B(1.0, 1.05, .08, 'glow2' if (i + f + k) % 2 else 'pane', .01, 1, loc=(x, y, z)))
            if not lo: [ad(B(.45, 1.15, .06, ('teal', 'awn', 'teal')[k], .01, 1, loc=(x + q * .78, y, z + .03))) for q in (-1, 1)]; ad(B(.05, 1.05, .1, 'white', 0, loc=(x, y, z + .01))); ad(B(1.1, .05, .1, 'white', 0, loc=(x, y, z + .01)))
        for s in (-1, 1): [ad(B(.08, 1.0, .9, 'pane', .01, 1, loc=(s * (w / 2 + (.02 if f == 0 else .27)), 1.5 if f == 0 else g + 1.25, q))) for q in (-d / 4, d / 4)]
    if k < 2: ad(B(w + 1.2, .14, 1.3, 'plank', .02, 1, loc=(0, g + .05, d / 2 + .75))); ad(B(w + 1.2, .1, .1, 'plank2', .02, 1, loc=(0, g + 1.0, d / 2 + 1.36))); [ad(B(.16, .8, .05, 'plank', .02, 1, loc=(-w / 2 - .5 + i * (w + 1) / (6 if lo else 18), g + .52, d / 2 + 1.36))) for i in range(7 if lo else 19)]
    ad(B(.7, 1.9, .7, 'white', .04, 1, loc=(w * .22, h + rh + .3, -d * .15))); ad(B(.75, .2, .75, 'snow', .08, 2, loc=(w * .22, h + rh + 1.35, -d * .15))); return A
def fuel():                                                                                          # desert fuel station: canopy, two pumps, small shop
    A = []; ad = A.append; ad(B(22, .4, 15, 'concrete', 0, loc=(0, -.22, 0)))
    for x in (-5, 5): ad(tube([(x, 0, 2.5), (x, .5, 2.5), (x, 4.1, 2.5), (x, 4.6, 2.5)], .22, 'white', 10)); ad(B(2.2, .22, 1.2, 'concrete', .06, 2, loc=(x, .1, 2.5))); [(ad(B(.6, 1.6, .5, 'awn', .08, 3, loc=(x + q, 1.0, 2.5))), ad(B(.44, .45, .54, 'white', .02, 1, loc=(x + q, 1.42, 2.5))), ad(lathe([(-.06, .001), (-.06, .26), (.06, .26), (.06, .001)], 16, 'glow2', 'z', loc=(x + q, 2.1, 2.5))), ad(tube([(x + q + .3, 1.3, 2.6), (x + q + .5, .8, 2.7), (x + q + .4, .4, 2.7), (x + q + .33, .9, 2.7)], .022, 'rubb', 5))) for q in (-.6, .6)]
    ad(B(15, .55, 7.5, 'white', .08, 2, loc=(0, 4.85, 2.5))); ad(B(15.1, .2, 7.6, 'awn', .03, 1, loc=(0, 4.85, 2.5))); [ad(B(1.6, .05, .5, 'tube2', .01, 1, loc=(x, 4.56, z))) for x in (-4.5, 0, 4.5) for z in (1, 4)]
    ad(B(11, 3.6, 4.5, 'wall', .1, 2, loc=(0, 1.8, -5))); ad(B(11.4, .3, 4.9, 'awn', .05, 1, loc=(0, 3.7, -5))); ad(B(5.4, 1.7, .1, 'shopl', .02, 1, loc=(-1.6, 1.7, -2.74))); [ad(B(.09, 1.75, .16, 'white', 0, loc=(-4.3 + i * 1.35, 1.7, -2.72))) for i in range(5)]; ad(B(1.2, 2.3, .1, 'teal', .02, 1, loc=(2.6, 1.15, -2.72))); ad(B(.95, 1.9, .7, 'awn', .06, 2, loc=(4.4, .95, -2.4))); ad(B(.8, 1.0, .04, 'shopl', .02, 1, loc=(4.4, 1.3, -2.04)))
    ad(tube([(9.5, 0, 5), (9.5, 9.5, 5)], .2, 'iron', 8)); ad(B(4.4, 2.2, .3, 'awn', .1, 2, loc=(9.5, 9.6, 5))); ad(lathe([(-.2, .001), (-.2, 1.3), (.2, 1.3), (.2, .001)], 24, 'glow2', 'z', loc=(9.5, 12.1, 5))); [ad(drum(-8 + i * .7, -3.4, ('bluep', 'toolr', 'yellow')[i % 3])) for i in range(4)]; [ad(tyre(-9.6, .11 + i * .22, -3.2)) for i in range(4)]; return A
def shop(k, lo=False):                                                                               # city block front: lit shop below, flats above
    A = []; ad = A.append; w, d, h = [(12, 9, 9.5), (10, 9, 13)][k]; ad(B(w, h, d, 'wall', .06, 1, loc=(0, h / 2, 0))); ad(B(w + .4, .4, d + .4, 'stone', .06, 1, loc=(0, h + .05, 0))); ad(B(w + .2, .3, d + .3, 'stone', .04, 1, loc=(0, 4.0, 0))); z = d / 2
    ad(B(w - 1.0, 2.6, .12, 'shopl', .02, 1, loc=(0, 1.75, z + .02))); [ad(B(.12, 2.7, .2, 'iron', 0, loc=(-w / 2 + .5 + i * (w - 1) / 6, 1.75, z + .06))) for i in range(7)]; ad(B(w - .8, .7, .25, ('teal', 'bluep')[k], .03, 1, loc=(0, 3.5, z + .1)))
    n = 10
    for i in range(n): x = -w / 2 + .5 + (i + .5) * (w - 1) / n; o = B((w - 1) / n, .05, 1.5, 'awn' if i % 2 else 'white', 0, loc=(x, 2.95, z + .8), rot=(.32, 0, 0)); ad(o)
    m = 5 if w > 11 else 4
    for f in range(int((h - 4.4) / 2.9)):
        for i in range(m):
            x = -w / 2 + (i + .5) * w / m; y = 5.7 + f * 2.9; ad(B(1.2, 1.6, .1, 'glow2' if (i * 3 + f * 5 + k) % 3 == 0 else 'glassd', .01, 1, loc=(x, y, z + .02))); lo or (ad(B(1.4, .1, .2, 'stone', .02, 1, loc=(x, y - .86, z + .08))), ad(B(.06, 1.6, .14, 'white', 0, loc=(x, y, z + .03))))
            if not lo and (i + f) % 2 == 0: ad(B(1.7, .08, .8, 'iron', 0, loc=(x, y - .95, z + .45))); [ad(B(.03, .8, .03, 'iron', 0, loc=(x - .8 + q * .4, y - .55, z + .82))) for q in range(5)]; ad(B(1.7, .04, .04, 'iron', 0, loc=(x, y - .15, z + .82)))
        for s in (-1, 1): [ad(B(.1, 1.5, 1.1, 'glow2' if (f + q) % 3 == 0 else 'glassd', .01, 1, loc=(s * (w / 2 + .01), 5.7 + f * 2.9, -d / 2 + (q + .5) * d / 3))) for q in range(3)]
    lo or (ad(B(1.6, 1.1, 1.2, 'galv', .05, 1, loc=(-w * .25, h + .7, 0))), ad(lathe([(0, .001), (0, .9), (1.6, .9), (2.2, .001)], 12, 'plank', 'y', loc=(w * .25, h + .9, -1.5))), [ad(tube([(w * .25 + a, h, -1.5 + b), (w * .25 + a, h + .95, -1.5 + b)], .06, 'iron', 4)) for a in (-.6, .6) for b in (-.6, .6)]); return A
def cone(): return [lathe([(.03, .001), (.03, .17), (.06, .165), (.40, .075), (.68, .028), (.70, .001)], 12, ['orange', 'white'], 'y', mats=[0, 0, 0, 1, 0], sharp=50), B(.42, .04, .42, 'orange', .01, 1, loc=(0, .02, 0))]
def barrier(): return [B(2.4, .3, .05, 'white', .01, 1, loc=(0, .95, 0)), B(2.4, .22, .05, 'white', .01, 1, loc=(0, .52, 0))] + [fixn(new('s', [(-1.1 + i * .5, .8, .03), (-.85 + i * .5, .8, .03), (-.65 + i * .5, 1.1, .03), (-.9 + i * .5, 1.1, .03)], [(0, 1, 2, 3)], 'orange', smooth=False)) for i in range(4)] + [B(.07, 1.1, .07, 'orange', 0, loc=(s * .95, .55, 0)) for s in (-1, 1)] + [B(.07, .06, .7, 'orange', 0, loc=(s * .95, .03, 0)) for s in (-1, 1)] + [ball(.09, 'glow2', (s * .95, 1.2, 0), seg=8, rings=6) for s in (-1, 1)]
def hay(): o = lathe([(-.62, .001), (-.62, .66), (-.56, .72), (.56, .72), (.62, .66), (.62, .001)], 20, 'canvas', 'x', loc=(0, .7, 0)); return [o]
def pole(): return [lathe([(0, .045), (2.0, .04), (2.02, .001)], 7, ['orange', 'iron'], 'y', mats=[0, 0]), B(.1, .22, .1, 'white', .01, 1, loc=(0, 1.75, 0)), B(.1, .22, .1, 'iron', .01, 1, loc=(0, 1.25, 0))]
def bench(): return [B(1.7, .05, .13, 'plank', .01, 1, loc=(0, .45, z)) for z in (-.16, 0, .16)] + [B(1.7, .13, .05, 'plank', .01, 1, loc=(0, y, -.27)) for y in (.65, .85)] + [B(.06, .9 if z < 0 else .45, .06, 'iron', 0, loc=(x, .45 if z < 0 else .22, z)) for x in (-.7, .7) for z in (-.26, .18)]
def busstop(): return [B(4.2, .1, 1.7, 'iron', .03, 1, loc=(0, 2.6, 0)), B(4.0, 2.0, .05, 'glassd', .01, 1, loc=(0, 1.35, -.75)), B(.05, 2.0, 1.3, 'glassd', .01, 1, loc=(-2.0, 1.35, -.1)), B(1.2, 1.8, .14, 'shopl', .02, 1, loc=(1.95, 1.4, -.0), rot=(0, pi / 2, 0)), B(2.6, .07, .4, 'plank', .01, 1, loc=(-.3, .5, -.45))] + [B(.08, 2.6, .08, 'iron', 0, loc=(x, 1.3, z)) for x in (-2, 2) for z in (-.75, .7)]
def signal(): return [tube([(0, 0, 0), (0, 5.4, 0), (-.4, 5.8, 0), (-4.4, 5.95, 0)], [.1, .08, .07, .05], 'iron', 7)] + [o for x in (-4.0, -.02) for y in ((5.4 if x < -1 else 3.2),) for o in (B(.34, 1.0, .28, 'iron', .04, 2, loc=(x, y, .16)), ball(.1, 'toolr', (x, y + .3, .3), (1, 1, .4), seg=9, rings=6), ball(.1, 'yellow', (x, y, .3), (1, 1, .4), seg=9, rings=6), ball(.1, 'glow3', (x, y - .3, .3), (1, 1, .4), seg=9, rings=6))]
MATS['glow3'] = ('#3dff8a', .4, 0, 'glow'); MATS['orange'] = ('#ff5a1f', .5, 0, 'trim')
ALL = {'garage': (garage, 3, 2.6), 'hut': (hut, 2, 1.6), 'hutL': (lambda: hut(True), 2, 1.6), 'fuel': (fuel, 3, 2.6), **{f'adobe{k}': ((lambda k=k: adobe(k)), 2.5, 2.6) for k in range(3)}, **{f'adobe{k}L': ((lambda k=k: adobe(k, True)), 2.5, 2.6) for k in range(3)}, **{f'chalet{k}': ((lambda k=k: chalet(k)), 2.5, 2.6) for k in range(3)}, **{f'chalet{k}L': ((lambda k=k: chalet(k, True)), 2.5, 2.6) for k in range(3)}, **{f'shop{k}': ((lambda k=k: shop(k)), 2.5, 2.6) for k in range(2)}, **{f'shop{k}L': ((lambda k=k: shop(k, True)), 2.5, 2.6) for k in range(2)}, 'cone': (cone, .3, 1), 'barrier': (barrier, .3, 1), 'hay': (hay, .6, 1), 'pole': (pole, .3, 1), 'bench': (bench, .4, 1), 'busstop': (busstop, 1, 1), 'signal': (signal, .6, 1)}
if __name__ == '__main__':
    import sys
    MATS['wall'] = (sys.argv[4] if len(sys.argv) > 4 else '#d8b48a', .9, 0, 'wall'); MATS['log'] = ('#6b4629', .85, 0, 'bark'); MATS['rock'] = ('#77736c', .9, 0, 'rock'); MATS['glow2'] = ('#ffb14a', .5, 0, 'head'); MATS['shopl'] = ('#ffd9a0', .5, 0, 'head')
    ks = sys.argv[1].split(','); x = 0
    for k in ks:
        for o in ALL[k][0](): move(o, (x, 0, 0))
        x += 14
    shot('v-' + ks[0] + '.png', eval(sys.argv[2]), eval(sys.argv[3]), res=(900, 500), lens=32, spp=12)
