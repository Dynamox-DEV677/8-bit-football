"""Pack a dancer's shape for the app: <name>.json + <name>.bin (shape, bones, blink and smile)."""
import json, os
import numpy as np


def pack(d, OUT, name, **more):
    names = list(d['names']); heads = dict(zip(d['bones'], d['heads'])); P = d['pos']
    BONES = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'L Clavicle', 'L UpperArm', 'L UpperArm+', 'L Forearm', 'L Hand', 'R Clavicle', 'R UpperArm', 'R UpperArm+', 'R Forearm', 'R Hand', 'L Thigh', 'L Calf', 'L Foot', 'L Toe0', 'R Thigh', 'R Calf', 'R Foot', 'R Toe0']
    W = np.zeros((len(P), len(BONES)))
    for j, n in enumerate(names):
        w = d['w'][:, j]
        if 'Finger' in n: W[:, BONES.index(n[0] + ' Hand')] += w
        elif n in ('L UpperArm', 'R UpperArm'):     # two halves, so the shoulder does not wring like a towel
            a, b = heads[n], heads[n[0] + ' Forearm']; t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)) * 1.25, 0, 1); W[:, BONES.index(n)] += w * (1 - t); W[:, BONES.index(n + '+')] += w * t
        else: W[:, BONES.index(n) if n in BONES else BONES.index('Head') if n not in ('Bip01',) else 0] += w
    W /= W.sum(1, keepdims=True); top = np.argsort(-W, 1)[:, :4]; tw = np.take_along_axis(W, top, 1); tw /= tw.sum(1, keepdims=True); q = np.round(tw * 255).astype(int); q[:, 0] += 255 - q.sum(1)
    T = d['tri']; n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); _, same = np.unique(np.round(P * 2e4).astype(int), axis=0, return_inverse=True); same = same.ravel(); N = np.zeros((same.max() + 1, 3))
    for c in range(3): np.add.at(N, same[T[:, c]], n)   # seams in the picture must not show as seams in the light
    N = N[same]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    uv = d['uv'].copy(); uv[..., 0] = np.clip(uv[..., 0], .0005, .9995) * .5 + .5 * d['mat'][:, None]; uv[..., 1] = 1 - uv[..., 1]
    key = np.c_[T.ravel(), np.round(uv.reshape(-1, 2) * 65535).astype(int)]; U, inv = np.unique(key, axis=0, return_inverse=True); v = U[:, 0]; idx = inv.ravel().astype('<u2'); assert len(U) < 65536
    y = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]  # Blender up is z, the app's up is y
    pos = np.round(y(P[v]) * 16000).astype('<i2'); nor = np.round(y(N[v]) * 127).astype('i1'); face = np.round(np.c_[y(d['blink'][v]), y(d['smile'][v])] * 8000).clip(-127, 127).astype('i1')
    parts = [np.c_[pos, np.zeros(len(v), '<i2')], U[:, 1:].astype('<u2'), np.c_[nor, np.zeros(len(v), 'i1')], top[v].astype('u1'), q[v].astype('u1'), np.c_[face, np.zeros((len(v), 2), 'i1')], idx]
    open(f'{OUT}/{name}.bin', 'wb').write(b''.join(p.tobytes() for p in parts))
    json.dump(dict(verts=len(v), index=len(idx), scale=16000, face=8000, bones=BONES, head=[[round(float(x), 4) for x in y(heads[b.rstrip('+')][None])[0]] for b in BONES], **more), open(f'{OUT}/{name}.json', 'w'), separators=(',', ':'))
    print('verts', len(v), 'tris', len(idx) // 3, {f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in os.listdir(OUT)}, 'KB')
