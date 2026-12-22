// The chart of /vision/in-writing: the average difficulty of the best eight at the World Championships, from sport_numbers.json.
// The line breaks where the table of difficulty changed.
const NIGHT = '#0a0f3c';
const COLOURS = { Men: '#1f4fd8', Women: '#e60046' };
const [LOW, HIGH] = [12, 23];

const svg = document.getElementById('vs-difficulty');
const data = await (await fetch('/data/sport_numbers.json')).json();
const chart = data.worlds.disciplines.TRA.scores.find((one) => one.name === 'difficulty');
const { years, parts } = chart;
const last = years.length - 1;

const text = (x, y, words, colour, anchor = 'start') =>
  `<text x="${x}" y="${y}" fill="${colour}" text-anchor="${anchor}">${words}</text>`;

function changes(x, floor, room) {
  return parts.slice(1).map(([first]) => {
    const line = (x(years[first - 1]) + x(years[first])) / 2;
    const nearTheEnd = line > room * 0.7;
    const words = room < 330 ? `Table ${years[first]}` : `New table, ${years[first]}`;
    return `<path d="M${line} 24V${floor}" stroke="${NIGHT}" stroke-dasharray="3 4"/>`
      + text(nearTheEnd ? line - 6 : line, 16, words, NIGHT, nearTheEnd ? 'end' : 'middle');
  }).join('');
}

function lineOf(who, x, y) {
  const middle = Math.floor(last / 2);
  const paths = parts.map((part) => {
    const points = part.map((place) => `${x(years[place])} ${y(chart[who][place])}`);
    return `<path d="M${points.join('L')}" fill="none" stroke="${COLOURS[who]}" stroke-width="3"/>`;
  });
  return paths.join('') + text(x(years[middle]), y(chart[who][middle]) - 12, who, COLOURS[who], 'middle')
    + text(x(years[last]) + 6, y(chart[who][last]) + 5, chart[who][last].toFixed(1), COLOURS[who]);
}

function draw() {
  const [width, height] = [svg.clientWidth, svg.clientHeight];
  if (!width) return;
  const floor = height - 30;
  const x = (year) => 28 + ((year - years[0]) / (years[last] - years[0])) * (width - 70);
  const y = (value) => floor - ((value - LOW) / (HIGH - LOW)) * (floor - 36);
  const level = (value) => `<path d="M28 ${y(value)}H${width - 42}" stroke="#dfe5f5"/>${text(0, y(value) + 5, value, '#4a5578')}`;
  const levels = [12, 16, 20].map(level);
  const dates = [years[0], years[Math.floor(last / 2)], years[last]].map((year) => text(x(year), height - 6, year, '#4a5578', 'middle'));
  svg.innerHTML = levels.join('') + changes(x, floor, width) + dates.join('') + lineOf('Men', x, y) + lineOf('Women', x, y);
}
new ResizeObserver(draw).observe(svg);
