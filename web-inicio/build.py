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
    return f'''      <a class="biz arch" href="#" data-arch data-reveal data-tilt style="--i:{i}">
        <div class="ph arch biz-photo">
          <img class="ph-img" src="data:image/webp;base64,%%fotos/{foto}%%" width="760" height="912" alt="{alt}" style="object-position:{pos}">
        </div>
        <div class="biz-text">
          <span class="biz-tag">{tag}</span>
          <h3>{titulo}</h3>
          <p>{texto}</p>
        </div>
        <div class="go"><span class="link">{enlace}</span><span class="circle-go" aria-hidden="true">{ARROW}</span></div>
      </a>'''


MARCAS = [  # nombre, archivo, ancho, alto, color de acento (tomado del logo)
    ("Victory", "marca-victory-recorte.png", 360, 185, "#E01A14"),
    ("Arras", "marca-arras-recorte.png", 360, 107, "#F2CC00"),
    ("Bow", "marca-bow-recorte.png", 360, 184, "#D7262E"),
    ("Rio Ka", "marca-rio-ka-recorte.png", 360, 208, "#4A2A8C"),
]


def brand_tab(i, nombre, accent):
    sel = "true" if i == 0 else "false"
    return (f'        <button class="b-tab" type="button" role="tab" id="b-tab-{i}" aria-selected="{sel}" '
            f'aria-controls="b-stage" tabindex="{0 if i == 0 else -1}" data-i="{i}" data-name="{nombre}" '
            f'style="--accent:{accent}"><span class="b-num">0{i + 1}</span>'
            f'<span class="b-name">{nombre}</span><span class="b-arrow" aria-hidden="true">{ARROW}</span>'
            f'<span class="b-bar" aria-hidden="true"></span></button>')


def brand_logo(i, nombre, archivo, w, h):
    act = " is-on" if i == 0 else ""
    return (f'          <img class="b-logo{act}" src="data:image/png;base64,%%{archivo}%%" '
            f'alt="{nombre}" width="{w}" height="{h}">')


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
        card(0, "aseo-hogar.webp", "Canasta con ropa limpia", "50% 90%", "Línea 01", "Aseo del hogar",
             'Detergentes y jabones para lavar la ropa y limpiar cada espacio de la casa. '
             '<span class="pend">[POR VALIDAR: líneas]</span>', "Ver aseo del hogar"),
        card(1, "cuidado-personal.webp", "Jabones artesanales con lavanda", "50% 50%", "Línea 02", "Cuidado personal",
             'Jabones y productos para el cuidado diario de toda la familia. '
             '<span class="pend">[POR VALIDAR: líneas]</span>', "Ver cuidado personal"),
        card(2, "maquila-laboratorio.webp", "Equipo de laboratorio trabajando", "50% 40%", "Servicio", "Maquila",
             "Desarrollamos y fabricamos productos de aseo y cuidado personal para otras marcas.", "Conocer la maquila"),
    ]),
    "BRAND_TABS": "\n".join(brand_tab(k, m[0], m[4]) for k, m in enumerate(MARCAS)),
    "BRAND_LOGOS": "\n".join(brand_logo(k, *m[:4]) for k, m in enumerate(MARCAS)),
    "BRAND_COUNT": f"0{len(MARCAS)}",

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

# 1) fragmentos (pueden contener a su vez %%archivo%%)
out = re.sub(r"%%([A-Z_]+)%%", lambda m: FRAG[m.group(1)], src)
# 2) archivos en base64
out = re.sub(r"%%([\w./\-]+\.\w+)%%",
             lambda m: base64.b64encode((base / "assets" / m.group(1)).read_bytes()).decode(), out)
assert "%%" not in out, "Quedó un marcador sin reemplazar"
(base / "inicio.html").write_text(out, encoding="utf-8")
print(f"inicio.html: {len(out) / 1024:.0f} KB")
