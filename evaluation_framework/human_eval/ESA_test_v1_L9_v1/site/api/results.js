// All raters' answers, for the study owner only. "T" is the test rater and is left out unless ?test=1.
import { get } from '@vercel/blob';

export async function GET(req) {
  const key = (req.headers.get('authorization') || '').replace(/^Bearer /, '');
  if (!process.env.RESULTS_KEY || key !== process.env.RESULTS_KEY) return Response.json({ error: 'key' }, { status: 401 });
  const test = new URL(req.url, 'http://x').searchParams.get('test') === '1';
  const ids = Object.keys(JSON.parse(process.env.RATER_CODES || '{}')).filter((i) => (i[0] === 'T') === test);
  const raters = [];
  for (const id of ids) {
    const r = await get(`ratings/${id}.json`, { access: 'private', useCache: false });
    if (r && r.statusCode === 200) raters.push(JSON.parse(await new Response(r.stream).text()));
  }
  return Response.json({ test, raters }, { headers: { 'Cache-Control': 'no-store' } });
}
