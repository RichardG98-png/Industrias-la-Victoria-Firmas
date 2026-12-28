# Comercial Victory Premium · 10 s

Hecho solo con código (WebGL2 + Canvas + audio sintetizado) a partir de `assets/referencia.jpg` (envase) y del PDF de aprobación de la etiqueta.

| Archivo | Uso |
|---|---|
| `dist/victory-premium-16x9.mp4` | TV / YouTube, 1920×1080, 30 fps |
| `dist/victory-premium-9x16.mp4` | Reels / TikTok / Stories, 1080×1920, 30 fps |
| `dist/victory-premium-lanzamiento-9x16.mp4` | Lanzamiento con locución, 1080×1920, 30 fps, 14,13 s |

```bash
pip install numpy scipy opencv-python-headless pymupdf   # y poppler-utils
python3 preparar.py        # recorte, plástico, volumen y normales
python3 etiqueta.py arte.pdf  # etiqueta, logo y PREMIUM (el PDF no está en el repo; sus resultados sí)
python3 audio.py           # banda sonora
node render.mjs 9x16       # requiere playwright y ffmpeg
node render.mjs 16x9

# lanzamiento con locución
python3 audio_lanzamiento.py
V=lanzamiento node render.mjs 9x16
```

El guion (cámara, luces, tiempos) está en `script(t)` y los textos en `BEN`, `NOTAS` (legales) y `titles(t)`, dentro de `escena.js`.
Tipografía: Montserrat (SIL OFL, `assets/montserrat-OFL.txt`).

La versión de lanzamiento toma sus tiempos de `VOZ` (en `escena.js` y `audio_lanzamiento.py`), medidos sobre `assets/locucion.mp3`.

## Lanzamiento de 30 s

`escena30.js` (se abre con `escena.html?v=30s`) usa `assets/locucion-30s.mp3`. El storyboard se genera así:

    V=30s node render.mjs 9x16 --fotos $(node storyboard.mjs --tiempos) <carpeta>
    node storyboard.mjs <carpeta> muestras/storyboard-30s.jpg

Sonido y vista previa (`dist/victory-premium-30s-vista-previa-9x16.mp4`, comprimida para revisión):

    python3 audio_30s.py
    V=30s VISTA=1 node render.mjs 9x16

Sin `VISTA=1` se obtiene el final: `dist/victory-premium-30s-9x16.mp4`.

La versión horizontal usa la misma escena recompuesta: `V=30s node render.mjs 16x9` genera `dist/victory-premium-30s-16x9.mp4`.
