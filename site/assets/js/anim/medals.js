// Athlete page: the senior medals drop on the apparatus of the athlete, bounce and settle. Press one to make it jump again.
import { Stage, INK, RED, RAD, clamp, still } from './pen.js';

const METAL = {
  gold: { face: '#f6cf46', edge: '#b98512', light: '#fff3b8' },
  silver: { face: '#d9dfec', edge: '#8f9ab5', light: '#ffffff' },
  bronze: { face: '#dd9458', edge: '#8f4f1f', light: '#ffd9b3' },
};
const BOUNCE = { tra: { spring: 420, loss: 5.5, dip: 12 }, dmt: { spring: 480, loss: 8, dip: 9 }, tum: { spring: 1500, loss: 30, dip: 2 } };
const PULL = 5.2;

function drawSurface(ctx, stage, discipline, line, dipAt) {
  const curve = (offset, colour, thick) => {
    ctx.strokeStyle = colour;
    ctx.lineWidth = thick;
    ctx.beginPath();
    for (let x = 14; x <= stage.width - 14; x += 4) ctx.lineTo(x, line + offset + dipAt(x));
    ctx.stroke();
  };
  ctx.lineCap = 'butt';
  if (discipline === 'tum') {
    curve(6, '#a8142c', 12);
    curve(5, '#d81e3a', 9);
    curve(5, '#fff', 2);
    return;
  }
  ctx.fillStyle = '#2f62f2';
  ctx.beginPath();
  ctx.roundRect(4, line + 13, stage.width - 8, 9, 4);
  ctx.fill();
  ctx.strokeStyle = '#cdd6f2';
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  for (let x = 16; x < stage.width - 12; x += 8) {
    ctx.moveTo(x, line + 2 + dipAt(x));
    ctx.lineTo(x, line + 14);
  }
  ctx.stroke();
  curve(2, '#fff', 4);
  ctx.fillStyle = RED;
  [0.22, 0.5, 0.78].forEach((part) => ctx.fillRect(stage.width * part - 5, line + dipAt(stage.width * part), 10, 4));
}

function drawMedal(ctx, medal, x, y, radius) {
  const { face, edge, light } = METAL[medal.kind];
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(medal.angle * RAD);
  const shine = ctx.createLinearGradient(-radius, -radius, radius, radius);
  shine.addColorStop(0, light);
  shine.addColorStop(0.45, face);
  shine.addColorStop(1, edge);
  [[1, edge], [0.93, shine], [0.76, face]].forEach(([part, fill]) => {
    ctx.fillStyle = fill;
    ctx.beginPath();
    ctx.arc(0, 0, radius * part, 0, 7);
    ctx.fill();
  });
  ctx.fillStyle = INK;
  ctx.font = `italic 900 ${radius * 1.1}px 'Barlow Condensed', sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(medal.count, -radius * 0.03, radius * 0.07);
  ctx.restore();
}

// counts = { gold, silver, bronze }; dropping = false shows them already at rest
export function medalDrop(counts, discipline, dropping) {
  const canvas = document.createElement('canvas');
  canvas.className = 'md-canvas';
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', `Senior medals: ${counts.gold} gold, ${counts.silver} silver, ${counts.bronze} bronze`);
  const { spring, loss, dip } = BOUNCE[discipline];
  const falling = dropping && !still;
  const medals = Object.keys(METAL).filter((kind) => counts[kind] > 0).map((kind, index) => ({
    kind,
    count: counts[kind],
    height: falling ? 1.2 + index * 0.45 : 0,
    speed: 0,
    angle: falling ? 50 - index * 40 : 0,
    spin: falling ? 60 - index * 60 : 0,
  }));

  function move(medal, seconds) {
    for (let n = 0; n < 4; n += 1) {
      const step = seconds / 4;
      medal.speed -= PULL * step;
      if (medal.height < 0) medal.speed += (-medal.height * spring - medal.speed * loss) * step;
      medal.height += medal.speed * step;
    }
    medal.angle += medal.spin * seconds;
    if (medal.height > 0.02) return true;
    medal.spin *= 0.85;
    medal.angle *= 0.9;
    if (Math.abs(medal.speed) > 0.1) return true;
    medal.speed *= 0.8;
    return Math.abs(medal.angle) > 0.4 || Math.abs(medal.speed) > 0.01;
  }

  function draw(ctx, stage, seconds) {
    const radius = Math.min(27, stage.width / 9);
    const line = stage.height - 26;
    const room = line - radius * 2;
    const spots = medals.map((_, index) => stage.width * ((index + 1) / (medals.length + 1)));
    const moving = medals.map((medal) => (still ? false : move(medal, seconds))).some(Boolean);
    const sink = medals.map((medal) => clamp(-medal.height * 7, 0, 1) * dip);
    const dipAt = (x) => spots.reduce((sum, spot, index) => sum + sink[index] * Math.exp(-(((x - spot) / 34) ** 2)), 0);
    drawSurface(ctx, stage, discipline, line, dipAt);
    medals.forEach((medal, index) => {
      const y = line - radius + sink[index] - Math.max(0, medal.height) * room * 0.75;
      ctx.globalAlpha = clamp((y - radius) / 14); // comes into view below the top edge, never cut by it
      drawMedal(ctx, medal, spots[index], y, radius);
      ctx.globalAlpha = 1;
    });
    return moving;
  }

  const stage = new Stage(canvas, draw);
  canvas.addEventListener('pointerdown', (event) => {
    if (still) return;
    const x = event.clientX - canvas.getBoundingClientRect().left;
    const nearest = Math.round((x / stage.width) * (medals.length + 1)) - 1;
    const medal = medals[clamp(nearest, 0, medals.length - 1)];
    medal.height = Math.max(medal.height, 0.01);
    medal.speed = 2.6;
    medal.spin = nearest % 2 ? 200 : -200;
    stage.wake();
  });
  return canvas;
}
