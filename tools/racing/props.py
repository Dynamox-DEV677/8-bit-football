from kit import *
R = random.Random(5)
MATS.update({'bark': ('#ffffff', .9, 0, 'bark'), 'leaf': ('#ffffff', .7, 0, 'leaf'), 'rock': ('#ffffff', .9, 0, 'rock'), 'wall': ('#ffffff', .9, 0, 'wall'), 'roof': ('#ffffff', .85, 0, 'roof'), 'concrete': ('#ffffff', .85, 0, 'concrete'),
 'wood': ('#6b4a30', .7, 0, 'trim'), 'shutter': ('#4f7f78', .6, 0, 'trim'), 'pane': ('#1a2830', .08, .5, 'trim'), 'lit': ('#ffb65c', .5, 0, 'trim'), 'stone': ('#cfc2ab', .8, 0, 'trim'), 'iron': ('#1c1d20', .5, .6, 'trim'), 'red': ('#a5281a', .45, .3, 'trim'), 'white': ('#e9e2d4', .5, .1, 'trim'), 'cable': ('#e8e2d6', .4, .4, 'trim'), 'galv': ('#9a9c9c', .42, .85, 'trim'), 'lamp': ('#fff0cf', .4, 0, 'trim')})
def tint(o, fn):                                                                             # per-corner colour
    me = o.data; a = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); [setattr(a.data[i], 'color', (*fn(me.vertices[l.vertex_index].co), 1)) for i, l in enumerate(me.loops)]; return o
def boxuv(k):
    def f(g, p, n, u):
        if g in ('leaf',): return u
        a = np.abs(n); o = np.empty((len(p), 2), 'f'); X, Y = (a[:, 0] >= a[:, 1]) & (a[:, 0] >= a[:, 2]), (a[:, 1] > a[:, 0]) & (a[:, 1] >= a[:, 2]); o[:] = p[:, [0, 1]]; o[X] = p[X][:, [2, 1]]; o[Y] = p[Y][:, [0, 2]]; return o / k
    return f
def limb(P, r, n=6):
    o = tube(P, r, 'bark', n); me = o.data; u = me.uv_layers.new(); per = n
    for poly in me.polygons:
        for li in poly.loop_indices: v = me.loops[li].vertex_index; u.data[li].uv = ((v % per) / per * 2, (v // per) * .7)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def card(c, size, q, tile, centre, sq=1, dark=1, asp=1, bend=0):                                    # a leaf card, lit as if it were part of a round crown
    x, y, z = [q @ Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]; w, h = size * asp / 2, size / 2; V = [c - x * w - y * h, c + x * w - y * h, c + x * w + y * h, c - x * w + y * h]; return V, tile, centre, sq, dark
def leaves(cards):
    V, F, U, N, C = [], [], [], [], []
    for vs, (tx, ty, tw, th), ce, sq, dk in cards:
        i = len(V); V += vs; F.append((i, i + 1, i + 2, i + 3)); U += [(tx, ty), (tx + tw, ty), (tx + tw, ty + th), (tx, ty + th)]
        for v in vs: d = v - ce; d.y /= sq; d.normalize(); d.y += .35; N.append(d.normalized()); C.append((dk, dk, dk))
    o = new('leaf', V, F, 'leaf'); me = o.data; u = me.uv_layers.new(); a = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER')
    for i, l in enumerate(me.loops): u.data[i].uv = U[l.vertex_index]; a.data[i].color = (*C[l.vertex_index], 1)
    me.normals_split_custom_set([N[l.vertex_index] for l in me.loops]); return o
rq = lambda tilt=1: Euler((R.uniform(-1, 1) * tilt, R.uniform(0, 6.28), R.uniform(-1, 1) * tilt)).to_quaternion()
PINE, BROAD, FROND = (0, .5, .5, .5), (.5, .5, .5, .5), (0, 0, .25, .5)
def pine(low=False):
    A, C = [], []; H = 6.3; bow = [(.25 * sin(i * .9), i * H / 6, .2 * sin(i * .7 + 1)) for i in range(7)]; A.append(limb(bow[::3] if low else bow, [.32, .19, .15] if low else [.36, .27, .24, .22, .2, .18, .15], 5 if low else 8)); ce = Vector((0, 6.4, 0))
    for i in range(9):
        a = i * 2.4 + R.uniform(-.3, .3); y0 = 4.4 + 1.9 * (i / 9) ; L0 = R.uniform(1.5, 3.1) * (1.15 - i / 16); b = Vector((bow[-2][0] * .8, y0, .1)); m = b + Vector((cos(a) * L0 * .5, L0 * .33, sin(a) * L0 * .5)); e = b + Vector((cos(a) * L0, L0 * .62 + .3, sin(a) * L0))
        if not low: A.append(limb([b, m, e], [.12, .08, .035], 5))
        for k in range(3):
            q = a + (k - 1) * .75; t = m.lerp(e, .45 + .25 * k) if k != 1 else e; f = t + Vector((cos(q) * .8, .42 + R.random() * .3, sin(q) * .8))
            if not low: A.append(limb([t, f], [.05, .02], 4))
            for j in range(1 if low else 5):
                p = f + Vector((R.uniform(-.65, .65), R.uniform(-.2, .42), R.uniform(-.65, .65))); C.append(card(p, 2.7 if low else R.uniform(1.35, 1.9), rq(1.2), PINE, ce - Vector((0, 1.5, 0)), .6, .55 + .45 * min(1, max(0, (p.y - 6.2) / 1.9))))
    A.append(leaves(C)); return A
def cypress(low=False):
    C, A = [], [limb([(0, 0, 0), (0, 1.2, 0)], [.17, .13], 5)]; n = 16 if low else 74
    for i in range(n):
        t = (i + .5) / n; y = .7 + t * 7.6; r = 1.0 * (sin(min(1, t * 2.2 + .32) * pi / 2)) * (1 - t) ** .55; a = i * 2.4; p = Vector((cos(a) * r * .62, y, sin(a) * r * .62)); C.append(card(p, (2.6 if low else 1.35) * (1 - t * .35), Euler((R.uniform(-.25, .25), a + R.uniform(-.6, .6), R.uniform(-.3, .3))).to_quaternion(), PINE, Vector((0, y - .5, 0)), 1, .42 + .4 * t))
    return A + [leaves(C)]
def bush():
    C = []
    for i in range(26): a = i * 2.4; r = sqrt(R.random()) * 1.15; p = Vector((cos(a) * r, .45 + R.random() * .65 * (1.2 - r * .6), sin(a) * r)); C.append(card(p, R.uniform(.9, 1.3), rq(.6), BROAD, Vector((0, -.2, 0)), .8, .5 + .5 * p.y))
    return [leaves(C)]
def palm(low=False):
    n = 5 if low else 22; pts = []; rad = []
    for i in range(n): t = i / (n - 1); pts.append((.9 * t * t, 7.6 * t, .15 * sin(t * 3))); rad.append((.30 * (1 - t) ** 5 + .17 + (.02 if i % 2 else 0)) * (1 if t < .93 else .85))
    A = [limb(pts, rad, 6 if low else 9)]; c = Vector(pts[-1]); V, F, U, N, K = [], [], [], [], []; m = 12 if low else 26; sg = 3 if low else 7
    for i in range(m):
        a = i * 2.39996; up = 1 - i / m; Lh = R.uniform(3.1, 3.9); d = Vector((cos(a), 0, sin(a))); s = Vector((-sin(a), 0, cos(a))); base = len(V)
        for j in range(sg + 1):
            t = j / sg; x = Lh * t * (1 - .13 * t * (1.4 - up)); y = (1.35 * up - .25) * x - (.155 + .10 * (1 - up)) * x * x * 1.05; w = .62 * (sin(pi * min(1, t * .8 + .16)) ** .6)
            for e in (-1, 0, 1): V.append(c + d * x + s * e * w + Vector((0, y - abs(e) * w * .38, 0))); U.append((FROND[0] + FROND[2] * (.5 + e * .5), .5 - .5 * (1 - t) * .98 - .005)); q = (Vector((0, 1, 0)) + d * .35 + s * e * .5).normalized(); N.append(q); K.append(.62 + .38 * up)
        for j in range(sg):
            for e in (0, 1): q = base + j * 3 + e; F.append((q, q + 1, q + 4, q + 3))
    o = new('fr', V, F, 'leaf'); me = o.data; u = me.uv_layers.new(); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER')
    for i, l in enumerate(me.loops): v = l.vertex_index; u.data[i].uv = U[v]; at.data[i].color = (K[v], K[v], K[v], 1)
    me.normals_split_custom_set([N[l.vertex_index] for l in me.loops]); A.append(o)
    if not low: A += [ball(.13, 'wood', c + Vector((cos(i) * .24, -.22, sin(i) * .24)), seg=8, rings=6) for i in range(0, 7, 2)]
    return A
def rock(k):
    me = bpy.data.meshes.new('r'); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=1)
    for v in b.verts:
        p = v.co.copy(); q = p * 1.1 + Vector((k * 7.3, k * 3.1, 0)); f = 1 + .55 * noise.noise(q * .9) + .25 * noise.noise(q * 2.1) + .09 * noise.noise(q * 5); c = noise.cell_vector(q * 1.4); f += .12 * c.x; v.co = Vector((p.x * f * 1.25, max(-.45, p.y * f * .8), p.z * f))
    b.to_mesh(me); b.free(); me.materials.append(bmat('rock')); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(o); mod(o, 'DECIMATE', ratio=.17); apply(o); return [shade(o, 48)]
def house(w, d, h, storeys, kind, lo=False):
    A = []; rb = globals()['rbox']; rbox = (lambda *a, **k: rb(*[(0 if i == 4 else v) for i, v in enumerate(a[:5])], **k)) if True else rb; body = fixn(new('h', [(x * w / 2, y, z * d / 2) for x in (-1, 1) for y in (-2.5, h) for z in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], ['wall'], smooth=False)); mod(body, 'BEVEL', width=.06, segments=2); apply(body)
    sh = h / storeys
    for face in range(4):                                                                     # windows are really cut into the walls
        W = w if face % 2 == 0 else d; D = d if face % 2 == 0 else w; n = max(2, int(W / 2.5)); rot = Euler((0, face * pi / 2, 0)).to_matrix(); place = lambda o: A.append(move(o, rot=(0, face * pi / 2, 0)))
        for f in range(storeys):
            for i in range(n):
                x = (i + .5) / n * W - W / 2; door = f == 0 and face == 0 and i == n // 2; ww, wh = (1.1, 2.15) if door else (.95, 1.35 if f else 1.25); y = 1.05 if door else f * sh + sh * .56
                c = rbox(ww, wh, .7, 'stone', 0, loc=(x, y, D / 2)); cut(body, fixn(move(c, rot=(0, face * pi / 2, 0)))); 
                place(rbox(ww, wh, .04, 'wood' if door else ('lit' if (i * 7 + f * 3 + face) % 5 == 0 else 'pane'), 0, loc=(x, y, D / 2 - .24)))
                if lo: continue
                if not door:
                    place(rbox(.06, wh, .06, 'white', 0, loc=(x, y, D / 2 - .2))); place(rbox(ww, .06, .06, 'white', 0, loc=(x, y + .12, D / 2 - .2))); place(rbox(ww + .3, .09, .22, 'stone', .02, 1, loc=(x, y - wh / 2 - .05, D / 2 + .05)))
                    for s in (-1, 1): place(rbox(ww * .5, wh, .05, 'shutter', .012, 1, loc=(x + s * (ww * .76), y, D / 2 + .045)))
                else: place(rbox(ww + .5, .14, .6, 'stone', .03, 1, loc=(x, y + wh / 2 + .14, D / 2 + .2)))
                if f == storeys - 1 and face == 0 and storeys > 1 and i % 2 == 0:
                    place(rbox(1.9, .12, .85, 'stone', .02, 1, loc=(x, y - wh / 2 - .1, D / 2 + .42))); place(rbox(1.9, .05, .05, 'iron', 0, loc=(x, y - wh / 2 + .85, D / 2 + .80)))
                    for q in range(5): place(rbox(.03, .9, .03, 'iron', 0, loc=(x - .93 + q * .465, y - wh / 2 + .4, D / 2 + .80)))
    fixn(body); [setattr(p, 'use_smooth', False) for p in body.data.polygons]; A.append(body)
    ov = .5; X, Z = w / 2 + ov, d / 2 + ov; rh = min(w, d) * .27; rd = max(0, X - Z) if kind else 0; rz = 0 if kind else 0
    if kind == 2: V = [(-X, h, -Z), (X, h, -Z), (X, h, Z), (-X, h, Z), (-X, h + rh * 1.15, 0), (X, h + rh * 1.15, 0)]; F = [(0, 1, 5, 4), (2, 3, 4, 5)]
    else: rl = max(.05, X - Z); V = [(-X, h, -Z), (X, h, -Z), (X, h, Z), (-X, h, Z), (-rl, h + rh * 1.2, 0), (rl, h + rh * 1.2, 0)]; F = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]
    r = new('roof', V, F, 'roof', smooth=False); 
    if sum(p.normal.y for p in r.data.polygons) < 0: r.data.flip_normals()
    u = r.data.uv_layers.new()
    for p in r.data.polygons:
        n = p.normal; along = Vector((0, 1, 0)).cross(n).normalized(); up = n.cross(along)
        for li in p.loop_indices: v = r.data.vertices[r.data.loops[li].vertex_index].co; u.data[li].uv = (v.dot(along) / 2.4, v.dot(up) / 2.4)
    mod(r, 'SOLIDIFY', thickness=.16, offset=-1); apply(r); A.append(r)
    if kind == 2:
        for s in (-1, 1): A.append(fixn(new('g', [(s * w / 2, h - .02, -d / 2), (s * w / 2, h - .02, d / 2), (s * w / 2, h + rh * .98, 0), (s * (w / 2 - .2), h - .02, -d / 2), (s * (w / 2 - .2), h - .02, d / 2), (s * (w / 2 - .2), h + rh * .98, 0)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], 'wall', smooth=False)))
    ridge = [V[4], V[5]]; A.append(tube(ridge, .13, 'roof', 7)); A += [tube([V[i], V[j]], .11, 'roof', 6) for i, j in ((0, 4), (3, 4), (1, 5), (2, 5))] if kind != 2 else []
    A.append(rbox(.75, 2.0, .6, 'wall', .04, 1, loc=(w * .24, h + rh * .9, d * .12))); A.append(rbox(.95, .14, .8, 'stone', .03, 1, loc=(w * .24, h + rh * .9 + 1.05, d * .12))); A += [lathe([(0, .13), (.32, .10), (.32, .07), (.05, .07)], 9, 'red', 'y', loc=(w * .24 + s * .2, h + rh * .9 + 1.1, d * .12)) for s in (-1, 1)]
    return A
def pylon():                                                                                # tall tower with leaning, tapered legs; road level is y = 0
    A = []
    for s in (-1, 1):
        def leg(y0, x0, y1, x1, a, b): return rbox(2, 2, 2, 'concrete', .28, 3, taper=lambda x, y, z: (L(x0, x1, (y + 1) / 2) + x * (a if y < 0 else b) / 2, y0 if y < 0 else y1, z * (3.6 if y < 0 else 2.8) / 2))
        L = lambda p, q, t: p + (q - p) * t
        A += [leg(-30, s * 11.5, -3.2, s * 15.4, 3.4, 2.6), leg(-3.2, s * 15.4, 19, s * 14.2, 2.6, 2.3), leg(19, s * 14.2, 50, s * 3.4, 2.3, 2.0)]; A.append(rbox(3.0, .5, 3.9, 'concrete', .12, 2, loc=(s * 15.4, -3.2, 0))); A.append(rbox(2.7, .45, 3.6, 'concrete', .12, 2, loc=(s * 14.2, 19, 0)))
        for i in range(9): y = 27 + i * 2.6; x = s * (14.2 - (y - 19) / 31 * 10.8); A += [rbox(1.0, .55, .34, 'red', .06, 1, loc=(x, y, z * 1.55), rot=(z * -.5, 0, 0)) for z in (-1, 1)]
        A.append(rbox(.5, 45, .16, 'galv', 0, loc=(s * 13.0, -8, 1.75))) if 0 else None
    A += [rbox(28.6, 2.4, 2.6, 'concrete', .25, 3, loc=(0, -4.6, 0)), rbox(26.6, 1.9, 2.2, 'concrete', .25, 3, loc=(0, 18.6, 0)), rbox(7.6, 5.5, 3.0, 'concrete', .3, 3, loc=(0, 51.8, 0)), rbox(8.2, .7, 3.6, 'red', .12, 2, loc=(0, 54.6, 0)), rbox(5, 1.5, 2.2, 'concrete', .2, 2, loc=(0, 55.6, 0)), lathe([(0, .3), (.7, .3), (.9, .15), (.9, .001)], 12, 'red', 'y', loc=(0, 56.3, 0)), rbox(30, 5, 9, 'concrete', .6, 3, loc=(0, -29, 0))]
    return A
def arch():                                                                                 # steel tied arch, 150 m span, road level y = 0; bent along the road in the game
    A = []; S = 75; Y = lambda z: -13 + 41 * (1 - (z / S) ** 2); X = 14.6; lean = lambda z: X - max(0, Y(z)) * .16; n = 30; zs = [-S + 2 * S * i / n for i in range(n + 1)]
    for s in (-1, 1):
        V, F = [], []
        for z in zs: x, y = lean(z), Y(z); h = 1.0 + .5 * (z / S) ** 2; V += [(s * (x + a * .62), y + b * h, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        F = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n) for j in range(4)] + [(0, 1, 2, 3), (n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3)]; o = fixn(new('rib', V, F, 'red', smooth=False)); mod(o, 'BEVEL', width=.09, segments=1, limit_method='ANGLE', angle_limit=.9); apply(o); A.append(o)
        for i in range(1, n):
            z = zs[i]
            A.append(rbox(1.42, 2.3 + (z / S) ** 2, .14, 'red', .02, 1, loc=(s * lean(z), Y(z), z)))
            if Y(z) > 3: A.append(tube([(s * 14.1, -.6, z), (s * lean(z), Y(z) - .9, z)], .075, 'cable', 5)); A.append(rbox(.5, .7, .3, 'red', .04, 1, loc=(s * 14.1, -.2, z)))
        for e in (-1, 1): A.append(rbox(6, 9, 9, 'concrete', .5, 3, loc=(s * 15, -16.5, e * (S + .5)))); A.append(rbox(4, 4, 4, 'concrete', .4, 2, loc=(s * 15, -11.6, e * (S - .8))))
    P = [i for i in range(n + 1) if Y(zs[i]) > 12.5]
    for a, b in zip(P, P[1:]):
        xa, xb, ya, yb, za, zb = lean(zs[a]), lean(zs[b]), Y(zs[a]), Y(zs[b]), zs[a], zs[b]; A.append(tube([(-xa, ya, za), (xa, ya, za)], .30, 'red', 8)); A.append(tube([(-xa, ya, za), (xb, yb, zb)], .17, 'red', 6)); A.append(tube([(xa, ya, za), (-xb, yb, zb)], .17, 'red', 6))
    A.append(tube([(-lean(zs[P[-1]]), Y(zs[P[-1]]), zs[P[-1]]), (lean(zs[P[-1]]), Y(zs[P[-1]]), zs[P[-1]])], .30, 'red', 8)); return A
def deck():                                                                                 # 10 m of bridge deck: box girder, ribs, fascia and truss
    A = [rbox(17, 1.7, 10.02, 'concrete', 0, loc=(0, -2.1, 0), taper=lambda x, y, z: (x * (1 if y > 0 else .55), y, z))]; Z = 5.01
    for s in (-1, 1):
        A += [rbox(.35, 1.15, 2 * Z, 'white', .05, 1, loc=(s * 13.75, -.62, 0)), rbox(.62, .13, 2 * Z, 'galv', .03, 1, loc=(s * 13.75, .02, 0)), rbox(5.6, .3, 2 * Z, 'concrete', 0, loc=(s * 11, -.98, 0))]
        for z in (-2.5, 2.5): o = rbox(5.4, 1.2, .28, 'concrete', .03, 1, loc=(s * 11, -1.5, z), taper=None); A.append(o)
        A += [tube([(s * 13.6, -1.1, a), (s * 8.4, -2.7, b)], .1, 'galv', 6) for a, b in ((-Z, -2.5), (0, -2.5), (0, 2.5), (Z, 2.5))]
        A += [rbox(.09, 1.25, .13, 'galv', .02, 1, loc=(s * 13.75, .65, z)) for z in (-4.4, -1.9, .6, 3.1)] + [tube([(s * 13.75, y, -Z), (s * 13.75, y, Z)], r, 'galv', 6) for y, r in ((1.27, .055), (.95, .03), (.65, .03), (.35, .03))]
    return A
def lampost():
    return [lathe([(0, .24), (.08, .24), (.12, .17), (.9, .13), (1.0, .10)], 12, 'iron', 'y'), tube([(0, 1, 0), (0, 5, 0), (0, 7.4, 0), (.25, 8.1, 0), (.9, 8.45, 0), (1.9, 8.55, 0)], [.095, .08, .065, .06, .055, .05], 'iron', 9), rbox(.95, .11, .34, 'iron', .05, 3, loc=(2.2, 8.56, 0)), rbox(.7, .03, .24, 'lamp', .01, 1, loc=(2.2, 8.495, 0)), rbox(.2, .5, .06, 'galv', .01, 1, loc=(.12, 1.4, 0))]
def post(): return [rbox(.055, 1.15, .13, 'galv', .012, 1, loc=(0, .32, 0)), rbox(.13, .20, .10, 'galv', .015, 1, loc=(-.085, .62, 0)), lathe([(0, .02), (.015, .02), (.02, .001)], 6, 'galv', loc=(-.17, .62, 0), rot=(0, pi, 0))]
def boat():
    st = [(4.6, .06, 1.25, 1.35), (3.4, .75, .95, 1.2), (1.6, 1.35, .75, 1.05), (-.6, 1.5, .7, 1.0), (-2.8, 1.35, .75, 1.0), (-4.0, 1.1, .85, 1.05)]; V, F = [], []
    for z, w, b, t in st: V += [(-w, t, z), (-w * .8, .15, z), (0, -.55 + (1 - b) * .2, z), (w * .8, .15, z), (w, t, z)]
    F = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(5) for j in range(4)] + [(25, 26, 27, 28, 29)] + [(i * 5, i * 5 + 4, i * 5 + 9, i * 5 + 5) for i in range(5)]; h = fixn(new('hull', V, F, 'white')); shade(h, 40)
    return [h, tube([(0, .9, .6), (0, 12, .4)], [.09, .05], 'wood', 6), tube([(0, 1.9, .5), (0, 1.8, -3.8)], .06, 'wood', 5), rbox(1.6, .6, 2.6, 'white', .15, 3, loc=(0, 1.3, -1.2)), rbox(1.64, .22, 1.6, 'pane', .05, 1, loc=(0, 1.38, -1.0)), rbox(2.7, .06, .1, 'red', 0, loc=(0, .85, -4.0))]
ALL = {'pine': (pine, 6, 1), 'pineL': (lambda: pine(True), 6, 1), 'cypress': (cypress, 5, 1), 'cypressL': (lambda: cypress(True), 5, 1), 'bush': (bush, 2, 1), 'palm': (palm, 4, 1), 'palmL': (lambda: palm(True), 4, 1), 'rock0': (lambda: rock(0), 1.5, 1.6), 'rock1': (lambda: rock(1), 1.5, 1.6), 'rock2': (lambda: rock(2), 1.5, 1.6),
 'house0': (lambda: house(9, 7.5, 6.2, 2, 1), 2.5, 2.6), 'house1': (lambda: house(7.5, 7.5, 9.0, 3, 1), 2.5, 2.6), 'house2': (lambda: house(11, 7, 3.6, 1, 2), 2.5, 2.6), 'house0L': (lambda: house(9, 7.5, 6.2, 2, 1, True), 2.5, 2.6), 'house1L': (lambda: house(7.5, 7.5, 9.0, 3, 1, True), 2.5, 2.6), 'house2L': (lambda: house(11, 7, 3.6, 1, 2, True), 2.5, 2.6), 'pylon': (pylon, 8, 7), 'arch': (arch, 5, 7), 'deck': (deck, 2, 7), 'lamp': (lampost, .5, 1), 'post': (post, .3, 1), 'boat': (boat, 2, 1)}
if __name__ == '__main__':
    import sys
    pos = {'pine': (0, 0, 0), 'cypress': (6, 0, 0), 'palm': (-6, 0, 0), 'bush': (3.4, 0, 3), 'rock0': (-3, 0, 4), 'rock1': (0, 0, 4.5), 'house0': (18, 0, 0), 'house1': (28, 0, -2), 'house2': (-18, 0, 0), 'lamp': (9, 0, 4), 'boat': (-28, 1, 0)}
    if sys.argv[1] == 'yard':
        for k, p in pos.items():
            for o in ALL[k][0](): move(o, p)
        shot('r-yard.png', (0, 7, 44), (0, 4, 0), lens=33, res=(1500, 560))
    else:
        for o in arch(): pass
        for i in range(-9, 10):
            for o in deck(): move(o, (0, 0, i * 10))
        for o in pylon(): move(o, (0, 0, 100))
        shot('r-bridge.png', (95, 18, 150), (0, 8, 20), lens=30, res=(1200, 640), ground=False)
