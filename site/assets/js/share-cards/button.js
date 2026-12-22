// "Make a share card": the button on the page of each athlete. The cards themselves are only loaded when it is pressed.
const holder = document.getElementById('axcard');
const withoutCard = new Set();   // athletes with nothing to share: asked once, never again

function addStyles() {
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.href = '/assets/css/share-cards.css';
  document.head.append(link);
}

// the button names the latest moment of the athlete, when there is one
async function nameButton(button, id) {
  const answer = await fetch(`/data/share_cards/${id}.json`);
  // the hosting answers a missing file with the home page, not with an error
  if (!answer.ok || !answer.headers.get('content-type')?.includes('json')) {
    withoutCard.add(id); // before the button goes: its removal calls addButton again
    button.remove();
    return;
  }
  const { highlight } = await answer.json();
  if (highlight) button.textContent = highlight.button;
}

async function open(button, id) {
  button.disabled = true;
  try {
    const { openWindow } = await import('./window.js');
    await openWindow(id);
  } catch {
    button.textContent = 'Could not open. Try again';
  }
  button.disabled = false;
}

// the official profile link carries the id of the athlete who is on the page
async function addButton() {
  const profile = holder.querySelector('.sx-nm .axlink');
  if (!profile || holder.querySelector('.sk-open')) return;
  const id = new URL(profile.href).searchParams.get('id');
  if (withoutCard.has(id)) return;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'sk-open';
  button.textContent = 'Make a share card';
  button.setAttribute('aria-haspopup', 'dialog');
  button.addEventListener('click', () => open(button, id));
  profile.before(button);
  nameButton(button, id).catch(() => {});
}

if (holder) {
  addStyles();
  addButton();
  new MutationObserver(addButton).observe(holder, { childList: true, subtree: true });
}
