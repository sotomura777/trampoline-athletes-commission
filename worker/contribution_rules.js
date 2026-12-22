// Checks for one contribution (a correction, new data, feedback, an answer to an open question or an opinion).
// Pure functions: no database, no network.

export const LIMITS = { bodyBytes: 16384, perPlacePerDay: 15, perDay: 400, keyLength: 16, wrongKeysPerDay: 20 };
export const STATUSES = ['new', 'accepted', 'declined'];
const KINDS = ['correction', 'new_data', 'feedback', 'answer', 'opinion'];
const LENGTHS = { message: 3000, right_value: 1000, source: 500, name: 80, email: 120, page: 200, subject: 200 };
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// questions: the ids of the open questions, the only ones that take an answer.
// Returns { error } with a message for the person, or { value } with only the known fields, trimmed.
export function checkContribution(body, questions = new Set()) {
  if (!body || typeof body !== 'object') return { error: 'Nothing was sent, or the text is too long.' };
  if (!KINDS.includes(body.kind)) return { error: 'Choose what you want to send.' };
  const value = { kind: body.kind };
  if (body.kind === 'answer') {
    if (!questions.has(body.question)) return { error: 'This question is not open any more.' };
    Object.assign(value, { question: body.question, may_thank: body.may_thank === true });
  }
  for (const [field, max] of Object.entries(LENGTHS)) {
    const text = typeof body[field] === 'string' ? body[field].trim() : '';
    if (text.length > max) return { error: `One of the texts is too long: ${max} characters at most.` };
    value[field] = text;
  }
  if (value.message.length < 5) return { error: 'Tell us a little more.' };
  if (value.email && !EMAIL.test(value.email)) return { error: 'This email does not look right.' };
  if (!value.page.startsWith('/') || value.page.startsWith('//')) value.page = '';
  return { value };
}

// Bots fill every field, people never see this one.
export function looksAutomatic(body) {
  return Boolean(body && body.website);
}
