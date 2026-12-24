/* Product page behaviour (sections/main-product.liquid): gallery with full-screen view, lazy 3D and film, quantity, add to bag and
   the buy bar; the portrait to touch, the actives one at a time, the steps, the seven nights and the shelf by morning and night.
   The page works without it: the gallery and the steps scroll, pictures link to their large file, folds are native, the form
   posts to the cart. Runs once assets/lum-site.js has booted. Only transform and opacity move; layout is read on a choice, never
   while scrolling. */
(function(){
  function boot(){
    var L = window.LUM, $ = L.$, $$ = L.$$;
    var pdp = $('[data-pdp]'); if (!pdp) return;
    var id = pdp.getAttribute('data-key'), qty = 1;
    var calm = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 899px)');

    /* ---------- gallery ---------- */
    var gal = $('[data-gal]', pdp), track = $('[data-track]', pdp), cur = 0;
    var slides = track ? $$('[data-slide]', track) : [], thumbs = gal ? $$('[data-gi]', gal) : [];
    var dots = gal ? $$('.p-dots i', gal) : [], nav = $('[data-gnav]', pdp), say = $('[data-gsay]', pdp), thumbBox = $('[data-thumbs]', pdp);
    function wake(i){
      slides.forEach(function(s, j){
        var film = $('video', s);
        if (film) {
          if (j === i) {
            if ((film.dataset.f || film.dataset.v) && !film.getAttribute('src')) film.src = film.dataset.f || L.vsrc(film.dataset.v);
            var pb = $('[data-pause]', s);
            if (calm) film.controls = true; else { if (pb) pb.hidden = false; paused(s, false); var p = film.play(); if (p && p.catch) p.catch(function(){ paused(s, true); }); }
          } else film.pause();
        }
        var cv = $('canvas[data-spin]', s);
        if (cv && j === i && !cv._on) {
          cv._on = true; L.spin(cv, cv.dataset.spin);
          // the poster stays until the first frame is drawn (the canvas takes the size of the frames then)
          var w = cv.width, t = setInterval(function(){ if (cv.width !== w) { clearInterval(t); s.classList.add('live'); } }, 120);
        }
      });
    }
    function paused(s, is){ var b = $('[data-pause]', s); if (!b) return; b.classList.toggle('off', is); b.setAttribute('aria-label', is ? 'Play the film' : 'Pause the film'); }
    if (gal) gal.addEventListener('click', function(e){
      var b = e.target.closest('[data-pause]'); if (!b) return;
      var s = b.closest('[data-slide]'), f = $('video', s), stop = !f.paused;
      if (stop) f.pause(); else f.play(); paused(s, stop);
    });
    function mark(i, quiet){
      cur = i;
      thumbs.forEach(function(b, j){
        if (j === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
        if (j === i && thumbBox) thumbBox.scrollTo({top: b.offsetTop - thumbBox.clientHeight / 2 + 36, behavior: calm ? 'auto' : 'smooth'});
      });
      dots.forEach(function(d, j){ d.classList.toggle('on', j === i); });
      if (nav) { $('[data-go="-1"]', nav).disabled = i === 0; $('[data-go="1"]', nav).disabled = i === slides.length - 1; $('[data-full]', nav).hidden = !$('[data-zoom]', slides[i]); }
      if (say && !quiet) say.textContent = 'Picture ' + (i + 1) + ' of ' + slides.length;
      wake(i);
    }
    function go(i, jump){ i = Math.max(0, Math.min(slides.length - 1, i)); track.scrollTo({left: i * track.clientWidth, behavior: calm || jump ? 'auto' : 'smooth'}); }
    if (slides.length > 1) {
      if (nav) nav.hidden = false;
      var tick = 0;
      track.addEventListener('scroll', function(){ clearTimeout(tick); tick = setTimeout(function(){ var i = Math.round(track.scrollLeft / track.clientWidth); if (i !== cur) mark(i); }, 60); }, {passive:true});
      gal.addEventListener('click', function(e){
        var b = e.target.closest('[data-gi],[data-go],[data-full],[data-gk]'); if (!b) return;
        if (b.hasAttribute('data-gk')) go(+b.dataset.gk, true);
        else if (b.hasAttribute('data-gi')) go(+b.dataset.gi, Math.abs(+b.dataset.gi - cur) > 1);
        else if (b.hasAttribute('data-go')) go(cur + +b.dataset.go);
        else view(cur);
      });
      track.addEventListener('keydown', function(e){
        if (e.target.tagName === 'CANVAS' || (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft')) return;
        e.preventDefault(); go(cur + (e.key === 'ArrowRight' ? 1 : -1));
      });
      addEventListener('resize', function(){ go(cur, true); fit(); });
      mark(0, true);
    }
    function fit(){ if (thumbBox && track) thumbBox.style.setProperty('--sh', track.clientHeight + 'px'); }
    fit();

    /* ---------- full screen, so text in a picture can be read ---------- */
    var dlg, pics = track ? $$('[data-zoom]', track) : [], at = 0;
    function build(){
      dlg = document.createElement('dialog'); dlg.className = 'p-view'; dlg.setAttribute('aria-label', 'Pictures, full screen');
      dlg.innerHTML = '<header><p aria-live="polite"></p>' +
        '<button type="button" data-v="z" aria-label="Zoom in" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L20 20M10.5 8v5M8 10.5h5"/></svg></button>' +
        '<button type="button" data-v="-1" aria-label="Previous picture"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 5.5L8 12l6.5 6.5"/></svg></button>' +
        '<button type="button" data-v="1" aria-label="Next picture"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 5.5L16 12l-6.5 6.5"/></svg></button>' +
        '<button type="button" data-v="x" aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></header><div class="p-pan" tabindex="0" role="group" aria-label="Picture"><img alt=""></div>';
      document.body.appendChild(dlg);
      dlg.addEventListener('click', function(e){
        var b = e.target.closest('[data-v]');
        if (b) { var v = b.dataset.v; if (v === 'x') dlg.close(); else if (v === 'z') zoom(); else put(at + +v); }
        else if (e.target.tagName === 'IMG') zoom(e);
      });
      dlg.addEventListener('keydown', function(e){
        if (dlg.classList.contains('big')) return;
        if (e.key === 'ArrowRight') put(at + 1); else if (e.key === 'ArrowLeft') put(at - 1);
      });
      dlg.addEventListener('close', function(){ document.documentElement.classList.remove('lock'); go(slides.indexOf(pics[at].closest('[data-slide]')), true); });
    }
    function zoom(e){
      var pan = $('.p-pan', dlg), img = $('img', dlg), r = img.getBoundingClientRect();
      var x = e ? (e.clientX - r.left) / r.width : .5, y = e ? (e.clientY - r.top) / r.height : .5;
      var on = dlg.classList.toggle('big');
      $('[data-v="z"]', dlg).setAttribute('aria-pressed', on ? 'true' : 'false');
      $('[data-v="z"]', dlg).setAttribute('aria-label', on ? 'Zoom out' : 'Zoom in');
      if (on) { pan.scrollLeft = x * img.offsetWidth - pan.clientWidth / 2; pan.scrollTop = y * img.offsetHeight - pan.clientHeight / 2; }
    }
    function put(i){
      at = Math.max(0, Math.min(pics.length - 1, i));
      if (dlg.classList.contains('big')) zoom();
      var small = $('img', pics[at]), img = $('img', dlg);
      img.src = pics[at].href; img.alt = small ? small.alt : '';
      $('p', dlg).textContent = (at + 1) + ' of ' + pics.length + '. ' + img.alt;
      $('[data-v="-1"]', dlg).disabled = at === 0; $('[data-v="1"]', dlg).disabled = at === pics.length - 1;
    }
    function view(i){
      var a = slides[i] ? $('[data-zoom]', slides[i]) : null; if (!a) return;
      if (!dlg) build();
      put(pics.indexOf(a)); document.documentElement.classList.add('lock'); dlg.showModal();
    }
    if (track && window.HTMLDialogElement) track.addEventListener('click', function(e){
      var a = e.target.closest('[data-zoom]'); if (!a || e.metaKey || e.ctrlKey) return;
      e.preventDefault(); view(slides.indexOf(a.closest('[data-slide]')));
    });

    /* ---------- quantity and add ---------- */
    var form = $('[data-buyform]', pdp), qin = $('[data-qin]', pdp), qv = $('[data-qv]', pdp);
    function setQ(n){ qty = Math.max(1, Math.min(10, n)); qv.textContent = qty; if (qin) qin.value = qty; $('[data-q="-1"]', form).disabled = qty === 1; $('[data-q="1"]', form).disabled = qty === 10; }
    function add(btn){
      var it = L.item(id);
      if (it && (it.vid || it.demo)) L.addFlow(id, qty, btn);   // demo: a preview of a product that is not on sale yet
      else HTMLFormElement.prototype.submit.call(form);   // the bag drawer does not know this product: use the plain cart
    }
    if (form) {
      setQ(1);
      form.addEventListener('click', function(e){ var b = e.target.closest('[data-q]'); if (b) setQ(qty + +b.dataset.q); });
      form.addEventListener('submit', function(e){ e.preventDefault(); add($('[data-buy]', form)); });
    }

    /* ---------- buy bar: there whenever the main button is not on screen ---------- */
    var bar = $('[data-sticky]'), main = $('[data-buy]', pdp);
    if (bar && main) {
      $('[data-sbuy]', bar).addEventListener('click', function(){ add(this); });
      if ('IntersectionObserver' in window) new IntersectionObserver(function(es){
        var on = !es[es.length - 1].isIntersecting;
        bar.classList.toggle('on', on); bar.setAttribute('aria-hidden', on ? 'false' : 'true');
        if (on) bar.removeAttribute('inert'); else bar.setAttribute('inert', '');
      }, {rootMargin: '-60px 0px 0px'}).observe(main);
    }

    /* ---------- one row of answers: a tap opens one, a second tap closes it ---------- */
    $$('[data-fx]', pdp).forEach(function(fx){
      var bs = $$('[aria-controls]', fx);
      fx.addEventListener('click', function(e){
        var b = e.target.closest('[aria-controls]'); if (!b) return;
        var open = b.getAttribute('aria-expanded') !== 'true';
        bs.forEach(function(x){
          var on = open && x === b;
          x.setAttribute('aria-expanded', on ? 'true' : 'false'); document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
        });
      });
    });

    /* a sideways swipe on a picture that does not scroll: next or previous */
    function swipe(el, fn){
      var x = 0, y = 0, on = false;
      el.addEventListener('pointerdown', function(e){ on = e.isPrimary && e.pointerType !== 'mouse'; x = e.clientX; y = e.clientY; });
      el.addEventListener('pointerup', function(e){
        if (!on) return; on = false;
        var dx = e.clientX - x, dy = e.clientY - y;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.4) { el._swiped = Date.now(); fn(dx < 0 ? 1 : -1); }
      });
      el.addEventListener('pointercancel', function(){ on = false; });
    }
    function justSwiped(el){ return Date.now() - (el._swiped || 0) < 350; }
    /* moves a picture inside its frame so that a place in it (parts of its width and height) comes to rest at fx, fy of the frame */
    function closer(pic, frame, x, y, z, fx, fy){
      var w = pic.offsetWidth, h = pic.offsetHeight, l = pic.offsetLeft, t = pic.offsetTop, fw = frame.clientWidth, fh = frame.clientHeight;
      var tx = Math.min(-l, Math.max(fw - l - w * z, fw * fx - l - x * w * z)), ty = Math.min(-t, Math.max(fh - t - h * z, fh * fy - t - y * h * z));
      pic.style.setProperty('--z', z);
      pic.style.transform = 'translate3d(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px,0) scale(' + z + ')';
    }

    /* ---------- the portrait to touch ---------- */
    $$('[data-touch]', pdp).forEach(function(root){
      var frame = $('[data-frame]', root), pic = $('[data-pic]', root), pts = $$('[data-pt]', root), rows = $$('[data-row]', root);
      var says = $$('[data-by]', root), hint = $('[data-hint]', root), out = $('[data-out]', root), at = -1;
      function look(){
        if (at < 0) { pic.style.transform = ''; pic.style.removeProperty('--z'); return; }
        var d = pts[at].dataset; closer(pic, frame, +d.x, +d.y, +d.z, .52, small.matches ? .48 : .46);
      }
      function pick(i){
        at = i;
        pts.forEach(function(p, j){ p.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
        rows.forEach(function(b, j){ b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
        says.forEach(function(u, j){ u.hidden = j !== i; });
        if (hint) hint.hidden = i >= 0;
        out.hidden = i < 0; root.classList.remove('go'); look();
      }
      root.addEventListener('click', function(e){
        if (justSwiped(frame)) return;
        var b = e.target.closest('[data-pt],[data-row],[data-out]');
        if (!b) { if (at >= 0 && frame.contains(e.target)) pick(-1); return; }
        if (b.hasAttribute('data-out')) { var was = at; pick(-1); if (rows[was]) rows[was].focus({preventScroll:true}); return; }
        var i = +(b.dataset.pt || b.dataset.row); pick(i === at ? -1 : i);
      });
      root.addEventListener('keydown', function(e){ if (e.key === 'Escape' && at >= 0) pick(-1); });
      rows.forEach(function(b, j){
        b.addEventListener('pointerenter', function(){ pts[j].classList.add('near'); }); b.addEventListener('pointerleave', function(){ pts[j].classList.remove('near'); });
      });
      swipe(frame, function(d){ pick(at < 0 ? (d > 0 ? 0 : pts.length - 1) : (at + d + pts.length) % pts.length); });
      addEventListener('resize', function(){ if (at >= 0) look(); });
      if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function(es){ if (es[0].isIntersecting) { io.disconnect(); if (at < 0) root.classList.add('go'); } }, {threshold:.45}); io.observe(frame); }
    });

    /* ---------- the actives, one at a time ---------- */
    $$('[data-explore]', pdp).forEach(function(root){
      var tabs = $$('[role=tab]', root), rail = $('[data-xrail]', root), stage = $('[data-xstage]', root), pic = $('[data-xpic]', root), at = 0;
      var panels = tabs.map(function(t){ return document.getElementById(t.getAttribute('aria-controls')); });
      function pick(i, focus){
        i = (i + tabs.length) % tabs.length; if (i === at) return;
        stage.style.setProperty('--from', i > at ? 1 : -1);
        tabs[at].setAttribute('aria-selected', 'false'); tabs[at].tabIndex = -1; panels[at].classList.remove('on');
        at = i; tabs[i].setAttribute('aria-selected', 'true'); tabs[i].tabIndex = 0; panels[i].classList.add('on');
        if (focus) tabs[i].focus({preventScroll:true});
        if (rail.scrollWidth > rail.clientWidth + 4) rail.scrollTo({left: tabs[i].offsetLeft - rail.clientWidth / 2 + tabs[i].offsetWidth / 2, behavior: calm ? 'auto' : 'smooth'});
        if (pic) {
          var f = tabs[i].dataset.f.split(':'), z = +f[2], w = pic.offsetWidth, h = pic.offsetHeight, fw = pic.parentNode.clientWidth, fh = pic.parentNode.clientHeight;
          var mx = (w * z - fw) / 2, my = (h * z - fh) / 2;   // as far as the picture can go before its edge shows
          var x = Math.max(-mx, Math.min(mx, (.5 - f[0]) * w * z)), y = Math.max(-my, Math.min(my, (.5 - f[1]) * h * z));
          pic.style.transform = 'translate(-50%,-50%) translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0) scale(' + z + ')';
        }
      }
      root.addEventListener('click', function(e){
        var t = e.target.closest('[role=tab],[data-xgo]'); if (!t) return;
        if (t.hasAttribute('data-xgo')) pick(at + +t.dataset.xgo); else pick(tabs.indexOf(t));
      });
      rail.addEventListener('keydown', function(e){
        var n = {ArrowRight: at + 1, ArrowDown: at + 1, ArrowLeft: at - 1, ArrowUp: at - 1, Home: 0, End: tabs.length - 1}[e.key];
        if (n === undefined) return; e.preventDefault(); pick(n, true);
      });
      swipe($('.p-x-top', root), function(d){ pick(at + d); });
    });

    /* ---------- the steps: swipe, or tap a number ---------- */
    $$('[data-steps]', pdp).forEach(function(root){
      var tr = $('[data-strack]', root), li = tr ? $$('li', tr) : [], bs = $$('[data-sgo]', root), at = 0; if (li.length < 2) return;
      function to(i){ i = Math.max(0, Math.min(li.length - 1, i)); tr.scrollTo({left: li[i].offsetLeft - li[0].offsetLeft, behavior: calm ? 'auto' : 'smooth'}); }
      root.addEventListener('click', function(e){ var b = e.target.closest('[data-sgo]'); if (b) to(+b.dataset.sgo); });
      tr.addEventListener('keydown', function(e){ if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return; e.preventDefault(); to(at + (e.key === 'ArrowRight' ? 1 : -1)); });
      if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function(es){
        es.forEach(function(x){ if (!x.isIntersecting) return; at = li.indexOf(x.target); bs.forEach(function(b, j){ if (j === at) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); }); });
      }, {root: tr, threshold: .7}); li.forEach(function(x){ io.observe(x); }); }
    });

    /* ---------- how often: seven nights ---------- */
    $$('[data-nights]', pdp).forEach(function(root){
      var bs = $$('[data-ns]', root), say = $('[data-nsay]', root);
      root.addEventListener('click', function(e){
        var b = e.target.closest('[data-ns]'); if (!b) return;
        root.dataset.state = b.dataset.ns; bs.forEach(function(x){ x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        say.textContent = b.dataset.ns === '4' ? 'Gradually, as your skin gets used to it' : 'On alternate nights, to begin';
      });
    });

    /* ---------- the shelf, morning and night ---------- */
    $$('[data-day]', pdp).forEach(function(root){
      var bs = $$('[data-part]', root);
      root.addEventListener('click', function(e){
        var b = e.target.closest('[data-part]'); if (!b) return;
        var p = b.dataset.part; root.dataset.now = p;
        bs.forEach(function(x){ x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        $$('[data-in]', root).forEach(function(x){ x.hidden = x.dataset.in !== p; });
        $$('[data-set-of]', root).forEach(function(x){ var on = x.dataset.setOf === p; x.classList.toggle('on', on); if (on) x.removeAttribute('inert'); else x.setAttribute('inert', ''); });
      });
    });

    /* ---------- topics and stages: one at a time (native tabs: click, arrows, Home, End) ---------- */
    $$('[data-tabs]', pdp).forEach(function(root){
      var tabs = $$('[role=tab]', root), panels = tabs.map(function(t){ return document.getElementById(t.getAttribute('aria-controls')); });
      function pick(i, focus){
        i = (i + tabs.length) % tabs.length;
        tabs.forEach(function(t, j){ var on = j === i; t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1; panels[j].classList.toggle('on', on); });
        root.style.setProperty('--at', i); if (focus) tabs[i].focus({preventScroll:true});
      }
      root.addEventListener('click', function(e){ var t = e.target.closest('[role=tab]'); if (t) pick(tabs.indexOf(t)); });
      root.addEventListener('keydown', function(e){
        var at = tabs.indexOf(e.target); if (at < 0) return;
        var n = {ArrowRight: at + 1, ArrowLeft: at - 1, Home: 0, End: tabs.length - 1}[e.key];
        if (n === undefined) return; e.preventDefault(); pick(n, true);
      });
    });

    /* ---------- a preview before the products are on sale: the rows and cards that a live store prints itself ---------- */
    var others = L.ORDER.filter(function(k){ return k !== id; }), box = $('[data-with]', pdp), more = $('.p-more', pdp), arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 5.5L16 12l-6.5 6.5"/></svg>';
    if (box && box.hidden && others.some(function(k){ return L.item(k).demo; })) {
      $('[data-withl]', box).innerHTML = others.map(function(k){
        var p = L.item(k);
        return '<li><a href="' + L.url(k) + '"><img src="' + L.shot(k, 'thumb') + '" alt="" width="64" height="64" loading="lazy"><span><b>' + L.esc(p.short) + '</b>Step ' + p.step + ', ' + L.esc(p.verb.toLowerCase()) + '</span></a><span class="p-w-p">' + L.money(p.price) + '</span><button type="button" data-add="' + k + '">Add<span class="vh"> ' + L.esc(p.short) + '</span></button></li>';
      }).join('');
      if (L.RITUAL.vid) box.insertAdjacentHTML('beforeend', '<a class="p-setlink" href="' + L.url('ritual') + '"><img src="' + L.shot('ritual') + '" alt="" width="84" height="84" loading="lazy"><span><b>All four together</b>' + L.money(L.RITUAL.price) + ', or ' + L.money(L.RITUAL.full) + ' one by one</span>' + arrow + '</a>');
      box.hidden = false;
      if (more && more.hidden) {
        var cards = $('.p-cards', more); cards.setAttribute('data-n', others.length);
        cards.innerHTML = others.map(function(k){ return L.cardHTML(k, {btn:true}); }).join('');
        more.hidden = false;
      }
    }

    /* ---------- a link to a fold opens it ---------- */
    function unfold(){ var t = location.hash && document.getElementById(location.hash.slice(1)); if (t && t.tagName === 'DETAILS') t.open = true; }
    addEventListener('hashchange', unfold); unfold();
    pdp.addEventListener('click', function(e){ var a = e.target.closest('a[href="#inci"]'); if (a) { var t = document.getElementById('inci'); if (t) t.open = true; } });
  }
  var L = window.LUM = window.LUM || {};
  if (L.addFlow) boot(); else (L.ready = L.ready || []).push(boot);
})();
