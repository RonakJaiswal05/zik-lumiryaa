/* LUMIRYAA homepage (rebuilt 23 Dec 2026, afternoon). The banner is one H.264 film decoded by the graphics chip: one scroll plays
   paper to the peek, one more the tear, then the page scrolls as normal. Every other change is a class or a transform, so nothing
   repaints while it moves. Under it: the product films (no zoom and no light sweeping over them, the client's wish of 24 Dec 2026), the shelf (touch a pack), From leaf to
   lab, Skin up close. Runs once assets/lum-site.js has booted (cart, drawers, forms). Edit this file directly. */
(function(){
function film(){
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var narrow = window.matchMedia('(max-width: 820px)'), hover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  function clamp(x, a, b){ a = a === undefined ? 0 : a; b = b === undefined ? 1 : b; return x < a ? a : x > b ? b : x; }
  function ramp(p, a, b){ return clamp((p - a) / (b - a)); }
  function ease(t){ return t * t * (3 - 2 * t); }
  function $(id){ return document.getElementById(id); }
  function css(el, prop, val){ var k = '_c_' + prop; if (el[k] !== val) { el[k] = val; el.style[prop] = val; } }
  function all(sel, root){ return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  var VH = window.innerHeight, VW = window.innerWidth;

  /* ================= frames are asked for only while something moves ================= */
  var raf = 0, until = 0;
  function wake(ms){ until = Math.max(until, performance.now() + (ms || 0)); if (!raf) raf = requestAnimationFrame(frame); }

  /* ================= the banner ================= */
  var stage = $('stage'), fv = $('fv'), bv = $('bv'), bs = $('bs'), panel = $('fpanel');
  var FPS = 30, PEEK = +bv.getAttribute('data-peek') / FPS, END = (+bv.getAttribute('data-n') - 1) / FPS, LAST = 2, AT = [0, PEEK, END];
  var smallMq = window.matchMedia('(max-width:819px) and (max-aspect-ratio:145/100)'), small = smallMq.matches;
  var F = {st:0, play:null, busy:0, queue:0};
  function stills(){ return bs.getAttribute(small ? 'data-m' : 'data-d').split('|'); }
  function setClip(){ var u = bv.getAttribute(small ? 'data-m' : 'data-d'); if (bv.getAttribute('src') !== u) { bv.classList.remove('on'); bv.preload = 'auto'; bv.src = u; if (F.st) bv.currentTime = AT[F.st]; } }
  bv.addEventListener('loadeddata', function(){ bv.classList.add('on'); });
  // the film starts loading once the page has: it never competes with the first paint
  function startLoad(){ setClip(); stills().forEach(function(u){ var i = new Image(); i.src = u; }); }
  if (document.readyState === 'complete') startLoad(); else window.addEventListener('load', startLoad, {once:true});
  smallMq.addEventListener('change', function(){ small = smallMq.matches; setClip(); });

  function bannerLayout(){
    var cw = stage.clientWidth, ch = stage.clientHeight, stacked = cw / ch < 1.45, pf = 0;
    stage.classList.toggle('stacked', stacked);
    var iw = small ? 1080 : 1920, ih = 1080, bh = ch, c0 = small ? 0.583 : 0.5, c1 = small ? 0.423 : 0.41;
    if (stacked) {
      var need = 0;
      all('.peek, .thesis', stage).forEach(function(el){ need = Math.max(need, el.offsetHeight + (parseFloat(getComputedStyle(el).bottom) || 0)); });
      pf = clamp((need + 32) / ch, 0.28, 0.5); bh = Math.round(ch * (1 - pf));
      var fade = Math.round(ch * 0.18);
      panel.style.top = (bh - fade) + 'px'; panel.style.setProperty('--fade', fade + 'px');
    }
    var r = Math.max(cw / iw, bh / ih), w = iw * r, h = ih * r, x0, x1;
    if (stacked) { x0 = clamp(cw / 2 - c0 * w, cw - w, 0); x1 = clamp(cw / 2 - c1 * w, cw - w, 0); }
    else { x0 = (cw - w) * 0.5; x1 = cw - w; }
    fv.style.width = Math.ceil(w) + 'px'; fv.style.height = Math.ceil(h) + 'px'; fv.style.left = x0 + 'px'; fv.style.top = ((bh - h) * 0.42) + 'px';
    stage.style.setProperty('--sx', (x1 - x0) + 'px');
  }

  var ovs = all('.ov', stage).map(function(el){ return {el:el, s:+el.getAttribute('data-s')}; }), stepBtns = all('#steps button');
  function overlays(st){ ovs.forEach(function(o){ var on = o.s === st; o.el.classList.toggle('on', on); o.el.inert = !on; }); }
  function mark(st){ stage.setAttribute('data-st', st); stepBtns.forEach(function(el, i){ el.classList.toggle('on', i === st); if (i === st) el.setAttribute('aria-current', 'step'); else el.removeAttribute('aria-current'); }); }
  function go(b){
    b = clamp(b, 0, LAST);
    if (F.play || F.busy || b === F.st) return false;
    var a = F.st; F.st = b; overlays(-1); stage.classList.toggle('cut', b !== a + 1); mark(b);
    if (b === a + 1 && !reduce && bv.readyState > 2) {
      F.play = {b:b, from:AT[a], to:AT[b], last:-1, moved:performance.now(), shown:false};
      bv.playbackRate = 1; bs.classList.remove('on');
      var p = bv.play(); if (p && p.catch) p.catch(function(){ if (F.play) cut(b); });
      wake(400);
    } else cut(b);
    return true;
  }
  window.lumiryaaGo = go;
  // going back, a film that is not here yet, or reduced motion: the next shot fades in as a still, and the film is placed under it
  function cut(b){
    F.play = null; F.busy = 1; stage.classList.add('cut'); bv.pause();
    bs.src = stills()[b]; bs.classList.add('on');
    setTimeout(function(){
      overlays(b);
      if (bv.readyState > 0) bv.currentTime = AT[b];
      setTimeout(function(){ if (bv.readyState > 1) bs.classList.remove('on'); F.busy = 0; after(); }, 300);
    }, 520);
  }
  function after(){ if (F.queue) { var q = F.queue; F.queue = 0; if (atTop()) go(F.st + q); } }
  function tickBanner(now){
    var P = F.play; if (!P) return;
    wake(200);
    var t = bv.currentTime;
    if (t !== P.last) { P.last = t; P.moved = now; } else if (now - P.moved > 1600) { cut(P.b); return; }    // the network stalled: carry on without it
    if (!P.shown && (t - P.from) / (P.to - P.from) > 0.74) { P.shown = true; overlays(P.b); }
    if (t >= P.to - 0.02 || bv.ended) { bv.pause(); F.play = null; if (!P.shown) overlays(P.b); after(); }
  }

  /* ================= scrolling: the banner takes one gesture per shot; from there the browser scrolls ================= */
  function atTop(){ return window.scrollY <= 2; }
  function locked(){ return document.documentElement.classList.contains('lock'); }
  window.__lumLocked = locked;
  function filmTakes(dir){ return atTop() && (F.play !== null || F.busy === 1 || (dir > 0 ? F.st < LAST : F.st > 0)); }
  // scrolling again while a shot plays hurries it along, and plays the next one
  function step(dir){
    if (F.play) { if (dir > 0) { bv.playbackRate = 2.5; if (F.st < LAST) F.queue = 1; } return; }
    if (F.busy) { F.queue = dir; return; }
    go(F.st + dir);
  }
  // a wheel gesture belongs to the film or to the page for as long as it lasts, so its tail never spills into the other
  var WH = {last:0, t0:0, peak:0, mine:false};
  window.addEventListener('wheel', function(e){
    if (e.ctrlKey || locked()) return;
    var now = performance.now(), d = e.deltaY; if (e.deltaMode === 1) d *= 33; else if (e.deltaMode === 2) d *= VH;
    var ad = Math.abs(d), gap = now - WH.last, fresh = false; if (ad < 0.5) return; WH.last = now;
    if (gap > 180) { fresh = true; WH.t0 = now; WH.peak = ad; }
    else {
      if (now - WH.t0 > 260 && ad > 24 && ad > WH.peak * 1.6) { fresh = true; WH.t0 = now; }   // a clear surge on top of a fading glide
      WH.peak = Math.max(ad, WH.peak * 0.92);
    }
    var dir = d > 0 ? 1 : -1;
    if (fresh) { WH.mine = filmTakes(dir); if (WH.mine && ad >= 3) step(dir); }
    if (WH.mine || (atTop() && dir < 0)) e.preventDefault();
  }, {passive:false});
  var T = null;
  window.addEventListener('touchstart', function(e){ T = e.touches.length === 1 ? {y:e.touches[0].clientY, mine:null, used:false} : null; }, {passive:true});
  window.addEventListener('touchmove', function(e){
    if (!T || locked()) return;
    var dy = T.y - e.touches[0].clientY;
    if (T.mine === null) { if (Math.abs(dy) < 3) return; T.mine = filmTakes(dy > 0 ? 1 : -1); }
    if (!T.mine) return;
    if (e.cancelable) e.preventDefault();
    if (!T.used && Math.abs(dy) > 28) { T.used = true; step(dy > 0 ? 1 : -1); }
  }, {passive:false});
  window.addEventListener('keydown', function(e){
    if (locked() || e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || ((t === 'BUTTON' || t === 'A') && e.key === ' ')) return;
    var dir = ['ArrowDown','PageDown'].indexOf(e.key) > -1 || (e.key === ' ' && !e.shiftKey) ? 1 : ['ArrowUp','PageUp'].indexOf(e.key) > -1 || e.key === ' ' ? -1 : 0;
    if (!dir || !filmTakes(dir)) return;
    e.preventDefault(); if (!e.repeat) step(dir);
  });
  var pendingGo = -1;
  function toY(y){ window.scrollTo({top:y, behavior:reduce ? 'auto' : 'smooth'}); }
  function toTopThen(st){ if (atTop()) go(st); else { pendingGo = st; toY(0); } }
  document.addEventListener('click', function(e){
    var g = e.target.closest && e.target.closest('[data-go]');
    if (g) { e.preventDefault(); toTopThen(+g.getAttribute('data-go')); return; }
    var a = e.target.closest && e.target.closest('a[href^="#"], a[href^="/#"]'); if (!a) return;
    var id = a.getAttribute('href').replace(/^\/?#/, '');
    if (id === 'top') { e.preventDefault(); toTopThen(0); return; }
    var el = id && $(id); if (!el) return;
    e.preventDefault();
    var tall = el.offsetHeight > VH * 0.7; toY(el.getBoundingClientRect().top + window.scrollY - (tall ? 0 : 88));
    if (id === 'waitlist') setTimeout(function(){ var i = el.querySelector('input[type=text]'); if (i && hover) i.focus({preventScroll:true}); }, 900);
  });

  /* ================= header ================= */
  all('.logo img').forEach(function(i){ if (i.decode) i.decode().catch(function(){}); });
  var nav = $('nav'), navTone = 'paper', navSolid = false, navAway = false, lastSY = window.scrollY;
  function navUpdate(sy){
    var onPaper = F.st < 2 || (F.play && F.play.b === 2 && bv.currentTime < PEEK + 0.9);
    var tone = (sy < VH * 0.5 && onPaper) ? 'paper' : 'dark';
    if (tone !== navTone) { navTone = tone; nav.setAttribute('data-tone', tone); }
    var solid = sy > 8;                            // the moment the page moves, nothing shows through the bar
    if (solid !== navSolid) { navSolid = solid; nav.classList.toggle('solid', solid); }
    var dy = sy - lastSY, away = navAway; lastSY = sy;
    if (sy < VH * 0.8) away = false; else if (dy > 4) away = true; else if (dy < -4) away = false;
    if (away !== navAway) { navAway = away; nav.classList.toggle('away', away); }
  }

  /* ================= films in the page: loaded near the screen, playing only while they are the one on screen ================= */
  var vids = all('video[data-src]').map(function(v){ return {v:v, once:v.hasAttribute('data-once'), world:!!v.closest('.world')}; });
  function setSrc(o){ if (o.set) return; o.set = true; o.v.preload = 'auto'; o.v.src = (narrow.matches && o.v.getAttribute('data-src-m')) || o.v.getAttribute('data-src'); }
  if ('IntersectionObserver' in window && !reduce) {
    var near = new IntersectionObserver(function(es){ es.forEach(function(e){ if (e.isIntersecting) { near.unobserve(e.target); vids.forEach(function(o){ if (o.v === e.target) setSrc(o); }); } }); }, {rootMargin:'80% 0px'});
    vids.forEach(function(o){ if (!o.world) near.observe(o.v); });
  }

  // pictures are unpacked a screen before they are needed, so the first look at one never costs a frame
  if ('IntersectionObserver' in window) {
    var warm = new IntersectionObserver(function(es){ es.forEach(function(e){ if (!e.isIntersecting) return; warm.unobserve(e.target); all('img', e.target).forEach(function(i, n){ i.loading = 'eager'; setTimeout(function(){ if (i.decode) i.decode().catch(function(){}); }, n * 60); }); }); }, {rootMargin:'140% 0px'});
    all('.worlds, .shelf, .setb').forEach(function(el){ warm.observe(el); });
  }

  /* ================= the product films: up from dark, then the picture stays still ================= */
  var wSec = $('products'), wTop = 0, wH = 0, wk = -1;
  var W = all('#products .world').map(function(el){
    var v = el.querySelector('video');
    return {el:el, dark:el.querySelector('.wdark'), v:v, o:vids.filter(function(o){ return o.v === v; })[0], d:0.92};
  });
  var wDots = all('#wdots button');
  function wPlay(i, on){
    var w = W[i]; if (!w || !w.v || reduce) return;
    if (on) { setSrc(w.o); var p = w.v.play(); if (p && p.catch) p.catch(function(){}); } else if (!w.v.paused) w.v.pause();
  }
  function wShow(k){
    if (wk >= 0) { W[wk].el.classList.remove('on'); W[wk].el.inert = true; (function(i){ setTimeout(function(){ if (i !== wk) wPlay(i, false); }, 700); })(wk); }
    wk = k; if (k < 0) return;
    W[k].el.classList.add('on'); W[k].el.inert = false; if (k > 0) W[k].d = Math.max(W[k].d, 0.7);
    wPlay(k, true); if (W[k + 1] && W[k + 1].o) setSrc(W[k + 1].o);
    wDots.forEach(function(el, i){ el.classList.toggle('on', i === k); if (i === k) el.setAttribute('aria-current', 'true'); else el.removeAttribute('aria-current'); });
  }
  W.forEach(function(w){ w.el.inert = true; });
  wDots.forEach(function(el, i){ el.addEventListener('click', function(){ toY(wTop + (wH - VH) / W.length * (i + 0.45)); }); });
  function renderWorlds(sy){
    if (!wSec || !W.length) return;
    var top = wTop - sy, n = W.length;
    if (top > VH * 1.4 || top + wH < -40) { if (wk >= 0) { wPlay(wk, false); W[wk].el.classList.remove('on'); W[wk].el.inert = true; wk = -1; } return; }
    var p = clamp(-top / ((wH - VH) / n), 0, n - 0.0001), k = Math.floor(p), q = p - k, enter = clamp((VH - top) / VH);
    if (k !== wk) wShow(k);
    var w = W[k], td = k === 0 ? 0.92 * (1 - ease(ramp(enter, 0.3, 0.98))) : 0;
    var on1 = q > 0.03 || (k === 0 && enter > 0.97), on2 = q > 0.14;
    w.el.classList.toggle('d1', on1); w.el.classList.toggle('d2', on2);
    // a wheel moves in jumps; the dark lifts smoothly
    w.d += (td - w.d) * (reduce ? 1 : 0.1);
    css(w.dark, 'opacity', w.d.toFixed(3));
    if (Math.abs(td - w.d) > 0.003) wake(120);
  }

  /* ================= the shelf ================= */
  var shelf = $('shelf'), scene = $('shelfScene'), spot = $('spot'), foot = $('sfoot'), sps = all('.sp', shelf), shelfW = 0;
  function layoutShelf(){
    var vw = shelf.clientWidth, vh = shelf.clientHeight, ar = 1536 / 1024, w = Math.max(vw, vh * ar);
    if (vw < 820 && vw < vh) w = vw / 0.74;
    var h = w / ar; shelfW = w;
    scene.style.width = w + 'px'; scene.style.height = h + 'px'; scene.style.left = ((vw - w) / 2) + 'px'; scene.style.top = ((vh - h) * 0.55) + 'px';
  }
  if ('IntersectionObserver' in window) {
    var so = new IntersectionObserver(function(es){ if (es[0].isIntersecting) { so.disconnect(); shelf.classList.add('show'); setTimeout(function(){ shelf.classList.add('set'); }, 1500); } }, {threshold:0.3});
    so.observe(shelf);
  } else shelf.classList.add('show', 'set');
  function footPart(n){ return foot && foot.querySelector('[data-f="' + n + '"]'); }
  var ritual = foot && {name:footPart('name').textContent, sub:footPart('sub').textContent, price:footPart('price').textContent};
  function pick(el){
    shelf.classList.toggle('pick', !!el); sps.forEach(function(x){ x.classList.toggle('pickd', x === el); });
    if (el) spot.style.transform = 'translate3d(' + parseFloat(getComputedStyle(el).left).toFixed(1) + 'px,0,0)';
    if (!foot) return;
    var d = el ? {name:el.getAttribute('data-name'), sub:el.getAttribute('data-sub'), price:el.getAttribute('data-price')} : ritual;
    footPart('name').textContent = d.name; footPart('sub').textContent = d.sub; footPart('price').textContent = d.price;
    footPart('add').setAttribute('data-add', el ? el.getAttribute('data-k') : 'ritual'); footPart('all').hidden = !el;
  }
  sps.forEach(function(el){
    if (hover) { el.addEventListener('mouseenter', function(){ pick(el); }); el.addEventListener('focus', function(){ pick(el); }); }
    // a finger picks first and opens on the second touch; a mouse has already picked by pointing
    el.addEventListener('click', function(e){ if (!hover && foot && !el.classList.contains('pickd') && el.tagName === 'A') { e.preventDefault(); pick(el); } });
  });
  if (hover) scene.addEventListener('mouseleave', function(){ if (!foot) pick(null); });
  if (foot) footPart('all').addEventListener('click', function(){ pick(null); });

  /* ================= from leaf to lab: the pair on screen follows the scroll, its film plays from the plant to the lab ================= */
  var labSec = $('ingredients'), labTop = 0, labH = 0, labK = -1;
  var pairs = all('.lpair').map(function(el){ var v = el.querySelector('video'); return {el:el, v:v, o:vids.filter(function(o){ return o.v === v; })[0]}; });
  var lstepEls = all('#lsteps i');
  function settle(p){ p.el.classList.add('done'); }
  pairs.forEach(function(p){ if (!p.v) return; p.v.addEventListener('timeupdate', function(){ if (p.v.duration && p.v.currentTime > p.v.duration * 0.8) settle(p); }); p.v.addEventListener('error', function(){ settle(p); }); });
  function labShow(k){
    var fwd = k > labK; labK = k;
    pairs.forEach(function(p, i){
      var on = i === k; p.el.classList.toggle('on', on); p.el.inert = !on;
      if (!p.v) { if (on) settle(p); return; }
      if (!on) { p.v.pause(); return; }
      if (reduce || !fwd || !p.o.set) { if (p.o.set && !reduce && p.v.duration) p.v.currentTime = p.v.duration - 0.05; settle(p); if (!reduce) setSrc(p.o); return; }
      p.el.classList.remove('done'); p.v.currentTime = 0;
      var pr = p.v.play(); if (pr && pr.catch) pr.catch(function(){ settle(p); });
    });
    lstepEls.forEach(function(el, i){ el.classList.toggle('on', i === k); });
  }
  function renderLab(sy){
    if (!labSec || !pairs.length) return;
    var top = labTop - sy; if (top > VH * 0.6 || top + labH < 0) return;
    var n = pairs.length, k = clamp(Math.floor(-top / Math.max(1, labH - VH) * n), 0, n - 1);
    if (k !== labK) labShow(k);
  }

  // skin, up close: each new picture slides in from the left behind a brass edge (transforms only, nothing repaints)
  var skin = $('skin'), sedge = $('sedge'), sLayers = all('#skin .slayer'), sImgs = sLayers.map(function(l){ return l.querySelector('img'); }), sItems = all('#skin .sitem');
  var skinTop = 0, skinH = 0, sfW = 0, skinActive = -1;
  function skinMark(active){
    if (active === skinActive) return; skinActive = active;
    sItems.forEach(function(it, i){ it.classList.toggle('on', i === active); it.setAttribute('aria-pressed', i === active); it.querySelector('i').style.transform = narrow.matches ? '' : 'scaleY(' + (i <= active ? 1 : 0) + ')'; });
  }
  var sFrame = sLayers.length ? sLayers[0].parentNode : null;
  // a phone swipes the three pictures; the names above follow, and jump when they are touched
  if (sFrame) sFrame.addEventListener('scroll', function(){ if (narrow.matches) skinMark(clamp(Math.round(sFrame.scrollLeft / (sLayers[1].offsetLeft - sLayers[0].offsetLeft)), 0, 2)); }, {passive:true});
  sItems.forEach(function(it, i){ it.addEventListener('click', function(){
    if (narrow.matches) sFrame.scrollTo({left:sLayers[i].offsetLeft - sLayers[0].offsetLeft, behavior:reduce ? 'auto' : 'smooth'});
    else toY(skinTop + (skinH - VH) * [0.02, 0.52, 1][i]);
  }); });
  function renderSkin(sy){
    if (!skin || !sLayers.length) return;
    if (narrow.matches) { if (skinActive < 0) { skinMark(0); sLayers.concat(sImgs).forEach(function(el){ css(el, 'transform', ''); }); } return; }
    var top = skinTop - sy; if (top >= VH || top + skinH <= 0) return;
    var q = clamp(-top / (skinH - VH));
    var w = [1, ease(ramp(q, 0.04, 0.5)), ease(ramp(q, 0.54, 1))];
    for (var i = 0; i < 3; i++) {
      var hide = (1 - w[i]) * 100;
      if (i) css(sLayers[i], 'transform', 'translate3d(' + (-hide).toFixed(3) + '%,0,0)');
      css(sImgs[i], 'transform', 'translate3d(' + hide.toFixed(3) + '%,0,0)');
    }
    var edge = (w[1] > 0 && w[1] < 1) ? w[1] : (w[2] > 0 && w[2] < 1) ? w[2] : -1;
    css(sedge, 'opacity', edge < 0 ? '0' : '1');
    if (edge >= 0) css(sedge, 'transform', 'translate3d(' + (edge * sfW).toFixed(1) + 'px,0,0)');
    var active = q < 0.27 ? 0 : q < 0.77 ? 1 : 2;
    skinMark(active);
  }

  function layout(){
    VH = window.innerHeight; VW = window.innerWidth;
    bannerLayout(); layoutShelf();
    if (wSec) { wTop = wSec.offsetTop; wH = wSec.offsetHeight; }
    if (labSec) { labTop = labSec.offsetTop; labH = labSec.offsetHeight; }
    if (skin) { skinTop = skin.offsetTop; skinH = skin.offsetHeight; sfW = sLayers.length ? sLayers[0].parentNode.clientWidth : 0; }
    wake(100);
  }
  var relayout = 0;
  function queueLayout(){ if (!relayout) relayout = requestAnimationFrame(function(){ relayout = 0; layout(); }); }
  window.addEventListener('resize', queueLayout);
  window.addEventListener('load', queueLayout);
  if (window.ResizeObserver) new ResizeObserver(queueLayout).observe(document.body);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(queueLayout);

  function frame(now){
    raf = 0;
    var sy = window.scrollY;
    // arriving part-way down the page, or leaving the banner by the scrollbar: her standing there is what waits above
    if (sy > VH * 0.5 && F.st !== LAST && !F.play && !F.busy && pendingGo < 0) { F.st = LAST; stage.classList.add('cut'); mark(LAST); overlays(LAST); if (bv.readyState > 0) bv.currentTime = END; else { bs.src = stills()[LAST]; bs.classList.add('on'); } }
    if (pendingGo >= 0 && atTop()) { var g = pendingGo; pendingGo = -1; go(g); }
    tickBanner(now); navUpdate(sy); renderWorlds(sy); renderLab(sy); renderSkin(sy);
    if (now < until && !raf) raf = requestAnimationFrame(frame);
  }
  window.addEventListener('scroll', function(){ wake(160); }, {passive:true});
  window.addEventListener('wheel', function(){ if (!atTop()) pendingGo = -1; }, {passive:true});
  document.addEventListener('visibilitychange', function(){ if (wk >= 0) wPlay(wk, !document.hidden); });
  layout(); overlays(0); mark(0); wake(300);
}
var L = window.LUM = window.LUM || {};
if (L.addFlow) film(); else (L.ready = L.ready || []).push(film);
})();
