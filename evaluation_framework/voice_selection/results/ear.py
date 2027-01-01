"""Hamza's ranking (2027-01-01 04:51 UTC, best first) -> section 7 scores."""
import json,itertools,hashlib
import numpy as np
R=[[4,1,6,2,3,5],[3,4,5,1,6,2],[3,6,5,4,1,2],[2,6,5,3,4,1],[6,5,4,1,2,3],[5,1,4,2,6,3],[6,4,5,1,3,2]]
s=open('cmp/lis/listen_key.json').read();assert hashlib.sha256(s.encode()).hexdigest()=='d34b3affe25428a9b774e388cce3370c146d64aed041fc3bfd04abbfcf199138'
K=json.loads(s)['key'];V=['KH','KX','RM','VE','F','DL'];sc={v:[] for v in V};rk=[]
for k,r in zip(K,R):
    assert sorted(r)==[1,2,3,4,5,6];o=[k['codes'][str(c)] for c in r];rk.append(o);print(k['n'],k['text'][:30],'|',' > '.join(o))
    if not k['repeat']:
        for p,v in enumerate(o,1): sc[v].append((6-p)/5)
json.dump(sc,open('cmp/ana/listen.json','w'),indent=1)
for v in sorted(V,key=lambda v:-np.mean(sc[v])): print(v,round(float(np.mean(sc[v])),3),'mean rank',round(6-5*float(np.mean(sc[v])),2),sc[v])
a,b=rk[1],rk[6];ra=[a.index(v) for v in V];rb=[b.index(v) for v in V];d=sum((x-y)**2 for x,y in zip(ra,rb));print('repeat spearman',1-6*d/210,'pairs same',sum((ra[i]<ra[j])==(rb[i]<rb[j]) for i,j in itertools.combinations(range(6),2)),'of 15')
X=np.array([[o.index(v)+1 for v in V] for o in rk[:6]]);n,k=X.shape;RS=X.sum(0);W=12*((RS-RS.mean())**2).sum()/(n*n*(k**3-k));print('Kendall W',W,'Friedman chi2',n*(k-1)*W)
rng=np.random.default_rng(1);obs=n*(k-1)*W;P=np.array([[rng.permutation(6)+1 for _ in range(6)] for _ in range(20000)]).sum(1);ws=12*((P-P.mean(1,keepdims=True))**2).sum(1)/(n*n*(k**3-k));print('perm p',(ws>=W-1e-9).mean())
json.dump(dict(received='2027-01-01T04:51:53Z',ranking=R,decoded=rk),open('cmp/ana/ranking.json','w'),ensure_ascii=False,indent=1)
