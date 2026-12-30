/* Industrias La Victoria — comportamiento de la página (sin dependencias) */
(() => {
  'use strict';
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const quieto = matchMedia('(prefers-reduced-motion: reduce)');

  /* Cabecera: se retira al bajar y vuelve al subir */
  const cab = $('#cab');
  let ultimo = scrollY, pide = 0;
  const alMover = () => {
    pide = 0;
    const y = scrollY;
    cab.classList.toggle('baja', y > 24);
    if (Math.abs(y - ultimo) > 6) {
      cab.classList.toggle('oculta', y > ultimo && y > innerHeight * .6);
      ultimo = y;
    }
    visor && visor.scroll();
  };
  addEventListener('scroll', () => { pide ||= requestAnimationFrame(alMover); }, { passive: true });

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
  matchMedia('(min-width:67.01em)').addEventListener('change', e => e.matches && abre(false));

  /* Sección actual en el menú */
  const enlaces = $$('.menu li a');
  const mira = new IntersectionObserver(es => es.forEach(e => {
    const id = e.target.id === 'vitrina' ? 'productos' : e.target.id;
    const a = enlaces.find(x => x.hash === '#' + id);
    if (a) e.isIntersecting ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current');
  }), { rootMargin: '-45% 0px -54% 0px' });
  $$('main > section[id]').forEach(s => mira.observe(s));

  /* Aparición al entrar en pantalla, una sola vez */
  const ve = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('visto'); ve.unobserve(e.target); }
  }), { rootMargin: '0px 0px -10% 0px' });
  $$('.sube, .escalon').forEach(e => ve.observe(e));

  /* ---------- Vitrina ---------- */
  const escena = $('#escena'), pieza = $('#pieza'), foto = $('#foto'), seccion = $('#vitrina');
  const fuente = $('source', pieza), ficha = $('#ficha'), prods = $$('.prod'), tabs = $$('.tab'), listas = $$('.prods');
  let visor = null, actual = prods[0], turno = 0;

  const ruta = id => {
    const x = prods.find(p => p.dataset.id === id);
    return x.dataset.src || foto.currentSrc.replace(/prod-[a-z0-9-]+\.(avif|webp)/, `prod-${id}.$1`);
  };
  const carga = id => {
    const i = new Image();
    i.src = ruta(id);
    return i.decode().then(() => i);
  };
  const guardadas = new Map();
  const pide_ = id => {
    if (!guardadas.has(id)) guardadas.set(id, carga(id).catch(e => { guardadas.delete(id); throw e; }));
    return guardadas.get(id);
  };

  const marca = b => {
    prods.forEach(p => p === b ? p.setAttribute('aria-current', 'true') : p.removeAttribute('aria-current'));
    const l = b.closest('.prods').dataset.linea;
    tabs.forEach(t => t.setAttribute('aria-pressed', t.dataset.linea === l));
    listas.forEach(u => u.classList.toggle('activa', u.dataset.linea === l));
    ficha.firstElementChild.textContent = $('.prod-n', b).textContent;
    ficha.lastElementChild.textContent = $('.prod-m', b).textContent;
    seccion.style.backgroundColor = b.dataset.tono;
  };
  const pone = (b, img) => {
    fuente && fuente.removeAttribute('srcset');
    foto.width = b.dataset.w; foto.height = b.dataset.h; foto.alt = b.dataset.alt;
    foto.src = img.src;
    pieza.style.setProperty('--alto', b.dataset.alto);
  };
  const elige = async (b, sentido = 1) => {
    if (b === actual) return;
    const yo = ++turno;
    actual = b;
    marca(b);
    let img;
    try { img = await pide_(b.dataset.id); } catch { return; }
    if (yo !== turno) return;
    pide_(vecino(sentido).dataset.id).catch(() => {});
    if (visor) return visor.cambia(b, img, sentido);
    escena.classList.add('cambia');
    setTimeout(() => {
      if (yo !== turno) return;
      pone(b, img);
      escena.classList.remove('cambia');
    }, 200);
  };
  const vecino = d => prods[(prods.indexOf(actual) + d + prods.length) % prods.length];
  prods.forEach(b => {
    b.addEventListener('click', () => elige(b, prods.indexOf(b) > prods.indexOf(actual) ? 1 : -1));
    b.addEventListener('pointerenter', () => pide_(b.dataset.id).catch(() => {}));
  });
  const linea = l => {
    if (actual.closest('.prods').dataset.linea !== l) elige($(`.prods[data-linea="${l}"] .prod`), 1);
  };
  tabs.forEach(t => t.addEventListener('click', () => linea(t.dataset.linea)));
  $$('[data-ir]').forEach(a => a.addEventListener('click', () => linea(a.dataset.ir)));
  $('#ant').addEventListener('click', () => elige(vecino(-1), -1));
  $('#sig').addEventListener('click', () => elige(vecino(1), 1));

  /* Giro 3D: la foto del producto se monta sobre su relieve y se gira de verdad.
     Sin WebGL 2, o si algo falla, queda la foto normal. */
  const RELIEVE = /*relieve*/{"ids":["detergente","detergente-3l","suav-azul","suav-manzana","suav-3l","arras","bow-liq","bow-polvo","lavanda","bicarbonato","avena","lichi"],"max":[0.1009,0.1094,0.0975,0.0902,0.1092,0.0842,0.0842,0.0839,0.1033,0.1033,0.1175,0.1175],"datos":"data:image/webp;base64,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"}/*fin*/;
  const NX = 48, NY = 80;

  const creaVisor = async () => {
    const lienzo = $('#lienzo');
    const gl = lienzo.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true });
    if (!gl || !RELIEVE) return null;

    const hoja = new Image();
    hoja.src = RELIEVE.datos;
    await hoja.decode();
    const c2 = document.createElement('canvas');
    c2.width = NX * RELIEVE.ids.length; c2.height = NY;
    const x2 = c2.getContext('2d', { willReadFrequently: true });
    x2.drawImage(hoja, 0, 0);
    const pix = x2.getImageData(0, 0, c2.width, NY).data;

    const VS = `#version 300 es
in vec2 a; in float z; in vec2 n;
uniform vec4 caja; uniform vec2 giro; uniform float r;
out vec2 uv; out vec3 nn; out vec3 ng;
void main(){
  float x=(a.x-.5)*r;
  uv=a;
  nn=normalize(vec3(n,1.));
  ng=vec3(nn.x*giro.x+nn.z*giro.y,nn.y,-nn.x*giro.y+nn.z*giro.x);
  float gx=x*giro.x+z*giro.y, gz=-x*giro.y+z*giro.x;
  gl_Position=vec4(caja.x+gx/r*caja.z,caja.y+(.5-a.y)*caja.w,-gz*.5,1.);
}`;
    const FS = `#version 300 es
precision highp float;
in vec2 uv; in vec3 nn; in vec3 ng;
uniform sampler2D t; uniform float op;
out vec4 o;
float brillo(vec3 n){return pow(max(dot(normalize(n),normalize(vec3(-.55,.35,.76))),0.),14.);}
float luz(vec3 n){return dot(normalize(n),normalize(vec3(-.45,.25,.86)));}
void main(){
  vec4 c=texture(t,uv);
  if(c.a<.02)discard;
  c.rgb*=1.+(luz(ng)-luz(nn))*.3;
  c.rgb+=(brillo(ng)-brillo(nn))*.14*c.a;
  o=clamp(c,0.,1.)*op;
}`;
    const pr = gl.createProgram();
    for (const [tipo, txt] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
      const s = gl.createShader(tipo);
      gl.shaderSource(s, txt); gl.compileShader(s); gl.attachShader(pr, s);
    }
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
    gl.useProgram(pr);
    const U = n => gl.getUniformLocation(pr, n);
    const uCaja = U('caja'), uGiro = U('giro'), uR = U('r'), uOp = U('op');

    const plano = new Float32Array(NX * NY * 2), indices = new Uint16Array((NX - 1) * (NY - 1) * 6);
    for (let j = 0, k = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
      const p = j * NX + i;
      plano[p * 2] = i / (NX - 1); plano[p * 2 + 1] = j / (NY - 1);
      if (i < NX - 1 && j < NY - 1) { indices.set([p, p + NX, p + 1, p + 1, p + NX, p + NX + 1], k); k += 6; }
    }
    const atributo = (nombre, n, datos) => {
      const b = gl.createBuffer(), l = gl.getAttribLocation(pr, nombre);
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      if (datos) gl.bufferData(gl.ARRAY_BUFFER, datos, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, 0, 0);
      return b;
    };
    atributo('a', 2, plano);
    const bZ = atributo('z', 1), bN = atributo('n', 2);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, indices, gl.STATIC_DRAW);
    gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    const suave = gl.getExtension('EXT_texture_filter_anisotropic');
    if (suave) gl.texParameterf(gl.TEXTURE_2D, suave.TEXTURE_MAX_ANISOTROPY_EXT, 4);

    let r = .5, caja = [0, 0, 1, 1], listo = false;
    const monta = (b, img) => {
      const k = RELIEVE.ids.indexOf(b.dataset.id), max = RELIEVE.max[k];
      r = b.dataset.w / b.dataset.h;
      const z = new Float32Array(NX * NY), n = new Float32Array(NX * NY * 2);
      for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) z[j * NX + i] = pix[(j * c2.width + k * NX + i) * 4] / 255 * max;
      const en = (i, j) => z[Math.min(NY - 1, Math.max(0, j)) * NX + Math.min(NX - 1, Math.max(0, i))];
      for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
        n[(j * NX + i) * 2] = -(en(i + 1, j) - en(i - 1, j)) * (NX - 1) / (2 * r);
        n[(j * NX + i) * 2 + 1] = (en(i, j + 1) - en(i, j - 1)) * (NY - 1) / 2;
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, bZ); gl.bufferData(gl.ARRAY_BUFFER, z, gl.STATIC_DRAW);
      gl.bindBuffer(gl.ARRAY_BUFFER, bN); gl.bufferData(gl.ARRAY_BUFFER, n, gl.STATIC_DRAW);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      gl.generateMipmap(gl.TEXTURE_2D);
      listo = true;
    };
    const mide = () => {
      const dpr = Math.min(devicePixelRatio || 1, 2), W = escena.clientWidth, H = escena.clientHeight;
      if (lienzo.width !== Math.round(W * dpr) || lienzo.height !== Math.round(H * dpr)) {
        lienzo.width = Math.round(W * dpr); lienzo.height = Math.round(H * dpr);
        gl.viewport(0, 0, lienzo.width, lienzo.height);
      }
      const e = escena.getBoundingClientRect(), f = foto.getBoundingClientRect();
      caja = [((f.left + f.width / 2 - e.left) / e.width) * 2 - 1, 1 - ((f.top + f.height / 2 - e.top) / e.height) * 2, f.width / e.width * 2, f.height / e.height * 2];
    };

    /* un solo resorte críticamente amortiguado lleva el ángulo y se puede interrumpir */
    const base = -9;
    let ang = base, vel = 0, meta = base, op = 1, metaOp = 1, cola = null, corre = 0, antes = 0, tomado = null, suelto = false;
    const pinta = () => {
      if (!listo) return;
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      const a = ang * Math.PI / 180;
      gl.uniform4f(uCaja, ...caja); gl.uniform2f(uGiro, Math.cos(a), Math.sin(a)); gl.uniform1f(uR, r); gl.uniform1f(uOp, op);
      gl.drawElements(gl.TRIANGLES, indices.length, gl.UNSIGNED_SHORT, 0);
    };
    const paso = t => {
      const dt = Math.min(.033, (t - antes) / 1000 || .016); antes = t;
      if (!tomado) {
        const w = cola ? 26 : 13, e = ang - meta;
        vel += (-w * w * e - 2 * w * vel) * dt; ang += vel * dt;
      }
      op += Math.sign(metaOp - op) * Math.min(Math.abs(metaOp - op), dt * (metaOp ? 5 : 8));
      if (cola && op <= 0) {
        const [b, img, s] = cola; cola = null;
        pone(b, img); mide(); monta(b, img);
        ang = -30 * s; vel = 0; meta = reposo(); metaOp = 1;
      }
      pinta();
      corre = tomado || cola || op !== metaOp || Math.abs(vel) > .05 || Math.abs(ang - meta) > .02 ? requestAnimationFrame(paso) : 0;
    };
    const anda = () => { if (!corre) { antes = performance.now(); corre = requestAnimationFrame(paso); } };
    const reposo = () => {
      if (quieto.matches || suelto) return base;
      const q = escena.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, (innerHeight - q.top) / (innerHeight + q.height)));
      return 18 - 36 * p;
    };

    /* arrastrar: 1 a 1 con el dedo, con resistencia al final del recorrido */
    const LIM = 22, tope = v => Math.abs(v) <= LIM ? v : Math.sign(v) * (LIM + 12 * (1 - Math.exp(-(Math.abs(v) - LIM) / 24)));
    lienzo.addEventListener('pointerdown', e => {
      if (tomado || !e.isPrimary || e.button) return;
      tomado = { id: e.pointerId, x: e.clientX, a: ang, ux: e.clientX, t: e.timeStamp };
      lienzo.setPointerCapture(e.pointerId); vel = 0; anda();
    });
    lienzo.addEventListener('pointermove', e => {
      if (!tomado || e.pointerId !== tomado.id) return;
      const dt = Math.max(1, e.timeStamp - tomado.t), grados = 110 / escena.clientWidth;
      vel = .6 * vel + .4 * ((e.clientX - tomado.ux) * grados / dt * 1000);
      tomado.ux = e.clientX; tomado.t = e.timeStamp;
      ang = tope(tomado.a + (e.clientX - tomado.x) * grados);
    });
    const suelta = e => {
      if (!tomado || e.pointerId !== tomado.id) return;
      vel = Math.max(-160, Math.min(160, vel));
      tomado = null; suelto = true; meta = base; anda();
    };
    lienzo.addEventListener('pointerup', suelta);
    lienzo.addEventListener('pointercancel', suelta);
    lienzo.addEventListener('webglcontextlost', e => { e.preventDefault(); escena.classList.remove('tres'); visor = null; });

    const inicial = await pide_(actual.dataset.id);
    pone(actual, inicial); mide(); monta(actual, inicial);
    new ResizeObserver(() => { mide(); pinta(); }).observe(escena);
    meta = ang = reposo(); pinta();
    escena.classList.add('tres'); $('.pista').hidden = false;
    return {
      scroll() {
        if (tomado || cola) return;
        const q = escena.getBoundingClientRect();
        if (q.bottom < 0 || q.top > innerHeight) { suelto = false; return; }
        const m = reposo();
        if (Math.abs(m - meta) > .01) { meta = m; anda(); }
      },
      cambia(b, img, s) {
        cola = [b, img, s];
        metaOp = 0;
        if (!quieto.matches) meta = 34 * s;
        anda();
      }
    };
  };
  /* se prepara justo antes de llegar a la vitrina */
  new IntersectionObserver((es, o) => {
    if (!es.some(e => e.isIntersecting)) return;
    o.disconnect();
    (foto.complete && foto.currentSrc ? Promise.resolve() : new Promise(ok => { foto.loading = 'eager'; foto.addEventListener('load', ok, { once: true }); }))
      .then(creaVisor).then(v => { visor = v; return pide_(vecino(1).dataset.id); }).catch(() => { escena.classList.remove('tres'); });
  }, { rootMargin: '60% 0px' }).observe(escena);

  /* ---------- Novedades: riel con desplazamiento nativo ---------- */
  const riel = $('#riel'), nAnt = $('#nov-ant'), nSig = $('#nov-sig');
  const extremos = () => {
    nAnt.disabled = riel.scrollLeft < 8;
    nSig.disabled = riel.scrollLeft > riel.scrollWidth - riel.clientWidth - 8;
  };
  const mueve = d => riel.scrollBy({ left: d * Math.max(300, riel.clientWidth * .6), behavior: quieto.matches ? 'auto' : 'smooth' });
  nAnt.addEventListener('click', () => mueve(-1));
  nSig.addEventListener('click', () => mueve(1));
  riel.addEventListener('scroll', extremos, { passive: true });
  new ResizeObserver(extremos).observe(riel);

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

  alMover();
  $('#anio').textContent = new Date().getFullYear();
})();
