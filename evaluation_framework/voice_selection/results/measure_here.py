"""measure.py VOICE DIR : per-clip measures for the voice comparison. Resumable. Written before any candidate clip existed.
DIR holds s0/ and s1/ (or, for VOICE=HUMAN, the FLEURS recordings of set B)."""
import json,sys,os,re,math,numpy as np,librosa,torch
sys.path.insert(0,'/mnt/project-files/evaluation_framework')
from eval_framework.text_metrics import norm_ar,item_error_rates
from faster_whisper import WhisperModel
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
from inner import judge
src=open('/home/user/trial/cmp/scripts/score_novad.py').read()
exec(src[src.index('def lost'):src.index('for x in items:')])   # same missing-word definition as before
def repeated(ref,hyp):
    """Immediate repeats of 1 to 3 words in the transcript that the text itself does not contain."""
    r,h=norm_ar(ref).split(),norm_ar(hyp).split();R=' '+' '.join(r)+' ';out=[];i=0
    while i<len(h):
        for n in(3,2,1):
            g=h[i:i+n]
            if len(g)==n and h[i+n:i+2*n]==g and ' '+' '.join(g+g)+' ' not in R: out+=g;i+=n;break
        else: i+=1
    return out
def both(a,b):
    b=list(b);o=[]
    for w in a:
        if w in b: b.remove(w);o.append(w)
    return o
V,d=sys.argv[1:3];O='/home/user/trial/cmp/m_%s.json'%V;S=json.load(open('/mnt/project-files/evaluation_framework/voice_selection/data/sentences.json'));VR=json.load(open('/mnt/project-files/evaluation_framework/voice_selection/data/vowel_ref.json'))
res=json.load(open(O)) if os.path.exists(O) else {}
W=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4);torch.set_num_threads(4)
M='jonatasgrosman/wav2vec2-large-xlsr-53-arabic';P=Wav2Vec2Processor.from_pretrained(M);m=Wav2Vec2ForCTC.from_pretrained(M).eval()
J=[(f"{x['uid']}/s0",x,f"{d}/{x['wav']}") for x in S if x['set']=='B'] if V=='HUMAN' else [(f"{x['uid']}/s{s}",x,f"{d}/s{s}/{x['uid']}.wav") for s in(0,1) for x in S]
for k,x,f in J:
    if k in res: continue
    if not os.path.exists(f): print('MISSING',f);continue
    a,_=librosa.load(f,sr=16000);a=np.nan_to_num(a);n=160
    db=np.array([20*math.log10(math.sqrt((a[i:i+n]**2).mean())+1e-9) for i in range(0,len(a)-n,n)]);thr=max(db.max()-40,-60);v=np.where(db>thr)[0]
    sil=[];c=0
    for q in db[v[0]:v[-1]+1]>thr:
        if q: sil.append(c);c=0
        else: c+=1
    s,_=W.transcribe(a,language='ar',beam_size=5,vad_filter=False,condition_on_previous_text=False);h=' '.join(q.text.strip() for q in s)
    with torch.inference_mode(): i=m(P(a,sampling_rate=16000,return_tensors='pt').input_values).logits.argmax(-1)
    h2=P.batch_decode(i)[0];t=x['text'];r=dict(set=x['set'],kind=x['kind'],lecture=x.get('lecture'),words=len(norm_ar(t).split()),letters=len(re.findall('[ء-ي]',t)),dur=len(a)/16000,
        speech=(v[-1]-v[0]+1)/100+.12,pause=max(sil)/100,cer=item_error_rates([t],[h])[0],cer2=item_error_rates([t],[h2])[0],hyp=h,hyp2=h2)
    r['lost']=both(lost(t,h),lost(t,h2));r['rep']=both(repeated(t,h),repeated(t,h2));r['lost1'],r['rep1']=lost(t,h),repeated(t,h)
    if x['set']=='A': r['slot']=x['slot_ms']/1000;r['speedup']=r['speech']/r['slot'];r['vok'],r['vbad']=judge(VR[x['uid']],h2)
    res[k]=r;json.dump(res,open(O,'w'),ensure_ascii=False,indent=1)
print('ALLDONE',V,len(res))
