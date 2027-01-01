"""Turn the raw bakes into the pictures the app loads.
python city_pack.py <work folder> <public/still-dancing/city folder> [part ...]

Light is baked small and cleaned here; stone, windows and signs are baked large and stay sharp.
Writes <part>_a.webp (asleep), <part>_b.webp (awake) and half-size *_s.webp for phones.
"""
import sys, os, json, struct, time
import numpy as np, cv2
IN, OUT, *ONLY = sys.argv[1:]; os.makedirs(OUT, exist_ok=True)
if os.name == 'nt':                             # Windows slows hidden programs down on battery; ask it not to
    import ctypes
    class P(ctypes.Structure): _fields_ = [('v', ctypes.c_uint32), ('c', ctypes.c_uint32), ('s', ctypes.c_uint32)]
    k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetProcessInformation(ctypes.c_void_p(k.GetCurrentProcess()), 4, ctypes.byref(P(1, 1, 0)), 12)
T = time.time()
SIZE = dict(near=(4096, 2048), back=(2048, 1024), props=(2048, 2048), far=(1024, 512), stage=(2048, 1024), plaza=(2048, 1024))
GAIN = dict(a=3.3, b=2.6)                       # how bright each mood is shown
LUMA = np.array([.2126, .7152, .0722], 'f')


def clean(L):
    """Remove bake noise in log space, where shadows and highlights behave alike."""
    lo, hi = -9., 3.; x = np.clip((np.log2(np.maximum(L, 2 ** lo)) - lo) / (hi - lo), 0, 1)
    u = (x * 255).astype('u1'); d = cv2.fastNlMeansDenoisingColored(u, None, 5, 9, 5, 15).astype('f') / 255
    d = cv2.bilateralFilter(d, 5, .03, 2)
    return 2 ** (d * (hi - lo) + lo)


def show(x, k):
    """Film-like shoulder, then the curve a screen expects."""
    x = np.maximum(x * k, 0); y = 1 - np.exp(-x)
    return np.where(y < .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-7) ** (1 / 2.4) - .055)


total = 0
for n, (big, small) in SIZE.items():
    if ONLY and n not in ONLY: continue
    flat = n in ('stage', 'plaza')
    if flat:
        a = cv2.imread(f'{IN}/{n}_albedo.png')[..., ::-1].astype('f') / 255; C = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype('f'); E = None
        wet = cv2.imread(f'{IN}/{n}_wet.png', 0)
    else:
        C = np.load(f'{IN}/{n}_col.npy').astype('f'); E = np.load(f'{IN}/{n}_em.npy').astype('f')
    for m in 'ab':
        L = clean(np.load(f'{IN}/{n}_light{m.upper()}.npy').astype('f')); L = cv2.resize(L, (C.shape[1], C.shape[0]), interpolation=cv2.INTER_CUBIC)
        x = C * np.maximum(L, 0)
        if m == 'a':                             # asleep: almost no colour
            g = (x @ LUMA)[..., None]; x = g * np.array([.97, 1., 1.06], 'f') * .85 + x * .15
        y = show(x, GAIN[m])
        if E is not None and m == 'b': y = 1 - (1 - y) * (1 - show(E, 1.25))
        y = (np.clip(y, 0, 1) * 255 + .5).astype('u1')[..., ::-1]
        if flat: y = np.dstack([y, 255 - wet])   # alpha: how dry the stone is
        for px, tag in ((big, ''), (small, '_s')):
            z = y if px == y.shape[0] else cv2.resize(y, (px, px), interpolation=cv2.INTER_AREA); f = f'{OUT}/{n}_{m}{tag}.webp'
            cv2.imwrite(f, z, [cv2.IMWRITE_WEBP_QUALITY, 82]); s = os.path.getsize(f); print(os.path.basename(f), px, s // 1024, 'KB', round(time.time() - T), 's', flush=True); total += s * (tag == '')
    del C, E


def moon_gap(src, dst):
    """Lower the far skyline straight behind her, so the moon has a place to hang."""
    f = bytearray(open(src, 'rb').read()); n = struct.unpack_from('<I', f, 12)[0]; J = json.loads(f[20:20 + n]); start = 28 + n
    m = next(m for m in J['meshes'] if m['name'] == 'far'); a = J['accessors'][m['primitives'][0]['attributes']['POSITION']]; v = J['bufferViews'][a['bufferView']]
    P = np.frombuffer(f, '<f4', a['count'] * 3, start + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3)
    k = np.clip((np.abs(np.degrees(np.arctan2(P[:, 0], -P[:, 2])) - 1.5) - 11) / 4, 0, 1); P[:, 1] = -.5 + (P[:, 1] + .5) * (.3 + .7 * k * k * (3 - 2 * k))
    open(dst, 'wb').write(f)


moon_gap(f'{IN}/city.glb', f'{OUT}/city.glb'); json.dump(json.load(open(f'{IN}/halos.json')), open(f'{OUT}/halos.json', 'w'), separators=(',', ':'))
print('desktop total', (total + os.path.getsize(f'{OUT}/city.glb')) // 1024, 'KB')
