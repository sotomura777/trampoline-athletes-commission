// The drawing tools shared by every animation of the site.
// The large athlete and the trampoline bed are the ones of the eras page (assets/js/eras/draw.js and bed.js, loaded before).
/* global athlete, bed, limb, reach, POSES, blend */
export const eras = { athlete, bed, limb, reach, POSES, blend };

export const INK = '#0a0f3c';
export const PAPER = '#fffaf4';
export const RED = '#e60046';
globalThis.RED = RED; // the drawing of the eras page takes the colour of the leotard from here
export const RAD = Math.PI / 180;

export const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
export const mix = (from, to, t) => from + (to - from) * t;
export const clamp = (value, low = 0, high = 1) => Math.max(low, Math.min(high, value));
export const arc = (t) => 4 * t * (1 - t);
export const part = (value, from, to) => clamp((value - from) / (to - from));

export function ease(value) {
  const t = clamp(value);
  return t * t * (3 - 2 * t);
}

// A canvas that draws only while it is on the screen. draw(ctx, stage, seconds since the last frame) returns false to rest.
export class Stage {
  constructor(canvas, draw) {
    Object.assign(this, { canvas, draw, ctx: canvas.getContext('2d'), width: 0, height: 0, visible: false, frame: 0, last: 0 });
    this.sizes = new ResizeObserver(() => this.fit());
    this.sizes.observe(canvas);
    this.watcher = new IntersectionObserver((entries) => {
      this.visible = entries[entries.length - 1].isIntersecting;
      if (this.visible) this.wake();
    }, { threshold: 0.3 });
    this.watcher.observe(canvas);
  }

  fit() {
    const density = Math.min(2, devicePixelRatio || 1);
    this.width = this.canvas.clientWidth;
    this.height = this.canvas.clientHeight;
    this.canvas.width = Math.round(this.width * density);
    this.canvas.height = Math.round(this.height * density);
    this.density = density;
    this.paint(0);
  }

  paint(seconds) {
    if (!this.width) return false;
    this.ctx.setTransform(this.density, 0, 0, this.density, 0, 0);
    this.ctx.clearRect(0, 0, this.width, this.height);
    return this.draw(this.ctx, this, seconds) !== false;
  }

  wake() {
    if (this.frame) return;
    this.last = 0;
    this.frame = requestAnimationFrame((now) => this.tick(now));
  }

  tick(now) {
    this.frame = 0;
    if (!this.canvas.isConnected) {
      this.sizes.disconnect();
      this.watcher.disconnect();
      return;
    }
    const seconds = this.last ? Math.min(0.05, (now - this.last) / 1000) : 0;
    this.last = now;
    if (this.paint(seconds) && this.visible) this.frame = requestAnimationFrame((next) => this.tick(next));
  }
}
