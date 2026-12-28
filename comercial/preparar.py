"""Convierte la foto de referencia en los mapas que usa la escena.
   pip install numpy scipy opencv-python-headless"""
import cv2, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from pathlib import Path

A = Path(__file__).parent / 'assets'
im = cv2.imread(str(A / 'referencia.jpg'))
h, w = im.shape[:2]

# --- 1. Recorte del envase -------------------------------------------------
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
s, v = hsv[..., 1].astype(int), hsv[..., 2]
m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
m[s > 70] = cv2.GC_PR_FGD
m[(s < 14) & (v > 225)] = cv2.GC_BGD
m[cv2.erode((s > 110).astype(np.uint8), np.ones((9, 9))) > 0] = cv2.GC_FGD
m[1900:] = 0
label = np.array([[560,610],[620,620],[652,665],[668,780],[660,950],[666,1150],[688,1330],[722,1470],
                  [730,1522],[690,1555],[575,1612],[460,1650],[310,1662],[265,1642],[235,1570],[215,1450],
                  [211,1340],[225,1220],[255,1080],[300,920],[360,770],[420,680],[480,630]])
cv2.fillPoly(m, [label], cv2.GC_FGD)
cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
b = ((m == 1) | (m == 3)).astype(np.uint8)
_, l, st, _ = cv2.connectedComponentsWithStats(b)
b = (l == 1 + st[1:, 4].argmax()).astype(np.uint8)
n, l, st, _ = cv2.connectedComponentsWithStats(1 - b)
for i in range(1, n):
    if st[i, 4] < 20000: b[l == i] = 1          # conserva solo el hueco del asa

# color ampliado x2, con el borde "sangrado" hacia fuera para no arrastrar halo blanco
inner = cv2.erode(b, np.ones((5, 5)))
idx = np.zeros((h, w), np.int32)
_, lab = cv2.distanceTransformWithLabels(1 - inner, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.nonzero(inner)
lut = np.zeros((lab.max() + 1, 3), np.uint8)
lut[lab[ys, xs]] = im[ys, xs]
bleed = np.where(inner[..., None] > 0, im, lut[lab])
big = cv2.resize(bleed, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
big = cv2.addWeighted(big, 1.55, cv2.GaussianBlur(big, (0, 0), 2.2), -0.55, 0)
a = cv2.resize(b.astype(np.float32), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
a = np.clip((cv2.GaussianBlur(a, (0, 0), 2.6) - 0.56) / 0.3, 0, 1)
cv2.imwrite(str(A / 'color.jpg'), big, [cv2.IMWRITE_JPEG_QUALITY, 95])

# --- 2. Volumen: se "infla" la silueta resolviendo una ecuacion de Poisson --
k = 4
bs = cv2.resize(b, (w // k, h // k), interpolation=cv2.INTER_AREA) > 0
H, Wd = bs.shape
ids = -np.ones((H, Wd), int); ids[bs] = np.arange(bs.sum()); N = bs.sum()
y, x = np.nonzero(bs); r, c, d = [np.arange(N)], [np.arange(N)], [np.full(N, 4.0)]
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    q = ids[np.clip(y + dy, 0, H - 1), np.clip(x + dx, 0, Wd - 1)]; ok = q >= 0
    r.append(np.arange(N)[ok]); c.append(q[ok]); d.append(np.full(ok.sum(), -1.0))
sol = spsolve(coo_matrix((np.concatenate(d), (np.concatenate(r), np.concatenate(c)))).tocsc(), np.ones(N))
z = np.zeros((H, Wd), np.float32); z[bs] = np.sqrt(sol)
z = cv2.GaussianBlur(cv2.resize(z, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 5)
z = z / z.max()
lm = np.zeros((h, w), np.float32); cv2.fillPoly(lm, [label], 1.0); lm = cv2.GaussianBlur(lm, (0, 0), 2)
cap = np.clip((hsv[..., 0] < 40) & (np.arange(h)[:, None] < 385), 0, 1).astype(np.uint8)
cap = cv2.GaussianBlur(cv2.morphologyEx(cap, cv2.MORPH_CLOSE, np.ones((15, 15))).astype(np.float32), (0, 0), 1.5)

relief = z * 200.0                                # profundidad en px de imagen
gray = cv2.cvtColor(bleed, cv2.COLOR_BGR2GRAY).astype(np.float32)
detail = cv2.GaussianBlur(gray, (0, 0), 1.2) - cv2.GaussianBlur(gray, (0, 0), 7)
relief_n = cv2.GaussianBlur(relief, (0, 0), 7) + np.clip(detail, -14, 14) * 0.045 * (1 - lm)
gx, gy = cv2.Sobel(relief_n, cv2.CV_32F, 1, 0, scale=1/8), cv2.Sobel(relief_n, cv2.CV_32F, 0, 1, scale=1/8)
nrm = np.dstack([-gx, gy, np.ones_like(gx)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
rng = np.random.default_rng(1); dz = rng.random((h, w, 2)) - .5
rg = np.clip(nrm[..., :2] * 127 + 128 + dz, 0, 255)
cv2.imwrite(str(A / 'normales.png'), np.dstack([z * 255, rg[..., 1], rg[..., 0]]).round().astype(np.uint8))
sm = lambda q: cv2.resize(q, (2 * w, 2 * h), interpolation=cv2.INTER_CUBIC)
cv2.imwrite(str(A / 'mascaras.png'), (np.clip(np.dstack([sm(cap), sm(lm), a]), 0, 1) * 255).astype(np.uint8))

# --- 3. Logo original de la etiqueta, extraido y ampliado x6 ----------------
x0, y0, x1, y1 = 336, 966, 586, 1096; f = 6
L = cv2.resize(im[y0:y1, x0:x1], None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC).astype(np.float32)
L = cv2.GaussianBlur(L, (0, 0), 2)
red = np.clip((L[..., 2] - np.maximum(L[..., 0], L[..., 1]) - 70) / 60, 0, 1)
hard = (red > .5).astype(np.uint8)
_, l, st, _ = cv2.connectedComponentsWithStats(hard); hard = (l == 1 + st[1:, 4].argmax()).astype(np.uint8)
hard = cv2.morphologyEx(cv2.copyMakeBorder(hard, 80, 80, 80, 80, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE,
                        cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71)))[80:-80, 80:-80].copy()
cs, _ = cv2.findContours(hard, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
plate = np.zeros_like(hard); cv2.drawContours(plate, cs, -1, 1, -1)
plate = (cv2.GaussianBlur(plate.astype(np.float32), (0, 0), 9) > .5).astype(np.uint8)
soft = lambda q, t=.5: np.clip((cv2.GaussianBlur(q.astype(np.float32), (0, 0), 2.5) - t) / .22 + .5, 0, 1)
P = soft(plate); O = soft(cv2.dilate(plate, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))))
W = np.clip((np.minimum(L[..., 0], L[..., 1]) - 135) / 40, 0, 1)
W[60:150, 1300:1410] = 0                          # la (R) es ilegible a esta escala: se redibuja en escena.js
col = np.median(im[y0:y1, x0:x1].reshape(-1, 3)[(red[::f, ::f] > .99).ravel()], axis=0)
rgb = col * (1 - W[..., None]) + 255. * W[..., None]
rgb = rgb * P[..., None] + 238. * (1 - P[..., None])
cv2.imwrite(str(A / 'logo.png'), np.dstack([rgb, O * 255]).astype(np.uint8))
