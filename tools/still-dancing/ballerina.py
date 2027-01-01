"""Turn a Microsoft Rocketbox avatar (MIT licence) into the ballerina.
blender --background --factory-startup --python ballerina.py -- <folder with Female_Adult_17_facial.fbx> <work folder>

Takes away the hair cards and bracelet, slims the jeans into legs, gives her soft ballet hands, rounds the whole
body (one smooth subdivision) and writes mesh.npz. ballerina_pack.py then paints the clothes and packs it for the app.
"""
import bpy, bmesh, sys, os, math
import numpy as np
SRC, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, 'Female_Adult_17_facial.fbx'), use_anim=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); ob = next(o for o in bpy.data.objects if o.type == 'MESH'); me = ob.data
W = np.array(ob.matrix_world); A = arm.matrix_world
keys = me.shape_keys.key_blocks; find = lambda *w: next(k for k in keys if all(x.lower() in k.name.lower() for x in w))
def coords(k):
    a = np.empty(len(me.vertices) * 3); k.data.foreach_get('co', a); return a.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
base = coords(keys[0]); blink = sum(coords(find('AK_', n)) - base for n in ('EyeBlinkLeft', 'EyeBlinkRight'))
smile = sum(coords(find('AK_', n)) - base for n in ('MouthSmileLeft', 'MouthSmileRight')) + .35 * sum(coords(find('AK_', n)) - base for n in ('CheekSquintLeft', 'CheekSquintRight'))
print('blink', abs(blink).max(), 'smile', abs(smile).max())
head = {b.name.replace('Bip01 ', ''): np.array(A @ b.head_local) for b in arm.data.bones}
names = [g.name.replace('Bip01 ', '') for g in ob.vertex_groups]; w = np.zeros((len(base), len(names)))
for v in me.vertices:
    for g in v.groups: w[v.index, g.group] = g.weight
w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
parent = {b.name.replace('Bip01 ', ''): b.parent.name.replace('Bip01 ', '') if b.parent else None for b in arm.data.bones}
unit = lambda v: v / max(np.linalg.norm(v), 1e-9)


def turn(a, b):
    """Shortest rotation that brings direction a onto b."""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


# ---- soft ballet hands: middle finger and thumb close, first and little finger longer
p = base.copy()
for s in 'LR':
    H = head[f'{s} Hand']; f0 = [head[f'{s} Finger{i}'] for i in range(5)]; along = unit(f0[2] - H); across = unit(f0[1] - f0[4]); across = unit(across - along * (across @ along)); palm = np.cross(along, across)
    tips = np.mean([head[f'{s} Finger{i}2'] - f0[i] for i in (1, 2, 3, 4)], 0); palm *= np.sign(tips @ palm); M = {}
    for i, (bend, side) in {1: ((-4, 8, 14), 5), 2: ((16, 34, 46), 0), 3: ((12, 28, 40), -3), 4: ((0, 14, 24), -9)}.items():
        n = [f'{s} Finger{i}', f'{s} Finger{i}1', f'{s} Finger{i}2']; h = [head[x] for x in n]; h.append(h[2] + (h[2] - h[1]) * .8); at = h[0]
        out = unit(along * math.cos(math.radians(side)) + across * math.sin(math.radians(side)))
        for k in range(3):
            a = math.radians(bend[k]); R = turn(h[k + 1] - h[k], out * math.cos(a) + palm * math.sin(a)); M[n[k]] = (R, h[k], at); at = at + R @ (h[k + 1] - h[k])
    n = [f'{s} Finger0', f'{s} Finger01', f'{s} Finger02']; h = [head[x] for x in n]; h.append(h[2] + (h[2] - h[1]) * .8); at = h[0]
    for k in range(3):
        R = turn(h[k + 1] - h[k], unit(h[k + 1] - h[k]) * .62 + along * .42 + palm * .16); M[n[k]] = (R, h[k], at); at = at + R @ (h[k + 1] - h[k])
    move = np.zeros_like(p)
    for b, (R, o, at) in M.items():
        j = names.index(b); move += w[:, j:j + 1] * ((base - o) @ R.T + at - base)
    p += move

# ---- legs instead of jeans
uvl = me.uv_layers[0].data; mats = [('head' if 'head' in m.name else 'body' if 'body' in m.name else 'hair') for m in me.materials]
leg = {s: sum(w[:, names.index(f'{s} {b}')] for b in ('Thigh', 'Calf', 'Foot', 'Toe0')) for s in 'LR'}
# height: radius, how much the calf or thigh bulges to the back
PROF = np.array([[.02, .030, 0], [.085, .032, 0], [.115, .0325, .001], [.16, .034, .003], [.22, .040, .008], [.28, .0475, .013], [.33, .0505, .014], [.38, .049, .010], [.44, .0475, .003], [.50, .0505, -.003], [.56, .0555, 0], [.64, .064, .002], [.72, .073, .004], [.80, .081, .006]])
for s in 'LR':
    hip, knee, ank = (head[f'{s} {b}'] for b in ('Thigh', 'Calf', 'Foot')); z = p[:, 2]
    ax = np.where((z > knee[2])[:, None], knee + (hip - knee) * ((z - knee[2]) / (hip[2] - knee[2]))[:, None], ank + (knee - ank) * ((z - ank[2]) / (knee[2] - ank[2]))[:, None]); ax[:, 1] += np.interp(z, PROF[:, 0], PROF[:, 2])
    d = (p - ax)[:, :2]; r = np.hypot(*d.T); R = np.interp(z, PROF[:, 0], PROF[:, 1]); R = R * (1 + .05 * np.cos(np.arctan2(d[:, 0], -d[:, 1]) * 2))
    k = np.clip((.80 - z) / .14, 0, 1); k = k * k * (3 - 2 * k) * (leg[s] > .5) * (z > .055)
    p[:, :2] = np.where((k > 0)[:, None], ax[:, :2] + d * ((R / np.maximum(r, 1e-4)) * k + 1 - k)[:, None], p[:, :2])
# the loose shirt hem and hips are drawn in, so they stay under the skirt
z = p[:, 2]; k = np.clip((z - .80) / .05, 0, 1) * np.clip((1.10 - z) / .04, 0, 1); body = sum(w[:, names.index(n)] for n in names if 'Arm' in n or 'Hand' in n or 'Finger' in n or 'Forearm' in n) < .2
a, b, c = (np.interp(z, [.82, .90, .98, 1.06, 1.1], v) for v in ([.150, .146, .136, .123, .122], [.088, .088, .085, .082, .084], [.018, .020, .018, .010, .008]))
q = np.c_[p[:, 0] / a, (p[:, 1] - c) / b]; r = np.maximum(np.hypot(*q.T), 1); f = np.where(body, 1 + (1 / r - 1) * k, 1); p[:, 0] *= f; p[:, 1] = c + (p[:, 1] - c) * f
LOW = .062                                      # the trouser hem ends here; what is below is foot and shoe

# ---- leave out the hair cards and the bracelet, join body and keys into plain meshes, then round them
keep = []
for f in me.polygons:
    u = np.mean([uvl[i].uv[:] for i in f.loop_indices], 0); m = mats[f.material_index]
    if m == 'hair' or (m == 'body' and .33 < u[0] < .54 and .02 < u[1] < .135): continue
    keep.append(f)
res = {}
for tag, c in dict(base=p, blink=p + blink, smile=p + smile).items():
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('uv'); dv = bm.verts.layers.deform.verify(); vs = [bm.verts.new(v) for v in c]; bm.verts.ensure_lookup_table()
    for i, v in enumerate(vs):
        for j in np.nonzero(w[i] > 1e-4)[0]: v[dv][int(j)] = float(w[i, j])
    for f in keep:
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
print('verts', {k: len(v) for k, v in res.items()}, 'tris', len(tri))
np.savez(os.path.join(OUT, 'mesh.npz'), pos=res['base'], blink=res['blink'] - res['base'], smile=res['smile'] - res['base'], w=ww, names=np.array(names), tri=tri, uv=tuv, mat=tm, bones=np.array(list(head)), heads=np.array(list(head.values())), low=LOW)
print('BALLERINA DONE')
