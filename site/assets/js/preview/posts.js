// "Were you there?": each athlete picks their name and gets the post of their result.
import { make, section } from './parts.js';
import { entryOf, eventKey, peopleOf } from '../share-cards/post-choices.js';

function addStyles() {
  if (document.querySelector('link[href$="share-cards.css"]')) return;
  const link = make('link');
  link.rel = 'stylesheet';
  link.href = '/assets/css/share-cards.css';
  document.head.append(link);
}

async function readJson(address) {
  const answer = await fetch(address);
  // the hosting answers a missing file with the home page, not with an error
  if (!answer.ok || !answer.headers.get('content-type')?.includes('json')) return null;
  return answer.json();
}

export const readPosts = (eventId) => readJson(`/data/posts/${eventId}.json`).catch(() => null);

async function open(button, posts, key, id) {
  const words = button.textContent;
  button.disabled = true;
  try {
    const { openPost } = await import('../share-cards/post-window.js');
    await openPost(posts, key, id);
  } catch {
    button.textContent = 'Could not open. Try again';
    setTimeout(() => { button.textContent = words; }, 3000);
  }
  button.disabled = false;
}

// chosen: the athlete of the address (&post=<wg_id>). onChoose tells the page, which keeps it in the address.
export function postMaker(posts, block, chosen, onChoose) {
  const key = eventKey(block.discipline, block.gender);
  const people = posts ? peopleOf(posts, key) : [];
  if (!people.length) return null;
  addStyles();
  const picker = make('select');
  picker.id = 'cp-me';
  picker.append(new Option('Choose your name', ''), ...people.map(({ id, label }) => new Option(label, id)));
  picker.value = entryOf(posts, key, chosen) ? chosen : '';
  const button = make('button', 'cp-post', 'Make my post');
  button.type = 'button';
  button.disabled = !picker.value;
  button.addEventListener('click', () => open(button, posts, key, picker.value));
  picker.addEventListener('change', () => {
    button.disabled = !picker.value;
    onChoose(picker.value);
  });
  const label = make('label', 'cp-pick', make('span', '', 'Your name'), picker);
  return section('For the athletes', 'Were you there?',
    make('p', 'cp-note', 'Your result as an image for Instagram, with the caption written. Every athlete of this event has one.'),
    make('div', 'cp-mine', label, button));
}
