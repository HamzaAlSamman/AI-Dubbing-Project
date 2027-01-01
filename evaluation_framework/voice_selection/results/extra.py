"""Exploratory, decided after seeing the result: all pairwise total differences, number-sentence sensitivity, vowel coverage."""
import sys,json,re,numpy as np
sys.argv=['x','KH','KX','RM','VE','F','DL'];src=open('/home/user/trial/cmp/scripts/analyze_here.py').read();exec(src[:src.index("out=dict(voices")])
R={}
for a_ in V:
    for b_ in V:
        if G[a_]['total']>G[b_]['total']:
            d=B[a_]-B[b_];ci=np.percentile(d,[2.5,97.5]);R[f'{a_}-{b_}']=[round(G[a_]['total']-G[b_]['total'],1),round(ci[0],1),round(ci[1],1)];print(a_,b_,R[f'{a_}-{b_}'])
X={x['uid']:x['text'] for x in json.load(open(D+'sentences.json'))}
num=[i for i,u in enumerate(S) if re.search(r'\d',''.join(M[v][f'{u}/s0']['hyp']+M[v][f'{u}/s1']['hyp'] for v in V)) or 'إكس واي' in X[u]]
print('number sentences',[S[i] for i in num]);k=np.array([i for i in range(len(S)) if i not in num])
for v in V: print(v,'cer all',round(100*T[v][:,0].mean(),2),'cer without numbers',round(100*T[v][k,0].mean(),2),'cer2 all',round(100*np.mean([M[v][f'{u}/s{s}']['cer2'] for u in S for s in(0,1)]),2),'total no-num',round(tot(parts(v,k,b),W),1),'coverage',int(T[v][:,4].sum()),'of',sum(len(M[v][f'{u}/s{s}']['hyp2'].split()) and M[v][f'{u}/s{s}']['words'] for u in S for s in(0,1)))
d=np.array([np.mean([M['DL'][f'{u}/s{s}']['cer2']-M['KX'][f'{u}/s{s}']['cer2'] for s in(0,1)]) for u in S]);bb=[100*d[i].mean() for i,_ in bs];print('cer2 DL-KX',100*d.mean(),np.percentile(bb,[2.5,97.5]))
d=T['DL'][:,0]-T['KX'][:,0];bb=[100*d[i].mean() for i,_ in bs];print('cer DL-KX',100*d.mean(),np.percentile(bb,[2.5,97.5]))
c=[min(M['DL'][f'{u}/s{s}']['cer'] for s in(0,1)) for u in S];print('clips DL cer>5%',sum(M['DL'][f'{u}/s{s}']['cer']>.05 for u in S for s in(0,1)))
json.dump(R,open(D+'pairs_all_exploratory.json','w'),indent=1)
