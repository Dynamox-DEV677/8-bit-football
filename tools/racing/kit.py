# Small modelling kit on top of Blender: subdivision, booleans, bevels, ambient occlusion and a compact exporter.
import bpy, bmesh, math, json, random, numpy as np
from math import pi, sin, cos, sqrt, exp
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree

# material -> (base colour, roughness, metalness, group). Each group becomes one draw call in the game.
MATS = {
 'paint': ('#b3120c', .3, .5, 'paint'), 'glass': ('#0b1216', .04, .2, 'glass'), 'carbon': ('#15171a', .34, .25, 'trim'), 'plastic': ('#0c0d0f', .62, .0, 'trim'), 'dark': ('#030304', .9, .0, 'trim'),
 'chrome': ('#dcdcd8', .13, 1, 'trim'), 'steel': ('#8d8f92', .32, .95, 'trim'), 'burnt': ('#7a6a78', .28, .95, 'trim'), 'leather': ('#3a2620', .6, 0, 'trim'), 'suit': ('#b3341f', .85, 0, 'trim'), 'helmet': ('#efe9dc', .2, 0, 'trim'), 'visor': ('#0a1218', .06, .6, 'trim'), 'orange': ('#ff4b2b', .4, 0, 'trim'), 'reflector': ('#8f0f0a', .25, 0, 'trim'),
 'net': ('#6d7276', .4, .7, 'net'), 'head': ('#ffffff', .2, 0, 'head'), 'tail': ('#ffffff', .2, 0, 'tail'),
 'rubber': ('#121214', .88, 0, 'wheel'), 'rim': ('#a9abad', .22, .95, 'wheel'), 'rimdark': ('#1b1c1f', .4, .7, 'wheel'), 'nut': ('#ff4b2b', .35, .3, 'wheel'), 'disc': ('#a3a19c', .35, .9, 'disc'), 'caliper': ('#ffb21f', .35, .1, 'trim'),
}
def lin(h): c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x < .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
bpy.ops.wm.read_factory_settings(use_empty=True)
_bm = {}
def bmat(n):
    if n not in _bm:
        m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; c, r, me, g = MATS[n]
        p.inputs['Base Color'].default_value = (*lin(c), 1); p.inputs['Roughness'].default_value = r; p.inputs['Metallic'].default_value = me
        if n == 'paint': p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .03
        if n == 'glass': p.inputs['Alpha'].default_value = .6
        if g in ('head', 'tail'): p.inputs['Emission Color'].default_value = (1, .95, .85, 1) if g == 'head' else (1, .06, .02, 1); p.inputs['Emission Strength'].default_value = 6
        _bm[n] = m
    return _bm[n]
class Scene:
    def __init__(s): s.objs = []
def new(name, V, F, mats, face_mats=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); mats = [mats] if isinstance(mats, str) else mats
    for m in mats: me.materials.append(bmat(m))
    if face_mats: me.polygons.foreach_set('material_index', face_mats)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def fixn(o):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); old = o.data; o.data = me; return o
def mod(o, kind, **k):
    m = o.modifiers.new(kind, kind); [setattr(m, a, b) for a, b in k.items()]; return m
def subsurf(o, n): mod(o, 'SUBSURF', levels=n, render_levels=n); return apply(o)
def cut(o, c, op='DIFFERENCE'):
    m = mod(o, 'BOOLEAN', object=c, operation=op, solver='EXACT'); 
    if hasattr(m, 'material_mode'): m.material_mode = 'TRANSFER'
    apply(o); bpy.data.objects.remove(c); return o
def move(o, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    o.data.transform(Matrix.LocRotScale(Vector(loc), Euler(rot), Vector(sc)));
    if sc[0] * sc[1] * sc[2] < 0: o.data.flip_normals()
    return o
def rbox(w, h, d, mat, r=.01, seg=2, loc=(0, 0, 0), rot=(0, 0, 0), taper=None):
    X, Y, Z = w / 2, h / 2, d / 2; V = [(x * X, y * Y, z * Z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    if taper: V = [taper(*v) for v in V]
    o = fixn(new('b', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, smooth=False))
    if r and max(w, h, d) < .6 and mat != 'paint' and len(MATS) < 32: seg = min(seg, 2)
    if r: mod(o, 'BEVEL', width=min(r, w * .45, h * .45, d * .45), segments=seg, limit_method='NONE', harden_normals=False); apply(o); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); mod(o, 'WEIGHTED_NORMAL', keep_sharp=False, weight=80); apply(o)
    return move(o, loc, rot)
def lathe(profile, n, mat, axis='x', mats=None, loc=(0, 0, 0), rot=(0, 0, 0), sharp=35):     # profile: (along axis, radius)
    V, F, M = [], [], []; k = len(profile)
    for i in range(n):
        a = 2 * pi * i / n
        for (u, r) in profile: V.append({'x': (u, cos(a) * r, sin(a) * r), 'y': (cos(a) * r, u, sin(a) * r), 'z': (cos(a) * r, sin(a) * r, u)}[axis])
    for i in range(n):
        for j in range(k - 1): F.append((i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j)); M.append(mats[j] if mats else 0)
    o = fixn(new('l', V, F, mat, M)); shade(o, sharp); return move(o, loc, rot)
def shade(o, ang=35):
    b = bmesh.new(); b.from_mesh(o.data); a = math.radians(ang)
    for e in b.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > a)
    b.to_mesh(o.data); b.free(); return o
def tube(P, r, mat, n=6, closed=False, up=None, flat=1):                                     # swept tube; r may be a list
    P = [Vector(p) for p in P]; V, F = [], []; N = len(P); ref = Vector(up) if up else None
    for i, p in enumerate(P):
        t = (P[(i + 1) % N] - P[i - 1]) if closed else (P[min(i + 1, N - 1)] - P[max(i - 1, 0)]); t.normalize()
        if ref is None: ref = Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))
        a = ref - t * ref.dot(t); a.normalize(); ref = a if up is None else ref; b = t.cross(a); R = r[i] if hasattr(r, '__len__') else r
        for j in range(n): q = 2 * pi * j / n; V.append(p + a * cos(q) * R * flat + b * sin(q) * R)
    for i in range(N if closed else N - 1):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, ((i + 1) % N) * n + (j + 1) % n, ((i + 1) % N) * n + j))
    if not closed: F += [tuple(range(n)), tuple(range((N - 1) * n, N * n))]
    return shade(fixn(new('t', V, F, mat)), 60)
def ball(r, mat, loc=(0, 0, 0), sc=(1, 1, 1), rot=(0, 0, 0), seg=20, rings=12):
    me = bpy.data.meshes.new('s'); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=rings, radius=r); b.to_mesh(me); b.free(); me.materials.append(bmat(mat)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new('s', me); bpy.context.scene.collection.objects.link(o); return move(o, loc, rot, sc)
def mirrored(o): c = bpy.data.objects.new('m', o.data.copy()); bpy.context.scene.collection.objects.link(c); return move(c, sc=(-1, 1, 1))
def bvh(o): 
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces); t = BVHTree.FromBMesh(b); b.free(); return t

# ---- turn objects into plain arrays: position, normal, colour, ao, rough/metal, uv, grouped by material group
def arrays(objs, uvfn=None):
    G = {}
    for o in objs:
        me = o.data; me.calc_loop_triangles(); nl = len(me.loops)
        co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(nl, 'i'); me.loops.foreach_get('vertex_index', vi)
        no = np.empty(nl * 3, 'f'); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); uv = np.zeros((nl, 2), 'f')
        if me.uv_layers: u = np.empty(nl * 2, 'f'); me.uv_layers.active.data.foreach_get('uv', u); uv = u.reshape(-1, 2)
        T = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', T); mi = np.empty(len(me.loop_triangles), 'i'); me.loop_triangles.foreach_get('material_index', mi); T = T.reshape(-1, 3)
        colr = None
        if me.color_attributes: a = me.color_attributes[0]; c = np.empty(len(a.data) * 4, 'f'); a.data.foreach_get('color', c); c = c.reshape(-1, 4); colr = c if a.domain == 'CORNER' else c[vi]
        for k, m in enumerate(me.materials):
            t = T[mi == k].reshape(-1); 
            if not len(t): continue
            c, r, mt, g = MATS[m.name.split('.')[0]]; c = np.tile(lin(c), (len(t), 1)) if colr is None else colr[t][:, :3] * lin(c)
            d = G.setdefault(g, {q: [] for q in ('p', 'n', 'c', 'm', 'u')}); p = co[vi[t]]; u = uv[t] if uvfn is None else uvfn(g, p, no[t], uv[t])
            d['p'].append(p); d['n'].append(no[t]); d['c'].append(c); d['m'].append(np.tile([r, mt], (len(t), 1))); d['u'].append(u)
    return {g: {q: np.concatenate(v).astype('f') for q, v in d.items()} for g, d in G.items()}
def occlusion(G, rays=40, dist=1.0, skip=('glass', 'head', 'tail'), ground=None, sky=True, extra=None):
    V, I, n = [], [], 0
    for g, d in G.items():
        if g in skip: continue
        V.append(d['p']); I.append(np.arange(len(d['p'])).reshape(-1, 3) + n); n += len(d['p'])
    if ground is not None: V.append(np.array([[-9, ground, -9], [9, ground, -9], [9, ground, 9], [-9, ground, 9]], 'f')); I.append(np.array([[0, 1, 2], [0, 2, 3]]) + n)
    t = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(I).tolist(), all_triangles=True); D = []
    for i in range(rays): z = 1 - (i + .5) / rays; r = sqrt(1 - z * z); a = i * 2.39996; D.append(Vector((cos(a) * r, sin(a) * r, sqrt(z) if 0 else z)))
    W = [d.z for d in D]; tot = sum(W)
    for g, d in G.items():
        key = np.round(np.concatenate([d['p'] * 2000, d['n'] * 12], 1)).astype('i'); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); out = np.empty(len(first), 'f')
        for k, f in enumerate(first):
            N = Vector(d['n'][f]); P = Vector(d['p'][f]) + N * .004; q = N.to_track_quat('Z', 'Y'); s = 0
            for v, w in zip(D, W):
                h = t.ray_cast(P, q @ v, dist); s += w * (1 if h[0] is None else min(1, (h[3] / dist)) ** 1.5 * .8)
            out[k] = s / tot
        d['a'] = out[inv.reshape(-1)]
    return G
def pack(name, g, d, idx, blob, uvscale=8):
    p = d['p']; lo, hi = p.min(0), p.max(0); c, s = (lo + hi) / 2, max((hi - lo).max() / 2, 1e-6); P = np.round((p - c) / s * 32767).astype('<i2'); N = np.round(d['n'] * 127).astype('i1')
    C = np.round(np.clip(np.concatenate([np.sqrt(d['c']), d['a'][:, None]], 1), 0, 1) * 255).astype('u1'); M = np.round(np.clip(d['m'], 0, 1) * 255).astype('u1'); U = np.round(np.clip(d['u'] / uvscale, -1, 1) * 32767).astype('<i2')
    rec = np.zeros(len(P), dtype=[('p', '<i2', 3), ('m', 'u1', 2), ('n', 'i1', 4), ('c', 'u1', 4), ('u', '<i2', 2)]); rec['p'] = P; rec['m'] = M; rec['n'][:, :3] = N; rec['c'] = C; rec['u'] = U
    u, inv = np.unique(rec, return_inverse=True); I = inv.reshape(-1).astype('<u4' if len(u) > 65535 else '<u2'); b1 = u.tobytes(); b2 = I.tobytes(); b2 += b'\0' * (-len(b2) % 4)
    idx.setdefault(name, {})[g] = dict(o=len(blob), v=len(u), i=len(I), b=I.itemsize, c=[round(float(x), 5) for x in c], s=round(float(s), 6), u=uvscale); blob += b1; blob += b2; return len(I) // 3

def shot(path, eye, look, res=(1000, 560), lens=50, spp=24, ground=True, sky=(.62, .66, .7)):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; g = nt.nodes.new('ShaderNodeTexGradient'); m = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); r = nt.nodes.new('ShaderNodeValToRGB'); m.inputs['Rotation'].default_value = (0, 0, pi / 2); nt.links.new(tc.outputs['Generated'], m.inputs[0]); nt.links.new(m.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); r.color_ramp.elements[0].color = (.75, .62, .5, 1); r.color_ramp.elements[1].color = (.2, .34, .5, 1); r.color_ramp.elements[1].position = .7; bg.inputs[1].default_value = .9
    L = bpy.data.lights.new('s', 'SUN'); L.energy = 4; L.angle = .03; L.color = (1, .85, .68); lo = bpy.data.objects.new('s', L); sc.collection.objects.link(lo); lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = Vector((.55, .62, .6)).to_track_quat('Z', 'Y')
    if ground: go = new('g', [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(3, 2, 1, 0)], 'plastic')
    c = bpy.data.cameras.new('c'); c.lens = lens; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); e, l = Vector(eye), Vector(look); z = (e - l).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); co.matrix_world = Matrix(((x.x, y.x, z.x, e.x), (x.y, y.y, z.y, e.y), (x.z, y.z, z.z, e.z), (0, 0, 0, 1))); sc.camera = co; import os; sc.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
    for o in (lo, co) + ((go,) if ground else ()): bpy.data.objects.remove(o)
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
