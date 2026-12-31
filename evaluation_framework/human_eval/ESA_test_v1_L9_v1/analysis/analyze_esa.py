"""Recompute the ESA results from the JSON that the control panel or the results page exports. Any number of raters.
usage: python -I analyze_esa.py data.json esa_ratings.json"""
import json, sys
from itertools import combinations
import numpy as np
data = json.load(open(sys.argv[1], encoding='utf-8')); raters = json.load(open(sys.argv[2], encoding='utf-8'))['raters']
ids = [i['id'] for i in data['items']]
done = lambda r: all(i in r['ratings'] for i in ids)
active = lambda r: r.get('active', True)
rs = [r for r in raters if done(r) or (active(r) and r['ratings'])]   # PROTOCOL.md, section 7
waiting = [r['rater'] for r in raters if active(r) and not done(r)]
major = lambda r: any(e['sev'] == 'major' for e in r['errors'])
rows = [(i['lec'], [r['ratings'][i['id']] for r in rs if i['id'] in r['ratings']]) for i in data['items']]
rows = [x for x in rows if x[1]]
lec = np.array([l for l, _ in rows]); S = np.array([np.mean([r['score'] for r in x]) for _, x in rows])
M = np.array([np.mean([not major(r) for r in x]) for _, x in rows]); C = np.array([0.0 if any(map(major, x)) else 1.0 for _, x in rows])
def ci(v, B=10000, seed=20261229):
    L = np.unique(lec); s = np.array([v[lec == l].sum() for l in L]); n = np.array([(lec == l).sum() for l in L])
    k = np.random.default_rng(seed).integers(0, len(L), (B, len(L)))
    return np.percentile(s[k].sum(1) / n[k].sum(1), [2.5, 97.5]).round(4).tolist()
out = dict(raters=[r['rater'] for r in rs], waiting=waiting, complete=sum(map(done, raters)) >= 2 and not waiting, n=len(rows),
           mean=S.mean(), ci=ci(S), noMajor=M.mean(), noMajorCI=ci(M), clean=C.mean(), cleanCI=ci(C))
U = [np.array([r['score'] for r in x], float) for _, x in rows if len(x) > 1]
if U:
    v = np.concatenate(U); De = 2 * ((v - v.mean()) ** 2).sum() / (len(v) - 1)
    Do = sum(((u[:, None] - u[None]) ** 2).sum() / (len(u) - 1) for u in U) / len(v)
    P = [p for _, x in rows for p in combinations(x, 2)]
    out.update(alpha=1 - Do / De if De else None, mad=np.mean([abs(a['score'] - b['score']) for a, b in P]),
               majorAgree=np.mean([major(a) == major(b) for a, b in P]))
print(json.dumps(out, indent=1))
