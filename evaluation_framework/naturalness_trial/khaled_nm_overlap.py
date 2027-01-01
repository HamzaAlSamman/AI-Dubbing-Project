"""Same cuts as overlap_nm.py (evaluation thread), Khaled's clips: whole; first 1/2 words removed; last 1/2 removed; 0.3 s silence in front.
Difference: own CTC Viterbi in place of torchaudio.forced_align, not available here (same wav2vec2 model, blank=PAD)."""
import sys,os,json,re,glob,torch,soundfile as sf,numpy as np
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
NM=glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--NAMAA*/snapshots/*'))[0];sys.path.insert(0,NM)
from tashkeel3_infer import Tashkeel3
torch.set_num_threads(2);sh,sn=map(int,sys.argv[1].split('/'))
N="jonatasgrosman/wav2vec2-large-xlsr-53-arabic";P=Wav2Vec2Processor.from_pretrained(N);M=Wav2Vec2ForCTC.from_pretrained(N).eval();V=P.tokenizer.get_vocab();SEP=V["|"];PAD=P.tokenizer.pad_token_id
ids=lambda ws:[x for n,w in enumerate(ws) for x in ([SEP] if n else [])+[V[c] for c in w if c in V]]
def lp(a):
    with torch.no_grad(): return M(**P(a.numpy(),sampling_rate=16000,return_tensors="pt")).logits.log_softmax(-1)[0].numpy()
def spans(L,y):
    z=[PAD]
    for c in y: z+=[c,PAD]
    T,K=len(L),len(z);D=np.full((T,K),-1e18);Q=np.zeros((T,K),int);D[0,0]=L[0,PAD];D[0,1]=L[0,z[1]]
    for t in range(1,T):
        for k in range(K):
            o=[(D[t-1,k],k)]
            if k: o.append((D[t-1,k-1],k-1))
            if k>1 and z[k]!=PAD and z[k]!=z[k-2]: o.append((D[t-1,k-2],k-2))
            b=max(o);D[t,k]=b[0]+L[t,z[k]];Q[t,k]=b[1]
    k=K-1 if D[-1,K-1]>=D[-1,K-2] else K-2;p=[k]
    for t in range(T-1,0,-1): k=Q[t,k];p.append(k)
    p=p[::-1];return [(min(t for t,q in enumerate(p) if q==2*i+1),max(t for t,q in enumerate(p) if q==2*i+1)+1) for i in range(len(y))]
def bounds(L,w,n):
    s=spans(L,ids(w));k=n/len(L);o=[];j=0
    for q in w: m=len(ids([q]));o.append((s[j][0]*k,s[j+m-1][1]*k));j+=m+1
    return o
X=sorted((x for x in json.load(open('/mnt/project-files/evaluation_framework/naturalness_trial/wq_all.json')) if x['arm']=='bare' and x['seed']==0),key=lambda x:(x['lecture'],x['id']))
J=[(x,s) for s in(0,1,2) for x in X];t=Tashkeel3(NM,base='none');f=f'ov{sh}.json';R=json.load(open(f)) if os.path.exists(f) else {}
for n_,(x,sd) in enumerate(J):
    c=f"{x['lecture']}_{x['id'].split('_')[1]}";k=f"{c}_s{sd}"
    if n_%sn!=sh or k in R: continue
    a,sr=sf.read(f'clips/{k}.flac',dtype='float32');assert sr==16000;a=torch.tensor(a*(.9/abs(a).max()))
    w=[re.sub('[^\u0621-\u064a]','',re.sub('[\u064b-\u0652]','',q)) for q in x['text'].split()];w=[q for q in w if q];b=bounds(lp(a),w,len(a));n=len(w)
    cuts=[('whole',0,n,a)];mid=lambda i:int((b[i-1][1]+b[i][0])/2)
    for d in(1,2):
        if n-d>=3: cuts+=[(f'start-{d}',d,n,a[mid(d):]),(f'end-{d}',0,n-d,a[:mid(n-d)])]
    cuts.append(('sil',0,n,torch.cat([torch.zeros(4800),a])));o=[]
    for name,s,e,y in cuts:
        with torch.inference_mode(): i,_=t._inputs(y.numpy(),True);o.append([name,s,e,t._locked(i,' '.join(w[s:e]),False)])
    R[k]=dict(w=w,target=x['target_idx'],b=[(round(p/16000,2),round(q/16000,2)) for p,q in b],cuts=o);json.dump(R,open(f,'w'),ensure_ascii=False)
print('done',len(R))
