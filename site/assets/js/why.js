// "Why we built this": the groups that open on a phone, the unfinished bed, and the button that opens "Fix or add data".
const SVG = 'http://www.w3.org/2000/svg';
const STEP = 20;
const WIDTH = 560;
const HEIGHT = 420;
const RED_ROWS = [120, 300];
const RED_COLUMNS = [120, 300];

// the same loose ends on every visit: a fixed, uneven sequence between 0 and 1
const uneven = (index) => (Math.sin(index * 12.9898) * 43758.5453) % 1;
const looseEnd = (index, longest, shortest) => shortest + (longest - shortest) * Math.abs(uneven(index));

function cord(bed, className, from, to, order) {
  const line = document.createElementNS(SVG, 'line');
  const length = Math.hypot(to[0] - from[0], to[1] - from[1]);
  const place = { x1: from[0], y1: from[1], x2: to[0], y2: to[1], class: className };
  Object.entries(place).forEach(([name, value]) => line.setAttribute(name, value));
  line.style.setProperty('--long', length);
  line.style.setProperty('--wait', `${order * 28}ms`);
  bed.append(line);
}

function weave(bed) {
  const rows = Math.floor(HEIGHT / STEP);
  const columns = Math.floor(WIDTH / STEP);
  // cords across: they start at the finished side and stop where the work stopped
  for (let row = 0; row < rows; row += 1) {
    const y = row * STEP;
    cord(bed, RED_ROWS.includes(y) ? 'red' : '', [0, y], [looseEnd(row + 1, WIDTH * 0.92, WIDTH * 0.5), y], row);
  }
  // cords down: fewer and shorter towards the open side
  for (let column = 0; column <= columns; column += 1) {
    const x = column * STEP;
    const done = 1 - Math.max(0, x / WIDTH - 0.45) * 1.7;
    const end = Math.min(HEIGHT, HEIGHT * done * looseEnd(column + 40, 1.25, 0.85));
    if (end > STEP) cord(bed, RED_COLUMNS.includes(x) ? 'red' : '', [x, 0], [x, end], column);
  }
}

const bed = document.querySelector('.wy-bed');
weave(bed);
new IntersectionObserver((entries, watcher) => {
  if (!entries.some((entry) => entry.isIntersecting)) return;
  bed.classList.add('woven');
  watcher.disconnect();
}, { threshold: 0.25 }).observe(bed);

document.querySelector('[data-contribute]').addEventListener('click', () => document.querySelector('.cb-open').click());

// on a computer every group is always open; on a phone only the first, so the page stays short
const groups = [...document.querySelectorAll('.wy-group')];
const narrow = matchMedia('(max-width: 900px)');
function arrangeGroups() {
  groups.forEach((group, order) => {
    group.open = !narrow.matches || order === 0;
    group.querySelector('summary').tabIndex = narrow.matches ? 0 : -1;
  });
}
narrow.addEventListener('change', arrangeGroups);
arrangeGroups();
