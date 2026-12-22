// Answers to the open questions of /questions. An answer is a contribution like the others, with the question it answers.
// The page only gets how many answers each question has: what people wrote is read in the inbox.
import questions from '../site/data/open_questions.json' with { type: 'json' };
import { reply } from './http.js';

export const SCHEMA = [
  'CREATE TABLE IF NOT EXISTS answers (contribution_id INTEGER PRIMARY KEY, question TEXT NOT NULL, may_thank INTEGER NOT NULL)',
  'CREATE TABLE IF NOT EXISTS answer_counts (question TEXT PRIMARY KEY, answers INTEGER NOT NULL)',
];
const OPEN = ['two_names', 'without_results', 'totals_only', 'gaps'];
export const QUESTIONS = new Set(OPEN.flatMap(part => questions[part].map(question => question.id)));

function add(db, question, change) {
  db.prepare(`INSERT INTO answer_counts (question, answers) VALUES (?, MAX(?, 0))
    ON CONFLICT(question) DO UPDATE SET answers = MAX(answers + ?, 0)`).bind(question, change, change).run();
}

export function saveAnswer(db, contributionId, { question, may_thank }) {
  db.prepare('INSERT INTO answers (contribution_id, question, may_thank) VALUES (?, ?, ?)')
    .bind(contributionId, question, may_thank ? 1 : 0).run();
  add(db, question, 1);
}

// A declined or erased answer (spam, a joke) stops counting. Called before the contribution itself changes.
export function answerChanges(db, contributionId, status) {
  const answer = db.prepare(`SELECT question, status FROM answers JOIN contributions ON id = contribution_id
    WHERE contribution_id = ?`).bind(contributionId).first();
  if (!answer) return;
  const counted = answer.status !== 'declined';
  const counts = status !== 'declined' && status !== 'erase';
  if (counted !== counts) add(db, answer.question, counts ? 1 : -1);
  if (status === 'erase') db.prepare('DELETE FROM answers WHERE contribution_id = ?').bind(contributionId).run();
}

export function answerCounts(db) {
  const rows = db.prepare('SELECT question, answers FROM answer_counts WHERE answers > 0').all();
  return reply({ answers: Object.fromEntries(rows.map(row => [row.question, row.answers])) }, 200, 'public, max-age=60');
}
