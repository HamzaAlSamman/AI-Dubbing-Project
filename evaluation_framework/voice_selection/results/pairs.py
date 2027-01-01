"""pairs.py : amendment 14. DL minus KH and DL minus KX, total and every criterion, paired bootstrap over sentences (same as analyze.py). Descriptive."""
import sys,json,numpy as np
sys.argv=['x','KH','KX','RM','VE','F','DL'];src=open('/home/user/trial/cmp/scripts/analyze_here.py').read();exec(src[:src.index("out=dict(voices")])
R={}
for o in('KH','KX'):
    pb={v:[parts(v,i,j) for i,j in bs] for v in('DL',o)};r={}
    for k in list(W)+['total']:
        g=(lambda p:tot(p,W)) if k=='total' else (lambda p:100*p[k]);d=np.array([g(a)-g(b) for a,b in zip(pb['DL'],pb[o])]);r[k]=dict(diff=g(P['DL'])-g(P[o]),ci=np.percentile(d,[2.5,97.5]).tolist())
    R['DL-'+o]=r
json.dump(R,open(D+'pairs.json','w'),indent=1);print(json.dumps(R,indent=1))
