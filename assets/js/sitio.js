/* Industrias La Victoria — comportamiento de la página (sin dependencias) */
(() => {
  'use strict';
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const quieto = matchMedia('(prefers-reduced-motion: reduce)');

  /* Cabecera: transparente al inicio, azul dentro de la portada, blanca después */
  const cab = $('#cab'), portada = $('.portada');
  const pintaCab = () => {
    cab.classList.toggle('baja', scrollY > 24);
    cab.classList.toggle('solida', scrollY > portada.offsetHeight - cab.offsetHeight - 40);
  };

  /* Menú en pantallas pequeñas */
  const boton = $('.cab-btn'), menu = $('#menu');
  const abre = si => {
    cab.classList.toggle('abierta', si);
    boton.setAttribute('aria-expanded', si);
    boton.firstElementChild.textContent = si ? 'Cerrar' : 'Menú';
    document.body.style.overflow = si ? 'hidden' : '';
  };
  boton.addEventListener('click', () => abre(!cab.classList.contains('abierta')));
  menu.addEventListener('click', e => e.target.closest('a') && abre(false));
  addEventListener('keydown', e => {
    if (e.key === 'Escape' && cab.classList.contains('abierta')) { abre(false); boton.focus(); }
  });
  matchMedia('(min-width:67.01rem)').addEventListener('change', e => e.matches && abre(false));

  /* Sección actual en el menú */
  const enlaces = $$('.menu li a');
  const mira = new IntersectionObserver(es => es.forEach(e => {
    const a = enlaces.find(x => x.hash === '#' + e.target.id);
    if (a) e.isIntersecting ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current');
  }), { rootMargin: '-45% 0px -54% 0px' });
  $$('main > section[id]').forEach(s => mira.observe(s));

  /* Aparición al entrar en pantalla */
  $$('.marcas-lista, .clientes ul, .cifras').forEach(l => [...l.children].forEach((h, i) => h.style.setProperty('--i', i)));
  const ve = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('visto'); ve.unobserve(e.target); }
  }), { rootMargin: '0px 0px -12% 0px' });
  $$('.sube, .marcas-lista, .clientes ul, .cifras').forEach(e => ve.observe(e));

  /* Maquila: el scroll etiqueta los envases; también se puede arrastrar o usar las flechas */
  const mq = $('#mq'), pista = $('.mq-pista'), control = $('.mq-control');
  let manual = false, valor = 50;
  const pone = v => {
    valor = v;
    mq.style.setProperty('--x', v + '%');
    mq.style.setProperty('--n', v);
  };
  const mide = () => mq.style.setProperty('--ancho', mq.clientWidth + 'px');
  const porScroll = () => {
    if (manual || quieto.matches) return;
    const r = pista.getBoundingClientRect(), alto = innerHeight, fijo = r.height - mq.offsetHeight;
    if (r.bottom < 0 || r.top > alto) { return; }
    const p = fijo > 10 ? (-r.top + alto * .18) / (fijo + alto * .1) : (alto * .75 - r.top) / (alto * .7);
    const v = Math.min(1, Math.max(0, p)) * 100;
    pone(v); control.value = v;
  };
  control.addEventListener('input', () => { manual = true; pone(+control.value); });
  /* al salir de la escena, el scroll vuelve a mandar */
  new IntersectionObserver(([e]) => { if (!e.isIntersecting) manual = false; }).observe(pista);
  mide(); pone(50);

  let pide = 0;
  const alMover = () => { pide = 0; pintaCab(); porScroll(); };
  const agenda = () => { if (!pide) pide = requestAnimationFrame(alMover); };
  addEventListener('scroll', agenda, { passive: true });
  addEventListener('resize', () => { mide(); agenda(); });
  alMover();

  /* Enlaces sin destino todavía: quitar data-pendiente al poner la dirección real */
  const aviso = $('#aviso');
  let reloj;
  $$('[data-pendiente]').forEach(a => a.addEventListener('click', e => {
    e.preventDefault();
    aviso.textContent = 'Esta página estará disponible próximamente.';
    aviso.classList.add('ver');
    clearTimeout(reloj);
    reloj = setTimeout(() => aviso.classList.remove('ver'), 2800);
  }));

  $('#anio').textContent = new Date().getFullYear();
})();
