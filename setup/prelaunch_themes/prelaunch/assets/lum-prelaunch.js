/* Pre-launch layer: the step card for products not yet revealed, the reveal light on the shelf,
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

  /* the moment a reveal passes, an open page fetches itself again */
  if (PL.next) { var timer = setInterval(function(){ if (Date.now() / 1000 >= PL.next) { clearInterval(timer); setTimeout(function(){ fresh(PL.next); }, Math.random() * 20000); } }, 5000); }

  /* the sheet: the date and the waitlist field, opened from a silhouette, the header or the bar */
  var panel = null, opener = null;
  function build(){
    panel = document.createElement('div');
    panel.className = 'pl-panel'; panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-modal', 'false'); panel.setAttribute('aria-labelledby', 'pl-card-h'); panel.tabIndex = -1;
    panel.innerHTML = '<button class="x" type="button" aria-label="Close"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M6 6l12 12M18 6L6 18"/></svg></button><div class="pl-body"></div>';
    panel.querySelector('.pl-body').appendChild(document.getElementById('pl-card').content.cloneNode(true));
    document.body.appendChild(panel);
    panel.querySelector('.x').addEventListener('click', close);
    mark();
  }
  function open(from){
    if (!document.getElementById('pl-card')) return;
    if (!panel) build();
    opener = from;
    requestAnimationFrame(function(){ requestAnimationFrame(function(){ panel.classList.add('open'); var i = panel.querySelector('input[type=text]'); if (i && matchMedia('(hover:hover)').matches) i.focus({ preventScroll: true }); else panel.focus({ preventScroll: true }); }); });
  }
  function close(){
    if (!panel || !panel.classList.contains('open')) return;
    panel.classList.remove('open');
    if (opener && document.contains(opener)) opener.focus({ preventScroll: true });
    opener = null;
  }
  document.addEventListener('click', function(e){
    var t = e.target.closest && e.target.closest('[data-step]');
    if (t) { e.preventDefault(); e.stopPropagation(); if (opener === t && panel && panel.classList.contains('open')) close(); else open(t); return; }
    if (panel && panel.classList.contains('open') && !e.target.closest('.pl-panel')) close();
  }, true);
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape') close(); });

  /* every waitlist field: an email address goes to Shopify, a number opens WhatsApp */
  var joined = /[?&]customer_posted=true/.test(location.search) && location.hash !== '#news';
  try { if (joined) localStorage.setItem('lum_wait', '1'); else joined = localStorage.getItem('lum_wait') === '1'; } catch (e) {}
  function mark(){
    if (!joined) return;
    document.documentElement.classList.add('pl-joined');
    $$('form[data-wait]').forEach(function(f){ if (f.id === 'letter') return; f.classList.add('done'); f.querySelector('[data-msg]').textContent = 'You are on the list.'; });
    var env = document.getElementById('env'); if (env) env.classList.add('open');
  }
  mark();
  document.addEventListener('submit', function(e){
    var form = e.target; if (!form.matches || !form.matches('form[data-wait]') || form.id === 'letter') return;
    e.preventDefault(); e.stopImmediatePropagation();
    var input = form.querySelector('input[type=text]'), val = input.value.trim(), msg = form.querySelector('[data-msg]'), btn = form.querySelector('button[type=submit]');
    if (!val) { msg.textContent = 'Enter an email address or a WhatsApp number.'; input.focus(); return; }
    var digits = val.replace(/[^0-9]/g, '');
    if (val.indexOf('@') < 0 && digits.length >= 10 && /^[+0-9 ()-]+$/.test(val)) {
      var tel = (LUM.CONFIG.care.tel || '').replace(/[^0-9]/g, '');
      msg.textContent = 'Opening WhatsApp: send the message to join the list.';
      window.open('https://wa.me/' + tel + '?text=' + encodeURIComponent('Please add me to the Lumiryaa waitlist. My WhatsApp number is ' + val + '.'), '_blank', 'noopener');
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val)) { msg.textContent = 'Please check the address, or enter a WhatsApp number.'; input.focus(); return; }
    btn.disabled = true; msg.textContent = 'Adding you…';
    LUM.sendForm(form).then(function(res){
      // still here after a few seconds: Shopify's spam check is showing its puzzle, or it was closed
      msg.textContent = res === 'challenge' ? 'Finish the quick check to join the list.' : 'Please check the email address and try again.';
    }).catch(function(){ msg.textContent = 'Something went wrong. Please try again.'; }).then(function(){ btn.disabled = false; });
  }, true);

  /* the bar: there once the opening is behind you, gone while a field is on screen */
  var bar = document.getElementById('plBar');
  if (bar && !joined && 'IntersectionObserver' in window) {
    var fields = 0, onScreen = new Set(), past = false;
    var show = function(){ bar.classList.toggle('on', past && !onScreen.size); bar.inert = !(past && !onScreen.size); };
    var fo = new IntersectionObserver(function(es){ es.forEach(function(x){ if (x.isIntersecting) onScreen.add(x.target); else onScreen.delete(x.target); }); show(); });
    $$('form[data-wait], .shelf-foot, .pl-soont, footer').forEach(function(f){ fo.observe(f); });
    addEventListener('scroll', function(){ var p = scrollY > innerHeight * 0.5; if (p !== past) { past = p; show(); } }, { passive: true });
  }

  /* the shelf: a newly revealed product is filled in by a band of light the first time it is seen */
  var shelf = document.getElementById('shelf'); if (!shelf) return;
  var seen = []; try { seen = JSON.parse(localStorage.getItem('lum_pl_seen') || '[]'); } catch (e) {}
  var lit = $$('.sp[data-k]', shelf).filter(function(el){ return !el.classList.contains('pl-dark'); });
  lit.forEach(function(el){ el.insertAdjacentHTML('afterbegin', '<i class="pl-halo" aria-hidden="true"></i>'); el.insertAdjacentHTML('beforeend', '<i class="pl-beam" aria-hidden="true"></i>'); });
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
