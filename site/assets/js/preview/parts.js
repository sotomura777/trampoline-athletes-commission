// Small pieces shared by the blocks of the competition page.
export function make(tag, className, ...children) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.append(...children.filter((child) => child !== null && child !== undefined));
  return node;
}

export const keyOf = (wgIds) => [...wgIds].sort((a, b) => a - b).join('-');

// countries that no longer exist have no drawing in flags.svg
const WITHOUT_FLAG = ['URS'];
export const hasFlag = (country) => !WITHOUT_FLAG.includes(country);

// the drawing alone, or nothing for a country without one
export function flagIcon(country) {
  if (!hasFlag(country)) return null;
  const holder = make('span');
  holder.innerHTML = '<svg class="flg" aria-hidden="true"><use></use></svg>';
  holder.querySelector('use').setAttribute('href', `/assets/img/flags.svg#fl-${country}`);
  return holder.firstChild;
}

export function flag(country) {
  const holder = make('span', 'cp-flag');
  holder.append(...[flagIcon(country), country].filter(Boolean));
  return holder;
}

// one athlete: first name small, the rest big. A pair: one full name per line.
export function bigName(name) {
  const people = name.split(' & ');
  if (people.length === 2) return make('span', 'cp-name pair', ...people.map((person) => make('b', '', person)));
  const [first, ...rest] = name.split(' ');
  return make('span', 'cp-name', make('small', '', first), ' ', make('b', '', rest.join(' ')));
}

export function lastPlaces(rival, withCities) {
  const list = make('ol', withCities ? 'cp-last cities' : 'cp-last');
  list.setAttribute('aria-label', 'Last places, oldest first');
  rival.last_places.forEach(({ place, city }) => {
    const medal = place <= 3 ? 'medal' : '';
    const item = make('li', place <= 8 ? `final ${medal}` : '', make('b', '', String(place)));
    if (withCities) item.append(make('small', '', city));
    else item.title = city;
    list.append(item);
  });
  return list;
}

export function section(kick, title, ...content) {
  return make('section', 'block cp-part', make('div', 'cp-head', make('div', 'kick', kick), make('h2', '', title)), ...content);
}
