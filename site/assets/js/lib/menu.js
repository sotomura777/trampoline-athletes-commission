// The menu of the pages that have a file of their own (index.html has the same behaviour inside site.js).
(() => {
  const top = document.querySelector('.top');
  const groups = [...document.querySelectorAll('.ng')];
  const sheet = document.getElementById('msheet');
  const more = document.querySelector('.mmore');
  const route = location.pathname.split('/')[1]; // a text of /vision/... belongs to /vision
  window.TAC_ROUTE = () => route; // the shared animations ask which page this is

  const clear = () => top.classList.toggle('clear', scrollY < 40);
  addEventListener('scroll', clear, { passive: true });
  clear();

  const openOnly = (chosen) => groups.forEach((group) => group.classList.toggle('open', group === chosen));
  groups.forEach((group) => {
    group.classList.toggle('on', group.dataset.rg.split(',').includes(route));
    group.querySelector('button').addEventListener('click', (event) => {
      event.stopPropagation();
      openOnly(group.classList.contains('open') ? null : group);
    });
  });
  document.addEventListener('click', () => openOnly(null));

  more.addEventListener('click', (event) => {
    event.preventDefault();
    more.classList.toggle('on', sheet.classList.toggle('open'));
  });

  document.querySelectorAll('[data-r]').forEach((link) => link.classList.toggle('on', link.dataset.r === route));
})();
