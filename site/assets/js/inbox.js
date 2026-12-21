// The inbox of the commission. The key stays on this device; the server only knows its hash.
// Everything people wrote is shown as plain text (textContent), never as HTML.
(() => {
  const STORAGE = 'tac-inbox-key';
  const KINDS = { correction: 'Correction', new_data: 'New data', feedback: 'Feedback' };
  const FILTERS = [['new', 'To check'], ['accepted', 'Accepted'], ['declined', 'Declined']];
  const byId = id => document.getElementById(id);
  let items = [];
  let filter = 'new';

  const key = () => localStorage.getItem(STORAGE) || '';

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function link(address, text) {
    const node = element('a', text || address);
    node.href = address;
    node.rel = 'noopener noreferrer';
    node.target = '_blank';
    return node;
  }

  async function ask(path, body) {
    const options = { headers: { authorization: `Bearer ${key()}` } };
    if (body) Object.assign(options, { method: 'POST', body: JSON.stringify(body) });
    const response = await fetch(`/api/contributions${path}`, options);
    const answer = await response.json();
    if (!response.ok) throw Object.assign(new Error(answer.error), { status: response.status });
    return answer;
  }

  function labelled(label, content) {
    const line = element('p');
    line.append(element('b', `${label}: `), content);
    return line;
  }

  function button(text, action) {
    const node = element('button', text);
    node.type = 'button';
    node.addEventListener('click', action);
    return node;
  }

  function itemNode(item) {
    const node = element('li');
    const when = new Date(item.created_at).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
    node.append(element('h2', KINDS[item.kind]), element('p', when, 'meta'));
    if (item.page) node.append(labelled('Page', link(item.page, item.subject || item.page)));
    node.append(element('p', item.message));
    if (item.right_value) node.append(labelled('Right value', item.right_value));
    if (item.source) node.append(labelled('Source', /^https?:\/\/\S+$/i.test(item.source) ? link(item.source) : item.source));
    const from = [item.name, item.email].filter(Boolean).join(', ');
    node.append(labelled('From', from || 'anonymous'));
    const actions = element('div', '', 'actions');
    if (item.status !== 'accepted') actions.append(button('Accept', () => mark(item, 'accepted')));
    if (item.status !== 'declined') actions.append(button('Decline', () => mark(item, 'declined')));
    if (item.status !== 'new') actions.append(button('Back to check', () => mark(item, 'new')));
    if (item.status === 'declined') actions.append(eraseButton(item));
    node.append(actions);
    return node;
  }

  // asks twice, because it cannot be undone
  function eraseButton(item) {
    const node = button('Erase for good', () => {
      if (node.dataset.sure) mark(item, 'erase');
      node.dataset.sure = '1';
      node.textContent = 'Press again to erase';
    });
    return node;
  }

  function draw() {
    byId('filters').replaceChildren(...FILTERS.map(([status, text]) => {
      const count = items.filter(item => item.status === status).length;
      const node = button(`${text} ${count}`, () => { filter = status; draw(); });
      node.setAttribute('aria-pressed', String(status === filter));
      return node;
    }));
    const shown = items.filter(item => item.status === filter);
    byId('items').replaceChildren(...(shown.length ? shown.map(itemNode) : [element('p', 'Nothing here.', 'empty')]));
  }

  async function mark(item, status) {
    await ask('/status', { id: item.id, status });
    if (status === 'erase') items = items.filter(other => other !== item);
    else item.status = status;
    draw();
  }

  function showDoor(message) {
    byId('room').hidden = true;
    byId('door').hidden = false;
    byId('door-error').textContent = message;
  }

  async function enter() {
    if (!key()) return showDoor('');
    try {
      items = (await ask('')).items;
      byId('door').hidden = true;
      byId('room').hidden = false;
      draw();
    } catch (problem) {
      if (problem.status === 401) localStorage.removeItem(STORAGE);
      showDoor(problem.message || 'The inbox did not open. Try again.');
    }
  }

  byId('door').addEventListener('submit', event => {
    event.preventDefault();
    localStorage.setItem(STORAGE, byId('key').value.trim());
    enter();
  });
  byId('leave').addEventListener('click', () => {
    localStorage.removeItem(STORAGE);
    items = [];
    showDoor('');
  });

  // a private link can carry the key after "#", a part that browsers never send to the server
  const given = /^#key=([0-9a-f]{32,})$/.exec(location.hash);
  if (given) {
    localStorage.setItem(STORAGE, given[1]);
    history.replaceState(null, '', location.pathname);
  }
  enter();
})();
