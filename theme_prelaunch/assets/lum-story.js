/* Our story (sections/page-story.liquid): the line, the pinned scenes, the print that turns, and touch that brings colour.
   Scroll work: positions are measured once (and again when the page changes size); a frame only reads scrollY and writes
   transforms. Scenes off the screen cost nothing. */
(function () {
  var root = document.getElementById('story');
  if (!root) return;
  var on = root.classList.contains('on');
  var calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var ease = function (t) { return 1 - Math.pow(1 - t, 3); };
  var soft = function (t) { return t * t * (3 - 2 * t); };
  var mid = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

  /* ---------- touch brings colour ----------
     A small mask is painted where the visitor touches and blooms for half a second; the colour photograph shows through it. */
  function Warm(box) {
    var base = $('img', box), col = $('.st-c', box), name = box.dataset.warm, btn = $('[data-see="' + name + '"]');
    var cv, cx, mk, mx, W = 0, H = 0, S = 1, marks = [], full = null, run = 0, done = false, last = null, grid = {}, seen = false;
    var words = [btn.textContent, 'Back to the print'];
    btn.hidden = false;
    function size() {
      var w = box.clientWidth, h = box.clientHeight;
      if (!cv) {
        cv = document.createElement('canvas'); cx = cv.getContext('2d'); mk = document.createElement('canvas'); mx = mk.getContext('2d');
        box.appendChild(cv);
      }
      if (w === W && h === H) return;
      W = w; H = h; S = Math.min(devicePixelRatio || 1, 1.5, 1700 / Math.max(w, h));
      cv.width = Math.round(w * S); cv.height = Math.round(h * S); mk.width = Math.round(w / 6); mk.height = Math.round(h / 6);
      marks = []; grid = {}; run = 0;
    }
    function ready() { return col.complete && col.naturalWidth; }
    function draw() {
      var iw = col.naturalWidth, ih = col.naturalHeight, k = Math.max(cv.width / iw, cv.height / ih), p = getComputedStyle(base).objectPosition.split(' ');
      var dx = (cv.width - iw * k) * parseFloat(p[0]) / 100, dy = (cv.height - ih * k) * parseFloat(p[1]) / 100;
      cx.globalCompositeOperation = 'copy'; cx.drawImage(mk, 0, 0, cv.width, cv.height);
      cx.globalCompositeOperation = 'source-in'; cx.drawImage(col, dx, dy, iw * k, ih * k);
    }
    function blob(x, y, r, a) {
      var g = mx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, 'rgba(0,0,0,' + a + ')'); g.addColorStop(.5, 'rgba(0,0,0,' + a * .62 + ')'); g.addColorStop(1, 'rgba(0,0,0,0)');
      mx.fillStyle = g; mx.beginPath(); mx.arc(x, y, r, 0, 7); mx.fill();
    }
    function frame(t) {
      var live = false;
      marks = marks.filter(function (m) {
        if (!m.t) m.t = t;
        var a = (t - m.t) / 620; if (a < 0) { live = true; return true; }
        blob(m.x / 6, m.y / 6, Math.max(2, m.r / 6 * ease(Math.min(a, 1))), .2);
        return a < 1;
      });
      if (full) {
        if (!full.t) full.t = t;
        var a = Math.min((t - full.t) / 1500, 1), r = Math.hypot(W, H) / 6 * 1.35;
        blob(full.x / 6, full.y / 6, Math.max(2, r * mid(a)), .5);
        if (a === 1) { full = null; settle(); }
      }
      if (!done) draw();
      if (marks.length || full || live) requestAnimationFrame(frame); else run = 0;
    }
    function go() { if (!run) { run = 1; requestAnimationFrame(frame); } }
    function settle() { done = true; marks = []; col.classList.add('is-on'); setTimeout(function () { if (done && cx) cx.clearRect(0, 0, cv.width, cv.height); }, 500); }
    function label(v) { btn.classList.toggle('is-on', v); btn.textContent = words[v ? 1 : 0]; }
    function mark(x, y, r) {
      if (done || full || !ready()) return;
      size();
      if (last && Math.hypot(x - last.x, y - last.y) < r * .22) return;
      last = { x: x, y: y }; marks.push({ x: x, y: y, r: r }); go();
      // most of the picture is warm: the rest follows by itself
      for (var i = 0; i < 12; i++) for (var j = 0; j < 8; j++) if (Math.hypot((i + .5) / 12 * W - x, (j + .5) / 8 * H - y) < r * .6) grid[i + '.' + j] = 1;
      if (Object.keys(grid).length > 52) fill(x, y);
    }
    function fill(x, y) {
      if (done || full) return;
      label(true);
      if (calm || !ready()) { done = true; col.classList.add('is-on'); return; }
      size(); full = { x: x, y: y }; go();
    }
    function empty() { done = false; full = null; marks = []; grid = {}; last = null; label(false); col.classList.remove('is-on'); if (mx) { mx.clearRect(0, 0, mk.width, mk.height); cx.clearRect(0, 0, cv.width, cv.height); } }
    btn.addEventListener('click', function () {
      if (done || full) return empty();
      var b = box.getBoundingClientRect(), c = btn.getBoundingClientRect();
      fill(clamp(c.left + c.width / 2 - b.left, 0, b.width), clamp(c.top - b.top, 0, b.height));
    });
    function at(e) { var b = box.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; }
    var R = function () { return clamp(Math.min(box.clientWidth, box.clientHeight) * .34, 110, 300); };
    var down = null;
    if (!calm) box.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse' || down) { var p = at(e); mark(p[0], p[1], R()); } });
    box.addEventListener('pointerdown', function (e) { down = at(e); if (e.pointerType !== 'mouse' && !calm) mark(down[0], down[1], R() * .8); });
    box.addEventListener('pointercancel', function () { down = null; });
    box.addEventListener('pointerup', function (e) { var p = at(e); if (down && Math.hypot(p[0] - down[0], p[1] - down[1]) < 10) fill(p[0], p[1]); down = null; });
    box.addEventListener('pointerleave', function () { down = null; last = null; });
    addEventListener('resize', function () { if (cv && !done && box.clientWidth !== W) { empty(); size(); } });
    this.mark = mark; this.R = R; this.box = box;
    this.later = function (x, y, r, ms) { setTimeout(function () { last = null; mark(x, y, r); }, ms); };
    this.idle = function () { return !done && !full && !Object.keys(grid).length; };
    this.whenReady = function (f) { if (ready()) f(); else col.addEventListener('load', f, { once: true }); };
  }
  var warm = {};
  root.querySelectorAll('[data-warm]').forEach(function (b) { warm[b.dataset.warm] = new Warm(b); });

  /* the family: on a phone the photograph is wider than the screen, and colour follows as you swipe across it */
  var pan = $('[data-pan]'), fam = warm.family;
  if (pan && fam) {
    var wide = function () { return pan.scrollWidth - pan.clientWidth; };
    if (wide() > 8) {
      pan.scrollLeft = wide() * .62;
      var from = pan.scrollLeft;
      if (!calm) pan.addEventListener('scroll', function () {
        if (Math.abs(pan.scrollLeft - from) < 6) return;
        fam.mark(pan.scrollLeft + pan.clientWidth / 2, pan.clientHeight * .42, pan.clientHeight * .5);
      }, { passive: true });
    }
    // one warm touch to start with, on the grandfather in the middle
    if (!calm) fam.whenReady(function () {
      if (!fam.idle()) return;
      var b = fam.box, r = Math.min(b.clientHeight, b.clientWidth) * .3;
      fam.later(b.clientWidth * .6, b.clientHeight * .47, r, 900);
    });
  }

  /* ---------- the print turns over ---------- */
  var print = $('[data-print]'), leaf = $('.st-leaf'), turn = $('[data-turn]'), turned = false, own = false, ang = 0;
  function face(v, base) {
    turned = v; turn.classList.toggle('is-on', v); turn.textContent = v ? 'Turn it back' : 'Turn the photograph over';
    print.classList.toggle('is-turned', v);
    // keep turning the way the hand was going
    ang = base === undefined ? (v ? -180 : 0) : base; leaf.style.transform = calm ? '' : 'rotateY(' + ang + 'deg)';
  }
  if (print) {
    turn.hidden = false;
    turn.addEventListener('click', function () { own = true; face(!turned); });
    var g = null;
    print.addEventListener('pointerdown', function (e) { if (e.button) return; g = { x: e.clientX, a: ang, w: print.clientWidth, m: 0 }; });
    print.addEventListener('pointermove', function (e) {
      if (!g || calm) return;
      var d = e.clientX - g.x; if (!g.m && Math.abs(d) < 6) return;
      if (!g.m) { g.m = 1; try { print.setPointerCapture(e.pointerId); } catch (x) {} leaf.classList.add('is-held'); }
      g.now = g.a + clamp(d / g.w, -1, 1) * 180; leaf.style.transform = 'rotateY(' + g.now + 'deg)';
    });
    var let_ = function (e) {
      if (!g) return; var s = g; g = null; leaf.classList.remove('is-held');
      if (s.m) { own = true; var n = Math.round((s.now + (s.now - s.a) * .35) / 180) * 180; n = clamp(n, s.a - 180, s.a + 180); face(Math.abs(n / 180) % 2 === 1, n); }
      else if (e.type === 'pointerup') { own = true; face(!turned); }
    };
    print.addEventListener('pointerup', let_); print.addEventListener('pointercancel', let_);
  }
  if (!on) return;

  /* ---------- the scenes ----------
     One pinned view. t is how far the visitor has scrolled into it, in screens; every scene has its stretch of t. */
  var run = $('.st-run'), law = $('.st-law'), sci = $('.st-sci'), rad = $('.st-rad'), all = $('.st-all');
  var line1 = $('.st-ln', law), line5 = $('.st-ln', all), track = $('.st-track'), rise = $('.st-rise'), riseImg = $('img', rise);
  var pic3 = $('.st-pic', sci), pic4 = $('.st-pic', rad), vh, vw, w, at, F, T, top0, len, pad, endS, at5, yBig, yEnd, t = -9, up = matchMedia('(max-width:760px),(max-width:1100px) and (orientation:portrait)');
  function measure() {
    var word = $('.st-word', sci);
    vh = law.offsetHeight; vw = root.clientWidth; top0 = run.getBoundingClientRect().top + scrollY; len = run.offsetHeight / vh - 1;
    w = parseFloat(getComputedStyle(word).fontSize); at = word.offsetTop; pad = word.offsetLeft;
    F = parseFloat(getComputedStyle(track).fontSize); T = track.offsetWidth;
    endS = (vw - pad * 2) / T; at5 = [1, 2, 3].map(function (i) { return track.children[i].offsetLeft; });
    yBig = Math.max(vh * (up.matches ? .28 : .17), 72 + F * .3); yEnd = vh * (up.matches ? .42 : .4);
    t = -9; frame();
  }
  function put(el, v) { if (el._t !== v) el.style.transform = el._t = v; }
  function wipe(el, p) { var v = p >= 1 ? 'none' : 'inset(0 ' + (100 - p * 100).toFixed(2) + '% 0 0)'; if (el._c !== v) el.style.clipPath = el._c = v; }
  // a scene's words leave just before the next scene is drawn over them, so two words are never half and half
  function leave(el, p) { var v = p >= 1 ? '0' : p <= 0 ? '' : (1 - p).toFixed(3); if (el._o === v) return; el._o = v; el.querySelectorAll('.st-word,.st-say,.st-see').forEach(function (x) { x.style.opacity = v; }); }
  function part(a, b) { return clamp((t - a) / (b - a), 0, 1); }
  function frame() {
    tick = 0;
    var n = (scrollY - top0) / vh; if (n < -1) n = -1; if (n > len) n = len;
    if (n === t) return; t = n;
    // the grandfather: the line draws itself across as he comes in, and his print settles on it; later it turns by itself
    var e = part(-1, 0);
    put(line1, 'scaleX(' + part(-.55, .02).toFixed(4) + ')');
    put(print, 'translate3d(0,' + ((1 - e) * 70).toFixed(1) + 'px,0) rotate(' + (-8 + 6 * ease(e)).toFixed(2) + 'deg)');
    if (!own) { if (t > .5 && !turned) face(true); else if (t < .3 && turned) face(false); }
    leave(law, part(.98, 1.2)); leave(sci, part(2.0, 2.16)); leave(rad, part(3.55, 3.71));
    // the father, then the founders, drawn over from the left
    var p = part(.95, 1.55); wipe(sci, p); put(pic3, 'translate3d(' + ((p - 1) * 4).toFixed(2) + '%,0,0) scale(' + (1.1 - .1 * part(.95, 2.8)).toFixed(4) + ')');
    p = part(2.15, 2.75); wipe(rad, p); put(pic4, 'translate3d(' + ((p - 1) * 4).toFixed(2) + '%,0,0)');
    var d = ((1 - mid(part(2.7, 3.45))) * (at + vh * .22)).toFixed(1);
    put(rise, 'translate3d(0,' + d + 'px,0)'); put(riseImg, 'translate3d(0,' + -d + 'px,0)');
    // the three words: at the size of the line so far, then close, along the line, and back until all of it fits
    wipe(all, part(3.7, 4.25));
    if (t > 3.6) {
      var near = mid(part(4.25, 4.75)), g1 = soft(part(4.85, 5.45)), g2 = soft(part(5.55, 6.15)), back = mid(part(6.2, 6.8)), s0 = w / F;
      var s = s0 + (1 - s0) * near + (endS - 1) * back, x = pad - at5[0] * near - (at5[1] - at5[0]) * g1 - (at5[2] - at5[1]) * g2, y = at + (yBig - at) * near + (yEnd - yBig) * back;
      x += (pad - x) * back;
      put(track, 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0) scale(' + s.toFixed(5) + ')');
      put(line5, 'translate3d(0,' + (y + F * s * .112).toFixed(1) + 'px,0) scaleY(' + (F * s / w).toFixed(4) + ')');
      track.classList.toggle('is-near', near < .5); track.classList.toggle('is-far', back > .35);
    }
  }
  var tick = 0;
  addEventListener('scroll', function () { if (!tick) tick = requestAnimationFrame(frame); }, { passive: true });
  new ResizeObserver(measure).observe(root);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
  measure();
  // the photographs are fetched and unpacked while the family is still on the screen, so no scene stutters as it arrives
  var ahead = function () { $('.st-view').querySelectorAll('img').forEach(function (i) { i.loading = 'eager'; if (i.decode) i.decode().catch(function () {}); }); };
  var soon = function () { removeEventListener('scroll', soon); (window.requestIdleCallback || setTimeout)(ahead); };
  addEventListener('scroll', soon, { passive: true }); setTimeout(soon, 2500);
  // a scene that is reached with the keyboard comes into view
  $('.st-view').addEventListener('focusin', function (e) {
    var s = e.target.closest('.st-stage'), a = s && +s.dataset.at; if (!s || !e.target.matches(':focus-visible')) return;
    if (Math.abs(t - a) > .45) scrollTo({ top: top0 + a * vh, behavior: 'instant' });
  });
})();
