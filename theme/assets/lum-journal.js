// The Journal: filters the articles in place (sections/main-blog) and marks the question being read (sections/main-article).
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- the Journal page ---------- */
  const nav = document.querySelector('[data-j-filter]'), lead = document.querySelector('.jlead'), grid = document.querySelector('.jgrid');
  // on phones the topics are a row to swipe: keep the chosen one in sight
  const inSight = a => a && a.parentNode.scrollTo({ left: a.offsetLeft - (a.parentNode.clientWidth - a.offsetWidth) / 2, behavior: still.matches ? 'auto' : 'smooth' });
  if (nav && lead && grid) {
    const cards = [...lead.children, ...grid.children], links = [...nav.querySelectorAll('a')];
    const said = document.querySelector('[data-j-said]'), topic = document.querySelector('[data-j-topic]');
    const LEAD = '(min-width: 900px) 64vw, 100vw', REST = '(min-width: 700px) 62vw, 92vw';
    let now = '', turn = 0;
    const show = t => {
      if (t === now) return;
      now = t;
      const hit = cards.filter(c => !t || c.dataset.tags.split('|').includes(t));
      const put = () => {
        hit.forEach((c, i) => { const m = c.querySelector('img'); if (m) { m.sizes = i ? REST : LEAD; if (!i) m.loading = 'eager'; } });
        lead.replaceChildren(...hit.slice(0, 1)); grid.replaceChildren(...hit.slice(1));
        links.forEach(a => a.dataset.t === t ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
        topic.textContent = t ? ': ' + t : '';
      };
      if (document.startViewTransition && !still.matches) {
        const mine = ++turn;
        cards.forEach((c, i) => { c.style.viewTransitionName = 'jc' + i; });
        document.startViewTransition(put).finished.finally(() => { if (mine === turn) cards.forEach(c => { c.style.viewTransitionName = ''; }); });
      } else put();
      inSight(links.find(a => a.dataset.t === t));
      said.textContent = hit.length + (hit.length === 1 ? ' article' : ' articles') + (t ? ' about ' + t : '');
    };
    nav.addEventListener('click', e => {
      const a = e.target.closest('a');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
      e.preventDefault();
      if (a.dataset.t === now) return;
      history.pushState({ jt: a.dataset.t }, '', a.href);
      show(a.dataset.t);
    });
    addEventListener('popstate', e => show((e.state && e.state.jt) || ''));
  } else {
    inSight(document.querySelector('.jtags [aria-current]'));
    // a topic page opened by the server, after a reload or on the way back from an article: Back only changes the address, so load it
    const at = location.pathname;
    if (document.querySelector('.jtags')) addEventListener('popstate', () => { if (location.pathname !== at) location.reload(); });
  }

  /* ---------- an article: the question being read ---------- */
  const toc = document.querySelector('.toc');
  if (toc && 'IntersectionObserver' in window) {
    const by = new Map([...toc.querySelectorAll('a')].map(a => [document.getElementById(decodeURIComponent(a.hash.slice(1))), a]));
    by.delete(null);
    let cur;
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      if (cur) cur.removeAttribute('aria-current');
      cur = by.get(e.target); cur.setAttribute('aria-current', 'true');
    }), { rootMargin: '-10% 0px -65% 0px' });
    by.forEach((a, h) => io.observe(h));
  }
})();
