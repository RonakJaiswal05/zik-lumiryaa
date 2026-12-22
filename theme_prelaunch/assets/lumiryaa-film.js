/* LUMIRYAA homepage film: paper, tear, four product worlds, the ritual shelf, From leaf to lab, the family album,
   Skin up close and the waitlist. Ported from the approved prototype (home.src.html) by setup/build_home.py;
   rebuild rather than editing by hand. Runs once assets/lum-site.js has booted (cart, drawers, forms). */
(function(){
function film(){
  var SEQ = window.LUM_SEQ, LA = LUM.A, LF = LUM.F;
  // prototype paths -> Shopify: img/ = theme assets, vid/ = films in Files, seq/*.webp = frame bundles in Files (.lfr, byte-exact)
  function U(p){
    if (!p) return p;
    if (p.indexOf('img/') === 0) return LA + p.slice(4);
    if (p.indexOf('vid/') === 0) return LF + p.slice(4);
    if (p.indexOf('seq/') === 0) return LF + p.slice(4).replace(/\.webp$/, '.lfr');
    return p;
  }
  function productUrl(k){ var it = k === 'ritual' ? LUM.RITUAL : LUM.PRODUCTS[k]; return (it && it.url) || LUM.R.shop; }
  // From leaf to lab bundles are large: fetch them once the visitor reaches the products, scrolls, or the lab comes into view
  var labGate = {open:false, wait:-1};
  function openLabs(){ if (labGate.open) return; labGate.open = true; if (labGate.wait >= 0) { var w = labGate.wait; labGate.wait = -1; load(w); } }
  window.addEventListener('scroll', function onS(){ if (window.scrollY > window.innerHeight * 0.3) { window.removeEventListener('scroll', onS); openLabs(); } }, {passive:true});
  // rootMargin -1px: the lab starts exactly one screen down, and an element touching the edge counts as intersecting
  (function(){ var el = document.getElementById('ingredients'); if (!el || !('IntersectionObserver' in window)) return; var io = new IntersectionObserver(function(es){ if (es[0].isIntersecting) { io.disconnect(); openLabs(); } }, {rootMargin:'0px 0px -1px 0px'}); io.observe(el); })();
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var narrow = window.matchMedia('(max-width: 820px)');
  function clamp(x, a, b){ a = a === undefined ? 0 : a; b = b === undefined ? 1 : b; return x < a ? a : x > b ? b : x; }
  function ramp(p, a, b){ return clamp((p - a) / (b - a)); }
  function ease(t){ return t * t * (3 - 2 * t); }
  function easeOut(t){ return 1 - Math.pow(1 - t, 3); }
  // monotone cubic through keypoints, flat at both ends: a smooth speed ramp for the opening film
  function ramp3(xs, ys){
    var n = xs.length, d = [], m = [], i;
    for (i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
    m[0] = 0; m[n - 1] = 0;
    for (i = 1; i < n - 1; i++) {
      if (d[i - 1] * d[i] <= 0) { m[i] = 0; continue; }
      var h0 = xs[i] - xs[i - 1], h1 = xs[i + 1] - xs[i], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0;
      m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
    }
    return function(x){
      x = clamp(x, xs[0], xs[n - 1]);
      for (var k = 0; k < n - 2 && x > xs[k + 1]; k++);
      var h = xs[k + 1] - xs[k], t = (x - xs[k]) / h, t2 = t * t, t3 = t2 * t;
      return (2 * t3 - 3 * t2 + 1) * ys[k] + (t3 - 2 * t2 + t) * h * m[k] + (-2 * t3 + 3 * t2) * ys[k + 1] + (t3 - t2) * h * m[k + 1];
    };
  }
  function easeInOut(t){ return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function $(id){ return document.getElementById(id); }
  function css(el, prop, val){ var k = '_c_' + prop; if (el[k] !== val) { el[k] = val; el.style[prop] = val; } }
  function all(sel, root){ return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  /* ================= frames ================= */
  var scenes = [
    {id:'opening', file:'seq/opening5.frames.webp', poster:(SEQ.opening && SEQ.opening.poster) || 'img/poster_tear_1.webp'},
    {id:'cleanser', file:'seq/cleanser.world.webp', poster:'img/poster_cleanser_1.webp'},
    {id:'serum', file:'seq/serum.world.webp', poster:'img/poster_serum_1.webp'},
    {id:'sunscreen', file:'seq/sunscreen.world.webp', poster:'img/poster_sunscreen_1.webp'},
    {id:'nightcream', file:'seq/nightcream.world.webp', poster:'img/poster_nightcream_1.webp'}
  ];
  // a world with a loop is one seamless 360-degree turn of the product; its frames wrap around
  scenes.forEach(function(s){ var d = SEQ[s.id]; if (d && d.loop) { s.file = 'seq/' + s.id + '.loop.webp'; if (d.poster) s.poster = d.poster; if (d.video) s.vsrc = (window.innerWidth < 820 && d.video_m) ? d.video_m : d.video; s.still = !!d.still; } });
  // pre-launch: a product's world stays dark, and is never fetched, until the product is revealed (window.LUM_PL, from the layout)
  var PL_LIT = (window.LUM_PL && window.LUM_PL.lit) || ['cleanser','serum','spf','night'];
  var PL_KEY = {cleanser:'cleanser', serum:'serum', sunscreen:'spf', nightcream:'night', p_cleanser:'cleanser', p_serum:'serum', p_sunscreen:'spf', p_nightcream:'night'};
  function plLit(id){ return !PL_KEY[id] || PL_LIT.indexOf(PL_KEY[id]) > -1; }
  function plState(st){ return st < 3 || st > 6 || plLit(['cleanser','serum','sunscreen','nightcream'][st - 3]); }
  function plGap(a, b){ for (var s2 = a + 1; s2 < b; s2++) if (plState(s2)) return false; return true; }
  scenes.forEach(function(s){ if (!plLit(s.id)) { s.poster = null; s.vsrc = null; s.still = true; s.dark = true; } });
  var LAB_IDS = ['lab1','lab2','lab3','lab4'], ORB_IDS = ['orb1','orb2','orb3','orb4'];
  var SMALL = window.innerWidth < 820;
  // phones: the opening film at 1280 x 720, decoded as it is, so a phone holds a third of the memory (setup/apply_opening4.py)
  if (SMALL && SEQ.opening && SEQ.opening.moff) { SEQ.opening.off = SEQ.opening.moff; scenes[0].file = 'seq/opening5.m.frames.webp'; scenes[0].mob = true; }
  LAB_IDS.concat(ORB_IDS).forEach(function(id){ var d = SEQ[id]; if (!d) return; var f = 'seq/' + id + (d.hd ? '.hd.webp' : '.webp'); if (SMALL && d.moff) { d.off = d.moff; f = 'seq/' + id + '.m.webp'; } scenes.push({id:id, file:f, poster:d.poster || null}); });
  // each world's product is its own layer: a transparent turntable that only turns when it is held
  var PROD_IDS = ['p_cleanser','p_serum','p_sunscreen','p_nightcream'];
  var PROD_PZ = {3:'cleanser', 4:'serum', 5:'sunscreen', 6:'night'};
  var PROD_K = {p_cleanser:0.6, p_serum:0.54, p_sunscreen:0.6, p_nightcream:0.36};   // pack height, as a share of the screen
  var PROD_DIR = {p_cleanser:1, p_serum:1, p_sunscreen:1, p_nightcream:1};          // drag right turns the front to the right
  // each world's light falls on its product: a faint wash of the world's colour over the cut-out
  var PROD_TINT = {};
  PROD_IDS.forEach(function(id){ if (SEQ[id] && plLit(id)) scenes.push({id:id, file:SEQ[id].file || ('seq/' + id + '.webp'), poster:'img/' + id + '_front.webp'}); });
  function sceneIndex(id){ for (var i = 0; i < scenes.length; i++) if (scenes[i].id === id) return i; return -1; }
  var totalBytes = 0, dirty = true;
  scenes.forEach(function(s){
    var d = SEQ[s.id];
    s.file = U(s.file); s.poster = U(s.poster); s.vsrc = U(s.vsrc);
    s.n = d.n; s.off = d.off; s.total = d.off[d.off.length - 1];
    s.pos = new Int32Array(d.n); d.order.forEach(function(fr, k){ s.pos[fr] = k; });
    s.buf = null; s.received = 0;
    if (s.poster) { s.img = new Image(); s.img.onload = function(){ dirty = true; }; s.img.src = s.poster; } else s.img = null;
    s.center = d.center || 0; s.loop = !!d.loop; s.lab = s.id.indexOf('lab') === 0;
    s.alpha = !!d.alpha; s.w = d.w; s.h = d.h; s.bbox = d.bbox; s.fps = d.fps || 14; s.shadow = !!d.shadow;
    if (s.vsrc) {   // a world's background is a seamless video loop
      var v = document.createElement('video');
      v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', '');
      v.preload = s.id === 'cleanser' ? 'auto' : 'none';   // the first world loads now; the other three once the visitor reaches the products (warmWorlds)
      v.addEventListener('loadeddata', function(){ dirty = true; });
      v.src = s.vsrc; s.video = v;
    }
    if (!s.dark) totalBytes += s.total;
  });
  var PEEK = SEQ.opening.peek || 210, OPEN_START = SEQ.opening.start || 0, OPEN_END = scenes[0].n - 1, W_START = 12, W_STOP = 132;

  var loadEl = $('load'), bar = $('loadbar'), gotBytes = 0;
  var barShown = -1;
  function push(s, chunk){
    var room = Math.min(chunk.length, s.total - s.received);
    if (room > 0) { s.buf.set(chunk.subarray(0, room), s.received); s.received += room; gotBytes += room; }
    var pct = Math.round(1000 * gotBytes / totalBytes) / 1000;
    if (pct !== barShown) { barShown = pct; bar.style.transform = 'scaleX(' + pct + ')'; }
  }
  var ORDER = [0];
  [1, 2, 3, 4].forEach(function(w, k){ var pi = sceneIndex(PROD_IDS[k]); if (pi >= 0) ORDER.push(pi); ORDER.push(w); });
  scenes.forEach(function(s, i){ if (ORDER.indexOf(i) < 0) ORDER.push(i); });
  function load(i){
    if (i >= ORDER.length) { loadEl.style.opacity = '0'; return; }
    var s = scenes[ORDER[i]];
    if (s.lab && !labGate.open) { labGate.wait = i; loadEl.style.opacity = '0'; return; }
    if (s.video || s.still) { load(i + 1); return; }
    fetch(s.file).then(function(r){
      if (!r.ok) throw new Error('HTTP ' + r.status);
      s.buf = new Uint8Array(s.total);
      if (r.body && r.body.getReader) {
        var rd = r.body.getReader();
        return (function pump(){ return rd.read().then(function(x){ if (x.done) return; push(s, x.value); return pump(); }); })();
      }
      return r.arrayBuffer().then(function(ab){ push(s, new Uint8Array(ab)); });
    }).catch(function(){ s.failed = true; }).then(function(){ load(i + 1); });
  }
  // the film's own bundle starts once the page has loaded, so it never competes with the first paint
  if (document.readyState === 'complete') load(0); else window.addEventListener('load', function(){ load(0); }, {once:true});
  function avail(s, fr){ return s.buf !== null && s.off[s.pos[fr] + 1] <= s.received; }
  function nearestAvail(s, fr){
    if (avail(s, fr)) return fr;
    for (var d = 1; d < s.n; d++) {
      if (fr - d >= 0 && avail(s, fr - d)) return fr - d;
      if (fr + d < s.n && avail(s, fr + d)) return fr + d;
    }
    return -1;
  }
  var cache = new Map(), pending = new Set(), inflight = 0, MAX = SMALL ? 28 : 64, INFLIGHT = SMALL ? 4 : 6, DEC = {film:1920, lab:SMALL ? 1280 : 1920};
  var STATS = /[?&]stats/.test(location.search) ? (window.__lumStats = {exact:0, near:0, none:0}) : null;
  function key(si, fr){ return si * 10000 + fr; }
  function touch(si, fr){ var k = key(si, fr), b = cache.get(k); if (b) { cache.delete(k); cache.set(k, b); } return b; }
  function request(si, fr){
    var s = scenes[si]; fr = Math.round(fr);
    if (s.loop) fr = ((fr % s.n) + s.n) % s.n; else if (fr < 0 || fr >= s.n) return;
    fr = nearestAvail(s, fr); if (fr < 0) return;
    var k = key(si, fr);
    if (cache.has(k)) { touch(si, fr); return; }      // still wanted: keep it from being the next one dropped
    if (pending.has(k) || inflight >= INFLIGHT) return;
    var a = s.off[s.pos[fr]], b = s.off[s.pos[fr] + 1];
    pending.add(k); inflight++;
    var dw = s.lab ? DEC.lab : DEC.film;
    // the lab footage (1600 or 1100 px) is decoded at its own size: Chrome resizes an ImageBitmap on the main thread
    // (about 50 ms a frame here), while the canvas enlarges it on the GPU for free
    var opts = s.alpha ? {premultiplyAlpha:'premultiply'} : (s.lab || s.mob) ? {} : {resizeWidth:dw, resizeHeight:Math.round(dw * 9 / 16), resizeQuality:'high'};
    createImageBitmap(new Blob([s.buf.subarray(a, b)], {type:'image/webp'}), opts).then(function(bmp){
      cache.set(k, bmp);
      while (cache.size > MAX) { var old = cache.keys().next().value; var ob = cache.get(old); cache.delete(old); if (ob.close) ob.close(); }
      dirty = true;
    }).catch(function(){}).then(function(){ pending.delete(k); inflight--; });
  }
  function want(si, from, to, every){
    var dir = to >= from ? 1 : -1, step = dir * Math.max(1, Math.round(every || 1));
    for (var f = Math.round(from); dir > 0 ? f <= to : f >= to; f += step) request(si, f);
  }
  // during playback: decode only the frames that will actually be shown, nearest first, about 400 ms ahead
  function ahead(si, f, df){
    var r = Math.abs(df), dir = df < 0 ? -1 : 1;
    want(si, f, f + dir * Math.max(14, r * 26), Math.max(1, Math.floor(r)));
  }
  function nearestBmp(si, fr){
    var b = touch(si, fr); if (b) return b;
    for (var d = 1; d < 40; d++) { b = cache.get(key(si, fr - d)) || cache.get(key(si, fr + d)); if (b) return b; }
    return null;
  }

  var stage = $('stage'), cv = $('cv'), ctx = cv.getContext('2d', {alpha:false});
  var lcv = $('lcv'), lctx = lcv.getContext('2d', {alpha:false});
  var C = {cv:cv, ctx:ctx};   // the canvas being drawn on
  function cover(img, scale){
    var iw = img.videoWidth || img.width || img.naturalWidth, ih = img.videoHeight || img.height || img.naturalHeight;
    var cw = C.cv.width, ch = C.cv.height, r = Math.max(cw / iw, ch / ih) * scale;
    var w = iw * r, h = ih * r;
    C.ctx.drawImage(img, (cw - w) / 2, (ch - h) * 0.42, w, h);
  }
  // the opening film fits the screen (setup/apply_opening4.py): on screens at least 1.45:1 the text sits on the paper right of the
  // tear and the picture slides left as the tear opens; on narrower screens the picture sits above a panel in the colour of its
  // own bottom edge, and the text sits in that panel, never over her
  var FL = {stacked:false, pf:0}, edgeMemo = new WeakMap(), ec = document.createElement('canvas'), ectx;
  ec.width = ec.height = 1; ectx = ec.getContext('2d', {willReadFrequently:true});
  function filmLayout(){
    var w = window.innerWidth, h = window.innerHeight, st = $('stage');
    FL.stacked = w / h < 1.45; FL.pf = 0;
    st.classList.toggle('stacked', FL.stacked);
    if (!FL.stacked) return;
    var need = 0;
    all('#stage .peek, #stage .thesis').forEach(function(el){ need = Math.max(need, el.offsetHeight + (parseFloat(getComputedStyle(el).bottom) || 0)); });
    FL.pf = clamp((need + 32) / h, 0.28, 0.5);
  }
  function edgeColour(img, sx, sw, ih){
    var c = edgeMemo.get(img);
    if (!c) {
      try { ectx.clearRect(0, 0, 1, 1); ectx.drawImage(img, sx, ih * 0.88, sw, ih * 0.12, 0, 0, 1, 1); var d = ectx.getImageData(0, 0, 1, 1).data; c = d[0] + ',' + d[1] + ',' + d[2]; }
      catch (e) { c = '230,217,198'; }
      edgeMemo.set(img, c);
    }
    return c;
  }
  var PC = null, PCt = 0;
  function panelColour(c){
    var v = c.split(',').map(Number), now = performance.now(), k = PC ? Math.min(1, (now - PCt) / 160) : 1;
    PC = PC ? PC.map(function(p, i){ return p + (v[i] - p) * k; }) : v; PCt = now;
    return PC.map(Math.round).join(',');
  }
  function coverFilm(img, scale, f){
    var iw = img.videoWidth || img.width || img.naturalWidth, ih = img.videoHeight || img.height || img.naturalHeight;
    var cw = C.cv.width, ch = C.cv.height, open = ease(clamp((f - OPEN_START) / Math.max(1, PEEK - OPEN_START)));
    if (!FL.stacked) {
      var r = Math.max(cw / iw, ch / ih) * scale, w = iw * r, h = ih * r;
      C.ctx.drawImage(img, (cw - w) * (0.5 + 0.5 * open), (ch - h) * 0.42, w, h);
      return;
    }
    var bh = Math.round(ch * (1 - FL.pf)), r2 = Math.max(cw / iw, bh / ih) * scale, w2 = iw * r2, h2 = ih * r2;
    var x = clamp(cw / 2 - (0.5 - 0.09 * open) * w2, cw - w2, 0), y = (bh - h2) * 0.42;
    C.ctx.drawImage(img, x, y, w2, h2);
    var c = panelColour(edgeColour(img, -x / r2, cw / r2, ih)), fade = Math.round(ch * 0.1), g = C.ctx.createLinearGradient(0, bh - fade, 0, bh);
    g.addColorStop(0, 'rgba(' + c + ',0)'); g.addColorStop(1, 'rgba(' + c + ',1)');
    C.ctx.fillStyle = g; C.ctx.fillRect(0, bh - fade, cw, fade);
    C.ctx.fillStyle = 'rgb(' + c + ')'; C.ctx.fillRect(0, bh, cw, ch - bh);
  }
  function drawScene(si, f, alpha, scale){
    var s = scenes[si], L = s.n, wrap = s.loop;
    var cov = si === 0 ? function(im, sc){ coverFilm(im, sc, f); } : cover;   // the opening film fits the screen
    if (s.video) {
      var src = s.video.readyState >= 2 ? s.video : (s.img && s.img.complete && s.img.naturalWidth ? s.img : null);
      if (src) { C.ctx.globalAlpha = alpha; cov(src, scale); }
      return;
    }
    f = wrap ? ((f % L) + L) % L : clamp(f, 0, L - 1);
    var i0 = Math.floor(f), lo = -1, hi = -1, dl = 0, dh = 0, k, j;
    for (k = 0; k <= 12; k++) { j = i0 - k; if (wrap) j = (j + L) % L; else if (j < 0) break; if (cache.has(key(si, j))) { lo = j; dl = k; break; } }
    for (k = (f > i0 ? 1 : 0); k <= 13; k++) { j = i0 + k; if (wrap) j = j % L; else if (j >= L) break; if (cache.has(key(si, j))) { hi = j; dh = k; break; } }
    if (STATS) STATS[lo === i0 ? 'exact' : (lo >= 0 || hi >= 0) ? 'near' : 'none']++;
    if (lo < 0 && hi < 0) {
      var nb = nearestBmp(si, i0) || (s.img && s.img.complete && s.img.naturalWidth ? s.img : null);
      if (nb) { C.ctx.globalAlpha = alpha; cov(nb, scale); }
      return;
    }
    if (lo < 0 || hi < 0 || hi === lo) { var only = touch(si, lo >= 0 ? lo : hi); C.ctx.globalAlpha = alpha; cov(only, scale); return; }
    var b0 = touch(si, lo), b1 = touch(si, hi), t = (f - (i0 - dl)) / (dl + dh);
    C.ctx.globalAlpha = alpha; cov(b0, scale);
    if (t > 0.02) { C.ctx.globalAlpha = alpha * t; cov(b1, scale); }
  }

  /* ================= the film: eight states, one scroll each ================= */
  var LAST = 7;
  var F = {state:0, tr:null, endAt:0, since:[0,0,0,0,0,0,0,0]};
  function worldOf(st){ return st - 2; }           // states 3..6 are scenes 1..4
  var WL = {phase:[0,0,0,0,0,0,0,0]};
  function isLoopState(st){ return st >= 3 && st <= 6 && scenes[worldOf(st)].loop; }
  function vAuto(st){ return scenes[worldOf(st)].fps / 1000; }          // the world plays at its own pace, frames per ms
  function enterWorld(st){
    if (st >= 3 && st <= 6) {
      WL.phase[st] = 0; P.phase[st] = 0; P.vel[st] = 0;
      var v = scenes[worldOf(st)].video; if (v && v.paused) { try { v.currentTime = 0; } catch (err) {} }
    }
  }
  function worldVideo(st, on){
    var v = st >= 3 && st <= 6 ? scenes[worldOf(st)].video : null; if (!v) return;
    if (on && v.paused) { var pr = v.play(); if (pr && pr.catch) pr.catch(function(){}); }
    else if (!on && !v.paused) v.pause();
  }
  function pauseWorlds(){ for (var st = 3; st <= 6; st++) worldVideo(st, false); }
  function stepWorlds(dt){
    for (var st = 3; st <= 6; st++) {
      var shown = F.state === st || (F.tr && (F.tr.a === st || F.tr.b === st));
      worldVideo(st, shown);
      if (!shown) continue;
      if (isLoopState(st)) WL.phase[st] += vAuto(st) * dt;
      stepProduct(st, dt);
    }
  }
  function restFrame(st, now){
    if (st === 0) return {s:0, f:0, z:1};
    if (st === 1) return {s:0, f:PEEK, z:1 + 0.012 * ease(clamp((now - F.since[1]) / 4000))};
    if (st === 2) return {s:0, f:OPEN_END, z:1 + 0.03 * ease(clamp((now - F.since[2]) / 8000))};   // she has settled: hold her, push in slowly
    if (st >= 3 && st <= 6) return isLoopState(st) ? {s:worldOf(st), f:WL.phase[st], z:1} : {s:worldOf(st), f:W_STOP + 9 * Math.sin((now - F.since[st]) / 1000 * 0.55), z:1};
    return restFrame(6, now);
  }
  function drawRest(st, alpha, scale, now){ var r = restFrame(st, now); drawScene(r.s, r.f, alpha, scale * r.z); }
  function wantRest(st, now){
    var r = restFrame(st, now);
    if (isLoopState(st)) want(r.s, r.f - 1, r.f + 14);
    else if (st >= 3 && st <= 6) want(r.s, W_STOP - 9, W_STOP + 9); else want(r.s, r.f - 3, r.f + 3);
  }
  function plan(a, b){
    if (a === 0 && b === 1) return {type:'play', f0:OPEN_START, f1:PEEK, dur:3500};
    if (a === 1 && b === 0) return {type:'play', f0:PEEK, f1:0, dur:1600};
    if (a === 1 && b === 2) {
      // 24 fps film (opening5): she tears the paper (33 frames) at real speed, it shreds and flies out of frame (23 frames)
      // a little slowed so the pieces read, she walks back and settles (40 frames) at real speed
      return {type:'play', f0:PEEK, f1:OPEN_END, dur:4200, warp:ramp3([0, 0.33, 0.6, 1], [PEEK, PEEK + 33, PEEK + 56, OPEN_END])};
    }
    if (a === 2 && b === 1) return {type:'play', f0:OPEN_END, f1:PEEK, dur:1500};
    if (b === LAST) return {type:'shelfIn', dur:1500};
    if (a === LAST) return {type:'shelfOut', dur:1000};
    if (b > a && b >= 3 && plGap(a, b)) return {type:'world', dur:2400};
    return {type:'cross', dur:1000};
  }

  var ovs = all('.stage .ov').map(function(el){ return {el:el, s:el.getAttribute('data-s').split(' ').map(Number)}; });
  function overlays(st){ ovs.forEach(function(o){ o.el.classList.toggle('on', st !== null && o.s.indexOf(st) > -1); }); }
  var shelf = $('shelf'), scrim = $('scrim'), topshade = $('topshade'), steps = $('steps'), skip = $('skip');
  var stepBtns = all('#steps button');
  function warmWorlds(){ if (warmWorlds.done) return; warmWorlds.done = true; scenes.forEach(function(s){ var v = s.video; if (v && v.preload !== 'auto') { v.preload = 'auto'; if (v.readyState === 0) { try { v.load(); } catch (err) {} } } }); }
  function markSteps(st){ if (st >= 2) warmWorlds(); if (st >= 5) openLabs(); stepBtns.forEach(function(b, i){ b.classList.toggle('on', i === st); }); }

  function go(b){
    b = clamp(b, 0, LAST);
    if (!plState(b)) { var pd = b > F.state ? 1 : -1; while (!plState(b)) b += pd; }
    if (F.tr || b === F.state) return false;
    var a = F.state, tr = plan(a, b);
    if (reduce) tr.dur = Math.min(tr.dur, 500);
    tr.a = a; tr.b = b; tr.t0 = performance.now();
    if (b !== a) enterWorld(b);
    F.tr = tr; F.state = b; F.since[b] = tr.t0;
    overlays(null);
    if (tr.type === 'shelfIn') shelf.classList.add('show');
    if (tr.type === 'shelfOut') shelf.classList.remove('show');
    shelf.setAttribute('aria-hidden', b === LAST ? 'false' : 'true');
    markSteps(b);
    endTurn(true);
    if (P.held) { P.held = false; grab.classList.remove('held'); }
    return true;
  }
  window.lumiryaaGo = go;

  var wl = $('wl'), wr = $('wr'), topfade = $('topfade');
  var lastSplit = -1;
  function wordSplit(x){
    if (Math.abs(x - lastSplit) < 0.0004) return; lastSplit = x;
    x = easeOut(x);
    wl.style.transform = 'translate3d(' + (-x * 40) + 'vw,0,0) rotate(' + (-x * 9) + 'deg)';
    wr.style.transform = 'translate3d(' + (x * 40) + 'vw,0,0) rotate(' + (x * 9) + 'deg)';
    wl.style.filter = wr.style.filter = x > 0.01 ? 'blur(' + (x * 6).toFixed(1) + 'px)' : '';
    wl.style.opacity = wr.style.opacity = (1 - ramp(x, 0.35, 1)).toFixed(3);
    var dL = document.getElementById('dnaL'), dR = document.getElementById('dnaR');
    if (dL && dR) {
      dL.style.transform = x > 0 ? 'translate3d(' + (-x * 34) + 'vw,' + (x * 6) + 'vh,0) rotate(' + (-x * 12) + 'deg)' : '';
      dR.style.transform = x > 0 ? 'translate3d(' + (x * 34) + 'vw,' + (-x * 4) + 'vh,0) rotate(' + (x * 10) + 'deg)' : '';
      dL.style.opacity = dR.style.opacity = (1 - ramp(x, 0.3, 0.9)).toFixed(3);
    }
  }
  var paperness = 1;

  function dEaseInOut(t){ return t < .5 ? 12 * t * t : 12 * (1 - t) * (1 - t); }
  var FR = 16.7;   // one rendered frame, in ms
  var filmKey = '';
  var filmLast = 0;
  function renderFilm(now){
    var fdt = Math.min(64, now - (filmLast || now)); filmLast = now;
    stepWorlds(fdt);
    var tr = F.tr, split = F.state === 0 ? 0 : 1;
    paperness = F.state <= 1 ? 1 : 0;
    // nothing moves at the opening or once the peek has settled: leave the canvas as it is
    var still = !tr && !T.on && (F.state === 0 || (F.state === 1 && now - F.since[1] > 4100) || F.state === LAST);
    var key2 = still ? 's' + F.state : '';
    if (still && key2 === filmKey && !dirty) { wantRest(F.state, now); prefetchFilm(); filmUI(tr, split, now); return; }
    filmKey = key2;
    ctx.globalAlpha = 1; ctx.fillStyle = '#0B0706'; ctx.fillRect(0, 0, cv.width, cv.height);
    if (!tr) {
      if (!(T.on && T.orb >= 0 && T.fade >= 1)) drawRest(F.state, 1, 1, now);   // the turning product covers the world completely
      wantRest(F.state, now);
      if (T.on && T.orb >= 0) {
        if (!T.fadeOut) T.fade = Math.min(1, T.fade + 0.14 * T.k);
        var so = scenes[T.orb], fo = so.center + T.pos;
        drawScene(T.orb, fo, T.fade, 1); want(T.orb, fo - 10, fo + 10);
      }
      prefetchFilm();
    } else {
      var u = clamp((now - tr.t0) / tr.dur), du = FR / tr.dur;
      if (tr.type === 'play') {
        var e = 0.45 * u + 0.55 * easeInOut(u), f = tr.warp ? tr.warp(u) : tr.f0 + (tr.f1 - tr.f0) * e;
        drawScene(0, f, 1, 1);
        ahead(0, f, tr.warp ? tr.warp(Math.min(1, u + du)) - f : (tr.f1 - tr.f0) * (0.45 + 0.55 * dEaseInOut(u)) * du);
        if (tr.a === 0 && tr.b === 1) split = ramp(u, 0.08, 0.42);
        if (tr.a === 1 && tr.b === 0) split = 1 - ramp(u, 0.55, 0.95);
        if (tr.a === 1 && tr.b === 2) paperness = 1 - ramp(u, 0.15, 0.55);
        if (tr.a === 2 && tr.b === 1) paperness = ramp(u, 0.45, 0.85);
      } else if (tr.type === 'world') {
        var w = ease(ramp(u, 0, 0.42));
        if (w < 1) {   // once the new world is fully in, the old one is hidden: stop drawing it
          drawRest(tr.a, 1, 1 + 0.03 * w, now);
          ctx.fillStyle = '#0B0706'; ctx.globalAlpha = 0.32 * Math.sin(Math.PI * w); ctx.fillRect(0, 0, cv.width, cv.height);
        }
        if (isLoopState(tr.b)) { drawScene(worldOf(tr.b), WL.phase[tr.b], w, 1.045 - 0.045 * w); want(worldOf(tr.b), WL.phase[tr.b], WL.phase[tr.b] + 18); }
        else {
          var fw = W_START + (W_STOP - W_START) * easeOut(u);
          drawScene(worldOf(tr.b), fw, w, 1.045 - 0.045 * w);
          ahead(worldOf(tr.b), fw, (W_STOP - W_START) * 3 * (1 - u) * (1 - u) * du);
        }
        if (tr.a === 2) paperness = 0;
      } else if (tr.type === 'cross') {
        var c = ease(u);
        drawRest(tr.a, 1, 1 + 0.02 * c, now);
        ctx.fillStyle = '#0B0706'; ctx.globalAlpha = 0.3 * Math.sin(Math.PI * c); ctx.fillRect(0, 0, cv.width, cv.height);
        drawRest(tr.b, c, 1.03 - 0.03 * c, now); wantRest(tr.b, now);
        paperness = (tr.b <= 1 ? c : 0) + (tr.a <= 1 ? 1 - c : 0);
        split = tr.b === 0 ? 1 - c : (tr.a === 0 ? c : 1);
      } else if (tr.type === 'shelfIn') {
        drawRest(tr.a, 1, 1, now);
        paperness = tr.a <= 1 ? 1 - ramp(u, 0, 0.6) : 0;
        split = tr.a === 0 ? 1 - (1 - ramp(u, 0, 0.5)) : 1;
      } else if (tr.type === 'shelfOut') {
        drawRest(tr.b, 1, 1, now); wantRest(tr.b, now);
        paperness = tr.b <= 1 ? ramp(u, 0.3, 1) : 0;
        split = tr.b === 0 ? 1 - ramp(u, 0.4, 1) : 1;
      }
      // reveal the next words a little before the shot settles
      if (!tr.shown && u > (tr.type === 'cross' || tr.type === 'shelfOut' ? 0.55 : 0.78)) { tr.shown = true; overlays(F.state); }
      if (u >= 1) {
        F.tr = null; F.endAt = now; if (tr.type === 'world' || tr.type === 'play') F.since[F.state] = now;
        // a scroll made during the shot plays as soon as it ends
        if (F.queue) { var q = F.queue; F.queue = 0; if (window.scrollY <= 2) { var nb = F.state + q; if (nb >= 0 && nb <= LAST) go(nb); else if (q > 0) { var bz = zoneFor(0, 1); if (bz) stepZone(bz, 1, 0); } } }
      }
    }
    ctx.globalAlpha = 1;
    filmUI(F.tr, split, now);
  }
  var dna = $('dna') || document.createElement('i'), stageEl = $('stage');   // the drawings are in the film now
  function filmUI(tr, split, now){
    wordSplit(split);
    css(dna, 'opacity', (F.state <= 1 || (tr && tr.a <= 1 && tr.b <= 2)) ? paperness.toFixed(3) : '0');
    css(topfade, 'opacity', paperness.toFixed(3));
    scrim.classList.toggle('on', F.state === 2 && !(tr && tr.type === 'play' && clamp((now - tr.t0) / tr.dur) < 0.6));
    var lw = false, inWorld = F.state >= 3 && F.state <= 6;
    stageEl.classList.toggle('inworld', inWorld && !(tr && tr.type === 'shelfIn'));
    document.body.classList.toggle('lightworld', lw);
    topshade.classList.toggle('on', false);
    var paperUI = paperness > 0.5 || lw;
    steps.classList.toggle('paper', paperUI); skip.classList.toggle('paper', paperUI);
    grab.classList.toggle('on', !tr && F.state >= 3 && F.state <= 6);
  }
  // keep the next shot, and the one before, decoded and waiting
  function prefetchFilm(){
    var st = F.state;
    if (st === 0) want(0, 0, 24, 1);
    else if (st === 1) { want(0, PEEK, PEEK + 30, 2); want(0, PEEK, PEEK - 30, 2); }
    else if (st === 2) { if (isLoopState(3)) want(1, 0, 16); else want(1, W_START, W_START + 36, 3); want(0, OPEN_END, OPEN_END - 30, 2); }
    else if (st >= 3 && st <= 6) {
      var oi = sceneIndex(ORB_IDS[st - 3]); if (oi >= 0) want(oi, scenes[oi].center - 4, scenes[oi].center + 4);
      var pc = prodScene(st); if (pc >= 0) want(pc, P.phase[st] - 4, P.phase[st] + 4);
      if (st <= 5) { var pn = prodScene(st + 1); if (pn >= 0) want(pn, -1, 2); }
      if (st >= 4) { var pp = prodScene(st - 1); if (pp >= 0) want(pp, -1, 2); }
      if (st <= 5) { if (isLoopState(st + 1)) want(worldOf(st + 1), 0, 16); else want(worldOf(st + 1), W_START, W_START + 36, 3); }
      if (st === 3) want(0, OPEN_END - 16, OPEN_END, 2);
      else if (isLoopState(st - 1)) want(worldOf(st - 1), 0, 12, 2);
      else want(worldOf(st - 1), W_STOP - 9, W_STOP + 9, 3);
    }
  }

  /* ---------- turn the product (until the 3D renders arrive) ---------- */
  var grab = $('grab'), turn = $('turn'), turnObj = $('turnObj'), turnImg = $('turnImg'), sheen = $('sheen');
  var TURN_IMG = {3:U('img/pp_cleanser.webp'), 4:U('img/pp_serum.webp'), 5:U('img/pp_sunscreen.webp'), 6:U('img/pp_night_b.webp')};
  var T = {on:false, held:false, x0:0, y0:0, ry:0, rx:0, timer:0, orb:-1, pos:0, base:0, fade:0, fadeOut:false, k:1, lt:0};
  function startTurn(e){
    if (F.tr || F.state < 3 || F.state > 6) return;
    clearTimeout(T.timer);
    if (isLoopState(F.state) && scenes[worldOf(F.state)].buf) {
      T.loop = true; T.on = true; T.held = true; T.x0 = T.lx = e.clientX; T.lt2 = performance.now(); T.v = 0; T.base = WL.phase[F.state];
      grab.classList.add('held'); overlays(null);
      try { grab.setPointerCapture(e.pointerId); } catch (err) {}
      return;
    }
    T.loop = false;
    var oi = sceneIndex(ORB_IDS[F.state - 3]);
    T.orb = (oi >= 0 && avail(scenes[oi], scenes[oi].center)) ? oi : -1;
    T.on = true; T.held = true; T.x0 = e.clientX; T.y0 = e.clientY; T.fadeOut = false;
    grab.classList.add('held'); overlays(null);
    try { grab.setPointerCapture(e.pointerId); } catch (err) {}
    if (T.orb >= 0) { T.base = T.pos; return; }
    var src = TURN_IMG[F.state];
    if (turnImg.getAttribute('src') !== src) {
      turnImg.src = src;
      sheen.style.webkitMaskImage = sheen.style.maskImage = 'url(' + src + ')';
    }
    turnObj.classList.toggle('jar', F.state === 6);
    T.base = T.ry;
    turn.classList.add('on'); cv.classList.add('soft');
  }
  function moveTurn(e){
    if (!T.held) return;
    if (T.loop) {
      var st = F.state, n = scenes[worldOf(st)].n, now2 = performance.now();
      var np = T.base + (e.clientX - T.x0) * n / (window.innerWidth * 0.8);    // a long drag across the screen is about one full turn
      var dtm = Math.max(1, now2 - T.lt2), v = (np - WL.phase[st]) / dtm;
      T.v = T.v * 0.6 + v * 0.4; T.lt2 = now2; WL.phase[st] = np;
      return;
    }
    var dx = (e.clientX - T.x0) / window.innerWidth, dy = (e.clientY - T.y0) / window.innerHeight;
    if (T.orb >= 0) {
      var so = scenes[T.orb];
      T.pos = clamp(T.base - dx * so.n * 0.9, -so.center, so.n - 1 - so.center);
      return;
    }
    T.ry = clamp(T.base + dx * 140, -38, 38); T.rx = clamp(-dy * 30, -10, 10);
  }
  function endTurn(now){
    if (!T.on) return;
    T.held = false; grab.classList.remove('held');
    if (T.loop) {
      var st = F.state, vmax = vAuto(st) * 14;
      if (st >= 3 && st <= 6) WL.vel[st] = clamp(performance.now() - T.lt2 > 120 ? WL.vel[st] : T.v, -vmax, vmax);   // a flick keeps spinning
      T.on = false; T.loop = false;
      T.timer = setTimeout(function(){ if (!F.tr && !T.held) overlays(F.state); }, now === true ? 0 : 700);
      return;
    }
    if (T.orb >= 0) {
      if (now === true) { T.on = false; T.pos = 0; T.fade = 0; T.fadeOut = false; }
      return;
    }
    T.timer = setTimeout(function(){
      T.on = false; turn.classList.remove('on'); cv.classList.remove('soft');
      if (!F.tr) overlays(F.state);
    }, now === true ? 0 : 900);
  }
  /* ---------- the product: still until it is held and turned; a click opens it ---------- */
  var pcv = $('pcv'), pctx = pcv.getContext('2d'), tmpC = document.createElement('canvas'), tmpX = tmpC.getContext('2d');
  var P = {phase:[0,0,0,0,0,0,0,0], vel:[0,0,0,0,0,0,0,0], held:false, st:0, x0:0, base:0, t0:0, lt:0, v:0, moved:false, key:''};
  function prodScene(st){ return st >= 3 && st <= 6 ? sceneIndex(PROD_IDS[st - 3]) : -1; }
  // let go: a critically damped spring brings it to rest facing the front (a flick turns it on to the next front)
  function stepProduct(st, dt){
    var si = prodScene(st); if (si < 0 || (P.held && P.st === st)) return;
    var n = scenes[si].n, x = P.phase[st], v = P.vel[st];
    if (v === 0 && x === Math.round(x / n) * n) return;
    var target = Math.round((x + v * 380) / n) * n, w = 0.0058, k = Math.max(1, Math.ceil(dt / 16)), h = dt / k;
    for (var i = 0; i < k; i++) { v += (w * w * (target - x) - 2 * w * v) * h; x += v * h; }
    if (Math.abs(target - x) < 0.04 && Math.abs(v) < 0.0006) { x = target; v = 0; }
    P.phase[st] = x; P.vel[st] = v;
  }
  function prodRect(si){
    var s = scenes[si], b = s.bbox || [0, 0, s.w, s.h], r = pcv.height * (PROD_K[s.id] || 0.58) / b[3];
    var cx = pcv.width * 0.5, cy = pcv.height * 0.5;
    return {x:cx - (b[0] + b[2] / 2) * r, y:cy - (b[1] + b[3] / 2) * r, w:s.w * r, h:s.h * r, bx:cx - b[2] * r / 2, by:cy - b[3] * r / 2, bw:b[2] * r, bh:b[3] * r};
  }
  function prodBmp(si, fr){
    var n = scenes[si].n, b = touch(si, fr); if (b) return b;
    for (var d = 1; d < 14; d++) { b = cache.get(key(si, (fr - d + n) % n)) || cache.get(key(si, (fr + d) % n)); if (b) return b; }
    var s = scenes[si]; return s.img && s.img.complete && s.img.naturalWidth ? s.img : null;
  }
  function drawProduct(si, f, alpha, scale, dy){
    if (si < 0 || alpha <= 0.003) return;
    var n = scenes[si].n, fr = ((Math.round(f) % n) + n) % n, bmp = prodBmp(si, fr);
    if (!bmp) return;
    var R = prodRect(si), cx = pcv.width / 2, cy = pcv.height / 2, tint = PROD_TINT[scenes[si].id], img = bmp;
    if (tint) {
      var tw = Math.round(R.w), th = Math.round(R.h);
      if (tmpC.width !== tw || tmpC.height !== th) { tmpC.width = tw; tmpC.height = th; }
      tmpX.globalCompositeOperation = 'source-over'; tmpX.clearRect(0, 0, tw, th); tmpX.drawImage(bmp, 0, 0, tw, th);
      tmpX.globalCompositeOperation = 'source-atop'; tmpX.fillStyle = tint; tmpX.fillRect(0, 0, tw, th);
      img = tmpC;
    }
    pctx.globalAlpha = alpha;
    pctx.setTransform(scale, 0, 0, scale, cx - cx * scale, cy - cy * scale + dy);
    plinth(R, scenes[si].shadow);
    pctx.drawImage(img, R.x, R.y, R.w, R.h);
    pctx.setTransform(1, 0, 0, 1, 0, 0); pctx.globalAlpha = 1;
  }
  // a frosted glass disc under the product, and (for cut-outs without one) a soft contact shadow
  function plinth(R, hasShadow){
    var cx = R.bx + R.bw / 2, by = R.by + R.bh, rw = Math.max(R.bw * 0.95, pcv.height * 0.2), rh = rw * 0.085;
    var g = pctx.createLinearGradient(0, by - rh, 0, by + rh);
    g.addColorStop(0, 'rgba(255,255,255,.92)'); g.addColorStop(1, 'rgba(228,220,210,.55)');
    pctx.save();
    pctx.shadowColor = 'rgba(80,50,40,.16)'; pctx.shadowBlur = pcv.height * 0.03; pctx.shadowOffsetY = pcv.height * 0.016;
    pctx.beginPath(); pctx.ellipse(cx, by + rh * 0.15, rw / 2, rh, 0, 0, Math.PI * 2); pctx.fillStyle = g; pctx.fill();
    pctx.shadowColor = 'transparent'; pctx.lineWidth = Math.max(1, pcv.height * 0.0012); pctx.strokeStyle = 'rgba(255,255,255,.95)'; pctx.stroke();
    if (!hasShadow) {
      var sg = pctx.createRadialGradient(cx, by, 0, cx, by, R.bw * 0.55);
      sg.addColorStop(0, 'rgba(60,35,28,.32)'); sg.addColorStop(1, 'rgba(60,35,28,0)');
      pctx.setTransform(pctx.getTransform().multiply(new DOMMatrix([1, 0, 0, 0.16, 0, by * (1 - 0.16)])));
      pctx.fillStyle = sg; pctx.beginPath(); pctx.arc(cx, by, R.bw * 0.55, 0, Math.PI * 2); pctx.fill();
    }
    pctx.restore();
  }
  function placeGrab(si){
    if (si < 0) return;
    var R = prodRect(si), f = (pcv.clientWidth || 1) / pcv.width, m = 0.06;
    css(grab, 'left', Math.round((R.bx - R.bw * m) * f) + 'px'); css(grab, 'top', Math.round((R.by - R.bh * m * 0.5) * f) + 'px');
    css(grab, 'width', Math.round(R.bw * (1 + 2 * m) * f) + 'px'); css(grab, 'height', Math.round(R.bh * (1 + m) * f) + 'px');
  }
  function inWorld(st){ return st >= 3 && st <= 6; }
  function renderProducts(now){
    var tr = F.tr, list = [];
    if (!tr) { if (inWorld(F.state)) list.push([F.state, 1, 1, 0]); }
    else {
      var u = clamp((now - tr.t0) / tr.dur);
      if (tr.type === 'world') {
        var wo = ease(ramp(u, 0, 0.38)), wi = ease(ramp(u, 0.3, 0.9));
        if (inWorld(tr.a)) list.push([tr.a, 1 - wo, 1 + 0.05 * wo, -24 * wo]);
        if (inWorld(tr.b)) list.push([tr.b, wi, 0.93 + 0.07 * wi, 40 * (1 - wi)]);
      } else if (tr.type === 'cross') {
        var c = ease(u);
        if (inWorld(tr.a)) list.push([tr.a, 1 - c, 1 + 0.03 * c, 0]);
        if (inWorld(tr.b)) list.push([tr.b, c, 0.97 + 0.03 * c, 0]);
      } else if (tr.type === 'shelfIn') { if (inWorld(tr.a)) list.push([tr.a, 1 - ease(ramp(u, 0, 0.5)), 1, 0]); }
      else if (tr.type === 'shelfOut') { if (inWorld(tr.b)) list.push([tr.b, ease(ramp(u, 0.3, 1)), 1, 0]); }
    }
    var k = list.map(function(e){ return e[0] + ':' + P.phase[e[0]].toFixed(2) + ':' + e[1].toFixed(3) + ':' + e[2].toFixed(4) + ':' + e[3].toFixed(1); }).join('|');
    if (k === P.key && !dirty) return;
    P.key = k;
    pctx.clearRect(0, 0, pcv.width, pcv.height);
    for (var i = 0; i < list.length; i++) {
      var e = list[i], si = prodScene(e[0]); if (si < 0) continue;
      drawProduct(si, P.phase[e[0]], e[1], e[2], e[3] * pcv.height / 900);
      want(si, P.phase[e[0]] - 5, P.phase[e[0]] + 5);
    }
    if (!tr && inWorld(F.state)) { var gsi = prodScene(F.state); placeGrab(gsi); grab.classList.toggle('still', gsi >= 0 && scenes[gsi].n < 2); }
  }
  // one frame: no turning yet, just a click through to the product page
  all('.prod').forEach(function(el){
    var st = +el.getAttribute('data-s'), si = prodScene(st), h = el.querySelector('.drag-hint');
    if (h && si >= 0 && scenes[si].n < 2) { h.innerHTML = 'Click to open it'; }
  });
  function prodDown(e){
    if (F.tr || !inWorld(F.state) || prodScene(F.state) < 0) return;
    var st = F.state;
    P.held = true; P.st = st; P.x0 = e.clientX; P.base = P.phase[st]; P.t0 = P.lt = performance.now(); P.v = 0; P.moved = false; P.vel[st] = 0;
    grab.classList.add('held');
    try { grab.setPointerCapture(e.pointerId); } catch (err) {}
  }
  function prodMove(e){
    if (!P.held) return;
    var st = P.st, si = prodScene(st), n = scenes[si].n, now2 = performance.now(), dx = e.clientX - P.x0;
    if (n < 2) return;
    if (Math.abs(dx) > 5) P.moved = true;
    var np = P.base + (PROD_DIR[scenes[si].id] || 1) * dx * n / (window.innerWidth * 0.75);   // three quarters of the screen is one full turn
    var v = (np - P.phase[st]) / Math.max(1, now2 - P.lt);
    P.v = P.v * 0.5 + v * 0.5; P.lt = now2; P.phase[st] = np;
  }
  function prodUp(){
    if (!P.held) return;
    P.held = false; grab.classList.remove('held');
    var st = P.st, now2 = performance.now();
    if (!P.moved && now2 - P.t0 < 450) { location.href = productUrl({cleanser:'cleanser',serum:'serum',sunscreen:'spf',night:'night'}[PROD_PZ[st]] || 'serum'); return; }
    var n = scenes[prodScene(st)].n, vmax = n / 300;
    P.vel[st] = now2 - P.lt > 120 ? 0 : clamp(P.v, -vmax, vmax);
  }
  grab.addEventListener('pointerdown', prodDown);
  grab.addEventListener('pointermove', prodMove);
  grab.addEventListener('pointerup', prodUp);
  grab.addEventListener('pointercancel', function(){ P.held = false; grab.classList.remove('held'); });
  function renderTurn(){
    var tn = performance.now(); T.k = T.lt ? clamp((tn - T.lt) / 16.7, 0.5, 4) : 1; T.lt = tn;
    if (!T.on || T.loop) return;
    if (T.orb >= 0) {
      if (!T.held && !T.fadeOut) {
        T.pos *= Math.pow(0.9, T.k);
        if (Math.abs(T.pos) < 0.35) { T.pos = 0; T.fadeOut = true; F.since[F.state] = performance.now(); }
      }
      if (T.fadeOut) {
        T.fade -= 0.08 * T.k;
        if (T.fade <= 0) { T.on = false; T.fade = 0; T.fadeOut = false; if (!F.tr) overlays(F.state); }
      }
      return;
    }
    if (!T.held) { var q = Math.pow(0.88, T.k); T.ry *= q; T.rx *= q; }
    turnObj.style.transform = 'rotateY(' + T.ry.toFixed(2) + 'deg) rotateX(' + T.rx.toFixed(2) + 'deg)';
    sheen.style.backgroundPosition = (50 - T.ry * 2.2).toFixed(1) + '% 0';
  }

  /* ---------- the shelf sits on the backdrop exactly ---------- */
  var shelfScene = $('shelfScene');
  function layoutShelf(){
    var vw = stage.clientWidth, vh = stage.clientHeight, ar = 1536 / 1024;
    var w = Math.max(vw, vh * ar), h = w / ar;
    if (vw < 820 && vw < vh) { w = vw / 0.74; h = w / ar; }
    shelfScene.style.width = w + 'px'; shelfScene.style.height = h + 'px';
    shelfScene.style.left = ((vw - w) / 2) + 'px'; shelfScene.style.top = ((vh - h) * 0.55) + 'px';
  }

  /* ================= scrolling ================= */
  // One model for every movement. A wheel glides toward a target; a step or a catch is a critically damped spring that
  // starts from whatever speed the page already has, so gliding into a chapter never stops and starts again.
  // From the top of the page to the end of "Skin, up close", chapters and the bridges between them move one
  // composed frame per gesture; below that the page scrolls freely.
  var SC = {y:window.scrollY, v:0, target:window.scrollY, mode:null, w:0, lastSet:window.scrollY, arrived:-1e9, onArrive:null};
  var WH = {last:0, t0:0, peak:0, armed:false};
  var pzOpen = false, drawerOpen = false, docH = document.documentElement.scrollHeight, VH = window.innerHeight;
  function maxScroll(){ return Math.max(0, docH - VH); }
  var zones = [];
  function setScroll(y){ SC.lastSet = y; window.scrollTo(0, y); }
  function springTo(y, dur, done){
    y = clamp(y, 0, maxScroll());
    if (!SC.mode) { SC.y = window.scrollY; SC.v = 0; }
    SC.onArrive = done || null;
    if (reduce) { SC.mode = null; SC.y = SC.target = y; SC.v = 0; setScroll(y); SC.arrived = performance.now(); if (done) done(); return; }
    var x0 = SC.y - y, w = 6.6 / dur;
    if (x0 * SC.v < 0 && Math.abs(x0) > 1) w = Math.max(w, Math.abs(SC.v / x0));   // already rushing toward it: arrive without overshooting
    SC.target = y; SC.w = w; SC.mode = 'spring';
  }
  function glideTo(y){
    if (!SC.mode) { SC.y = window.scrollY; SC.v = 0; }
    SC.onArrive = null; SC.target = clamp(y, 0, maxScroll()); SC.mode = 'free';
  }
  function stopScroll(){ SC.mode = null; SC.v = 0; SC.y = window.scrollY; SC.onArrive = null; }
  function stepScroll(dt){
    if (!SC.mode) return;
    if (SC.mode === 'free') {
      var y0 = SC.y, k = 1 - Math.pow(0.9, dt / 16.67);
      SC.y += (SC.target - SC.y) * k; SC.v = (SC.y - y0) / dt;
      if (Math.abs(SC.target - SC.y) < 0.4) { SC.y = SC.target; SC.v = 0; SC.mode = null; }
    } else {
      var x = SC.y - SC.target, w = SC.w, e = Math.exp(-w * dt), B = SC.v + w * x;
      var nx = (x + B * dt) * e, nv = (SC.v - w * B * dt) * e;
      SC.y = SC.target + nx; SC.v = nv;
      if (Math.abs(nx) < 0.35 && Math.abs(nv) < 0.01) {
        SC.y = SC.target; SC.v = 0; SC.mode = null; SC.arrived = performance.now();
        var cb = SC.onArrive; SC.onArrive = null; if (cb) cb();
      }
    }
    setScroll(SC.y);
  }
  function nearestStop(z, y){
    var best = 0;
    z.stops.forEach(function(s, i){ if (Math.abs(s - y) < Math.abs(z.stops[best] - y)) best = i; });
    return best;
  }
  // the chapter (or bridge) that can take a step from y in this direction
  function zoneFor(y, dir){
    for (var i = 0; i < zones.length; i++) {
      var z = zones[i]; if (y < z.start - 2 || y > z.end + 2) continue;
      var k = nearestStop(z, y);
      if ((dir > 0 && k < z.stops.length - 1) || (dir < 0 && k > 0)) return z;
    }
    return null;
  }
  function stepZone(z, dir, from){
    var k = nearestStop(z, from), to = clamp(k + dir, 0, z.stops.length - 1);
    if (to === k) return false;
    springTo(z.stops[to], z.dur); return true;
  }
  function intent(dir, d, fresh, now){
    // 1. the film owns the top of the page
    if (window.scrollY <= 2 && SC.mode !== 'spring') {
      if (F.tr) { if (fresh && (now - F.tr.t0) / F.tr.dur > 0.35) F.queue = dir; return true; }
      if (!fresh && (SC.mode === 'free' || now - F.endAt < 550)) return true;
      if (dir > 0 && F.state < LAST) { go(F.state + 1); return true; }
      if (dir < 0 && F.state > 0) { go(F.state - 1); return true; }
      if (dir < 0) return true;
    }
    // heading back to the top: a new gesture made on the way waits for the arrival, then moves the film
    if (fresh && SC.mode === 'spring' && SC.target <= 2) { SC.onArrive = function(){ intent(dir, 0, true, performance.now()); }; return true; }
    // one gesture, one move: the rest of a swipe that already moved us is not a new request
    if (!fresh && (SC.mode === 'spring' || now - SC.arrived < 450)) return true;
    // 2. chapters and bridges; a step asked for while moving counts from where we are heading
    var from = SC.mode === 'spring' ? SC.target : (SC.mode ? SC.y : window.scrollY);
    var z = zoneFor(from, dir);
    if (z) {
      if (z.busy && z.busy()) { if (fresh) z.queue = dir; return true; }
      stepZone(z, dir, from); return true;
    }
    // 3. free glide below the chapters, caught by one on the way back in
    var cur = SC.mode ? SC.y : window.scrollY;
    var nt = clamp((SC.mode === 'free' ? SC.target : cur) + d, 0, maxScroll());
    for (var j = 0; j < zones.length; j++) {
      var z2 = zones[j];
      if (cur < z2.start - 2 && nt >= z2.start) { springTo(z2.start, 900); return true; }
      if (cur > z2.end + 2 && nt <= z2.end) { springTo(z2.end, 900); return true; }
    }
    glideTo(nt);
    return true;
  }
  window.addEventListener('wheel', function(e){
    if (e.ctrlKey) return;
    if (window.__lumLocked && window.__lumLocked()) return;
    e.preventDefault();
    if (pzOpen || drawerOpen || (window.__lumLocked && window.__lumLocked())) return;
    var now = performance.now();
    var d = e.deltaY; if (e.deltaMode === 1) d *= 33; else if (e.deltaMode === 2) d *= VH * 0.9;
    var ad = Math.abs(d), gap = now - WH.last; WH.last = now;
    if (ad < 0.5) return;
    // a new gesture starts after a pause, or as a clear surge on top of a fading trackpad glide
    if (gap > 180) { WH.t0 = now; WH.peak = ad; WH.armed = true; }
    else {
      if (now - WH.t0 > 260 && ad > 24 && ad > WH.peak * 1.6) { WH.t0 = now; WH.armed = true; }
      WH.peak = Math.max(ad, WH.peak * 0.92);
    }
    if (ad < 3) return;
    var fresh = WH.armed; WH.armed = false;
    intent(d > 0 ? 1 : -1, clamp(d, -260, 260), fresh, now);
  }, {passive:false});
  var touchY = null, touchUsed = false;
  window.addEventListener('touchstart', function(e){ touchY = e.touches[0].clientY; touchUsed = false; stopScroll(); }, {passive:true});
  window.addEventListener('touchmove', function(e){
    if (touchY === null || pzOpen || drawerOpen || (window.__lumLocked && window.__lumLocked())) return;
    var dy = touchY - e.touches[0].clientY;
    if (window.scrollY <= 2 && (F.state < LAST || dy < 0)) {
      e.preventDefault();
      if (!touchUsed && Math.abs(dy) > 40) { touchUsed = true; intent(dy > 0 ? 1 : -1, 0, true, performance.now()); }
    }
  }, {passive:false});
  window.addEventListener('keydown', function(e){
    if (window.__lumLocked && window.__lumLocked()) return;
    var t = e.target.tagName; if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT' || ((t === 'BUTTON' || t === 'A') && e.key === ' ')) return;
    var down = ['ArrowDown','PageDown',' '].indexOf(e.key) > -1, up = ['ArrowUp','PageUp'].indexOf(e.key) > -1;
    if (!down && !up) return;
    e.preventDefault();
    intent(down ? 1 : -1, (down ? 1 : -1) * VH * 0.85, !e.repeat, performance.now());
  });
  window.addEventListener('scroll', function(){
    // a jump we did not make (the scrollbar, find in page, focus) takes over from any glide in progress
    if (SC.mode && Math.abs(window.scrollY - SC.lastSet) > 40) stopScroll();
    else if (!SC.mode) SC.y = window.scrollY;
  }, {passive:true});
  window.addEventListener('mousedown', function(e){ if (e.clientX > document.documentElement.clientWidth) stopScroll(); });

  function toTopThen(state){
    var run = function(){ if (F.state !== state) go(state); };
    if (window.scrollY > 2) springTo(0, 1000, run); else run();
  }
  document.addEventListener('click', function(e){
    var g = e.target.closest && e.target.closest('[data-go]');
    if (g) { e.preventDefault(); toTopThen(+g.getAttribute('data-go')); return; }
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) return;
    var id = a.getAttribute('href').slice(1);
    if (id === '') { e.preventDefault(); return; }
    e.preventDefault();
    if (id === 'top') { toTopThen(0); return; }
    var el = $(id); if (el) springTo(el.getBoundingClientRect().top + window.scrollY, 1200);
  });

  /* ================= the rest of the page ================= */
  // every position below comes from layout(), read once; the frame loop only writes transforms
  var nav = $('nav'), navTone = 'paper', navSolid = false, navAway = false, lastSY = window.scrollY;
  function navUpdate(sy){
    var tone = (sy < VH * 0.5 && paperness > 0.5) ? 'paper' : 'dark';
    if (tone !== navTone) { navTone = tone; nav.setAttribute('data-tone', tone); }
    var solid = sy > VH - 80;
    if (solid !== navSolid) { navSolid = solid; nav.classList.toggle('solid', solid); }
    var dy = sy - lastSY; lastSY = sy;
    var away = navAway;
    if (!solid || pzOpen) away = false; else if (dy > 4) away = true; else if (dy < -4) away = false;
    if (away !== navAway) { navAway = away; nav.classList.toggle('away', away); }
    css(steps, 'opacity', sy < VH * 0.3 ? '1' : '0');
  }

  // from leaf to lab: one scroll per pair, each plays its film from the plant to the lab
  var labSec = $('ingredients'), labZone = null, labTop = 0, labH = 0;
  var LAB = {k:-1, tr:null, since:0, key:''};
  var labIdx = LAB_IDS.map(sceneIndex);
  var lpairs = all('.lpair').map(function(el){ return {src:el.querySelector('.lsrc'), dst:el.querySelector('.ldst'), prod:el.querySelector('.lprod')}; });
  var lstepEls = all('#lsteps i');
  function labUI(k, phase){
    lpairs.forEach(function(p, i){
      var me = i === k;
      p.src.classList.toggle('on', me && phase > 0);
      p.src.classList.toggle('dim', me && phase > 1);
      p.dst.classList.toggle('on', me && phase > 1);
      p.prod.classList.toggle('on', me && phase > 1);
    });
    lstepEls.forEach(function(el, i){ el.classList.toggle('on', i === k); });
  }
  function labEnd(k){ var si = labIdx[k]; return si < 0 ? 0 : scenes[si].n - 1; }
  function labFrame(k, f, alpha, scale){ var si = labIdx[k]; if (si >= 0) drawScene(si, f, alpha, scale); }
  function renderLab(now, sy){
    var top = labTop - sy;
    if (top + labH <= 0 || top >= VH) { LAB.key = ''; return; }   // a section that only touches the screen edge is not drawn
    var goal = (labZone && top <= 1) ? nearestStop(labZone, sy) : -1;
    if (narrow.matches) goal = top > VH * 0.3 ? -1 : Math.max(0, Math.min(3, Math.floor(-top / Math.max(1, labH - VH) * 4)));
    if (goal !== LAB.k && !LAB.tr) {
      var fwd = goal > LAB.k;
      LAB.tr = {a:LAB.k, b:goal, t0:now, dur: goal < 0 ? 600 : (fwd ? 3000 : 1000), fwd:fwd, ui:0};
      LAB.k = goal; labUI(goal, 0);
    }
    var tr = LAB.tr;
    // a settled pair is a still picture: draw it once
    var still = !tr && (LAB.k < 0 || now - LAB.since > 7100), key2 = still ? 'k' + LAB.k : '';
    if (still && key2 === LAB.key && !dirty) { labWant(); return; }
    LAB.key = key2;
    C = {cv:lcv, ctx:lctx};
    lctx.globalAlpha = 1; lctx.fillStyle = '#2B0A08'; lctx.fillRect(0, 0, lcv.width, lcv.height);
    if (!tr) {
      if (LAB.k < 0) labFrame(0, 0, 1, 1);
      else labFrame(LAB.k, labEnd(LAB.k), 1, 1 + 0.025 * ease(clamp((now - LAB.since) / 7000)));
      labWant();
    } else {
      var u = clamp((now - tr.t0) / tr.dur);
      if (tr.fwd && tr.b >= 0) {
        var d = 0.2, w = tr.a >= 0 ? ease(ramp(u, 0, d)) : 1;
        if (tr.a >= 0 && w < 1) {
          labFrame(tr.a, labEnd(tr.a), 1, 1.025 + 0.02 * w);
          lctx.fillStyle = '#2B0A08'; lctx.globalAlpha = 0.3 * Math.sin(Math.PI * w); lctx.fillRect(0, 0, lcv.width, lcv.height);
        }
        var r0 = d * 0.6, m = easeInOut(ramp(u, r0, 1)), f = m * labEnd(tr.b);
        labFrame(tr.b, f, w, 1.03 - 0.03 * w);
        if (labIdx[tr.b] >= 0) ahead(labIdx[tr.b], f, labEnd(tr.b) * dEaseInOut(ramp(u, r0, 1)) * (FR / tr.dur) / (1 - r0) + 0.01);
        if (tr.ui < 1 && u > 0.08) { tr.ui = 1; labUI(tr.b, 1); }
        if (tr.ui < 2 && u > 0.84) { tr.ui = 2; labUI(tr.b, 2); }
      } else {
        var c = ease(u);
        if (tr.a >= 0) labFrame(tr.a, labEnd(tr.a), 1, 1);
        if (tr.b >= 0) labFrame(tr.b, labEnd(tr.b), c, 1); else labFrame(0, 0, c, 1);
        if (tr.ui < 2 && u > 0.5 && tr.b >= 0) { tr.ui = 2; labUI(tr.b, 1); labUI(tr.b, 2); }
      }
      if (u >= 1) { LAB.tr = null; LAB.since = now; }
    }
    lctx.globalAlpha = 1;
    C = {cv:cv, ctx:ctx};
  }
  function labWant(){
    if (LAB.k < 0) { if (labIdx[0] >= 0) want(labIdx[0], 0, 18); return; }
    if (labIdx[LAB.k] >= 0) want(labIdx[LAB.k], labEnd(LAB.k) - 2, labEnd(LAB.k));
    if (LAB.k < 3 && labIdx[LAB.k + 1] >= 0) want(labIdx[LAB.k + 1], 0, 18);
    if (LAB.k > 0 && labIdx[LAB.k - 1] >= 0) want(labIdx[LAB.k - 1], labEnd(LAB.k - 1), labEnd(LAB.k - 1));
  }

  // three generations, right to left
  var leg = $('legacy'), track = $('htrack'), hbar = $('hbar'), legDist = 0, legTop = 0, legH = 0, legLive = false;
  var panels = all('#htrack > .hpanel').map(function(el){
    return {el:el, left:0, w:0, port:el.querySelector('.gport, .notep > img'), frame:el.querySelector('.gframe'), num:el.querySelector('.gnum'), text:el.querySelector('.gtext, .notep .t')};
  });
  function renderLegacy(sy){
    var top = legTop - sy, vis = !narrow.matches && legDist > 0 && top < VH && top + legH > 0;
    if (vis !== legLive) { legLive = vis; leg.classList.toggle('live', vis); }
    if (!vis) return;
    var x = clamp(-top, 0, legDist), vw = window.innerWidth;
    css(track, 'transform', 'translate3d(' + (-x).toFixed(1) + 'px,0,0)');
    panels.forEach(function(pn){
      var off = pn.left - x;
      if (off > vw * 1.1 || off < -pn.w * 1.1) return;
      if (pn.port) css(pn.port, 'transform', 'translate3d(' + (off * 0.12).toFixed(1) + 'px,0,0)');
      if (pn.frame) css(pn.frame, 'transform', 'translate3d(' + (off * 0.2).toFixed(1) + 'px,0,0)');
      if (pn.num) css(pn.num, 'transform', 'translate3d(' + (off * -0.15).toFixed(1) + 'px,0,0)');
      if (pn.text) css(pn.text, 'transform', 'translate3d(' + (off * 0.25).toFixed(1) + 'px,0,0)');
    });
    css(hbar, 'transform', 'scaleX(' + (x / legDist).toFixed(4) + ')');
  }

  // skin, up close: each new picture slides in from the left behind a brass edge (transforms only, nothing repaints)
  var skin = $('skin'), sedge = $('sedge'), sLayers = all('#skin .slayer'), sImgs = sLayers.map(function(l){ return l.querySelector('img'); }), sItems = all('#skin .sitem');
  var skinTop = 0, skinH = 0, sfW = 0, skinActive = -1;
  function renderSkin(sy){
    if (narrow.matches) return;
    var top = skinTop - sy; if (top >= VH || top + skinH <= 0) return;
    var q = clamp(-top / (skinH - VH));
    var w = [1, ease(ramp(q, 0.04, 0.5)), ease(ramp(q, 0.54, 1))];
    var z = [ease(ramp(q, -0.2, 0.4)), ease(ramp(q, 0.1, 0.9)), ease(ramp(q, 0.5, 1.2))];
    for (var i = 0; i < 3; i++) {
      var hide = (1 - w[i]) * 100;
      if (i) css(sLayers[i], 'transform', 'translate3d(' + (-hide).toFixed(3) + '%,0,0)');
      css(sImgs[i], 'transform', 'translate3d(' + hide.toFixed(3) + '%,0,0) scale(' + (1.06 - 0.06 * z[i]).toFixed(4) + ')');
    }
    var edge = (w[1] > 0 && w[1] < 1) ? w[1] : (w[2] > 0 && w[2] < 1) ? w[2] : -1;
    css(sedge, 'opacity', edge < 0 ? '0' : '1');
    if (edge >= 0) css(sedge, 'transform', 'translate3d(' + (edge * sfW).toFixed(1) + 'px,0,0)');
    var active = q < 0.27 ? 0 : q < 0.77 ? 1 : 2;
    if (active !== skinActive) {
      skinActive = active;
      sItems.forEach(function(it, i){ it.classList.toggle('on', i === active); it.querySelector('i').style.transform = 'scaleY(' + (i <= active ? 1 : 0) + ')'; });
    }
  }

  // the footage is 1280 px wide: never draw the canvas with more pixels than that, and let the GPU enlarge it
  function fitCanvas(c, g, SRC_W, SRC_H){
    var cw = c.clientWidth || 1, ch = c.clientHeight || 1, dpr = window.devicePixelRatio || 1;
    var s = Math.min(dpr, 1.12 / Math.max(cw / SRC_W, ch / SRC_H));
    var W = Math.round(cw * s), H = Math.round(ch * s);
    if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
    g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'medium';
  }
  // between two chapters, stop on every section that sits in the gap (centred), so nothing is carried past unseen
  var pageSecs = all('section').filter(function(el){ return el.parentNode === labSec.parentNode; });
  function bridge(a, b){
    var stops = [a];
    pageSecs.forEach(function(el){
      var t = el.offsetTop, h = el.offsetHeight;
      if (t >= a + VH - 2 && t + h <= b + VH + 2) { var y = h < VH ? t + h / 2 - VH / 2 : t; if (y > a + 40 && y < b - 40) stops.push(y); }
    });
    stops.push(b);
    return {start:a, end:b, dur:1150, stops:stops};
  }
  function layout(){
    VH = window.innerHeight;
    filmLayout();
    fitCanvas(cv, ctx, 1920, 1080); fitCanvas(lcv, lctx, 1920, 1080); fitCanvas(pcv, pctx, 1920, 1080); pctx.imageSmoothingQuality = 'high'; P.key = '';
    layoutShelf();
    zones = [];
    if (narrow.matches) { leg.style.height = ''; legDist = 0; track.style.transform = ''; track._c_transform = ''; labZone = null; }
    else {
      legDist = Math.max(0, track.scrollWidth - window.innerWidth); leg.style.height = Math.round(VH + legDist) + 'px';
    }
    labTop = labSec.offsetTop; labH = labSec.offsetHeight;
    legTop = leg.offsetTop; legH = leg.offsetHeight;
    skinTop = skin.offsetTop; skinH = skin.offsetHeight;
    sfW = sLayers.length ? sLayers[0].parentNode.clientWidth : 0;
    panels.forEach(function(pn){ pn.left = pn.el.offsetLeft; pn.w = pn.el.offsetWidth; });
    if (!narrow.matches) {
      var lbe = labTop + labH - VH;
      labZone = {start:labTop, end:lbe, dur:1100, busy:function(){ return !!LAB.tr && performance.now() - LAB.tr.t0 < LAB.tr.dur * 0.7; }, stops:[0,1,2,3].map(function(k){ return labTop + (lbe - labTop) * k / 3; })};
      var le = legTop + legDist, se = skinTop + skinH - VH;
      var legZone = {start:legTop, end:le, dur:1150, stops:panels.map(function(p){ return legTop + Math.min(p.left, legDist); })};
      var skinZone = {start:skinTop, end:se, dur:1050, stops:[skinTop, skinTop + (se - skinTop) / 2, se]};
      [bridge(0, labTop), labZone, bridge(lbe, legTop), legZone, bridge(le, skinTop), skinZone].forEach(function(z){ if (z.end - z.start > 4) zones.push(z); });
    }
    docH = document.documentElement.scrollHeight;
    dirty = true; filmKey = ''; LAB.key = '';
  }
  layout();
  var relayout = 0;
  function queueLayout(){ if (!relayout) relayout = requestAnimationFrame(function(){ relayout = 0; layout(); }); }
  window.addEventListener('resize', queueLayout);
  window.addEventListener('load', queueLayout);
  if (window.ResizeObserver) new ResizeObserver(queueLayout).observe(document.body);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(queueLayout);

  /* ================= one loop ================= */
  var lastT = 0;
  function frame(now){
    var dt = Math.min(64, now - (lastT || now)); lastT = now;
    stepScroll(dt || 16.7);
    // a step asked for while a chapter was busy plays once it is free
    if (!SC.mode) for (var qi = 0; qi < zones.length; qi++) {
      var qz = zones[qi];
      if (qz.queue && !(qz.busy && qz.busy())) {
        var qd = qz.queue, yy = window.scrollY; qz.queue = 0;
        var nz = zoneFor(yy, qd); if (nz) stepZone(nz, qd, yy);
      }
    }
    var sy = SC.mode ? SC.y : window.scrollY;
    if (sy < VH) { renderFilm(now); renderProducts(now); } else pauseWorlds();
    navUpdate(sy);
    renderLab(now, sy); renderLegacy(sy); renderSkin(sy);
    dirty = false;
    requestAnimationFrame(frame);
  }
  overlays(0); markSteps(0);
  setTimeout(function(){ dna.classList.add('drawn'); }, 200);
  requestAnimationFrame(frame);


  /* ================= store: product pages, bag, waitlist ================= */
  var STORE = {cleanser:'cleanser', serum:'serum', sunscreen:'spf', spf:'spf', night:'night', nightcream:'night', ritual:'ritual'};
  document.addEventListener('click', function(e){
    var t = e.target.closest && e.target.closest('[data-open]');
    if (!t) return;
    e.preventDefault(); location.href = productUrl(STORE[t.getAttribute('data-open')] || 'serum');
  });
  var bagBtn = $('bag');
  function bagLabel(){ bagBtn.textContent = 'Bag (' + LUM.cart.count() + ')'; }
  LUM.onCart(bagLabel); bagLabel();
  function locked(){ return document.documentElement.classList.contains('lock'); }
  window.__lumLocked = locked;

  /* ================= waitlist ================= */
  // runs before Shopify's own listener on this form (capture), and stops it for anything that is not an email address
  $('early').addEventListener('submit', function(e){
    e.preventDefault(); e.stopImmediatePropagation();
    var form = this, input = $('contact'), val = input.value.trim(), msg = $('msg'), btn = form.querySelector('button[type=submit]');
    if (!val) { msg.textContent = 'Enter an email address or a WhatsApp number.'; input.focus(); return; }
    var digits = val.replace(/[^0-9]/g, '');
    if (val.indexOf('@') < 0 && digits.length >= 10 && /^[+0-9 ()-]+$/.test(val)) {
      var tel = (LUM.CONFIG.care.tel || '').replace(/[^0-9]/g, '');
      msg.textContent = 'Opening WhatsApp: send the message to join the list.';
      window.open('https://wa.me/' + tel + '?text=' + encodeURIComponent('Please add me to the Lumiryaa waitlist. My WhatsApp number is ' + val + '.'), '_blank', 'noopener');
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val)) { msg.textContent = 'Please check the email address, or enter a WhatsApp number.'; input.focus(); return; }
    btn.disabled = true; msg.textContent = 'Adding you…';
    LUM.sendForm(form).then(function(res){
      // still here after a few seconds: Shopify's spam check is showing its picture puzzle, or it was closed
      if (res === 'challenge') { msg.textContent = 'Finish the quick check to join the list.'; return; }
      if (res === 'ok') { msg.textContent = 'You are on the list.'; $('env').classList.add('open'); form.reset(); }
      else msg.textContent = 'Please check the email address and try again.';
    }).catch(function(){ msg.textContent = 'Something went wrong. Please try again.'; }).then(function(){ btn.disabled = false; });
  }, true);
  // back from Shopify: the envelope opens for the waitlist, not for the footer's newsletter
  if (/[?&]customer_posted=true/.test(location.search)) {
    if (location.hash === '#news') $('msg').textContent = '';
    else $('env').classList.add('open');
  }
}
var L = window.LUM = window.LUM || {};
if (L.addFlow) film(); else (L.ready = L.ready || []).push(film);
})();
