// The page /submit: anyone says what they think about the sport. Saved by worker/contributions.js and read in the inbox.
const form = document.getElementById('hs-form');
const done = document.getElementById('hs-done');
const error = document.getElementById('hs-error');
const runner = document.getElementById('hs-runner');
const send = form.querySelector('[type="submit"]');
const SEND = send.textContent;
const RUNNER = { start: 40, size: 30 };
const OFFLINE = 'It was not sent. Check your connection and try again: your text is still here.';

// each answer takes the runner down the track, and sending lands it on the mat
function run(landed = false) {
  const { message, topic, who } = form.elements;
  const answered = [topic.value, message.value.trim(), who.value].filter(Boolean).length;
  const track = runner.parentElement;
  const mat = track.querySelector('.tend');
  const end = mat.offsetLeft - RUNNER.size - RUNNER.start;
  const landing = mat.offsetLeft + (mat.offsetWidth - RUNNER.size) / 2;
  runner.style.left = `${landed ? landing : RUNNER.start + (end - RUNNER.start) * (answered / 3)}px`;
  runner.style.transform = `rotate(${answered * 180}deg)`;
}

function read() {
  const { message, topic, who, name, email, website } = form.elements;
  return {
    kind: 'opinion',
    message: message.value,
    subject: [topic.value, who.value].filter(Boolean).join(' · '),
    name: name.value,
    email: email.value,
    website: website.value,
    page: '/submit',
  };
}

async function post(body) {
  let response;
  let answer;
  try {
    const headers = { 'content-type': 'application/json' };
    response = await fetch('/api/contributions', { method: 'POST', headers, body: JSON.stringify(body) });
    answer = await response.json();
  } catch {
    throw new Error(OFFLINE);
  }
  if (!response.ok) throw new Error(answer.error || OFFLINE);
}

async function submit(event) {
  event.preventDefault();
  error.hidden = true;
  send.disabled = true;
  send.textContent = 'Sending';
  try {
    await post(read());
    run(true);
    form.hidden = true;
    done.hidden = false;
    done.focus();
  } catch (problem) {
    error.textContent = problem.message;
    error.hidden = false;
  } finally {
    send.disabled = false;
    send.textContent = SEND;
  }
}

function again() {
  form.elements.message.value = '';
  for (const choice of form.querySelectorAll('[name="topic"]')) choice.checked = false;
  done.hidden = true;
  form.hidden = false;
  run();
  form.querySelector('[name="topic"]').focus();
}

form.addEventListener('input', () => run());
form.addEventListener('submit', submit);
done.querySelector('button').addEventListener('click', again);
addEventListener('resize', () => run(form.hidden));
