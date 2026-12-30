import json, sys; I, B = {}, bytearray()
for p in ('car', 'a', 'b', 'npc'):
    j = json.load(open(f'out/{p}.json')); o = len(B)
    for n in j.values():
        for g in n.values(): g['o'] += o
    I.update(j); B += open(f'out/{p}.bin', 'rb').read()
open('out/models.bin', 'wb').write(B); json.dump(I, open('out/models.json', 'w'), separators=(',', ':')); print(len(B) >> 10, 'KB', len(json.dumps(I)))
