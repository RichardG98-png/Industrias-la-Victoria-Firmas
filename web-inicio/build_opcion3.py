"""Arma la Opción 3 (estructura y estilo de referencias/plantilla-opcion3.html
con todo el contenido de la página actual) a partir de src/opcion3.html.

- %%BLOQUE%% (mayúsculas) se reemplaza por los fragmentos de abajo.
- %%ruta/archivo.ext%% se reemplaza por el archivo de assets/ en base64.

Genera dos versiones que solo cambian el color de acento:
  inicio-opcion3.html       acento azul claro (principal)
  inicio-opcion3-lima.html  acento lima, como la plantilla

Uso: python3 web-inicio/build_opcion3.py
"""
import base64
import pathlib
import re

base = pathlib.Path(__file__).parent
src = (base / "src" / "opcion3.html").read_text(encoding="utf-8")

ICONOS = {
    "ropa": '<svg viewBox="0 0 24 24"><path d="M8 4 4 6.5 5.5 10 7.5 9V20h9V9l2 1L20 6.5 16 4c-.6 1.5-2.2 2.5-4 2.5S8.6 5.5 8 4Z"/></svg>',
    "hogar": '<svg viewBox="0 0 24 24"><path d="M4 11 12 4l8 7"/><path d="M6 9.5V20h12V9.5"/><path d="M10 20v-5h4v5"/></svg>',
    "personal": '<svg viewBox="0 0 24 24"><path d="M12 3.5s-6 6.6-6 11a6 6 0 0 0 12 0c0-4.4-6-11-6-11Z"/><path d="M9.2 15.2a2.9 2.9 0 0 0 2.8 2.5"/></svg>',
    "formulas": '<svg viewBox="0 0 24 24"><path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3"/><path d="M7.5 15h9"/></svg>',
    "portafolio": '<svg viewBox="0 0 24 24"><path d="M12 3 4 7v10l8 4 8-4V7l-8-4Z"/><path d="m4 7 8 4 8-4M12 11v10"/></svg>',
    "materias": '<svg viewBox="0 0 24 24"><path d="M12 3.5s-6 6.6-6 11a6 6 0 0 0 12 0c0-4.4-6-11-6-11Z"/><path d="M9.2 15.2a2.9 2.9 0 0 0 2.8 2.5"/></svg>',
    "comercial": '<svg viewBox="0 0 24 24"><rect x="4" y="8" width="16" height="11" rx="2"/><path d="M9 8V6.5A1.5 1.5 0 0 1 10.5 5h3A1.5 1.5 0 0 1 15 6.5V8M4 13h16"/></svg>',
    "empleo": '<svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3"/><circle cx="16.5" cy="9" r="2.5"/><path d="M3 19c0-3.3 2.7-5 6-5s6 1.7 6 5M14.5 14.5c3 0 6.5 1 6.5 4.5"/></svg>',
    "usuario": '<svg viewBox="0 0 24 24"><path d="M5 5h14a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-8l-4 3v-3H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Z"/><path d="M8 9.5h8M8 12.5h5"/></svg>',
}

# Marcas: nombre, logo recortado, ancho, alto, color tomado del logo
MARCAS = [
    ("Victory", "marca-victory-recorte.png", 360, 185, "#E01A14"),
    ("Arras", "marca-arras-recorte.png", 360, 107, "#F2CC00"),
    ("Bow", "marca-bow-recorte.png", 360, 184, "#D7262E"),
    ("Rio Ka", "marca-rio-ka-recorte.png", 360, 208, "#4A2A8C"),
    ("SuperMatic", "marca-supermatic-recorte.png", 216, 129, "#F2350A"),
]


def hero_disc(nombre, archivo, w, h, color):
    return (f'            <a href="#marcas" aria-label="Marca {nombre}">'
            f'<img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}"></a>')


def brand_card(i, nombre, archivo, w, h, color):
    return (f'      <li class="brand-card" data-reveal style="--i:{i};--b:{color}"><a href="#" aria-label="Marca {nombre}">'
            f'<span class="b-logo"><img src="data:image/png;base64,%%{archivo}%%" alt="" width="{w}" height="{h}" loading="lazy"></span>'
            f'<span class="b-foot"><h3>{nombre}</h3><span class="dot-arrow"></span></span></a></li>')


# Qué hacemos: foto, alt, encuadre, ícono, título, texto
SERVICIOS = [
    ("prod-ropa.webp", "Detergentes, suavizantes y desmanchador Victory", "50% 60%", "ropa", "Cuidado de tu ropa",
     "Detergentes y jabones para lavar la ropa."),
    ("prod-hogar.webp", "Desengrasante, limpiapisos, jabón líquido y limpiavidrios Victory y Arras", "55% 55%", "hogar",
     "Cuidado de tu hogar", "Productos para limpiar cada espacio de la casa."),
    ("prod-personal.webp", "Jabones de tocador Eco Victory", "50% 55%", "personal", "Cuidado personal",
     "Jabones y productos para el cuidado diario de toda la familia."),
]


def feature(i, foto, alt, pos, ico, titulo, texto):
    return (f'      <a href="#" class="feature" data-reveal style="--i:{i}">'
            f'<span class="feature-photo"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="1000" height="560" alt="{alt}" style="object-position:{pos}" loading="lazy"></span>'
            f'<span class="feature-head"><span class="icon-circle">{ICONOS[ico]}</span><h3>{titulo}</h3></span>'
            f'<p>{texto}</p></a>')


# Maquila: foto, alt, ícono, título
MAQUILA = [
    ("maquila-formulas.webp", "Pipeta dosificando un líquido en tubos de ensayo de laboratorio", "formulas", "Fórmulas a la medida"),
    ("hero-produccion.webp", "Operario en la línea de producción", "portafolio", "Portafolio listo para tu marca"),
    ("maquila-laboratorio.webp", "Equipo de laboratorio trabajando", "materias", "Materias primas a tu necesidad"),
]


def maquila(i, foto, alt, ico, titulo):
    return (f'      <li data-reveal style="--i:{i}"><button class="service" type="button" aria-pressed="false">'
            f'<img src="data:image/webp;base64,%%fotos/{foto}%%" alt="{alt}" loading="lazy">'
            f'<span class="mq-tint" aria-hidden="true"><img src="data:image/png;base64,%%logo-industrias-la-victoria-blanco.png%%" width="227" height="72" alt=""></span>'
            f'<span class="service-label"><span class="icon-circle">{ICONOS[ico]}</span><span class="sl-text"><strong>{titulo}</strong></span></span>'
            f'</button></li>')


CLIENTES = [("cliente-d1.webp", 140, 140), ("cliente-exito.webp", 140, 140), ("cliente-favorita.webp", 320, 113),
            ("cliente-aje.webp", 320, 116), ("cliente-3a.webp", 256, 140), ("cliente-makro.webp", 320, 80)]
LOGOS = "".join(f'<div class="logo-tile"><img src="data:image/webp;base64,%%{a}%%" alt="" width="{w}" height="{h}" loading="lazy"></div>'
                for a, w, h in CLIENTES)

# Novedades (contenido de ejemplo, marcado como tal)
NOVEDADES = [
    ("actualidad", "planta.webp", 1100, 690, "Actualidad", "2026-12-10", "10 dic 2026",
     "Así preparamos cada pedido antes de llegar a tu tienda",
     "Un recorrido por nuestro centro de distribución: almacenamiento, alistamiento y despacho de productos a todo el país."),
    ("tips", "aseo-hogar.webp", 1250, 673, "Tips", "2026-12-03", "3 dic 2026",
     "5 hábitos para que tu ropa se vea como nueva por más tiempo",
     "Separa por colores, dosifica bien el detergente y sigue las etiquetas: pequeños cambios que cuidan tus prendas."),
    ("oportunidades", "noticia-2.webp", 400, 400, "Oportunidades", "2026-11-26", "26 nov 2026",
     "¿Quieres trabajar con nosotros? Así publicaremos nuestras convocatorias",
     "En este espacio encontrarás las ofertas laborales vigentes y los pasos para postularte."),
    ("marcas", "novedad-marcas.webp", 1000, 750, "Nuestras marcas", "2026-11-18", "18 nov 2026",
     "Lanzamientos y novedades de nuestras marcas en un solo lugar",
     "Aquí compartiremos nuevos productos y presentaciones de Victory, Arras, Bow, Rio Ka y SuperMatic."),
    ("innovacion", "maquila-laboratorio.webp", 1074, 934, "Innovación", "2026-11-05", "5 nov 2026",
     "Del laboratorio a tu hogar: así desarrollamos una fórmula",
     "Investigación, pruebas y control de calidad: las etapas detrás de cada producto que fabricamos."),
]


def novedad(i, cat, foto, w, h, nombre, fecha, fecha_txt, titulo, texto):
    return (f'      <li class="nv-item" data-cat="{cat}" data-reveal style="--i:{i % 3}"><a class="nv-card" href="#">'
            f'<span class="nv-ph"><img src="data:image/webp;base64,%%fotos/{foto}%%" width="{w}" height="{h}" alt="" loading="lazy"><span class="nv-tag">Ejemplo</span></span>'
            f'<span class="nv-body"><span class="meta"><span class="cat">{nombre}</span><time datetime="{fecha}">{fecha_txt}</time></span>'
            f'<h3>{titulo}</h3><p>{texto}</p>'
            f'<span class="read">Leer más <span class="dot-arrow"></span></span></span></a></li>')


# Trabajemos juntos: foto, alt, ícono, título, texto, ¿contacto?
CTAS = [
    ("cta-comercial.webp", "Apretón de manos en una reunión", "comercial", "Contacto comercial",
     "Cotiza un producto o consulta por maquila.", True),
    ("cta-empleo.webp", "Colaboradora celebrando con su equipo", "empleo", "Trabaja con nosotros",
     "Conoce las vacantes y súmate al equipo.", False),
    ("cta-usuario.webp", "Persona sonriendo, atención al usuario", "usuario", "Queremos escucharte",
     "Envíanos tus preguntas, sugerencias o reclamos.", False),
]


def cta(i, foto, alt, ico, titulo, texto, contacto):
    dot = '<span class="dot-arrow lg red"></span>' if contacto else '<span class="dot-arrow lg acc"></span>'
    return (f'      <a class="service" href="#" data-reveal style="--i:{i}">'
            f'<img src="data:image/webp;base64,%%fotos/{foto}%%" width="640" height="800" alt="{alt}" loading="lazy">'
            f'<span class="service-label"><span class="icon-circle">{ICONOS[ico]}</span>'
            f'<span class="sl-text"><strong>{titulo}</strong><small>{texto}</small></span>{dot}</span></a>')


FRAG = {
    "HERO_DISCS": "\n".join(hero_disc(*m) for m in MARCAS),
    "BRAND_CARDS": "\n".join(brand_card(k, *m) for k, m in enumerate(MARCAS)),
    "FEATURES": "\n".join(feature(k, *s) for k, s in enumerate(SERVICIOS)),
    "MAQUILA": "\n".join(maquila(k, *s) for k, s in enumerate(MAQUILA)),
    "LOGOS": LOGOS,
    "NOVEDADES": "\n".join(novedad(k, *n) for k, n in enumerate(NOVEDADES)),
    "CTAS": "\n".join(cta(k, *c) for k, c in enumerate(CTAS)),
}

ACENTOS = {
    # acento principal: azul claro que combina con el navy de la marca
    "inicio-opcion3.html": """  --accent:#8EC5FF;       /* azul claro: acento sobre fondos oscuros */
  --accent-2:#B5D9FF;
  --accent-line:#2F64C8;  /* líneas de acento sobre fondo blanco */
  --tag-bg:#EDF1F9;
  --tag-line:#D5DEEE;""",
    # segunda versión: acento lima como la plantilla
    "inicio-opcion3-lima.html": """  --accent:#D4F07A;       /* lima, como la plantilla */
  --accent-2:#C3E45E;
  --accent-line:#A9CF3A;
  --tag-bg:#F3F9DF;
  --tag-line:#E4F1B8;""",
}


def armar(acento):
    out = src.replace("%%ACCENT%%", acento)
    out = re.sub(r"%%([A-Z][A-Z0-9_]*)%%", lambda m: FRAG[m.group(1)], out)
    out = re.sub(r"%%([\w./\-]+\.\w+)%%",
                 lambda m: base64.b64encode((base / "assets" / m.group(1)).read_bytes()).decode(), out)
    assert "%%" not in out, "Quedó un marcador sin reemplazar: " + out[out.find("%%") - 80:out.find("%%") + 40]
    return out


for nombre, acento in ACENTOS.items():
    out = armar(acento)
    (base / nombre).write_text(out, encoding="utf-8")
    print(f"{nombre}: {len(out) / 1024:.0f} KB")
