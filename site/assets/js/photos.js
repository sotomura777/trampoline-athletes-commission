// Photos of the athletes on the select screen, the golden cards and the legends page.
// Reads /data/photos.json. An athlete without photos keeps the drawn figure.
(() => {
  const STILL = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const JUMP_MS = 2700;
  const RISE_MS = 950;
  const FALL_MS = 620;
  const STANDING = 0.8; // height of a standing athlete as a share of the stage
  const APEX = 0.42; // where the middle of the body is at the top of the jump
  const card = document.getElementById('axcard');
  const legends = document.getElementById('sxlbody');
  let photos = {};
  let running = 0; // changes when another athlete or view takes over, which stops the old animation

  const worldId = index => window.TAC_DATA.A[index][0];
  const photosOf = index => photos[worldId(index)];
  const smooth = t => t * t * (3 - 2 * t);
  const element = (tag, className, text) => {
    const made = document.createElement(tag);
    made.className = className;
    if (text) made.textContent = text;
    return made;
  };
  function image(photo, className, alt) {
    const made = element('img', className);
    made.src = photo.src;
    made.width = photo.width;
    made.height = photo.height;
    made.alt = alt || '';
    return made;
  }

  /* ---------- the jump ---------- */
  function place(figure, stage, photo, turn, height) {
    const full = stage.clientHeight;
    const size = full * STANDING * photo.size;
    const ground = full - size / 2;
    const middle = ground + (full * APEX - ground) * height;
    figure.style.height = size + 'px';
    figure.style.transform = `translate(-50%, -50%) translateY(${middle}px) rotate(${turn - photo.turn}deg)`;
  }
  function animate(duration, draw, done) {
    const mine = running;
    const start = performance.now();
    const tick = now => {
      if (mine !== running) return;
      const t = Math.min(1, (now - start) / duration);
      draw(t);
      if (t < 1) requestAnimationFrame(tick);
      else if (done) done();
    };
    requestAnimationFrame(tick);
  }
  function pressBed(stage) {
    const bed = stage.parentElement.querySelector('.sx-stage');
    if (!bed || STILL) return;
    bed.classList.remove('ph-press');
    void bed.getBoundingClientRect(); // restarts the CSS animation
    bed.classList.add('ph-press');
  }
  const closest = (frames, turn) => frames.reduce((a, b) => (Math.abs(b.turn - turn) < Math.abs(a.turn - turn) ? b : a));

  // a whole routine jump: real frames of the same athlete, one after the other
  function playSequence(stage, figures, frames, done) {
    const last = frames[frames.length - 1].turn;
    pressBed(stage);
    animate(
      JUMP_MS,
      t => {
        const turn = last * smooth(Math.max(0, Math.min(1, (t - 0.1) / 0.78)));
        const now = closest(frames, turn);
        figures.forEach((figure, k) => {
          figure.style.visibility = frames[k] === now ? 'visible' : 'hidden';
        });
        place(figures[frames.indexOf(now)], stage, now, turn, 4 * t * (1 - t));
      },
      () => {
        pressBed(stage);
        done();
      },
    );
  }
  // one photo: take off standing up, turn until the position of the photo, then stay in the air
  function rise(stage, figure, photo) {
    if (STILL) {
      place(figure, stage, photo, photo.turn, 1);
      return;
    }
    pressBed(stage);
    animate(
      RISE_MS,
      t => place(figure, stage, photo, photo.turn * smooth(t), 1 - (1 - t) ** 2),
      () => hover(stage, figure, photo),
    );
  }
  function hover(stage, figure, photo) {
    animate(1e9, () => {
      const seconds = performance.now() / 1000;
      place(figure, stage, photo, photo.turn + Math.sin(seconds * 0.9) * 2.5, 1 + Math.sin(seconds * 1.4) * 0.025);
    });
  }
  function jumpAgain(stage, figure, photo) {
    running++;
    if (STILL) return;
    const end = Math.sign(photo.turn) * 360;
    animate(
      FALL_MS,
      t => place(figure, stage, photo, photo.turn + (end - photo.turn) * smooth(t), 1 - t * t),
      () => rise(stage, figure, photo),
    );
  }

  /* ---------- the stage of one athlete ---------- */
  function creditLine(credit) {
    const line = element('p', 'ph-credit', 'Photo: ');
    if (!credit.source) {
      line.append(credit.author);
      return line;
    }
    const link = (text, href) => {
      const made = element('a', '', text);
      made.href = href;
      made.target = '_blank';
      made.rel = 'noopener';
      return made;
    };
    line.append(link(credit.author, credit.source), ', ');
    line.append(credit.licence_url ? link(credit.licence, credit.licence_url) : credit.licence, ', edited');
    return line;
  }
  function buildStage(set, name) {
    const stage = element('div', 'ph-stage');
    const portrait = set.portrait && image(set.portrait, 'ph-portrait', name);
    const flight = set.flight && image(set.flight, 'ph-flying', `${name} in the air`);
    const frames = set.sequence ? set.sequence.frames : [];
    const figures = frames.map(frame => image(frame, 'ph-flying'));
    [portrait, flight, ...figures].filter(Boolean).forEach(part => stage.append(part));
    const button = element('button', 'ph-button');
    const credits = element('div', 'ph-credits');
    button.type = 'button';
    const view = (kind, label, action) => {
      running++;
      stage.dataset.view = kind;
      figures.forEach(figure => {
        figure.style.visibility = 'hidden';
      });
      button.textContent = label;
      button.onclick = action;
      credits.replaceChildren(creditLine(set[kind].credit));
    };
    const showPortrait = () => {
      const label = frames.length ? 'Watch the jump' : 'See in flight';
      view('portrait', label, frames.length ? showSequence : showFlight);
      button.hidden = !(frames.length || flight) || (frames.length > 0 && STILL);
    };
    const showFlight = () => {
      view('flight', portrait ? 'See the portrait' : 'Jump again', portrait ? showPortrait : () => jumpAgain(stage, flight, set.flight));
      rise(stage, flight, set.flight);
    };
    const showSequence = () => {
      view('sequence', 'Back to the portrait', showPortrait);
      playSequence(stage, figures, frames, () => setTimeout(() => stage.dataset.view === 'sequence' && showPortrait(), 450));
    };
    const start = () => {
      if (frames.length && !STILL) showSequence();
      else if (portrait) showPortrait();
      else showFlight();
    };
    return { stage, button, credits, start, all: [...stage.querySelectorAll('img')] };
  }
  const ready = pictures => Promise.all(pictures.map(picture => picture.decode().catch(() => {})));

  function dressCard() {
    const current = card.querySelector('.sx-rt.on');
    const centre = card.querySelector('.sx-ctr');
    if (!current || !centre || centre.dataset.photos) return;
    centre.dataset.photos = 'done';
    running++;
    card.querySelectorAll('[data-sx]').forEach(button => dressThumb(button));
    const set = photosOf(+current.dataset.sx);
    if (!set) return;
    const name = window.TAC_DATA.A[+current.dataset.sx][1];
    const parts = buildStage(set, name);
    const figure = centre.querySelector('.sx-fig');
    figure.replaceWith(parts.stage);
    centre.classList.add('ph-on');
    const tools = element('div', 'ph-tools');
    tools.append(parts.button, parts.credits);
    centre.append(tools);
    const mine = running;
    ready(parts.all).then(() => mine === running && parts.start());
  }
  function dressThumb(button) {
    const set = photosOf(+button.dataset.sx);
    const figure = button.querySelector('.sx-fig');
    if (set && figure) figure.replaceWith(image(set.thumb, 'ph-thumb'));
  }

  /* ---------- the legends page ---------- */
  function dressLegends() {
    legends.querySelectorAll('.sx-lc[data-lg]').forEach(button => {
      const set = photosOf(+button.dataset.lg);
      const figure = button.querySelector('.sx-fig');
      if (!set || !figure) return;
      const photo = set.portrait || set.flight;
      button.classList.add(set.portrait ? 'ph-card-portrait' : 'ph-card-flight');
      figure.replaceWith(image(photo, 'ph-card'));
    });
  }

  const watch = (root, dress) => {
    dress();
    new MutationObserver(dress).observe(root, { childList: true, subtree: true });
  };
  fetch('/data/photos.json')
    .then(answer => answer.json())
    .then(answer => {
      photos = answer;
      watch(card, dressCard);
      watch(legends, dressLegends);
    });
})();
