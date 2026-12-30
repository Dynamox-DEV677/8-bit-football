from kit import *; import car, props, sys, time, os
part, out = sys.argv[1], sys.argv[2]; idx, blob = {}, bytearray(); os.makedirs(out, exist_ok=True)
def low(objs, r):
    K = []
    for o in objs:
        d = o.dimensions if 0 else Vector([max(v.co[i] for v in o.data.vertices) - min(v.co[i] for v in o.data.vertices) for i in range(3)])
        if sorted(d)[1] < .03 and max(d) < .3: continue
        if len(o.data.polygons) > 60: 
            if len(o.data.polygons) > 90: o.data.normals_split_custom_set(((0, 0, 0),) * len(o.data.loops)) if o.data.has_custom_normals else None
            mod(o, 'DECIMATE', ratio=r); apply(o); shade(o, 42)
        K.append(o)
    return K
def emit(name, objs, uv=None, k=8, **ao):
    t = time.time(); G = arrays(objs, uv); occlusion(G, **ao); n = {g: pack(name, g, d, idx, blob, k) for g, d in G.items()}; print(name, n, sum(n.values()), round(time.time() - t, 1), flush=True); clear()
if part == 'car':
    A = car.build(); 
    for o in A:                                                                             # tidy flat panels from the subdivision, invisible at any distance
        if len(o.data.polygons) > 3000: pass
    emit('car', A, rays=48, dist=.9, ground=0.0, k=32); emit('carL', low(car.build(), .32), rays=20, dist=.9, ground=0.0, k=32); emit('wheel', car.wheel(), rays=36, dist=.25); emit('wheelL', low(car.wheel(), .22), rays=20, dist=.25); emit('disc', car.disc(), rays=16, dist=.1)
else:
    for n, (f, d, k) in props.ALL.items():
        if part == 'a' and n not in ('house0', 'house1', 'pylon', 'arch') or part == 'b' and n in ('house0', 'house1', 'pylon', 'arch'):
            objs = f(); uv = props.boxuv(k) if n not in ('pine', 'pineL', 'cypress', 'cypressL', 'palm', 'palmL', 'bush') else None
            if n.startswith('house'):
                q = uv; uv = lambda g, p, nn, u, q=q: u if g == 'roof' and np.abs(u).sum() > 0 else q(g, p, nn, u)
            emit(n, objs, uv, 64 if n in ('arch', 'pylon', 'deck') else 16, rays=28, dist=d, ground=0.0 if n[0] in 'pcbhlr' and n not in ('pylon', 'boat', 'post') else None, skip=('head', 'tail'))
json.dump(idx, open(f'{out}/{part}.json', 'w')); open(f'{out}/{part}.bin', 'wb').write(blob); print(len(blob) >> 10, 'KB')
