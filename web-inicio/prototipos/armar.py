"""Arma los prototipos de comparación (archivos HTML independientes, no tocan inicio.html).

Uso:  python3 prototipos/armar.py
Cada sección genera prototipos/<seccion>.html con 3 propuestas y el selector flotante.
"""
import base64
import re
from pathlib import Path

base = Path(__file__).resolve().parent
assets = base.parent / "assets"

ARROW = ('<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4" '
         'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def b64(ruta):
    return base64.b64encode((assets / ruta).read_bytes()).decode()


# ---------------------------------------------------------------------------
# Estilos comunes: tokens de la página, tipografía y encabezado de contexto
# ---------------------------------------------------------------------------
COMUN_CSS = """
@font-face{font-family:"Montserrat";font-style:normal;font-display:swap;font-weight:100 900;
  src:url(data:font/woff2;base64,%%montserrat-latin-wght-normal.woff2%%) format("woff2")}
:root{
  --blue:#0B2A63; --blue-deep:#071C45; --red:#FF1135; --red-hover:#E0062A;
  --ink:#0E1A33; --muted:#55617A; --line:#D5DCE8; --tint:#EDF1F9; --white:#fff;
  --wrap:1240px; --gutter:clamp(1.25rem,5vw,6.25rem);
  --ease-out:cubic-bezier(.23,1,.32,1);
}
*,*::before,*::after{box-sizing:border-box}
html,body{margin:0}
body{font-family:"Montserrat",system-ui,sans-serif;color:var(--ink);background:#fff;font-size:1.0625rem;line-height:1.65;-webkit-font-smoothing:antialiased}
img{display:block;max-width:100%}
h1,h2,h3,p{margin:0}
h2,h3{font-weight:800;letter-spacing:-.025em;line-height:1.05;text-wrap:balance}
a{color:inherit}
.wrap{width:min(var(--wrap),100% - var(--gutter) * 2);margin-inline:auto}
.eyebrow{display:flex;align-items:center;gap:.9rem;font-size:.78rem;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--blue)}
.eyebrow::before{content:"";width:2.5rem;height:1px;background:currentColor;opacity:.6}
.dark .eyebrow{color:#C9D5EE}
.h2{font-size:clamp(2.3rem,4.2vw,3.75rem);line-height:1.03;letter-spacing:-.032em;color:var(--blue)}
.link{display:inline-flex;align-items:center;gap:.5rem;font-weight:700;font-size:.95rem;text-decoration:none;color:var(--blue);padding-bottom:3px;background:linear-gradient(currentColor,currentColor) 0 100%/100% 2px no-repeat;transition:color .2s ease}
.link svg{width:1rem;height:1rem;transition:transform .2s var(--ease-out)}
@media (hover:hover) and (pointer:fine){.link:hover{color:var(--red)}.link:hover svg{transform:translateX(4px)}}
.btn{display:inline-flex;align-items:center;gap:.6rem;min-height:52px;padding:.8rem 1.6rem;border-radius:999px;font-weight:700;font-size:.95rem;text-decoration:none;border:1.5px solid transparent;transition:background-color .2s ease,color .2s ease,border-color .2s ease,transform .16s var(--ease-out)}
.btn svg{width:1rem;height:1rem}
.btn:active{transform:scale(.97)}
.btn-red{background:var(--red);color:#fff}
.btn-line{border-color:currentColor}
@media (hover:hover) and (pointer:fine){.btn-red:hover{background:var(--red-hover)}}
a:focus-visible,button:focus-visible{outline:2px solid currentColor;outline-offset:3px}
.section{padding:clamp(5rem,9vw,8.5rem) 0}
/* Contexto: encabezado del sitio (estado al bajar) */
.ctx-header{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.94);border-bottom:1px solid var(--line);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.ctx-header .wrap{display:flex;align-items:center;justify-content:space-between;height:76px}
.ctx-header img{width:170px;height:auto}
.ctx-header nav{display:flex;align-items:center;gap:1.9rem;font-size:.9rem;font-weight:600;color:var(--blue)}
.ctx-header nav a{text-decoration:none}
.ctx-header .btn{min-height:42px;padding:.5rem 1.25rem;font-size:.88rem}
.ctx-note{background:var(--tint);color:var(--muted);font-size:.8rem;text-align:center;padding:.55rem 1rem}
.ctx-next{background:linear-gradient(180deg,#F5F8FD,var(--tint));padding:3.5rem 0 7rem;color:var(--muted);font-size:.85rem}
@media (max-width:900px){.ctx-header nav a:not(.btn){display:none}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition-duration:.01ms!important;animation:none!important}}
"""

PICKER_CSS = """
.proto-picker {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 2147483647;
  display: flex;
  align-items: center;
  gap: 2px;
  padding: 4px;
  border-radius: 999px;
  background: rgba(10, 10, 10, 0.82);
  -webkit-backdrop-filter: blur(12px) saturate(1.4);
  backdrop-filter: blur(12px) saturate(1.4);
  box-shadow:
    0 0 0 1px rgba(255, 255, 255, 0.08) inset,
    0 8px 24px rgba(0, 0, 0, 0.24),
    0 2px 6px rgba(0, 0, 0, 0.12);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 13px;
  line-height: 1;
  -webkit-font-smoothing: antialiased;
  user-select: none;
  -webkit-user-select: none;
}

.proto-picker-highlight {
  position: absolute;
  top: 4px;
  left: 0;
  height: 28px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
}

/* The slide is enabled only after first paint (data-ready), so load doesn't animate. */
.proto-picker[data-ready] .proto-picker-highlight {
  transition:
    transform 250ms cubic-bezier(0.23, 1, 0.32, 1),
    width 250ms cubic-bezier(0.23, 1, 0.32, 1);
}

@media (prefers-reduced-motion: reduce) {
  .proto-picker[data-ready] .proto-picker-highlight { transition: none; }
}

.proto-picker-item {
  position: relative; /* sits above the highlight */
  display: flex;
  align-items: center;
  height: 28px;
  padding: 0 12px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: rgba(255, 255, 255, 0.55);
  font: inherit;
  cursor: pointer;
  transition:
    color 150ms ease-out,
    transform 160ms cubic-bezier(0.23, 1, 0.32, 1);
}

@media (hover: hover) and (pointer: fine) {
  .proto-picker-item:hover {
    color: rgba(255, 255, 255, 0.85);
  }
}

.proto-picker-item:active {
  transform: scale(0.97);
}

.proto-picker-item:focus-visible {
  outline: 2px solid rgba(255, 255, 255, 0.4);
  outline-offset: 2px;
}

.proto-picker-item[data-active] {
  color: #fff;
}

.proto-picker-divider {
  width: 1px;
  height: 16px;
  margin: 0 4px;
  background: rgba(255, 255, 255, 0.12);
}

.proto-picker-replay {
  padding: 0 10px;
  font-size: 14px;
}

.proto-picker[data-position="top"] {
  bottom: auto;
  top: 24px;
}
"""

PICKER_JS = """
// `variants` is an array of render functions, one per variant, in picker order.
const stage = document.getElementById('stage');
const picker = document.querySelector('.proto-picker');
const highlight = picker.querySelector('.proto-picker-highlight');
const items = [...picker.querySelectorAll('.proto-picker-item:not(.proto-picker-replay)')];
const replay = picker.querySelector('.proto-picker-replay');
let current = 0;

function moveHighlight() {
  const el = items[current];
  highlight.style.width = el.offsetWidth + 'px';
  highlight.style.transform = `translateX(${el.offsetLeft}px)`;
}

function mount(i) {
  stage.innerHTML = '';
  // Clear first, render next frame, so entrance animations re-run.
  requestAnimationFrame(() => { stage.innerHTML = variants[i](); if (window.onMount) onMount(stage); });
}

function setActive(i) {
  if (i < 0 || i >= variants.length) return;
  current = i;
  items.forEach((el, j) => {
    el.toggleAttribute('data-active', j === i);
    if (j === i) el.setAttribute('aria-current', 'true');
    else el.removeAttribute('aria-current');
  });
  moveHighlight();
  const url = new URL(location);
  url.searchParams.set('v', i + 1);
  history.replaceState(null, '', url);
  mount(i);
}

items.forEach((el, i) => el.addEventListener('click', () => setActive(i)));
replay?.addEventListener('click', () => mount(current));
window.addEventListener('resize', moveHighlight);

document.addEventListener('keydown', (e) => {
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable) return;
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const num = parseInt(e.key, 10);
  if (num >= 1 && num <= variants.length) setActive(num - 1);
  else if (e.key === 'ArrowRight') setActive((current + 1) % variants.length);
  else if (e.key === 'ArrowLeft') setActive((current - 1 + variants.length) % variants.length);
  else if (e.key === 'r' || e.key === 'R') mount(current);
});

const requested = parseInt(new URLSearchParams(location.search).get('v'), 10);
setActive(requested >= 1 && requested <= variants.length ? requested - 1 : 0);
// Enable the slide only after first paint, so load doesn't animate.
requestAnimationFrame(() => requestAnimationFrame(() => picker.setAttribute('data-ready', '')));
"""

HEADER = """<header class="ctx-header"><div class="wrap">
  <img src="data:image/png;base64,%%logo-industrias-la-victoria.png%%" width="250" height="76" alt="Industrias La Victoria S.A.S.">
  <nav aria-label="Principal (contexto)"><a href="#">La empresa</a><a href="#">Qué hacemos</a><a href="#">Marcas</a><a href="#">Maquila</a><a href="#">Trabaja con nosotros</a><a class="btn btn-red" href="#">Contáctanos</a></nav>
</div></header>"""


def pagina(titulo, nota, siguiente, css, variantes, on_mount=""):
    nombres = [v[0] for v in variantes]
    botones = "\n".join(
        f'  <button class="proto-picker-item"{" data-active aria-current=\"true\"" if i == 0 else ""}>{n}</button>'
        for i, n in enumerate(nombres))
    plantillas = "\n".join(f'<template id="v{i}">{html}</template>' for i, (_, html) in enumerate(variantes))
    funcs = ", ".join(f"() => document.getElementById('v{i}').innerHTML" for i in range(len(variantes)))
    out = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prototipo · {titulo} · Industrias La Victoria</title>
<style>
{COMUN_CSS}
{css}
{PICKER_CSS}
</style>
</head>
<body>
{HEADER}
<p class="ctx-note">Prototipo de comparación · {nota} · Cambia de propuesta con el selector inferior o las teclas 1, 2, 3.</p>
<main id="stage"></main>
<div class="ctx-next"><div class="wrap">{siguiente}</div></div>
{plantillas}
<nav class="proto-picker" aria-label="Prototype variants">
  <span class="proto-picker-highlight" aria-hidden="true"></span>
{botones}
</nav>
<script>
{on_mount}
const variants = [{funcs}];
{PICKER_JS}
</script>
</body>
</html>
"""
    out = out.replace("%%ARROW%%", ARROW)
    out = re.sub(r"%%([\w./\-]+\.\w+)%%", lambda m: b64(m.group(1)), out)
    assert "%%" not in out
    return out


def img(ruta, w, h, alt, extra=""):
    return f'<img src="data:image/webp;base64,%%fotos/{ruta}%%" width="{w}" height="{h}" alt="{alt}" {extra}>'


# ===========================================================================
# 1. QUÉ HACEMOS
# ===========================================================================
PROD = [
    ("prod-ropa.webp", "Detergentes, suavizantes y desmanchador Victory", "Cuidado de tu ropa", "Detergentes y jabones para lavar la ropa."),
    ("prod-hogar.webp", "Desengrasante, limpiapisos, jabón líquido y limpiavidrios Victory y Arras", "Cuidado de tu hogar", "Productos para limpiar cada espacio de la casa."),
    ("prod-personal.webp", "Jabones de tocador Eco Victory", "Cuidado personal", "Jabones y productos para el cuidado diario de toda la familia."),
]
HEAD_HAC = """<p class="eyebrow">Qué hacemos</p>
      <h2 class="h2">Productos para el día a día de los hogares</h2>"""

HAC_CSS = """
/* --- Editorial: una categoría protagonista y dos de apoyo, sin tarjetas --- */
.qa1 .head{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:end;gap:2rem;margin-bottom:3.5rem}
.qa1 .head .h2{max-width:14ch;margin-top:1.1rem}
.qa1 .grid{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);grid-template-rows:auto auto;gap:2.75rem 3rem}
.qa1 .item{display:block;text-decoration:none;color:inherit}
.qa1 .item:first-child{grid-row:1 / span 2}
.qa1 .ph{overflow:hidden;border-radius:4px;background:var(--tint)}
.qa1 .ph img{width:100%;height:100%;object-fit:cover;transition:transform .5s var(--ease-out)}
.qa1 .item:first-child .ph{aspect-ratio:4/3.1}
.qa1 .item:not(:first-child) .ph{aspect-ratio:16/9}
.qa1 .meta{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:.4rem 1.1rem;align-items:baseline;padding-top:1.25rem;margin-top:1.25rem;border-top:1px solid var(--line)}
.qa1 .n{font-size:.78rem;font-weight:700;color:var(--muted);letter-spacing:.08em}
.qa1 h3{font-size:1.45rem;color:var(--blue)}
.qa1 .item:first-child h3{font-size:clamp(1.6rem,2.3vw,2.15rem)}
.qa1 .meta p{grid-column:2;color:var(--muted);font-size:.98rem}
.qa1 .go{grid-row:1;grid-column:3;display:grid;place-items:center;width:40px;height:40px;border-radius:50%;border:1.5px solid var(--line);color:var(--blue);transition:background-color .2s ease,border-color .2s ease,color .2s ease}
.qa1 .go svg{width:15px;height:15px}
@media (hover:hover) and (pointer:fine){
  .qa1 .item:hover .ph img{transform:scale(1.03)}
  .qa1 .item:hover .go{background:var(--blue);border-color:var(--blue);color:#fff}
  .qa1 .item:hover h3{text-decoration:underline;text-underline-offset:5px;text-decoration-thickness:2px}
}
@media (max-width:820px){
  .qa1 .head{grid-template-columns:1fr}
  .qa1 .grid{grid-template-columns:1fr}
  .qa1 .item:first-child{grid-row:auto}
  .qa1 .item:first-child .ph,.qa1 .item:not(:first-child) .ph{aspect-ratio:16/10}
}

/* --- Índice: lista grande a la izquierda y una sola foto que cambia --- */
.qa2 .layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:clamp(2.5rem,5vw,5.5rem);align-items:stretch}
.qa2 .h2{margin:1.1rem 0 3rem;max-width:13ch}
.qa2 ol{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.qa2 li{border-bottom:1px solid var(--line)}
.qa2 .row{display:grid;grid-template-columns:2.6rem minmax(0,1fr) auto;align-items:center;gap:1rem;width:100%;padding:1.5rem 0;text-decoration:none;color:var(--muted)}
.qa2 .n{font-size:.8rem;font-weight:700;letter-spacing:.08em}
.qa2 h3{font-size:clamp(1.45rem,2.3vw,2rem);color:inherit;transition:color .2s ease}
.qa2 .row p{grid-column:2;max-height:0;overflow:hidden;opacity:0;color:var(--muted);font-size:.98rem;transition:max-height .3s var(--ease-out),opacity .2s ease,margin .3s var(--ease-out)}
.qa2 .row svg{width:20px;height:20px;color:var(--blue);opacity:0;transform:translateX(-6px);transition:opacity .2s ease,transform .2s var(--ease-out)}
.qa2 .row.on{color:var(--blue)}
.qa2 .row.on p{max-height:5rem;opacity:1;margin-top:.5rem}
.qa2 .row.on svg{opacity:1;transform:none}
.qa2 .stack{position:relative;border-radius:4px;overflow:hidden;background:var(--tint);min-height:460px}
.qa2 .stack img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .25s ease}
.qa2 .stack img.on{opacity:1}
.qa2 .cap{position:absolute;left:0;bottom:0;z-index:1;background:#fff;color:var(--blue);font-size:.78rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;padding:.8rem 1.1rem}
@media (max-width:820px){
  .qa2 .layout{grid-template-columns:1fr}
  .qa2 .stack{min-height:0;aspect-ratio:16/10;order:-1}
}

/* --- Franjas: tres columnas iguales separadas por líneas, foto vertical --- */
.qa3 .head{text-align:center;margin-bottom:3.75rem}
.qa3 .head .eyebrow{justify-content:center}
.qa3 .head .eyebrow::after{content:"";width:2.5rem;height:1px;background:currentColor;opacity:.6}
.qa3 .head .h2{margin-top:1.1rem}
.qa3 .cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.qa3 .col{display:flex;flex-direction:column;gap:1.25rem;padding:2rem clamp(1.25rem,2.2vw,2.25rem) 2.25rem;text-decoration:none;color:inherit;transition:background-color .2s ease}
.qa3 .col + .col{border-left:1px solid var(--line)}
.qa3 .ph{aspect-ratio:4/3.1;overflow:hidden;background:var(--tint)}
.qa3 .ph img{width:100%;height:100%;object-fit:cover;transition:transform .5s var(--ease-out)}
.qa3 h3{font-size:1.45rem;color:var(--blue)}
.qa3 .col p{color:var(--muted);font-size:.98rem;flex:1}
.qa3 .more{display:inline-flex;align-items:center;gap:.5rem;font-size:.9rem;font-weight:700;color:var(--blue)}
.qa3 .more svg{width:15px;height:15px;transition:transform .2s var(--ease-out)}
@media (hover:hover) and (pointer:fine){
  .qa3 .col:hover{background:#F7F9FD}
  .qa3 .col:hover .ph img{transform:scale(1.03)}
  .qa3 .col:hover .more svg{transform:translateX(4px)}
}
@media (max-width:820px){
  .qa3 .cols{grid-template-columns:1fr}
  .qa3 .col + .col{border-left:0;border-top:1px solid var(--line)}
  .qa3 .ph{aspect-ratio:16/10}
}
"""


def hac_v1():
    items = []
    for i, (f, alt, t, d) in enumerate(PROD):
        items.append(f"""<a class="item" href="#"><div class="ph">{img(f, 1000, 560, alt)}</div>
        <div class="meta"><span class="n">0{i + 1}</span><h3>{t}</h3><span class="go" aria-hidden="true">%%ARROW%%</span><p>{d}</p></div></a>""")
    return f"""<section class="section qa1"><div class="wrap">
    <div class="head"><div>{HEAD_HAC}</div><a class="link" href="#">Ver todos los productos %%ARROW%%</a></div>
    <div class="grid">{''.join(items)}</div></div></section>"""


def hac_v2():
    rows, pics = [], []
    for i, (f, alt, t, d) in enumerate(PROD):
        on = " on" if i == 0 else ""
        rows.append(f"""<li><a class="row{on}" href="#" data-i="{i}"><span class="n">0{i + 1}</span><h3>{t}</h3>%%ARROW%%<p>{d}</p></a></li>""")
        pics.append(img(f, 1000, 560, alt, f'class="{on.strip()}" data-i="{i}"'))
    return f"""<section class="section qa2"><div class="wrap layout">
    <div>{HEAD_HAC}<ol>{''.join(rows)}</ol></div>
    <div class="stack">{''.join(pics)}<span class="cap">Industrias La Victoria</span></div>
    </div></section>"""


def hac_v3():
    cols = []
    for f, alt, t, d in PROD:
        cols.append(f"""<a class="col" href="#"><div class="ph">{img(f, 1000, 560, alt)}</div><h3>{t}</h3><p>{d}</p><span class="more">Ver productos %%ARROW%%</span></a>""")
    return f"""<section class="section qa3"><div class="wrap">
    <div class="head">{HEAD_HAC}</div><div class="cols">{''.join(cols)}</div></div></section>"""


HAC_JS = """
/* Índice: al pasar el cursor o enfocar una categoría, cambia la foto (sin retraso) */
window.onMount = function (root) {
  const rows = root.querySelectorAll('.qa2 .row');
  if (!rows.length) return;
  const pics = root.querySelectorAll('.qa2 .stack img');
  const cap = root.querySelector('.qa2 .cap');
  function show(i) {
    rows.forEach(r => r.classList.toggle('on', r.dataset.i == i));
    pics.forEach(p => p.classList.toggle('on', p.dataset.i == i));
    cap.textContent = rows[i].querySelector('h3').textContent;
  }
  rows.forEach((r, i) => { r.addEventListener('mouseenter', () => show(i)); r.addEventListener('focus', () => show(i)); });
  show(0);
};
"""

# ===========================================================================
# 2. LA EMPRESA
# ===========================================================================
EMP_T = "Más de 5 plantas al servicio de tu marca"
EMP_P = "Contamos con infraestructura, tecnología y líneas de producción preparadas para impulsar tus proyectos y hacer crecer tu marca."
EMP_IMG = img("planta-empaque.webp", 1600, 900, "Operarias en las líneas de empaque de una de nuestras plantas")

EMP_CSS = """
/* --- Panorámica: foto a todo el ancho y franja azul con el contenido --- */
.ea1{padding:0}
.ea1 .pano{aspect-ratio:21/8;overflow:hidden;background:var(--blue)}
.ea1 .pano img{width:100%;height:100%;object-fit:cover;object-position:50% 45%}
.ea1 .band{background:var(--blue);color:#fff;padding:clamp(3rem,5vw,4.5rem) 0}
.ea1 .band .wrap{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:2rem clamp(2.5rem,6vw,6rem);align-items:end}
.ea1 .h2{color:#fff;margin-top:1.1rem;max-width:15ch}
.ea1 .txt p{color:#D6DFF0;font-size:1.08rem;max-width:44ch}
.ea1 .stats{display:flex;gap:0;margin:2rem 0}
.ea1 .stats div{padding:0 2rem;border-left:1px solid rgba(255,255,255,.22)}
.ea1 .stats div:first-child{padding-left:0;border-left:0}
.ea1 .stats strong{display:block;font-size:2rem;font-weight:800;letter-spacing:-.03em;line-height:1.1}
.ea1 .stats span{font-size:.85rem;color:#C9D5EE}
.ea1 .link{color:#fff}
@media (hover:hover) and (pointer:fine){.ea1 .link:hover{color:#fff;opacity:.8}}
@media (max-width:820px){
  .ea1 .pano{aspect-ratio:16/10}
  .ea1 .band .wrap{grid-template-columns:1fr}
}

/* --- Cifras: texto y foto a partes iguales, franja de indicadores debajo --- */
.ea2 .top{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(2.5rem,5vw,5rem);align-items:center}
.ea2 .h2{margin:1.1rem 0 1.4rem;max-width:14ch}
.ea2 .top p{color:var(--muted);max-width:42ch;margin-bottom:2rem}
.ea2 .ph{aspect-ratio:4/3;border-radius:4px;overflow:hidden}
.ea2 .ph img{width:100%;height:100%;object-fit:cover}
.ea2 .stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin-top:clamp(3rem,5vw,4.5rem);border-top:2px solid var(--blue)}
.ea2 .stats div{padding:1.6rem 1.75rem 0 0}
.ea2 .stats div + div{padding-left:1.75rem;border-left:1px solid var(--line)}
.ea2 .stats strong{display:block;font-size:clamp(2.4rem,4vw,3.4rem);font-weight:800;letter-spacing:-.04em;line-height:1;color:var(--blue)}
.ea2 .stats strong sup{font-size:.5em;color:var(--red);vertical-align:.7em;margin-right:.05em}
.ea2 .stats span{display:block;margin-top:.6rem;font-size:.9rem;color:var(--muted)}
@media (max-width:820px){
  .ea2 .top{grid-template-columns:1fr}
  .ea2 .ph{order:-1}
  .ea2 .stats{grid-template-columns:1fr}
  .ea2 .stats div,.ea2 .stats div + div{padding:1.25rem 0;border-left:0;border-bottom:1px solid var(--line)}
}

/* --- Titular: el mensaje manda, la foto lo respalda --- */
.ea3 .big{font-size:clamp(2.6rem,6.4vw,5.6rem);line-height:.98;letter-spacing:-.04em;color:var(--blue);margin:1.25rem 0 clamp(2.5rem,4vw,3.5rem);max-width:17ch}
.ea3 .big em{font-style:normal;color:var(--red)}
.ea3 .body{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:clamp(2rem,4vw,4rem);align-items:start}
.ea3 .ph{aspect-ratio:16/9;overflow:hidden;border-radius:4px}
.ea3 .ph img{width:100%;height:100%;object-fit:cover}
.ea3 aside{padding-top:.25rem}
.ea3 aside p{color:var(--muted);font-size:1.05rem}
.ea3 dl{margin:2rem 0;border-top:1px solid var(--line)}
.ea3 dl div{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;padding:1rem 0;border-bottom:1px solid var(--line)}
.ea3 dt{font-size:.85rem;color:var(--muted)}
.ea3 dd{margin:0;font-size:1.25rem;font-weight:800;color:var(--blue);text-align:right}
@media (max-width:820px){.ea3 .body{grid-template-columns:1fr}}
"""


def emp_v1():
    return f"""<section class="ea1"><div class="pano">{EMP_IMG}</div>
    <div class="band"><div class="wrap">
      <div><p class="eyebrow">La empresa</p><h2 class="h2">{EMP_T}</h2></div>
      <div class="txt"><p>{EMP_P}</p>
        <div class="stats"><div><strong>2002</strong><span>año de inicio</span></div><div><strong>Caldas</strong><span>Chinchiná, Colombia</span></div></div>
        <a class="link" href="#">Conocer la empresa %%ARROW%%</a></div>
    </div></div></section>"""


def emp_v2():
    return f"""<section class="section ea2"><div class="wrap">
    <div class="top"><div><p class="eyebrow">La empresa</p><h2 class="h2">{EMP_T}</h2><p>{EMP_P}</p>
      <a class="link" href="#">Conocer la empresa %%ARROW%%</a></div>
      <div class="ph">{EMP_IMG}</div></div>
    <div class="stats">
      <div><strong><sup>+</sup>5</strong><span>plantas de producción</span></div>
      <div><strong>2002</strong><span>año de inicio</span></div>
      <div><strong>Caldas</strong><span>Chinchiná, Colombia</span></div>
    </div></div></section>"""


def emp_v3():
    return f"""<section class="section ea3"><div class="wrap">
    <p class="eyebrow">La empresa</p>
    <h2 class="big">Más de <em>5 plantas</em> al servicio de tu marca</h2>
    <div class="body"><div class="ph">{EMP_IMG}</div>
      <aside><p>{EMP_P}</p>
        <dl><div><dt>Año de inicio</dt><dd>2002</dd></div><div><dt>Chinchiná, Colombia</dt><dd>Caldas</dd></div></dl>
        <a class="link" href="#">Conocer la empresa %%ARROW%%</a></aside></div>
    </div></section>"""


# ===========================================================================
# 3. TRABAJEMOS JUNTOS
# ===========================================================================
CTA = [
    ("cta-comercial.webp", "Apretón de manos en una reunión", "Contacto comercial", "Cotiza un producto o consulta por maquila."),
    ("cta-empleo.webp", "Colaboradora celebrando con su equipo", "Trabaja con nosotros", "Conoce las vacantes y súmate al equipo."),
    ("cta-usuario.webp", "Persona sonriendo, atención al usuario", "Queremos escucharte", "Envíanos tus preguntas, sugerencias o reclamos."),
]
HEAD_CTA = '<p class="eyebrow">Contacto</p><h2 class="h2">Trabajemos juntos</h2>'

CTA_CSS = """
/* --- Lista: tres filas amplias con miniatura, sin tarjetas --- */
.ca1 .h2{margin:1.1rem 0 3rem}
.ca1 ul{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.ca1 li{border-bottom:1px solid var(--line)}
.ca1 a.row{display:grid;grid-template-columns:150px minmax(0,1fr) minmax(0,1fr) auto;align-items:center;gap:clamp(1.25rem,3vw,3rem);padding:1.5rem 0;text-decoration:none;color:inherit;transition:background-color .2s ease}
.ca1 .th{aspect-ratio:4/3;overflow:hidden;border-radius:4px}
.ca1 .th img{width:100%;height:100%;object-fit:cover;object-position:50% 30%}
.ca1 h3{font-size:clamp(1.4rem,2.2vw,1.9rem);color:var(--blue)}
.ca1 .row p{color:var(--muted);font-size:1rem}
.ca1 .go{display:grid;place-items:center;width:52px;height:52px;border-radius:50%;border:1.5px solid var(--line);color:var(--blue);transition:background-color .2s ease,border-color .2s ease,color .2s ease,transform .16s var(--ease-out)}
.ca1 .go svg{width:18px;height:18px}
.ca1 .main .go{background:var(--red);border-color:var(--red);color:#fff}
.ca1 a.row:active .go{transform:scale(.95)}
@media (hover:hover) and (pointer:fine){
  .ca1 a.row:hover{background:#F7F9FD}
  .ca1 a.row:hover .go{background:var(--blue);border-color:var(--blue);color:#fff}
  .ca1 a.row.main:hover .go{background:var(--red-hover);border-color:var(--red-hover)}
}
@media (max-width:820px){
  .ca1 a.row{grid-template-columns:96px minmax(0,1fr) auto;gap:1rem}
  .ca1 .row p{grid-column:2;grid-row:2}
  .ca1 .th{grid-row:1 / span 2}
  .ca1 .go{grid-column:3;grid-row:1 / span 2;width:44px;height:44px}
}

/* --- Destacado: el contacto comercial manda; los otros dos, secundarios --- */
.ca2 .h2{margin:1.1rem 0 3rem}
.ca2 .hero{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);background:var(--blue);color:#fff;border-radius:4px;overflow:hidden}
.ca2 .hero .ph{position:relative;min-height:400px}
.ca2 .hero .ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 35%}
.ca2 .hero .txt{display:flex;flex-direction:column;justify-content:center;gap:1.1rem;padding:clamp(2rem,4vw,3.75rem)}
.ca2 .hero small{font-size:.78rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:#C9D5EE}
.ca2 .hero h3{font-size:clamp(1.9rem,3vw,2.6rem)}
.ca2 .hero p{color:#D6DFF0;max-width:34ch}
.ca2 .hero .btn{align-self:flex-start;margin-top:.6rem}
.ca2 .sec{display:grid;grid-template-columns:1fr 1fr;margin-top:1.5rem;border-top:1px solid var(--line)}
.ca2 .sec a{display:grid;grid-template-columns:88px minmax(0,1fr) auto;align-items:center;gap:1.25rem;padding:1.5rem 1.5rem 1.5rem 0;text-decoration:none;color:inherit}
.ca2 .sec a + a{padding-left:1.5rem;border-left:1px solid var(--line)}
.ca2 .sec .th{aspect-ratio:1;border-radius:4px;overflow:hidden}
.ca2 .sec .th img{width:100%;height:100%;object-fit:cover;object-position:50% 25%}
.ca2 .sec h3{font-size:1.25rem;color:var(--blue)}
.ca2 .sec p{color:var(--muted);font-size:.92rem;margin-top:.25rem}
.ca2 .sec svg{width:18px;height:18px;color:var(--blue);transition:transform .2s var(--ease-out)}
@media (hover:hover) and (pointer:fine){.ca2 .sec a:hover svg{transform:translateX(4px)}.ca2 .sec a:hover h3{text-decoration:underline;text-underline-offset:4px}}
@media (max-width:820px){
  .ca2 .hero{grid-template-columns:1fr}
  .ca2 .hero .ph{min-height:0;aspect-ratio:16/10}
  .ca2 .sec{grid-template-columns:1fr}
  .ca2 .sec a + a{padding-left:0;border-left:0;border-top:1px solid var(--line)}
}

/* --- Banda: franja azul profunda con tres columnas y líneas finas --- */
.ca3{background:var(--blue-deep);color:#fff}
.ca3 .head{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:end;gap:2rem;margin-bottom:3.25rem}
.ca3 .h2{color:#fff;margin-top:1.1rem}
.ca3 .head p{color:#C9D5EE;max-width:40ch;justify-self:end}
.ca3 .cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-top:1px solid rgba(255,255,255,.2)}
.ca3 .col{display:flex;flex-direction:column;gap:1.1rem;padding:2rem 2rem 0 0;text-decoration:none;color:inherit}
.ca3 .col + .col{padding-left:2rem;border-left:1px solid rgba(255,255,255,.2)}
.ca3 .ph{height:clamp(180px,16vw,230px);overflow:hidden;border-radius:4px}
.ca3 .ph img{width:100%;height:100%;object-fit:cover;object-position:50% 30%;transition:transform .5s var(--ease-out)}
.ca3 h3{font-size:1.5rem}
.ca3 .col p{color:#C9D5EE;font-size:.98rem;flex:1}
.ca3 .more{display:inline-flex;align-items:center;gap:.55rem;font-weight:700;font-size:.92rem;padding-bottom:3px;align-self:flex-start;background:linear-gradient(currentColor,currentColor) 0 100%/100% 2px no-repeat}
.ca3 .more svg{width:15px;height:15px;transition:transform .2s var(--ease-out)}
.ca3 .main .more{color:#fff;background-image:linear-gradient(var(--red),var(--red))}
@media (hover:hover) and (pointer:fine){.ca3 .col:hover .ph img{transform:scale(1.03)}.ca3 .col:hover .more svg{transform:translateX(4px)}}
@media (max-width:820px){
  .ca3 .head{grid-template-columns:1fr}
  .ca3 .head p{justify-self:start}
  .ca3 .cols{grid-template-columns:1fr}
  .ca3 .col,.ca3 .col + .col{padding:1.75rem 0;border-left:0}
  .ca3 .col + .col{border-top:1px solid rgba(255,255,255,.2)}
}
"""


def cta_v1():
    rows = []
    for i, (f, alt, t, d) in enumerate(CTA):
        main = " main" if i == 0 else ""
        rows.append(f"""<li><a class="row{main}" href="#"><div class="th">{img(f, 640, 800, alt)}</div><h3>{t}</h3><p>{d}</p><span class="go" aria-hidden="true">%%ARROW%%</span></a></li>""")
    return f"""<section class="section ca1"><div class="wrap">{HEAD_CTA}<ul>{''.join(rows)}</ul></div></section>"""


def cta_v2():
    f, alt, t, d = CTA[0]
    sec = "".join(f"""<a href="#"><div class="th">{img(f2, 640, 800, alt2)}</div><div><h3>{t2}</h3><p>{d2}</p></div>%%ARROW%%</a>"""
                  for f2, alt2, t2, d2 in CTA[1:])
    return f"""<section class="section ca2"><div class="wrap">{HEAD_CTA}
    <div class="hero"><div class="ph">{img(f, 640, 800, alt)}</div>
      <div class="txt"><small>Clientes y aliados</small><h3>{t}</h3><p>{d}</p><a class="btn btn-red" href="#">Contáctanos %%ARROW%%</a></div></div>
    <div class="sec">{sec}</div></div></section>"""


def cta_v3():
    cols = []
    for i, (f, alt, t, d) in enumerate(CTA):
        main = " main" if i == 0 else ""
        cols.append(f"""<a class="col{main}" href="#"><div class="ph">{img(f, 640, 800, alt)}</div><h3>{t}</h3><p>{d}</p><span class="more">{'Escríbenos' if i == 0 else 'Ver más'} %%ARROW%%</span></a>""")
    return f"""<section class="section ca3 dark"><div class="wrap">
    <div class="head"><div>{HEAD_CTA}</div><p>Elige el canal que mejor se ajuste a lo que necesitas.</p></div>
    <div class="cols">{''.join(cols)}</div></div></section>"""


SIG = '<p class="eyebrow">Siguiente sección</p>'
PAGINAS = [
    ("que-hacemos.html", "Qué hacemos", "Sección «Qué hacemos»", SIG, HAC_CSS,
     [("Editorial", hac_v1()), ("Índice", hac_v2()), ("Franjas", hac_v3())], HAC_JS),
    ("la-empresa.html", "La empresa", "Sección «La empresa»", SIG, EMP_CSS,
     [("Panorámica", emp_v1()), ("Cifras", emp_v2()), ("Titular", emp_v3())], ""),
    ("trabajemos-juntos.html", "Trabajemos juntos", "Sección «Trabajemos juntos»", SIG, CTA_CSS,
     [("Lista", cta_v1()), ("Destacado", cta_v2()), ("Banda", cta_v3())], ""),
]

for archivo, titulo, nota, sig, css, variantes, js in PAGINAS:
    out = pagina(titulo, nota, sig, css, variantes, js)
    (base / archivo).write_text(out, encoding="utf-8")
    print(f"{archivo}: {len(out) / 1024:.0f} KB")
