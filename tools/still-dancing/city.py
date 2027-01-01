"""Still Dancing: the sleeping city. Everything here is invented and made from code.

blender --background --factory-startup --python city.py -- <work folder> preview|bake
  preview  renders both moods from the app's camera
  bake     writes city.glb, halos.json and raw bakes (.npy); then run city_pack.py
  live     (without --background) builds it piece by piece in an open Blender window

Blender axes: +y is behind the dancer, the app's camera stands at -y. Stage top is z = 0.
"""
import bpy, sys, os, json, math, random
import numpy as np
from mathutils import Vector

OUT, MODE = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(OUT, exist_ok=True)
random.seed(11)
R = random.random
U = random.uniform
PI = math.pi
GROUND = -.5

PURPLE, LILAC, GREEN, SOFT, WHITE = (.45, .018, 1.), (.57, .2, 1.), (.0, 1., .03), (.04, .69, .25), (.8, .78, .9)
HALOS, LIGHTS = [], []


# ---------------------------------------------------------------- mesh lists
class Mesh:
    def __init__(s, name):
        s.name, s.v, s.f, s.base, s.em, s.uv, s.cull = name, [], [], [], [], [], True

    def face(s, pts, hint, base, em=(0, 0, 0), uv=None, block=0.):
        p = [Vector(q) for q in pts]
        n = (p[1] - p[0]).cross(p[2] - p[0])
        if len(p) > 3 and n.length < 1e-9:
            n = (p[2] - p[0]).cross(p[3] - p[0])
        if n.length < 1e-9:
            return
        if uv is None:
            uv = [(0, 0)] * len(p)
        if n.dot(Vector(hint)) < 0:
            p.reverse(); uv = uv[::-1]; n = -n
        if s.cull and not seen(p, n):
            return
        i = len(s.v)
        s.v += [tuple(q) for q in p]
        s.f.append(tuple(range(i, i + len(p))))
        s.base.append((*base, block)); s.em.append((*em, 1)); s.uv += uv


EYES = [Vector((x, y, z)) for x in (-9, 0, 9) for y in (-9, 0, 9) for z in (.2, 2.4)]
def seen(p, n):
    """Only keep faces somebody standing near the stage could see."""
    c = sum(p, Vector()) / len(p)
    return any(n.dot(e - c) > 0 for e in EYES)


class Frame:
    """u along the wall, v up, d out of the wall."""
    def __init__(s, o, u, d, tone=0):
        s.o, s.u, s.d = Vector(o), Vector(u).normalized(), Vector(d).normalized()

    def at(s, u, v, d=0.):
        return s.o + s.u * u + Vector((0, 0, v)) + s.d * d

    def side(s, left, w):
        """The wall round the corner."""
        return Frame(s.at(0 if left else w, 0), -s.d if not left else s.d, s.u * (-1 if left else 1))


def box(m, F, u0, u1, v0, v1, d0, d1, base, em=(0, 0, 0), b=0., block=0., skip=''):
    c = F.at((u0 + u1) / 2, (v0 + v1) / 2, (d0 + d1) / 2)
    lo, hi = (u0, v0, d0), (u1, v1, d1)
    b = min(b, *(.45 * (hi[i] - lo[i]) for i in range(3)))
    def put(q, bl=block):
        p = [F.at(*x) for x in q]
        h = sum(p, Vector()) / len(p) - c
        m.face(p, h, base, em, [(x[0] + x[2], x[1]) for x in q], bl)
    for a in range(3):
        o = [i for i in range(3) if i != a]
        for k, name in ((0, 'lbB'[a]), (1, 'rtf'[a])):
            if name in skip:
                continue
            q = []
            for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)):
                e = [0, 0, 0]
                e[a] = hi[a] if k else lo[a]
                e[o[0]] = hi[o[0]] - b if x else lo[o[0]] + b
                e[o[1]] = hi[o[1]] - b if y else lo[o[1]] + b
                q.append(e)
            put(q)
    if b:
        for a in range(3):                       # worn, rounded edges
            i, j = [k for k in range(3) if k != a]
            for x in (0, 1):
                for y in (0, 1):
                    q = []
                    for z, w in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        e = [0, 0, 0]
                        e[a] = hi[a] - b if z else lo[a] + b
                        ei, ej = (hi[i] if x else lo[i]), (hi[j] if y else lo[j])
                        if w: ei += -b if x else b
                        else: ej += -b if y else b
                        e[i], e[j] = ei, ej
                        q.append(e)
                    put(q, 0)


def tube(m, pts, r, base, em=(0, 0, 0), n=6, cap=False):
    pts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized()
        b = t.cross(a)
        q = r[i] if isinstance(r, (list, tuple)) else r
        rings.append([p + (a * math.cos(k / n * 2 * PI) + b * math.sin(k / n * 2 * PI)) * q for k in range(n)])
    for i in range(len(pts) - 1):
        for k in range(n):
            l = (k + 1) % n
            q = [rings[i][k], rings[i][l], rings[i + 1][l], rings[i + 1][k]]
            m.face(q, sum(q, Vector()) / 4 - (pts[i] + pts[i + 1]) / 2, base, em)
    if cap:
        m.face(rings[-1], pts[-1] - pts[-2], base, em)


def cable(m, a, b, sag, r=.018, base=(.03, .03, .035), n=10):
    a, b = Vector(a), Vector(b)
    tube(m, [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)], r, base, n=4)


WORDS = {}
def word(t):
    if t not in WORDS:
        c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.resolution_u = 5; c.offset = .022
        o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o)
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        v = [(p.co.x, p.co.y) for p in me.vertices]
        x0, x1 = min(p[0] for p in v), max(p[0] for p in v); y0, y1 = min(p[1] for p in v), max(p[1] for p in v)
        WORDS[t] = ([((x - x0) / (y1 - y0), (y - y0) / (y1 - y0)) for x, y in v], [tuple(p.vertices) for p in me.polygons], (x1 - x0) / (y1 - y0))
        bpy.data.objects.remove(o)
    return WORDS[t]


def write(m, F, t, u, v, h, d, em, maxw=None, sx=1.):
    """Letters standing off a wall, centred on u."""
    P, T, w = word(t)
    if maxw and w * h * sx > maxw:
        h = maxw / (w * sx)
    for f in T:
        m.face([F.at(u + (P[i][0] - w / 2) * h * sx, v + P[i][1] * h, d) for i in f], F.d, (.05, .05, .05), em)
    return w * h * sx, h


def halo(p, size, col, power=1.):
    HALOS.append(dict(p=[round(p[0], 2), round(p[2], 2), round(-p[1], 2)], s=round(size, 2), c=[round(min(c, 1.) ** .4545, 3) for c in col], k=round(power, 2)))


def light(p, d, w, h, col, power):
    LIGHTS.append((Vector(p), Vector(d), w, h, col, power))


def times(c, k):
    return tuple(x * k for x in c)


# ---------------------------------------------------------------- pieces
GLASS = (.035, .038, .045)
METAL = (.075, .078, .085)
DARK = (.03, .031, .035)

def pane_light(chance, tint):
    if R() > chance:
        return (0, 0, 0)
    c = random.choice([tint, tint, LILAC, WHITE, SOFT if tint != SOFT else PURPLE])
    return times(c, U(.12, .55))


def room(m, F, a, b, v0, v1, d, lit):
    w, h = b - a, v1 - v0
    def q(x0, x1, y0, y1, k, base=GLASS, z=.012):
        m.face([F.at(a + w * x0, v0 + h * y0, d + z), F.at(a + w * x1, v0 + h * y0, d + z), F.at(a + w * x1, v0 + h * y1, d + z), F.at(a + w * x0, v0 + h * y1, d + z)], F.d, base, times(lit, k))
    c = [F.at(a, v0, d), F.at(b, v0, d), F.at(b, v1, d), F.at(a, v1, d)]
    m.face(c, F.d, GLASS, lit, [(0, -1), (1, -1), (1, -2), (0, -2)])       # v below zero tells the material "this is a room"
    if max(lit) < .02: return
    k = R()
    if k < .45:                                  # curtains
        for x0, x1 in ((0, U(.12, .34)), (1 - U(.12, .34), 1)):
            n = 4
            for i in range(n): q(lerp(x0, x1, i / n), lerp(x0, x1, (i + 1) / n), 0, 1, .42 if i % 2 else .28)
    elif k < .75:                                # blinds
        y = U(.35, .75); n = max(3, int((1 - y) * h / .13))
        for i in range(n): q(0, 1, lerp(y, 1, i / n), lerp(y, 1, (i + .72) / n), .3)
    if R() < .6:
        x = U(0, .55); q(x, x + U(.2, .45), 0, U(.16, .42), .05, DARK, .016)
    if R() < .14 and h > 1:                      # somebody awake
        x, r = U(.3, .7), .11; e = lambda px, py: F.at(a + w * x + px, v0 + py, d + .02)
        m.face([e(math.cos(t / 8 * 2 * PI) * r, h * .62 + math.sin(t / 8 * 2 * PI) * r * 1.2) for t in range(8)], F.d, DARK, times(lit, .03))
        m.face([e(-.24, 0), e(.24, 0), e(.22, h * .42), e(.1, h * .53), e(-.1, h * .53), e(-.22, h * .42)], F.d, DARK, times(lit, .03))


def window(m, F, u0, u1, v0, v1, wall, lit, deep=.22, bars=1, sill=True):
    """A real hole in the wall: reveal, frame, glass, sill."""
    for q, h in (([(u0, v0), (u1, v0)], (0, 1)), ([(u0, v1), (u1, v1)], (0, -1)), ([(u0, v0), (u0, v1)], (1, 0)), ([(u1, v0), (u1, v1)], (-1, 0))):
        (a, b), (c, d) = q
        m.face([F.at(a, b, 0), F.at(c, d, 0), F.at(c, d, -deep), F.at(a, b, -deep)], F.u * h[0] + Vector((0, 0, h[1])), times(wall, .8))
    n = bars + 1
    for i in range(n):
        a, b = lerp(u0, u1, i / n), lerp(u0, u1, (i + 1) / n)
        room(m, F, a, b, v0, v1, -deep, lit if R() > .15 else times(lit, .3))
        if i:
            box(m, F, a - .03, a + .03, v0, v1, -deep, -deep + .07, METAL, skip='tbB')
    if sill:
        box(m, F, u0 - .08, u1 + .08, v0 - .09, v0, 0, .13, times(wall, 1.15), skip='B')


lerp = lambda a, b, t: a + (b - a) * t


def wall(m, F, u0, u1, v0, v1, cols, rows, base, tint, chance, block=.3, ww=.56, hh=.58, bars=1, skip=(), deep=.22, sill=True):
    """A wall with holes cut for its windows."""
    def piece(a, b, c, d):
        if b - a > 1e-4 and d - c > 1e-4:
            m.face([F.at(a, c), F.at(b, c), F.at(b, d), F.at(a, d)], F.d, base, uv=[(a, c), (b, c), (b, d), (a, d)], block=block)
    cw, rh = (u1 - u0) / cols, (v1 - v0) / rows
    for j in range(rows):
        y0 = v0 + j * rh; a, b = y0 + rh * (.5 - hh / 2), y0 + rh * (.5 + hh / 2)
        piece(u0, u1, y0, a); piece(u0, u1, b, y0 + rh)
        last = u0
        for i in range(cols):
            x = u0 + (i + .5) * cw; l, r = x - cw * ww / 2, x + cw * ww / 2
            if (i, j) in skip:
                continue
            piece(last, l, a, b); last = r
            window(m, F, l, r, a, b, base, pane_light(chance, tint), deep, bars, sill)
        piece(last, u1, a, b)


def balcony(m, F, u0, u1, v, base, solid):
    box(m, F, u0, u1, v - .14, v, 0, 1.05, base, b=.02, skip='B')
    if solid:
        box(m, F, u0, u1, v, v + .82, .97, 1.05, times(base, .8), skip='Bb')
    else:
        for i in range(int((u1 - u0) / .24) + 1):
            x = min(u0 + .03 + i * .24, u1 - .03)
            box(m, F, x - .014, x + .014, v, v + .86, .98, 1.01, METAL, skip='tbB')
    box(m, F, u0, u1, v + .86, v + .92, .95, 1.06, METAL, skip='B')
    for x in (u0, u1 - .05):
        box(m, F, x, x + .05, v, v + .92, 0, 1.05, METAL, skip='Bbt')
    if R() < .6:                                 # someone lives here
        plant(m, F.at(U(u0 + .3, u1 - .3), v, .6), U(.35, .6), 7)


def ac(m, F, u, v):
    box(m, F, u - .42, u + .42, v, v + .58, .06, .46, (.16, .165, .17), b=.03, skip='B')
    c = [F.at(u - .1 + math.cos(k / 10 * 2 * PI) * .21, v + .29 + math.sin(k / 10 * 2 * PI) * .21, .465) for k in range(10)]
    m.face(c, F.d, DARK)
    tube(m, [F.at(u + .32, v, .2), F.at(u + .32, v - U(.6, 1.6), .1)], .03, DARK, n=4)


def pipe(m, F, u, v0, v1, r=.07, d=.14):
    tube(m, [F.at(u, v0, d), F.at(u, v1, d), F.at(u + .01, v1 + .12, 0)], r, METAL)
    for v in np.arange(v0 + .8, v1, 2.3):
        box(m, F, u - r * 1.6, u + r * 1.6, v, v + .09, 0, d + r * 1.25, DARK, skip='B')


def plant(m, p, h, n, col=(.045, .085, .05)):
    p = Vector(p)
    for _ in range(n):
        a = U(0, 2 * PI); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)) * h * U(.05, .1)
        k = h * U(.6, 1.1); mid = p + d * k * .25 + Vector((0, 0, k * .7)); tip = p + d * k * U(.5, .8) + Vector((0, 0, k * U(.75, 1.05)))
        c = times(col, U(.7, 1.5)); n1 = (mid - p).cross(s)
        if n1.dot(-p.to_3d()) < 0: n1 = -n1
        m.face([p - s * .4, p + s * .4, mid + s, mid - s], n1, c)
        m.face([mid - s, mid + s, tip], n1, c)


def strip(m, F, u0, u1, v0, v1, d, col, k=2.2, glow=True):
    box(m, F, u0, u1, v0, v1, d, d + .07, DARK, times(col, k), skip='B')
    if glow:
        c = F.at((u0 + u1) / 2, (v0 + v1) / 2, d + .2)
        light(c, F.d, max(u1 - u0, .1), max(v1 - v0, .1), col, 26 * max(u1 - u0, v1 - v0))


def sign_flat(m, F, u, v, w, h, t, col, d=.3):
    box(m, F, u - w / 2, u + w / 2, v, v + h, .02, d, DARK, b=.04, skip='B')
    e = .05
    for a, b, c, g in ((u - w / 2 + e, u + w / 2 - e, v + e, v + e * 2), (u - w / 2 + e, u + w / 2 - e, v + h - e * 2, v + h - e), (u - w / 2 + e, u - w / 2 + e * 2, v + e, v + h - e), (u + w / 2 - e * 2, u + w / 2 - e, v + e, v + h - e)):
        box(m, F, a, b, c, g, d, d + .03, DARK, times(SOFT if col in (PURPLE, LILAC) else LILAC, 1.5), skip='B')
    write(m, F, t, u, v + h * .24, h * .52, d + .03, times(col, 3.), w * .84)
    light(F.at(u, v + h / 2, d + .25), F.d, w, h, col, 75 * w * h)
    halo(F.at(u, v + h / 2, d + .2), max(w, h) * 1.5, col, .5)


def sign_blade(m, F, u, v, h, t, col, way):
    """A tall sign on brackets, letters stacked, turned a little towards the avenue."""
    w = 1.15; n = len(t); s = h / (n + .3); q = .5 * way; o2 = times(SOFT if col in (PURPLE, LILAC) else LILAC, 1.8)
    G = Frame(F.at(u, v, .75) - (F.u * math.cos(q) + F.d * math.sin(q)) * w / 2, F.u * math.cos(q) + F.d * math.sin(q), F.d * math.cos(q) - F.u * math.sin(q))
    for i, c in enumerate(t): write(m, G, c, w / 2, h - (i + 1) * s + .02, s * .74, .03, times(col, 3.), w * .78)
    box(m, G, 0, w, 0, h, -.2, 0, DARK, b=.03)
    for a, b, c, d in ((0, w, h, h + .06), (0, w, -.06, 0), (-.06, 0, 0, h), (w, w + .06, 0, h)): box(m, G, a, b, c, d, -.1, .04, DARK, o2)
    for y in (v + .4, v + h - .4):
        box(m, F, u - .04, u + .04, y, y + .07, 0, .32, METAL, skip='B')
    light(F.at(u, v + h / 2, 1.5), F.d, .8, h, col, 100 * h)
    halo(F.at(u, v + h / 2, .9), h * 1.25, col, .55)


def sign_ring(m, F, u, v, r, col, kind):
    """Invented shapes: ring, wave, star."""
    def line(pts, c, w=.055):
        tube(m, [F.at(u + x * r, v + y * r, .26) for x, y in pts], w, DARK, times(c, 2.8), n=5)
    circ = [(math.cos(k / 40 * 2 * PI), math.sin(k / 40 * 2 * PI)) for k in range(41)]
    line(circ, col)
    o = SOFT if col in (PURPLE, LILAC) else LILAC
    if kind == 0: line([(x * .62, y * .62) for x, y in circ], o)
    if kind == 1:
        for q in (-.25, .1, .45): line([(x, q - .1 + .13 * math.sin(x * 7)) for x in np.linspace(-.7, .7, 15)], o, .04)
    if kind == 2:
        line([(.72 * math.sin(k * 4 * PI / 5), .72 * math.cos(k * 4 * PI / 5)) for k in range(6)], o, .04)
    for x in (-.5, .5):
        tube(m, [F.at(u + x * r, v, 0), F.at(u + x * r, v, .26)], .025, METAL, n=4)
    light(F.at(u, v, .5), F.d, r * 2, r * 2, col, 150 * r * r)
    halo(F.at(u, v, .4), r * 3, col, .5)


def shop(m, F, w, h, base, col, kind):
    """Ground floor."""
    e = .3
    for a, b in ((0, e), (w - e, w)):
        box(m, F, a, b, 0, h, -.4, .08, times(base, .9), b=.03, skip='B')
    box(m, F, 0, w, h - .45, h, -.4, .14, times(base, .8), b=.03, skip='B')
    if kind == 0:                                # shutter, half raised
        top = h - .45; y = top * U(.45, .75)
        for k in range(int((top - y) / .13)):
            box(m, F, e, w - e, y + k * .13, y + k * .13 + .11, -.3, -.24, (.12, .122, .13), skip='Blr')
        room(m, F, e, w - e, 0, top, -.6, times(col, .5))
    else:
        n = max(2, int((w - 2 * e) / 1.3)); door = random.randrange(n)
        for i in range(n):
            a, b = lerp(e, w - e, i / n), lerp(e, w - e, (i + 1) / n); z = 0 if i == door else .55
            if z: box(m, F, a, b, 0, z, -.35, -.05, times(base, .7), skip='B')
            room(m, F, a, b, z, h - .45, -.3, times(random.choice([col, col, mixc(col, WHITE, .6)]), U(.35, .8)))
            box(m, F, a - .05, a + .05, 0, h - .45, -.32, -.18, METAL, skip='B')
    if R() < .7:                                 # awning
        k = .9; c = times((.1, .1, .11), U(.6, 1.6))
        m.face([F.at(.1, h - .35, .1), F.at(w - .1, h - .35, .1), F.at(w - .1, h - .8, k), F.at(.1, h - .8, k)], F.d + Vector((0, 0, 1)), c)
        m.face([F.at(.1, h - .8, k), F.at(w - .1, h - .8, k), F.at(w - .1, h - 1., k), F.at(.1, h - 1., k)], F.d, c)
        m.face([F.at(.1, h - .36, .1), F.at(w - .1, h - .36, .1), F.at(w - .1, h - .81, k), F.at(.1, h - .81, k)], Vector((0, 0, -1)), times(c, .5))
    light(F.at(w / 2, h * .45, .3), F.d, w * .8, h * .5, col, 60 * w)


def roof(m, F, w, dp, h, base):
    box(m, F, -.12, w + .12, h, h + .5, -dp - .1, .14, times(base, .9), b=.05)
    for _ in range(3):
        k = R(); u, d = U(.8, w - .8), -U(.8, min(dp, 3.) - .3)
        if k < .35:
            r = U(.5, .85); z = h + 1.3
            tube(m, [F.at(u, z, d), F.at(u, z + 1.5, d), F.at(u, z + 1.9, d)], [r, r, .08], times(METAL, 1.4), n=10)
            for x in (-.6, .6): tube(m, [F.at(u + x * r, h + .4, d), F.at(u + x * r, z, d)], .05, METAL, n=4)
        elif k < .7:
            tube(m, [F.at(u, h, d), F.at(u, h + U(2.5, 4.5), d)], .035, METAL, n=4)
            for q in (1.4, 1.9): box(m, F, u - .5, u + .5, h + q, h + q + .04, d, d + .04, METAL)
            halo(F.at(u, h + 3, d), .9, PURPLE, .5)
        else:
            box(m, F, u - .7, u + .7, h + .5, h + 1.3, d - .5, d + .5, times(METAL, 1.6), b=.05)


TONES = [(.2, .2, .21), (.145, .148, .16), (.25, .245, .25), (.11, .112, .125), (.19, .185, .2), (.16, .17, .17)]
def building(m, ang, dist, w, h, dp, style, tone, col, sign, turn=0.):
    a = math.radians(ang); r = Vector((math.sin(a), math.cos(a), 0)); t = Vector((math.cos(a), -math.sin(a), 0))
    b = math.radians(turn); u = t * math.cos(b) + r * math.sin(b); out = -(r * math.cos(b) - t * math.sin(b))
    F = Frame(r * dist - u * w / 2 + Vector((0, 0, GROUND)), u, out)
    base = TONES[tone]; g = U(3.1, 3.9); chance = U(.42, .68)
    shop(m, F, w, g, base, col, style % 2)
    L, Q = Frame(F.at(0, 0, -dp), F.d, -F.u), Frame(F.at(w, 0), -F.d, F.u)
    rows = max(2, round((h - g) / 2.9)); cols = max(2, round(w / (2.5 if style == 1 else 1.95)))
    block = (.5, .15, .9, .35, .25)[style]
    ww, hh, bars = ((.55, .62, 1), (.84, .6, 2), (.42, .6, 1), (.62, .42, 2), (.5, .55, 0))[style]
    step = rows >= 6 and style in (1, 4)
    cut = g + (h - g) * .62 if step else h
    r1 = round(rows * .62) if step else rows
    for G, W, c in ((F, w, cols), (L, dp, max(1, round(dp / 2.6))), (Q, dp, max(1, round(dp / 2.6)))):
        box(m, G, 0, W, 0, g, -.05, 0, base, block=block, skip='lrtbB') if G is not F else None
        wall(m, G, 0, W, g, cut, c, r1, base, col, chance, block, ww, hh, bars)
        if style != 2:
            for j in range(0, r1 + 1, 1 if style == 1 else 2):
                y = g + (cut - g) * j / r1; box(m, G, 0, W, y - .09, y + .09, 0, .09, times(base, 1.12), skip='Blr')
        else:
            box(m, G, 0, W, cut - .5, cut - .1, 0, .3, times(base, 1.2), b=.06, skip='B')
    for x in (0, w):                             # corner stones
        box(m, F, x - .1, x + .1, 0, cut, -.1, .1, times(base, .92), b=.04, skip='tb')
    if step:                                     # a narrower top
        roof(m, F, w, dp, cut, base); k = w * .17
        H = Frame(F.at(k, 0, -.9), F.u, F.d); W = w - 2 * k
        HL, HQ = Frame(H.at(0, 0, -dp * .7), H.d, -H.u), Frame(H.at(W, 0), -H.d, H.u)
        for G, ww2, c in ((H, W, max(2, cols - 1)), (HL, dp * .7, 2), (HQ, dp * .7, 2)):
            wall(m, G, 0, ww2, cut, h, c, rows - r1, times(base, .9), col, chance, block, ww, hh, bars)
        roof(m, H, W, dp * .7, h, base)
        strip(m, H, 0, W, h - .12, h - .04, .05, col)
    else:
        roof(m, F, w, dp, h, base)
    rh, cw = (cut - g) / r1, w / cols
    k, t2 = sign; bh = min(cut - g - .8, 1.25 * len(t2)) if k == 'blade' else 0; bu = .95 if ang > 0 else w - .95; rr = min(w * .27, 1.6)
    zone = dict(flat=(w * .08, w * .92, g, g + 1.6), blade=(bu - .75, bu + .75, g + .5, g + .9 + bh), ring=(w / 2 - rr - .1, w / 2 + rr + .1, g + (cut - g) * .55 - rr - .1, g + (cut - g) * .55 + rr + .1)).get(k, (9e9, 9e9, 0, 0))
    free = lambda a, b, c, d: b < zone[0] or a > zone[1] or d < zone[2] or c > zone[3]
    if style in (0, 4):
        for j in range(r1):
            for i in range(cols):
                if (i + j * (style == 4)) % 2 == 0 and R() < .8 and free(i * cw, (i + 1) * cw, g + j * rh, g + j * rh + rh * .16 + 1):
                    balcony(m, F, i * cw + .1, (i + 1) * cw - .1, g + j * rh + rh * .16, times(base, 1.05), R() < .4)
    for _ in range(5 if style != 1 else 2):
        i, j = random.randrange(cols), random.randrange(r1)
        u_, v_ = (i + 1) * cw if i < cols - 1 else w - .55, g + j * rh + rh * .1
        if free(u_ - .45, u_ + .45, v_, v_ + .6): ac(m, F, u_, v_)
    for x in random.sample([.25, w - .25, w * .34, w * .67], 2):
        if free(x - .1, x + .1, 0, cut): pipe(m, F, x, .2, cut - .2, U(.05, .1))
    if style in (1, 3):
        x = U(.15, .3) if ang < 0 or k != 'blade' else w - .3; strip(m, F, x, x + .07, g + .3, cut - .4, .1, col)
        strip(m, F, 0, w, g + .03, g + .1, .16, SOFT if col in (PURPLE, LILAC) else LILAC)
    if k == 'flat': sign_flat(m, F, w / 2, g + .15, w * .8, 1.25, t2, col)
    if k == 'blade': sign_blade(m, F, .95 if ang > 0 else w - .95, g + .7, min(cut - g - .8, 1.25 * len(t2)), t2, col, -1 if ang > 0 else 1)
    if k == 'ring': sign_ring(m, F, w / 2, g + (cut - g) * .55, min(w * .27, 1.6), col, t2)
    if k == 'big':                               # a word on the roof
        for x in np.linspace(.6, w - .6, 4): tube(m, [F.at(x, h + .4, -.6), F.at(x, h + 2.6, -.6)], .05, METAL, n=4)
        ln, hh2 = write(m, F, t2, w / 2, h + .9, 1.9, -.5, times(col, 3.), w * .95)
        light(F.at(w / 2, h + 1.6, -.2), F.d, w * .8, 1.6, col, 420); halo(F.at(w / 2, h + 1.6, -.3), w * 1.3, col, .5)
        for q in (.75, 2.95): box(m, F, .5, w - .5, h + q, h + q + .06, -.62, -.56, METAL)


def tower(m, ang, dist, w, h, col, tone):
    """Second row: simpler, but still walls with lit rooms."""
    a = math.radians(ang); r = Vector((math.sin(a), math.cos(a), 0)); t = Vector((math.cos(a), -math.sin(a), 0))
    F = Frame(r * dist - t * w / 2 + Vector((0, 0, GROUND)), t, -r); base = times(TONES[tone], .8)
    for G, W in ((F, w), (Frame(F.at(0, 0, -w * .8), F.d, -F.u), w * .8), (Frame(F.at(w, 0), -F.d, F.u), w * .8)):
        m.face([G.at(0, 0), G.at(W, 0), G.at(W, h), G.at(0, h)], G.d, base, uv=[(0, 0), (W, 0), (W, h), (0, h)], block=.8)
        n = int(W / 1.5); p = U(.3, .6)
        for j in range(3, int(h / 2.6)):
            for i in range(n):
                if R() < .82:
                    x, y = (i + .5) * W / n, j * 2.6; c = pane_light(p, col)
                    m.face([G.at(x - .48, y, .02), G.at(x + .48, y, .02), G.at(x + .48, y + 1.35, .02), G.at(x - .48, y + 1.35, .02)], G.d, GLASS, c)
        for j in range(2, int(h / 7.8)):
            box(m, G, 0, W, j * 7.8 - .4, j * 7.8, 0, .2, times(base, 1.2), skip='Blr')
    roof(m, F, w, w * .8, h, base)
    strip(m, F, w * .5 - .06, w * .5 + .06, h * .45, h - .5, .05, col, 1.8, False)


# ---------------------------------------------------------------- the theatre and the street
def theatre(m):
    stone = (.24, .238, .25)
    def arc(r0, r1, z0, z1, a0, a1, tone):
        """One worn block of a curved step."""
        n = max(1, round((a1 - a0) / 5)); b = .05
        P = lambda r, a, z: Vector((math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r, z))
        for i in range(n):
            p, q = lerp(a0, a1, i / n), lerp(a0, a1, (i + 1) / n); o = P(1, (p + q) / 2, 0); uv = [(p * .2, 0), (q * .2, 0), (q * .2, 1), (p * .2, 1)]
            m.face([P(r0 + b, p, z1), P(r0 + b, q, z1), P(r1, q, z1), P(r1, p, z1)], (0, 0, 1), tone, uv=uv, block=.1)
            m.face([P(r0, p, z1 - b), P(r0, q, z1 - b), P(r0 + b, q, z1), P(r0 + b, p, z1)], -o + Vector((0, 0, 1)), times(tone, 1.25))
            m.face([P(r0, p, z0), P(r0, q, z0), P(r0, q, z1 - b), P(r0, p, z1 - b)], -o, times(tone, .85), uv=uv, block=.1)
        for a, s in ((a0, -1), (a1, 1)):
            m.face([P(r0, a, z0), P(r1, a, z0), P(r1, a, z1), P(r0, a, z1)], P(1, a + s * 90, 0), times(tone, .8))
    gaps = [(-8, 9), (28, 47), (118, 242)]       # the avenue, the ramp, where the camera stands
    for k in range(3):
        a = -118.
        while a < 118:
            b = a + U(7, 15); mid = (a + b) / 2
            if not any(g0 < b and a < g1 for g0, g1 in gaps) and R() > .12 + .1 * k:
                z = GROUND + .46 * (k + 1) + U(-.03, .02); arc(10.2 + k * .95 + U(-.05, .05), 11.15 + k * .95, GROUND, z, a + .15, b - .15, times(stone, U(.75, 1.15)))
            a = b
    for ang, h, broke in ((-62, 4.6, 0), (-41, 2.1, 1), (-19, 5.2, 0), (19, 3., 1), (56, 5., 0), (77, 1.3, 1), (-88, 4.9, 0), (98, 4.7, 0)):
        a = math.radians(ang); p = Vector((math.sin(a), math.cos(a), 0)) * 8.6; c = times(stone, U(.85, 1.2)); n = 14
        z = GROUND; F = Frame(p + Vector((0, 0, z)), (math.cos(a), -math.sin(a), 0), (-math.sin(a), -math.cos(a), 0))
        box(m, F, -.5, .5, 0, .25, -.5, .5, c, b=.05); tube(m, [p + Vector((0, 0, z + .25)), p + Vector((0, 0, z + .38)), p + Vector((0, 0, z + .46))], [.44, .42, .36], c, n=n)
        for k in range(n):                       # fluted shaft
            a0, a1, am = (k / n * 2 * PI, (k + 1) / n * 2 * PI, (k + .5) / n * 2 * PI); q = lambda x, r, zz: p + Vector((math.cos(x) * r, math.sin(x) * r, zz))
            t0 = z + h + (U(-.35, .25) if broke else 0)
            for x, y, r0, r1 in ((a0, am, .34, .3), (am, a1, .3, .34)):
                m.face([q(x, r0, z + .46), q(y, r1, z + .46), q(y, r1 * .86, t0), q(x, r0 * .86, t0)], q(am, 1, 0) - p, c)
        if not broke:
            tube(m, [p + Vector((0, 0, z + h)), p + Vector((0, 0, z + h + .2))], [.3, .48], c, n=n); box(m, F, -.55, .55, h + .2, h + .45, -.55, .55, c, b=.05)
    for _ in range(46):                          # rubble
        a = math.radians(random.choice([U(-112, -10), U(11, 27), U(48, 112)])); r = U(7.5, 10); s = U(.05, .24)
        F = Frame(Vector((math.sin(a) * r, math.cos(a) * r, GROUND - .02)), (U(-1, 1), U(-1, 1), 0) if R() > .01 else (1, 0, 0), (0, 0, 0)); F.d = F.u.cross(Vector((0, 0, 1)))
        box(m, F, -s, s, 0, s * U(.7, 1.3), -s * .8, s * .8, times(stone, U(.6, 1.)), b=s * .25, skip='b')
    # stage edge
    P = lambda a, r, z: Vector((math.sin(a) * r, math.cos(a) * r, z)); n = 72
    for i in range(n):
        a, b = i / n * 2 * PI, (i + .96) / n * 2 * PI
        m.cull = False
        m.face([P(a, 7.16, GROUND), P(b, 7.16, GROUND), P(b, 7.16, -.06), P(a, 7.16, -.06)], P((a + b) / 2, 1, 0), times(stone, U(.6, 1.)))
        m.face([P(a, 7.16, -.06), P(b, 7.16, -.06), P(b, 7.1, .004), P(a, 7.1, .004)], P((a + b) / 2, 1, 1), times(stone, 1.3))
        m.cull = True
    for a0, a1 in ((-112, -12), (48, 112)):      # light in the stage edge
        m.cull = False
        for k in range(int((a1 - a0) / 4)):
            a, b = math.radians(a0 + k * 4 + .3), math.radians(a0 + k * 4 + 3.7)
            m.face([P(a, 7.03, .006), P(b, 7.03, .006), P(b, 7.08, .006), P(a, 7.08, .006)], (0, 0, 1), DARK, times(LILAC if a0 < 0 else SOFT, 2.4))
        m.cull = True


def ramp(m):
    """Empty, lit, and wide enough for a wheelchair (1 in 12)."""
    a = math.radians(37.5); r = Vector((math.sin(a), math.cos(a), 0)); t = Vector((math.cos(a), -math.sin(a), 0)); w = .95; L = 6.
    P = lambda s, x, z: r * (7.12 + s * L) + t * x + Vector((0, 0, lerp(.0, GROUND, s) + z)); c = (.3, .3, .32)
    n = 8
    for i in range(n):
        a0, a1 = i / n, (i + .97) / n
        m.face([P(a0, -w, .01), P(a1, -w, .01), P(a1, w, .01), P(a0, w, .01)], (0, 0, 1), times(c, U(.85, 1.1)))
    for s in (-1, 1):
        m.face([P(0, w * s, 0), P(1, w * s, 0), P(1, w * s, -.02), P(0, w * s, -.5)], t * s, times(c, .6))
        tube(m, [P(0, w * s, .07), P(1, w * s, .07)], .035, DARK, times(GREEN, 1.6), n=5)
        for z, q in ((.95, .035), (.55, .022)):
            tube(m, [P(0, w * s, z), P(1, w * s, z), P(1.05, w * s, z - .1)], q, (.3, .3, .31), n=6)
        for i in range(7):
            tube(m, [P(i / 6, w * s, 0), P(i / 6, w * s, .95)], .025, (.3, .3, .31), n=5)
    F = Frame(r * 7.5 + t * (w + .55) + Vector((0, 0, GROUND)), t, -r); g = times(GREEN, 2.6); z = 1.75
    tube(m, [F.at(0, 0, 0), F.at(0, z, 0)], .04, METAL, n=6); box(m, F, -.42, .42, z - .06, z + .86, -.06, 0, DARK, b=.03)
    line = lambda pts, k=.035: tube(m, [F.at(x, z + y, .03) for x, y in pts], k, DARK, g, n=5)
    line([(.02 + .2 * math.cos(x), .24 + .2 * math.sin(x)) for x in np.linspace(-3.6, .75, 14)]); line([(-.06, .58), (-.03, .34), (.17, .34), (.27, .1)], .04); line([(-.05, .48), (.14, .48)], .03)
    m.face([F.at(-.08 + math.cos(k / 10 * 2 * PI) * .065, z + .69 + math.sin(k / 10 * 2 * PI) * .065, .03) for k in range(10)], F.d, DARK, g); halo(F.at(0, z + .4, .1), 1.5, SOFT, .5)
    for s in (.25, .75):
        light(P(s, 0, .5), (0, 0, -1), 1.6, 2.5, SOFT, 45)
    halo(P(.4, 0, .25), 3.2, SOFT, .45)


def props(m):
    def rail(a0, a1, r):
        n = max(2, round(math.radians(a1 - a0) * r / .28)); P = lambda a, z: Vector((math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r, z))
        c = (.11, .113, .12); A = [lerp(a0, a1, i / n) for i in range(n + 1)]
        for z, q in ((1.02, .035), (.16, .022)): tube(m, [P(a, GROUND + z) for a in A[::2] + ([A[-1]] if n % 2 else [])], q, c, n=5)
        for i, a in enumerate(A): tube(m, [P(a, GROUND), P(a, GROUND + (1.1 if i % 6 == 0 else 1.))], .035 if i % 6 == 0 else .013, c, n=4)
    for a0, a1 in ((-34, -11), (-83, -60), (12, 27), (62, 84), (-110, -96)): rail(a0, a1, 14.2)
    tops = []
    for a, h in ((-27, 4.6), (-54, 5.1), (24.5, 4.8), (52, 4.4), (-82, 5.), (84, 4.9), (-150, 5), (150, 5), (-7.6, 4.3), (7.9, 4.5)):
        q = math.radians(a); r = Vector((math.sin(q), math.cos(q), 0)); p = r * 13.6 + Vector((0, 0, GROUND)); up = Vector((0, 0, 1))
        col = LILAC if a < 0 else SOFT
        tube(m, [p, p + up * .5, p + up * .55, p + up * h], [.13, .11, .06, .05], METAL, n=8)
        tube(m, [p + up * h, p + up * (h + .35) - r * .25, p + up * (h + .4) - r * .9], .04, METAL, n=6)
        F = Frame(p + up * (h + .28) - r * 1.25, (math.cos(q), -math.sin(q), 0), -r)
        box(m, F, -.16, .16, .03, .12, -.4, .4, METAL, b=.02); box(m, F, -.12, .12, 0, .03, -.34, .34, DARK, times(mixc(col, WHITE, .35), 3.))
        light(F.at(0, -.05, 0), (0, 0, -1), .3, .8, mixc(col, WHITE, .25), 170); halo(F.at(0, 0, 0), 1.9, mixc(col, WHITE, .3), .8); tops.append(p + up * h)
    for i, j, s in ((0, 1, .9), (8, 9, .5), (2, 3, .8), (1, 4, 1.1), (3, 5, 1.), (0, 8, .6), (9, 2, .6)): cable(m, tops[i], tops[j], s); cable(m, tops[i] - Vector((0, 0, .25)), tops[j] - Vector((0, 0, .18)), s * 1.25)
    for t, a, r, z, s in ((1, -46, 19, 8, 1.6), (0, -24, 18, 9, 1.4), (2, 32, 19, 9, 1.6), (3, 62, 19, 8, 1.4)): cable(m, tops[t], Vector((math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r, z)), s)
    def bulbs(a, b, sag, n):
        a, b = Vector(a), Vector(b); cable(m, a, b, sag, .012)
        for i in range(1, n):
            q = a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n) + .1)); c = LILAC if i % 2 else SOFT; rr = .042
            tube(m, [q + Vector((0, 0, .09)), q + Vector((0, 0, .03)), q - Vector((0, 0, .05)), q - Vector((0, 0, .09))], [.02, rr, rr, .01], DARK, times(c, 2.6), n=6)
            if i % 3 == 0: halo(q, .5, c, .5)
    top = lambda a, h: Vector((math.sin(math.radians(a)) * 8.6, math.cos(math.radians(a)) * 8.6, GROUND + h + .42))
    bulbs(top(-62, 4.6), top(-19, 5.2), .8, 16); bulbs(top(-88, 4.9), top(-62, 4.6), .5, 9); bulbs(top(56, 5.), top(98, 4.7), .7, 15); bulbs(top(56, 5.), tops[2], .6, 12); bulbs(top(-19, 5.2), tops[8], .35, 9)
    for a, n, tw in ((-32, 3, 12), (51.5, 3, -10), (-71, 2, 20), (72, 2, -14)):   # old speakers
        q = math.radians(a + tw * .2); r = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0)); b = math.radians(a + tw)
        F = Frame(r * 9.7 + Vector((0, 0, GROUND)), (math.cos(b), -math.sin(b), 0), (-math.sin(b), -math.cos(b), 0))
        for k in range(n):
            o = U(-.06, .06); z = k * .92; box(m, F, -.42 + o, .42 + o, z, z + .9, -.35, .35, (.055, .055, .06), b=.03)
            for y, rr in ((.33, .28), (.72, .12)):
                C = lambda rr, d: [F.at(o + math.cos(i / 16 * 2 * PI) * rr, z + y + math.sin(i / 16 * 2 * PI) * rr, d) for i in range(16)]
                A, B, D = C(rr, .36), C(rr * .86, .385), C(rr * .35, .3)
                for i in range(16):
                    j = (i + 1) % 16; m.face([A[i], A[j], B[j], B[i]], F.d, (.2, .2, .21)); m.face([B[i], B[j], D[j], D[i]], F.d, (.025, .025, .028))
                m.face(D, F.d, (.09, .09, .1))
        box(m, F, .3, .34, .78, .82, .35, .37, DARK, times(GREEN, 3.))
    for _ in range(90):                          # green pushing through the stone
        a = random.choice([U(-115, -11), U(10, 27), U(49, 115)]); r = random.choice([U(7.25, 7.5), U(9.9, 10.2), U(13.2, 14.6), U(8, 9)]); q = math.radians(a)
        plant(m, (math.sin(q) * r, math.cos(q) * r, GROUND), U(.18, .55), 6)
    for a in (-5.6, 6.2):                        # bollards at the avenue
        for r in (15, 18.5, 22): p = Vector((math.sin(math.radians(a)) * r, math.cos(math.radians(a)) * r, GROUND)); tube(m, [p, p + Vector((0, 0, .8)), p + Vector((0, 0, .86))], [.1, .09, .03], METAL, n=8); tube(m, [p + Vector((0, 0, .62)), p + Vector((0, 0, .7))], .1, DARK, times(LILAC if a < 0 else SOFT, 2.), n=8)


mixc = lambda a, b, t: tuple(lerp(x, y, t) for x, y in zip(a, b))


NEAR = [(-15.5, 21., 6.2, 10.6, 7, 0, 1, PURPLE, ('blade', 'DANCE'), 7), (16.5, 20.5, 5.8, 8.2, 7, 2, 2, SOFT, ('blade', 'MOVE'), -8),
        (-33.5, 18.5, 6.6, 7.4, 6, 3, 4, SOFT, ('big', 'MOVE'), -4), (35, 19.5, 6.8, 12.6, 7, 1, 3, PURPLE, ('flat', 'STILL'), 5),
        (-53, 18., 6., 12.8, 6, 4, 0, LILAC, ('flat', 'STILL'), 6), (54.5, 18., 6.4, 8., 6, 0, 5, SOFT, ('ring', 1), -5),
        (-73, 17.5, 7., 9., 6, 2, 5, PURPLE, ('ring', 0), -3), (75.5, 18., 7., 11.5, 6, 4, 1, LILAC, ('blade', 'DANCE'), 4)]
BACK = [(-95, 18, 7.2, 11, 5, 1, 2, SOFT, ('flat', 'DANCE'), 3), (98, 17.5, 7., 8, 5, 3, 4, PURPLE, ('ring', 2), -4), (-119, 18.5, 7., 12, 5, 0, 3, LILAC, ('blade', 'MOVE'), 0),
        (121, 18, 7.4, 10, 5, 2, 0, SOFT, ('big', 'MOVE'), 3), (-143, 18, 7., 8.5, 5, 3, 1, PURPLE, ('ring', 1), 2), (145, 18.5, 7.2, 12, 5, 1, 5, LILAC, ('flat', 'STILL'), 0),
        (-167, 18, 7.2, 10, 5, 4, 2, SOFT, ('blade', 'STILL'), 0), (170, 18, 7.6, 9, 5, 0, 4, PURPLE, ('flat', 'DANCE'), 0)]
TOWERS = [(-10.5, 46, 7, 15), (11.5, 50, 8, 21), (-24, 34, 6.5, 19), (26, 36, 7, 14.5), (-43, 33, 7, 15.5), (45, 33, 7, 20), (-63, 32, 7.5, 21), (65, 32, 7.5, 16), (-85, 31, 8, 18), (87, 31, 8, 21),
          (-108, 30, 8, 20), (110, 30, 8, 16), (-133, 30, 8, 17), (134, 30, 8, 21), (-156, 30, 8, 20), (157, 30, 8, 16), (180, 31, 8, 19)]


def skyline(m):
    for i in range(84):
        a = math.radians(i / 84 * 360 + U(-1.6, 1.6)); d = U(66, 104)
        if abs(math.sin(a)) < .07 and math.cos(a) > 0: d = U(92, 108)
        r = Vector((math.sin(a), math.cos(a), 0)); t = Vector((math.cos(a), -math.sin(a), 0)); w, h = U(5, 11), U(11, 30) * d / 85
        F = Frame(r * d - t * w / 2 + Vector((0, 0, GROUND)), t, -r); base = times(TONES[i % 6], .7); col = (PURPLE, SOFT, LILAC)[i % 3]
        for G, W in ((F, w), (Frame(F.at(0, 0, -5), F.d, -F.u), 5), (Frame(F.at(w, 0), -F.d, F.u), 5)):
            m.face([G.at(0, 0), G.at(W, 0), G.at(W, h), G.at(0, h)], G.d, base, uv=[(0, 0), (W, 0), (W, h), (0, h)], block=.5)
        if R() < .5: box(m, F, w * .3, w * .7, h, h + U(1, 4), -3, -.5, base)
        if R() < .4: tube(m, [F.at(w / 2, h, -1), F.at(w / 2, h + U(3, 7), -1)], .09, METAL, n=4)
        for _ in range(int(w * h * .16)):
            x, y = (random.randrange(int(w / .9)) + .5) * .9, random.randrange(3, max(4, int(h / 1.7))) * 1.7
            if x < w - .4 and y < h - 1: m.face([F.at(x - .3, y, .05), F.at(x + .3, y, .05), F.at(x + .3, y + .8, .05), F.at(x - .3, y + .8, .05)], F.d, GLASS, times(random.choice([col, LILAC, SOFT, WHITE]), U(.2, .8)))


def pieces():
    """(group, piece name, maker) in the order you would walk outwards."""
    yield 'props', 'theatre', theatre; yield 'props', 'ramp', ramp
    for i, q in enumerate(NEAR): yield 'near', f'building {i + 1}', lambda m, q=q: building(m, *q)
    yield 'props', 'street', props
    for i, q in enumerate(BACK): yield 'back', f'behind {i + 1}', lambda m, q=q: building(m, *q)
    for i, (a, d, w, h) in enumerate(TOWERS): yield 'back', f'tower {i + 1}', lambda m, a=a, d=d, w=w, h=h, i=i: tower(m, a, d, w, h, (PURPLE, SOFT, LILAC)[i % 3], i % 6)
    yield 'far', 'skyline', skyline


def build():
    M = {n: Mesh(n) for n in ('near', 'back', 'props', 'far')}
    for g, _, f in pieces(): f(M[g])
    return list(M.values())


# ---------------------------------------------------------------- materials
def material():
    mt = bpy.data.materials.new('city'); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; N.clear()
    def nd(t, **k):
        n = N.new(t)
        for a, b in k.items():
            if a.startswith('i_'): n.inputs[int(a[2:]) if a[2:].isdigit() else a[2:]].default_value = b
            else: setattr(n, a, b)
        return n
    attr = lambda s: nd('ShaderNodeAttribute', attribute_name=s)
    base, em, uv, geo = attr('base'), attr('em'), attr('wall'), nd('ShaderNodeNewGeometry')
    def noise(scale, squash, detail):
        mp = nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value = squash; L.new(geo.outputs['Position'], mp.inputs[0])
        n = nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; L.new(mp.outputs[0], n.inputs['Vector']); return n
    def ramp_(src, a, b, c, d):
        r = nd('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = a, b, c, d; L.new(src, r.inputs[0]); return r.outputs[0]
    def mul(a, b):
        m = nd('ShaderNodeMath', operation='MULTIPLY'); L.new(a, m.inputs[0]); L.new(b, m.inputs[1]); return m.outputs[0]
    big = ramp_(noise(.55, (1, 1, 1), 6).outputs[0], .3, .7, .55, 1.3)
    streak = ramp_(noise(2.2, (1.6, 1.6, .1), 5).outputs[0], .38, .66, .5, 1.12)     # rain stains running down
    fine = ramp_(noise(9, (1, 1, 1), 4).outputs[0], .25, .75, .75, 1.2)
    br = nd('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = .02; br.inputs['Brick Width'].default_value = 1.15; br.inputs['Row Height'].default_value = .48
    br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (.74, .74, .74, 1); br.inputs['Mortar'].default_value = (.28, .28, .28, 1); L.new(uv.outputs['Vector'], br.inputs['Vector'])
    bm = nd('ShaderNodeMix', data_type='RGBA'); L.new(base.outputs['Alpha'], bm.inputs[0]); bm.inputs[6].default_value = (1, 1, 1, 1); L.new(br.outputs['Color'], bm.inputs[7])
    tone = nd('ShaderNodeVectorMath', operation='SCALE'); L.new(base.outputs['Color'], tone.inputs[0]); L.new(mul(mul(big, streak), fine), tone.inputs['Scale'])
    col = nd('ShaderNodeVectorMath', operation='MULTIPLY'); L.new(tone.outputs[0], col.inputs[0]); L.new(bm.outputs[2], col.inputs[1])
    dif = nd('ShaderNodeBsdfDiffuse'); L.new(col.outputs[0], dif.inputs[0])
    sp = nd('ShaderNodeSeparateXYZ'); L.new(uv.outputs['Vector'], sp.inputs[0])
    room = mul(ramp_(noise(.9, (1, 1, 1), 1).outputs[0], .3, .7, .8, 1.15), ramp_(sp.outputs[1], -1, -2, .38, 1.25))      # lit from a ceiling lamp
    g = nd('ShaderNodeValue'); g.name = 'awake'; g.outputs[0].default_value = 1
    e = nd('ShaderNodeEmission'); L.new(em.outputs['Color'], e.inputs[0])
    flat = nd('ShaderNodeMath', operation='LESS_THAN'); L.new(sp.outputs[1], flat.inputs[0]); flat.inputs[1].default_value = -.5
    pick = nd('ShaderNodeMix'); L.new(flat.outputs[0], pick.inputs[0]); pick.inputs[2].default_value = 1; L.new(room, pick.inputs[3]); L.new(mul(pick.outputs[0], g.outputs[0]), e.inputs[1])
    add = nd('ShaderNodeAddShader'); L.new(dif.outputs[0], add.inputs[0]); L.new(e.outputs[0], add.inputs[1]); o = nd('ShaderNodeOutputMaterial'); L.new(add.outputs[0], o.inputs[0])
    mt.cycles.emission_sampling = 'NONE'
    return mt


def ground_material(name, img):
    """Albedo painted in numpy; Blender only bakes the light that falls on it."""
    mt = bpy.data.materials.new(name); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); d = N.new('ShaderNodeBsdfDiffuse'); N.remove(b)
    t = N.new('ShaderNodeTexImage'); t.image = img; L.new(t.outputs[0], d.inputs[0]); L.new(d.outputs[0], o.inputs[0]); return mt


def to_object(m, mt):
    me = bpy.data.meshes.new(m.name); me.from_pydata(m.v, [], m.f); me.materials.append(mt)
    for n, data, dom, kind, k in (('base', m.base, 'FACE', 'FLOAT_COLOR', 'color'), ('em', m.em, 'FACE', 'FLOAT_COLOR', 'color'), ('wall', [(*u, 0) for u in m.uv], 'POINT', 'FLOAT_VECTOR', 'vector')):
        a = me.attributes.new(n, kind, dom); a.data.foreach_set(k, np.array(data, 'f').ravel())
    o = bpy.data.objects.new(m.name, me); bpy.context.collection.objects.link(o); return o


def disc(name, r0, r1, z, mt, n=96):
    """Flat ground. UV is a straight top-down map so the painted stone lines up."""
    v, f, uv = [], [], []
    rings = [r0, r1] if r0 else [0, r1]
    for r in rings:
        for i in range(n): a = i / n * 2 * PI; v.append((math.sin(a) * r, math.cos(a) * r, z))
    for i in range(n): j = (i + 1) % n; f.append((i, j, n + j, n + i)[::-1] if r0 else (0, n + j, n + i)[::-1])
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mt); me.update()
    if me.polygons[0].normal.z < 0: me.flip_normals()
    l = me.uv_layers.new(name='UVMap')
    for q in me.loops: p = v[q.vertex_index]; l.data[q.index].uv = (.5 + p[0] / (2 * r1), .5 + p[1] / (2 * r1))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


STAGE_R, PLAZA_R = 7.1, 40.
def load_img(n):
    i = bpy.data.images.load(os.path.join(OUT, n)); return i


# ---------------------------------------------------------------- light
def lights():
    A, B = [], []
    def area(p, d, w, h, c, e, to, spread=PI):
        if to is B and e < 1: return
        l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.color, l.energy, l.spread = w, h, c, e, spread
        o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); to.append(o); return o
    area((-14, 30, 34), (.3, -.75, -.8), 14, 14, (.9, .93, 1), 12000, A)                # a grey moon
    area((0, 0, 9), (0, 0, -1), 2.5, 2.5, (.95, .96, 1), 260, A, 1.3)
    area((-14, 30, 34), (.3, -.75, -.8), 14, 14, (.62, .5, 1), 5200, B)
    area((0, 0, 9), (0, 0, -1), 2.5, 2.5, (1, .96, .95), 700, B, 1.25)                 # her spotlight
    area((-17, 2, 15), (1, 0, -.8), 9, 9, LILAC, 1500, B); area((17, 2, 15), (-1, 0, -.8), 9, 9, SOFT, 1500, B)
    for p, d, w, h, c, e in LIGHTS:
        m = max(c); area(p + d.normalized() * .02, d, max(w, .15), max(h, .15), c, e * 1.15, B)
    return A, B


def mood(A, B, awake, world):
    for o in A: o.hide_render = awake
    for o in B: o.hide_render = not awake
    world.color = (.2, .206, .22) if not awake else (.05, .032, .078)
    bpy.data.materials['city'].node_tree.nodes['awake'].outputs[0].default_value = 1. if awake else 0.


def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 3
    s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = False
    mt = material(); floor = lambda: [disc('stage', 0, STAGE_R, 0, ground_material('stage', load_img('stage_albedo.png'))), disc('plaza', STAGE_R, PLAZA_R, GROUND, ground_material('plaza', load_img('plaza_albedo.png')))]
    sky(s)
    if MODE == 'live': return live(s, w, mt, floor)
    meshes = build(); objs = [to_object(m, mt) for m in meshes]
    for m, o in zip(meshes, objs): print('MESH', m.name, 'faces', len(m.f), 'tris', sum(len(f) - 2 for f in m.f), 'verts', len(m.v))
    stage, plaza = floor()
    A, B = lights(); print('LIGHTS', len(B), 'HALOS', len(HALOS))
    json.dump(HALOS, open(os.path.join(OUT, 'halos.json'), 'w'))
    (preview if MODE == 'preview' else bake)(s, w, objs + [stage, plaza], A, B)


def sky(s):
    """Only for looking at it in Blender; the app draws its own sky."""
    mt = bpy.data.materials.new('moon'); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; N.clear(); e, o = N.new('ShaderNodeEmission'), N.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (.62, .55, .8, 1); L.new(e.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=9, location=(-34, 150, 58), segments=48, ring_count=24); m = bpy.context.object; m.name = 'moon'; m.data.materials.append(mt); m.visible_diffuse = False


def camera(s):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); s.camera = o; c.sensor_fit = 'VERTICAL'; c.angle = math.radians(40); c.clip_end = 300
    o.location = (0, -5.5, 1.2); o.rotation_euler = (Vector((0, 5.5, -.2))).to_track_quat('-Z', 'Y').to_euler(); c.shift_y = .16; return c, o


def live(s, w, mt, floor):
    """Put the pieces down one at a time so somebody can watch."""
    s.render.resolution_x, s.render.resolution_y = 1100, 620; camera(s); w.color = (.03, .025, .05)
    for area_ in bpy.context.screen.areas:
        if area_.type == 'VIEW_3D':
            sp = area_.spaces[0]; sp.shading.type = 'MATERIAL'; sp.shading.use_scene_world = True; sp.shading.use_scene_lights = True; sp.overlay.show_overlays = False; sp.region_3d.view_perspective = 'CAMERA'; sp.show_region_ui = False; sp.clip_end = 400
    def key(p, e, c):
        l = bpy.data.lights.new('live', 'SUN'); l.energy, l.color = e, c; o = bpy.data.objects.new('live', l); o.rotation_euler = Vector(p).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
    key((.8, .7, -.6), .9, LILAC); key((-.8, .7, -.6), .9, (.3, 1, .6)); key((0, .6, -1), .5, (1, 1, 1))
    todo = pieces(); floor(); n = [0]
    def step():
        try: g, name, f = next(todo)
        except StopIteration: print('LIVE DONE', n[0], flush=True); return None
        m = Mesh(name); f(m); to_object(m, mt); n[0] += 1; print('LIVE', name, flush=True); return .6
    bpy.app.timers.register(step, first_interval=4)


def preview(s, w, objs, A, B):
    c, o = camera(s)
    s.render.resolution_x, s.render.resolution_y = 1100, 620; s.cycles.samples = 32; s.cycles.use_denoising = True
    for name, p, t, sh in (('front', (0, -5.5, 1.2), (0, 0, 1), -.16), ('left', (1.2, -5.4, 1.2), (-5, 4, 1.3), -.16), ('right', (-1.2, -5.4, 1.2), (5, 4, 1.3), -.16)):
        o.location = p; o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.shift_y = -sh
        for k in ((0, 1) if name == 'front' else (1,)):
            mood(A, B, bool(k), w); s.render.filepath = os.path.join(OUT, f'pv_{name}_{"AB"[k]}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', s.render.filepath, flush=True)


def bake(s, w, objs, A, B):
    def sel(o):
        for x in bpy.data.objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
    size = dict(near=(4096, 2048), back=(2048, 1024), props=(2048, 2048), far=(1024, 512), stage=(0, 1024), plaza=(0, 1024))
    for o in objs[:4]:
        sel(o); o.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0005)
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0006, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); print('UV', o.name, flush=True)
    def run(o, kind, px, spp, flt=None, tag=''):
        if os.path.exists(os.path.join(OUT, f'{o.name}_{tag}.npy')) and not (MODE == 'check' and o.name == 'far' and tag == 'em'): return   # carry on after a stop
        if MODE == 'check': tag += '_check'
        im = bpy.data.images.new('b', px, px, alpha=False, float_buffer=True); nt = o.data.materials[0].node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im
        for x in nt.nodes: x.select = False
        n.select = True; nt.nodes.active = n; sel(o); s.cycles.samples = spp; kw = dict(pass_filter=flt) if flt else {}
        bpy.ops.object.bake(type=kind, margin=max(3, px // 512), use_clear=True, **kw)
        a = np.empty(px * px * 4, 'f'); im.pixels.foreach_get(a); np.save(os.path.join(OUT, f'{o.name}_{tag}.npy'), a.reshape(px, px, 4)[::-1, :, :3].astype('f2')); nt.nodes.remove(n); bpy.data.images.remove(im); print('BAKED', o.name, tag, flush=True)
    for o in objs:
        c, l = size[o.name]
        if c: mood(A, B, True, w); run(o, 'DIFFUSE', c, 4, {'COLOR'}, 'col'); run(o, 'EMIT', c, 4, None, 'em')
        for k in (0, 1): mood(A, B, bool(k), w); run(o, 'DIFFUSE', l, 96 if o.name in ('stage', 'plaza') else 48, {'DIRECT', 'INDIRECT'}, 'light' + 'AB'[k])
    for o in objs:
        for a in ('base', 'em', 'wall'):
            if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
        o.data.materials.clear()
    for x in bpy.data.objects: x.select_set(x in objs)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'city.glb'), use_selection=True, export_normals=False, export_materials='NONE', export_apply=True)
    print('DONE', os.path.getsize(os.path.join(OUT, 'city.glb')) // 1024, 'KB')


main()
