/* Product page behaviour, ported from the prototype's product.html script: gallery with 3D spin and film,
   swipe on touch, quantity, add to bag through the Shopify cart, and the sticky buy bar on phones.
   The markup is rendered by sections/main-product.liquid; this runs once assets/lum-site.js has booted. */
(function(){
  function boot(){
    var L = window.LUM, $ = L.$, $$ = L.$$;
    var pdp = $('[data-pdp]'); if (!pdp) return;
    var id = pdp.getAttribute('data-key'), isSet = pdp.hasAttribute('data-set'), qty = 1;

    /* ---------- gallery ---------- */
    var stage = $('[data-stage]', pdp), hint = $('[data-hint]', pdp);
    var items = Array.prototype.slice.call(stage.children).filter(function(e){ return !e.matches('.hint, .spin-poster'); });
    function show(i){
      $$('.thumbs button', pdp).forEach(function(b, j){ b.setAttribute('aria-current', j === i ? 'true' : 'false'); });
      items.forEach(function(e, j){
        e.classList.toggle('on', j === i);
        if (e.tagName === 'VIDEO') {
          if (j === i) { if (!e.getAttribute('src')) e.src = L.vsrc(e.dataset.v); var pr = e.play(); if (pr && pr.catch) pr.catch(function(){}); }
          else e.pause();
        }
      });
      if (hint) hint.style.display = items[i] && items[i].tagName === 'CANVAS' ? '' : 'none';
    }
    $('.thumbs', pdp).addEventListener('click', function(e){ var b = e.target.closest('[data-gi]'); if (b) show(+b.dataset.gi); });
    var cv = $('canvas[data-spin]', stage);
    if (cv && cv.dataset.spin) L.spin(cv, cv.dataset.spin);
    // swipe between images on touch screens (the 3D view keeps its own drag)
    var sx = null;
    stage.addEventListener('touchstart', function(e){ if (e.target.tagName !== 'CANVAS') sx = e.touches[0].clientX; }, {passive:true});
    stage.addEventListener('touchend', function(e){
      if (sx === null) return;
      var dx = e.changedTouches[0].clientX - sx, cur = items.findIndex(function(x){ return x.classList.contains('on'); });
      if (Math.abs(dx) > 40) show(Math.max(0, Math.min(items.length - 1, cur + (dx < 0 ? 1 : -1))));
      sx = null;
    });
    var back = $('[data-back]', pdp);
    if (back) back.addEventListener('click', function(){ show(cv ? 3 : 2); window.scrollTo({top:0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'}); });

    /* ---------- quantity and add ---------- */
    var form = $('[data-buyform]', pdp), qin = $('[data-qin]', pdp), qv = $('[data-qv]', pdp);
    function setQ(n){ qty = Math.max(1, Math.min(10, n)); qv.textContent = qty; if (qin) qin.value = qty; }
    form.addEventListener('click', function(e){ var b = e.target.closest('[data-q]'); if (b) setQ(qty + +b.dataset.q); });
    form.addEventListener('submit', function(e){ e.preventDefault(); L.addFlow(isSet ? 'ritual' : id, qty, $('[data-buy]', form)); });

    /* ---------- sticky buy bar on phones ---------- */
    var sb = $('[data-sticky]'), buyBtn = $('[data-buy]', pdp);
    if (sb && buyBtn) {
      var sbuy = $('[data-sbuy]', sb);
      if (sbuy) sbuy.addEventListener('click', function(){ L.addFlow(isSet ? 'ritual' : id, qty, this); });
      if ('IntersectionObserver' in window) new IntersectionObserver(function(es){
        var on = !es[0].isIntersecting && es[0].boundingClientRect.top < 0;
        sb.classList.toggle('on', on); sb.setAttribute('aria-hidden', on ? 'false' : 'true');
        if (on) sb.removeAttribute('inert'); else sb.setAttribute('inert', '');
      }).observe(buyBtn);
    }
  }
  var L = window.LUM = window.LUM || {};
  if (L.addFlow) boot(); else (L.ready = L.ready || []).push(boot);
})();
