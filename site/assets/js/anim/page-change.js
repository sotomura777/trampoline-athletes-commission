// Between two pages: the bed comes down, takes the weight and springs back up. On the way to tumbling, the track crosses instead.
import { still } from './pen.js';

const COVERED_AFTER = 275; // milliseconds until the screen is covered and the page can change
const BED = [
  { transform: 'translateY(-104%)', easing: 'cubic-bezier(.5,0,.9,.6)' },
  { transform: 'translateY(0)', offset: 0.36, easing: 'ease-out' },
  { transform: 'translateY(2.5%)', offset: 0.5, easing: 'cubic-bezier(.5,0,.8,.4)' },
  { transform: 'translateY(-104%)' },
];
const TRACK = [
  { transform: 'translateX(-104%)', easing: 'cubic-bezier(.6,0,.7,.7)' },
  { transform: 'translateX(0)', offset: 0.36 },
  { transform: 'translateX(0)', offset: 0.48, easing: 'cubic-bezier(.3,.3,.4,1)' },
  { transform: 'translateX(104%)' },
];
const WAYS = { bed: { frames: BED, duration: 720 }, track: { frames: TRACK, duration: 720 } };

const curtain = document.createElement('div');
curtain.setAttribute('aria-hidden', 'true');
const goNow = window.TAC_GO;
let pending = null;

function go(route) {
  if (pending || route === TAC_ROUTE()) {
    clearTimeout(pending);
    pending = null;
    goNow(route);
    return;
  }
  const way = route === 'tum' ? 'track' : 'bed';
  curtain.className = `pc-curtain pc-${way}`;
  curtain.animate(WAYS[way].frames, { duration: WAYS[way].duration });
  pending = setTimeout(() => {
    pending = null;
    goNow(route);
  }, COVERED_AFTER);
}

// on phones the page changes at once
if (!still && matchMedia('(min-width: 1241px)').matches && typeof goNow === 'function') {
  document.body.append(curtain);
  window.TAC_GO = go;
}
