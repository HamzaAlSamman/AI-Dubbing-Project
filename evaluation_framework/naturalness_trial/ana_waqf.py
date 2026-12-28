import json,random,re,statistics as S,collections
R=json.load(open('waqf.json'));random.seed(0)
g=lambda a,s:{(r['lec'],r['cue']):r for r in R.values() if r['arm']==a and r['seed']==s}
B={s:g('bare',s) for s in(0,1,2)};K=sorted(B[0]);print({s:len(B[s]) for s in B})
n=lambda r,m:sum((r['ends'][i][0] if m==0 else max(r['ends'][i]))>0 for i in r['target'])
for m in(0,1):
    print('tanween' if m==0 else 'any',[sum(n(B[s][k],m) for k in K) for s in(0,1,2)],'of',sum(len(B[0][k]['target']) for k in K))
    # automatic pick: seed with fewest endings over ALL words but the last; tie -> lowest seed
    pick={k:min((sum(max(e)>0 for e in B[s][k]['ends'][:-1]),s) for s in(0,1,2))[1] for k in K}
    p=[n(B[pick[k]][k],m) for k in K];b=[n(B[0][k],m) for k in K];t=[len(B[0][k]['target']) for k in K]
    bs=sorted(100*sum(p[i]-b[i] for i in I)/sum(t[i] for i in I) for I in([random.randrange(len(K)) for _ in K] for _ in range(5000)))
    print(' pick',sum(p),'vs',sum(b),round(100*(sum(p)-sum(b))/sum(t),1),[round(bs[125],1),round(bs[4874],1)],'words with it in all 3 seeds',sum(all((B[s][k]['ends'][i][0] if m==0 else max(B[s][k]['ends'][i]))>0 for s in(0,1,2)) for k in K for i in B[0][k]['target']))
json.dump({f'{k[0]}_{k[1]}':v for k,v in pick.items()},open('waqf_pick.json','w'))
# clustering: variance of per-clip ending share vs independent words (permutation over words, all bare clips)
C=[[max(e)>0 for e in r['ends'][:-1]] for s in B for r in B[s].values()]
fl=[x for c in C for x in c];v=lambda C:S.pvariance([sum(c)/len(c) for c in C]);o=v(C);z=[]
for _ in range(3000):
    random.shuffle(fl);i=0;D=[]
    for c in C: D.append(fl[i:i+len(c)]);i+=len(c)
    z.append(v(D))
print('cluster var',round(o,4),'indep mean',round(S.mean(z),4),'p',sum(q>=o for q in z)/3000)
# agreement: tanween spelled in the greedy transcript vs LLR, aligned when word counts match
T=collections.Counter()
for r in R.values():
    q=[w for w in r['raw'].replace(' - ',' ').split() if w!='-']
    if len(q)!=len(r['w']): continue
    for i in range(len(q)-1):
        if r['w'][i][-1] in 'ا': continue
        wr=bool(re.search('[ٌٍ]$|[\u064e\u064f\u0650]?ن$',q[i])) and not r['w'][i].endswith('ن');T[(wr,r['ends'][i][0]>0)]+=1
print('greedy tanween, LLR>0:',dict(T))
# joint rule: only takes with no missing word (Whisper, 75% rule) and the highest number of exact words; then fewest endings
import sys
sys.path.insert(0,'/home/user/AI-Dubbing-Project/evaluation_framework')
from eval_framework.text_metrics import norm_ar
src=open('/home/user/AI-Dubbing-Project/evaluation_framework/naturalness_trial/score_marks.py').read()
ns={'norm_ar':norm_ar};exec(src[src.index('def right'):src.index('T = collections')],ns)
W=json.load(open('nv_waqf.json'));X={f"{x['lecture']}_{x['id']}":x for x in json.load(open('wq2_all.json'))}
q=lambda k,s:f"{k[0]}_bare_{k[1]}_s{s}";ex=lambda k,s:ns['right'](X[q(k,s)]['text'],W[q(k,s)]['hyp'])
def joint(k):
    c=[s for s in(0,1,2) if not W[q(k,s)]['lost']] or [0,1,2];m=max(sum(ex(k,s)) for s in c);c=[s for s in c if sum(ex(k,s))==m]
    return min((sum(max(e)>0 for e in B[s][k]['ends'][:-1]),s) for s in c)[1]
J={k:joint(k) for k in K};t=[len(B[0][k]['target']) for k in K]
for m in(0,1):
    p=[n(B[J[k]][k],m) for k in K];b=[n(B[0][k],m) for k in K]
    bs=sorted(100*sum(p[i]-b[i] for i in I)/sum(t[i] for i in I) for I in([random.randrange(len(K)) for _ in K] for _ in range(5000)))
    print('JOINT','tanween' if m==0 else 'any',sum(p),'vs',sum(b),round(100*(sum(p)-sum(b))/sum(t),1),[round(bs[125],1),round(bs[4874],1)])
print('exact',sum(sum(ex(k,J[k])) for k in K),'of 118, lost',sum(len(W[q(k,J[k])]['lost']) for k in K),'cer',round(100*S.mean(W[q(k,J[k])]['cer'] for k in K),2),J)
