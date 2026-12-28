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

# --- Plastico: quita las arrugas tipo cuero de la foto solo en el cuerpo azul.
# Suaviza a lo largo de cada brillo o arista (nunca a traves), asi los relieves del molde se conservan.
lm0 = np.zeros((h, w), np.uint8); cv2.fillPoly(lm0, [label], 1)
capb = cv2.dilate(((hsv[..., 0] < 40) & (np.arange(h)[:, None] < 385) & (b > 0)).astype(np.uint8), np.ones((9, 9)))
valid = ((cv2.dilate(lm0, np.ones((11, 11))) == 0) & (capb == 0) & (b > 0)).astype(np.float32)
g = cv2.GaussianBlur(cv2.cvtColor(bleed, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 2)
gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
E, Fm, G = (cv2.GaussianBlur(q * valid, (0, 0), 9) for q in (gx * gx, gx * gy, gy * gy))
ang = .5 * np.arctan2(2 * Fm, E - G) + np.pi / 2
tx, ty = np.cos(ang).astype(np.float32), np.sin(ang).astype(np.float32)
Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
body = bleed.astype(np.float32)
at = lambda q, x, y: cv2.remap(q, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
for largo, sig in ((44, 17.), (30, 12.)):
    acc = body * valid[..., None]; ws = valid.copy()
    for sgn in (1, -1):
        x_, y_, dx, dy = X.copy(), Y.copy(), tx * sgn, ty * sgn
        for i in range(1, largo):
            x_ += dx; y_ += dy; nx, ny = at(tx, x_, y_), at(ty, x_, y_)
            f_ = np.where(nx * dx + ny * dy < 0, -1, 1).astype(np.float32); dx, dy = nx * f_, ny * f_
            wg = np.exp(-i * i / (2 * sig * sig)) * at(valid, x_, y_); acc += at(body, x_, y_) * wg[..., None]; ws += wg
    body = np.where(ws[..., None] > .05, acc / np.maximum(ws, .05)[..., None], body)
    # en las zonas planas, ademas, desenfoque normal
    mag = cv2.GaussianBlur(np.hypot(gx, gy), (0, 0), 5); flat = np.exp(-(mag / 16) ** 2)[..., None]
    vb = cv2.GaussianBlur(valid, (0, 0), 6)[..., None]; soft_ = cv2.GaussianBlur(body * valid[..., None], (0, 0), 6) / np.maximum(vb, .05)
    body = body * (1 - flat) + soft_ * flat
keep = np.zeros((h, w), np.float32)
for cx, cy in ((260, 805), (212, 950), (180, 1092), (162, 1230), (160, 1365), (172, 1505)): cv2.circle(keep, (cx, cy), 24, 1., -1)
# aristas del panel en relieve de la base: se siguen sobre la foto para no borrarlas
from scipy.interpolate import PchipInterpolator
zona = np.zeros((h, w), np.float32)
for pts in ([[285,1664],[330,1715],[400,1752],[480,1776],[560,1786],[640,1782],[720,1758],[800,1716],[872,1670]],
            [[285,1662],[350,1680],[420,1684],[500,1674],[580,1645],[660,1598],[742,1534]],
            [[742,1534],[770,1580],[805,1622],[840,1652],[872,1670]]):
    q = np.array(pts); xs_ = np.arange(q[0, 0], q[-1, 0] + 1)
    cv2.polylines(zona, [np.column_stack([xs_, PchipInterpolator(q[:, 0], q[:, 1])(xs_)]).round().astype(np.int32)], False, 1., 26)
keep = np.maximum(keep, cv2.GaussianBlur(zona, (0, 0), 3))
mk = (cv2.GaussianBlur(cv2.erode(np.where(b > 0, valid, 1).astype(np.float32), np.ones((5, 5))), (0, 0), 1.5) * (1 - cv2.GaussianBlur(keep, (0, 0), 5)))[..., None]
bleed = np.clip(bleed * (1 - mk) + body * mk, 0, 255).astype(np.uint8)
lut[lab[ys, xs]] = bleed[ys, xs]
bleed = np.where(inner[..., None] > 0, bleed, lut[lab])      # vuelve a extender el color bajo el borde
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
