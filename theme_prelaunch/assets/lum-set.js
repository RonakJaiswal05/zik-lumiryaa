/* The Ritual page (snippets/lum-set*.liquid): the shelf scene, the shared ingredients, the films, the week, add to bag.
   The page reads without it: four packs on the shelf, the price, a form that posts to the cart. */
(function(){
  var page = document.querySelector('[data-setpage]'); if (!page) return;
  var $ = function(s, r){ return (r || page).querySelector(s); };
  var $$ = function(s, r){ return Array.prototype.slice.call((r || page).querySelectorAll(s)); };
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- the shelf ---------- */
  var stage = $('[data-stage-set]'), packs = {}, tags = {}, looks = {}, say = $('[data-say]'), drag = $('[data-drag]');
  var SEQ = {am: ['cleanser', 'serum', 'spf'], pm: ['cleanser', 'serum', 'night']}, WORD = {am: 'morning', pm: 'night'};
  var time = 'am', at = '';
  $$('.s-pack').forEach(function(b){ packs[b.dataset.k] = b; });
  $$('.s-tag', stage).forEach(function(t){ tags[t.dataset.k] = t; });
  $$('.s-look').forEach(function(l){ looks[l.dataset.k] = l; });
  var back = $('[data-back]'), arrows = $$('.s-arr'), head = $('.s-head'), sw = $('[data-switch]');
  function off(el, is){ if (is) el.setAttribute('inert', ''); else el.removeAttribute('inert'); }

  function draw(){
    var seq = SEQ[time], was = stage.dataset.on;
    stage.dataset.time = time; stage.dataset.on = at;
    Object.keys(packs).forEach(function(k){
      var n = seq.indexOf(k) + 1, b = packs[k], t = tags[k], l = looks[k];
      if (n) $('.s-n', t).textContent = n;
      t.classList.toggle('in', !!n); t.classList.toggle('out', !n);
      b.classList.toggle('on', k === at); off(b, !!at && k !== at);
      b.setAttribute('aria-label', (n ? 'Step ' + n + ', ' : '') + b.dataset.name + (n ? '' : (k === 'night' ? ', used at night' : ', used in the morning')) + (k === at ? ': back to all four' : ': look closer'));
      l.classList.toggle('was', k === was && k !== at); l.classList.toggle('on', k === at); off(l, k !== at);
      if (n) $('[data-n]', l).textContent = n;
    });
    if (at) stage.style.setProperty('--fx', getComputedStyle(packs[at]).getPropertyValue('--x').trim()); else stage.style.removeProperty('--fx');
    $$('[data-time-to]', sw).forEach(function(b){ b.setAttribute('aria-pressed', b.dataset.timeTo === time ? 'true' : 'false'); });
    off(back, !at); arrows.forEach(function(a){ off(a, !at); });
    if (at) { var i = seq.indexOf(at); arrows[0].setAttribute('aria-label', i > 0 ? 'Previous step' : 'Back to all four'); arrows[1].setAttribute('aria-label', i < 2 ? 'Next step' : time === 'am' ? 'Next: the last step at night' : 'Back to all four'); }
  }
  function tell(){
    if (!at) { say.textContent = 'All four, ' + (time === 'am' ? 'in the morning light.' : 'at night.'); return; }
    var l = looks[at]; say.textContent = 'Step ' + (SEQ[time].indexOf(at) + 1) + ', ' + WORD[time] + '. ' + $('h2', l).textContent.replace(/^\d/, '') + '. ' + $$('.s-doses span', l).map(function(s){ return $('b', s).textContent + ' ' + s.lastChild.textContent; }).join(', ') + '. ' + $('.s-line', l).textContent;
  }
  function look(k){ at = k; draw(); tell(); }
  function setTime(t){
    if (t === time) return; time = t;
    if (at && SEQ[t].indexOf(at) < 0) at = SEQ[t][2];      // the third step is the one that changes
    draw(); tell();
  }
  // forward from the third step of the morning, the light goes down and the third step of the night is there
  function step(d){
    if (!at) { if (d > 0) look(SEQ[time][0]); return; }
    var i = SEQ[time].indexOf(at) + d;
    if (i < 0) look('');
    else if (i < 3) look(SEQ[time][i]);
    else if (time === 'am') { time = 'pm'; look('night'); }
    else look('');
  }
  var moved = 0;
  stage.addEventListener('click', function(e){
    if (moved > 8) { moved = 0; return; }
    var t = e.target.closest('[data-time-to],[data-back],[data-go],.s-pack'); if (!t) return;
    var from = at;
    if (t.dataset.timeTo) setTime(t.dataset.timeTo);
    else if (t.hasAttribute('data-back')) look('');
    else if (t.dataset.go) step(+t.dataset.go);
    else {
      var k = t.dataset.k;
      if (k === at) { look(''); return; }
      if (SEQ[time].indexOf(k) < 0) time = time === 'am' ? 'pm' : 'am';   // a pack that is resting brings its own light
      look(k);
    }
    // the control that was used may have gone: hand the focus on
    if (from && !at && (t === back || t.dataset.go)) packs[from].focus({preventScroll: true});
  });
  stage.addEventListener('keydown', function(e){
    if (e.key === 'Escape' && at) { var k = at; look(''); packs[k].focus({preventScroll: true}); }
    else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      e.preventDefault();
      var held = document.activeElement; step(e.key === 'ArrowRight' ? 1 : -1);
      if (at && held.classList.contains('s-pack')) packs[at].focus({preventScroll: true});
    }
  });
  // swipe: the scene gives a little under the finger, then goes or comes back
  var p = null, raf = 0;
  stage.addEventListener('pointerdown', function(e){ moved = 0; if (e.pointerType === 'mouse' && e.button) return; if (e.target.closest('[data-switch],.s-buy,.s-look a')) return; p = {x: e.clientX, y: e.clientY, id: e.pointerId, dx: 0}; });
  stage.addEventListener('pointermove', function(e){
    if (!p || e.pointerId !== p.id) return;
    p.dx = e.clientX - p.x; moved = Math.max(moved, Math.abs(p.dx));
    if (calm || Math.abs(p.dx) < 8 || raf) return;
    raf = requestAnimationFrame(function(){ raf = 0; if (p) { drag.style.transition = 'none'; drag.style.transform = 'translate3d(' + p.dx * .22 + 'px,0,0)'; } });
  });
  function end(e){
    if (!p || e.pointerId !== p.id) return;
    var dx = p.dx, dy = e.clientY - p.y; p = null; cancelAnimationFrame(raf); raf = 0;
    drag.style.transition = calm ? 'none' : 'transform .6s cubic-bezier(.22,.75,.16,1)'; drag.style.transform = '';
    if (e.type === 'pointerup' && Math.abs(dx) > 44 && Math.abs(dx) > Math.abs(dy)) step(dx < 0 ? 1 : -1);
  }
  stage.addEventListener('pointerup', end); stage.addEventListener('pointercancel', end);
  stage.addEventListener('dragstart', function(e){ e.preventDefault(); });
  // all four stand in a row, then the three of the morning step forward: that is the whole idea, shown once
  function open(){ if (stage.dataset.time === 'all') draw(); }
  if (calm) open(); else Promise.race([
    Promise.all($$('.s-wall .s-am,.s-pack > img', stage).map(function(i){ return i.decode ? i.decode().catch(function(){}) : 0; })),
    new Promise(function(r){ setTimeout(r, 2500); })
  ]).then(function(){ setTimeout(open, 550); });

  /* ---------- what the four share ---------- */
  var share = $('[data-share]');
  if (share) {
    var veils = $$('.s-veil', share), nums = $$('.s-nums li', share), line = $('[data-line]:not(button)', share);
    share.addEventListener('click', function(e){
      var b = e.target.closest('.s-pick button'); if (!b) return;
      $$('.s-pick button', share).forEach(function(x){ x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      b.dataset.has.split(',').forEach(function(n, i){
        veils[i].classList.toggle('on', !n); nums[i].classList.toggle('off', !n);
        if (n) $('b', nums[i]).textContent = n;
      });
      line.textContent = b.dataset.line;
    });
  }

  /* ---------- from leaf to lab: the open film plays once, a tap plays it again ---------- */
  var films = $('[data-films]');
  if (films) {
    var list = $$('.s-film', films), reel = $('[data-reel]', films), cur = -1, seen = false, wide = matchMedia('(min-width: 900px)');
    var place = function(n){
      var open = 58, thin = (100 - open) / (list.length - 1), l = 0;
      list.forEach(function(f, i){ var w = i === n ? open : thin; f.style.setProperty('--l', l.toFixed(3)); l += w; f.style.setProperty('--r', l.toFixed(3)); });
    };
    var play = function(i){
      var f = list[i], v = $('video', f);
      if (calm) return;                                      // the picture stays: the plant
      if (!v.src) { v.src = v.dataset.src; v.muted = true; v.addEventListener('playing', function(){ f.classList.add('live'); }); }
      v.currentTime = 0; var r = v.play(); if (r && r.catch) r.catch(function(){});
    };
    var show = function(i, again){
      if (i === cur && !again) return;
      if (cur >= 0 && i !== cur) { $('video', list[cur]).pause(); list[cur].classList.remove('live'); }
      cur = i; place(i);
      list.forEach(function(f, n){ f.classList.toggle('on', n === i); $('.s-film-b', f).setAttribute('aria-pressed', n === i ? 'true' : 'false'); });
      if (seen) play(i);
    };
    place(0);
    films.addEventListener('click', function(e){ var b = e.target.closest('.s-film-b'); if (b) show(+b.closest('.s-film').dataset.i, true); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function(es, io){ if (!es[es.length - 1].isIntersecting) return; seen = true; io.disconnect(); if (wide.matches || cur < 0) show(Math.max(0, cur), true); }, {rootMargin: '0px 0px -35%'}).observe(reel);
      // on a phone the film that has been swiped into view is the one that plays
      var row = new IntersectionObserver(function(es){ if (wide.matches || !seen) return; es.forEach(function(x){ if (x.isIntersecting) show(+x.target.dataset.i); }); }, {root: reel, threshold: .75});
      list.forEach(function(f){ row.observe(f); });
    }
  }

  /* ---------- the week: two nights in a row are never both lit, so three is the most ---------- */
  var week = $('[data-week]');
  if (week) {
    var nights = $$('.s-night', week), out = $('[data-weeksay]', week);
    var isOn = function(b){ return b.getAttribute('aria-pressed') === 'true'; }, set = function(b, v){ b.setAttribute('aria-pressed', v ? 'true' : 'false'); };
    week.addEventListener('click', function(e){
      var b = e.target.closest('.s-night'); if (!b) return;
      var i = nights.indexOf(b), n = nights.length;
      if (isOn(b)) set(b, false);
      else { set(b, true); set(nights[(i + 1) % n], false); set(nights[(i + n - 1) % n], false); }
      var d = nights.filter(isOn).map(function(x){ return x.dataset.d; });
      out.textContent = d.length > 1 ? d.slice(0, -1).join(', ') + ' and ' + d[d.length - 1] + '. On the other nights, stop at the serum.'
        : d.length ? d[0] + '. Choose one or two more, with a night between.' : 'Choose two or three nights, with a night between.';
    });
  }

  /* ---------- add to bag, and the bar that follows once the first button is out of sight ---------- */
  var bar = document.querySelector('[data-setbar]'), form = $('[data-setform]'), main = form && $('[data-setbuy]', form);
  function add(b){
    var L = window.LUM || {}, it = L.item && L.item('ritual');
    if (it && it.vid && L.addFlow) L.addFlow('ritual', 1, b);
    else HTMLFormElement.prototype.submit.call(form);     // the bag drawer does not know the set yet: the plain cart takes it
  }
  if (form) {
    form.addEventListener('submit', function(e){ e.preventDefault(); add(main); });
    [page, bar].forEach(function(r){ if (r) r.addEventListener('click', function(e){ var b = e.target.closest('[data-setbuy]'); if (b && b !== main) add(b); }); });
  }
  if (bar && main && 'IntersectionObserver' in window) {
    var vis = new Map(), watch = [main].concat($$('.s-close [data-setbuy]'));
    var io = new IntersectionObserver(function(es){
      es.forEach(function(x){ vis.set(x.target, x.isIntersecting); });
      var on = !watch.some(function(w){ return vis.get(w); });
      bar.classList.toggle('on', on); bar.setAttribute('aria-hidden', on ? 'false' : 'true'); off(bar, !on);
    }, {rootMargin: '-60px 0px 0px'});
    watch.forEach(function(w){ io.observe(w); });
  }
})();
