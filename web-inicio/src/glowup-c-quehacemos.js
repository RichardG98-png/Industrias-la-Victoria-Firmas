/* Versión C */
(function(){
  var cards = document.querySelectorAll('.vc .card');
  /* El arco termina justo encima del número: se mide para que el texto nunca lo pise */
  function medir(){
    cards.forEach(function(c){
      var n = c.querySelector('.card-n');
      var abajo = c.getBoundingClientRect().bottom - n.getBoundingClientRect().top + 14;
      c.style.setProperty('--ab', Math.round(abajo) + 'px');
    });
  }
  medir();
  if ('ResizeObserver' in window){ var ro = new ResizeObserver(medir); cards.forEach(function(c){ ro.observe(c); }); }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(medir);

  /* En pantallas táctiles el arco se abre cuando el bloque llega al centro */
  if (matchMedia('(hover: hover) and (pointer: fine)').matches || !('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function(es){
    es.forEach(function(e){ e.target.classList.toggle('is-up', e.isIntersecting); });
  }, {rootMargin:'-38% 0px -38% 0px'});
  cards.forEach(function(c){ io.observe(c); });
})();
