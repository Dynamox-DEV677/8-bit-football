# Puts the baked parts into a few files, so a phone only downloads what the chosen map and car need.
import json, os, gzip
SRC = {}
for d in ('out', 'n', 'nhi'):
    for f in sorted(os.listdir(d)):
        if f.endswith('.json') and f != 'models.json':
            b = open(f'{d}/{f[:-5]}.bin', 'rb').read()
            for n, gs in json.load(open(f'{d}/{f}')).items(): SRC[n] = (gs, b)
CARS, OLD = ('muscle', 'pico', 'dune', 'lido'), ('sedan', 'van', 'truck', 'person'); TR = ('sedan', 'taxi', 'police', 'suv', 'hatch', 'van', 'truck', 'bus'); PE = ('man', 'woman', 'youth')
PACK = {'npc': [k + e for k in TR + PE for e in ('', 'L')], 'coast': ['garage', 'bench', 'cypress', 'cypressL', 'pine', 'pineL'] + [f'house{i}{e}' for i in range(3) for e in ('', 'L')], 'canyon': ['fuel', 'hay', 'cactus'] + [f'adobe{i}{e}' for i in range(3) for e in ('', 'L')], 'frost': ['hut', 'hutL', 'pole', 'fir', 'firL'] + [f'chalet{i}{e}' for i in range(3) for e in ('', 'L')], 'city': ['barrier', 'busstop', 'signal', 'bench', 'garage'] + [f'shop{i}{e}' for i in range(2) for e in ('', 'L')], **{'car-' + k: [k, k + 'W'] for k in CARS}}
used = {n for v in PACK.values() for n in v}; PACK['core'] = [n for n in SRC if n not in used]; I = {}; dst = 'packs'; os.makedirs(dst, exist_ok=True)
for p, names in PACK.items():
    B = bytearray(); I[p] = {}
    for n in names:
        gs, b = SRC[n]; I[p][n] = {}
        for g, m in gs.items(): z = m['v'] * 20 + m['i'] * m['b']; z += -z % 4; I[p][n][g] = {**m, 'o': len(B)}; B += b[m['o']:m['o'] + z]
    open(f'{dst}/{p}.bin', 'wb').write(B); print(p, len(B) >> 10, 'KB, gz', len(gzip.compress(bytes(B), 9)) >> 10)
json.dump(I, open(f'{dst}/models.json', 'w'), separators=(',', ':'))
