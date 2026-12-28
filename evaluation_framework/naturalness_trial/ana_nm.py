"""Endings re-measured with the accepted measure. Target words only (nouns that could take tanween); paired cue bootstrap."""
import json,random,re,sys,collections
sys.path.insert(0,'/home/user/AI-Dubbing-Project/evaluation_framework')
from eval_framework.text_metrics import norm_ar
src=open('nm_ana.py').read();exec(src[src.index('def end'):src.index('for src')])
sm=open('/home/user/AI-Dubbing-Project/evaluation_framework/naturalness_trial/score_marks.py').read();ns={'norm_ar':norm_ar};exec(sm[sm.index('def right'):sm.index('T = collections')],ns)
E={}
for s in(0,1):E.update(json.load(open(f'nm/nm_end{s}.json') if __import__('os').path.exists(f'nm/nm_end{s}.json') else open(f'nm_end{s}.json')))
W={**json.load(open('nv_waqf.json')),**json.load(open('nv_uni.json'))};X={}
for f in('wq2_all.json','wq_all.json','wq_ref.json','wq_self.json','uq_end.json'):
    for x in json.load(open(f)):X[f"{x['lecture']}_{x['id']}"]=x
A=collections.defaultdict(dict);bad=[]
for k,r in E.items():
    q=r['y'].split()
    if len(q)!=len(r['w']): bad.append(k);continue
    v=[end(q[i],r['w'][i]) for i in range(len(q))];l,a,c,s=k.split('_');A[(a,s)][(l,c)]=dict(v=v,t=r['target'],k=k,tan=sum(v[i]=='tan' for i in r['target']),any=sum(v[i]!='bare' for i in r['target']),n=len(r['target']),allany=sum(z!='bare' for z in v[:-1]))
print('bad',bad);random.seed(0)
for a,d in sorted(A.items()): print(a,'cues',len(d),'targets',sum(r['n'] for r in d.values()),'tan',sum(r['tan'] for r in d.values()),'any',sum(r['any'] for r in d.values()),'lost',sum(len(W[r['k']]['lost']) for r in d.values() if r['k'] in W))
B={s:A[('bare',s)] for s in('s0','s1','s2')}
K=sorted(set(B['s0'])&set(B['s1'])&set(B['s2']))
def pick(k,m):
    ex=lambda s:sum(ns['right'](X[B[s][k]['k']]['text'],W[B[s][k]['k']]['hyp']));c=[s for s in B if not W[B[s][k]['k']]['lost']] or list(B);b=max(map(ex,c));c=[s for s in c if ex(s)==b]
    return B[min(c,key=lambda s:(B[s][k]['allany'] if m=='any' else sum(z=='tan' for z in B[s][k]['v'][:-1]),s))][k]
A[('pick-any','')]={k:pick(k,'any') for k in K};A[('pick-tan','')]={k:pick(k,'tan') for k in K}
def cmp(a,b):
    P,Q=A[a],A[b];S=sorted(set(P)&set(Q));Z=[random.choices(S,k=len(S)) for _ in range(5000)]
    for m in('tan','any'):
        g=lambda S:100*sum(P[k][m]-Q[k][m] for k in S)/sum(P[k]['n'] for k in S);z=sorted(map(g,Z));print(a,'-',b,m,sum(P[k][m] for k in S),'vs',sum(Q[k][m] for k in S),'of',sum(P[k]['n'] for k in S),round(g(S),1),[round(z[125],1),round(z[4874],1)])
b=('bare','s0')
for a in A:
    if a!=b and a[0] in('sukun','refp','self','ubare','usukun','pick-any','pick-tan') or a[0].startswith('self'): cmp(a,b)
cmp(('usukun','s0'),('ubare','s0'))
for m in('tan','any'):print('always',m,sum(all((B[s][k]['v'][i]=='tan' if m=='tan' else B[s][k]['v'][i]!='bare') for s in B) for k in K for i in B['s0'][k]['t']))
import statistics as S
C=[[z!='bare' for z in r['v'][:-1]] for s in B for r in B[s].values()];fl=[x for c in C for x in c];V=lambda C:S.pvariance([sum(c)/len(c) for c in C]);o=V(C);z=[]
for _ in range(3000):
    random.shuffle(fl);i=0;D=[]
    for c in C:D.append(fl[i:i+len(c)]);i+=len(c)
    z.append(V(D))
print('cluster',o,S.mean(z),'p',sum(q>=o for q in z)/3000,'share any',sum(fl)/len(fl))
for k in K[:18]: print(k,[E[B[s][k]['k']]['y'] for s in B])
# picks judged by an independent reading: median verdict over the other cuts of the overlap test (not the reading used to choose)
O={}
for s in(0,1):O.update(json.load(open(f'nm_overlap{s}.json')))
def other(r,m):
    o=O[r['k']];n=0
    for i in r['t']:
        v=[]
        for name,s,e,y in o['cuts']:
            q=y.split()
            if name!='whole' and len(q)==e-s and s<=i<e-1: v.append(end(q[i-s],r['v'] and o['w'][i]))
        n+=sum((z=='tan') if m=='tan' else z!='bare' for z in v)*2>len(v)
    return n
for p in('pick-any',):
    for m in('tan','any'):
        P=[other(A[(p,'')][k],m) for k in K];Q=[other(A[b][k],m) for k in K];T=[A[b][k]['n'] for k in K];I=range(len(K))
        g=lambda I:100*sum(P[i]-Q[i] for i in I)/sum(T[i] for i in I);z=sorted(g(random.choices(I,k=len(K))) for _ in range(5000));print('independent',p,m,sum(P),'vs',sum(Q),'of',sum(T),round(g(I),1),[round(z[125],1),round(z[4874],1)])
print('pick lost',sum(len(W[A[('pick-any','')][k]['k']]['lost']) for k in K),{k:A[('pick-any','')][k]['k'][-2:] for k in K})
ex=lambda r:sum(ns['right'](X[r['k']]['text'],W[r['k']]['hyp']));print('exact',sum(ex(A[('pick-any','')][k]) for k in K),sum(ex(B['s0'][k]) for k in K))
