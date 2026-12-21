// Movement shared by every page: the bed answers when a page opens, and the bars stretch when they come into view.
// Nothing here changes a number: without this file every bar is simply already at its final size.
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;

  const BARS = '.sline .sp, .lane .fill';
  const STEP_MS = 70;

  // --- springs and tracks wait compressed and stretch one after the other
  const seen = new WeakSet();
  const watcher = new IntersectionObserver((entries) => {
    entries.filter((entry) => entry.isIntersecting).forEach((entry, order) => {
      watcher.unobserve(entry.target);
      setTimeout(() => entry.target.classList.remove('mv-wait'), order * STEP_MS);
    });
  });

  function prepareBars(root) {
    root.querySelectorAll(BARS).forEach((bar) => {
      if (seen.has(bar)) return;
      seen.add(bar);
      bar.classList.add('mv-wait');
      watcher.observe(bar);
    });
  }

  const main = document.querySelector('main') || document.body;
  prepareBars(main);
  new MutationObserver((changes) => {
    if (changes.some((change) => change.addedNodes.length)) prepareBars(main);
  }).observe(main, { childList: true, subtree: true });

  // --- the bed at the top of a page takes the landing: springs stretch, title hops
  function land(hero) {
    [[hero.querySelector('.hsvg'), 'boing'], [hero.querySelector('.htxt'), 'hop']].forEach(([element, name]) => {
      if (!element) return;
      element.classList.remove(name);
      void element.getBoundingClientRect();
      element.classList.add(name);
    });
  }

  const visibleHero = () => [...document.querySelectorAll('.var.on .hero')].find((hero) => hero.offsetHeight);
  addEventListener('tac:route', () => requestAnimationFrame(() => {
    const hero = visibleHero();
    if (hero) land(hero);
  }));
  document.addEventListener('pointerdown', (event) => {
    const hero = event.target.closest('.hero');
    if (hero && !hero.classList.contains('heroA') && !event.target.closest('a, button, input')) land(hero);
  });
})();
