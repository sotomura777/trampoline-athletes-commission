// Real photos of the athletes in the story: portraits, standing photos and a jump made of consecutive frames.
// The list comes from /data/photos.json, by World Gymnastics id. Without a photo the drawn figure stays.
const photographed = {};
const picture = file => {
  const im = new Image();
  im.onload = () => {
    im.ok = true;
    dirty = true;
  };
  im.src = file;
  return im;
};
fetch('/data/photos.json')
  .then(answer => answer.json())
  .then(list => {
    const shown = new Set(ERAS.flatMap(e => e.beats.flatMap(b => b.who.map(w => w.id))));
    const credits = new Map();
    for (const id of Object.keys(list)) {
      if (!shown.has(+id)) continue;
      const { portrait: face, sequence } = list[id];
      photographed[id] = {
        portrait: face && picture(face.src),
        frames: sequence && sequence.frames.map(frame => ({ ...frame, im: picture(frame.src) })),
      };
      [face, sequence].filter(Boolean).forEach(photo => credits.set(photo.credit.author, photo.credit));
    }
    creditPhotos([...credits.values()]);
  });
function creditPhotos(credits) {
  const line = document.getElementById('photo-credits');
  const link = (text, href) => Object.assign(document.createElement('a'), { textContent: text, href, target: '_blank', rel: 'noopener' });
  line.textContent = 'Photos, edited: ';
  credits.forEach((credit, k) => {
    if (k) line.append('; ');
    line.append(link(credit.author, credit.source), ', ', credit.licence_url ? link(credit.licence, credit.licence_url) : credit.licence);
  });
  line.append('.');
}
const portraitOf = w => {
  const im = photographed[w.id] && photographed[w.id].portrait;
  return im && im.ok ? im : null;
};
const sequenceOf = w => {
  const frames = photographed[w.id] && photographed[w.id].frames;
  return frames && frames.every(frame => frame.im.ok) ? frames : null;
};

/* ---------- a jump made of real frames ---------- */
const FRAME_SCALE = 1.3; // photos of a tucked body need more room than the drawn figure
const HOLD_TURN = 55; // the frame with the face visible, where the reader stops
function drawFrame(c, frames, x, y, h, f, turns, alpha) {
  const total = turns * 360,
    hold = total - 360 + HOLD_TURN,
    turned = f < 0.5 ? hold * Math.pow(ease(f / 0.5), 0.8) : mix(hold, total, Math.pow((f - 0.5) / 0.5, 1.6)),
    own = -frames[frames.length - 1].turn;
  // extra somersaults repeat the first one of the photos
  const inPhotos = turned > total - own ? turned - (total - own) : turned % 360,
    frame = frames.reduce((a, b) => (Math.abs(-b.turn - inPhotos) < Math.abs(-a.turn - inPhotos) ? b : a));
  drawPhoto(c, frame.im, x, y, h * FRAME_SCALE * frame.size, -inPhotos - frame.turn, alpha);
}

/* ---------- portraits ---------- */
// one athlete, or two when both have a portrait; the athlete with a real jump keeps jumping
function portraitScene(c, W, H, L, f, who) {
  const faces = who.map(portraitOf);
  if (!who.length || faces.some(im => !im) || who.some(sequenceOf)) return false;
  if (who.length === 1) {
    portrait(c, W, H, L, f, faces[0], who[0].name);
    return true;
  }
  who.forEach((w, k) => {
    const cx = L.cx + (k ? 1 : -1) * L.w * 0.27;
    portrait(c, W, H, { ...L, cx, wide: L.w * 0.5, tall: H * (L.small ? 0.4 : 0.62), late: k * 0.12 }, f, faces[k], w.name);
  });
  return true;
}
function portrait(c, W, H, L, f, im, name, flight) {
  const t = ease(Math.min(1, Math.max(0, f - (L.late || 0)) * 2.4)),
    wide = L.wide || (L.small ? W * 0.92 : W * 0.5),
    h = Math.min(L.tall || H * (L.small ? 0.54 : 0.9), (wide * im.height) / im.width),
    w = (h * im.width) / im.height,
    x = L.cx - w / 2 + (1 - t) * W * 0.12,
    floor = L.small ? H * 0.575 : H - 62,
    y = floor - h;
  c.save();
  c.beginPath();
  c.rect(0, 0, W, floor);
  c.clip();
  if (flight && flight.ok)
    for (let k = 0; k < 5; k++) {
      const u = (k + 0.5) / 5,
        fx = L.cx - W * (L.small ? 0.6 : 0.34) + u * W * (L.small ? 1.2 : 0.68);
      drawPhoto(c, flight, fx, y + h * (0.62 - 0.42 * 4 * u * (1 - u)) - f * 30, h * 0.5, 180 + u * 360, 0.2);
    }
  const dx = (L.small ? 12 : 26) * t * (L.wide ? 0.6 : 1),
    dy = L.small ? 8 : 14;
  c.globalAlpha = 0.9 * t;
  c.drawImage(shadowOf(im), x - dx, y + dy, w, h);
  c.globalAlpha = Math.min(1, t * 3);
  c.drawImage(im, x, y, w, h);
  c.restore();
  label(c, L, { name }, L.cx, L.small ? H * 0.55 : H * 0.79, true);
}
// rises from behind the bed, about as tall as the drawn figures
function standingPhoto(c, w, x, base, h, wide, t) {
  const im = portraitOf(w);
  if (!im) return false;
  const tall = Math.min(h, (wide * im.height) / im.width),
    broad = (tall * im.width) / im.height,
    y = base - tall + (1 - t) * h * 0.25;
  c.save();
  c.beginPath();
  c.rect(x - wide, 0, wide * 2, base);
  c.clip();
  c.globalAlpha = 0.9 * t;
  c.drawImage(shadowOf(im), x - broad / 2 - 8 * t, y + 6, broad, tall);
  c.globalAlpha = t;
  c.drawImage(im, x - broad / 2, y, broad, tall);
  c.restore();
  return true;
}
// the same photo in flat ink, printed a little to the side
const shadows = new Map();
function shadowOf(im) {
  if (!shadows.has(im)) {
    const flat = document.createElement('canvas');
    flat.width = im.width;
    flat.height = im.height;
    const d = flat.getContext('2d');
    d.drawImage(im, 0, 0);
    d.globalCompositeOperation = 'source-in';
    d.fillStyle = INK;
    d.fillRect(0, 0, im.width, im.height);
    shadows.set(im, flat);
  }
  return shadows.get(im);
}
