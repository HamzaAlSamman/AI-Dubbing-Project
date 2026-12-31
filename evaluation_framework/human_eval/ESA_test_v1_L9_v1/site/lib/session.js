// One rater's answers: kept in this browser at once, then sent to the server. Nothing is dropped until the server has confirmed it.
export class Refused extends Error {}

export async function openSession(code, notify) {
  const demo = code === 'demo'; // a look at the page: nothing is sent, answers stay in this browser
  const LS = 'esa:' + code.slice(0, 8);
  const local = () => JSON.parse(localStorage.getItem(LS) || 'null');
  const api = (method, body, keepalive) => (demo
    ? Promise.resolve(Response.json(local() || { profile: null, ratings: {} }))
    : fetch('/api/state', { method, cache: 'no-store', headers: { Authorization: 'Bearer ' + code, 'Content-Type': 'application/json' }, body: body && JSON.stringify(body), keepalive: !!keepalive }));

  const [data, res] = await Promise.all([fetch('/data.json').then((r) => { if (!r.ok) throw Error('data'); return r.json(); }), api('GET')]);
  if (res.status === 401) throw new Refused('code');
  if (res.status === 403) throw new Refused('stopped');
  if (!res.ok) throw Error('state');
  const state = await res.json();

  const dirty = new Set();
  let dirtyProfile = false, busy = null, queued = null;
  const loc = local();
  if (loc) {
    for (const i of loc.dirty || []) if (loc.ratings[i] && (!state.ratings[i] || loc.ratings[i].t > state.ratings[i].t)) { state.ratings[i] = loc.ratings[i]; dirty.add(i); }
    if (loc.dirtyProfile && loc.profile) { state.profile = loc.profile; dirtyProfile = true; }
  }
  const keep = () => localStorage.setItem(LS, JSON.stringify({ profile: state.profile, ratings: state.ratings, dirty: [...dirty], dirtyProfile }));

  // One request at a time. Calls made during a request share one follow-up that sends what is still unsent, so "true" always means everything arrived.
  function sync(keepalive) {
    if (busy) return (queued ??= busy.then(() => { queued = null; return sync(keepalive); }));
    if (!dirty.size && !dirtyProfile) return Promise.resolve(true);
    return (busy = send(keepalive).finally(() => { busy = null; }));
  }
  async function send(keepalive) {
    const ids = [...dirty], p = dirtyProfile, sent = {};
    ids.forEach((i) => { sent[i] = state.ratings[i]; });
    notify('saving');
    let ok = false, stopped = false;
    try { const r = await api('POST', { profile: p ? state.profile : undefined, ratings: sent }, keepalive); ok = r.ok; stopped = r.status === 403; } catch { /* offline: tried again below */ }
    if (ok) { ids.forEach((i) => { if (state.ratings[i] === sent[i]) dirty.delete(i); }); if (p) dirtyProfile = false; keep(); }
    notify(demo ? 'demo' : ok ? 'saved' : stopped ? 'stopped' : 'offline');
    return ok;
  }
  const timer = setInterval(() => sync(), 60000);
  const online = () => sync(), hidden = () => { if (document.hidden) sync(true); };
  addEventListener('online', online);
  document.addEventListener('visibilitychange', hidden);
  if (dirty.size || dirtyProfile) sync();
  else if (demo) notify('demo');

  return {
    demo, data, state, sync,
    setProfile(p) { state.profile = p; dirtyProfile = true; keep(); return sync(); },
    rate(id, x) { state.ratings[id] = x; dirty.add(id); keep(); if (dirty.size >= 3) sync(); },
    done: () => data.items.filter((i) => state.ratings[i.id]).length,
    close() { clearInterval(timer); removeEventListener('online', online); document.removeEventListener('visibilitychange', hidden); },
  };
}
