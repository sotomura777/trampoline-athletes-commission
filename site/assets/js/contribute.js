// "Fix or add data": on every page, anyone can send a correction, new data or feedback to the commission.
// It is saved by worker/contributions.js. Nothing in the database changes before someone checks it.
(() => {
  const KINDS = {
    correction: {
      label: 'Correction',
      message: ['What is wrong?', 'For example: my score in the final of Baku 2021.'],
      right: ['What is the right value?', ''],
    },
    new_data: {
      label: 'New data',
      message: ['What can you add?', 'A result, a score, a competition, a year of birth, a photo you own.'],
      right: null,
    },
    feedback: {
      label: 'Feedback',
      message: ['What should be better?', 'An idea, a problem on the site, something you miss.'],
      right: null,
    },
  };
  const PEN = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
    + '<path d="M3 17.2V21h3.800L17.9 9.9l-3.800-3.800zM20.700 7.100a1 1 0 0 0 0-1.400l-2.400-2.400a1 1 0 0 0-1.400 0L15 5.200 18.800 9z"/></svg>';

  const kindChoices = Object.entries(KINDS)
    .map(([value, kind]) => `<label><input type="radio" name="kind" value="${value}"><span>${kind.label}</span></label>`)
    .join('');

  const html = `
    <button class="cb-open" type="button" aria-haspopup="dialog" aria-label="Fix or add data">${PEN}<span>Fix or add data</span></button>
    <dialog class="cb-window" aria-labelledby="cb-title">
      <div class="cb-head">
        <h2 id="cb-title">Built by athletes. Made better by you.</h2>
        <p>Help us build the best trampoline database in the world.</p>
        <button class="cb-close" type="button" aria-label="Close">×</button>
      </div>
      <form class="cb-form" novalidate>
        <fieldset class="cb-kinds" aria-label="What do you want to send?">${kindChoices}</fieldset>
        <p class="cb-about">About the page: <b></b></p>
        <label class="cb-field"><span data-text="message"></span>
          <textarea name="message" maxlength="3000" required></textarea><small data-hint="message"></small></label>
        <label class="cb-field" data-field="right"><span data-text="right"></span>
          <input name="right_value" maxlength="1000" autocomplete="off"></label>
        <label class="cb-field" data-field="source"><span>Where can we check it?</span>
          <input name="source" maxlength="500" autocomplete="off"><small>A link to the results, a video or a document. Optional.</small></label>
        <div class="cb-two">
          <label class="cb-field"><span>Your name</span><input name="name" maxlength="80" autocomplete="name"></label>
          <label class="cb-field"><span>Your email</span><input name="email" type="email" maxlength="120" autocomplete="email"></label>
        </div>
        <label class="cb-trap" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
        <p class="cb-note">Name and email are optional. Only the commission sees them, in case we need to ask you something.</p>
        <p class="cb-error" role="alert" hidden></p>
        <button class="cb-send" type="submit">Send to the commission</button>
      </form>
      <div class="cb-done" tabindex="-1" hidden>
        <h3>Thank you!</h3>
        <p>Your message reached the commission. We check everything before it goes into the database.</p>
        <button class="cb-again" type="button">Send another one</button>
      </div>
    </dialog>`;

  const root = document.createElement('div');
  root.innerHTML = html;
  document.body.append(root);
  const find = selector => root.querySelector(selector);
  const dialog = find('dialog');
  const form = find('form');
  const done = find('.cb-done');
  const error = find('.cb-error');
  const send = find('.cb-send');

  const pageName = () => document.title.split(' · ')[0];

  function showKind() {
    const kind = KINDS[form.elements.kind.value];
    find('[data-text="message"]').textContent = kind.message[0];
    find('[data-hint="message"]').textContent = kind.message[1];
    find('[data-field="right"]').hidden = !kind.right;
    if (kind.right) find('[data-text="right"]').textContent = kind.right[0];
    find('[data-field="source"]').hidden = form.elements.kind.value === 'feedback';
  }

  function showForm() {
    done.hidden = true;
    form.hidden = false;
    error.hidden = true;
  }

  function open(kind) {
    showForm();
    form.elements.kind.value = kind in KINDS ? kind : 'correction';
    showKind();
    find('.cb-about b').textContent = pageName();
    dialog.showModal();
  }

  function fail(message) {
    error.textContent = message;
    error.hidden = false;
  }

  function read() {
    const data = Object.fromEntries(new FormData(form));
    if (data.kind !== 'correction') data.right_value = '';
    if (data.kind === 'feedback') data.source = '';
    return { ...data, page: location.pathname + location.search, subject: pageName().slice(0, 200) };
  }

  async function submit(event) {
    event.preventDefault();
    error.hidden = true;
    send.disabled = true;
    send.textContent = 'Sending';
    try {
      const response = await fetch('/api/contributions', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify(read()),
      });
      const answer = await response.json();
      if (!response.ok) throw new Error(answer.error);
      form.elements.message.value = '';
      form.elements.right_value.value = '';
      form.elements.source.value = '';
      form.hidden = true;
      done.hidden = false;
      dialog.scrollTop = 0;
      done.focus();
    } catch (problem) {
      const offline = !problem.message || problem instanceof TypeError || problem instanceof SyntaxError;
      fail(offline ? 'It was not sent. Check your connection and try again: your text is still here.' : problem.message);
    } finally {
      send.disabled = false;
      send.textContent = 'Send to the commission';
    }
  }

  find('.cb-open').addEventListener('click', () => open());
  const shrink = () => find('.cb-open').classList.toggle('small', scrollY > 160);
  addEventListener('scroll', shrink, { passive: true });
  addEventListener('tac:route', shrink);
  find('.cb-close').addEventListener('click', () => dialog.close());
  find('.cb-again').addEventListener('click', showForm);
  form.addEventListener('change', showKind);
  form.addEventListener('submit', submit);
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
})();
