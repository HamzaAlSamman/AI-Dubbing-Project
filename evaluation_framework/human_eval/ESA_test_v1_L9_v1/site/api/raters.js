// The control panel: list, add, rename, stop and restart raters. Study owner only.
import { randomBytes } from 'node:crypto';
import { edit, isAdmin, isTest, json, read, roster } from '../lib/roster.js';

const MAX = 50;
const testMode = (req) => new URL(req.url, 'http://x').searchParams.get('test') === '1';
const label = (s) => String(s ?? '').replace(/\s+/g, ' ').trim().slice(0, 60);

export async function GET(req) {
  if (!isAdmin(req)) return json({ error: 'key' }, 401);
  const test = testMode(req), list = (await roster()).filter((r) => isTest(r.id) === test);
  const raters = await Promise.all(list.map(async (r) => {
    const a = (await read(`ratings/${r.id}.json`))?.data;
    return { ...r, done: a ? Object.keys(a.ratings).length : 0, opened: !!a?.profile, updated: a?.updated || null };
  }));
  return json({ test, raters, resultsKey: process.env.RESULTS_KEY });
}

export async function POST(req) {
  if (!isAdmin(req)) return json({ error: 'key' }, 401);
  const b = await req.json().catch(() => ({})), test = testMode(req), count = b.count ?? 1;
  if (!Number.isInteger(count) || count < 1 || count > 20) return json({ error: 'count' }, 400);
  const made = await edit((saved, list) => {
    if (list.length + count > MAX) return null;
    const p = test ? 'T' : 'R', last = Math.max(0, ...list.filter((r) => r.id[0] === p).map((r) => Number(r.id.slice(1)) || 0));
    return Array.from({ length: count }, (_, i) => {
      const id = p + (last + 1 + i);
      saved[id] = { code: randomBytes(12).toString('base64url'), label: label(b.label), active: true, created: new Date().toISOString() };
      return id;
    });
  });
  return made ? json({ made }) : json({ error: 'max' }, 400);
}

export async function PATCH(req) {
  if (!isAdmin(req)) return json({ error: 'key' }, 401);
  const b = await req.json().catch(() => ({}));
  const ok = await edit((saved, list) => {
    if (!list.some((r) => r.id === b.id)) return false;
    const s = (saved[b.id] ??= {});
    if (typeof b.active === 'boolean') s.active = b.active;
    if (typeof b.label === 'string') s.label = label(b.label);
    return true;
  });
  return ok ? json({ ok }) : json({ error: 'id' }, 404);
}
