"""Recompute the ESA results from the JSON that the results page exports.
usage: python -I analyze_esa.py data.json esa_ratings.json"""
import json, sys
import numpy as np
data = json.load(open(sys.argv[1], encoding='utf-8')); raters = json.load(open(sys.argv[2], encoding='utf-8'))['raters']
rs = [r for r in raters if r['ratings']]
major = lambda r: any(e['sev'] == 'major' for e in r['errors'])
rows = [(i['lec'], [r['ratings'][i['id']] for r in rs if i['id'] in r['ratings']]) for i in data['items']]
rows = [x for x in rows if x[1]]
lec = np.array([l for l, _ in rows]); S = np.array([np.mean([r['score'] for r in x]) for _, x in rows])
M = np.array([0.0 if any(map(major, x)) else 1.0 for _, x in rows])
def ci(v, B=10000, seed=20261229):
    L = np.unique(lec); s = np.array([v[lec == l].sum() for l in L]); n = np.array([(lec == l).sum() for l in L])
    k = np.random.default_rng(seed).integers(0, len(L), (B, len(L)))
    return np.percentile(s[k].sum(1) / n[k].sum(1), [2.5, 97.5]).round(4).tolist()
out = dict(n=len(rows), complete=len(rs) >= 2 and all(len(r['ratings']) == len(data['items']) for r in rs),
           mean=S.mean(), ci=ci(S), noMajor=M.mean(), noMajorCI=ci(M))
P = np.array([[x[0]['score'], x[1]['score']] for _, x in rows if len(x) == 2], float)
if len(P) > 1:
    v = P.ravel(); De = 2 * ((v - v.mean()) ** 2).sum() / (len(v) - 1)
    out.update(alpha=1 - ((P[:, 0] - P[:, 1]) ** 2).mean() / De if De else None, mad=np.abs(P[:, 0] - P[:, 1]).mean(),
               majorAgree=np.mean([major(x[0]) == major(x[1]) for _, x in rows if len(x) == 2]))
print(json.dumps(out, indent=1))
