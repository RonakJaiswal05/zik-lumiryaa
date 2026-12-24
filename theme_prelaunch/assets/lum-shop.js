/* The shop: "Where would you like to start?" lights the tiles that answer it, and a product's film plays while its tile is on
   screen. Everything else on the page is plain HTML. */
(function(){
  var box = document.querySelector('[data-find]'); if (!box) return;
  var bs = [].slice.call(box.querySelectorAll('button')), tiles = [].slice.call(document.querySelectorAll('.tls .tl')), say = box.querySelector('[data-findsay]'), grid = document.querySelector('.tls');
  box.addEventListener('click', function(e){
    var b = e.target.closest('button'); if (!b) return;
    var on = b.getAttribute('aria-pressed') !== 'true', keys = on ? b.getAttribute('data-for').split(' ') : [], names = [], first = null;
    bs.forEach(function(x){ x.setAttribute('aria-pressed', on && x === b ? 'true' : 'false'); });
    grid.classList.toggle('pick', on);
    tiles.forEach(function(t){
      var is = keys.indexOf(t.getAttribute('data-k')) >= 0; t.classList.toggle('is', is);
      if (is) { names.push(t.querySelector('h3').textContent.trim()); first = first || t; }
    });
    say.textContent = on ? 'Start with ' + names.join(' or ') + '.' : '';
    if (!first) return;
    var r = first.getBoundingClientRect();   // bring the answer into view when less than half of it shows
    if (r.top > innerHeight * .55 || r.top < 0) scrollTo({top: scrollY + r.top - innerHeight * .28, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
  });
})();
(function(){
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var small = matchMedia('(max-width: 820px)').matches;
  var io = new IntersectionObserver(function(es){ es.forEach(function(e){
    var v = e.target;
    if (!e.isIntersecting) { if (!v.paused) v.pause(); return; }
    // the wide film is for the wide tile; a square tile gets the square one
    if (!v.src) { v.preload = 'auto'; v.src = v.getAttribute(small || !v.closest('.tl-one') ? 'data-src-m' : 'data-src'); }
    var p = v.play(); if (p && p.catch) p.catch(function(){});
  }); }, {threshold: 0.35});
  Array.prototype.forEach.call(document.querySelectorAll('.tl video[data-src]'), function(v){ io.observe(v); });
})();
