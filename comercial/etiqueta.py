"""Saca del PDF de aprobacion la etiqueta frontal, el logo y PREMIUM en alta resolucion y los alinea con el envase.
   Uso: python3 etiqueta.py arte.pdf     (pip install pymupdf opencv-python-headless numpy)"""
import sys, subprocess, tempfile, cv2, numpy as np, pymupdf as fz
from pathlib import Path
A = Path(__file__).parent / 'assets'
doc = fz.open(sys.argv[1])
for c in doc.layer_ui_configs():
    if c['text'] != 'arte': doc.set_layer_ui_config(c['number'], 2)      # sin rotulo ni cotas
pg = doc[0]; D = pg.get_drawings()
def draw(paths, Z, clip, solid=False):
    d = fz.open(); p = d.new_page(width=pg.rect.width, height=pg.rect.height); sh = p.new_shape()
    for q in paths:
        for it in q['items']:
            if it[0] == 'l': sh.draw_line(it[1], it[2])
            elif it[0] == 'c': sh.draw_bezier(*it[1:5])
            elif it[0] == 're': sh.draw_rect(it[1])
            elif it[0] == 'qu': sh.draw_quad(it[1])
        k = (0, 0, 0) if solid else None
        sh.finish(fill=k or q.get('fill'), color=(k if q['type'] == 's' else None) if solid else q.get('color'), width=q.get('width') or 0, even_odd=bool(q.get('even_odd')), closePath=True)
    sh.commit(); m = p.get_pixmap(matrix=fz.Matrix(Z, Z), clip=clip, alpha=True)
    a = np.frombuffer(m.samples, np.uint8).reshape(m.h, m.w, 4).astype(np.float32).copy()
    a[..., :3] = np.where(a[..., 3:] > 0, a[..., :3] / np.maximum(a[..., 3:], 1) * 255, 0); return np.clip(a, 0, 255).astype(np.uint8)[..., [2, 1, 0, 3]]
inb = lambda q, r: q['rect'].x0 > r[0] and q['rect'].x1 < r[2] and q['rect'].y0 > r[1] and q['rect'].y1 < r[3]
logo = [q for q in D if inb(q, (270, 245, 400, 312)) and q['rect'].width > 1 and q['rect'].y1 < 311]
prem = [q for q in D if inb(q, (335, 305.5, 416, 320))]
def cairo(Z, r):                                                          # poppler/cairo interpola bien las imagenes incrustadas
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['pdftocairo', '-png', '-singlefile', '-f', '1', '-l', '1', '-r', str(72 * Z), '-x', str(int(r.x0 * Z)), '-y', str(int(r.y0 * Z)),
                        '-W', str(int(r.width * Z)), '-H', str(int(r.height * Z)), sys.argv[1], t + '/o'], check=True)
        return cv2.imread(t + '/o.png')
if __name__ == '__main__':
    LR = fz.Rect(274, 247, 399, 313); placa = [q for q in logo if q['rect'].width > 100 and q['type'] == 'f']
    cv2.imwrite(str(A / 'logo.png'), np.dstack([cairo(12, LR), draw(placa, 12, LR, True)[..., 3]]))
    cv2.imwrite(str(A / 'premium.png'), draw(prem, 14, fz.Rect(335, 305, 416, 321)))
    # etiqueta: la foto = afin(PDF), ajustada con SIFT+RANSAC
    hi = cairo(8, fz.Rect(200, 45, 490, 620))
    ph = cv2.imread(str(A / 'referencia.jpg')); ph2 = cv2.resize(ph, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    s = cv2.SIFT_create(12000, contrastThreshold=.02); k1, d1 = s.detectAndCompute(cv2.resize(hi, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), None); k2, d2 = s.detectAndCompute(ph2, None)
    m = [x for x, y in cv2.BFMatcher().knnMatch(d1, d2, k=2) if x.distance < .72 * y.distance]
    M, ok = cv2.estimateAffine2D(np.float32([k1[x.queryIdx].pt for x in m]) * 4, np.float32([k2[x.trainIdx].pt for x in m]) / 2, ransacReprojThreshold=2)
    print('puntos alineados', int(ok.sum()))
    x0, y0, w, h = 200, 600, 544, 1072; f = 4                                 # recorte sobre la foto, x4
    M4 = M.copy(); M4[:, 2] -= (x0, y0); M4 *= f
    lab = cv2.warpAffine(hi, M4, (w * f, h * f), flags=cv2.INTER_LANCZOS4)
    die = max((q for q in D if q['type'] == 's' and q['rect'].height > 500), key=lambda q: q['rect'].height)
    dm = draw([{**die, 'type': 'f', 'width': 0}], 8, fz.Rect(200, 45, 490, 620), True)[..., 3]
    dm = cv2.warpAffine(dm, M4, (w * f, h * f)); inner = cv2.erode((dm > 127).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
    # la linea roja de troquel queda fuera; el color se iguala al de la foto (el PDF advierte que no es muestra de color)
    small = cv2.resize(lab, (w, h), interpolation=cv2.INTER_AREA); P = ph[y0:y0 + h, x0:x0 + w]; mk = cv2.erode(cv2.resize(inner, (w, h), interpolation=cv2.INTER_AREA), np.ones((9, 9))) > 0
    g = lambda q: cv2.GaussianBlur(q, (0, 0), 2.5).astype(np.float32) / 255
    def feat(c): b_, g_, r_ = np.moveaxis(c, -1, 0); return np.stack([np.ones_like(b_), b_, g_, r_, b_*b_, g_*g_, r_*r_, b_*g_, b_*r_, g_*r_], -1)
    X, Y = feat(g(small))[mk], g(P)[mk]; C, *_ = np.linalg.lstsq(X, Y, rcond=None); print('error de color', np.abs(X @ C - Y).mean().round(4))
    out = np.clip(feat(lab.astype(np.float32) / 255) @ C, 0, 1) * 255
    al = cv2.GaussianBlur(inner.astype(np.float32), (0, 0), 2.5)
    cv2.imwrite(str(A / 'etiqueta.jpg'), out.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); cv2.imwrite(str(A / 'etiqueta-mascara.png'), (al * 255).astype(np.uint8))
