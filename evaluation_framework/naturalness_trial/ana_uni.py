"""Unified vs Specialized/MSA, other speaker, seed 0: exact words (target / other), lost words, CER; paired cue bootstrap."""
import json,random,sys
sys.path.insert(0,'/home/user/AI-Dubbing-Project/evaluation_framework')
from eval_framework.text_metrics import norm_ar,item_error_rates
src=open('/home/user/AI-Dubbing-Project/evaluation_framework/naturalness_trial/score_marks.py').read();ns={'norm_ar':norm_ar};exec(src[src.index('def right'):src.index('T = collections')],ns);right=ns['right']
W={**json.load(open('nv_marks.json')),**json.load(open('nv_waqf.json')),**json.load(open('nv_uni.json'))};V=json.load(open('w2v_uni.json'))
X={}
for f in('mk_s0.json','wq_all.json','uq_all.json'):
    for x in json.load(open(f)):
        if x['seed']==0: X.setdefault((x['id'].split('_')[0],x['lecture'],x['id'].split('_')[1]),x)
def row(a,l,c,r):
    x=X[(a,l,c)];k=f"{l}_{x['id']}";h=W[k]['hyp'] if r=='whisper' else V[k];ok=right(x['text'],h);t=x['target_idx'];s=sum(ok[i] for i in t)
    return s,len(t),sum(ok)-s,len(ok)-len(t),100*item_error_rates([x['text']],[h])[0],len(W[k]['lost'])
random.seed(0)
for r in('whisper','wav2vec2'):
    A={a:{k[1:]:row(*k,r) for k in X if k[0]==a and (f"{k[1]}_{X[k]['id']}" in W and f"{k[1]}_{X[k]['id']}" in V)} for a in('marks','plain','umarks','uplain','bare','sukun','ubare','usukun')}
    for a,v in A.items():
        s=list(v.values());print(r,a,len(s),'target',sum(q[0] for q in s),sum(q[1] for q in s),'other',sum(q[2] for q in s),sum(q[3] for q in s),'lost',sum(q[5] for q in s),'CER',round(sum(q[4] for q in s)/len(s),2))
    for a,b in(('umarks','uplain'),('umarks','plain'),('uplain','plain'),('usukun','ubare'),('ubare','bare')):
        K=sorted(set(A[a])&set(A[b]));B=[random.choices(K,k=len(K)) for _ in range(5000)]
        for n,f in(('target',lambda k:(A[a][k][0]-A[b][k][0],A[a][k][1])),('all',lambda k:(A[a][k][0]+A[a][k][2]-A[b][k][0]-A[b][k][2],A[a][k][1]+A[a][k][3])),('CER',lambda k:((A[a][k][4]-A[b][k][4])/100,1))):
            g=lambda S:100*sum(f(k)[0] for k in S)/sum(f(k)[1] for k in S);z=sorted(map(g,B));print('  ',a,'-',b,n,round(g(K),1),[round(z[125],1),round(z[4874],1)])
