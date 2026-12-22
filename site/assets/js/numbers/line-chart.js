// One line chart, women and men, drawn in the real size of its card so the text stays readable on a phone.
// The numbers, the places where a line breaks and the years of the codes come ready in the data.
const SVG = 'http://www.w3.org/2000/svg';
const HEIGHT = 300;
const EDGE = { left: 38, right: 18, top: 34, bottom: 34 };
const ROOM_FOR_VALUE = 50;
const ROOM_FOR_YEAR = 36;
const ROOM_FOR_CODE = 24;
const TICKS = 5;
const NICE_STEPS = [0.5, 1, 2, 5, 10, 20, 25, 50, 100];

function draw(tag, attributes, text) {
  const node = document.createElementNS(SVG, tag);
  Object.entries(attributes).forEach(([name, value]) => node.setAttribute(name, value));
  if (text !== undefined) node.textContent = text;
  return node;
}

const label = (x, y, className, text, anchor = 'middle') => draw('text', { x, y, class: className, 'text-anchor': anchor }, text);

// round numbers for the axis, from zero for a count and close to the values for a mark
function scaleOf(values, fromZero) {
  const lowest = fromZero ? 0 : Math.min(...values);
  const highest = Math.max(...values);
  const step = NICE_STEPS.find((one) => (highest - lowest) / one <= TICKS) || NICE_STEPS.at(-1);
  const from = Math.floor(lowest / step) * step;
  const to = Math.max(Math.ceil((highest + step * 0.15) / step) * step, from + step);
  return { from, to, step };
}

function grid(svg, scale, xOf, yOf, width, years) {
  for (let value = scale.from; value <= scale.to; value += scale.step) {
    svg.append(draw('line', { x1: EDGE.left, x2: width - EDGE.right, y1: yOf(value), y2: yOf(value), class: 'sn-grid-line' }),
      label(EDGE.left - 8, yOf(value) + 4, 'sn-axis', String(value), 'end'));
  }
  const every = Math.ceil(ROOM_FOR_YEAR / (xOf(1) - xOf(0)));
  years.forEach((year, place) => {
    if ((years.length - 1 - place) % every === 0) svg.append(label(xOf(place), HEIGHT - 10, 'sn-axis', String(year)));
  });
}

function codeLines(svg, chart, xOf) {
  const isTight = xOf(1) - xOf(0) < ROOM_FOR_CODE;
  chart.codes.forEach((code) => {
    const after = chart.years.findIndex((year) => year >= code);
    const x = (xOf(after - 1) + xOf(after)) / 2;
    svg.append(draw('line', { x1: x, x2: x, y1: EDGE.top - 6, y2: HEIGHT - EDGE.bottom, class: 'sn-code-line' }),
      label(x, EDGE.top - 12, 'sn-code', isTight ? `’${String(code).slice(2)}` : String(code)));
  });
}

// every value when there is room, otherwise the first, the last and the highest
function placesToName(values, room) {
  const known = values.map((value, place) => [value, place]).filter(([value]) => value !== null);
  if (room >= ROOM_FOR_VALUE) return new Set(known.map(([, place]) => place));
  const highest = known.reduce((best, one) => (one[0] > best[0] ? one : best));
  return new Set([known[0][1], known.at(-1)[1], highest[1]].filter((place, index, all) => {
    const others = all.slice(0, index);
    return others.every((other) => Math.abs(other - place) * room >= ROOM_FOR_VALUE * 0.8);
  }));
}

function line(svg, chart, gender, other, xOf, yOf) {
  const values = chart[gender];
  const named = placesToName(values, xOf(1) - xOf(0));
  const style = gender === 'Women' ? 'sn-women' : 'sn-men';
  chart.parts.forEach((part) => {
    const points = part.filter((place) => values[place] !== null).map((place) => `${xOf(place)},${yOf(values[place])}`);
    svg.append(draw('polyline', { points: points.join(' '), class: `sn-line ${style}` }));
  });
  values.forEach((value, place) => {
    if (value === null) return;
    svg.append(draw('circle', { cx: xOf(place), cy: yOf(value), r: 4, class: `sn-dot ${style}` }));
    if (!named.has(place)) return;
    const rival = chart[other][place];
    const isAbove = rival === null || value > rival || (value === rival && gender === 'Men');
    svg.append(label(xOf(place), yOf(value) + (isAbove ? -11 : 20), 'sn-value', String(value)));
  });
}

function inWords(chart) {
  const words = (gender) => {
    const known = chart[gender].map((value, place) => [value, chart.years[place]]).filter(([value]) => value !== null);
    return `${gender}: ${known.map(([value, year]) => `${value} in ${year}`).join(', ')}.`;
  };
  return `${words('Women')} ${words('Men')}`;
}

export function lineChart(chart, width, fromZero) {
  const svg = draw('svg', { viewBox: `0 0 ${width} ${HEIGHT}`, class: 'sn-svg', role: 'img', 'aria-label': inWords(chart) });
  const scale = scaleOf([...chart.Women, ...chart.Men].filter((value) => value !== null), fromZero);
  const across = (width - EDGE.left - EDGE.right) / chart.years.length;
  const xOf = (place) => Math.round((EDGE.left + across * (place + 0.5)) * 10) / 10;
  const tall = HEIGHT - EDGE.top - EDGE.bottom;
  const yOf = (value) => Math.round((HEIGHT - EDGE.bottom - tall * (value - scale.from) / (scale.to - scale.from)) * 10) / 10;
  grid(svg, scale, xOf, yOf, width, chart.years);
  codeLines(svg, chart, xOf);
  line(svg, chart, 'Men', 'Women', xOf, yOf);
  line(svg, chart, 'Women', 'Men', xOf, yOf);
  return svg;
}
