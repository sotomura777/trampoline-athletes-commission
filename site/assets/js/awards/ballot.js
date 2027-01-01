// The ballot of one event: the five places, the nominees to choose from and the button that sends the vote.
import { flagIcon, make } from '../preview/parts.js';
import { ballotPlace, fullName, names } from './cards.js';

const byId = (id) => document.getElementById(id);

function nomineeButton(nominee, picked, choose) {
  const button = make('button', 'ae-nominee',
    make('span', 'ae-names', ...names(nominee)),
    make('span', 'ae-facts', flagIcon(nominee.country), [nominee.country, ...nominee.honours].join(' · ')),
    make('span', 'ae-mark'));
  button.type = 'button';
  button.setAttribute('aria-pressed', String(picked));
  button.addEventListener('click', choose);
  return make('li', '', button);
}

export function nomineeList(nominees) {
  return nominees.map((nominee) => make('li', '', make('div', 'ae-nominee ae-still',
    make('span', 'ae-names', ...names(nominee)),
    make('span', 'ae-facts', flagIcon(nominee.country), [nominee.country, ...nominee.honours].join(' · ')))));
}

function statusOf(votes, event, places) {
  const missing = places - votes.picksOf(event.id).length;
  if (votes.isSent(event.id)) return 'Your vote is in. You can change it until the vote closes.';
  if (missing > 0) return `Choose ${missing} more.`;
  return votes.wasSent(event.id) ? 'You changed your five. Send them again to change your vote.' : 'Your five are ready. Send your vote.';
}

// Returns the nominees in the five places.
// changed: called after every choice or vote, to draw the page again. notice: a message that replaces the usual one.
export function showBallot({ votes, event, code, places, changed, notice }) {
  const picks = votes.picksOf(event.id);
  const byNominee = new Map(event.nominees.map((nominee) => [nominee.id, nominee]));
  const choose = (nominee) => {
    if (!picks.includes(nominee.id) && picks.length === places) {
      changed(`You already have ${places}. Take one out before you add ${fullName(nominee)}.`);
      return;
    }
    votes.toggle(event.id, nominee.id);
    changed();
  };
  const five = Array.from({ length: places }, (_, at) => byNominee.get(picks[at]) ?? null);
  byId('ae-places').replaceChildren(...five.map((nominee, at) => ballotPlace(nominee, code, at + 1)));
  byId('ae-nominees').replaceChildren(...event.nominees.map((nominee) => (
    nomineeButton(nominee, picks.includes(nominee.id), () => choose(nominee)))));
  byId('ae-status').textContent = notice ?? statusOf(votes, event, places);
  const send = byId('ae-send');
  send.disabled = picks.length !== places || votes.isSent(event.id);
  send.onclick = async () => {
    send.disabled = true;
    try {
      await votes.send(event.id);
      changed();
    } catch (error) {
      changed(error instanceof TypeError ? 'No connection. Your five are kept here: try again.' : error.message);
    }
  };
  return five.filter(Boolean);
}
