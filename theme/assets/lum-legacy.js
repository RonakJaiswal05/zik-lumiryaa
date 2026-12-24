/* "One line, three generations" (snippets/lum-legacy.liquid). The line is drawn by scrolling (computer) or swiping (phone);
   the photograph it reaches takes on its colours. Then hover, tap or tab opens any of the three. */
(function () {
  var root = document.getElementById('legacy'), pull = root && root.querySelector('[data-pull]');
  if (!pull || !('IntersectionObserver' in window)) return;
  var row = pull.querySelector('.lgy-row'), line = pull.querySelector('.lgy-ln'), gens = [].slice.call(row.children);
  var calm = matchMedia('(prefers-reduced-motion:reduce)').matches, phone = matchMedia('(max-width:900px)');
  var now = -1, own = false, near = false, tick = 0, lineAt = 0, wide = 0, span = 0, reach = 0;
  root.classList.add('on');

  function show(i) {
    if (i === now) return; now = i;
    row.className = 'lgy-row' + (i < 0 ? '' : ' is-' + i);
    gens.forEach(function (g, n) { g.classList.toggle('is-on', n === i); g.firstElementChild.setAttribute('aria-pressed', n === i); });
  }
  function meet(p) { gens.forEach(function (g, n) { if (p > n / 3 + .06) g.classList.add('is-met'); }); }
  function measure() {
    lineAt = line.getBoundingClientRect().top + scrollY; wide = pull.clientWidth; span = pull.scrollWidth; draw();
  }
  function draw() {
    tick = 0; var p, i;
    if (phone.matches) {
      // the end of the line stays under the finger's side of the screen; the strip moves past it
      var x = pull.scrollLeft, max = span - wide, each = span / 3;
      if (!near) { p = 0; i = -1; }
      else { p = max > 0 && x > max - 2 ? 1 : (x + Math.min(each, wide)) / span; i = x < each / 2 ? 0 : x < (each + max) / 2 ? 1 : 2; }
      line.style.transition = x < 2 && !calm ? 'transform .9s cubic-bezier(.2,0,0,1)' : 'none';
      if (i >= 0) show(i);
    } else {
      line.style.transition = own && !calm ? 'transform .5s cubic-bezier(.2,0,0,1)' : 'none';
      // drawn as the section comes up: nothing when the line enters the screen, all of it when the photographs are in full view
      p = (innerHeight * .98 - (lineAt - scrollY)) / (innerHeight * .24);
      p = p < 0 ? 0 : p > 1 ? 1 : p;
      if (!own) show(p < .08 ? -1 : p < .4 ? 0 : p < .74 ? 1 : 2);
    }
    if (calm) p = 1;
    reach = Math.max(reach, p, own ? 1 : 0);  // once drawn, the line stays
    line.style.transform = 'scaleX(' + reach.toFixed(4) + ')'; meet(reach);
  }
  function ask() { if (!tick && near) tick = requestAnimationFrame(draw); }

  gens.forEach(function (g, n) {
    var b = g.firstElementChild;
    var open = function () { if (phone.matches) return; own = true; show(n); ask(); };
    b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && reach > .74) open(); });
    b.addEventListener('focus', function () { if (b.matches(':focus-visible')) open(); });
    b.addEventListener('click', function () {
      if (!phone.matches) return open();
      pull.scrollTo({ left: n * span / 3, behavior: calm ? 'auto' : 'smooth' });
    });
  });
  addEventListener('scroll', ask, { passive: true });
  pull.addEventListener('scroll', ask, { passive: true });
  new IntersectionObserver(function (e) {
    var was = near; near = e[0].isIntersecting; if (near !== was) { if (near) measure(); else draw(); }
  }, { rootMargin: '0px 0px -12% 0px' }).observe(pull);
  new ResizeObserver(function () { measure(); }).observe(root);
  new ResizeObserver(function () { if (near) measure(); }).observe(document.body);
  measure();
})();
