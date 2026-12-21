// Small helpers shared by every part of the server.

export function reply(data, status = 200, cache = 'no-store') {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': cache, 'x-content-type-options': 'nosniff' },
  });
}

export async function sha256(text) {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(bytes)].map(b => b.toString(16).padStart(2, '0')).join('');
}

// The body as an object, or null when it is too long or not JSON.
export async function readBody(request, maxBytes) {
  const text = await request.text();
  if (text.length > maxBytes) return null;
  try { return JSON.parse(text); } catch { return null; }
}

// Browsers say which site a form was sent from: only this one may write.
export function fromAnotherSite(request) {
  const origin = request.headers.get('origin');
  return Boolean(origin) && origin !== new URL(request.url).origin;
}

// The IP address is only used to limit how much one place can send in a day, and only as a hash of the IP and the day.
export async function placeOfToday(request, day) {
  return sha256((request.headers.get('cf-connecting-ip') || 'unknown') + '|' + day);
}
