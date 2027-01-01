import json,re,sys,os,collections
sys.path.insert(0,'/home/user/AI-Dubbing-Project/evaluation_framework')
from ending_llr import *
torch.set_num_threads(2)
from eval_framework.text_metrics import norm_ar
items,d,out=sys.argv[1:4];J=json.load(open(items));H='[\u064b-\u0652]'
R=json.load(open(out)) if os.path.exists(out) else {}
for x in J:
    p=f"{d}/{x['lecture']}_{x['id']}.wav";k=os.path.basename(p)[:-4]
    if k in R or not os.path.exists(p): continue
    w=[re.sub('[^\u0621-\u064a]','',re.sub(H,'',q)) for q in x['text'].split()];L=logp(p)
    R[k]=dict(arm=x['arm'],lec=x['lecture'],cue=x['id'].split('_')[1],seed=x['seed'],w=w,target=x['target_idx'],
              ends=[word(L,w,i) for i in range(len(w))],raw=P.batch_decode(L.argmax(-1)[None])[0],bare=score(L,[w])[0].item())
    json.dump(R,open(out,'w'),ensure_ascii=False)
C=collections.defaultdict(list)
for k,r in R.items():
    for i in r['target']: C[r['arm']].append(r['ends'][i])
for a,v in C.items(): print(a,len(v),'tanween heard',sum(t>0 and t>s for t,s in v),'any ending',sum(max(t,s)>0 for t,s in v))
for k,r in sorted(R.items(),key=lambda q:q[0].split('_')[::-1][1]): print(k,'|',r['raw'],'|',[(r['w'][i],round(r['ends'][i][0],1),round(r['ends'][i][1],1)) for i in r['target']])
