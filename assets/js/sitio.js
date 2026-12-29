(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const cursor = matchMedia('(hover: hover) and (pointer: fine)');

  /* Menú móvil: se cierra con un enlace, con Escape o al pasar a escritorio */
  const boton = $('.cabecera__menu'), menu = $('#menu');
  const alternar = abrir => {
    menu.classList.toggle('es-abierto', abrir);
    boton.setAttribute('aria-expanded', abrir);
    $('span', boton).textContent = abrir ? 'Cerrar' : 'Menú';
    document.documentElement.style.overflow = abrir ? 'hidden' : '';
    $('main').inert = $('.pie').inert = abrir;
  };
  boton.addEventListener('click', () => alternar(!menu.classList.contains('es-abierto')));
  menu.addEventListener('click', e => { if (e.target.closest('a')) alternar(false); });
  addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.classList.contains('es-abierto')) { alternar(false); boton.focus(); }
  });
  matchMedia('(min-width: 1121px)').addEventListener('change', () => alternar(false));

  /* Sección actual en el menú */
  const enlaces = $$('.nav li a');
  const vigia = new IntersectionObserver(es => es.forEach(e => {
    const a = enlaces.find(x => x.hash === '#' + e.target.id);
    if (!a) return;
    if (e.isIntersecting) a.setAttribute('aria-current', 'true');
    else a.removeAttribute('aria-current');
  }), { rootMargin: '-45% 0px -54% 0px' });
  $$('main > section[id]').forEach(s => vigia.observe(s));

  /* Productos: abre una línea a la vez */
  const lineas = $$('[data-lineas] > li');
  const abrirLinea = li => lineas.forEach(x => {
    x.classList.toggle('es-activa', x === li);
    $('button', x).setAttribute('aria-expanded', x === li);
  });
  lineas.forEach(li => {
    $('button', li).addEventListener('click', () => abrirLinea(li));
    li.addEventListener('mouseenter', () => { if (cursor.matches) abrirLinea(li); });
  });

  /* Maquila: escribe la marca sobre la etiqueta, en una o dos líneas, ajustada al ancho */
  const campo = $('#tu-marca'), etiqueta = $('[data-etiqueta]');
  const NS = 'http://www.w3.org/2000/svg', ANCHO = 232, MAX = 70;
  const partir = t => {
    const p = t.split(/\s+/);
    if (p.length < 2 || t.length < 8) return [t];
    let mejor = null;
    for (let i = 1; i < p.length; i++) {
      const par = [p.slice(0, i).join(' '), p.slice(i).join(' ')];
      const largo = Math.max(par[0].length, par[1].length);
      if (!mejor || largo < mejor.largo) mejor = { par, largo };
    }
    return mejor.par;
  };
  const rotular = () => {
    const filas = partir(campo.value.trim() || 'Tu marca').map(t => {
      const n = document.createElementNS(NS, 'text');
      n.setAttribute('x', 257);
      n.textContent = t;
      return n;
    });
    etiqueta.replaceChildren(...filas);
    etiqueta.style.fontSize = '100px';
    const ancho = Math.max(...filas.map(n => n.getBBox().width));
    const tam = Math.min(MAX, ancho ? ANCHO / ancho * 100 : MAX);
    etiqueta.style.fontSize = tam + 'px';
    const centro = 724, paso = tam * .98;
    filas.forEach((n, i) => n.setAttribute('y', centro + tam * .34 + (i - (filas.length - 1) / 2) * paso));
  };
  campo.addEventListener('input', rotular);
  campo.addEventListener('focus', () => campo.select());
  rotular();
  document.fonts?.ready.then(rotular);

  /* Novedades: la primera visible siempre es la principal */
  const lista = $('[data-novedades]'), notas = $$('.nota', lista), filtros = $$('[data-filtro]');
  filtros.forEach(b => b.addEventListener('click', () => {
    const f = b.dataset.filtro;
    filtros.forEach(x => x.setAttribute('aria-pressed', x === b));
    lista.classList.toggle('es-filtrada', f !== 'todas');
    let primera = true;
    notas.forEach(n => {
      n.hidden = f !== 'todas' && n.dataset.cat !== f;
      n.classList.toggle('es-principal', !n.hidden && primera);
      if (!n.hidden) primera = false;
    });
  }));

  /* Contacto: la foto cambia con la vía señalada */
  const vias = $$('[data-vias] > li');
  const verVia = li => vias.forEach(x => x.classList.toggle('es-activa', x === li));
  vias.forEach(li => {
    li.addEventListener('mouseenter', () => verVia(li));
    li.addEventListener('focusin', () => verVia(li));
  });
  $$('a[href="#trabaja"]').forEach(x => x.addEventListener('click', () => verVia($('#trabaja'))));
  if (location.hash === '#trabaja') verVia($('#trabaja'));

  /* Enlaces sin destino todavía: quitar data-pendiente al poner la dirección real */
  const aviso = $('.aviso');
  let reloj;
  $$('[data-pendiente]').forEach(a => a.addEventListener('click', e => {
    e.preventDefault();
    aviso.textContent = 'Esta página estará disponible próximamente.';
    aviso.classList.add('es-visible');
    clearTimeout(reloj);
    reloj = setTimeout(() => aviso.classList.remove('es-visible'), 2800);
  }));

  $('[data-anio]').textContent = new Date().getFullYear();

  /* Entradas al bajar: cada [data-entra] aparece una sola vez al llegar a la pantalla.
     Lo que se mueve ligado al scroll (fotos, ondas, envase) está en el CSS. */
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;

  const SALIDA = 'cubic-bezier(.2,.8,.2,1)';
  const ancho = matchMedia('(min-width: 861px)');
  const ENTRADAS = {
    leve:    { ms: 650,  claves: { opacity: [0, 1], translate: ['0 20px', '0 0'] } },
    sube:    { ms: 850,  claves: { opacity: [0, 1], translate: ['0 56px', '0 0'] } },
    derecha: { ms: 850,  claves: { opacity: [0, 1], translate: ['72px 0', '0 0'] } },
    cortina: { ms: 1100, claves: { clipPath: ['inset(-10% 100% -60% 0)', 'inset(-10% -10% -60% 0)'] } }
  };

  // Titulares: cada línea sube desde su borde y al terminar vuelve el texto original
  const alzar = (titulo, espera) => {
    const texto = titulo.textContent, nodo = titulo.firstChild, rango = document.createRange();
    const lineas = [];
    let y = null, hasta = 0;
    texto.split(' ').forEach(palabra => {
      rango.setStart(nodo, hasta);
      rango.setEnd(nodo, hasta += palabra.length);
      const { top } = rango.getBoundingClientRect();
      if (y === null || top - y > 4) { lineas.push(palabra); y = top; }
      else lineas[lineas.length - 1] += ' ' + palabra;
      hasta++;
    });
    titulo.setAttribute('aria-label', texto);
    titulo.classList.add('en-renglones');
    titulo.replaceChildren(...lineas.map(t => {
      const marco = document.createElement('span'), linea = document.createElement('span');
      marco.className = 'renglon';
      marco.setAttribute('aria-hidden', 'true');
      linea.textContent = t;
      marco.append(linea);
      return marco;
    }));
    const pasos = [...titulo.children].map((m, i) => m.firstChild.animate(
      { translate: ['0 125%', '0 0'] },
      { duration: 900, delay: espera + i * 95, easing: SALIDA, fill: 'backwards' }
    ).finished);
    Promise.allSettled(pasos).then(() => { titulo.textContent = texto; titulo.removeAttribute('aria-label'); titulo.classList.remove('en-renglones'); });
  };

  // Cada pieza conserva su capa mientras se baja; se sueltan juntas al quedar quieta la página
  let pausa;
  const soltar = () => {
    clearTimeout(pausa);
    pausa = setTimeout(() => $$('.capa').forEach(x => x.classList.remove('capa')), 1800);
  };
  addEventListener('scroll', soltar, { passive: true });

  const entrar = (el, espera) => {
    let tipo = el.dataset.entra;
    el.classList.remove('espera');
    if (tipo === 'titular') return alzar(el, espera);
    if (tipo === 'llena') {
      return setTimeout(() => {
        el.classList.replace('esta-vacia', 'se-llena');
        setTimeout(() => el.classList.remove('se-llena'), 1900);
      }, espera);
    }
    if (tipo === 'derecha' && !ancho.matches) tipo = 'sube';
    const { ms, claves } = ENTRADAS[tipo];
    el.classList.add('capa');
    el.animate(claves, { duration: ms, delay: espera, easing: SALIDA, fill: 'backwards' });
    soltar();
  };

  // Lo que llega junto entra en cadena, con pausas cada vez más cortas. El margen superior
  // enorme incluye lo que quedó arriba tras un salto: eso se muestra sin animar.
  const vigilar = (piso, alLlegar) => new IntersectionObserver((es, ojo) => {
    let n = 0;
    es.filter(e => e.isIntersecting).forEach(e => {
      ojo.unobserve(e.target);
      const pasado = e.boundingClientRect.bottom < 0;
      alLlegar(e.target, pasado ? 0 : 450 * (1 - .8 ** n++), pasado);
    });
  }, { rootMargin: `99999px 0px -${piso}% 0px` });

  const general = vigilar(12, (el, espera, pasado) => pasado ? el.classList.remove('espera') : entrar(el, espera));
  const envases = vigilar(38, entrar);
  const tactil = CSS.supports('animation-timeline: view()') && matchMedia('(hover: none)').matches;
  $$('[data-entra]').forEach(el => {
    if (el.dataset.entra !== 'llena') { general.observe(el); el.classList.add('espera'); }
    else if (!tactil) { envases.observe(el); el.classList.add('esta-vacia'); }
  });

  // Productos: las ventanas llegan cerradas y la primera se abre al quedar a la vista
  if (ancho.matches) {
    vigilar(58, () => { if (!lineas.some(x => x.classList.contains('es-activa'))) abrirLinea(lineas[0]); })
      .observe($('[data-lineas]'));
    abrirLinea(null);
  }
})();
