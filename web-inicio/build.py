"""Arma el HTML final de un solo archivo a partir de src/inicio.html.

- %%BLOQUE%% (mayúsculas) se reemplaza por los fragmentos repetidos definidos abajo.
- %%ruta/archivo.ext%% se reemplaza por el archivo de assets/ en base64.

Uso: python3 web-inicio/build.py
"""
import base64
import pathlib
import re

base = pathlib.Path(__file__).parent
src = (base / "src" / "inicio.html").read_text(encoding="utf-8")

ARROW = ('<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" '
         'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def card(i, foto, alt, pos, tag, titulo, texto, enlace):
    on = " is-on" if i == 0 else ""
    return f'''      <a class="svc arch{on}" href="#" data-arch data-reveal style="--i:{i}">
        <img class="svc-img" src="data:image/webp;base64,%%fotos/{foto}%%" width="1074" height="934" alt="{alt}" style="object-position:{pos}">
        <span class="svc-num" aria-hidden="true">0{i + 1}</span>
        <span class="svc-body">
          <span class="svc-tag">{tag}</span>
          <h3>{titulo}</h3>
          <span class="svc-more"><span>
            <span class="svc-text">{texto}</span>
            <span class="svc-cta">{enlace}<span class="circle-go" aria-hidden="true">{ARROW}</span></span>
          </span></span>
        </span>
      </a>'''


MARCAS = [  # nombre, archivo, ancho, alto, color de acento (tomado del logo)
    ("Victory", "marca-victory-recorte.png", 360, 185, "#E01A14"),
    ("Arras", "marca-arras-recorte.png", 360, 107, "#F2CC00"),
    ("Bow", "marca-bow-recorte.png", 360, 184, "#D7262E"),
    ("Rio Ka", "marca-rio-ka-recorte.png", 360, 208, "#4A2A8C"),
    ("SuperMatic", "marca-supermatic-recorte.png", 216, 129, "#F2350A"),
]


def brand(i, nombre, archivo, w, h, accent):
    return (f'      <li class="brand-item" data-reveal style="--i:{i}"><a href="#">'
            f'<span class="disc"><img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></span>'
            f'<span class="brand-name">{nombre}</span></a></li>')


def brand_panel(i, nombre, archivo, w, h, accent):
    on = " is-on" if i == 0 else ""
    return (f'      <li class="b-panel{on}" data-reveal style="--i:{i};--accent:{accent}">'
            f'<a href="#" aria-label="Ver productos de {nombre}">'
            f'<span class="b-num" aria-hidden="true">0{i + 1}</span>'
            f'<span class="b-logo"><img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></span>'
            f'<span class="b-foot"><span class="b-name">{nombre}</span>'
            f'<span class="b-go" aria-hidden="true">{ARROW}</span></span></a></li>')


def brand_tile(i, nombre, archivo, w, h, accent):
    return (f'      <li class="bt" data-reveal style="--i:{i};--accent:{accent}"><a href="#">'
            f'<span class="bt-win"><img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></span>'
            f'<span class="bt-foot"><span class="bt-name">{nombre}<small>Ver productos</small></span>'
            f'<span class="bt-go" aria-hidden="true">{ARROW}</span></span></a></li>')


def brand_shelf(i, nombre, archivo, w, h, accent):
    return (f'      <li class="sh" style="--accent:{accent}"><a href="#" data-tilt>'
            f'<span class="sh-num" aria-hidden="true">0{i + 1}</span>'
            f'<span class="sh-disc"><img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></span>'
            f'<span class="sh-name">{nombre}</span>'
            f'<span class="sh-more">Ver productos {ARROW}</span></a></li>')


def brand_cc(i, nombre, archivo, w, h, accent):
    on = " is-on" if i == 0 else ""
    return (f'        <li class="cc-item{on}" style="--accent:{accent}"><a href="#">'
            f'<span class="cc-disc"><img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></span>'
            f'<span class="cc-name">{nombre}</span><span class="cc-more">Ver productos {ARROW}</span></a></li>')


def brand_sat(i, nombre, archivo, w, h, accent, total):
    ang = round(-90 + i * 360 / total, 2)
    sel = "true" if i == 0 else "false"
    return (f'          <div class="sat" style="--a:{ang}deg;--accent:{accent}"><a href="#" aria-pressed="{sel}" '
            f'data-name="{nombre}" aria-label="Ver {nombre} en el centro">'
            f'<img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></a></div>')


def brand_core(i, nombre, archivo, w, h, accent):
    on = ' class="is-on"' if i == 0 else ""
    return f'            <img{on} src="data:image/png;base64,%%{archivo}%%" alt="{nombre}" width="{w}" height="{h}">'


def brand_rb(i, nombre, archivo, w, h, accent, copia=False):
    tab = ' tabindex="-1"' if copia else ""
    return (f'        <li class="rb" style="--accent:{accent}"><a href="#"{tab}>'
            f'<span class="rb-disc"><img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></span>'
            f'<span class="rb-name">{nombre}</span><span class="rb-more">Ver productos {ARROW}</span></a></li>')


def cta(i, clase, foto, alt, titulo, texto):
    return f'''      <a class="cta-card{clase} arch" href="#" data-reveal data-tilt style="--i:{i}">
        <div class="ph">
          <img class="ph-img" src="data:image/webp;base64,%%fotos/{foto}%%" width="760" height="950" alt="{alt}">
        </div>
        <div class="cta-text"><div><strong>{titulo}</strong><small>{texto}</small></div><span class="cta-go" aria-hidden="true">{ARROW}</span></div>
      </a>'''


def logo(archivo, w, h):
    return (f'<div class="logo-tile"><img src="data:image/webp;base64,%%{archivo}%%" '
            f'alt="" width="{w}" height="{h}"></div>')


L = {
    "d1": logo("cliente-d1.webp", 140, 140),
    "exito": logo("cliente-exito.webp", 140, 140),
    "favorita": logo("cliente-favorita.webp", 320, 113),
    "aje": logo("cliente-aje.webp", 320, 116),
    "3a": logo("cliente-3a.webp", 256, 140),
}


FRAG = {
    "ARROW": ARROW,
    "CARDS": "\n".join([
        card(0, "aseo-hogar.webp", "Canasta con ropa limpia", "45% 30%", "Línea 01", "Aseo del hogar",
             'Detergentes y jabones para lavar la ropa y limpiar cada espacio de la casa. '
             '<span class="pend">[POR VALIDAR: líneas]</span>', "Ver aseo del hogar"),
        card(1, "cuidado-personal.webp", "Jabones artesanales con lavanda", "50% 50%", "Línea 02", "Cuidado personal",
             'Jabones y productos para el cuidado diario de toda la familia. '
             '<span class="pend">[POR VALIDAR: líneas]</span>', "Ver cuidado personal"),
        card(2, "maquila-laboratorio.webp", "Equipo de laboratorio trabajando", "50% 40%", "Servicio", "Maquila",
             "Desarrollamos y fabricamos productos de aseo y cuidado personal para otras marcas.", "Conocer la maquila"),
    ]),
    "BRANDS": "\n".join(brand(k, *m) for k, m in enumerate(MARCAS)),
    "BRAND_DRIFT": " · ".join([m[0] for m in MARCAS] + [MARCAS[0][0]]),
    "BRAND_PANELS": "\n".join(brand_panel(k, *m) for k, m in enumerate(MARCAS)),
    "BRAND_TILES": "\n".join(brand_tile(k, *m) for k, m in enumerate(MARCAS)),
    "BRAND_SHELF": "\n".join(brand_shelf(k, *m) for k, m in enumerate(MARCAS)),
    "BRAND_TOTAL": str(len(MARCAS)),
    "BRAND_CC": "\n".join(brand_cc(k, *m) for k, m in enumerate(MARCAS)),
    "BRAND_CC_DOTS": "".join(f'<button class="cc-dot" type="button" aria-label="Ver {m[0]}" aria-current="{str(k == 0).lower()}"></button>'
                             for k, m in enumerate(MARCAS)),
    "BRAND_SATS": "\n".join(brand_sat(k, *m, len(MARCAS)) for k, m in enumerate(MARCAS)),
    "BRAND_CORE": "\n".join(brand_core(k, *m) for k, m in enumerate(MARCAS)),
    "BRAND_RB": "\n".join(brand_rb(k, *m) for k, m in enumerate(MARCAS)),
    "BRAND_RB_COPY": "\n".join(brand_rb(k, *m, copia=True) for k, m in enumerate(MARCAS)),

    "LOGOS_A": L["d1"] + L["exito"] + L["favorita"] + L["aje"] + L["3a"],
    "LOGOS_B": L["aje"] + L["3a"] + L["d1"] + L["favorita"] + L["exito"],
    "CTAS": "\n".join([
        cta(0, " contact", "cta-comercial.webp", "Apretón de manos en una reunión", "Contacto comercial",
            "Cotiza un producto o consulta por maquila."),
        cta(1, "", "cta-empleo.webp", "Colaboradora celebrando con su equipo", "Trabaja con nosotros",
            "Conoce las vacantes y súmate al equipo."),
        cta(2, "", "cta-usuario.webp", "Persona sonriendo, atención al usuario", "Queremos escucharte",
            "Envíanos tus preguntas, sugerencias o reclamos."),
    ]),
}



def armar(variante):
    """Arma la página con la variante indicada de la sección Marcas (src/marcas-vN.html)."""
    v = (base / "src" / f"marcas-{variante}.html").read_text(encoding="utf-8")
    _, resto = v.split("<!--CSS-->\n", 1)
    css, resto = resto.split("<!--HTML-->\n", 1)
    html, js = resto.split("<!--JS-->\n", 1)
    out = (src.replace("%%MARCAS_CSS%%\n", css).replace("%%MARCAS_HTML%%\n", html)
              .replace("%%MARCAS_JS%%\n", js))
    # 1) fragmentos (pueden contener a su vez %%archivo%%)
    out = re.sub(r"%%([A-Z_]+)%%", lambda m: FRAG[m.group(1)], out)
    # 2) archivos en base64
    out = re.sub(r"%%([\w./\-]+\.\w+)%%",
                 lambda m: base64.b64encode((base / "assets" / m.group(1)).read_bytes()).decode(), out)
    assert "%%" not in out, "Quedó un marcador sin reemplazar"
    return out


# Página principal (variante elegida) y las tres variantes para comparar
PRINCIPAL = "v0"  # la original: círculos que flotan
for nombre, variante in [("inicio.html", PRINCIPAL), ("inicio-marcas-v1.html", "v1"),
                         ("inicio-marcas-v2.html", "v2"), ("inicio-marcas-v3.html", "v3"),
                         ("inicio-marcas-v4.html", "v4"), ("inicio-marcas-v5.html", "v5"),
                         ("inicio-marcas-v6.html", "v6")]:
    out = armar(variante)
    (base / nombre).write_text(out, encoding="utf-8")
    print(f"{nombre}: {len(out) / 1024:.0f} KB")
