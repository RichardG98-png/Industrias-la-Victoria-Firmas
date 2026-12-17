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
# ---------------------------------------------------------------------
# Versión «Movimiento»: plantilla propia (src/movimiento.html), mismo contenido y colores
# ---------------------------------------------------------------------
def movimiento():
    t = (base / "src" / "movimiento.html").read_text(encoding="utf-8")
    pie = src[src.index("<footer"):src.index("</footer>") + 9].replace("%%ARROW%%", ARROW)
    icos = re.findall(r'<i aria-hidden="true">(.*?)</i>', src[src.index('class="mq-chips"'):src.index("</ul>", src.index('class="mq-chips"'))])
    icos = [FRAG[i[2:-2]] if i.startswith("%%") else i for i in icos]
    hz = []
    for k, (foto, alt, pos, _t, titulo, texto, _e) in enumerate(SERVICIOS):
        hz.append(f'      <a class="hz-card" href="#"><span class="hz-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" '
                  f'width="1074" height="934" alt="{alt}" style="object-position:{pos}"></span>'
                  f'<span class="hz-txt"><span class="hz-num" aria-hidden="true">0{k + 1}</span><span><h3>{titulo}</h3><p>{texto}</p>'
                  f'<span class="hz-go">Ver productos<i aria-hidden="true">{ARROW}</i></span></span></span></a>')
    mk = [f'      <li style="--i:{k}"><a href="#" style="--accent:{ac}" aria-label="Marca {n}"><span class="mk-logo">'
          f'<img src="data:image/png;base64,%%{f}%%" alt="" width="{w}" height="{h}"></span>'
          f'<span class="mk-name">{n}{ARROW}</span></a></li>' for k, (n, f, w, h, ac) in enumerate(MARCAS)]
    # Novedades: mismas publicaciones de ejemplo que la página principal
    nv = []
    for m in re.finditer(r'<li class="nv-item" data-cat="(\w+)".*?%%fotos/([\w.-]+)%%" width="(\d+)" height="(\d+)".*?<span class="cat">(.*?)</span><time datetime="(.*?)">(.*?)</time>.*?'
                         r'<span class="news-title">(.*?)</span>.*?</h3>\s*<p>(.*?)</p>', src, re.S):
        cat, foto, fw, fh, catn, dt, fecha, titulo, texto = m.groups()
        nv.append(f'      <li class="nv-row" data-cat="{cat}" data-rise style="--i:{len(nv)}"><a href="#">'
                  f'<span class="r-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="{fw}" height="{fh}" alt="" loading="lazy"><span class="nv-tag">Ejemplo</span></span>'
                  f'<span class="r-meta"><span class="cat">{catn}</span><time datetime="{dt}">{fecha}</time></span>'
                  f'<span class="r-main"><h3>{titulo}</h3><p>{texto}</p></span><span class="r-go" aria-hidden="true">{ARROW}</span></a></li>')
    assert len(nv) == 5, len(nv)
    ct = []
    for k, (cl, foto, alt, titulo, texto) in enumerate([
            (" contact", "cta-comercial.webp", "Apretón de manos en una reunión", "Contacto comercial", "Cotiza un producto o consulta por maquila."),
            ("", "cta-empleo.webp", "Colaboradora celebrando con su equipo", "Trabaja con nosotros", "Conoce las vacantes y súmate al equipo."),
            ("", "cta-usuario.webp", "Persona sonriendo, atención al usuario", "Queremos escucharte", "Envíanos tus preguntas, sugerencias o reclamos.")]):
        ct.append(f'      <a class="ct-row{cl}" href="#" data-rise style="--i:{k}"><span class="ct-num">0{k + 1}</span><strong>{titulo}</strong><small>{texto}</small>'
                  f'<span class="ct-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="760" height="950" alt="{alt}" loading="lazy"></span>'
                  f'<span class="ct-go" aria-hidden="true">{ARROW}</span></a>')
    band = "".join(f"<span>{n}<b></b></span>" for n, *_ in MARCAS)
    frag = dict(FRAG, FOOTER=pie, HZ_CARDS="\n".join(hz), MK_WALL="\n".join(mk), NV_ROWS="\n".join(nv), CT_ROWS="\n".join(ct),
                BAND=band, MQ_ICO_1=icos[0], MQ_ICO_2=icos[1], MQ_ICO_3=icos[2])
    t = re.sub(r"%%([A-Z][A-Z0-9_]*)%%", lambda m: frag[m.group(1)], t)
    t = re.sub(r"%%([\w./\-]+\.\w+)%%", lambda m: base64.b64encode((base / "assets" / m.group(1)).read_bytes()).decode(), t)
    assert "%%" not in t, t[t.find("%%") - 80:t.find("%%") + 40]
    (base / "inicio-movimiento.html").write_text(t, encoding="utf-8")
    print(f"inicio-movimiento.html: {len(t) / 1024:.0f} KB")


for nombre, marcas, hacemos, extra in PAGINAS:
    out = armar(marcas, hacemos, extra)
    (base / nombre).write_text(out, encoding="utf-8")
    print(f"{nombre}: {len(out) / 1024:.0f} KB")
movimiento()
