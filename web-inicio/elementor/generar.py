"""Convierte la página original (inicio.html) en una plantilla de Elementor (versión gratis).

Mezcla: los textos, títulos y botones quedan como widgets normales de Elementor (se editan con clic);
las partes con animación o estructura especial van en widgets «HTML» con el código original.

Uso:  python3 web-inicio/elementor/generar.py [URL_BASE_DE_LAS_IMAGENES]
Por defecto, las imágenes apuntan a la biblioteca de medios del sitio de prueba (subidas en diciembre de 2026).
Resultado en web-inicio/elementor/salida/
"""
import hashlib
import json
import pathlib
import re
import shutil
import sys

aqui = pathlib.Path(__file__).parent
web = aqui.parent
BASE = sys.argv[1] if len(sys.argv) > 1 else \
    "https://industriaslavictoria.com/prueba_claude_co/wp-content/uploads/2026/12/"
salida = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else aqui / "salida"

# --- 1. Armar la página original con los mismos fragmentos que build.py, sin incrustar archivos ---
codigo = (web / "build.py").read_text(encoding="utf-8").split("# Página principal")[0]
ns = {"__file__": str(web / "build.py")}
exec(codigo, ns)
src, partes, FRAG = ns["src"], ns["partes"], ns["FRAG"]

out = src
for clave, archivo in (("MARCAS", "marcas-v0.html"), ("HACEMOS", "hacemos-h1.html")):
    css, html, js = partes(archivo)
    out = out.replace(f"%%{clave}_CSS%%\n", css).replace(f"%%{clave}_HTML%%\n", html).replace(f"%%{clave}_JS%%\n", js)
css, _, js = partes("scroll-pro.html")
out = out.replace("%%EXTRA_CSS%%\n", css).replace("%%EXTRA_JS%%\n", js)
out = re.sub(r"%%([A-Z][A-Z0-9_]*)%%", lambda m: FRAG[m.group(1)], out)

usados = []


def url(m):
    ruta = m.group(1)
    nombre = pathlib.PurePath(ruta).name
    if ruta not in usados:
        usados.append(ruta)
    return BASE + nombre


# fuente: se carga de Google Fonts; imágenes: dirección en la biblioteca de medios
out = re.sub(r'@font-face\{[^}]*%%[^}]*\}', "", out)
out = re.sub(r"data:[\w/+.-]+;base64,%%([\w./\-]+\.\w+)%%", url, out)
assert "%%" not in out, out[out.find("%%") - 80:out.find("%%") + 40]
nombres = [pathlib.PurePath(r).name for r in usados]
assert len(set(nombres)) == len(nombres), "Hay dos imágenes con el mismo nombre"


def entre(a, b, desde=0):
    i = out.index(a, desde)
    j = out.index(b, i) + len(b)
    return out[i:j]


# --- 2. CSS: todo queda dentro de .ilv (el contenedor que envuelve la página) ---
def prefijar(css):
    res, i = [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0:
            res.append(css[i:]); break
        sel = css[i:j]
        cuerpo_ini = j + 1
        sin_coment = re.sub(r"/\*.*?\*/", "", sel, flags=re.S)
        if sin_coment.strip().startswith("@"):
            if re.match(r"\s*@(media|supports)", sin_coment):
                k, prof = cuerpo_ini, 1
                while prof:
                    prof += {"{": 1, "}": -1}.get(css[k], 0); k += 1
                res.append(sel + "{" + prefijar(css[cuerpo_ini:k - 1]) + "}")
                i = k; continue
            k, prof = cuerpo_ini, 1   # @keyframes y otros: sin cambios
            while prof:
                prof += {"{": 1, "}": -1}.get(css[k], 0); k += 1
            res.append(css[i:k]); i = k; continue
        k = css.index("}", cuerpo_ini)
        nuevos = []
        coment = re.match(r"\s*(/\*.*?\*/\s*)*", sel, re.S).group(0)
        for s in sel[len(coment):].split(","):
            s = s.strip()
            if not s:
                continue
            s = s.replace("[data-reveal]", ":is([data-reveal],.rv)")
            if s in (":root", "html"):
                nuevos.append(s)
            elif s == "body":
                nuevos.append(".ilv")
            elif s.startswith(".js "):
                nuevos.append(".js .ilv " + s[4:])
            else:
                nuevos.append(".ilv " + s)
        res.append(coment + ",".join(nuevos) + "{" + css[cuerpo_ini:k] + "}")
        i = k + 1
    return "".join(res)


estilo = out[out.index("<style>") + 7:out.index("</style>")]
estilo = estilo.replace("overflow-x:hidden}", "overflow-x:clip}", 1)
FLECHA = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M2 8h11M9 4l4 4-4 4' "
          "fill='none' stroke='%23000' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")
REINICIO = """
/* ===== Ajustes para Elementor: quitan los estilos por defecto de Elementor y del tema (van primero) ===== */
.ilv{font-family:"Montserrat",system-ui,-apple-system,"Segoe UI",sans-serif;font-size:1.0625rem}
.ilv .e-con{--padding-top:0px;--padding-right:0px;--padding-bottom:0px;--padding-left:0px;--gap:0px;--row-gap:0px;--column-gap:0px;--width:auto;--min-height:0;padding:0;gap:0}
.ilv .elementor-widget:not(:last-child){margin-block-end:0;margin-bottom:0}
.ilv .elementor-widget-container{margin:0;padding:0}
.ilv .dc,.ilv .dc > .elementor-widget-container{display:contents}
.ilv .elementor-widget-heading,.ilv .elementor-widget-text-editor{color:inherit;font-family:inherit}
.ilv .hw{font-weight:800;line-height:1.05;letter-spacing:-.025em;text-wrap:balance}
.ilv .elementor-widget-text-editor p{margin:0}
.ilv .rv-1{--i:1}.ilv .rv-2{--i:2}.ilv .rv-3{--i:3}
"""
AJUSTES = """
.ilv .elementor-heading-title{font-size:inherit;line-height:inherit;letter-spacing:inherit;text-transform:inherit;text-shadow:inherit}
/* El editor de Elementor aplica colores y fuentes globales con más prioridad: se anulan aquí */
.ilv.ilv .elementor-widget-heading .elementor-heading-title.elementor-heading-title{color:inherit;font-family:inherit;font-weight:inherit}
.ilv.ilv .elementor-widget-text-editor.elementor-widget-text-editor{color:inherit;font-family:inherit;font-weight:inherit}
.ilv .hero-lead p{color:#E6ECF8}
.ilv .maquila-top .lead p{color:#fff;font-weight:600}
.ilv .story-card .sc-text p{color:var(--muted)}
/* Botones de Elementor con el estilo de la página */
.ilv.ilv .ebtn .elementor-button.elementor-button{display:inline-flex;align-items:center;justify-content:center;gap:.6rem;min-height:52px;padding:.8rem 1.7rem;border-radius:999px;font-family:inherit;font-weight:700;font-size:.95rem;line-height:1.2;letter-spacing:0;text-decoration:none;border:1.5px solid transparent;background:none;color:inherit;cursor:pointer;
  transition:background-color .2s ease,color .2s ease,border-color .2s ease,transform .16s var(--ease-out)}
.ilv.ilv .ebtn .elementor-button.elementor-button:active{transform:scale(.97)}
.ilv.ilv .ebtn-red .elementor-button.elementor-button{background:var(--red);color:#fff}
.ilv.ilv .ebtn-red .elementor-button.elementor-button:hover,.ilv.ilv .ebtn-red .elementor-button.elementor-button:focus{background:var(--red-hover);color:#fff}
.ilv.ilv .ebtn-white .elementor-button.elementor-button{background:#fff;color:var(--blue)}
.ilv.ilv .ebtn-white .elementor-button.elementor-button:hover,.ilv.ilv .ebtn-white .elementor-button.elementor-button:focus{background:var(--tint);color:var(--blue)}
.ilv.ilv .ebtn-line .elementor-button.elementor-button{border-color:rgba(255,255,255,.85);color:#fff}
.ilv.ilv .ebtn-line .elementor-button.elementor-button:hover,.ilv.ilv .ebtn-line .elementor-button.elementor-button:focus{background:#fff;color:var(--blue);border-color:#fff}
.ilv.ilv .elink .elementor-button.elementor-button{display:inline-flex;align-items:center;gap:.5rem;min-height:0;padding:0 0 3px;border:0;border-radius:0;font-family:inherit;font-weight:700;font-size:1.0625rem;line-height:1.65;letter-spacing:0;color:inherit;
  background:linear-gradient(currentColor,currentColor) 0 100%/100% 2px no-repeat;transition:color .3s var(--ease)}
.ilv.ilv .elink .elementor-button.elementor-button:hover,.ilv.ilv .elink .elementor-button.elementor-button:focus{color:var(--red);background-color:transparent}
.ilv .elementor-button-content-wrapper{display:flex;align-items:center;gap:.6rem}
.ilv .arrow .elementor-button-text{display:inline-flex;align-items:center;gap:.6rem}
.ilv .arrow .elementor-button-text::after{content:"";flex:none;width:1rem;height:1rem;background:currentColor;
  -webkit-mask:url("FLECHA") center/contain no-repeat;mask:url("FLECHA") center/contain no-repeat;transition:transform .2s var(--ease-out)}
.ilv .arrow .elementor-button.elementor-button:hover .elementor-button-text::after{transform:translateX(3px)}
.ilv .story-card .sc-text{color:var(--muted);margin:1.4rem 0 1.8rem}
.ilv .head .elink{justify-self:start}
/* En el editor de Elementor todo se ve quieto y completo, para poder editar */
.elementor-editor-active .ilv .site-header{position:absolute}
.elementor-editor-active .ilv :is([data-reveal],.rv){opacity:1!important;transform:none!important;clip-path:none!important}
""".replace("FLECHA", FLECHA)
CSS_FINAL = REINICIO + prefijar(estilo) + AJUSTES

# --- 3. JavaScript: el mismo, con selectores ajustados a los widgets de Elementor ---
script = entre("<script>\n(function(){\n  var reduce", "</script>")
script = script.replace("<script>\n(function(){\n", "<script>\n(function(){\n  if (document.body.classList.contains('elementor-editor-active')) return;\n", 1)
cambios_js = [
    ("document.querySelectorAll('[data-split]')", "document.querySelectorAll('.hero h1')"),
    ("document.querySelectorAll('.stats, [data-reveal]')", "document.querySelectorAll('.stats, [data-reveal], .rv')"),
    ("document.querySelectorAll('.section .h2[data-reveal]')", "document.querySelectorAll('.section .h2.rv, .section .h2[data-reveal]')"),
    ("document.body.appendChild(nav)", "(document.querySelector('.ilv') || document.body).appendChild(nav)"),
    ("document.querySelectorAll('.story-card > p:not(.eyebrow)')", "document.querySelectorAll('.story-card .sc-text p')"),
]
for a, b in cambios_js:
    assert a in script, a
    script = script.replace(a, b)
INICIO_JS = """<script>
/* Las animaciones de entrada solo se activan si el script principal funciona (en el editor, nunca) */
if (!document.body.classList.contains('elementor-editor-active')) {
  document.documentElement.className += ' js';
  setTimeout(function(){ if(!window.ILV_OK) document.documentElement.classList.remove('js'); }, 2500);
}
</script>"""

# --- 4. Árbol de Elementor ---
n_id = [0]


def nid():
    n_id[0] += 1
    return hashlib.md5(f"ilv-{n_id[0]}".encode()).hexdigest()[:7]


def caja(clases="", hijos=(), tag="div", id_="", fila=False, nombre=""):
    s = {"content_width": "full", "flex_direction": "row" if fila else "column",
         "flex_wrap": "wrap" if fila else "nowrap",
         "padding": {"unit": "px", "top": "0", "right": "0", "bottom": "0", "left": "0", "isLinked": True},
         "flex_gap": {"unit": "px", "size": 0, "column": "0", "row": "0", "isLinked": True},
         "html_tag": tag, "css_classes": clases}
    if id_:
        s["_element_id"] = id_
    if nombre:
        s["_title"] = nombre
    return {"id": nid(), "elType": "container", "isInner": False, "settings": s, "elements": list(hijos)}


def widget(tipo, ajustes, clases=""):
    if clases:
        ajustes["_css_classes"] = clases
    return {"id": nid(), "elType": "widget", "widgetType": tipo, "isInner": False, "settings": ajustes, "elements": []}


def titulo(texto, nivel, clases):
    assert re.sub(r"<[^>]+>", "", texto) in re.sub(r"<[^>]+>", "", out), texto
    return widget("heading", {"title": texto, "header_size": nivel}, clases)


def parrafo(texto, clases):
    assert texto in out, texto
    return widget("text-editor", {"editor": f"<p>{texto}</p>"}, clases)


def boton(texto, href, clases):
    assert texto in out, texto
    return widget("button", {"text": texto, "link": {"url": href, "is_external": "", "nofollow": ""}}, clases)


def html(codigo, nombre, clases="dc"):
    w = widget("html", {"html": codigo.strip() + "\n"}, clases)
    w["settings"]["_title"] = nombre
    return w


def ceja(texto, clases="eyebrow rv"):
    return titulo(texto, "p", clases)


cabecera = entre('<header class="site-header', "</header>")
hero_fondo = entre('<div class="hero-media"', '<span class="hero-ring" aria-hidden="true"></span>')
hero_puntos = entre('<div class="hero-dots"', "</svg>", out.index('<div class="hero-dots"'))
hacemos = out[out.index("</div>", out.index('id="t-hacemos"')) + 6:out.index("</section>", out.index('id="que-hacemos"'))]
hacemos = hacemos[:hacemos.rindex("</div>")]
marcas_fondo = entre('<div class="mb-bg"', '<span class="mb-shine"></span></div>')
i_m = out.index('Llegan a los hogares colombianos.</p>')
marcas = out[out.index("</div>", i_m) + 6:out.index("</section>", i_m)]
marcas = marcas[:marcas.rindex("</div>")]
mq_deco = entre('<div class="dots" aria-hidden="true"></div>', '<span class="deco-arch" aria-hidden="true"></span>')
mq_figura = entre('<figure class="mq-visual"', "</figure>")
confian = entre('<div class="confian"', '</div></div>\n    </div>', out.index("</figure>"))
foto_planta = entre('<div class="ph story-photo">', "</div>")
mini = entre('<div class="mini-stats">', "</div>\n      </div>")
i_nv = out.index('<p class="nv-demo"')
novedades = out[i_nv:out.index("</section>", i_nv)]
novedades = novedades[:novedades.rindex("</div>")]
ctas = entre('<div class="cta3">', "</div>\n  </div>\n</section>", out.index('id="t-juntos"'))
ctas = ctas[:ctas.rindex("</div>\n  </div>")]
pie = entre('<footer class="footer', "</footer>")

contenido = [
    html(f'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         f'<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300..900&display=swap" rel="stylesheet">\n'
         f'{INICIO_JS}\n<style>\n{CSS_FINAL}\n</style>', "Estilos de la página (no borrar)"),
    html(cabecera, "Encabezado y menú"),
    caja("hero dark", [
        html(hero_fondo, "Inicio: fotos de fondo (cambia aquí las fotos)"),
        caja("wrap", [caja("hero-copy", [
            titulo("Industria colombiana que cuida los hogares", "h1", "hw"),
            parrafo("Somos especialistas en la fabricación y desarrollo de productos de aseo para el hogar y cuidado personal.", "hero-lead"),
            caja("actions", [boton("Conocer la empresa", "#empresa", "ebtn ebtn-white arrow"),
                             boton("Fabricamos para tu marca", "#maquila", "ebtn ebtn-line arrow")], fila=True),
        ])]),
        html(hero_puntos, "Inicio: puntos del carrusel y curva"),
    ], tag="section", id_="contenido", fila=True, nombre="Inicio"),
    caja("section", [caja("wrap", [
        caja("head", [ceja("Qué hacemos"), titulo("Productos para el día a día de los hogares", "h2", "h2 hw rv rv-1")]),
        html(hacemos, "Qué hacemos: tarjetas"),
    ])], tag="section", id_="que-hacemos", nombre="Qué hacemos"),
    caja("section tinted", [
        html(marcas_fondo, "Marcas: fondo decorativo"),
        caja("wrap", [
            caja("head center", [titulo("Nuestras marcas", "h2", "h2 hw rv"),
                                 parrafo("Llegan a los hogares colombianos.", "rv rv-1")]),
            html(marcas, "Marcas: logos flotantes"),
        ])], tag="section", id_="marcas", nombre="Nuestras marcas"),
    caja("section dark maquila grain", [
        html(mq_deco, "Maquila: fondo decorativo"),
        caja("wrap", [
            caja("maquila-top", [
                caja("", [ceja("Maquila"),
                          titulo("Fabricamos y desarrollamos productos para <em>tu marca</em>", "h2", "h2 hw rv rv-1"),
                          parrafo("Tu aliado estratégico en maquila.", "lead rv rv-2"),
                          caja("actions rv rv-3", [boton("Contacto comercial", "#contacto", "ebtn ebtn-red"),
                                                   boton("Conocer la maquila", "#", "ebtn ebtn-line arrow")], fila=True)]),
                html(mq_figura, "Maquila: foto y opciones"),
            ]),
            html(confian, "Maquila: logos de clientes"),
        ])], tag="section", id_="maquila", nombre="Maquila"),
    caja("section", [caja("wrap story rv", [
        html(foto_planta, "La empresa: foto"),
        caja("story-card", [ceja("La empresa", "eyebrow"),
                            titulo("Más de 5 plantas al servicio de tu marca", "h2", "h2 hw"),
                            parrafo("Contamos con infraestructura, tecnología y líneas de producción preparadas para impulsar tus proyectos y hacer crecer tu marca.", "sc-text"),
                            html(mini, "La empresa: cifras (2002 / Caldas)"),
                            boton("Conocer la empresa", "#", "elink arrow")]),
    ])], tag="section", id_="empresa", nombre="La empresa"),
    caja("section tinted", [caja("wrap", [
        caja("head", [ceja("Comunicación"), titulo("Novedades", "h2", "h2 hw rv rv-1"),
                      boton("Ver todas las novedades", "#", "elink arrow rv rv-2")]),
        html(novedades, "Novedades: publicaciones de ejemplo y filtros"),
    ])], tag="section", id_="novedades", nombre="Novedades"),
    caja("section", [caja("wrap", [
        caja("head", [ceja("Contacto"), titulo("Trabajemos juntos", "h2", "h2 hw rv rv-1")]),
        html(ctas, "Contacto: tarjetas"),
    ])], tag="section", id_="contacto", nombre="Trabajemos juntos"),
    html(pie, "Pie de página"),
    html(script, "Animaciones y funciones (no borrar)"),
]

plantilla = {
    "version": "0.4",
    "title": "Inicio · Industrias La Victoria",
    "type": "page",
    "page_settings": {"template": "elementor_canvas"},
    "content": [caja("ilv", contenido, nombre="Página de inicio Industrias La Victoria")],
}

if salida.exists():
    shutil.rmtree(salida)
(salida / "imagenes").mkdir(parents=True)
(salida / "plantilla-inicio-elementor.json").write_text(json.dumps(plantilla, ensure_ascii=False, indent=1), encoding="utf-8")
for r in usados:
    shutil.copy(web / "assets" / r, salida / "imagenes" / pathlib.PurePath(r).name)
print(f"Plantilla lista: {len(usados)} imágenes, {(salida / 'plantilla-inicio-elementor.json').stat().st_size // 1024} KB")
