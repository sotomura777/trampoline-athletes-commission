// Which discipline a page is about: the one of the page, or the one chosen on it with its buttons.
const PAGE_DISCIPLINE = {
  home: 'tum', tum: 'tum', hof: 'tum', news: 'tum', votes: 'tum', awards: 'tum',
  dmt: 'dmt', roadmap: 'dmt', submit: 'dmt', proposals: 'dmt', commission: 'dmt', live: 'dmt', race: 'dmt', data: 'dmt',
};
const DEFAULT_DISCIPLINE = 'tra';
const CHOSEN = '.chip2.on, .dsel.on, .sx, .hm-pt .on';
const NAMES = { tra: 'tra', syn: 'tra', dmt: 'dmt', tum: 'tum' };

export function chosenDiscipline() {
  const page = document.querySelector('.var.on');
  const names = [...(page ? page.querySelectorAll(CHOSEN) : [])].flatMap((element) => {
    if (!element.offsetParent) return [];
    const { t, d, rd } = element.dataset;
    return [t, d, rd, (element.className.match(/\bsx-(tra|dmt|tum)\b/) || [])[1]];
  });
  const found = names.map((name) => NAMES[String(name).toLowerCase()]).find(Boolean);
  return found || PAGE_DISCIPLINE[TAC_ROUTE()] || DEFAULT_DISCIPLINE;
}
