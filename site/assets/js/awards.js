// The page /awards: the vote of the All-Europe Teams and, when it closes, the two teams.
// The nominees come from /data/all_europe.json, chosen and in order. The votes are counted by the server (worker/awards.js).
import { make } from './preview/parts.js';
import { credits, teamPlace } from './awards/cards.js';
import { nomineeList, showBallot } from './awards/ballot.js';
import { createVotes, fetchTeams } from './awards/votes.js';

const data = await (await fetch('/data/all_europe.json')).json();
const byId = (id) => document.getElementById(id);
const votes = createVotes(data.season);
const chosen = { discipline: 0, event: 0, team: 0 };
const day = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
let teams = null;

function stateNow() {
  const { opens, closes } = data.voting;
  if (!opens || !closes) return 'undecided';
  if (Date.now() < Date.parse(opens)) return 'before';
  return Date.now() <= Date.parse(closes) ? 'open' : 'closed';
}

const INTRO = {
  undecided: () => 'These are the nominees. The vote opens soon.',
  before: () => `These are the nominees. The vote opens on ${day.format(new Date(data.voting.opens))}.`,
  open: () => `Choose your five in each event. The vote closes on ${day.format(new Date(data.voting.closes))}.`,
  closed: () => 'The vote is closed. These are the teams you chose.',
};

function tabs(holder, names, at, done, choose) {
  holder.replaceChildren(...names.map((name, place) => {
    const tab = make('button', done(place) ? 'ae-done' : '', name);
    tab.type = 'button';
    tab.setAttribute('aria-pressed', String(place === at));
    if (done(place)) tab.append(make('span', 'ae-hidden', ' (voted)'));
    tab.addEventListener('click', () => choose(place));
    return tab;
  }));
}

function showTabs(discipline, state) {
  const voted = (event) => state === 'open' && votes.wasSent(event.id);
  tabs(byId('ae-disciplines'), data.disciplines.map((one) => one.name), chosen.discipline,
    (at) => data.disciplines[at].events.every(voted), (at) => {
      chosen.discipline = at;
      chosen.event = 0;
      draw();
    });
  tabs(byId('ae-events'), discipline.events.map((event) => event.gender), chosen.event, (at) => voted(discipline.events[at]), (at) => {
    chosen.event = at;
    draw();
  });
  tabs(byId('ae-teams'), data.teams, chosen.team, () => false, (at) => {
    chosen.team = at;
    draw();
  });
}

function showTeam(event, code) {
  const byNominee = new Map(event.nominees.map((nominee) => [nominee.id, nominee]));
  const members = (teams?.[event.id]?.[chosen.team] ?? []).map((id) => byNominee.get(id)).filter(Boolean);
  byId('ae-places').replaceChildren(...members.map((nominee) => teamPlace(nominee, code)));
  const problem = teams ? 'Not enough votes to make this team.' : 'The teams could not be loaded. Try again in a minute.';
  byId('ae-status').textContent = members.length ? '' : problem;
  return members;
}

// redrawing replaces the buttons, so the one in use gets the focus back
function keepingFocus(redraw) {
  const holder = document.activeElement?.closest('#ae-nominees, .ae-tabs');
  const at = holder ? [...holder.querySelectorAll('button')].indexOf(document.activeElement) : -1;
  redraw();
  if (at >= 0) holder.querySelectorAll('button')[at]?.focus({ preventScroll: true });
}

function draw(notice) {
  const state = stateNow();
  const discipline = data.disciplines[chosen.discipline];
  const event = discipline.events[chosen.event];
  byId('ae-page').dataset.state = state;
  byId('ae-intro').textContent = INTRO[state]();
  let inPlaces = [];
  keepingFocus(() => {
    showTabs(discipline, state);
    if (state === 'open') {
      inPlaces = showBallot({ votes, event, code: discipline.code, places: data.athletes_per_team, changed: draw, notice });
    } else if (state === 'closed') inPlaces = showTeam(event, discipline.code);
    else byId('ae-nominees').replaceChildren(...nomineeList(event.nominees));
  });
  byId('ae-credits').replaceChildren(...credits(inPlaces));
}

byId('ae-season').textContent = data.season;
draw();
if (stateNow() === 'open') await votes.load().catch(() => {});
if (stateNow() === 'closed') teams = await fetchTeams().catch(() => null);
draw();
