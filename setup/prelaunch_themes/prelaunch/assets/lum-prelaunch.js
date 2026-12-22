/* Pre-launch layer: countdowns, the step card for products not yet revealed, the reveal light on the shelf,
   and a reload once a reveal time passes (Shopify may serve a page that was rendered before it). Reads window.LUM_PL. */
(function(){
  var PL = window.LUM_PL; if (!PL) return;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $$(s, r){ return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  /* a page rendered before a reveal: fetch it again once, past the cache */
  function fresh(at){
    var key = 'lum_pl_' + at;
    try { if (sessionStorage.getItem(key)) return; sessionStorage.setItem(key, '1'); } catch (e) { return; }
    var u = new URL(location.href); u.searchParams.set('pl', at); location.replace(u.toString());
  }
  if (PL.next && Date.now() / 1000 >= PL.next) { fresh(PL.next); return; }

  /* countdowns */
  var counts = $$('[data-pl-count]').map(function(el){ return { el: el, at: +el.getAttribute('data-pl-count'), b: $$('b', el), last: -1 }; });
  function pad(n){ return n < 10 ? '0' + n : '' + n; }
  function tick(){
    var now = Date.now() / 1000;
    counts.forEach(function(c){
      var s = Math.max(0, Math.floor(c.at - now));
      if (s !== c.last) {
        c.last = s;
        var v = [Math.floor(s / 86400), Math.floor(s % 86400 / 3600), Math.floor(s % 3600 / 60), s % 60];
        for (var i = 0; i < 4 && i < c.b.length; i++) c.b[i].textContent = pad(v[i]);
      }
    });
    if (PL.next && now >= PL.next) { clearInterval(timer); setTimeout(function(){ fresh(PL.next); }, Math.random() * 20000); }
  }
  var timer = 0;
  if (counts.length || PL.next) { tick(); timer = setInterval(tick, 1000); }

  /* the step card: what may be shown before a reveal, beside the product it belongs to */
  var panel = null, opener = null;
  function build(){
    panel = document.createElement('div');
    panel.className = 'pl-panel'; panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-modal', 'false'); panel.tabIndex = -1;
    panel.innerHTML = '<button class="x" type="button" aria-label="Close"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M6 6l12 12M18 6L6 18"/></svg></button><div class="pl-body"></div>';
    document.body.appendChild(panel);
    panel.querySelector('.x').addEventListener('click', close);
  }
  function open(k, from){
    var tpl = document.getElementById('pl-card-' + k); if (!tpl) return;
    if (!panel) build();
    var body = panel.querySelector('.pl-body');
    body.innerHTML = ''; body.appendChild(tpl.content.cloneNode(true));
    var h = body.querySelector('h3'); if (h) { h.id = 'pl-card-h'; panel.setAttribute('aria-labelledby', 'pl-card-h'); }
    var r = from.getBoundingClientRect();
    panel.classList.toggle('left', r.left + r.width / 2 > innerWidth / 2);
    panel.classList.toggle('right', r.left + r.width / 2 <= innerWidth / 2);
    opener = from;
    requestAnimationFrame(function(){ panel.classList.add('open'); panel.focus({ preventScroll: true }); });
  }
  function close(){
    if (!panel || !panel.classList.contains('open')) return;
    panel.classList.remove('open');
    if (opener && document.contains(opener)) opener.focus({ preventScroll: true });
    opener = null;
  }
  document.addEventListener('click', function(e){
    var t = e.target.closest && e.target.closest('[data-step]');
    if (t && !t.closest('.pl-panel')) { e.preventDefault(); e.stopPropagation(); if (opener === t && panel && panel.classList.contains('open')) close(); else open(t.getAttribute('data-step'), t); return; }
    if (panel && panel.classList.contains('open') && !e.target.closest('.pl-panel')) close();
  }, true);
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape') close(); });

  /* the shelf: a newly revealed product is filled in by a band of light the first time it is seen */
  var shelf = document.getElementById('shelf'); if (!shelf) return;
  var seen = []; try { seen = JSON.parse(localStorage.getItem('lum_pl_seen') || '[]'); } catch (e) {}
  var lit = $$('.sp[data-k]', shelf).filter(function(el){ return !el.classList.contains('pl-dark'); });
  if (PL.phase === 'night') lit.forEach(function(el){ el.classList.add('pl-lit'); });
  if (!PL.fresh) return;
  var news = lit.filter(function(el){ return seen.indexOf(el.getAttribute('data-k')) < 0; });
  if (!news.length) return;
  news.forEach(function(el){ el.classList.add('pl-wait'); });
  function play(){
    news.forEach(function(el, i){
      setTimeout(function(){ el.classList.remove('pl-wait'); el.classList.add('pl-reveal'); }, reduce ? 0 : 500 + i * 260);
      if (seen.indexOf(el.getAttribute('data-k')) < 0) seen.push(el.getAttribute('data-k'));
    });
    try { localStorage.setItem('lum_pl_seen', JSON.stringify(seen)); } catch (e) {}
  }
  if (shelf.classList.contains('show')) play();
  else new MutationObserver(function(m, o){ if (shelf.classList.contains('show')) { o.disconnect(); play(); } }).observe(shelf, { attributes: true, attributeFilter: ['class'] });
})();
