"""Arma el rediseño desde cero: web-inicio/inicio-rediseno-cero.html

Plantilla: src/cero.html (diseño nuevo, independiente de las capas de build.py).
Contenido: el mismo de la página actual (textos, links, logos y fotos).
- %%BLOQUE%% (mayúsculas) se reemplaza por los fragmentos de abajo.
- %%ruta/archivo.ext%% se reemplaza por el archivo de assets/ en base64.

Uso: python3 web-inicio/build_cero.py
"""
import base64
import pathlib
import re

base = pathlib.Path(__file__).parent
tpl = (base / "src" / "cero.html").read_text(encoding="utf-8")
actual = (base / "src" / "inicio.html").read_text(encoding="utf-8")

ARROW = ('<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" '
         'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')

# Íconos tomados tal cual de la página actual
SOCIAL = re.search(r'<div class="social">(.*?)</div>', actual, re.S).group(1).strip()
CHIP_ICOS = re.findall(r'<i aria-hidden="true">(.*?)</i>', actual)[:3]
PIN = re.search(r'<li>(<svg[^\n]*?)<span>Chinchiná', actual).group(1)
ICO_DES = ('<svg viewBox="0 0 24 24" fill="none"><path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 '
           '1.7-3l-5-9V3" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M7.5 15h9" '
           'stroke="currentColor" stroke-width="1.6"/></svg>')
CHIP_ICOS = [ICO_DES if "%%" in c else c for c in CHIP_ICOS]

MARCAS = [  # nombre, archivo, ancho, alto, color de acento (tomado del logo)
    ("Victory", "marca-victory-recorte.png", 360, 185, "#E01A14"),
    ("Arras", "marca-arras-recorte.png", 360, 107, "#F2CC00"),
    ("Bow", "marca-bow-recorte.png", 360, 184, "#D7262E"),
    ("Rio Ka", "marca-rio-ka-recorte.png", 360, 208, "#4A2A8C"),
    ("SuperMatic", "marca-supermatic-recorte.png", 216, 129, "#F2350A"),
]

SERVICIOS = [  # foto, texto alternativo, encuadre, título, texto
    ("prod-ropa.webp", "Detergentes, suavizantes y desmanchador Victory", "50% 60%", "Cuidado de tu ropa",
     "Detergentes y jabones para lavar la ropa."),
    ("prod-hogar.webp", "Desengrasante, limpiapisos, jabón líquido y limpiavidrios Victory y Arras", "55% 55%",
     "Cuidado de tu hogar", "Productos para limpiar cada espacio de la casa."),
    ("prod-personal.webp", "Jabones de tocador Eco Victory", "50% 55%", "Cuidado personal",
     "Jabones y productos para el cuidado diario de toda la familia."),
]

CLIENTES = [("cliente-d1.webp", 140, 140), ("cliente-exito.webp", 140, 140), ("cliente-favorita.webp", 320, 113),
            ("cliente-aje.webp", 320, 116), ("cliente-3a.webp", 256, 140), ("cliente-makro.webp", 320, 80)]

NOVEDADES = [  # categoría (filtro), etiqueta, fecha ISO, fecha, foto, ancho, alto, título, texto
    ("actualidad", "Actualidad", "2026-12-10", "10 dic 2026", "planta.webp", 1100, 690,
     "Así preparamos cada pedido antes de llegar a tu tienda",
     "Un recorrido por nuestro centro de distribución: almacenamiento, alistamiento y despacho de productos a todo el país."),
    ("tips", "Tips", "2026-12-03", "3 dic 2026", "aseo-hogar.webp", 1250, 673,
     "5 hábitos para que tu ropa se vea como nueva por más tiempo",
     "Separa por colores, dosifica bien el detergente y sigue las etiquetas: pequeños cambios que cuidan tus prendas."),
    ("oportunidades", "Oportunidades", "2026-11-26", "26 nov 2026", "noticia-2.webp", 400, 400,
     "¿Quieres trabajar con nosotros? Así publicaremos nuestras convocatorias",
     "En este espacio encontrarás las ofertas laborales vigentes y los pasos para postularte."),
    ("marcas", "Nuestras marcas", "2026-11-18", "18 nov 2026", "novedad-marcas.webp", 1000, 750,
     "Lanzamientos y novedades de nuestras marcas en un solo lugar",
     "Aquí compartiremos nuevos productos y presentaciones de Victory, Arras, Bow, Rio Ka y SuperMatic."),
    ("innovacion", "Innovación", "2026-11-05", "5 nov 2026", "maquila-laboratorio.webp", 1074, 934,
     "Del laboratorio a tu hogar: así desarrollamos una fórmula",
     "Investigación, pruebas y control de calidad: las etapas detrás de cada producto que fabricamos."),
]

CTAS = [  # clase, foto, alt, título, texto
    ("is-contact", "cta-comercial.webp", "Apretón de manos en una reunión", "Contacto comercial",
     "Cotiza un producto o consulta por maquila."),
    ("is-navy", "cta-empleo.webp", "Colaboradora celebrando con su equipo", "Trabaja con nosotros",
     "Conoce las vacantes y súmate al equipo."),
    ("is-tint", "cta-usuario.webp", "Persona sonriendo, atención al usuario", "Queremos escucharte",
     "Envíanos tus preguntas, sugerencias o reclamos."),
]


def marca(i, nombre, archivo, w, h, accent):
    return (f'      <li class="bt" data-reveal style="--i:{i};--accent:{accent}">'
            f'<a href="#" aria-label="Ver productos de {nombre}">'
            f'<span class="bt-num" aria-hidden="true">0{i + 1}</span>'
            f'<span class="bt-logo"><img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></span>'
            f'<span class="bt-foot"><span class="bt-name">{nombre}</span>'
            f'<span class="bt-more">Ver productos <span class="ic">{ARROW}</span></span></span></a></li>')


def categoria(i, foto, alt, pos, titulo, texto):
    return (f'      <li class="cat" data-reveal style="--i:{i}"><a href="#">'
            f'<span class="cat-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="1000" height="560" '
            f'alt="{alt}" style="object-position:{pos}" loading="lazy"></span>'
            f'<span class="cat-body"><span class="cat-n" aria-hidden="true">0{i + 1}</span>'
            f'<h3>{titulo}</h3><span class="cat-text">{texto}</span>'
            f'<span class="cat-go" aria-hidden="true">{ARROW}</span></span></a></li>')


def chip(i, ico, texto):
    return (f'          <li><button class="mq-chip" type="button" aria-pressed="false">'
            f'<span class="mq-n" aria-hidden="true">0{i + 1}</span><i aria-hidden="true">{ico}</i>'
            f'<span class="mq-t">{texto}</span></button></li>')


def cliente(archivo, w, h):
    return (f'<div class="logo-tile"><img src="data:image/webp;base64,%%{archivo}%%" '
            f'alt="" width="{w}" height="{h}" loading="lazy"></div>')


def novedad(i, cat, etiqueta, iso, fecha, foto, w, h, titulo, texto):
    return f'''      <li class="nv-item" data-cat="{cat}" data-reveal style="--i:{i % 4}">
        <a class="nv-card" href="#">
          <span class="nv-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="{w}" height="{h}" alt="" loading="lazy"><span class="nv-tag">Ejemplo</span></span>
          <span class="nv-body">
            <span class="meta"><span class="cat-l">{etiqueta}</span><time datetime="{iso}">{fecha}</time></span>
            <h3>{titulo}</h3>
            <span class="nv-text">{texto}</span>
            <span class="read">Leer más {ARROW}</span>
          </span>
        </a>
      </li>'''


def cta(i, clase, foto, alt, titulo, texto):
    return (f'      <li class="cta {clase}" data-reveal style="--i:{i}"><a href="#">'
            f'<span class="cta-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="640" height="800" alt="{alt}" loading="lazy"></span>'
            f'<span class="cta-body"><strong>{titulo}</strong><span>{texto}</span>'
            f'<span class="cta-go" aria-hidden="true">{ARROW}</span></span></a></li>')


chips_txt = ["Fórmulas a la medida", "Portafolio listo para tu marca", "Materias primas a tu necesidad"]
clientes = "".join(cliente(*c) for c in CLIENTES)

FRAG = {
    "ARROW": ARROW,
    "SOCIAL": SOCIAL,
    "PIN": PIN,
    "MARCAS": "\n".join(marca(k, *m) for k, m in enumerate(MARCAS)),
    "HERO_MARCAS": "\n".join(f'      <a href="#marcas" aria-label="{m[0]}"><img src="data:image/png;base64,%%{m[1]}%%" alt="" width="{m[2]}" height="{m[3]}"></a>' for m in MARCAS),
    "CATEGORIAS": "\n".join(categoria(k, *s) for k, s in enumerate(SERVICIOS)),
    "CHIPS": "\n".join(chip(k, CHIP_ICOS[k], t) for k, t in enumerate(chips_txt)),
    "CLIENTES": clientes,
    "NOVEDADES": "\n".join(novedad(k, *n) for k, n in enumerate(NOVEDADES)),
    "CTAS": "\n".join(cta(k, *c) for k, c in enumerate(CTAS)),
}

out = re.sub(r"%%([A-Z][A-Z0-9_]*)%%", lambda m: FRAG[m.group(1)], tpl)
out = re.sub(r"%%([\w./\-]+\.\w+)%%",
             lambda m: base64.b64encode((base / "assets" / m.group(1)).read_bytes()).decode(), out)
assert "%%" not in out, out[out.find("%%") - 80:out.find("%%") + 40]
(base / "inicio-rediseno-cero.html").write_text(out, encoding="utf-8")
print(f"inicio-rediseno-cero.html: {len(out) / 1024:.0f} KB")
