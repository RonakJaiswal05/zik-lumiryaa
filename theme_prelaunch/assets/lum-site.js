/* Lumiryaa store engine (ported from the prototype's assets/site.js): header state, drawers, Shopify cart,
   search, newsletter, cookie notice, looping videos, 3D spin viewer, product cards, accordions.
   Data comes from window.LUM, written by snippets/lum-data.liquid. */
(function(){
  var L = window.LUM, C = L.CONFIG, P = L.PRODUCTS, R = L.R;
  var $ = function(s, r){ return (r || document).querySelector(s); };
  var $$ = function(s, r){ return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  L.$ = $; L.$$ = $$;
  L.money = function(n){ return C.currency + Math.round(n).toLocaleString('en-IN'); };
  L.esc = function(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
  L.item = function(id){ return id === 'ritual' ? L.RITUAL : P[id]; };
  L.url = function(id){ var it = L.item(id); return it && it.url ? it.url : R.shop; };
  L.img = function(name){ return L.A + name; };
  // product photos come from the Shopify product media (see snippets/lum-data.liquid); theme images are the fallback
  L.shot = function(id, view){
    var it = L.item(id) || {};
    if (id === 'ritual') return view === 'wide' ? (it.wide || L.img('ritual_wide.webp')) : (view === 'thumb' && it.thumb) || it.img || L.img('ritual_set.webp');
    if (view === 'thumb') return it.thumb || it.img || L.img('wr_' + id + '_m.webp');
    if (view === 'q') return it.img2 || L.img('pdp_' + id + '_face_m.webp');
    return it.img || L.img('wr_' + id + '_m.webp');
  };

  /* ---------- storage that never throws ---------- */
  var mem = {};
  L.store = {
    get: function(k, d){ try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : (k in mem ? mem[k] : d); } catch (e) { return k in mem ? mem[k] : d; } },
    set: function(k, v){ mem[k] = v; try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };

  /* ---------- cart: Shopify AJAX API, same interface as the prototype ---------- */
  var state = L.CART || {items: [], item_count: 0, items_subtotal_price: 0};
  function apply(c){ if (c && c.items) state = c; render(); return state; }
  function post(url, body){
    return fetch(url, {method:'POST', headers:{'Content-Type':'application/json', 'Accept':'application/json'}, body:JSON.stringify(body)})
      .then(function(r){ return r.json().then(function(j){ if (!r.ok) throw new Error(j.description || j.message || 'Could not update the bag'); return j; }); });
  }
  function refresh(){ return fetch(R.cart + '.js', {headers:{'Accept':'application/json'}}).then(function(r){ return r.json(); }).then(apply); }
  function lineFor(id){ return state.items.filter(function(it){ return (L.H[it.handle] || it.handle) === id; })[0]; }
  // a product that is not on sale yet (unpublished themes only, see snippets/lum-demo.liquid): the bag is kept in the page
  function demo(id, q){
    q = Math.max(0, Math.min(10, q));
    var line = {handle:id, key:id, quantity:q, final_line_price:L.item(id).price * 100 * q}, seen = false;
    var rest = state.items.map(function(x){ if (x.handle !== id) return x; seen = true; return line; });
    if (!seen) rest.push(line);
    rest = rest.filter(function(x){ return x.quantity > 0; });
    return Promise.resolve(apply({items:rest, item_count:rest.reduce(function(n, x){ return n + x.quantity; }, 0), items_subtotal_price:rest.reduce(function(n, x){ return n + x.final_line_price; }, 0)}));
  }
  var cart = {
    lines: function(){ return state.items.map(function(it){ return {id:L.H[it.handle] || it.handle, q:it.quantity, key:it.key, price:it.final_line_price / 100}; }).filter(function(l){ return L.item(l.id); }); },
    add: function(id, q){
      var it = L.item(id); if (it && it.demo) { var had = lineFor(id); return demo(id, (had ? had.quantity : 0) + (q || 1)); }
      if (!it || !it.vid) return Promise.reject(new Error('This product is not available yet'));
      var cur = lineFor(id), room = 10 - (cur ? cur.quantity : 0); q = Math.min(q || 1, room);
      if (q <= 0) { toast('You can add up to 10 of each product.'); return Promise.resolve(state); }
      return post(R.add + '.js', {items:[{id:it.vid, quantity:q}]}).then(refresh);
    },
    set: function(id, q){ var l = lineFor(id); if (!l) return Promise.resolve(state); if ((L.item(id) || {}).demo) return demo(id, q); return post(R.change + '.js', {id:l.key, quantity:Math.max(0, Math.min(10, q))}).then(apply); },
    remove: function(id){ return cart.set(id, 0); },
    clear: function(){ return post(R.root.replace(/\/$/, '') + '/cart/clear.js', {}).then(apply); },
    count: function(){ return state.item_count || 0; },
    subtotal: function(){ return (state.items_subtotal_price || 0) / 100; },
    has: function(id){ return !!lineFor(id); },
    shipping: function(sub, mode){ if (mode === 'express') return C.expressShip; return sub >= C.freeShipFrom || sub === 0 ? 0 : C.standardShip; },
    refresh: refresh
  };
  L.cart = cart;
  var listeners = [];
  L.onCart = function(fn){ listeners.push(fn); };
  function render(){ drawCart(); setCount(); listeners.forEach(function(fn){ fn(); }); }

  /* ---------- icons ---------- */
  var I = {
    bag: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.5 8h13l-1 12.5h-11z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/></svg>',
    search: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5"/></svg>',
    user: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8.5" r="3.8"/><path d="M4.5 20c1.4-3.6 4.2-5.4 7.5-5.4s6.1 1.8 7.5 5.4"/></svg>',
    menu: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8h16M4 16h16"/></svg>',
    close: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    plus: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6v12M6 12h12"/></svg>',
    minus: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 12h12"/></svg>'
  };
  L.I = I;

  /* ---------- header: shrinks the announcement bar once the page scrolls ---------- */
  function header(){
    if (!$('#hdr')) return;
    function onScroll(){ document.body.classList.toggle('scrolled', window.scrollY > 24); }
    window.addEventListener('scroll', onScroll, {passive:true}); onScroll();
  }

  function overlays(){
    var nav = L.NAV_M || [];
    var ov = document.createElement('div'); ov.innerHTML =
      '<div class="lum-scrim" data-scrim></div>' +
      '<aside class="lum-drawer lum-ui menu-d" aria-label="Menu" aria-hidden="true" inert><div class="d-hd"><img src="' + L.img('lockup-red.webp') + '" alt="Lumiryaa" class="d-logo" width="120" height="26"><button class="ic" type="button" aria-label="Close menu" data-close>' + I.close + '</button></div>' +
        '<nav class="m-nav">' + nav.map(function(n){ return '<a href="' + n[0] + '">' + L.esc(n[1]) + '</a>'; }).join('') + '<a href="' + R.help + '">Help and FAQ</a><a href="' + R.account + '">Account</a></nav>' +
        '<div class="m-prods">' + L.ORDER.map(function(k){ var p = P[k]; return '<a href="' + L.url(k) + '"><img src="' + L.shot(k, 'thumb') + '" alt="" loading="lazy"><span><i>Step ' + p.step + '</i>' + L.esc(p.short) + '</span></a>'; }).join('') + '</div></aside>' +
      '<aside class="lum-drawer lum-ui bag-d" aria-label="Your bag" aria-hidden="true" inert><div class="d-hd"><h2>Your bag</h2><button class="ic" type="button" aria-label="Close bag" data-close>' + I.close + '</button></div><div class="bag-body" data-bagbody></div></aside>' +
      '<div class="srch lum-ui" aria-hidden="true" role="dialog" aria-label="Search" inert><form class="srch-in" action="' + R.search + '" method="get" role="search"><label class="srch-f">' + I.search + '<input type="search" name="q" placeholder="Search products and ingredients" aria-label="Search products and ingredients" data-q autocomplete="off"><input type="hidden" name="type" value="product"></label><button class="ic" type="button" aria-label="Close search" data-close>' + I.close + '</button></form><div class="srch-r" data-qr></div></div>' +
      '<div class="lum-toast lum-ui" role="status" aria-live="polite" data-toast></div>';
    while (ov.firstChild) document.body.appendChild(ov.firstChild);
  }

  /* ---------- drawers ---------- */
  var openEl = null, lastFocus = null;
  function open(sel){
    close(); var d = $(sel); if (!d) return;
    lastFocus = document.activeElement; openEl = d;
    d.classList.add('on'); d.setAttribute('aria-hidden', 'false'); d.removeAttribute('inert');
    if (!d.classList.contains('srch')) $('[data-scrim]').classList.add('on');
    document.documentElement.classList.add('lock');
    var f = d.querySelector('input:not([type=hidden]),button,a'); if (f) setTimeout(function(){ f.focus({preventScroll:true}); }, 60);
  }
  function close(){
    if (!openEl) return;
    openEl.classList.remove('on'); openEl.setAttribute('aria-hidden', 'true'); openEl.setAttribute('inert', ''); openEl = null;
    $('[data-scrim]').classList.remove('on'); document.documentElement.classList.remove('lock');
    if (lastFocus && lastFocus.focus) lastFocus.focus({preventScroll:true});
  }
  L.openBag = function(){ open('.bag-d'); };
  // keep keyboard focus inside an open drawer
  document.addEventListener('keydown', function(e){
    if (e.key === 'Escape') { close(); return; }
    if (e.key !== 'Tab' || !openEl) return;
    var f = $$('a[href],button:not([disabled]),input:not([type=hidden]),select,textarea', openEl).filter(function(x){ return x.offsetParent !== null; });
    if (!f.length) return;
    if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
    else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
  });
  document.addEventListener('click', function(e){
    var t = e.target.closest('[data-menu],[data-bag],[data-search],[data-close],[data-scrim],[data-add],[data-qty],[data-rm],[data-addritual]');
    if (!t) return;
    if (t.hasAttribute('data-menu')) open('.menu-d');
    else if (t.hasAttribute('data-bag')) { e.preventDefault(); open('.bag-d'); }
    else if (t.hasAttribute('data-search')) { open('.srch'); search(''); }
    else if (t.hasAttribute('data-close') || t.hasAttribute('data-scrim')) close();
    else if (t.hasAttribute('data-add')) { e.preventDefault(); addFlow(t.getAttribute('data-add'), +(t.getAttribute('data-n') || 1), t); }
    else if (t.hasAttribute('data-addritual')) { e.preventDefault(); addFlow('ritual', 1, t); }
    else if (t.hasAttribute('data-qty')) { var id = t.getAttribute('data-qty'), d = +t.getAttribute('data-d'), l = lineFor(id); if (l) busy(t, cart.set(id, Math.max(0, Math.min(10, l.quantity + d)))); }
    else if (t.hasAttribute('data-rm')) busy(t, cart.remove(t.getAttribute('data-rm')));
  });
  function busy(el, p){ el.disabled = true; p.catch(function(err){ toast(err.message); }).then(function(){ el.disabled = false; }); }

  function addFlow(id, n, btn){
    var t0 = btn ? btn.innerHTML : '';
    if (btn) { btn.disabled = true; btn.setAttribute('aria-busy', 'true'); }
    return cart.add(id, n).then(function(){
      if (btn) { btn.classList.add('added'); btn.innerHTML = 'Added'; setTimeout(function(){ btn.classList.remove('added'); btn.innerHTML = t0; }, 1400); }
      open('.bag-d');
    }).catch(function(err){ toast(err.message || 'Could not add to the bag'); })
      .then(function(){ if (btn) { btn.disabled = false; btn.removeAttribute('aria-busy'); } });
  }
  L.addFlow = addFlow;

  function toast(msg){ var t = $('[data-toast]'); if (!t) return; t.textContent = msg; t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(function(){ t.classList.remove('on'); }, 2600); }
  L.toast = toast;

  function setCount(){ var n = cart.count(); $$('[data-count]').forEach(function(el){ el.textContent = n; el.classList.toggle('on', n > 0); }); }

  /* ---------- bag drawer ---------- */
  L.lineHTML = function(l, compact){
    var it = L.item(l.id), img = L.shot(l.id, 'thumb');
    return '<div class="ln"><a class="ln-img" href="' + L.url(l.id) + '"><img src="' + img + '" alt="" loading="lazy"></a><div class="ln-t"><a href="' + L.url(l.id) + '"><b>' + L.esc(it.short || it.name) + '</b></a><span>' + L.esc(it.size) + (l.id === 'ritual' ? '' : ', step ' + it.step) + '</span>' +
      (compact ? '<span>Quantity ' + l.q + '</span></div>' : '<div class="ln-c"><div class="qty" role="group" aria-label="Quantity"><button type="button" data-qty="' + l.id + '" data-d="-1" aria-label="One less">' + I.minus + '</button><output>' + l.q + '</output><button type="button" data-qty="' + l.id + '" data-d="1" aria-label="One more">' + I.plus + '</button></div><button class="ln-rm" type="button" data-rm="' + l.id + '">Remove</button></div></div>') +
      '<b class="ln-p">' + L.money(l.price) + '</b></div>';
  };
  L.shipBar = function(sub){
    var left = C.freeShipFrom - sub, pct = Math.min(100, sub / C.freeShipFrom * 100);
    return '<div class="shipbar"><p>' + (left > 0 ? 'Add ' + L.money(left) + ' more for free delivery.' : 'Your order ships free.') + '</p><i><b style="width:' + pct + '%"></b></i></div>';
  };
  L.upsell = function(){
    var lines = cart.lines(), ids = lines.map(function(l){ return l.id; });
    if (ids.indexOf('ritual') >= 0 || !L.RITUAL.vid) return '';
    var missing = L.ORDER.filter(function(k){ return ids.indexOf(k) < 0; });
    if (!missing.length) return '';
    if (ids.length >= 2) return '<div class="ups"><p><b>Complete the ritual.</b> All four steps together for ' + L.money(L.RITUAL.price) + '.</p><button class="btn sm ghost" type="button" data-addritual>Add the ritual</button></div>';
    var k = missing[0], p = P[k];
    return '<div class="ups"><img src="' + L.shot(k, 'thumb') + '" alt="" loading="lazy"><p><b>Next in the ritual: ' + L.esc(p.short) + '</b> Step ' + p.step + ', ' + p.verb.toLowerCase() + '. ' + L.money(p.price) + '</p><button class="btn sm ghost" type="button" data-add="' + k + '">Add</button></div>';
  };
  function drawCart(){
    var b = $('[data-bagbody]'); if (!b) return;
    var lines = cart.lines(), sub = cart.subtotal();
    if (!lines.length) { b.innerHTML = '<div class="bag-empty"><p>Your bag is empty.</p><a class="btn" href="' + R.shop + '">Shop the range</a><a class="btn ghost" href="' + L.url('ritual') + '">See the ritual</a></div>'; return; }
    b.innerHTML = L.shipBar(sub) + '<div class="lns">' + lines.map(function(l){ return L.lineHTML(l); }).join('') + '</div>' + L.upsell() +
      '<div class="bag-ft"><div class="row"><span>Subtotal</span><b>' + L.money(sub) + '</b></div><p class="fine">Prices include GST. Cash on delivery available. Unopened products can be returned within ' + C.returnsDays + ' days.</p>' +
      (lines.some(function(l){ return L.item(l.id).demo; }) ? '<p class="fine"><b>Preview.</b> Checkout works once the products are on sale.</p></div>' : '<a class="btn wide" href="' + R.checkout + '">Checkout</a><a class="lnk" href="' + R.cart + '">View bag</a></div>');
  }

  /* ---------- search: instant results over the four products, full results at /search ---------- */
  function search(q){
    var r = $('[data-qr]'); if (!r) return; q = (q || '').trim().toLowerCase();
    var hits = L.ORDER.map(function(k){ return P[k]; }).filter(function(p){
      if (!q) return true;
      return (p.name + ' ' + p.actives + ' ' + p.withs + ' ' + p.verb + ' ' + p.inci + ' ' + p.concern.join(' ')).toLowerCase().indexOf(q) >= 0;
    });
    if (L.RITUAL.vid && (!q || 'ritual set all four'.indexOf(q) >= 0)) hits.push({id:'ritual', name:'The Ritual, all four steps', actives:'Cleanse, treat, protect, repair', price:L.RITUAL.price});
    r.innerHTML = hits.length ? hits.map(function(p){ return '<a href="' + L.url(p.id) + '"><img src="' + L.shot(p.id, 'thumb') + '" alt="" loading="lazy"><span><b>' + L.esc(p.name) + '</b><i>' + L.esc(p.actives) + '</i></span><em>' + L.money(p.price) + '</em></a>'; }).join('') : '<p class="none">Nothing matches "' + L.esc(q) + '". ' + ((window.LUM_PL && window.LUM_PL.phase !== 'full') ? 'Try skin barrier or patch test.' : 'Try neem, retinol or SPF.') + '</p>';
  }
  document.addEventListener('input', function(e){ if (e.target.matches('[data-q]')) search(e.target.value); });

  /* ---------- newsletter, waitlist and contact forms: handed to Shopify's spam check, which submits them ----------
     Shopify rejects (HTTP 400) a customer or contact form posted without its hCaptcha token, and the token only exists
     once its own submit has run, so these forms are never sent with fetch. Shopify brings the visitor back to the page
     with ?customer_posted=true or ?contact_posted=true and the form's #id, where the Liquid prints the result.
     See https://shopify.dev/docs/storefronts/themes/trust-security/captcha */
  L.sendForm = function(form){
    var C = window.Shopify && window.Shopify.captcha;
    if (C && typeof C.protect === 'function') C.protect(form, function(){ form.submit(); });
    else HTMLFormElement.prototype.submit.call(form);
    // the page is about to change; if it has not after a while (a captcha puzzle was closed), let the form be used again
    return new Promise(function(res){ setTimeout(function(){ res('challenge'); }, 8000); });
  };
  // two customer forms can share a page (the footer and the homepage waitlist): only the one that was sent says so
  if (/[?&]customer_posted=true/.test(location.search) && location.hash !== '#news') {
    Array.prototype.forEach.call(document.querySelectorAll('[data-newsmsg]'), function(m){ m.textContent = ''; });
  }
  document.addEventListener('submit', function(e){
    var f = e.target; if (!f.matches('[data-news]')) return;
    e.preventDefault();
    var m = f.parentNode.querySelector('[data-newsmsg]');
    L.sendForm(f).then(function(res){ if (res === 'challenge') return; if (m) m.textContent = res === 'ok' ? 'Subscribed. Watch your inbox for the first letter.' : 'Please check the email address and try again.'; if (res === 'ok') f.reset(); })
      .catch(function(){ if (m) m.textContent = 'Something went wrong. Please try again.'; });
  });

  /* ---------- contact forms (help, contact): Shopify contact form, sent without leaving the page ---------- */
  document.addEventListener('submit', function(e){
    var f = e.target; if (!f.matches('[data-ajaxform]')) return;
    e.preventDefault();
    var m = f.querySelector('[data-formmsg]'), b = f.querySelector('[type=submit]');
    if (b) b.disabled = true;
    L.sendForm(f).then(function(res){
      if (res === 'challenge') return;
      if (m) m.textContent = res === 'ok' ? (f.getAttribute('data-ok') || 'Thank you.') : 'Please check your name, email and message.';
      if (res === 'ok') f.reset();
    }).catch(function(){ if (m) m.textContent = 'Something went wrong. Please try again, or write to ' + C.care.email + '.'; })
      .then(function(){ if (b) b.disabled = false; });
  });

  /* ---------- cookie notice: equal-weight choices, wired to Shopify's Customer Privacy API ---------- */
  document.addEventListener('click', function(e){
    if (!e.target.closest('[data-resetck]')) return;
    try { localStorage.removeItem('lum_cookie'); } catch (x) {}
    var old = document.querySelector('.lum-cookie'); if (old) old.remove();
    L.cookieBanner(true);
  });
  // shown until the visitor chooses; the choice is stored by Shopify (Customer Privacy API) and mirrored locally
  L.cookieBanner = function(force){
    function show(api){
      if (document.querySelector('.lum-cookie')) return;
      var c = document.createElement('div'); c.className = 'lum-cookie lum-ui'; c.setAttribute('role', 'region'); c.setAttribute('aria-label', 'Cookies');
      c.innerHTML = '<p>We use essential cookies to run the store, and optional ones only if you agree. <a href="' + R.cookies + '">Cookie policy</a></p><div><button class="btn sm ghost" type="button" data-ck="essential">Essential only</button><button class="btn sm ghost" type="button" data-ck="all">Accept all</button></div>';
      document.body.appendChild(c);
      if (force) { var f = c.querySelector('button'); if (f) f.focus(); }
      c.addEventListener('click', function(e){
        var b = e.target.closest('[data-ck]'); if (!b) return;
        var yes = b.dataset.ck === 'all';
        L.store.set('lum_cookie', b.dataset.ck);
        if (api && api.setTrackingConsent) api.setTrackingConsent({analytics:yes, marketing:yes, preferences:yes, sale_of_data:yes}, function(){});
        c.remove();
      });
    }
    function decide(){
      var api = window.Shopify && window.Shopify.customerPrivacy;
      if (force) { show(api); return; }
      if (L.store.get('lum_cookie', null)) return;
      if (api && api.currentVisitorConsent) { var cv = api.currentVisitorConsent() || {}; if (cv.analytics === 'yes' || cv.analytics === 'no') return; }
      show(api);
    }
    if (window.Shopify && window.Shopify.loadFeatures) window.Shopify.loadFeatures([{name:'consent-tracking-api', version:'0.1'}], function(){ decide(); });
    else decide();
  };
  function cookies(){ L.cookieBanner(false); }

  /* ---------- looping videos: smaller file under 820 px, play only on screen ---------- */
  var small = window.matchMedia('(max-width: 819px)').matches;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  L.vsrc = function(name){ return L.F + name + (small ? '_m' : '') + '.mp4'; };
  L.videos = function(root){
    // a product gallery's film loads and plays only when it is picked (lum-product.js), not because the hidden slide is on screen
    var vids = $$('video[data-v]', root).filter(function(v){ return !v.closest('[data-stage]'); });
    if (!('IntersectionObserver' in window)) { vids.forEach(function(v){ v.src = L.vsrc(v.dataset.v); }); return; }
    var io = new IntersectionObserver(function(es){
      es.forEach(function(e){
        var v = e.target;
        if (e.isIntersecting) {
          if (!v.getAttribute('src')) { v.src = L.vsrc(v.dataset.v); v.load(); }
          if (!calm && !v.hasAttribute('data-once-done')) { var p = v.play(); if (p && p.catch) p.catch(function(){}); }
        } else if (!v.paused) v.pause();
      });
    }, {rootMargin:'200px 0px', threshold:0.01});
    vids.forEach(function(v){ v.muted = true; v.playsInline = true; io.observe(v); });
  };

  /* ---------- 3D spin viewer (drag to turn); bundles live in Shopify Files with a 16-byte header ---------- */
  var spinMeta = null;
  function meta(){ if (!spinMeta) spinMeta = fetch(L.SPIN || L.img('lum-spin.json')).then(function(r){ return r.json(); }); return spinMeta; }
  L.spin = function(cv, key){
    var ctx = cv.getContext('2d'), frames = [], buf = null, m = null, f = 0, v = 0, drag = null, lastT = 0, raf = 0, ready = false, auto = true;
    // the bundle is large: start it once the page has loaded, while the poster (the first frame) holds the stage
    function start(){
      meta().then(function(all){ m = all[key]; return fetch(L.F + key + '.b.lfr'); }).then(function(r){ if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(function(ab){
        buf = ab; cv.width = m.w; cv.height = m.h; ready = true; draw(); loop();
      }).catch(function(){ cv.classList.add('err'); });
    }
    if (document.readyState === 'complete') start(); else window.addEventListener('load', start, {once:true});
    function frameAt(i){
      i = ((i % m.n) + m.n) % m.n;
      if (frames[i]) return frames[i];
      var k = m.order.indexOf(i), blob = new Blob([buf.slice(m.off[k], m.off[k + 1])], {type:'image/webp'});
      frames[i] = 'loading';
      createImageBitmap(blob).then(function(b){ frames[i] = b; if (Math.round(f) % m.n === i || ((Math.round(f) % m.n) + m.n) % m.n === i) draw(); });
      return null;
    }
    function nearest(i){ for (var d = 0; d < m.n; d++) { var a = frameAt(i - d); if (a && a !== 'loading') return a; var b = frameAt(i + d); if (b && b !== 'loading') return b; } return null; }
    function draw(){ if (!ready) return; var i = ((Math.round(f) % m.n) + m.n) % m.n, b = frameAt(i); if (!b || b === 'loading') b = nearest(i); if (!b) return; ctx.clearRect(0, 0, cv.width, cv.height); ctx.drawImage(b, 0, 0, cv.width, cv.height); if (!cv.classList.contains('drawn')) cv.classList.add('drawn'); }
    function loop(t){
      raf = requestAnimationFrame(loop);
      var dt = lastT ? Math.min(50, t - lastT) : 16; lastT = t;
      if (!drag) {
        if (auto && !calm) f += dt * 0.006;
        else if (Math.abs(v) > 0.002) { f += v * dt; v *= Math.pow(0.92, dt / 16); }
        draw();
      }
    }
    cv.addEventListener('pointerdown', function(e){ if (!ready) return; drag = {x:e.clientX, f:f, t:performance.now()}; auto = false; v = 0; cv.setPointerCapture(e.pointerId); cv.classList.add('grab'); });
    cv.addEventListener('pointermove', function(e){ if (!drag) return; var w = cv.getBoundingClientRect().width, nf = drag.f - (e.clientX - drag.x) / w * m.n * 0.9, now = performance.now(); v = (nf - f) / Math.max(8, now - drag.t); drag.t = now; f = nf; draw(); });
    function up(){ if (!drag) return; drag = null; cv.classList.remove('grab'); }
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('keydown', function(e){ if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { auto = false; f += e.key === 'ArrowLeft' ? 3 : -3; draw(); e.preventDefault(); } });
    return { stop: function(){ cancelAnimationFrame(raf); } };
  };

  /* ---------- product card (same markup as snippets/lum-card.liquid) ---------- */
  L.cardHTML = function(k, opts){
    opts = opts || {};
    if (k === 'ritual') { var R0 = L.RITUAL; return '<article class="card set" data-step="set"><a class="card-m" href="' + L.url('ritual') + '"><img src="' + L.shot('ritual', 'wide') + '" alt="All four Lumiryaa products" loading="lazy"></a>' +
      '<div class="card-t"><a href="' + L.url('ritual') + '"><h3>The Ritual</h3></a><b>' + L.money(R0.price) + '</b></div><p class="card-a">All four in one box</p><button class="btn" type="button" data-addritual>Add the ritual</button></article>'; }
    var p = P[k];
    return '<article class="card' + (opts.cur ? ' cur' : '') + '" data-step="' + p.verb.toLowerCase() + '" data-price="' + p.price + '" data-order="' + p.step + '">' +
      '<a class="card-m" href="' + L.url(k) + '"><span class="card-tag">Step ' + p.step + ', ' + p.verb.toLowerCase() + '</span><img src="' + L.shot(k) + '" alt="' + L.esc(p.name) + '" loading="lazy"><img class="alt" src="' + L.shot(k, 'q') + '" alt="" loading="lazy"><span class="card-q"><button class="btn wide" type="button" data-add="' + k + '">Quick add</button></span></a>' +
      '<div class="card-t"><a href="' + L.url(k) + '"><h3>' + L.esc(p.short) + '</h3></a><b>' + L.money(p.price) + '</b></div><p class="card-a">' + L.esc(p.actives) + ', ' + L.esc(p.size) + '</p>' +
      (opts.btn ? '<button class="btn ghost sm" type="button" data-add="' + k + '">Add to bag</button>' : '') + '</article>';
  };

  /* ---------- accordions ---------- */
  document.addEventListener('click', function(e){
    var b = e.target.closest('.acc > button'); if (!b) return;
    var a = b.parentNode, on = !a.classList.contains('on');
    a.classList.toggle('on', on); b.setAttribute('aria-expanded', on ? 'true' : 'false');
  });

  /* ---------- boot ---------- */
  overlays(); header(); render(); cookies(); L.videos(document);
  // the bag may have changed in another tab or on the cart page
  window.addEventListener('pageshow', function(e){ if (e.persisted) refresh(); });
  document.addEventListener('visibilitychange', function(){ if (document.visibilityState === 'visible') refresh(); });
  if (L.ready) L.ready.forEach(function(fn){ fn(); });
})();
