"""Arma el HTML final de un solo archivo: reemplaza %%archivo%% por el archivo de assets/ en base64.

Uso: python3 web-inicio/build.py
"""
import base64
import pathlib
import re

base = pathlib.Path(__file__).parent
src = (base / "src" / "inicio.html").read_text(encoding="utf-8")


def embed(m):
    return base64.b64encode((base / "assets" / m.group(1)).read_bytes()).decode()


out = re.sub(r"%%([\w.\-]+)%%", embed, src)
(base / "inicio.html").write_text(out, encoding="utf-8")
print(f"inicio.html: {len(out) / 1024:.0f} KB")
