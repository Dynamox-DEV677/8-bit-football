# Bakes the new cars, traffic, people and places. usage: bake2.py part out
from kit import *; import sys, time, os
part, out = sys.argv[1], sys.argv[2]; idx, blob = {}, bytearray(); os.makedirs(out, exist_ok=True)
def emit(name, objs, uv=None, k=8, lift=0, **ao):                                                 # lift: big flat walls keep some light at the bottom
    t = time.time(); G = arrays(objs, uv); occlusion(G, **ao)
    for d in G.values(): d['a'] = lift + (1 - lift) * d['a']
    n = {g: pack(name, g, d, idx, blob, k) for g, d in G.items()}; print(name, n, sum(n.values()), round(time.time() - t, 1), flush=True); clear()
def low(objs, r):                                                                                    # far version: fewer triangles, small parts dropped
    K = []
    for o in objs:
        d = [max(v.co[i] for v in o.data.vertices) - min(v.co[i] for v in o.data.vertices) for i in range(3)]
        if sorted(d)[1] < .035 and max(d) < .5: bpy.data.objects.remove(o); continue
        if len(o.data.polygons) > 40:
            if o.data.has_custom_normals: o.data.normals_split_custom_set(((0, 0, 0),) * len(o.data.loops))
            mod(o, 'DECIMATE', ratio=r); apply(o); shade(o, 50)
        K.append(o)
    return K
def wheelL(r, w, st):
    A = [lathe([(-w * .45, r * .7), (-w / 2, r * .92), (-w * .3, r), (w * .3, r), (w / 2, r * .92), (w * .45, r * .7)], 20, 'rubber')]
    for s in (1, -1):
        A.append(lathe([(s * w * .12, .001), (s * w * .12, r * .6), (s * w * .46, r * .68), (s * w * .47, r * .74)], 16, ['rimdark', 'rim'], mats=[0, 1, 1], sharp=20)); n = {'five': 5, 'eight': 8, 'steel': 0, 'wire': 12}[st]
        for i in range(n): a = i * 2 * pi / n; A.append(rbox(w * .12, r * (.19 if n == 5 else .09 if n == 8 else .02), r * .55, 'whitew' if n == 8 else 'rim', 0, loc=(s * w * .32, sin(a) * r * .39, cos(a) * r * .39), rot=(-a, 0, 0)))
        if not n: A.append(lathe([(s * w * .15, .001), (s * w * .36, r * .22), (s * w * .38, r * .34), (s * w * .2, r * .55)], 14, 'rimdark', sharp=30))
        else: A.append(lathe([(s * w * .3, r * .16), (s * w * .4, r * .12), (s * w * .4, .001)], 10, 'rim'))
    return A
if part.startswith('car-'):
    import fleet; k = part[4:]; P, st, w = fleet.PLAY[k]; hi = out.endswith('hi')
    if hi: emit(k, fleet.vehicle(P), rays=30, dist=.9, ground=0.0, k=32); emit(k + 'W', fleet.wheel2(P['r'], w, st), rays=20, dist=.25)
    else: emit(k + 'L', fleet.vehicle(P, 1), rays=18, dist=.9, ground=0.0, k=32); emit(k + 'WL', wheelL(P['r'], w, st), rays=16, dist=.25)
elif part.startswith('traffic'):
    import fleet, npc; fleet.npcmats(); MATS['body'] = MATS['paint']; ks = list(fleet.TRAFFIC)
    for k in ks[int(part[7:])::2]:
        emit(k, fleet.TRAFFIC[k](), rays=24, dist=1.1, ground=0.0); emit(k + 'L', low(fleet.TRAFFIC[k](), .2), rays=16, dist=1.1, ground=0.0)
elif part == 'people':
    import people
    for k, f in people.ALL.items(): emit(k, f(), rays=28, dist=.35, ground=0.0); emit(k + 'L', low(f(), .22), rays=16, dist=.35, ground=0.0)
else:
    import props, places; n = int(part[6:]); ks = list(places.ALL)
    for m in ('log',): MATS[m] = ('#ffffff', .85, 0, 'bark')
    for k in ks[n::2]:
        f, d, s = places.ALL[k]; emit(k, f(), props.boxuv(s), 16 if k not in ('garage', 'fuel', 'hut', 'hutL') else 32, rays=22, dist=d, ground=0.0, skip=('glow',), lift=.45 if k not in ('cone', 'barrier', 'hay', 'garage') else .15)
json.dump(idx, open(f'{out}/{part}.json', 'w')); open(f'{out}/{part}.bin', 'wb').write(blob); print(part, len(blob) >> 10, 'KB')
