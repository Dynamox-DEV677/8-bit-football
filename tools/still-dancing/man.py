"""Turn a Microsoft Rocketbox avatar (MIT licence) into the male dancer.
blender --background --factory-startup --python man.py -- <folder with Sports_Male_01_facial.fbx> <work folder>

Gives him soft dancer's hands, longer legs, a loose top and smooth slippers,
rounds the whole body (one smooth subdivision), dresses him in straight trousers and a hanging shirt hem, and writes mesh.npz. man_pack.py then paints the clothes and packs him.
"""
import bpy, bmesh, sys, os, math
import numpy as np
SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, 'Sports_Male_01_facial.fbx'), use_anim=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ob = next(o for o in bpy.data.objects if o.type == 'MESH'); me = ob.data
W = np.array(ob.matrix_world); A = arm.matrix_world
keys = me.shape_keys.key_blocks; find = lambda *w: next(k for k in keys if all(x.lower() in k.name.lower() for x in w))
def coords(k):
    a = np.empty(len(me.vertices) * 3); k.data.foreach_get('co', a); return a.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
base = coords(keys[0]); blink = sum(coords(find('AK_', n)) - base for n in ('EyeBlinkLeft', 'EyeBlinkRight'))
smile = sum(coords(find('AK_', n)) - base for n in ('MouthSmileLeft', 'MouthSmileRight')) + .35 * sum(coords(find('AK_', n)) - base for n in ('CheekSquintLeft', 'CheekSquintRight'))
head = {b.name.replace('Bip01 ', ''): np.array(A @ b.head_local) for b in arm.data.bones}
names = [g.name.replace('Bip01 ', '') for g in ob.vertex_groups]; w = np.zeros((len(base), len(names)))
for v in me.vertices:
    for g in v.groups: w[v.index, g.group] = g.weight
w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
unit = lambda v: v / max(np.linalg.norm(v), 1e-9); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
part = lambda *k: sum(w[:, j] for j, n in enumerate(names) if any(x in n for x in k))


def turn(a, b):
    """Shortest rotation that brings direction a onto b."""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


# ---- relaxed dancer's hands, a little straighter than hers
p = base.copy()
for s in 'LR':
    H = head[f'{s} Hand']; f0 = [head[f'{s} Finger{i}'] for i in range(5)]; along = unit(f0[2] - H); across = unit(f0[1] - f0[4]); across = unit(across - along * (across @ along)); palm = np.cross(along, across)
    tips = np.mean([head[f'{s} Finger{i}2'] - f0[i] for i in (1, 2, 3, 4)], 0); palm *= np.sign(tips @ palm); M = {}
    for i, (bend, side) in {1: ((0, 10, 14), 4), 2: ((9, 22, 30), 0), 3: ((9, 22, 30), -3), 4: ((4, 14, 20), -8)}.items():
        n = [f'{s} Finger{i}', f'{s} Finger{i}1', f'{s} Finger{i}2']; h = [head[x] for x in n]; h.append(h[2] + (h[2] - h[1]) * .8); at = h[0]
        out = unit(along * math.cos(math.radians(side)) + across * math.sin(math.radians(side)))
        for k in range(3):
            a = math.radians(bend[k]); R = turn(h[k + 1] - h[k], out * math.cos(a) + palm * math.sin(a)); M[n[k]] = (R, h[k], at); at = at + R @ (h[k + 1] - h[k])
    n = [f'{s} Finger0', f'{s} Finger01', f'{s} Finger02']; h = [head[x] for x in n]; h.append(h[2] + (h[2] - h[1]) * .8); at = h[0]
    for k in range(3):
        R = turn(h[k + 1] - h[k], unit(h[k + 1] - h[k]) * .7 + along * .36 + palm * .12); M[n[k]] = (R, h[k], at); at = at + R @ (h[k + 1] - h[k])
    move = np.zeros_like(p)
    for b, (R, o, at) in M.items():
        j = names.index(b); move += w[:, j:j + 1] * ((base - o) @ R.T + at - base)
    p += move

# ---- what touches what, for smoothing and for pushing outwards
E = np.array([e.vertices[:] for e in me.edges]); F = [f.vertices[:] for f in me.polygons]
_, twin = np.unique(np.round(base * 1e5).astype(int), axis=0, return_inverse=True); twin = twin.ravel(); nt = twin.max() + 1     # points split only for the picture
def join(a): c = np.zeros((nt, a.shape[1])); k = np.zeros(nt); np.add.at(c, twin, a); np.add.at(k, twin, 1); return (c / k[:, None])[twin]
def smooth(q, k, n, amount=.6):
    e = twin[E]; k = k[:, None]
    for _ in range(n):
        a = np.zeros((nt, 3)); c = np.zeros(nt); one = np.zeros((nt, 3)); one[twin] = q
        for i, j in ((0, 1), (1, 0)): np.add.at(a, e[:, i], one[e[:, j]]); np.add.at(c, e[:, i], 1)
        q = q + ((a / np.maximum(c, 1)[:, None])[twin] - q) * k * amount
    return q
def normals(q):
    n = np.zeros((nt, 3))
    for f in F:
        for i in range(1, len(f) - 1):
            c = np.cross(q[f[i]] - q[f[0]], q[f[i + 1]] - q[f[0]]); n[twin[f[0]]] += c; n[twin[f[i]]] += c; n[twin[f[i + 1]]] += c
    return (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12))[twin]


legs = part('Thigh', 'Calf', 'Foot', 'Toe'); hands = part('Arm', 'Hand', 'Finger', 'Forearm'); z = p[:, 2]
# slippers: the toes melt into one smooth shoe
toes = ss(.085, .05, z) * (part('Foot', 'Toe') > .5) * ss(-.03, -.09, p[:, 1]); q = smooth(p, toes, 14); q[:, 2] = np.maximum(q[:, 2], .002); N = normals(q)
p = q + N * (.0035 * ss(.10, .07, z) * (part('Foot', 'Toe') > .5))[:, None]; p[:, 2] = np.maximum(p[:, 2], .0)
# a simple seat under the cloth
def oval(q, z, k, X, Y, C, tab):
    """Pull a slice of the body onto a plain oval, so cloth hangs there instead of following the skin."""
    a, b, c = (np.interp(z, tab, v) for v in (X, Y, C)); u = np.c_[q[:, 0] / a, (q[:, 1] - c) / b]; r = np.maximum(np.hypot(*u.T), 1e-3); f = 1 + (1 / r - 1) * k
    q = q.copy(); q[:, 0] *= f; q[:, 1] = c + (q[:, 1] - c) * f; return q
nohand = hands < .2
z = p[:, 2]; seat = ss(.78, .86, z) * ss(1.06, 1.0, z) * nohand; p = smooth(p, ss(.66, .78, z) * ss(1.02, .96, z) * nohand, 10, .6); p = oval(p, p[:, 2], seat * .9, [.150, .152, .152, .146], [.104, .106, .104, .098], [.004, .006, .006, .004], [.80, .88, .96, 1.04])
# a loose top that hangs over the trousers; sleeves with a little air
z = p[:, 2]; up = part('UpperArm') > .5; aL = abs(p[:, 0]); trunk = nohand * ss(1.34, 1.22, z) * ss(.825, .85, z); top = ss(1.0, 1.1, z) * ss(1.53, 1.48, z) * (part('Forearm', 'Hand', 'Finger', 'Head', 'Neck') < .4) * np.where(up, ss(.335, .32, aL), 1)
p = smooth(p, top, 4, .5); p += normals(p) * (.006 * top + .008 * top * np.where(up, ss(.22, .31, aL), 0))[:, None]
p = oval(p, p[:, 2], trunk * .85, [.162, .162, .155, .153, .167], [.116, .115, .108, .107, .120], [.004, .004, .004, .006, .010], [.84, .93, 1.06, 1.16, 1.28])
# the cloth between the legs follows both of them softly, so nothing tears when one leg goes up
z = p[:, 2]; k = (ss(.70, .78, z) * ss(1.06, .96, z) * nohand * .8)[:, None]; e = twin[E]
for _ in range(14):
    a = np.zeros((nt, w.shape[1])); c = np.zeros(nt); one = np.zeros_like(a); one[twin] = w
    for i, j in ((0, 1), (1, 0)): np.add.at(a, e[:, i], one[e[:, j]]); np.add.at(c, e[:, i], 1)
    w = w + ((a / np.maximum(c, 1)[:, None])[twin] - w) * k
k = .5 * ss(.80, .845, z) * ss(1.08, .98, z) * nohand; w *= (1 - k)[:, None]; w[:, names.index('Pelvis')] += k          # the hem of the top hangs from his hips, not from his legs
w /= w.sum(1, keepdims=True)
# longer legs
LONG = .03; lift = lambda z: LONG * np.clip((z - .10) / (.895 - .10), 0, 1); p[:, 2] += lift(p[:, 2]); head = {k: v + np.array([0, 0, lift(v[2])]) for k, v in head.items()}

# ---- join body and keys into plain meshes, then round them
uvl = me.uv_layers[0].data; mats = ['head' if 'head' in m.name else 'body' for m in me.materials]; res = {}
for tag, c in dict(base=p, blink=p + blink, smile=p + smile).items():
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('uv'); dv = bm.verts.layers.deform.verify(); vs = [bm.verts.new(v) for v in c]; bm.verts.ensure_lookup_table()
    for i, v in enumerate(vs):
        for j in np.nonzero(w[i] > 1e-4)[0]: v[dv][int(j)] = float(w[i, j])
    for f in me.polygons:
        try: g = bm.faces.new([vs[i] for i in f.vertices])
        except ValueError: continue
        g.smooth = True; g.material_index = 1 if mats[f.material_index] == 'head' else 0
        for l, i in zip(g.loops, f.loop_indices): l[uv].uv = uvl[i].uv
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update()
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=1., smooth_falloff='LINEAR'); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
    res[tag] = np.array([v.co[:] for v in bm.verts])
    if tag == 'base':
        ww = np.zeros((len(bm.verts), len(names)), 'f')
        for v in bm.verts:
            for j, x in v[dv].items(): ww[v.index, j] = x
        tri = np.array([[l.vert.index for l in f.loops] for f in bm.faces]); tuv = np.array([[l[uv].uv[:] for l in f.loops] for f in bm.faces]); tm = np.array([f.material_index for f in bm.faces])
    bm.free()

# ---- clothes that hang: two straight trouser legs, gathered at the ankle, and the hem of the top over them
pos = res['base']; z = pos[:, 2]; tri0 = tri; keep = ~((z[tri] > .175) & (z[tri] < .72)).all(1); tri, tuv, tm = tri[keep], tuv[keep], tm[keep]     # skin that nobody can see
G = 256; busy = np.zeros((G, G), bool)                                                          # free places in the picture of the body
for u in tuv[tm == 0]: a, b = np.floor(u.min(0) * G).astype(int) - 1, np.ceil(u.max(0) * G).astype(int) + 2; busy[max(a[1], 0):b[1], max(a[0], 0):b[0]] = True
def room(wide, high):
    """A free rectangle for one more piece of cloth, as large as it fits."""
    S = np.zeros((G + 1, G + 1), int); S[1:, 1:] = busy.cumsum(0).cumsum(1)
    for k in np.arange(1, .15, -.05):
        W_, H_ = int(wide * k), int(high * k); free = (S[H_:, W_:] - S[:-H_, W_:] - S[H_:, :-W_] + S[:-H_, :-W_]) == 0
        if free.any(): y, x = np.argwhere(free)[0]; busy[y:y + H_, x:x + W_] = True; return np.array([x + 1, y + 1, W_ - 2, H_ - 2]) / G
    raise SystemExit('no room in the picture')
new = dict(pos=[pos], w=[ww], tri=[tri], uv=[tuv], mat=[tm]); count = len(pos)
def tube(rings, seg, weigh, box, ripple=0):
    """Cloth round a row of ovals (height, middle x, middle y, half width, half depth), from the bottom up."""
    global count
    t = np.arange(seg) / seg * 2 * np.pi; P = np.array([[(cx + rx * np.cos(a) * m, cy + ry * np.sin(a) * m, h) for a in t for m in (1 + ripple * ss(.16, .3, h) * np.sin(a * 5 + h * 9),)] for h, cx, cy, rx, ry in rings]); n = len(rings)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); i, j = i.ravel(), j.ravel(); at = lambda i, j: i * seg + j % seg; pic = lambda i, j: np.c_[box[0] + box[2] * j / seg, box[1] + box[3] * i / (n - 1)]
    T = np.r_[np.c_[at(i, j), at(i, j + 1), at(i + 1, j + 1)], np.c_[at(i, j), at(i + 1, j + 1), at(i + 1, j)]]; q = [pic(i, j), pic(i, j + 1), pic(i + 1, j + 1), pic(i + 1, j)]
    P = P.reshape(-1, 3); new['pos'].append(P); new['w'].append(weigh(P)); new['tri'].append(T + count); new['uv'].append(np.r_[np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]); new['mat'].append(np.zeros(len(T), tm.dtype)); count += len(P)
col = names.index; legbox, hembox = room(70, 90), room(40, 14)
SHAPE = np.array([[.104, .041, .045], [.112, .043, .047], [.122, .042, .046], [.130, .045, .050], [.142, .053, .060], [.160, .060, .067], [.20, .064, .071], [.33, .068, .075], [.50, .073, .081], [.65, .079, .089], [.78, .083, .094], [.86, .080, .092], [.92, .074, .086]])
for s in 'LR':
    hip, knee, ank = (head[f'{s} {b}'] for b in ('Thigh', 'Calf', 'Foot')); sg = 1 if s == 'L' else -1; hs = np.r_[SHAPE[:6, 0], np.linspace(.18, .92, 30)]; bend = [ank[2], knee[2], hip[2]]
    rings = [(h, np.interp(h, bend, [ank[0], knee[0], hip[0]]), np.interp(h, bend, [ank[1] + .006, knee[1], hip[1]]), np.interp(h, SHAPE[:, 0], SHAPE[:, 1]), np.interp(h, SHAPE[:, 0], SHAPE[:, 2])) for h in hs]
    def weigh(P, s=s, sg=sg):
        h = P[:, 2]; a = np.zeros((len(P), len(names)), 'f'); up = ss(knee[2] - .075, knee[2] + .075, h); hips = ss(.83, .96, h); foot = .4 * ss(.15, .10, h); other = .22 * ss(.045, -.01, P[:, 0] * sg) * ss(.66, .80, h)
        a[:, col(f'{s} Foot')] = foot; a[:, col(f'{s} Calf')] = (1 - up) * (1 - foot); a[:, col(f'{s} Thigh')] = up * (1 - hips) * (1 - other); a[:, col(('R' if s == 'L' else 'L') + ' Thigh')] = up * (1 - hips) * other; a[:, col('Pelvis')] = up * hips; return a
    tube(rings, 32, weigh, legbox, .018)
def weigh(P):
    """The top of the hem moves with the top; lower down it also follows the legs."""
    near = np.nonzero((z > .9) & (z < 1.1) & (ww[:, [j for j, k in enumerate(names) if any(x in k for x in ('Arm', 'Hand', 'Finger'))]].sum(1) < .05))[0]; D = ((P[:, None] - pos[near][None]) ** 2).sum(2); k = np.argsort(D, 1)[:, :8]; a = np.zeros((len(P), len(names)), 'f')
    for i in range(8): a += ww[near[k[:, i]]]
    for s in 'LR':
        for b in ('Thigh', 'Calf'): a[:, col(f'{s} {b}')] = 0
    a /= np.maximum(a.sum(1, keepdims=True), 1e-9); legs = .96 * ss(.965, .83, P[:, 2]) * (1 - .55 * np.exp(-(P[:, 0] / .04) ** 2)); left = ss(-.04, .04, P[:, 0]); a *= (1 - legs)[:, None]; a[:, col('L Thigh')] += legs * left; a[:, col('R Thigh')] += legs * (1 - left); return a
HEMZ = .775; wide = lambda h: np.interp(h, [HEMZ, .84, .90, .96, 1.0], [.1845, .1805, .1745, .1675, .1605]); deep = lambda h: np.interp(h, [HEMZ, .84, .90, .96, 1.0], [.141, .137, .131, .1225, .1135])
tube([(HEMZ + .012, 0, .004, wide(HEMZ) - .007, deep(HEMZ) - .007), (HEMZ + .001, 0, .004, wide(HEMZ) - .003, deep(HEMZ) - .003)] + [(h, 0, .004, wide(h), deep(h)) for h in np.r_[HEMZ, HEMZ + .006, np.linspace(HEMZ + .022, 1.0, 11)]], 56, weigh, hembox)
n0 = len(pos); res = {k: np.r_[v, np.concatenate(new['pos'])[n0:] - 0 * v[:1]] for k, v in res.items()}; ww, tri, tuv, tm = (np.concatenate(new[k]) for k in ('w', 'tri', 'uv', 'mat'))
used = np.unique(tri); back = np.zeros(len(ww), int); back[used] = np.arange(len(used)); tri = back[tri]; ww = ww[used]; res = {k: v[used] for k, v in res.items()}
print('verts', {k: len(v) for k, v in res.items()}, 'tris', len(tri), 'tall', res['base'][:, 2].max())
np.savez(os.path.join(OUT, 'mesh.npz'), pos=res['base'], blink=res['blink'] - res['base'], smile=res['smile'] - res['base'], w=ww, names=np.array(names), tri=tri, uv=tuv, mat=tm, hem=hembox, hemz=HEMZ, bones=np.array(list(head)), heads=np.array(list(head.values())))
print('MAN DONE')
