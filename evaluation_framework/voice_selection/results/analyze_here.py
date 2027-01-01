"""Scores by PROTOCOL.md sections 5, 6, 8. Written before any candidate clip was measured.
Usage: analyze.py KH KX RM VE F   (needs m_<V>.json, endings.json {V:{uid/s:0|1 ended without vowel}}, listen.json {V:[scores of the 6 sentences]}; the last two are optional and then rescaled)"""
import json,os,sys,numpy as np
D='/home/user/trial/cmp/ana/';V=sys.argv[1:];rng=np.random.default_rng(20261228)
M={v:json.load(open(D+f'm_{v}.json')) for v in V};S=[x['uid'] for x in json.load(open(D+'sentences.json')) if x['set']=='A']
E=json.load(open(D+'endings.json')) if os.path.exists(D+'endings.json') else None
H=json.load(open(D+'listen.json')) if os.path.exists(D+'listen.json') else None
W=dict(acc=25,words=15,vowel=15,time=15,stop=10,ear=20)
if E is None: W.pop('stop')
if H is None: W.pop('ear')
lin=lambda x,bad:float(np.clip(1-x/bad,0,1))
def tab(v):
    r=[]
    for u in S:
        q=[M[v].get(f'{u}/s{s}') for s in(0,1)];n=next((x['words'] for x in q if x),0)
        e=[E[v][f'{u}/s{s}'] for s in(0,1) if f'{u}/s{s}' in E[v]] if E else []
        r.append([sum(x['cer'] if x else 1 for x in q)/2,sum(len(x['lost'])+len(x['rep']) if x else n for x in q),2*n,sum(len(x['vbad']) for x in q if x),
                  sum(len(x['vok'])+len(x['vbad']) for x in q if x),sum(bool(x and x['speedup']<=1.25) for x in q)/2,sum(e),len(e)])
    return np.array(r,float)
T={v:tab(v) for v in V}
def parts(v,i,j):
    t=T[v][i];s=t.sum(0);p=dict(acc=lin(t[:,0].mean(),.05),words=lin(s[1]/s[2],.01),vowel=lin(s[3]/max(s[4],1),.2),time=t[:,5].mean())
    if E: p['stop']=s[6]/max(s[7],1)
    if H: p['ear']=float(np.mean(np.array(H[v])[j]))
    return p
tot=lambda p,w:100*sum(w[k]*p[k] for k in w)/sum(w.values())
a=np.arange(len(S));b=np.arange(6);P={v:parts(v,a,b) for v in V};G={}
for v in V:
    t=T[v].sum(0);G[v]=dict(cer=100*T[v][:,0].mean(),lost_rep=100*t[1]/t[2],vowel_wrong=f'{t[3]:.0f}/{t[4]:.0f}',fit=100*T[v][:,5].mean(),total=tot(P[v],W),parts=P[v]);G[v]['gates']=bool(G[v]['cer']<=5 and G[v]['lost_rep']<=1)
bs=[(rng.integers(0,len(S),len(S)),rng.integers(0,6,6)) for _ in range(10000)];B={v:np.array([tot(parts(v,i,j),W) for i,j in bs]) for v in V}
for v in V: G[v]['ci']=np.percentile(B[v],[2.5,97.5]).tolist()
rank=lambda w,c:sorted(c,key=lambda v:-tot(P[v],w));c=[v for v in V if G[v]['gates']];o=rank(W,c) if c else rank(W,V)
out=dict(voices=G,eligible=c,order=o,weights=W)
if len(o)>1:
    d=B[o[0]]-B[o[1]];ci=np.percentile(d,[2.5,97.5]).tolist();out['top2_diff']=dict(diff=G[o[0]]['total']-G[o[1]]['total'],ci=ci,verdict=('winner' if ci[0]>0 else 'tie') if c else 'no voice passes the gates')
out['sensitivity']={'equal':rank({k:1 for k in W},o),**{'without_'+k:rank({q:x for q,x in W.items() if q!=k},o) for k in W}}
json.dump(out,open(D+'result.json','w'),ensure_ascii=False,indent=1);print(json.dumps(out,ensure_ascii=False,indent=1))
