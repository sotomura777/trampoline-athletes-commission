// Phone behaviour shared by every page: the chosen filter stays in sight, tables get their labels, long lists open in parts.
// It only arranges what the page already shows: no number is computed here.
(() => {
  const phone = matchMedia('(max-width: 680px)');
  const STRIPS = '.filt, .ytabs, .wr-rd, .pd-tabs';
  const FIRST_RESULTS = 10;
  const main = document.querySelector('main') || document.body;

  // --- menu "More": closes with a touch outside
  const sheet = document.getElementById('msheet');
  const more = document.querySelector('.mmore');
  document.addEventListener('click', (event) => {
    if (!sheet.classList.contains('open') || event.target.closest('#msheet, .mmore')) return;
    sheet.classList.remove('open');
    more.classList.remove('on');
  });

  // --- the tab of the menu stays lit on every page of its group, not only on the first one
  const TABS = { Disciplines: 'tra', Stats: 'stats' };
  function lightTab() {
    const link = sheet.querySelector(`a[href="${location.pathname}"]`);
    const tab = link && TABS[link.closest('.mg').querySelector('small').textContent];
    if (tab) document.querySelector(`.mnav a[data-r="${tab}"]`).classList.add('on');
  }

  // --- a row of filters that slides: bring the chosen one to the middle
  function centre(strip) {
    const chosen = strip.querySelector(':scope > .on');
    if (!chosen || strip.scrollWidth <= strip.clientWidth) return;
    strip.scrollLeft = chosen.offsetLeft - strip.offsetLeft - (strip.clientWidth - chosen.offsetWidth) / 2;
  }

  // --- tables
  function showInParts(table) {
    const hidden = [...table.tBodies[0].rows].slice(FIRST_RESULTS);
    if (hidden.length < 3) return;
    hidden.forEach((row) => row.classList.add('mb-hidden'));
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'mb-all';
    button.textContent = `Show all ${table.tBodies[0].rows.length} results`;
    button.addEventListener('click', () => {
      hidden.forEach((row) => row.classList.remove('mb-hidden'));
      button.remove();
    });
    table.after(button);
  }

  function prepareTable(table) {
    if (table.dataset.mb || !table.tHead) return;
    table.dataset.mb = '1';
    const labels = [...table.tHead.rows[0].cells].map((cell) => cell.textContent.trim());
    if (labels[0] === 'Year' && labels.includes('Qualif.')) {
      table.classList.add('mb-results');
      table.querySelectorAll('tbody td').forEach((cell) => { cell.dataset.label = labels[cell.cellIndex]; });
      showInParts(table);
    } else if (labels[0] === 'Athlete' && labels[1] === 'Disciplines') {
      table.classList.add('mb-people');
    }
  }

  function markScroll(box) {
    box.classList.toggle('mb-more', box.scrollWidth - box.clientWidth - box.scrollLeft > 8);
  }

  function arrange() {
    if (!phone.matches) return;
    main.querySelectorAll('.axtb table').forEach(prepareTable);
    main.querySelectorAll('.axscroll').forEach(markScroll);
    main.querySelectorAll(STRIPS).forEach(centre);
    main.querySelectorAll('.hint').forEach((hint) => {
      const text = hint.lastChild;
      if (text && text.nodeType === Node.TEXT_NODE) text.data = text.data.replace(/^(\s*)Click\b/, '$1Tap');
    });
  }

  // --- an athlete opened from a list starts at the athlete, not at the title of the page
  function goToAthlete() {
    if (!phone.matches || location.pathname !== '/athlete' || !/[?&](id|a)=/.test(location.search)) return;
    const card = main.querySelector('.sx');
    if (card) card.scrollIntoView();
  }

  let waiting = 0;
  const later = () => {
    cancelAnimationFrame(waiting);
    waiting = requestAnimationFrame(arrange);
  };
  new MutationObserver(later).observe(main, { childList: true, subtree: true });
  main.addEventListener('scroll', (event) => {
    if (event.target.classList && event.target.classList.contains('axscroll')) markScroll(event.target);
  }, { capture: true, passive: true });
  main.addEventListener('click', (event) => {
    const strip = phone.matches && event.target.closest(STRIPS);
    if (strip) requestAnimationFrame(() => centre(strip));
  });
  phone.addEventListener('change', later);
  addEventListener('tac:route', () => {
    later();
    lightTab();
    setTimeout(goToAthlete, 0);
  });
  later();
  lightTab();
  addEventListener('load', goToAthlete);
})();
