/* Versión B: el bloque se inclina un poco hacia el cursor (solo con ratón y sin movimiento reducido) */
(function(){
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  document.querySelectorAll('.vb .card').forEach(function(c){
    var raf = 0;
    c.addEventListener('pointermove', function(e){
      if (e.pointerType !== 'mouse' || raf) return;
      raf = requestAnimationFrame(function(){
        var r = c.getBoundingClientRect(),
            x = (e.clientX - r.left) / r.width - .5,
            y = (e.clientY - r.top) / r.height - .5;
        c.style.transform = 'perspective(1000px) rotateX(' + (-y * 6).toFixed(2) + 'deg) rotateY(' + (x * 8).toFixed(2) + 'deg) translateY(-6px)';
        raf = 0;
      });
    });
    c.addEventListener('pointerleave', function(){ c.style.transform = ''; });
  });
})();
