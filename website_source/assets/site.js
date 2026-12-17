/* Lumiryaa store engine: header, footer, cart, search, video loops, 3D spin viewer. */
(function(){
  var L = window.LUM, C = L.CONFIG, P = L.PRODUCTS;
  var $ = function(s, r){ return (r || document).querySelector(s); };
  var $$ = function(s, r){ return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  L.$ = $; L.$$ = $$;
  L.money = function(n){ return C.currency + Math.round(n).toLocaleString('en-IN'); };
  L.esc = function(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
  L.item = function(id){ return id === 'ritual' ? L.RITUAL : P[id]; };
  L.url = function(id){ return 'product.html?p=' + id; };

  /* ---------- storage that never throws ---------- */
  var mem = {};
  L.store = {
    get: function(k, d){ try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : (k in mem ? mem[k] : d); } catch (e) { return k in mem ? mem[k] : d; } },
    set: function(k, v){ mem[k] = v; try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };

  /* ---------- cart ---------- */
  var cart = {
    lines: function(){ return L.store.get('lum_cart', []).filter(function(l){ return L.item(l.id); }); },
    save: function(lines){ L.store.set('lum_cart', lines); render(); },
    add: function(id, q){
      var lines = cart.lines(), l = lines.filter(function(x){ return x.id === id; })[0];
      if (l) l.q = Math.min(10, l.q + (q || 1)); else lines.push({id:id, q:q || 1});
      cart.save(lines);
    },
    set: function(id, q){ var lines = cart.lines().map(function(l){ if (l.id === id) l.q = q; return l; }).filter(function(l){ return l.q > 0; }); cart.save(lines); },
    remove: function(id){ cart.set(id, 0); },
    clear: function(){ cart.save([]); },
    count: function(){ return cart.lines().reduce(function(s, l){ return s + l.q; }, 0); },
    subtotal: function(){ return cart.lines().reduce(function(s, l){ return s + L.item(l.id).price * l.q; }, 0); },
    has: function(id){ return cart.lines().some(function(l){ return l.id === id; }); },
    shipping: function(sub, mode){ if (mode === 'express') return C.expressShip; return sub >= C.freeShipFrom || sub === 0 ? 0 : C.standardShip; }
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

  /* ---------- header ---------- */
  function header(){
    var h = $('#hdr'); if (!h) return;
    var cur = document.body.dataset.page;
    var nav = [['shop.html', 'Shop', 'shop'], ['product.html?p=ritual', 'The Ritual', 'ritual'], ['ingredients.html', 'Ingredients', 'ingredients'], ['story.html', 'Our story', 'story'], ['journal.html', 'Journal', 'journal']];
    h.innerHTML =
      '<div class="ann"><p>Free delivery above ' + L.money(C.freeShipFrom) + ', cash on delivery available</p></div>' +
      '<header class="hd"><div class="hd-in">' +
        '<button class="ic hd-menu" type="button" aria-label="Open menu" data-menu>' + I.menu + '</button>' +
        '<nav class="hd-nav" aria-label="Main">' + nav.map(function(n){ return '<a href="' + n[0] + '"' + (cur === n[2] ? ' aria-current="page"' : '') + '>' + n[1] + '</a>'; }).join('') + '</nav>' +
        '<a class="hd-logo" href="index.html" aria-label="Lumiryaa home"><img class="lg-red" src="img/lockup-red.webp" alt="Lumiryaa"><img class="lg-ivory" src="img/lockup-ivory.webp" alt=""></a>' +
        '<div class="hd-act">' +
          '<button class="ic" type="button" aria-label="Search" data-search>' + I.search + '</button>' +
          '<a class="ic hd-acc" href="account.html" aria-label="Account">' + I.user + '</a>' +
          '<button class="ic hd-bag" type="button" aria-label="Open bag" data-bag>' + I.bag + '<span class="cnt" data-count>0</span></button>' +
        '</div>' +
      '</div></header>';
    // transparent over a dark hero until the page scrolls
    var hd = $('.hd');
    function onScroll(){ document.body.classList.toggle('scrolled', window.scrollY > 24); }
    window.addEventListener('scroll', onScroll, {passive:true}); onScroll();
  }

  function overlays(){
    var nav = [['shop.html', 'Shop', 'shop'], ['product.html?p=ritual', 'The Ritual', 'ritual'], ['ingredients.html', 'Ingredients', 'ingredients'], ['story.html', 'Our story', 'story'], ['founders.html', 'Founders', 'founders'], ['journal.html', 'Journal', 'journal']];
    // mobile menu, search and bag drawers live once per page
    var ov = document.createElement('div'); ov.innerHTML =
      '<div class="lum-scrim" data-scrim></div>' +
      '<aside class="lum-drawer lum-ui menu-d" aria-label="Menu" aria-hidden="true"><div class="d-hd"><img src="img/lockup-red.webp" alt="Lumiryaa" class="d-logo"><button class="ic" type="button" aria-label="Close menu" data-close>' + I.close + '</button></div>' +
        '<nav class="m-nav">' + nav.map(function(n){ return '<a href="' + n[0] + '">' + n[1] + '</a>'; }).join('') + '<a href="help.html">Help and FAQ</a><a href="account.html">Account</a></nav>' +
        '<div class="m-prods">' + L.ORDER.map(function(k){ var p = P[k]; return '<a href="' + L.url(k) + '"><img src="img/ps_' + k + '_front.webp" alt=""><span><i>Step ' + p.step + '</i>' + L.esc(p.short) + '</span></a>'; }).join('') + '</div></aside>' +
      '<aside class="lum-drawer lum-ui bag-d" aria-label="Your bag" aria-hidden="true"><div class="d-hd"><h2>Your bag</h2><button class="ic" type="button" aria-label="Close bag" data-close>' + I.close + '</button></div><div class="bag-body" data-bagbody></div></aside>' +
      '<div class="srch lum-ui" aria-hidden="true" role="dialog" aria-label="Search"><div class="srch-in"><label class="srch-f">' + I.search + '<input type="search" placeholder="Search products and ingredients" aria-label="Search products and ingredients" data-q></label><button class="ic" type="button" aria-label="Close search" data-close>' + I.close + '</button></div><div class="srch-r" data-qr></div></div>' +
      '<div class="lum-toast lum-ui" role="status" aria-live="polite" data-toast></div>';
    while (ov.firstChild) document.body.appendChild(ov.firstChild);
  }

  /* ---------- drawers ---------- */
  var openEl = null, lastFocus = null;
  function open(sel){
    close(); var d = $(sel); if (!d) return;
    lastFocus = document.activeElement; openEl = d;
    d.classList.add('on'); d.setAttribute('aria-hidden', 'false');
    if (!d.classList.contains('srch')) $('[data-scrim]').classList.add('on');
    document.documentElement.classList.add('lock');
    var f = d.querySelector('input,button,a'); if (f) setTimeout(function(){ f.focus({preventScroll:true}); }, 60);
  }
  function close(){
    if (!openEl) return;
    openEl.classList.remove('on'); openEl.setAttribute('aria-hidden', 'true'); openEl = null;
    $('[data-scrim]').classList.remove('on'); document.documentElement.classList.remove('lock');
    if (lastFocus && lastFocus.focus) lastFocus.focus({preventScroll:true});
  }
  L.openBag = function(){ open('.bag-d'); };
  document.addEventListener('click', function(e){
    var t = e.target.closest('[data-menu],[data-bag],[data-search],[data-close],[data-scrim],[data-add],[data-qty],[data-rm],[data-addritual]');
    if (!t) return;
    if (t.hasAttribute('data-menu')) open('.menu-d');
    else if (t.hasAttribute('data-bag')) open('.bag-d');
    else if (t.hasAttribute('data-search')) { open('.srch'); search(''); }
    else if (t.hasAttribute('data-close') || t.hasAttribute('data-scrim')) close();
    else if (t.hasAttribute('data-add')) { e.preventDefault(); addFlow(t.getAttribute('data-add'), +(t.getAttribute('data-n') || 1), t); }
    else if (t.hasAttribute('data-addritual')) { e.preventDefault(); addFlow('ritual', 1, t); }
    else if (t.hasAttribute('data-qty')) { var id = t.getAttribute('data-qty'), d = +t.getAttribute('data-d'), l = cart.lines().filter(function(x){ return x.id === id; })[0]; if (l) cart.set(id, Math.max(0, Math.min(10, l.q + d))); }
    else if (t.hasAttribute('data-rm')) cart.remove(t.getAttribute('data-rm'));
  });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape') close(); });

  function addFlow(id, n, btn){
    cart.add(id, n);
    if (btn) { var t0 = btn.innerHTML; btn.classList.add('added'); btn.innerHTML = 'Added'; setTimeout(function(){ btn.classList.remove('added'); btn.innerHTML = t0; }, 1400); }
    open('.bag-d');
  }
  L.addFlow = addFlow;

  function toast(msg){ var t = $('[data-toast]'); if (!t) return; t.textContent = msg; t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(function(){ t.classList.remove('on'); }, 2600); }
  L.toast = toast;

  function setCount(){ var n = cart.count(); $$('[data-count]').forEach(function(el){ el.textContent = n; el.classList.toggle('on', n > 0); }); }

  /* ---------- bag drawer ---------- */
  L.lineHTML = function(l, compact){
    var it = L.item(l.id), img = l.id === 'ritual' ? 'img/ritual_set.webp' : 'img/ps_' + l.id + '_front.webp';
    return '<div class="ln"><a class="ln-img" href="' + L.url(l.id) + '"><img src="' + img + '" alt=""></a><div class="ln-t"><a href="' + L.url(l.id) + '"><b>' + L.esc(it.short || it.name) + '</b></a><span>' + L.esc(it.size) + (l.id === 'ritual' ? '' : ', step ' + it.step) + '</span>' +
      (compact ? '<span>Quantity ' + l.q + '</span></div>' : '<div class="ln-c"><div class="qty" role="group" aria-label="Quantity"><button type="button" data-qty="' + l.id + '" data-d="-1" aria-label="One less">' + I.minus + '</button><output>' + l.q + '</output><button type="button" data-qty="' + l.id + '" data-d="1" aria-label="One more">' + I.plus + '</button></div><button class="ln-rm" type="button" data-rm="' + l.id + '">Remove</button></div></div>') +
      '<b class="ln-p">' + L.money(it.price * l.q) + '</b></div>';
  };
  L.shipBar = function(sub){
    var left = C.freeShipFrom - sub, pct = Math.min(100, sub / C.freeShipFrom * 100);
    return '<div class="shipbar"><p>' + (left > 0 ? 'Add ' + L.money(left) + ' more for free delivery.' : 'Your order ships free.') + '</p><i><b style="width:' + pct + '%"></b></i></div>';
  };
  L.upsell = function(){
    var lines = cart.lines(), ids = lines.map(function(l){ return l.id; });
    if (ids.indexOf('ritual') >= 0) return '';
    var missing = L.ORDER.filter(function(k){ return ids.indexOf(k) < 0; });
    if (!missing.length) return '';
    if (ids.length >= 2) return '<div class="ups"><p><b>Complete the ritual.</b> All four steps together for ' + L.money(L.RITUAL.price) + ' instead of ' + L.money(L.RITUAL.full) + '.</p><button class="btn sm ghost" type="button" data-addritual>Add the ritual</button></div>';
    var k = missing[0], p = P[k];
    return '<div class="ups"><img src="img/ps_' + k + '_front.webp" alt=""><p><b>Next in the ritual: ' + L.esc(p.short) + '</b> Step ' + p.step + ', ' + p.verb.toLowerCase() + '. ' + L.money(p.price) + '</p><button class="btn sm ghost" type="button" data-add="' + k + '">Add</button></div>';
  };
  function drawCart(){
    var b = $('[data-bagbody]'); if (!b) return;
    var lines = cart.lines(), sub = cart.subtotal();
    if (!lines.length) { b.innerHTML = '<div class="bag-empty"><p>Your bag is empty.</p><a class="btn" href="shop.html">Shop the range</a><a class="btn ghost" href="product.html?p=ritual">See the ritual</a></div>'; return; }
    b.innerHTML = L.shipBar(sub) + '<div class="lns">' + lines.map(function(l){ return L.lineHTML(l); }).join('') + '</div>' + L.upsell() +
      '<div class="bag-ft"><div class="row"><span>Subtotal</span><b>' + L.money(sub) + '</b></div><p class="fine">Delivery and taxes are worked out at checkout. Prices include GST.</p><a class="btn wide" href="checkout.html">Checkout</a><a class="lnk" href="cart.html">View bag</a></div>';
  }

  /* ---------- search ---------- */
  function search(q){
    var r = $('[data-qr]'); if (!r) return; q = (q || '').trim().toLowerCase();
    var hits = L.ORDER.map(function(k){ return P[k]; }).filter(function(p){
      if (!q) return true;
      return (p.name + ' ' + p.actives + ' ' + p.withs + ' ' + p.verb + ' ' + p.inci + ' ' + p.concern.join(' ')).toLowerCase().indexOf(q) >= 0;
    });
    if (!q || 'ritual set all four'.indexOf(q) >= 0) hits.push({id:'ritual', name:'The Ritual, all four steps', actives:'Save ' + L.money(L.RITUAL.full - L.RITUAL.price), price:L.RITUAL.price});
    r.innerHTML = hits.length ? hits.map(function(p){ return '<a href="' + L.url(p.id) + '"><img src="' + (p.id === 'ritual' ? 'img/ritual_set.webp' : 'img/ps_' + p.id + '_front.webp') + '" alt=""><span><b>' + L.esc(p.name) + '</b><i>' + L.esc(p.actives) + '</i></span><em>' + L.money(p.price) + '</em></a>'; }).join('') : '<p class="none">Nothing matches "' + L.esc(q) + '". Try neem, retinol or SPF.</p>';
  }
  document.addEventListener('input', function(e){ if (e.target.matches('[data-q]')) search(e.target.value); });

  /* ---------- footer ---------- */
  function footer(){
    var f = $('#ftr'); if (!f) return;
    f.innerHTML = '<footer class="ft"><div class="ft-top">' +
      '<div class="ft-news"><p class="deva">॥ ज्ञान विज्ञान निखारः ॥</p><h2>Letters from Lumiryaa</h2><p>New launches, restocks and how to use each step. No spam.</p>' +
        '<form class="news" data-news><label class="vh" for="fn-email">Email</label><input id="fn-email" type="email" required placeholder="Email address" autocomplete="email"><button class="btn" type="submit">Subscribe</button></form><p class="fine" data-newsmsg></p></div>' +
      '<nav class="ft-cols" aria-label="Footer">' +
        '<div><h3>Shop</h3>' + L.ORDER.map(function(k){ return '<a href="' + L.url(k) + '">' + L.esc(P[k].short) + '</a>'; }).join('') + '<a href="product.html?p=ritual">The Ritual</a><a href="shop.html">Shop all</a></div>' +
        '<div><h3>Lumiryaa</h3><a href="story.html">Our story</a><a href="founders.html">Founders</a><a href="journal.html">Journal</a><a href="ingredients.html">Ingredients</a><a href="contact.html">Contact us</a><a href="index.html#waitlist">Join the waitlist</a></div>' +
        '<div><h3>Help</h3><a href="track-order.html">Track your order</a><a href="shipping-policy.html">Shipping</a><a href="refund-policy.html">Returns and refunds</a><a href="help.html#faq">FAQ</a><a href="account.html">Account</a></div>' +
      '</nav></div>' +
      '<div class="ft-care"><p>Care: <a href="mailto:' + C.care.email + '">' + C.care.email + '</a>, <a href="tel:' + C.care.tel + '">' + C.care.phone + '</a></p><p class="pay">UPI, cards, net banking, wallets and cash on delivery</p></div>' +
      '<div class="ft-bot"><img src="img/wordmark-ivory.webp" alt="Lumiryaa" class="ft-word"><div class="ft-legal"><span>© 2026 ' + C.company + '</span><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="refund-policy.html">Refunds</a><a href="shipping-policy.html">Shipping policy</a><a href="cookie-policy.html">Cookies</a><a href="disclaimer.html">Disclaimer</a></div></div></footer>';
  }
  document.addEventListener('submit', function(e){
    var f = e.target; if (!f.matches('[data-news]')) return;
    e.preventDefault(); var em = f.querySelector('input').value.trim();
    var list = L.store.get('lum_news', []); if (list.indexOf(em) < 0) list.push(em); L.store.set('lum_news', list);
    var m = f.parentNode.querySelector('[data-newsmsg]'); if (m) m.textContent = 'Subscribed. Preview store: the address is kept in this browser until the mailing list is connected.';
    f.reset();
  });

  /* ---------- cookie notice: equal-weight choices ---------- */
  function cookies(){
    if (L.store.get('lum_cookie', null)) return;
    var c = document.createElement('div'); c.className = 'lum-cookie lum-ui'; c.setAttribute('role', 'region'); c.setAttribute('aria-label', 'Cookies');
    c.innerHTML = '<p>We use essential cookies to run the store, and optional ones only if you agree. <a href="cookie-policy.html">Cookie policy</a></p><div><button class="btn sm ghost" type="button" data-ck="essential">Essential only</button><button class="btn sm ghost" type="button" data-ck="all">Accept all</button></div>';
    document.body.appendChild(c);
    c.addEventListener('click', function(e){ var b = e.target.closest('[data-ck]'); if (!b) return; L.store.set('lum_cookie', b.dataset.ck); c.remove(); });
  }

  /* ---------- looping videos: smaller file on phones, play only on screen ---------- */
  var small = window.matchMedia('(max-width: 760px)').matches;
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  L.videos = function(root){
    var vids = $$('video[data-v]', root);
    if (!('IntersectionObserver' in window)) { vids.forEach(function(v){ v.src = 'vid/' + v.dataset.v + (small ? '_m' : '') + '.mp4'; }); return; }
    var io = new IntersectionObserver(function(es){
      es.forEach(function(e){
        var v = e.target;
        if (e.isIntersecting) {
          if (!v.getAttribute('src')) { v.src = 'vid/' + v.dataset.v + (small ? '_m' : '') + '.mp4'; v.load(); }
          if (!calm && !v.hasAttribute('data-once-done')) { var p = v.play(); if (p && p.catch) p.catch(function(){}); }
        } else if (!v.paused) v.pause();
      });
    }, {rootMargin:'200px 0px', threshold:0.01});
    vids.forEach(function(v){ v.muted = true; v.playsInline = true; io.observe(v); });
  };

  /* ---------- 3D spin viewer (drag to turn) ---------- */
  var spinMeta = null;
  function meta(){ if (!spinMeta) spinMeta = fetch('seq/spin.json').then(function(r){ return r.json(); }); return spinMeta; }
  L.spin = function(cv, key){
    var ctx = cv.getContext('2d'), frames = [], buf = null, m = null, f = 0, v = 0, drag = null, lastT = 0, raf = 0, ready = false, auto = true;
    meta().then(function(all){ m = all[key]; return fetch('seq/' + key + '.b.webp'); }).then(function(r){ return r.arrayBuffer(); }).then(function(ab){
      buf = ab; cv.width = m.w; cv.height = m.h; ready = true; draw(); loop();
    }).catch(function(){ cv.classList.add('err'); });
    function frameAt(i){
      i = ((i % m.n) + m.n) % m.n;
      if (frames[i]) return frames[i];
      var k = m.order.indexOf(i), blob = new Blob([buf.slice(m.off[k], m.off[k + 1])], {type:'image/webp'});
      frames[i] = 'loading';
      createImageBitmap(blob).then(function(b){ frames[i] = b; if (Math.round(f) % m.n === i || ((Math.round(f) % m.n) + m.n) % m.n === i) draw(); });
      return null;
    }
    function nearest(i){ for (var d = 0; d < m.n; d++) { var a = frameAt(i - d); if (a && a !== 'loading') return a; var b = frameAt(i + d); if (b && b !== 'loading') return b; } return null; }
    function draw(){ if (!ready) return; var i = ((Math.round(f) % m.n) + m.n) % m.n, b = frameAt(i); if (!b || b === 'loading') b = nearest(i); if (!b) return; ctx.clearRect(0, 0, cv.width, cv.height); ctx.drawImage(b, 0, 0, cv.width, cv.height); }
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

  /* ---------- product card ---------- */
  L.cardHTML = function(k, opts){
    opts = opts || {};
    if (k === 'ritual') return '<article class="card set" data-step="set"><a class="card-m" href="product.html?p=ritual"><span class="card-tag">Save ' + L.money(L.RITUAL.full - L.RITUAL.price) + '</span><img src="img/ritual_wide.webp" alt="All four Lumiryaa products" loading="lazy"></a>' +
      '<div class="card-t"><a href="product.html?p=ritual"><h3>The Ritual, all four steps</h3></a><b>' + L.money(L.RITUAL.price) + ' <s class="fine">' + L.money(L.RITUAL.full) + '</s></b></div><p class="card-a">Cleanse, treat, protect, repair</p><button class="btn" type="button" data-addritual>Add the ritual</button></article>';
    var p = P[k];
    return '<article class="card' + (opts.cur ? ' cur' : '') + '" data-step="' + p.verb.toLowerCase() + '" data-price="' + p.price + '" data-order="' + p.step + '">' +
      '<a class="card-m" href="' + L.url(k) + '"><span class="card-tag">Step ' + p.step + ', ' + p.verb.toLowerCase() + '</span><img src="img/ps_' + k + '_front.webp" alt="' + L.esc(p.name) + '" loading="lazy"><img class="alt" src="img/ps_' + k + '_q.webp" alt="" loading="lazy"><span class="card-q"><button class="btn wide" type="button" data-add="' + k + '">Quick add</button></span></a>' +
      '<div class="card-t"><a href="' + L.url(k) + '"><h3>' + L.esc(p.short) + '</h3></a><b>' + L.money(p.price) + '</b></div><p class="card-a">' + L.esc(p.actives) + ', ' + p.size + '</p>' +
      (opts.btn ? '<button class="btn ghost sm" type="button" data-add="' + k + '">Add to bag</button>' : '') + '</article>';
  };

  /* ---------- accordions ---------- */
  document.addEventListener('click', function(e){
    var b = e.target.closest('.acc > button'); if (!b) return;
    var a = b.parentNode, on = !a.classList.contains('on');
    a.classList.toggle('on', on); b.setAttribute('aria-expanded', on ? 'true' : 'false');
  });

  /* ---------- boot ---------- */
  overlays(); header(); footer(); render(); cookies(); L.videos(document);
  window.addEventListener('storage', function(e){ if (e.key === 'lum_cart') render(); });
})();
