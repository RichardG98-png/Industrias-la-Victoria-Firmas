"""Arma web-inicio/inicio-animado.html: un solo archivo con fotos, logos y letra incluidos.

Uso:  python3 web-inicio/animado/armar.py
"""
import base64
import pathlib
import re

AQUI = pathlib.Path(__file__).resolve().parent
ASSETS = AQUI.parent / "assets"
SALIDA = AQUI.parent / "inicio-animado.html"

ICONOS = {
    "ARROW": '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" '
             'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "ICO_DES": '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3" '
               'stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M7.5 15h9" stroke="currentColor" stroke-width="1.6"/></svg>',
    "ICO_PRO": '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3 4 7v10l8 4 8-4V7l-8-4Z" stroke="currentColor" '
               'stroke-width="1.6" stroke-linejoin="round"/><path d="m4 7 8 4 8-4M12 11v10" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
    "ICO_MAT": '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3.5s-6 6.6-6 11a6 6 0 0 0 12 0c0-4.4-6-11-6-11Z" '
               'stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M9.2 15.2a2.9 2.9 0 0 0 2.8 2.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
}


def incrustar(m):
    clave = m.group(1)
    if clave in ICONOS:
        return ICONOS[clave]
    return base64.b64encode((ASSETS / clave).read_bytes()).decode()


html = (AQUI / "fuente.html").read_text(encoding="utf-8")
html = re.sub(r"%%([^%]+)%%", incrustar, html)
assert "%%" not in html
SALIDA.write_text(html, encoding="utf-8")
print(f"{SALIDA.name}: {SALIDA.stat().st_size / 1024:.0f} KB")
