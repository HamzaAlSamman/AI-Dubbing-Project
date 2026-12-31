// All answers, for the study owner only. Private labels and codes are never included. Test accounts are left out unless ?test=1.
import { bearer, isAdmin, isTest, json, read, roster } from '../lib/roster.js';

export async function GET(req) {
  if (!isAdmin(req) && !(process.env.RESULTS_KEY && bearer(req) === process.env.RESULTS_KEY)) return json({ error: 'key' }, 401);
  const test = new URL(req.url, 'http://x').searchParams.get('test') === '1';
  const raters = await Promise.all((await roster()).filter((r) => isTest(r.id) === test).map(async (r) => ({
    rater: r.id, profile: null, ratings: {}, ...(await read(`ratings/${r.id}.json`))?.data, active: r.active,
  })));
  return json({ test, exported: new Date().toISOString(), raters });
}
