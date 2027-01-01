// The storage of the site: a SQLite database inside a Cloudflare Durable Object. It is created by the deploy itself,
// so nothing has to be set up in the Cloudflare dashboard. Nothing stored here ever goes to the repository.
import { DurableObject } from 'cloudflare:workers';
import { reply } from './http.js';
import * as predictions from './predictions.js';
import * as contributions from './contributions.js';
import * as awards from './awards.js';

const AREAS = { predictions, contributions, awards };

// The few database calls the handlers use: prepare(sql).bind(...values) then first(), all() or run().
export function openDatabase(sql) {
  const statement = (text, values = []) => ({
    bind: (...next) => statement(text, next),
    first: () => sql.exec(text, ...values).toArray()[0] ?? null,
    all: () => sql.exec(text, ...values).toArray(),
    run: () => sql.exec(text, ...values).rowsWritten,
  });
  return { prepare: text => statement(text) };
}

export class Store extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.db = openDatabase(ctx.storage.sql);
  }

  async fetch(request) {
    const [, , name] = new URL(request.url).pathname.split('/');
    const area = AREAS[name];
    try {
      area.SCHEMA.forEach(text => this.db.prepare(text).run());
      return await area.handle(request, this.db, this.env);
    } catch (error) {
      console.error(error);
      return reply({ error: 'Something went wrong. Try again in a minute.' }, 500);
    }
  }
}
