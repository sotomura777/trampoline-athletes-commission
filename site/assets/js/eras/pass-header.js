// The opening picture of an era of double mini or tumbling: the approved apparatus and gymnast, doing one pass and landing it.
import { Stage, still } from '../anim/pen.js';
import { drawGymnast } from '../anim/gymnast.js';
import { APPARATUS } from '../anim/apparatus.js';

const SECONDS = 5; // one pass, from the run-up to the landing
// moments of the pass that stay behind, faded, so the whole pass can be read when the gymnast has landed
const TRAIL = { dmt: [0.3, 0.63, 0.68, 0.73, 0.83, 0.88, 0.92], tum: [0.1, 0.25, 0.33, 0.42, 0.5, 0.59, 0.67, 0.76, 0.87, 0.91] };
const FADED = 0.28;
const { discipline } = document.body.dataset;
const { pass, layout, draw: drawApparatus } = APPARATUS[discipline];

// drawn solid on a sheet of its own and faded as a whole, so the limbs do not show through each other
function drawTrail(ctx, stage, path, done) {
  const sheet = document.createElement('canvas');
  sheet.width = stage.canvas.width;
  sheet.height = stage.canvas.height;
  if (!sheet.width || !sheet.height) return;
  const pen = sheet.getContext('2d');
  pen.scale(stage.density, stage.density);
  for (const moment of TRAIL[discipline]) {
    if (moment >= done) break;
    const past = pass.at(moment, path, 0);
    drawGymnast(pen, past.x, past.y, path.size, past.pose, past);
  }
  ctx.globalAlpha = FADED;
  ctx.drawImage(sheet, 0, 0, stage.width, stage.height);
  ctx.globalAlpha = 1;
}

function show() {
  let done = still ? 1 : 0;
  new Stage(document.querySelector('#data header canvas'), (ctx, stage, seconds) => {
    done = Math.min(1, done + seconds / SECONDS);
    const path = layout(stage.width, stage.height);
    const now = pass.at(done, path, done === 1 ? 1 : 0);
    drawApparatus(ctx, stage.width, path, now);
    drawTrail(ctx, stage, path, done);
    drawGymnast(ctx, now.x, now.y, path.size, now.pose, now);
    return done < 1;
  });
}

document.addEventListener('era-shown', show);
show();
