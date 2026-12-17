/* Shop page filters, ported from the prototype's shop.html: step chips (also from #treat style links),
   a concern filter and sort. Cards are server-rendered by snippets/lum-card.liquid. */
(function(){
  function boot(){
    var L = window.LUM, q = L.$, qa = L.$$, grid = q('[data-grid]'); if (!grid) return;
    var step = 'all', concern = '', none = q('[data-none]');
    function apply(){
      qa('[data-filter] .chip').forEach(function(c){ c.setAttribute('aria-pressed', c.dataset.f === step ? 'true' : 'false'); });
      var shown = 0;
      qa('.card', grid).forEach(function(c){
        var okStep = step === 'all' || c.dataset.step === step;
        var okConcern = !concern || ('|' + (c.dataset.concern || '') + '|').indexOf('|' + concern + '|') >= 0;
        var on = okStep && okConcern; c.classList.toggle('hide', !on); if (on) shown++;
      });
      if (none) none.hidden = shown > 0;
    }
    q('[data-filter]').addEventListener('click', function(e){ var b = e.target.closest('.chip'); if (b) { step = b.dataset.f; apply(); } });
    var cs = q('[data-concern]'); if (cs) cs.addEventListener('change', function(){ concern = this.value; apply(); });
    var reset = q('[data-reset]'); if (reset) reset.addEventListener('click', function(){ step = 'all'; concern = ''; if (cs) cs.value = ''; apply(); });
    var f0 = decodeURIComponent((location.hash || '').slice(1));
    if (f0 && q('[data-filter] [data-f="' + f0 + '"]')) { step = f0; apply(); }
    q('[data-sort]').addEventListener('change', function(){
      var m = this.value, cards = qa('.card:not(.set)', grid), set = grid.querySelector('.card.set');
      cards.sort(function(a, b){ return m === 'low' ? a.dataset.price - b.dataset.price : m === 'high' ? b.dataset.price - a.dataset.price : a.dataset.order - b.dataset.order; });
      cards.forEach(function(c){ grid.insertBefore(c, set); });
    });
  }
  var L = window.LUM = window.LUM || {};
  if (L.addFlow) boot(); else (L.ready = L.ready || []).push(boot);
})();
