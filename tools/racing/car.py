from kit import *
import sys
L = lambda a, b, t: a + (b - a) * t
def build():
    A = []; add = lambda *o: (A.extend(o), o[-1])[1]
    def both(o): A.extend([o, mirrored(o)]); return o
    # ---- body cage: stations nose to tail (z, half width, bottom, shoulder, centre height, half width of the top)
    S = [(2.33, .56, .27, .43, .47, .36), (2.27, .80, .17, .50, .535, .52), (2.08, .935, .13, .60, .60, .60), (1.82, .985, .13, .715, .655, .64), (1.36, 1.02, .13, .80, .715, .66), (.92, .985, .13, .765, .775, .68), (.5, .935, .13, .73, .82, .72), (.05, .92, .13, .745, .84, .735), (-.42, .945, .13, .80, .86, .735), (-.86, 1.0, .13, .87, .885, .72), (-1.35, 1.045, .14, .915, .90, .70), (-1.8, 1.035, .20, .905, .915, .72), (-2.12, .985, .30, .875, .925, .74), (-2.27, .93, .36, .84, .895, .72)]
    V, F = [], []
    def ring(z, w, b, s, t, q):
        door = exp(-((z + .12) / .5) ** 2); tuck = .055 * door
        h = [(0, b), (w * .6, b), (w * .93 - tuck * .2, b + .005), (w - tuck * .35, b + .10), (w - tuck * 1.35, L(b, s, .45)), (w * .995 - tuck * .4, L(b, s, .76)), (w * .945, s - .004), (L(q, w, .42), L(s, t, .5) - .012 * (z > 1)), (q * .9, t - .004), (0, t + .018)]
        return h + [(-x, y) for x, y in h[-2:0:-1]]
    for st in S:
        r = ring(*st); n = len(r); V += [(x, y, st[0]) for x, y in r]
    for i in range(len(S) - 1):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    for e in (0, (len(S) - 1) * n):
        F.append((e, e + 1, e + n - 1)); F += [(e + j, e + j + 1, e + n - j - 1, e + n - j) for j in range(1, 8)]; F.append((e + 8, e + 9, e + 10))
    body = fixn(new('body', V, F, ['paint', 'dark', 'plastic'])); me = body.data
    cr = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); last = (len(S) - 1) * n
    for e in me.edges:
        a, b = sorted(e.vertices); ja, jb = a % n, b % n; same = ja == jb
        if same and ja in (2, n - 2): cr.data[e.index].value = .85
        elif same and ja in (6, n - 6): cr.data[e.index].value = .42
        elif same and ja in (8, n - 8): cr.data[e.index].value = .3
        elif a >= last and b >= last and abs(ja - jb) in (1, n - 1): cr.data[e.index].value = .75
        elif a < n and b < n and abs(ja - jb) in (1, n - 1): cr.data[e.index].value = .3
    fine = body.copy(); fine.data = body.data.copy(); bpy.context.scene.collection.objects.link(fine); subsurf(fine, 4); subsurf(body, 2); smooth = bvh(fine)
    for v in body.data.vertices: v.co = smooth.find_nearest(v.co)[0]
    bm = bmesh.new(); bm.from_mesh(fine.data); bpy.data.objects.remove(fine); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.ensure_lookup_table(); bm.normal_update(); tri = [([v.co.copy() for v in f.verts], [v.normal.copy() for v in f.verts]) for f in bm.faces]; bm.free()
    from mathutils.interpolate import poly_3d_calc
    def look(p, h): c, nn = tri[h[2]]; w = poly_3d_calc(c, h[0]); return (nn[0] * w[0] + nn[1] * w[1] + nn[2] * w[2]).normalized()
    _sk['fn'] = look
    def side(z, y, s=1): h = smooth.ray_cast(Vector((s * 3, y, z)), Vector((-s, 0, 0))); return h[0], h[1]
    def top(x, z): h = smooth.ray_cast(Vector((x, 3, z)), Vector((0, -1, 0))); return h[0], h[1]
    # ---- cuts: arches, intakes, lamps, tail panel, diffuser
    AR = .412
    for z in (1.35, -1.35):
        for s in (1, -1): c = lathe([(.0, .0001), (.0, AR), (.62, AR), (.62, .0001)], 56, 'dark'); move(c, (.56 if s > 0 else -.56 - .62, .368, z)); cut(body, fixn(c))
    def pocket(o): cut(body, fixn(o))
    pocket(rbox(1.02, .13, .34, 'dark', .045, 4, (0, .30, 2.25), taper=lambda x, y, z: (x * (1 if y < 0 else .82), y, z)))
    for s in (1, -1):
        pocket(rbox(.30, .17, .34, 'dark', .05, 4, (s * .735, .33, 2.13), (0, s * .5, s * -.12), taper=lambda x, y, z: (x * (1 if y < 0 else .8), y, z)))
        pocket(rbox(.24, .25, .52, 'dark', .05, 4, (s * 1.03, .55, -.70), (0, s * -.13, s * .1), taper=lambda x, y, z: (x, y * (1 if z < 0 else .35), z)))
        pocket(rbox(.40, .085, .3, 'plastic', .03, 4, (s * .72, .612, 2.02), (-.36, s * .52, s * -.05)))
        pocket(rbox(.2, .05, .42, 'dark', .02, 3, (s * .40, .72, 1.42), (.12, 0, 0)))
    pocket(rbox(1.66, .19, .16, 'plastic', .045, 4, (0, .715, -2.27)))
    pocket(rbox(1.42, .26, .5, 'dark', .05, 4, (0, .27, -2.22), taper=lambda x, y, z: (x * (1 if y < 0 else .86), y, z)))
    # keep the smooth surface normals wherever the cut body still lies on the original surface
    me = body.data; N = []; 
    for poly in me.polygons:
        paint = me.materials[poly.material_index].name.startswith('paint')
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; nn = poly.normal
            if paint:
                h = smooth.find_nearest(v)
                if h[3] < .012 and abs(h[1].dot(poly.normal)) > .8: nn = None
            N.append(nn)
    src = smoothn(body, smooth, N); me.normals_split_custom_set(src); add(body)
    # ---- arch lips, panel gaps
    for z in (1.35, -1.35):
        P = []
        for i in range(41):
            a = L(-.14, pi + .14, i / 40); h, nn = side(z + cos(a) * (AR + .004), .368 + sin(a) * (AR + .004))
            if h: P.append(h + nn * .001)
        both(tube(P, .0135, 'carbon', 6))
    def gap(P, r=.0046): both(tube([p for p in P if p], r, 'dark', 4))
    def dens(Q, k=5): return [tuple(L(a[c], b[c], i / k) for c in range(2)) for a, b in zip(Q, Q[1:]) for i in range(k)] + [Q[-1]]
    gap([side(z, y)[0] for z, y in dens([(.70, .775), (.74, .6), (.70, .36), (.60, .225), (-.42, .225), (-.60, .36), (-.66, .52), (-.60, .7), (-.52, .835)])])
    gap([top(x, z)[0] for x, z in dens([(0, .985), (.40, .97), (.60, 1.0), (.655, 1.25), (.62, 1.7), (.50, 2.06), (.30, 2.17), (0, 2.20)])])
    gap([top(x, z)[0] for x, z in dens([(.70, -1.70), (.72, -1.95), (.62, -2.13), (0, -2.16)])])
    gap([side(z, y)[0] for z, y in dens([(1.86, .70), (1.93, .55), (1.93, .3), (1.86, .16)])]); gap([side(z, y)[0] for z, y in dens([(-1.93, .88), (-1.98, .7), (-1.96, .42), (-1.88, .24)])])
    P = [side(-1.33 + cos(a) * .062, .83 + sin(a) * .0) [0] for a in (0,)]; c, nn = side(-1.02, .80)
    # ---- cabin: glass and painted pillars from one subdivided shell
    G = [(1.05, .70, .72, .755, .60), (.90, .715, .745, .835, .585), (.56, .725, .765, .985, .56), (.26, .725, .78, 1.095, .54), (.17, .725, .785, 1.115, .537), (-.2, .725, .80, 1.155, .53), (-.60, .725, .815, 1.15, .52), (-.70, .725, .82, 1.142, .517), (-1.05, .70, .84, 1.075, .50), (-1.16, .69, .85, 1.045, .49), (-1.6, .63, .88, .945, .46), (-1.8, .60, .89, .905, .44)]
    V, F, M = [], [], []
    for z, w, b, t, q in G:
        h = [(w, b - .05), (L(w, q, .42) + .018, L(b, t, .48)), (q + .042, t - .052), (q - .035, t - .004), (q * .5, t + .02), (0, t + .026)]; r = h + [(-x, y) for x, y in h[-2::-1]]; V += [(x, y, z) for x, y in r]
    k = 11
    for i in range(len(G) - 1):
        a, b = G[i][0], G[i + 1][0]; sg = (a <= .91 and b >= -.61) or (a <= -.69 and b >= -1.06); tg = (a <= 1.06 and b >= .25) or (a <= -1.04 and b >= -1.61)
        tg = tg or (a <= -.69 and b >= -1.17 and a <= -1.0)
        for j in range(k - 1): F.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)); M.append(1 if (sg if j in (0, 1, 8, 9) else tg if j in (3, 4, 5, 6) else False) else 0)
    cab = fixn(new('cab', V, F, ['paint', 'glass', 'plastic'], M)); cr = cab.data.attributes.new('crease_edge', 'FLOAT', 'EDGE')
    for e in cab.data.edges:
        a, b = sorted(e.vertices)
        if a % k == b % k and a % k in (2, 3, 7, 8): cr.data[e.index].value = .35
    subsurf(cab, 2)
    if sum(p.normal.y for p in cab.data.polygons) < 0: cab.data.flip_normals()
    # rubber seals follow every edge between glass and paint
    b = bmesh.new(); b.from_mesh(cab.data); E = [e for e in b.edges if len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index]; left = set(E); loops = []
    while left:
        e = left.pop(); ch = [e.verts[0], e.verts[1]]; grow = True
        while grow:
            grow = False
            for q in ch[-1].link_edges:
                if q in left: left.discard(q); ch.append(q.other_vert(ch[-1])); grow = True; break
        grow = True
        while grow:
            grow = False
            for q in ch[0].link_edges:
                if q in left: left.discard(q); ch.insert(0, q.other_vert(ch[0])); grow = True; break
        loops.append(([v.co.copy() for v in ch], ch[0] == ch[-1]))
    b.free()
    for P, cl in loops:
        if len(P) > 3: add(tube(P[:-1] if cl else P, .0095, 'plastic', 6, cl))
    add(cab)
    # ---- lamps
    for s in (1,):
        H = Matrix.LocRotScale(Vector((.72, .612, 2.02)), Euler((-.36, .52, -.05)), None)
        def put(o): o.data.transform(H); return both(o)
        put(rbox(.32, .009, .014, 'head', .003, 2, (-.01, .024, .05)))
        for x in (-.10, .0, .10): put(lathe([(.045, .001), (.05, .017), (.046, .02)], 20, 'head', 'z', loc=(x, -.012, .03))); put(lathe([(.02, .036), (.07, .027), (.074, .023), (.045, .021)], 22, 'chrome', 'z', loc=(x, -.012, .01)))
    tl = lambda *a, **k: add(rbox(*a, **k))
    tl(1.56, .014, .02, 'tail', .005, 2, (0, .765, -2.222)); 
    for s in (1, -1):
        tl(.36, .013, .02, 'tail', .005, 2, (s * .60, .728, -2.222)); tl(.36, .013, .02, 'tail', .005, 2, (s * .60, .692, -2.222)); tl(.013, .085, .02, 'tail', .005, 2, (s * .782, .728, -2.222))
    # ---- honeycomb panels behind the openings
    def net(w, h, loc, rot=(0, 0, 0)):
        o = new('n', [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], 'net'); u = o.data.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate([(0, 0), (w / .06, 0), (w / .06, h / .104), (0, h / .104)])]; return add(move(o, loc, rot))
    net(1.0, .14, (0, .30, 2.17)); net(1.60, .17, (0, .705, -2.205), (0, pi, 0)); net(1.36, .22, (0, .29, -2.05), (0, pi, 0))
    for s in (1, -1): net(.28, .17, (s * .72, .33, 2.05), (0, s * .5, 0)); net(.20, .20, (s * .93, .55, -.90), (0, s * .3, 0)); net(.17, .36, (s * .40, .708, 1.42), (-pi / 2 + .12, 0, 0))
    # ---- aero in carbon
    sp = [(-.80, 1.93), (-.74, 2.14), (-.5, 2.33), (0, 2.40), (.5, 2.33), (.74, 2.14), (.80, 1.93)]; m = len(sp); V = [(x, y, z) for y in (.092, .112) for x, z in sp] ; o = fixn(new('sp', V, [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], 'carbon', smooth=False)); mod(o, 'BEVEL', width=.007, segments=2); apply(o); add(o)
    both(rbox(.05, .10, 1.78, 'carbon', .018, 3, (.935, .135, 0), (0, 0, .12))); both(rbox(.012, .13, .22, 'carbon', .005, 2, (.955, .20, -.8)))
    for i, x in enumerate((.14, .40, .62)): both(rbox(.014, .16, .50, 'carbon', .005, 2, (x, .18, -2.19), taper=lambda x, y, z: (x, y if (y < 0 or z < 0) else y * .1, z)))
    add(rbox(1.40, .02, .5, 'carbon', .007, 2, (0, .245, -2.16), (.24, 0, 0)))
    both(rbox(.17, .010, .17, 'carbon', .004, 2, (.955, .40, 1.975), (.18, .5, .16))); both(rbox(.14, .010, .14, 'carbon', .004, 2, (.975, .50, 1.93), (.18, .5, .16)))
    air = [(0, 0), (.02, .022), (.09, .034), (.19, .026), (.32, .004), (.32, -.002), (.18, .006), (.08, .004), (.02, -.010)]; XS = [-.90, -.6, -.25, 0, .25, .6, .90]; k = len(air); V = [(x, 1.145 + y - .025 * (x / .9) ** 2 + u * .16, -1.90 - u + .02 * (x / .9) ** 2) for x in XS for u, y in air]; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(XS) - 1) for j in range(k)] + [tuple(range(k)), tuple(range((len(XS) - 1) * k, len(XS) * k))]
    add(shade(fixn(new('wing', V, F, 'carbon')), 50)); both(rbox(.014, .20, .40, 'carbon', .006, 2, (.905, 1.125, -2.06), taper=lambda x, y, z: (x, y * (1 if z < 0 else .62), z)))
    both(tube([(.46, .89, -1.86), (.46, 1.0, -1.93), (.46, 1.12, -1.95), (.46, 1.19, -2.0), (.46, 1.185, -2.06)], [.03, .024, .02, .02, .016], 'carbon', 8, flat=1.7))
    # ---- mirrors, handles, exhausts, wipers and small parts
    mi = rbox(.25, .135, .15, 'paint', .0, taper=lambda x, y, z: (x * (1 if z < 0 else .72), y * (1 if z < 0 else .55), z)); subm(mi, 2, .35); both(move(mi, (.955, .915, .53), (0, -.12, .1))); both(rbox(.175, .082, .02, 'chrome', .004, 1, (.955, .915, .462), (0, -.12, .1))); both(tube([(.70, .80, .60), (.80, .84, .57), (.88, .895, .545)], [.022, .015, .013], 'carbon', 8, flat=.6))
    h, nn = side(-.40, .70); both(rbox(.012, .02, .15, 'chrome', .005, 2, h + nn * .004, (0, 0, .2)))
    h, nn = side(-1.0, .80); both(lathe([(.0, .044), (.006, .044), (.008, .04), (.005, .03), (.005, .001)], 26, 'chrome', loc=h, rot=(0, -math.atan2(nn.z, nn.x), math.atan2(nn.y, nn.x))))
    both(lathe([(-.02, .070), (-.19, .078), (-.205, .076), (-.205, .066), (-.19, .062), (-.04, .058), (-.04, .001)], 30, ['burnt', 'dark'], 'z', [0, 0, 0, 0, 1, 1], loc=(.3, .325, -2.17)))
    both(tube([(.10, .815, 1.0), (.36, .90, .80), (.52, .935, .70)], [.011, .008, .005], 'plastic', 6)); add(rbox(.045, .05, .20, 'carbon', .02, 3, (0, 1.19, -.52), taper=lambda x, y, z: (x * (1 if y < 0 else .3), y if z < 0 else y * .3 - .01, z)))
    add(rbox(.30, .085, .012, 'plastic', .01, 2, (0, .50, -2.275))); add(rbox(.12, .05, .02, 'reflector', .01, 2, (0, .16, -2.41))); both(rbox(.09, .028, .012, 'reflector', .006, 2, (.70, .47, -2.262))); add(lathe([(0, .036), (.008, .036), (.011, .03), (.011, .001)], 24, 'chrome', 'z', loc=(0, .47, 2.322))); add(tube([(.42, .33, 2.24), (.42, .345, 2.345), (.42, .315, 2.355), (.42, .305, 2.29)], .008, 'orange', 6))
    # rear engine cover louvres
    for i in range(4): z = -1.30 - i * .10; add(rbox(.62 - i * .03, .012, .055, 'carbon', .004, 1, (0, 1.045 - i * .032 + (-.012), z), (-.05, 0, 0)))
    # ---- cockpit
    V, F = [], []; zs = [L(1.02, -1.72, i / 12) for i in range(13)]
    for z in zs: y = top(0, max(min(z, 2), -2.2))[0].y + .012; V += [(-.70, y - .01, z), (0, y, z), (.70, y - .01, z)]
    add(fixn(new('floor', V, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(12) for j in (0, 1)], 'plastic')))
    d = rbox(1.26, .13, .34, 'plastic', .05, 4, (0, .875, .50), (.16, 0, 0)); add(d); add(rbox(.30, .07, .05, 'visor', .015, 2, (.34, .945, .40), (-.3, 0, 0))); add(rbox(.24, .11, .02, 'visor', .01, 2, (0, .93, .33), (-.2, 0, 0)))
    w = [(.34 + cos(a) * .145, .955 + sin(a) * .125, .205 + sin(a) * -.05) for a in [2 * pi * i / 28 for i in range(28)]]; add(tube(w, .015, 'plastic', 8, True)); add(rbox(.21, .03, .02, 'steel', .008, 2, (.34, .955, .205), (-.38, 0, 0))); add(rbox(.07, .07, .035, 'carbon', .015, 3, (.34, .95, .21), (-.38, 0, 0)))
    for s in (1, -1):
        c = rbox(.46, .44, .13, 'leather', 0, loc=(0, 0, 0), taper=lambda x, y, z: (x * (1 if y < 0 else .74), y, z)); subm(c, 2, .5); add(move(c, (s * .34, .93, -.52), (-.2, 0, 0))); c = rbox(.27, .13, .1, 'leather', 0); subm(c, 2, .4); add(move(c, (s * .34, 1.085, -.565), (-.15, 0, 0)))
        for e in (1, -1): c = rbox(.08, .34, .2, 'leather', 0); subm(c, 2, .4); add(move(c, (s * .34 + e * .19, .90, -.43), (-.2, 0, e * .12)))
    add(ball(.128, 'helmet', (.34, 1.0, -.33), (1, 1.04, 1.12), seg=18, rings=12)); v = ball(.129, 'visor', seg=18, rings=12); b = bmesh.new(); b.from_mesh(v.data); bmesh.ops.delete(b, geom=[f for f in b.faces if not (f.calc_center_median().z > .045 and -.045 < f.calc_center_median().y < .055)], context='FACES'); b.to_mesh(v.data); b.free(); add(move(v, (.34, 1.0, -.329), (0, 0, 0), (1.012, 1.05, 1.135))); add(rbox(.035, .012, .2, 'orange', .005, 2, (.34, 1.134, -.35), (0, 0, 0)))
    c = rbox(.40, .26, .2, 'suit', 0, taper=lambda x, y, z: (x * (.8 if y < 0 else 1), y, z)); subm(c, 2, .3); add(move(c, (.34, .83, -.36)))
    for e in (1, -1): add(tube([(.34 + e * .18, .90, -.36), (.34 + e * .225, .84, -.14), (.34 + e * .15, .90, .10), (.34 + e * .13, .95, .19)], [.058, .05, .04, .036], 'suit', 10)); add(ball(.04, 'dark', (.34 + e * .13, .955, .20), seg=12, rings=8))
    for z in (1.35, -1.35): both(caliper(z))
    return A
def smoothn(o, tree, N):
    # average the true surface normals per vertex, only over faces that belong to the original skin
    me = o.data; acc = {}; out = []
    for poly in me.polygons:
        for li in poly.loop_indices:
            if N[li] is None: acc.setdefault(me.loops[li].vertex_index, Vector()).__iadd__(0 * poly.normal)
    b = {}
    for vi in acc: h = tree.find_nearest(me.vertices[vi].co); b[vi] = h
    return [N[li] if N[li] is not None else skin(b[me.loops[li].vertex_index], me.vertices[me.loops[li].vertex_index].co) for li in range(len(me.loops))]
_sk = {}
def skin(h, p): return _sk['fn'](p, h)
def subm(o, n, crease=0):
    if crease: c = o.data.attributes.new('crease_edge', 'FLOAT', 'EDGE'); c.data.foreach_set('value', [crease] * len(o.data.edges))
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return subsurf(o, n)
def caliper(z): return rbox(.075, .20, .085, 'caliper', .02, 3, (.862, .40, z - .172), (-.2, 0, 0))
def wheel():
    A = []
    # tyre with rounded shoulders, sidewall steps and four grooves
    P = [(-.105, .262), (-.128, .272), (-.138, .300), (-.136, .325), (-.124, .347), (-.108, .357), (-.092, .3605)]
    for c in (-.055, 0, .055): P += [(c - .010, .3625), (c - .007, .352), (c + .007, .352), (c + .010, .3625)]
    P += [(-x, y) for x, y in P[6::-1]]; A.append(lathe(P, 44, 'rubber', sharp=28))
    # rim barrel and lip
    R = [(-.112, .262), (-.122, .268), (-.126, .262), (-.120, .250), (-.095, .240), (-.03, .232), (.03, .232), (.095, .240), (.120, .250), (.126, .262), (.122, .268), (.112, .262)]; A.append(lathe(R, 40, ['rim', 'rimdark'], mats=[0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0], sharp=40))
    for s in (1, -1):
        for i in range(5):                                                                    # five Y-shaped spokes, dished towards the hub
            a0 = i * 2 * pi / 5
            for e in (-1, 1):
                pts = [(.072, .045, 0), (.080, .11, .012), (.092, .17, .045), (.108, .243, .072)]; wd = [.021, .017, .0145, .0165]; V = []
                for (x, r, off), h in zip(pts, wd):
                    for dx, k in ((0, -1), (.012, -.62), (.012, .62), (0, 1), (-.022, .8), (-.022, -.8)): t = off * e + h * k; V.append((s * (x + dx), r * cos(a0) - t * sin(a0), r * sin(a0) + t * cos(a0)))
                F = [(q * 6 + j, q * 6 + (j + 1) % 6, (q + 1) * 6 + (j + 1) % 6, (q + 1) * 6 + j) for q in range(3) for j in range(6)] + [tuple(range(6)), tuple(range(18, 24))]; A.append(shade(fixn(new('sp', V, F, 'rim')), 30))
            a = a0 + pi / 5; A.append(lathe([(s * .07, .0095), (s * .092, .0095), (s * .096, .006), (s * .096, .0001)], 6, 'steel' if 0 else 'rimdark', loc=(0, cos(a) * .043, sin(a) * .043)))
        A.append(lathe([(s * .05, .062), (s * .082, .058), (s * .088, .05), (s * .084, .034), (s * .10, .028), (s * .108, .020), (s * .110, .0001)], 24, ['rim', 'nut'], mats=[0, 0, 0, 0, 1, 1]))
    return A
def disc():
    P = [(-.017, .075), (-.017, .205), (-.013, .209), (-.005, .209), (-.005, .198), (.005, .198), (.005, .209), (.013, .209), (.017, .205), (.017, .075)]; d = lathe(P, 36, 'disc', sharp=30); h = lathe([(-.03, .0001), (-.03, .08), (-.017, .086), (.017, .086), (.03, .08), (.03, .0001)], 24, 'disc', sharp=30)
    A = [d, h]
    for i in range(24):
        a = i * 2 * pi / 24; r = (.115, .145, .175)[i % 3]
        for s in (1, -1): A.append(lathe([(s * .0172, .0052), (s * .0174, .0001)], 7, 'dark2', loc=(0, cos(a) * r, sin(a) * r)))
    return A
MATS['dark2'] = ('#17161a', .8, .2, 'disc')
