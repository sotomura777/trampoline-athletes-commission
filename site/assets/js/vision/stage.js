// Runs the scenes that are on the screen and follows the scroll. A scene with `.vs-beat` texts shows one text at a time.
import { clamp, still } from '../anim/pen.js';

function fit(scene) {
  const density = Math.min(2, devicePixelRatio || 1);
  const [W, H] = [scene.canvas.clientWidth, scene.canvas.clientHeight];
  if (scene.W === W && scene.H === H) return;
  Object.assign(scene, { W, H, density });
  scene.canvas.width = Math.round(W * density);
  scene.canvas.height = Math.round(H * density);
}

function follow(scene, box) {
  const count = scene.beats.length;
  if (!count) return;
  const goal = clamp(-box.top / (box.height - scene.H)) * count;
  scene.q = still || Math.abs(goal - scene.q) > 2 ? goal : scene.q + (goal - scene.q) * 0.18;
  const shown = Math.min(count - 1, Math.floor(scene.q));
  scene.words.classList.toggle('light', scene.lightWords(scene.q));
  if (shown === scene.shown) return;
  scene.shown = shown;
  scene.beats.forEach((beat, k) => {
    beat.classList.toggle('on', k === shown);
    beat.classList.toggle('past', k < shown);
  });
}

function drawIfSeen(scene, seconds) {
  const box = scene.element.getBoundingClientRect();
  if (!box.height || box.bottom < 0 || box.top > innerHeight) return;
  fit(scene);
  follow(scene, box);
  const ctx = scene.canvas.getContext('2d');
  ctx.setTransform(scene.density, 0, 0, scene.density, 0, 0);
  scene.draw(ctx, scene.W, scene.H, scene.q, seconds);
}

// drawings: name of the scene -> { draw(ctx, width, height, beat, seconds), lightWords(beat) }
export async function startScenes(drawings) {
  const scenes = [...document.querySelectorAll('[data-scene]')].map((element) => ({
    element,
    canvas: element.matches('canvas') ? element : element.querySelector('canvas'),
    words: element.querySelector('.vs-words'),
    beats: [...element.querySelectorAll('.vs-beat')],
    q: 0,
    shown: -1,
    lightWords: () => false,
    ...drawings[element.dataset.scene],
  }));
  await document.fonts.ready;
  const frame = (now) => {
    scenes.forEach((scene) => drawIfSeen(scene, now / 1000));
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}
