/* Lumiryaa pre-launch layer. Phases follow the social calendar (IST):
   p1 teaser until 1 Jan 00:00, p2 brand site, p3 Night Cream from 8 Jan 12 pm, p4 full range from 15 Jan 12 pm.
   In the live build, products that are not revealed are left out of the page code; here they are gated so the walkthrough can switch. */
(function(){
  var B = { p2: Date.UTC(2026, 11, 31, 18, 30), p3: Date.UTC(2027, 0, 8, 6, 30), p4: Date.UTC(2027, 0, 15, 6, 30) };
  var SAMPLE = { p1: Date.UTC(2026, 11, 28, 15, 10), p2: Date.UTC(2027, 0, 5, 12, 50), p3: Date.UTC(2027, 0, 11, 4, 35), p4: Date.UTC(2027, 0, 16, 5, 30) };
  var HASH = { teaser: 'p1', 'brand-site': 'p2', 'night-cream': 'p3', 'full-range': 'p4' };
  var HASH_OF = { p1: 'teaser', p2: 'brand-site', p3: 'night-cream', p4: 'full-range' };
  var RANK = { p1: 1, p2: 2, p3: 3, p4: 4 };
  var ORDER = ['cleanser', 'serum', 'spf', 'night'];
  var STATE = { cleanser: 3, serum: 4, spf: 5, night: 6 };
  var P = {
    cleanser: { verb: 'Cleanse', n: 'one', herb: 'Neem', hi: 'नीम', note: 'Purifies, calms and supports acne-prone skin.', ben: ['Purifies', 'Balances', 'Protects'], when: 'Morning and night', at: 'p4',
      name: 'Velvet Melt Cleanser', dose: ['5%', 'Niacinamide', '2%', 'Neem'], price: 599, size: '50 g', pp: 'pp_cleanser',
      line: 'A gel that turns into a light milk with water, and rinses clean without the tight feeling.', does: [['Neem', 'purifies, calms and supports acne-prone skin'], ['Niacinamide', 'controls oil and brightens skin'], ['Salicylic Acid', 'gently exfoliates and clears pores']] },
    serum: { verb: 'Treat', n: 'two', herb: 'Kumkumadi', hi: 'कुमकुमादि', note: 'Nourishes for a radiant glow.', ben: ['Fades spots', 'Evens tone', 'Radiates'], when: 'Morning and night', at: 'p4',
      name: 'Velvet Radiance Serum', dose: ['1%', 'Cica Exosomes', '4%', 'Kumkumadi'], price: 999, size: '30 ml', pp: 'pp_serum',
      line: 'Three drops, tapped in. Spots fade, tone evens and skin looks lit from within.', does: [['Kumkumadi', 'nourishes for a radiant glow'], ['Cica Exosomes', 'visibly calm redness and support skin recovery'], ['Tranexamic Acid', 'fades dark spots and marks']] },
    spf: { verb: 'Protect', n: 'three', herb: 'Amla', hi: 'आंवला', note: 'Rich in antioxidants; evens skin tone.', ben: ['Shields', 'Hydrates', 'Illuminates'], when: 'Every morning', at: 'p4',
      name: 'Radiance Veil Moisturiser + Sunscreen SPF 50 PA+++', dose: ['5%', 'Niacinamide', '2%', 'Amla'], price: 799, size: '50 g', pp: 'pp_sunscreen',
      line: 'Moisturiser and broad-spectrum SPF 50 PA+++ in one step, with a smooth, luminous finish.', does: [['Amla', 'rich in antioxidants; evens skin tone'], ['Niacinamide', 'supports the skin barrier and brightens skin tone'], ['Beta Glucan', 'provides weightless hydration']] },
    night: { verb: 'Repair', n: 'four', herb: 'Saffron', hi: 'केसर', note: 'Brightens for radiant skin.', ben: ['Renews', 'Brightens', 'Firms'], when: 'At night', at: 'p3',
      name: 'Repair & Reset Night Cream', dose: ['0.3%', 'Retinol', '2%', 'Saffron'], price: 1499, size: '50 g', pp: 'pp_night',
      line: 'Retinol renews overnight, buffered for comfort, with saffron for a brighter morning.', does: [['Retinol', 'smooths fine lines and renews skin'], ['Saffron', 'brightens for radiant skin'], ['PDRN', 'supports overnight repair']],
      warn: 'Contains Retinol: not recommended during pregnancy or breastfeeding. Use at night, every alternate night to start, and apply SPF the next morning.' }
  };
  var root = document.documentElement;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function(s, r){ return (r || document).querySelector(s); };
  var $$ = function(s, r){ return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function(s){ return String(s).replace(/[&<>"']/g, function(c){ return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var rupee = function(n){ return '₹' + n.toLocaleString('en-IN'); };
  var bar = function(n){ return '<span class="pl-rd" style="--n:' + n + '" aria-hidden="true"></span>'; };
  var day = function(k){ return P[k].at === 'p3' ? 'Fri 8 Jan, 12 pm' : 'Fri 15 Jan, 12 pm'; };
  var short = function(k){ return P[k].at === 'p3' ? '8 Jan' : '15 Jan'; };

  var offset = 0, phase = null, switching = false;
  var now = function(){ return Date.now() + offset; };
  var phaseAt = function(t){ return t >= B.p4 ? 'p4' : t >= B.p3 ? 'p3' : t >= B.p2 ? 'p2' : 'p1'; };
  var lit = function(k){ return RANK[phase] >= RANK[P[k].at]; };

  /* the film skips scenes whose product is not revealed yet */
  window.lumFix = function(b, a){
    var d = b >= a ? 1 : -1, guard = 0;
    while (b >= 3 && b <= 6 && guard++ < 6) {
      var k = ORDER[b - 3];
      if (lit(k)) break;
      b += d;
    }
    return b;
  };

  /* keep the original markup of everything that changes, so phases can switch both ways */
  var keep = new Map();
  function orig(el, prop){ var m = keep.get(el); if (!m) { m = {}; keep.set(el, m); } if (!(prop in m)) m[prop] = prop === 'html' ? el.innerHTML : el.getAttribute(prop); return m[prop]; }
  function setHTML(el, html){ orig(el, 'html'); if (el.innerHTML !== html) el.innerHTML = html; }
  function restore(el){ var m = keep.get(el); if (!m) return; if ('html' in m && el.innerHTML !== m.html) el.innerHTML = m.html; Object.keys(m).forEach(function(p){ if (p !== 'html') { if (m[p] === null) el.removeAttribute(p); else el.setAttribute(p, m[p]); } }); }
  function setAttr(el, a, v){ orig(el, a); el.setAttribute(a, v); }

  /* shelf */
  var sps = {};
  $$('.sp[data-open]').forEach(function(sp){
    var k = sp.getAttribute('data-open'); sps[k] = sp;
    var img = $('img', sp), col = document.createElement('img'); col.className = 'pl-col'; col.alt = '';
    var beam = document.createElement('span'); beam.className = 'pl-beam';
    var halo = document.createElement('span'); halo.className = 'pl-halo';
    sp.insertBefore(halo, sp.firstChild); sp.appendChild(col); sp.appendChild(beam);
    sp._img = img; sp._col = col;
  });
  function paintShelf(animate){
    ORDER.forEach(function(k){
      var sp = sps[k]; if (!sp) return;
      var p = P[k], on = lit(k), lab = $('.sp-lab span', sp);
      if (!on) {
        sp.classList.remove('pl-on', 'pl-reveal'); sp.classList.add('pl-dark');
        sp._img.src = 'img/pl_sil_' + k + '.webp'; sp._col.removeAttribute('src');
        lab.textContent = short(k);
        sp.setAttribute('aria-label', 'Step ' + p.n + ', ' + p.verb + '. Revealed ' + day(k) + '.');
        return;
      }
      sp.classList.remove('pl-dark');
      if (sp.classList.contains('pl-on') && sp._img.src.indexOf(p.pp) > -1) return;
      lab.textContent = rupee(p.price);
      sp.setAttribute('aria-label', p.name + ', ' + rupee(p.price));
      if (animate && !reduce) {
        sp._col.src = 'img/' + p.pp + '.webp';
        sp.classList.add('pl-on', 'pl-reveal');
        setTimeout(function(){ sp._img.src = 'img/' + p.pp + '.webp'; sp.classList.remove('pl-reveal'); sp._col.removeAttribute('src'); }, 1500);
      } else { sp._img.src = 'img/' + p.pp + '.webp'; sp.classList.add('pl-on'); }
    });
    var head = $('.shelf-head p');
    if (head) {
      if (phase === 'p4') restore(head);
      else setHTML(head, phase === 'p3' ? 'Repair is here. The other three steps arrive on Friday 15 January.' : 'Four steps, each revealed on its own day. Select a shape to see its step.');
    }
  }
  var foot = $('.shelf-foot');
  if (foot) {
    var pf = document.createElement('div'); pf.className = 'pl-foot';
    pf.innerHTML = '<div class="pl-when"><b id="plWhenB"></b><span id="plWhenS"></span></div><div class="pl-count" id="plCount" role="timer" aria-label="Countdown"></div><a class="pl-btn pl-go" href="#waitlist">Tell me first</a>';
    foot.appendChild(pf);
  }

  /* everything else on the page that names, shows or prices a product */
  function gatePage(){
    // the opening's button and copy
    $$('.peek [data-go="7"]').forEach(function(b){ if (phase === 'p4') restore(b); else setHTML(b, 'See the shelf'); });
    // leaf to lab captions
    $$('.lpair[data-k]').forEach(function(pr){
      var k = ORDER[+pr.getAttribute('data-k')], src = $('.lsrc b', pr), dst = $('.ldst b', pr), btn = $('.lprod', pr);
      if (lit(k)) { [src, dst, btn].forEach(restore); return; }
      var herb = orig(src, 'html').replace(/^[\d.]+%\s*/, '');
      setHTML(src, (/^[\d.]+%/.test(orig(src, 'html')) ? bar(3) + ' ' : '') + herb);
      setHTML(dst, bar(3) + ' ' + bar(8) + '<span class="pl-sr">Clinical partner revealed ' + day(k) + '</span>');
      setHTML(btn, '<img class="pl-silimg' + (k === 'night' ? ' wide' : '') + '" src="img/pl_sil_' + k + '.webp" alt="">' + P[k].verb + ', revealed ' + day(k));
    });
    // skin, up close
    var skinCopy = { cleanser: [null, 'Begin with step one, Cleanse'], serum: ['One drop of the Treat step, with Kumkumadi.', 'See the Treat step'], spf: [null, 'See the Protect step'] };
    $$('#skin .sitem').forEach(function(it){
      var b = $('[data-open]', it); if (!b) return;
      var k = b.getAttribute('data-open'), p = $('p', it), c = skinCopy[k];
      if (!c || lit(k)) { restore(b); restore(p); return; }
      setHTML(b, c[1]); if (c[0]) setHTML(p, c[0]);
    });
    // footer shop column
    $$('.foot .ft-col').forEach(function(col){
      var h = $('h4', col); if (!h || h.textContent.trim() !== 'Shop' && !keep.has(h)) return;
      if (phase === 'p4') { restore(h); $$('li', col).forEach(function(li){ restore(li); li.classList.remove('pl-hide'); }); return; }
      setHTML(h, 'The ritual');
      $$('li', col).forEach(function(li){
        var a = $('a,button', li), ref = a ? (a.getAttribute('href') || '') + (a.getAttribute('data-open') || '') : '';
        var k = ORDER.filter(function(x){ return ref.indexOf('p=' + x) > -1 || ref === x; })[0];
        if (!k) { li.classList.add('pl-hide'); return; }
        li.classList.remove('pl-hide');
        if (lit(k)) restore(li); else setHTML(li, '<span>' + P[k].verb + ', ' + short(k) + '</span>');
      });
    });
    // mobile menu's product list
    $$('.m-prods a').forEach(function(a){
      var href = a.getAttribute('href') || '', k = ORDER.filter(function(x){ return href.indexOf('p=' + x) > -1; })[0];
      a.classList.toggle('pl-hide', !!k && !lit(k) || (!k && phase !== 'p4'));
    });
    // header: shop goes to the shelf once something is on sale
    $$('.nav-links a[href="shop.html"]').forEach(function(a){ a.classList.add('pl-shop'); a.setAttribute('data-go', '7'); });
    // the waitlist becomes "tell me first"
    var wh = $('#h-wait'), wl = $('#waitlist .lead'), wb = $('#early button[type=submit]');
    if (wh) {
      if (phase === 'p4') [wh, wl, wb].forEach(restore);
      else {
        setHTML(wh, phase === 'p3' ? 'The rest arrives Friday 15 January.' : 'Be there at noon on 8 January.');
        setHTML(wl, phase === 'p3' ? 'Leave your email or WhatsApp number and we’ll message you at 12 pm on 15 January, when the other three steps are revealed.' : 'Leave your email or WhatsApp number and we’ll message you the moment each step is revealed.');
        setHTML(wb, 'Tell me first');
      }
    }
    // the full ritual set only exists once all four are out
    $$('[data-add="ritual"],[data-addritual]').forEach(function(b){ b.classList.toggle('pl-hide', phase !== 'p4'); });
  }

  /* countdown */
  function pad(n){ return String(n).padStart(2, '0'); }
  function parts(ms){ var s = Math.max(0, Math.floor(ms / 1000)); return [Math.floor(s / 86400), Math.floor(s % 86400 / 3600), Math.floor(s % 3600 / 60), s % 60]; }
  var UNITS = ['days', 'hours', 'minutes', 'seconds'];
  function countHTML(ms){ return parts(ms).map(function(v, i){ return '<div><b>' + pad(v) + '</b><i>' + UNITS[i] + '</i></div>'; }).join(''); }

  /* teaser */
  var teaser = document.createElement('div');
  teaser.className = 'pl-teaser'; teaser.setAttribute('role', 'region'); teaser.setAttribute('aria-label', 'Lumiryaa opens at midnight on 1 January');
  var POS = matchMedia('(max-width:760px)').matches ? { cleanser: [22.5, 44], serum: [40.5, 44], spf: [58.5, 44], night: [77, 21] } : { cleanser: [20, 34], serum: [40, 34], spf: [60, 34], night: [80, 22] };
  teaser.innerHTML = '<div class="pl-film"><div class="pl-scene">' + ORDER.map(function(k){ return '<img src="img/pl_sil_' + k + '.webp" alt="" style="left:' + POS[k][0] + '%;--h:' + POS[k][1] + '%">'; }).join('') + '</div><div class="pl-light"></div><canvas class="pl-dust" id="plDust" aria-hidden="true"></canvas></div>' +
    '<div class="pl-ttop"><img src="img/lockup-ivory.webp" alt="Lumiryaa"><p>Opens at midnight,<br>1 January</p></div>' +
    '<span class="pl-ph">Placeholder: the teaser film</span>' +
    '<div class="pl-tcount" id="plTCount" role="timer" aria-label="Time until the site opens"></div><p class="pl-open">We’re open</p>';
  document.body.appendChild(teaser);
  ['wheel', 'touchmove', 'keydown'].forEach(function(t){
    window.addEventListener(t, function(e){ if (phase === 'p1') { e.stopImmediatePropagation(); if (t !== 'keydown' || /^(ArrowDown|ArrowUp|PageDown|PageUp|Space| |End|Home)$/.test(e.key)) e.preventDefault(); } }, { capture: true, passive: false });
  });
  var dust = (function(){
    var c = document.getElementById('plDust'), x = c.getContext('2d'), run = false, raf = 0, w = 0, h = 0;
    var pts = Array.from({ length: 70 }, function(_, i){ return { x: (i * 97) % 100 / 100, y: (i * 53) % 100 / 100, r: .6 + (i % 5) * .35, s: .00012 + (i % 7) * .00003, p: i }; });
    function draw(t){
      x.clearRect(0, 0, w, h);
      pts.forEach(function(p){
        var px = ((p.x + Math.sin(t * p.s * 3 + p.p) * .02 + t * p.s * .2) % 1) * w, py = ((p.y - t * p.s * .5) % 1 + 1) % 1 * h;
        var g = Math.max(0, 1 - Math.hypot(px / w - .32, py / h - .42) * 2.2);
        x.fillStyle = 'rgba(255,226,180,' + (.15 + g * .6) + ')'; x.beginPath(); x.arc(px, py, p.r * devicePixelRatio, 0, 7); x.fill();
      });
      if (run) raf = requestAnimationFrame(draw);
    }
    return { toggle: function(on){ if (reduce) return; if (on && !run) { run = true; w = c.width = innerWidth * devicePixelRatio; h = c.height = innerHeight * devicePixelRatio; raf = requestAnimationFrame(draw); } if (!on) { run = false; cancelAnimationFrame(raf); } } };
  })();

  /* step card and product card */
  var panel = document.createElement('aside');
  panel.className = 'pl-panel right'; panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-modal', 'false'); panel.setAttribute('aria-labelledby', 'plTitle'); panel.tabIndex = -1;
  panel.innerHTML = '<button class="x" type="button" aria-label="Close"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M4 4l10 10M14 4L4 14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button><div class="pl-pbody"></div>';
  document.body.appendChild(panel);
  var openKey = null, lastFocus = null;
  function doseHTML(k, on){ var d = P[k].dose; return on ? d[0] + ' <em>' + d[1] + '</em> + ' + d[2] + ' <em>' + d[3] + '</em>' : bar(3) + ' ' + bar(8) + ' + ' + bar(2) + ' <em>' + d[3] + '</em><span class="pl-sr">, active and doses revealed with the product</span>'; }
  function cardHTML(k){
    var p = P[k], on = lit(k);
    return '<h3 id="plTitle">' + (on ? esc(p.name) : p.verb) + '</h3><p class="sub">' + (on ? p.verb + ', step ' : 'Step ') + p.n + ' of the ritual</p>' +
      (on ? '<p class="note" style="margin-top:10px">' + esc(p.line) + '</p>' : '') +
      '<div class="herb"><span class="deva" lang="hi" translate="no">' + p.hi + '</span><span>' + p.herb + '</span></div><p class="note">' + p.note + '</p>' +
      '<div class="dose">' + doseHTML(k, on) + '</div><p class="small">' + (on ? 'As printed on the front of the pack.' : 'The active and both doses are printed on the front. You will read them here on ' + day(k) + '.') + '</p>' +
      '<ul>' + p.ben.map(function(b){ return '<li>' + b + '</li>'; }).join('') + '</ul>' +
      (on ? '<div class="does">' + p.does.map(function(d){ return '<p><b>' + d[0] + '</b> ' + d[1] + '</p>'; }).join('') + '</div>' + (p.warn ? '<p class="warn">' + p.warn + '</p>' : '') +
        '<div class="buy"><span class="price">' + rupee(p.price) + ' <span class="small">' + p.size + '</span></span><button class="pl-btn" type="button" data-add="' + k + '">Add to bag</button></div>'
        : '<div class="when"><span>' + p.when + '</span><span>Revealed <b>' + day(k) + '</b></span></div>');
  }
  function openCard(k, from){
    openKey = k; $('.pl-pbody', panel).innerHTML = cardHTML(k);
    var x = from ? from.getBoundingClientRect() : null, left = x && (x.left + x.width / 2) > innerWidth / 2;
    panel.classList.toggle('left', !!left); panel.classList.toggle('right', !left);
    lastFocus = document.activeElement; panel.classList.add('open'); panel.focus({ preventScroll: true });
  }
  function closeCard(){ panel.classList.remove('open'); openKey = null; if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true }); }
  $('.x', panel).addEventListener('click', closeCard);
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && openKey) closeCard(); });

  var toastEl = document.createElement('div'); toastEl.className = 'pl-toast'; toastEl.setAttribute('role', 'status'); document.body.appendChild(toastEl);
  var tt; function toast(m){ toastEl.textContent = m; toastEl.classList.add('on'); clearTimeout(tt); tt = setTimeout(function(){ toastEl.classList.remove('on'); }, 2800); }

  /* clicks: product links open the card here; other pages belong to the full site */
  document.addEventListener('click', function(e){
    var t = e.target.closest && e.target.closest('[data-open]');
    if (t && !t.closest('.pl-panel')) {
      var k = t.getAttribute('data-open'); if (k === 'nightcream') k = 'night';
      if (P[k]) { e.preventDefault(); e.stopImmediatePropagation(); openCard(k, t); return; }
    }
    var a = e.target.closest && e.target.closest('a[href]');
    if (a && !a.hasAttribute('data-go') && /\.html/.test(a.getAttribute('href'))) { e.preventDefault(); e.stopImmediatePropagation(); toast('That page is part of the full site. This walkthrough covers the home page.'); return; }
    if (openKey && !e.target.closest('.pl-panel') && !e.target.closest('[data-add]')) closeCard();
  }, true);

  /* phase switching */
  function setPhase(next, animate){
    if (next === phase) return;
    var prev = phase; phase = next;
    ['p1', 'p2', 'p3', 'p4'].forEach(function(p){ root.classList.toggle('pl-' + p, p === next); });
    ORDER.forEach(function(k){ root.classList.toggle('lit-' + k, lit(k)); });
    paintShelf(animate && prev && prev !== 'p1');
    gatePage();
    var wb = document.getElementById('plWhenB'), ws = document.getElementById('plWhenS');
    if (wb) { wb.textContent = next === 'p3' ? 'The other three' : 'First reveal'; ws.textContent = next === 'p3' ? 'Fri 15 Jan, 12 pm IST' : 'Fri 8 Jan, 12 pm IST'; }
    if (openKey) $('.pl-pbody', panel).innerHTML = cardHTML(openKey);
    dust.toggle(next === 'p1');
    if (animate && prev && prev !== 'p1' && next !== 'p1') {
      var fresh = ORDER.filter(function(k){ return P[k].at === next; });
      if (fresh.length === 1) toast(P[fresh[0]].name + ' is here.');
      else if (fresh.length) toast('The full ritual is here.');
    }
    try { if (parent !== window) parent.postMessage({ lum: 'phase', phase: next }, '*'); } catch (err) {}
  }
  var lastSec = -1;
  function tick(){
    var t = now(), want = phaseAt(t);
    if (want !== phase && !switching) {
      if (phase === 'p1' && !reduce) {
        switching = true; teaser.classList.add('done');
        setTimeout(function(){ teaser.classList.add('out'); setTimeout(function(){ switching = false; teaser.classList.remove('done', 'out'); setPhase(want, true); }, 900); }, 1600);
      } else setPhase(want, true);
    }
    var sec = Math.floor(t / 1000); if (sec === lastSec) return; lastSec = sec;
    if (phase === 'p1' && !switching) document.getElementById('plTCount').innerHTML = countHTML(B.p2 - t);
    var c = document.getElementById('plCount');
    if (c && (phase === 'p2' || phase === 'p3')) c.innerHTML = countHTML((phase === 'p2' ? B.p3 : B.p4) - t);
  }

  /* walkthrough: the presenter sets the visitor's clock and the placeholder tags */
  window.addEventListener('message', function(e){
    var m = e.data; if (!m) return;
    if (m.lum === 'go' && window.lumiryaaGo) { if (scrollY > 2) scrollTo(0, 0); setTimeout(function(){ window.lumiryaaGo(m.s); }, 60); return; }
    if (m.lum !== 'set') return;
    if ('ph' in m) root.classList.toggle('show-ph', !!m.ph);
    if (m.at) {
      var want = phaseAt(m.at);
      if (want !== phase && phase) { location.replace('#' + HASH_OF[want]); location.reload(); return; }
      offset = m.at - Date.now(); lastSec = -1; tick();
    }
  });
  var h0 = HASH[location.hash.slice(1)];
  if (h0) offset = SAMPLE[h0] - Date.now();
  setPhase(phaseAt(now()), false);
  document.addEventListener('DOMContentLoaded', gatePage); window.addEventListener('load', gatePage);
  window.addEventListener('hashchange', function(){ var h = HASH[location.hash.slice(1)]; if (h && h !== phase) location.reload(); });
  setInterval(tick, 250); tick();
})();
