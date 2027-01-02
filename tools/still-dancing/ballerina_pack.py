"""Paint the clothes and pack the ballerina for the app.
python ballerina_pack.py <folder with the Rocketbox .tga files> <work folder> <public/still-dancing/dancer folder>

skin.webp: body on the left half, head on the right. girl.json + girl.bin: shape, bones, blink and smile.
"""
import sys, os
import numpy as np, cv2
from PIL import Image
from body_pack import pack
SRC, IN, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
load = lambda n: np.array(Image.open(f'{SRC}/f006_{n}_color.tga').convert('RGB')).astype('f') / 255
blur = lambda m, s: cv2.GaussianBlur(m.astype('f'), (0, 0), s)
K = 2048 / 800.                                 # the regions below were read off an 800 pixel wide picture


def area(pts, n=2048):
    m = np.zeros((n, n), 'u1'); cv2.fillPoly(m, [np.round(np.array(pts) * K).astype('i4')], 1); return m.astype(bool)


box = lambda a, b, c, d: area([(a, b), (c, b), (c, d), (a, d)])

# ---- body: skin stays, shirt becomes a charcoal leotard, jeans become grey tights, shoes become ballet slippers
B = load('body'); R, G, L = B[..., 0], B[..., 1], B.mean(2); skin = blur((R > G * 1.1) & (G > B[..., 2] * 1.03) & (L > .33), 2.) > .5
shirt = box(215, 0, 585, 710) & ~skin; neck = area([(338, 372), (350, 352), (372, 348), (385, 362), (400, 364), (416, 362), (430, 348), (450, 352), (462, 372), (452, 398), (428, 420), (400, 430), (372, 420), (348, 398)])
jeans = box(0, 436, 268, 800) | box(532, 436, 800, 800); shoe = (box(95, 0, 268, 236) | box(532, 0, 705, 236))
shoe &= ~area([(0, 0), (160, 0), (160, 30), (146, 40), (158, 85), (128, 120), (126, 165), (98, 200), (0, 236)]) & ~area([(800, 0), (640, 0), (640, 30), (654, 40), (642, 85), (672, 120), (674, 165), (702, 200), (800, 236)])
shade = lambda s, k: np.clip(1 + k * (blur(L, s) / np.maximum(blur(L, 60), .02) - 1), .75, 1.2)[..., None]
band = (box(218, 205, 237, 420) | box(563, 205, 585, 420))
S = B.copy(); S[shirt | band] = (np.array([.168, .172, .2], 'f') * shade(9, .25))[shirt | band]; S[jeans] = (np.array([.60, .585, .645], 'f') * np.ones_like(B))[jeans]; S[shoe] = np.array([.72, .69, .76], 'f')
line = (B[..., 2] > G * 1.05) & (R > G * 1.15) & box(735, 236, 790, 400); line = cv2.dilate(line.astype('u1'), np.ones((15, 15)))   # where the bracelet was painted
S = cv2.inpaint((np.clip(S, 0, 1) * 255).astype('u1'), line, 9, cv2.INPAINT_TELEA).astype('f') / 255
body = S

# ---- head: no necklace, no earrings, dark brown hair
H = load('head'); u8 = (H * 255).astype('u1'); m = np.zeros((2048, 2048), 'u1')
for a, b in (((0, 444), (120, 470)), ((120, 470), (210, 511)), ((210, 511), (305, 562)), ((305, 562), (398, 598)), ((402, 598), (495, 562)), ((495, 562), (590, 511)), ((590, 511), (680, 470)), ((680, 470), (800, 444))):
    cv2.line(m, tuple(int(v * K) for v in a), tuple(int(v * K) for v in b), 1, 34)
dark = blur(H.mean(2), 9) - H.mean(2); sat = H.max(2) - H.min(2); chain = (m > 0) & ((dark > .025) | (sat < blur(sat, 12) - .05)); chain |= area([(376, 592), (424, 592), (428, 628), (372, 628)])
ears = area([(200, 302), (219, 302), (219, 332), (200, 332)]) | area([(581, 302), (600, 302), (600, 332), (581, 332)])
H = cv2.inpaint(u8, cv2.dilate((chain | ears).astype('u1'), np.ones((9, 9))), 7, cv2.INPAINT_TELEA).astype('f') / 255
edge = [(400, 108), (460, 118), (512, 152), (546, 200), (562, 236), (585, 250), (600, 232), (632, 232), (640, 262), (690, 318), (752, 345), (800, 330)]
hair = area([(0, 0), (800, 0), (800, 330)] + edge[::-1] + [(800 - x, y) for x, y in edge] + [(0, 330)]); bun = area([(396, 660), (440, 622), (548, 618), (576, 664), (690, 668), (690, 800), (396, 800)]) | area([(611, 604), (652, 520), (716, 494), (800, 524), (800, 800), (680, 800), (680, 690)])
d = np.load(f'{IN}/mesh.npz'); chest = np.zeros((2048, 2048), 'u1')    # neck and chest are never hair, whatever the outline above says
for t, m in zip(d['uv'][(d['mat'] == 1) & (d['pos'][d['tri']][..., 2].max(1) < 1.5)], range(10 ** 6)): cv2.fillPoly(chest, [np.round(np.c_[t[:, 0], 1 - t[:, 1]] * 2048).astype('i4')], 1)
k = (np.maximum(blur(hair, 11), blur(bun, 2)) * (1 - cv2.dilate(chest, np.ones((7, 7)))))[..., None]; eye = blur(area([(165, 672), (282, 672), (282, 800), (165, 800)]), 1)[..., None]; l = (H @ np.array([.3, .6, .1], 'f'))[..., None]
H = H * (1 - k) + k * np.clip(l * .46 - .03, .02, 1) * np.array([1.05, .9, .82], 'f')
H *= 1 - .22 * eye
half = lambda x: cv2.resize(x, (1024, 1024), interpolation=cv2.INTER_AREA)
img = np.hstack([half(body), half(H)]); Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('u1')).save(f'{OUT}/skin.webp', quality=86, method=6)

# ---- shape
pack(d, OUT, 'girl')
