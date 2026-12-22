// What both share windows do with the image: move the photo with a finger, share it or save it.
import { WIDTH } from './kit.js';

export const canShareImages = () => Boolean(navigator.canShare?.({ files: [new File([''], 'card.png', { type: 'image/png' })] }));

export function saveImage(file) {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(file);
  link.download = file.name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 10000);
}

export async function shareImage(file) {
  try {
    await navigator.share({ files: [file] });
  } catch (problem) {
    if (problem.name !== 'AbortError') saveImage(file);
  }
}

// state.frame = { zoom, x, y } changes while the photo is dragged
export function dragPhoto(canvas, isMovable, state, redraw) {
  let last = null;
  canvas.addEventListener('pointerdown', (event) => {
    if (!isMovable()) return;
    last = [event.clientX, event.clientY];
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove', (event) => {
    if (!last) return;
    const scale = WIDTH / canvas.clientWidth;
    state.frame.x += (event.clientX - last[0]) * scale;
    state.frame.y += (event.clientY - last[1]) * scale;
    last = [event.clientX, event.clientY];
    redraw();
  });
  const stop = () => { last = null; };
  canvas.addEventListener('pointerup', stop);
  canvas.addEventListener('pointercancel', stop);
}
