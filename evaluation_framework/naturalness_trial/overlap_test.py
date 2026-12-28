"""Stability of the ending detector: the same word of the same audio, scored inside different cuts (as the demo thread did on Khaled).
Cuts: whole clip; first 1 / 2 words removed; last word / last two removed (the scored word and its successor stay inside); 0.3 s silence added at the start."""
import json,re,statistics as S,collections,sys
from ending_llr import *
from torchaudio.functional import forced_align,merge_tokens
torch.set_num_threads(2)
B=dict(zip("'|>&<}AbptvjHxd*rzs$SDTZEgfqklmnhwYyFNKaui~o{","ءآأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىيًٌٍَُِّْا"))
def audio(p):
    a,sr=sf.read(p,dtype='float32');a=a if a.ndim==1 else a.mean(1);return torchaudio.functional.resample(torch.tensor(a),sr,16000)
def lp(a):
    with torch.no_grad(): return M(**P(a.numpy(),sampling_rate=16000,return_tensors="pt")).logits.log_softmax(-1)[0]
def bounds(L,w,n):
    y=ids(w);al,sc=forced_align(L[None],torch.tensor([y]),blank=PAD);t=merge_tokens(al[0],sc[0].exp(),blank=PAD);k=n/L.shape[0];o=[];j=0
    for q in w:
        m=len(ids([q]));o.append((t[j].start*k,t[j+m-1].end*k));j+=m+1
    return o
items=[]
W=json.load(open('waqf.json'))
for k,r in W.items():
    if r['arm']=='bare': items.append(('habibi',f'out_waqf/{k}.wav' if True else 0,r['w'],{i:None for i in range(len(r['w'])-1)},r['target'],k))
for x in json.load(open('asc_items.json')):
    q=[z for z in x['bw'].replace('sil','-').split() if z!='-'];w=[];lab={}
    for i,z in enumerate(q):
        a=''.join(B.get(c,'') for c in z)
        if z[0]=='l' and z[1:2] not in 'aiuo~': a='ا'+a
        m=re.search(r'(an|un|in|a|u|i)$',z);e=m.group(1) if m else '';t=re.sub('[\u064b-\u0652]','',a);l='tan' if e in('un','in') else 'short' if e in('a','u','i') else 'an' if e=='an' else 'bare'
        if l=='tan': t=t[:-1]
        w.append(t);lab[i]=l
    if min(map(len,w))<1: continue
    items.append(('asc',x['path'],w,{i:l for i,l in lab.items() if len(w[i])>1 and l!='an' and i<len(w)-1},[],x['path']))
R=[]
for src,p,w,lab,tg,k in items:
    try: a=audio(p);L=lp(a);b=bounds(L,w,len(a))
    except Exception as e: print('skip',k,e);continue
    n=len(w);cuts=[('whole',0,n,a)]
    mid=lambda i:int((b[i-1][1]+b[i][0])/2)
    for d in(1,2):
        if n-d>=3: cuts+=[(f'start-{d}',d,n,a[mid(d):]),(f'end-{d}',0,n-d,a[:mid(n-d)])]
    cuts.append(('sil',0,n,torch.cat([torch.zeros(4800),a])))
    for name,s,e,x in cuts:
        l=L if name=='whole' else lp(x);raw=P.batch_decode(l.argmax(-1)[None])[0];vw=len(re.findall('[\u064b-\u0650]',raw))/max(1,len(re.findall('[\u0621-\u064a]',raw)))
        for i in lab:
            if s<=i<e-1: t,h=word(l,w[s:e],i-s);R.append(dict(src=src,k=k,cut=name,i=i,lab=lab[i],target=i in tg,tan=t,short=h,vow=vw))
    json.dump(R,open('overlap.json','w'),ensure_ascii=False)
print(len(R))
