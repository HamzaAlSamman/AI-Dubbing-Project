import json,re,sys
from ending_llr import *
torch.set_num_threads(2)
B=dict(zip("'|>&<}AbptvjHxd*rzs$SDTZEgfqklmnhwYyFNKaui~o{","ءآأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىيًٌٍَُِّْا"))
R=[]
for x in json.load(open('asc_items.json')):
    W=[q for q in x['bw'].replace('sil','-').split() if q!='-'];raw=x['bw'].split();L=logp(x['path'])
    bare=[];end=[]
    for q in W:
        a=''.join(B.get(c,'') for c in q); 
        if q[0]=='l' and q[1:2] not in 'aiuo~': a='ا'+a
        m=re.search(r'(an|un|in|a|u|i)$',q); e=m.group(1) if m else ''
        # tanween written phonetically as vowel+n: cut the n; 'n' of the stem is kept when an o-less vowel precedes it in a sound plural/verb
        t=re.sub('[\u064b-\u0652]','',a)
        lab='tan' if e in('un','in') else 'short' if e in('a','u','i') else 'an' if e=='an' else 'bare'
        if lab=='tan': t=t[:-1]
        bare.append(t);end.append(lab)
    pause=[raw[j+1]=='-' if j+1<len(raw) else True for j,q in enumerate(raw) if q!='-']
    for i in range(len(bare)):
        if len(bare[i])<2 or end[i]=='an': continue
        t,s=word(L,bare,i);R.append((end[i],bool(pause[i]),t,s,W[i]))
json.dump(R,open('asc_llr.json','w'))
def auc(p,n): return sum((a>b)+.5*(a==b) for a in p for b in n)/(len(p)*len(n))
import statistics as S
for l in('tan','short','bare'):
    q=[r for r in R if r[0]==l];print(l,len(q),'pause',sum(r[1] for r in q),'median tan/short LLR',round(S.median(r[2] for r in q),2),round(S.median(r[3] for r in q),2),[r[4] for r in q[:8]])
g=lambda l,k:[r[k] for r in R if r[0]==l]
print('AUC tan vs bare',auc(g('tan',2),g('bare',2)),'tan vs short',auc(g('tan',2),g('short',2)),'short vs bare',auc(g('short',3),g('bare',3)))
