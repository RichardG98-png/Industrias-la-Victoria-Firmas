// Industrias La Victoria S.A.S. · página de inicio
(() => {
  'use strict';
  const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
  const quieto = matchMedia('(prefers-reduced-motion: reduce)'), ancho = matchMedia('(min-width: 901px)');

  /* aviso para los enlaces que aún no tienen destino */
  const toast = $('#toast'); let reloj;
  addEventListener('click', e => {
    const a = e.target.closest('[data-prox]'); if (!a) return;
    e.preventDefault(); toast.textContent = 'Esta página estará disponible próximamente.';
    toast.classList.add('v'); clearTimeout(reloj); reloj = setTimeout(() => toast.classList.remove('v'), 3200);
  });

  /* menú en pantallas pequeñas */
  const boton = $('.cab-menu'), menu = $('#menu'), fondo = [$('main'), $('.pie')];
  menu.hidden = false; menu.inert = true;
  boton.setAttribute('role', 'button'); boton.setAttribute('aria-controls', 'menu'); boton.setAttribute('aria-expanded', 'false');
  const abre = (si, foco) => {
    menu.classList.toggle('abierto', si); menu.inert = !si; fondo.forEach(x => x.inert = si);
    boton.setAttribute('aria-expanded', si); $('span', boton).textContent = si ? 'Cerrar' : 'Menú';
    document.documentElement.style.overflow = si ? 'hidden' : ''; if (foco) boton.focus();
  };
  const abierto = () => menu.classList.contains('abierto');
  boton.addEventListener('click', e => { e.preventDefault(); abre(!abierto()); });
  boton.addEventListener('keydown', e => { if (e.key === ' ') { e.preventDefault(); abre(!abierto()); } });
  menu.addEventListener('click', e => { if (e.target.closest('a')) abre(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && abierto()) abre(false, true); });
  matchMedia('(min-width: 1181px)').addEventListener('change', e => { if (e.matches && abierto()) abre(false); });

  /* entradas al hacer scroll */
  const ver = new IntersectionObserver(l => l.forEach(x => { if (x.isIntersecting || x.boundingClientRect.top < 0) { x.target.classList.add('v'); ver.unobserve(x.target); } }), { rootMargin: '0px 0px -8% 0px' });
  $$('.rv').forEach(x => {
    const i = [...x.parentElement.children].filter(y => y.classList.contains('rv')).indexOf(x);
    if (i > 0) x.style.setProperty('--d', [0, .06, .11, .15, .18][Math.min(i, 4)] + 's');
    ver.observe(x);
  });

  /* sección actual en la navegación */
  const enlaces = $$('.cab-nav a[href^="#"]').filter(a => a.hash.length > 1);
  const mapa = new Map(enlaces.map(a => [$(a.hash), a])); mapa.set($('#conoce'), $('.cab-nav a[href="#productos"]'));
  const aqui = new IntersectionObserver(l => l.forEach(x => {
    if (!x.isIntersecting) { const a = mapa.get(x.target); if (a.de === x.target) { a.classList.remove('aqui'); a.removeAttribute('aria-current'); } return; }
    enlaces.forEach(a => { const si = a === mapa.get(x.target); a.classList.toggle('aqui', si); si ? (a.setAttribute('aria-current', 'true'), a.de = x.target) : a.removeAttribute('aria-current'); });
  }), { rootMargin: '-45% 0px -50% 0px' });
  mapa.forEach((_, s) => aqui.observe(s));

  /* productos: la lista manda y la ficha cambia */
  const escena = $('.escena'), radios = $$('.lista input'), fichas = new Map($$('.ficha').map(f => [f.dataset.id, f]));
  let actual = radios.find(r => r.checked) || radios[0];
  actual.checked = true; escena.classList.add('quieta');
  fichas.forEach((f, id) => f.classList.toggle('activa', id === actual.value));
  const carga = () => $$('img', escena).forEach(i => { i.loading = 'eager'; });
  const muestra = r => {
    if (r === actual) return;
    const antes = fichas.get(actual.value); fichas.forEach(f => f.classList.remove('previa', 'activa'));
    escena.classList.remove('quieta'); antes.classList.add('previa'); fichas.get(r.value).classList.add('activa'); actual = r;
  };
  radios.forEach(r => r.addEventListener('change', () => muestra(r)));
  const elige = r => { r.checked = true; muestra(r); };
  let espera;
  $('.lista').addEventListener('pointerover', e => {
    if (e.pointerType !== 'mouse') return; const f = e.target.closest('.fila'); clearTimeout(espera);
    if (f) espera = setTimeout(() => elige($('input', f)), 90);
  });
  $('.lista').addEventListener('pointerleave', () => clearTimeout(espera));
  $$('.paso').forEach(b => b.addEventListener('click', () => elige(radios[(radios.indexOf(actual) + +b.dataset.paso + radios.length) % radios.length])));
  new IntersectionObserver((l, o) => { if (!l.some(x => x.isIntersecting)) return; escena.classList.add('cerca'); if (ancho.matches) carga(); o.disconnect(); }, { rootMargin: '60% 0px' }).observe(escena);
  /* desde las tres líneas se llega al primer producto de cada una */
  const primero = { ropa: 'detergente', hogar: 'lavanda', personal: 'avena' };
  $$('[data-grupo]').forEach(a => a.addEventListener('click', () => {
    const id = primero[a.dataset.grupo]; elige(radios.find(r => r.value === id));
    if (!ancho.matches) { const f = fichas.get(id); escena.scrollTo({ left: f.offsetLeft - parseFloat(getComputedStyle(escena).paddingLeft), behavior: 'auto' }); }
  }));

  /* maquila: el nombre de la marca sobre la etiqueta */
  const campo = $('#nombre'), texto = $('#et-n'), NS = 'http://www.w3.org/2000/svg', X = -180, BASE = 228, ALTO = 190;
  const BORDE = [-20, 0, 11, 17, 21, 24, 26, 27, 28, 28, 28, 29, 31, 33, 35, 39, 44, 50, 59, 69, 81, 93]; // canto derecho de la etiqueta cada 20 unidades, desde y = -160
  const canto = y => { const i = Math.max(0, Math.min(BORDE.length - 1.001, (y + 160) / 20)), k = Math.floor(i); return BORDE[k] + (BORDE[k + 1] - BORDE[k]) * (i - k); };
  const reparte = t => {
    const p = t.split(' '); if (p.length < 2) return [t];
    let mejor = [t], min = Infinity;               // todas las formas de partir en 2 o 3 líneas
    for (let i = 1; i < p.length; i++) {
      const a = [p.slice(0, i).join(' '), p.slice(i).join(' ')]; prueba(a);
      for (let j = i + 1; j < p.length; j++) prueba([p.slice(0, i).join(' '), p.slice(i, j).join(' '), p.slice(j).join(' ')]);
    }
    function prueba(l) { const m = Math.max(...l.map(x => x.length)) * (1 + .12 * (l.length - 2)); if (m < min) { min = m; mejor = l; } }
    return mejor;
  };
  const pinta = () => {
    const l = reparte(campo.value.trim().replace(/\s+/g, ' ') || 'Tu marca');
    texto.replaceChildren(...l.map(x => { const s = document.createElementNS(NS, 'tspan'); s.setAttribute('x', X); s.textContent = x; return s; }));
    texto.style.fontSize = '100px';
    const w = [...texto.children].map(s => s.getComputedTextLength() || 1), n = l.length, y = (i, t) => BASE - (n - 1 - i) * t * .92;
    let t = Math.min(104, ALTO / (n * .92));
    for (let v = 0; v < 8; v++) t = Math.min(t, ...w.map((a, i) => 100 * (canto(y(i, t) - t * .72) - 18 - X) / a));
    texto.style.fontSize = t + 'px'; [...texto.children].forEach((s, i) => s.setAttribute('y', y(i, t)));
  };
  campo.addEventListener('input', pinta); $('.prueba').addEventListener('submit', e => { e.preventDefault(); campo.blur(); });
  const etiqueta = $('.etiqueta'); $$('.tono input').forEach(r => r.addEventListener('change', () => etiqueta.style.setProperty('--et', r.value)));
  pinta(); document.fonts && document.fonts.ready.then(pinta);

  $('#anio').textContent = new Date().getFullYear();
})();
