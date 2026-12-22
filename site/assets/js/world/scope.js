// The buttons of the kind of competition above a list (generator/prototype/scope.py): all of them together first.
const ROOM = '600px';

// calls draw() when the page comes to the screen and at each choice, so nothing is downloaded before it is needed
export function withScope(page, draw) {
  const buttons = [...page.querySelectorAll('[data-scope]')];
  const state = { scope: buttons[0].dataset.scope };
  buttons.forEach((button) => button.addEventListener('click', () => {
    state.scope = button.dataset.scope;
    buttons.forEach((other) => {
      other.classList.toggle('on', other === button);
      other.setAttribute('aria-pressed', String(other === button));
    });
    draw();
  }));
  whenSeen(page, draw);
  return state;
}

// only the kinds of competition that the list has
export function showScopes(page, known) {
  page.querySelectorAll('[data-scope]').forEach((button) => { button.hidden = !known.includes(button.dataset.scope); });
}

// a file downloaded once, the first time it is asked for. After a failed download the next call tries again.
export function once(address) {
  let loading = null;
  return () => {
    loading ||= fetch(address).then((answer) => answer.json()).catch((error) => {
      loading = null;
      throw error;
    });
    return loading;
  };
}

// one button of a group is chosen
export function choose(buttons, chosen) {
  buttons.forEach((button) => button.classList.toggle('on', button === chosen));
}

// the page comes to the screen
export function whenSeen(page, draw) {
  new IntersectionObserver((entries, observer) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    observer.disconnect();
    draw();
  }, { rootMargin: ROOM }).observe(page);
}
