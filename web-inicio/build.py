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


def svc_arcos(i, foto, alt, pos, tag, titulo, texto, enlace):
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


SERVICIOS = [  # foto, texto alternativo, encuadre, etiqueta, título, texto, enlace
    ("prod-ropa.webp", "Detergentes, suavizantes y desmanchador Victory", "50% 60%", "", "Cuidado de tu ropa",
     'Detergentes y jabones para lavar la ropa.', ""),
    ("prod-hogar.webp", "Desengrasante, limpiapisos, jabón líquido y limpiavidrios Victory y Arras", "55% 55%", "", "Cuidado de tu hogar",
     'Productos para limpiar cada espacio de la casa.', ""),
    ("prod-personal.webp", "Jabones de tocador Eco Victory", "50% 55%", "", "Cuidado personal",
     'Jabones y productos para el cuidado diario de toda la familia.', ""),
]


def img(foto, alt, pos, clase=""):
    c = f' class="{clase}"' if clase else ""
    return (f'<img{c} src="data:image/webp;base64,%%fotos/{foto}%%" width="1074" height="934" '
            f'alt="{alt}" style="object-position:{pos}">')


def svc_h1(i, foto, alt, pos, tag, titulo, texto, enlace):
    return (f'      <li class="ficha" data-reveal style="--i:{i}"><a href="#">'
            f'<span class="f-photo">{img(foto, alt, pos)}<span class="f-go" aria-hidden="true">{ARROW}</span></span>'
            f'<span class="f-body"><h3>{titulo}</h3><span class="f-text">{texto}</span></span></a></li>')


def svc_h2_pic(i, foto, alt, pos, *_):
    return "        " + img(foto, alt, pos, "is-on" if i == 0 else "")


def svc_h2_row(i, foto, alt, pos, tag, titulo, texto, enlace):
    on = " is-on" if i == 0 else ""
    return (f'        <div class="ix-row{on}"><button class="ix-head" type="button" aria-expanded="{str(i == 0).lower()}" aria-controls="ix-b{i}">'
            f'<span class="ix-num">0{i + 1}</span><h3>{titulo}</h3><span class="ix-sign" aria-hidden="true"></span></button>'
            f'<div class="ix-body" id="ix-b{i}"><div class="ix-in">{img(foto, "", pos, "ix-pic")}'
            f'<p>{texto}</p><a class="link" href="#">{enlace} {ARROW}</a></div></div></div>')


def svc_h3(i, foto, alt, pos, tag, titulo, texto, enlace):
    return (f'      <li class="mt" data-reveal style="--i:{i}"><a href="#">{img(foto, alt, pos)}'
            f'<span class="mt-body"><span class="mt-tag">{tag}</span><h3>{titulo}</h3><span class="mt-text">{texto}</span></span>'
            f'<span class="mt-go"><span>{enlace}</span>{ARROW}</span></a></li>')


MARCAS = [  # nombre, archivo, ancho, alto, color de acento (tomado del logo)
    ("Victory", "marca-victory-recorte.png", 360, 185, "#E01A14"),
    ("Arras", "marca-arras-recorte.png", 360, 107, "#F2CC00"),
    ("Bow", "marca-bow-recorte.png", 360, 184, "#D7262E"),
    ("Rio Ka", "marca-rio-ka-recorte.png", 360, 208, "#4A2A8C"),
    ("SuperMatic", "marca-supermatic-recorte.png", 216, 129, "#F2350A"),
]


def brand(i, nombre, archivo, w, h, accent):
    return (f'      <li class="brand-item" data-reveal style="--i:{i};--accent:{accent}"><a href="#" aria-label="Marca {nombre}">'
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
    return f'''      <a class="cta-card{clase} arch" href="#" data-reveal style="--i:{i}">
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
    "makro": logo("cliente-makro.webp", 320, 80),
}


FRAG = {
    "ARROW": ARROW,
    "SVC_ARCOS": "\n".join(svc_arcos(k, *x) for k, x in enumerate(SERVICIOS)),
    "SVC_H1": "\n".join(svc_h1(k, *x) for k, x in enumerate(SERVICIOS)),
    "SVC_H2_PICS": "\n".join(svc_h2_pic(k, *x) for k, x in enumerate(SERVICIOS)),
    "SVC_H2_ROWS": "\n".join(svc_h2_row(k, *x) for k, x in enumerate(SERVICIOS)),
    "SVC_H3": "\n".join(svc_h3(k, *x) for k, x in enumerate(SERVICIOS)),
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

    "LOGOS_A": L["d1"] + L["exito"] + L["favorita"] + L["aje"] + L["3a"] + L["makro"],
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



# Íconos de los pilares de maquila
FRAG["ICO_DES"] = '<svg viewBox="0 0 24 24" fill="none"><path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M7.5 15h9" stroke="currentColor" stroke-width="1.6"/></svg>'
FRAG["ICO_PRO"] = '<svg viewBox="0 0 24 24" fill="none"><path d="M3 20V10l5 3V10l5 3V6l8 4v10H3Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>'
FRAG["ICO_CAL"] = '<svg viewBox="0 0 24 24" fill="none"><path d="M12 3 5 6v5c0 4.5 3 8.3 7 10 4-1.7 7-5.5 7-10V6l-7-3Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="m9 12 2 2 4-4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def partes(archivo):
    """Separa un archivo de variante en sus partes CSS, HTML y JS."""
    v = (base / "src" / archivo).read_text(encoding="utf-8")
    _, resto = v.split("<!--CSS-->\n", 1)
    css, resto = resto.split("<!--HTML-->\n", 1)
    html, js = resto.split("<!--JS-->\n", 1)
    return css, html, js


def rediseno_html(out):
    """Cambios de marcado de la versión rediseñada (skill frontend-design)."""
    cambios = [
        ('aria-label="Imagen 1: familia" aria-current="true"><i></i>', 'aria-label="Imagen 1: familia" aria-current="true"><i></i><span>Los hogares</span>'),
        ('aria-label="Imagen 2: línea de producción"><i></i>', 'aria-label="Imagen 2: línea de producción"><i></i><span>La producción</span>'),
        ('aria-label="Imagen 3: nuestra sede"><i></i>', 'aria-label="Imagen 3: nuestra sede"><i></i><span>Nuestra sede</span>'),
        ('productos para <em>tu marca</em>', 'productos para tu marca'),
    ]
    for a, b in cambios:
        assert a in out, a
        out = out.replace(a, b)
    return out


def armar(marcas, hacemos, extra=None):
    """Arma la página con la variante de Marcas (src/marcas-*.html) y la de Qué hacemos (src/hacemos-*.html)."""
    out = src
    for clave, archivo in (("MARCAS", f"marcas-{marcas}.html"), ("HACEMOS", f"hacemos-{hacemos}.html")):
        css, html, js = partes(archivo)
        out = (out.replace(f"%%{clave}_CSS%%\n", css).replace(f"%%{clave}_HTML%%\n", html)
                  .replace(f"%%{clave}_JS%%\n", js))
    extras = (extra,) if isinstance(extra, str) else (extra or ())
    capas = [partes(f"{e}.html") for e in extras]
    out = (out.replace("%%EXTRA_CSS%%\n", "".join(c for c, _, _ in capas))
              .replace("%%EXTRA_JS%%\n", "".join(j for _, _, j in capas)))
    if "rediseno" in extras:
        out = rediseno_html(out)
    # 1) fragmentos (pueden contener a su vez %%archivo%%)
    out = re.sub(r"%%([A-Z][A-Z0-9_]*)%%", lambda m: FRAG[m.group(1)], out)
    # 2) archivos en base64
    out = re.sub(r"%%([\w./\-]+\.\w+)%%",
                 lambda m: base64.b64encode((base / "assets" / m.group(1)).read_bytes()).decode(), out)
    assert "%%" not in out, "Quedó un marcador sin reemplazar: " + out[out.find("%%") - 80:out.find("%%") + 40]
    return out


# Página principal (variantes elegidas) y las variantes para comparar
MARCAS_ELEGIDA = "v0"      # la original: círculos que flotan
HACEMOS_ELEGIDA = "h1"     # fichas con esquinas rectas
PAGINAS = [("inicio.html", MARCAS_ELEGIDA, HACEMOS_ELEGIDA, "scroll-pro"),  # con animaciones de scroll
           ("inicio-rediseno.html", MARCAS_ELEGIDA, HACEMOS_ELEGIDA, ("scroll-pro", "rediseno")),  # propuesta para comparar
           # tres versiones de «Qué hacemos» dentro del rediseño, para elegir
           ("inicio-rediseno-paneles.html", MARCAS_ELEGIDA, "q1", ("scroll-pro", "rediseno")),
           ("inicio-rediseno-color.html", MARCAS_ELEGIDA, "q2", ("scroll-pro", "rediseno")),
           ("inicio-rediseno-mosaico.html", MARCAS_ELEGIDA, "q3", ("scroll-pro", "rediseno")),
           ("inicio-rediseno-vitrina.html", MARCAS_ELEGIDA, "q4", ("scroll-pro", "rediseno")),
           ("inicio-rediseno-circulos.html", MARCAS_ELEGIDA, "q5", ("scroll-pro", "rediseno")),
           ("inicio-rediseno-inmersivo.html", MARCAS_ELEGIDA, "q6", ("scroll-pro", "rediseno")),
           ("inicio-rediseno-revelado.html", MARCAS_ELEGIDA, "q7", ("scroll-pro", "rediseno")),
           ("inicio-rediseno-carrusel.html", MARCAS_ELEGIDA, "q8", ("scroll-pro", "rediseno")),
           ("inicio-rediseno-cursor.html", MARCAS_ELEGIDA, "q9", ("scroll-pro", "rediseno")),
           # tres rediseños completos con la skill UI/UX Pro Max (color, tipografía y estilo nuevos)
           ("diseno-1-bloques.html", MARCAS_ELEGIDA, "q2", ("scroll-pro", "rediseno", "ds-bloques")),
           ("diseno-2-fresco.html", MARCAS_ELEGIDA, "q5", ("scroll-pro", "rediseno", "ds-fresco")),
           ("diseno-3-editorial.html", MARCAS_ELEGIDA, "q9", ("scroll-pro", "rediseno", "ds-editorial"))]
for nombre, marcas, hacemos, extra in PAGINAS:
    out = armar(marcas, hacemos, extra)
    (base / nombre).write_text(out, encoding="utf-8")
    print(f"{nombre}: {len(out) / 1024:.0f} KB")


# ---------------------------------------------------------------------
# Versión «Glow up»: la página original llevada al diseño de referencia
# (plantilla propia en src/glowup.html; textos, logos y enlaces del original)
# ---------------------------------------------------------------------
ICO = {
    "sobre": '<svg class="ct-ico" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="38" height="27" rx="3"/><path d="m6 13 18 14 18-14"/></svg>',
    "manos": '<svg class="ct-ico" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 22l7-8 7 3 6-3 6 3 7-3 7 8"/><path d="M18 17l-5 6a2.5 2.5 0 0 0 3.6 3.4L22 22l9 9a2.3 2.3 0 0 1-3.3 3.3L24 31"/><path d="M28 32.5a2.3 2.3 0 0 1-3.3 3.3l-2.6-2.6M24.6 35.4a2.3 2.3 0 0 1-3.3 3.3l-3.6-3.6M11 25l6.5 6.5M37 25l-6 6"/></svg>',
    "chat": '<svg class="ct-ico" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M6 8h24a3 3 0 0 1 3 3v12a3 3 0 0 1-3 3H15l-7 6v-6H6a3 3 0 0 1-3-3V11a3 3 0 0 1 3-3Z"/><path d="M33 16h9a3 3 0 0 1 3 3v12a3 3 0 0 1-3 3h-2v6l-7-6H21a3 3 0 0 1-3-3v-1"/></svg>',
}


def g_card(i, foto, alt, pos, tag, titulo, texto, enlace):
    return (f'      <li data-reveal style="--i:{i + 1}"><a class="card" href="#">'
            f'<span class="card-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="1074" height="934" alt="{alt}" style="object-position:{pos}"></span>'
            f'<span class="card-b"><span class="card-n" aria-hidden="true">0{i + 1}</span><h3>{titulo}</h3><p>{texto}</p>'
            f'<span class="go" aria-hidden="true">{ARROW}</span></span></a></li>')


def g_tile(i, nombre, archivo, w, h, accent):
    return (f'      <li data-reveal style="--i:{i}"><a class="tile" href="#" style="--accent:{accent}" aria-label="Marca {nombre}">'
            f'<img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}" loading="lazy"></a></li>')


def g_ct(clase, ico, titulo, texto):
    return (f'      <a class="ct-item{clase}" href="#" data-reveal>{ICO[ico]}'
            f'<span><strong>{titulo}</strong><small>{texto}</small></span><span class="go" aria-hidden="true">{ARROW}</span></a>')


def g_novedades():
    filas = []
    patron = (r'<li class="nv-item" data-cat="([^"]+)".*?%%fotos/([^%]+)%%" width="(\d+)" height="(\d+)".*?'
              r'<span class="cat">([^<]+)</span><time datetime="([^"]+)">([^<]+)</time>.*?'
              r'<span class="news-title">([^<]+)</span>')
    for k, (cat, foto, w, h, nombre, fecha, txt, titulo) in enumerate(re.findall(patron, src, re.S)):
        filas.append(f'      <li data-cat="{cat}" data-reveal style="--i:{k}"><a href="#">'
                     f'<span class="r-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="{w}" height="{h}" alt="" loading="lazy"><span class="nv-tag">Ejemplo</span></span>'
                     f'<span><span class="meta"><span class="cat">{nombre}</span><time datetime="{fecha}">{txt}</time></span><h3>{titulo}</h3></span>'
                     f'<span class="go" aria-hidden="true">{ARROW}</span></a></li>')
    assert len(filas) == 5, len(filas)
    return "\n".join(filas)


def glowup(variante=None):
    out = (base / "src" / "glowup.html").read_text(encoding="utf-8")
    if variante:
        out = variante(out)
    pie = re.search(r"<footer.*?</footer>", src, re.S).group(0)
    frag = dict(FRAG)
    frag.update({
        "G_CARDS": "\n".join(g_card(k, *x) for k, x in enumerate(SERVICIOS)),
        "G_TILES": "\n".join(g_tile(k, *m) for k, m in enumerate(MARCAS)),
        "G_NV": g_novedades(),
        "G_CT": "\n".join([
            g_ct(" contact", "sobre", "Contacto comercial", "Cotiza un producto o consulta por maquila."),
            g_ct("", "manos", "Trabaja con nosotros", "Conoce las vacantes y súmate al equipo."),
            g_ct("", "chat", "Queremos escucharte", "Envíanos tus preguntas, sugerencias o reclamos."),
        ]),
        "FOOTER": pie,
    })
    for _ in range(2):  # el pie y las filas traen a su vez marcadores
        out = re.sub(r"%%([A-Z][A-Z0-9_]*)%%", lambda m: frag[m.group(1)], out)
    out = re.sub(r"%%([\w./\-]+\.\w+)%%",
                 lambda m: base64.b64encode((base / "assets" / m.group(1)).read_bytes()).decode(), out)
    assert "%%" not in out, out[out.find("%%") - 80:out.find("%%") + 40]
    # Todo va incrustado en el archivo: la carga diferida no ahorra nada y algunos
    # visores (vista previa del celular, apps de archivos) nunca la disparan.
    return out.replace(' loading="lazy"', '')


out = glowup()
(base / "inicio-glowup.html").write_text(out, encoding="utf-8")
print(f"inicio-glowup.html: {len(out) / 1024:.0f} KB")


def variante(letra, clase):
    """Otra versión de «Qué hacemos»: añade su clase, su CSS y su JS a la página base."""
    def aplicar(html):
        extra = (base / "src" / f"glowup-{letra}-quehacemos.css").read_text(encoding="utf-8")
        js = (base / "src" / f"glowup-{letra}-quehacemos.js").read_text(encoding="utf-8")
        html = html.replace('<section class="wrap qh"', f'<section class="wrap qh {clase}"', 1)
        html = html.replace("</style>", extra + "\n</style>", 1)
        return html.replace("</body>", "<script>\n" + js + "</script>\n</body>", 1)
    return aplicar


# B: placa blanca flotante, inclinación 3D y pila en celular
# C: foto en ventana de arco que se abre hasta llenar el bloque
for letra, clase in (("b", "vb"), ("c", "vc")):
    out = glowup(variante(letra, clase))
    (base / f"inicio-glowup-{letra}.html").write_text(out, encoding="utf-8")
    print(f"inicio-glowup-{letra}.html: {len(out) / 1024:.0f} KB")
