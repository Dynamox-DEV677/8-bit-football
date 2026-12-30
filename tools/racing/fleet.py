# Cars built from a few numbers each: a smooth body cage, a glass cabin, cut-outs for wheels and grilles, lamps, seats and a driver.
from kit import *; import car
from car import subm, smoothn
L = lambda a, b, t: a + (b - a) * t
MATS.update({'dskin': ('#a86f4c', .7, 0, 'driver'), 'dshirt': ('#d9d2c4', .85, 0, 'driver'), 'dhair': ('#21160f', .9, 0, 'driver'), 'helmet': ('#efe9dc', .2, 0, 'driver'), 'suit': ('#b3341f', .85, 0, 'driver'), 'dvisor': ('#0a1218', .06, .6, 'driver'), 'tan': ('#8a5a34', .6, 0, 'trim'), 'white': ('#e9e2d4', .5, .1, 'trim'), 'blue': ('#1b4fd6', .25, .1, 'glow'), 'redl': ('#ff1c0c', .25, .1, 'glow'), 'sign': ('#fff3c4', .4, 0, 'glow'), 'black2': ('#17181a', .55, 0, 'trim'), 'whitew': ('#e9e2d4', .35, .2, 'wheel'), 'amber': ('#ff9a1f', .3, 0, 'trim')})
def half(z, w, b, s, t, q, tuck=0):
    h = [(0, b), (w * .6, b), (w * .93, b + .005), (w - tuck * .35, b + .10), (w - tuck * 1.35, L(b, s, .45)), (w * .995 - tuck * .4, L(b, s, .76)), (w * .945, s - .004), (L(q, w, .42), L(s, t, .5)), (q * .9, t - .004), (0, t + .018)]
    return h + [(-x, y) for x, y in h[-2:0:-1]]
def vehicle(P, lv=2, npc=False, inside=True):
    A = []; add = lambda *o: (A.extend(o), o[-1])[1]
    def both(o): A.extend([o, mirrored(o)]); return o
    S, r, wx, zf, zr = P['S'], P['r'], P['wx'], P['zf'], P['zr']; V, F = [], []; cz = (zf + zr) / 2
    for st in S: ring = half(*st, tuck=P.get('tuck', .05) * exp(-((st[0] - cz) / .5) ** 2)); n = len(ring); V += [(x, y, st[0]) for x, y in ring]
    for i in range(len(S) - 1):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    for e in (0, (len(S) - 1) * n): F.append((e, e + 1, e + n - 1)); F += [(e + j, e + j + 1, e + n - j - 1, e + n - j) for j in range(1, 8)]; F.append((e + 8, e + 9, e + 10))
    body = fixn(new('body', V, F, ['paint', 'dark', 'plastic'])); me = body.data; cr = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); last = (len(S) - 1) * n; c1, c2, ce = P.get('cr', (.42, .3, .5))
    for e in me.edges:
        a, b = sorted(e.vertices); ja, jb = a % n, b % n; same = ja == jb
        if same and ja in (2, n - 2): cr.data[e.index].value = .85
        elif same and ja in (6, n - 6): cr.data[e.index].value = c1
        elif same and ja in (8, n - 8): cr.data[e.index].value = c2
        elif (a >= last and b >= last or a < n and b < n) and abs(ja - jb) in (1, n - 1): cr.data[e.index].value = ce
    fine = body.copy(); fine.data = body.data.copy(); bpy.context.scene.collection.objects.link(fine); subsurf(fine, 4); subsurf(body, lv); smooth = bvh(fine)
    for v in body.data.vertices: v.co = smooth.find_nearest(v.co)[0]
    bm = bmesh.new(); bm.from_mesh(fine.data); bpy.data.objects.remove(fine); bmesh.ops.triangulate(bm, faces=bm.faces); bm.faces.ensure_lookup_table(); bm.normal_update(); tri = [([v.co.copy() for v in f.verts], [v.normal.copy() for v in f.verts]) for f in bm.faces]; bm.free()
    from mathutils.interpolate import poly_3d_calc
    def look(p, h): c, nn = tri[h[2]]; w = poly_3d_calc(c, h[0]); return (nn[0] * w[0] + nn[1] * w[1] + nn[2] * w[2]).normalized()
    car._sk['fn'] = look
    side = lambda z, y, s=1: smooth.ray_cast(Vector((s * 3, y, z)), Vector((-s, 0, 0)))[:2]; top = lambda x, z: smooth.ray_cast(Vector((x, 3, z)), Vector((0, -1, 0)))[:2]
    front = lambda x, y, s=1: (smooth.ray_cast(Vector((x, y, s * 4)), Vector((0, 0, -s)))[0] or Vector((x, y, s * S[0 if s > 0 else -1][0]))); AR = r * P.get('arch', 1.14); aw = P.get('aw', .56)
    for z in (zf, zr):
        for s in (1, -1): c = lathe([(0, .0001), (0, AR), (.62, AR), (.62, .0001)], 40 if lv > 1 else 20, 'dark'); move(c, (aw if s > 0 else -aw - .62, r, z)); cut(body, fixn(c))
    pocket = lambda o: cut(body, fixn(o)); ctx = dict(A=A, add=add, both=both, side=side, top=top, front=front, pocket=pocket, P=P, npc=npc, lv=lv)
    if P.get('cuts'): P['cuts'](**ctx)
    me = body.data; N = []
    for poly in me.polygons:
        paint = me.materials[poly.material_index].name.startswith('paint')
        for li in poly.loop_indices:
            nn = poly.normal
            if paint: h = smooth.find_nearest(me.vertices[me.loops[li].vertex_index].co); nn = None if h[3] < .012 and abs(h[1].dot(poly.normal)) > .8 else nn
            N.append(nn)
    me.normals_split_custom_set(smoothn(body, smooth, N)); add(body)
    m = 24 if lv > 1 else 12
    for z in (zf, zr):
        Q = [side(z + cos(a) * (AR + .004), r + sin(a) * (AR + .004)) for a in [L(-.14, pi + .14, i / m) for i in range(m + 1)]]; Q = [h + nn * .001 for h, nn in Q if h]
        if len(Q) > 4: both(tube(Q, P.get('lip', .013), P.get('lipm', 'carbon'), 6 if lv > 1 else 4))
    dens = lambda Q, k=4: [tuple(L(a[c], b[c], i / k) for c in range(2)) for a, b in zip(Q, Q[1:]) for i in range(k)] + [Q[-1]]
    if lv > 1 or npc:
        gap = lambda Q, w=.0046: both(tube([p for p in Q if p], w if lv > 1 else .007, 'dark', 4 if lv > 1 else 3))
        for d in P.get('doors', []): gap([side(z, y)[0] for z, y in dens(d, 4 if lv > 1 else 1)])
        for d in P.get('lids', []) if lv > 1 else []: gap([top(x, z)[0] for x, z in dens(d)])
    # cabin
    G = P.get('G')
    if G:
        V, F, M = [], [], []; k = 11; inr = lambda a, b, R: any(a <= p + .005 and b >= q - .005 for p, q in R)
        for z, w, b, t, q in G:
            h = [(w, b - .05), (L(w, q, .42) + .018, L(b, t, .48)), (q + .042, t - .052), (q - .035, t - .004), (q * .5, t + .02), (0, t + .026)]; V += [(x, y, z) for x, y in h + [(-x, y) for x, y in h[-2::-1]]]
        for i in range(len(G) - 1):
            a, b = G[i][0], G[i + 1][0]; sg, tg = inr(a, b, P['sg']), inr(a, b, P['tg'])
            for j in range(k - 1): F.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)); M.append(1 if (sg if j in (0, 1, 8, 9) else tg if j in (3, 4, 5, 6) else False) else 0)
        cab = fixn(new('cab', V, F, ['paint', 'glass'], M)); cr = cab.data.attributes.new('crease_edge', 'FLOAT', 'EDGE')
        for e in cab.data.edges:
            a, b = sorted(e.vertices)
            if a % k == b % k and a % k in (2, 3, 7, 8): cr.data[e.index].value = P.get('ccr', .35)
        subsurf(cab, 2 if lv > 1 else 1)
        if sum(p.normal.y for p in cab.data.polygons) < 0: cab.data.flip_normals()
        b = bmesh.new(); b.from_mesh(cab.data); E = [e for e in b.edges if len(e.link_faces) == 2 and e.link_faces[0].material_index != e.link_faces[1].material_index]; left = set(E); loops = []
        while left:
            e = left.pop(); ch = [e.verts[0], e.verts[1]]
            for end in (-1, 0):
                grow = True
                while grow:
                    grow = False
                    for q in ch[end].link_edges:
                        if q in left: left.discard(q); v = q.other_vert(ch[end]); ch.append(v) if end else ch.insert(0, v); grow = True; break
            loops.append(([v.co.copy() for v in ch], ch[0] == ch[-1]))
        b.free()
        if lv > 1 or npc:
            for Q, cl in loops:
                if len(Q) > 3: add(tube(Q[:-1] if cl else Q, .0095 if lv > 1 else .011, 'plastic', 6 if lv > 1 else 3, cl))
        add(cab)
    if P.get('more'): P['more'](**ctx)
    if inside and not npc: interior(P, add, both, top)
    return A
def person(add, x, y, z, whl, helmet=False):                                                      # y: seat height, whl: steering wheel centre
    sh, sk = ('suit', 'suit') if helmet else ('dshirt', 'dskin'); c = rbox(.40, .46, .22, sh, 0, taper=lambda a, b, d: (a * (.8 if b < 0 else 1), b, d)); subm(c, 2, .3); add(move(c, (x, y + .26, z), (-.18, 0, 0)))
    if helmet: add(ball(.128, 'helmet', (x, y + .62, z - .02), (1, 1.04, 1.12), seg=18, rings=12)); add(ball(.112, 'dvisor', (x, y + .62, z + .035), (1.06, .5, 1), seg=14, rings=8))
    else: add(ball(.10, 'dskin', (x, y + .62, z), (.88, 1.18, 1), seg=14, rings=10)); add(ball(.108, 'dhair', (x, y + .655, z - .022), (.92, 1.02, 1), seg=14, rings=9)); add(tube([(x, y + .44, z - .02), (x, y + .56, z)], .05, 'dskin', 8)); add(rbox(.03, .035, .03, 'dskin', .01, 1, loc=(x, y + .61, z + .10)))
    for e in (1, -1): add(tube([(x + e * .19, y + .42, z), (x + e * .235, y + .28, z + .16), (x + e * .17, y + .27, L(z, whl[2], .7)), (x + e * .13, whl[1] + .01, whl[2] - .02)], [.06, .05, .042, .036], sh if helmet else 'dshirt', 8)); add(ball(.04, sk if not helmet else 'dark', (x + e * .13, whl[1] + .01, whl[2]), seg=10, rings=6)); add(tube([(x + e * .09, y + .04, z + .04), (x + e * .11, y + .10, z + .40), (x + e * .1, y - .12, z + .72)], [.085, .07, .05], 'dhair' if not helmet else 'suit', 7))
def interior(P, add, both, top):
    I = P['in']; y, z, w = I['y'], I['z'], I['w']; lea = I.get('lea', 'leather'); wy, wz, dz = y + .33, z + .62, z + .84; x = w * .5
    f0, f1 = I['floor']; add(rbox(w * 2, .02, f0 - f1, 'plastic', 0, loc=(0, y - .1, (f0 + f1) / 2)))
    d = rbox(w * 2 + .06, .16, .36, 'plastic', .05, 3, (0, wy + .0, dz + .08), (.16, 0, 0)); add(d); add(rbox(.26, .09, .03, 'visor', .01, 2, (0, wy + .05, dz - .10), (-.2, 0, 0))); add(rbox(.28, .08, .04, 'visor', .015, 2, (x, wy + .10, dz - .05), (-.3, 0, 0)))
    add(tube([(x + cos(a) * .165, wy + sin(a) * .15, wz + sin(a) * -.06) for a in [2 * pi * i / 22 for i in range(22)]], .014, I.get('rimm', 'plastic'), 7, True)); add(rbox(.27, .03, .02, 'steel', .008, 1, (x, wy, wz), (-.38, 0, 0))); add(tube([(x, wy, wz), (x, wy - .04, dz)], .025, 'plastic', 6))
    rows = [(z, (x, -x))] + ([(I['rear'], (x * .9, 0, -x * .9))] if 'rear' in I else [])
    for zz, xs in rows:
        for sx in xs:
            wd = .46 if len(xs) == 2 else .40; c = rbox(wd, .15, .48, lea, 0); subm(c, 2, .5); add(move(c, (sx, y - .04, zz + .22), (-.08, 0, 0))); c = rbox(wd, .56, .13, lea, 0, taper=lambda a, b, d: (a * (1 if b < 0 else .82), b, d)); subm(c, 2, .5); add(move(c, (sx, y + .26, zz - .10), (-.2, 0, 0)))
            if I.get('rest', True): c = rbox(.25, .15, .1, lea, 0); subm(c, 2, .4); add(move(c, (sx, y + .60, zz - .19), (-.12, 0, 0)))
    person(add, x, y + .02, z + .02, (x, wy, wz), I.get('helmet', False))
# ---- lamps, bumpers and other parts
def rlamp(c, x, y, r=.085, ring='chrome', s=1):
    z = c['front'](x, y, s).z; m = 18 if c['lv'] > 1 else 10; g = 'head' if s > 0 else 'tail'
    c['both'](lathe([(-.22 * s, r * 1.10), (-.02 * s, r * 1.24), (.004 * s, r * 1.16)], m, 'paint' if ring == 'chrome' else ring, 'z', loc=(x, y, z))); c['both'](lathe([(-.03 * s, r * 1.17), (.012 * s, r * 1.17), (.02 * s, r * 1.06), (.006 * s, r)], m, ring, 'z', loc=(x, y, z))); c['both'](lathe([(-.01 * s, r), (.012 * s, r * .8), (.022 * s, r * .4), (.024 * s, .0001)], m, g, 'z', loc=(x, y, z)))
def blamp(c, x, y, w, h, s=1, rot=0, tilt=0, m=None, d=.06):
    z = c['front'](x, y, s).z; c['both'](rbox(w, h, d, m or ('head' if s > 0 else 'tail'), min(.02, h * .3), 2 if c['lv'] > 1 else 1, loc=(x, y, z - s * d * .28), rot=(tilt, rot * s, 0)))
def net(c, w, h, x, y, z, rot=0, both=False, k=.06):
    o = new('n', [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], 'net'); u = o.data.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate([(0, 0), (w / k, 0), (w / k, h / (k * 1.733)), (0, h / (k * 1.733))])]; move(o, (x, y, z), (0, rot, 0)); (c['both'] if both else c['add'])(o)
def mirror(c, x, y, z, k=1, m='paint'):
    mi = rbox(.22 * k, .14 * k, .13 * k, m, 0, taper=lambda a, b, d: (a * (1 if d < 0 else .72), b * (1 if d < 0 else .55), d)); subm(mi, 2 if c['lv'] > 1 else 1, .35); c['both'](move(mi, (x, y, z), (0, -.12, .06))); c['both'](rbox(.16 * k, .09 * k, .015, 'chrome', 0, loc=(x, y, z - .062 * k), rot=(0, -.12, .06))); c['both'](tube([(x - .22 * k, y - .07, z + .05), (x - .08, y - .04, z + .02)], .017, 'plastic', 5))
def handles(c, pts, m='chrome'):
    for z, y in pts:
        h, n = c['side'](z, y)
        if h: c['both'](rbox(.022, .024, .15, m, .006, 1, h + n * .008))
def pipes(c, x, y, z, r=.045, n=1): 
    for i in range(n): c['both'](lathe([(.10, r), (-.06, r * 1.05), (-.07, r * .95), (-.05, r * .8), (.08, r * .75), (.08, .001)], 16 if c['lv'] > 1 else 8, ['steel', 'dark'], 'z', [0, 0, 0, 1, 1], loc=(x + i * r * 2.4, y, z)))
def plate(c, y, s): z = c['front'](0, y, s).z; c['add'](rbox(.5, .11, .02, 'white', .008, 1, loc=(0, y, z + s * .012)))
def wipers(c, y, z, dy, dz, w=.5): c['add'](tube([(-.1, y, z), (-.1 + w, y + dy, z - dz)], .009, 'plastic', 5)); c['add'](tube([(-.62, y, z), (-.62 + w * .9, y + dy, z - dz)], .009, 'plastic', 5))
# ---- the cars
def m_cuts(pocket, **c):
    pocket(rbox(1.46, .19, .34, 'dark', .04, 3, (0, .615, 2.34))); pocket(rbox(1.10, .10, .3, 'dark', .03, 3, (0, .36, 2.36))); pocket(rbox(1.60, .17, .16, 'plastic', .03, 3, (0, .74, -2.40)))
    if c['lv'] > 1: pocket(rbox(.34, .1, .5, 'dark', .03, 3, (0, .985, 1.25), taper=lambda x, y, z: (x, y, z)))
def m_more(add, both, **c):
    net(c | dict(add=add, both=both), 1.44, .18, 0, .615, 2.24); net(c | dict(add=add, both=both), 1.08, .1, 0, .36, 2.27); cc = c | dict(add=add, both=both); lv = c['lv']
    for x in (.50, .655): both(lathe([(-.04, .088), (.03, .088), (.036, .078), (.01, .074)], 20 if lv > 1 else 10, 'chrome', 'z', loc=(x, .615, 2.26))); both(lathe([(.0, .074), (.016, .05), (.02, .0001)], 20 if lv > 1 else 10, 'head', 'z', loc=(x, .615, 2.265)))
    for i in range(3): both(rbox(.13, .125, .05, 'tail', .015, 2, loc=(.36 + i * .165, .74, -2.335)))
    add(rbox(1.62, .06, .3, 'carbon', .02, 2, loc=(0, .235, 2.27), taper=lambda x, y, z: (x * (.9 if z > 0 else 1.04), y, z))); both(rbox(.05, .09, 1.7, 'carbon', .02, 2, loc=(.94, .20, .05)))
    s = rbox(.62, .12, .78, 'paint', 0, taper=lambda x, y, z: (x * (1 if y < 0 else .82), y * (1 if z > 0 else .35), z)); subm(s, 2 if lv > 1 else 1, .5); add(move(s, (0, .985, 1.28))); add(rbox(.5, .055, .04, 'dark', .01, 1, loc=(0, 1.0, 1.655)))
    w = rbox(1.62, .05, .26, 'paint', 0); subm(w, 2 if lv > 1 else 1, .5); add(move(w, (0, 1.045, -2.22), (.12, 0, 0))); both(rbox(.06, .1, .2, 'paint', .02, 2, loc=(.66, 1.0, -2.2)))
    mirror(cc, .985, .97, .52); handles(cc, [(-.42, .76)]); pipes(cc, .52, .27, -2.40, .05, 1); plate(cc, .54, -1); wipers(cc, .945, .86, .10, .16)
MUSCLE = dict(r=.355, wx=.835, zf=1.44, zr=-1.34, tuck=.05, cr=(.6, .35, .7), arch=1.13, cuts=m_cuts, more=m_more, S=[(2.42, .80, .34, .66, .72, .60), (2.36, .90, .24, .74, .80, .66), (2.05, .95, .20, .83, .885, .70), (1.44, .972, .19, .885, .945, .72), (.85, .955, .19, .87, .955, .74), (.2, .945, .19, .86, .945, .76), (-.5, .955, .19, .88, .94, .76), (-1.0, .985, .20, .93, .95, .74), (-1.5, .992, .22, .945, .965, .74), (-2.1, .955, .30, .925, .985, .74), (-2.40, .90, .38, .87, .955, .70)],
 G=[(1.02, .735, .90, .93, .60), (.88, .745, .90, .985, .60), (.44, .76, .90, 1.20, .57), (.24, .765, .90, 1.285, .555), (.14, .77, .90, 1.31, .55), (-.22, .775, .90, 1.34, .545), (-.56, .775, .90, 1.335, .54), (-.68, .775, .905, 1.325, .538), (-1.02, .765, .915, 1.27, .53), (-1.16, .755, .92, 1.235, .525), (-1.74, .70, .94, 1.03, .50), (-1.90, .68, .945, .975, .49)], tg=[(1.02, .24), (-1.16, -1.74)], sg=[(.88, -.56), (-.68, -1.02)],
 doors=[[(.72, .86), (.76, .6), (.72, .3), (.62, .24), (-.50, .24), (-.62, .34), (-.66, .6), (-.60, .87)], [(1.98, .82), (2.02, .5), (1.96, .22)]], lids=[[(0, 1.02), (.5, .98), (.66, 1.0), (.68, 1.6), (.62, 2.26), (0, 2.32)], [(.66, -1.88), (.66, -2.2), (0, -2.24)]], **{'in': dict(y=.50, z=-.32, w=.68, rear=-.98, floor=(1.0, -1.4), lea='tan')})
def p_cuts(pocket, **c): pocket(rbox(.86, .15, .3, 'dark', .05, 3, (0, .36, 1.88))); pocket(rbox(.7, .055, .2, 'dark', .02, 2, (0, .60, 1.90)))
def p_more(add, both, **c):
    cc = c | dict(add=add, both=both); net(cc, .84, .14, 0, .36, 1.80); rlamp(cc, .56, .655, .098); rlamp(cc, .62, .45, .042, 'plastic'); lv = c['lv']
    both(rbox(.10, .26, .07, 'tail', .02, 2, loc=(.735, .79, -1.775), rot=(.12, .75, 0))); add(rbox(1.3, .15, .07, 'black2', .03, 2, loc=(0, .34, -1.86))); add(rbox(1.34, .06, .34, 'carbon', .02, 2, loc=(0, .225, 1.74), taper=lambda x, y, z: (x * (.88 if z > 0 else 1.1), y, z)))
    w = rbox(1.08, .045, .26, 'paint', 0); subm(w, 2 if lv > 1 else 1, .5); add(move(w, (0, 1.40, -1.42), (.1, 0, 0))); both(rbox(.05, .08, 1.55, 'black2', .02, 2, loc=(.855, .20, 0))); mirror(cc, .90, .98, .62); handles(cc, [(-.22, .76)]); pipes(cc, .0, .24, -1.86, .05); plate(cc, .56, -1); wipers(cc, .93, .92, .08, .16, .44)
    if lv > 1: add(tube([(0, 1.44, -.9), (0, 1.62, -1.12)], .006, 'plastic', 5)); both(rbox(.10, .05, .02, 'amber', .008, 1, loc=(.74, .60, 1.80), rot=(0, .6, 0)))
PICO = dict(r=.325, wx=.765, zf=1.20, zr=-1.17, tuck=.03, cr=(.35, .3, .4), arch=1.13, aw=.5, lip=.034, lipm='black2', cuts=p_cuts, more=p_more, S=[(1.94, .62, .30, .60, .66, .48), (1.86, .78, .22, .70, .77, .56), (1.58, .855, .19, .80, .875, .62), (1.12, .875, .18, .86, .945, .64), (.7, .86, .18, .865, .955, .66), (0, .855, .18, .875, .93, .68), (-.7, .87, .18, .89, .93, .68), (-1.17, .885, .20, .905, .94, .66), (-1.62, .86, .26, .905, .945, .64), (-1.86, .80, .34, .86, .91, .60)],
 G=[(1.04, .68, .89, .93, .56), (.92, .70, .89, 1.0, .565), (.52, .725, .89, 1.26, .565), (.36, .73, .89, 1.345, .56), (.26, .735, .89, 1.385, .555), (-.16, .74, .89, 1.425, .55), (-.40, .74, .89, 1.425, .55), (-.50, .74, .89, 1.42, .55), (-1.14, .73, .90, 1.385, .54), (-1.28, .725, .90, 1.355, .535), (-1.60, .70, .91, 1.09, .53), (-1.74, .67, .91, .96, .52)], tg=[(1.04, .36), (-1.28, -1.60)], sg=[(.92, -.40), (-.50, -1.14)],
 doors=[[(.70, .86), (.74, .6), (.70, .3), (.60, .24), (-.38, .24), (-.48, .36), (-.50, .6), (-.46, .87)], [(1.66, .78), (1.68, .5), (1.62, .22)]], lids=[[(0, 1.02), (.5, .96), (.60, 1.1), (.58, 1.5), (.46, 1.78), (0, 1.84)]], **{'in': dict(y=.50, z=-.18, w=.64, rear=-.88, floor=(1.0, -1.5))})
def d_cuts(pocket, **c): pocket(rbox(1.12, .26, .2, 'dark', .03, 2, (0, .90, 2.06)))
def d_more(add, both, **c):
    cc = c | dict(add=add, both=both); lv = c['lv']; n = 7
    for i in range(n): add(rbox(.07, .24, .05, 'paint', .015, 2, loc=(-.36 + i * .12, .90, 2.0)))
    rlamp(cc, .60, .92, .105, 'black2'); both(rbox(.14, .05, .03, 'amber', .01, 1, loc=(.70, .74, 1.99)))
    add(rbox(1.72, .18, .16, 'black2', .04, 3, loc=(0, .60, 2.16))); add(tube([(-.5, .62, 2.26), (-.46, .98, 2.24), (-.36, 1.06, 2.2), (.36, 1.06, 2.2), (.46, .98, 2.24), (.5, .62, 2.26)], .032, 'black2', 8)); both(lathe([(-.02, .085), (.05, .085), (.055, .07)], 14, 'black2', 'z', loc=(.24, .80, 2.28))); both(lathe([(.03, .072), (.05, .0001)], 14, 'head', 'z', loc=(.24, .80, 2.28))); add(rbox(.3, .12, .1, 'steel', .03, 2, loc=(0, .60, 2.25)))
    add(rbox(1.7, .16, .14, 'black2', .04, 3, loc=(0, .60, -2.10))); both(rbox(.12, .28, .05, 'tail', .02, 2, loc=(.74, .92, -2.01)))
    both(tube([(.90, .44, .86), (.93, .42, .4), (.93, .42, -.5), (.90, .44, -.84)], .045, 'black2', 8))
    for z, m in ((1.02, 8), (-1.0, 8)): pass
    # roof rack, light bar, spare wheel, snorkel
    for x in (-.60, .60): add(tube([(x, 1.88, .30), (x, 1.94, .34), (x, 1.94, -1.62), (x, 1.88, -1.66)], .02, 'black2', 6))
    for i in range(6 if lv > 1 else 4): add(tube([(-.60, 1.935, .24 - i * .36), (.60, 1.935, .24 - i * .36)], .016, 'black2', 5))
    add(rbox(1.1, .07, .08, 'black2', .02, 2, loc=(0, 1.93, .42))); add(rbox(1.04, .045, .02, 'head', .008, 1, loc=(0, 1.93, .465))); add(rbox(.7, .26, .5, 'steel', .03, 2, loc=(-.12, 2.08, -.55))); add(rbox(.2, .32, .36, 'orange', .04, 2, loc=(.42, 2.1, -.9)))
    add(move(lathe([(-.12, .001), (-.12, .20), (-.14, .28), (-.12, .40), (-.08, .42), (.08, .42), (.12, .40), (.14, .28), (.12, .2), (.12, .001)], 24 if lv > 1 else 12, ['steel', 'rubber2'], 'z', [0, 0, 1, 1, 1, 1, 1, 0, 0]), (.08, 1.10, -2.20))); add(tube([(-.83, 1.14, 1.0), (-.86, 1.24, .92), (-.80, 1.72, .60), (-.78, 1.92, .52), (-.78, 1.95, .60)], .038, 'black2', 8))
    mirror(cc, .96, 1.28, .70, 1.15, 'black2'); handles(cc, [(-.14, .98), (-1.0, .98)], 'black2'); wipers(cc, 1.17, .92, .12, .06, .5)
MATS['rubber2'] = ('#121214', .88, 0, 'trim')
DUNE = dict(r=.43, wx=.80, zf=1.36, zr=-1.34, tuck=0, cr=(.85, .8, .9), ccr=.75, arch=1.2, aw=.48, lip=.055, lipm='black2', cuts=d_cuts, more=d_more, S=[(2.06, .80, .60, 1.03, 1.06, .72), (2.0, .84, .54, 1.07, 1.12, .75), (1.6, .865, .50, 1.09, 1.155, .77), (.95, .87, .48, 1.10, 1.17, .78), (.3, .87, .48, 1.10, 1.14, .78), (-.6, .87, .48, 1.10, 1.13, .78), (-1.4, .87, .50, 1.10, 1.13, .78), (-1.94, .865, .54, 1.09, 1.12, .78), (-2.02, .84, .60, 1.05, 1.09, .76)],
 G=[(1.0, .79, 1.12, 1.17, .70), (.92, .79, 1.12, 1.25, .70), (.66, .79, 1.12, 1.68, .69), (.58, .79, 1.12, 1.78, .685), (.50, .79, 1.12, 1.81, .68), (-.20, .79, 1.12, 1.825, .68), (-.44, .79, 1.12, 1.825, .68), (-.54, .79, 1.12, 1.825, .68), (-1.66, .79, 1.12, 1.815, .68), (-1.80, .785, 1.12, 1.80, .675), (-1.90, .78, 1.12, 1.70, .67), (-1.975, .775, 1.12, 1.30, .67), (-1.99, .77, 1.12, 1.17, .67)], tg=[(1.0, .58), (-1.90, -1.975)], sg=[(.92, -.44), (-.54, -1.66)],
 doors=[[(.78, 1.08), (.80, .8), (.76, .54), (-.44, .54), (-.49, .8), (-.49, 1.08)], [(-.49, 1.08), (-.49, .54), (-.80, .54), (-.92, .9), (-1.06, 1.08)]], lids=[[(0, 1.05), (.72, 1.05), (.72, 1.9), (0, 1.94)]], **{'in': dict(y=.80, z=-.10, w=.70, rear=-1.0, floor=(1.0, -1.7), lea='tan')})
def l_cuts(pocket, **c): pocket(rbox(1.14, .8, 1.22, 'dark', .1, 3, (0, .86, -.24))); pocket(rbox(.60, .17, .22, 'dark', .08, 3, (0, .47, 1.94)))
def l_more(add, both, **c):
    cc = c | dict(add=add, both=both); lv = c['lv']
    for i in range(9): add(rbox(.012, .15, .03, 'chrome', 0, loc=(-.24 + i * .06, .47, 1.90)))
    add(tube([(-.31, .47, 1.945), (-.26, .55, 1.95), (.26, .55, 1.95), (.31, .47, 1.945), (.26, .39, 1.945), (-.26, .39, 1.945)], .012, 'chrome', 6, True))
    rlamp(cc, .54, .60, .088); 
    for s, z in ((1, 1.98), (-1, -1.98)): add(tube([(-.76, .40, z - s * .24), (-.70, .38, z - s * .05), (-.4, .37, z + s * .03), (.4, .37, z + s * .03), (.70, .38, z - s * .05), (.76, .40, z - s * .24)], .038, 'chrome', 8)); both(rbox(.05, .15, .05, 'chrome', .02, 2, loc=(.3, .40, z + s * .05)))
    rlamp(cc, .56, .62, .05, s=-1); plate(cc, .54, -1); W = [(-.60, .84, .56), (-.565, 1.12, .40), (0, 1.15, .43), (.565, 1.12, .40), (.60, .84, .56)]
    add(tube(W, .014, 'chrome', 7)); add(tube([W[0], (0, .87, .62), W[-1]], .012, 'chrome', 6)); add(new('ws', [(-.59, .85, .565), (0, .875, .622), (.59, .85, .565), (.555, 1.115, .405), (0, 1.142, .433), (-.555, 1.115, .405)], [(0, 1, 4, 5), (1, 2, 3, 4)], 'glass')); add(tube([(0, .88, .60), (0, 1.14, .425)], .006, 'chrome', 5)); add(rbox(.2, .055, .02, 'chrome', .01, 1, loc=(0, 1.09, .40)))
    both(tube([(.36, .80, -.88), (.36, 1.05, -.90), (.30, 1.10, -.90), (.10, 1.10, -.90), (.05, 1.05, -.9), (.05, .8, -.88)], .016, 'chrome', 7)); both(lathe([(0, .045), (.05, .055), (.06, .05), (.055, .001)], 14, 'chrome', 'z', loc=(.70, .90, .56), rot=(0, pi, 0))); both(tube([(.64, .80, .62), (.70, .89, .60)], .009, 'chrome', 5))
    c2 = rbox(1.12, .10, .24, 'tan', 0); subm(c2, 2 if lv > 1 else 1, .3); add(move(c2, (0, .86, -.98))); both(rbox(.03, .025, 1.5, 'chrome', .01, 2, loc=(.765, .33, .02))); handles(cc, [(-.34, .66)]); pipes(cc, .42, .26, -1.96, .035)
LIDO = dict(r=.32, wx=.69, zf=1.22, zr=-1.12, tuck=.02, cr=(.2, .15, .3), arch=1.12, aw=.44, lip=.012, lipm='paint', cuts=l_cuts, more=l_more, S=[(1.98, .44, .36, .56, .62, .34), (1.90, .62, .28, .66, .70, .46), (1.62, .735, .21, .755, .77, .52), (1.22, .775, .18, .79, .83, .56), (.8, .765, .17, .785, .865, .58), (.35, .755, .17, .755, .84, .58), (-.2, .755, .17, .73, .80, .60), (-.7, .765, .17, .75, .80, .60), (-1.12, .775, .19, .77, .815, .58), (-1.55, .73, .25, .75, .79, .52), (-1.85, .62, .32, .68, .72, .42), (-1.96, .46, .38, .60, .64, .32)],
 doors=[[(.42, .76), (.46, .55), (.42, .26), (-.42, .26), (-.50, .5), (-.46, .74)]], lids=[[(0, .74), (.46, .74), (.50, 1.2), (.36, 1.78), (0, 1.84)], [(0, -1.12), (.44, -1.12), (.38, -1.7), (0, -1.78)]], **{'in': dict(y=.36, z=-.40, w=.56, floor=(.5, -.8), lea='tan', rest=False, rimm='tan')})
# ---- everyday traffic
def s_cuts(pocket, **c): pocket(rbox(1.0, .14, .22, 'dark', .04, 2, (0, .56, 2.26))); pocket(rbox(1.2, .12, .22, 'dark', .04, 2, (0, .33, 2.30)))
def s_more(add, both, **c):
    cc = c | dict(add=add, both=both); lv = c['lv']; blamp(cc, .66, .62, .36, .11, 1, .42); blamp(cc, .70, .80, .34, .12, -1, .35); add(rbox(.95, .03, .04, 'chrome', 0, loc=(0, .56, 2.19))); add(rbox(1.0, .04, .05, 'tail', .01, 1, loc=(0, .815, cc['front'](0, .81, -1).z + .012)))
    mirror(cc, .97, .98, .62); handles(cc, [(-.18, .77), (-1.0, .79)]); plate(cc, .62, -1); plate(cc, .44, 1); add(rbox(1.5, .14, .05, 'black2', .02, 1, loc=(0, .30, cc['front'](0, .36, -1).z - .01))); wipers(cc, .95, 1.02, .08, .16)
SEDAN = dict(r=.335, wx=.80, zf=1.42, zr=-1.36, tuck=.04, cr=(.45, .35, .5), arch=1.12, aw=.5, cuts=s_cuts, more=s_more, S=[(2.34, .66, .32, .58, .64, .50), (2.26, .82, .24, .66, .73, .58), (1.95, .89, .20, .75, .83, .64), (1.42, .91, .19, .83, .91, .68), (.9, .90, .19, .85, .945, .70), (.2, .895, .19, .86, .93, .72), (-.6, .90, .19, .88, .93, .72), (-1.36, .915, .20, .90, .945, .71), (-1.95, .885, .27, .89, .96, .69), (-2.24, .83, .34, .85, .93, .66), (-2.32, .72, .40, .78, .86, .58)],
 G=[(1.16, .71, .90, .935, .59), (1.02, .73, .90, 1.0, .59), (.56, .755, .90, 1.28, .57), (.36, .76, .90, 1.375, .56), (.26, .765, .90, 1.405, .555), (-.12, .77, .90, 1.445, .55), (-.32, .77, .90, 1.445, .55), (-.42, .77, .90, 1.443, .55), (-1.02, .76, .91, 1.395, .54), (-1.16, .755, .915, 1.36, .535), (-1.68, .70, .93, 1.07, .52), (-1.84, .67, .935, .985, .51)], tg=[(1.16, .36), (-1.16, -1.68)], sg=[(1.02, -.32), (-.42, -1.02)],
 doors=[[(.84, .86), (.86, .5), (.80, .25), (-.34, .25), (-.37, .6), (-.37, .88)], [(-.37, .25), (-.9, .25), (-1.02, .5), (-1.2, .72), (-1.24, .89)]], **{'in': dict(y=.52, z=-.16, w=.66, rear=-.95, floor=(1, -1.6))})
def u_more(add, both, **c):
    cc = c | dict(add=add, both=both); blamp(cc, .62, .84, .36, .10, 1, .4); rlamp(cc, .66, .50, .05, 'plastic'); blamp(cc, .72, .98, .20, .24, -1, .35); add(rbox(1.0, .03, .04, 'chrome', 0, loc=(0, .74, 2.16))); both(tube([(.60, 1.70, .1), (.60, 1.745, 0), (.60, 1.735, -1.2), (.59, 1.68, -1.3)], .018, 'steel', 4)); mirror(cc, 1.0, 1.16, .66, 1.1); handles(cc, [(-.14, .92), (-1.0, .94)]); plate(cc, .80, -1); plate(cc, .52, 1); add(rbox(1.62, .2, .07, 'black2', .02, 1, loc=(0, .40, cc['front'](0, .44, -1).z - .0))); wipers(cc, 1.10, 1.02, .1, .14)
def u_cuts(pocket, **c): pocket(rbox(1.0, .2, .22, 'dark', .04, 2, (0, .74, 2.22))); pocket(rbox(1.1, .14, .22, 'dark', .04, 2, (0, .42, 2.24)))
SUV = dict(r=.375, wx=.82, zf=1.38, zr=-1.32, tuck=.03, cr=(.45, .4, .5), arch=1.14, aw=.5, lip=.036, lipm='black2', cuts=u_cuts, more=u_more, S=[(2.24, .72, .38, .80, .86, .56), (2.16, .86, .30, .88, .95, .62), (1.85, .925, .26, .95, 1.03, .68), (1.38, .94, .25, 1.0, 1.085, .70), (.9, .93, .25, 1.01, 1.11, .72), (.2, .925, .25, 1.02, 1.09, .74), (-.6, .93, .25, 1.03, 1.08, .74), (-1.32, .94, .26, 1.05, 1.09, .73), (-1.95, .915, .32, 1.05, 1.09, .71), (-2.18, .86, .40, 1.0, 1.05, .67)],
 G=[(1.16, .74, 1.05, 1.10, .62), (1.04, .755, 1.05, 1.17, .62), (.60, .78, 1.05, 1.49, .61), (.44, .785, 1.05, 1.59, .605), (.34, .79, 1.05, 1.625, .60), (-.10, .795, 1.05, 1.67, .60), (-.30, .795, 1.05, 1.67, .60), (-.40, .795, 1.05, 1.67, .60), (-1.46, .785, 1.06, 1.62, .59), (-1.60, .78, 1.06, 1.60, .585), (-1.90, .75, 1.07, 1.27, .58), (-2.02, .72, 1.07, 1.12, .57)], tg=[(1.16, .44), (-1.60, -1.90)], sg=[(1.04, -.30), (-.40, -1.46)],
 doors=[[(.86, 1.0), (.88, .6), (.82, .32), (-.30, .32), (-.35, .7), (-.35, 1.02)], [(-.35, .32), (-.86, .32), (-1.0, .6), (-1.12, .84), (-1.16, 1.04)]])
def taxi(A): A += [rbox(.62, .17, .2, 'sign', .04, 2, loc=(0, 1.55, -.1)), rbox(.72, .04, .26, 'black2', .01, 1, loc=(0, 1.47, -.1))]; return A + [rbox(.012, .07, .07, 'black2', 0, loc=(s * .892, .66 + (i % 2) * .07, .8 - i * .07)) for i in range(24) for s in (-1, 1)]
def police(A):
    A += [rbox(1.12, .05, .26, 'black2', .02, 1, loc=(0, 1.475, -.12)), rbox(.46, .1, .22, 'blue', .03, 2, loc=(.31, 1.55, -.12)), rbox(.46, .1, .22, 'redl', .03, 2, loc=(-.31, 1.55, -.12)), tube([(-.5, .34, 2.36), (-.46, .72, 2.40), (.46, .72, 2.40), (.5, .34, 2.36)], .03, 'black2', 5)]; return A
def bus():
    from npc import loft
    ring = lambda w, y0, y1, t=.93: [(-w * .96, y0), (w * .96, y0), (w, y0 + .15), (w, y1 - .25), (w * t, y1), (-w * t, y1), (-w, y1 - .25), (-w, y0 + .15)]
    A = [loft([(5.35, ring(1.16, .45, 2.9, .9)), (5.22, ring(1.24, .36, 3.05)), (-5.25, ring(1.25, .36, 3.06)), (-5.38, ring(1.18, .44, 2.94, .9))], 'paint', 1)]
    for s in (-1, 1):
        for i in range(6): A.append(rbox(.03, 1.02, 1.36, 'glass', .02, 1, loc=(s * 1.247, 2.0, 3.55 - i * 1.5)))
        for i in range(7): A.append(rbox(.035, 1.05, .10, 'black2', 0, loc=(s * 1.245, 2.0, 4.3 - i * 1.5)))
        A.append(rbox(.035, .10, 9.9, 'white', 0, loc=(s * 1.248, 1.28, -.1))); A.append(rbox(.035, .16, 9.9, 'black2', 0, loc=(s * 1.245, .50, -.1))); A.append(rbox(.12, .4, .16, 'black2', .04, 2, loc=(s * 1.5, 2.3, 5.25))); A.append(tube([(s * 1.2, 2.75, 5.2), (s * 1.5, 2.6, 5.3)], .025, 'black2', 5))
        A.append(rbox(.34, .16, .06, 'head', .03, 2, loc=(s * .88, .78, 5.33))); A.append(rbox(.14, .5, .06, 'tail', .03, 2, loc=(s * 1.0, 1.0, -5.37)))
    for z in (4.35, -.55): A.append(rbox(.04, 2.05, 1.05, 'glass', .02, 1, loc=(-1.25, 1.5, z))); A.append(rbox(.05, 2.1, .05, 'black2', 0, loc=(-1.255, 1.5, z)))
    A += [rbox(2.16, 1.3, .05, 'glass', .05, 2, loc=(0, 1.95, 5.33)), rbox(1.7, .3, .06, 'sign', .02, 1, loc=(0, 2.78, 5.27)), rbox(1.9, .75, .05, 'glass', .04, 1, loc=(0, 2.2, -5.36)), rbox(2.3, .28, .12, 'black2', .05, 2, loc=(0, .5, 5.36)), rbox(2.3, .28, .12, 'black2', .05, 2, loc=(0, .5, -5.38)), rbox(1.6, .3, 2.4, 'white', .1, 2, loc=(0, 3.18, -1.5)), rbox(1.5, .4, .04, 'black2', 0, loc=(0, 1.1, -5.38))]
    for z in (3.0, -2.7):
        for s in (-1, 1): A.append(lathe([(0, .001), (0, .56), (.02, .56), (.02, .001)], 18, 'dark', loc=(s * 1.245 - (.02 if s < 0 else 0), .5, z)))
    return A
def van():
    P = dict(r=.36, wx=.86, zf=1.62, zr=-1.50, tuck=0, cr=(.5, .5, .6), arch=1.12, aw=.55, lip=.04, lipm='black2', S=[(2.60, .82, .42, .82, .88, .62), (2.52, .94, .32, .92, 1.0, .70), (2.2, .985, .28, 1.02, 1.14, .74), (1.62, 1.0, .27, 1.10, 1.22, .78), (1.0, 1.0, .27, 1.14, 1.22, .80), (-1.5, 1.0, .27, 1.16, 1.2, .82), (-2.4, .995, .32, 1.16, 1.2, .82), (-2.5, .96, .40, 1.12, 1.17, .80)],
      G=[(1.92, .84, 1.14, 1.20, .74), (1.78, .86, 1.14, 1.32, .74), (1.24, .90, 1.14, 1.88, .74), (1.06, .91, 1.14, 2.02, .74), (.94, .915, 1.14, 2.07, .74), (.52, .92, 1.14, 2.11, .745), (.42, .925, 1.14, 2.12, .745), (-2.30, .925, 1.14, 2.12, .75), (-2.44, .92, 1.14, 2.06, .745), (-2.49, .91, 1.14, 1.3, .745)], tg=[(1.92, 1.06)], sg=[(1.78, .52)], ccr=.7, doors=[[(1.26, 1.1), (1.28, .7), (1.2, .34), (.44, .34), (.42, .7), (.42, 1.1)], [(.42, .34), (-.95, .34), (-.98, .8), (-.98, 1.12)]])
    def cuts(pocket, **c): pocket(rbox(1.1, .22, .22, 'dark', .04, 2, (0, .76, 2.58))); pocket(rbox(1.2, .12, .2, 'dark', .04, 2, (0, .46, 2.60)))
    def more(add, both, **c):
        cc = c | dict(add=add, both=both); blamp(cc, .70, .84, .28, .22, 1, .4); both(rbox(.14, .5, .06, 'tail', .03, 2, loc=(.90, 1.06, -2.49))); add(rbox(1.5, .62, .03, 'glass', .03, 1, loc=(0, 1.62, -2.475))); add(rbox(.03, 1.6, .03, 'dark', 0, loc=(0, 1.2, -2.50))); add(rbox(1.8, .2, .1, 'black2', .04, 2, loc=(0, .42, -2.52))); mirror(cc, 1.10, 1.32, 1.42, 1.3, 'black2'); handles(cc, [(.62, .98), (-.80, .98)], 'black2'); plate(cc, .56, 1); both(rbox(.02, .06, 2.7, 'black2', 0, loc=(1.0, .70, -.8))); wipers(cc, 1.24, 1.84, .12, .12, .6)
    P['cuts'], P['more'] = cuts, more; return P
def truck():
    from npc import truck as T; return [o for o in T() if True]
def rolls(zs, x, r, w=.22, dual=False):                                                              # simple wheels that turn, for traffic
    A = []
    for z in zs:
        for s in (-1, 1):
            A.append(lathe([(-w / 2, r * .62), (-w / 2, r * .93), (-w * .3, r), (w * .3, r), (w / 2, r * .93), (w / 2, r * .62)], 18, 'rubber', loc=(s * x, r, z))); A.append(lathe([(s * w * .40, .001), (s * w * .46, r * .16), (s * w * .30, r * .22), (s * w * .34, r * .55), (s * w * .5, r * .64)], 15, ['rim', 'rimdark'], mats=[0, 0, 1, 0], loc=(s * x, r, z), sharp=20))
            for i in range(5): a = i * 2 * pi / 5; A.append(rbox(w * .10, r * .13, r * .5, 'rim', 0, loc=(s * (x + w * .42), r + sin(a) * r * .38, z + cos(a) * r * .38), rot=(-a, 0, 0)))
    return A
def wheel2(r, w, style):                                                                             # detailed wheels for the cars you drive
    A = []; q = r / .3625; P = [(-w * .40, r * .72), (-w * .48, r * .75), (-w * .53, r * .83), (-w * .52, r * .90), (-w * .47, r * .957), (-w * .42, r * .985), (-w * .36, r * .995)]; blk = style == 'steel'
    if blk:
        A.append(lathe(P + [(-x, y) for x, y in P[::-1]], 40, 'rubber', sharp=28))
        for i in range(26):
            for s in (-1, 1): a = (i + (s > 0) * .5) * 2 * pi / 26; A.append(rbox(w * .42, r * .075, r * .11, 'rubber', .006, 1, loc=(s * w * .24, cos(a) * r * 1.0, sin(a) * r * 1.0), rot=(a, 0, s * .0)))
    else:
        for c in (-.18 * w, .18 * w): P += [(c - .010, r), (c - .007, r * .97), (c + .007, r * .97), (c + .010, r)]
        A.append(lathe(P + [(-x, y) for x, y in P[6::-1]], 40, 'rubber', sharp=28))
    R = [(-w * .43, r * .72), (-w * .47, r * .74), (-w * .485, r * .72), (-w * .46, r * .69), (-w * .36, r * .66), (0, r * .64), (w * .36, r * .66), (w * .46, r * .69), (w * .485, r * .72), (w * .47, r * .74), (w * .43, r * .72)]; A.append(lathe(R, 36, ['rim', 'rimdark'], mats=[0, 0, 0, 0, 1, 1, 0, 0, 0, 0], sharp=40))
    for s in (1, -1):
        X = s * w * .30
        if style == 'five':
            for i in range(5): a = i * 2 * pi / 5; A.append(rbox(.03, r * .20, r * .56, 'rim', .010, 2, loc=(X, sin(a) * r * .40, cos(a) * r * .40), rot=(-a, 0, 0), taper=lambda x, y, z: (x, y * (.62 if z > 0 else 1), z)))
        elif style == 'eight':
            for i in range(8): a = i * 2 * pi / 8; A.append(rbox(.028, r * .10, r * .58, 'whitew', .009, 2, loc=(X, sin(a) * r * .39, cos(a) * r * .39), rot=(-a, 0, 0)))
        elif style == 'steel': A.append(lathe([(X * .4, .001), (X * .4, r * .16), (X * 1.1, r * .22), (X * 1.15, r * .34), (X * .7, r * .52), (X * .9, r * .68)], 24, 'rimdark', sharp=30)); A += [lathe([(X * 1.12, .02), (X * 1.3, .02), (X * 1.3, .001)], 7, 'nut', loc=(0, sin(a) * r * .28, cos(a) * r * .28)) for a in [i * 2 * pi / 6 for i in range(6)]]
        elif style == 'wire':
            for i in range(24): a = i * 2 * pi / 24; e = .16 if i % 2 else -.16; A.append(tube([(X * 1.25, sin(a) * r * .10, cos(a) * r * .10), (X * .5 if i % 2 else X * .9, sin(a + e) * r * .66, cos(a + e) * r * .66)], .0042, 'rim', 4))
        A.append(lathe([(X * .6, r * .17), (X * 1.2, r * .165), (X * 1.32, r * .13), (X * 1.36, .001)], 20, 'rim' if style != 'steel' else 'rimdark', sharp=30))
    return A
PLAY = {'muscle': (MUSCLE, 'five', .27), 'pico': (PICO, 'eight', .21), 'dune': (DUNE, 'steel', .29), 'lido': (LIDO, 'wire', .18)}
def npcmats():
    MATS.update({'paint': ('#ffffff', .16, .35, 'body'), 'glass': ('#0a1014', .04, .35, 'trim'), 'head': ('#fff2d2', .2, 0, 'glow'), 'tail': ('#ff1c0c', .2, 0, 'glow'), 'net': ('#16181a', .5, .4, 'trim'), 'rubber': ('#131315', .9, 0, 'roll'), 'rim': ('#a9abad', .25, .9, 'roll'), 'rimdark': ('#1b1c1f', .5, .5, 'roll'), 'body': ('#ffffff', .16, .35, 'body'), 'npane': ('#0a1014', .04, .35, 'trim'), 'nhead': ('#fff2d2', .2, 0, 'glow'), 'ntail': ('#ff1c0c', .2, 0, 'glow')})
def car1(P): return vehicle(P, 1, True) + rolls((P['zf'], P['zr']), P['wx'], P['r'], .22)
TRAFFIC = {'sedan': lambda: car1(SEDAN), 'taxi': lambda: taxi(car1(SEDAN)), 'police': lambda: police(car1(SEDAN)), 'suv': lambda: car1(SUV), 'hatch': lambda: car1(PICO), 'van': lambda: car1(van()), 'truck': lambda: truck() + rolls((-3.0, -2.0, 2.55), .98, .47, .3), 'bus': lambda: bus() + rolls((3.0, -2.7), 1.15, .5, .28)}
if __name__ == '__main__':
    import sys
    k, eye, look = sys.argv[1], eval(sys.argv[2]), eval(sys.argv[3])
    if k in PLAY:
        P, st, w = PLAY[k]; o = vehicle(P)
        for z in (P['zf'], P['zr']):
            for s in (1, -1): [move(q, (s * P['wx'], P['r'], z)) for q in wheel2(P['r'], w, st)]
    else: import npc; npcmats(); MATS['body'] = MATS['paint'] = ('#3f6c8f', .16, .35, 'body'); TRAFFIC[k]()
    print(k, sum(len(p.data.loop_triangles) if p.data.calc_loop_triangles() is None else 0 for p in bpy.data.objects if p.type == 'MESH')); shot(f'v-{k}.png', eye, look, res=(900, 480), lens=60, spp=12)
