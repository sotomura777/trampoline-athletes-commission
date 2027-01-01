// Server of the site. Pages and files are served as static assets; only /api/* reaches this code.
// Each area (/api/predictions, /api/contributions) has its own storage and its own file.
import { reply } from './http.js';

export { Store } from './store.js';

const AREAS = ['predictions', 'contributions', 'awards'];

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (!pathname.startsWith('/api/')) return env.ASSETS.fetch(request);
    const area = pathname.split('/')[2];
    if (!AREAS.includes(area)) return reply({ error: 'Not found.' }, 404);
    return env.STORE.get(env.STORE.idFromName(area)).fetch(request);
  },
};
